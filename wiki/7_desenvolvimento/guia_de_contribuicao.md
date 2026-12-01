# Guia de contribuição

Como mudar o sistema sem quebrar suas garantias. Vale para pessoas e para assistentes de IA. A versão curta está no [CONTRIBUTING.md](../../CONTRIBUTING.md).

## Antes de começar

1. Leia as **seis regras inegociáveis** ([Visão geral](../1_projeto/visao_geral.md#o-que-o-sistema-garante)). Elas valem acima de qualquer conveniência.
2. Antes de mudar uma regra, leia a decisão dela em [docs/decisoes.md](../../docs/decisoes.md).
3. Antes de lidar com dados, leia o [SECURITY.md](../../SECURITY.md).
4. **Decisão de negócio é do responsável pelo sistema.** Qual procedimento vai em BPA-C ou BPA-I, que valor usar para campo que o PEC não tem: pergunte, e registre a resposta em `docs/decisoes.md`.

## Ambiente

```bat
python -m venv .venv
.venv\Scripts\python -m pip install -r requirements-dev.txt
.venv\Scripts\python -m pip install --no-deps -e .
git config core.hooksPath .githooks
```

Para os testes de banco, suba o banco simulado ([Configuração via Docker](../3_instalacao/docker.md)). Passo a passo em [Tutoriais](../4_uso/tutoriais.md#tutorial-7-preparar-o-ambiente-de-desenvolvimento).

## Uma mudança, do começo ao fim

1. **Crie um ramo** a partir da `main` atualizada: `git switch -c correcao/folhas-bpa` ([Fluxo de Git](fluxo_de_git.md)).
2. **Diga o que vai fazer**, em poucas linhas, antes de começar.
3. **Faça a mudança pequena**, com teste. Toda correção de defeito vem com um teste que falhava antes.
4. **Rode as três conferências:**

   ```bat
   .venv\Scripts\python -m pytest
   .venv\Scripts\ruff check src tests tools
   .venv\Scripts\python tools\verifica_seguranca.py --todos
   ```

5. **Atualize a documentação** (lista abaixo).
6. **Faça o commit** com mensagem curta em português, com o tipo na frente: `correcao: conta folhas por profissional no BPA-I`. Sem linha de coautoria de assistente de IA ([D06](../../docs/decisoes.md#d06-commit-e-push-só-quando-o-responsável-pedir)).
7. **Envio e pull request só quando o responsável pedir.** A CI precisa passar.
8. **Diga o que mudou e o que falta.**

## O que atualizar a cada mudança

| Se a mudança... | Atualize |
|---|---|
| É visível para quem usa | [CHANGELOG.md](../../CHANGELOG.md), em "Não lançado" |
| Muda ou cria uma regra | [docs/decisoes.md](../../docs/decisoes.md), com data; o mapeamento em `docs/especificacao/`; o dicionário de dados da chefia (D72); as [Regras de negócio](../5_tecnico/regras_de_negocio.md) |
| Gera uma pergunta para a FMS | [docs/pendencias_fms.md](../../docs/pendencias_fms.md) |
| Encerra uma sessão de trabalho | [docs/situacao.md](../../docs/situacao.md): quadro "Agora" e uma entrada no diário |
| Afeta o uso, a operação ou a especificação | O documento de `docs/operacao/` ou `docs/especificacao/` correspondente |
| Afeta o que a wiki descreve | A página da wiki correspondente (abaixo) |

## Mudanças frequentes

**Mudar uma consulta ao PEC.** Edite o arquivo em `src/pec_bpa_raas/sql/`, mantendo os nomes das colunas devolvidas; atualize o mapeamento em `docs/especificacao/` e, se mudou tabela, o banco simulado (`tools/gera_schema_simulado.py`). Rode os testes com o banco simulado.

**O DATASUS publicou layout novo.** Guarde o PDF e o texto extraído em `docs/oficiais/`, atualize a tabela em `docs/especificacao/layout_*.md`, rode `python tools/gera_specs.py` e os testes. Nunca edite os YAML de `layouts/` à mão.

**Nova regra de preenchimento.** Registre a decisão, implemente em `raas/regras.py` ou `bpa/regras.py` com teste, atualize o mapeamento e o dicionário de dados.

**SIGTAP novo.** Com `sigtap_automatico`, a tabela é baixada sozinha. Para atualizar a lista de procedimentos: `python tools/gera_doc_procedimentos.py`.

**Dependência nova ou atualizada.** Instale no `.venv`, rode as três conferências, atualize a versão fixa em `requirements*.txt` e registre no CHANGELOG, com o motivo.

**Instrumento novo (APAC, AIH).** Siga o roteiro de [Como estender o sistema](../5_tecnico/como_estender.md).

## Documentação e wiki

O projeto tem duas camadas de documentação, com papéis diferentes:

| Camada | Onde | Papel |
|---|---|---|
| Documentação normativa | `docs/`, `README.md`, `SECURITY.md`, `CONTRIBUTING.md`, `CHANGELOG.md` | Fonte da verdade: decisões, layouts, mapeamentos, manuais. **Prevalece** em caso de divergência |
| Wiki | `wiki/` | Explica, conta a história, ensina e liga tudo. Resume a documentação normativa e aponta para ela |

Regras da wiki:

- **Nada de dado real**, como no resto do repositório; capturas de tela só com o banco simulado.
- **Nada inventado**: fatos vêm da documentação, do código ou do histórico do Git.
- **Página nova:** crie o arquivo na pasta da seção (nome em minúsculas, sem acento, com sublinhado), inclua no `wiki/_Sidebar.md`, na ordem de leitura, e no `README.md` da seção.
- **Navegação:** depois de criar, renomear ou mudar o título de uma página, rode `python tools/gera_navegacao_wiki.py`, que refaz o rodapé (anterior, início, índice, próxima) de todas as páginas.
- **Links relativos**, com `.md`. `tests/test_documentacao.py` confere todos os links e âncoras, que toda página está no índice e no `README.md` da seção, e que a navegação está em dia.

## Princípios de quem contribui

- Mudanças pequenas, cada uma com teste, verificadas antes da próxima.
- Nada de contorno: se uma proteção atrapalha, registre o problema e decida com o responsável.
- Dúvida sobre layout ou sobre o PEC: pare e pergunte. Nunca chute.
- Respeito às pessoas e aos dados ([Código de conduta](../9_comunidade/codigo_de_conduta.md)).

## Leia também

- [Padrões de código](padroes_de_codigo.md)
- [Fluxo de Git](fluxo_de_git.md)
- [Checklist de revisão de código](checklist_de_code_review.md)

<!-- navegação: gerada por tools/gera_navegacao_wiki.py a partir de _Sidebar.md; não edite à mão -->

---

[← 7. Desenvolvimento](README.md) · [Início](../README.md) · [Índice](../_Sidebar.md) · [Padrões de código →](padroes_de_codigo.md)

<sub>Wiki do PEC → BPA e RAAS · sem dados de pacientes (LGPD) · em caso de divergência, valem os documentos de docs/</sub>
<!-- fim da navegação -->
