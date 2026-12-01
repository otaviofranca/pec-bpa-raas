# Padrões de código

Código simples, legível e seguro para dados de saúde. O lint (`ruff check`) confere uma parte; o resto é revisão ([Checklist de revisão de código](checklist_de_code_review.md)).

## Linguagem e estilo

- **Python 3.11 ou superior.** Sintaxe moderna (a regra `UP` do ruff ajuda).
- **Português** em nomes, mensagens, comentários, docstrings e documentação. Exemplos do próprio código: `executa`, `retira_anteriores`, `confere_pedido`, `tipos_de_droga`.
- **Funções pequenas e diretas.** Sem frameworks; dependência nova só com motivo registrado no CHANGELOG.
- **Linhas de até 160 caracteres.**
- **Todo módulo começa com docstring** dizendo o que faz e, quando toca em dados, qual é a garantia de LGPD.
- **Sem anotações de tipo obrigatórias**: o código atual não usa checagem estática.
- **Formatação automática (`ruff format`) não é usada**: mudaria cerca de 1.900 linhas só de estilo, e a decisão é do responsável.

## Lint

```bat
.venv\Scripts\ruff check src tests tools
.venv\Scripts\ruff check --fix src tests tools   :: corrige a ordem dos imports
```

| Regra | O que pega |
|---|---|
| `E`, `W` | Estilo básico (pycodestyle) |
| `F` | Nomes e imports não usados, erros de lógica simples (pyflakes) |
| `I` | Ordem dos imports |
| `B` | Armadilhas comuns (bugbear), como `zip` sem `strict` |
| `UP` | Sintaxe moderna para Python 3.11 |
| `BLE` | `except` genérico: só com justificativa, porque o texto do erro pode ter dado de paciente |

Exceção configurada: `tools/gera_doc_procedimentos.py` pode ter linhas longas, porque gera parágrafos de Markdown.

## LGPD no código

- **Nada de dado pessoal** em exceção, `print`, log ou mensagem de erro. Use IDs técnicos (`paciente:<co_cidadao>`, `acao:<ficha>:<id>`).
- **Validadores devolvem só verdadeiro ou falso**, sem registrar o valor.
- **`except Exception` só com `# noqa: BLE001` e o motivo** na mesma linha, por exemplo:

  ```python
  except Exception:  # noqa: BLE001 - o texto pode trazer dado de paciente
      self._responde(500, {"erro": servico.AVISO_FALHA})
  ```

- **Erros do driver** do banco viram mensagens sem detalhes.
- **Testes só com dados fictícios** ([Testes automatizados](testes_automatizados.md)).

## Caminhos

Sempre por `pec_bpa_raas.caminhos`, nunca calculados a partir de `__file__`:

```python
from pec_bpa_raas import caminhos

pasta = caminhos.pasta_saida(unidade, competencia)
sigtap = caminhos.PASTA_SIGTAP
```

## Consultas ao PEC

- Só em `src/pec_bpa_raas/sql/`, **uma por arquivo**.
- Cabeçalho de comentário obrigatório: `titulo`, `status`, `tabelas`, `parametros` e, quando houver, `base` e `observacao`.
- Parâmetros só pelo driver (`%(cnes)s`, `%(inicio)s`, `%(fim)s`); nunca texto concatenado.
- Somente leitura, sempre.

## Layouts

- O código **nunca define posição de campo**. As posições vêm dos YAML de `layouts/`, gerados das tabelas de `docs/especificacao/`.
- Diferenças dos programas oficiais vão para `layout_overrides`, na configuração da unidade, com decisão registrada.

## Regras de negócio

- Ficam em `raas/regras.py` e `bpa/regras.py` (as próprias de cada instrumento) ou em `core/producao.py` (as comuns).
- Cada regra tem uma decisão em `docs/decisoes.md`, e o código aponta para ela quando ajuda a entender.
- Nenhum valor chutado para campo que o PEC não tem.

## Relatório

- Problema vira ocorrência com `rel.erro(registro, campo, codigo)` ou `rel.aviso(...)`.
- Código novo entra em `MENSAGENS`, em `core/relatorio.py`, com uma mensagem curta e acionável.

## Tela

- HTML, CSS e JavaScript **sem bibliotecas externas**.
- Nenhuma regra de negócio na tela: ela chama o serviço, que chama a mesma `executa()` da linha de comando.
- O que a tela pede fica em `interface/servico.py`, sem HTTP, para ser testado.

## Leia também

- [Guia de contribuição](guia_de_contribuicao.md)
- [Testes automatizados](testes_automatizados.md)
- [Arquitetura do sistema](../5_tecnico/arquitetura.md)

<!-- navegação: gerada por tools/gera_navegacao_wiki.py a partir de _Sidebar.md; não edite à mão -->

---

[← Guia de contribuição](guia_de_contribuicao.md) · [Início](../README.md) · [Índice](../_Sidebar.md) · [Fluxo de Git →](fluxo_de_git.md)

<sub>Wiki do PEC → BPA e RAAS · sem dados de pacientes (LGPD) · em caso de divergência, valem os documentos de docs/</sub>
<!-- fim da navegação -->
