#!/usr/bin/env python3
"""LinkedIn Voyager JSON API client — cookie-authenticated, no browser.

Technique recovered from github.com/browser-act/skills (their in-page scripts),
ported to pure stdlib HTTP so it runs without Selenium/Chrome.

  search : /voyager/api/voyagerJobsDashJobCards        (filtered discovery)
  detail : /voyager/api/jobs/jobPostings/{id}?decorationId=...WebFullJobPosting-65

Auth: li_at cookie from the skill's references/li_at_cookie.txt. The CSRF token is
the JSESSIONID cookie, which is set by the first request in the same opener — so the
session bootstrap MUST run before any API call (a fresh JSESSIONID is minted each
process; a stale one gives 403 "CSRF check failed").

Usage:
  python3 li_voyager.py search --keywords director --location Serbia --pages 2
  python3 li_voyager.py search --keywords "AI director" --work-type 2 --time-posted r604800
  python3 li_voyager.py detail --id 4474769189 --out JD_FILES/LINKEDIN/LI_4474769189.md
"""
import argparse
import http.cookiejar
import json
import os
import sys
import time
import urllib.error
import urllib.parse
import urllib.request

COOKIE_FILE = os.path.join(os.path.dirname(os.path.abspath(__file__)),
                           "..", "references", "li_at_cookie.txt")
UA = ("Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 "
      "(KHTML, like Gecko) Chrome/154.0.0.0 Safari/537.36")
CARDS_DECO = "com.linkedin.voyager.dash.deco.jobs.search.JobSearchCardsCollectionLite-88"
DETAIL_DECO = "com.linkedin.voyager.deco.jobs.web.shared.WebFullJobPosting-65"
API = "https://www.linkedin.com"  # paths below already carry the /voyager/api prefix


def open_session(cookie_file=COOKIE_FILE):
    """Return (opener, li_at, csrf). Bootstraps cookies via a real /jobs/search hit."""
    raw = open(os.path.expanduser(cookie_file)).read().strip()
    li_at = raw.split("li_at=")[-1].split(";")[0].strip()
    if not li_at:
        sys.exit("li_at cookie is empty — refresh references/li_at_cookie.txt")
    cj = http.cookiejar.CookieJar()
    op = urllib.request.build_opener(urllib.request.HTTPCookieProcessor(cj))
    op.addheaders = [("User-Agent", UA), ("Accept-Language", "en-US,en;q=0.9")]
    req = urllib.request.Request(
        "https://www.linkedin.com/jobs/search/?keywords=director&location=Serbia")
    req.add_header("Cookie", "li_at=" + li_at)
    try:
        op.open(req, timeout=45)
    except urllib.error.HTTPError as e:
        sys.exit("session bootstrap failed: HTTP %s" % e.code)
    cookies = {c.name: c.value for c in cj}
    csrf = cookies.get("JSESSIONID", "").strip('"')
    if not csrf:
        sys.exit("no JSESSIONID in session — li_at cookie is likely expired")
    return op, li_at, csrf


def api(op, li_at, csrf, path):
    """GET a voyager endpoint, returning parsed JSON (or {'error':...})."""
    req = urllib.request.Request(API + path)
    req.add_header("csrf-token", csrf)
    req.add_header("x-restli-protocol-version", "2.0.0")
    req.add_header("accept", "application/vnd.linkedin.normalized+json+2.1")
    req.add_header("Cookie", 'li_at=%s; JSESSIONID="%s"' % (li_at, csrf))
    try:
        return json.loads(op.open(req, timeout=60).read().decode("utf-8", "replace"))
    except urllib.error.HTTPError as e:
        body = e.read().decode("utf-8", "replace")[:200]
        return {"error": True, "message": "HTTP %s %s" % (e.code, body)}
    except Exception as e:  # noqa: BLE001
        return {"error": True, "message": str(e)}


def card_query(keywords, location, filters):
    parts = ["origin:JOB_SEARCH_PAGE_KEYWORD_HISTORY",
             "keywords:" + urllib.parse.quote(keywords)]
    if location:
        parts.append("locationUnion:(seoLocation:(location:%s))"
                     % urllib.parse.quote(location))
    if filters:
        parts.append("selectedFilters:(%s)" % ",".join(filters))
    parts.append("spellCorrectionEnabled:true")
    return "(%s)" % ",".join(parts)


