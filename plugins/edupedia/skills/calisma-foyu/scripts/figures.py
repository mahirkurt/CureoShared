"""Yerleşik eğitim figürleri -> SVG. viewBox birimi = punto; genişlik ana sütun (420pt ≈ 148mm)."""
import ast, math, operator
from html import escape
W = 420

_ops = {ast.Add:operator.add, ast.Sub:operator.sub, ast.Mult:operator.mul, ast.Div:operator.truediv,
        ast.Pow:operator.pow, ast.Mod:operator.mod, ast.USub:operator.neg, ast.UAdd:operator.pos}
_cmp = {ast.Eq:lambda a,b: abs(a-b) < 1e-9*max(1,abs(a),abs(b)), ast.NotEq:lambda a,b: abs(a-b) > 1e-9*max(1,abs(a),abs(b)),
        ast.Lt:operator.lt, ast.Gt:operator.gt, ast.LtE:operator.le, ast.GtE:operator.ge}
_fn = {k:getattr(math,k) for k in ("sin","cos","tan","sqrt","log","log10","exp","floor","ceil","factorial","gcd","radians","degrees","asin","acos","atan")}
_fn.update(abs=abs, round=round, min=min, max=max)
_const = {"pi":math.pi, "e":math.e}

def calc(expr, **names):
    """Yalnız aritmetik/karşılaştırma değerlendirir (eval kullanılmaz)."""
    def ev(n):
        if isinstance(n, ast.Expression): return ev(n.body)
        if isinstance(n, ast.Constant) and isinstance(n.value,(int,float)): return n.value
        if isinstance(n, ast.BinOp) and type(n.op) in _ops:
            a, b = ev(n.left), ev(n.right)
            if isinstance(n.op, ast.Pow) and abs(b) > 200: raise ValueError("üs çok büyük")
            return _ops[type(n.op)](a, b)
        if isinstance(n, ast.UnaryOp) and type(n.op) in _ops: return _ops[type(n.op)](ev(n.operand))
        if isinstance(n, ast.Name):
            if n.id in names: return names[n.id]
            if n.id in _const: return _const[n.id]
        if isinstance(n, ast.Call) and isinstance(n.func, ast.Name) and n.func.id in _fn: return _fn[n.func.id](*map(ev,n.args))
        if isinstance(n, ast.BoolOp):
            v=[ev(x) for x in n.values]; return all(v) if isinstance(n.op, ast.And) else any(v)
        if isinstance(n, ast.Compare):
            l = ev(n.left)
            for o, r in zip(n.ops, n.comparators):
                r = ev(r)
                if not _cmp[type(o)](l, r): return False
                l = r
            return True
        raise ValueError(f"desteklenmeyen ifade: {expr}")
    return ev(ast.parse(expr, mode="eval"))

def sides(expr):
    """Karşılaştırmanın iki yanındaki değerler ("16*12==192" -> [192, 192])."""
    out=[]
    for n in ast.walk(ast.parse(expr, mode="eval")):
        if isinstance(n, ast.Compare): out+=[float(calc(ast.unparse(x))) for x in (n.left,*n.comparators)]
    return out

