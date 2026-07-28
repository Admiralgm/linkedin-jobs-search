# Delegate Batch Scoring Pattern (Proven June 2026)

When scoring a moderate batch (10-28 new jobs) from a LinkedIn scrape:

1. **Hard-filter by title first** (inline) — categorize all filenames into disqualified vs. survivors
2. **Split survivors across parallel subagents** via `delegate_task(tasks=[...])`:
   - Batch A: clearly promising jobs for full scoring
   - Batch B: borderlines needing closer JD review
   - Each subagent loads the scoring engine + CV repo and scores independently
3. **Merge results** into the master tracker file

## Results from Batch 4 (28 new, 7 survivors)
- 2 subagents, ~2.5 minutes total (vs. ~10-15 min sequential)
- Subagent A scored 8 files: 7 scored + 1 disqualified
- Subagent B scored 4 borderlines: all disqualified

## Pitfalls
- Subagents cannot use `clarify` — they must make autonomous decisions
- Subagent summaries are self-reported — verify key results by reading the output files they saved
- Provide CV repo path explicitly in the context (subagents don't inherit state)
- Keep task descriptions self-contained with full file paths