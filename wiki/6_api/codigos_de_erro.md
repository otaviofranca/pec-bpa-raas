# Códigos de erro

O sistema tem quatro famílias de códigos: os **códigos HTTP** da API da tela, as **mensagens** que acompanham cada erro, os **códigos de saída** da linha de comando e os **códigos do relatório de validação**.

## Códigos HTTP da API

| Código | Quando | Corpo |
|---|---|---|
| 200 | Pedido atendido | O resultado em JSON |
| 400 | Pedido recusado: unidade ou competência inválida, JSON malformado, configuração com problema ou correção de glosa recusada | `{"erro": "<mensagem>"}` |
| 403 | Sem a senha da sessão, com outro nome de endereço, ou página aberta sem `?s=` | `{"erro": "Acesso recusado"}` ou `{"erro": "Abra o sistema pelo atalho"}` |
| 404 | Rota inexistente | `{"erro": "Não encontrado"}` |
| 409 | Já há uma busca, geração ou correção em andamento | `{"erro": "Aguarde: já há uma busca ou geração em andamento."}` |
| 413 | Corpo maior que 100 KB | `{"erro": "Pedido grande demais"}` |
| 500 | Falha inesperada; o texto original não é mostrado, porque pode conter dado de paciente | `{"erro": "Erro inesperado no programa. Detalhes omitidos por segurança (LGPD): rode pelo terminal para investigar."}` |

## Mensagens de erro da API

| Mensagem | Código | Significado |
|---|---|---|
| "Abra o sistema pelo atalho" | 403 | A página foi aberta sem a senha da sessão |
| "Acesso recusado" | 403 | Falta `X-Senha`, a senha está errada ou o `Host` não é `127.0.0.1:<porta>` |
| "Unidade desconhecida" | 400 | A unidade não é um arquivo de `config/` |
| "Competência inválida" | 400 | Fora do formato `AAAAMM` |
| "Pedido inválido" | 400 | O corpo não é JSON válido |
| "Pedido grande demais" | 413 | Corpo maior que 100 KB |
| "Não encontrado" | 404 | Rota inexistente |
| "Aguarde: já há uma busca ou geração em andamento." | 409 | Uma operação por vez |
| "Este registro não está na produção do mês. Busque os dados de novo ou remova a glosa." | 400 | Ficha de um registro que não veio na última busca |
| "Campo que não pode ser alterado" | 400 | Correção num campo travado, como a origem do paciente |
| "Preencha CPF ou cartão SUS, nunca os dois" | 400 | Dois documentos na mesma correção |
| "<campo>: número inválido, confira os dígitos" | 400 | CPF ou CNS com dígito verificador errado |
| "Informe a data de conclusão" | 400 | Destino alta sem a data |
| "Informe também o motivo de saída (quadro no fim da ficha)" | 400 | Destino sem motivo automático |
| Mensagem de erro de configuração | 400 | `config/<unidade>.yml` com chave ausente ou fora do formato |
| "Erro inesperado no programa. Detalhes omitidos por segurança (LGPD): rode pelo terminal para investigar." | 500, ou em `falha` | Falha inesperada |

Na busca e na geração, a falha de um instrumento não vira erro HTTP: aparece em `sistemas.<instrumento>.falha`, e o outro instrumento é processado normalmente. Erros previstos (de banco, configuração, layout ou SIGTAP) trazem a mensagem própria; os inesperados, a mensagem genérica acima.

## Códigos de saída da linha de comando

| Código | Quando |
|---|---|
| 0 | Tudo certo: arquivo gerado, ou validação sem erro bloqueante |
| 1 | Há erro bloqueante: o arquivo não foi gerado |
| 2 | Comando desconhecido (`python -m pec_bpa_raas <comando>`) ou opção inválida |

## Códigos do relatório de validação

São 53 códigos, 32 de erro e 19 de aviso, mais 2 que dependem do caso, gravados em `relatorio_raas.txt` e `relatorio_bpa.txt` e mostrados na tela. A tabela completa, com o que fazer em cada um, está em [Relatório de validação](../4_uso/relatorio_de_validacao.md).

Os mais comuns:

| Código | Nível | O que fazer |
|---|---|---|
| `SEM_DOCUMENTO` | Erro | Completar o cadastro no PEC ou digitar CPF ou cartão SUS na ficha |
| `PACIENTE_DUPLICADO` | Erro | Unificar os cadastros no PEC |
| `CID_INCOMPATIVEL` | Erro | Registrar um CID aceito para o procedimento |
| `CBO_INCOMPATIVEL` | Erro | Conferir quem executou e o procedimento |
| `BDSIA_INDISPONIVEL` | Erro | Aguardar a publicação pelo DATASUS |
| `CORRECAO_DESATUALIZADA` | Erro | Abrir a glosa e conferir |
| `CNES_SEM_BASE` | Aviso | Atualizar a base do CNES |
| `ATIVIDADE_SEM_PARTICIPANTE` | Aviso | Registrar os participantes no PEC |

## Leia também

- [Endpoints](endpoints.md)
- [Solução de problemas](../3_instalacao/solucao_de_problemas.md)
- [Relatório de validação](../4_uso/relatorio_de_validacao.md)

<!-- navegação: gerada por tools/gera_navegacao_wiki.py a partir de _Sidebar.md; não edite à mão -->

---

[← Exemplos de requisição e resposta](exemplos_de_requisicao.md) · [Início](../README.md) · [Índice](../_Sidebar.md) · [Webhooks e eventos →](webhooks_e_eventos.md)

<sub>Wiki do PEC → BPA e RAAS · sem dados de pacientes (LGPD) · em caso de divergência, valem os documentos de docs/</sub>
<!-- fim da navegação -->
