# Layout de exportação da RAAS-PSI (atual, agosto/2026)

Fonte: `docs/oficiais/Layout_Exportacao_RAAS.pdf` (texto em `docs/oficiais/layout_raas_extraido.txt`, conferido com a imagem do PDF). Posições 1-based, inclusivas. Versão do aplicativo: RAAS 03.01, de 06/11/2026 (`docs/oficiais/Raas_leia-me.pdf`).

Arquivo: `AAxxxxxx.mmm`, terminador CR+LF. Tipos de linha: `01` cabeçalho, `15` paciente, `16` ação.

## Linha 01: cabeçalho (159 posições segundo o PDF)

| Seq | Campo | Obr | Tam | Ini | Fim | Formato | Preenchimento |
|--:|---|:-:|--:|--:|--:|---|---|
| 1 | cbc-codlinha | S | 2 | 1 | 2 | CHAR | 01 |
| 2 | cbc-hdr | S | 5 | 3 | 7 | CHAR | #RAS# |
| 3 | cbc-mvm | S | 6 | 8 | 13 | CHAR | AAAAMM |
| 4 | cbc-lin | S | 6 | 14 | 19 | CHAR | Quantidade de folhas de produção; zeros à esquerda |
| 5 | cbc-smt-vrf | S | 4 | 20 | 23 | NUM | Campo de controle, [1111..2221] |
| 6 | cbc-rsp | S | 30 | 24 | 53 | CHAR | Órgão de origem |
| 7 | cbc-sgl | S | 6 | 54 | 59 | CHAR | Sigla ou código do órgão |
| 8 | cbc-cgccpf | S | 14 | 60 | 73 | CHAR | CNPJ; zeros à esquerda |
| 9 | cbc-dst | S | 40 | 74 | 113 | CHAR | Órgão de destino |
| 10 | cbc-dst-in | S | 1 | 114 | 114 | CHAR | Indicador "Estadual ou Municipal - M" |
| 11 | cbc-dtger | S | 8 | 115 | 122 | CHAR | AAAAMMDD de geração |
| 12 | cbc_versao | S | 5 | 123 | 127 | CHAR | XX.XX, ex.: 02.20 |
| 13 | Filler | S | 10 | 128 | 137 | | Preencher com zero |
| 14 | cbc_bdversao | S | 7 | 138 | 144 | CHAR | Versão do BDSIA utilizado |
| 15 | cbc-fim | S | 15 | 145 | 159 | CHAR | "CR + LF", descrito com 15 posições (ver divergência D1) |

## Linha 15: paciente (409 posições com CR+LF)

