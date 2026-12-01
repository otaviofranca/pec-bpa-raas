import pathlib
import sys

import pytest

RAIZ = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(RAIZ))
sys.path.insert(0, str(RAIZ / "tools"))


@pytest.fixture(autouse=True)
def glosas_isoladas(tmp_path, monkeypatch):
    """Nenhum teste lê nem grava as correções de glosa de verdade deste computador."""
    from core import complementos, glosas
    monkeypatch.setattr(glosas, "PASTA", tmp_path / "glosas_de_teste")
    monkeypatch.setattr(complementos, "PASTA", tmp_path / "glosas_de_teste")
