# Zero-config: kurulumsuz çalışma

Hedef: Yazılım başka bir sunucuya, başka bir klasöre ya da başka bir sürüme taşındığında elle ayar yapmadan çalışmalı. Ayar isteyen her adım, müşterinin takılacağı bir adımdır.

**En tehlikeli hata sessiz başarısızlıktır.** Hata gösteren bir özellik düzeltilir; sessizce çalışmayan özellik ise fark edilmeden kullanıcı kaybettirir.

Bir özellik dışarıdan bir kuruluma (cron, kuyruk işçisi, üçüncü taraf servis) bağlıysa:

- Varsayılan mod o kurulum **olmadan** çalışmalı.
- Gelişmiş mod açılıp ön koşul eksikse yönetim panelinde uyarı çıkmalı.
- Hiçbir durumda sessizce başarısız olmamalı.

## Yasak

- Mutlak dosya yolu (`C:\xampp\…`, `/var/www/…`).
- Koda yazılmış alan adı, şema (http/https), port ya da klasör adı.
- "Bu klasör yazılabilir" varsayımı.
- Belirli bir web sunucusu ya da `mod_rewrite` zorunluluğu.
- `ini_set` gibi ayar çağrılarının başarılı olduğu varsayımı. Barındırma firması bazı fonksiyonları kapatmış olabilir.
- Geliştirme makinesine özgü her şey: kullanıcı adı, sürücü harfi, yerel servis adresi.

## Zorunlu

- Yollar her zaman dosyanın kendi konumuna göre çözülür: PHP'de `__DIR__`, Python'da `Path(__file__).resolve().parent`, Windows `.bat` dosyalarında `%~dp0`. `getcwd()` ve çalışma klasörü varsayımı cron ve komut satırında farklı sonuç verir.
- Ayar okuma sırası: ortam değişkeni → ayar dosyası → güvenli varsayılan.
- İsteğe bağlı bileşen önce yoklanır: `extension_loaded('gd')`, `function_exists('curl_init')`, `shutil.which('ffmpeg')`. Yoksa özellik kibarca devre dışı kalır, uygulama çökmez.
- Yazma hedefi önce `is_writable` ile denenir. Önbellek gibi kaybolabilecek veri için geçici klasöre düşülebilir ve bu durum loglanır. Kalıcı veri (kayıt, yükleme, ayar) geçici klasöre sessizce yazılmaz; açık bir hata ve yönetim panelinde uyarı verilir.
- Site adresi koda yazılmaz ama `Host` ya da `X-Forwarded-*` başlığından da körü körüne alınmaz: bu başlıkları istek gönderen herkes değiştirebilir. Bağlantı, parola sıfırlama e-postası ve yönlendirme gibi işlerde adres şu sırayla bulunur: ayar ya da ortam değişkeni → izin verilen alan adları listesiyle karşılaştırılmış `Host` başlığı. `X-Forwarded-Proto` ve `X-Forwarded-Host` yalnız istek güvenilen bir vekil sunucudan (ayarda listelenmiş IP) geliyorsa okunur.
- PHP'de yol, `$_SERVER['DOCUMENT_ROOT']` ya da `getcwd()` ile değil `__DIR__` ile çözülür.
- Kurulum gerekiyorsa tek sayfalık bir öz denetim olur: eksik eklenti, yazılamayan klasör ve veritabanı bağlantısı tek yerde raporlanır.

## Doğrulama sınırı

`.htaccess`, kapatılmış fonksiyonlar, dosya izinleri gibi konular çoğu zaman gerçek ortamda denenemez. Denenemediyse raporda `Doğrulama: static inference` diye işaretle, "test edildi" deme.
