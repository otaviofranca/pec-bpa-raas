# Como contribuir

Guia para quem desenvolve o sistema, inclusive com o Claude Code (que também segue o [CLAUDE.md](CLAUDE.md)). Antes de mudar qualquer regra, leia [docs/decisoes.md](docs/decisoes.md); antes de lidar com dados, [SECURITY.md](SECURITY.md).

## Princípios

- As **regras inegociáveis** ([requisitos](docs/requisitos.md#requisitos-não-funcionais), RNF01 a RNF06) valem acima de qualquer conveniência.
- Mudanças pequenas, cada uma com teste, verificadas antes da próxima.
- Decisão de negócio é do responsável pelo sistema: pergunte e registre a resposta em `docs/decisoes.md`.

## Ambiente

Requer Python 3.11 ou superior e Git. Na raiz do projeto (Windows):

```bat
python -m venv .venv
.venv\Scripts\python -m pip install -r requirements-dev.txt
.venv\Scripts\python -m pip install --no-deps -e .
git config core.hooksPath .githooks
```

Em Linux ou macOS, troque `.venv\Scripts\python` por `.venv/bin/python`. O pacote fica instalado em modo editável: mudanças em `src/` valem na hora.

Para os testes de banco, suba o banco simulado ([banco_simulado.md](docs/operacao/banco_simulado.md)).

## Comandos do dia a dia

| Para | Comando |
|---|---|
| Todos os testes | `python -m pytest` |
| Com cobertura | `python -m pytest --cov` |
| Só os que não precisam de banco | `python -m pytest -m "not banco"` |
| Lint | `ruff check src tests tools` |
| Corrigir ordem dos imports | `ruff check --fix src tests tools` |
| Segurança (LGPD) | `python tools/verifica_seguranca.py --todos` |
| Navegação da wiki | `python tools/gera_navegacao_wiki.py` |

Use o Python do `.venv` (ou ative o ambiente). Nunca rode `pytest -l` com `referencia_real/` presente: mostraria valores dos arquivos reais.

## Fluxo de trabalho

1. Crie um ramo a partir da `main`: `git switch -c correcao/folhas-bpa`.
2. Faça a mudança pequena, com teste.
3. Rode testes, lint e segurança.
4. Atualize a documentação:
   - [CHANGELOG.md](CHANGELOG.md), em "Não lançado", para toda mudança visível;
   - [docs/decisoes.md](docs/decisoes.md), se uma regra mudou;
   - [docs/situacao.md](docs/situacao.md), com uma entrada no diário;
   - o documento de operação ou de especificação afetado;
   - a página da [wiki](wiki/README.md) afetada; se a lista ou os títulos das páginas mudaram, rode `python tools/gera_navegacao_wiki.py`.
5. Faça o commit com mensagem curta em português, no imperativo, com o tipo na frente: `correcao: conta folhas por profissional no BPA-I`. Tipos: `funcionalidade`, `correcao`, `docs`, `testes`, `refatoracao`, `seguranca`, `manutencao`. Sem linha de coautoria de assistente de IA (`Co-Authored-By`), conforme a D06 de [decisoes.md](docs/decisoes.md).
6. Envio (`git push`) e pull request só quando o responsável pedir. A CI precisa passar.

## Estilo de código

- Python 3.11+. Nomes, mensagens, comentários e documentação em português.
- Funções pequenas e diretas. Sem frameworks; dependência nova só com motivo registrado no CHANGELOG.
- Linhas de até 160 caracteres e `ruff check` limpo. A formatação automática (`ruff format`) não é usada: mudaria quase 1.900 linhas só de estilo e fica para decisão do responsável.
- Todo módulo começa com docstring dizendo o que faz e, quando tocar em dados, a garantia de LGPD.
- Nada de dado pessoal em exceção, `print` ou log: use IDs técnicos. `except Exception` só com `# noqa: BLE001` e o motivo.
- Caminhos sempre por `pec_bpa_raas.caminhos`, nunca calculados a partir de `__file__`.
- Consultas ao PEC só em `src/pec_bpa_raas/sql/`, uma por arquivo, com cabeçalho de comentário (título, status, tabelas, parâmetros).

## Testes

- **Só dados fictícios.** CPF com prefixo `000000` (`cpf_ficticio`) e CNS com prefixo `7000000000` (`cns_ficticio`), de `tools/popula_banco_ficticio.py`. Número fictício fora desses prefixos precisa do comentário `lgpd: ficticio` na linha; o verificador de segurança bloqueia o resto.
- Teste que precisa do banco simulado leva a marca `banco` e é pulado sem ele.
- Toda correção de defeito vem com um teste que falhava antes.
- `tests/test_comandos.py` exige que toda consulta citada no código exista em `sql/` e que todo arquivo de `sql/` seja usado.

## Mudanças frequentes

**Mudar uma consulta ao PEC.** Edite o arquivo em `src/pec_bpa_raas/sql/`, mantendo os nomes das colunas devolvidas; atualize o mapeamento em `docs/especificacao/` e, se mudou tabela, o `db_simulado/` (pelo `tools/gera_schema_simulado.py`). Rode os testes com o banco simulado.

**O DATASUS publicou layout novo.** Guarde o PDF e o texto extraído em `docs/oficiais/`, atualize a tabela em `docs/especificacao/layout_*.md`, rode `python tools/gera_specs.py` e os testes. Nunca edite os YAML de `layouts/` à mão.

**Nova regra de preenchimento.** Registre a decisão (com data) em `docs/decisoes.md`, implemente em `raas/regras.py` ou `bpa/regras.py` com teste, e atualize o mapeamento e o dicionário de dados no Claude Docs.

**SIGTAP novo.** Com `sigtap_automatico`, a tabela da competência é baixada sozinha. Para atualizar a lista de procedimentos: `python tools/gera_doc_procedimentos.py`.

## Dependências

- Faixas aceitas em `pyproject.toml`; versões fixas em `requirements.txt` (execução) e `requirements-dev.txt` (desenvolvimento).
- Para atualizar: instale a versão nova no `.venv`, rode testes, lint e segurança, atualize a versão fixa e registre no CHANGELOG.
- O Dependabot abre no máximo um pedido por mês para cada tipo de dependência.

## Versões

- Versionamento semântico. Enquanto o sistema não estiver em uso real, a versão fica em `0.x`.
- A versão fica só em `src/pec_bpa_raas/__init__.py`; o `pyproject.toml` lê de lá.
- Para lançar: mova o "Não lançado" do CHANGELOG para a nova versão, com a data, atualize `__version__` e crie a marca `vX.Y.Z` no Git.
