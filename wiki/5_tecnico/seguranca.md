# Segurança e autenticação

O sistema lê dados de saúde, que a LGPD (Lei 13.709/2018) classifica como **dados pessoais sensíveis**. As regras completas e o que fazer em caso de incidente estão em [SECURITY.md](../../SECURITY.md); esta página explica as proteções e como elas se encaixam.

## As regras

1. **Acesso mínimo:** banco do PEC só para leitura, com usuário próprio, de preferência numa cópia ou réplica, com autorização formal da FMS.
2. **Dado pessoal só onde é indispensável:** nos arquivos de produção, nas correções de glosa, na base do CNES e, na tela, em memória.
3. **Nunca** em: Git, logs, mensagens de erro, relatórios, conversas com IA, e-mails de suporte.
4. **Testes só com dados fictícios.**
5. **Sem contorno:** nenhuma proteção é desligada para "resolver rápido".

## Onde estão os dados

| Dado | Onde | Proteção |
|---|---|---|
| Senha do banco | `.env` | Fora do Git; só neste computador |
| Arquivos de produção e relatórios | `saida/<unidade>/<competência>/` | Fora do Git; entregues só à FMS |
| Correções de glosa e documentos digitados | `dados/complementos/` | Fora do Git |
| CNS e CBO dos profissionais | `dados/cnes/` | Fora do Git |
| Arquivos reais antigos | `referencia_real/` | Fora do Git; só estrutura |
| SIGTAP, BDSIA, configuração, código | `dados/sigtap/`, `dados/bdsia.json`, `config/`, `src/` | Públicos ou sem dado pessoal; versionados |

## Camadas de proteção

```mermaid
flowchart LR
    PEC[("PEC")] -->|"somente leitura,<br>conferido a cada conexão"| SIS["Sistema"]
    SIS -->|"só IDs técnicos"| REL["Relatórios"]
    SIS -->|"nomes só em memória"| TELA["Tela local<br>127.0.0.1 + senha"]
    SIS -->|"só sem erro"| ARQ["Arquivos de produção<br>fora do Git"]
    GIT["Git"] -.-|"gancho de commit e CI<br>bloqueiam dados e segredos"| ARQ
```

### Banco

- A sessão abre com `default_transaction_read_only=on` e é conferida com `SHOW transaction_read_only`; sem somente leitura, a conexão é recusada.
- Limite de 120 segundos por consulta e de 10 segundos para conectar.
- Consultas fixas em arquivos `.sql`, com parâmetros passados ao driver.
- Erros do driver viram mensagens sem detalhes: o texto original pode conter valores de pacientes.

### Relatórios e mensagens

- Só IDs técnicos; o relatório recusa qualquer identificador com 11 dígitos ou mais.
- Validadores devolvem só verdadeiro ou falso e nunca registram o valor conferido.
- Erro inesperado aparece como "Detalhes omitidos por segurança (LGPD)"; o rastreamento não chega à tela.

### Tela local: autenticação

A tela não tem usuários nem senhas permanentes. A autenticação é **por sessão**:

| Proteção | Como |
|---|---|
| Só no próprio computador | O servidor escuta apenas em 127.0.0.1, em porta sorteada; não aceita conexão de outra máquina |
| Senha por abertura | `secrets.token_urlsafe(24)`, nova a cada `Abrir sistema.bat`; exigida na página inicial (`?s=`) e em toda chamada de dados (cabeçalho `X-Senha`), comparada em tempo constante |
| Conferência do endereço | O cabeçalho `Host` precisa ser `127.0.0.1:<porta>`; protege contra sites que tentem se passar pelo próprio computador |
| Cabeçalhos de segurança | `Content-Security-Policy` restrita ao próprio servidor, `Cache-Control: no-store`, `X-Content-Type-Options: nosniff`, `Referrer-Policy: no-referrer` |
| Sem registro | Nenhum log de pedidos e nenhum rastreamento de erro |
| Limite de pedido | Pedidos maiores que 100 KB são recusados |
| Entradas conferidas | Unidade e competência são conferidas antes de virar caminho de pasta |
| Fechamento | Encerra sozinha 3 minutos depois que a janela é fechada |
| Dados na tela | Nomes buscados no PEC na hora; CPF e CNS mascarados nas fichas |

