# O PEC e-SUS APS

O **Prontuário Eletrônico do Cidadão (PEC)** é o prontuário da estratégia e-SUS APS, do Ministério da Saúde. É de onde o sistema tira todos os dados da produção. Esta página explica o que o projeto sabe sobre o banco do PEC, o que ainda precisa ser confirmado e as armadilhas conhecidas.

> **Atenção.** Tudo o que está aqui vem do mapa externo `esus-mapeamento-sql` e do banco simulado. **Nada foi confirmado no banco real do CAPS**, que ainda não está acessível. A verificação está em [verificar_banco_real.md](../../docs/operacao/verificar_banco_real.md).

## O banco de dados

- **PostgreSQL.** O sistema conecta por `psycopg`, com usuário somente leitura e sessão conferida em modo somente leitura a cada conexão.
- **Armazém de dados (DW).** Além das tabelas da aplicação (como `tb_cidadao`), o PEC mantém um modelo dimensional: tabelas de **fatos** (`tb_fat_*`, um registro por evento, como um atendimento ou um procedimento) e de **dimensões** (`tb_dim_*`, como unidade, profissional, procedimento, CBO e equipe).
- **Datas** nas tabelas de fatos ficam em `co_dim_tempo`, um inteiro `AAAAMMDD`. As consultas filtram a competência por faixa: do primeiro ao último dia do mês.
- **Código 1 nas dimensões** costuma significar "não informado". Por isso, por exemplo, `co_dim_procedimento_avaliado <> 1`.
- **Carga noturna.** O DW é atualizado à noite. O fechamento da competência deve rodar depois da carga do último dia.

## Versões

| Versão do PEC | Situação no projeto |
|---|---|
| 5.5.28 | Mapa original do `esus-mapeamento-sql` (marca `v1.0.0` daquele repositório) |
| 5.6.1 | Mapa atualizado em 27/11/2026. As 103 colunas usadas, em 26 tabelas, são iguais nas duas versões |

A versão 5.6 permite retificar e remover procedimentos no prontuário, o que ajuda a corrigir glosas na origem. **A versão instalada no CAPS ainda precisa ser confirmada com a TI.**

## As tabelas usadas

As 15 consultas do sistema usam 26 tabelas. Entre parênteses, quantas consultas usam cada uma:

| Grupo | Tabelas |
|---|---|
| Fatos de atendimento | `tb_fat_atendimento_individual` (3), `tb_fat_atd_ind_procedimentos` (2), `tb_fat_atd_ind_problemas` (2), `tb_fat_proced_atend` (1), `tb_fat_proced_atend_proced` (2) |
| Fatos de atividade coletiva | `tb_fat_atividade_coletiva` (2), `tb_fat_atvdd_coletiva_part` (3) |
| Fatos de cidadão e cadastro | `tb_fat_cidadao_pec` (3), `tb_fat_cad_individual` (1) |
| Dimensões | `tb_dim_unidade_saude` (9), `tb_dim_procedimento` (5), `tb_dim_profissional` (4), `tb_dim_equipe` (4), `tb_dim_cbo` (4), `tb_dim_local_atendimento` (2), `tb_dim_cid` (2) |
| Cidadão | `tb_cidadao` (2), `tb_raca_cor` (1), `tb_etnia` (1), `tb_localidade` (1), `tb_tipo_logradouro` (1) |
| Situação e condições | `tb_situacao_rua` (1), `tb_condicoes_saude_auto` (1) |
| Equipe | `tb_equipe` (1), `tb_tipo_equipe` (1), `tb_cidadao_vinculacao_equipe` (1) |

O que cada consulta extrai está em [Mapeamento do PEC](../5_tecnico/mapeamento_pec.md).

## De onde vem a produção

O sistema lê as ações de três fontes do PEC:

