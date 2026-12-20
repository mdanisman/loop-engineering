# Loop Engineering

Yapay zekâ kod ajanları için Türkçe bir çalışma döngüsü. Ajan ilk aklına gelen kodu yazıp "oldu" demek yerine şu sırayla çalışır: önce okur, sonra planlar, kodu yazar, çalıştırıp kanıtlar, en son kısa bir rapor verir.

```
RECON → PLAN → BUILD → VERIFY → (bulgu varsa BUILD) → RAPOR
```

Asıl hedef şu: İş bittiğinde, biri o kodu bozarsa kırmızı yanacak testler projede kalsın.

Claude Code, Codex, Gemini CLI, Cursor, OpenCode ve skill biçimini okuyan öteki ajanlarda çalışır.

## Ne değişir?

- **İş riskine göre ele alınır.** Mekanik düzeltme tek geçişte biter. Silme, giriş ve yetki, ödeme, veritabanı şeması, bağımlılık ya da commit gibi riskli işlerde ajan önce planını gösterir, sen onaylamadan dosyaya dokunmaz. Riskli olmayan işler kaç dosyaya dokunursa dokunsun onay beklemez.
- **İstek maddelere çevrilir.** Ajan isteği test edilebilir maddelere ayırır ve raporda her maddenin kanıtını gösterir.
- **Önce mevcut durum ölçülür.** Ajan koda dokunmadan testleri bir kez çalıştırır; zaten kırık olanları senin işine karıştırmaz. Hata düzeltmede hatayı önce kendisi üretir ve belirtiyi değil kök nedeni düzeltir.
- **"Çalışıyor" demek için kanıt gerekir.** Testler önce yazılır ve anlamlı biçimde kırmızı yandıkları görülür. Yetki ve girdi işlerinde saldırı testi yazılır, eklenen koruma bilerek bozulup testin yakaladığı görülür. Testi zayıflatmak yasaktır. Ajan teslimden önce kendi diff'ini okur.
- **Aynı hatada dönüp durmaz.** Aynı kök nedenli hataya ikinci kez takılırsa durur. Ne denediğini sana yazar ve senin kararını bekler.
- **Güvenlik süzgecinden geçer.** Değişikliğe uyan maddeler uygulanır: yetki, girdi, tip, kaynak, yan etki, entegrasyon ve kurulumsuz çalışma.
- **Rapor kısadır:** Maddeler ve kanıtları, başlangıçtaki test durumu, kırmızı ve yeşil komutlar, ne yakaladığı, ne risk kaldığı.

## Kurulum

Node.js kuruluysa, kullandığın ajanları sorup skill'i onların klasörüne koyar:

```
npx skills add https://github.com/mdanisman/loop-engineering
```

Elle kurmak için `skills/loop-engineering` klasörünü kopyala:

- **Claude Code, bütün projelerde:** `~/.claude/skills/` (Windows'ta `C:\Users\<kullanıcı adın>\.claude\skills\`)
- **Claude Code, tek projede:** Projenin içinde `.claude/skills/`
- **Claude uygulaması ve claude.ai:** Klasörü zip olarak sıkıştır ve Claude'un ayarlarından yükle.

## Her işte açık olsun

Skill'ler ajan gerekli gördüğünde açılır. Döngünün kod değiştiren her istekte çalışmasını istiyorsan, projenin talimat dosyasına (`CLAUDE.md`, `AGENTS.md` ya da `GEMINI.md`) şu satırı ekle:

```
Kod değiştiren her işte loop-engineering skill'ini kullan. Mesaj "FAST:" ile başlıyorsa tek geçiş yap.
```

Döngüyü kısa bir iş için atlamak istersen mesajına `FAST:` ile başla.

## İçindekiler

| Dosya | Ne var |
|---|---|
| `SKILL.md` | Döngü, risk sınıfları, kırmızı önce ve saldırı testi kuralları, devre kesici, güvenlik süzgeci, kesin kurallar, rapor biçimi |
| `references/dogrulama.md` | Dile göre doğrulama komutları, sayıları okuma, test zayıflatma yasağı, çalışan uygulamayı deneme; test yoksa ne yapılır |
| `references/zero-config.md` | Başka sunucuda elle ayar yapmadan çalışma kuralları |
| `references/php.md` | PHP: ortam bağımsızlığı, güvenlik, veri bütünlüğü |
| `references/python.md` | Python: async, kaynak yönetimi, tipler, tehlikeli kalıplar |
| `references/ornek-rapor.md` | Üç örnek: sıradan iş, riskli iş, değişiklik gerekmeyen iş |
| `scripts/dogrulama_komutlari.py` | Projede hangi test ve denetim komutlarının hazır ve kurulu olduğunu listeler; CI dosyalarını da okur, hiçbir komutu çalıştırmaz |

Betik yalnız Python'un kendi kütüphanesini kullanır (3.9 ve üstü).

Betiğin testlerini çalıştırmak için:

```
python -m unittest discover -s tests
```

## Sürümler

**2.0.0**
- Onay dosya sayısına göre değil riske göre istenir; riskli işler tek listede toplandı.
- Yeni adımlar: isteği maddelere çevirme, taban çizgisi, hatayı önce üretme, anlamlı kırmızı, saldırı testi ve korumayı bozarak doğrulama, test zayıflatma yasağı, son diff okuması, değiştirilen fonksiyonu çağıran sayfaları da test etme.
- Ajan onay alamayacağı bir ortamdaysa riskli adımı yapmaz, planı raporda bırakır.
- Güvenlik düzeltmesi: site adresi `Host` ya da `X-Forwarded-*` başlığından körü körüne alınmaz.
- Süzgeç değişikliğe göre uygulanır; ek dosyalar gerektiğinde okunur.
- Betik CI dosyalarını okur, kurulu olmayan aracı önermez, `npx` önermez.

**1.0.0** — ilk sürüm.

## Lisans

MIT
