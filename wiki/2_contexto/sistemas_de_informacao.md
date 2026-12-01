# Sistemas de informação do SUS

O SUS registra o cuidado, os estabelecimentos, os procedimentos e a produção em sistemas diferentes, a maioria mantida pelo **DATASUS**, o departamento de informática do SUS. Esta página apresenta os que importam para o projeto. Os detalhes de cada instrumento estão em [Instrumentos de registro da produção](instrumentos_de_registro.md).

## Visão de conjunto

```mermaid
flowchart LR
    subgraph Unidade["Na unidade de saúde"]
        PEC["PEC e-SUS APS<br>prontuário"]
        SIS["PEC → BPA e RAAS<br>(este projeto)"]
        CAP["Programas de captação<br>BPA-Mag, RAAS3"]
    end
    subgraph Referencias["Tabelas e cadastros nacionais"]
        SIGTAP["SIGTAP<br>procedimentos"]
        CNES["CNES<br>estabelecimentos e profissionais"]
        BDSIA["BDSIA<br>kit do SIA"]
    end
    subgraph Gestor["No gestor e no Ministério"]
        SIA["SIA/SUS<br>produção ambulatorial"]
        SIH["SIH/SUS<br>internações"]
        SISAB["SISAB<br>Atenção Primária"]
    end
    PEC --> SIS
    SIGTAP --> SIS
    CNES --> SIS
    BDSIA --> SIS
    SIS -->|arquivos AA e PA| CAP
    CAP -->|entrega à FMS| SIA
    PEC -.->|envio do e-SUS APS| SISAB
```

## Os sistemas

| Sistema | O que é | Relação com o projeto |
|---|---|---|
| **PEC e-SUS APS** | Prontuário Eletrônico do Cidadão, parte da estratégia e-SUS APS do Ministério da Saúde, com banco PostgreSQL | **Fonte dos dados.** O sistema lê o banco, só para leitura ([O PEC e-SUS APS](pec_esus_aps.md)) |
| **SIA/SUS** | Sistema de Informações Ambulatoriais: processa a produção ambulatorial informada em BPA, APAC e RAAS | **Destino da produção.** Os arquivos gerados alimentam o SIA, por meio dos programas de captação e do gestor |
| **SIH/SUS** | Sistema de Informações Hospitalares: processa as internações informadas em AIH | Futuro ([Roadmap](../1_projeto/roadmap.md)) |
| **SISAB** | Sistema de Informação em Saúde para a Atenção Básica, que recebe os dados do e-SUS APS | Não usado: a produção que o projeto gera vai para o SIA |
| **CNES** | Cadastro Nacional de Estabelecimentos de Saúde: unidades, profissionais, ocupações (CBO) e serviços | **Conferência.** A base é baixada uma vez por mês, e profissional, CBO e serviço são cruzados com a produção, gerando avisos ([D71](../../docs/decisoes.md#d71-conferência-com-o-cnes)) |
| **SIGTAP** | Sistema de Gerenciamento da Tabela de Procedimentos, Medicamentos e OPM do SUS | **Referência.** Define o instrumento de cada procedimento e as compatibilidades (CID, CBO, sexo, idade, quantidade, serviço). Baixado a cada competência ([D51](../../docs/decisoes.md#d51-o-sigtap-é-a-referência), [D70](../../docs/decisoes.md#d70-sigtap-automático)) |
| **BDSIA** | Base de tabelas do SIA distribuída a cada competência, o "kit do SIA", importada nos programas de captação | **Versão no cabeçalho.** A RAAS informa a versão do BDSIA; sem versão publicada, a geração é bloqueada ([D17](../../docs/decisoes.md#d17-bdsia-automático-e-sem-contorno)) |
| **CNS** | Cartão Nacional de Saúde: número de 15 dígitos que identifica cidadãos e profissionais | **Identificação.** Usado quando o paciente não tem CPF válido ([D31](../../docs/decisoes.md#d31-identificação-do-paciente-cpf-primeiro)) e para o profissional |
| **RNDS** | Rede Nacional de Dados em Saúde, plataforma nacional de troca de informações clínicas | Contexto da [visão do prontuário único](../1_projeto/prontuario_unico.md); não há integração |

## Os programas de captação

São programas instalados no computador da unidade ou do gestor, que recebem a produção (por digitação ou por importação de arquivo), criticam os registros e exportam a remessa.

| Programa | Instrumento | Versão usada nos testes | Observações |
|---|---|---|---|
| **BPA-Mag** | BPA-C e BPA-I | 05.00 | Exige o kit do SIA da competência e a **consistência** antes de exportar: registro com crítica não é exportado |
| **RAAS3** | RAAS | 03.00 e 03.01 | Substituiu o RAAS 02.35. Grava cabeçalho de 146 posições, e não as 159 do PDF |
| **SISAIH01** | AIH | — | Captação das internações nos estabelecimentos; fora do escopo atual |

O projeto não substitui esses programas: gera o arquivo que eles importam. E segue uma regra: **não alterar o arquivo para contornar erro deles nem mexer na base deles** ([D07](../../docs/decisoes.md#d07-não-contornar-erro-dos-sistemas-oficiais)).

## Onde o sistema busca cada base

| Base | Origem | Onde fica | No Git? |
|---|---|---|---|
| SIGTAP | FTP do DATASUS, Tabela Unificada da competência | `dados/sigtap/AAAAMM.json` | Sim (dado público) |
| BDSIA | FTP do DATASUS, lista de versões do SIA | `dados/bdsia.json` | Sim (dado público) |
| CNES | FTP do DATASUS, base completa do mês (`BASE_DE_DADOS_CNES_AAAAMM.ZIP`) | `dados/cnes/` | **Não**: tem CNS de profissionais |

Endereços e funcionamento em [Integrações de terceiros](../6_api/integracoes.md). O projeto **não usa os endpoints internos do site do CNES**, só a base oficial publicada.

## Leia também

- [Instrumentos de registro da produção](instrumentos_de_registro.md)
- [Do atendimento ao faturamento](do_atendimento_ao_faturamento.md)
- [Glossário](../1_projeto/glossario.md)

<!-- navegação: gerada por tools/gera_navegacao_wiki.py a partir de _Sidebar.md; não edite à mão -->

---

[← 2. Contexto do SUS](README.md) · [Início](../README.md) · [Índice](../_Sidebar.md) · [Instrumentos de registro da produção →](instrumentos_de_registro.md)

<sub>Wiki do PEC → BPA e RAAS · sem dados de pacientes (LGPD) · em caso de divergência, valem os documentos de docs/</sub>
<!-- fim da navegação -->
