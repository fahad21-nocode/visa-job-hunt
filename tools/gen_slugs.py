import csv,re,sys
R=sys.argv[1]; out=sys.argv[2]
KW=re.compile(r"\b(technolog|digital|software|systems|data|analytics|labs?|ai|cloud|cyber|consult|solutions|fintech|health|bio|therapeutics|robotics|platform|networks|payments|capital|insurance|bank|energy|mobility|media|games|studios?|logistics|retail|group plc|holdings plc|plc)\w*\b",re.I)
STRIP=re.compile(r"\b(limited|ltd|plc|llp|uk|u\.k\.|inc|incorporated|the|group|holdings|international|services|company|corporation|corp|europe|emea|trading|t/a)\b",re.I)
CITY={"london","manchester","edinburgh","glasgow","cambridge","oxford","bristol","leeds","birmingham","belfast","cardiff","reading","newcastle upon tyne","sheffield","nottingham","liverpool","slough","milton keynes","guildford"}
seen=set();n=0
with open(out,"w") as f:
    for r in csv.DictReader(open(R,encoding="utf-8-sig")):
        if r["Route"]!="Skilled Worker" or "A rating" not in r["Type & Rating"]: continue
        if r["Town/City"].strip().lower() not in CITY: continue
        name=r["Organisation Name"].strip()
        if not KW.search(name) or "trading as" in name.lower(): continue
        b=STRIP.sub(" ",re.sub(r"[^a-zA-Z0-9 ]"," ",name)).split()
        if not b or len(b)>3: continue
        for s in {"".join(b).lower(),"-".join(b).lower()}:
            if len(s)>=4 and s not in seen:
                seen.add(s);f.write(s+"\n");n+=1
print(n)
