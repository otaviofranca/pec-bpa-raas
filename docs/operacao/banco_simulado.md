# Banco simulado

PostgreSQL de teste com o esquema inferido do `esus-mapeamento-sql` e **dados 100% fictícios**. Não representa o banco real do PEC: prova que as consultas funcionam com o esquema do mapa, não que o PEC do CAPS seja igual ([verificar_banco_real.md](verificar_banco_real.md)).

| Item | Valor |
|---|---|
| Endereço | 127.0.0.1, porta 55432 |
| Banco | `pec_simulado` |
| Dono, usado só pelo populador e na criação | `simulado` / `simulado` |
| Leitura, usado pelo sistema e pelos testes | `pec_leitura` / `leitura_simulado` |

Os comandos abaixo rodam na raiz do projeto, com o ambiente de desenvolvimento instalado ([CONTRIBUTING.md](../../CONTRIBUTING.md#ambiente)).

## 1. Subir o PostgreSQL

Escolha uma das três formas.

### Com Docker

```bash
docker compose -f db_simulado/docker-compose.yml up -d
```

O esquema e o papel de leitura são criados sozinhos na primeira vez. Para recriar do zero: `docker compose -f db_simulado/docker-compose.yml down -v` e repita.

### Sem Docker: PostgreSQL embutido (`pgserver`)

É a forma usada neste computador. O pacote `pgserver` traz os programas do PostgreSQL; fica fora do projeto, numa pasta temporária, que pode sumir entre sessões (aí é só repetir). No PowerShell:

```powershell
$pg = "$env:TEMP\pec_simulado"
python -m venv "$pg\venv"
& "$pg\venv\Scripts\python.exe" -m pip install pgserver
$bin = "$pg\venv\Lib\site-packages\pgserver\pginstall\bin"
& "$bin\initdb.exe" -D "$pg\dados" -U postgres -A trust -E UTF8 --locale=C
# Start-Process evita que o terminal fique preso ao servidor:
Start-Process -NoNewWindow -FilePath "$bin\pg_ctl.exe" -ArgumentList "-D", "`"$pg\dados`"", "-o", "`"-p 55432 -h 127.0.0.1`"", "-l", "`"$pg\pg.log`"", "start"
& "$bin\psql.exe" -h 127.0.0.1 -p 55432 -U postgres -c "CREATE ROLE simulado LOGIN SUPERUSER PASSWORD 'simulado'" -c "CREATE DATABASE pec_simulado OWNER simulado"
& "$bin\psql.exe" -h 127.0.0.1 -p 55432 -U simulado -d pec_simulado -v ON_ERROR_STOP=1 -f db_simulado\01_schema.sql
& "$bin\psql.exe" -h 127.0.0.1 -p 55432 -U simulado -d pec_simulado -v ON_ERROR_STOP=1 -f db_simulado\02_papel_leitura.sql
```

O `-A trust` dispensa senha só porque o servidor escuta apenas em 127.0.0.1 e tem só dados fictícios. Para parar: `& "$bin\pg_ctl.exe" -D "$pg\dados" stop`.

### Sem Docker: PostgreSQL instalado

Instale o PostgreSQL pelo instalador oficial, com `psql` no PATH, na porta 55432. Depois:

```bash
psql -h localhost -p 55432 -U postgres -c "CREATE ROLE simulado LOGIN SUPERUSER PASSWORD 'simulado'"
psql -h localhost -p 55432 -U postgres -c "CREATE DATABASE pec_simulado OWNER simulado"
psql -h localhost -p 55432 -U simulado -d pec_simulado -v ON_ERROR_STOP=1 -f db_simulado/01_schema.sql
psql -h localhost -p 55432 -U simulado -d pec_simulado -v ON_ERROR_STOP=1 -f db_simulado/02_papel_leitura.sql
```

## 2. Popular com dados fictícios

```bash
python tools/popula_banco_ficticio.py
```

O populador usa variáveis próprias (`SIMULADO_PGHOST`, `SIMULADO_PGPORT` etc., com os valores da tabela acima como padrão), nunca as `PG*` do `.env`, e recusa qualquer banco que não seja o `pec_simulado` com a tabela marcadora `zz_banco_simulado`.

## 3. Apontar o sistema e os testes para o banco simulado

Use as linhas comentadas do `.env.example` no seu `.env`, ou defina as variáveis só no terminal (PowerShell):

```powershell
$env:PGHOST = "127.0.0.1"; $env:PGPORT = "55432"; $env:PGDATABASE = "pec_simulado"
$env:PGUSER = "pec_leitura"; $env:PGPASSWORD = "leitura_simulado"
python -m pytest
```

Com o banco no ar, nenhum teste é pulado, exceto os de `referencia_real/` quando a pasta não existe. Sem o banco, os testes da marca `banco` são pulados.

## Cenário para testar a importação no BPA-Mag e no RAAS3

`python tools/popula_banco_ficticio.py --importacao caps_ad` acrescenta, no CNES da unidade, com 4 profissionais fictícios:

- **BPA de 11/2026:** 12 pacientes "TESTE PACIENTE ALFA" a "LIMA" e os 8 procedimentos de BPA do CAPS AD. Gere com `python -m pec_bpa_raas bpa --unidade caps_ad --competencia 202611`.
- **RAAS de 10/2026 e 11/2026:** 10 pacientes "TESTE PACIENTE MIKE" a "VICTOR", os 10 procedimentos de RAAS, alta, encaminhamento a outro CAPS, óbito, situação de rua, os três tipos de droga, um paciente só com CNS e um que só vai a grupos (CID do mês anterior). Gere com `python -m pec_bpa_raas raas --unidade caps_ad --competencia 202610`. Novembro só gera depois que o DATASUS publicar o BDSIA de 11/2026.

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

CNS e CPF têm dígitos válidos e prefixos artificiais (`7000000000…` e `000000…`). A validade matemática não permite provar que nenhum número exista; por isso os prefixos foram escolhidos longe de faixas de uso comum, e o verificador de segurança ignora só esses prefixos.

## Regenerar arquivos derivados

```bash
python tools/gera_schema_simulado.py      # db_simulado/01_schema.sql, a partir do mapa (exige esus-mapeamento-sql/)
python tools/gera_specs.py                # src/pec_bpa_raas/layouts/*.yml, a partir de docs/especificacao/layout_*.md
python -m pec_bpa_raas sigtap             # dados/sigtap/, tabela oficial mais recente
python tools/gera_doc_procedimentos.py    # docs/especificacao/procedimentos_caps.md, a partir do SIGTAP salvo
```

## Rodar a RAAS na unidade fictícia

```bash
python -m pec_bpa_raas raas --unidade caps_teste --competencia 202610 --validar-apenas
```

Os casos de erro fazem esta unidade terminar com erros, de propósito. O relatório fica em `saida/caps_teste/202610/`.
