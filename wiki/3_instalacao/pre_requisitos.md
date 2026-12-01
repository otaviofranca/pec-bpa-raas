# Pré-requisitos do sistema

## Para usar na unidade

| Item | Requisito | Observação |
|---|---|---|
| Sistema operacional | **Windows** | Os atalhos `Instalar sistema.bat` e `Abrir sistema.bat` e o botão "Abrir pasta" são do Windows. Os comandos de terminal também rodam em Linux, como mostra a CI |
| Python | **3.11 ou superior** | Pelo site [python.org](https://www.python.org/downloads/). O instalador usa o lançador `py -3`, se existir, ou `python`. O ambiente desta máquina usa o 3.12 |
| Navegador | Microsoft Edge ou Google Chrome | A tela abre em janela própria, sem barra de endereço (`--app`). Sem nenhum dos dois, abre no navegador padrão |
| Internet | Na instalação e a cada execução | Para baixar as dependências, o SIGTAP e o BDSIA (a cada execução) e a base do CNES (uma vez por mês). Sem internet, o sistema usa o que já está salvo e avisa no relatório |
| Banco do PEC | Acesso **somente leitura** ao PostgreSQL do PEC e-SUS APS | Autorizado e fornecido pela TI da FMS, de preferência numa cópia ou réplica ([Configuração de banco de dados](banco_de_dados.md)) |
| Rede | O computador precisa alcançar o servidor do PEC | Porta do PostgreSQL, normalmente 5432 |
| Disco | Espaço para o ambiente `.venv`, os arquivos de produção e a base do CNES | A base do CNES vem num arquivo ZIP mensal do DATASUS |

## Para importar os arquivos

| Programa oficial | Versão | O que precisa |
|---|---|---|
| BPA-Mag | 05.00 | Kit do SIA (BDSIA) da competência importado; a versão aparece no rodapé (por exemplo, `202611a`) |
| RAAS3 | 03.01 | Kit do SIA da competência importado, igual ao que o arquivo informa no cabeçalho |

Faça os testes de importação numa instalação de teste ou com backup ([Backup e recuperação](../8_operacao/backup_e_recuperacao.md)).

## Para desenvolver

| Item | Requisito |
|---|---|
| Python | 3.11 ou superior (a CI testa 3.11 e 3.12) |
| Git | Para o fluxo de ramo e pull request e para o gancho de commit |
| Banco simulado (opcional) | Docker, o pacote `pgserver` ou um PostgreSQL instalado, na porta 55432 ([Configuração via Docker](docker.md)) |
| Sistema operacional | Windows, Linux ou macOS; em Linux e macOS, troque `.venv\Scripts\python` por `.venv/bin/python` |

## Dependências

Poucas, de propósito: sem frameworks pesados ([Stack tecnológica](../5_tecnico/stack_tecnologica.md)).

| Pacote | Versão fixa | Para quê |
|---|---|---|
| `psycopg[binary]` | 3.3.9 | Conexão com o PostgreSQL do PEC |
| `PyYAML` | 6.0.4 | Configuração das unidades e especificações dos layouts |
| `pytest`, `pytest-cov`, `coverage` | 9.2.0, 7.1.0, 7.18.0 | Testes e cobertura (só desenvolvimento) |
| `ruff` | 0.17.6 | Lint (só desenvolvimento) |

As versões fixas estão em `requirements.txt` (execução) e `requirements-dev.txt` (desenvolvimento); as faixas aceitas, em `pyproject.toml`.

## Banco de dados do PEC

- PostgreSQL. A CI testa com o PostgreSQL 16. O PEC pode rodar em versões antigas, como a 9.6: confirmar que as consultas executam no banco real é um item da [verificação](../../docs/operacao/verificar_banco_real.md#estrutura).
- Versão do PEC: as colunas usadas são iguais nas versões 5.5.28 e 5.6.1. A versão instalada no CAPS ainda precisa ser confirmada com a TI.

## Leia também

- [Instalação local](instalacao_local.md)
- [Configuração de banco de dados](banco_de_dados.md)
- [Solução de problemas](solucao_de_problemas.md)

<!-- navegação: gerada por tools/gera_navegacao_wiki.py a partir de _Sidebar.md; não edite à mão -->

---

[← 3. Instalação e configuração](README.md) · [Início](../README.md) · [Índice](../_Sidebar.md) · [Instalação local →](instalacao_local.md)

<sub>Wiki do PEC → BPA e RAAS · sem dados de pacientes (LGPD) · em caso de divergência, valem os documentos de docs/</sub>
<!-- fim da navegação -->
