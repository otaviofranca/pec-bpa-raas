"""Configuração comum dos testes. Os caminhos de import (src/ e tools/) estão no pyproject.toml."""
import pytest


@pytest.fixture(autouse=True)
def glosas_isoladas(tmp_path, monkeypatch):
    """Nenhum teste lê nem grava as correções de glosa de verdade deste computador."""
    from pec_bpa_raas.core import complementos, glosas
    monkeypatch.setattr(glosas, "PASTA", tmp_path / "glosas_de_teste")
    monkeypatch.setattr(complementos, "PASTA", tmp_path / "glosas_de_teste")
