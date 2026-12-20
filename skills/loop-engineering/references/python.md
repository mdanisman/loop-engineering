# Python kuralları

Değişiklik Python dosyasına dokunuyorsa VERIFY'de bunları da tara. Kurallar **yalnız değiştirdiğin ya da eklediğin satırlara** uygulanır; dokunmadığın eski kodu bu yüzden yeniden yazma, gördüğünü rapora öneri olarak yaz. Bulgu varsa BUILD'e dön. Projenin kendi düzeni farklıysa projeninki kazanır.

## Tartışmasız düzeltilecekler

- Async bir fonksiyonun içinde bloklayan senkron işlem. `time.sleep` yerine `asyncio.sleep`, `requests` yerine `httpx.AsyncClient`, senkron veritabanı sürücüsü yerine async sürücü kullanılır.
- Koda gömülü sır: API anahtarı ya da bağlantı adresi.
- Kullanıcı girdisiyle tehlikeli çağrılar: `eval`, `exec`, `pickle.loads`, `yaml.load` (yerine `yaml.safe_load`), `subprocess(..., shell=True)`.
- `await` edilmeyen coroutine. Referansı tutulmayan `create_task` da bu sınıfta: çöp toplayıcı görevi silebilir, bu yüzden görev bir kümede tutulur.

## Tehlikeli kalıplar

- Değiştirilebilir varsayılan argüman (`def f(x=[])`). Yerine `None` verilir, liste fonksiyonun içinde oluşturulur.
- Çıplak ya da çok geniş `except:`. Belirli exception yakalanır, bağlam korunur (`raise ... from e`), hata sessizce yutulmaz.
- Gölgelenen yerleşik adlar (`list`, `id`, `type`), gizli global durum, çalışma anında monkey patch.
- `os.path` yerine `pathlib`. `os.path` kullanılıyorsa nedeni yazılır.

## Kaynak ve eşzamanlılık

- Dosya, socket, veritabanı bağlantısı ve HTTP istemcisi (`httpx`, `aiohttp`) `with` bloğu içinde ya da açık bir `close()` ile kapatılır. Uzun ömürlü istemci modül düzeyinde bir kez oluşturulur.
- Generator yalnız bir kez dolaşılabilir; ikinci kez dolaşılacağı varsayılmaz.
- Paylaşılan ve değiştirilebilir bir durumu birden çok iş aynı anda kullanıyorsa kilit konur ya da durum değiştirilemez yapılır.
- Dosya yazımı atomik olur: önce `tempfile` ile geçici dosyaya yazılır, sonra `os.replace()` ile yerine konur.

## Tipler

- Public fonksiyonlarda tip ipucu zorunlu. `Optional[X]` dönen bir değer `None` kontrolü yapılmadan kullanılmaz.
- `Any` kaçış yolu değil; kullanılıyorsa nedeni yazılır.

## Paketler

- Bağımlılık sürümleri sabitlenir: `==` ya da kilit dosyası. Joker sürüm ve git üzerinden kurulum gerekçesiz kullanılmaz.
- Döngüsel import ve göreli import kötüye kullanımı taranır.

## Canlı ortam (backend)

- `print()` yerine `logging` kullanılır, tercihen yapılandırılmış JSON log.
- Exception loglarında `exc_info=True` olur. İstek kimliği istek boyunca taşınır.
- Ayarlar uygulama açılırken doğrulanır (örneğin `pydantic-settings`), ilk kullanımda değil.

## Performans

Kanıtsız performans yorumu yapılmaz. O(n²) döngü, N+1 sorgu, döngü içinde disk ya da ağ işlemi, gereksiz kopya gibi bulgular kod satırı gösterilerek raporlanır.