| Seq | Campo | Obr | Tam | Ini | Fim | Formato | Preenchimento |
|--:|---|:-:|--:|--:|--:|---|---|
| 1 | ras_codlinha_ad_corpo | S | 2 | 1 | 2 | NUM | 15 |
| 2 | ras_coduf | S | 2 | 3 | 4 | NUM | UF (IBGE) |
| 3 | ras_cmp | S | 6 | 5 | 10 | CHAR | AAAAMM |
| 4 | ras_codcnes | S | 7 | 11 | 17 | NUM | CNES com DV |
| 5 | ras_cnspct | N | 15 | 18 | 32 | CHAR | Sem CNS: zeros. Se preenchido: zeros no CPF |
| 6 | ras_dtiinval | S | 8 | 33 | 40 | CHAR | Início da validade, AAAAMMDD |
| 7 | ras_dtfimval | N | 8 | 41 | 48 | CHAR | Fim da validade, AAAAMMDD |
| 8 | ras_nomepcnte | S | 30 | 49 | 78 | CHAR | Nome do paciente |
| 9 | ras_npront | N | 10 | 79 | 88 | NUM | Número do prontuário |
| 10 | ras_nomemae | S | 30 | 89 | 118 | CHAR | Nome da mãe |
| 11 | ras_logpcnte | N | 30 | 119 | 148 | CHAR | Logradouro |
| 12 | ras_numpcnte | N | 5 | 149 | 153 | CHAR | Número |
| 13 | ras_cplpcnte | N | 10 | 154 | 163 | CHAR | Complemento |
| 14 | ras_ceppcnte | S | 8 | 164 | 171 | CHAR | CEP |
| 15 | ras_munpcnte | S | 7 | 172 | 178 | CHAR | IBGE com DV; sem DV, espaço na última posição |
| 16 | ras_datanascim | S | 8 | 179 | 186 | CHAR | AAAAMMDD |
| 17 | ras_sexopcnte | S | 1 | 187 | 187 | CHAR | M ou F |
| 18 | ras_raca | S | 2 | 188 | 189 | CHAR | 01 branca, 02 preta, 03 parda, 04 amarela, 05 indígena |
| 19 | ras_nomeresp | S | 30 | 190 | 219 | CHAR | Maior de idade: pode ser o próprio nome. Menor: mãe ou outro responsável |
| 20 | ras_nascpcnte | S | 3 | 220 | 222 | CHAR | Nacionalidade, Anexo VIII da PT/MS/SAS 205/96 |
| 21 | ras_etnia | N | 4 | 223 | 226 | CHAR | Obrigatório somente se raça = 05 (Portaria SAS 508/2010) |
| 22 | ras_telefone | S | 11 | 227 | 237 | CHAR | Telefone de contato |
| 23 | ras_celular | N | 11 | 238 | 248 | CHAR | Celular |
| 24 | ras_motsaida | S | 2 | 249 | 250 | CHAR | Motivo de saída/permanência, Portaria 719/2007 |
| 25 | ras_dtobitoalta | N | 8 | 251 | 258 | CHAR | Data de alta/transferência/óbito, descrita como "AAMMDD" (ver D4) |
| 26 | pap_cidp | S | 4 | 259 | 262 | CHAR | CID principal |
| 27 | pap_cids1 | N | 4 | 263 | 266 | CHAR | CID secundário 1 |
| 28 | pap_cids2 | N | 4 | 267 | 270 | CHAR | CID secundário 2 |
| 29 | pap_cids3 | N | 4 | 271 | 274 | CHAR | CID secundário 3 |
| 30 | ras_cidca | N | 4 | 275 | 278 | CHAR | CID causas associadas |
| 31 | ras_CARATE | N | 2 | 279 | 280 | CHAR | Pode ser brancos. 01 eletivo, 02 urgência, 03 acidente de trabalho/serviço da empresa, 04 acidente de trajeto, 05 acidente de trânsito, 06 lesões/envenenamentos |
| 32 | ras_origempcn | S | 2 | 281 | 282 | | 01 demanda espontânea, 02 atenção básica, 03 urgência, 04 outro CAPS, 05 hospital dia, 06 hospital psiquiátrico |
| 33 | ras_cobertura_ESF | S | 1 | 283 | 283 | | S ou N |
| 34 | ras_cnes_esd | N | 7 | 284 | 290 | NUM | CNES da ESF, só se cobertura = S |
| 35 | ras_total_acoes | S | 5 | 291 | 295 | NUM | Total de ações da folha |
| 36 | ras_dest_paciente | S | 2 | 296 | 297 | | 00 permanência, 01 outro CAPS, 02 atenção básica, 03 alta, 04 óbito |
| 37 | ras_org | S | 3 | 298 | 300 | | "RAS" SIA/SUS ou "EXT" outros sistemas |
| 38 | ras_situacao_rua | S | 1 | 301 | 301 | | S ou N |
| 39 | ras_usu_droga | S | 1 | 302 | 302 | | S ou N |
| 40 | ras_usu_tipo_droga | N | 3 | 303 | 305 | | A álcool, C crack, O outros, até os três juntos. Obrigatório se seq 39 = S |
| 41 | ras_autorizacao | S | 13 | 306 | 318 | CHAR | Autorização do procedimento |
| 42 | ras_bairro | N | 30 | 319 | 348 | CHAR | Bairro |
| 43 | ras_cod_logradouro | N | 3 | 349 | 351 | CHAR | Código do logradouro |
| 44 | ras_email | N | 40 | 352 | 391 | CHAR | E-mail |
| 45 | ras_cpfpct | N | 11 | 392 | 402 | CHAR | Sem CPF: zeros. Se preenchido: zeros no CNS |
| 46 | ras_pct_sem_cpf_rgc | N | 1 | 403 | 403 | | S ou N |
| 47 | ras_filler | N | 4 | 404 | 407 | CHAR | Deve conter brancos |
| 48 | as_fim | S | 2 | 408 | 409 | CHAR | CR+LF |

## Linha 16: ação (112 posições com CR+LF)

| Seq | Campo | Obr | Tam | Ini | Fim | Formato | Preenchimento |
|--:|---|:-:|--:|--:|--:|---|---|
| 1 | ras_codlinha_ad_acoes | S | 2 | 1 | 2 | CHAR | 16 |
| 2 | ras_coduf | S | 2 | 3 | 4 | CHAR | UF (IBGE) |
| 3 | ras_cmp | S | 6 | 5 | 10 | CHAR | AAAAMM |
| 4 | ras_codcnes | S | 7 | 11 | 17 | CHAR | CNES com DV |
| 5 | ras_cnspct | N | 15 | 18 | 32 | CHAR | Sem CNS: zeros. Se preenchido: zeros no CPF |
| 6 | ras_dtiinval | S | 8 | 33 | 40 | CHAR | Início da validade, AAAAMMDD |
| 7 | ras_acao | S | 10 | 41 | 50 | CHAR | SIGTAP, zeros à esquerda |
| 8 | ras_cbo | N | 6 | 51 | 56 | CHAR | CBO do executante |
| 9 | ras_cns | N | 15 | 57 | 71 | CHAR | CNS do executante |
| 10 | ras_dtexec | N | 8 | 72 | 79 | CHAR | AAAAMMDD |
| 11 | ras_srv | N | 3 | 80 | 82 | CHAR | Serviço |
| 12 | ras_class | N | 3 | 83 | 85 | CHAR | Classificação |
| 13 | ras_qtd | S | 6 | 86 | 91 | NUM | Quantidade realizada |
| 14 | ras_org | S | 3 | 92 | 94 | | "RAS" ou "EXT" |
| 15 | ras_local_realizacao | S | 1 | 95 | 95 | | C (CAPS) ou T (território) |
| 16 | ras_cpfpct | N | 11 | 96 | 106 | CHAR | Sem CPF: zeros. Se preenchido: zeros no CNS |
| 17 | ras_filler | N | 4 | 107 | 110 | CHAR | Deve conter brancos |
| 18 | ras_fim | S | 2 | 111 | 112 | CHAR | CR+LF |

## Campo de controle

1. Somar o código de todos os procedimentos + quantidade da linha 16.
2. Somar o código CNES + CNS do paciente da linha 15.
3. Somar os dois subtotais.
4. Resto da divisão por 1111.
5. Somar 1111.

## Divergências encontradas

Ver o quadro consolidado em [analise_referencia_real.md](../historico/analise_referencia_real.md#divergências-e-decisões-pendentes).
