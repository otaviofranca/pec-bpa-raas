"""Correções de glosa: guardadas só neste computador e aplicadas em toda geração do mês.

Cada linha do arquivo tem uma chave estável (por paciente, ação ou linha consolidada). A correção
guarda, por campo, o valor novo e o que estava no PEC quando foi feita. Na geração:
- o valor novo entra no arquivo e é conferido de novo;
- se o PEC passou a ter outro valor, ou o registro sumiu, a geração é BLOQUEADA, para não reenviar
  o erro nem apagar produção sem ninguém perceber.

O arquivo fica em dados/complementos/, fora do Git, e nenhum valor vai para relatório ou log.
"""
import json
import os
import pathlib

from pec_bpa_raas import caminhos
from pec_bpa_raas.core.validadores import cbo_valido, cid_valido, cns_valido, cpf_valido, data_valida, normaliza_cid, sigtap_valido

PASTA = caminhos.PASTA_COMPLEMENTOS

CNS_PACIENTE = {"ras_cnspct", "prd_cnspac"}
CNS_PROFISSIONAL = {"ras_cns", "prd_cnsmed"}
CPF = {"ras_cpfpct", "prd_cpf_pcnte"}
DATAS = {"ras_datanascim", "ras_dtiinval", "ras_dtfimval", "ras_dtobitoalta", "ras_dtexec", "prd_dtnasc", "prd_dtaten"}
CIDS = {"pap_cidp", "pap_cids1", "pap_cids2", "pap_cids3", "ras_cidca", "prd_cid"}
CODIGOS_DE_DOCUMENTO = {"SEM_DOCUMENTO", "CNS_INVALIDO", "CPF_INVALIDO", "PACIENTE_DUPLICADO"}


def texto(valor):
    return "" if valor is None else str(valor).strip()


def preenchido(documento):
    """Documento em branco ou só com zeros conta como vazio."""
    return bool(texto(documento).strip("0"))


def _caminho(cnes, competencia, pasta):
    return pathlib.Path(pasta or PASTA) / f"glosas_{cnes}_{competencia}.json"


def carrega(cnes, competencia, pasta=None):
    """Devolve {id do registro: {"tipo", "erro", "linhas": {chave: {campo: {"novo", "antes"}}}}}."""
    caminho = _caminho(cnes, competencia, pasta)
    return json.loads(caminho.read_text(encoding="utf-8")) if caminho.is_file() else {}


def grava(cnes, competencia, glosas, pasta=None):
    caminho = _caminho(cnes, competencia, pasta)
    caminho.parent.mkdir(parents=True, exist_ok=True)
    temporario = caminho.with_suffix(".tmp")
    temporario.write_text(json.dumps(glosas, indent=1, sort_keys=True, ensure_ascii=False), encoding="utf-8")
    os.replace(temporario, caminho)


def linhas_corrigidas(glosas):
    linhas = {}
    for glosa in glosas.values():
        for chave, campos in glosa.get("linhas", {}).items():
            linhas.setdefault(chave, {}).update(campos)
    return linhas


class Correcoes:
    """Aplica as correções durante a montagem e guarda o que veio do PEC, para a tela."""

    def __init__(self, linhas=None):
        self.linhas = linhas or {}
        self.originais = {}  # chave da linha -> {"valores": como veio do PEC, ...}
        self.vistas = set()

    @classmethod
    def da_unidade(cls, cnes, competencia, pasta=None):
        return cls(linhas_corrigidas(carrega(cnes, competencia, pasta)))

    def valor(self, chave, campo, padrao):
        """Valor corrigido, para o que precisa ser sabido antes de montar a linha (folha por profissional e CBO)."""
        troca = self.linhas.get(chave, {}).get(campo)
        return troca["novo"] if troca else padrao

    def aplica(self, chave, valores, registro, rel, sigtap, tambem=(), **extra):
        """Devolve os valores da linha já corrigidos. `tambem` são outros registros do mesmo paciente no relatório."""
        self.originais[chave] = {"valores": dict(valores), **extra}
        correcao = self.linhas.get(chave)
        if not correcao:
            return valores
        self.vistas.add(chave)
        novos = dict(valores)
        for campo, troca in correcao.items():
            if texto(valores.get(campo)) not in (troca["antes"], troca["novo"]):
                rel.erro(registro, campo, "CORRECAO_DESATUALIZADA")
            novos[campo] = troca["novo"]
        # O erro do dado antigo sai; o dado novo é conferido de novo logo abaixo e na montagem da linha.
        donos = {registro, *tambem}
        rel.descarta(lambda o: o[1] in donos and (o[2] in correcao or (o[3] in CODIGOS_DE_DOCUMENTO and (CNS_PACIENTE | CPF) & set(correcao)))
                     and not o[3].startswith("CORRECAO"))
        confere_valores(novos, set(correcao), sigtap, registro, rel)
        rel.aviso(registro, "glosa", "CORRECAO_APLICADA")
        return novos

    def confere_todas(self, rel, prefixo):
        """Correção de registro que não apareceu na produção bloqueia: nada de reenviar o erro."""
        for chave in sorted(self.linhas):
            if chave.startswith(prefixo) and chave not in self.vistas:
                rel.erro(f"glosa:{prefixo.rstrip(':')}", "glosa", "CORRECAO_NAO_APLICADA")


