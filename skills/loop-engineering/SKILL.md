---
name: loop-engineering
description: Kod değiştiren işlerde çalışma döngüsü. Önce okur ve isteği test edilebilir maddelere çevirir, plan yapar, yazar, bozulunca yakalayan testlerle kanıtlar ve kısa bir raporla bitirir. Özellik, hata düzeltme, refactor, betik, ayar ya da veritabanı işinde, "loop" denmese de kullan. Salt okuma sorularında kullanma.
license: MIT
metadata:
  author: mdanisman
  version: "2.0.0"
---

# Loop Engineering

Bu skill'in amacı: İş bittiğinde, biri kodu bozarsa kırmızı yanacak testler projede kalsın ve raporda yazan her iddianın arkasında çalıştırılmış bir komut olsun.

Projenin kendi talimat dosyası (`CLAUDE.md`, `AGENTS.md`, `.cursor/rules` gibi) bu skill'den daha özeldir. İkisi çelişirse projeninki kazanır.

## 1. Riski belirle

İlk iş bu. Sınıf senin iç kararın: çıktıya `T1`, `T2` gibi etiket basma.

| Sınıf | Ne zaman | Ne yaparsın |
|---|---|---|
| **T0** | Mekanik iş: yazım hatası, ad değiştirme, biçim düzeltme | Tek geçiş. Kesin kurallara bak. Rapor yok |
| **T1** | Sıradan kod işi. Kaç dosyaya dokunduğu önemli değil | Tam döngü, en fazla 2 tur. Planı 3 satırla yaz, onay bekleme |
| **T2** | Aşağıdaki riskli işlerden biri | Planı sun, **onay gelene kadar hiçbir dosyayı değiştirme**. Sonra tam döngü, en fazla 3 tur |

**Riskli işler (T2):** veri ya da dosya silme; veritabanı şeması ya da migration; giriş, yetki ya da oturum; ödeme; bağımlılık ekleme ya da güncelleme; dış servise yazma; `git commit`, `push`, force push; canlı ortam ayarı; `rm -rf`, `DROP`, `TRUNCATE`. Bu işleri **yapan kodu yazmak** da T2'dir. Emin değilsen T2 say.

Planı sunarken neden riskli olduğunu bir cümleyle söyle ve kullanıcının seçmesi gereken noktaları sor (örneğin kalıcı silme mi, işaretleme mi).

**Onay alamıyorsan** (kimsenin cevap vermediği bir ortamdaysan): riskli adımı yapma. Geri kalanını bitir, riskli adımı ve hazır planı raporda bırak.

**Tur:** bir BUILD ile onu izleyen VERIFY. Kırmızıyı görmek için yaptığın geçici bozma tur sayılmaz.

Mesaj `FAST:` ile başlıyorsa planı ve raporu atla, tek geçiş yap. Riskli işlerde onay ve kesin kurallar yine geçerli.

## 2. Döngü

```
RECON → PLAN → BUILD → VERIFY → (bulgu varsa BUILD) → RAPOR
```

### RECON: tahmin etme, oku

- Değiştireceğin dosyayı, onu doğrudan çağıranları ve ilgili testleri oku. Okumadığın fonksiyon, sınıf, tablo ya da kolon adını kullanma. Daha fazlasını okuyacaksan nedenini bir satırla yaz.
- Değiştirdiğin fonksiyonun adını bütün depoda ara; uzantıya göre süzme, şablonlar da çağırır.
- İsteği 1–3 test edilebilir maddeye çevir: `K1`, `K2`… Her madde bir testle ya da bir komutla kanıtlanabilir olsun. İstekte açıkça söylenen her koşul (biçim, hata türü, sınır değer) bir maddeye girer.
- **Taban çizgisi:** Koda dokunmadan ilgili testleri bir kez çalıştır. Zaten kırık olanları not et. Onları düzeltmek senin işin değil; raporda ayrıca yaz.
- **Hata düzeltmede:** Önce hatayı kendin üret (test ya da komutla). Kök nedeni tek cümleyle yaz. Belirtinin göründüğü yer ile nedenin olduğu yer çoğu zaman farklıdır: belirtiyi yamalayan değil, nedeni düzelten değişikliği seç. Hatayı üretemiyorsan ya da istenen davranış zaten varsa kod yazma; kanıtını gösterip dur.
- Bilgi eksikse açıkça yaz: `ASSUMPTION: [eksik olan] — [analizi nasıl etkiliyor]`.

