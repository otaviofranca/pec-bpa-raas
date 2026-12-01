# Checklist de revisão de código

O que conferir antes de aprovar uma mudança. Os itens das regras inegociáveis vêm primeiro: se um deles falhar, a mudança não entra.

## Regras inegociáveis

- [ ] **Layout:** nenhuma posição, tamanho ou domínio de campo foi definido no código ou inventado. Mudança de layout passou pela tabela de `docs/especificacao/` e por `tools/gera_specs.py`; diferença de programa oficial está em `layout_overrides`, com decisão registrada.
- [ ] **PEC:** nenhuma tabela ou coluna inventada. Consulta nova ou alterada está em `sql/`, com cabeçalho, e o mapeamento foi atualizado. Campo sem fonte no PEC virou configuração ou regra explícita aprovada.
- [ ] **Somente leitura:** nada de INSERT, UPDATE, DELETE ou DDL no banco do PEC; a conexão continua passando por `core/banco.py`.
- [ ] **LGPD:** nenhum dado pessoal em exceção, `print`, log, relatório, teste ou documentação; testes só com dados fictícios; `except` genérico só com `# noqa: BLE001` e o motivo.
- [ ] **Bloqueio:** com erro bloqueante, nada é gravado; o fluxo de `executa()` continua conferindo tudo antes de gravar.
- [ ] **Etapas pequenas:** a mudança é focada e vem com teste.

## Correção

- [ ] Toda correção de defeito tem um teste que falhava antes.
- [ ] Os casos de borda foram pensados: paciente sem documento, documento inválido, competência sem produção, sem internet, BDSIA não publicado, glosa desatualizada.
- [ ] Regra nova ou alterada tem decisão em `docs/decisoes.md`, com data, e aparece em [Regras de negócio](../5_tecnico/regras_de_negocio.md).
- [ ] Código de relatório novo tem mensagem em `core/relatorio.py`.
- [ ] A tela continua sem regra própria: só chama o serviço.

## Qualidade

- [ ] Funções pequenas, nomes em português, docstring no módulo.
- [ ] Caminhos por `pec_bpa_raas.caminhos`.
- [ ] Nenhuma dependência nova sem motivo registrado no CHANGELOG.
- [ ] `ruff check src tests tools` limpo.

## Testes

- [ ] `python -m pytest` passa, inclusive os testes de banco com o banco simulado.
- [ ] Teste novo usa CPF com prefixo `000000` e CNS com prefixo `7000000000`, ou marca a linha com `lgpd: ficticio` se o número for sabidamente fictício.
- [ ] Teste que precisa do banco simulado tem a marca `banco`.
- [ ] Ninguém rodou `pytest -l` com `referencia_real/` presente.

## Segurança

- [ ] `python tools/verifica_seguranca.py --todos` sem achados.
- [ ] `git status` sem nada de `saida/`, `referencia_real/`, `dados/cnes/`, `dados/complementos/` ou `.env`.
- [ ] Nenhuma proteção da tela foi afrouxada (127.0.0.1, senha, `Host`, cabeçalhos, limite de 100 KB, sem log).

## Documentação

- [ ] [CHANGELOG.md](../../CHANGELOG.md) em "Não lançado", se a mudança é visível.
- [ ] [docs/situacao.md](../../docs/situacao.md), quadro "Agora" e diário.
- [ ] [docs/pendencias_fms.md](../../docs/pendencias_fms.md), se surgiu pergunta à FMS.
- [ ] Documento de operação ou de especificação afetado.
- [ ] Páginas da wiki afetadas; `python tools/gera_navegacao_wiki.py` se a lista ou os títulos das páginas mudaram.
- [ ] Dicionário de dados da chefia, se uma regra de preenchimento mudou (D72).

## Git

- [ ] Ramo com nome `tipo/descricao`.
- [ ] Mensagens de commit no formato `tipo: descrição`, sem coautoria de assistente de IA.
- [ ] CI verde no pull request.

## Antes de usar em produção

Mudanças que afetam o arquivo gerado (layout, regras, consultas) precisam, além disso, de um **teste de importação** no programa oficial antes de valerem para a produção real ([Tutoriais](../4_uso/tutoriais.md#tutorial-5-testar-a-importação-no-bpa-mag-e-no-raas3)).

## Leia também

- [Guia de contribuição](guia_de_contribuicao.md)
- [Padrões de código](padroes_de_codigo.md)
- [Testes automatizados](testes_automatizados.md)

<!-- navegação: gerada por tools/gera_navegacao_wiki.py a partir de _Sidebar.md; não edite à mão -->

---

[← Fluxo de Git](fluxo_de_git.md) · [Início](../README.md) · [Índice](../_Sidebar.md) · [Testes automatizados →](testes_automatizados.md)

<sub>Wiki do PEC → BPA e RAAS · sem dados de pacientes (LGPD) · em caso de divergência, valem os documentos de docs/</sub>
<!-- fim da navegação -->
