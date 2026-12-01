# Requisitos

Especificação do que o sistema deve fazer, derivada do [prompt original](historico/prompt_original.md) e das decisões posteriores ([decisoes.md](decisoes.md)). Cada requisito aponta onde é atendido e como é verificado.

## Contexto

Um CAPS de Teresina (PI) registra a produção no PEC e-SUS APS. A Fundação Municipal de Saúde (FMS) recebe essa produção em dois formatos de exportação do DATASUS, que são importados nos sistemas oficiais:

| Instrumento | Arquivo | Sistema oficial |
|---|---|---|
| BPA, consolidado (BPA-C) e individualizado (BPA-I) | `PAxxxxxx.mmm` | BPA-Mag |
| RAAS-PSI, Registro das Ações Ambulatoriais de Saúde, psicossocial | `AAxxxxxx.mmm` | RAAS3 |

`xxxxxx` são os 6 primeiros dígitos do CNES e `mmm` o mês (`JAN` a `DEZ`).

**Objetivo:** gerar esses arquivos direto do banco do PEC, validados e prontos para importar, sem digitação, para qualquer unidade configurada.

## Partes interessadas

| Quem | Interesse |
|---|---|
| Responsável pelo sistema no CAPS | Gerar a produção do mês e corrigir glosas com pouco esforço |
| Faturamento da FMS | Receber arquivos aceitos pelos sistemas oficiais; informar glosas |
| TI da FMS | Autorizar e fornecer acesso somente leitura ao PEC |
| Pacientes (titulares dos dados) | Proteção dos dados pessoais (LGPD) |

## Escopo

**Dentro:** leitura do PEC; geração de RAAS-PSI e BPA (C e I); validação com relatório; conferência com SIGTAP, BDSIA e CNES; tela local para gerar e corrigir glosas; configuração por unidade; verificação estrutural do banco real.

**Fora:** alterar o PEC; digitar dados por paciente (exceto CNS ou CPF de quem não tem nenhum dos dois, D30); enviar os arquivos à FMS (é manual); importar nos sistemas oficiais; outros instrumentos (APAC, AIH, e-SUS AB).

## Requisitos funcionais

| ID | Requisito | Onde | Verificação |
|---|---|---|---|
| RF01 | Ler do PEC, só para leitura, a produção da competência filtrada pelo CNES da unidade: ações individuais, procedimentos, atividades coletivas, pacientes, CIDs, desfechos e cadastros | `core/extracao.py`, `sql/` | `tests/test_extracao_simulado.py` |
| RF02 | Gerar o arquivo RAAS-PSI no layout atual, com uma linha 15 por paciente seguida das linhas 16 das ações, e o protocolo que o acompanha | `raas/`, `core/layout.py` | `tests/test_raas_regras.py`, `test_raas_simulado.py`, `test_protocolo_raas.py` |
| RF03 | Gerar o arquivo BPA com linhas BPA-C (02) e BPA-I (03), folhas e sequências, e o `RELEXP.PRN` | `bpa/` | `tests/test_bpa_regras.py`, `test_bpa_simulado.py`, `test_relexp.py` |
| RF04 | Validar tudo antes de gravar e produzir relatório de erros e avisos por registro, identificado por ID técnico | `core/relatorio.py`, `core/validadores.py`, `core/producao.py` | `tests/test_nucleo.py`, `test_validadores.py` |
| RF05 | Não gravar o arquivo quando houver erro bloqueante; tirar da pasta do mês o arquivo da geração anterior | `core/arquivo.py`, `bpa/__main__.py`, `raas/__main__.py` | `tests/test_execucao.py`, `test_nucleo.py` |
| RF06 | Modo só validação, sem gerar arquivo | `--validar-apenas`; botão "Buscar dados do PEC" | `tests/test_execucao.py`, `test_painel.py` |
| RF07 | Decidir o instrumento de cada procedimento pelo SIGTAP da competência e restringir à lista da unidade | `core/sigtap.py`, `bpa/regras.py`, `core/producao.py` | `tests/test_bpa_regras.py` |
| RF08 | Conferir CBO, CID, sexo, idade, quantidade e atributos pelo SIGTAP; profissional, CBO e serviço pelo CNES (avisos); versão do BDSIA | `core/producao.py`, `core/cnes.py`, `core/bdsia.py` | `tests/test_cnes.py`, `test_raas_regras.py` |
| RF09 | Configurar cada unidade num arquivo, sem mudar o código | `config/`, `core/config.py` | `tests/test_nucleo.py`, `test_formato_oficial.py` |
| RF10 | Tela local para buscar, gerar e abrir a pasta do mês; aba Glosas para corrigir registros, guardar as correções e reaplicá-las em toda geração do mês | `interface/`, `core/glosas.py` | `tests/test_painel.py`, `test_glosas.py`, `test_interface.py` |
| RF11 | Completar CNS ou CPF de paciente sem nenhum dos dois no PEC, com prioridade do PEC | `core/complementos.py` | `tests/test_complementos.py` |
| RF12 | Atualizar as bases públicas: SIGTAP e BDSIA a cada execução; CNES uma vez por mês | `core/sigtap.py`, `core/bdsia.py`, `ferramentas/` | `tests/test_nucleo.py`, `test_cnes.py` |
| RF13 | Ferramentas para verificar o banco real só com estrutura e contagens | `tools/inspeciona_banco.py`, `ferramentas/diagnostico_procedimentos.py` | Roteiro em [verificar_banco_real.md](operacao/verificar_banco_real.md) |

