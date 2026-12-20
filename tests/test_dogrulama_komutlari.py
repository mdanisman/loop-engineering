from __future__ import annotations

import importlib.util
import json
import sys
import tempfile
import unittest
from pathlib import Path

BETIK = Path(__file__).resolve().parent.parent / "skills" / "loop-engineering" / "scripts" / "dogrulama_komutlari.py"


def yukle():
    spec = importlib.util.spec_from_file_location("dogrulama_komutlari", BETIK)
    if spec is None or spec.loader is None:
        raise ImportError(f"betik yok: {BETIK}")
    modul = importlib.util.module_from_spec(spec)
    sys.modules["dogrulama_komutlari"] = modul
    spec.loader.exec_module(modul)
    return modul


class DogrulamaKomutlariTesti(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.m = yukle()

    def setUp(self) -> None:
        self._gecici = tempfile.TemporaryDirectory()
        self.kok = Path(self._gecici.name)

    def tearDown(self) -> None:
        self._gecici.cleanup()

    def yaz(self, yol: str, icerik: str = "") -> None:
        hedef = self.kok / yol
        hedef.parent.mkdir(parents=True, exist_ok=True)
        hedef.write_text(icerik, encoding="utf-8")

    def komutlar(self) -> list[str]:
        return [k.komut for k in self.m.bul(self.kok)]

    def test_bos_proje_komut_vermez(self) -> None:
        self.assertEqual(self.komutlar(), [])

    def test_php_projesi(self) -> None:
        self.yaz("src/Kullanici.php", "<?php\n")
        self.yaz("composer.json", json.dumps({"scripts": {"test": "phpunit", "post-install-cmd": "x", "phpstan": "phpstan analyse"}}))
        self.yaz("phpcs.xml.dist", "<ruleset/>")
        komutlar = self.komutlar()
        self.assertIn("php -l <değişen dosya>", komutlar)
        self.assertIn("composer run-script test", komutlar)
        self.assertIn("composer run-script phpstan", komutlar)
        self.assertNotIn("composer run-script post-install-cmd", komutlar)
        self.assertNotIn("vendor/bin/phpcs", komutlar)
        self.assertEqual([k.komut for k in self.m.eksikler(self.kok)], ["vendor/bin/phpcs"])

    def test_kurulu_php_araci_onerilir(self) -> None:
        self.yaz("a.php", "<?php\n")
        self.yaz("phpstan.neon", "")
        self.yaz("vendor/bin/phpstan", "")
        self.assertIn("vendor/bin/phpstan analyse", self.komutlar())
        self.assertEqual(self.m.eksikler(self.kok), [])

    def test_vendor_ve_node_modules_taranmaz(self) -> None:
        self.yaz("vendor/paket/a.php", "<?php\n")
        self.yaz("node_modules/paket/b.py", "")
        self.assertEqual(self.komutlar(), [])

    def test_python_projesi(self) -> None:
        self.yaz("pyproject.toml", "[tool.ruff]\nline-length = 100\n\n[tool.mypy]\nstrict = true\n")
        self.yaz("tests/test_a.py", "def test_a():\n    assert True\n")
        komutlar = self.komutlar()
        self.assertIn("python -m py_compile <değişen dosya>", komutlar)
        self.assertIn("ruff check .", komutlar)
        self.assertIn("mypy .", komutlar)
        self.assertIn("python -m pytest -q", komutlar)

    def test_alt_klasordeki_pytest(self) -> None:
        self.yaz("core/pytest.ini", "[pytest]\n")
        self.yaz("core/tests/test_a.py", "def test_a():\n    assert True\n")
        komutlar = self.komutlar()
        self.assertIn("python -m pytest -q core", komutlar)
        self.assertNotIn("python -m pytest -q", komutlar)

    def test_node_projesi_paket_yoneticisini_secer(self) -> None:
        self.yaz("package.json", json.dumps({"scripts": {"test": "vitest", "lint": "eslint .", "dev": "vite"}}))
        self.yaz("pnpm-lock.yaml", "")
        self.yaz("tsconfig.json", "{}")
        komutlar = self.komutlar()
        self.assertIn("pnpm run test", komutlar)
        self.assertIn("pnpm run lint", komutlar)
        self.assertNotIn("pnpm run dev", komutlar)
        self.assertFalse(any("npx" in k for k in komutlar))
        self.assertIn("tsc", [k.komut for k in self.m.eksikler(self.kok)][0])

    def test_yerel_tsc_onerilir(self) -> None:
        self.yaz("tsconfig.json", "{}")
        self.yaz("node_modules/.bin/tsc", "")
        self.assertIn("node_modules/.bin/tsc --noEmit", self.komutlar())

    def test_ci_dosyalari_okunur(self) -> None:
        self.yaz(".github/workflows/ci.yml", "jobs:\n  t:\n    steps:\n      - run: npm ci\n      - run: vendor/bin/phpunit --testdox\n      - name: x\n        run: |\n          ruff check src\n")
        self.yaz(".gitlab-ci.yml", "test:\n  script:\n    - pip install pytest ruff\n    - python -m pytest -q tests/birim\n")
        ci = [k.komut for k in self.m.bul(self.kok) if k.dil == "CI"]
        self.assertIn("vendor/bin/phpunit --testdox", ci)
        self.assertIn("ruff check src", ci)
        self.assertIn("python -m pytest -q tests/birim", ci)
        self.assertNotIn("npm ci", ci)
        self.assertFalse(any("pip install" in k for k in ci))

    def test_python_yoksa_py_onerilir(self) -> None:
        self.yaz("a.py", "")
        eski = self.m.shutil.which
        self.m.shutil.which = lambda ad: "C:/py.exe" if ad == "py" else None
        try:
            komutlar = self.komutlar()
        finally:
            self.m.shutil.which = eski
        self.assertIn("py -m py_compile <değişen dosya>", komutlar)

    def test_typecheck_betigi_varsa_tsc_tekrarlanmaz(self) -> None:
        self.yaz("package.json", json.dumps({"scripts": {"typecheck": "tsc --noEmit"}}))
        self.yaz("tsconfig.json", "{}")
        self.yaz("node_modules/.bin/tsc", "")
        komutlar = self.komutlar()
        self.assertIn("npm run typecheck", komutlar)
        self.assertFalse(any("tsc --noEmit" in k and "run" not in k for k in komutlar))

    def test_bozuk_package_json_cokertmez(self) -> None:
        self.yaz("package.json", "{bozuk")
        self.assertEqual(self.komutlar(), [])

    def test_go_rust_make(self) -> None:
        self.yaz("go.mod", "module x\n")
        self.yaz("Cargo.toml", "[package]\n")
        self.yaz("Makefile", "test:\n\tgo test ./...\nlint: x\nbuild:\n")
        komutlar = self.komutlar()
        for beklenen in ("go vet ./...", "go test ./...", "cargo check", "cargo test", "make test", "make lint"):
            self.assertIn(beklenen, komutlar)
        self.assertNotIn("make build", komutlar)

    def test_cikti_metni(self) -> None:
        self.yaz("go.mod", "module x\n")
        metin = self.m.rapor(self.kok)
        self.assertIn("go test ./...", metin)
        bos = Path(self._gecici.name) / "bos"
        bos.mkdir()
        self.assertIn("smoke", self.m.rapor(bos))


if __name__ == "__main__":
    unittest.main()
