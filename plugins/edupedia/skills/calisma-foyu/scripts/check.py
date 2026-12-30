#!/usr/bin/env python3
"""PDF son denetimi + sayfa önizlemeleri: check.py dosya.pdf"""
import sys
from pathlib import Path
import ortam  # noqa: F401  (beceriye özel paket yolu)
import pypdfium2 as pdfium
from pypdf import PdfReader
p=Path(sys.argv[1]); r=PdfReader(p); bad=0
for i,pg in enumerate(r.pages,1):
    w,h=(float(x)*25.4/72 for x in (pg.mediabox.width,pg.mediabox.height))
    if abs(w-210)>.6 or abs(h-297)>.6: print(f"HATA sayfa {i} A4 değil: {w:.1f}x{h:.1f} mm"); bad=1
fonts=set()
for pg in r.pages:
    for f in (pg.get("/Resources",{}).get("/Font") or {}).values(): fonts.add(str(f.get_object().get("/BaseFont")))
if not any("Plex" in f for f in fonts): print("HATA IBM Plex gömülmemiş"); bad=1
d=pdfium.PdfDocument(p); out=p.parent/(p.stem+"-onizleme"); out.mkdir(exist_ok=True)
for x in out.glob("*.png"): x.unlink()
for i,pg in enumerate(d,1):
    im=pg.render(scale=1.5).to_pil().convert("RGB"); im.save(out/f"s{i:02}.png")
    if i==1: continue
    g=im.convert("L"); w,h=g.size; body=g.crop((0,0,w,int(h*.93))).point(lambda v:255 if v<245 else 0).getbbox()
    fill=(body[3]/(h*.93)) if body else 0
    if fill<.02: print(f"HATA sayfa {i} boş"); bad=1
    elif fill<.7 and i<len(d): print(f"UYARI sayfa {i} yalnız %{fill*100:.0f} dolu: blok sırasını değiştir, newPage kaldır ya da içerik ekle")
print(f"PDF: {len(d)} sayfa A4, {p.stat().st_size//1024} KB, önizleme: {out}"); sys.exit(bad)
