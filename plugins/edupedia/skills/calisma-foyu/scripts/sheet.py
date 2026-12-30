#!/usr/bin/env python3
"""Önizleme sayfalarını tek görselde birleştirir (gözle denetim için): sheet.py <onizleme-klasörü> [ilk son]"""
import sys
from pathlib import Path
import ortam  # noqa: F401  (beceriye özel paket yolu)
from PIL import Image
d=Path(sys.argv[1]); f=sorted(d.glob("s*.png")); a,b=(int(sys.argv[2]),int(sys.argv[3])) if len(sys.argv)>3 else (1,len(f)); f=f[a-1:b]
if not f: sys.exit(f"önizleme sayfası yok: {d}")
im=[Image.open(x) for x in f]; w,h=im[0].size; n=min(3,len(im)); r=-(-len(im)//n); S=Image.new("RGB",(n*(w+16),r*(h+16)),"#777")
for i,x in enumerate(im): S.paste(x,((i%n)*(w+16)+8,(i//n)*(h+16)+8))
o=d/f"sheet-{a}-{b}.jpg"; S.save(o,quality=85); print(o)
