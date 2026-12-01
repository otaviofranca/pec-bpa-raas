#!/usr/bin/env python3
"""Gera src/pec_bpa_raas/layouts/{bpa,raas}.yml a partir de docs/especificacao/layout_*.md.

As tabelas .md foram transcritas dos PDFs oficiais (docs/oficiais/) e têm as posições conferidas.
Aqui ficam só as regras que os PDFs descrevem em texto livre: domínios e
exceções de preenchimento. tests/test_layout.py confere que os YAML estão em dia.

Uso: python tools/gera_specs.py
"""
import re

import yaml

from pec_bpa_raas import caminhos

PASTA_ESPECIFICACAO = caminhos.RAIZ / "docs" / "especificacao"
ORG_BPA = ["BPA", "PNI", "SIE", "SIB", "MIN", "PAC", "SCL", "EXT"]
SIM_NAO = ["S", "N"]

DOMINIOS = {
    "cbc_dst_in": ["M", "E"],
    "prd_org": ORG_BPA,
    "prd_sexo": ["M", "F"],
    "prd_raca": ["01", "02", "03", "04", "05", "99"],
    "prd_situacao_rua": SIM_NAO,
    "prd_sem_cpf": SIM_NAO,
    "ras_sexopcnte": ["M", "F"],
    "ras_raca": ["01", "02", "03", "04", "05"],
    "ras_carate": ["01", "02", "03", "04", "05", "06"],
    "ras_origempcn": ["01", "02", "03", "04", "05", "06"],
    "ras_cobertura_esf": SIM_NAO,
    "ras_dest_paciente": ["00", "01", "02", "03", "04"],
    "ras_org": ["RAS", "EXT"],
    "ras_situacao_rua": SIM_NAO,
    "ras_usu_droga": SIM_NAO,
    "ras_pct_sem_cpf_rgc": SIM_NAO,
    "ras_local_realizacao": ["C", "T"],
}
FIXOS = {"cbc_codlinha": None, "cbc_hdr": None, "prd_ident": None,
         "ras_codlinha_ad_corpo": "15", "ras_codlinha_ad_acoes": "16"}
TEXTOS_TRUNCAVEIS = {
    "prd_nmpac", "prd_end_pcnte", "prd_compl_pcnte", "prd_bairro_pcnte", "ras_nomepcnte",
    "ras_nomemae", "ras_logpcnte", "ras_cplpcnte", "ras_nomeresp", "ras_bairro",
}
# Telefone tem tamanho variável; nos arquivos reais vem à esquerda com brancos à direita.
BRANCOS_A_DIREITA_EM_NUM = {"prd_ddtel_pcnte"}
CARACTERES_PERMITIDOS = {"ras_usu_tipo_droga": "ACO"}


def linhas_de_tabela(caminho):
    secao = None
    for linha in caminho.read_text(encoding="utf-8").splitlines():
        m = re.match(r"## Linha (\d+)", linha)
        if m:
            secao = m.group(1)
        elif linha.startswith("## "):
            secao = None
        elif secao and linha.startswith("|") and not re.match(r"\|\s*(Seq|-|:)", linha):
            yield secao, [c.strip() for c in linha.strip().strip("|").split("|")]


def nome_normalizado(bruto, secao, seq, sistema):
    nome = bruto.lower().replace("-", "_")
    if sistema == "bpa" and secao == "01" and seq == "1":
        return "cbc_codlinha"
    return nome


def campo_base(c, secao, sistema):
    nome = nome_normalizado(c[1], secao, c[0], sistema)
    return {"nome": nome, "ini": int(c[4]), "fim": int(c[5]), "obrigatorio": c[2] in ("X", "S")}, c[6]


def eh_fim_de_linha(campo):
    return campo["nome"].endswith("_fim") or campo["nome"] == "as_fim"


def literal_inicial(texto):
    return texto.split(",")[0].strip().strip('"')


def regras_bpa(campo, formato, c):
    default = c[7]
    campo["tipo"] = "NUM" if formato == "NUM" else "ALFA"
    campo["preenche"] = "zeros_esquerda" if campo["tipo"] == "NUM" else "brancos_direita"
    campo["vazio"] = "zeros" if default.startswith("Zeros") else "brancos"
    if campo["nome"] in FIXOS:
        campo["fixo"] = literal_inicial(default)
    if default == "SN / 00":
        campo["vazio"] = "SN"
    if campo["nome"] in BRANCOS_A_DIREITA_EM_NUM:
        campo["preenche"] = "brancos_direita"


def regras_raas(campo, formato, c):
    texto = c[7]
    campo["tipo"] = "NUM" if formato == "NUM" else "ALFA"
    zeros_esquerda = campo["tipo"] == "NUM" or "zeros à esquerda" in texto
    campo["preenche"] = "zeros_esquerda" if zeros_esquerda else "brancos_direita"
    campo["vazio"] = "zeros" if re.search(r"Sem (CNS|CPF): zeros", texto) else "brancos"
    if campo["nome"] == "cbc_codlinha":
        campo["fixo"] = "01"
    elif campo["nome"] == "cbc_hdr":
        campo["fixo"] = "#RAS#"
    elif FIXOS.get(campo["nome"]):
        campo["fixo"] = FIXOS[campo["nome"]]
    elif texto == "Preencher com zero":
        campo["fixo"] = "0" * (campo["fim"] - campo["ini"] + 1)


def complementa(campo):
    nome = campo["nome"]
    if nome in DOMINIOS:
        campo["dominio"] = DOMINIOS[nome]
    if nome in CARACTERES_PERMITIDOS:
        campo["caracteres"] = CARACTERES_PERMITIDOS[nome]
    if nome in TEXTOS_TRUNCAVEIS:
        campo["trunca"] = True
    if "email" in nome or nome == "cbc_bdversao":  # A revisão do BDSIA é minúscula: 202610a.
        campo["maiusculas"] = False


def gera(sistema, origem, regras):
    linhas = {}
    for secao, c in linhas_de_tabela(PASTA_ESPECIFICACAO / origem):
        campo, formato = campo_base(c, secao, sistema)
        if eh_fim_de_linha(campo):
            campo["tipo"] = "CRLF"
        else:
            regras(campo, formato, c)
            complementa(campo)
        linhas.setdefault(secao, {"campos": []})["campos"].append(campo)
    for secao, dados in linhas.items():
        nomes = [c["nome"] for c in dados["campos"]]
        repetidos = {n for n in nomes if nomes.count(n) > 1}
        if repetidos:
            raise SystemExit(f"{sistema} linha {secao}: nomes repetidos {repetidos}")
    return {"layout": sistema, "fonte": f"docs/especificacao/{origem}", "linhas": linhas}


def gera_todos():
    return {"bpa": gera("bpa", "layout_bpa.md", regras_bpa),
            "raas": gera("raas", "layout_raas.md", regras_raas)}


def main():
    destino = caminhos.PASTA_LAYOUTS
    destino.mkdir(exist_ok=True)
    for sistema, dados in gera_todos().items():
        texto = "# GERADO por tools/gera_specs.py. Não edite à mão.\n" + yaml.safe_dump(
            dados, sort_keys=False, allow_unicode=True)
        (destino / f"{sistema}.yml").write_text(texto, encoding="utf-8", newline="\n")
        print(f"OK: {(destino / f'{sistema}.yml').relative_to(caminhos.RAIZ)}")


if __name__ == "__main__":
    main()
