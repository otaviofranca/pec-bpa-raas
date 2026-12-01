"""Ida e volta com os arquivos de produção antigos, de referencia_real/ (2020/2021).

Lê os arquivos com as specs e funções do próprio sistema, adaptadas ao layout antigo, para
validar a leitura dos layouts. É pulado quando a pasta não existe.

LGPD: as linhas ficam dentro de `resumo`, que devolve só contagens e nomes de campo.
Qualquer exceção ali dentro é trocada por uma mensagem sem detalhes, porque a mensagem de um
erro de conversão traria o valor do campo. Não rode este arquivo com `pytest -l`.
"""
import collections
import dataclasses
import datetime as dt
import functools
import pathlib

import pytest

from pec_bpa_raas.core.controle import controle_bpa, controle_raas
from pec_bpa_raas.core.layout import Campo, Linha, carrega_layout, formata_campo, interpreta_linha
from pec_bpa_raas.core.relatorio import Relatorio
from pec_bpa_raas.core.validadores import cbo_valido, cid_valido, cns_valido, normaliza_cid, sigtap_valido

PASTA = pathlib.Path(__file__).resolve().parent.parent / "referencia_real"
MARCADORES = {b"01#BPA#": "bpa", b"01#RAS#": "raas"}
MESES = "JAN FEV MAR ABR MAI JUN JUL AGO SET OUT NOV DEZ".split()
CRLF = "\r\n"

# Onde o layout antigo termina: (último campo em comum, tamanho da linha sem CR+LF).
ANTIGO = {"bpa": {"01": ("cbc_versao", 126), "02": ("prd_org", 48), "03": ("prd_ine", 338)},
          "raas": {"01": ("cbc_bdversao", 144), "15": ("ras_email", 395), "16": ("ras_local_realizacao", 99)}}

# Medido nos 14 arquivos. Quantos valores são inválidos porque os dados antigos já vieram assim.
INVALIDOS_CONHECIDOS = {"bpa": {"prd_dtaten": 1}, "raas": {"ras_dtiinval": 8, "ras_dtexec": 2}}
# Campos que o sistema grava diferente do arquivo antigo, de propósito:
# cbc_dst: maiúsculas; prd_nmpac e prd_end_pcnte: espaço duplo normalizado; prd_num_pcnte: vazio vira SN;
# filler: o PDF atual pede zeros; resto_antigo: filler não ASCII; datas: brancos no meio do valor.
DIFERENCAS_ACEITAS = {"bpa": {"cbc_dst", "prd_nmpac", "prd_end_pcnte", "prd_num_pcnte"},
                      "raas": {"cbc_dst", "filler", "resto_antigo", "ras_dtiinval", "ras_dtexec"}}
CONTROLE_RAAS_SEM_FECHAR = {"AA750139.JAN", "AA365187.JAN"}  # docs/pendencias_fms.md, item 3.


def _layout_antigo(sistema):
    atual = carrega_layout(sistema)
    return {tipo: _linha_antiga(atual[tipo], ultimo, tamanho) for tipo, (ultimo, tamanho) in ANTIGO[sistema].items()}


def _linha_antiga(linha, ultimo, tamanho):
    indice = next(i for i, c in enumerate(linha.campos) if c.nome == ultimo)
    campos = list(linha.campos[:indice + 1])
    if campos[-1].fim > tamanho:
        campos[-1] = dataclasses.replace(campos[-1], fim=tamanho)
    elif campos[-1].fim < tamanho:
        campos.append(Campo("resto_antigo", campos[-1].fim + 1, tamanho, "ALFA", caracteres="", maiusculas=False))
    campos.append(Campo("fim_antigo", tamanho + 1, tamanho + 2, "CRLF"))
    return Linha(linha.sistema, linha.tipo, campos)


def _digitos(valor):
    return valor.isdigit()


def _data(valor):
    try:
        dt.datetime.strptime(valor, "%Y%m%d")
    except ValueError:
        return False
    return True


def _sexo(valor):
    return valor in ("M", "F")


def _cid(valor):
    return cid_valido(normaliza_cid(valor))


def _opcional(regra):
    return lambda valor: not valor.strip() or regra(valor.strip())


