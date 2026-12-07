---
name: linkedin-jobs-search
title: LinkedIn Jobs Search Scraper
description: Scrape LinkedIn Jobs for UN/ICT/AI/Telecom/Director roles targeting Geneva, Vienna, Copenhagen, Brussels, NYC, remote, Belgrade. Saves full JD markdown files.
category: research
tags: [linkedin, jobs, scraping, un, ict, ai, telecom]
inputs: LI_AT_COOKIE (required for full access)
outputs: JD markdown files in JD_FILES/LINKEDIN/
requires: li_at cookie (Voyager path needs no Chrome, no Selenium); linkedin_jobs_scraper + Chrome only for the legacy Selenium scrape
---

# LinkedIn Jobs Search Scraper

Scrape LinkedIn Jobs for User's target roles: UN/ICT/AI/Telecom/Director positions in Geneva, Vienna, Copenhagen, Brussels, NYC, remote, Belgrade.

## Prerequisites

1. **LinkedIn Authentication Cookie**:
   ```bash
   export LI_AT_COOKIE=$(cat skills/linkedin-jobs-search/references/li_at_cookie.txt)
   ```
   The cookie is saved in the skill's `references/li_at_cookie.txt`. Get a fresh one from browser DevTools → Application → Cookies → li_at if scraping stops producing results.
   
   **Note:** Anonymous mode (no LI_AT_COOKIE) still works for ~50% of queries but skips most global queries instantly. Authenticated mode is strongly preferred.

2. **Install dependencies**:
   ```bash
   pip install linkedin-jobs-scraper
   ```
   
   **Python version pitfall:** The `linkedin-jobs-scraper` package is installed under the macOS Framework Python (3.13), NOT the Homebrew Python (3.14). Run the scraper with:
   ```bash
   /Library/Frameworks/Python.framework/Versions/3.13/bin/python3 linkedin_job_scraper.py
   ```
   If using the default `python3` (Homebrew), you'll get `ModuleNotFoundError`. Check with:
   ```bash
   /Library/Frameworks/Python.framework/Versions/3.13/bin/python3 -c "from linkedin_jobs_scraper import LinkedinScraper; print('OK')"
   ```

3. **Chrome must be installed** (script uses Chrome binary)

## Script Location

```
~/Downloads/DATA_REPOSITORY/WORKDIR/linkedin_job_scraper.py
```

## Run the Scraper

**⚠️ MANDATORY: Run in background mode.** The full 23-query scrape takes ~16 minutes. Foreground timeout is capped at 600s and will fail. Always use `background=true` + `notify_on_complete=true`:

```bash
cd ~/Downloads/DATA_REPOSITORY/WORKDIR
LI_AT_COOKIE=$(cat skills/linkedin-jobs-search/references/li_at_cookie.txt) \
  /Library/Frameworks/Python.framework/Versions/3.13/bin/python3 linkedin_job_scraper.py
```

**Foreground invocation will fail** with "Foreground timeout 900s exceeds the maximum of 600s". The terminal tool's foreground mode cannot exceed 600s. Use background=true and monitor via `process` polling.

Monitor the log:
```bash
tail -f scan_logs/linkedin_scan_{timestamp}.log
```

Typical output on completion:
```
============================================================
LINKEDIN JOB SCRAPE COMPLETE
  Total fetched: 158
  New saved:     56
  Errors:        0
  Duration:      981s
============================================================
```

## Working Directory

**ALL files must be written to:**
```
~/Downloads/DATA_REPOSITORY/WORKDIR/
```

Structure:
- `linkedin_job_scraper.py` - Main scraper script
- `JD_FILES/LINKEDIN/` - Job description markdown files
- `scan_logs/` - Scan logs

## Output

- **JD Files**: `JD_FILES/LINKEDIN/LI_{job_id}_{company}_{title}.md`
- **Logs**: `scan_logs/linkedin_scan_{timestamp}.log`

## Search Queries (23 total)

