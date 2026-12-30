#!/usr/bin/env python3
"""Açık lisanslı görsel bul.
  assets.py search "bicycle"            Carbon piktogram + OpenMoji (çevrimdışı; İngilizce arama)
  assets.py commons "water cycle"       Wikimedia Commons (yalnız CC0/PD/CC BY/CC BY-SA)
  assets.py get "File:Adı.svg" -d görseller   indirir, föye yapıştırılacak görsel bloğunu yazar"""
import json, re, sys, time, urllib.parse, urllib.request, urllib.error
from pathlib import Path
from ortam import NM
API="https://commons.wikimedia.org/w/api.php"; UA={"User-Agent":"EducationalMaterialsSkill/1.0"}
OK=re.compile(r"^(cc0|public domain|pd\b|cc by(-sa)? \d)",re.I)
strip=lambda x:re.sub(r"\s+"," ",re.sub("<.*?>","",x or "")).strip()
def net(u):
    for deneme in range(3):
        try:
            with urllib.request.urlopen(urllib.request.Request(u,headers=UA),timeout=30) as r: return r.read()
        except urllib.error.HTTPError as e:
            if e.code in (429,500,502,503,504) and deneme<2:
                s=e.headers.get("Retry-After","") ; time.sleep(min(int(s),20) if s.isdigit() else 3*(deneme+1)); continue
            if e.code in (429,500,502,503,504): sys.exit(f"WIKIMEDIA YOĞUN (HTTP {e.code}). Ağ açık, sunucu isteği şimdilik karşılamıyor; birkaç dakika sonra yeniden dene ya da piktogram/OpenMoji ile devam et.")
            if e.code not in (403,407): sys.exit(f"Wikimedia isteği başarısız: HTTP {e.code}")
            kapali(e)
        except (urllib.error.URLError,OSError) as e: kapali(e)
def kapali(e):
    sys.exit(f"AĞ KAPALI ({e}). Bu oturumun ağ ayarı Wikimedia'ya izin vermiyor. Seçenekler: (1) piktogram/OpenMoji ya da kendi SVG figürünle devam et; "
                 "(2) kullanıcı Ayarlar > Capabilities altında commons.wikimedia.org ve upload.wikimedia.org alanlarına izin versin; (3) görseli kullanıcı eklesin.")
def info(params):
    q=dict(action="query",format="json",prop="imageinfo",iiprop="url|extmetadata|mime|size",iiurlwidth="1600",**params)
    r=json.loads(net(API+"?"+urllib.parse.urlencode(q))); out=[]
    for p in sorted(r.get("query",{}).get("pages",{}).values(),key=lambda p:p.get("index",0)):
        i=(p.get("imageinfo") or [None])[0]
        if not i: continue
        m={k:strip(v.get("value")) for k,v in i.get("extmetadata",{}).items() if isinstance(v.get("value"),str)}
        out.append(dict(title=p["title"],lic=m.get("LicenseShortName",""),author=m.get("Artist","?")[:80],desc=m.get("ImageDescription","")[:140],i=i))
    return out
def main():
    if len(sys.argv)<3: sys.exit(__doc__)
    c,q=sys.argv[1],sys.argv[2]
    if c=="search":
        ws=q.lower().split()
        pi=[p.stem for p in (NM/"@carbon/pictograms/svg").glob("*.svg") if any(w in p.stem.lower() for w in ws)]
        print("PİKTOGRAM:",", ".join(sorted(pi)[:25]) or "-")
        em=[e for e in json.loads((NM/"openmoji/data/openmoji.json").read_text(encoding="utf-8")) if not e["skintone"] and e["group"]!="flags"]
        hit=[(-sum((w in e["annotation"].lower().split())*3+(w in (e["annotation"]+" "+str(e["tags"])).lower()) for w in ws),e) for e in em]
        for n,e in sorted((h for h in hit if h[0]),key=lambda h:h[0])[:15]: print("OPENMOJI:",e["hexcode"],e["annotation"])
    elif c=="commons":
        for x in info(dict(generator="search",gsrsearch=q,gsrnamespace="6",gsrlimit="20")):
            if OK.match(x["lic"]): print(f"{x['title']} | {x['lic']} | {x['author']} | {x['i']['width']}x{x['i']['height']} | {x['desc']}")
    elif c=="get":
        d=Path(sys.argv[sys.argv.index("-d")+1] if "-d" in sys.argv else "gorseller"); d.mkdir(parents=True,exist_ok=True); r=info(dict(titles=q))
        if not r: sys.exit("dosya bulunamadı")
        x=r[0]
        if not OK.match(x["lic"]): sys.exit(f"lisans uygun değil: {x['lic'] or 'bilinmiyor'}")
        u=x["i"].get("thumburl") or x["i"]["url"]; ext=Path(urllib.parse.urlparse(u).path).suffix.lower() or ".png"
        f=d/(re.sub(r"[^\w-]+","_",Path(x["title"].split(":",1)[1]).stem)[:50]+ext); f.write_bytes(net(u))
        print(json.dumps({"kind":"image","src":str(f),"alt":"DOLDUR","caption":"DOLDUR","credit":f"{x['title'].split(':',1)[1]}, {x['author']}, {x['lic']}, {x['i'].get('descriptionurl','commons.wikimedia.org')}"},ensure_ascii=False,indent=1))
    else: sys.exit(__doc__)
main()
