# Configuração via Docker

O Docker é usado só para o **banco simulado**: um PostgreSQL de teste com o esquema inferido do mapa do PEC e dados 100% fictícios. O sistema em si não roda em contêiner. Ele é uma aplicação local de Windows, com a tela aberta no próprio computador, e o banco real do PEC continua onde a TI o mantém.

> **Nunca aponte o banco simulado nem o populador para o banco real do PEC.** O populador recusa qualquer banco que não seja o `pec_simulado` com a tabela marcadora `zz_banco_simulado`.

## O arquivo `db_simulado/docker-compose.yml`

| Item | Valor |
|---|---|
| Imagem | `postgres:16.4-alpine` |
| Contêiner | `pec_simulado` |
| Porta | `127.0.0.1:55432` (só no próprio computador) → 5432 no contêiner |
| Banco e dono | `pec_simulado`, usuário `simulado`, senha `simulado` |
| Volume | `pec_simulado_dados`, para os dados persistirem entre reinícios |
| Inicialização | Os `.sql` de `db_simulado/` rodam na criação do banco: `01_schema.sql` (esquema) e `02_papel_leitura.sql` (papel `pec_leitura`) |

## Subir, popular e usar

Na raiz do projeto:

```bash
# 1. Sobe o PostgreSQL; na primeira vez, cria o esquema e o papel de leitura
docker compose -f db_simulado/docker-compose.yml up -d

# 2. Popula com dados fictícios
python tools/popula_banco_ficticio.py

# 3. (Opcional) Acrescenta o cenário para testar a importação no BPA-Mag e no RAAS3
python tools/popula_banco_ficticio.py --importacao caps_ad
```

Depois, aponte o sistema e os testes para o banco simulado (PowerShell):

```powershell
$env:PGHOST = "127.0.0.1"; $env:PGPORT = "55432"; $env:PGDATABASE = "pec_simulado"
$env:PGUSER = "pec_leitura"; $env:PGPASSWORD = "leitura_simulado"
.venv\Scripts\python -m pytest
.venv\Scripts\python -m pec_bpa_raas raas --unidade caps_teste --competencia 202610 --validar-apenas
```

Com o banco no ar, nenhum teste é pulado, exceto os que leem os arquivos reais de `referencia_real/`, quando a pasta não existe.

## Parar e recriar

```bash
docker compose -f db_simulado/docker-compose.yml stop        # para, mantendo os dados
docker compose -f db_simulado/docker-compose.yml down -v     # apaga o contêiner e os dados
```

Depois de `down -v`, repita os passos de subir e popular.

## Sem Docker

O banco simulado também roda:

- **com o PostgreSQL embutido do pacote `pgserver`**, numa pasta temporária. É a forma usada na máquina do projeto, e a pasta pode sumir entre sessões (foi o que aconteceu em 25/11/2026). Basta repetir a receita;
- **com um PostgreSQL instalado**, na porta 55432.

As duas receitas, passo a passo, estão em [banco_simulado.md](../../docs/operacao/banco_simulado.md).

## Na CI

A CI do GitHub não usa o `docker-compose.yml`: declara um PostgreSQL `16-alpine` como serviço do job Linux, na mesma porta 55432, carrega os mesmos scripts com `psql` e roda o populador ([Pipeline de CI/CD](../8_operacao/ci_cd.md)).

## O que tem no banco simulado

- **Cenário base:** a unidade fictícia `caps_teste`, com casos de erro de propósito: CNS inválido, nascimento faltando, paciente duplicado, sem documento, só CPF, indígena sem etnia, sem raça/cor, junções que multiplicam linhas, registro só com CNS, código CDS, atendimento sem CID, outro mês e outra unidade, cadastro recente e cadastro inativo.
- **Cenário de importação** (`--importacao caps_ad`): no CNES real da unidade, com 4 profissionais fictícios, um BPA de 11/2026 (12 pacientes) e uma RAAS de 10/2026 e 11/2026 (10 pacientes), com alta, encaminhamento a outro CAPS, óbito, situação de rua, os três tipos de droga, um paciente só com CNS e um que só vai a grupos.

CNS e CPF fictícios têm dígitos válidos e prefixos artificiais (`7000000000…` e `000000…`), escolhidos longe das faixas de uso comum. O verificador de segurança ignora só esses prefixos.

> O arquivo gerado no cenário de importação tem o **CNES real e pessoas inventadas**: use só em instalação de teste ou com backup, e nunca envie à FMS.

## Leia também

- [Configuração de banco de dados](banco_de_dados.md)
- [Testes automatizados](../7_desenvolvimento/testes_automatizados.md)
- [Ambientes](../8_operacao/ambientes.md)

<!-- navegação: gerada por tools/gera_navegacao_wiki.py a partir de _Sidebar.md; não edite à mão -->

---

[← Instalação local](instalacao_local.md) · [Início](../README.md) · [Índice](../_Sidebar.md) · [Variáveis de ambiente →](variaveis_de_ambiente.md)

<sub>Wiki do PEC → BPA e RAAS · sem dados de pacientes (LGPD) · em caso de divergência, valem os documentos de docs/</sub>
<!-- fim da navegação -->
