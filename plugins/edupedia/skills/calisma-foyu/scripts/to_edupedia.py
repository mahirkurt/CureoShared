#!/usr/bin/env python3
"""foy.json -> edupedia MODULE_DATA (bağımsız denetim için). to_edupedia.py foy.json --doc 506 --pages 56-67 --book "Kitap adı" [-o module.json]
Föydeki aynı metinler edupedia_derle'nin kaynak ve doğruluk kapılarından geçer; PDF yine build.py ile üretilir."""
import argparse, json, re
from html import escape
ap=argparse.ArgumentParser(); ap.add_argument("foy"); ap.add_argument("--doc",type=int,required=True); ap.add_argument("--pages",required=True); ap.add_argument("--book",required=True); ap.add_argument("--sections",help="ör. 1-2: çağrıyı kısa tutmak için yalnız bu bölümler"); ap.add_argument("-o",default="module.json"); a=ap.parse_args()
d=json.load(open(a.foy,encoding="utf-8")); m=d["meta"]
def tx(x):
    x=str(x); 
    for _ in range(3): x=re.sub(r"\\d?frac\{([^{}]*)\}\{([^{}]*)\}",lambda g:f"{g[1]}/{g[2]}",x)
    for k,v in {r"\cdot":"·",r"\div":"÷",r"\times":"×",r"\neq":"≠",r"\Longleftrightarrow":"⇔",r"\Rightarrow":"⇒",r"\leq":"≤",r"\geq":"≥",r"\approx":"≈",r"\pi":"π",r"\qquad":" ",r"\quad":" ",r"\,":" ",r"\%":"%"}.items(): x=x.replace(k,v)
    x=re.sub(r"\s*([·÷×≠⇔⇒≤≥≈=])\s*",r" \1 ",x) if "$" in x else x
    x=re.sub(r"\\(text|mathrm)\{([^}]*)\}",r"\2",x); x=re.sub(r"\[\[(.*?)\]\]",r"\1",x); x=re.sub(r"(?<!\\)\$","",x).replace("\\$","$")
    return re.sub(r"\s+"," ",re.sub(r"\*\*?(.+?)\*\*?",r"\1",x)).strip()
P=lambda x:f"<p>{escape(tx(x),quote=False)}</p>"; ls=lambda v:[v] if isinstance(v,str) else v
seg=[]; olg=[]; claims=[]; ms=[]; hedef={}
def add(s,facts):
    seg.append(s);
    for c in sec.get("outcomes") or m.get("outcomes",[]): hedef.setdefault(c,[]).append(s["id"])
    for i,f in enumerate(facts,1): olg.append(dict(id=f"o-{s['id']}-{i}",segment_id=s["id"],metin=f["text"],kaynak_ref=f["ref"]))