def _confere_campo(campo, valor, registro, rel):
    if campo in CNS_PACIENTE and preenchido(valor) and not cns_valido(valor):
        rel.erro(registro, campo, "CNS_INVALIDO")
    elif campo in CNS_PROFISSIONAL and not cns_valido(valor):
        rel.erro(registro, campo, "CNS_PROFISSIONAL_INVALIDO")
    elif campo in CPF and preenchido(valor) and not cpf_valido(valor):
        rel.erro(registro, campo, "CPF_INVALIDO")
    elif campo in DATAS and valor and not data_valida(valor):
        rel.erro(registro, campo, "FORMATO_INVALIDO")
    elif campo in CIDS and valor and not cid_valido(normaliza_cid(valor)):
        rel.erro(registro, campo, "CID_INVALIDO")


def _confere_procedimento(valores, mudados, sigtap, registro, rel):
    campo_proc = next((c for c in ("ras_acao", "prd_pa") if c in valores), None)
    if not campo_proc:
        return
    campo_cbo = "ras_cbo" if campo_proc == "ras_acao" else "prd_cbo"
    if not mudados & {campo_proc, campo_cbo, "prd_cid"}:
        return
    codigo, cbo = texto(valores.get(campo_proc)), texto(valores.get(campo_cbo))
    if not sigtap_valido(codigo) or codigo not in sigtap:
        rel.erro(registro, campo_proc, "PROCEDIMENTO_FORA_DA_TABELA")
        return
    info = sigtap[codigo]
    if cbo and (not cbo_valido(cbo) or (info.get("cbos") and cbo not in info["cbos"])):
        rel.erro(registro, campo_cbo, "CBO_INCOMPATIVEL")
    cid = normaliza_cid(texto(valores.get("prd_cid")))
    if cid and info.get("cids") and cid not in info["cids"]:
        rel.erro(registro, "prd_cid", "CID_INCOMPATIVEL")


def _confere_paciente(valores, mudados, registro, rel):
    for campo_cns, campo_cpf in (("ras_cnspct", "ras_cpfpct"), ("prd_cnspac", "prd_cpf_pcnte")):
        if mudados & {campo_cns, campo_cpf}:
            tem = (preenchido(valores.get(campo_cns)), preenchido(valores.get(campo_cpf)))
            if all(tem):
                rel.erro(registro, campo_cpf, "DOIS_DOCUMENTOS")
            elif not any(tem):
                rel.erro(registro, campo_cpf, "SEM_DOCUMENTO")
    if mudados & {"ras_raca", "ras_etnia"} and texto(valores.get("ras_raca")) == "05" and not texto(valores.get("ras_etnia")):
        rel.erro(registro, "ras_etnia", "ETNIA_OBRIGATORIA")
    if mudados & {"prd_raca", "prd_etnia"} and texto(valores.get("prd_raca")) == "05" and not texto(valores.get("prd_etnia")):
        rel.erro(registro, "prd_etnia", "ETNIA_OBRIGATORIA")
    if mudados & {"ras_usu_droga", "ras_usu_tipo_droga"}:
        if (texto(valores.get("ras_usu_droga")) == "S") != bool(texto(valores.get("ras_usu_tipo_droga"))):
            rel.erro(registro, "ras_usu_tipo_droga", "DROGA_INCOERENTE")


def confere_valores(valores, mudados, sigtap, registro, rel):
    """Confere o que a montagem da linha não confere: dígitos de documentos, SIGTAP e coerência."""
    for campo in sorted(mudados):
        _confere_campo(campo, texto(valores.get(campo)), registro, rel)
    _confere_procedimento(valores, mudados, sigtap, registro, rel)
    _confere_paciente(valores, mudados, registro, rel)
