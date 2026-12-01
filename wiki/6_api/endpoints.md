# Endpoints

Todas as rotas da API da tela. Todas exigem o `Host` `127.0.0.1:<porta>`; as de `/api/` exigem também o cabeçalho `X-Senha` ([Autenticação](autenticacao.md)). Respostas em JSON; erros como `{"erro": "..."}` ([Códigos de erro](codigos_de_erro.md)).

## Página e arquivos estáticos

### `GET /?s=<senha>`

A página da tela (`index.html`). Sem a senha certa: `403 {"erro": "Abra o sistema pelo atalho"}`.

### `GET /app.js`, `/glosas.js`, `/estilo.css`, `/logo_fms.png`

Scripts, estilo e logotipo da tela. Sem dados; não exigem `X-Senha`.

## Produção

### `GET /api/inicio`

Unidades disponíveis e o mês com que a tela abre.

| Campo da resposta | Conteúdo |
|---|---|
| `unidades` | Nomes dos arquivos de `config/`, em ordem |
| `unidade` | `caps_ad`, se existir; senão, a primeira |
| `competencia` | O mês anterior ao de hoje, `AAAAMM` |

### `GET /api/estado?unidade=<u>&competencia=<AAAAMM>`

Situação do mês, sem consultar o PEC.

| Campo da resposta | Conteúdo |
|---|---|
| `unidade` | `{"nome", "cnes"}`; o nome é `nome_exibicao` da configuração, ou o nome da unidade |
| `arquivos` | Arquivos de exportação da pasta do mês: `{"instrumento", "nome", "o_que", "gerado_em"}` (o que foi para `anteriores/` não aparece) |
| `base_cnes` | Mês da última base do CNES salva (`MM/AAAA`), ou `null` |

### `POST /api/buscar`

Busca no PEC e confere tudo, **sem gerar arquivo** (equivale a `--validar-apenas` na RAAS e no BPA, em sequência).

Corpo: `{"unidade": "<u>", "competencia": "<AAAAMM>"}`.

| Campo da resposta | Conteúdo |
|---|---|
| `sistemas.raas`, `sistemas.bpa` | Para cada instrumento: `falha` (`null` ou mensagem), `contagem`, `arquivo` (`null` na busca) e `ocorrencias` |
| `contagem` (RAAS) | `folhas` (pacientes), `acoes`, `nao_sigtap`, `outro_instrumento`, `sigtap_competencia`, `versao_bdsia` |
| `contagem` (BPA) | `linhas_c`, `linhas_i`, `quantidade_c`, `nao_sigtap`, `outro_instrumento`, `sigtap_competencia` |
| `ocorrencias` | Lista de `{"nivel", "registro", "quem", "campo", "codigo", "mensagem"}`; `quem` é o nome do paciente buscado no PEC, só para a tela, ou o próprio ID técnico; `campo` vem com o nome legível ("Cartão SUS") |
| `bdsia`, `sigtap` | Versão do BDSIA (maiúscula) e competência do SIGTAP usadas |
| `unidade`, `arquivos`, `base_cnes` | O mesmo de `/api/estado` |

Uma falha num instrumento não impede o outro: ela aparece em `falha`, com mensagem sem detalhes quando o erro é inesperado.

### `POST /api/gerar`

Igual a `/api/buscar`, mas **gera os arquivos** quando não há erro bloqueante. Em cada instrumento, `arquivo` traz o nome do arquivo gerado, ou `null`. Com erro bloqueante, o arquivo da geração anterior vai para `anteriores/`.

### `POST /api/abrir-pasta`

Abre a pasta do mês no Explorador do Windows. Corpo: `{"unidade", "competencia"}`. Resposta: `{"aberta": true}`, ou `{"aberta": false}` se a pasta ainda não existe.

### `GET /api/cnes` e `POST /api/cnes`

