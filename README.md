# LinkedIn Jobs Search

Scrapes LinkedIn Jobs for UN/ICT/AI/Telecom/Director roles across 23 search queries targeting Geneva, Vienna, Copenhagen, Brussels, NYC, remote, and Belgrade. Uses the `linkedin-jobs-scraper` Python package with Chrome automation. Full JDs saved as markdown files, then scored with an 8-parameter compatibility engine.

## Architecture

```
linkedin-jobs-search/
├── skill/
│   ├── SKILL.md              # Full operational skill (15KB)
│   └── references/           # 7 reference + scoring docs
│       ├── batch-parallel-scoring-pattern.md
│       ├── linkedin-batch-scoring-20260718.md
│       ├── serbia-only-scrape-workflow.md
│       ├── tracker-reformat-pattern.md
│       ├── BATCH4_SCORING_RESULTS.md
│       ├── BATCH5_SCORING_RESULTS.md
│       └── BATCH_A_SCORING_RESULTS.md
├── scripts/
│   ├── linkedin_job_scraper.py       # Main 23-query scraper
│   ├── linkedin_serbia_scraper.py    # Serbia-only 5-query subset
│   ├── batch_score_verify.py         # Batch scoring verification
│   └── linkedin-serbia-scraper.py   # Skill-dir copy of Serbia scraper
├── .gitignore
├── LICENSE
└── README.md
```

## Prerequisites

1. **LinkedIn Auth Cookie**: Get `li_at` cookie from browser DevTools → Application → Cookies. Save to `references/li_at_cookie.txt` (gitignored — never committed).
2. **Python 3.13** (Framework Python, not Homebrew): `linkedin-jobs-scraper` installed under Framework Python.
   ```bash
   /Library/Frameworks/Python.framework/Versions/3.13/bin/python3 -c "from linkedin_jobs_scraper import LinkedinScraper; print('OK')"
   ```
3. **Chrome** must be installed.

## Usage

```bash
# Set cookie env var
export LI_AT_COOKIE=$(cat references/li_at_cookie.txt)

# Run full 23-query scrape (~16 min, use background mode)
cd scripts
LI_AT_COOKIE=$LI_AT_COOKIE /Library/Frameworks/Python.framework/Versions/3.13/bin/python3 linkedin_job_scraper.py

# Serbia-only subset (~18 min)
LI_AT_COOKIE=$LI_AT_COOKIE /Library/Frameworks/Python.framework/Versions/3.13/bin/python3 linkedin_serbia_scraper.py
```

## Search Queries (23 total)

| Category | Queries | Locations |
|----------|---------|-----------|
| AI | AI Director, AI Consultant, AI Policy/Governance | Global, Belgrade |
| Digital | Digital Transformation Director, ICT Director/CIO, Digital Infrastructure | Global, Belgrade |
| Telecom | Telecom Director, Connectivity/Broadband, Telecom (Serbian) | Global, Belgrade |
| UN | Digital Innovation, Innovation Manager, EdTech, UN Consultant | Global |
| Ops | COO, Director of Operations, Direktor (Serbian) | Global, Belgrade |
| Tech | Technology Strategy Director, Digital Policy | Global |
| FinTech | FinTech/Payments/MVNO | Global |
| Remote | Remote Director/Consultant | Global |

## Scoring

Post-scrape scoring uses an 8-parameter, 100-point engine:
- P1: Domain/Technical Fit (25)
- P2: Seniority & Experience (15)
- P3: Org Fit (15)
- P4: Education & Credentials (10)
- P5: Language Requirements (10)
- P6: Logistics & Eligibility (10)
- P7: Competitive Realism (15)
- P8: Hard Filters (pass/fail)

Color coding: 🔴 82+ TOP PRIORITY | 🟠 74-81 APPLY STRONGLY | 🟡 65-73 SELECTIVE | 🟢 50-64 OPPORTUNISTIC | 🔵 <50 LOW | ❌ DISCARDED

## Hard Filters

- Pure hands-on coding (DevOps, QA, Full-Stack, Mobile Dev)
- Too junior (Support, Analyst, Coordinator)
- Functional mismatch (Finance, Pharma, Content)
- Reputation risk (Gambling/casino companies)
- Pure sales (HUNTER-style closer roles)

## Known Pitfalls

- **Python version**: `linkedin-jobs-scraper` installed under Framework Python 3.13, not Homebrew 3.14
- **Global queries return 0**: Queries with empty `locations=[]` burn time. Add `"Worldwide"` as dummy location
- **600s timeout**: Full 23-query run takes ~16 min. Use `background=true` + `notify_on_complete=true`
- **Anonymous mode**: Works for ~50% of queries but skips global. Authenticate with `LI_AT_COOKIE`
- **Delegation model deprecated**: `inclusionai/ring-2.6-1t:free` returns HTTP 404. Score inline or configure working model

## License

MIT — see [LICENSE](LICENSE)
