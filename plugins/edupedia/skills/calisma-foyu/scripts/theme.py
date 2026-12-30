"""Carbon renk aileleri. Değerler @carbon/colors ile aynıdır (IBM Design Language)."""
C = {
 "blue":   ["#edf5ff","#d0e2ff","#a6c8ff","#78a9ff","#4589ff","#0f62fe","#0043ce","#002d9c","#001d6c","#001141"],
 "cyan":   ["#e5f6ff","#bae6ff","#82cfff","#33b1ff","#1192e8","#0072c3","#00539a","#003a6d","#012749","#061727"],
 "teal":   ["#d9fbfb","#9ef0f0","#3ddbd9","#08bdba","#009d9a","#007d79","#005d5d","#004144","#022b30","#081a1c"],
 "green":  ["#defbe6","#a7f0ba","#6fdc8c","#42be65","#24a148","#198038","#0e6027","#044317","#022d0d","#071908"],
 "purple": ["#f6f2ff","#e8daff","#d4bbff","#be95ff","#a56eff","#8a3ffc","#6929c4","#491d8b","#31135e","#1c0f30"],
 "magenta":["#fff0f7","#ffd6e8","#ffafd2","#ff7eb6","#ee5396","#d02670","#9f1853","#740937","#510224","#2a0a18"],
 "red":    ["#fff1f1","#ffd7d9","#ffb3b8","#ff8389","#fa4d56","#da1e28","#a2191f","#750e13","#520408","#2d0709"],
 "orange": ["#fff2e8","#ffd9be","#ffb784","#ff832b","#eb6200","#ba4e00","#8a3800","#5e2900","#3e1a00","#231000"],
 "gray":   ["#f4f4f4","#e0e0e0","#c6c6c6","#a8a8a8","#8d8d8d","#6f6f6f","#525252","#393939","#262626","#161616"],
}
def c(family, grade): return C[family][grade // 10 - 1]

# Ders -> (vurgu, eşlik). Eşlik yalnız figürlerde ikinci niceliği ayırır; sayfa süsü değildir.
SUBJECTS = {
 "matematik": ("blue","magenta"), "geometri": ("blue","magenta"),
 "fen": ("teal","purple"), "biyoloji": ("green","purple"), "kimya": ("teal","magenta"), "fizik": ("purple","teal"),
 "türkçe": ("magenta","cyan"), "edebiyat": ("magenta","cyan"),
 "sosyal": ("orange","cyan"), "tarih": ("orange","cyan"), "coğrafya": ("cyan","orange"), "inkılap": ("orange","cyan"),
 "ingilizce": ("purple","teal"), "fransızca": ("blue","magenta"), "français": ("blue","magenta"), "math": ("blue","magenta"), "science": ("teal","purple"), "english": ("purple","teal"), "almanca": ("purple","teal"),
 "din": ("teal","orange"), "bilişim": ("cyan","purple"), "ekonomi": ("cyan","purple"),
}
def pair(subject, accent=None):
    s = (subject or "").replace("I","ı").replace("İ","i").lower()
    a = next((v for k, v in SUBJECTS.items() if k in s), ("blue","magenta"))
    if accent:
        if accent not in C or accent in ("gray","red"):
            raise SystemExit(f"accent '{accent}' geçersiz: red hata anlamına ayrılmıştır; blue|cyan|teal|green|purple|magenta|orange kullan")
        a = (accent, a[1] if a[1] != accent else "purple")
    return a

def data_palette(a, b):
    """Kategorik dizi: komşu renkler hem ton hem açıklık olarak ayrışır (gri baskıda da okunur)."""
    rest = [f for f in ("cyan","teal","purple","magenta","orange","green") if f not in (a, b)]
    return [c(a,70), c(b,50), c(rest[0],80), c(rest[1],50), c(rest[2],90), c("gray",50)]