| Category | Query | Location | Level | Time |
|----------|-------|----------|-------|------|
| AI | Artificial Intelligence Director | Global | Director | Month |
| AI | Artificial Intelligence Consultant | Global | Mid-Senior+ | Month |
| AI | AI Policy OR AI Governance | Global | Director+ | Month |
| AI | AI OR Artificial Intelligence | Belgrade | Director+ | Week |
| Digital | Digital Transformation Director | Global | Director | Month |
| Digital | ICT Director OR CIO | Global | Director | Month |
| Digital | Digital Infrastructure | Global | Director+ | Month |
| Digital | Digital Transformation OR ICT | Belgrade | Director+ | Week |
| Telecom | Telecom Director OR Telecommunications | Global | Director | Month |
| Telecom | Connectivity OR Broadband | Global | Director+ | Month |
| Telecom | Telecom OR Telekomunikacije | Belgrade | Director+ | Week |
| UN | Digital Innovation | Global | Director+ | Month |
| UN | Innovation Manager OR Innovation Lead | Global | Mid-Senior+ | Month |
| UN | EdTech OR Education Technology | Global | Director+ | Month |
| UN | United Nations OR UN Consultant | Global | Mid-Senior+ | Month |
| Ops | COO | Belgrade | Director | Month |
| Ops | COO | Global | Director | Month |
| Ops | Director of Operations | Global | Director | Month |
| Ops | Direktor OR Izvršni direktor | Belgrade | Director | Week |
| Tech | Technology Strategy Director OR Enterprise Architect | Global | Director | Month |
| Tech | Digital Policy OR Technology Policy | Global | Mid-Senior+ | Month |
| FinTech | FinTech OR Payments OR MVNO | Global | Director+ | Month |
| Remote | Remote Director OR Remote Consultant | Global | Director+ | Month |

## Environment Variables

| Variable | Required | Description |
|----------|----------|-------------|
| LI_AT_COOKIE | Yes* | LinkedIn authentication cookie. Without it, anonymous mode may fail. |

## Output Files

| File | Description |
|------|-------------|
| `JD_FILES/LINKEDIN/LI_*.md` | Individual JD files |
| `LINKEDIN-VACANCIES-TRACKER.txt` | Legacy keyword-scored tracker (UN roles) |
| `NON-UN-VACANCIES-TRACKER.txt` | Contextual-scored tracker (NON-UN roles) |
| `li_at_cookie.txt` | LinkedIn auth cookie saved for future runs |
| `BATCH*_SCORING_RESULTS.md` | Per-batch detailed scoring outputs |
| `scan_logs/linkedin_scan_*.log` | Scan logs |

### Running Subset Queries

When the user wants to target only a specific location (e.g. "Serbia only"), create a standalone copy of the scraper script with only the relevant queries. Steps:

1. Read `linkedin_job_scraper.py` and extract the QUERIES list
2. Create a new file like `linkedin_serbia_scraper.py` with only the location-specific queries
3. Set LI_AT_COOKIE env var, cd to WORKDIR, run `python3 linkedin_serbia_scraper.py`
4. The scraper deduplicates automatically against existing files (skips if filename exists)
5. Reference: `~/Downloads/DATA_REPOSITORY/WORKDIR/linkedin_serbia_scraper.py` (created 2026-06-14)

### Tracker Output Format — ABSOLUTE RULE

**NEVER use ANSI escape codes** — the user's terminal does not render them. They will say "I dont see any colors". Use emoji color badges instead.

**LINKEDIN-VACANCIES-TRACKER.txt format** — mirrors the UN tracker format exactly:

- **Two sections**: (1) entries WITH deadlines sorted by deadline ascending, then score descending; (2) entries WITHOUT deadlines (rolling) sorted by score descending
- **Fixed-width columns**: `#   Company (32)   Title (50)   Deadline   Score   Applied`
- **Color coding** — use the CURRENT 100-point scale, never a keyword-capped 0-22 value: 🔴 82+ | 🟠 74-81 | 🟡 65-73 | 🟢 50-64 | 🔵 <50. (The 0-22 scale this line used to carry is OBSOLETE — see Post-Scrape Scoring below; emitting a "22" is a defect the user rejects on sight.)
- **Header row** with column labels and separator line
- **Footer** with total count, distribution stats, color legend
- **Applied column** — "NO" by default, "YES" when user confirms application
- **Deduplicate** — remove entries with identical (title, company) pairs before writing

Reference: `~/Downloads/DATA_REPOSITORY/WORKDIR/LINKEDIN-VACANCIES-TRACKER.txt` (reformatted 2026-06-29)

