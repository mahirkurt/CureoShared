#!/usr/bin/env python3
"""foy.json -> A4 PDF.  Kullanım: build.py foy.json [-o cikti.pdf] [--eco] [--no-solutions] [--lint-only] [--keep-html]"""
import argparse, base64, html, json, re, subprocess, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
import figures, ortam, theme
SK = Path(__file__).resolve().parent.parent
HOME, NM = ortam.HOME, ortam.NM
L = {
 "tr": dict(goals="Bu föyün sonunda",grade="Düzey",time="Süre",out="Kazanım",parts="Bölüm",name="Ad soyad",date="Tarih",cls="Sınıf",rule="Kural",terms="Terimler",ex="Çözümlü örnek",guided="Birlikte çöz",answer="Cevap",verify="Sağlama",mistake="Sık yapılan hata",wrong="Yanlış",right="Doğru",tip="İpucu",compare="Karşılaştır",drill="Alıştırmalar",lv=["Temel","Orta","İleri"],sol="Çözümler",solintro="Önce kendin dene, sonra adımlarını buradakilerle karşılaştır.",self="Kendini değerlendir",selfh=["Yaparım","Tekrar etmeliyim","Yardım isterim"],src="Kaynaklar",vis="Görseller ve araçlar",fig="Şekil",sum="Özet",min="dakika",exn="alıştırma",step="adım"),
 "en": dict(goals="By the end of this worksheet",grade="Level",time="Time",out="Outcome",parts="Sections",name="Name",date="Date",cls="Class",rule="Rule",terms="Key terms",ex="Worked example",guided="Solve together",answer="Answer",verify="Check",mistake="Common mistake",wrong="Incorrect",right="Correct",tip="Tip",compare="Compare",drill="Exercises",lv=["Core","Standard","Stretch"],sol="Solutions",solintro="Try it yourself first, then compare your steps with these.",self="Check yourself",selfh=["I can do it","I need to review","I need help"],src="Sources",vis="Visuals and tools",fig="Figure",sum="Summary",min="minutes",exn="exercises",step="steps"),
 "fr": dict(goals="À la fin de cette fiche",grade="Niveau",time="Durée",out="Objectif",parts="Parties",name="Nom et prénom",date="Date",cls="Classe",rule="Règle",terms="Vocabulaire",ex="Exemple corrigé",guided="Résoudre ensemble",answer="Réponse",verify="Vérification",mistake="Erreur fréquente",wrong="Incorrect",right="Correct",tip="Astuce",compare="Comparer",drill="Exercices",lv=["Base","Moyen","Avancé"],sol="Corrigés",solintro="Essayez d’abord, puis comparez vos étapes avec celles-ci.",self="Auto-évaluation",selfh=["Je sais faire","Je dois revoir","J’ai besoin d’aide"],src="Sources",vis="Illustrations et outils",fig="Figure",sum="Résumé",min="minutes",exn="exercices",step="étapes"),
}
EMOJI = re.compile("[\U0001F300-\U0001FAFF\u2600-\u27BF\uFE0F]")
REF = re.compile(r"pasaj:\S.*|kitap:\d+:\d+|oer:\S+|https?://\S+|kullanici:\S.*")
UZAK = re.compile(r"""<script|<foreignObject|\son\w+\s*=|(?:href|src)\s*=\s*["']?(?!["']?(?:\#|data:image/))|@import|url\(\s*["']?(?!\#|data:)""", re.I)
errs, warns = [], []
def err(m): errs.append(m)
def warn(m): warns.append(m)
def sayi(x):
    """'$1{,}5$ km' -> 1.5; baştaki sayı okunamazsa None"""
    x=re.sub(r"[$*\s]","",str(x)).replace("{,}",",").replace("−","-").replace("\\%","%")
    m=re.match(r"(-?\d+(?:[.,]\d+)?)(?![\d.,/^:]|\\)",x)
    return float(m[1].replace(",",".")) if m else None
def uzak_url(o):
    """Vega tanımında dışarıdan veri/görsel isteyen ilk adres"""
    if isinstance(o,dict):
        if isinstance(o.get("url"),str) and not o["url"].startswith("data:"): return o["url"]
        o=o.values()
    elif not isinstance(o,list): return None
    return next((u for u in map(uzak_url,o) if u),None)

