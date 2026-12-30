# edupedia

Türkiye Yüzyılı Maarif Modeli kazanımlarına dayalı konu anlatımı ve resmî şablona göre
deneme sınavı (LGS, TYT) hazırlar. İçerik `edupedia` MCP sunucusunda derlenir, kalite
kapılarından geçer ve HTML, PDF veya DOCX olarak indirilir. İndirme bağlantıları yedi gün
geçerlidir ve giriş istemez.

## Gereksinim

MCP sunucuları Google hesabıyla OAuth oturumu ister. Hesapta etkin
[Cureonics MCP üyeliği](https://cureonics.com/mcp/subscribe) (ücretli) olmalıdır.
Eklentiyi kurmak ücretsizdir, ancak üyelik olmadan materyal üretilemez.
API anahtarı gerekmez.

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
   `plugins/edupedia/dist/edupedia-claude-ai.zip` dosyasını üretin ve Skills bölümünden yükleyin.
2. Connectors → Add custom connector: `https://edupedia.cureonics.com/mcp`.

**ChatGPT**: `https://edupedia.cureonics.com/mcp` adresini OAuth ile bağlayın ve
[talimatı](surfaces/chatgpt/chatgpt-instructions.md) sohbete ekleyin.

**Codex ve Cursor**: depoda `.codex-plugin/` ve `.cursor-plugin/` manifestleri bulunur.

## Kullanım

| Beceri veya komut | İş |
|---|---|
| `/edupedia:konu-anlatimi` | Konu anlatımı, çözümlü örnek ve alıştırmalar |
| `/edupedia:deneme-sinavi` | Resmî ders ve soru dağılımına göre deneme sınavı |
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

## Veri

Hazırlanan içerik `edupedia` sunucusuna gönderilir. Olgu denetimi açıkken içeriğin ilgili
bölümleri doğrulama için bir üçüncü taraf model sağlayıcısına (varsayılan Google Gemini API)
iletilir. İndirme bağlantısını bilen herkes dosyayı açabilir. İçeriğe öğrencinin adı gibi
kişisel veri yazmayın.
Ayrıntı: [Privacy](https://cureonics.com/mcp/privacy).

Üretilen materyali öğrenciye vermeden önce bir öğretmen veya yetişkin gözden geçirmelidir.
Bu eklenti MEB veya ÖSYM'nin resmî ürünü değildir.

## Geliştirme

Becerileri değiştirdikten sonra `python3 plugins/edupedia/scripts/build_surfaces.py`
çalıştırın, sonra `python3 -m pytest -q`. Sürüm; üç `plugin.json` ve
`.claude-plugin/marketplace.json` içinde aynı olmalıdır.
