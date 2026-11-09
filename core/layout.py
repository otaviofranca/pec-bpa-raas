"""Monta e interpreta linhas de largura fixa a partir dos specs em layouts/."""
import copy
import pathlib
from dataclasses import dataclass

import yaml

from core.texto import normaliza_texto, so_digitos

PASTA_LAYOUTS = pathlib.Path(__file__).resolve().parent.parent / "layouts"
CRLF = "\r\n"


class ErroLayout(Exception):
    """Spec ou ajuste de layout inconsistente."""


@dataclass(frozen=True)
class Campo:
    nome: str
    ini: int
    fim: int
    tipo: str
    obrigatorio: bool = False
    preenche: str = "brancos_direita"
    vazio: str = "brancos"
    fixo: str | None = None
    dominio: tuple = ()
    caracteres: str = ""
    trunca: bool = False
    maiusculas: bool = True

    @property
    def tamanho(self):
        return self.fim - self.ini + 1


class Linha:
    def __init__(self, sistema, tipo, campos):
        self.sistema, self.tipo, self.campos = sistema, tipo, campos
        self.nomes = {c.nome for c in campos}
        posicao = 1
        for campo in campos:
            if campo.ini != posicao or campo.fim < campo.ini:
                raise ErroLayout(f"{sistema} linha {tipo}: posições quebradas em {campo.nome}")
            posicao = campo.fim + 1
        if campos[-1].tipo != "CRLF" or campos[-1].tamanho < 2:
            raise ErroLayout(f"{sistema} linha {tipo}: fim de linha inválido")

    @property
    def tamanho_total(self):
        return self.campos[-1].fim


def _aplica_ajustes(dados, ajustes):
    """Aplica layout_overrides da configuração da unidade."""
    for tipo, ajuste in (ajustes or {}).items():
        campos = dados["linhas"][str(tipo)]["campos"]
        if "tamanho_total" in ajuste:
            campos[-1]["fim"] = int(ajuste["tamanho_total"])
        for nome, alteracoes in (ajuste.get("campos") or {}).items():
            alvo = [c for c in campos if c["nome"] == nome]
            if not alvo:
                raise ErroLayout(f"Ajuste para campo inexistente: {nome}")
            alvo[0].update(alteracoes)


def carrega_layout(sistema, ajustes=None):
    """Devolve {tipo_de_linha: Linha}. `ajustes` vem de layout_overrides da unidade."""
    with open(PASTA_LAYOUTS / f"{sistema}.yml", encoding="utf-8") as f:
        dados = copy.deepcopy(yaml.safe_load(f))
    _aplica_ajustes(dados, ajustes)
    resultado = {}
    for tipo, linha in dados["linhas"].items():
        campos = [Campo(**{**c, "dominio": tuple(c.get("dominio", ()))}) for c in linha["campos"]]
        resultado[str(tipo)] = Linha(sistema, str(tipo), campos)
    return resultado


def _preenchimento_vazio(campo):
    if campo.vazio == "zeros":
        return "0" * campo.tamanho
    if campo.vazio == "brancos":
        return " " * campo.tamanho
    return campo.vazio.ljust(campo.tamanho)


def _alinha(campo, texto):
    if campo.preenche == "zeros_esquerda":
        return texto.rjust(campo.tamanho, "0")
    return texto.ljust(campo.tamanho)


def formata_campo(campo, valor, registro, relatorio):
    """Formata um campo e registra problemas. Sempre devolve o tamanho exato."""
    if campo.tipo == "CRLF":
        return " " * (campo.tamanho - 2) + CRLF
    if campo.fixo is not None:
        return campo.fixo.ljust(campo.tamanho)

    bruto = "" if valor is None else str(valor).strip()
    if bruto == "":
        if campo.obrigatorio:
            relatorio.erro(registro, campo.nome, "CAMPO_OBRIGATORIO")
        return _preenchimento_vazio(campo)

    if campo.tipo == "NUM":
        if so_digitos(bruto) != bruto:
            relatorio.erro(registro, campo.nome, "FORMATO_INVALIDO")
            return _preenchimento_vazio(campo)
        texto = bruto
    else:
        texto = normaliza_texto(bruto, maiusculas=campo.maiusculas)

    if len(texto) > campo.tamanho:
        if not campo.trunca:
            relatorio.erro(registro, campo.nome, "TAMANHO_EXCEDIDO")
            return _preenchimento_vazio(campo)
        relatorio.aviso(registro, campo.nome, "TEXTO_TRUNCADO")
        texto = texto[:campo.tamanho].rstrip()

    if campo.dominio and texto not in campo.dominio:
        relatorio.erro(registro, campo.nome, "FORA_DO_DOMINIO")
    if campo.caracteres and set(texto) - set(campo.caracteres):
        relatorio.erro(registro, campo.nome, "FORA_DO_DOMINIO")
    return _alinha(campo, texto)


def monta_linha(linha, valores, registro, relatorio):
    """Monta a linha completa, com CR+LF. Erros ficam no relatório."""
    for nome in set(valores) - linha.nomes:
        relatorio.erro(registro, nome, "CAMPO_DESCONHECIDO")
    return "".join(formata_campo(c, valores.get(c.nome), registro, relatorio) for c in linha.campos)


def interpreta_linha(linha, texto):
    """Separa uma linha já gravada em {campo: valor bruto}, sem o CR+LF."""
    return {c.nome: texto[c.ini - 1:c.fim] for c in linha.campos if c.tipo != "CRLF"}
