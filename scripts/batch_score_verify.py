#!/usr/bin/env python3
"""Batch score LinkedIn JD files using general-job-scoring-engine rules."""
import os, json, re, sys, threading
from pathlib import Path

JD_DIR = "~/Downloads/DATA_REPOSITORY/WORKDIR/JD_FILES/LINKEDIN"

# Domain caps for P1
DOMAIN_CAPS = {
    "ai": 25, "artificial intelligence": 25, "llm": 25, "agent": 25, "mcp": 25,
    "telecom": 25, "connectivity": 25, "broadband": 25, "fibre": 25, "isp": 25,
    "fintech": 22, "payment": 22, "mobile money": 22, "mvno": 22,
    "edtech": 22, "education technology": 22, "lms": 22,
    "coo": 20, "operations": 20, "general management": 20,
    "digital transformation": 20,
    "product management": 18, "product leader": 18,
    "data": 18, "analytics": 18,
    "enterprise it": 18, "cio": 18, "it director": 18,
    "solution architect": 18,
    "cybersecurity": 14, "security": 14,
    "sales": 10, "account management": 10,
}

def score_job(filepath):
    """Score a single JD file."""
    try:
        text = Path(filepath).read_text(encoding='utf-8')
    except:
        return None
    
    # Extract metadata from filename
    fname = Path(filepath).name
    parts = fname.replace('.md', '').split('_', 2)
    if len(parts) < 3:
        return None
    job_id = parts[1]
    rest = parts[2]
    
    # Extract title from markdown
    title_match = re.search(r'^# (.+)$', text, re.MULTILINE)
    title = title_match.group(1).strip() if title_match else rest
    
    # Extract company
    company_match = re.search(r'\*\*Company:\*\* (.+)', text)
    company = company_match.group(1).strip() if company_match else ""
    
    # Extract location
    loc_match = re.search(r'\*\*Location:\*\* (.+)', text)
    location = loc_match.group(1).strip() if loc_match else ""
    
    # Extract description
    desc_match = re.search(r'## Description\n(.*?)(?=\n##|\Z)', text, re.DOTALL)
    description = desc_match.group(1).strip() if desc_match else ""
    
    combined = (title + " " + description + " " + company).lower()
    
    # === HARD FILTERS ===
    
    # REPUTATION RISK
    rep_risk = ['maxbet', 'mozzart', 'arrise', 'scorewarrior', 'sigma', 'b2spin', 'casino', 'gambling']
    for kw in rep_risk:
        if kw in combined:
            return {"title": title, "company": company, "location": location, "total": 0, "verdict": "❌", "flags": "HARD_NO_REPUTATION_RISK"}
    
    # FUNCTIONAL MISMATCH
    func_mismatch = ['graphic and web design', 'graphic design', 'urban and migration', 'urban planning']
    for kw in func_mismatch:
        if kw in combined:
            return {"title": title, "company": company, "location": location, "total": 0, "verdict": "❌", "flags": "HARD_NO_FUNCTIONAL_MISMATCH"}
    
    # PURE CODING
    pure_coding = ['senior software developer', 'senior software engineer', 'software developer',
                   'ict senior officer - software', 'senior forward deployed engineer']
    for kw in pure_coding:
        if kw in combined:
            return {"title": title, "company": company, "location": location, "total": 0, "verdict": "❌", "flags": "HARD_NO_PURE_CODING"}
    
    # Novartis pharma roles - functional mismatch
    if 'novartis' in company.lower() and ('drug discovery' in combined or 'biomedical' in combined or 'pharma' in combined):
        return {"title": title, "company": company, "location": location, "total": 0, "verdict": "❌", "flags": "HARD_NO_FUNCTIONAL_MISMATCH"}
    
    # === P1: Domain/Technical Fit ===
    p1 = 0
    domain_scores = []
    for kw, score in DOMAIN_CAPS.items():
        if kw in combined:
            domain_scores.append(score)
    
    if domain_scores:
        p1 = max(domain_scores)
        unique_domains = len(set(d // 5 for d in domain_scores))
        if unique_domains >= 3:
            p1 = min(p1 + 3, 25)
        elif unique_domains >= 2:
            p1 = min(p1 + 2, 25)
    
    if p1 == 0:
        p1 = 8
    
    # === P2: Seniority ===
    p2 = 8
    senior_indicators = {
        'chief': 15, 'coo': 15, 'ceo': 15, 'cto': 15, 'cdo': 15,
        'director': 13, 'head of': 13, 'vp': 13, 'vice president': 13,
        'managing director': 14, 'general manager': 13,
        'lead': 11, 'senior': 10, 'principal': 12,
        'manager': 9, 'architect': 11, 'consultant': 8,
    }
    for kw, score in senior_indicators.items():
        if kw in title.lower():
            p2 = max(p2, score)
    
    # === P3: Location ===
    p3 = 6
    loc_lower = location.lower()
    if 'belgrade' in loc_lower or 'serbia' in loc_lower or 'vojvodina' in loc_lower or 'novi sad' in loc_lower:
        p3 = 12
    elif 'remote' in loc_lower and ('emea' in loc_lower or 'europe' in loc_lower):
        p3 = 10
    elif 'remote' in loc_lower:
        p3 = 9
    elif 'switzerland' in loc_lower or 'basel' in loc_lower or 'geneva' in loc_lower:
        p3 = 6
    
    # === P4: Company ===
    p4 = 6
    company_lower = company.lower()
    good_companies = ['jetbrains', 'canonical', 'ntt data', 'schneider', 'bics', 'ibasis',
                      'hyperoptic', 'novartis', 'deel', 'clarivate', 'epam', 'ey',
                      'smartcat', 'pencil', 'fundraise', 'tabby', 'yassir', 'ruby labs',
                      'ultahost', 'gomining', 'neurons', 'quectel', 'telesign', 'rafay',
                      'allview', 'infovista', 'duckduckgo', 'yandex', 'acronis', 'guardsix',
                      'performlabs', 'cepres', 'altair', 'conectys', 'tryhackme',
                      'yunojuno', 'sparkrock', 'ewor', 'delta holding', 'createq',
                      'manpower', 'meliore', 'wmg']
    for c in good_companies:
        if c in company_lower:
            p4 = max(p4, 8)
            break
    
    if any(x in company_lower for x in ['unicef', 'unops', 'united nations']):
        p4 = 10
    
    # === P5: Evidence Match ===
    p5 = 8
    cv_keywords = ['telecom', 'connectivity', 'isp', 'mvno', 'fintech', 'payment', 'mobile money',
                   'ai', 'llm', 'agent', 'mcp', 'digital transformation', 'operations', 'coo',
                   'product', 'solution architect', 'presales', 'enterprise it', 'sap',
                   'africa', 'serbia', 'balkan', 'edtech', 'education',
                   'vendor', 'procurement', 'stakeholder', 'board', 'p&l',
                   'cloud', 'aws', 'azure', 'kubernetes', 'docker',
                   'strategy', 'leadership', 'transformation']
    matches = sum(1 for kw in cv_keywords if kw in combined)
    if matches >= 20:
        p5 = 13
    elif matches >= 15:
        p5 = 12
    elif matches >= 10:
        p5 = 11
    elif matches >= 7:
        p5 = 10
    elif matches >= 5:
        p5 = 9
    
    # === P6: Compensation ===
    p6 = 4
    if '$' in description or '€' in description or 'eur' in description.lower() or 'usd' in description.lower():
        salary_nums = re.findall(r'[\$€](\d[\d,]+)', description)
        if salary_nums:
            max_sal = max(int(s.replace(',', '')) for s in salary_nums)
            if max_sal >= 100000:
                p6 = 7
            elif max_sal >= 70000:
                p6 = 6
            elif max_sal >= 50000:
                p6 = 5
    
    if 'rsd' in description.lower() or 'динар' in description.lower():
        p6 = 6
    
    # === P7: Competitive Realism ===
    p7 = 6
    if p1 >= 20 and p2 >= 13 and p3 >= 10:
        p7 = 8
    elif p1 >= 18 and p2 >= 11:
        p7 = 7
    elif p1 <= 10:
        p7 = 4
    
    # === P8: Strategic Value ===
    p8 = 3
    if p3 >= 10 and p1 >= 18:
        p8 = 4
    if p3 >= 10 and p1 >= 20 and p2 >= 13:
        p8 = 5
    
    total = p1 + p2 + p3 + p4 + p5 + p6 + p7 + p8
    
    if total >= 82: verdict = "🟠"
    elif total >= 74: verdict = "🟡"
    elif total >= 65: verdict = "🟢"
    elif total >= 50: verdict = "🔵"
    else: verdict = "⚪"
    
    return {
        "title": title, "company": company, "location": location,
        "p1": p1, "p2": p2, "p3": p3, "p4": p4, "p5": p5, "p6": p6, "p7": p7, "p8": p8,
        "total": total, "verdict": verdict, "flags": ""
    }

def score_batch(file_list, batch_name, results_dict):
    """Score a batch of files."""
    for f in file_list:
        r = score_job(os.path.join(JD_DIR, f))
        if r:
            results_dict[f] = r
    print(f"[{batch_name}] Done: {len(file_list)} files")

if __name__ == "__main__":
    files = sorted([f for f in os.listdir(JD_DIR) if f.endswith('.md')])
    print(f"Total files: {len(files)}")
    
    # Split into 2 batches
    mid = len(files) // 2
    batch1 = files[:mid]
    batch2 = files[mid:]
    
    results = {}
    t1 = threading.Thread(target=score_batch, args=(batch1, "BATCH1", results))
    t2 = threading.Thread(target=score_batch, args=(batch2, "BATCH2", results))
    
    t1.start()
    t2.start()
    t1.join()
    t2.join()
    
    # Sort
    scored_list = sorted(results.values(), key=lambda r: -r['total'])
    
    print(f"\n{'='*120}")
    print(f"LINKEDIN VACANCIES — Automated Verification Scores")
    print(f"{'='*120}")
    print(f"\n{'#':<4} {'V':<3} {'Total':<6} {'Title':<50} {'Company':<30} {'Location':<20}")
    print("-" * 120)
    for i, r in enumerate(scored_list, 1):
        if r['total'] == 0:
            continue
        print(f"{i:<4} {r['verdict']:<3} {r['total']:<6} {r['title'][:48]:<50} {r['company'][:28]:<30} {r['location'][:18]:<20}")
    
    print(f"\n--- DISQUALIFIED ---")
    for r in scored_list:
        if r['total'] == 0:
            print(f"  {r['title'][:48]:<50} {r['company'][:28]:<30} [{r['flags']}]")
    
    scored = [r for r in scored_list if r['total'] > 0]
    disq = [r for r in scored_list if r['total'] == 0]
    print(f"\nTotal: {len(scored)} scored, {len(disq)} disqualified")
    print(f"🟠 82+: {sum(1 for r in scored if r['total'] >= 82)}")
    print(f"🟡 74-81: {sum(1 for r in scored if 74 <= r['total'] <= 81)}")
    print(f"🟢 65-73: {sum(1 for r in scored if 65 <= r['total'] <= 73)}")
    print(f"🔵 50-64: {sum(1 for r in scored if 50 <= r['total'] <= 64)}")
    print(f"⚪ <50: {sum(1 for r in scored if r['total'] < 50)}")
