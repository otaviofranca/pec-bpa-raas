# Stack tecnológica

Poucas peças, de propósito. O requisito RNF08 pede Python 3.11 ou superior, poucas dependências, nenhum framework pesado e código simples.

## Em execução

| Peça | Versão | Para quê |
|---|---|---|
| **Python** | 3.11 ou superior (3.12 na máquina do projeto) | Linguagem de todo o sistema |
| **psycopg** (`psycopg[binary]`) | 3.3.9 | Conexão com o PostgreSQL do PEC |
| **PyYAML** | 6.0.4 | Configuração das unidades e especificações dos layouts |
| `typing-extensions`, `tzdata` | 4.16.0, 2026.6 | Dependências indiretas, fixadas (a primeira só antes do Python 3.13; a segunda só no Windows) |
| **PostgreSQL** | O do PEC | Banco de onde a produção é lida |
| **Microsoft Edge** ou **Google Chrome** | O instalado | Janela da tela (`--app`) |
| **Windows** | — | Atalhos `.bat`, abertura de pasta e uso na unidade |

### Biblioteca padrão do Python

| Módulo | Uso |
|---|---|
| `http.server` | Servidor da tela local (`ThreadingHTTPServer`) |
| `secrets` | Senha da sessão e comparação em tempo constante |
| `ftplib`, `zipfile`, `urllib` | Download do SIGTAP, do BDSIA e da base do CNES no FTP do DATASUS |
| `json`, `pathlib`, `argparse`, `subprocess`, `threading` | Dados, caminhos, linha de comando, processo do CNES e trabalho em paralelo da tela |

### Na tela

HTML, CSS e JavaScript **sem bibliotecas externas**: nada é baixado da internet quando a tela é usada, e a política de segurança de conteúdo só permite recursos do próprio servidor.

## Em desenvolvimento

| Peça | Versão | Para quê |
|---|---|---|
| **pytest** | 9.2.0 | Testes |
| **pytest-cov**, **coverage** | 7.1.0, 7.18.0 | Cobertura, com ramos |
| **ruff** | 0.17.6 | Lint: regras E, W, F, I, B, UP e BLE; linhas de até 160 caracteres |
| `iniconfig`, `packaging`, `pluggy`, `pygments`, `colorama` | Fixadas | Dependências do pytest |
| **setuptools** | 77 ou superior | Empacotamento (`pyproject.toml`), com a versão lida de `__version__` |
| **Git** | — | Versões, gancho de commit (`.githooks/pre-commit`) |

## Banco simulado

| Peça | Para quê |
|---|---|
| **Docker** com `postgres:16.4-alpine` | Banco simulado em contêiner |
| **pgserver** | PostgreSQL embutido, sem Docker, numa pasta temporária |
| **PostgreSQL 16** (`postgres:16-alpine`) | Serviço da CI |

## Integração contínua

| Peça | Para quê |
|---|---|
| **GitHub Actions** | CI em Linux (Python 3.11 e 3.12, com banco simulado) e Windows (Python 3.12) |
| `actions/checkout` v7.0.1 e `actions/setup-python` v7.1.0 | Fixadas pelo hash do commit |
| **Dependabot** | Aviso mensal de versões novas de pip e das ações |

## Formatos de dados

| Formato | Onde |
|---|---|
| Texto de largura fixa, ASCII, CR+LF | Arquivos de exportação (`AA…`, `PA…`, protocolo, `RELEXP.PRN`) |
| YAML | `config/` e `src/pec_bpa_raas/layouts/` |
| JSON | `dados/sigtap/`, `dados/bdsia.json`, `dados/cnes/`, `dados/complementos/` e a API da tela |
| Texto separado por `;` | Relatórios de validação |
| Markdown | Documentação e wiki, com diagramas em Mermaid |

## Por que tão poucas peças

- **Menos superfície de ataque** num sistema que lê dados de saúde.
- **Instalação simples** num computador de unidade: Python e um `.bat`.
- **Manutenção possível** por quem não é programador em tempo integral, com ajuda de documentação e de assistentes.
- **Sem dependência de internet em tempo de uso** além das tabelas públicas do DATASUS.

Dependência nova só com motivo registrado no [CHANGELOG](../../CHANGELOG.md) ([Padrões de código](../7_desenvolvimento/padroes_de_codigo.md)).

## Leia também

- [Arquitetura do sistema](arquitetura.md)
- [Pré-requisitos do sistema](../3_instalacao/pre_requisitos.md)
- [Pipeline de CI/CD](../8_operacao/ci_cd.md)

<!-- navegação: gerada por tools/gera_navegacao_wiki.py a partir de _Sidebar.md; não edite à mão -->

---

[← Estrutura de pastas](estrutura_de_pastas.md) · [Início](../README.md) · [Índice](../_Sidebar.md) · [Decisões de arquitetura (ADRs) →](adrs.md)

<sub>Wiki do PEC → BPA e RAAS · sem dados de pacientes (LGPD) · em caso de divergência, valem os documentos de docs/</sub>
<!-- fim da navegação -->
