# Monitoramento e logs

## Por que o sistema não guarda logs

O sistema lida com dados de saúde. Logs costumam vazar dados sem querer: um nome numa mensagem de erro, um documento num rastreamento. Por isso, **por desenho**:

- a tela não registra pedidos nem rastreamentos de erro;
- erros do banco viram mensagens sem detalhes;
- erro inesperado aparece só como "Detalhes omitidos por segurança (LGPD): rode pelo terminal para investigar";
- os relatórios, que são o registro de cada execução, só têm IDs técnicos.

Para investigar um erro inesperado, rode o mesmo comando pelo terminal, onde a mensagem completa aparece só para quem está no computador. Não copie essa mensagem para fora se ela tiver dados de pacientes.

## O que fica registrado

| Registro | Onde | Conteúdo |
|---|---|---|
| Relatório de validação | `saida/<unidade>/<competência>/relatorio_raas.txt` e `relatorio_bpa.txt` | Erros e avisos da última execução, com IDs técnicos |
| Arquivos retirados | `saida/<unidade>/<competência>/anteriores/<data-hora>/` | Arquivos de gerações anteriores, quando a nova foi bloqueada |
| Data dos arquivos | Área "Arquivos do mês" da tela | Quando cada arquivo foi gerado |
| Correções de glosa | `dados/complementos/glosas_<cnes>_<competência>.json` | O que foi corrigido, com o erro anotado |
| CI | GitHub Actions | Resultado de segurança, lint e testes de cada pull request |
| Decisões e situação | `docs/decisoes.md`, `docs/situacao.md` | O que foi decidido e o que aconteceu, com data |

## O que acompanhar todo mês

| O quê | Como | Sinal de problema |
|---|---|---|
| BDSIA da competência | Rodapé da tela ("BDSIA 202610A") ou o relatório | Erro `BDSIA_INDISPONIVEL`: aguardar o DATASUS |
| SIGTAP | Rodapé da tela ("SIGTAP 10/2026") | Aviso `SIGTAP_SEM_ACESSO`: conferir a internet |
| Base do CNES | Rodapé da tela ("CNES MM/AAAA" ou "Sem base do CNES") | Aviso `CNES_SEM_BASE` ou base de meses atrás |
| Erros recorrentes | Relatório: contagem por código | O mesmo código todo mês indica um problema de registro no PEC, a tratar com a equipe |
| Avisos de produção perdida | `ATIVIDADE_SEM_PARTICIPANTE`, `PROCEDIMENTO_FORA_DA_LISTA`, `PROCEDIMENTO_NAO_SIGTAP` | Ações que ficam fora do arquivo |
| Glosas | Área Glosas | Glosas "por corrigir" ou desatualizadas |
| Resultado da FMS | Retorno do faturamento | Recusas repetidas pelo mesmo motivo |

Contagem por código no PowerShell:

```powershell
Import-Csv saida\caps_ad\202610\relatorio_raas.txt -Delimiter ';' -Encoding UTF8 |
    Group-Object nivel, codigo | Sort-Object Count -Descending | Select-Object Count, Name
```

## O que acompanhar no projeto

| O quê | Onde | Frequência |
|---|---|---|
| CI | Aba Actions do GitHub e o selo no README | A cada pull request |
| Atualizações de dependências | Pedidos do Dependabot | Mensal |
| Alertas de vulnerabilidade | Settings > Code security > Dependabot alerts, se ativados | Quando houver |
| Pendências com a FMS | [docs/pendencias_fms.md](../../docs/pendencias_fms.md) | A cada resposta |
| Situação do projeto | [docs/situacao.md](../../docs/situacao.md) | A cada sessão de trabalho |

## Desempenho

- Cada consulta ao PEC tem limite de 120 segundos.
- "Buscar dados do PEC" roda a RAAS e o BPA em sequência, cada um com a extração completa: o tempo de espera dobra ([limitações](../5_tecnico/arquitetura.md#limitações-conhecidas)).
- A atualização do CNES leva de 13 a 22 minutos quando há base nova e roda em processo separado.
- Os downloads do SIGTAP e do BDSIA dependem do FTP do DATASUS.

## Leia também

- [Relatório de validação](../4_uso/relatorio_de_validacao.md)
- [Webhooks e eventos](../6_api/webhooks_e_eventos.md)
- [Solução de problemas](../3_instalacao/solucao_de_problemas.md)

<!-- navegação: gerada por tools/gera_navegacao_wiki.py a partir de _Sidebar.md; não edite à mão -->

---

[← Reversão (rollback)](rollback.md) · [Início](../README.md) · [Índice](../_Sidebar.md) · [Backup e recuperação →](backup_e_recuperacao.md)

<sub>Wiki do PEC → BPA e RAAS · sem dados de pacientes (LGPD) · em caso de divergência, valem os documentos de docs/</sub>
<!-- fim da navegação -->
