# Layout de exportação do BPA (atual)

Fonte: `docs/oficiais/Layout_Exportacao_BPA.pdf` (texto em `docs/oficiais/layout_bpa_extraido.txt`). Posições 1-based, inclusivas. A coluna Obr repete a marca "X" do PDF; o cabeçalho não tem marcas.

Arquivo: `PAxxxxxx.mmm`, terminador CR+LF. Tipos de linha: `01` cabeçalho, `02` BPA-C, `03` BPA-I.

## Linha 01: cabeçalho (132 posições com CR+LF)

| Seq | Campo | Obr | Tam | Ini | Fim | Formato | Default/Domínio | Preenchimento |
|--:|---|:-:|--:|--:|--:|---|---|---|
| 1 | cbc-hdr | | 2 | 1 | 2 | NUM | 01 | Indicador de linha do header |
| 2 | cbc-hdr | | 5 | 3 | 7 | ALFA | #BPA# | Início do cabeçalho |
| 3 | cbc-mvm | | 6 | 8 | 13 | NUM | Brancos | AAAAMM (ano e mês de processamento) |
| 4 | cbc-lin | | 6 | 14 | 19 | NUM | Zeros | Número de linhas gravadas; zeros à esquerda |
| 5 | cbc-flh | | 6 | 20 | 25 | NUM | Zeros | Quantidade de folhas; zeros à esquerda |
| 6 | cbc-smt-vrf | | 4 | 26 | 29 | NUM | Zeros, [1111..2221] | Campo de controle |
| 7 | cbc-rsp | | 30 | 30 | 59 | ALFA | Brancos | Órgão de origem; brancos à direita |
| 8 | cbc-sgl | | 6 | 60 | 65 | ALFA | Brancos | Sigla do órgão; brancos à direita |
| 9 | cbc-cgccpf | | 14 | 66 | 79 | NUM | Zeros | CGC/CPF do prestador ou órgão; zeros à esquerda |
| 10 | cbc-dst | | 40 | 80 | 119 | ALFA | Brancos | Órgão de destino; brancos à direita |
| 11 | cbc-dst-in | | 1 | 120 | 120 | ALFA | M/E | M municipal, E estadual |
| 12 | cbc_versao | | 10 | 121 | 130 | ALFA | | Versão do sistema, texto livre; brancos à direita |
| 13 | cbc-fim | | 2 | 131 | 132 | ALFA | | CR+LF |

## Linha 02: BPA-C consolidado (50 posições com CR+LF)

| Seq | Campo | Obr | Tam | Ini | Fim | Formato | Default/Domínio | Preenchimento |
|--:|---|:-:|--:|--:|--:|---|---|---|
| 1 | prd-ident | | 2 | 1 | 2 | NUM | 02 | Identificação da linha |
| 2 | prd-cnes | X | 7 | 3 | 9 | NUM | Brancos | CNES com DV; zeros à esquerda |
| 3 | prd-cmp | X | 6 | 10 | 15 | NUM | Brancos | AAAAMM |
| 4 | prd_cbo | | 6 | 16 | 21 | ALFA | Brancos | CBO do profissional |
| 5 | prd-flh | X | 3 | 22 | 24 | NUM | Zeros, [001..999] | Número da folha |
| 6 | prd-seq | | 2 | 25 | 26 | NUM | Zeros, [01..20] | Sequencial da linha na folha |
| 7 | prd-pa | | 10 | 27 | 36 | NUM | Zeros | Procedimento com DV |
| 8 | prd-idade | | 3 | 37 | 39 | NUM | Zeros | Idade (0 a 130) |
| 9 | prd-qt | | 6 | 40 | 45 | NUM | Zeros | Quantidade |
| 10 | prd-org | | 3 | 46 | 48 | ALFA | BPA, PNI, SIE, SIB, MIN, PAC, SCL, EXT | Origem das informações |
| 11 | prd-fim | | 2 | 49 | 50 | | | CR+LF |

## Linha 03: BPA-I individualizado (353 posições com CR+LF)

