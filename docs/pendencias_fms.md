# Pendências para a FMS

Enquanto não houver resposta, o sistema **não preenche valor por conta própria**. Campo obrigatório sem dado é erro bloqueante.

Perguntas a levar à FMS. A decisão em vigor de cada item está em [decisoes.md](decisoes.md); o resultado dos testes de importação, em [teste_importacao.md](operacao/teste_importacao.md). Item resolvido fica marcado aqui, sem ser apagado.

## Respostas necessárias

### 1. Autorização (`ras_autorizacao`, RAAS linha 15, posições 306–318)

O layout marca como obrigatório, mas o campo está em branco nas 128 linhas dos arquivos reais de 2020/2021, e o PEC não tem coluna equivalente.

**Regra definida pelo responsável:** CAPS não emite autorização, então o campo fica em branco. Só exige número o procedimento com o atributo 036 no SIGTAP.

**A confirmar:** se o RAAS3 atual aceita o campo em branco.

Evidência a favor de não exigir sempre: o manual do RAAS diz que o número é obrigatório "somente para algumas ações", as que têm o atributo 036 no SIGTAP. Na tabela de 11/2026, são 4 dos 26 procedimentos RAAS-PSI: 0301080046, 0301080364, 0301080372 e 0301080380.

Esses 4 são residência terapêutica, comunidade terapêutica e unidades de acolhimento, que não são serviços de CAPS.

Hoje: em branco, com `ras_autorizacao` não obrigatório em `layout_overrides` da unidade. Ação com atributo 036 é erro bloqueante (`AUTORIZACAO_OBRIGATORIA`), porque o PEC não guarda o número.

### 2. INE (`prd_ine`, BPA-I, posições 329–338)

O layout marca como obrigatório, mas está em branco nas 1.137 linhas dos arquivos reais.

**Regra definida pelo responsável:** obrigatório só na Atenção Primária (eSF, eAP, eSB, Consultório na Rua, eMulti). Fora dela (CAPS, CEO, policlínica, hospital), fica em branco.

**A confirmar:** se o BPA-Mag aceita o arquivo sem INE.

Evidência: o manual do BPA diz que a equipe "será preenchida somente se a ação foi realizada no contexto de uma equipe". O próprio PDF do layout, apesar do X, descreve o campo com "quando preenchido".

Hoje: `bpa.preenche_ine`, por unidade. Com `false` (CAPS), o campo sai em branco e não é exigido. Com `true` (Atenção Primária), usa `tb_dim_equipe.nu_ine` e bloqueia a linha sem ele.

### 3. Arquivos RAAS de janeiro/2021

`AA750139.JAN` e `AA365187.JAN` têm campo de controle que não bate com a fórmula do PDF nem com as variantes testadas. O de fevereiro/2021 confere, mas tem só uma ação por paciente, então não valida a soma com várias ações.

**Pergunta:** esses arquivos foram aceitos pelo SIA? Foram editados ou combinados depois de gerados? A FMS tem um arquivo RAAS aceito com várias ações por paciente para conferência?

## Confirmações de decisões já tomadas

| # | Decisão atual | O que confirmar |
|--:|---|---|
| 4 | Origem `EXT` na RAAS linha 16, em configuração por unidade (decisão do responsável) | Se o SIA aceita `EXT` |
| 5 | Origem `EXT` também na RAAS linha 15 e no BPA, por coerência | Reais usam `RAS` na linha 15 e `BPA` no BPA |
| 6 | ~~Cabeçalho RAAS com 159 posições, como no PDF~~ | **Resolvido em 16/11/2026:** 146 posições, como gravam o RAAS 02.35 e o RAAS3 03.00; aceito na importação de teste (D10) |
| 7 | `ras_dtobitoalta` como AAAAMMDD | PDF escreve "AAMMDD", mas o campo tem 8 posições |
| 7a | Origem `01` (demanda espontânea) para todos os pacientes (decisão do responsável) | Se a FMS aceita: o PEC não permite informar 02 a 06 |
| 7c | Destino permanência (00) para todos, mesmo com alta ou encaminhamento; só o óbito muda (decisão do responsável) | Se a FMS aceita |
| 7b | Motivo de saída por destino: permanência 21, outro CAPS 31, alta 18, óbito 41 (Portarias 719/2007 e 384/2010) | Se esses códigos servem. O PEC não diz o motivo da alta nem quem emitiu a declaração de óbito |

## Definições necessárias para as Etapas 3 e 4

| # | Tema | O que definir |
|--:|---|---|
| 8 | BPA-C ou BPA-I | O SIGTAP define por procedimento. Nos que aceitam os dois (01 e 02), vale um só instrumento por procedimento na competência; padrão BPA-I. Confirmar se a FMS padroniza algum em BPA-C. Atividade sem participantes identificados não entra no BPA-I e gera aviso |
| 8a | Procedimentos do CAPS AD II | Lista inicial, com 18 procedimentos, em `procedimentos_permitidos` de `config/caps_ad.yml`. Confirmar com a FMS. Terceiro turno e acolhimento noturno ficam de fora, por serem de CAPS III |
| 9 | Classificação do serviço 115 | O SIGTAP informa. A RAAS usa 002 quando há opção; confirmar que o CAPS a tem no CNES |
| 10 | Caráter do atendimento no BPA-I (`prd-caten`) | O manual exige e o PEC não tem. Configurado como `01` (eletivo) para todos: confirmar |
| 10a | Contagem no BPA-C | Regra adotada, do guia de Porto Alegre: ação institucional conta 1 por atividade; matriciamento, 1 por usuário. Confirmar se a FMS segue a mesma |
| 10b | BPA-C e BPA-I no mesmo arquivo | Arquivos reais nunca misturam os dois. O layout permite. Testar no BPA-Mag, inclusive o total de folhas do cabeçalho |
| 11 | Destino do arquivo | Resolvido em 16/11/2026: FUNDACAO MUNICIPAL DE SAUDE, indicador M, como nas remessas reais de 10/2026 do BPA-Mag e do RAAS |
| 12 | Nacionalidade | Resolvido pelo responsável: brasileira (`10`, com zero à esquerda para completar 3 posições: `010`) para todos. Paciente estrangeiro também sai como brasileiro |
| 13 | Regras para dados da RAAS sem coluna no PEC | A unidade não fará digitação por paciente, exceto CNS ou CPF de quem não tem nenhum dos dois no PEC. Aprovar as regras marcadas como REGRA em [mapeamento_raas.md](especificacao/mapeamento_raas.md): início da validade, motivo de saída, origem, destino, drogas por CID, cobertura de ESF. Sem fonte no PEC: destino 02 |
| 14 | Local da ação | No CAPS AD, sempre C (CAPS), decisão do responsável, inclusive em atendimento domiciliar e promoção de contratualidade no território. Confirmar se a FMS aceita |
| 15 | CID principal | Na RAAS, o mais recente da competência entre os aceitos pelo SIGTAP para os procedimentos do paciente. Sem CID no mês (quem foi só a grupos, por exemplo), o mais recente do paciente na unidade, com aviso no relatório. Confirmar se a FMS adota outra regra |
| 17 | Procedimento com código CDS | Se há conversão oficial para SIGTAP |
| 18 | CPF como identificador | CPF válido tem prioridade sobre o CNS, decisão do responsável. O PDF da RAAS soma o CNS no campo de controle: paciente identificado por CPF soma 0 nessa parcela. Aceito na importação de teste do RAAS3 em 16/11/2026 (D19); falta a FMS confirmar que aceita CPF sem CNS |
