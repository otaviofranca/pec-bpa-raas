#!/usr/bin/env python3
"""Gera docs/especificacao/procedimentos_caps.md a partir de dados/sigtap/.

Rodar depois de atualizar o SIGTAP (python -m pec_bpa_raas sigtap).
Uso: python tools/gera_doc_procedimentos.py
"""
import json

from pec_bpa_raas import caminhos

DESTINO = caminhos.RAIZ / "docs" / "especificacao" / "procedimentos_caps.md"
NOMES = {"01": "BPA-C", "02": "BPA-I", "09": "RAAS"}
ATRIBUTOS = {"009": "exige CPF/CNS", "012": "exige idade no BPA-C", "021": "não exige CBO", "034": "não exige CPF/CNS",
             "036": "exige autorização", "038": "exige serviço", "048": "exige CID", "058": "CPF obrigatório"}

INTRO = """# Procedimentos de saúde mental e instrumento de envio

Gerado por `tools/gera_doc_procedimentos.py` a partir do SIGTAP de {competencia}. Não edite à mão.

Fonte oficial: FTP do DATASUS. Com `sigtap_automatico: true` na unidade, a tabela se atualiza a cada execução; sem isso, rode `python -m pec_bpa_raas sigtap` todo mês.

## Como o sistema decide

Tudo parte do que foi registrado no PEC. O profissional registra o procedimento, e o sistema decide o destino:

1. Lê as ações da competência no PEC, filtradas pelo CNES da unidade.
2. Consulta o SIGTAP para saber o instrumento de cada procedimento.
3. Envia para RAAS (`python -m pec_bpa_raas raas`), BPA-C ou BPA-I (`python -m pec_bpa_raas bpa`).

| Situação no SIGTAP | Destino |
|---|---|
| Instrumento 09 | RAAS |
| Só 01 | BPA-C |
| Só 02 | BPA-I |
| 01 e 02 | Um só por competência: `bpa.instrumento_quando_ambos`, ou `bpa.instrumento_por_procedimento` para cada código |

Procedimento sem código SIGTAP vai ao relatório como aviso e não entra em nenhum arquivo.

### Quantidade no BPA-C

| Caso | Contagem |
|---|---|
| Só BPA-C, registrado como atividade coletiva | 1 por atividade, porque é uma ação do serviço |
| Matriciamento (`bpa.contagem_por_usuario`) | 1 por usuário |
| Aceita BPA-C e BPA-I, ou atendimento individual | 1 por paciente ou atendimento |

Em BPA-I, atividade coletiva sem participantes identificados não entra no arquivo e gera o aviso `ATIVIDADE_SEM_PARTICIPANTE`. Para não perder a produção, registre os participantes no PEC.

A regra por ação e a exceção do matriciamento vêm do guia de saúde mental da SMS de Porto Alegre (2024), não de norma nacional. Confirmar com a FMS.

### Para outra unidade

Basta criar `config/<unidade>.yml` com CNES, CNPJ e destino e ajustar as preferências. O código e as consultas são os mesmos.

## Procedimentos

Lista: serviço 115 (atenção psicossocial) ou grupo 03.01.08.
"""


def linha(codigo, item):
    instrumentos = ", ".join(NOMES[i] for i in item["instrumentos"] if i in NOMES)
    servicos = ", ".join(f"{s}/{c}" for s, c in item["servicos"][:4]) + (" …" if len(item["servicos"]) > 4 else "")
    atributos = "; ".join(ATRIBUTOS[a] for a in item["atributos"])
    return f"| {codigo} | {item['nome'].title()} | {instrumentos} | {servicos} | {atributos} |"


def main():
    arquivo = sorted(caminhos.PASTA_SIGTAP.glob("*.json"))[-1]
    dados = json.loads(arquivo.read_text(encoding="utf-8"))
    selecionados = {c: i for c, i in dados["procedimentos"].items()
                    if c.startswith("0301080") or any(s == "115" for s, _ in i["servicos"])}
    partes = {"RAAS": [], "BPA-C e BPA-I": [], "BPA-C": [], "BPA-I": []}
    for codigo, item in sorted(selecionados.items()):
        ins = set(item["instrumentos"])
        chave = "RAAS" if "09" in ins else "BPA-C e BPA-I" if {"01", "02"} <= ins else "BPA-C" if "01" in ins else "BPA-I"
        partes[chave].append(linha(codigo, item))
    saida = [INTRO.format(competencia=dados["competencia"])]
    for titulo, linhas in partes.items():
        saida += [f"### {titulo} ({len(linhas)})\n", "| Código | Procedimento | Instrumentos | Serviço/class. | Atributos |",
                  "|---|---|---|---|---|", *linhas, ""]
    DESTINO.write_text("\n".join(saida), encoding="utf-8", newline="\n")
    print(f"OK: {len(selecionados)} procedimentos em {DESTINO.relative_to(caminhos.RAIZ)}")


if __name__ == "__main__":
    main()