| Fonte no PEC | Consulta | O que vira |
|---|---|---|
| Ficha de Atendimento Individual (FAI) | `acoes_fai.sql` | Ações individuais com procedimento |
| Ficha de procedimentos | `acoes_ficha_procedimentos.sql` | Procedimentos avulsos |
| Atividade coletiva | `acoes_coletivas.sql` e `atividades_coletivas.sql` | Uma ação por participante (BPA-I e RAAS) ou uma por atividade (BPA-C) |

## A dúvida mais importante

`acoes_fai.sql` trata cada linha de `tb_fat_atd_ind_procedimentos.co_dim_procedimento_avaliado` como um procedimento realizado. O mapa deixa dúvida: a mesma tabela fala em **resultados de exames**, e as consultas do próprio mapa procuram procedimentos executados na **ficha de procedimentos**. Se a coluna guardar exames, a produção sairia com procedimentos que não foram feitos.

O banco simulado não responde a pergunta, porque grava o procedimento realizado nessa coluna. O comando `diagnostico` foi feito para respondê-la no banco real, só com códigos e contagens:

```bat
.venv\Scripts\python -m pec_bpa_raas diagnostico --unidade caps_ad --competencia 202610
```

O roteiro completo, com o que fazer em cada resultado, está em [verificar_banco_real.md](../../docs/operacao/verificar_banco_real.md#conferir-primeiro-o-procedimento-do-atendimento-individual).

## Armadilhas conhecidas

| Armadilha | Como o sistema trata |
|---|---|
| A mesma pessoa repetida no DW | Cada ação é ligada ao cidadão do PEC (sem cidadão localizado, erro `PACIENTE_NAO_LOCALIZADO`); o mesmo CPF ou CNS em cadastros diferentes é erro `PACIENTE_DUPLICADO`, a unificar no PEC |
| Junções que multiplicam linhas (fan-out), como dois procedimentos e dois CIDs no mesmo atendimento | Consultas desenhadas para subfatos ligados a um único atendimento; caso de teste próprio no banco simulado |
| Código CDS em vez de código SIGTAP | Aviso `PROCEDIMENTO_NAO_SIGTAP`; a ação não entra no arquivo |
| Campos que o PEC não registra (origem, destino, caráter, autorização) | Configuração ou regra explícita, nunca valor inventado ([Regras de negócio](../5_tecnico/regras_de_negocio.md)) |
| Fatos com `co_dim_tempo` nulo | Ficam fora das consultas por competência; a verificar no banco real |
| Valores supostos pelo banco simulado (formato do CNES, sexo, raça/cor, etnia, tipo de logradouro, município) | Lista de conferência em [verificar_banco_real.md](../../docs/operacao/verificar_banco_real.md#valores-que-o-banco-simulado-apenas-supôs) |

## O mapa `esus-mapeamento-sql`

É um repositório externo, com Git próprio, que documenta o esquema do banco do PEC: na versão inventariada, 1.180 tabelas e 6 visões materializadas, 41 consultas e uma lista de armadilhas. É voltado à Atenção Primária e não tem nada sobre CAPS, BPA ou RAAS. O projeto o usa como **ponto de partida, não como verdade**: serviu de padrão de junção e de base para o esquema do banco simulado (`tools/gera_schema_simulado.py`). Inventário completo em [inventario_esus_mapeamento.md](../../docs/historico/inventario_esus_mapeamento.md).

## Leia também

- [Mapeamento do PEC](../5_tecnico/mapeamento_pec.md)
- [Configuração de banco de dados](../3_instalacao/banco_de_dados.md)
- [Do atendimento ao faturamento](do_atendimento_ao_faturamento.md)

<!-- navegação: gerada por tools/gera_navegacao_wiki.py a partir de _Sidebar.md; não edite à mão -->

---

[← Instrumentos de registro da produção](instrumentos_de_registro.md) · [Início](../README.md) · [Índice](../_Sidebar.md) · [Do atendimento ao faturamento →](do_atendimento_ao_faturamento.md)

<sub>Wiki do PEC → BPA e RAAS · sem dados de pacientes (LGPD) · em caso de divergência, valem os documentos de docs/</sub>
<!-- fim da navegação -->