**NON-UN-VACANCIES-TRACKER.txt format** (vaccancy-compatibility-scoring-engine output):
- 🔴 = 90+  TOP PRIORITY
- 🟠 = 82-89 APPLY STRONGLY
- 🟡 = 74-81 APPLY SELECTIVELY
- 🟢 = 65-73 OPPORTUNISTIC
- 🔵 = 50-64 LOW PRIORITY
- ❌ = DISCARDED
- ✅ = APPLIED

**Fixed-width table layout** — use █ characters for borders, left-pad short titles to align columns. Columns: PR# | Color | Score | Position Title | Company | Location | Work Model. Always include a header row and a QUICK STATS footer.

**Discarded section** — group by filter category with sub-headers (PURE HANDS-ON CODING, TOO JUNIOR, FUNCTIONAL MISMATCH, REPUTATION RISK, etc.), concise two-column format (position — company).

**Applied section** — when the user says they applied to positions, move them to a ✅ APPLIED section at the top of the tracker. Remove from active listing. Update QUICK STATS footer.

**User interaction style:** User gives short commands ("top 7 picks", "remove them", "I applied to X"). Respond with concise tables — no paragraphs, no narration. Let the data speak. Always regenerate the short top-N list after removals.

### Tracking Applications in the Tracker

User often reports back which positions he applied to. When he does:
1. Move those entries from the ACTIVE table to a ✅ APPLIED section at the top
2. Remove them from the ACTIVE VACANCIES section
3. Update the QUICK STATS footer with new Applied/Active counts
4. Re-generate the top-N list on request — always give the new shortlist immediately without extra commentary

## Voyager JSON API — fast discovery + JD fetch (no browser, no Selenium)

**Preferred path when `li_at` is valid.** Pure stdlib HTTP against LinkedIn's own JSON
API; no Chrome, no chromedriver, no Selenium. ~1 s per page of 25 cards vs ~16 min for
a full Selenium run, and the detail call returns structured fields the guest API lacks
(applicant count, salary insights, experience level, listedAt).

```bash
cd skills/linkedin-jobs-search/scripts

# Filtered discovery (totals are LinkedIn's own, filters are server-side)
python3 li_voyager.py search --keywords "director" --location Serbia \
    --work-type 2 --time-posted r2592000 --count 25 --pages 3 --out /tmp/li_scan.json

# Full JD straight to markdown
python3 li_voyager.py detail --id 4474769189 --out JD_FILES/LINKEDIN/LI_4474769189.md
```

Filters: `--work-type` 1 On-site / 2 Remote / 3 Hybrid · `--job-type` F P C T I V ·
`--experience` 1–5 (5 = Director) · `--time-posted` r86400 / r604800 / r2592000 ·
`--company-ids` comma-separated. Job ids are identical to the guest-API ids, so
`detail` and the guest HTML path interoperate.

**Two failure modes that cost a call each — both already fixed in the script:**
the query must NOT be percent-encoded a second time (→ HTTP 404 with an HTML error
page), and the base URL is `https://www.linkedin.com` because the endpoint paths
already carry the `/voyager/api` prefix. `decorationId` values rotate over time;
re-capture from DevTools Network if `included[]` comes back empty.

Full endpoint/field/auth notes and the CSRF bootstrap rule:
`references/voyager-api.md`.

## Already-open Job Tracker tab → every saved JD (read-only, no cookie)

When User says the tracker tab is open (`/jobs-tracker/?stage=<stage>`), read the live tab instead of
re-scraping, and skip the Voyager bootstrap: the guest JD endpoint needs no authentication at all.

1. **Dump the tracker DOM once** with `execute javascript` against that exact tab, returning JSON:
   - `document.body.innerText` — the stage counts (`Saved · 7`, `In Progress · 10`, `Applied · 147`) followed
     by every card in display order: title, `company · location (work model)`, posted age, apply type.
   - `[...document.querySelectorAll('a[href*="/jobs/view/"]')].map(a => a.href.split('?')[0])` — the job IDs,
     deduplicated, in the SAME DOM order as the cards, so the two lists zip into card → ID.
   Wrap the result in `JSON.stringify({url, text, jobLinks})`; one osascript call then carries the whole stage.
   The runner must read the `.js` file into a variable BEFORE entering `tell application "Google Chrome"` —
   Standard Additions `read` inside the block is sent to Chrome and dies with `-1700`.

2. **Fetch each JD from the guest endpoint** — 30–65 KB of HTML, full description and requirements:
   ```bash
   curl -s -m 30 -A "<Chrome UA>" \
     "https://www.linkedin.com/jobs-guest/jobs/api/jobPosting/<id>" -o jd/<id>.html
   ```

