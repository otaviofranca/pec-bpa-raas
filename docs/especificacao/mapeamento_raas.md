# Mapeamento RAAS-PSI: layout → PEC

> **ESQUEMA SIMULADO.** As colunas vêm do mapa `esus-mapeamento-sql` (PEC 5.6.1; as colunas usadas são iguais na 5.5.28) e rodaram apenas no banco fictício de `db_simulado/`. **Nada aqui foi confirmado no banco real do PEC.** Ver [verificar_banco_real.md](../operacao/verificar_banco_real.md).

Caminhos de código (`core/`, `sql/`) são relativos a `src/pec_bpa_raas/`.

Layout: [layout_raas.md](layout_raas.md). Consultas em `sql/`. Pendências: [pendencias_fms.md](../pendencias_fms.md).

| Status | Significado |
|---|---|
| LAYOUT | Valor fixo definido pelo PDF |
| MAPA | Coluna do mapa, a confirmar no banco real |
| CALC | Calculado pelo sistema |
| CONFIG | `config/<unidade>.yml` |
| SIGTAP | Tabela oficial do DATASUS, em `dados/sigtap/AAAAMM.json` (automático, ou `python -m pec_bpa_raas sigtap`) |
| REGRA | **Sem coluna direta no PEC.** Deduzido de outros dados do PEC por regra explícita. Não há digitação por paciente (decisão do responsável). A regra precisa de aprovação da FMS |
| VAZIO | Em branco: o layout permite e não há fonte |
| PENDENTE | Depende de resposta da FMS |

Regras transversais: um paciente por pessoa (mesmo CNS ou CPF em `co_cidadao` diferentes é erro bloqueante); CPF válido tem prioridade e zera o CNS (decisão do responsável); sem CPF válido, grava o CNS e zera o CPF. Sem os dois no PEC, vale o número digitado na ficha da aba Glosas (`dados/complementos/`), em todos os meses até o PEC ser preenchido; sem isso, erro bloqueante.

## Linha 01: cabeçalho

| Seq | Campo | Fonte | Transformação | Status |
|--:|---|---|---|---|
| 1 | cbc-codlinha | 01 | | LAYOUT |
| 2 | cbc-hdr | #RAS# | | LAYOUT |
| 3 | cbc-mvm | Parâmetro `--competencia` | AAAAMM | CALC |
| 4 | cbc-lin | Quantidade de linhas 15 | Zeros à esquerda | CALC |
| 5 | cbc-smt-vrf | `core/controle.py` | Ver layout | CALC |
| 6 | cbc-rsp | `orgao_responsavel` | | CONFIG |
| 7 | cbc-sgl | `sigla` | | CONFIG |
| 8 | cbc-cgccpf | `cnpj` | Zeros à esquerda | CONFIG |
| 9 | cbc-dst | `destino_nome` | | CONFIG |
| 10 | cbc-dst-in | `destino_indicador` | | CONFIG, PENDENTE |
| 11 | cbc-dtger | Data da geração | AAAAMMDD | CALC |
| 12 | cbc_versao | `raas.versao_sistema` | XX.XX | CONFIG |
| 13 | Filler | Zeros | | LAYOUT |
| 14 | cbc_bdversao | `raas.versao_bdsia`; com `auto`, FTP do DATASUS (`core/bdsia.py`) | Última revisão da competência; sem versão publicada é erro | CONFIG + DATASUS |
| 15 | cbc-fim | CR+LF | 146 posições no `caps_ad.yml`, como gravam o RAAS 02.35 e o RAAS3 03.00 (o PDF descreve 159) | CONFIG |

## Linha 15: paciente

