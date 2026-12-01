# Glossário

Termos do SUS, do PEC e do próprio projeto, em ordem alfabética. Onde o termo tem uma decisão ou um documento próprio, o link leva até ele.

## A

**Acolhimento inicial por CAPS.** Procedimento `0301080232`, o único da lista do CAPS AD II que vai no BPA-I.

**AIH (Autorização de Internação Hospitalar).** Instrumento do SIH que registra as internações. Ainda não é gerado pelo sistema ([Roadmap](roadmap.md)).

**Anteriores (pasta).** `saida/<unidade>/<competência>/anteriores/<data-hora>/`. Para onde vai o arquivo de uma geração anterior quando a geração nova é bloqueada, para não ser enviado por engano ([D09](../../docs/decisoes.md#d09-geração-bloqueada-tira-da-pasta-o-arquivo-da-geração-anterior)).

**APAC (Autorização de Procedimentos Ambulatoriais).** Instrumento do SIA para procedimentos ambulatoriais de alta complexidade e custo, que exigem autorização. Ainda não é gerado pelo sistema.

**Atividade coletiva.** Ficha do PEC para ações em grupo. Uma linha por participante vira produção; atividade sem participantes identificados não entra no BPA-I.

**Atributo 036.** Atributo do SIGTAP que, segundo o manual do RAAS, indica as ações que exigem número de autorização. No CAPS AD II, uma ação com esse atributo é erro bloqueante, porque o PEC não guarda o número ([D13](../../docs/decisoes.md#d13-autorização-da-raas-em-branco-no-caps)).

**Aviso.** Ocorrência do relatório que não impede a geração, mas pede atenção. O contrário de erro bloqueante.

## B

**Banco simulado.** PostgreSQL de teste com o esquema inferido do mapa do PEC (`esus-mapeamento-sql`) e **dados 100% fictícios**. Prova que as consultas funcionam com o esquema do mapa, não que o PEC real seja igual ([D03](../../docs/decisoes.md#d03-banco-simulado-enquanto-o-pec-real-não-está-acessível)).

**BDSIA.** A base de tabelas do SIA distribuída pelo DATASUS a cada competência, também chamada de **kit do SIA**. A versão (por exemplo, `202610A`) vai no cabeçalho da RAAS; sem versão publicada para a competência, a RAAS é bloqueada ([D17](../../docs/decisoes.md#d17-bdsia-automático-e-sem-contorno)).

**BPA (Boletim de Produção Ambulatorial).** Instrumento do SIA, nas formas consolidada (BPA-C) e individualizada (BPA-I). Arquivo `PAxxxxxx.mmm`.

**BPA-C.** BPA consolidado: quantidades por procedimento, CBO e idade, sem identificar o paciente. Linha `02` do arquivo.

**BPA-I.** BPA individualizado: uma linha por ação, com o paciente identificado por CPF ou CNS. Linha `03` do arquivo.

**BPA-Mag.** Programa do DATASUS que captura o BPA. O sistema gera arquivos para a versão 05.00.

## C

**Campo de controle.** Número de verificação gravado no cabeçalho: soma dos códigos de procedimento e das quantidades, resto da divisão por 1111, mais 1111. Na RAAS, soma também o CNES e o CNS das linhas de paciente ([Layouts](../5_tecnico/layouts.md)).

**CAPS (Centro de Atenção Psicossocial).** Serviço especializado de saúde mental do SUS. **CAPS AD** atende pessoas com necessidades decorrentes do uso de álcool e outras drogas; o **CAPS AD II Dr. Clidenor**, de Teresina, CNES 3788032, é a unidade inicial do projeto.

**Caráter do atendimento.** Campo dos layouts que o PEC não registra. Configurado como `01` (eletivo), como gravam os programas oficiais.

**CBO (Classificação Brasileira de Ocupações).** Código da ocupação do profissional que executou a ação. O SIGTAP diz quais CBOs podem executar cada procedimento.

**CDS (Coleta de Dados Simplificada).** Sistema de fichas do e-SUS APS. Procedimento com código CDS, e não SIGTAP, não entra nos arquivos (aviso `PROCEDIMENTO_NAO_SIGTAP`).

**CID-10.** Classificação Internacional de Doenças, 10ª revisão. A RAAS exige um CID principal compatível com os procedimentos do paciente ([D33](../../docs/decisoes.md#d33-cid-principal-da-raas)).

**CNES (Cadastro Nacional de Estabelecimentos de Saúde).** Cadastro oficial de unidades, profissionais e serviços. O número de 7 dígitos identifica a unidade; os 6 primeiros dão nome aos arquivos.

**CNS (Cartão Nacional de Saúde).** Número de 15 dígitos que identifica o cidadão e o profissional no SUS, com dígito verificador.

**co_dim_tempo.** Coluna das tabelas de fatos do PEC que guarda a data como inteiro `AAAAMMDD`.

**Competência.** O mês da produção, no formato `AAAAMM` (por exemplo, `202610` para outubro de 2026).

**Consistência.** Rotina do BPA-Mag que critica os registros antes de exportar. É obrigatória, e registro com crítica não é exportado.

**CPF.** Cadastro de Pessoas Físicas, 11 dígitos. Identificador preferencial do paciente no projeto ([D31](../../docs/decisoes.md#d31-identificação-do-paciente-cpf-primeiro)).

**CR+LF.** Fim de linha usado nos arquivos de exportação (caracteres 13 e 10).

## D

**DATASUS.** O departamento de informática do SUS, que publica os layouts, o SIGTAP, o BDSIA, a base do CNES e os programas de captação.

**Destino (cabeçalho).** Órgão que recebe o arquivo: no CAPS AD II, FUNDACAO MUNICIPAL DE SAUDE, indicador `M` (municipal) ([D11](../../docs/decisoes.md#d11-destino-e-órgão-como-nas-remessas-reais)).

**Destino do paciente (RAAS).** Situação do paciente no fim da competência: permanência (`00`), outro CAPS (`01`), Atenção Básica (`02`), alta (`03`) ou óbito (`04`). Hoje, permanência para todos, salvo óbito ([D38](../../docs/decisoes.md#d38-destino-permanência-para-todos)).

**DW (data warehouse).** O armazém de dados do PEC, com tabelas de dimensões (`tb_dim_*`) e fatos (`tb_fat_*`), carregado numa carga noturna. É de onde o sistema lê.

## E

**e-SUS APS.** Estratégia do Ministério da Saúde para a informação da Atenção Primária. Inclui o PEC e a CDS.

**Erro bloqueante.** Ocorrência do relatório que impede a gravação do arquivo. Com qualquer um, nada é gerado.

**ESF (Estratégia Saúde da Família).** A RAAS informa se o paciente é coberto por uma equipe de ESF, pelo vínculo do cidadão com equipe no PEC.

**esus-mapeamento-sql.** Repositório externo, com Git próprio, que mapeia o esquema do banco do PEC. Ponto de partida das consultas, não verdade absoluta.

**EXT.** Valor do campo de origem do registro para arquivo gerado por sistema externo, adotado no BPA e na RAAS, a confirmar com a FMS ([D12](../../docs/decisoes.md#d12-origem-ext-e-versão-própria-no-cabeçalho)).

## F

**FAI (Ficha de Atendimento Individual).** Ficha do PEC para consultas e atendimentos individuais. Uma das fontes das ações.

**Ficha de procedimentos.** Ficha do PEC para procedimentos avulsos. Outra fonte das ações.

**FMS (Fundação Municipal de Saúde).** Gestora municipal da saúde em Teresina, que recebe a produção das unidades.

## G

**Glosa.** Recusa, pelo faturamento, de produção informada com erro. Um erro reprova o arquivo inteiro, e a produção do mês é gerada e enviada de novo ([Glosas](../4_uso/glosas.md)).

## I

**IBGE (código de município).** Código do município do paciente. A RAAS grava 6 dígitos e um espaço, sem o dígito verificador, como os programas oficiais.

**ID técnico.** Identificador interno usado no relatório no lugar de dados pessoais: `paciente:<co_cidadao>`, `acao:<ficha>:<id>`, `glosa:<sistema>`, `arquivo:<nome>`.

**INE (Identificador Nacional de Equipe).** Código da equipe. Preenchido no BPA-I só na Atenção Primária; em branco no CAPS ([D14](../../docs/decisoes.md#d14-ine-no-bpa-i-só-na-atenção-primária)).

**Instrumento de registro.** Forma oficial de informar a produção: BPA-C, BPA-I, RAAS, APAC, AIH. O SIGTAP diz qual instrumento cada procedimento usa ([Instrumentos de registro](../2_contexto/instrumentos_de_registro.md)).

## K

**Kit do SIA.** Ver BDSIA.

## L

**Layout.** Descrição oficial, posição a posição, de cada linha de um arquivo de exportação. Os PDFs estão em `docs/oficiais/` e são a fonte da verdade.

**layout_overrides.** Bloco da configuração da unidade que ajusta o layout ao que o programa oficial grava, sem alterar a especificação oficial.

**LGPD.** Lei Geral de Proteção de Dados (Lei 13.709/2018). Dados de saúde são dados pessoais sensíveis.

**Linha 01, 02 e 03 (BPA).** Cabeçalho, BPA-C e BPA-I.

**Linha 01, 15 e 16 (RAAS).** Cabeçalho, paciente e ação.

## M

**Matriciamento.** Apoio especializado do CAPS a outras equipes. No BPA-C, conta 1 por usuário ([D54](../../docs/decisoes.md#d54-contagem-no-bpa-c)).

**Motivo de saída.** Campo da RAAS deduzido do destino: permanência 21, outro CAPS 31, alta 18, óbito 41 ([D39](../../docs/decisoes.md#d39-motivo-de-saída-pelo-destino)).

## O

**Origem do paciente.** Como o paciente chegou ao CAPS. Sempre `01`, demanda espontânea, porque o PEC não permite informar as outras ([D34](../../docs/decisoes.md#d34-origem-do-paciente-demanda-espontânea)).

## P

**PEC (Prontuário Eletrônico do Cidadão).** O prontuário do e-SUS APS, em PostgreSQL. A fonte dos dados do sistema ([O PEC e-SUS APS](../2_contexto/pec_esus_aps.md)).

**Procedimentos permitidos.** Lista de códigos SIGTAP aceitos pela unidade. Fora dela, a ação vira aviso e não entra no arquivo. O CAPS AD II tem 18.

**Protocolo da RAAS.** `AAxxxxxx_PROTOCOLO.mmm`, relatório que acompanha o arquivo, no formato do RAAS3 ([D16](../../docs/decisoes.md#d16-protocolo-junto-com-o-arquivo-da-raas)).

## R

**RAAS (Registro das Ações Ambulatoriais de Saúde).** Instrumento do SIA nas modalidades psicossocial (**RAAS-PSI**, gerada pelo sistema) e atenção domiciliar (**RAAS-AD**, ainda não). Arquivo `AAxxxxxx.mmm`.

**RAAS3.** Programa do DATASUS que captura a RAAS. O sistema gera arquivos para a versão 03.01.

**Regra explícita.** Valor deduzido de outros dados do PEC quando não há coluna direta, sempre documentado e com decisão registrada. Status `REGRA` nos mapeamentos.

**RELEXP.PRN.** Controle de remessa que acompanha o BPA, no formato do BPA-Mag ([D15](../../docs/decisoes.md#d15-relexpprn-junto-com-o-arquivo-do-bpa)).

**Relatório de validação.** `relatorio_raas.txt` e `relatorio_bpa.txt`, uma ocorrência por linha, só com IDs técnicos ([Relatório de validação](../4_uso/relatorio_de_validacao.md)).

**RNDS (Rede Nacional de Dados em Saúde).** Plataforma nacional de troca de informações de saúde do Ministério da Saúde.

## S

**SIA/SUS (Sistema de Informações Ambulatoriais).** Processa a produção ambulatorial: BPA, APAC e RAAS.

**SIGTAP.** Sistema de Gerenciamento da Tabela de Procedimentos, Medicamentos e OPM do SUS. Para cada procedimento: instrumento, CIDs, CBOs, sexo, idade, quantidade máxima, serviço e atributos. É a referência do sistema ([D51](../../docs/decisoes.md#d51-o-sigtap-é-a-referência)).

**SIH/SUS (Sistema de Informações Hospitalares).** Processa as internações, pela AIH.

**SISAB.** Sistema de Informação em Saúde para a Atenção Básica, que recebe os dados do e-SUS APS.

**SISAIH01.** Programa de captação da AIH nos estabelecimentos.

**SRT (Serviço Residencial Terapêutico).** Moradia para pessoas egressas de internações longas. Tem procedimentos próprios, alguns acompanhados por CAPS.

## T

**tb_dim_\* e tb_fat_\*.** Tabelas de dimensões e de fatos do DW do PEC. Nas dimensões, o código 1 costuma significar "não informado".

## V

**Validar apenas.** Modo `--validar-apenas`, ou o botão "Buscar dados do PEC": confere tudo e grava o relatório, sem gerar arquivo nem mexer na pasta do mês.

## Leia também

- [Sistemas de informação do SUS](../2_contexto/sistemas_de_informacao.md)
- [Instrumentos de registro da produção](../2_contexto/instrumentos_de_registro.md)
- [Perguntas frequentes](../4_uso/faq.md)

<!-- navegação: gerada por tools/gera_navegacao_wiki.py a partir de _Sidebar.md; não edite à mão -->

---

[← Roadmap](roadmap.md) · [Início](../README.md) · [Índice](../_Sidebar.md) · [Lições aprendidas →](licoes_aprendidas.md)

<sub>Wiki do PEC → BPA e RAAS · sem dados de pacientes (LGPD) · em caso de divergência, valem os documentos de docs/</sub>
<!-- fim da navegação -->