3. **Parse only the description containers.** A blanket tag-strip on this page returns thousands of empty
   `|` separators from LinkedIn's layout padding and buries the JD in noise. Extract:
   - body: `<div class="...show-more-less-html__markup...">…</div>`
   - criteria: every `<li class="...description__job-criteria-item...">` (seniority, employment type, industries)
   and strip tags inside those blocks only.

4. **Know what the guest payload omits:** applicant count, salary insight, exact `listedAt`. When the answer
   needs those, use `li_voyager.py detail`; for scoring a complete JD the guest path is sufficient and faster.

## Evaluating a shared post (feed link) as a vacancy

Recruiter posts are not job postings — there is no structured JD, no vacancy id, often no employer name. Extract, then judge; never score a headline.

1. **Resolve and classify the link.** `curl -s -I -L -m 30 -A "<Chrome UA>" <short-url> | grep -iE '^(HTTP|location)'`. `/jobs/view/<id>` → formal posting, use the guest/Voyager path. `/posts/<author>_<slug>-activity-<id>-<hash>/` → a feed POST: the body is free text and the "JD" is whatever the poster wrote.
2. **Pull the post body without login — use the EMBED endpoint, not the feed page.**
   `curl -s -A "<Chrome UA>" "https://www.linkedin.com/embed/feed/update/urn:li:activity:<ID>"`
   returns a ~20 KB page whose rendered text is the COMPLETE post: author, follower
   count, relative timestamp, every line of the body and every link in it. Strip tags
   (`re.sub(r'<[^>]+>', '\n', t)`, then HTML-unescape) and read it straight. No cookie,
   no browser.
   **`og:description` and the embed endpoint each fail intermittently — try both, cheaply, in this order.**
   Logged out, `curl` the RESOLVED `/posts/<author>_<slug>-share-<id>-<hash>/` URL and read
   `<meta property="og:description">`: for a plain text post this returns the COMPLETE body — every line,
   every company, every link — in one request with no cookie. The `/feed/update/urn:li:activity:<ID>/`
   variant instead returns the auth-wall stub `Sign in or join now to see posts like this one and more.`,
   and the `/embed/feed/update/urn:li:activity:<ID>` endpoint returns a hard `404 Page not found` often
   enough to be expected. Neither failure means the post is empty or deleted: a 404 from embed means
   "go back to the `/posts/` URL and read `og:description`", and the stub means "switch to embed".
   Grep the meta tag rather than eyeballing the HTML — the page is ~130 KB of inline CSS around a
   ~1,500-character body.

   ```bash
   curl -s -m 30 -A "<Chrome UA>" "<resolved /posts/ URL>" -o /tmp/post.html
   python3 -c "import re,html;t=open('/tmp/post.html').read();print('\n'.join(html.unescape(m) for m in re.findall(r'<meta[^>]+(?:property|name)=\"og:description\"[^>]*content=\"([^\"]*)\"',t)))"
   ```
3. **If the short link lands on a LinkedIn interstitial** ("This link will take you to a page that's not on LinkedIn", ~5 KB body) the redirect target is hidden from `curl -I` — recover it deterministically by grepping the body for external URLs: `curl -s -m 25 -A "<Chrome UA>" <short-url> | grep -oE 'https?://[^"<> ]+' | grep -viE 'linkedin|lnkd|licdn|w3\.org|schema' | head`. That surfaces the real destination (an Oracle HCM requisition, a KoboToolbox form, an ATS posting) in one call. Fall back to a distinctive-phrase search (`"<exact title>" <company>`) only when the body carries no external URL.

