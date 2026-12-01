# Documentação da API

## Para que serve

A API é a ligação entre as páginas da tela (`interface/web/`) e o sistema. Ela é **interna**: existe para a tela do próprio computador, não é um serviço para outros sistemas e não aceita conexões de outras máquinas. Integrações com o sistema se fazem pela linha de comando ([Atalhos e comandos](../4_uso/comandos_e_atalhos.md)).

Código: `src/pec_bpa_raas/interface/servidor.py` (HTTP e segurança), `servico.py` (o que a tela pede), `glosas_tela.py` (área Glosas).

## Princípios

- **Sem regra de negócio no HTTP.** O servidor só recebe, confere e repassa. Buscar e gerar chamam a mesma `executa()` da linha de comando.
- **Uma operação pesada por vez.** Busca, geração e correção de glosa não rodam ao mesmo tempo.
- **Nenhum registro.** Não há log de pedidos nem rastreamento de erro.
- **Nada de dado pessoal fora da tela.** Nomes dos pacientes vêm do PEC na hora, só para a resposta; CPF e CNS vêm mascarados nas fichas.

## Convenções

| Item | Convenção |
|---|---|
| Endereço | `http://127.0.0.1:<porta>`, com porta sorteada a cada abertura |
| Autenticação | Senha da sessão: `?s=<senha>` só na página inicial; cabeçalho `X-Senha` em todas as chamadas de dados ([Autenticação](autenticacao.md)) |
| Leitura | `GET`, com parâmetros na consulta (`?unidade=...&competencia=...`) |
| Ação | `POST`, com corpo JSON de até 100 KB |
| Resposta | Sempre JSON em UTF-8 (`application/json; charset=utf-8`), exceto a página e os arquivos estáticos |
| Erro | Código HTTP e `{"erro": "<mensagem>"}` ([Códigos de erro](codigos_de_erro.md)) |
| Unidade | Nome de um arquivo de `config/` (por exemplo, `caps_ad`); qualquer outro valor é recusado |
| Competência | `AAAAMM`, como texto ou número; qualquer outro formato é recusado |
| Cache | `Cache-Control: no-store` em todas as respostas |

## Ciclo de vida do servidor

```mermaid
sequenceDiagram
    participant A as Abrir sistema.bat
    participant S as Servidor
    participant N as Janela do navegador
    A->>S: python -m pec_bpa_raas tela
    S->>S: sorteia porta e senha
    S->>N: abre msedge --app=http://127.0.0.1:porta/?s=senha
    loop enquanto a janela está aberta
        N->>S: chamadas com X-Senha
        S-->>N: JSON
    end
    Note over S: sem sinal por 3 minutos e sem trabalho em andamento
    S->>S: encerra sozinho
```

- A página manda sinal a cada chamada; o servidor encerra quando fica 180 segundos sem sinal e sem trabalho em andamento.
- A atualização do CNES, que leva de 13 a 22 minutos, roda num processo separado, e o servidor não encerra enquanto ela não termina.
- `python -m pec_bpa_raas tela --sem-janela` só mostra o endereço com a senha, para testes, e não encerra sozinho.

## Rotas, em resumo

| Método | Rota | Para quê |
|---|---|---|
| GET | `/` | A página da tela (exige `?s=`) |
| GET | `/app.js`, `/glosas.js`, `/estilo.css`, `/logo_fms.png` | Arquivos estáticos, sem dados |
| GET | `/api/inicio` | Unidades e mês inicial |
| GET | `/api/estado` | Situação do mês: unidade, arquivos gerados e base do CNES |
| GET | `/api/cnes` | Situação da atualização do CNES |
| POST | `/api/buscar` | Busca no PEC e confere, sem gerar |
| POST | `/api/gerar` | Gera os arquivos |
| POST | `/api/abrir-pasta` | Abre a pasta do mês no Windows |
| POST | `/api/cnes` | Inicia a atualização do CNES |
| POST | `/api/glosas` | Lista as glosas do mês |
| POST | `/api/procurar` | Procura registros da produção do mês |
| POST | `/api/ficha` | Abre a ficha de um registro |
| POST | `/api/salvar` | Registra ou corrige uma glosa |
| POST | `/api/remover` | Remove uma glosa |

Detalhes de cada uma em [Endpoints](endpoints.md).

## Leia também

- [Autenticação na API](autenticacao.md)
- [Exemplos de requisição e resposta](exemplos_de_requisicao.md)
- [Segurança e autenticação](../5_tecnico/seguranca.md)

<!-- navegação: gerada por tools/gera_navegacao_wiki.py a partir de _Sidebar.md; não edite à mão -->

---

[← 6. API local](README.md) · [Início](../README.md) · [Índice](../_Sidebar.md) · [Autenticação na API →](autenticacao.md)

<sub>Wiki do PEC → BPA e RAAS · sem dados de pacientes (LGPD) · em caso de divergência, valem os documentos de docs/</sub>
<!-- fim da navegação -->
