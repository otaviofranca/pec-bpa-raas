# Status do projeto

Fotografia de **01/12/2026**, versão 0.4.0. A situação viva, atualizada a cada sessão de trabalho, está em [docs/situacao.md](../../docs/situacao.md).

## Resumo

> **Pronto e testado com dados fictícios. Falta rodar no PEC real.**
>
> O formato foi aceito pelo RAAS3 e pelo BPA-Mag em 16/11/2026, com dados fictícios. As consultas foram escritas a partir do mapa do PEC (`esus-mapeamento-sql`) e só rodaram num banco simulado. Antes de gerar produção real, é preciso o acesso ao banco do PEC e a verificação descrita em [verificar_banco_real.md](../../docs/operacao/verificar_banco_real.md).

## Por frente

| Frente | Situação | Próximo passo |
|---|---|---|
| Código | Pacote organizado, 380 testes passando (inclusive os 32 de banco, no banco simulado), cobertura de 85%, CI verde | Mudanças novas por ramo e pull request |
| PEC real | **Sem acesso**: as consultas só rodaram no banco simulado | Pedir à TI da FMS um usuário somente leitura e seguir a verificação; o primeiro item é `co_dim_procedimento_avaliado` |
| BPA-Mag | O BPA de teste de 11/2026 entra na base, mas a exportação sai só com o cabeçalho | Importar o kit do SIA 202611a, rodar a consistência e trazer o relatório |
| RAAS3 | Formato aceito em 16/11; o arquivo atual, com as admissões corrigidas em 27/11, ainda não foi importado | Importar o AA de 10/2026. **Antes de exportar para a FMS, tirar da base do RAAS3 os 7 pacientes fictícios** |
| FMS | Respostas pendentes | Levar as perguntas de [pendências](../../docs/pendencias_fms.md) |
| GitHub | `main` em dia; organização e README juntados pelos pull requests #1 e #2 | Esta wiki, por pull request |

## O que já funciona

| Funcionalidade | Situação |
|---|---|
| Geração da RAAS-PSI com protocolo | Pronta; formato aceito pelo RAAS3 (16/11) |
| Geração do BPA-C e do BPA-I, com `RELEXP.PRN` | Pronta; importação aceita pelo BPA-Mag (16/11); exportação do BPA-Mag em investigação |
| Conferência com SIGTAP, CNES e BDSIA | Pronta; SIGTAP e BDSIA atualizados a cada execução |
| Relatório com 53 códigos, sem dado pessoal | Pronto |
| Bloqueio com erro e retirada do arquivo anterior | Pronto (D09) |
| Tela local: Produção e Glosas | Pronta (D04) |
| Correções de glosa reaplicadas e conferidas | Prontas (D60 a D62) |
| CNS ou CPF digitado para quem não tem nenhum dos dois | Pronto (D30) |
| Configuração por unidade | Pronta; uma unidade real (`caps_ad`) e uma fictícia (`caps_teste`) |
| Verificação de LGPD no commit e na CI | Pronta |

## Critérios de aceitação

| ID | Critério | Situação |
|---|---|---|
| CA01 | Arquivos importados sem erro no BPA-Mag 05.00 e no RAAS3 03.01, com a TI da FMS | Formato aceito com dados fictícios; falta o teste com o PEC real |
| CA02 | Campo de controle recalculado igual ao dos arquivos reais de referência | Confere em todos, exceto os 2 de janeiro/2021 (D21) |
| CA03 | Todos os testes passando na CI | 380 testes, inclusive os de banco no banco simulado |
| CA04 | Consultas confirmadas no banco real do CAPS | Pendente: sem acesso ao PEC real |

## Riscos conhecidos

| Risco | Impacto | Como está tratado |
|---|---|---|
| A coluna `co_dim_procedimento_avaliado` guardar exames, e não procedimentos realizados | Produção com procedimentos que não foram feitos, ou sem os que foram | Primeiro item da verificação do banco real; comando `diagnostico` pronto |
| O banco real ser diferente do mapa usado nas consultas | Consultas falhando ou trazendo dados errados | Verificação estrutural com `tools/inspeciona_banco.py` antes do uso |
| A FMS não aceitar uma regra adotada | Glosa ou retrabalho | Regras em configuração, mudam sem alterar código; pendências documentadas |
| Pacientes fictícios na base do RAAS3 | Envio de dados de teste à FMS | Alerta registrado; remover antes de exportar produção real |
| Sem internet no fechamento do mês | SIGTAP ou BDSIA desatualizados | O sistema usa o que está salvo e avisa no relatório |
| BDSIA da competência ainda não publicado | Geração da RAAS bloqueada | Esperar o DATASUS; não contornar (D17) |

## Pendências com a FMS

São perguntas numeradas de 1 a 18, com subitens e algumas já resolvidas, entre respostas necessárias, confirmações de decisões já tomadas e definições. As principais:

- se o RAAS3 aceita a autorização em branco (item 1) e o BPA-Mag aceita o INE em branco (item 2);
- se os arquivos RAAS de janeiro/2021 foram aceitos pelo SIA (item 3);
- se a FMS aceita a origem `EXT` (itens 4 e 5), a origem do paciente `01` (7a), o destino permanência para todos (7c) e os motivos de saída (7b);
- a lista de procedimentos do CAPS AD II (8a), a contagem no BPA-C (10a) e o BPA-C e o BPA-I no mesmo arquivo (10b);
- o CPF como identificador do paciente (18).

Lista completa em [docs/pendencias_fms.md](../../docs/pendencias_fms.md).

## Leia também

- [Roadmap](roadmap.md)
- [História do projeto](historia.md)
- [Testes automatizados](../7_desenvolvimento/testes_automatizados.md)

<!-- navegação: gerada por tools/gera_navegacao_wiki.py a partir de _Sidebar.md; não edite à mão -->

---

[← Público-alvo e personas](publico_alvo_e_personas.md) · [Início](../README.md) · [Índice](../_Sidebar.md) · [Roadmap →](roadmap.md)

<sub>Wiki do PEC → BPA e RAAS · sem dados de pacientes (LGPD) · em caso de divergência, valem os documentos de docs/</sub>
<!-- fim da navegação -->
