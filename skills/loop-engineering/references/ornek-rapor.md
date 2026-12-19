# Örnek: T1 işinin raporu

**İstek:** "Sipariş listesinde tarih filtresi çalışmıyor, düzelt."

İş tek dosyada bir hata düzeltmesi, yani T1: tam döngü, en fazla iki tur. Etiket çıktıya basılmaz.

Ajanın teslim ettiği cevap şöyle görünür:

---

Filtre, bitiş tarihini günün başlangıcı (00:00) olarak alıyordu. Bu yüzden son günün siparişleri listeye girmiyordu.

**Değişen dosyalar**
- `src/Siparis/SiparisDeposu.php`: bitiş tarihi günün sonuna (23:59:59) çekildi. Sorgu zaten parametreliydi, öyle kaldı.
- `tests/Siparis/TarihFiltresiTest.php`: son günün siparişini arayan yeni test.

**Loop Raporu**
- Yakalandı: İlk düzeltme bitiş tarihini `23:59:59` diye metin olarak ekliyordu; tarih alanı boş gelince sorgu `' 23:59:59'` arıyordu. Boş tarihte filtre artık hiç uygulanmıyor, test bu durumu da deniyor.
- Güvenceye alındı: kırmızı: `vendor/bin/phpunit --filter TarihFiltresi` → exit 1 (düzeltmeden önce). yeşil: aynı komut → exit 0. `php -l src/Siparis/SiparisDeposu.php` temiz.
- Kalan risk: Sunucu saat dilimi UTC değilse gece yarısı sınırı kayabilir. Bunu denemedim (static inference).

---

Dikkat edilecekler:

- Plandaki dosya listesi ile değişen dosyalar aynı. Fazladan dosya değişseydi ayrıca gerekçesi yazılırdı.
- Kırmızı ve yeşil kanıt komutuyla birlikte yazıldı.
- Denenemeyen nokta saklanmadı, `Kalan risk` satırına kondu.
