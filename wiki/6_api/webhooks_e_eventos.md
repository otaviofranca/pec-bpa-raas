# Webhooks e eventos

## Não há webhooks

O sistema **não envia nem recebe webhooks**, e isso é intencional:

- **Sem rede além do necessário.** O sistema conversa só com o banco do PEC, com o FTP público do DATASUS e com a própria tela, em 127.0.0.1. Avisar um serviço externo a cada execução abriria um canal para dados de saúde sair do computador.
- **A tela é local.** O servidor da tela não aceita conexões de outras máquinas, então não pode receber chamadas de fora.
- **O fluxo é manual por desenho.** A importação nos programas oficiais e a entrega à FMS continuam manuais.

Se um dia houver integração com outro sistema, ela deve passar pelas mesmas regras de LGPD, ser decidida pelo responsável e registrada em [docs/decisoes.md](../../docs/decisoes.md).

## Os "eventos" do sistema

O que o sistema tem de mais próximo de eventos são os sinais que ele deixa a cada execução:

| Sinal | Onde | Quem consome |
|---|---|---|
| Ocorrências do relatório (53 códigos) | `relatorio_raas.txt`, `relatorio_bpa.txt` e a lista da tela | O responsável pela produção |
| Código de saída do comando (0, 1 ou 2) | Linha de comando | Scripts e rotinas automáticas |
| Arquivos gerados | `saida/<unidade>/<competência>/` | Importação nos programas oficiais |
| Arquivo retirado (`ARQUIVO_ANTERIOR_RETIRADO`) | Relatório e pasta `anteriores/` | O responsável pela produção |
| Situação da atualização do CNES | `GET /api/cnes` | A tela, que consulta de tempos em tempos |
| Resultado da CI | GitHub Actions | Quem mantém o código |
| Pedido do Dependabot | Pull request mensal no GitHub | Quem mantém o código |

## Automatizar com o código de saída

Uma rotina pode encadear a validação e a geração pelo código de saída, sem webhook:

```bat
.venv\Scripts\python -m pec_bpa_raas raas --unidade caps_ad --competencia 202610 --validar-apenas
if errorlevel 1 (
    echo Há erros bloqueantes: veja saida\caps_ad\202610\relatorio_raas.txt
    exit /b 1
)
.venv\Scripts\python -m pec_bpa_raas raas --unidade caps_ad --competencia 202610
```

## Leia também

- [Integrações de terceiros](integracoes.md)
- [Monitoramento e logs](../8_operacao/monitoramento_e_logs.md)
- [Relatório de validação](../4_uso/relatorio_de_validacao.md)

<!-- navegação: gerada por tools/gera_navegacao_wiki.py a partir de _Sidebar.md; não edite à mão -->

---

[← Códigos de erro](codigos_de_erro.md) · [Início](../README.md) · [Índice](../_Sidebar.md) · [Integrações de terceiros →](integracoes.md)

<sub>Wiki do PEC → BPA e RAAS · sem dados de pacientes (LGPD) · em caso de divergência, valem os documentos de docs/</sub>
<!-- fim da navegação -->
