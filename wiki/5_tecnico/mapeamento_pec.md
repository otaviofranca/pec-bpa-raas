# Mapeamento do PEC

De onde vem cada informação dos arquivos. Para cada campo do layout, o mapeamento completo está em [mapeamento_raas.md](../../docs/especificacao/mapeamento_raas.md) e [mapeamento_bpa.md](../../docs/especificacao/mapeamento_bpa.md); esta página dá a visão de conjunto.

> **Esquema simulado.** As colunas vêm do mapa `esus-mapeamento-sql` (PEC 5.6.1; as usadas são iguais na 5.5.28) e só rodaram no banco simulado. **Nada foi confirmado no banco real** ([verificar_banco_real.md](../../docs/operacao/verificar_banco_real.md)).

## As fontes de cada campo

Todo campo do layout tem um status, que diz de onde ele vem:

| Status | Significado | Exemplos |
|---|---|---|
| `LAYOUT` | Valor fixo definido pelo PDF | Indicador de linha (`01`, `15`, `16`), `#RAS#`, `#BPA#` |
| `MAPA` | Coluna do PEC, a confirmar no banco real | Nome, nascimento, sexo, CNS, CPF, procedimento, CBO, data |
| `CALC` | Calculado pelo sistema | Campo de controle, folhas, sequências, quantidades do BPA-C |
| `CONFIG` | Configuração da unidade | CNES, CNPJ, órgão, destino, versão do sistema, caráter, nacionalidade |
| `SIGTAP` | Tabela oficial da competência | Instrumento, serviço e classificação, compatibilidades |
| `REGRA` | **Sem coluna direta no PEC**: deduzido de outros dados por regra explícita, com aprovação pedida à FMS | Origem, destino, motivo de saída, drogas, cobertura de ESF, início da validade |
| `VAZIO` | Em branco: o layout permite e não há fonte | Prontuário, autorização no CAPS |
| `PENDENTE` | Depende de resposta da FMS | Itens de [pendencias_fms.md](../../docs/pendencias_fms.md) |

