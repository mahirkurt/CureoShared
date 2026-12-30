# edupedia

Türkiye Yüzyılı Maarif Modeli kazanımlarına dayalı konu anlatımı ve resmî şablona göre
deneme sınavı (LGS, TYT) hazırlar. İçerik `edupedia` MCP sunucusunda derlenir, kalite
kapılarından geçer ve HTML, PDF veya DOCX olarak indirilir. İndirme bağlantıları yedi gün
geçerlidir ve giriş istemez.

Çalışma föyü becerisi ise baskıya hazır A4 PDF'i bilgisayarınızda üretir: çözümlü örnekler, kademeli
alıştırmalar, eğitim figürleri, Carbon grafikleri ve çözümler bölümü.

## Gereksinim

MCP sunucuları Google hesabıyla OAuth oturumu ister. Hesapta etkin
[Cureonics MCP üyeliği](https://cureonics.com/mcp/subscribe) (ücretli) olmalıdır.
Eklentiyi kurmak ücretsizdir, ancak üyelik olmadan materyal üretilemez.
API anahtarı gerekmez.

Çalışma föyü için bilgisayarda Node.js 20+, Python 3.10+ ve Chrome ya da Chromium bulunmalıdır; ilk
kullanımda yaklaşık 230 MB açık kaynak paket `~/.cache/educational-materials` klasörüne kurulur.
Carbon MCP isteğe bağlıdır ve ücretsiz [IBMid](https://www.ibm.com/account) ile açılır. Föy kendi
kaynağınızla üyelik olmadan da hazırlanabilir; bu durumda içerik edupedia denetiminden geçmez.

## Kurulum

**Claude Code**

```text
/plugin marketplace add mahirkurt/CureoShared
/plugin install edupedia@cureoshared
```

Claude Code'u yeniden başlatın, `/mcp` → `edupedia` → **Authenticate** ile giriş yapın ve
`/edupedia:durum` ile bağlantıyı denetleyin.

**claude.ai**

1. `python3 plugins/edupedia/scripts/build_surfaces.py --zip` komutuyla
   `plugins/edupedia/dist/edupedia-claude-ai.zip` ve `calisma-foyu.zip` dosyalarını üretin ve Skills bölümünden yükleyin.
2. Connectors → Add custom connector: `https://edupedia.cureonics.com/mcp`.

**ChatGPT**: `https://edupedia.cureonics.com/mcp` adresini OAuth ile bağlayın ve
[talimatı](surfaces/chatgpt/chatgpt-instructions.md) sohbete ekleyin.

**Codex ve Cursor**: depoda `.codex-plugin/` ve `.cursor-plugin/` manifestleri bulunur.

## Kullanım

| Beceri veya komut | İş |
|---|---|
| `/edupedia:konu-anlatimi` | Konu anlatımı, çözümlü örnek ve alıştırmalar |
| `/edupedia:deneme-sinavi` | Resmî ders ve soru dağılımına göre deneme sınavı |
| `/edupedia:calisma-foyu` | Çözümlü örnek ve alıştırmalı A4 çalışma föyü (PDF) |
| `/edupedia:kazanim-bul` | Doğrulanmış kazanım listesi |
| `/edupedia:durum` | Bağlantı ve sürüm |
| `/edupedia:start` | Hangi akışı kullanacağınızı gösterir |

Örnek: “5. sınıf Fen Bilimleri maddenin hâlleri konusunu anlat, PDF ve DOCX ver.”

## Bağlayıcılar

| Sunucu | Uç | Rol |
|---|---|---|
| `edupedia` | `https://edupedia.cureonics.com/mcp` | Zorunlu: kapsam, derleme, kalite kapıları, teslim |
| `maarif-mufredat` | `https://mufredat.cureonics.com/mcp` | İsteğe bağlı: müfredatta doğrudan arama |
| `egitim-kaynak` | `https://egitim-kaynak.cureonics.com/mcp` | İsteğe bağlı: açık eğitim kaynaklarında doğrudan arama |
| `carbon-mcp` | `https://mcp.carbondesignsystem.com/mcp` | İsteğe bağlı (IBM): föyde grafik, piktogram ve tasarım kuralları |

## Veri

Hazırlanan içerik `edupedia` sunucusuna gönderilir. Olgu denetimi açıkken içeriğin ilgili
bölümleri doğrulama için bir üçüncü taraf model sağlayıcısına (varsayılan Google Gemini API)
iletilir. Föy PDF'i yerelde üretilir; metni yalnız edupedia denetimini çalıştırırsanız gönderilir.
Carbon MCP'ye yalnız tasarım sorguları gider. İndirme bağlantısını bilen herkes dosyayı açabilir. İçeriğe öğrencinin adı gibi
kişisel veri yazmayın.
Ayrıntı: [Privacy](https://cureonics.com/mcp/privacy).

Üretilen materyali öğrenciye vermeden önce bir öğretmen veya yetişkin gözden geçirmelidir.
Bu eklenti MEB veya ÖSYM'nin resmî ürünü değildir.

## Katkı

Çalışma föyü becerisinin özgün tasarımı ve kodu **Cem Melih Özden**'e aittir (`educational-materials`);
bu depoda izniyle, geliştirilmiş hâliyle MIT lisansı altında yayımlanır.

Föylerde kullanılan açık kaynaklar: IBM Plex (OFL-1.1), Carbon Pictograms ve Carbon Charts (Apache-2.0),
KaTeX (MIT), Vega ve Vega-Lite (BSD-3-Clause), OpenMoji (CC BY-SA 4.0), world-atlas (ISC). Paketler depoya
dâhil değildir, kurulumda indirilir; künyeleri her föyün son sayfasına yazılır.

## Geliştirme

Becerileri değiştirdikten sonra `python3 plugins/edupedia/scripts/build_surfaces.py`
çalıştırın, sonra `python3 -m pytest -q`. Föy testleri
önce `bash plugins/edupedia/skills/calisma-foyu/scripts/setup.sh` ister. Sürüm; üç `plugin.json` ve
`.claude-plugin/marketplace.json` içinde aynı olmalıdır.
