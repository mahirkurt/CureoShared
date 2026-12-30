---
description: Bir konuya denk gelen doğrulanmış MEB kazanımlarını listeler (materyal üretmez)
argument-hint: "<konu> [sınıf] [ders] (örn. kesirler 5. sınıf matematik)"
---

Girdi: $ARGUMENTS

1. Ders ya da sınıf eksikse kullanıcıya sor; ikisi de `edupedia_kapsam` için zorunludur.
2. `edupedia` bağlayıcısında `edupedia_kapsam(ders, sinif, konu)` çağır; kazanım kodlarını ve metinlerini, ders kitabı çerçevesini (belge ve sayfalar) ve `coverage` bilgisini raporla.
3. Materyal üretme, `MODULE_DATA` yazma. Kullanıcı materyal isterse `/edupedia:konu-anlatimi` ya da `/edupedia:deneme-sinavi` öner.

Boş sonuç yokluk kanıtı değildir; kazanım uydurma.
