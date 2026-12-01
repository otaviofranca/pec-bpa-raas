# Inventário do `esus-mapeamento-sql`

## Atualização de 27/11/2026: mapa do PEC 5.6.1

A cópia local passou do commit `aecae29` para `a0a6fb0` (10/11/2026), que mapeia o **PEC 5.6.1**. A versão anterior, da 5.5.28, está na marca `v1.0.0`.

- Os 103 pares tabela.coluna usados em `sql/` (26 tabelas) existem nas duas versões, com o mesmo tipo, obrigatoriedade e descrição.
- No banco simulado, só deixa de existir `tb_fat_cad_individual.st_proc_operacionais`, que não é usada.
- `tb_acomp_cidadaos_vinculados` passou a `tb_ods_cidadaos_vinculados`; o sistema não a usa.
- Novas: `tb_fat_problema_condicao` (problemas e CID unificados, com cidadão que pode vir nulo) e os data marts `tb_mrt_*`. Não usados; avaliar depois.
- A 5.6 permite retificar e remover procedimentos no prontuário, o que ajuda a corrigir glosas na origem.
- O repositório é voltado à Atenção Primária: nada sobre CAPS, BPA ou RAAS. O autor informa que comparou a estrutura (não os dados) com uma instalação em produção.
- A dúvida sobre o procedimento do atendimento individual ficou mais forte: ver `verificar_banco_real.md`.

O texto abaixo é o inventário original, feito sobre a 5.5.28.

Repositório em `esus-mapeamento-sql/`, commit `aecae29` (2026-10-20). Mapeia o **PEC 5.5.28**: 1.180 tabelas e 6 visões materializadas em `schema/schema.json`, 41 consultas em `sql/` e armadilhas em `docs/armadilhas.md`.

**Tudo abaixo vem do mapa, não do banco do CAPS.** Cada tabela e coluna ainda precisa ser confirmada com `tools/inspeciona_banco.py`, inclusive a versão instalada.

Não há tabela nem consulta com CAPS, psicossocial, RAAS ou BPA no nome. As consultas servem de padrão de junção, não de extração pronta.

## Consultas e regras reaproveitáveis

| Origem | Uso |
|---|---|
| `sql/modelagem_dw/06_padrao_anti_fan_out_para_subfatos_satelites_ctes_i.sql` | Agregar subfatos antes de juntar |
| `docs/armadilhas.md`, itens 1, 2, 3, 4, 6, 8, 13, 14, 15, 17 | Datas inteiras, explosão de linhas, carga noturna, id 1 = não informado, dois códigos de procedimento, deduplicação de pessoa, CID sem ponto, PostgreSQL 9.6 |
| `sql/indicadores_cofinanciamento/10_*` e `12_*` | Mapa de pessoa por `co_cidadao`, CPF ou CNS, citado em `armadilhas.md` item 13; leitura detalhada na Etapa 1 |
| `sql/cadastro_e_territorio/04_funcao_pl_pgsql_no_postgresql.sql` | Só como referência da regra de CNS: cria função, então não roda em modo leitura |

## (a) O que já cobre campos do BPA/RAAS

| Dado | Tabela.coluna | Campos |
|---|---|---|
| Nome, nome da mãe | `tb_cidadao.no_cidadao`, `no_mae` | BPA nmpac; RAAS nome, mãe |
| CNS, CPF | `tb_cidadao.nu_cns`, `nu_cpf`; `tb_fat_*.nu_cns`, `nu_cpf_cidadao` | Identificação |
| Sem CPF | `tb_cidadao.st_nao_possui_cpf`, também em fatos | BPA `prd_sem_cpf`; RAAS `ras_pct_sem_cpf_rgc` |
| Nascimento, sexo | `tb_cidadao.dt_nascimento`, `no_sexo` | Idade é calculada |
| Endereço | `tb_cidadao.ds_cep`, `ds_logradouro`, `nu_numero`, `st_sem_numero`, `ds_complemento`, `no_bairro` | Endereço |
| Telefone, e-mail | `tb_cidadao.nu_telefone_*`, `ds_email` | Contato |
| Município | `tb_cidadao.co_localidade_endereco` → `tb_localidade.co_ibge` (7) | RAAS direto, BPA trunca para 6 |
| Óbito | `tb_cidadao.st_faleceu`, `dt_obito` | Parcial de `ras_dtobitoalta` |
| CNES | `tb_dim_unidade_saude.nu_cnes` | CNES |
| CBO | `tb_dim_cbo.nu_cbo` via `co_dim_cbo_1` | CBO |
| CNS do profissional | `tb_dim_profissional.nu_cns` via `co_dim_profissional_1` | `prd_cnsmed`, `ras_cns` |
| INE | `tb_dim_equipe.nu_ine` | `prd_ine` |
| Data | `co_dim_tempo` → `tb_dim_tempo.dt_registro` | Data de atendimento e execução |
| Procedimento | `tb_fat_atd_ind_procedimentos.co_dim_procedimento_avaliado` → `tb_dim_procedimento.co_proced` | `prd-pa`, `ras_acao` |
| CID-10 | `tb_fat_atd_ind_problemas.co_dim_cid` → `tb_dim_cid.nu_cid` | `prd-cid`, CIDs da RAAS |
| Grupos | `tb_fat_atividade_coletiva.co_dim_procedimento`, `tb_fat_atvdd_coletiva_part.nu_participante_cns`, `nu_cpf_participante` | Ações coletivas |
| Ficha de procedimentos | `tb_fat_proced_atend_proced.co_dim_procedimento` | Procedimentos fora da FAI |

