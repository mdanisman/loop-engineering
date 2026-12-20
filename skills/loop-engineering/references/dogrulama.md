# Doğrulama komutları

## Hangi komutlar var?

Projenin talimat dosyasında (`CLAUDE.md`, `AGENTS.md`) bir komut yazıyorsa o geçerlidir. Yoksa skill klasöründeki betik proje dosyalarına bakıp listeyi çıkarır:

```
python <skill klasörü>/scripts/dogrulama_komutlari.py <proje kökü>
```

Betik `composer.json`, `package.json`, `pyproject.toml`, `Makefile` ve CI dosyalarını (`.github/workflows/*.yml`, `.gitlab-ci.yml`) okur. Yalnız projede gerçekten kurulu olan araçları önerir. Komut çalıştırmaz, dosya yazmaz.

Önerilenlerden yalnız **değişikliğin dokunduğu dile ait olanları** çalıştır. Kurulu olmayan bir aracı kurmaya kalkma; bağımlılık eklemek onay ister.

## Dile göre kontroller

Bu liste tektir; skill'in başka yerinde ayrı bir liste yok.

| Dil | Her değişiklikte | Projede kuruluysa |
|---|---|---|
| PHP | `php -l <dosya>` | `vendor/bin/phpstan analyse`, `vendor/bin/phpcs --standard=PSR12`, `vendor/bin/phpunit` ya da `composer test` |
| Python | `python -m py_compile <dosya>` | `ruff check .`, `mypy .`, `python -m pytest -q` |
| JS/TS | — | `node_modules/.bin/tsc --noEmit`, `node_modules/.bin/eslint <dosya>`, `npm test` |
| Go | `go vet ./...` | `go test ./...` |
| Rust | `cargo check` | `cargo test` |

`npx` ile çalışan bir komut, araç kurulu değilse internetten indirir. Bu yüzden yerel yolu (`node_modules/.bin/...`) ya da `npm run` betiğini kullan.

## Sayıları oku

- Çıktıdaki geçen, kalan ve atlanan test sayısını rapora yaz.
- "0 test çalıştı", "no tests ran", "collected 0 items" başarısızlıktır: test bulunamamış ya da yanlış klasörde aranmıştır.
- Atlanan (skipped) test sayısı tabana göre arttıysa nedenini yaz.
- Çıkış kodunu boruyla kesme. Kodu okuyacağın komutu boru olmadan çalıştır.

## Test yoksa

Projede test düzeni yoksa küçük bir test dosyası ekle: dilin yerleşik aracıyla (`unittest`, düz bir `php tests/...php` betiği gibi), hata varsa sıfırdan farklı bir kodla çıkan bir dosya. Yeni bir test çerçevesi kurmak bağımlılık eklemektir ve onay ister. Eklediğin dosyayı raporda belirt.

## Test zayıflatma yasağı

Testi geçirmek için testi değiştirmek yasaktır:

- Test silmek, yorum satırına almak, `skip` / `xfail` / `markTestSkipped` eklemek.
- Kontrolü gevşetmek (`assertEquals` yerine `assertNotNull` gibi) ya da beklenen değeri kodun yeni çıktısına uydurmak.
- `@ts-ignore`, `# type: ignore`, `# noqa`, `phpstan-ignore`, `eslint-disable` eklemek.
- Zaman aşımını ya da bekleme süresini büyütmek.

Bir test gerçekten yanlışsa (istenen davranış değiştiyse) bunu raporda gerekçesiyle yaz.

## Çalışan uygulama

Sayfa, form ya da uç nokta değiştiyse:

1. Uygulamayı çalıştır (örneğin `php -S 127.0.0.1:8000 -t public`).
2. Etkilenen her sayfayı iste. Değiştirdiğin fonksiyonu çağıran sayfaları da say.
3. Sunucu günlüğünde `Warning`, `Notice`, `Deprecated`, `Fatal` olmamalı.
4. Tarayıcı aracın varsa konsolda hata, ağda başarısız istek olmamalı; 375 piksel genişlikte de bak.
5. İşin bitince başlattığın sunucuyu kapat.

## Çalıştıramadığın durumlar

Bazı şeyler bulunduğun ortamda denenemez: başka bir sunucunun ayarları, gerçek ödeme, GPU'suz makine gibi. Bunları raporda şöyle işaretle:

```
Doğrulama: static inference — <komut ya da senaryo> çalıştırılamadı
```

"Test edildi" demek yalnız komutu gerçekten çalıştırıp çıktısını gördüğünde serbest.