def mcp_secenek(v):
    """Carbon MCP get_charts örneğindeki TypeScript seçeneklerini JSON karşılığına çevirir."""
    def cevir(o):
        if isinstance(o,dict): return {k:cevir(w) for k,w in o.items()}
        if isinstance(o,list): return [cevir(w) for w in o]
        if isinstance(o,str) and o.startswith("ScaleTypes."): return o.split(".",1)[1].lower().replace("_","-")
        return o
    op=cevir(v.get("options") or {}); baslik=op.pop("title",None)
    for k in ("width","height"): op.pop(k,None)
    return op,baslik

class B:
    def __init__(s, d, base):
        s.d=d; s.base=base; m=d["meta"]; s.lang=m.get("lang","tr"); s.l=L.get(s.lang) or err("meta.lang tr|en|fr olmalı") or L["tr"]
        a,b=theme.pair(m.get("subject"), m.get("accent")); s.a,s.b=a,b
        s.th=dict(ink="#161616",comma=s.lang in("tr","fr"),**{f"a{g}":theme.c(a,g) for g in range(10,101,10)},**{f"b{g}":theme.c(b,g) for g in range(10,101,10)},**{f"g{g}":theme.c("gray",g) for g in range(10,101,10)})
        s.pal=theme.data_palette(a,b); s.nex=s.nfig=s.nq=0; s.sols=[]; s.credits={}; s.charts=[]; s.checks=0; s.nmoji=0
    # ---- metin: **kalın** *italik* $matematik$ [[ ]] boşluk
    def t(s, x):
        x=str(x)
        if EMOJI.search(x): err(f"emoji karakteri var: {x[:50]!r} (openmoji ya da piktogram kullan)")
        parts=re.split(r"((?<!\\)\$\$.+?\$\$|(?<!\\)\$.+?(?<!\\)\$)", x, flags=re.S); o=[]
        for i,p in enumerate(parts):
            if i%2:
                disp=p.startswith("$$"); k=p.strip("$")
                if s.lang in("tr","fr"): k=re.sub(r"(?<=\d),(?=\d)","{,}",k)
                o.append(f'<span class="m" data-d="{int(disp)}">{html.escape(k)}</span>')
            else:
                p=html.escape(p.replace("\\$","$"),quote=False)
                p=re.sub(r"\*\*(.+?)\*\*",r"<b>\1</b>",p); p=re.sub(r"(?<!\w)\*(\S.*?)\*(?!\w)",r"<em>\1</em>",p)
                o.append(re.sub(r"\[\[(.*?)\]\]",r'<span class="blank"></span>',p))
        r="".join(o)
        if r.count("$") and re.search(r"\$[^$]*\\",r): err(f"kapanmamış $ : {x[:60]!r}")
        return r
    def ps(s, v): return "".join(f"<p>{s.t(p)}</p>" for p in ([v] if isinstance(v,str) else v))
    def ck(s, o, where):
        for e in ([o["check"]] if isinstance(o.get("check"),str) else o.get("check",[])):
            s.checks+=1
            try:
                r=figures.calc(e)
                if r is not True: err(f"{where}: hesap tutmuyor -> {e} ({r})")
            except Exception as x: err(f"{where}: check okunamadı -> {e} ({x})")
    def key(s, o, ans, where):
        """Cevap anahtarındaki sayı en az bir check ifadesinde geçmeli."""
        n=sayi(ans); ck=[o["check"]] if isinstance(o.get("check"),str) else o.get("check",[])
        if n is None: return
        if not ck: warn(f"{where}: sayısal cevap ({ans}) için check yok"); return
        try: vals=[v for e in ck for v in figures.sides(e)]
        except Exception: return
        if not any(abs(v-n)<1e-6*max(1,abs(n)) for v in vals): warn(f"{where}: cevap ({ans}) hiçbir check ifadesinde geçmiyor; cevap anahtarını ve correct dizinini doğrula")
    # ---- görseller
    def pictogram(s, n):
        p=NM/"@carbon/pictograms/svg"/f"{n}.svg"
        if not p.is_file(): p=s.base/"piktogram"/f"{Path(n).name}.svg"   # Carbon MCP'den kaydedilen
        if not p.is_file(): err(f"piktogram yok: {n} (assets.py search ile bul ya da Carbon MCP kodunu piktogram/{n}.svg olarak kaydet)"); return ""
        s.credits["pic"]="Carbon Pictograms, IBM, Apache-2.0"
        x=p.read_text(encoding="utf-8")
        if "<svg" not in x or UZAK.search(x): err(f"piktogram güvenli bir SVG değil: {n}"); return ""
        x=x[x.index("<svg"):]
        x=re.sub(r'<rect[^>]*(Transparent|fill:\s*none)[^>]*/>','',x); return re.sub(r'\s(width|height|id|style)="[^"]*"','',re.sub(r'<rect id="_Transparent[^>]*/>','',x))
    def moji(s, h):
        p=NM/"openmoji/color/svg"/f"{h.upper()}.svg"
        if not p.is_file(): err(f"openmoji yok: {h} (assets.py search ile bul)"); return ""
        s.credits["moji"]="Renkli çizimler: OpenMoji (openmoji.org), CC BY-SA 4.0" if s.lang=="tr" else "OpenMoji (openmoji.org), CC BY-SA 4.0"
        x=p.read_text(encoding="utf-8"); x=x[x.index("<svg"):]; s.nmoji+=1; u=f"o{s.nmoji}-"
        return re.sub(r'id="([^"]+)"',rf'id="{u}\1"',x)
    def icon(s, o):
        if o.get("openmoji"): return f'<span class="pic moji">{s.moji(o["openmoji"])}</span>'
        if o.get("pictogram"): return f'<span class="pic">{s.pictogram(o["pictogram"])}</span>'
        return ""
    def visual(s, v):
        """figür içeriği (numarasız)"""
        k=v["kind"]; alt=v.get("alt") or v.get("caption") or v.get("title") or ""
        if not alt: err(f"görselde alt/caption yok ({k})")
        if k=="table":
            hl={tuple(x) for x in v.get("hl",[])}
            for i,r in enumerate(v["rows"]):
                if len(r)!=len(v["head"]): err(f"tablo satırı {i+1}: {len(r)} hücre, başlık {len(v['head'])}")
            return (f'<table class="t{" c" if v.get("center",True) else ""}"><thead><tr>'+"".join(f"<th>{s.t(h)}</th>" for h in v["head"])+"</tr></thead><tbody>"
              +"".join("<tr>"+"".join(f'<td{" class=hl" if (i,j) in hl else ""}>{s.t(c)}</td>' for j,c in enumerate(r))+"</tr>" for i,r in enumerate(v["rows"]))+"</tbody></table>")
        if k=="flow": return '<div class="flow">'+"".join(f'<div>{"<b>"+s.t(x["title"])+"</b>" if x.get("title") else ""}{s.t(x["text"])}</div>' for x in v["steps"])+"</div>"
        if k in("carbon","vega"):
            if k=="carbon": s.credits["carbon"]="Carbon Charts, IBM, Apache-2.0"
            else: s.credits["vega"]="Vega-Lite, UW Interactive Data Lab, BSD-3-Clause"
            i=len(s.charts); c=dict(v)
            if k=="vega" and uzak_url(v["spec"]): err(f"vega uzaktan veri istiyor: {uzak_url(v['spec'])} (veriyi values olarak yaz)")
            if k=="vega":
                def sub(o):
                    if isinstance(o,dict):
                        if "$atlas" in o:
                            s.credits["atlas"]="Natural Earth / world-atlas"; return {"values":json.loads((NM/"world-atlas"/f"{o['$atlas']}.json").read_text(encoding="utf-8")),"format":o.get("format",{"type":"topojson","feature":"countries"})}
                        return {q:sub(w) for q,w in o.items()}
                    return [sub(w) for w in o] if isinstance(o,list) else o
                c["spec"]=sub(v["spec"])
            s.charts.append(c); return f'<div class="chart" id="ch{i}" role="img" aria-label="{html.escape(alt,quote=True)}" style="height:{v.get("mm",68)}mm"></div>'
        if k=="image":
            p=(s.base/v["src"]).resolve()
            if not p.is_file(): err(f"görsel dosyası yok: {v['src']}"); return ""
            if not v.get("credit"): err(f"görsel künyesi (credit: yazar, lisans, kaynak) yok: {v['src']}")
            else: s.credits["img:"+v["src"]]=v["credit"]
            mt={".png":"png",".jpg":"jpeg",".jpeg":"jpeg",".webp":"webp",".svg":"svg+xml"}.get(p.suffix.lower(),"png")
            return f'<img alt="{html.escape(alt,quote=True)}" src="data:image/{mt};base64,{base64.b64encode(p.read_bytes()).decode()}">'
        if k=="svg":
            x=v["svg"]
            if UZAK.search(x): err("svg içinde betik/dış bağlantı olamaz")
            x=re.sub(r"\{(a|b|g)(\d+)\}",lambda m:s.th.get(m[1]+m[2],"#161616"),x)
            return x.replace("<svg",f'<svg class="fig" role="img" aria-label="{html.escape(alt,quote=True)}"',1)
        if k=="openmoji":
            return '<div style="display:flex;gap:6mm">'+"".join(f'<div style="width:{v.get("mm",26)}mm">{s.moji(h)}</div>' for h in v["codes"])+"</div>"
        return figures.render(v,s.th,alt)
    def figure(s, v, numbered=True):
        cap=""
        if numbered and v.get("caption"): s.nfig+=1; cap=f'<div class="cap"><b>{s.l["fig"]} {s.nfig}.</b> {s.t(v["caption"])}</div>'
        elif v.get("caption"): cap=f'<div class="cap">{s.t(v["caption"])}</div>'
        if v["kind"]=="carbon": op,bs=mcp_secenek(v); v={**v,"options":op,"title":v.get("title") or bs}
        ttl=f'<div class="ttl">{s.t(v["title"])}</div>' if v.get("title") else ""
        return f'<div class="figure">{ttl}{s.visual(v)}{cap}</div>'
    def row(s, cls, rail, main): return f'<div class="row {cls}"><div class="rail">{rail}</div><div class="main">{main}</div></div>'
    def steps(s, st, blanks=False):
        o=[]
        for x in st:
            if isinstance(x,str): x={"do":x}
            o.append(f'<div class="step{"" if x.get("why") else " nowhy"}"><div>{s.t(x["do"])}</div>'+(f'<div class="why">{s.t(x["why"])}</div>' if x.get("why") else "")+"</div>")
        return '<div class="steps">'+"".join(o)+"</div>"
    def space(s, sp):
        k,mm=sp.get("type","lines"),sp.get("mm",24); w=100*2.83465; h=mm*2.83465; o=[]; W=sp.get("w",170)*2.83465
        g=5*2.83465 if k=="grid" else 8*2.83465
        if k=="blank": return f'<div style="height:{mm}mm"></div>'
        n=int(h/g+1e-6)
        for i in range(0 if k=="grid" else 1,n+1): o.append(f"M0 {i*g:.2f}H{W:.1f}")
        if k=="grid": 
            for i in range(int(W/g)+1): o.append(f"M{i*g:.2f} 0V{n*g:.2f}")
        return f'<svg class="space" viewBox="0 -.4 {W:.1f} {n*g+.8:.2f}" aria-hidden="true"><path d="{"".join(o)}" stroke="#c6c6c6" stroke-width=".6" fill="none"/></svg>'
    # ---- bloklar
    def block(s, b, where):
        try: return s._block(b,where)
        except KeyError as e: err(f"{where} ({b.get('type','type yok')}): eksik alan {e}")
        except (ValueError,TypeError,IndexError,AttributeError,ZeroDivisionError) as e: err(f"{where} ({b.get('type','?')}): {e}")
        return ""
    def _block(s, b, where):
        k=b["type"]; l=s.l; s.ck(b,where); lab=b.get("label"); ic=s.icon(b); flw=" follow" if b.get("follow") else ""
        if k=="text": return s.row(flw,ic+(s.t(lab) if lab else ""),(f"<h3>{s.t(b['title'])}</h3>" if b.get("title") else "")+s.ps(b["text"]))
        if k=="list": return s.row("keep"+flw,ic+(s.t(lab) if lab else ""),(f"<h3>{s.t(b['title'])}</h3>" if b.get("title") else "")+'<ul class="b">'+"".join(f"<li>{s.t(x)}</li>" for x in b["items"])+"</ul>")
        if k=="terms": return s.row("terms"+flw,ic+s.t(lab or l["terms"]),"<dl>"+"".join(f"<div><dt>{s.t(x['term'])}</dt><dd>{s.t(x['def'])}</dd></div>" for x in b["items"])+"</dl>")
        if k=="rule": return s.row("rule"+flw,ic+s.t(lab or l["rule"]),(f"<h3>{s.t(b['title'])}</h3>" if b.get("title") else "")+(f'<div class="f">{s.t(b["formula"])}</div>' if b.get("formula") else "")+(s.ps(b["text"]) if b.get("text") else ""))
        if k=="figure": return s.row(flw,ic+(s.t(lab) if lab else ""),s.figure(b["visual"]))
        if k in("example","guided"):
            if k=="example":
                s.nex+=1; r=f"{l['ex']} {s.nex}"
                if not b.get("answer"): err(f"{where}: çözümlü örnekte answer yok")
                else: s.key(b,b["answer"],where)
                if not any(isinstance(x,dict) and x.get("why") for x in b["steps"]): warn(f"{where}: adımların 'why' gerekçesi yok")
            else: r=l["guided"]
            m=f'<div class="q">{s.t(b["problem"])}</div>'
            if b.get("visual"): m+=s.figure(b["visual"],False)+'<div style="height:3mm"></div>'
            m+=s.steps(b["steps"])
            if k=="example": m+=f'<div class="ans"><b>{l["answer"]}</b><span class="v">{s.t(b["answer"])}</span></div>'
            else:
                if "[[" not in json.dumps(b["steps"]): err(f"{where}: guided bloğunda [[boşluk]] yok")
                s.sols.append((l["guided"],s.guided_sol(b)))
            if b.get("verify"): m+=f'<p class="verify"><b>{l["verify"]}:</b> {s.t(b["verify"])}</p>'
            return s.row(("ex whole" if len(b["steps"])<=6 else "ex")+flw,ic+r+(f"<small>{s.t(b['title'])}</small>" if b.get("title") else ""),m)
        if k=="mistake":
            X='<svg class="m" viewBox="0 0 16 16"><path d="M3 3L13 13M13 3L3 13" stroke="#a2191f" stroke-width="2.4"/></svg>'; V='<svg class="m" viewBox="0 0 16 16"><path d="M2 8.5L6.5 13L14 4" stroke="#0e6027" stroke-width="2.4" fill="none"/></svg>'
            return s.row("mis"+flw,ic+s.t(lab or l["mistake"]),f'<div class="two"><div class="x"><div class="h">{X}{l["wrong"]}</div>{s.ps(b["wrong"])}</div><div class="v"><div class="h">{V}{l["right"]}</div>{s.ps(b["right"])}</div></div>'+(f'<p class="because">{s.t(b["because"])}</p>' if b.get("because") else ""))
        if k=="tip": return s.row("tip"+flw,ic+s.t(lab or l["tip"]),s.ps(b["text"]))
        if k=="compare":
            return s.row("compare"+flw,ic+s.t(lab or l["compare"]),'<div class="two">'+"".join(f'<div><h3>{s.t(x["title"])}</h3><ul class="b">'+"".join(f"<li>{s.t(i)}</li>" for i in x["items"])+"</ul></div>" for x in b["sides"])+"</div>")
        if k=="exercises": return s.exercises(b,where)
        if k=="pagebreak": return '<div class="np"></div>'
        err(f"{where}: bilinmeyen blok türü {k}"); return ""
    def guided_sol(s,b):
        full=[re.sub(r"\[\[(.*?)\]\]",r"**\1**",x["do"] if isinstance(x,dict) else x) for x in b["steps"]]
        if re.search(r"\[\[\s*\]\]",json.dumps(b["steps"])): err("guided: boşluğun içine doğru değeri yaz: [[42]]")
        return s.ps(full)+(f'<p class="v">{s.l["answer"]}: {s.t(b["answer"])}</p>' if b.get("answer") else "")
    def exercises(s,b,where):
        cols=b.get("columns",2)==2; o=[]
        for j,x in enumerate(b["items"]):
            s.nq+=1; w=f"{where} alıştırma {s.nq}"; s.ck(x,w); lv=x.get("level",1)
            if lv not in (1,2,3): err(f"{w}: level 1, 2 ya da 3 olmalı ({lv})"); lv=1
            full=x.get("full") or not cols
            m='<div class="lv">'+"".join(f'<i class="{"on" if i<lv else ""}"></i>' for i in range(3))+f'<span>{s.l["lv"][lv-1]}</span></div>'
            m+=f'<div>{s.t(x["q"])}</div>'
            if x.get("visual"): m+=s.figure(x["visual"],False)
            ans=x.get("answer")
            if x.get("options"):
                op=x["options"]; ci=x.get("correct")
                if type(ci) is not int or not 0<=ci<len(op): err(f"{w}: correct dizini geçersiz"); ci=0
                if len(set(map(str,op)))!=len(op): err(f"{w}: yinelenen seçenek")
                oc=x.get("optcols") or (4 if full and max(len(re.sub(r'[\\${}]','',q)) for q in op)<16 else 2 if max(len(q) for q in op)<(60 if full else 18) else 1)
                m+=f'<ul class="opts" style="--oc:{oc}">'+"".join(f'<li><b>{"ABCDE"[i]}</b><span>{s.t(q)}</span></li>' for i,q in enumerate(op))+"</ul>"
                ans=f'{"ABCDE"[ci]}) {op[ci]}'
            elif x.get("space",True):
                sp=dict(x["space"]) if isinstance(x.get("space"),dict) else {"type":"lines","mm":24}
                sp.setdefault("w",171 if full else 76); m+=s.space(sp)
            if not x.get("solution"): err(f"{w}: çözüm (solution) yok")
            if not ans: err(f"{w}: answer yok")
            else: s.key(x,op[ci] if x.get("options") else ans,w)
            s.sols.append((str(s.nq),s.ps(x.get("solution") or "")+f'<p class="v">{s.l["answer"]}: {s.t(ans or "")}</p>'))
            o.append(f'<div class="item{" full" if full else ""}"><div class="n">{s.nq}</div><div>{m}</div></div>')
        hd=f'<div class="row keep" style="break-after:avoid"><div class="rail">{s.icon(b)}{s.t(b.get("label") or (s.l["drill"] if s.nq==len(b["items"]) else ""))}</div><div class="main">'+(f"<h3>{s.t(b['title'])}</h3>" if b.get("title") else "")+(s.ps(b["intro"]) if b.get("intro") else "")+"</div></div>"
        return hd+f'<div class="drill{" cols" if cols else ""}">'+"".join(o)+"</div>"
    # ---- belge
    def doc(s, eco, solutions):
        m=s.d["meta"]; l=s.l; body=[]
        hero=m.get("hero") or {}
        if hero.get("figure"): hh=f'<div class="hero wide">{s.visual(hero["figure"])}</div>'
        elif hero.get("openmoji"): hh=f'<div class="hero">{s.moji(hero["openmoji"])}</div>'
        else: hh=f'<div class="hero pic">{s.pictogram(hero.get("pictogram","education"))}</div>'
        for i,sec in enumerate(s.d["sections"],1):
            h=s.row("sec"+(" np" if sec.get("newPage") and i>1 else ""),str(i),f"<h2>{s.t(sec['title'])}</h2>"+(f'<p class="intro">{s.t(sec["intro"])}</p>' if sec.get("intro") else ""))
            if not sec.get("facts") and not s.d.get("unsourced"): err(f"bölüm {i}: facts (kaynaklı olgu) yok; kaynaksız çalışılıyorsa kökte \"unsourced\": \"neden\" yaz")
            for f in sec.get("facts",[]):
                if not f.get("ref"): err(f"bölüm {i}: olgu kaynaksız: {f.get('text','')[:50]}")
                elif not REF.fullmatch(str(f["ref"])): err(f"bölüm {i}: ref biçimi geçersiz: {f['ref']!r} (pasaj:… | kitap:<belge>:<sayfa> | oer:… | https://… | kullanici:<belge adı>)")
            body.append(h+"".join(s.block(b,f"bölüm {i} blok {j}") for j,b in enumerate(sec["blocks"],1)))
        if s.d.get("summary"): body.append(s.row("keep",s.l["sum"],'<ul class="b">'+"".join(f"<li>{s.t(x)}</li>" for x in s.d["summary"])+"</ul>"))
        if s.d.get("selfcheck"):
            body.append(s.row("keep",l["self"],'<table class="self"><tr><th></th>'+"".join(f"<th>{x}</th>" for x in l["selfh"])+"</tr>"+"".join(f"<tr><td>{s.t(x)}</td>"+"<td><i></i></td>"*3+"</tr>" for x in s.d["selfcheck"])+"</table>"))
        src=""
        cr=list(s.credits.values())+["IBM Plex, OFL-1.1","KaTeX, MIT"]
        if s.d.get("unsourced"): src=f"<p>{s.t(s.d['unsourced'])}</p>"
        src+="".join(f"<p>{s.t(x)}</p>" for x in s.d.get("sources",[]))
        if not src: err("sources boş")
        srcrow=s.row("keep src",l["src"],f'{src}<h3>{l["vis"]}</h3><p>{" · ".join(html.escape(x) for x in cr)}</p>')
        if solutions and s.sols:
            body.append(s.row("sec np","",f"<h2>{l['sol']}</h2><p class='intro'>{l['solintro']}</p>")+'<div class="sols">'+"".join(f'<div class="sol"{"" if n.isdigit() else " style=\"grid-template-columns:1fr\""}><div class="n">{html.escape(n)}</div><div>{x}</div></div>' for n,x in s.sols)+"</div>")
        body.append(srcrow)
        fs=46 if len(m["title"])<=26 else 38 if len(m["title"])<=48 else 31
        facts=[(l["grade"],m.get("grade")),(l["time"],f'{m["minutes"]} {l["min"]}' if m.get("minutes") else None),(l["out"],", ".join(m.get("outcomes",[]))),(l["ex"],s.nex),(l["drill"],s.nq)]
        cover=(f'<section class="cover"><div class="cover-top"><div class="cover-meta"><span>{s.t(m["subject"])}</span><span>{s.t(m.get("grade",""))}</span>'+(f'<span>{s.t(m["unit"])}</span>' if m.get("unit") else "")+f'</div>{hh}<h1 style="font-size:{fs}pt">{s.t(m["title"])}</h1><p class="lede">{s.t(m.get("subtitle",""))}</p></div>'
          f'<div class="cover-bottom"><div><h2>{l["goals"]}</h2><ul class="goals">'+"".join(f"<li><b>{i}</b><span>{s.t(g)}</span></li>" for i,g in enumerate(m["goals"],1))+'</ul></div><dl class="facts">'+"".join(f"<dt>{a}</dt><dd>{s.t(b)}</dd>" for a,b in facts if b)+f'</dl><div class="who"><span>{l["name"]}</span><span>{l["cls"]}</span><span>{l["date"]}</span></div></div></section>')
        U=lambda p:(NM/p).as_uri()
        ff="".join(f'@font-face{{font-family:"IBM Plex {f}";font-weight:{w};font-style:{st};src:url("{U(f"@ibm/plex-{f.lower()}/fonts/complete/woff2/IBMPlex{f}-{n}.woff2")}")}}' for f,w,st,n in [("Sans",300,"normal","Light"),("Sans",400,"normal","Regular"),("Sans",400,"italic","Italic"),("Sans",500,"normal","Medium"),("Sans",600,"normal","SemiBold"),("Sans",600,"italic","SemiBoldItalic")])
        foot=html.unescape(re.sub("<.*?>","",f'{m["subject"]}  ·  {m["title"]}')).replace('"',"”"); foot=re.sub(r"[<>\\\n]","",foot)
        vars_=":root{"+"".join(f"--{k}:{v};" for k,v in s.th.items() if k[0]in"ab" and k[1:].isdigit())+f'--foot:"{foot}"}}'
        js=json.dumps(dict(charts=s.charts,pal=s.pal,th=s.th,comma=s.th["comma"],lang=s.lang),ensure_ascii=False).replace("</","<\\/")
        has={c["kind"] for c in s.charts}
        lib="".join(f'<script src="{U(p)}"></script>' for p in ["katex/dist/katex.min.js"]+(["@carbon/charts/dist/umd/bundle.umd.js"] if "carbon" in has else [])+(["vega/build/vega.min.js","vega-lite/build/vega-lite.min.js"] if "vega" in has else []))
        css="".join(f'<link rel="stylesheet" href="{U(p)}">' for p in ["katex/dist/katex.min.css"]+(["@carbon/charts/dist/styles.min.css"] if "carbon" in has else []))
        return f'<!doctype html><html lang="{s.lang}"><head><meta charset="utf-8"><title>{html.escape(m["title"])}</title>{css}<style>{ff}{vars_}{(SK/"assets/print.css").read_text(encoding="utf-8")}</style></head><body class="{"eco" if eco else ""}">{cover}{"".join(body)}{lib}<script>const D={js};{(SK/"assets/render.js").read_text(encoding="utf-8")}</script></body></html>'

