# Scanning a company-roundup post across employer ATS boards

Use when a post lists N employers ("30 companies with the most open remote roles") and the task is to find
vacancies compatible with the CV repository. The deliverable is a per-company verdict backed by live posting
counts, then full engine scores for the handful that survive.

## 1. Get the names, not just the claims

Load `cv-repository` before anything else, then resolve the short link and read the post body (see the main
SKILL.md). The body yields `Company, N roles: one-line descriptor` rows. The career-page URLs in the comments
are often truncated to the first visible comment — in practice 15 of 30 — so plan to resolve every board from
the company name.

**Never filesystem-search for the CV database.** `skill_view(name='cv-repository')` is the index; the
Desktop tree also holds ten decoy copies (`OLD/`, `POSAO/`, `.bak_*`, `_OLD38`) and unrelated PDFs.

## 1a. Budget the sweep before you start

A US-centric roundup of AI/defence/mobility companies yields roughly **0.2% scoreable output**: in a
6,088-posting, 23-company sweep the funnel was 6,088 → 102 leadership titles → 92 EU/EMEA senior rows →
11 JDs worth reading → 5 with any decision. State that funnel in the report so a thin result reads as a
finding about the post, not a failed scan.

## 2. Probe the standard APIs concurrently

One probe function per ATS, tried in this order; the first non-empty result wins. Run the 30 companies through
`ThreadPoolExecutor(max_workers≈12)` — the whole sweep is seconds, not minutes.

| ATS | List endpoint | Notes |
|---|---|---|
| Greenhouse | `https://boards-api.greenhouse.io/v1/boards/{slug}/jobs` | `jobs[].title`, `.location.name`, `.absolute_url`. Full JD: `/jobs/{id}` → `content` (HTML) |
| Ashby | `https://api.ashbyhq.com/posting-api/job-board/{slug}` | `jobs[].descriptionPlain` — see field trap below |
| Lever | `https://api.lever.co/v0/postings/{slug}?mode=json` | `text`, `categories.location`, `hostedUrl` |
| Workday | `POST https://{tenant}.wd{n}.myworkdayjobs.com/wday/cxs/{tenant}/{site}/jobs` | JSON body `{"appliedFacets":{},"limit":20,"offset":0,"searchText":"<term>"}` → `total`, `jobPostings[]` |
| Eightfold | `https://{co}.eightfold.ai/api/pcsx/search?domain={domain}&start=0&q={term}&sort_by=relevance` | `data.count`, `data.positions[].name/.locations` |
| Recruitee | `https://{sub}.recruitee.com/api/offers/` | `offers[]` with `title`, `careers_url`; expect duplicate records, dedupe by `id` |

Send a desktop Chrome `User-Agent`; all of the above answered without cookies.

**Ashby's list endpoint already contains the full JD.** `jobs[].descriptionPlain` arrives with every posting in
the single board call, so a board of 323 postings costs ONE request and no per-job detail fetch — the whole JD
corpus lands in one JSON. Greenhouse does not: `jobs[]` carries title/location/url only, and each JD needs
`/v1/boards/{slug}/jobs/{id}` → `content` (HTML). Plan the two stages accordingly: Ashby companies go straight
to scoring-ready text, Greenhouse companies need a second pass.

## 3. Slug resolution — the part that fails silently

- **Display name ≠ slug.** Cast AI is `castaigroupinc` on Greenhouse (recoverable from any `?gh_jid=` apply
  URL); Addepar is `addepar1`. Only 26 of 30 matched on the first name-based pass.
- **A 200 with zero jobs is ambiguous.** Lever returned `[]` for `mistral` while Ashby `mistral.ai` held 230
  postings. Treat an empty list as "keep probing", not "no jobs".
- **A near-zero count is a wrong-slug signal, not a tiny board.** Greenhouse `ramp` returned exactly 1 job
  while Ashby `ramp` held 171 — a plausible-looking 200 on the wrong tenant. Treat single-digit counts on a
  company that visibly employs thousands as "probe the other ATS", and cross-check the count against the
  company's own hiring volume before reporting it as the board size.
