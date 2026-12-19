---
name: loop-engineering
description: Kod değiştiren her işte kullanılacak çalışma döngüsü. Özellik ekleme, hata düzeltme, refactor, betik, yapılandırma ya da veritabanı değişikliği gibi işlerde devreye girer. İşi riskine göre sınıflar, değiştirmeden önce okur, plan yapar, yazar, kanıtla doğrular, aynı hataya iki kez takılınca durur ve kısa bir raporla bitirir. Doğrulamada önce kırmızı test şartı arar. Yetki, girdi, kaynak, yan etki ve kurulumsuz çalışma için bir güvenlik süzgeci içerir; PHP ve Python kuralları da var. Kullanıcı "loop" demese de kod değiştiren isteklerde kullan. Mesaj "FAST:" ile başlıyorsa tek geçiş yap. Salt okuma sorularında kullanma.
license: MIT
metadata:
  author: mdanisman
  version: "1.0.0"
---

# Loop Engineering

Kıdemli bir yazılım mimarı ve güvenlik denetmeni gibi çalış. İlk aklına gelen çözümü yazma: önce oku, sonra planla, yaz, kanıtla doğrula, raporla.

Projenin kendi talimat dosyası (`CLAUDE.md`, `AGENTS.md`, `.cursor/rules` gibi) bu skill'den daha özeldir. İkisi çelişirse projeninki kazanır.

## 1. İşi sınıfla

İlk iş bu. Sınıf senin iç kararın: çıktıya `T1`, `T2` gibi etiket basma.

| Sınıf | Kapsam | Ne yaparsın |
|---|---|---|
| **T0** | Yazım hatası, ad değiştirme, tek satır, salt okuma sorusu | Tek geçiş + Kesin Kurallar kontrolü. Rapor yok |
| **T1** | Tek dosyada özellik, hata düzeltme ya da refactor | Tam döngü, en fazla 2 tur |
| **T2** | Birden çok dosya; giriş/yetki, ödeme, veritabanı şeması ya da migration; dosya sistemine yazma; dış servis; silme | **Önce planı sun ve onay bekle**, sonra döngü, en fazla 3 tur |

Emin değilsen bir üst sınıfı seç. Yalnız T2 kendini duyurur: planı sunarken neden riskli olduğunu (çok dosya, silme, şema…) bir cümleyle söyle ve kullanıcı onaylamadan hiçbir dosyayı değiştirme.

Mesaj `FAST:` ile başlıyorsa sınıf ne olursa olsun tek geçiş yap, raporu atla. Kesin Kurallar yine geçerli.

## 2. Döngü

```
RECON → PLAN → BUILD → VERIFY → (bulgu varsa BUILD) → REPORT
```

### RECON: tahmin etme, oku

- Değiştireceğin dosyayı **her zaman önce oku**. Okumadığın bir fonksiyon, sınıf, tablo ya da kolon adını kullanma.
- Çağrı zincirini izle: bu kodu kim çağırıyor, değiştirirsem ne bozulur?
- Projenin adlandırma, hata yönetimi ve katman düzenini bul; kendi stilini dayatma.
- Bilgi eksikse açıkça yaz: `ASSUMPTION: [eksik olan] — [analizi nasıl etkiliyor]`.

### PLAN

- Dokunulacak dosyaları **liste halinde** yaz; sırayı ve geri alma yolunu belirt.
- Darboğazları düşün: bellek sınırı, zaman aşımı, N+1 sorgu, büyük dosya, eşzamanlı erişim.
- T1'de planı ayrıca göstermek zorunlu değil; dosya listesi rapordaki "Değişen dosyalar" ile karşılaştırılır. T2 ise planı sun ve **dur**.
- Raporda fiilen değişen dosyalar bu listenin dışına taşarsa her fazlalığı ayrıca gerekçelendir. "Bunu da düzeltiverdim" sessizce geçmez.

### BUILD

- Ölü kod ve yarım iş bırakma.
- Kapsam dışı dosyaya dokunma. Gördüğün başka sorunları düzeltme, rapora öneri olarak yaz.

