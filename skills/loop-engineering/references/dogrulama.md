# Doğrulama komutları

Projede hangi komutların hazır olduğunu bilmiyorsan, şu betik proje dosyalarına bakıp listeyi çıkarır:

```
python scripts/dogrulama_komutlari.py <proje kökü>
```

Betik `composer.json`, `package.json`, `pyproject.toml`, `Makefile` gibi dosyaları okur. Komut çalıştırmaz, dosya yazmaz.

Bulduğu komutlardan yalnız **değişikliğin dokunduğu dile ait olanları** çalıştır. Projenin talimat dosyasında (`CLAUDE.md`, `AGENTS.md`) farklı bir komut yazıyorsa o geçerlidir.

## Dile göre en az kontrol

| Dil | Her değişiklikte | Varsa |
|---|---|---|
| PHP | `php -l <dosya>` | `vendor/bin/phpstan analyse`, `vendor/bin/phpcs --standard=PSR12`, `vendor/bin/phpunit` ya da `composer run-script test` |
| Python | `python -m py_compile <dosya>` | `ruff check .`, `mypy .`, `python -m pytest -q <ilgili test>` |
| JS/TS | — | `npx tsc --noEmit`, `npx eslint <dosya>`, `npm run test` |
| Go | `go vet ./...` | `go test ./<paket>/...` |
| Rust | `cargo check` | `cargo test` |

## Test yoksa: smoke check

Projede test düzeni yoksa değişikliği doğrulayan küçük bir betik yaz. Betik, değişen fonksiyonu gerçek girdiyle çağırıp sonucu kontrol eder ve hata varsa sıfırdan farklı bir kodla çıkar.

Kırmızı önce kuralı burada da geçerli:

1. Betiği değişiklikten önce çalıştır ve başarısız olduğunu gör.
2. Bu mümkün değilse hedef kodu geçici olarak boz, betiğin yakaladığını gör, bozmayı geri al.

Betik geçici bir dosyaya yazılır; projeye yalnız kullanıcı isterse eklenir.

## Çalıştıramadığın durumlar

Bazı şeyler bulunduğun ortamda denenemez: başka bir sunucunun ayarları, gerçek ödeme, GPU'suz makine gibi. Bunları raporda şöyle işaretle:

```
Doğrulama: static inference — <komut ya da senaryo> çalıştırılamadı
```

"Test edildi" demek yalnız komutu gerçekten çalıştırıp çıktısını gördüğünde serbest.
