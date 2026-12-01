# Problema e solução

## O problema

### Dois registros para o mesmo atendimento

O CAPS AD II de Teresina passou a registrar os atendimentos no **PEC e-SUS APS**, o prontuário eletrônico do Ministério da Saúde. Mas a produção que financia o serviço não é lida do prontuário: ela precisa chegar à Fundação Municipal de Saúde (FMS) em dois formatos de exportação do DATASUS, cada um capturado por um programa próprio:

| Instrumento | Programa de captação |
|---|---|
| BPA (consolidado e individualizado) | BPA-Mag |
| RAAS-PSI | RAAS3 |

Sem integração, o mesmo atendimento é registrado duas vezes: uma no PEC, para o cuidado, e outra no BPA-Mag ou no RAAS3, para a produção. A segunda digitação é trabalho repetido e traz problemas próprios:

- **Erros e divergências.** O que foi digitado no programa de produção pode não bater com o prontuário: procedimento, data, CBO, CID, documento do paciente.
- **Glosas.** Erros de cadastro, de compatibilidade (CID, idade, sexo, CBO) ou de documento só aparecem depois do envio, quando o faturamento recusa a produção. E **um erro reprova o arquivo inteiro**: depois da correção, toda a produção do mês é gerada e enviada de novo.
- **Produção perdida.** Atividade em grupo sem participantes identificados, por exemplo, não entra no BPA individualizado.
- **Tempo da equipe** gasto em digitação, e não em cuidado.
- **Dados pessoais em circulação.** Listas, planilhas e papéis intermediários multiplicam a exposição de dados de saúde, que a LGPD protege como sensíveis.

### O que tornava a integração difícil

Gerar os arquivos a partir do PEC parece simples, mas o projeto encontrou obstáculos reais:

- **O PEC não tem todos os campos que os layouts exigem.** Não há coluna para origem do paciente, destino, caráter do atendimento, número de autorização nem, de forma direta, uso de drogas. Cada um precisou de uma regra explícita, aprovada pelo responsável e levada à FMS ([Regras de negócio](../5_tecnico/regras_de_negocio.md)).
- **Os programas oficiais não gravam exatamente o que os PDFs descrevem.** O cabeçalho da RAAS tem 159 posições no PDF, mas o RAAS3 grava 146. Só os testes de importação revelaram isso ([História](historia.md)).
- **Há regras sem norma publicada.** Por exemplo: como somar no campo de controle o paciente identificado por CPF, quando o PDF manda somar o CNS.
- **O banco do PEC é um armazém de dados (DW)** com dimensões e fatos (`tb_dim_*`, `tb_fat_*`), carga noturna e armadilhas conhecidas, como pessoas repetidas e junções que duplicam linhas ([O PEC e-SUS APS](../2_contexto/pec_esus_aps.md)).
- **Não havia acesso ao banco real** no início. As consultas foram escritas a partir de um mapa externo do esquema (`esus-mapeamento-sql`) e testadas num banco simulado.

## A solução

Um sistema que **lê o PEC e gera os arquivos prontos para importar**, conferidos antes de serem gravados:

| Etapa | Como o sistema resolve |
|---|---|
| Ler a produção | 15 consultas SQL, uma por arquivo, somente leitura, filtradas pelo CNES e pela competência |
| Campos que o PEC não tem | Configuração por unidade ou regra explícita, documentada e com decisão registrada. Nunca valor inventado |
| Escolher o instrumento | O SIGTAP da competência diz se o procedimento vai na RAAS, no BPA-C ou no BPA-I |
| Evitar glosa | Conferências equivalentes às críticas dos sistemas oficiais: documentos, cadastro, CID, sexo, idade, CBO, quantidade, CNES, BDSIA, layout e campo de controle |
| Não enviar arquivo errado | Com qualquer erro bloqueante, o arquivo não é gerado, e o da geração anterior sai da pasta do mês |
| Corrigir glosa | Aba Glosas: a correção fica guardada e é reaplicada em toda geração do mês, com bloqueio se o PEC mudar depois |
| Proteger os dados | Relatório só com IDs técnicos; nada de dado pessoal no Git ou em logs; tela acessível só no próprio computador |
| Servir a outras unidades | Tudo que é da unidade fica em `config/<unidade>.yml`; o código é o mesmo |

## Antes e depois

| | Sem o sistema | Com o sistema |
|---|---|---|
| Registro do atendimento | No PEC | No PEC |
| Produção (BPA e RAAS) | Digitada de novo no BPA-Mag e no RAAS3 | Gerada do PEC e importada |
| Erros de cadastro e compatibilidade | Descobertos na glosa, depois do envio | Apontados antes de gerar, registro a registro |
| Correção de glosa | Redigitar e reenviar | Corrigir na ficha da tela e gerar de novo o mês inteiro |
| Coerência prontuário × produção | Depende de quem digita | Mesma fonte |
| Exposição de dados pessoais | Listas e planilhas intermediárias | Só os arquivos de produção e a tela local |

## O que a solução ainda não faz

- Não corrige o PEC: o que estiver errado no prontuário precisa ser corrigido lá.
- Não envia os arquivos à FMS nem os importa nos programas oficiais: essas etapas continuam manuais.
- Não cobre APAC nem AIH. Esses instrumentos estão no [Roadmap](roadmap.md).
- Ainda não foi validada no banco real do PEC ([Status do projeto](status.md)).

## Leia também

- [A visão do prontuário único](prontuario_unico.md)
- [Do atendimento ao faturamento](../2_contexto/do_atendimento_ao_faturamento.md)
- [Glosas](../4_uso/glosas.md)

<!-- navegação: gerada por tools/gera_navegacao_wiki.py a partir de _Sidebar.md; não edite à mão -->

---

[← Visão geral](visao_geral.md) · [Início](../README.md) · [Índice](../_Sidebar.md) · [A visão do prontuário único →](prontuario_unico.md)

<sub>Wiki do PEC → BPA e RAAS · sem dados de pacientes (LGPD) · em caso de divergência, valem os documentos de docs/</sub>
<!-- fim da navegação -->