**A post advertising N vacancies carries N short links — resolve every one separately.** Each resolved
requisition id is the dedup key: `worldbankgroup.csod.com/.../requisition/38653` → VID `WB_38653`, the same id
the scan wrote. Before answering "am I tracking these?", grep BOTH the tracker and the archive for the id
AND for a two- or three-word title fragment — tracker titles are truncated at ~47 chars with a trailing `…`,
so a grep on the full title returns nothing and reads as "not tracked". These short links now answer
`HTTP 200` with no `Location` header, so header inspection alone yields nothing; the body grep is the route.
**`ordnl.link/<code>` links are Remote's own ATS.** They resolve with a plain `curl -L` to `https://apply.remote.com/jobs/<uuid>`, and the UUID is the ATS `public_id`. The page itself is a ~1.2 KB JS shell titled `Remote ATS` with no JD in the HTML, so do not scrape it. Fetch the JSON behind it: `curl -s -A "<Chrome UA>" "https://apply.remote.com/api/public/jobs/<uuid>"` returns `{job:{title,location,workplace,department,opened_at,pay,advert_sections:[{heading,key,doc}]}}`. Each `doc` is a ProseMirror-style tree whose leaf text nodes carry `text` but no `type`; a renderer that dispatches on `type` first prints empty headings and bullets, so test `if 'text' in node and 'content' not in node` before recursing. Always read the trailing **Practicals** block: it holds the real location clause, travel and reporting line and can contradict the listing-level `location` (API says `EMEA, NORAM`, practicals say "North America or Western Europe") — carry the conflict into LEGAL instead of scoring from the broad field.
4. **Check for a residency/work-authorisation clause BEFORE any scoring.** "Fully remote. Must be based in the U.S." is `LEGAL FAIL` for a Belgrade-based candidate however remote the role reads — confirm the location rule from the employer's own JD page, not from the post's "Remote" line.
5. **A headline-plus-carousel post has no extractable content.** When the body text is only a title and the substance sits in a document carousel, `media.licdn.com/dms/image/.../feedshare-document-cover-images` answers 403 to non-browser clients — do not burn rounds fetching slides; judge the post from its headline/topic and say plainly that the carousel is gated.

**Verdict shape the user expects for "is there anything interesting in this link":** one-line verdict first (`no` / `yes — 🟠 84`), then what the post actually contains, then the full engine score ONLY for a genuine vacancy, then the legal/preference gates.

### The four post types — each needs a different action

| Post is | Test | Action |
|---|---|---|
| **A vacancy** (one role, duties, apply link) | body has responsibilities + a title + contact/apply | score it with the engine; check the residency clause first |
| **A job-board roundup** ("N remote job sites worth knowing") | body is a numbered list of domains | **probe, do not score** — see below |
| **A company roundup** ("30 companies with the most open roles", with or without links) | body is a numbered list of EMPLOYERS, often with a role count and a one-line descriptor | **scan every employer's own ATS board** — see `references/company-board-scan.md` |
| **A carousel / advice post** | body is a headline, substance is a document | structural verdict only; the cover images 403 to non-browser clients |

**Company roundups are N separate employer scans, not N vacancies.** Load `cv-repository` FIRST — do not
filesystem-search for the CV database, the skill is its index. The post body gives you names and
headline counts only; the "career pages in the comments" are frequently truncated to the first comment and
cover half the list, so resolve the boards yourself from the company names. Probe Greenhouse, Ashby and Lever
slugs concurrently, then Workday/Eightfold/Recruitee/custom boards for whatever is left. Never score the
poster's descriptor ("remote engineering roles") as if it were the vacancy text, and never report a company as
"checked" from its headline count alone — quote the live posting count you actually pulled.

**Filter titles twice before opening a JD.** On an engineering-heavy board a generic seniority regex returns
hundreds of rows that cannot be scored usefully. Use a strict leadership regex first
(`director|vice president|\bvp\b|chief|head of|general manager|country manager|managing director`), subtract
function exclusions (marketing, comms, people, finance, legal, sales, design, support), then apply the CV lane
filter (AI/transformation, infrastructure, telecom, fintech, operations, partnerships, solutions architecture).
Only survivors get a full JD and an engine score — title-level judgement alone is never a score.

**A country list beside "Remote" is an employment-location gate, not a preference.** "Remote — United Kingdom,
Ireland, Portugal, Spain" means the employer will hire in those countries; for a Serbia-resident candidate that
is `LEGAL = UNKNOWN` requiring confirmation, not a pass because the word "remote" appears. Read the location
block on the employer page and carry it into the decision as `HOLD`.

**Board roundups are source-discovery input, not vacancies.** Handle them the same way each time: fetch each
named board live (`curl -o /dev/null -w '%{http_code} %{size_download}'` plus a real keyword search), keep only
the boards that return senior/Director+ ads that are EU-eligible, register those in
`remote-vacancies-search` → `remote_job_portals.md` with the exact search URL and the caveat that limits them,
and log the rejects explicitly so a later session does not re-probe them. Expect a 15-name list to yield two or
three usable boards — most are already covered, dead, or US-only — and say so instead of padding the result.

