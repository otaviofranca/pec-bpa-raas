# Instrumentos de registro da produção

Um **instrumento de registro** é a forma oficial de informar ao SUS um procedimento realizado. Cada procedimento da tabela SIGTAP diz em qual instrumento deve ser informado. Esta página descreve os instrumentos, o que o sistema já gera e o que está no [Roadmap](../1_projeto/roadmap.md).

## Quadro geral

| Instrumento | Sistema | Para quê | Identifica o paciente? | Programa de captação | Arquivo | No sistema |
|---|---|---|---|---|---|---|
| **BPA-C** (consolidado) | SIA | Ações contadas em quantidade, por procedimento, CBO e idade | Não | BPA-Mag | `PAxxxxxx.mmm` (linha `02`) | **Gerado** |
| **BPA-I** (individualizado) | SIA | Ações informadas uma a uma, por paciente | Sim, por CPF ou CNS | BPA-Mag | `PAxxxxxx.mmm` (linha `03`) | **Gerado** |
| **RAAS-PSI** (psicossocial) | SIA | Ações dos CAPS por paciente, com dados do acompanhamento | Sim | RAAS3 | `AAxxxxxx.mmm` (linhas `15` e `16`) | **Gerado** |
| **RAAS-AD** (atenção domiciliar) | SIA | Ações dos serviços de atenção domiciliar | Sim | — | — | Futuro |
| **APAC** | SIA | Procedimentos ambulatoriais de alta complexidade e custo, com autorização prévia | Sim | — | — | Futuro |
| **AIH** | SIH | Internações hospitalares | Sim | SISAIH01 | — | Futuro |

## Como o sistema escolhe o instrumento