rng=[int(x) for x in (a.sections or "1-999").split("-")]
for i,sec in enumerate(d["sections"],1):
    if not rng[0]<=i<=rng[-1]: continue
    F=sec.get("facts",[]); body=[P(sec["intro"])] if sec.get("intro") else []; kt=[]; later=[]; chart=None
    for f in F: claims.append(dict(claim=f["text"],grounding=dict(document_id=a.doc,page=int(f.get("page") or (f["ref"].split(":")[-1] if f["ref"].startswith("kitap:") else exit(f"olguya 'page' yaz (kitap sayfası): {f['text'][:50]}")))),verdict="supported"))
    for j,b in enumerate(sec["blocks"],1):
        k=b["type"]; id_=f"s{i}b{j}"
        if k in("text","tip"): body+=[P(x) for x in ls(b["text"])]
        elif k=="rule": body+=[P(x) for x in [b.get("title"),b.get("formula"),*ls(b.get("text",[]))] if x]
        elif k=="list": body.append("<ul>"+"".join(f"<li>{escape(tx(x),quote=False)}</li>" for x in b["items"])+"</ul>")
        elif k=="terms": kt+=[dict(term=tx(x["term"]),**{"def":tx(x["def"])}) for x in b["items"]]
        elif k=="mistake": body+=[P("Yanlış düşünce: "+" ".join(ls(b["wrong"]))),P("Doğrusu: "+" ".join(ls(b["right"]))+" "+b.get("because",""))]
        elif k=="compare": body+=[P(x["title"]+": "+" ".join(y.rstrip(".")+"." for y in x["items"])) for x in b["sides"]]
        elif k in("example","guided"):
            st=[dict(text=tx(b["problem"]))]+[dict(text=tx(x["do"]+(". "+x["why"] if x.get("why") else "")) if isinstance(x,dict) else tx(x)) for x in b["steps"]]+[dict(text="Cevap:",answer=[tx(b.get("answer","")) ])]
            later.append(dict(type="worked",id=id_,title=tx(b.get("title") or "Çözümlü örnek"),pictogram="pic-idea",instructions="Adımları oku, sonra cevabı yaz.",steps=st,fadeFrom=len(st)-1))
        elif k=="exercises":
            q=[x for x in b["items"] if x.get("options")]
            if q: later.append(dict(type="mcq",id=id_+"m",title=tx(b.get("title") or "Alıştırma"),pictogram="pic-rocket",instructions="Doğru seçeneği işaretle.",questions=[dict(stem=tx(x["q"]),options=[tx(o) for o in x["options"]],correctIndex=x["correct"],explanation=tx(" ".join(ls(x["solution"]))),sourceRef=f"t{i}") for x in q]))
            for n,x in enumerate([x for x in b["items"] if not x.get("options")],1):
                later.append(dict(type="selfExplain",id=f"{id_}o{n}",title=f"{tx(b.get('title') or 'Alıştırma')} {n}",pictogram="pic-puzzle",prompt=tx(x["q"]),modelExplanation="".join(P(y) for y in ls(x["solution"]))+P("Cevap: "+x["answer"])))
    t=dict(type="teach",id=f"t{i}",title=tx(sec["title"]),pictogram="pic-education",body=body or [P(sec["title"])])
    if kt: t["keyTerms"]=kt
    add(t,F); ms.append(dict(atSegmentId=t["id"],title=(tx(sec["title"]).split()[0]+" "+str(i))[:16]))
    for s in later: add(s,F)
if len(ms)<3:
    ids=[s["id"] for s in seg]
    if len(ids)<3: exit("en az 3 segment gerekir: --sections aralığını genişlet")
    ms=[dict(atSegmentId=ids[0],title="Keşfet"),dict(atSegmentId=ids[len(ids)//2],title="Uygula"),dict(atSegmentId=ids[-1],title="Sına")]
M=dict(tur="konu_anlatimi",meta=dict(title=m["title"],subject=m["subject"],gradeLevel=m["grade"],mode="CURRICULUM",milestones=ms[:7],estimatedMinutes=m.get("minutes",40),coverPictogram="pic-education",sourceCitation="; ".join(d.get("sources",[])+[c for c in m.get("outcomes",[]) if c not in " ".join(d.get("sources",[]))])),
 objectives=m["goals"],segments=seg,olgular=olg,
 curriculum=dict(framework="Türkiye Yüzyılı Maarif Modeli",grade=m["grade"],outcomes=[dict(code=c,text=(m.get("outcome_texts") or {}).get(c,c),mappedTo=hedef[c]) for c in m.get("outcomes",[]) if c in hedef]),
 verification=dict(frame_source=dict(kind="textbook",document_id=a.doc,pages=a.pages,title=a.book),scope=dict(in_frame=True,excluded=[]),claims=claims))
s=json.dumps(M,ensure_ascii=False,separators=(",",":")); open(a.o,"w",encoding="utf-8").write(s); print(f"{a.o}: {len(seg)} segment, {len(olg)} olgu, {len(s.encode())//1024} KB")