**Feed URLs arrive with noise.** `?updateEntityUrn=urn%3Ali%3Afs_updateV2%3A…` is a UI artefact; only the bare
`https://www.linkedin.com/feed/update/urn:li:activity:<ID>/` fetch is needed for `og:description`.

## Post-Scrape Scoring — ALL LinkedIn Vacancies

**🚨 CRITICAL: The old keyword-capped 0-22 scoring system is OBSOLETE.** The user will react with fury if they see scores like "22" — they expect real 100-point evidence-based scoring. Every LinkedIn scrape must be followed by full scoring using the **vaccancy-compatibility-scoring-engine** (unified v7.0.0, 8-parameter, 100-point scale).

Load the **vaccancy-compatibility-scoring-engine** skill and run the full batch workflow:

### Step 1: Title-based hard-filter pass
Scan all filenames without reading JDs. Broad disqualification categories:
- **PURE_HANDS_ON_CODING**: DevOps, Embedded SW, QA Engineer, Full-Stack, Mobile Dev, AI Engineer (non-leadership), Core Network Engineer, Solutions Engineer, Cyber Security, IP Network Engineer, .NET Developer, Workflow Automation, Field Application Engineer, Growth Engineer, Data Engineer, Sr ML Engineer, etc.
- **TOO_JUNIOR**: Technical Support, ServiceDesk, Analyst/Coordinator, Account Manager (non-senior), Billing Specialist, SEO, Support Team Lead, IT PM, Senior Shopify PM, Product Data Analyst, etc.
- **FUNCTIONAL_MISMATCH**: Finance roles (Director Finance, Head of Finance), Pharma (Regional Director Pharmaceutical), Content/Studio/Entertainment, Reward Director, Fund Services, Site Director, Change Manager, Transition Manager, RGMX Director, etc.
- **REPUTATION_RISK**: Gambling/casino companies (MaxBet, Mozzart, ARRISE, Scorewarrior, SiGMA, B2Spin)
- **PURE_SALES_RISK**: HUNTER-style sales closer roles

Expect ~60-70% of files to be filtered out at this stage.

### Step 2: Full JD scoring on survivors
For each surviving file:
1. Read the full JD markdown file
2. Apply all 7 hard filters again with real JD context (not just title)
3. Score all 8 parameters with full arithmetic
4. Output compact result per job

### Step 3: Compile master tracker
Write to `LINKEDIN-VACANCIES-TRACKER.txt` (NOT `NON-UN-VACANCIES-TRACKER.txt` — that file is for non-LinkedIn sources):
- Scored jobs ranked by total (descending)
- Hard-filtered jobs listed by filter category
- Location, company for each entry
- QUICK STATS footer with distribution

### Tracker format (user preference — confirmed June 2026):
- **NO ANSI color codes** — the user's terminal does not render them
- Use **emoji color badges**: 🔴(82+) 🟠(74-81) 🟡(65-73) 🟢(50-64) 🔵(<50) ❌(disqualified)
- **Fixed-width columns** with header and separator line
- Column layout: `#   Emoji Score   Title (50)   Company (28)   Location (20)`
- Disqualified jobs listed concisely underneath
- Always include QUICK STATS footer with emoji counters
- Reference: `~/Downloads/DATA_REPOSITORY/WORKDIR/LINKEDIN-VACANCIES-TRACKER.txt`

### Scoring parallelization
For 40+ survivors, use `delegate_task` to split across parallel subagents. Each subagent gets the CV repository context and its batch of JD files. **PITFALL:** The default delegation model (nvidia/nemotron-3.5-lightning:free) is deprecated (HTTP 404). Set `delegation.provider` and `delegation.model` in config.yaml to a working model before delegating, or score inline.

### Tracker File Location
All tracker files go in `~/Downloads/DATA_REPOSITORY/WORKDIR/`

## References
- `references/voyager-api.md` — **Voyager JSON API:** the
  two endpoints (`voyagerJobsDashJobCards` discovery with server-side filters + real totals,
  `jobPostings/{id}` full JD with applicants/salary/experience), the CSRF bootstrap rule
  (JSESSIONID must be minted in-session, unquoted in the header, quoted in the cookie),
  the response-shape filters, and the double-encoding / path-prefix pitfalls. Runnable:
  `scripts/li_voyager.py`.
