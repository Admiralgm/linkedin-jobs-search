# Serbia-Only LinkedIn Scrape Workflow
# Created: 2026-06-14 | Verified: 44 new JDs in 18 min

## When to Use
When the user wants to scrape LinkedIn for jobs only in Serbia/Belgrade,
not the full 23-query global run. Saves ~45 min vs full scrape.

## Steps

### 1. Create a targeted script
Read the main `linkedin_job_scraper.py` and extract only the queries 
with BELGRADE location. Create a copy like `linkedin_serbia_scraper.py`.

The 5 Serbia queries are:
1. "AI OR Artificial Intelligence" — Belgrade — Dir/Mid-Senior — Week — 20
2. "Digital Transformation OR ICT" — Belgrade — Dir/Mid-Senior — Week — 20
3. "Telecom OR Telekomunikacije" — Belgrade — Dir/Mid-Senior — Week — 15
4. "Chief Operations Officer OR COO" — Belgrade — Director — Month — 15
5. "Direktor OR Izvrsni direktor" — Belgrade — Director — Week — 10

Each query runs for both "Belgrade" and "Serbia" locations (BELGRADE=["Belgrade","Serbia"]).

### 2. Set LI_AT_COOKIE and run
```
cd /path/to/WORKDIR
LI_AT_COOKIE="value" python3 linkedin_serbia_scraper.py
```

Use background=true with timeout=600 and notify_on_complete=true.
The scraper takes ~15-20 min for all 5 queries with slow_mo=1.5.

### 3. Wait for completion
The scraper runs headless Chrome, iterates jobs one at a time.
It auto-skipped existing files (dedup by filename).
Progress log at scan_logs/linkedin_scan_serbia_{timestamp}.log.

### 4. New file count
After run completes, count new files:
```
ls JD_FILES/LINKEDIN/LI_*.md | wc -l
```
Previous total was N. Subtract N to get new count.

### 5. Post-scrape scoring workflow
See vaccancy-compatibility-scoring-engine skill → §18 (Rapid and batch triage).

## Runtime
- 2026-06-14: 5 queries, 133 fetched (44 new), 1081 seconds (~18 min)
- LinkedIn AuthenticatedStrategy (LI_AT_COOKIE) worked reliably
- Chrome restarts per query (spawns new tab each time)
- Promoted jobs are skipped (many in results), real jobs processed & saved
