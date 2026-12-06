#!/usr/bin/env python3
"""Sweep public ATS JSON (Greenhouse/Lever/Ashby/SmartRecruiters) for UK roles matching target titles; match employer to sponsor register. Writes files, prints counts only."""
import csv, json, re, sys, time, datetime, concurrent.futures as cf, urllib.request, urllib.error
RUN=sys.argv[1]; SLUGS=sys.argv[2]
TODAY=datetime.date(2026,12,6)
TITLES=re.compile(r"\b(business analyst|systems? analyst|applications? analyst|data analyst|reporting analyst|mi analyst|operations analyst|implementation (analyst|consultant|specialist)|solutions? analyst|crm analyst|salesforce|process analyst|project analyst|junior project manager|project manager|programme analyst|transformation analyst|hris|people systems|people ops|people operations|hr (officer|adviser|advisor|analyst|systems|operations|manager|coordinator)|human resources|talent|recruit|workflow|automation|business systems|business support officer|integration|ai (engineer|specialist|implementation)|llm|customer success|technical support|solutions engineer|sales operations|revenue operations|rev ?ops|support analyst|insight analyst|analytics)\b",re.I)
UK=re.compile(r"\b(uk|united kingdom|london|manchester|edinburgh|glasgow|cambridge|oxford|bristol|leeds|birmingham|belfast|cardiff|reading|england|scotland|wales|newcastle|sheffield|nottingham|liverpool|remote.*(uk|emea))\b",re.I)
SENIOR=re.compile(r"\b(senior|sr\.?|head of|director|principal|lead|vp|staff|chief|manager of managers)\b",re.I)
def get(u,t=20):
    rq=urllib.request.Request(u,headers={"User-Agent":"visa-job-hunt-research/1.0"})
    try:
        with urllib.request.urlopen(rq,timeout=t) as r: return r.status,json.loads(r.read().decode())
    except urllib.error.HTTPError as e: return e.code,None
    except Exception as e: return 0,None
def gh(s):
    c,d=get(f"https://boards-api.greenhouse.io/v1/boards/{s}/jobs?content=false")
    if c!=200 or not d: return c,[]
    return c,[dict(title=j["title"],loc=(j.get("location") or {}).get("name",""),url=j["absolute_url"],posted=(j.get("first_published") or j.get("updated_at") or "")[:10]) for j in d["jobs"]]
def lv(s):
    c,d=get(f"https://api.lever.co/v0/postings/{s}?mode=json")
    if c!=200 or not isinstance(d,list): return c,[]
    return c,[dict(title=j["text"],loc=(j.get("categories") or {}).get("location") or "",url=j["hostedUrl"],posted=datetime.datetime.utcfromtimestamp(j["createdAt"]/1000).strftime("%Y-%m-%d") if j.get("createdAt") else "") for j in d]
def ab(s):
    c,d=get(f"https://api.ashbyhq.com/posting-api/job-board/{s}")
    if c!=200 or not d: return c,[]
    return c,[dict(title=j["title"],loc=j.get("location") or "",url=j["jobUrl"],posted=(j.get("publishedAt") or "")[:10]) for j in d["jobs"]]
def sr(s):
    out=[];off=0
    while True:
        c,d=get(f"https://api.smartrecruiters.com/v1/companies/{s}/postings?limit=100&offset={off}&country=gb")
        if c!=200 or not d: return c,out
        for j in d["content"]:
            l=j.get("location",{})
            out.append(dict(title=j["name"],loc=", ".join(filter(None,[l.get("city"),l.get("country","").upper()])),url=f"https://jobs.smartrecruiters.com/{s}/{j['id']}",posted=(j.get("releasedDate") or "")[:10]))
        off+=100
        if off>=d.get("totalFound",0) or off>=500: return c,out
ATS={"greenhouse":gh,"lever":lv,"ashby":ab,"smartrecruiters":sr}
def one(row):
    ats,slug=row
    c,jobs=ATS[ats](slug); time.sleep(0.2)
    keep=[dict(j,ats=ats,slug=slug) for j in jobs if (UK.search(j["loc"]) or ats=="smartrecruiters") and TITLES.search(j["title"])]
    return ats,slug,c,len(jobs),keep
rows=[tuple(l.strip().split(",",1)) for l in open(SLUGS) if l.strip() and not l.startswith("#")]
stat={};allk=[];boards=[]
with cf.ThreadPoolExecutor(4) as ex:
    for ats,slug,c,n,keep in ex.map(one,rows):
        s=stat.setdefault(ats,dict(probed=0,live=0,jobs=0,kept=0)); s["probed"]+=1
        if c==200: s["live"]+=1
        s["jobs"]+=n; s["kept"]+=len(keep); allk+=keep; boards.append((ats,slug,c,n,len(keep)))
json.dump(allk,open(f"{RUN}/ats_hits.json","w"))
csv.writer(open(f"{RUN}/boards_probe.csv","w")).writerows([("ats","slug","http","jobs_total","kept")]+boards)
print(json.dumps(stat)); print("kept total",len(allk))