class Fig:
    def __init__(s, th): s.t = th; s.o = []
    def num(s, v):
        if isinstance(v, str): return v
        r = f"{v:.4f}".rstrip("0").rstrip(".") if isinstance(v, float) else str(v)
        r = r.replace("-", "−")
        return r.replace(".", ",") if s.t["comma"] else r
    def line(s,x1,y1,x2,y2,col=None,w=1,dash=None,arrow=False):
        s.o.append(f'<line x1="{x1:.2f}" y1="{y1:.2f}" x2="{x2:.2f}" y2="{y2:.2f}" stroke="{col or s.t["ink"]}" stroke-width="{w}"'
                   +(f' stroke-dasharray="{dash}"' if dash else '')+(' marker-end="url(#ah)"' if arrow else '')+'/>')
    def text(s,x,y,t,size=9,col=None,anchor="middle",weight=400):
        s.o.append(f'<text x="{x:.2f}" y="{y:.2f}" font-size="{size}" fill="{col or s.t["ink"]}" text-anchor="{anchor}" font-weight="{weight}">{escape(s.num(t))}</text>')
    def rect(s,x,y,w,h,fill,stroke=None):
        s.o.append(f'<rect x="{x:.2f}" y="{y:.2f}" width="{w:.2f}" height="{h:.2f}" fill="{fill}"'+(f' stroke="{stroke}" stroke-width="1"' if stroke else '')+'/>')
    def dot(s,x,y,r=3,fill=None,ring=False):
        f = fill or s.t["a60"]
        s.o.append(f'<circle cx="{x:.2f}" cy="{y:.2f}" r="{r}" fill="{"#fff" if ring else f}" stroke="{f}" stroke-width="1.5"/>')
    def path(s,d,col=None,w=1.5,fill="none",dash=None,arrow=False):
        s.o.append(f'<path d="{d}" stroke="{col or s.t["a60"]}" stroke-width="{w}" fill="{fill}"'+(f' stroke-dasharray="{dash}"' if dash else '')
                   +(' marker-end="url(#aa)"' if arrow else '')+'/>')
    def out(s,h,alt,w=W):
        defs=''.join(f'<marker id="{i}" viewBox="0 0 8 8" refX="7" refY="4" markerWidth="6" markerHeight="6" orient="auto-start-reverse"><path d="M0 0L8 4L0 8z" fill="{c}"/></marker>'
                     for i,c in (("ah",s.t["ink"]),("aa",s.t["a60"]),("ab",s.t["b60"])))
        return f'<svg class="fig" viewBox="0 0 {w} {h:.1f}" style="width:{w/W*100:.2f}%" role="img" aria-label="{escape(alt,quote=True)}"><defs>{defs}</defs>{"".join(s.o)}</svg>'

def steps(a,b,st):
    n=round((b-a)/st); return [a+i*st for i in range(n+1)]
def clean(v): return int(round(v)) if abs(v-round(v))<1e-9 else round(v,6)

def numberline(f,d):
    a,b,st=d["min"],d["max"],d.get("step",1); X=lambda v:24+(v-a)/(b-a)*(W-48); top=58 if d.get("arcs") else 26
    for r in d.get("ranges",[]):
        f.rect(X(r["from"]),top-4,X(r["to"])-X(r["from"]),8,f.t["a20"])
    f.line(8,top,W-8,top,w=1.2,arrow=True)
    for v in steps(a,b,st):
        f.line(X(v),top-4,X(v),top+4); f.text(X(v),top+17,clean(v))
    for k in d.get("arcs",[]):
        x1,x2=X(k["from"]),X(k["to"]); h=min(18,abs(x2-x1)/3)
        f.path(f"M{x1:.1f} {top-5}Q{(x1+x2)/2:.1f} {top-5-2*h:.1f} {x2:.1f} {top-5}",arrow=True)
        if k.get("label"): f.text((x1+x2)/2,top-9-h,k["label"],col=f.t["a70"],weight=600)
    for p in d.get("points",[]):
        f.dot(X(p["x"]),top,4,ring=p.get("open",False))
        if p.get("label"): f.text(X(p["x"]),top-10,p["label"],col=f.t["a70"],weight=600)
    return top+24