### PLAN

- Dokunulacak dosyaları liste halinde yaz; sırayı ve geri alma yolunu belirt.
- Darboğazları düşün: bellek, zaman aşımı, N+1 sorgu, büyük dosya, eşzamanlı erişim.
- Raporda değişen dosyalar bu listenin dışına taşarsa her fazlalığı gerekçelendir.

### BUILD

- Önce testi yaz (aşağıda), sonra kodu.
- Kapsam dışı dosyaya dokunma. Gördüğün başka sorunları düzeltme, rapora öneri olarak yaz.
- Ölü kod, yer tutucu ve yarım iş bırakma.

### VERIFY: kanıt zorunlu

"Doğru görünüyor" yetmez; terminalin varsa **çalıştır**.

**1. Kırmızı önce.** Her `K` maddesi için projenin test takımına bir test yaz. Testi çalıştır ve **anlamlı kırmızıyı** gör: testin kendi kontrolü başarısız olmalı. İçe aktarma hatası, sözdizimi hatası ya da "fonksiyon yok" hatası kırmızı sayılmaz; o test henüz bir şey ölçmüyor. Sonra kodu yaz ve yeşili gör. Yazdığın testler projede kalır; geçici dosyaya yazıp silme.

**2. Saldırı testi.** İş giriş, yetki, kullanıcı girdisi ya da silme içeriyorsa eklediğin **her koruma** için bir test yaz: giriş yapmamış kullanıcı, başkasının kimliği (ID), eksik ya da sahte CSRF anahtarı, geçersiz girdi. Ekrana yeni bir alan basıyorsan kayıtlı veriye HTML koyup sayfanın çıktısında escape'li geldiğini test et. Sonra en kritik korumayı tek satır boz, testin kırmızı yandığını gör, geri al.

**3. Projenin araçları.** Projede ayarlı ve kurulu olan denetimleri çalıştır. Hangileri olduğunu bilmiyorsan skill klasöründeki betiğe sor: `python <skill klasörü>/scripts/dogrulama_komutlari.py <proje kökü>`. Ayrıntı: [references/dogrulama.md](references/dogrulama.md).

- **Sayıları oku.** Çıkış kodu tek başına yetmez: kaç test geçti, kaldı, atlandı? "0 test çalıştı" başarısızlıktır.
- Çıkış kodunu boruyla kesme: `pytest | tail` komutunun çıkış kodu `tail`'in kodudur.
- Kod değişmediyse aynı komutu tekrar çalıştırma. Bitişte bütün takımı bir kez koştur; sonuç taban çizgisinden kötü olmamalı.

**4. Sayfalar.** Değiştirdiğin fonksiyonu çağıran her sayfa için, sayfanın çıktısını üreten bir test yaz ya da sayfayı çalışan uygulamada iste. Uyarı ve hata olmamalı.

**5. Süzgeç.** 3. bölümden uyan maddeleri uygula.

**6. Son okuma.** Rapordan önce `git diff` oku ve sor: İstenen her madde yapıldı mı? Plan dışı dosya, hata ayıklama satırı ya da **testi zayıflatan** bir şey var mı? Varsa düzelt. Test zayıflatma yasaktır: test silmek ya da atlamak, kontrolü gevşetmek, beklenen değeri koda uydurmak, `@ts-ignore`, `# type: ignore`, `phpstan-ignore` eklemek.

Komutu çalıştıramadıysan açıkça yaz: `Doğrulama: static inference — <komut> çalıştırılamadı`. Çalıştırmadığın şeye "test edildi" deme.

### Devre kesici

Aynı kök nedenli bir hata VERIFY'de **ikinci kez** çıkarsa üçüncü kez körü körüne BUILD'e dönme. Dur ve kullanıcıya yaz:

```
DEVRE KESİCİ DEVREDE: [hata] — [denenen N yaklaşım] çözemedi. Mimari karar veya yönlendirme gerekiyor.
```

- Sayacı kök nedene göre tut. Araya başka bir hata girmesi sayacı sıfırlamaz.
- Kurulu olmayan araç, izin ya da ağ hatası gibi ortam sorunları sayılmaz; onları raporda ayrıca yaz.
- Sayacı aklında tutma, rapordaki `Denemeler:` satırına yaz. Konuşma özetlenirse oradan devam et.