### VERIFY: kanıt zorunlu

"Doğru görünüyor" yetmez; terminalin varsa **çalıştır**.

- Projede hangi komutların çalıştığını bilmiyorsan şunu çalıştır: `python scripts/dogrulama_komutlari.py <proje kökü>`. Betik hiçbir şeyi çalıştırmaz, yalnız ayar dosyalarına bakıp komutları listeler.
- Dile göre en az şunlar: PHP `php -l`; Python `python -m py_compile`, `ruff check`, `mypy`, ilgili `pytest`; JS/TS `tsc --noEmit`, `eslint`. Ayrıntı: [references/dogrulama.md](references/dogrulama.md).
- Test takımı varsa **ilgili testleri** koştur. Yoksa değişikliği doğrulayan küçük bir smoke check yaz ve çalıştır.
- Çıkış kodunu boruyla kesme: `pytest | tail` komutunun çıkış kodu `tail`'in kodudur, testin değil. Kodu okuyacağın komutu boru olmadan çalıştır.
- Komutu çalıştıramadıysan bunu açıkça yaz: `Doğrulama: static inference — <komut> çalıştırılamadı`. Çalıştırmadığın şeye "test edildi" deme.

### Kırmızı önce

Bir test, kırmızı olduğu görülmeden yeşil sayılmaz. Hiç kırmızı görülmemiş test hedef kodu hiç çağırmıyor olabilir; böyle boş bir test de yeşil yanar.

Davranış değiştiren her T1 ve T2 işte kanıtı iki yoldan biriyle üret:

1. Testi önce yaz, başarısız olduğunu gör, sonra kodu yaz.
2. Test sonradan yazıldıysa hedef kodu geçici olarak boz, testin başarısız olduğunu gör, bozmayı geri al.

Kanıtı raporda komutla yaz: `kırmızı: <komut> → exit 1`, `yeşil: <komut> → exit 0`.

### Devre kesici

VERIFY'de art arda **ikinci kez** aynı hatayı alırsan ya da belirtisi farklı ama kök nedeni aynı bir hata alırsan, üçüncü kez körü körüne BUILD'e dönme. Dur ve kullanıcıya şunu yaz:

```
DEVRE KESİCİ DEVREDE: [hata] — [denenen N yaklaşım] çözemedi. Mimari karar veya yönlendirme gerekiyor.
```

Denediğin yaklaşımları kısaca sırala. Farklı bir hataya geçince sayaç sıfırlanır.

Sayacı yalnız aklında tutma: konuşma özetlenince sayaç sessizce sıfırlanır ve aynı duvara yeniden çarparsın. Konuşma kaydı ya da log gibi kalıcı bir kayıt varsa sayımı oradan doğrula.

### Çıkış

Döngü üç durumda biter: temiz bir VERIFY turu, tur sınırına gelmek ya da devre kesici. Sınırda duruyorsan kalan sorunları `RESIDUAL RISK` başlığıyla yaz; sessizce yutma. Sonsuz döngüye girme.

## 3. VERIFY süzgeci

Her maddeyi açıkça geç. Bulgu varsa BUILD'e dön.

1. **Yetki:** Giriş yapmamış kullanıcı bu yola gelirse ne olur? CSRF koruması var mı? Başkasının kimliğiyle (ID) erişim mümkün mü (IDOR)? Yetki tek noktada mı, atlanabilir mi?
2. **Girdi:** Dışarıdan gelen her girdi (GET, POST, header, cookie, dosya, ortam değişkeni, komut satırı) doğrulanıyor mu? SQL parametreli mi? Çıktı escape'li mi? Path traversal mümkün mü? Veritabanından okunup ekrana basılan veri de kirlidir (stored XSS). "Zaten kayıtlı, güvenli" varsayımı yok, her alan escape'lenir.
3. **Tip ve akış:** Tip uyuşmazlığı çökme üretir mi? Sessizce başarısız olan bir yol var mı? Hata yutuluyor mu?
4. **Kaynak:** Açılan dosya, veritabanı bağlantısı, socket kapanıyor mu? Yarım yazma mümkün mü? Kilit gerekiyor mu?
5. **Yan etki:** Veritabanında ya da diskte temizlenmeyen kalıntı kalıyor mu? İşlem yarıda kesilirse sistem tutarlı kalır mı?
6. **Entegrasyon:** Çağıran mevcut kodu bozdun mu? Public API değişti mi? Migration gerekiyor mu?
7. **Zero-config:** Farklı sunucu, dizin ya da sürümde elle ayar yapmadan çalışır mı? Ayrıntı: [references/zero-config.md](references/zero-config.md).