def doubleline(f,d):
    """Çift sayı doğrusu: pairs=[[üst,alt],...]; hl = vurgulanan sütunlar; links = üstte/altta çarpan okları"""
    P=d["pairs"]; n=len(P); pos=d.get("pos")
    L=100; mx=max(pos) if pos else n-1
    X=[L+((pos[i] if pos else i)/mx)*(W-L-30) for i in range(n)]
    lk=d.get("links",[]); y1=48 if lk else 26; y2=y1+42
    for (y,lab,col) in ((y1,d["top"],f.t["a70"]),(y2,d["bottom"],f.t["b60"])):
        f.line(L-8,y,W-8,y,col=col,w=1.6); f.text(0,y+3,lab,anchor="start",col=col,weight=600)
    hl=d.get("hl",[])
    for i,(u,v) in enumerate(P):
        on=i in hl
        f.line(X[i],y1,X[i],y2,col=f.t["g50"] if on else f.t["g30"],w=1,dash=None if on else "2 2")
        f.dot(X[i],y1,3,f.t["a70"]); f.dot(X[i],y2,3,f.t["b60"])
        w=600 if on else 400
        f.text(X[i],y1-8,u,weight=w,size=10); f.text(X[i],y2+15,v,weight=w,size=10)
    for k in lk:
        i,j=k["from"],k["to"]; m=(X[i]+X[j])/2
        f.path(f"M{X[i]:.1f} {y1-20}Q{m:.1f} {y1-38} {X[j]:.1f} {y1-20}",arrow=True); f.text(m,y1-34,k["label"],col=f.t["a70"],weight=600)
        f.o.append(f'<path d="M{X[i]:.1f} {y2+20}Q{m:.1f} {y2+38} {X[j]:.1f} {y2+20}" stroke="{f.t["b60"]}" stroke-width="1.5" fill="none" marker-end="url(#ab)"/>')
        f.text(m,y2+41,k["label"],col=f.t["b60"],weight=600)
    return y2+(48 if lk else 22)

def tape(f,d):
    """Şerit modeli: rows=[{label, parts, filled, text:[...] , total}]"""
    y=4; L=92 if any(r.get("label") for r in d["rows"]) else 0
    unit=d.get("unit"); mx=max(r["parts"] for r in d["rows"]); full=W-L-(70 if any(r.get("total") for r in d["rows"]) else 2)
    for i,r in enumerate(d["rows"]):
        tw=full*(r["parts"]/mx) if unit=="same" else full
        w=tw/r["parts"]; fl=r.get("filled",0); bar=(f.t["a60"],f.t["b60"])[r.get("tone",i%2 if unit=="same" else 0)]
        if r.get("label"): f.text(0,y+17,r["label"],anchor="start",weight=600)
        for k in range(r["parts"]):
            on=k<fl; f.rect(L+k*w,y,w,26,bar if on else "#fff",f.t["g70"] if not on else "#fff")
            tx=(r.get("text") or [None]*r["parts"])[k] if k<len(r.get("text") or [None]*r["parts"]) else None
            if tx: f.text(L+(k+.5)*w,y+16.5,tx,col="#fff" if on else f.t["ink"],size=9,weight=600)
        if r.get("total"): f.text(L+tw+8,y+17,r["total"],anchor="start",weight=600)
        y+=36
    return y-6

