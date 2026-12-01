# O que verificar no banco real do PEC

O banco atual é **simulado** ([banco_simulado.md](banco_simulado.md)). Ele prova que as consultas funcionam com o esquema inferido do mapa, não que o PEC do CAPS seja igual.

Os comandos rodam na raiz do projeto, com o ambiente instalado (`Instalar sistema.bat`). As consultas ficam em `src/pec_bpa_raas/sql/`.

## Como trocar para o banco real

1. Obtenha da TI da FMS a autorização e um usuário **somente leitura**, de preferência em cópia ou réplica.
2. Altere apenas o `.env` (modelo em `.env.example`). O sistema confere, a cada conexão, que a sessão ficou em modo somente leitura.
3. Rode `.venv\Scripts\python tools\inspeciona_banco.py` e compare o `inspecao_banco.txt` (fora do Git) com `db_simulado/01_schema.sql`. A ferramenta lê só o catálogo do banco, nunca dados de pacientes, e funciona sozinha, com `psycopg` ou `psycopg2`: pode ser entregue à TI.
4. Ajuste o que divergir nos arquivos de `src/pec_bpa_raas/sql/` e nos mapeamentos ([especificacao/](../especificacao/)), sem mudar o código. Troque o status do cabeçalho da consulta de SIMULADO para confirmada.

**Nunca** rode `tools/popula_banco_ficticio.py` no banco real. Ele recusa bancos sem o marcador do ambiente simulado.

## Conferir primeiro: o procedimento do atendimento individual

**Não gere produção real antes deste item.** Se ele estiver errado, o arquivo sai com procedimentos que não foram feitos, ou sem os que foram.

`src/pec_bpa_raas/sql/acoes_fai.sql` trata cada linha de `tb_fat_atd_ind_procedimentos.co_dim_procedimento_avaliado` como um procedimento realizado. O mapa (`esus-mapeamento-sql`, PEC 5.5.28) deixa dúvida:

- a coluna é descrita como "Código SIGTAP do procedimento avaliado" (há também `co_dim_procedimento_solicitado`);
- a própria tabela, e os resumos `ds_filtro_proced_avaliados` do atendimento, falam em **resultados de exames registrados**;
- nas consultas do mapa 5.6.1, um procedimento executado (aferição de pressão, `0301100039`) é procurado na **ficha de procedimentos**, e o campo "avaliado" é usado para exames (testes rápidos, hemoglobina glicada);
- a consulta `modelagem_dw/06`, que serviu de base, é uma demonstração de junção cujo exemplo é um exame;
- há uma tabela própria de exames, `tb_fat_atd_ind_exames`.

O banco simulado grava o procedimento realizado nessa coluna, então os testes passam de qualquer forma: eles **não** respondem a pergunta.

Como conferir:

- [ ] Escolha um mês fechado e um dia em que a equipe saiba o que fez (por exemplo, uma consulta com procedimento registrado e uma com apenas pedido ou resultado de exame).
- [ ] Rode `.venv\Scripts\python -m pec_bpa_raas diagnostico --unidade caps_ad --competencia AAAAMM`. A saída tem só códigos e contagens.
- [ ] Procedimentos do CAPS (`03.01.08.…`) aparecem em **consulta: avaliado**? Ou só na **ficha de procedimentos**?
- [ ] Códigos de exame (grupo `02`) aparecem em **consulta: avaliado**? Se sim, a coluna guarda resultado de exame.
- [ ] A coluna **também na ficha** é maior que zero? A mesma ação está nas duas fontes e seria contada duas vezes.
- [ ] Compare as quantidades com o que a equipe registrou no PEC naquele dia.

O que fazer com a resposta:

| Resultado | Ajuste |
|---|---|
| Os procedimentos realizados estão em "avaliado", sem exames misturados e sem repetição | Nenhum |
| Estão só na ficha de procedimentos; "avaliado" traz exames | Retirar `acoes_fai` da produção |
| Estão nas duas fontes | Contar uma só (definir qual) |
| Estão em outro lugar | Mapear a tabela correta antes de usar o sistema |