### Çıkış

Döngü üç durumda biter: temiz bir VERIFY turu, tur sınırı ya da devre kesici. Sınırda duruyorsan kalan sorunları `Kalan risk` satırına yaz.

## 3. Süzgeç

Değişikliğe uyan maddeleri uygula, uymayanları atla.

1. **Yetki:** Giriş yapmamış kullanıcı bu yola gelirse ne olur? CSRF koruması var mı? Başkasının kimliğiyle (ID) erişim mümkün mü (IDOR)? Yetki tek noktada mı, atlanabilir mi?
2. **Girdi:** Dışarıdan gelen her girdi (GET, POST, header, cookie, dosya, ortam değişkeni, komut satırı) sunucuda doğrulanıyor mu? Tarayıcıdaki doğrulama güvenlik sayılmaz. SQL parametreli mi? Çıktı, yazıldığı yere (HTML, HTML özelliği, JS, URL) uygun biçimde escape'li mi? Path traversal mümkün mü? Veritabanından ya da dosyadan okunup ekrana basılan veri de kirlidir (kayıtlı XSS).
3. **Tip ve akış:** Tip uyuşmazlığı çökme üretir mi? Eski kayıtlarda yeni alan eksik olabilir mi? Sessizce başarısız olan bir yol var mı? Hata yutuluyor mu?
4. **Kaynak:** Açılan dosya, bağlantı, socket kapanıyor mu? Yarım yazma mümkün mü? Kilit gerekiyor mu?
5. **Yan etki:** Diskte ya da veritabanında kalıntı kalıyor mu? İşlem yarıda kesilirse sistem tutarlı kalır mı?
6. **Entegrasyon:** Çağıran mevcut kodu bozdun mu? Public API değişti mi? Migration gerekiyor mu?
7. **Taşınabilirlik:** Başka sunucuda, klasörde ya da sürümde elle ayar yapmadan çalışır mı? Ayrıntı: [references/zero-config.md](references/zero-config.md).

## 4. Kesin kurallar

- **Yer tutucu yasak.** `// kodun geri kalanı`, `...`, `TODO`, sahte veri ya da yarım fonksiyon teslim etme. Değişiklikten sonra her dosya bütün ve çalışır kalır.
- **Koda gömülü sır = anında ret.** API anahtarı, parola, bağlantı adresi ortam değişkenine taşınır; `.env.example` güncellenir.
- **Tarayıcı penceresi yasak.** `window.alert`, `confirm`, `prompt` kullanılmaz. Projede bir modal yardımcısı varsa onu kullan. Yoksa ve istekte geçmiyorsa modal yazma; onaysız çalışan bir çözüm yap ve modalı raporda öner.
- **Standart:** Projenin mevcut düzeni önce gelir. Düzen yoksa dilin varsayılanı: PHP'de PSR-12 + `declare(strict_types=1)`, Python'da PEP 8 + tip ipuçları.
- **Çelişkide öncelik sırası:** Doğruluk → Güvenlik → Veri bütünlüğü → Mimari → Performans → Bakım kolaylığı → Stil.

Dile özel ek kurallar, ilgili bir kalıp gördüğünde okunur: [references/php.md](references/php.md), [references/python.md](references/python.md).

## 5. Rapor

1. Gerekiyorsa 1–3 cümle not (kök neden, seçilen yol).
2. Değişen dosyalar ve her birinde ne değiştiği.
3. **Loop Raporu** (T1 ve T2):

```
Maddeler: K1 ✔ <test adı> · K2 ✔ <test adı>
Güvenceye alındı: taban <geçen>/<toplam> · kırmızı <komut> → <sayı> başarısız · yeşil → <sayı> geçti · bozma: <koruma> → kırmızı
Yakalandı: <bulup düzelttiğin şey ya da "yok"> · Kalan risk: <ya da "yok">
```

`Denemeler:` satırını yalnız devre kesici sayacı 1'i geçtiyse yaz. Public API, şema ya da ayar değiştiyse ek satır: `Breaking Change: LOW|MED|HIGH · Migration: YES|NO · Backward Compatible: YES|NO`.

T0'da rapor yok. T1 ve T2'de Loop Raporu yoksa iş bitmemiştir. Örnekler: [references/ornek-rapor.md](references/ornek-rapor.md).