| Seq | Campo | Obr | Fonte | Transformação | Status |
|--:|---|:-:|---|---|---|
| 1 | ras_codlinha_ad_corpo | S | 15 | | LAYOUT |
| 2 | ras_coduf | S | `uf_ibge` | | CONFIG |
| 3 | ras_cmp | S | Parâmetro | AAAAMM | CALC |
| 4 | ras_codcnes | S | `cnes` | | CONFIG |
| 5 | ras_cnspct | N | `tb_cidadao.nu_cns` | Valida DV; zeros se o CPF foi usado | MAPA |
| 6 | ras_dtiinval | S | Sem coluna direta; `sql/primeira_acao_unidade.sql` | Data da primeira consulta (atendimento individual) do paciente no CAPS, nunca posterior ao primeiro atendimento (decisão do responsável, 27/11/2026). Como a consulta também é atendimento, vale a data mais antiga de qualquer ficha em todo o histórico; aviso quando não é de uma consulta | REGRA |
| 7 | ras_dtfimval | N | Não existe no PEC | | VAZIO |
| 8 | ras_nomepcnte | S | `tb_cidadao.no_cidadao` | Normaliza e corta em 30 com aviso | MAPA |
| 9 | ras_npront | N | `nu_prontuario` é texto; layout é numérico | Em branco, como nos reais | VAZIO |
| 10 | ras_nomemae | S | `tb_cidadao.no_mae` | Normaliza; ausente é erro | MAPA |
| 11 | ras_logpcnte | N | `tb_cidadao.ds_logradouro` | Normaliza e corta em 30 | MAPA |
| 12 | ras_numpcnte | N | `tb_cidadao.nu_numero`, `st_sem_numero` | Mais de 5 posições é erro | MAPA, incerto |
| 13 | ras_cplpcnte | N | `tb_cidadao.ds_complemento` | Normaliza e corta em 10 | MAPA |
| 14 | ras_ceppcnte | S | `tb_cidadao.ds_cep` | 8 dígitos | MAPA |
| 15 | ras_munpcnte | S | `tb_cidadao.co_localidade_endereco` → `tb_localidade.co_ibge` | Valida DV; com `raas.municipio_sem_dv`, 6 dígitos + espaço, como gravam os programas oficiais | MAPA |
| 16 | ras_datanascim | S | `tb_cidadao.dt_nascimento` | AAAAMMDD | MAPA |
| 17 | ras_sexopcnte | S | `tb_cidadao.no_sexo` | Primeira letra | MAPA, incerto |
| 18 | ras_raca | S | `tb_raca_cor.nu_ms` | 01 a 05; "sem informação" é erro | MAPA, incerto |
| 19 | ras_nomeresp | S | `tb_cidadao.no_responsavel` | Maior de idade: próprio nome. Menor: responsável ou mãe (regra do PDF) | MAPA + CALC |
| 20 | ras_nascpcnte | S | `raas.nacionalidade_padrao` = 010 (brasileira), decisão do responsável | Igual para todos; não lê o PEC | CONFIG |
| 21 | ras_etnia | N | `tb_etnia.co_etnia_cadsus` | Só com raça 05; indígena sem etnia é erro | MAPA, incerto |
| 22 | ras_telefone | S | `tb_cidadao.nu_telefone_contato`, depois `_residencial`, depois `_celular` | Dígitos, até 11 | MAPA |
| 23 | ras_celular | N | `tb_cidadao.nu_telefone_celular` | Dígitos, até 11 | MAPA |
| 24 | ras_motsaida | S | Sem coluna direta; `raas.motivo_saida_por_destino` | Códigos das Portarias 719/2007 e 384/2010 em 2 posições. Destino 00: 21; 01: 31; 03: 18; 04: 41 | REGRA, PENDENTE |
| 25 | ras_dtobitoalta | N | `tb_cidadao.dt_obito`; na alta, data do atendimento com `st_conduta_alta_episodio` | AAAAMMDD | MAPA + REGRA, PENDENTE |
| 26 | pap_cidp | S | `sql/cids_competencia.sql` | CID mais recente entre os aceitos pelo SIGTAP para as ações do paciente. Sem CID no mês, o mais recente do paciente na unidade (`sql/cids_historico.sql`), com aviso; sem nenhum, erro. A regra precisa de validação clínica | MAPA + SIGTAP, incerto |
| 27–29 | pap_cids1 a 3 | N | `sql/cids_competencia.sql` | Demais CIDs distintos | MAPA, incerto |
| 30 | ras_cidca | N | Não existe no PEC | | VAZIO |
| 31 | ras_carate | N | Não existe no PEC; `raas.carater_padrao` = 01 | Eletivo, como gravam os programas oficiais | CONFIG |
| 32 | ras_origempcn | S | `raas.origem_padrao` = 01 (decisão do responsável) | Demanda espontânea para todos. **O PEC não tem fonte para 02 a 06** | CONFIG, PENDENTE |
| 33 | ras_cobertura_esf | S | `tb_cidadao_vinculacao_equipe.nu_ine` → `tb_equipe.tp_equipe` → `tb_tipo_equipe.sg_tipo_equipe` | S se a equipe vinculada for ESF; senão N | REGRA, incerto |
| 34 | ras_cnes_esd | N | `tb_cidadao_vinculacao_equipe.nu_cnes` | Só se cobertura = S | MAPA, incerto |
| 35 | ras_total_acoes | S | Linhas 16 da folha | | CALC |
| 36 | ras_dest_paciente | S | `tb_cidadao.st_faleceu`, `dt_obito`; `tb_fat_atendimento_individual.st_conduta_alta_episodio`, `st_encaminhamento_caps` | No CAPS AD (`raas.destino_pelas_condutas: false`, decisão do responsável): óbito na competência 04; demais 00 (permanência); alta e encaminhamento também saem como permanência (decisão do responsável, 27/11/2026). Com `true`: óbito 04; alta 03; encaminhado a CAPS 01; demais 00. Para 02 não há fonte | REGRA |
| 37 | ras_org | S | `raas.org_linha_15` = EXT | | CONFIG, PENDENTE |
| 38 | ras_situacao_rua | S | `tb_situacao_rua.st_em_situacao_rua`, `tb_fat_cad_individual.st_morador_rua` | S se algum indicar; sem registro, N | MAPA + REGRA |
| 39 | ras_usu_droga | S | `tb_fat_cad_individual.st_alcool`, `st_outra_droga`, `tb_condicoes_saude_auto`, CIDs F10–F16 e F18–F19 | S se algum indicar; sem registro, N | MAPA + REGRA |
| 40 | ras_usu_tipo_droga | N | CIDs do paciente; `st_alcool` | F10 ou `st_alcool`: A. F14: C. F11–F13, F15, F16, F18, F19 ou `st_outra_droga`: O. **F14 é cocaína em geral, não só crack.** Requer validação clínica | REGRA, incerto |
| 41 | ras_autorizacao | S | Não existe no PEC. O SIGTAP marca a exigência (atributo 036) em 4 dos 26 procedimentos RAAS-PSI | Em branco no CAPS (`layout_overrides`); ação com atributo 036 é erro | REGRA, a confirmar no RAAS3 |
| 42 | ras_bairro | N | `tb_cidadao.no_bairro` | Normaliza e corta em 30 | MAPA |
| 43 | ras_cod_logradouro | N | `tb_tipo_logradouro.nu_dne` | Ou `co_tp_logradouro_cadsus` | MAPA, incerto |
| 44 | ras_email | N | `tb_cidadao.ds_email` | Maior que 40 é erro | MAPA |
| 45 | ras_cpfpct | N | `tb_cidadao.nu_cpf` | Zeros se o CNS foi usado | MAPA |
| 46 | ras_pct_sem_cpf_rgc | N | `tb_cidadao.st_nao_possui_cpf` | 1 = S, 0 = N | MAPA |
| 47 | ras_filler | N | Brancos | | LAYOUT |
| 48 | as_fim | S | CR+LF | | LAYOUT |

