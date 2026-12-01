"""Verificador de LGPD do Git (tools/verifica_seguranca.py).

Nenhum documento válido aparece escrito neste arquivo: os números de teste são calculados na hora,
para o próprio verificador não acusar os testes.
"""
import shutil
import subprocess

import pytest

import verifica_seguranca as vs
from pec_bpa_raas.core.validadores import cns_valido
from popula_banco_ficticio import cns_ficticio, cpf_ficticio


def _cpf_sem_prefixo_ficticio():
    digitos = list(range(1, 10))
    for tamanho in (9, 10):
        digitos.append(sum(d * (tamanho + 1 - i) for i, d in enumerate(digitos)) * 10 % 11 % 10)
    return "".join(map(str, digitos))


def _cns_sem_prefixo_ficticio():
    return next(c for c in (f"898{n:012d}" for n in range(1000)) if cns_valido(c))


def _git_disponivel():
    if shutil.which("git") is None:
        return False
    return subprocess.run(["git", "rev-parse", "--git-dir"], cwd=vs.RAIZ, capture_output=True).returncode == 0


@pytest.mark.parametrize("caminho", [
    ".env", "config/.env.local", "saida/caps_ad/202610/AA378803.OUT", "referencia_real/qualquer.txt",
    "dados/cnes/3788032_202610.json", "dados/complementos/3788032.json", "PA378803.NOV", "aa378803.out",
    "RELEXP.PRN", "planilha.csv", "inspecao_banco.txt", "C:/Datasus/RAAS3/BANCO/BDRAAS.FDB",
])
def test_caminhos_que_nunca_vao_para_o_git(caminho):
    assert vs.caminho_proibido(caminho)


@pytest.mark.parametrize("caminho", [
    ".env.example", "src/pec_bpa_raas/core/banco.py", "docs/oficiais/Layout_Exportacao_BPA.pdf",
    "dados/sigtap/202611.json", "dados/bdsia.json", "config/caps_ad.yml",
])
def test_caminhos_permitidos(caminho):
    assert vs.caminho_proibido(caminho) is None


def test_acha_cpf_e_cns_validos_e_nao_devolve_o_valor():
    cpf, cns = _cpf_sem_prefixo_ficticio(), _cns_sem_prefixo_ficticio()
    formatado = f"{cpf[:3]}.{cpf[3:6]}.{cpf[6:9]}-{cpf[9:]}"
    achados = vs.achados_no_texto(f"a = '{cpf}'\nb = '{cns}'\nc = '{formatado}'\n")
    assert achados == [(1, "possível CPF"), (2, "possível CNS"), (3, "possível CPF")]
    assert not any(cpf in str(a) or cns in str(a) for a in achados)


def test_ignora_ficticios_invalidos_e_outros_codigos():
    cpf_invalido = _cpf_sem_prefixo_ficticio()[:-1] + str((int(_cpf_sem_prefixo_ficticio()[-1]) + 1) % 10)
    texto = "\n".join([cpf_ficticio(1), cns_ficticio(1000), cpf_invalido, "0301080208", "0" * 14, "20261031"])
    assert vs.achados_no_texto(texto) == []


def test_linha_marcada_como_ficticia_e_liberada():
    assert vs.achados_no_texto(f"valor = '{_cpf_sem_prefixo_ficticio()}'  # {vs.LIBERADO}") == []


def test_acha_segredos_conhecidos():
    texto = "\n".join(["token = 'ghp_" + "a" * 36 + "'", "-----BEGIN " + "PRIVATE KEY-----",
                       "url = 'postgresql://" + "usuario:senha" + "@servidor/banco'"])
    assert [tipo for _, tipo in vs.achados_no_texto(texto)] == ["token do GitHub", "chave privada", "URL de banco com senha"]


def test_confere_caminho_e_conteudo_e_pula_binarios():
    arquivos = {"ok.py": f"x = '{_cpf_sem_prefixo_ficticio()}'".encode(), "figura.png": b"\x89PNG", "dados.bin": b"\0\1"}
    problemas = vs.confere(["saida/x.txt", "ok.py", "figura.png", "dados.bin"], arquivos.__getitem__)
    assert problemas == ["saida/x.txt: saída gerada, com dados de pacientes", "ok.py:1: possível CPF"]


@pytest.mark.skipif(not _git_disponivel(), reason="fora de um repositório Git")
@pytest.mark.parametrize("caminho", [
    ".env", "saida/caps_ad/202610/AA378803.OUT", "referencia_real/AA750139.JAN", "dados/cnes/x.json",
    "dados/complementos/x.json", "PA378803.NOV", "RELEXP.PRN", "planilha.csv", "inspecao_banco.txt",
])
def test_gitignore_protege_os_dados_pessoais(caminho):
    assert subprocess.run(["git", "check-ignore", "-q", caminho], cwd=vs.RAIZ).returncode == 0


@pytest.mark.skipif(not _git_disponivel(), reason="fora de um repositório Git")
def test_gitignore_mantem_o_modelo_do_env():
    assert subprocess.run(["git", "check-ignore", "-q", ".env.example"], cwd=vs.RAIZ).returncode == 1


@pytest.mark.skipif(not _git_disponivel(), reason="fora de um repositório Git")
def test_repositorio_sem_dado_pessoal_nem_segredo(capsys):
    assert vs.main(["--todos"]) == 0, capsys.readouterr().err