def plane(f,d):
    """Koordinat düzlemi: x=[a,b,adım] y=[a,b,adım]; functions, points, segments, polygons"""
    xa,xb,xs=d["x"]; ya,yb,ys=d["y"]; w=d.get("width",258); h=d.get("height",200)
    l,t=44,22; X=lambda v:l+(v-xa)/(xb-xa)*w; Y=lambda v:t+(yb-v)/(yb-ya)*h
    cols=[f.t["a60"],f.t["b60"],f.t["a80"]]
    for v in steps(xa,xb,xs): f.line(X(v),t,X(v),t+h,col=f.t["g20"],w=.6)
    for v in steps(ya,yb,ys): f.line(l,Y(v),l+w,Y(v),col=f.t["g20"],w=.6)
    x0=min(max(0,xa),xb); y0=min(max(0,ya),yb)
    for p in d.get("polygons",[]):
        f.path("M"+"L".join(f"{X(x):.1f} {Y(y):.1f}" for x,y in p["points"])+"Z",col=f.t["a60"],fill=f.t["a10"])
    f.line(l,Y(y0),l+w+10,Y(y0),w=1.1,arrow=True); f.line(X(x0),t+h,X(x0),t-10,w=1.1,arrow=True)
    xl=d.get("xticks"); 
    for v in steps(xa,xb,xs):
        if clean(v)==0 and xa<0: continue
        f.text(X(v),Y(y0)+12,(xl or {}).get(str(clean(v)),clean(v)),size=8,col=f.t["g70"])
    for v in steps(ya,yb,ys):
        if clean(v)==0: continue
        f.text(X(x0)-5,Y(v)+3,clean(v),size=8,col=f.t["g70"],anchor="end")
    f.text(l+w+14,Y(y0)+3,d.get("xlabel","x"),anchor="start",weight=600,size=8.5)
    f.text(X(x0)+6,t-7,d.get("ylabel","y"),anchor="start",weight=600,size=8.5)
    ly=t+28
    for i,g in enumerate(d.get("functions",[])):
        a,b=g.get("domain",[xa,xb]); seg=[]; run=[]
        for k in range(241):
            x=a+(b-a)*k/240
            try: y=calc(g["expr"],x=x)
            except (ValueError,ZeroDivisionError,OverflowError): y=None
            if y is None or isinstance(y,complex) or y<ya-1e-9 or y>yb+1e-9:
                if len(run)>1: seg.append(run)
                run=[]
            else: run.append(f"{X(x):.2f} {Y(y):.2f}")
        if len(run)>1: seg.append(run)
        for r in seg: f.path("M"+"L".join(r),col=cols[i%3],w=2,dash=g.get("dash"))
        if g.get("label"):
            f.line(l+w+14,ly-3,l+w+30,ly-3,col=cols[i%3],w=2,dash=g.get("dash")); f.text(l+w+34,ly,g["label"],anchor="start",size=8.5); ly+=15
    for s in d.get("segments",[]): f.line(X(s["from"][0]),Y(s["from"][1]),X(s["to"][0]),Y(s["to"][1]),col=f.t["g60"],w=1.2,dash=s.get("dash","3 2"))
    for p in d.get("points",[]):
        f.dot(X(p["x"]),Y(p["y"]),3.2,cols[p.get("tone",0)],p.get("open",False))
        if p.get("label"): f.text(X(p["x"])+p.get("dx",7),Y(p["y"])+p.get("dy",-6),p["label"],anchor=p.get("anchor","start"),weight=600,size=8.5)
    return t+h+20

