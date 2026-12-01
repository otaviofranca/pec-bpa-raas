# Fluxo de Git

O repositório é privado, no GitHub, com a `main` como ramo principal. Toda mudança entra por **ramo e pull request**, com a CI verde.

## O fluxo

```mermaid
flowchart LR
    A["main atualizada"] --> B["git switch -c tipo/descricao"]
    B --> C["mudança + teste + documentação"]
    C --> D["commit<br>(gancho de LGPD)"]
    D --> E["push do ramo<br>(quando o responsável pedir)"]
    E --> F["pull request"]
    F --> G["CI: segurança, lint, testes<br>Linux e Windows"]
    G --> H["merge na main<br>(pelo responsável)"]
    H --> I["main local atualizada<br>ramo apagado"]
```

## Ramos

- Sempre a partir da `main` atualizada: `git switch main`, `git pull`, `git switch -c tipo/descricao`.
- Nome com o tipo na frente e a descrição curta, em minúsculas, com hífen: `correcao/folhas-bpa`, `docs/melhora-readme`, `refatoracao/organizacao-do-projeto`.
- Depois do merge, o ramo é apagado (local e, no GitHub, pelo botão do pull request).

## Commits

Mensagem curta em português, no imperativo, com o tipo na frente:

```text
correcao: conta folhas por profissional no BPA-I
```

| Tipo | Para |
|---|---|
| `funcionalidade` | Algo novo para quem usa |
| `correcao` | Defeito corrigido |
| `docs` | Documentação ou wiki |
| `testes` | Testes |
| `refatoracao` | Mudança de estrutura sem mudar o comportamento |
| `seguranca` | Proteção de dados ou segredos |
| `manutencao` | Dependências, CI, ferramentas |

Regras:

- **Sem coautoria de assistente de IA**: nada de linha `Co-Authored-By` nos commits nem de "Generated with" nos pull requests ([D06](../../docs/decisoes.md#d06-commit-e-push-só-quando-o-responsável-pedir)).
- Corpo opcional, com o que mudou e por quê.
- Um commit por assunto. Mudanças grandes podem ter mais de um commit no mesmo pull request, como no pull request #1.

## Gancho de commit

`.githooks/pre-commit` roda `tools/verifica_seguranca.py` no conteúdo **preparado** para o commit e bloqueia caminhos proibidos, arquivos de produção, números com dígito verificador válido de CPF ou CNS e segredos. É ativado por `Instalar sistema.bat` ou por `git config core.hooksPath .githooks`.

**Nunca pule o gancho** (`--no-verify`). Se ele bloquear:

- tire o arquivo do commit: `git restore --staged <arquivo>`;
- se o número for sabidamente fictício, marque a linha com `lgpd: ficticio`.

## Envio e pull request

- **Commit e envio só quando o responsável pedir** ([D06](../../docs/decisoes.md#d06-commit-e-push-só-quando-o-responsável-pedir)).
- Antes de enviar, `python tools/verifica_seguranca.py --todos` precisa sair limpo.
- O pull request descreve o que entra e o que foi conferido. A CI roda sozinha.

## Merge

- Feito pelo responsável, depois da CI verde.
- **Merge pull request** (com commit de merge) ou **Rebase and merge**, para manter os commits. **Squash and merge** junta tudo num commit só: evite quando o pull request tem mais de um commit com sentido próprio.
- Depois: `git switch main`, `git pull` e `git branch -d <ramo>`.

## Versões

- Versionamento semântico, em `0.x` enquanto o sistema não estiver em uso real.
- A versão fica só em `src/pec_bpa_raas/__init__.py`; o `pyproject.toml` lê de lá.
- **Para lançar:** mova o "Não lançado" do CHANGELOG para a nova versão, com a data, atualize `__version__` e crie a marca `vX.Y.Z` no Git.
- Até 01/12/2026, nenhuma marca foi criada; a versão atual é a 0.4.0 ([Notas de versão](../9_comunidade/notas_de_versao.md)).

## Histórico até aqui

| Commit | Data | Mensagem |
|---|---|---|
| `68f1baf` | 09/11/2026 | Sistemas PEC para BPA e RAAS-PSI |
| `bc8fb33` | 11/11/2026 | CID do histórico, CPF primeiro, digitação de CNS/CPF e cenário de importação |
| `482774e` | 11/11/2026 | Registra o repositório do GitHub no CLAUDE.md |
| `3bb9597` | 01/12/2026 | funcionalidade: adiciona tela no navegador, glosas, RELEXP e protocolo |
| `fe389fb` | 01/12/2026 | refatoracao: reorganiza o projeto (pacote, segurança, CI e documentação) |
| `a93fcf6` | 01/12/2026 | Merge do pull request #1 |
| `a50a207` | 01/12/2026 | docs: reescreve o README com fluxo, conferências e guia por público |
| `ea3c62b` | 01/12/2026 | Merge do pull request #2 |

Os três primeiros commits, de antes da regra de coautoria, ficaram como estão.

## Leia também

- [Guia de contribuição](guia_de_contribuicao.md)
- [Pipeline de CI/CD](../8_operacao/ci_cd.md)
- [Diagramas: fluxo de Git](../5_tecnico/diagramas.md#fluxo-de-git)

<!-- navegação: gerada por tools/gera_navegacao_wiki.py a partir de _Sidebar.md; não edite à mão -->

---

[← Padrões de código](padroes_de_codigo.md) · [Início](../README.md) · [Índice](../_Sidebar.md) · [Checklist de revisão de código →](checklist_de_code_review.md)

<sub>Wiki do PEC → BPA e RAAS · sem dados de pacientes (LGPD) · em caso de divergência, valem os documentos de docs/</sub>
<!-- fim da navegação -->