- `POST` inicia a atualização da base do CNES num processo separado (13 a 22 minutos quando há base nova). Corpo: `{"unidade", "competencia"}`. Se já houver uma atualização em andamento, não inicia outra.
- `GET` mostra a situação: `{"rodando": true|false, "mensagem": "..."}`. Mensagens: "Atualizando a base do CNES (13 a 22 minutos quando há base nova)...", "Base do CNES atualizada." ou "Não foi possível atualizar a base do CNES.".

## Glosas

Todas recebem `{"unidade", "competencia", ...}` e trabalham sobre a produção do mês trazida pela última busca ou geração.

### `POST /api/glosas`

Lista as glosas do mês: `{"glosas": [...]}`, cada uma com `id`, `tipo`, `titulo`, `detalhe` e `feito` (verdadeiro quando já tem correção).

### `POST /api/procurar`

Procura registros da produção do mês. Corpo: `{..., "termo": "<texto>"}` (nome, CPF ou procedimento). Termo com menos de 3 letras devolve lista vazia. Resposta: `{"achados": [{"id", "tipo", "titulo", "detalhe"}]}`, no máximo 30.

### `POST /api/ficha`

Abre a ficha de um registro. Corpo: `{..., "id": "<registro>"}`, por exemplo `raas:101`.

| Campo da resposta | Conteúdo |
|---|---|
| `id`, `tipo`, `titulo`, `detalhe` | Resumo do registro |
| `dados` | Valores para a tela: `v` (o registro), `acoes` (RAAS) ou `linhas` (BPA-C), com CPF e CNS mascarados |
| `chaves` | Os registros que compõem a ficha |
| `erro` | O erro anotado do faturamento |
| `corrigidos`, `desatualizados` | Campos já corrigidos e os que o PEC mudou depois da correção |
| `pec_sem_documento` | Verdadeiro se o PEC não tem CPF nem CNS para o paciente |
| `somente_leitura` | Campos que não podem ser alterados |
| `glosada` | No BPA-C, a linha da glosa dentro da folha |
| `fixos` | Dados do quadro fixo da ficha: estabelecimento, município, UF, mês, ano, procedimentos |

Registro fora da produção do mês: `400 {"erro": "Este registro não está na produção do mês. Busque os dados de novo ou remova a glosa."}`.

### `POST /api/salvar`

Registra ou corrige uma glosa. Corpo: `{..., "id": "<registro>", "erro": "<texto>", "mudancas": [{"chave", "campo", "valor"}]}`. Sem mudanças, só registra a glosa como "por corrigir". Cada valor passa pelas mesmas validações da geração. Resposta: `{"salvo": true}`. Recusas comuns (`400`): "Campo que não pode ser alterado", "Preencha CPF ou cartão SUS, nunca os dois", "<campo>: número inválido, confira os dígitos", "Informe a data de conclusão", "Informe também o motivo de saída (quadro no fim da ficha)".

### `POST /api/remover`

Remove a glosa e desfaz as correções dela, inclusive o documento digitado nela. Corpo: `{..., "id": "<registro>"}`. Resposta: `{"removido": true}`.

## Concorrência

`/api/buscar` e `/api/gerar` não esperam: se já houver um trabalho em andamento, respondem `409 {"erro": "Aguarde: já há uma busca ou geração em andamento."}`. As rotas de glosas esperam até 120 segundos pela vez antes de responder `409`.

## Leia também

- [Exemplos de requisição e resposta](exemplos_de_requisicao.md)
- [Códigos de erro](codigos_de_erro.md)
- [Glosas](../4_uso/glosas.md)

<!-- navegação: gerada por tools/gera_navegacao_wiki.py a partir de _Sidebar.md; não edite à mão -->

---

[← Autenticação na API](autenticacao.md) · [Início](../README.md) · [Índice](../_Sidebar.md) · [Exemplos de requisição e resposta →](exemplos_de_requisicao.md)

<sub>Wiki do PEC → BPA e RAAS · sem dados de pacientes (LGPD) · em caso de divergência, valem os documentos de docs/</sub>
<!-- fim da navegação -->
