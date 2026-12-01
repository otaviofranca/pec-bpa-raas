# Mapeamento BPA: layout → PEC

> **ESQUEMA SIMULADO.** As colunas vêm do mapa `esus-mapeamento-sql` (PEC 5.6.1; as colunas usadas são iguais na 5.5.28) e rodaram apenas no banco fictício de `db_simulado/`. **Nada aqui foi confirmado no banco real do PEC.** Ver [verificar_banco_real.md](../operacao/verificar_banco_real.md).

Caminhos de código (`core/`, `sql/`) são relativos a `src/pec_bpa_raas/`.

Layout: [layout_bpa.md](layout_bpa.md). Consultas em `sql/`. Status explicados em [mapeamento_raas.md](mapeamento_raas.md). Pendências: [pendencias_fms.md](../pendencias_fms.md).

Regra de paciente: **CPF ou CNS, nunca os dois.** CPF válido tem prioridade (decisão do responsável). Mesmo CNS ou CPF em `co_cidadao` diferentes é erro bloqueante. No BPA-I, paciente sem os dois também é erro bloqueante, mesmo sem exigência do SIGTAP; o número pode ser digitado na ficha da aba Glosas (`dados/complementos/`) e vale em todos os meses até o PEC ser preenchido.

## Linha 01: cabeçalho

| Seq | Campo | Fonte | Transformação | Status |
|--:|---|---|---|---|
| 1 | cbc_codlinha | 01 | | LAYOUT |
| 2 | cbc-hdr | #BPA# | | LAYOUT |
| 3 | cbc-mvm | Parâmetro `--competencia` | AAAAMM | CALC |
| 4 | cbc-lin | Linhas de dados + 1 | Os 9 arquivos reais incluem o cabeçalho | CALC, a confirmar no BPA-Mag |
| 5 | cbc-flh | Folhas do BPA-C + folhas de cada profissional no BPA-I | Como conta o BPA-Mag 05.00 | CALC |
| 6 | cbc-smt-vrf | `core/controle.py` | 9/9 arquivos reais conferem | CALC |
| 7 | cbc-rsp | `orgao_responsavel` | | CONFIG |
| 8 | cbc-sgl | `sigla` | | CONFIG |
| 9 | cbc-cgccpf | `cnpj` | | CONFIG |
| 10 | cbc-dst | `destino_nome` | | CONFIG |
| 11 | cbc-dst-in | `destino_indicador` | | CONFIG, PENDENTE |
| 12 | cbc_versao | `bpa.versao_sistema` | | CONFIG |
| 13 | cbc-fim | CR+LF | Versão em 121–126 e cabeçalho de 128 posições no `caps_ad.yml`, como grava o BPA-Mag | CONFIG |

## Linha 02: BPA-C consolidado

Agrega ações por CBO, procedimento e idade. O destino e a contagem seguem o SIGTAP e estão em [procedimentos_caps.md](procedimentos_caps.md).

| Seq | Campo | Obr | Fonte | Transformação | Status |
|--:|---|:-:|---|---|---|
| 1 | prd-ident | | 02 | | LAYOUT |
| 2 | prd-cnes | X | `cnes` | | CONFIG |
| 3 | prd-cmp | X | Parâmetro | AAAAMM | CALC |
| 4 | prd_cbo | | `tb_dim_cbo.nu_cbo` | | MAPA |
| 5 | prd-flh | X | Sequencial | 001 a 999 | CALC |
| 6 | prd-seq | | Sequencial na folha | 01 a 20 | CALC |
| 7 | prd-pa | | `tb_dim_procedimento.co_proced` | 10 dígitos | MAPA |
| 8 | prd-idade | | `tb_cidadao.dt_nascimento` | Só com atributo 012 do SIGTAP; senão 000 | CALC + SIGTAP |
| 9 | prd-qt | | Ações agrupadas | Ação só de BPA-C em atividade coletiva: 1 por atividade. Matriciamento: 1 por usuário | CALC, a confirmar |
| 10 | prd-org | | `bpa.org` = EXT | | CONFIG, PENDENTE |
| 11 | prd-fim | | CR+LF | | LAYOUT |

## Linha 03: BPA-I individualizado

Uma linha por ação de `sql/acoes_*.sql`.