Detalhes técnicos em [Autenticação na API](../6_api/autenticacao.md).

**Risco aceito:** a senha aparece na linha de comando do navegador e pode ser vista por outros programas do mesmo usuário do Windows enquanto a janela está aberta. Quem tem esse acesso já tem acesso aos arquivos da unidade.

### Arquivos gerados

Com erro bloqueante, nada é gravado, e o arquivo de uma geração anterior sai da pasta do mês, para não ser enviado por engano.

### Git

- `.gitignore` exclui `.env`, `saida/`, `referencia_real/`, `entrada/`, `dados/cnes/`, `dados/complementos/`, arquivos com extensão de mês, `.PRN`, `.csv`, `.xps` e bancos `.FDB`, `.GDB`, `.GBK` e `.FBK`.
- **Gancho de commit** (`.githooks/pre-commit`, ativado pelo instalador) roda `tools/verifica_seguranca.py` no conteúdo preparado e bloqueia:
  - caminhos proibidos e arquivos de produção;
  - números com dígito verificador válido de CPF ou CNS, exceto os prefixos fictícios dos testes (`000000…` e `7000000000…`);
  - tokens do GitHub, chaves privadas e URLs de banco com senha.

  O valor encontrado **nunca** é mostrado, só o arquivo, a linha e o tipo. Linha com número sabidamente fictício pode ser liberada com `lgpd: ficticio`.
- A **CI** roda a mesma verificação em todos os arquivos, e `tests/test_verifica_seguranca.py` confere que o `.gitignore` continua protegendo os dados.
- O histórico inteiro do Git foi conferido em 01/12/2026: nenhum arquivo sensível versionado.

### Dependências

- Versões fixas em `requirements*.txt`; ações da CI fixadas pelo hash do commit.
- Dependabot mensal. Para alertas de vulnerabilidade imediatos, ative em Settings > Code security > Dependabot alerts.

### Assistentes de IA

- Nada de dado real no chat: descreva a estrutura.
- Ferramentas que leem arquivos reais mostram só estrutura e contagens. Não rode `pytest -l`.
- Regras para o Claude Code em [CLAUDE.md](../../CLAUDE.md).

## Antes de enviar ao GitHub

- [ ] `python tools/verifica_seguranca.py --todos` sem achados.
- [ ] `git status` sem nada de `saida/`, `referencia_real/`, `dados/cnes/`, `dados/complementos/` ou `.env`.
- [ ] Testes passando.

## Incidente

Se um dado pessoal for parar no Git: não envie; tire do commit; se já foi enviado, avise o responsável e a FMS, porque é incidente de segurança (LGPD, art. 48), e siga o roteiro de limpeza de [SECURITY.md](../../SECURITY.md#se-um-dado-pessoal-for-parar-no-git).

## Leia também

- [Autenticação na API](../6_api/autenticacao.md)
- [Backup e recuperação](../8_operacao/backup_e_recuperacao.md)
- [Código de conduta](../9_comunidade/codigo_de_conduta.md)

<!-- navegação: gerada por tools/gera_navegacao_wiki.py a partir de _Sidebar.md; não edite à mão -->

---

[← Mapeamento do PEC](mapeamento_pec.md) · [Início](../README.md) · [Índice](../_Sidebar.md) · [Como estender o sistema →](como_estender.md)

<sub>Wiki do PEC → BPA e RAAS · sem dados de pacientes (LGPD) · em caso de divergência, valem os documentos de docs/</sub>
<!-- fim da navegação -->
