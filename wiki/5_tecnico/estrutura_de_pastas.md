# Estrutura de pastas

O repositório inteiro, pasta por pasta. As pastas marcadas com **fora do Git** existem só no computador da unidade e estão no `.gitignore`.

## Visão geral

```text
.
├── src/pec_bpa_raas/        Código: o pacote Python
├── config/                  Uma configuração por unidade
├── dados/                   SIGTAP e BDSIA (no Git); cnes/ e complementos/ (fora do Git)
├── db_simulado/             Banco fictício de teste: esquema, papel de leitura e docker-compose
├── tests/                   Testes automatizados (pytest)
├── tools/                   Ferramentas de desenvolvimento e de verificação
├── docs/                    Documentação normativa e operacional
├── wiki/                    Esta wiki
├── .github/                 CI (testes, lint, segurança) e Dependabot
├── .githooks/pre-commit     Gancho que bloqueia commit com dado pessoal ou segredo
├── saida/                   Arquivos gerados e relatórios (fora do Git)
├── referencia_real/         Arquivos reais antigos, só estrutura (fora do Git)
├── .env                     Acesso ao banco (fora do Git; modelo em .env.example)
├── Instalar sistema.bat     Instalação no Windows
├── Abrir sistema.bat        Abre a tela
├── pyproject.toml           Metadados, dependências e configuração de pytest, ruff e cobertura
├── requirements.txt         Dependências de execução, com versões fixas
├── requirements-dev.txt     Dependências de desenvolvimento, com versões fixas
├── README.md, CHANGELOG.md, CONTRIBUTING.md, SECURITY.md, CLAUDE.md
└── .editorconfig, .gitattributes, .gitignore, .env.example
```

## `src/pec_bpa_raas/`: o pacote

| Caminho | Conteúdo |
|---|---|
| `__init__.py` | Docstring e `__version__` (fonte única da versão) |
| `__main__.py` | Ponto de entrada único: `python -m pec_bpa_raas <comando>` |
| `caminhos.py` | Todos os caminhos do projeto |
| `core/` | `arquivo`, `banco`, `bdsia`, `cnes`, `complementos`, `config`, `controle`, `extracao`, `glosas`, `layout`, `producao`, `relatorio`, `sigtap`, `texto`, `validadores` |
| `raas/` | `__main__` (`executa` e linha de comando), `regras`, `gerador`, `protocolo` |
| `bpa/` | `__main__`, `regras`, `gerador`, `relexp` |
| `interface/` | `servidor` (HTTP), `servico` (o que a tela pede), `glosas_tela`, `ficha`, `__main__` |
| `interface/web/` | `index.html`, `app.js`, `glosas.js`, `estilo.css`, `logo_fms.png` |
| `ferramentas/` | `atualiza_cnes`, `atualiza_sigtap`, `diagnostico_procedimentos` |
| `sql/` | 15 consultas, uma por arquivo ([Mapeamento do PEC](mapeamento_pec.md)) |
| `layouts/` | `bpa.yml` e `raas.yml`, gerados das tabelas de `docs/especificacao/` |

## `config/`

| Arquivo | Unidade |
|---|---|
| `caps_ad.yml` | CAPS AD II Dr. Clidenor, Teresina (unidade real) |
| `caps_teste.yml` | Unidade fictícia do banco simulado |

## `dados/`

| Caminho | Conteúdo | No Git? |
|---|---|---|
| `sigtap/AAAAMM.json` | Tabela SIGTAP de cada competência | Sim (dado público) |
| `bdsia.json` | Versões do BDSIA publicadas | Sim (dado público) |
| `cnes/` | Base do CNES da unidade | **Não**: tem CNS de profissionais |
| `complementos/` | Correções de glosa (`glosas_<cnes>_<competência>.json`) e documentos digitados (`<cnes>.json`) | **Não**: tem dados pessoais |

## `saida/`: fora do Git

```text
saida/<unidade>/<competência>/
├── AAxxxxxx.mmm               RAAS-PSI
├── AAxxxxxx_PROTOCOLO.mmm     Protocolo da RAAS
├── PAxxxxxx.mmm               BPA (BPA-C e BPA-I)
├── RELEXP.PRN                 Controle de remessa do BPA
├── relatorio_raas.txt         Erros e avisos da última execução da RAAS
├── relatorio_bpa.txt          Erros e avisos da última execução do BPA
└── anteriores/<data-hora>/    Arquivos retirados quando uma geração foi bloqueada
```

