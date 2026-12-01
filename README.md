# PEC → BPA e RAAS

Lê a produção registrada no banco do PEC e-SUS APS e gera os arquivos de exportação do DATASUS, validados e prontos para importar nos sistemas oficiais:

| Instrumento | Arquivos gerados | Importar em |
|---|---|---|
| RAAS-PSI | `AAxxxxxx.mmm` e o protocolo `AAxxxxxx_PROTOCOLO.mmm` | RAAS3 |
| BPA (BPA-C e BPA-I) | `PAxxxxxx.mmm` e o controle de remessa `RELEXP.PRN` | BPA-Mag |

`xxxxxx` são os 6 primeiros dígitos do CNES, e `mmm` é o mês (`JAN` a `DEZ`). Unidade inicial: CAPS AD II Dr. Clidenor, Teresina (PI). Outras unidades entram só por configuração.

> **Situação (01/12/2026):** testado com banco simulado e dados fictícios. O formato foi aceito pelo RAAS3 e pelo BPA-Mag em teste (16/11/2026), mas o sistema ainda não rodou no PEC real. Antes do primeiro uso real, siga [verificar_banco_real.md](docs/operacao/verificar_banco_real.md) e [teste_importacao.md](docs/operacao/teste_importacao.md). Detalhes: [docs/situacao.md](docs/situacao.md).

## Proteção de dados (LGPD)

- **Dados reais de pacientes nunca vão para o Git, logs, mensagens de erro ou chats.** Isso vale para o banco, os arquivos de produção e o conteúdo de `saida/`, `referencia_real/`, `dados/cnes/` e `dados/complementos/`.
- O banco é acessado **somente para leitura**, de preferência numa cópia ou réplica, com autorização formal da FMS. A senha fica só no `.env`, fora do Git.
- Relatórios mostram só contagens e IDs técnicos, nunca nome, CNS, CPF ou endereço. O nome do paciente aparece apenas na tela, buscado no PEC na hora.
- Um gancho de commit e a CI bloqueiam arquivos de produção, pastas proibidas e números com cara de CPF ou CNS válidos.

Regras completas e o que fazer em caso de incidente: [SECURITY.md](SECURITY.md).

## Instalação

Requer Windows, [Python](https://www.python.org/downloads/) 3.11 ou superior e internet.

1. Dê dois cliques em **`Instalar sistema.bat`**. Ele cria o ambiente `.venv` e instala as dependências com versões fixas. Pode rodar de novo a qualquer momento.
2. Copie `.env.example` para `.env` e preencha com o acesso **somente leitura** fornecido pela TI da FMS. Para trocar de banco, altere só o `.env`.

Para desenvolvimento, veja [CONTRIBUTING.md](CONTRIBUTING.md#ambiente).

## Uso

**Pela tela:** dois cliques em **`Abrir sistema.bat`**. Na aba **Produção**, escolha o mês, busque os dados do PEC, confira e gere os arquivos. Na aba **Glosas**, corrija o que o faturamento apontar e gere de novo a produção do mês.

**Pelo terminal**, na pasta do projeto:

```bat
.venv\Scripts\python -m pec_bpa_raas --help
.venv\Scripts\python -m pec_bpa_raas raas --unidade caps_ad --competencia 202610 --validar-apenas
.venv\Scripts\python -m pec_bpa_raas bpa  --unidade caps_ad --competencia 202610
```

Tudo fica em `saida/<unidade>/<competência>/`. **Com qualquer erro bloqueante, o arquivo não é gerado**, e o de uma geração anterior sai da pasta do mês para não ser enviado por engano.

Rotina mensal completa, significado de cada código do relatório e como o sistema escolhe o instrumento de cada procedimento: [docs/operacao/uso.md](docs/operacao/uso.md).

## Estrutura

| Pasta | Conteúdo |
|---|---|
| `src/pec_bpa_raas/` | Código: núcleo comum (`core/`), `raas/`, `bpa/`, tela (`interface/`), comandos auxiliares (`ferramentas/`), consultas ao PEC (`sql/`) e layouts (`layouts/`) |
| `config/` | Uma configuração por unidade ([como configurar](docs/operacao/configuracao.md)) |
| `dados/` | SIGTAP e BDSIA salvos (públicos); base do CNES e correções de glosa (fora do Git) |
| `tests/` | Testes automatizados (pytest) |
| `tools/` | Ferramentas de desenvolvimento, inspeção do banco e verificação de segurança |
| `db_simulado/` | Esquema do banco fictício de teste |
| `docs/` | Documentação ([índice](docs/README.md)) |
| `saida/`, `referencia_real/` | Arquivos gerados e arquivos reais antigos: só neste computador, fora do Git |

Como as partes se encaixam: [docs/arquitetura.md](docs/arquitetura.md).

## Documentação

| Documento | Para quê |
|---|---|
| [docs/operacao/uso.md](docs/operacao/uso.md) | Manual de uso: tela, rotina mensal, relatório |
| [docs/situacao.md](docs/situacao.md) | Situação atual, próximos passos e diário |
| [docs/decisoes.md](docs/decisoes.md) | Decisões tomadas, com data e onde estão no código |
| [docs/pendencias_fms.md](docs/pendencias_fms.md) | O que falta confirmar com a FMS |
| [docs/requisitos.md](docs/requisitos.md) | O que o sistema deve fazer e como cada requisito é verificado |
| [docs/arquitetura.md](docs/arquitetura.md) | Módulos, fluxo de dados e limitações conhecidas |
| [CHANGELOG.md](CHANGELOG.md) | Mudanças por versão |
| [docs/README.md](docs/README.md) | Todos os documentos |

## Desenvolvimento

```bat
.venv\Scripts\python -m pip install -r requirements-dev.txt
.venv\Scripts\python -m pip install --no-deps -e .
.venv\Scripts\python -m pytest
.venv\Scripts\ruff check src tests tools
.venv\Scripts\python tools\verifica_seguranca.py --todos
```

Os testes de banco precisam do banco simulado ([banco_simulado.md](docs/operacao/banco_simulado.md)) e são pulados sem ele. A CI roda segurança, lint e todos os testes a cada envio ao GitHub. Fluxo de trabalho, estilo e versões: [CONTRIBUTING.md](CONTRIBUTING.md).
