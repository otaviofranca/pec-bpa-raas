# Roadmap

O caminho do sistema, da produção real no CAPS AD II até a visão do [prontuário único](prontuario_unico.md). As fases são um **plano**, não decisões tomadas: cada passo concreto é decidido pelo responsável e registrado em [docs/decisoes.md](../../docs/decisoes.md). A situação do momento fica em [docs/situacao.md](../../docs/situacao.md).

```mermaid
flowchart TB
    F1["Fase 1<br>Produção real no CAPS AD II"] --> F2["Fase 2<br>Consolidação e versão 1.0"]
    F2 --> F3["Fase 3<br>Outras unidades"]
    F3 --> F4["Fase 4<br>Outros instrumentos do SIA<br>APAC e RAAS-AD"]
    F4 --> F5["Fase 5<br>SIH: AIH"]
    F5 --> F6["Fase 6<br>PEC como prontuário único"]
```

## Fase 1: produção real no CAPS AD II

**Objetivo:** gerar e entregar à FMS a primeira competência real, tirada do PEC.

| Passo | Como | Referência |
|---|---|---|
| Obter o acesso ao banco | Autorização formal e usuário somente leitura da TI da FMS, de preferência numa cópia ou réplica | [Banco de dados](../3_instalacao/banco_de_dados.md) |
| Verificar o banco real | Estrutura (`tools/inspeciona_banco.py`) e, antes de tudo, onde o PEC grava o procedimento realizado (`diagnostico`) | [verificar_banco_real.md](../../docs/operacao/verificar_banco_real.md) |
| Ajustar consultas e mapeamentos | Só nos arquivos de `sql/` e em `docs/especificacao/`, sem mudar o código | [Mapeamento do PEC](../5_tecnico/mapeamento_pec.md) |
| Resolver o BPA-Mag | Importar o kit do SIA da competência, rodar a consistência e entender a exportação só com cabeçalho | [Status](status.md) |
| Importar a RAAS atual no RAAS3 | Antes, tirar da base os 7 pacientes fictícios de testes antigos | [teste_importacao.md](../../docs/operacao/teste_importacao.md) |
| Obter as respostas da FMS | Levar a lista de pendências | [pendencias_fms.md](../../docs/pendencias_fms.md) |
| Teste de importação com produção real | Com a TI da FMS e com backup | [Tutoriais](../4_uso/tutoriais.md) |

**Pronta quando:** os critérios CA01 (importação sem erro) e CA04 (consultas confirmadas no banco real) estiverem cumpridos e a primeira competência real tiver sido aceita.

## Fase 2: consolidação e versão 1.0

**Objetivo:** estabilizar o sistema em uso real. Pelas regras de versão do projeto, a versão fica em `0.x` enquanto o sistema não está em uso real; a primeira competência aceita abre caminho para a **1.0.0**.

Candidatos, todos dependentes de decisão do responsável:

- **Ficha de glosa mais completa:** nome do profissional e descrição do CID, hoje não preenchidos ([D63](../../docs/decisoes.md#d63-ainda-sem-preencher-na-ficha)).
- **Aviso** quando um paciente do CAPS AD sair como não usuário de drogas (ideia oferecida, sem resposta).
- **Tela mais rápida:** "Buscar dados do PEC" roda a extração duas vezes, uma para a RAAS e outra para o BPA ([limitações conhecidas](../../docs/arquitetura.md#limitações-conhecidas)).
- **Qualidade do código:** formatação automática (`ruff format`) e anotações de tipo com checagem estática.
- **Marcas de versão** no Git (`v0.4.0` e seguintes), como manda o processo de lançamento.

## Fase 3: outras unidades

**Objetivo:** levar o sistema a outros serviços que registram no PEC e informam produção em BPA ou RAAS.

- O código é o mesmo; cada unidade ganha um `config/<unidade>.yml` ([Configuração da unidade](../3_instalacao/configuracao_da_unidade.md)).
- Cada tipo de serviço tem a sua lista de procedimentos. Um CAPS III, por exemplo, inclui o terceiro turno e o acolhimento noturno, que ficaram de fora do CAPS AD II.
- Unidades da Atenção Primária que informem BPA-I preenchem o INE da equipe (`bpa.preenche_ine: true`, [D14](../../docs/decisoes.md#d14-ine-no-bpa-i-só-na-atenção-primária)).
- Cada unidade nova repete a verificação do banco e o teste de importação antes do primeiro envio.

## Fase 4: outros instrumentos do SIA

**Objetivo:** cobrir os instrumentos ambulatoriais que ainda faltam.

| Instrumento | Para que serve | Principais perguntas |
|---|---|---|
| **APAC** (Autorização de Procedimentos Ambulatoriais) | Procedimentos ambulatoriais de alta complexidade e custo, que exigem autorização prévia | De onde vem o número da autorização, que o PEC, até onde o projeto verificou, não guarda ([D13](../../docs/decisoes.md#d13-autorização-da-raas-em-branco-no-caps))? O PEC registra os laudos e os dados que a APAC exige? |
| **RAAS-AD** (RAAS de atenção domiciliar) | Ações dos serviços de atenção domiciliar | O que muda em relação à RAAS-PSI, que o sistema já gera? Onde o PEC registra o atendimento domiciliar? |

O método para cada um está em [Como estender o sistema](../5_tecnico/como_estender.md): layout oficial em `docs/oficiais/`, transcrição, especificação gerada, mapeamento campo a campo, consultas, regras, testes e teste de importação.

## Fase 5: SIH, a AIH

**Objetivo:** gerar, a partir do PEC, a **AIH** (Autorização de Internação Hospitalar), instrumento do Sistema de Informações Hospitalares (SIH), capturado nos estabelecimentos pelo programa SISAIH01.

Perguntas que precisam de resposta antes de começar:

- O PEC instalado registra os dados de uma internação (entrada, saída, procedimentos realizados, órteses, próteses e materiais)? Isso precisa ser verificado, não presumido.
- De onde vem o número da AIH, emitido pelo gestor?
- Qual é o layout oficial atual de exportação, e o programa grava o que o layout descreve?

## Fase 6: o PEC como prontuário único

**Objetivo:** que o registro no PEC baste para informar a produção de qualquer estabelecimento, da Atenção Primária à alta complexidade, como descrito em [A visão do prontuário único](prontuario_unico.md).

## Transversal a todas as fases

- As seis regras inegociáveis valem para todo instrumento novo.
- Cada fase termina com documentação atualizada: decisões, mapeamentos, esta wiki e o [CHANGELOG](../../CHANGELOG.md).
- Cada instrumento novo só é usado em produção depois de aceito pelo programa oficial num teste de importação.

## Leia também

- [Status do projeto](status.md)
- [Instrumentos de registro da produção](../2_contexto/instrumentos_de_registro.md)
- [Como estender o sistema](../5_tecnico/como_estender.md)

<!-- navegação: gerada por tools/gera_navegacao_wiki.py a partir de _Sidebar.md; não edite à mão -->

---

[← Status do projeto](status.md) · [Início](../README.md) · [Índice](../_Sidebar.md) · [Glossário →](glossario.md)

<sub>Wiki do PEC → BPA e RAAS · sem dados de pacientes (LGPD) · em caso de divergência, valem os documentos de docs/</sub>
<!-- fim da navegação -->