REGRAS = {
    ("bpa", "02"): {"prd_cnes": _digitos, "prd_cmp": _digitos, "prd_cbo": _opcional(cbo_valido), "prd_flh": _digitos,
                    "prd_seq": _digitos, "prd_pa": sigtap_valido, "prd_idade": _digitos, "prd_qt": _digitos},
    ("bpa", "03"): {"prd_cnes": _digitos, "prd_cmp": _digitos, "prd_cnsmed": cns_valido, "prd_cbo": cbo_valido,
                    "prd_dtaten": _data, "prd_flh": _digitos, "prd_seq": _digitos, "prd_pa": sigtap_valido,
                    "prd_cnspac": _opcional(cns_valido), "prd_sexo": _opcional(_sexo), "prd_ibge": _opcional(_digitos),
                    "prd_cid": _opcional(_cid), "prd_idade": _digitos, "prd_qt": _digitos, "prd_dtnasc": _opcional(_data),
                    "prd_raca": _opcional(_digitos)},
    ("raas", "15"): {"ras_coduf": _digitos, "ras_cmp": _digitos, "ras_codcnes": _digitos, "ras_cnspct": cns_valido,
                     "ras_dtiinval": _data, "ras_datanascim": _data, "ras_sexopcnte": _sexo, "ras_total_acoes": _digitos,
                     "pap_cidp": _opcional(_cid)},
    ("raas", "16"): {"ras_coduf": _digitos, "ras_cmp": _digitos, "ras_codcnes": _digitos, "ras_cnspct": cns_valido,
                     "ras_dtiinval": _data, "ras_acao": sigtap_valido, "ras_cbo": cbo_valido, "ras_cns": cns_valido,
                     "ras_dtexec": _data, "ras_srv": _digitos, "ras_class": _digitos, "ras_qtd": _digitos},
}


def _inteiros_validos(*valores):
    return all(v.strip().isdigit() for v in valores)


def _sem_detalhes(funcao):
    @functools.wraps(funcao)
    def protegida(*args):
        try:
            return funcao(*args)
        except Exception:  # noqa: BLE001 - a mensagem original pode trazer trecho de arquivo real
            raise AssertionError("Falha interna na leitura; detalhes omitidos (LGPD)") from None
    return protegida


def _resumo_bpa(cab, registros, r):
    corpo = [c for c in registros if c[0] in ("02", "03")]
    producao = [(v["prd_pa"], v["prd_qt"]) for _, v in corpo if _inteiros_validos(v["prd_pa"], v["prd_qt"])]
    folhas = {tipo: {v["prd_flh"] for t, v in corpo if t == tipo} for tipo in ("02", "03")}
    r["controle_ok"] = int(cab["cbc_smt_vrf"]) == controle_bpa(producao)
    r["contador_linhas_ok"] = int(cab["cbc_lin"]) == len(corpo) + 1
    r["contador_folhas_ok"] = int(cab["cbc_flh"]) == len(folhas["02"]) + len(folhas["03"])
    r["seq_fora_do_limite"] = sum(1 for t, v in corpo if not 1 <= int(v["prd_seq"]) <= (20 if t == "02" else 99))


def _resumo_raas(cab, registros, r):
    acoes, pacientes, atual, sem_vinculo, total_errado, orfas, n = [], [], None, 0, 0, 0, 0
    for tipo, v in registros:
        if tipo == "15":
            total_errado += atual is not None and int(atual["ras_total_acoes"]) != n
            atual, n = v, 0
            pacientes.append((v["ras_codcnes"], v["ras_cnspct"]))
        elif atual is None:
            orfas += 1
        else:
            n += 1
            sem_vinculo += (v["ras_cnspct"], v["ras_dtiinval"]) != (atual["ras_cnspct"], atual["ras_dtiinval"])
            acoes.append((v["ras_acao"], v["ras_qtd"]))
    total_errado += atual is not None and int(atual["ras_total_acoes"]) != n
    validas = [a for a in acoes if _inteiros_validos(*a)]
    r["controle_ok"] = int(cab["cbc_smt_vrf"]) == controle_raas(validas, pacientes)
    r["contador_linhas_ok"] = int(cab["cbc_lin"]) == len(pacientes)
    r.update(acao_sem_vinculo=sem_vinculo, total_acoes_errado=total_errado, acao_orfa=orfas)


def _reconstrucao(linha, valores, rel):
    return [c.nome for c in linha.campos if c.tipo != "CRLF" and formata_campo(c, valores[c.nome], "x", rel) != valores[c.nome]]


