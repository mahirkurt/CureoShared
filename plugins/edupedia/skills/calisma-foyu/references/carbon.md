# Carbon baskı kuralları

`assets/print.css` ve `scripts/theme.py` bu kararları uygular; föy yazarken bilmen gereken seçim noktaları aşağıda.

## Carbon MCP ile çalışma
Bağlayıcı: `carbon-mcp` (`https://mcp.carbondesignsystem.com/mcp`, ücretsiz IBMid ile OAuth). MCP güncel doğruluk kaynağıdır, PDF'i yerel paketler çizer. Yalnız tasarım sorgusu gönder; öğrenci bilgisi ya da föy metni gönderme.

| İhtiyaç | Araç | Föyde |
|---|---|---|
| Grafik türü ve veri biçimi | `get_charts(framework:"vanilla", chart_type:"bar", mode:"full")` | `usage_hint` içindeki sınıf adı `chart`, örnekteki dizi `data`, örnekteki nesne `options` olur. Örnek veriyi kendi verinle değiştir |
| Yerelde bulunmayan piktogram | `code_search(query:"microscope", filters:{asset_type:"pictogram"})` | Sonuçtaki `code` alanını değiştirmeden `foy.json` yanındaki `piktogram/<name>.svg` dosyasına yaz, sonra adıyla kullan. Adı sorguyla uyuşmayan düşük puanlı sonucu alma |
| Kural, renk paleti, erişilebilirlik | `docs_search(query:"...")` | Karar için oku. Aşağıdaki baskı kurallarıyla çelişirse baskı kuralı geçerlidir |

`options` olduğu gibi yapıştırılabilir: `ScaleTypes.LABELS` gibi değerler çevrilir, `title` föy başlığına taşınır, `width` ve `height` yok sayılır (yüksekliği `mm` belirler). İşlev içeren seçenekler (`formatter`, `getFillColor`) JSON'a yazılamaz; çıkar. Grafik türü yerel sürümde yoksa üretim "Carbon grafik adı yok" der; başka tür seç. Grafik için `code_search` kullanma.

## Renk
Sayfada üç rol vardır, dördüncüyü ekleme:
1. **Vurgu (a10–a100):** derse göre tek Carbon ailesi. Kapak 80, çizgi ve numara 60, kutu zemini 10.
2. **Eşlik (b10–b100):** yalnız figürde *ikinci niceliği* ayırır. Aynı nicelik föy boyunca aynı renkte kalsın (süre hep a, adet hep b); renk böylece anlam taşır.
3. **Anlam:** kırmızı yalnız "yanlış", yeşil kutu yalnız "doğru"; ikisi de simge ve sözcükle birlikte gelir.
Kalan her şey siyah, gri, beyaz. Metin rengi en az 60 basamağıdır (AA kontrast). Bilgiyi yalnız renkle verme: siyah beyaz basılabilir.

| Ders | vurgu / eşlik |
|---|---|
| Matematik, Fransızca | blue / magenta |
| Fen | teal / purple · Biyoloji green / purple · Fizik purple / teal · Kimya teal / magenta |
| Türkçe, Edebiyat | magenta / cyan |
| Sosyal, Tarih | orange / cyan · Coğrafya cyan / orange |
| İngilizce | purple / teal |

## Tipografi ve ızgara
IBM Plex Sans; gövde 10,5 pt, başlık 21 pt, kapak 31–46 pt Light. Ray 26 mm + ana sütun 148 mm. Etiketler cümle düzeninde.

## Grafik seçimi
| Soru | Tür |
|---|---|
| Hangisi büyük? | yatay `SimpleBarChart` (etiketler okunur) |
| Zamanla ne oldu? | `LineChart` |
| Bütünün payı? | 2–4 pay `DonutChart`, fazlası yatay çubuk |
| İki değişken ilişkili mi? | `ScatterChart` ya da vega |
| Dağılım, ısı haritası, harita, doğrudan etiket | vega |

Bu üreticide `chart` alanı sınıf adıdır (`SimpleBarChart`, `GroupedBarChart`, `StackedBarChart`, `LineChart`, `DonutChart`, `ScatterChart`, `AreaChart`, `RadarChart`). Örnek yatay çubuk:
```json
{"kind":"carbon","chart":"SimpleBarChart","mm":44,"data":[{"group":"Müzik","value":72},{"group":"Spor","value":90}],
 "options":{"axes":{"left":{"mapsTo":"group","scaleType":"labels"},"bottom":{"mapsTo":"value","domain":[0,140]}},"legend":{"enabled":false},
 "color":{"scale":{"Müzik":"#0043ce","Spor":"#0043ce"}}}}
```
- Yatay çubukta ilk veri en alta çizilir; büyükten küçüğe görünmesi için veriyi ters sırala.
- Kategoriler zaten eksende yazılıysa tek renk kullan (yukarıdaki `color.scale`); renk ancak seri ayırırken bilgi taşır. Verilmezse her grup paletten ayrı renk alır.
- En çok 6 seri. Çubuk ekseni sıfırdan başlar. Başlık `title`'da, birim başlıkta ya da eksende.
- Animasyon, araç çubuğu ve ipucu kapalıdır; baskıda okunması gereken değeri doğrudan etiketle.

## Piktogram ve OpenMoji
Piktogram çizgi, OpenMoji renklidir. Kapakta piktogram, gövdede bölüm başına en çok bir OpenMoji iyi durur; her bloğa simge koymak vurguyu öldürür. Simge konuyu anlatsın (limonata için limon), genel süs olmasın.