## `db_simulado/`

| Arquivo | Conteúdo |
|---|---|
| `01_schema.sql` | Esquema inferido do mapa `esus-mapeamento-sql` (gerado por `tools/gera_schema_simulado.py`) |
| `02_papel_leitura.sql` | Papel somente leitura `pec_leitura` |
| `docker-compose.yml` | PostgreSQL 16.4 na porta 55432, só em 127.0.0.1 |

## `tests/`

22 arquivos, 380 testes. Os principais:

| Arquivo | O que testa |
|---|---|
| `test_raas_regras.py`, `test_bpa_regras.py` | Regras de cada instrumento, com dados fictícios |
| `test_nucleo.py`, `test_layout.py`, `test_validadores.py` | Núcleo: relatório, configuração, layout, controle, validadores |
| `test_glosas.py`, `test_complementos.py` | Correções de glosa e documento digitado |
| `test_interface.py`, `test_painel.py` | Tela e serviço |
| `test_execucao.py` | Execução completa sem banco |
| `test_*_simulado.py`, `test_cenario_importacao.py` | Ponta a ponta no banco simulado (marca `banco`) |
| `test_formato_oficial.py`, `test_protocolo_raas.py`, `test_relexp.py` | Formato dos programas oficiais |
| `test_referencia_real.py` | Ida e volta com os arquivos reais (só contagens; pulado sem a pasta) |
| `test_comandos.py` | Ponto de entrada e consultas |
| `test_cnes.py` | Conferência com o CNES |
| `test_verifica_seguranca.py` | Verificador de LGPD e `.gitignore` |
| `test_documentacao.py` | Links da documentação e da wiki, índice e navegação |

Detalhes em [Testes automatizados](../7_desenvolvimento/testes_automatizados.md).

## `tools/`

| Ferramenta | Para quê |
|---|---|
| `verifica_seguranca.py` | Verificação de LGPD e segredos (gancho e CI) |
| `popula_banco_ficticio.py` | Popula o banco simulado; único script que grava, e só nele |
| `inspeciona_banco.py` | Estrutura do banco real, só o catálogo |
| `analisa_referencia.py` | Estrutura dos arquivos reais, só contagens |
| `gera_specs.py` | YAML dos layouts a partir das tabelas |
| `gera_schema_simulado.py` | Esquema do banco simulado a partir do mapa |
| `gera_doc_procedimentos.py` | Lista de procedimentos a partir do SIGTAP |
| `gera_navegacao_wiki.py` | Rodapé de navegação da wiki |

## `docs/`

| Pasta | Conteúdo |
|---|---|
| (raiz) | `README.md` (índice), `requisitos.md`, `arquitetura.md`, `decisoes.md`, `situacao.md`, `pendencias_fms.md` |
| `operacao/` | `uso.md`, `configuracao.md`, `verificar_banco_real.md`, `teste_importacao.md`, `banco_simulado.md` |
| `especificacao/` | `layout_bpa.md`, `layout_raas.md`, `mapeamento_bpa.md`, `mapeamento_raas.md`, `procedimentos_caps.md` |
| `oficiais/` | PDFs oficiais do DATASUS e o texto extraído deles |
| `historico/` | `prompt_original.md`, `analise_referencia_real.md`, `inventario_esus_mapeamento.md` |

## `wiki/`

Uma pasta por seção (`1_projeto` a `9_comunidade`), cada uma com um `README.md` de índice; `imagens/` com as capturas de tela; `_Sidebar.md` (índice completo e ordem da navegação) e `_Footer.md` (texto do rodapé).

## Leia também

- [Arquitetura do sistema](arquitetura.md)
- [Segurança e autenticação](seguranca.md)
- [Backup e recuperação](../8_operacao/backup_e_recuperacao.md)

<!-- navegação: gerada por tools/gera_navegacao_wiki.py a partir de _Sidebar.md; não edite à mão -->

---

[← Diagramas e fluxogramas](diagramas.md) · [Início](../README.md) · [Índice](../_Sidebar.md) · [Stack tecnológica →](stack_tecnologica.md)

<sub>Wiki do PEC → BPA e RAAS · sem dados de pacientes (LGPD) · em caso de divergência, valem os documentos de docs/</sub>
<!-- fim da navegação -->
