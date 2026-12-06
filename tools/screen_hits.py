#!/usr/bin/env python3
"""Filter ATS hits for freshness/seniority, then match slug to register names (A-rated Skilled Worker). Prints compact rows."""
import csv,json,re,sys,collections
hits=json.load(open(sys.argv[1])); reg=sys.argv[2]
STRIP=re.compile(r"\b(limited|ltd|plc|llp|uk|u\.k\.|inc|incorporated|the|group|holdings|international|services|company|corporation|corp|europe|emea|trading|t/a)\b",re.I)
m=collections.defaultdict(list)
for r in csv.DictReader(open(reg,encoding="utf-8-sig")):
    if r["Route"]!="Skilled Worker" or "A rating" not in r["Type & Rating"]: continue
    b=STRIP.sub(" ",re.sub(r"[^a-zA-Z0-9 ]"," ",r["Organisation Name"])).split()
    m["".join(b).lower()].append((r["Organisation Name"].strip(),r["Town/City"]))
    m["-".join(b).lower()].append((r["Organisation Name"].strip(),r["Town/City"]))
SEN=re.compile(r"\b(senior|sr\.?|head of|director|principal|lead|vp|staff|chief|architect|manager of)\b",re.I)
FTC=re.compile(r"(fixed[- ]term|12[- ]month|6[- ]month|9[- ]month|\bftc\b|contract|intern|apprentice)",re.I)
CUT="2026-11-26"
rows=[]
for j in hits:
    if j["posted"]<CUT or SEN.search(j["title"]) or FTC.search(j["title"]): continue
    ent=m.get(j["slug"].lower())
    rows.append((j["posted"],j["slug"],j["title"][:55],j["loc"][:22],"; ".join(f"{a} [{t}]" for a,t in (ent or [])[:2]) or "NO REGISTER MATCH",j["url"]))
rows.sort(reverse=True)
w=csv.writer(open(sys.argv[3],"w",newline="")); w.writerow("posted slug title loc register url".split()); w.writerows(rows)
print(len(rows),"fresh non-senior hits;",sum(1 for r in rows if r[4]!="NO REGISTER MATCH"),"with a register name match")
for r in rows[:60]: print(" | ".join(r[:5]))