Não há digitação por paciente, exceto o CNS ou o CPF de quem não tem nenhum dos dois no PEC ([D30](../../docs/decisoes.md#d30-a-unidade-não-digita-dados-por-paciente)).

## As consultas

As 15 consultas ficam em `src/pec_bpa_raas/sql/`, uma por arquivo, todas somente leitura e filtradas pelo CNES e pela competência.

| Consulta | O que traz | Status |
|---|---|---|
| `acoes_fai.sql` | Ações da Ficha de Atendimento Individual | SIMULADO |
| `acoes_ficha_procedimentos.sql` | Ações da ficha de procedimentos | SIMULADO |
| `acoes_coletivas.sql` | Ações de atividade coletiva, uma linha por participante | SIMULADO |
| `atividades_coletivas.sql` | Atividades coletivas com procedimento, uma linha por atividade | SIMULADO |
| `pacientes.sql` | Dados cadastrais de quem teve ação na competência | SIMULADO |
| `cids_competencia.sql` | CIDs registrados nos atendimentos individuais da competência | SIMULADO |
| `cids_historico.sql` | CIDs registrados na unidade antes da competência, para quem teve ação no mês | SIMULADO |
| `primeira_acao_unidade.sql` | Primeira consulta e primeira ação de cada cidadão na unidade, em todo o histórico | SIMULADO |
| `desfecho_competencia.sql` | Condutas de alta e de encaminhamento a CAPS registradas na competência | SIMULADO |
| `situacao_rua.sql` | Registro de situação de rua mais recente do cidadão | SIMULADO |
| `cadastro_individual_recente.sql` | Situação de rua e uso de álcool e drogas na ficha de cadastro mais recente | SIMULADO |
| `condicoes_saude.sql` | Uso de álcool e outras drogas autorreferido, registro mais recente | SIMULADO |
| `vinculo_equipe.sql` | Vínculo mais recente do cidadão com equipe, para a cobertura de ESF | SIMULADO |
| `nomes_pacientes.sql` | Nome dos pacientes, **só para a tela** | SIMULADO |
| `diagnostico_procedimentos.sql` | Onde o PEC grava o procedimento realizado, só com códigos e contagens | Para rodar no banco real |

Cada arquivo começa com um cabeçalho de comentário: título, status, tabelas, parâmetros, consulta de base no mapa e observações. Os parâmetros são sempre `%(cnes)s`, `%(inicio)s` e `%(fim)s` (inteiros `AAAAMMDD`), passados ao driver, nunca concatenados.

As 26 tabelas usadas estão em [O PEC e-SUS APS](../2_contexto/pec_esus_aps.md#as-tabelas-usadas).

## Os campos sem coluna no PEC

| Informação | Como é resolvida | Decisão |
|---|---|---|
| Origem do paciente | `01`, demanda espontânea, para todos | [D34](../../docs/decisoes.md#d34-origem-do-paciente-demanda-espontânea) |
| Destino do paciente | Permanência, salvo óbito do cadastro | [D38](../../docs/decisoes.md#d38-destino-permanência-para-todos) |
| Motivo de saída | Pelo destino | [D39](../../docs/decisoes.md#d39-motivo-de-saída-pelo-destino) |
| Uso de drogas e tipos | Pelo CID e pelo cadastro | [D37](../../docs/decisoes.md#d37-uso-de-drogas-pela-regra-original) |
| Situação de rua | Registro de situação de rua ou cadastro | Regra explícita |
| Cobertura de ESF | Vínculo com equipe cuja sigla é de ESF | Regra explícita |
| Data de admissão | A ficha mais antiga na unidade | [D35](../../docs/decisoes.md#d35-data-de-admissão) |
| CID principal | O mais recente aceito pelo SIGTAP | [D33](../../docs/decisoes.md#d33-cid-principal-da-raas) |
| Caráter do atendimento | `01` por configuração | [D10](../../docs/decisoes.md#d10-formato-dos-programas-oficiais) |
| Nacionalidade | `010` por configuração | [D18](../../docs/decisoes.md#d18-nacionalidade-brasileira-para-todos) |
| Local da ação | `C` por configuração | [D40](../../docs/decisoes.md#d40-local-da-ação-sempre-no-caps) |
| Autorização | Em branco no CAPS | [D13](../../docs/decisoes.md#d13-autorização-da-raas-em-branco-no-caps) |
| INE | Em branco fora da Atenção Primária | [D14](../../docs/decisoes.md#d14-ine-no-bpa-i-só-na-atenção-primária) |
| Prontuário | Em branco | [D36](../../docs/decisoes.md#d36-prontuário-em-branco) |

## Como ajustar ao banco real

1. Rode `tools/inspeciona_banco.py` e compare com `db_simulado/01_schema.sql`.
2. Ajuste o que divergir **só** nos arquivos de `sql/`, mantendo os nomes das colunas devolvidas, e nos mapeamentos de `docs/especificacao/`.
3. Se mudou tabela, atualize o banco simulado por `tools/gera_schema_simulado.py`.
4. Troque o status no cabeçalho da consulta de SIMULADO para confirmada.
5. Rode os testes com o banco simulado.

`tests/test_comandos.py` exige que toda consulta citada no código exista em `sql/` e que todo arquivo de `sql/` seja usado.

## Leia também

- [O PEC e-SUS APS](../2_contexto/pec_esus_aps.md)
- [Layouts dos arquivos](layouts.md)
- [Regras de negócio](regras_de_negocio.md)

<!-- navegação: gerada por tools/gera_navegacao_wiki.py a partir de _Sidebar.md; não edite à mão -->

---

[← Layouts dos arquivos](layouts.md) · [Início](../README.md) · [Índice](../_Sidebar.md) · [Segurança e autenticação →](seguranca.md)

<sub>Wiki do PEC → BPA e RAAS · sem dados de pacientes (LGPD) · em caso de divergência, valem os documentos de docs/</sub>
<!-- fim da navegação -->
