# A visão do prontuário único

> Fazer do PEC o prontuário único do cidadão: um só registro do cuidado, do qual saem todas as informações de produção que o SUS exige, da Atenção Primária à média e alta complexidade.

Esta é a visão que move o projeto, nas palavras do responsável: o sistema existe para que o PEC seja **o prontuário único que o Ministério da Saúde busca há anos**. Esta página explica a ideia, o que já foi provado e o que ainda precisa ser respondido em cada passo.

## A ideia

O SUS registra o cuidado e a produção em sistemas diferentes. Na Atenção Primária, o PEC e-SUS APS já é, ao mesmo tempo, prontuário e fonte da informação enviada ao Ministério. Nos serviços especializados e hospitalares, a produção que financia o serviço passa por instrumentos e programas próprios: BPA, RAAS e APAC no Sistema de Informações Ambulatoriais (SIA), e AIH no Sistema de Informações Hospitalares (SIH). Cada um tem layout, regras e programa de captação.

Se, a partir do que está registrado no PEC, for possível gerar o arquivo de exportação de **cada instrumento de captação**, então:

1. o PEC pode ser instalado em qualquer estabelecimento, inclusive de média e alta complexidade, sem que a unidade perca a forma de informar sua produção;
2. o atendimento é registrado uma vez, no prontuário, e a produção sai dele;
3. o prontuário do cidadão fica completo, com o cuidado de todos os pontos da rede no mesmo registro.

## O que este projeto já provou

O CAPS AD II é um serviço especializado, de média complexidade, que registra no PEC. O projeto mostrou que:

| Pergunta | Resposta até 01/12/2026 |
|---|---|
| A produção de um serviço especializado pode sair do PEC? | Sim, para a RAAS-PSI e para o BPA (C e I), com as regras explícitas de [Regras de negócio](../5_tecnico/regras_de_negocio.md) |
| Os programas oficiais aceitam o arquivo gerado fora deles? | Sim: o RAAS3 e o BPA-Mag aceitaram a importação dos arquivos de teste, com dados fictícios, em 16/11/2026 |
| Dá para conferir antes de enviar, como os programas oficiais conferem? | Sim: SIGTAP, CNES, BDSIA, layout e campo de controle, com 53 códigos de erro e aviso |
| O mesmo código serve a outras unidades? | Sim, por configuração (`config/<unidade>.yml`) |
| Dá para fazer isso protegendo os dados? | Sim: banco somente leitura, relatório sem dado pessoal, nada no Git, tela só no próprio computador |

Falta a prova mais importante: rodar no **banco real** do PEC e importar a produção real ([Status](status.md)).

## O caminho até lá

```mermaid
flowchart LR
    A["Hoje<br>RAAS-PSI e BPA<br>no CAPS AD II"] --> B["Produção real<br>no CAPS AD II"]
    B --> C["Outras unidades<br>da rede"]
    C --> D["Outros instrumentos do SIA<br>APAC e RAAS-AD"]
    D --> E["SIH<br>AIH"]
    E --> F["PEC como<br>prontuário único"]
```

Cada etapa está detalhada no [Roadmap](roadmap.md). Uma observação de vocabulário que orienta o plano: a **APAC** é um instrumento do **SIA** (procedimentos ambulatoriais de alta complexidade e custo), e a **AIH** é o instrumento do **SIH** (internações). A RAAS também tem duas modalidades: a psicossocial (RAAS-PSI), que o sistema já gera, e a de atenção domiciliar (RAAS-AD).

## O que cada passo precisa responder

A experiência com a RAAS e o BPA mostrou que cada instrumento novo traz as mesmas perguntas. Elas valem como lista de verificação para APAC, RAAS-AD e AIH:

1. **Layout oficial.** Existe o PDF atual do layout de exportação? O programa de captação grava o que o PDF descreve? (No caso da RAAS, não gravava: [D10](../5_tecnico/regras_de_negocio.md#formato-dos-arquivos).)
2. **Dados no PEC.** Cada campo do layout tem coluna no PEC? O que não tiver precisa de regra explícita aprovada, nunca de valor inventado.
3. **Autorização.** APAC e AIH dependem de números de autorização emitidos pelo gestor. Até onde este projeto verificou, o PEC não guarda número de autorização ([D13](../5_tecnico/regras_de_negocio.md#formato-dos-arquivos)). De onde viria esse número?
4. **Registro clínico.** O PEC registra o que o instrumento exige, como dados de internação, laudos, procedimentos especiais e órteses, próteses e materiais? Essa é uma pergunta a investigar no PEC instalado, não uma certeza.
5. **Regras do gestor.** Que decisões a FMS precisa tomar ou confirmar, como foi feito em [pendências com a FMS](../../docs/pendencias_fms.md)?
6. **Teste de importação.** O programa oficial aceita o arquivo? Só o teste responde.

## Contexto nacional

O Ministério da Saúde trabalha há anos pela informatização e pela integração dos registros de saúde: a estratégia e-SUS APS, que criou o PEC para a Atenção Primária; a Rede Nacional de Dados em Saúde (RNDS), para a troca de informações clínicas entre serviços; e a Estratégia de Saúde Digital para o Brasil. Este projeto atua num ponto específico e prático dessa agenda: **permitir que um serviço fora da Atenção Primária use o PEC sem precisar de outro sistema para informar a produção**.

## Leia também

- [Roadmap](roadmap.md)
- [Instrumentos de registro da produção](../2_contexto/instrumentos_de_registro.md)
- [Como estender o sistema](../5_tecnico/como_estender.md)

<!-- navegação: gerada por tools/gera_navegacao_wiki.py a partir de _Sidebar.md; não edite à mão -->

---

[← Problema e solução](problema_e_solucao.md) · [Início](../README.md) · [Índice](../_Sidebar.md) · [História do projeto →](historia.md)

<sub>Wiki do PEC → BPA e RAAS · sem dados de pacientes (LGPD) · em caso de divergência, valem os documentos de docs/</sub>
<!-- fim da navegação -->