Em unidade sem `procedimentos_permitidos` na configuração, nada filtra esses códigos: exames poderiam entrar no BPA.

## Estrutura

- [ ] Versão do PEC instalada. O mapa em `esus-mapeamento-sql/` é da 5.6.1; o da 5.5.28 está na marca `v1.0.0` do mesmo repositório. As colunas usadas nas consultas são iguais nas duas.
- [ ] As 26 tabelas e as colunas usadas em `src/pec_bpa_raas/sql/` existem, com os mesmos tipos.
- [ ] Versão do PostgreSQL. O PEC pode rodar em 9.6: confirmar que as consultas executam.

## Onde a produção do CAPS está registrada

- [ ] Quais fichas o CAPS usa: FAI, ficha de procedimentos, atividade coletiva, atendimento domiciliar ou prontuário direto.
- [ ] Se a mesma ação aparece em mais de uma ficha, o que geraria dupla contagem.
- [ ] Se `tb_fat_procedimento`, `tb_fat_complementar` e `tb_fat_atendimento_domiciliar` guardam produção do CAPS.
- [ ] Se o CAPS usa `co_dim_unidade_saude_1` e `co_dim_profissional_1` como responsável, ou se o `_2` também gera produção.
- [ ] Se há fatos com `co_dim_tempo` nulo, que as consultas por competência não enxergam.
- [ ] Se existe alguma coluna de quantidade. Hoje cada linha vale 1.
- [ ] Como o CAPS registra matriciamento e articulação de redes no PEC: atividade coletiva, com ou sem participantes, e se `co_dim_procedimento` vem preenchido.

## Valores que o banco simulado apenas supôs

- [ ] `tb_dim_unidade_saude.nu_cnes`: formato exato, com ou sem zeros à esquerda ou espaços.
- [ ] Código 1 das dimensões significa "não informado" em todas elas.
- [ ] `tb_dim_procedimento.co_proced`: quais códigos estão em SIGTAP e quais em CDS.
- [ ] `tb_cidadao.no_sexo`: valores gravados. A regra usa a primeira letra.
- [ ] `tb_raca_cor.nu_ms`: se equivale a 01–05 e 99.
- [ ] `tb_etnia.co_etnia_cadsus`: se equivale à Portaria SAS 508/2010.
- [ ] `tb_tipo_logradouro`: se `nu_dne` ou `co_tp_logradouro_cadsus` é o código do SIA.
- [ ] `tb_localidade.co_ibge`: sempre com 7 dígitos.
- [ ] `tb_dim_local_atendimento`: lista real de locais.
- [ ] `st_nao_possui_cpf`, `st_sem_numero`, `st_morador_rua`, `st_alcool`, `st_outra_droga`: valores 0, 1 ou nulo.

## Fontes das regras da RAAS

- [ ] `tb_situacao_rua` e `tb_condicoes_saude_auto`: como se ligam ao cidadão e se estão preenchidas no CAPS.
- [ ] `tb_tipo_equipe.sg_tipo_equipe`: quais siglas correspondem a ESF.
- [ ] `tb_dim_tipo_atendimento`: descrição real da demanda espontânea.
- [ ] `st_conduta_alta_episodio` e `st_encaminhamento_caps`: se a equipe do CAPS realmente marca essas condutas.

## Pessoas

- [ ] Duplicidade real em `tb_cidadao`, inclusive `st_unificado` e `st_ativo`.
- [ ] Registros de `tb_fat_cidadao_pec` sem `co_cidadao` e como se casam por CPF ou CNS.
- [ ] Cadastro individual: quantos pacientes do CAPS têm, e em qual `co_fat_cidadao_pec`.
- [ ] `tb_cidadao_vinculacao_equipe`: se identifica equipes de ESF.

## Carga e operação

- [ ] Horário da carga noturna do DW, para só fechar a competência depois dela.
- [ ] `st_registro_valido` nulo ou 0 nas dimensões: efeito nas consultas.
- [ ] Tempo das consultas dentro do limite de 120 segundos.