- **The careers-page grep is the cheapest resolver — do it before guessing.** One fetch of the careers URL and
  a regex for `jobs.ashbyhq.com/…` returns the exact slug, including case (`Crusoe`, `Abridge`) and slugs that
  do not match the brand at all (`fireworks`, while the product is "Fireworks AI").
- **When every guess fails, read the careers page.** Fetch the HTML and grep for ATS hosts:
  `greenhouse|ashby|lever|workday|recruitee|eightfold|workable|smartrecruiters`. That is how Mistral
  (`jobs.ashbyhq.com/mistral.ai`) and Tether (`tether.recruitee.com`) were resolved in one call.
- **Custom Next.js boards** (e.g. `jobs.deel.com`): job data is not in the HTML, no public JSON, and the
  search box filters department counts rather than rendering role cards. Load the board in the browser, click
  a department, then read the anchors:
  `Array.from(document.querySelectorAll('a')).map(a=>a.textContent.trim()+' :: '+a.href).filter(x=>/job/.test(x))`.
  That returned the salary-bearing role cards the API could not.
- **Workday/Eightfold totals are query-scoped.** `total`/`count` reflect the search term, not the board; say
  "N matches for <term>", and pull the unfiltered total with an empty `searchText`/`q` if you need board size.

## 4. Ashby field trap

`descriptionPlainText` does not exist on the posting API and silently yields an empty string, producing JDs
of ~110 characters. The field is **`descriptionPlain`** (and `descriptionHtml`). Inspect `list(j.keys())` once
before bulk-saving when files come back suspiciously small.

## 5. Two-stage title triage

1. **Strict leadership pass** — `director|vice president|\bvp\b|chief|head of|general manager|country manager|managing director`.
2. **Function exclusions** — marketing, brand, comms, people/talent/recruiting, finance/accounting/tax,
   legal/counsel, payroll, compensation, design, content/social/events, sales/account executive, support,
   executive assistant.
3. **Lane filter** — AI/agentic/transformation, infrastructure, telecom/connectivity, fintech/payments,
   operations, partnerships/alliances, solutions architecture, programme delivery.
4. **Location gate** — keep EU/EMEA/remote-Europe rows; drop US/Canada/APAC-only and flag UK-only (no UK work
   authorisation).

**London is the dominant false positive in a US-startup roundup.** A US AI company's "Europe" hiring is
overwhelmingly London-based, and a Czech-passport/Serbia-resident candidate has **no UK right to work**: that
is `LEGAL = UNKNOWN` (visa sponsorship unstated) at best, never PASS on the strength of EU citizenship.
Stockholm, Dublin, Berlin, Amsterdam, Paris and Madrid are EU-citizen PASS; London, Munich-only-Germany-citizen
clauses and UK security-clearance clauses are the recurring legal gates. Read the "based in <city>" and
"hybrid N days in office" lines before the requirements block — they decide the application decision more
often than the fit score does.

A single loose regex over the same corpus returned 955 rows; the strict pass returned 71 and the lane filter
left ~10 worth reading. Fetch those JDs, then score each with the engine — never from the title.

## 6. Report shape the user expects

- One headline line (how many of N companies, how many postings, how many cleared 75).
- Ranked score table: score, role, company, location, legal status, decision.
- **All N companies listed** with live posting count and what (if anything) matched — the user asked for every
  company, so "no match" rows are part of the answer, not filler.
- Detail paragraphs for the top 5 only; the rest stay in the table.
- Save the full report under `~/Downloads/DATA_REPOSITORY/` and give the absolute path.

## 7. Common failure modes

- Reporting the poster's role count as your evidence — always quote the live count you pulled.
- Scoring a title without the JD, or scoring an IC engineering role because the company is prestigious.
- Treating "Remote" as globally eligible when the posting lists employment countries.
- Assuming a slug from the company name and concluding "no careers page" after one 404.
- Reporting a high fit score as an application decision. A 85+ score on a London role is still `HOLD` while UK
  work authorisation is unstated; keep fit, legal and decision in separate columns so the score cannot be read
  as "apply now".
