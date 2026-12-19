# Loop Engineering

Yapay zekâ kod ajanları için Türkçe bir çalışma döngüsü. Ajan ilk aklına gelen kodu yazıp "oldu" demek yerine şu sırayla çalışır: önce okur, sonra planlar, kodu yazar, çalıştırıp kanıtlar, en son kısa bir rapor verir.

```
RECON → PLAN → BUILD → VERIFY → (bulgu varsa BUILD) → REPORT
```

Claude Code, Codex, Gemini CLI, Cursor, OpenCode ve skill biçimini okuyan öteki ajanlarda çalışır.

## Ne değişir?

- **İş riskine göre ele alınır.** Tek satırlık düzeltme tek geçişte biter. Silme, ödeme, veritabanı şeması ya da birden çok dosyaya dokunan iş için ajan önce planını gösterir, sen onaylamadan dosyaya dokunmaz.
- **"Çalışıyor" demek için kanıt gerekir.** Ajan doğrulama komutunu gerçekten çalıştırır. Testin hedef kodu gerçekten yakaladığını görmek için önce kırmızı yandığını görür. Çalıştıramadığı şeyi "test edildi" diye sunmaz.
- **Aynı hatada dönüp durmaz.** Aynı hataya ikinci kez takılırsa durur. Ne denediğini sana yazar ve senin kararını bekler.
- **Güvenlik süzgecinden geçer.** Her değişiklik yedi soruyla taranır: yetki, girdi, tip, kaynak, yan etki, entegrasyon ve kurulumsuz çalışma.
- **Rapor üç satırdır:** Ne yakaladı, neyi hangi komutla doğruladı, ne risk kaldı.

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
| `SKILL.md` | Döngü, iş sınıfları, kırmızı önce kuralı, devre kesici, güvenlik süzgeci, kesin kurallar, rapor biçimi |
| `references/dogrulama.md` | Dile göre doğrulama komutları; test yoksa ne yapılır |
| `references/zero-config.md` | Başka sunucuda elle ayar yapmadan çalışma kuralları |
| `references/php.md` | PHP: ortam bağımsızlığı, güvenlik, veri bütünlüğü |
| `references/python.md` | Python: async, kaynak yönetimi, tipler, tehlikeli kalıplar |
| `references/ornek-rapor.md` | Örnek bir rapor |
| `scripts/dogrulama_komutlari.py` | Projede hangi test ve denetim komutlarının hazır olduğunu listeler; hiçbir komutu çalıştırmaz |

Betik yalnız Python'un kendi kütüphanesini kullanır (3.9 ve üstü).

Betiğin testlerini çalıştırmak için:

```
python -m unittest discover -s tests
```

## Lisans

MIT
