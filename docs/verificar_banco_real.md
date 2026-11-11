# O que verificar no banco real do PEC

O banco atual é **simulado**. Ele prova que as consultas funcionam com o esquema inferido do mapa, não que o PEC do CAPS seja igual.

## Como trocar para o banco real

1. Obtenha da TI da FMS a autorização e um usuário **somente leitura**, de preferência em cópia ou réplica.
2. Altere apenas o `.env`.
3. Rode `python tools/inspeciona_banco.py` e compare o `inspecao_banco.txt` com `db_simulado/01_schema.sql`.
4. Ajuste o que divergir nos arquivos de `sql/` e nos mapeamentos, sem mudar o código.

**Nunca** rode `tools/popula_banco_ficticio.py` no banco real. Ele recusa bancos sem o marcador do ambiente simulado.

## Estrutura

- [ ] Versão do PEC instalada. O mapa é da 5.5.28.
- [ ] As 26 tabelas e as colunas usadas em `sql/` existem, com os mesmos tipos.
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
