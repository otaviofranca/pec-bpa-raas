# Banco simulado

PostgreSQL de teste com o esquema inferido do `esus-mapeamento-sql` e **dados 100% fictícios**. Não representa o banco real do PEC.

| Item | Valor |
|---|---|
| Porta | 55432 (só em localhost) |
| Banco | `pec_simulado` |
| Dono, usado só pelo populador | `simulado` / `simulado` |
| Leitura, usado no `.env` | `pec_leitura` / `leitura_simulado` |

## Dependências Python

```bash
python -m pip install -r requirements.txt
```

## Com Docker

```bash
docker compose up -d
python tools/popula_banco_ficticio.py
python -m pytest
```

Para recriar do zero: `docker compose down -v` e repita.

## Sem Docker

Instale o PostgreSQL pelo instalador oficial, com `psql` no PATH, configurando a porta 55432. Depois:

```bash
psql -h localhost -p 55432 -U postgres -c "CREATE ROLE simulado LOGIN SUPERUSER PASSWORD 'simulado'"
psql -h localhost -p 55432 -U postgres -c "CREATE DATABASE pec_simulado OWNER simulado"
psql -h localhost -p 55432 -U simulado -d pec_simulado -v ON_ERROR_STOP=1 -f db_simulado/01_schema.sql
psql -h localhost -p 55432 -U simulado -d pec_simulado -v ON_ERROR_STOP=1 -f db_simulado/02_papel_leitura.sql
python tools/popula_banco_ficticio.py
python -m pytest
```

## Cenário para testar a importação no BPA-Mag

`python tools/popula_banco_ficticio.py --importacao caps_ad` acrescenta, no CNES da unidade, com 4 profissionais fictícios:

- **BPA de 11/2026:** 12 pacientes "TESTE PACIENTE ALFA" a "LIMA" e os 8 procedimentos de BPA do CAPS AD. Gere com `python -m bpa --unidade caps_ad --competencia 202611`.
- **RAAS de 10/2026 e 11/2026:** 10 pacientes "TESTE PACIENTE MIKE" a "VICTOR", os 10 procedimentos de RAAS, alta, encaminhamento a outro CAPS, óbito, situação de rua, os três tipos de droga, um paciente só com CNS e um que só vai a grupos (CID do mês anterior). Gere com `python -m raas --unidade caps_ad --competencia 202610`. Novembro só gera depois que o DATASUS publicar o BDSIA de 11/2026.

**O arquivo tem CNES real e pessoas inventadas: use só em instalação de teste ou com backup, e nunca envie à FMS.**

## Casos de erro incluídos

| Cenário | Identificador em `tools/popula_banco_ficticio.py` |
|---|---|
| CNS com dígito inválido | `CIDADAO_CNS_INVALIDO` |
| Data de nascimento faltando | `CIDADAO_SEM_NASCIMENTO` |
| Paciente duplicado | `CIDADAO_DUPLICADO_A` e `_B` |
| Sem CPF e sem CNS | `CIDADAO_SEM_DOCUMENTO` |
| Identificado só por CPF | `CIDADAO_SO_CPF` |
| Indígena sem etnia | `CIDADAO_INDIGENA_SEM_ETNIA` |
| Sem raça/cor | `CIDADAO_SEM_RACA` |
| Dois procedimentos e dois CIDs no atendimento | `CIDADAO_FAN_OUT` |
| Registro do DW só com CNS | `FAT_SO_CNS` |
| Código CDS, não SIGTAP | `PROC_CDS` |
| Atendimento sem CID | Em `monta_cenarios` |
| Outro mês e outra unidade | Em `monta_cenarios` |
| Ficha recente e ficha inativa | `CIDADAO_CAD_RECENTE`, `CIDADAO_CAD_INATIVO` |

CNS e CPF têm dígitos válidos e prefixos artificiais (`7000000000…` e `000000…`). A validade matemática não permite provar que nenhum número exista, por isso os prefixos foram escolhidos para ficar longe de faixas de uso comum. Códigos SIGTAP, CBO e CID são ilustrativos.

## Regenerar arquivos

```bash
python tools/gera_schema_simulado.py   # db_simulado/01_schema.sql, a partir do mapa
python tools/gera_specs.py             # layouts/*.yml, a partir de docs/layout_*.md
python tools/atualiza_sigtap.py        # dados/sigtap/, tabela oficial mais recente (rodar todo mês)
```

## Rodar a RAAS

```bash
python -m raas --unidade caps_teste --competencia 202610 --validar-apenas
```

Os casos de erro fazem esta unidade fictícia terminar com erros, de propósito. Relatório em `saida/`.
