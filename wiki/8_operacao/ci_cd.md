# Pipeline de CI/CD

## Integração contínua (CI)

Arquivo: [`.github/workflows/testes.yml`](../../.github/workflows/testes.yml). Roda em **todo pull request**, em **todo envio à `main`** e quando disparado à mão (`workflow_dispatch`). Execuções do mesmo ramo se cancelam: só a mais nova continua. A permissão do workflow é só de leitura do conteúdo.

```mermaid
flowchart TB
    EV["Pull request ou envio à main"] --> L311["Linux, Python 3.11<br>com banco simulado"]
    EV --> L312["Linux, Python 3.12<br>com banco simulado"]
    EV --> W["Windows, Python 3.12<br>sem banco"]
```

### Job Linux (Python 3.11 e 3.12)

| Passo | O que faz |
|---|---|
| Serviço | Sobe um `postgres:16-alpine` na porta 55432, com o banco `pec_simulado`, e espera ficar pronto |
| Checkout e Python | `actions/checkout` e `actions/setup-python`, fixadas pelo hash do commit, com cache do pip |
| Instala as dependências | `requirements-dev.txt` com versões fixas e o sistema em modo editável |
| Segurança (LGPD e segredos) | `python tools/verifica_seguranca.py --todos` |
| Lint | `ruff check src tests tools` |
| Banco simulado | `psql` carrega `01_schema.sql` e `02_papel_leitura.sql`; o populador grava os dados fictícios |
| Testes, com cobertura | `python -m pytest --cov --cov-report=term`, com as variáveis `PG*` apontando para o serviço |

Limite de 15 minutos por job. Os dois Pythons rodam em paralelo, e a falha de um não cancela o outro.

### Job Windows (Python 3.12)

Instala as dependências e roda `python -m pytest`; os testes de banco são pulados. Confere que o sistema funciona no sistema operacional da unidade.

### Resultado da primeira execução (pull request #1, 01/12/2026)

| Job | Resultado |
|---|---|
| Linux, Python 3.11 | 358 aprovados, 17 pulados (arquivos reais) |
| Linux, Python 3.12 | 358 aprovados, 17 pulados; cobertura de 85% |
| Windows, Python 3.12 | 326 aprovados, 49 pulados (arquivos reais e banco) |
| Verificação de segurança | 139 arquivos conferidos, nada encontrado |

## Dependabot

Arquivo: [`.github/dependabot.yml`](../../.github/dependabot.yml).

| Ecossistema | Frequência | Agrupamento | Limite |
|---|---|---|---|
| pip | Mensal | Um pedido com todas as dependências | 2 pedidos abertos |
| GitHub Actions | Mensal | Um pedido com todas as ações | 1 pedido aberto |

Atualizações de segurança são separadas: para recebê-las na hora, ative os alertas do Dependabot nas configurações do repositório (Settings > Code security > Dependabot alerts).

## Entrega contínua (CD): por que não há

O sistema **não tem implantação automática**, de propósito:

- ele roda no computador da unidade, ligado ao banco do PEC, e não num servidor;
- uma versão nova pode mudar o arquivo de produção, e por isso precisa de teste de importação antes de valer;
- quem decide quando atualizar a unidade é o responsável.

A "entrega" é a `main` com a CI verde. A implantação na unidade é manual e está em [Processo de implantação](deploy.md).

## Proteção da `main`

Hoje, a regra é de processo: mudança só entra por pull request, com a CI verde, e o merge é do responsável ([Fluxo de Git](../7_desenvolvimento/fluxo_de_git.md)). Se o plano do GitHub permitir, uma regra de proteção da `main` exigindo a CI verde transformaria o processo em bloqueio automático.

## Leia também

- [Testes automatizados](../7_desenvolvimento/testes_automatizados.md)
- [Ambientes](ambientes.md)
- [Stack tecnológica](../5_tecnico/stack_tecnologica.md)

<!-- navegação: gerada por tools/gera_navegacao_wiki.py a partir de _Sidebar.md; não edite à mão -->

---

[← Ambientes](ambientes.md) · [Início](../README.md) · [Índice](../_Sidebar.md) · [Processo de implantação →](deploy.md)

<sub>Wiki do PEC → BPA e RAAS · sem dados de pacientes (LGPD) · em caso de divergência, valem os documentos de docs/</sub>
<!-- fim da navegação -->
