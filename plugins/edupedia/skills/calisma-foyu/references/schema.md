# foy.json şeması

İçindekiler: kök · metin biçimi · bloklar · alıştırmalar · görseller · sık hatalar

## Kök
```json
{"meta":{"title":"Doğru ve Ters Orantı","subtitle":"Tek cümlelik vaat","subject":"Matematik","grade":"7. sınıf","unit":"Sayılar ve Nicelikler",
  "lang":"tr","minutes":80,"outcomes":["MAT.7.1.6"],"outcome_texts":{"MAT.7.1.6":"..."},
  "goals":["3–5 hedef, öğrencinin yapacağı şey"],"hero":{"pictogram":"bicycle"},"accent":"blue"},
 "sections":[{"title":"Orantı nedir?","intro":"Tek cümle özet","newPage":false,
   "facts":[{"text":"dayanak olgu","ref":"pasaj:edupedia:<run>:kitap/506/56-67::10","page":57}],
   "blocks":[ ... ]}],
 "summary":["3–4 madde"],"selfcheck":["Yaparım diyebileceği 2–4 beceri"],"sources":["Kazanımlar: ...","Kitap, s. ..."]}
```
`hero`: `{"pictogram":ad}`, `{"openmoji":kod}` ya da `{"figure":{görsel}}` (geniş beyaz panel; en çok ~70 mm yüksek). `accent` isteğe bağlı; verilmezse dersten seçilir. `outcome_texts` yalnız edupedia denetimi için. `ref` biçimleri: `pasaj:<ref>` (kaynak_oku'dan), `kitap:<document_id>:<sayfa>`, `oer:<doc_id>`, web kaynağında tam URL, kullanıcının verdiği belgede `kullanici:<belge adı>`. Başka biçim reddedilir. Bölüme `"outcomes":["MAT.7.1.6"]` yazarsan o bölüm denetimde yalnız bu kazanımlarla eşlenir; yazmazsan hepsiyle.

## Metin biçimi
`**kalın**`, `*italik*`, `$satır içi LaTeX$`, `$$blok LaTeX$$`, `[[doğru cevap]]` = boşluk. JSON'da ters eğik çizgi çifttir: `"$\\frac{a}{b}$"`. Para birimi olarak dolar: `\\$`. tr/fr'de `$1,5$` ondalık okunur; koordinatta virgülden sonra boşluk bırak: `$(2, 5)$`. Emoji karakteri yazma. Birimleri düz metin bırak: `$0,8$ g/cm³`.

## Bloklar
Hepsi isteğe bağlı `label` (raydaki etiket), `pictogram` ya da `openmoji` (raydaki simge), `check` alır.

| type | alanlar |
|---|---|
| `text` | `text` (dize/dizi), `title` |
| `list` | `items`, `title` |
| `terms` | `items:[{term,def}]` |
| `rule` | `formula`, `text`, `title` |
| `figure` | `visual:{...}` |
| `example` | `problem`, `steps:[{do,why}]`, `answer`, `verify`, `title`, `visual` |
| `guided` | `problem`, `steps` (içinde `[[cevap]]`), `answer`, `visual`; çözümü otomatik eklenir |
| `mistake` | `wrong`, `right`, `because` |
| `tip` | `text` |
| `compare` | `sides:[{title,items},{title,items}]` |
| `exercises` | `title`, `intro`, `columns` (2 ya da 1), `items` |
| `pagebreak` | – |

En çok 6 adımlı örnek sayfaya bölünmez.

## Alıştırmalar
```json
{"level":1,"q":"...","options":["..","..",".."],"correct":1,"solution":"yol","check":"60/40==1.5"}
{"level":2,"q":"...","space":{"type":"grid","mm":30},"answer":"192 km","solution":["adım","adım"],"check":["80/5==16","16*12==192"]}
{"level":3,"full":true,"q":"...","visual":{...},"space":{"type":"lines","mm":32},"answer":"..","solution":".."}
```
`level` 1 Temel, 2 Orta, 3 İleri. `space.type`: `grid` hesap, `lines` yazı, `blank` çizim; `"space":false` yer bırakmaz. `full` iki sütunu kaplar. Çoktan seçmelide `answer` yazma. Çeldiriciler gerçek hatalardan doğsun. `check` ifadesi: + − * / ** %, karşılaştırma, `sqrt sin cos radians round abs factorial gcd pi`; ondalık nokta.

## Görseller
Her görselde `alt` ya da `caption` zorunlu; `title` ve `caption` isteğe bağlı. Bağımsız figürde `caption` numara alır ("Şekil 3"). Metinde figüre numarayla atıf yaparsan önizlemede numarayı doğrula.

- `{"kind":"tape","unit":"same","rows":[{"label":"Su","parts":3,"filled":3,"text":["2","2","2"],"total":"6 bardak"}]}` şerit/kesir modeli. `unit:"same"` parçaları eş boyutlu yapar (oran); yoksa her satır aynı bütündür (kesir).
- `{"kind":"doubleline","top":"Süre","bottom":"Adet","pairs":[["0","0"],["3","84"]],"pos":[0,3],"hl":[1],"links":[{"from":0,"to":1,"label":"×3"}]}` çift sayı doğrusu. `pos` gerçek ölçek verir.
- `{"kind":"numberline","min":-3,"max":5,"step":1,"points":[{"x":2,"label":"A","open":false}],"arcs":[{"from":-2,"to":3,"label":"+5"}],"ranges":[{"from":0,"to":2}]}`
- `{"kind":"plane","x":[-4,4,1],"y":[-2,8,2],"functions":[{"expr":"x**2","label":"y = x²","domain":[-2,2]}],"points":[{"x":1,"y":1,"label":"A"}],"segments":[{"from":[1,0],"to":[1,1]}],"polygons":[{"points":[[0,0],[1,0],[1,1]]}],"xlabel":"x","ylabel":"y","height":170}` `expr` içinde `sin(x)` gibi işlevler olur; `xticks` ile özel etiket: `{"1.570796":"π/2"}`.
- `{"kind":"geometry","points":{"A":[0,0],"B":[4,0],"C":[4,3]},"polygons":[{"points":["A","B","C"]}],"segments":[{"from":"A","to":"B","label":"4 cm"}],"angles":[{"at":"B","from":"A","to":"C","right":true},{"at":"A","from":"B","to":"C","label":"α"}],"circles":[{"center":"A","r":2}],"hide":[],"offset":{"A":[-10,0]}}` Koordinatları gerçek ölçüyle ver; şekil ölçekli çıksın.
- `{"kind":"timeline","events":[{"date":"1919","text":"kısa olay"}]}` en çok 6 olay.
- `{"kind":"flow","steps":[{"title":"Oku","text":"..."}]}` 3–5 adım.
- `{"kind":"table","head":[..],"rows":[[..]],"hl":[[satır,sütun]],"center":true}` 0'dan sayılır; hücrede `[[ ]]` boşluk bırakır.
- `{"kind":"carbon","chart":"SimpleBarChart","mm":58,"data":[{"group":"A","value":3}],"options":{"axes":{...}}}` ayrıntı carbon.md.
- `{"kind":"vega","mm":66,"spec":{...}}` Vega-Lite; boyut, yazı tipi ve renk tema tarafından verilir. Harita: `"data":{"$atlas":"countries-110m","format":{"type":"topojson","feature":"countries"}}`, `"mark":"geoshape"`, `"projection":{"type":"equalEarth"}`.
- `{"kind":"svg","svg":"<svg viewBox=\"0 0 420 160\">…"}` 420 birim = ana sütun genişliği, 1 birim = 1 punto; yazı 8,5–10. Renkleri `{a60}`, `{b60}`, `{g70}` olarak yaz.
- `{"kind":"image","src":"gorseller/x.jpg","credit":"Ad, yazar, CC BY 4.0, adres"}`
- `{"kind":"openmoji","codes":["1F34B","1F9CA"],"mm":26}`

## Sık hatalar
- "cevap hiçbir check ifadesinde geçmiyor": `correct` dizini 0'dan başlar; ya anahtar yanlıştır ya `check` sonucu içermez (`"16*12==192"` gibi yaz).
- "vega uzaktan veri istiyor": `data.url` kullanma, veriyi `data.values` olarak yaz. Üretim sırasında ağ kapalıdır.
- "taşan içerik": kapakta hedefleri kısalt; tabloda sütun azalt; tek satır uzun LaTeX'i iki adıma böl. Taşma bırakılırsa bütün PDF küçülür ve kapakta beyaz şerit oluşur.
- "figür yazıları çakışıyor": `pos` değerlerini aç, etiketi kısalt ya da noktada `dx`/`dy` ver.
- Yarı boş sayfa: büyük figürü örnekten sonraya al, `height`/`mm` değerini 10–20 azalt ya da `newPage` kaldır.