| Seq | Campo | Obr | Tam | Ini | Fim | Formato | Default/Domínio | Preenchimento |
|--:|---|:-:|--:|--:|--:|---|---|---|
| 1 | prd-ident | | 2 | 1 | 2 | NUM | 03 | Identificação da linha |
| 2 | prd-cnes | X | 7 | 3 | 9 | NUM | Brancos | CNES com DV; zeros à esquerda |
| 3 | prd-cmp | X | 6 | 10 | 15 | NUM | Brancos | AAAAMM |
| 4 | prd_cnsmed | X | 15 | 16 | 30 | NUM | Brancos | CNS do profissional com DV válido |
| 5 | prd_cbo | X | 6 | 31 | 36 | ALFA | Brancos | CBO do profissional |
| 6 | prd_dtaten | | 8 | 37 | 44 | NUM | Brancos | AAAAMMDD |
| 7 | prd-flh | X | 3 | 45 | 47 | NUM | Zeros, [001..999] | Número da folha |
| 8 | prd-seq | | 2 | 48 | 49 | NUM | Zeros, [01..99] | Sequencial da linha na folha |
| 9 | prd-pa | | 10 | 50 | 59 | NUM | Zeros | Procedimento com DV |
| 10 | prd-cnspac | | 15 | 60 | 74 | NUM | Brancos | CNS do paciente, obrigatório quando o procedimento exigir |
| 11 | prd-sexo | | 1 | 75 | 75 | ALFA | M ou F | |
| 12 | prd-ibge | | 6 | 76 | 81 | NUM | Brancos | Município de residência |
| 13 | prd-cid | | 4 | 82 | 85 | ALFA | Brancos | CID-10 |
| 14 | prd-idade | | 3 | 86 | 88 | NUM | Zeros | Idade (0 a 130) |
| 15 | prd-qt | | 6 | 89 | 94 | NUM | Zeros | Quantidade |
| 16 | prd-caten | | 2 | 95 | 96 | NUM | Brancos | Caráter de atendimento; zeros à esquerda |
| 17 | prd-naut | | 13 | 97 | 109 | NUM | Brancos | Número da autorização |
| 18 | prd-org | | 3 | 110 | 112 | ALFA | BPA, PNI, SIE, SIB, MIN, PAC, SCL, EXT | Origem das informações |
| 19 | prd-nmpac | | 30 | 113 | 142 | ALFA | Brancos | Nome do paciente; brancos à direita |
| 20 | prd-dtnasc | | 8 | 143 | 150 | NUM | Brancos | AAAAMMDD |
| 21 | prd-raca | X | 2 | 151 | 152 | NUM | Brancos | 01 branca, 02 preta, 03 parda, 04 amarela, 05 indígena, 99 sem informação |
| 22 | prd-etnia | | 4 | 153 | 156 | NUM | Brancos | Só se raça = 05 (Portaria SAS 508/2010, Anexo I); senão brancos |
| 23 | prd-nac | | 3 | 157 | 159 | NUM | Brancos | Nacionalidade |
| 24 | prd_srv | | 3 | 160 | 162 | NUM | Brancos | Serviço, obrigatório quando o procedimento exigir |
| 25 | prd_clf | | 3 | 163 | 165 | NUM | Brancos | Classificação, obrigatório quando o procedimento exigir |
| 26 | prd_equipe_Seq | | 8 | 166 | 173 | NUM | Brancos | Sequência da equipe |
| 27 | prd_equipe_Area | | 4 | 174 | 177 | NUM | Brancos | Área da equipe |
| 28 | prd_cnpj | | 14 | 178 | 191 | NUM | Brancos | CNPJ da empresa de manutenção/adaptação de OPM |
| 29 | prd_cep_pcnte | | 8 | 192 | 199 | NUM | Brancos | CEP |
| 30 | prd_lograd_pcnte | | 3 | 200 | 202 | NUM | Brancos | Código do logradouro |
| 31 | prd_end_pcnte | | 30 | 203 | 232 | ALFA | Brancos | Endereço; brancos à direita |
| 32 | prd_compl_pcnte | | 10 | 233 | 242 | ALFA | Brancos | Complemento; brancos à direita |
| 33 | prd_num_pcnte | | 5 | 243 | 247 | ALFA | SN / 00 | Número; brancos à direita |
| 34 | prd_bairro_pcnte | | 30 | 248 | 277 | ALFA | Brancos | Bairro; brancos à direita |
| 35 | prd_ddtel_pcnte | | 11 | 278 | 288 | NUM | Brancos | Telefone; senão brancos à direita |
| 36 | prd_email_pcnte | | 40 | 289 | 328 | ALFA | Brancos | E-mail; brancos à direita |
| 37 | prd_ine | X | 10 | 329 | 338 | NUM | Brancos | INE; quando preenchido, só números, zeros à esquerda, a partir de 08/2015 |
| 38 | prd_cpf_pcnte | | 11 | 339 | 349 | NUM | Brancos | CPF, obrigatório quando o procedimento exigir |
| 38 | prd_situacao_rua | | 1 | 350 | 350 | ALFA | N ou S | Sem informação: branco. Válido a partir de 12/2024 |
| 39 | prd_sem_cpf | | 1 | 351 | 351 | ALFA | N ou S | Sem informação: branco. Válido a partir de 07/2026 |
| 40 | prd-fim | | 2 | 352 | 353 | | | CR+LF |

O PDF numera duas linhas como Seq 38; as posições são contínuas.

## Regras gerais

- **Campo de controle:** soma de todos os códigos de procedimento + quantidades; resto da divisão por 1111; soma 1111. O campo não pode ser editado pelo usuário.
- **Identificação do paciente:** apenas um documento, CPF ou CNS. "Se informado o CPF, não informar o CNS e vice-versa".
