"""Projede hangi doğrulama komutlarının çalıştırılabileceğini bulur ve listeler.

Hiçbir komutu çalıştırmaz, dosya yazmaz; yalnız proje dosyalarına bakar.
Ayarı olup kurulu olmayan araçları ayrıca listeler, önermez.
Kullanım: python dogrulama_komutlari.py [proje kökü]   (verilmezse bulunulan klasör)
"""
from __future__ import annotations

import json
import os
import re
import shutil
import sys
from collections.abc import Iterator
from dataclasses import dataclass
from pathlib import Path

ATLANAN_KLASORLER = {".git", "vendor", "node_modules", ".venv", "venv", "__pycache__", "dist", "build", ".next", "target"}
EN_FAZLA_DERINLIK = 4
NPM_BETIKLERI = ("typecheck", "type-check", "lint", "test")
MAKE_HEDEFLERI = ("check", "lint", "test")
COMPOSER_ANAHTAR = re.compile(r"(test|lint|phpstan|psalm|phpcs|cs|analy[sz]e)", re.I)
CI_KOMUTU = re.compile(
    r"(pytest|phpunit|phpstan|phpcs|psalm|pest|ruff|mypy|flake8|eslint|tsc|vitest|jest"
    r"|(?:npm|pnpm|yarn|bun) (?:run )?(?:test|lint|typecheck|type-check)|composer (?:run-script |run )?test"
    r"|go (?:test|vet)|cargo (?:test|check|clippy)|make (?:test|lint|check))"
)


@dataclass(frozen=True)
class Komut:
    dil: str
    komut: str
    neden: str
    kurulu: bool = True


def _klasorler(kok: Path) -> Iterator[tuple[Path, list[str]]]:
    kok_derinlik = len(kok.parts)
    for klasor, alt_klasorler, dosyalar in os.walk(kok):
        if len(Path(klasor).parts) - kok_derinlik >= EN_FAZLA_DERINLIK:
            alt_klasorler[:] = []
        alt_klasorler[:] = sorted(a for a in alt_klasorler if a not in ATLANAN_KLASORLER)
        yield Path(klasor), dosyalar


def _dosya_var_mi(kok: Path, uzanti: str) -> bool:
    return any(any(d.endswith(uzanti) for d in dosyalar) for _, dosyalar in _klasorler(kok))


def _pytest_klasoru(kok: Path) -> Path | None:
    for klasor, dosyalar in _klasorler(kok):
        if "pytest.ini" in dosyalar or "conftest.py" in dosyalar:
            return klasor
    return None


def _oku(yol: Path) -> str:
    try:
        return yol.read_text(encoding="utf-8")
    except (OSError, UnicodeDecodeError):
        return ""


def _json_betikleri(yol: Path) -> dict[str, object]:
    if not yol.is_file():
        return {}
    try:
        veri = json.loads(_oku(yol))
    except json.JSONDecodeError:
        return {}
    betikler = veri.get("scripts") if isinstance(veri, dict) else None
    return betikler if isinstance(betikler, dict) else {}


def _herhangi(kok: Path, *adlar: str) -> bool:
    return any((kok / ad).exists() for ad in adlar)


def _python_komutu() -> str:
    for ad in ("python", "python3", "py"):
        if shutil.which(ad):
            return ad
    return "python"


