# Análise estrutural de `referencia_real/` e divergências dos layouts

Somente estrutura: nenhum conteúdo de linha foi exibido ou gravado aqui. Reprodução: `python tools/analisa_referencia.py`.

## Arquivos

29 arquivos: 14 de produção (5 RAAS, 9 BPA) e 15 outros (`.PRN`, `.xps`, `.txt` e 2 relatórios `.FEV`), que não foram abertos além de tamanho e contagem de CR+LF.

- Nomes seguem o padrão, e os 6 dígitos batem com os 6 primeiros de um CNES do arquivo (14/14). A extensão bate com o mês da competência (14/14).
- 4 arquivos têm **2 CNES** no mesmo arquivo: `AA750139.FEV`, `AA365187.JAN`, `AA365187.FEV`, `PA075381.JAN`.
- `AA750139.FEV` e as duas cópias de `AA365187.FEV` são **idênticos byte a byte**. Na prática há 3 conteúdos RAAS distintos.

## Estrutura

| Linha | Comprimento real sem CR+LF | Comprimento atual sem CR+LF | Diferença | O que mudou |
|---|--:|--:|--:|---|
| BPA 01 | 126 | 130 | +4 | `cbc_versao` passou de 6 para 10 posições |
| BPA 02 | 48 | 48 | 0 | Nada |
| BPA 03 | 338 | 351 | +13 | CPF, situação de rua, sem CPF |
| RAAS 01 | 144 | 157 | +13 | Só o fim da linha descrito com 15 posições (D1) |
| RAAS 15 | 395 | 407 | +12 | CPF (392–402), sem CPF (403); filler deslocado |
| RAAS 16 | 99 | 110 | +11 | CPF (96–106); filler deslocado |

Todas as linhas de cada tipo têm comprimento uniforme nos 14 arquivos. Terminador CR+LF em todas, com arquivo terminando em CR+LF, sem `\x1A` e sem CR ou LF soltos.

**Encoding:** todos os bytes são ASCII, exceto os 4 bytes do filler antigo das linhas 15 e 16 (D10). Nomes e endereços já vinham sem acento. A saída pode ser ASCII em maiúsculas.

### Ordem e contagens

- BPA: cabeçalho, depois linhas `02` ou `03`. Nenhum arquivo real mistura os dois tipos.
- RAAS: cada `15` é seguida das suas `16`. `ras_total_acoes` bate em todas as folhas, sem `16` órfã, e CNS + data inicial da `16` sempre iguais às da `15`.
- `cbc-lin` no BPA é **linhas de dados + 1**, contando o cabeçalho (9/9). Na RAAS é a quantidade de linhas `15` (5/5).
- BPA-I: a folha é por profissional. Dentro de (CNS, CBO, folha) não há sequência repetida, e o maior `seq` observado foi 64, dentro de [01..99]. `cbc-flh` é a quantidade de **números de folha distintos** no arquivo (os 4 arquivos com folhas conferidas batem; 2 deles têm numeração não contígua).

### Campo de controle

| Sistema | Resultado |
|---|---|
| BPA | Recalculado bate em **9/9** arquivos |
| RAAS | Bate em **1 de 3** conteúdos distintos (fevereiro); falha nos dois de janeiro |

A validação da RAAS é fraca: no arquivo de fevereiro cada `15` tem exatamente uma `16`, então ele não distingue como as ações múltiplas entram na soma. Para janeiro, testei sem sucesso: fórmula do PDF, só linhas 16, só CNS, só CNES, CNES+CNS por linha 16, ignorando quantidade zero, só a primeira ação, sem duplicadas e acumulador em ponto flutuante.

### Qualidade dos dados antigos

- 18 linhas `16` com quantidade zero; o layout atual exige quantidade.
- 8 datas `ras_dtiinval` e 2 `ras_dtexec` com brancos no meio, no formato `99  9999`.
- CBOs com letra (`9999A9`) em 12 linhas `16`: o validador deve aceitar alfanumérico.

## Divergências e decisões pendentes

| # | Tema | PDF ou prompt | Observado | Efeito |
|---|---|---|---|---|
| D1 | Fim do cabeçalho RAAS | PDF: `cbc-fim` 145–159, 15 posições | Real termina em 144 + CR+LF. Protótipo preenche brancos até 157 + CR+LF | **Decidir no teste de importação RAAS3** |
| D2 | Tabela do prompt | Lista BPA 02 como mudança | Layout igual, ver tabela acima | Nenhum |
| D3 | Vigência BPA | Prompt: rua e sem CPF a partir de 07/2026 | PDF: rua a partir de **12/2024**; sem CPF, 07/2026 | Regra por competência |
| D4 | `ras_dtobitoalta` | Descrito como "AAMMDD" | Campo tem 8 posições; todas em branco nos reais | Assumir AAAAMMDD, confirmar no RAAS3 |
| D5 | `cbc-lin` BPA | "Número de linhas gravadas" | Inclui o cabeçalho | Seguir o real, confirmar no BPA-Mag |
| D6 | Folha BPA-I | Só domínio de número | Folha por profissional | Regra na Etapa 4 |
| D7 | `cbc-dst-in` RAAS | Texto sugere "M" | Reais com E; BPA com M e E | Config por unidade (FMS) |
| D8 | Filler do cabeçalho RAAS | Preencher com zero | Reais com brancos | Seguir o PDF atual |
| D9 | `ras_org` na linha 16 | Obrigatório, RAS ou EXT | Reais em branco; na `15`, RAS | **Decisão sua:** RAS ou EXT |
| D10 | Filler das linhas 15/16 | "Deve conter brancos" | Reais com 4 bytes não ASCII | Seguir o PDF atual |
| D11 | `ras_autorizacao` | Obrigatório | Em branco nas 128 linhas | **Perguntar à FMS** |
| D12 | `prd_ine` | Marcado "X" | Em branco nas 1.137 linhas | **Perguntar à FMS** (CAPS tem INE?) |
| D13 | CNS ou CPF ausente | RAAS: zeros. BPA: default brancos | Reais sempre com CNS | Regras separadas |
| D14 | IBGE | RAAS 7 posições, BPA 6 | Real RAAS: 6 dígitos + branco, aceito pelo PDF | Truncar ou completar conforme o layout |
| D15 | Protótipo | Rejeita quantidade 0 | Reais têm 18 | Manter erro bloqueante, salvo decisão sua |
| D16 | Nomes dos PDFs | Prompt: `docs/layout_bpa.pdf` etc. | `Layout_Exportacao_BPA.pdf`, `Layout_Exportacao_RAAS.pdf`, `Raas_leia-me.pdf` | Usados os nomes reais |

As posições do `gerar_raas.py` conferem com o PDF nas linhas 01, 15 e 16.