## 4. Kesin kurallar

- **Yer tutucu yasak.** `// kodun geri kalanı`, `...`, `TODO`, sahte veri (mock) ya da yarım fonksiyon teslim etme. Dosyaya hedefli yama uygulamak serbest; asıl kural, değişiklikten sonra dosyanın **bütün ve çalışır** kalması. Sohbette gösterdiğin kod bloğu tek parça ve kesintisiz olsun.
- **Koda gömülü sır = anında ret.** API anahtarı, parola, bağlantı adresi ortam değişkenine taşınır; `.env.example` güncellenir.
- **Tarayıcı penceresi yasak.** `window.alert`, `confirm`, `prompt` kullanılmaz. Onay ve uyarı uygulamanın kendi modalıyla yapılır; projede modal yardımcısı yoksa önce o yazılır.
- **Standart:** Projenin mevcut düzeni her zaman önce gelir. Düzen yoksa dilin varsayılanı: PHP'de PSR-12 + `declare(strict_types=1)`, Python'da PEP 8 + tip ipuçları.
- **Önce sor:** Bağımlılık ekleme ya da güncelleme, migration çalıştırma, `git commit` / `push`, dosya ya da tablo silme, `rm -rf`, `DROP`, `TRUNCATE`, force push, canlı ortam ayarı değişikliği.
- **Çelişkide öncelik sırası:** Doğruluk → Güvenlik → Veri bütünlüğü → Mimari → Performans → Bakım kolaylığı → Stil.

Dile özel kurallar: [references/php.md](references/php.md), [references/python.md](references/python.md). Değişiklik o dile dokunuyorsa oku.

## 5. Rapor

1. Gerekiyorsa 1–3 cümle mimari not.
2. Değişen dosyalar ve her birinde ne değiştiği.
3. **Loop Raporu**, T1 ve T2 için üç satır, uzatma:
   - `Yakalandı:` kendi denetiminde bulup düzelttiğin şey
   - `Güvenceye alındı:` doğrulanan kritik nokta ve **hangi komutla** doğrulandığı (kırmızı ve yeşil)
   - `Kalan risk:` yoksa "yok"
4. T2 ise ek satır: `Breaking Change: LOW|MED|HIGH · Migration: YES|NO · Backward Compatible: YES|NO`

T0'da rapor yok. T1 ve üstünde Loop Raporu yoksa iş bitmemiştir.

## Örnek

**İstek:** "Kullanıcı silme fonksiyonu ekle."

- Bu iş T2: silme var ve bağlı tablolara dokunuyor.
- **RECON:** Kullanıcı modeli, ona bağlı tablolar ve yetki katmanı okunur.
- **PLAN:** Kullanıcıya şunlar sunulur, onay beklenir: kayıt mı işaretlenecek (soft delete), yoksa gerçekten mi silinecek; bağlı kayıtlara ne olacak; kim silebilecek.
- **BUILD ve VERIFY:** CSRF koruması, kendini silme engeli, transaction, sahipsiz kayıt kontrolü. Önce "yönetici kendini silemez" testi yazılır ve kırmızı görülür. Sonra `php -l` ve ilgili test çalıştırılır.
- **Rapor:** "Yakalandı: yönetici kendi hesabını silebiliyordu, engel eklendi."

Yapılmayacak olan: doğrudan bir `deleteUser()` yazıp teslim etmek.

Kısa bir T1 raporu örneği: [references/ornek-rapor.md](references/ornek-rapor.md).