def _php(kok: Path) -> list[Komut]:
    sonuc: list[Komut] = []
    if _dosya_var_mi(kok, ".php"):
        sonuc.append(Komut("PHP", "php -l <değişen dosya>", "sözdizimi denetimi, her değişen .php dosyası için"))
    betikler = _json_betikleri(kok / "composer.json")
    for anahtar in betikler:
        if COMPOSER_ANAHTAR.search(anahtar) and not anahtar.startswith(("pre-", "post-")):
            sonuc.append(Komut("PHP", f"composer run-script {anahtar}", "composer.json'daki betik"))
    araclar = (
        ("vendor/bin/phpstan analyse", ("phpstan.neon", "phpstan.neon.dist", "phpstan.dist.neon")),
        ("vendor/bin/phpcs", ("phpcs.xml", "phpcs.xml.dist", ".phpcs.xml", ".phpcs.xml.dist")),
        ("vendor/bin/phpunit", ("phpunit.xml", "phpunit.xml.dist")),
        ("vendor/bin/pest", ("tests/Pest.php",)),
    )
    var_olan = {k.komut for k in sonuc}
    for komut, ayarlar in araclar:
        arac = komut.split()[0].rsplit("/", 1)[1]
        if _herhangi(kok, *ayarlar) and not any(arac in k for k in var_olan):
            kurulu = (kok / komut.split()[0]).exists()
            neden = "ayar dosyası var" if kurulu else "ayar dosyası var ama araç kurulu değil (composer install)"
            sonuc.append(Komut("PHP", komut, neden, kurulu))
    return sonuc


def _python(kok: Path) -> list[Komut]:
    pyproject = _oku(kok / "pyproject.toml")
    setup_cfg = _oku(kok / "setup.cfg")
    python_var = bool(pyproject) or _herhangi(kok, "setup.py", "requirements.txt") or _dosya_var_mi(kok, ".py")
    if not python_var:
        return []
    py = _python_komutu()
    sonuc = [Komut("Python", f"{py} -m py_compile <değişen dosya>", "sözdizimi denetimi, her değişen .py dosyası için")]
    if "[tool.ruff" in pyproject or _herhangi(kok, "ruff.toml", ".ruff.toml"):
        sonuc.append(Komut("Python", "ruff check .", "ruff ayarı var"))
    if "[tool.mypy" in pyproject or "[mypy" in setup_cfg or _herhangi(kok, "mypy.ini", ".mypy.ini"):
        sonuc.append(Komut("Python", "mypy .", "mypy ayarı var"))
    kokte_pytest = (
        "[tool.pytest" in pyproject
        or "[tool:pytest" in setup_cfg
        or _herhangi(kok, "pytest.ini", "conftest.py", "tox.ini")
        or any((kok / "tests").glob("test_*.py"))
    )
    alt_klasor = None if kokte_pytest else _pytest_klasoru(kok)
    if kokte_pytest:
        sonuc.append(Komut("Python", f"{py} -m pytest -q", "test klasörü ya da pytest ayarı var"))
    elif alt_klasor is not None:
        yol = alt_klasor.relative_to(kok).as_posix()
        sonuc.append(Komut("Python", f"{py} -m pytest -q {yol}", f"pytest ayarı {yol}/ içinde"))
    return sonuc


def _paket_yoneticisi(kok: Path) -> str:
    if (kok / "pnpm-lock.yaml").exists():
        return "pnpm"
    if (kok / "yarn.lock").exists():
        return "yarn"
    if _herhangi(kok, "bun.lockb", "bun.lock"):
        return "bun"
    return "npm"


def _js(kok: Path) -> list[Komut]:
    sonuc: list[Komut] = []
    betikler = _json_betikleri(kok / "package.json")
    yonetici = _paket_yoneticisi(kok)
    for ad in NPM_BETIKLERI:
        if ad in betikler:
            sonuc.append(Komut("JS/TS", f"{yonetici} run {ad}", "package.json'daki betik"))
    tip_betigi = any(ad in betikler for ad in ("typecheck", "type-check"))
    if (kok / "tsconfig.json").exists() and not tip_betigi:
        kurulu = any((kok / "node_modules" / ".bin" / ad).exists() for ad in ("tsc", "tsc.cmd"))
        neden = "tsconfig.json var" if kurulu else "tsconfig.json var ama typescript kurulu değil (npm install)"
        sonuc.append(Komut("JS/TS", "node_modules/.bin/tsc --noEmit", neden, kurulu))
    return sonuc


