---
name: linkedin-jobs-search
title: LinkedIn Jobs Search Scraper
description: Scrape LinkedIn Jobs for UN/ICT/AI/Telecom/Director roles targeting Geneva, Vienna, Copenhagen, Brussels, NYC, remote, Belgrade. Saves full JD markdown files.
category: research
tags: [linkedin, jobs, scraping, un, ict, ai, telecom]
inputs: LI_AT_COOKIE (required for full access)
outputs: JD markdown files in JD_FILES/LINKEDIN/
requires: linkedin_jobs_scraper, Chrome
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
- **Color coding** (LinkedIn scoring scale 0-22): 🔴 ≥20 TOP TIER | 🟠 18-19 STRONG | 🟡 15-17 GOOD | 🟢 12-14 MODERATE | 🔵 <12 LOW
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
For 40+ survivors, use `delegate_task` to split across parallel subagents. Each subagent gets the CV repository context and its batch of JD files. **PITFALL:** The default delegation model (ring-2.6-1t:free) is deprecated (HTTP 404). Set `delegation.provider` and `delegation.model` in config.yaml to a working model before delegating, or score inline.

### Tracker File Location
All tracker files go in `~/Downloads/DATA_REPOSITORY/WORKDIR/`

## References
- `references/linkedin-batch-scoring-20260718.md` — **2026-07-18 scan:** 158 fetched → 56 new → 23 scored. Foundever Director AI Enablement (91), Grove Talent AI Product Lead (88), Pencil Lead PM (86). Calibration anchors, disqualification patterns, survival rate 67%.
- `references/batch-parallel-scoring-pattern.md` — June 2026 delegate scoring: 2 subagents, ~2.5 min vs 10-15 min sequential. Batch 4 results: 28 new, 7 survivors.
- `references/serbia-only-scrape-workflow.md` — Targeted 5-query Serbia-only scrape: ~18 min vs 45 min full run. 44 new JDs in June 2026 scan.
- `references/tracker-reformat-pattern.md` — Tracker format pattern for LinkedIn vacancies.

### Scoring Parallelization

For batches of 40+ survivors, use `delegate_task` to split across parallel subagents (max 2-3 per user limit). Each subagent gets the CV repository context and its batch of JD files to score. Re-merge results into the master tracker. For smaller batches (under 15 survivors), score inline.

See `references/batch-parallel-scoring-pattern.md` for the proven workflow from June 2026 Batch 4.

## Troubleshooting
- **"LI_AT_COOKIE not set"**: Set the environment variable before running
- **Python version issue**: Use `/Library/Frameworks/Python.framework/Versions/3.13/bin/python3` not Homebrew `python3`
- **Chrome not found**: Update `chrome_binary_location` in script if Chrome is installed elsewhere
- **Rate limiting**: Reduce `slow_mo` or `max_workers` in scraper config
- **No results**: LinkedIn may be blocking automated queries — try fresh cookie
- **Low scores**: Anonymous mode may miss detail — authenticate with LI_AT_COOKIE
- **Global queries close immediately (0 results)**: Queries with no location filter (empty `locations=[]`) open the driver, set cookie, then close with 0 results in <1s. The scraper has 23 queries, ~11 of which are global — they burn ~5.5 minutes doing nothing. If the 600s timeout is hit, these global queries are the reason. Workaround: either remove global queries from the QUERIES list, or add a dummy location like `["Worldwide"]` to force LinkedIn to actually search. Location-specific queries (Belgrade/Serbia) work correctly.
- **Scraper timeout at 600s**: The script has a 600s terminal timeout. With 23 queries and ~30s wasted on each global query, the scraper may not finish. Run with a higher timeout (900s) or reduce global queries.
- **Delegation model deprecated**: The default subagent model `inclusionai/ring-2.6-1t:free` returns HTTP 404. Do not use `delegate_task` for batch scoring unless a working delegation model is configured in config.yaml. Score inline instead.