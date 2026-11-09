#!/usr/bin/env python3
"""Gera db_simulado/01_schema.sql a partir do mapa do esus-mapeamento-sql.

O esquema é SIMULADO: reproduz nomes e tipos do mapa (PEC 5.5.28), mas não foi
confirmado no banco real do CAPS. Só o necessário para os testes:
- tabelas usadas pelas consultas de sql/ e suas tabelas de domínio;
- NOT NULL mantido apenas na chave primária, para os dados fictícios não
  precisarem preencher centenas de colunas sem relação com BPA/RAAS;
- chaves estrangeiras apenas entre as tabelas incluídas.

Uso: python tools/gera_schema_simulado.py
"""
import json
import pathlib

RAIZ = pathlib.Path(__file__).resolve().parent.parent
MAPA = RAIZ / "esus-mapeamento-sql" / "schema" / "schema.json"
DESTINO = RAIZ / "db_simulado" / "01_schema.sql"

TABELAS = [
    # Dimensões do DW
    "tb_dim_tempo", "tb_dim_profissional", "tb_dim_cbo", "tb_dim_unidade_saude",
    "tb_dim_equipe", "tb_dim_procedimento", "tb_dim_cid", "tb_dim_local_atendimento",
    # Domínios do cadastro
    "tb_uf", "tb_localidade", "tb_raca_cor", "tb_etnia", "tb_nacionalidade", "tb_tipo_logradouro",
    # Cidadão
    "tb_cidadao", "tb_cidadao_vinculacao_equipe", "tb_fat_cidadao_pec",
    "tb_situacao_rua", "tb_condicoes_saude_auto", "tb_tipo_equipe", "tb_equipe",
    # Fatos de produção
    "tb_fat_atendimento_individual", "tb_fat_atd_ind_procedimentos", "tb_fat_atd_ind_problemas",
    "tb_fat_proced_atend", "tb_fat_proced_atend_proced",
    "tb_fat_atividade_coletiva", "tb_fat_atvdd_coletiva_part", "tb_fat_cad_individual",
]

CABECALHO = """-- GERADO por tools/gera_schema_simulado.py. Não edite à mão.
-- ESQUEMA SIMULADO, inferido do esus-mapeamento-sql (PEC 5.5.28).
-- NÃO confirmado no banco real do PEC. Contém apenas dados fictícios.

-- Marcador exigido por tools/popula_banco_ficticio.py antes de gravar qualquer dado.
CREATE TABLE zz_banco_simulado (descricao text NOT NULL);
INSERT INTO zz_banco_simulado VALUES ('Banco de teste com dados 100% ficticios');
"""


def ddl_tabela(t):
    pk = set(t["pk"])
    colunas = [
        f'    {c["nome"]} {c["tipo"]}' + (" NOT NULL" if c["nome"] in pk else "")
        for c in t["colunas"]
    ]
    if t["pk"]:
        colunas.append(f'    PRIMARY KEY ({", ".join(t["pk"])})')
    return f'CREATE TABLE {t["nome"]} (\n' + ",\n".join(colunas) + "\n);\n"


def ddl_fks(tabelas):
    nomes = {t["nome"] for t in tabelas}
    saida = []
    for t in tabelas:
        for i, fk in enumerate(t["fk"], start=1):
            if fk["ref_tabela"] in nomes:
                saida.append(
                    f'ALTER TABLE {t["nome"]} ADD CONSTRAINT fk_sim_{t["nome"]}_{i} '
                    f'FOREIGN KEY ({", ".join(fk["colunas"])}) '
                    f'REFERENCES {fk["ref_tabela"]} ({", ".join(fk["ref_colunas"])});'
                )
    return saida


def main():
    mapa = {t["nome"]: t for t in json.loads(MAPA.read_text(encoding="utf-8"))}
    faltando = [n for n in TABELAS if n not in mapa]
    if faltando:
        raise SystemExit(f"Tabelas ausentes do mapa: {faltando}")
    tabelas = [mapa[n] for n in TABELAS]
    partes = [CABECALHO] + [ddl_tabela(t) for t in tabelas] + ["\n".join(ddl_fks(tabelas)) + "\n"]
    DESTINO.parent.mkdir(exist_ok=True)
    DESTINO.write_text("\n".join(partes), encoding="utf-8", newline="\n")
    print(f"OK: {len(tabelas)} tabelas em {DESTINO.relative_to(RAIZ)}")


if __name__ == "__main__":
    main()