## Linha 16: ação

Uma linha por ação de `sql/acoes_fai.sql`, `sql/acoes_ficha_procedimentos.sql` e `sql/acoes_coletivas.sql`.

| Seq | Campo | Obr | Fonte | Transformação | Status |
|--:|---|:-:|---|---|---|
| 1 | ras_codlinha_ad_acoes | S | 16 | | LAYOUT |
| 2–6 | ras_coduf a ras_dtiinval | S/N | Iguais aos da linha 15 | | Como na linha 15 |
| 7 | ras_acao | S | `tb_dim_procedimento.co_proced` | Só entra com instrumento 09 no SIGTAP; código CDS vira aviso e fica de fora | MAPA + SIGTAP |
| 8 | ras_cbo | N | `tb_dim_cbo.nu_cbo` | 6 alfanuméricos | MAPA |
| 9 | ras_cns | N | `tb_dim_profissional.nu_cns` | Valida DV | MAPA |
| 10 | ras_dtexec | N | `co_dim_tempo` | AAAAMMDD | MAPA |
| 11 | ras_srv | N | SIGTAP | Fixo em 115, conforme o manual do RAAS | SIGTAP |
| 12 | ras_class | N | SIGTAP; `raas.classificacao_preferida` = 002 | Precisa estar cadastrada no CNES da unidade | SIGTAP, a confirmar no CNES |
| 13 | ras_qtd | S | Sem coluna de quantidade nos fatos | Cada linha vale 1 | CALC, incerto |
| 14 | ras_org | S | `raas.org_linha_16` = EXT | | CONFIG, PENDENTE |
| 15 | ras_local_realizacao | S | `tb_dim_local_atendimento.ds_local_atendimento` | `raas.local_padrao` (CAPS AD: sempre C) ou mapa para C ou T na configuração; coletiva não tem local | CONFIG |
| 16 | ras_cpfpct | N | Igual à linha 15 | | MAPA |
| 17 | ras_filler | N | Brancos | | LAYOUT |
| 18 | ras_fim | S | CR+LF | | LAYOUT |
