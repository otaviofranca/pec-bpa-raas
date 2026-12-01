# Procedimentos de saúde mental e instrumento de envio

Gerado por `tools/gera_doc_procedimentos.py` a partir do SIGTAP de 202611. Não edite à mão.

Fonte oficial: FTP do DATASUS. Com `sigtap_automatico: true` na unidade, a tabela se atualiza a cada execução; sem isso, rode `python -m pec_bpa_raas sigtap` todo mês.

## Como o sistema decide

Tudo parte do que foi registrado no PEC. O profissional registra o procedimento, e o sistema decide o destino:

1. Lê as ações da competência no PEC, filtradas pelo CNES da unidade.
2. Consulta o SIGTAP para saber o instrumento de cada procedimento.
3. Envia para RAAS (`python -m pec_bpa_raas raas`), BPA-C ou BPA-I (`python -m pec_bpa_raas bpa`).

| Situação no SIGTAP | Destino |
|---|---|
| Instrumento 09 | RAAS |
| Só 01 | BPA-C |
| Só 02 | BPA-I |
| 01 e 02 | Um só por competência: `bpa.instrumento_quando_ambos`, ou `bpa.instrumento_por_procedimento` para cada código |

Procedimento sem código SIGTAP vai ao relatório como aviso e não entra em nenhum arquivo.

### Quantidade no BPA-C

| Caso | Contagem |
|---|---|
| Só BPA-C, registrado como atividade coletiva | 1 por atividade, porque é uma ação do serviço |
| Matriciamento (`bpa.contagem_por_usuario`) | 1 por usuário |
| Aceita BPA-C e BPA-I, ou atendimento individual | 1 por paciente ou atendimento |

Em BPA-I, atividade coletiva sem participantes identificados não entra no arquivo e gera o aviso `ATIVIDADE_SEM_PARTICIPANTE`. Para não perder a produção, registre os participantes no PEC.

A regra por ação e a exceção do matriciamento vêm do guia de saúde mental da SMS de Porto Alegre (2024), não de norma nacional. Confirmar com a FMS.

### Para outra unidade

Basta criar `config/<unidade>.yml` com CNES, CNPJ e destino e ajustar as preferências. O código e as consultas são os mesmos.

## Procedimentos

Lista: serviço 115 (atenção psicossocial) ou grupo 03.01.08.

### RAAS (16)

| Código | Procedimento | Instrumentos | Serviço/class. | Atributos |
|---|---|---|---|---|
| 0301080020 | Acolhimento Noturno De Paciente Em Centro De Atenção Psicossocial | RAAS | 115/002 |  |
| 0301080038 | Acolhimento Em Terceiro Turno De Paciente Em Centro De Atenção Psicossocial | RAAS | 115/002 |  |
| 0301080046 | Acompanhamento De Paciente Em Saude Mental (Residencia Terapeutica) | RAAS | 115/001, 115/004, 115/005 | exige autorização; exige serviço |
| 0301080194 | Acolhimento Diurno De Paciente Em Centro De Atenção Psicossocial | RAAS | 115/002 |  |
| 0301080208 | Atendimento Individual De Paciente Em Centro De Atenção Psicossocial | RAAS | 115/002 |  |
| 0301080216 | Atendimento Em Grupo De Paciente Em Centro De Atenção Psicossocial | RAAS | 115/002 |  |
| 0301080224 | Atendimento Familiar Em Centro De Atenção Psicossocial | RAAS | 115/002 |  |
| 0301080240 | Atendimento Domiciliar Para Pacientes De Centro De Atenção Psicossocial E/Ou Familiares | RAAS | 115/002 |  |
| 0301080275 | Práticas Corporais Em Centro De Atenção Psicossocial | RAAS | 115/002 |  |
| 0301080283 | Práticas Expressivas E Comunicativas | RAAS | 115/002 |  |
| 0301080291 | Atenção Às Situações De Crise | RAAS | 115/002 |  |
| 0301080348 | Ações De Reabilitação Psicossocial | RAAS | 115/002, 115/011 |  |
| 0301080356 | Promoção De Contratualidade No Território | RAAS | 115/002, 115/011 |  |
| 0301080364 | Acompanhamento De Pessoas Com Necessidades Decorrentes Do Uso De Álcool, Crack E Outras Drogas Em Serviço Residencial De Caráter Transitório (Comunidades Terapêuticas). | RAAS | 115/008 | exige autorização |
| 0301080372 | Acompanhamento De Pessoas Adultas Com Sofrimento Ou Transtornos Mentais Decorrentes Do Uso De Crack, Álcool E Outras Drogas-Unidade De Acolhimento Adulto (Uaa). | RAAS | 115/006 | exige autorização |
| 0301080380 | Acompanhamento Da População Infanto-Juvenil Com Sofrimento Ou Transtornos Mentais Decorrentes Do Uso De Crack, Álcool E Outras Drogas-Unidade De Acolhimento Infanto-Juvenil (Uai). | RAAS | 115/007 | exige autorização |

### BPA-C e BPA-I (9)

