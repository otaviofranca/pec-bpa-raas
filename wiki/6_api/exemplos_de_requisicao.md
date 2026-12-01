# Exemplos de requisição e resposta

Chamadas **reais**, feitas em 01/12/2026 com `tela --sem-janela`, o banco simulado e a unidade fictícia `caps_teste`. A senha da sessão aparece como `<senha>` e a porta como `<porta>`; respostas longas foram cortadas (`"... mais N"`). Só há dados fictícios.

## Página inicial

```http
GET /?s=<senha> HTTP/1.1
Host: 127.0.0.1:<porta>
```

```text
HTTP 200, Content-Type: text/html; charset=utf-8 (a página da tela)
```

Sem a senha:

```http
GET / HTTP/1.1
Host: 127.0.0.1:<porta>
```

```json
HTTP 403
{"erro": "Abra o sistema pelo atalho"}
```

Cabeçalhos de toda resposta:

```text
Cache-Control: no-store
X-Content-Type-Options: nosniff
Referrer-Policy: no-referrer
Content-Security-Policy: default-src 'self'; style-src 'self' 'unsafe-inline'
```

## Início

```http
GET /api/inicio HTTP/1.1
Host: 127.0.0.1:<porta>
X-Senha: <senha>
```

```json
HTTP 200
{
  "unidades": ["caps_ad", "caps_teste"],
  "unidade": "caps_ad",
  "competencia": "202611"
}
```

Sem `X-Senha`, ou com outro nome de endereço (`Host: localhost:<porta>`):

```json
HTTP 403
{"erro": "Acesso recusado"}
```

## Estado do mês

```http
GET /api/estado?unidade=caps_teste&competencia=202610 HTTP/1.1
Host: 127.0.0.1:<porta>
X-Senha: <senha>
```

```json
HTTP 200
{
  "unidade": {"nome": "caps_teste", "cnes": "9999990"},
  "arquivos": [],
  "base_cnes": null
}
```

## Buscar dados do PEC

```http
POST /api/buscar HTTP/1.1
Host: 127.0.0.1:<porta>
X-Senha: <senha>
Content-Type: application/json

{"unidade": "caps_teste", "competencia": "202610"}
```

```json
HTTP 200
{
  "sistemas": {
    "raas": {
      "falha": null,
      "contagem": {
        "nao_sigtap": 1,
        "outro_instrumento": 12,
        "folhas": 23,
        "acoes": 32,
        "sigtap_competencia": "202610",
        "versao_bdsia": "202610a"
      },
      "arquivo": null,
      "ocorrencias": [
        {
          "nivel": "AVISO",
          "registro": "acao:FAI:21",
          "quem": "acao:FAI:21",
          "campo": "Procedimento",
          "codigo": "PROCEDIMENTO_NAO_SIGTAP",
          "mensagem": "Código não é SIGTAP: ação não entra no arquivo"
        },
        {
          "nivel": "ERRO",
          "registro": "paciente:9003",
          "quem": "PACIENTE FICTICIO 023",
          "campo": "Cartão SUS",
          "codigo": "PACIENTE_DUPLICADO",
          "mensagem": "Mesmo documento em mais de um cadastro: unificar no PEC"
        },
        "... mais 9"
      ]
    },
    "bpa": {
      "falha": null,
      "contagem": {
        "outro_instrumento": 32,
        "nao_sigtap": 1,
        "linhas_c": 2,
        "linhas_i": 7,
        "quantidade_c": 8,
        "sigtap_competencia": "202610"
      },
      "arquivo": null,
      "ocorrencias": ["... 8 ocorrências"]
    }
  },
  "bdsia": "202610A",
  "sigtap": "202610",
  "unidade": {"nome": "caps_teste", "cnes": "9999990"},
  "arquivos": [],
  "base_cnes": null
}
```

Repare: `registro` é sempre o ID técnico, e `quem` traz o nome do paciente buscado no PEC **só para a tela**. Quando a ocorrência é de uma ação, e não de um paciente, `quem` repete o ID.

## Atualização do CNES

```http
GET /api/cnes HTTP/1.1
Host: 127.0.0.1:<porta>
X-Senha: <senha>
```

```json
HTTP 200
{"rodando": false, "mensagem": ""}
```

## Glosas

```http
POST /api/glosas HTTP/1.1
Host: 127.0.0.1:<porta>
X-Senha: <senha>
Content-Type: application/json

{"unidade": "caps_teste", "competencia": "202610"}
```

```json
HTTP 200
{"glosas": []}
```

```http
POST /api/procurar HTTP/1.1
Host: 127.0.0.1:<porta>
X-Senha: <senha>
Content-Type: application/json

{"unidade": "caps_teste", "competencia": "202610", "termo": "FICTICIO 00"}
```

```json
HTTP 200
{
  "achados": [
    {"id": "raas:101", "tipo": "RAAS", "titulo": "PACIENTE FICTICIO 001", "detalhe": "1 ação"},
    {"id": "raas:102", "tipo": "RAAS", "titulo": "PACIENTE FICTICIO 002", "detalhe": "2 ações"},
    "... mais 8"
  ]
}
```

Com menos de 3 letras (`"termo": "fi"`):

```json
HTTP 200
{"achados": []}
```

Remover uma glosa (chamada feita ao fim da captura das telas, para limpar a glosa de teste):

```json
POST /api/remover  {"unidade": "caps_teste", "competencia": "202610", "id": "raas:101"}
HTTP 200
{"removido": true}
```

## Erros

| Pedido | Resposta |
|---|---|
| `GET /api/nada` | `404 {"erro": "Não encontrado"}` |
| `POST /api/buscar {"unidade": "caps_inexistente", ...}` | `400 {"erro": "Unidade desconhecida"}` |
| `POST /api/buscar {..., "competencia": "2026-10"}` | `400 {"erro": "Competência inválida"}` |
| `POST /api/buscar` com corpo que não é JSON | `400 {"erro": "Pedido inválido"}` |
| `POST /api/buscar` com mais de 100 KB | `413 {"erro": "Pedido grande demais"}` |

Todos os códigos em [Códigos de erro](codigos_de_erro.md).

## Leia também

- [Endpoints](endpoints.md)
- [Autenticação na API](autenticacao.md)
- [Exemplos de uso pelo terminal](../4_uso/exemplos_de_uso.md)

<!-- navegação: gerada por tools/gera_navegacao_wiki.py a partir de _Sidebar.md; não edite à mão -->

---

[← Endpoints](endpoints.md) · [Início](../README.md) · [Índice](../_Sidebar.md) · [Códigos de erro →](codigos_de_erro.md)

<sub>Wiki do PEC → BPA e RAAS · sem dados de pacientes (LGPD) · em caso de divergência, valem os documentos de docs/</sub>
<!-- fim da navegação -->