## (b) O que falta ou exige regra

**Sem coluna no mapa:**

| Campo | Observação |
|---|---|
| `ras_CARATE`, `prd-caten` (caráter do atendimento) | Nenhuma coluna com esse sentido |
| `ras_origempcn` (origem) | `tb_atend_prof_ad.co_ad_origem` é de Atenção Domiciliar, não serve |
| `ras_dest_paciente` | `co_ad_destino` idem; há só `st_conduta_alta_episodio` e encaminhamentos da FAI |
| `ras_motsaida` (Portaria 719/2007) | `co_dim_tipo_saida_cadastro` é saída do cadastro, outro conceito |
| `ras_autorizacao`, `prd-naut` | Nenhuma coluna |
| `ras_dtiinval`, `ras_dtfimval` | Conceito da RAAS; precisa de regra |
| `ras_srv`, `ras_class`, `prd_srv`, `prd_clf` | Sem coluna; tabela auxiliar por procedimento |
| Quantidade | Fatos sem coluna de quantidade: cada linha vale 1, a confirmar |
| Órgão, sigla, CNPJ, destino, versões | Configuração por unidade |

**Existe, mas parcial ou com conversão:**

| Campo | Fonte candidata | Problema |
|---|---|---|
| `ras_situacao_rua`, `prd_situacao_rua` | `tb_fat_cad_individual.st_morador_rua`, `tb_situacao_rua.st_em_situacao_rua` | Só existe se houver cadastro individual |
| `ras_usu_droga`, `ras_usu_tipo_droga` | `tb_fat_cad_individual.st_alcool`, `st_outra_droga` | **Não distingue crack (C)** |
| `ras_cobertura_ESF`, `ras_cnes_esd` | `tb_cidadao_vinculacao_equipe.nu_cnes`, `nu_ine` | Falta regra do que conta como ESF |
| `ras_local_realizacao` | `tb_dim_local_atendimento.ds_local_atendimento` | Mapear para C ou T |
| Raça/cor | `tb_raca_cor.nu_ms`, `co_raca_cor_cadsus` | Confirmar se equivale a 01–05/99 |
| Etnia | `tb_etnia.co_etnia_cadsus` (4) | Confirmar contra Portaria 508/2010 |
| Nacionalidade | `tb_nacionalidade`, `tb_pais` | PEC guarda 1 caractere; layout pede 3 dígitos (Anexo VIII da PT 205/96) |
| Código de logradouro | `tb_tipo_logradouro.nu_dne`, `co_tp_logradouro_cadsus` | Confirmar qual tabela o SIA usa |
| Responsável | `tb_cidadao.no_responsavel` | Maior de idade usa o próprio nome |
| Número do endereço | `nu_numero` (20) | Layout tem 5 posições |
| Prontuário | `nu_prontuario` (30 a 65, texto) | RAAS: numérico de 10; campo opcional |
| CID | FAI aceita só CIAP | Sem CID: pendência para `pap_cidp` |

## (c) Desatualizado ou duvidoso

- **Versão:** o mapa atual é do 5.6.1 (este inventário foi feito no 5.5.28); a versão do CAPS é desconhecida.
- **`tb_dim_procedimento.co_proced`** é texto até 100 e aceita código não SIGTAP (armadilha 6). Exigir 10 dígitos; candidatos para conversão: `rl_proced_cds_proced` e `tb_proced`.
- **Carga do DW:** dimensões com `st_registro_valido` NULL viram válidas à noite (armadilha 3). Só fechar competência após a carga.
- **Fatos ainda não avaliados:** `tb_fat_procedimento`, `tb_fat_complementar`, `tb_fat_atendimento_domiciliar`. Etapa 1 define as fontes e a deduplicação entre fichas.
- **Como o CAPS registra:** FAI, ficha de procedimentos, atividade coletiva ou prontuário direto. Isso define quais fatos contêm a produção.
- **`co_dim_*` = 1** significa "não informado" (armadilha 4): usar `LEFT JOIN` e tratar como pendência.
