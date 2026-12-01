from pathlib import Path
import sqlite3
import sys


def test_python_version_is_3_12() -> None:
    assert sys.version_info[:2] == (3, 12), (
        f"Esperado Python 3.12.x para compatibilidade com a Vercel, obtido {sys.version}"
    )
    conn = sqlite3.connect(":memory:")
    try:
        version = conn.execute("SELECT sqlite_version()").fetchone()[0]
        assert version
    finally:
        conn.close()


def test_requirements_excludes_heavy_ml_packages() -> None:
    req_path = Path(__file__).resolve().parent.parent / "requirements.txt"
    content = req_path.read_text(encoding="utf-8").lower()
    forbidden = ("scikit-learn", "scipy", "pandas", "numpy")
    for pkg in forbidden:
        assert pkg not in content, f"Pacote pesado proibido em requirements.txt: {pkg}"
