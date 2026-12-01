# Autenticação na API

A API não tem usuários nem senhas fixas. A autenticação vale **por sessão**: cada abertura da tela cria uma senha nova, que só a janela aberta pelo atalho conhece.

## Como funciona

1. `Abrir sistema.bat` inicia o servidor, que sorteia uma porta livre em 127.0.0.1 e uma senha com `secrets.token_urlsafe(24)` (32 caracteres).
2. O servidor abre a janela do navegador no endereço `http://127.0.0.1:<porta>/?s=<senha>`.
3. A página inicial só é entregue se `s` for a senha da sessão; senão, `403 {"erro": "Abra o sistema pelo atalho"}`.
4. A página guarda a senha em memória e a envia no cabeçalho **`X-Senha`** em toda chamada a `/api/...`.
5. Chamada sem a senha certa: `403 {"erro": "Acesso recusado"}`.

A comparação usa `secrets.compare_digest`, em tempo constante, para não revelar a senha pelo tempo de resposta.

## As camadas de proteção

| Proteção | Contra o quê |
|---|---|
| Escuta só em 127.0.0.1 | Acesso de outro computador da rede |
| Porta sorteada | Programas que procurem uma porta fixa |
| Senha por sessão, em `?s=` e `X-Senha` | Outros programas e páginas do mesmo computador |
| Conferência do `Host` (`127.0.0.1:<porta>`) | Sites que tentem se passar pelo próprio computador, apontando um nome de domínio para 127.0.0.1 |
| `Content-Security-Policy: default-src 'self'; style-src 'self' 'unsafe-inline'` | Página carregar código ou recurso de fora |
| `Cache-Control: no-store` | Respostas com dados guardadas no cache do navegador |
| `X-Content-Type-Options: nosniff` | Navegador interpretar resposta com outro tipo |
| `Referrer-Policy: no-referrer` | Endereço com a senha vazar para outro site |
| Pedido de até 100 KB | Pedidos grandes demais (`413`) |
| Unidade e competência conferidas | Caminhos de pasta montados com valores estranhos |
| Nenhum log | Dados de pedidos guardados em disco |
| Encerramento automático | Servidor esquecido aberto |

Os arquivos estáticos (`/app.js`, `/glosas.js`, `/estilo.css`, `/logo_fms.png`) são entregues sem senha porque não contêm dados, mas também exigem o `Host` correto.

## Risco aceito

A senha aparece na linha de comando do navegador e pode ser vista por outros programas do mesmo usuário do Windows enquanto a janela está aberta. O risco foi aceito porque quem tem esse acesso já tem acesso aos arquivos da unidade ([SECURITY.md](../../SECURITY.md#tela-local)).

## Para testes

```bat
.venv\Scripts\python -m pec_bpa_raas tela --sem-janela
```

Mostra o endereço com a senha, sem abrir janela. Num teste, a senha vai em `X-Senha`:

```python
import http.client, json
c = http.client.HTTPConnection("127.0.0.1", porta)
c.request("GET", "/api/inicio", headers={"Host": f"127.0.0.1:{porta}", "X-Senha": senha})
print(c.getresponse().status)  # 200
```

Use sempre o banco simulado em testes da tela ([Exemplos de requisição e resposta](exemplos_de_requisicao.md)).

## Leia também

- [Endpoints](endpoints.md)
- [Códigos de erro](codigos_de_erro.md)
- [Segurança e autenticação](../5_tecnico/seguranca.md)

<!-- navegação: gerada por tools/gera_navegacao_wiki.py a partir de _Sidebar.md; não edite à mão -->

---

[← Documentação da API](documentacao_da_api.md) · [Início](../README.md) · [Índice](../_Sidebar.md) · [Endpoints →](endpoints.md)

<sub>Wiki do PEC → BPA e RAAS · sem dados de pacientes (LGPD) · em caso de divergência, valem os documentos de docs/</sub>
<!-- fim da navegação -->