def search(op, li_at, csrf, args):
    filters = []
    if args.work_type:
        filters.append("workplaceType:List(%s)" % args.work_type)
    if args.job_type:
        filters.append("jobType:List(%s)" % args.job_type)
    if args.experience:
        filters.append("experience:List(%s)" % args.experience)
    if args.time_posted:
        filters.append("timePostedRange:List(%s)" % args.time_posted)
    if args.company_ids:
        filters.append("company:List(%s)" % args.company_ids)
    query = card_query(args.keywords, args.location, filters)

    seen, jobs, total = set(), [], None
    for page in range(args.pages):
        start = args.start + page * args.count
        # NOTE: keywords/location are already percent-encoded inside card_query().
        # Do NOT quote the whole query again — %25-encoding breaks the request (404).
        data = api(op, li_at, csrf, "/voyager/api/voyagerJobsDashJobCards"
                   "?decorationId=%s&count=%d&q=jobSearch&query=%s"
                   "&servedEventEnabled=false&start=%d"
                   % (CARDS_DECO, args.count, query, start))
        if data.get("error"):
            print("page %d: %s" % (page + 1, data["message"]), file=sys.stderr)
            break
        total = ((data.get("data") or {}).get("paging") or {}).get("total", total)
        cards = [e for e in (data.get("included") or [])
                 if e.get("$type") == "com.linkedin.voyager.dash.jobs.JobPostingCard"
                 and "JOBS_SEARCH" in (e.get("entityUrn") or "")
                 and e.get("jobPostingTitle")]
        if not cards:
            break
        for c in cards:
            jid = (c.get("jobPostingUrn") or "").split(":")[-1]
            if not jid or jid in seen:
                continue
            seen.add(jid)
            loc_raw = (c.get("secondaryDescription") or {}).get("text") or ""
            jobs.append({
                "id": jid,
                "title": c.get("jobPostingTitle"),
                "company": (c.get("primaryDescription") or {}).get("text"),
                "location": loc_raw.rsplit("(", 1)[0].strip() if "(" in loc_raw else loc_raw,
                "workType": loc_raw.rsplit("(", 1)[1].rstrip(")") if "(" in loc_raw else None,
                "jobUrl": "https://www.linkedin.com/jobs/view/" + jid,
            })
        if len(cards) < args.count:
            break
        time.sleep(args.sleep)
    return {"total": total, "returned": len(jobs), "jobs": jobs}


def detail(op, li_at, csrf, job_id):
    data = api(op, li_at, csrf, "/voyager/api/jobs/jobPostings/%s?decorationId=%s"
               % (job_id, DETAIL_DECO))
    if data.get("error"):
        return data
    d = data.get("data") or {}
    inc = data.get("included") or []
    company_urn = (d.get("companyDetails") or {}).get("company")
    co = next((e for e in inc if e.get("entityUrn") == company_urn), None)
    wp = {1: "On-site", 2: "Remote", 3: "Hybrid"}
    return {
        "id": job_id,
        "title": d.get("title"),
        "company": (co or {}).get("name"),
        "companyUrl": ("https://www.linkedin.com/company/" + co["universalName"]
                       if (co or {}).get("universalName") else None),
        "location": d.get("formattedLocation"),
        "workType": ", ".join(wp.get(int(str(t).rsplit(":", 1)[-1]), str(t))
                              for t in (d.get("workplaceTypes") or [])) or None,
        "contractType": d.get("formattedEmploymentStatus"),
        "experienceLevel": d.get("formattedExperienceLevel"),
        "listedAt": d.get("listedAt"),
        "applicantCount": d.get("applies"),
        "salary": (d.get("salaryInsights") or {}).get("salaryText"),
        "description": (d.get("description") or {}).get("text"),
        "jobUrl": "https://www.linkedin.com/jobs/view/" + job_id,
    }


def main():
    p = argparse.ArgumentParser(description=__doc__,
                                formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--cookie-file", default=COOKIE_FILE)
    sub = p.add_subparsers(dest="cmd", required=True)

    s = sub.add_parser("search", help="filtered job discovery")
    s.add_argument("--keywords", required=True)
    s.add_argument("--location", default="")
    s.add_argument("--count", type=int, default=25, help="per page, max 100")
    s.add_argument("--start", type=int, default=0)
    s.add_argument("--pages", type=int, default=1)
    s.add_argument("--work-type", default="", help="1 On-site 2 Remote 3 Hybrid")
    s.add_argument("--job-type", default="", help="F P C T I V")
    s.add_argument("--experience", default="", help="1 Intern 2 Entry 3 Associate 4 Mid-Senior 5 Director")
    s.add_argument("--time-posted", default="", help="r86400 r604800 r2592000")
    s.add_argument("--company-ids", default="")
    s.add_argument("--sleep", type=float, default=1.0)
    s.add_argument("--out", default="")

    d = sub.add_parser("detail", help="full JD for one job id")
    d.add_argument("--id", required=True)
    d.add_argument("--out", default="", help="write markdown to this path")
    d.add_argument("--json", action="store_true")

    args = p.parse_args()
    op, li_at, csrf = open_session(args.cookie_file)

    if args.cmd == "search":
        res = search(op, li_at, csrf, args)
        out = json.dumps(res, indent=2, ensure_ascii=False)
        if args.out:
            open(os.path.expanduser(args.out), "w").write(out + "\n")
        print("total reported by LinkedIn: %s | returned: %s"
              % (res.get("total"), res.get("returned")))
        for j in res["jobs"]:
            print("%s | %-55s | %-28s | %s"
                  % (j["id"], (j["title"] or "")[:55], (j["company"] or "")[:28],
                     j["location"]))
        if args.out:
            print("wrote", args.out)
        return

    res = detail(op, li_at, csrf, args.id)
    if res.get("error"):
        sys.exit(res["message"])
    if args.out:
        md = ("# %s\n\n## Vacancy Details\n- **Company**: %s\n- **Location**: %s\n"
              "- **Work type**: %s\n- **Contract**: %s\n- **Experience level**: %s\n"
              "- **Applicants**: %s\n- **Salary**: %s\n- **URL**: %s\n\n"
              "## Full Job Description\n\n%s\n"
              % (res["title"], res["company"], res["location"], res["workType"],
                 res["contractType"], res["experienceLevel"], res["applicantCount"],
                 res["salary"] or "not disclosed", res["jobUrl"],
                 res["description"] or "(empty)"))
        open(os.path.expanduser(args.out), "w").write(md)
        print("wrote %s (%d chars)" % (args.out, len(md)))
    if args.json or not args.out:
        print(json.dumps(res, indent=2, ensure_ascii=False))


if __name__ == "__main__":
    main()
