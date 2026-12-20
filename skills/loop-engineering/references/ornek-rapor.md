# Örnek raporlar

## 1. Sıradan iş: hata düzeltme

**İstek:** "Sipariş listesinde tarih filtresi çalışmıyor, düzelt."

Riskli bir iş değil: tam döngü, onay beklenmez. Ajanın teslim ettiği cevap:

---

Filtre, bitiş tarihini günün başlangıcı (00:00) olarak alıyordu. Bu yüzden son günün siparişleri listeye girmiyordu.

**Değişen dosyalar**
- `src/Siparis/SiparisDeposu.php`: bitiş tarihi günün sonuna (23:59:59) çekildi. Sorgu zaten parametreliydi, öyle kaldı.
- `tests/Siparis/TarihFiltresiTest.php`: son günün siparişini ve boş tarihi deneyen iki test.

**Loop Raporu**
```
Maddeler: K1 ✔ TarihFiltresiTest::sonGun · K2 ✔ TarihFiltresiTest::bosTarih
Güvenceye alındı: taban 41/42 (RaporTest::aylikToplam zaten kırık, ilgisiz) · kırmızı vendor/bin/phpunit --filter TarihFiltresi → 2 başarısız · yeşil → 2 geçti · bütün takım 43/44
Yakalandı: ilk düzeltme boş tarihte ' 23:59:59' arıyordu, K2 kırmızıyla gösterdi · Kalan risk: saat dilimi UTC değilse sınır kayabilir (static inference)
```

---

## 2. Riskli iş: silme özelliği

**İstek:** "Kullanıcı silme fonksiyonu ekle."

Silme ve yetki içerdiği için riskli. Ajan önce okur ve planı sunar, onay gelene kadar dosya değiştirmez:

> Bu iş kalıcı veri silme ve yetki içeriyor, o yüzden önce plan:
> - Dosyalar: `src/Kullanici/KullaniciServisi.php`, `public/yonetim/kullanici-sil.php`, `tests/KullaniciSilTest.php`
> - Karar vermeniz gerekenler: Kayıt kalıcı mı silinsin, yoksa `silindi` diye mi işaretlensin? Kullanıcının siparişleri ne olsun?
> - Yalnız yönetici silebilir, kimse kendi hesabını silemez, istek POST + CSRF ile gelir, silme transaction içinde yapılır.

Onaydan sonra önce saldırı testleri yazılır: giriş yapmamış kullanıcı, yönetici olmayan kullanıcı, yöneticinin kendini silmesi, sahte CSRF. Hepsi kırmızı görülür, sonra kod yazılır. Raporda:

```
Yakalandı: yönetici kendi hesabını silebiliyordu, engel eklendi (KullaniciSilTest::kendiniSilemez kırmızıydı)
Güvenceye alındı: ... · bozma: yönetici kontrolü kaldırıldı → 2 test kırmızı, geri alındı
```

Yapılmayacak olan: doğrudan bir `deleteUser()` yazıp teslim etmek.

## 3. Değişiklik gerekmeyen iş

**İstek:** "Sepette 0 adet ürün eklenebiliyor, engelle."

Ajan hatayı üretmeye çalışır, üretemez:

```
Maddeler: K1 ✔ zaten var — SepetTest::sifirAdet geçiyor, Sepet::ekle() 0 ve eksi adette ValueError fırlatıyor (src/sepet.py:31)
Güvenceye alındı: taban 18/18, kod değişmedi
Yakalandı: yok · Kalan risk: arayüzde 0 seçilebiliyor; istenirse formda en küçük değer 1 yapılır
```

Kod yazılmadı. "Yakalandı: yok" dürüst bir cevaptır; bir şey bulmuş gibi yapma.