def _ci_satirlari(metin: str) -> Iterator[str]:
    blok_girinti: int | None = None
    for satir in metin.splitlines():
        girinti = len(satir) - len(satir.lstrip())
        temiz = satir.strip()
        if blok_girinti is not None:
            if temiz and girinti > blok_girinti:
                yield temiz
                continue
            blok_girinti = None
        m = re.match(r"^(?:-\s+)?run:\s*(.*)$", temiz)
        if m:
            deger = m.group(1).strip()
            if deger in ("|", ">", "|-", ">-"):
                blok_girinti = girinti
            elif deger:
                yield deger.strip("'\"")
            continue
        if temiz.startswith("- "):
            yield temiz[2:].strip().strip("'\"")


def _ci(kok: Path) -> list[Komut]:
    dosyalar = sorted((kok / ".github" / "workflows").glob("*.y*ml")) + [kok / ".gitlab-ci.yml"]
    sonuc: list[Komut] = []
    gorulen: set[str] = set()
    for dosya in dosyalar:
        if not dosya.is_file():
            continue
        for komut in _ci_satirlari(_oku(dosya)):
            if CI_KOMUTU.search(komut) and "install" not in komut and komut not in gorulen:
                gorulen.add(komut)
                sonuc.append(Komut("CI", komut, f"CI dosyası: {dosya.relative_to(kok).as_posix()}"))
    return sonuc


def _digerleri(kok: Path) -> list[Komut]:
    sonuc: list[Komut] = []
    if (kok / "go.mod").exists():
        sonuc += [Komut("Go", "go vet ./...", "go.mod var"), Komut("Go", "go test ./...", "go.mod var")]
    if (kok / "Cargo.toml").exists():
        sonuc += [Komut("Rust", "cargo check", "Cargo.toml var"), Komut("Rust", "cargo test", "Cargo.toml var")]
    makefile = _oku(kok / "Makefile")
    for hedef in MAKE_HEDEFLERI:
        if re.search(rf"^{hedef}\s*:", makefile, re.M):
            sonuc.append(Komut("Make", f"make {hedef}", "Makefile hedefi"))
    return sonuc


def _hepsi(kok: Path) -> list[Komut]:
    kok = kok.resolve()
    return _php(kok) + _python(kok) + _js(kok) + _digerleri(kok) + _ci(kok)


def bul(kok: Path) -> list[Komut]:
    return [k for k in _hepsi(kok) if k.kurulu]


def eksikler(kok: Path) -> list[Komut]:
    return [k for k in _hepsi(kok) if not k.kurulu]


def _program_yok_notu(komut: str) -> str:
    program = komut.split()[0]
    if "/" in program or program.startswith("<"):
        return ""
    return "" if shutil.which(program) else f"  ({program} bu makinede PATH'te yok)"


def rapor(kok: Path) -> str:
    komutlar = bul(kok)
    eksik = eksikler(kok)
    if not komutlar and not eksik:
        return (
            "Test ya da denetim düzeni bulunamadı.\n"
            "Dilin yerleşik aracıyla küçük bir test dosyası ekle (smoke check), önce kırmızı yandığını gör, sonra çalıştır."
        )
    satirlar = [f"Doğrulama komutları ({kok.resolve()}):"]
    for k in komutlar:
        satirlar.append(f"- [{k.dil}] {k.komut}  — {k.neden}{_program_yok_notu(k.komut)}")
    if eksik:
        satirlar.append("Ayarı var ama kurulu değil (çalıştırma; kurmak bağımlılık işidir, onay ister):")
        satirlar += [f"- [{k.dil}] {k.komut}  — {k.neden}" for k in eksik]
    satirlar.append("Bu liste öneridir: yalnız değişikliğin dokunduğu dillerin komutlarını çalıştır.")
    return "\n".join(satirlar)


def main(argv: list[str]) -> int:
    for akis in (sys.stdout, sys.stderr):
        if hasattr(akis, "reconfigure"):
            akis.reconfigure(encoding="utf-8", errors="replace")
    kok = Path(argv[1]) if len(argv) > 1 else Path.cwd()
    if not kok.is_dir():
        print(f"Klasör bulunamadı: {kok}", file=sys.stderr)
        return 2
    print(rapor(kok))
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