def geometry(f,d):
    """Serbest geometri: points={A:[x,y]} (y yukarı), segments, polygons, circles, angles, labels"""
    P=d["points"]; ext=[tuple(v) for v in P.values()]
    for c in d.get("circles",[]):
        x,y=P[c["center"]]; r=c["r"]; ext+=[(x-r,y-r),(x+r,y+r)]
    x0,x1=min(e[0] for e in ext),max(e[0] for e in ext); y0,y1=min(e[1] for e in ext),max(e[1] for e in ext)
    pad=26; w=d.get("width",220); k=min((w-2*pad)/((x1-x0) or 1),(d.get("height",190)-2*pad)/((y1-y0) or 1)); w=(x1-x0)*k+2*pad; h=(y1-y0)*k+2*pad
    off=(W-w)/2; X=lambda p:off+pad+(p[0]-x0)*k; Y=lambda p:pad+(y1-p[1])*k
    cx=sum(X(p) for p in P.values())/len(P); cy=sum(Y(p) for p in P.values())/len(P)
    for g in d.get("polygons",[]): f.path("M"+"L".join(f"{X(P[n]):.1f} {Y(P[n]):.1f}" for n in g["points"])+"Z",w=0,fill=f.t["b10"] if g.get("tone") else f.t["a10"])
    for c in d.get("circles",[]):
        p=P[c["center"]]; f.o.append(f'<circle cx="{X(p):.1f}" cy="{Y(p):.1f}" r="{c["r"]*k:.1f}" fill="{f.t["a10"] if c.get("fill") else "none"}" stroke="{f.t["a60"]}" stroke-width="1.6"/>')
    for a in d.get("angles",[]):
        v,p,q=(P[n] for n in (a["at"],a["from"],a["to"])); A=[math.atan2(-(Y(z)-Y(v)),X(z)-X(v)) for z in (p,q)]
        r=a.get("r",16); pt=lambda t,r=r:(X(v)+r*math.cos(t),Y(v)-r*math.sin(t)); da=(A[1]-A[0]+math.pi)%(2*math.pi)-math.pi
        if a.get("right"):
            s=9; e1=pt(A[0],s); e2=pt(A[1],s); m=(e1[0]+e2[0]-X(v),e1[1]+e2[1]-Y(v))
            f.path(f"M{e1[0]:.1f} {e1[1]:.1f}L{m[0]:.1f} {m[1]:.1f}L{e2[0]:.1f} {e2[1]:.1f}",col=f.t["b60"],w=1.2)
        else:
            e1,e2=pt(A[0]),pt(A[1]); f.path(f"M{e1[0]:.1f} {e1[1]:.1f}A{r} {r} 0 0 {0 if da>0 else 1} {e2[0]:.1f} {e2[1]:.1f}",col=f.t["b60"],w=1.6)
        if a.get("label"):
            m=pt(A[0]+da/2,r+11); f.text(m[0],m[1]+3,a["label"],col=f.t["b60"],weight=600)
    for s in d.get("segments",[]):
        p,q=P[s["from"]],P[s["to"]]; f.line(X(p),Y(p),X(q),Y(q),col=f.t["g60"] if s.get("dash") else f.t["ink"],w=1.2 if s.get("dash") else 1.6,dash=s.get("dash"))
        if s.get("label"):
            mx,my=(X(p)+X(q))/2,(Y(p)+Y(q))/2; nx,ny=-(Y(q)-Y(p)),X(q)-X(p); L=math.hypot(nx,ny) or 1; nx/=L; ny/=L
            if (mx-cx)*nx+(my-cy)*ny<0: nx,ny=-nx,-ny
            if s.get("flip"): nx,ny=-nx,-ny
            f.text(mx+nx*13,my+ny*11+3,s["label"],weight=600)
    for n,p in P.items():
        if n in d.get("hide",[]): continue
        dx,dy=X(p)-cx,Y(p)-cy; L=math.hypot(dx,dy) or 1
        if d.get("dots",True): f.dot(X(p),Y(p),2.2,f.t["ink"])
        o=(d.get("offset") or {}).get(n); f.text(X(p)+(o[0] if o else dx/L*13),Y(p)+(o[1] if o else dy/L*12)+3,n,weight=600,size=10)
    return h

def timeline(f,d):
    E=d["events"]; n=len(E); w=(W-8)/n; y=30
    f.line(4,y,W-4,y,col=f.t["g50"],w=1.2,arrow=True)
    from textwrap import wrap
    mh=0
    for i,e in enumerate(E):
        x=4+w*i+5; f.dot(x,y,4,f.t["a60"]); f.text(x-4,y-11,e["date"],anchor="start",weight=600,size=10,col=f.t["a70"])
        ls=wrap(e["text"],max(8,int(w/4.7)),break_long_words=False)
        for k,l in enumerate(ls): f.text(x-4,y+18+k*12,l,anchor="start",size=8.5)
        mh=max(mh,len(ls))
    return y+14+mh*12

KINDS={k.__name__:k for k in (numberline,doubleline,tape,plane,geometry,timeline)}
def render(spec, th, alt):
    f=Fig(th); k=spec["kind"]
    if k not in KINDS: raise ValueError(f"bilinmeyen figür: {k} (geçerli: {', '.join(KINDS)})")
    h=KINDS[k](f,spec); return f.out(h,alt)
