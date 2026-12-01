# Layouts dos arquivos

A estrutura dos arquivos que o sistema gera. Esta página explica; **as posições, tamanhos e domínios de cada campo estão só nas especificações**, que são a transcrição dos PDFs oficiais e a fonte da verdade:

| Instrumento | Especificação | PDF oficial |
|---|---|---|
| BPA | [docs/especificacao/layout_bpa.md](../../docs/especificacao/layout_bpa.md) | `docs/oficiais/Layout_Exportacao_BPA.pdf` |
| RAAS-PSI | [docs/especificacao/layout_raas.md](../../docs/especificacao/layout_raas.md) | `docs/oficiais/Layout_Exportacao_RAAS.pdf` e notas do RAAS3 em `docs/oficiais/Raas_leia-me.pdf` |

> **Regra inegociável:** nenhuma posição, tamanho ou domínio de campo é inventado. Em caso de dúvida, vale o PDF, e a dúvida é registrada.

## Regras comuns

- **Largura fixa:** cada campo ocupa sempre as mesmas posições; números com zeros à esquerda, textos com brancos à direita.
- **Texto:** maiúsculas, sem acento, só caracteres aceitos.
- **Codificação:** ASCII. Caractere fora do ASCII é erro bloqueante na gravação.
- **Fim de linha:** CR+LF.
- **Nome do arquivo:** `PAxxxxxx.mmm` (BPA) e `AAxxxxxx.mmm` (RAAS), com os 6 primeiros dígitos do CNES e o mês (`JAN` a `DEZ`).
- **Prefixos dos campos:** `cbc_` no cabeçalho, `prd_` nas linhas do BPA, `ras_` nas linhas da RAAS.

## BPA

| Linha | Conteúdo | Tamanho (com CR+LF) |
|---|---|---|
| `01` | Cabeçalho, começando por `#BPA#` | 132 no PDF; **128** como grava o BPA-Mag |
| `02` | BPA-C: folha, sequência, procedimento, CBO, idade e quantidade | 50 |
| `03` | BPA-I: uma ação, com o paciente identificado | 353 |

Campos do cabeçalho: competência (`cbc_mvm`), número de linhas (`cbc_lin`), folhas (`cbc_flh`), campo de controle (`cbc_smt_vrf`), órgão de origem e sigla, CNPJ, órgão de destino e indicador `M` ou `E`, versão do sistema e o fim de linha.