def main():
    ap=argparse.ArgumentParser(); ap.add_argument("foy"); ap.add_argument("-o","--out"); ap.add_argument("--eco",action="store_true"); ap.add_argument("--no-solutions",action="store_true"); ap.add_argument("--lint-only",action="store_true"); ap.add_argument("--keep-html",action="store_true"); a=ap.parse_args()
    if not ortam.HAZIR.exists(): sys.exit("Önce scripts/setup.sh çalıştır")
    fp=Path(a.foy).resolve()
    try: d=json.loads(fp.read_text(encoding="utf-8"))
    except OSError as e: sys.exit(f"foy.json okunamadı: {e}")
    except json.JSONDecodeError as e: sys.exit(f"JSON hatası: {e}")
    b=B(d,fp.parent)
    try: page=b.doc(a.eco,not a.no_solutions)
    except KeyError as e: sys.exit(f"eksik alan: {e}")
    for w in warns: print("UYARI",w)
    if errs: print("\n".join("HATA "+e for e in errs)); sys.exit(1)
    print(f"içerik tamam: {b.nex} çözümlü örnek, {b.nq} alıştırma, {len(b.sols)} çözüm, {b.checks} hesap doğrulandı")
    if a.lint_only: return
    out=Path(a.out or fp.with_suffix(".pdf")).resolve(); h=out.with_suffix(".html"); h.write_text(page,encoding="utf-8")
    from playwright.sync_api import sync_playwright
    with sync_playwright() as p:
        br=ortam.baslat(p)
        pg=br.new_page(viewport={"width":794,"height":1123}); log=[]
        def yol(r):
            u=r.request.url
            if u.startswith(("file:","data:","blob:")): r.continue_()
            else: log.append(f"ağ isteği engellendi: {u[:120]}"); r.abort()
        pg.route("**/*",yol)
        pg.on("pageerror",lambda e:log.append(str(e))); pg.emulate_media(media="print"); pg.goto(h.as_uri())
        pg.wait_for_function("window.READY===true",timeout=60000); r=pg.evaluate("window.REPORT")
        pg.pdf(path=str(out),prefer_css_page_size=True,print_background=True,tagged=True,outline=True); br.close()
    if not a.keep_html: h.unlink()
    bad=log+r
    for x in bad: print("HATA",x)
    sys.exit(subprocess.call([sys.executable,str(Path(__file__).with_name("check.py")),str(out)]) or (1 if bad else 0))
if __name__=="__main__": main()
