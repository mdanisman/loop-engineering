# PHP kuralları

Değişiklik PHP dosyasına dokunuyorsa döngüye ek olarak bunlar geçerli. Projenin kendi düzeni farklıysa projeninki kazanır.

## Ortam bağımsızlığı

- Yol her zaman `__DIR__` üzerinden çözülür. `$_SERVER['DOCUMENT_ROOT']`, `getcwd()` ve `realpath('.')` tek başına güvenilmez: cron ve komut satırında farklı sonuç verirler.
- Site adresi çalışma anında türetilir: `$_SERVER['HTTPS']`, `HTTP_HOST`, `SCRIPT_NAME`. Proxy arkasında `X-Forwarded-Proto` da kontrol edilir. Koda alan adı yazılmaz.
- `mod_rewrite` zorunlu tutulmaz. Rewrite yoksa sorgu dizesiyle (`?r=...`) çalışan bir yedek yönlendirici olur.
- Yazılabilir klasör varsayılmaz. Hedef `is_writable()` ile denenir; değilse `sys_get_temp_dir()` kullanılır ve durum loglanır.
- İsteğe bağlı bileşenler yoklanır: `extension_loaded('gd')`, `function_exists('curl_init')`, `class_exists(...)`. Yoksa özellik devre dışı kalır, fatal error oluşmaz.
- `ini_set` başarısız olabilir; dönüş değeri kontrol edilir. Hata `@` ile bastırılmaz: PHP 8'de kapatılmış bir fonksiyon `Error` fırlatır ve `@` bunu yakalamaz.
- Gereken PHP sürümü `composer.json`'da ve uygulama açılırken açıkça kontrol edilir.

## Kod standardı

- `declare(strict_types=1);`, PSR-12, PSR-4 autoload. `<?` kısa etiketi kullanılmaz. Yalnız PHP içeren dosyalarda kapanış `?>` olmaz.
- Hata bastırma operatörü `@` yasak. Hata yönetimi `die()` ya da `exit()` ile yapılmaz: exception fırlatılır, üst katmanda yakalanır.
- Canlıda hata ekrana basılmaz. Hata loglanır, kullanıcıya genel bir mesaj gösterilir.

## Güvenlik

- Veritabanına yalnız PDO ve prepared statement ile erişilir; sorgu string birleştirerek kurulmaz. Tablo ya da kolon adı dinamikse izin verilen adlar listesinden seçilir.
- HTML çıktısı `htmlspecialchars($v, ENT_QUOTES | ENT_SUBSTITUTE, 'UTF-8')` ile basılır. JSON çıktısında `JSON_HEX_TAG | JSON_HEX_AMP | JSON_UNESCAPED_UNICODE` kullanılır.
- Durum değiştiren her POST isteğinde CSRF token `hash_equals` ile doğrulanır. Girişten sonra `session_regenerate_id(true)` çağrılır.
- Parola için `password_hash` ve `password_verify` kullanılır. Token için `random_bytes` ve `bin2hex` kullanılır. `rand()`, `uniqid()` ve `md5()` kimlik ya da token üretmek için kullanılmaz.
- Kullanıcıdan gelen dosya yolunda `realpath()` alınır ve yolun izinli klasörle başladığı kontrol edilir.
- Dosya yüklemede tür `finfo` ile tespit edilir, uzantıya güvenilmez. Hedef klasörde PHP çalıştırma kapatılır, dosya adı yeniden üretilir.
- `shell_exec` ya da `exec` gerekiyorsa her argüman `escapeshellarg` ile verilir. Ama önce PHP'nin kendi fonksiyonlarında bir karşılık aranır.

## Veri bütünlüğü

- Dosya yazımı atomik olur: önce geçici dosyaya yazılır, sonra `rename()` ile yerine taşınır. Var olan dosyanın üstüne doğrudan yazılmaz.
- Aynı dosyaya aynı anda erişim ihtimali varsa `flock()` kullanılır.
- Birden çok adımlı veritabanı işlemi transaction içinde yapılır; `catch` bloğunda `rollBack()` çağrılır.
- Büyük sonuç kümelerinde satırlar `fetch()` ile tek tek okunur; `fetchAll()` kullanılmaz.
