# Roteiro do teste de importação no BPA-Mag e no RAAS3

Última verificação antes do uso real: só ela confirma que os sistemas oficiais aceitam os arquivos. Fazer com a TI da FMS.

## Antes de começar

- [ ] Banco do PEC conferido com [verificar_banco_real.md](verificar_banco_real.md).
- [ ] **Backup** do BPA-Mag e do RAAS3, ou uso de uma instalação de teste.
- [ ] BPA-Mag na versão 05.00 e RAAS3 na versão 03.01, cada um com o kit do SIA (BDSIA) da competência importado. No BPA-Mag, o rodapé mostra a versão (por exemplo, `202611a`).
- [ ] BDSIA instalado igual ao que o arquivo informa (cabeçalho da RAAS, posições 138 a 144).
- [ ] Base do CNES atualizada: `.venv\Scripts\python -m pec_bpa_raas cnes --unidade caps_ad --competencia AAAAMM`.

## Teste antes do PEC real

Para testar o BPA-Mag e o RAAS3 sem o PEC, use o cenário de BPA de 11/2026 e RAAS de 10/2026 de [banco_simulado.md](banco_simulado.md#cenário-para-testar-a-importação-no-bpa-mag-e-no-raas3). O arquivo tem o CNES real e pessoas inventadas: faça backup e nunca envie à FMS. Depois do teste, tire os pacientes fictícios da base do sistema oficial antes de exportar qualquer produção real.

## Passos

1. Validar uma competência já encerrada:

   ```bat
   .venv\Scripts\python -m pec_bpa_raas raas --unidade caps_ad --competencia AAAAMM --validar-apenas
   .venv\Scripts\python -m pec_bpa_raas bpa  --unidade caps_ad --competencia AAAAMM --validar-apenas
   ```

2. Corrigir no PEC o que o relatório apontar como erro e avaliar os avisos.
3. Rodar os mesmos comandos sem `--validar-apenas`. Os arquivos ficam em `saida/caps_ad/AAAAMM/`.
4. Importar um arquivo de cada vez. No BPA-Mag, rodar a consistência antes de exportar: registro com crítica não é exportado.
5. Guardar a mensagem do sistema oficial, **sem dados de pacientes**.

## O que observar

### BPA-Mag (`PA378803.mmm`)

| # | Ponto | Por que estava em dúvida | Situação | Se for recusado |
|--:|---|---|---|---|
| 1 | BPA-C e BPA-I no mesmo arquivo | Nenhum arquivo antigo mistura os dois | Importação aceita em 16/11/2026; exportação do BPA-Mag saiu só com o cabeçalho em 27/11 (falta conferir a consistência e o kit 202611a) | Ajuste no código para separar |
| 2 | Totais de linhas e folhas no cabeçalho | Regra deduzida de arquivos sem mistura | Corrigido em 16/11 (folhas por profissional); aceito em 16/11 | Ajuste no código |
| 3 | Campo de origem `EXT` | Os antigos usam `BPA` | A confirmar com a FMS | `bpa.org` |
| 4 | INE em branco | O layout marca como obrigatório | Aceito em 16/11; a confirmar com a FMS | `bpa.preenche_ine` |
| 5 | Caráter do atendimento `01` | O PEC não registra | Igual ao BPA-Mag real | `bpa.carater_padrao` |
| 6 | Nacionalidade `010` | O código veio de tabela secundária | Igual ao BPA-Mag real | `bpa.nacionalidade_padrao` |

### RAAS3 (`AA378803.mmm`)

| # | Ponto | Por que estava em dúvida | Situação | Se for recusado |
|--:|---|---|---|---|
| 7 | Cabeçalho | O PDF descreve 159 posições | **Resolvido em 16/11/2026:** 146, como o RAAS3 grava (D10) | `layout_overrides.raas."01".tamanho_total` |
| 8 | Campo de controle | Nunca validado em arquivo real com várias ações por paciente | Aceito em 16/11 com dados fictícios (várias ações por paciente) | Ajuste em `core/controle.py` |
| 9 | Autorização em branco | O layout marca como obrigatório | Aceito em 16/11; a confirmar com a FMS | `layout_overrides.raas."15"` |
| 10 | Campo de origem `EXT` | Os reais usam `RAS` na linha 15 | A confirmar com a FMS | `raas.org_linha_15` e `raas.org_linha_16` |
| 11 | Origem do paciente `01` | O PEC não registra | A confirmar com a FMS | `raas.origem_padrao` |
| 12 | Motivo de saída | Deduzido do destino do paciente | A confirmar com a FMS | `raas.motivo_saida_por_destino` |
| 13 | Local `C` em ação fora do CAPS | Decisão local, inclusive para atendimento domiciliar | A confirmar com a FMS | `raas.local_padrao` |
| 14 | Data de alta ou óbito com 8 posições | O PDF escreve "AAMMDD" | Não testado: os 3 pacientes fictícios com alta, encaminhamento e óbito ainda não foram importados | Ajuste no código |
| 15 | "Sem CPF" no paciente só com CNS | O RAAS3 marcou `S`; o arquivo traz `N` | Observado em 27/11, numa importação antiga | Avaliar a regra de `ras_pct_sem_cpf_rgc` |

### Nos dois

| # | Ponto | Por que estava em dúvida | Situação | Se for recusado |
|--:|---|---|---|---|
| 16 | Destino | A ficha do CNES mostra gestão municipal | **Resolvido em 16/11/2026:** FUNDACAO MUNICIPAL DE SAUDE, `M`, como nas remessas reais (D11) | `destino_nome` e `destino_indicador` |
| 17 | Paciente identificado por CPF, com CNS vazio | Os antigos usam CNS, e na RAAS o controle soma 0 para esses pacientes | Aceito em 16/11 com dados fictícios (D19) | Ajuste em `core/producao.py` ou `core/controle.py` |

Caminhos de código relativos a `src/pec_bpa_raas/`.

## Registro do resultado

| Data | Competência | Sistema e versão | Aceito? | Ponto com problema | Ajuste feito |
|---|---|---|---|---|---|
| 10/11/2026 | 10/2026 (fictícia) | RAAS3 03.00 | Não | "ERRO AO LER A LINHA: 2" (linha 15) | Formato dos programas oficiais (D10) |
| 16/11/2026 | 10/2026 (fictícia) | RAAS3 03.00 | Sim | — | — |
| 16/11/2026 | 11/2026 (fictícia) | BPA-Mag 05.00 | Sim | — | — |
| 27/11/2026 | 11/2026 (fictícia) | BPA-Mag 05.00 | Importa; exportação só com o cabeçalho | Possível falta do kit 202611a no BPA-Mag; aguardando relatório de consistência | — |

Depois de cada ajuste, gerar de novo e repetir a importação. Marcar em [pendencias_fms.md](../pendencias_fms.md) o que ficou confirmado.