| Seq | Campo | Obr | Fonte | Transformação | Status |
|--:|---|:-:|---|---|---|
| 1 | prd-ident | | 03 | | LAYOUT |
| 2 | prd-cnes | X | `cnes` | | CONFIG |
| 3 | prd-cmp | X | Parâmetro | AAAAMM | CALC |
| 4 | prd_cnsmed | X | `tb_dim_profissional.nu_cns` | Valida DV | MAPA |
| 5 | prd_cbo | X | `tb_dim_cbo.nu_cbo` | | MAPA |
| 6 | prd_dtaten | | `co_dim_tempo` | AAAAMMDD | MAPA |
| 7 | prd-flh | X | Por profissional e CBO | 001 a 999 | CALC |
| 8 | prd-seq | | Sequencial na folha | 01 a 99 | CALC |
| 9 | prd-pa | | `tb_dim_procedimento.co_proced` | 10 dígitos; código CDS é erro | MAPA |
| 10 | prd-cnspac | | `tb_cidadao.nu_cns` | Valida DV; brancos se usar CPF | MAPA |
| 11 | prd-sexo | | `tb_cidadao.no_sexo` | Primeira letra | MAPA, incerto |
| 12 | prd-ibge | | `tb_localidade.co_ibge` | 6 primeiros dígitos | MAPA |
| 13 | prd-cid | | `sql/cids_competencia.sql` | CID aceito pelo SIGTAP: primeiro o do atendimento, depois o mais recente do paciente | MAPA + SIGTAP, incerto |
| 14 | prd-idade | | `tb_cidadao.dt_nascimento` | Idade na data do atendimento | CALC |
| 15 | prd-qt | | Sem coluna de quantidade nos fatos | Cada linha vale 1 | CALC, incerto |
| 16 | prd-caten | | Não existe no PEC; `bpa.carater_padrao` = 01 | Manual do BPA: obrigatório | CONFIG, PENDENTE |
| 17 | prd-naut | | Não existe no PEC | Em branco, como nos reais | VAZIO |
| 18 | prd-org | | `bpa.org` = EXT | | CONFIG, PENDENTE |
| 19 | prd-nmpac | | `tb_cidadao.no_cidadao` | Normaliza e corta em 30 | MAPA |
| 20 | prd-dtnasc | | `tb_cidadao.dt_nascimento` | AAAAMMDD | MAPA |
| 21 | prd-raca | X | `tb_raca_cor.nu_ms` | 01 a 05 e 99 | MAPA, incerto |
| 22 | prd-etnia | | `tb_etnia.co_etnia_cadsus` | Só com raça 05 | MAPA, incerto |
| 23 | prd-nac | | `bpa.nacionalidade_padrao` = 010 (brasileira), decisão do responsável | Igual para todos; não lê o PEC | CONFIG |
| 24 | prd_srv | | SIGTAP, `dados/sigtap/AAAAMM.json` | Por procedimento | SIGTAP |
| 25 | prd_clf | | SIGTAP, `dados/sigtap/AAAAMM.json` | Por procedimento | SIGTAP |
| 26 | prd_equipe_seq | | Não existe no PEC | | VAZIO |
| 27 | prd_equipe_area | | `tb_cidadao.nu_area`, de outro conceito | | VAZIO |
| 28 | prd_cnpj | | Só para OPM, não se aplica ao CAPS | | VAZIO |
| 29 | prd_cep_pcnte | | `tb_cidadao.ds_cep` | 8 dígitos | MAPA |
| 30 | prd_lograd_pcnte | | `tb_tipo_logradouro.nu_dne` | Ou `co_tp_logradouro_cadsus` | MAPA, incerto |
| 31 | prd_end_pcnte | | `tb_cidadao.ds_logradouro` | Normaliza e corta em 30 | MAPA |
| 32 | prd_compl_pcnte | | `tb_cidadao.ds_complemento` | Normaliza e corta em 10 | MAPA |
| 33 | prd_num_pcnte | | `tb_cidadao.nu_numero`, `st_sem_numero` | Vazio vira SN | MAPA |
| 34 | prd_bairro_pcnte | | `tb_cidadao.no_bairro` | Normaliza e corta em 30 | MAPA |
| 35 | prd_ddtel_pcnte | | `tb_cidadao.nu_telefone_*` | Dígitos, até 11 | MAPA |
| 36 | prd_email_pcnte | | `tb_cidadao.ds_email` | Maior que 40 é erro | MAPA |
| 37 | prd_ine | X | `tb_dim_equipe.nu_ine`, se `bpa.preenche_ine` = true | Atenção Primária: obrigatório, zeros à esquerda. CAPS (`false`): em branco | MAPA + CONFIG |
| 38 | prd_cpf_pcnte | | `tb_cidadao.nu_cpf` | Preferencial; brancos só sem CPF válido | MAPA |
| 38 | prd_situacao_rua | | `tb_fat_cad_individual.st_morador_rua` | Sem informação: branco. Só a partir de 12/2024 | MAPA |
| 39 | prd_sem_cpf | | `tb_cidadao.st_nao_possui_cpf` | Sem informação: branco. Só a partir de 07/2026 | MAPA |
| 40 | prd-fim | | CR+LF | | LAYOUT |
