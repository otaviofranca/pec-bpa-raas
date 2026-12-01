"""Ponto de entrada único (python -m pec_bpa_raas) e caminhos do pacote. Sem banco e sem rede."""
import importlib
import re

import pytest

from pec_bpa_raas import __main__ as cli
from pec_bpa_raas import __version__, caminhos
from pec_bpa_raas.core import banco, extracao


def test_ajuda_lista_todos_os_comandos(capsys):
    assert cli.main([]) == 0
    saida = capsys.readouterr().out
    assert all(nome in saida for nome in cli.COMANDOS) and __version__ in saida


def test_comando_desconhecido_termina_com_erro(capsys):
    assert cli.main(["nao-existe"]) == 2
    assert "Comando desconhecido" in capsys.readouterr().err


def test_versao(capsys):
    assert cli.main(["--version"]) == 0
    assert capsys.readouterr().out.strip() == __version__


@pytest.mark.parametrize("comando", sorted(cli.COMANDOS))
def test_cada_comando_tem_ajuda_propria(comando, capsys):
    assert callable(importlib.import_module(cli.COMANDOS[comando][0]).main)
    with pytest.raises(SystemExit) as saida:
        cli.main([comando, "--help"])
    assert saida.value.code == 0 and f"python -m pec_bpa_raas {comando}" in capsys.readouterr().out


def test_recursos_do_pacote_existem():
    assert (caminhos.PASTA_WEB / "index.html").is_file()
    assert {p.stem for p in caminhos.PASTA_LAYOUTS.glob("*.yml")} == {"bpa", "raas"}
    assert "caps_ad" in {p.stem for p in caminhos.PASTA_CONFIG.glob("*.yml")}
    assert caminhos.RAIZ == caminhos.PACOTE.parents[1] and (caminhos.RAIZ / "pyproject.toml").is_file()


def _consultas_citadas_no_codigo():
    citadas = set(extracao.FONTES_ACOES)
    for arquivo in caminhos.PACOTE.rglob("*.py"):
        citadas |= set(re.findall(r'consulta\(\s*\w+,\s*"(\w+)"', arquivo.read_text(encoding="utf-8")))
    return citadas


def test_toda_consulta_citada_existe_e_toda_consulta_e_usada():
    existentes = {p.stem for p in caminhos.PASTA_SQL.glob("*.sql")}
    citadas = _consultas_citadas_no_codigo()
    assert citadas <= existentes, citadas - existentes
    assert existentes <= citadas, existentes - citadas
    assert all(banco.carrega_sql(nome).strip() for nome in citadas)


def test_pasta_de_saida_por_unidade_e_competencia(tmp_path):
    assert caminhos.pasta_saida("caps_ad", 202610, tmp_path) == tmp_path / "saida" / "caps_ad" / "202610"
