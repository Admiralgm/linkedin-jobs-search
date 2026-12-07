# LinkedIn Voyager JSON API — cookie-authenticated, no browser

LinkedIn's own job JSON API, reachable from stdlib HTTP (no Selenium, no Chrome, no
chromedriver). Endpoint shapes recovered from `github.com/browser-act/skills`, whose
scripts run inside a browser page via `eval`; ported here so they run from a shell.
Runnable client: `scripts/li_voyager.py`.

## Why this path beats the others

The Selenium scraper (`linkedin_job_scraper.py`) takes ~16 min for 23 queries and needs a
Chrome-for-Testing driver that breaks on every Chrome auto-update. Voyager is plain JSON
over HTTP at roughly a second per 25-card page, and its detail call returns structured
fields the guest HTML does not expose (applicant count, salary insights,
`formattedExperienceLevel`, `listedAt`).

## Two endpoints

**1. Filtered discovery**
```
GET /voyager/api/voyagerJobsDashJobCards
  ?decorationId=com.linkedin.voyager.dash.deco.jobs.search.JobSearchCardsCollectionLite-88
  &count=25 &start=0 &q=jobSearch &servedEventEnabled=false
  &query=(origin:JOB_SEARCH_PAGE_KEYWORD_HISTORY,keywords:director,
          locationUnion:(seoLocation:(location:Serbia)),
          selectedFilters:(workplaceType:List(2),timePostedRange:List(r604800)),
          spellCorrectionEnabled:true)
```
Response: `data.paging.total` (the site's own count) + `included[]`, filtered on
`$type == com.linkedin.voyager.dash.jobs.JobPostingCard` AND an `entityUrn` containing
`JOBS_SEARCH` AND a non-null `jobPostingTitle`. Card fields: `jobPostingUrn` (the id),
`jobPostingTitle`, `primaryDescription.text` (company), `secondaryDescription.text`
(`"Belgrade, Serbia (Remote)"` — location and work type in one string).

**Confirm filters are really server-side by watching the TOTAL change** between a bare
query and the same query plus filters — the absolute totals drift day to day, so the
durable check is that the filtered total differs from the unfiltered one.

**2. Full JD**
```
GET /voyager/api/jobs/jobPostings/{id}?decorationId=com.linkedin.voyager.deco.jobs.web.shared.WebFullJobPosting-65
```
`data.description.text` = full JD, plus `companyDetails.company` → resolve the name from
`included[]` by `entityUrn`, `formattedLocation`, `workplaceTypes`
(`urn:li:fs_workplaceType:{1,2,3}` = On-site / Remote / Hybrid),
`formattedEmploymentStatus`, `formattedExperienceLevel`, `applies`,
`salaryInsights.salaryText`, `listedAt` (epoch ms).

Card ids and guest-API ids are the same numeric ids, so the two paths interoperate.

## Auth — CSRF is the trap

Headers on every API call:
```
csrf-token: <JSESSIONID cookie value, UNAQUOTED>
x-restli-protocol-version: 2.0.0
accept: application/vnd.linkedin.normalized+json+2.1
Cookie: li_at=<cookie>; JSESSIONID="<same value, QUOTED>"
```

`JSESSIONID` is minted server-side and is **per-process**. In a fresh process there is
none until the bootstrap runs, and the bootstrap must precede the API call (not merely the
first call of some earlier browser session):

1. `GET https://www.linkedin.com/jobs/search/?keywords=director&location=Serbia` with
the `li_at` cookie, inside the same `http.cookiejar` opener that will make the API call;
2. read `JSESSIONID` out of the jar;
3. send it on the API call — unquoted in the header, quoted in the `Cookie` value.

A stale or absent token gives `403 CSRF check failed`, `400`, or a missing-JSESSIONID
exit. Do not reach for a new `li_at` first — re-run the bootstrap.

## Pitfalls (each cost a failed call)

| Pitfall | Symptom | Fix |
|---|---|---|
| Double-encoding the query | HTTP 404 with an HTML error page | `keywords`/`location` are already percent-encoded inside the query; do NOT `quote()` the assembled query again (`%25` breaks it) |
| Duplicated path prefix | 404 on `//voyager/api/voyager/api/...` | base URL is `https://www.linkedin.com`; the endpoint paths already start with `/voyager/api` |
| `decorationId` drift | 404, or `included[]` comes back empty | LinkedIn rotates these decorations; re-capture the current pair from DevTools → Network on a jobs search page |
| Auth cookie expired | no JSESSIONID after the bootstrap | refresh `references/li_at_cookie.txt` from DevTools → Application → Cookies → `li_at` |

Print the assembled URL and check its shape before declaring the endpoint dead — both 404
modes above look like the API was removed.

## Relationship to the guest API

Keep both paths:
- **Voyager cards** → filtered *discovery* with real server-side filters and totals.
- **Guest API** (`/jobs-guest/jobs/api/jobPosting/{id}`, see `web-data-extraction`) →
the no-login fallback for a single JD when there is no valid cookie.
- Voyager `detail` is the preferred JD fetch **when authenticated**: it carries structured
metadata (applicants, salary, experience level) the guest HTML lacks.