@_sem_detalhes
def resumo(caminho, sistema):
    """Devolve só contagens e nomes de campo de um arquivo real."""
    bruto = caminho.read_bytes()
    texto, layout = bruto.decode("latin-1"), _layout_antigo(sistema)
    r = {"arquivo": caminho.name, "sistema": sistema, "tamanho_errado": 0, "invalidos": collections.Counter(),
         "reconstrucao_difere": collections.Counter(), "linhas": collections.Counter(), "tipo_desconhecido": 0}
    r["crlf_ok"] = bruto.endswith(b"\r\n") and bruto.count(b"\n") == bruto.count(b"\r\n") == bruto.count(b"\r")
    registros, rel = [], Relatorio()
    for linha in texto.split(CRLF)[:-1]:
        tipo = linha[:2]
        r["linhas"][tipo] += 1
        if tipo not in layout:
            r["tipo_desconhecido"] += 1
            continue
        spec = layout[tipo]
        if len(linha) + 2 != spec.tamanho_total:
            r["tamanho_errado"] += 1
            continue
        valores = interpreta_linha(spec, linha + CRLF)
        registros.append((tipo, valores))
        for campo, regra in REGRAS.get((sistema, tipo), {}).items():
            r["invalidos"][campo] += not regra(valores[campo])
        r["reconstrucao_difere"].update(_reconstrucao(spec, valores, rel))
    cabecalhos = [v for t, v in registros if t == "01"]
    r["um_cabecalho_no_inicio"] = len(cabecalhos) == 1 and registros[0][0] == "01"
    cab = cabecalhos[0]
    r["mes_ok"] = MESES[int(cab["cbc_mvm"][4:]) - 1] == caminho.suffix[1:].upper()
    (_resumo_bpa if sistema == "bpa" else _resumo_raas)(cab, registros[1:], r)
    r["invalidos"] = collections.Counter({k: v for k, v in r["invalidos"].items() if v})
    return r


def _arquivos():
    if not PASTA.is_dir():
        return []
    achados = []
    for caminho in sorted(p for p in PASTA.rglob("*") if p.is_file()):
        with open(caminho, "rb") as f:
            sistema = MARCADORES.get(f.read(7))
        if sistema:
            achados.append((caminho, sistema))
    return achados


@pytest.fixture(scope="module")
def resumos():
    if not PASTA.is_dir():
        pytest.skip("referencia_real/ não existe nesta máquina")
    return [resumo(caminho, sistema) for caminho, sistema in _arquivos()]


def _do_sistema(resumos, sistema):
    return [r for r in resumos if r["sistema"] == sistema]


def test_encontra_todos_os_arquivos(resumos):
    assert (len(_do_sistema(resumos, "bpa")), len(_do_sistema(resumos, "raas"))) == (9, 5)


@pytest.mark.parametrize("zerado", ["tamanho_errado", "tipo_desconhecido"])
def test_todas_as_linhas_cabem_no_layout(resumos, zerado):
    assert sum(r[zerado] for r in resumos) == 0


@pytest.mark.parametrize("verdadeiro", ["crlf_ok", "um_cabecalho_no_inicio", "mes_ok", "contador_linhas_ok"])
def test_estrutura_do_arquivo(resumos, verdadeiro):
    assert [r["arquivo"] for r in resumos if not r[verdadeiro]] == []


def test_controle_bpa_confere_em_todos(resumos):
    assert [r["arquivo"] for r in _do_sistema(resumos, "bpa") if not r["controle_ok"]] == []


def test_controle_raas_so_nao_fecha_nos_de_janeiro(resumos):
    assert {r["arquivo"] for r in _do_sistema(resumos, "raas") if not r["controle_ok"]} == CONTROLE_RAAS_SEM_FECHAR


def test_folhas_do_bpa(resumos):
    bpa = _do_sistema(resumos, "bpa")
    assert [r["arquivo"] for r in bpa if not r["contador_folhas_ok"]] == []
    assert sum(r["seq_fora_do_limite"] for r in bpa) == 0


@pytest.mark.parametrize("zerado", ["acao_sem_vinculo", "total_acoes_errado", "acao_orfa"])
def test_acoes_ligadas_ao_paciente(resumos, zerado):
    assert sum(r[zerado] for r in _do_sistema(resumos, "raas")) == 0


@pytest.mark.parametrize("sistema", ["bpa", "raas"])
def test_validadores_aceitam_os_dados_reais(resumos, sistema):
    total = sum((r["invalidos"] for r in _do_sistema(resumos, sistema)), collections.Counter())
    assert dict(total) == INVALIDOS_CONHECIDOS[sistema]


@pytest.mark.parametrize("sistema", ["bpa", "raas"])
def test_sistema_grava_cada_campo_como_o_original(resumos, sistema):
    difere = set().union(*(r["reconstrucao_difere"] for r in _do_sistema(resumos, sistema)))
    assert difere - DIFERENCAS_ACEITAS[sistema] == set()


def test_erro_interno_nao_expoe_o_valor():
    with pytest.raises(AssertionError) as erro:
        _sem_detalhes(int)("NOME DE PACIENTE FICTICIO")
    assert "FICTICIO" not in str(erro.value)