- `references/linkedin-batch-scoring-20260718.md` — **2026-07-18 scan:** 158 fetched → 56 new → 23 scored. Foundever Director AI Enablement (91), Grove Talent AI Product Lead (88), Pencil Lead PM (86). Calibration anchors, disqualification patterns, survival rate 67%.
- `references/batch-parallel-scoring-pattern.md` — June 2026 delegate scoring: 2 subagents, ~2.5 min vs 10-15 min sequential. Batch 4 results: 28 new, 7 survivors.
- `references/serbia-only-scrape-workflow.md` — Targeted 5-query Serbia-only scrape: ~18 min vs 45 min full run. 44 new JDs in June 2026 scan.
- `references/company-board-scan.md` — **Company-roundup scanning:** ATS endpoints (Greenhouse, Ashby,
  Lever, Workday CXS, Eightfold, Recruitee, custom Next.js boards), slug-resolution order and quirks
  (`castaigroupinc`, `addepar1`, `mistral.ai`), the Ashby `descriptionPlain` field trap, and the two-stage
  title triage that turns ~3,700 postings into ~10 real candidates.
- `references/tracker-reformat-pattern.md` — Tracker format pattern for LinkedIn vacancies.

### Scoring Parallelization

For batches of 40+ survivors, use `delegate_task` to split across parallel subagents (max 2-3 per user limit). Each subagent gets the CV repository context and its batch of JD files to score. Re-merge results into the master tracker. For smaller batches (under 15 survivors), score inline.

See `references/batch-parallel-scoring-pattern.md` for the proven workflow from June 2026 Batch 4.

## Troubleshooting
- **"LI_AT_COOKIE not set"**: Set the environment variable before running
- **SessionNotCreatedException "only supports Chrome version X"**: Chrome auto-updates break the brew chromedriver (brew's is deprecated/disabled and cannot upgrade). Fix proven 2026-09-23 (151→154): download the matching Chrome-for-Testing driver `https://storage.googleapis.com/chrome-for-testing-public/<full-Chrome-version>/mac-arm64/chromedriver-mac-arm64.zip`, unzip under WORKDIR, `xattr -dr com.apple.quarantine`, and pin `chrome_executable_path` in `linkedin_job_scraper.py` to it (Selenium Manager otherwise falls back to the stale brew driver on PATH). Get the exact Chrome version from the error line, or `chrome --version`.
- **Python version issue**: Use `/Library/Frameworks/Python.framework/Versions/3.13/bin/python3` not Homebrew `python3`
- **Chrome not found**: Update `chrome_binary_location` in script if Chrome is installed elsewhere
- **Rate limiting**: Reduce `slow_mo` or `max_workers` in scraper config
- **No results**: LinkedIn may be blocking automated queries — try fresh cookie
- **Low scores**: Anonymous mode may miss detail — authenticate with LI_AT_COOKIE
- **Global queries close immediately (0 results)**: Queries with no location filter (empty `locations=[]`) open the driver, set cookie, then close with 0 results in <1s. The scraper has 23 queries, ~11 of which are global — they burn ~5.5 minutes doing nothing. If the 600s timeout is hit, these global queries are the reason. Workaround: either remove global queries from the QUERIES list, or add a dummy location like `["Worldwide"]` to force LinkedIn to actually search. Location-specific queries (Belgrade/Serbia) work correctly.
- **Scraper timeout at 600s**: The script has a 600s terminal timeout. With 23 queries and ~30s wasted on each global query, the scraper may not finish. Run with a higher timeout (900s) or reduce global queries.
- **Delegation model deprecated**: The default subagent model `nvidia/nemotron-3.5-lightning:free` returns HTTP 404. Do not use `delegate_task` for batch scoring unless a working delegation model is configured in config.yaml. Score inline instead.
- **Voyager says "no JSESSIONID in session"**: the `li_at` cookie has expired — refresh `references/li_at_cookie.txt` from DevTools → Application → Cookies. The guest API (no cookie) still returns single JDs in the meantime.
- **Voyager `included[]` empty, or a 404 from the cards endpoint**: LinkedIn rotated the `decorationId` — re-capture the current value from DevTools → Network on a jobs search page. A 404 can also mean the built URL is wrong (double-encoded query or a duplicated `/voyager/api` prefix), so check the URL before declaring the endpoint dead.