## Requisitos não funcionais

Os seis primeiros são as **regras inegociáveis** do projeto.

| ID | Requisito | Como é garantido |
|---|---|---|
| RNF01 | Os layouts oficiais são a fonte da verdade: nunca inventar posição, tamanho ou domínio de campo | Especificações YAML geradas das tabelas transcritas dos PDFs (`tools/gera_specs.py`); `tests/test_layout.py` confere que estão em dia |
| RNF02 | Nunca inventar tabelas ou colunas do PEC; campo sem fonte no PEC vira configuração ou regra explícita, nunca valor chutado | Mapeamento em [especificacao/](especificacao/), com status de cada campo; consultas marcadas como SIMULADO até a confirmação no banco real |
| RNF03 | Banco somente leitura; credenciais só no `.env` | Sessão em `default_transaction_read_only`, conferida a cada conexão (`core/banco.py`) |
| RNF04 | LGPD: dados reais nunca no Git, em logs, em mensagens de erro ou em conversas com IA; relatórios só com IDs técnicos; testes só com dados fictícios | [SECURITY.md](../SECURITY.md); `.gitignore`; gancho de commit e CI com `tools/verifica_seguranca.py`; relatório recusa identificador com 11 dígitos ou mais |
| RNF05 | Não gerar arquivo com erro bloqueante | `core/arquivo.py` recusa a gravação; D09 |
| RNF06 | Trabalhar em etapas pequenas, com testes a cada etapa | [CONTRIBUTING.md](../CONTRIBUTING.md) |
| RNF07 | Escalável para outras unidades | RF09 |
| RNF08 | Python 3.11 ou superior, poucas dependências (`psycopg`, `pyyaml`), sem frameworks pesados; código simples, funções pequenas | `pyproject.toml`; tela com a biblioteca padrão (`http.server`) |
| RNF09 | Português nas mensagens, comentários e documentação | Revisão |
| RNF10 | Tela acessível só no próprio computador | 127.0.0.1, porta sorteada, senha por abertura, conferência do endereço ([SECURITY.md](../SECURITY.md#tela-local)) |
| RNF11 | Qualidade verificável automaticamente | Testes (pytest), lint (ruff) e verificação de segurança na CI, em Linux (com banco simulado) e Windows |

## Critérios de aceitação

| ID | Critério | Situação em 01/12/2026 |
|---|---|---|
| CA01 | Arquivos importados sem erro no BPA-Mag 05.00 e no RAAS3 03.01, com a TI da FMS | Formato aceito em 16/11/2026 com dados fictícios; falta o teste com o PEC real ([teste_importacao.md](operacao/teste_importacao.md)) |
| CA02 | Campo de controle recalculado igual ao dos arquivos reais de referência | Confere em todos, exceto os 2 de janeiro/2021 (D21) |
| CA03 | Todos os testes passando na CI | 380 testes, inclusive os de banco no banco simulado |
| CA04 | Consultas confirmadas no banco real do CAPS | Pendente: sem acesso ao PEC real ([verificar_banco_real.md](operacao/verificar_banco_real.md)) |

## Entradas

| Entrada | Onde |
|---|---|
| Layouts oficiais (BPA, RAAS) e notas do RAAS3 | `docs/oficiais/` (PDF e texto extraído) |
| Banco do PEC (PostgreSQL) | Acesso pelo `.env`, somente leitura |
| SIGTAP, BDSIA e CNES | FTP do DATASUS, salvos em `dados/` |
| Arquivos de produção reais de 2020/2021 | `referencia_real/`, só nesta máquina, fora do Git; usados só para conferir estrutura |