| Código | Procedimento | Instrumentos | Serviço/class. | Atributos |
|---|---|---|---|---|
| 0101050208 | Acolhimento Inicial Por Centro De Convivência. | BPA-C, BPA-I | 115/011 |  |
| 0211100013 | Aplicação De Teste P/ Psicodiagnóstico | BPA-C, BPA-I | 115/002, 135/001, 135/002, 135/003 … | exige CPF/CNS |
| 0301080011 | Abordagem Cognitiva Comportamental Do Fumante (Por Atendimento / Paciente) | BPA-C, BPA-I | 119/001 | exige CPF/CNS |
| 0301080143 | Atendimento Em Oficina Terapeutica I - Saude Mental | BPA-C, BPA-I |  |  |
| 0301080151 | Atendimento Em Oficina Terapeutica Ii - Saude Mental | BPA-C, BPA-I |  |  |
| 0301080160 | Atendimento Em Psicoterapia De Grupo | BPA-C, BPA-I | 115/002, 135/001, 135/002, 135/003 … |  |
| 0301080178 | Atendimento Individual Em Psicoterapia | BPA-C, BPA-I | 115/002 |  |
| 0301080313 | Ações De Redução De Danos | BPA-C, BPA-I | 115/002, 115/011 |  |
| 0301080321 | Acompanhamento De Serviço Residencial Terapêutico Por Centro De Atenção Psicossocial | BPA-C, BPA-I | 115/002 |  |

### BPA-C (18)

| Código | Procedimento | Instrumentos | Serviço/class. | Atributos |
|---|---|---|---|---|
| 0101050186 | Atividades De Produção De Arte, Cultura, Memória Coletiva E Geração De Renda. | BPA-C | 115/011 |  |
| 0101050194 | Atividades Coletivas De Integração Com A Comunidade, Cidade E Território | BPA-C | 115/011 |  |
| 0101050216 | Fortalecimento Do Protagonismo De Usuários E Seus Familiares | BPA-C | 115/011 |  |
| 0101050224 | Práticas Expressivas E Comunicativas Em Ceco | BPA-C | 115/011 |  |
| 0101050232 | Atividades De Valorização Da Cultura Tradicional, Popular E Diversidade Étnico-Racial. | BPA-C | 115/011 |  |
| 0101050240 | Atividades De Comunicação, Arte E Expressão Urbana Como Protagonismo De Adolescentes E Jovens. | BPA-C | 115/011 |  |
| 0101050259 | Atividades Voltadas À Convivência Intergeracional | BPA-C | 115/011 |  |
| 0101050267 | Ações Para Ampliação Do Acesso Das Crianças E Dos Adolescentes Em Atividades De Convivência, Arte, Cultura E Lazer | BPA-C | 115/011 |  |
| 0301080259 | Ações De Articulação De Redes Intra E Intersetoriais | BPA-C | 115/002, 115/011 |  |
| 0301080267 | Fortalecimento Do Protagonismo De Usuários De Centro De Atenção Psicossocial E Seus Familiares | BPA-C | 115/002 |  |
| 0301080305 | Matriciamento De Equipes Da Atenção Básica | BPA-C | 115/002 |  |
| 0301080330 | Apoio À Serviço Residencial De Caráter Transitório Por Centro De Atenção Psicossocial | BPA-C | 115/002 |  |
| 0301080399 | Matriciamento De Equipes Dos Pontos De Atenção Da Urgência E Emergência, E Dos Serviços Hospitalares De Referência Para Atenção A Pessoas Com Sofrimento Ou Transtornos Mentais E Com Necessidades De Saúde Decorrente Do Uso De Alcool, Crack E Outras D | BPA-C | 115/002 |  |
| 0301080402 | Apoio Matricial Em Saúde Do Trabalhador Na Atenção Primária À Saúde | BPA-C | 108/001, 108/003 |  |
| 0301080410 | Apoio Matricial Em Saúde Do Trabalhador Na Atenção Especializada, Urgência E Emergência | BPA-C | 108/001, 108/003 |  |
| 0301080429 | Apoio Matricial Em Vigilância À Saúde Do Trabalhador (Visat) Para Outros Componentes Da Vigilância Em Saúde | BPA-C | 108/001, 108/003 |  |
| 0301080453 | Matriciamento Da Rede De Atenção À Saúde Para Pessoa Com Transtorno Mental Em Conflito Com A Lei | BPA-C | 115/010 |  |
| 0301080461 | Ações De Articulação De Redes Intra E Intersetoriais Para As Pessoas Com Problemas De Saúde Mental Em Conflito Com A Lei | BPA-C | 115/010 |  |

### BPA-I (4)

| Código | Procedimento | Instrumentos | Serviço/class. | Atributos |
|---|---|---|---|---|
| 0301070040 | Acompanhamento Neuropsicológico De Paciente Em Reabilitação | BPA-I | 115/002, 135/001, 135/002, 135/003 … | exige CPF/CNS |
| 0301080232 | Acolhimento Inicial Por Centro De Atenção Psicossocial | BPA-I | 115/002 |  |
| 0301080437 | Acolhimento De Pessoas Com Problemas De Saúde Mental Em Conflito Com A Lei | BPA-I | 115/010 |  |
| 0301080445 | Avaliação E Acompanhamento De Medidas Terapêuticas Para Pessoas Com Problemas De Saúde Mental Em Conflito Com A Lei | BPA-I | 115/010 |  |