O SIGTAP da competência informa o instrumento de cada procedimento ([D51](../../docs/decisoes.md#d51-o-sigtap-é-a-referência)):

```mermaid
flowchart TD
    P["Procedimento da ação"] --> L{"Está na lista<br>da unidade?"}
    L -- "não" --> AV["Aviso PROCEDIMENTO_FORA_DA_LISTA<br>não entra no arquivo"]
    L -- "sim" --> S{"Instrumento<br>no SIGTAP"}
    S -- "09 (RAAS)" --> R["RAAS-PSI"]
    S -- "só 01" --> C["BPA-C"]
    S -- "só 02" --> I["BPA-I"]
    S -- "01 e 02" --> CFG{"Configuração<br>da unidade"}
    CFG -- "exceção por código" --> E["O instrumento da exceção"]
    CFG -- "padrão" --> PADRAO["instrumento_quando_ambos<br>(BPA-I no CAPS AD II)"]
```

Quando o SIGTAP aceita os dois BPA, vale **um só instrumento por procedimento na competência** ([D53](../../docs/decisoes.md#d53-um-instrumento-por-procedimento-na-competência)). O BPA-C e o BPA-I saem no mesmo arquivo `PA`.

## Os instrumentos que o sistema gera

### BPA-C: consolidado

- Uma linha por folha, procedimento, CBO e idade, com a **quantidade** de ações.
- Não identifica o paciente.
- **Contagem** ([D54](../../docs/decisoes.md#d54-contagem-no-bpa-c)): ação institucional conta 1 por atividade; matriciamento conta 1 por usuário. A regra vem de um guia de saúde mental de outra capital, e não de norma nacional, e está entre as confirmações pedidas à FMS.
- No CAPS AD II: articulação de redes, fortalecimento do protagonismo de usuários e familiares, matriciamento da Atenção Básica e da urgência, redução de danos, acompanhamento de residência terapêutica e apoio a serviço residencial transitório.

### BPA-I: individualizado

- Uma linha por ação, com o paciente identificado por **CPF ou CNS, nunca os dois**. CPF válido tem prioridade ([D31](../../docs/decisoes.md#d31-identificação-do-paciente-cpf-primeiro)).
- O INE da equipe fica em branco fora da Atenção Primária ([D14](../../docs/decisoes.md#d14-ine-no-bpa-i-só-na-atenção-primária)).
- Atividade em grupo sem participantes identificados não entra e gera o aviso `ATIVIDADE_SEM_PARTICIPANTE`.
- No CAPS AD II: o acolhimento inicial por CAPS.
- Acompanha o arquivo o controle de remessa `RELEXP.PRN` ([D15](../../docs/decisoes.md#d15-relexpprn-junto-com-o-arquivo-do-bpa)).

### RAAS-PSI: psicossocial

- Uma linha `15` por paciente, com cadastro, CID principal, admissão, destino, uso de drogas, situação de rua e cobertura de ESF, seguida das linhas `16` com as ações do mês.
- O paciente é identificado como no BPA-I.
- Regras para os campos que o PEC não tem: origem `01`, destino permanência salvo óbito, motivo de saída pelo destino, local `C`, uso de drogas pelo CID e pelo cadastro ([Regras de negócio](../5_tecnico/regras_de_negocio.md)).
- Acompanha o arquivo o protocolo `AAxxxxxx_PROTOCOLO.mmm` ([D16](../../docs/decisoes.md#d16-protocolo-junto-com-o-arquivo-da-raas)).
- No CAPS AD II: atendimento individual, em grupo, familiar e domiciliar, práticas corporais, acolhimento diurno, práticas expressivas e comunicativas, atenção às situações de crise, reabilitação psicossocial e promoção de contratualidade no território.

### Os 18 procedimentos do CAPS AD II

| Instrumento | Código | Procedimento |
|---|---|---|
| BPA-I | 0301080232 | Acolhimento inicial por CAPS |
| BPA-C | 0301080259 | Ações de articulação de redes intra e intersetoriais |
| BPA-C | 0301080267 | Fortalecimento do protagonismo de usuários de CAPS e seus familiares |
| BPA-C | 0301080305 | Matriciamento de equipes da Atenção Básica |
| BPA-C | 0301080313 | Ações de redução de danos |
| BPA-C | 0301080321 | Acompanhamento de Serviço Residencial Terapêutico por CAPS |
| BPA-C | 0301080330 | Apoio a Serviço Residencial de caráter transitório por CAPS |
| BPA-C | 0301080399 | Matriciamento de equipes da urgência e emergência e dos serviços hospitalares |
| RAAS | 0301080208 | Atendimento individual em CAPS |
| RAAS | 0301080216 | Atendimento em grupo em CAPS |
| RAAS | 0301080224 | Atendimento familiar em CAPS |
| RAAS | 0301080240 | Atendimento domiciliar em CAPS |
| RAAS | 0301080275 | Práticas corporais em CAPS |
| RAAS | 0301080194 | Acolhimento diurno em CAPS |
| RAAS | 0301080283 | Práticas expressivas e comunicativas |
| RAAS | 0301080291 | Atenção às situações de crise |
| RAAS | 0301080348 | Ações de reabilitação psicossocial |
| RAAS | 0301080356 | Promoção de contratualidade no território |

Ficaram de fora, por serem de CAPS III, o terceiro turno (`0301080038`) e o acolhimento noturno (`0301080020`) ([D50](../../docs/decisoes.md#d50-foco-inicial-no-caps-ad-ii)). A lista completa de procedimentos de saúde mental, gerada do SIGTAP, está em [procedimentos_caps.md](../../docs/especificacao/procedimentos_caps.md).

## Os instrumentos que ainda faltam

### RAAS-AD: atenção domiciliar

A outra modalidade da RAAS, usada pelos serviços de atenção domiciliar. Por compartilhar a estrutura geral da RAAS, é candidata natural a uma extensão. Antes, é preciso o layout oficial atual e saber onde o PEC registra o atendimento domiciliar.

### APAC: Autorização de Procedimentos Ambulatoriais

Instrumento do SIA para procedimentos de alta complexidade e custo. Depende de uma **autorização** emitida pelo gestor, com número próprio. O PEC, até onde este projeto verificou, não guarda número de autorização: no CAPS, a ação que exige autorização já é bloqueada por isso ([D13](../../docs/decisoes.md#d13-autorização-da-raas-em-branco-no-caps)).

### AIH: Autorização de Internação Hospitalar

Instrumento do SIH, capturado pelo SISAIH01. Exige os dados da internação e um número de AIH emitido pelo gestor. Saber se o PEC instalado registra o que a AIH exige é a primeira pergunta da [fase 5 do Roadmap](../1_projeto/roadmap.md#fase-5-sih-a-aih).

## Leia também

- [Layouts dos arquivos](../5_tecnico/layouts.md)
- [Regras de negócio](../5_tecnico/regras_de_negocio.md)
- [Como estender o sistema](../5_tecnico/como_estender.md)

<!-- navegação: gerada por tools/gera_navegacao_wiki.py a partir de _Sidebar.md; não edite à mão -->

---

[← Sistemas de informação do SUS](sistemas_de_informacao.md) · [Início](../README.md) · [Índice](../_Sidebar.md) · [O PEC e-SUS APS →](pec_esus_aps.md)

<sub>Wiki do PEC → BPA e RAAS · sem dados de pacientes (LGPD) · em caso de divergência, valem os documentos de docs/</sub>
<!-- fim da navegação -->