**Por que 128:** o PDF reserva 10 posições para a versão do sistema, mas o BPA-Mag 05.00 grava `D05.00`, com 6, seguido do CR+LF ([D10](../../docs/decisoes.md#d10-formato-dos-programas-oficiais)).

Pontos do BPA:

- O paciente do BPA-I é identificado por **CPF ou CNS, nunca os dois**: "Se informado o CPF, não informar o CNS e vice-versa".
- O BPA-I atual traz também situação de rua e "sem CPF/registro civil", campos que entraram nas versões recentes. O campo "sem CPF" é o que gerou, na base antiga do BPA-Mag, o erro `Column unknown PRD_SEM_CPF` ([História](../1_projeto/historia.md#10-a-15112026-os-primeiros-testes-de-importação)).
- Folhas e sequências numeradas; no BPA-I, as folhas são contadas por profissional.
- BPA-C e BPA-I no mesmo arquivo: o layout permite, e a importação foi aceita.

## RAAS-PSI

| Linha | Conteúdo | Tamanho (com CR+LF) |
|---|---|---|
| `01` | Cabeçalho, começando por `#RAS#` | 159 no PDF; **146** como gravam o RAAS 02.35 e o RAAS3 03.00 |
| `15` | Paciente: identificação, cadastro, CID principal, admissão, destino, motivo de saída, drogas, situação de rua, cobertura de ESF | 409 (no RAAS3 03.00, com o campo "sem CPF/registro civil"; 408 no RAAS 02.35) |
| `16` | Ação: o paciente (CNS ou CPF), o procedimento, a data de execução, a quantidade, o CBO e o CNS do profissional, o serviço e a classificação, o local (`C` ou `T`) e a origem do registro | 112 |

Cada paciente tem **uma linha `15` seguida das linhas `16`** das suas ações no mês.

Campos do cabeçalho: competência, quantidade de folhas de produção (`cbc_lin`), campo de controle, órgão de origem e sigla, CNPJ, destino e indicador, data de geração, versão do sistema, versão do BDSIA (`cbc_bdversao`) e o fim de linha.

**Por que 146:** o PDF descreve o fim de linha com 15 posições, mas os programas gravam só o CR+LF, com 2. A diferença de 13 posições leva de 159 a 146 ([D10](../../docs/decisoes.md#d10-formato-dos-programas-oficiais)).

Outros pontos observados nos programas oficiais (16/11/2026):

- `cbc_lin` é o número de pacientes no RAAS3 03.00 (no RAAS 02.35, pacientes + 1).
- Município com 6 dígitos e um espaço, sem o dígito verificador; caráter `01`; BDSIA em maiúscula (`202610A`).
- As posições reservadas depois do CPF trazem um código interno do RAAS, fora do layout público. **O sistema não reproduz esse código**: deixa em branco, como manda o layout para sistema externo ([D12](../../docs/decisoes.md#d12-origem-ext-e-versão-própria-no-cabeçalho)).

## Campo de controle

Um número de verificação no cabeçalho, entre 1111 e 2221.

**BPA:**

1. Somar o código de todos os procedimentos e as quantidades.
2. Tirar o resto da divisão por 1111.
3. Somar 1111.

**RAAS:**

1. Somar o código de todos os procedimentos e as quantidades das linhas `16`.
2. Somar o código CNES e o CNS do paciente das linhas `15`.
3. Somar os dois subtotais, tirar o resto da divisão por 1111 e somar 1111.

Paciente identificado por CPF, com o CNS zerado, soma 0 na parcela do CNS. Não há regra publicada para o caso; o teste de importação de 16/11/2026 foi aceito ([D19](../../docs/decisoes.md#d19-campo-de-controle-da-raas-com-paciente-identificado-por-cpf)). O cálculo fica em `core/controle.py`.

## Do PDF ao arquivo

1. O PDF oficial e o texto extraído ficam em `docs/oficiais/`.
2. A tabela posição a posição é transcrita em `docs/especificacao/layout_*.md`.
3. `tools/gera_specs.py` gera os YAML de `src/pec_bpa_raas/layouts/`, acrescentando só o que os PDFs descrevem em texto livre (domínios e exceções).
4. `core/layout.py` monta as linhas a partir dos YAML, aplicando os `layout_overrides` da unidade e conferindo posições contíguas e o CR+LF.

Diagrama em [Diagramas e fluxogramas](diagramas.md#especificações-de-layout).

## Layout antigo e arquivos reais

Os arquivos reais de 2020/2021 usados como referência são do **layout antigo**, menor que o atual. Eles serviram para conferir estrutura, ordem das linhas, CR+LF, nomes de arquivo e o campo de controle, e não são comparáveis byte a byte com o layout atual. Análise estrutural em [analise_referencia_real.md](../../docs/historico/analise_referencia_real.md).

## Quando o DATASUS publicar layout novo

1. Guarde o PDF e o texto extraído em `docs/oficiais/`.
2. Atualize a tabela em `docs/especificacao/layout_*.md`.
3. Rode `python tools/gera_specs.py` e os testes.
4. Faça o teste de importação no programa oficial.

Nunca edite os YAML de `layouts/` à mão ([Como estender o sistema](como_estender.md)).

## Leia também

- [Mapeamento do PEC](mapeamento_pec.md)
- [Regras de negócio](regras_de_negocio.md)
- [Instrumentos de registro da produção](../2_contexto/instrumentos_de_registro.md)

<!-- navegação: gerada por tools/gera_navegacao_wiki.py a partir de _Sidebar.md; não edite à mão -->

---

[← Regras de negócio](regras_de_negocio.md) · [Início](../README.md) · [Índice](../_Sidebar.md) · [Mapeamento do PEC →](mapeamento_pec.md)

<sub>Wiki do PEC → BPA e RAAS · sem dados de pacientes (LGPD) · em caso de divergência, valem os documentos de docs/</sub>
<!-- fim da navegação -->
