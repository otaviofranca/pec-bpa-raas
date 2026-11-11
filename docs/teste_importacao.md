# Roteiro do teste de importação no BPA-Mag e no RAAS3

Última verificação da Etapa 5. Só ela confirma que os sistemas oficiais aceitam os arquivos. Fazer com a TI da FMS.

## Antes de começar

- [ ] Banco do PEC conferido com [verificar_banco_real.md](verificar_banco_real.md).
- [ ] **Backup** do BPA-Mag e do RAAS3, ou uso de uma instalação de teste.
- [ ] BPA-Mag na versão 05.00 e RAAS3 na versão 03.01.
- [ ] BDSIA instalado igual ao que o arquivo vai informar. Em caso de dúvida, consultar o cabeçalho da RAAS, posições 138 a 144.
- [ ] Base do CNES atualizada com `python tools/atualiza_cnes.py --unidade caps_ad --competencia AAAAMM`.

## Teste antes do PEC real

Para testar o BPA-Mag e o RAAS3 sem o PEC, use o cenário de BPA de 11/2026 e RAAS de 10/2026 descrito em [banco_simulado.md](banco_simulado.md#cenário-para-testar-a-importação-no-bpa-mag). O arquivo tem o CNES real e pessoas inventadas: faça backup e nunca envie à FMS.

## Passos

1. Validar uma competência já encerrada:

   ```bash
   python -m raas --unidade caps_ad --competencia AAAAMM --validar-apenas
   python -m bpa  --unidade caps_ad --competencia AAAAMM --validar-apenas
   ```

2. Corrigir no PEC o que o relatório apontar como erro e avaliar os avisos.
3. Rodar os mesmos comandos sem `--validar-apenas`. Os arquivos ficam em `saida/caps_ad/AAAAMM/`.
4. Importar um arquivo de cada vez e guardar a mensagem do sistema oficial, **sem dados de pacientes**.

## O que observar

### BPA-Mag (`PA378803.mmm`)

| # | Ponto | Por que está em dúvida | Se for recusado |
|--:|---|---|---|
| 1 | BPA-C e BPA-I no mesmo arquivo | Nenhum arquivo antigo mistura os dois | Precisa de ajuste no código para separar |
| 2 | Totais de linhas e folhas no cabeçalho | Regra deduzida de arquivos sem mistura | Precisa de ajuste no código |
| 3 | Campo de origem `EXT` | Os antigos usam `BPA` | `bpa.org` |
| 4 | INE em branco | O layout marca como obrigatório | `bpa.preenche_ine` |
| 5 | Caráter do atendimento `01` | O PEC não registra | `bpa.carater_padrao` |
| 6 | Nacionalidade `010` | O código veio de tabela secundária | `bpa.nacionalidade_padrao` |

### RAAS3 (`AA378803.mmm`)

| # | Ponto | Por que está em dúvida | Se for recusado |
|--:|---|---|---|
| 7 | Cabeçalho com 159 posições | Os antigos têm 146, com CR+LF | `layout_overrides.raas."01".tamanho_total: 146` |
| 8 | Campo de controle | Nunca validado em arquivo real com várias ações por paciente | Precisa de ajuste em `core/controle.py` |
| 9 | Autorização em branco | O layout marca como obrigatório | `layout_overrides.raas."15"` |
| 10 | Campo de origem `EXT` | Os antigos usam `RAS` na linha 15 | `raas.org_linha_15` e `raas.org_linha_16` |
| 11 | Origem do paciente `01` | O PEC não registra | `raas.origem_padrao` |
| 12 | Motivo de saída | Deduzido do destino do paciente | `raas.motivo_saida_por_destino` |
| 13 | Local `C` em ação fora do CAPS | Decisão local, inclusive para atendimento domiciliar | `raas.local_padrao` |
| 14 | Data de alta ou óbito com 8 posições | O PDF escreve "AAMMDD" | Precisa de ajuste no código |

### Nos dois

| # | Ponto | Por que está em dúvida | Se for recusado |
|--:|---|---|---|
| 15 | Destino estadual (`E`) | A ficha do CNES mostra gestão municipal | `destino_nome` e `destino_indicador` |
| 16 | Paciente identificado por CPF, com CNS vazio | Os arquivos antigos usam CNS, e na RAAS o controle soma 0 para esses pacientes | Precisa de ajuste em `core/producao.py` ou `core/controle.py` |

## Registro do resultado

| Data | Competência | Sistema e versão | Aceito? | Ponto com problema | Ajuste feito |
|---|---|---|---|---|---|
| | | | | | |

Depois de cada ajuste, gerar de novo e repetir a importação. Marcar em [pendencias_fms.md](pendencias_fms.md) o que ficou confirmado.
