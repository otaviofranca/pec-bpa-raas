# PEC → BPA e RAAS

[![Testes](https://github.com/otaviofranca/pec-bpa-raas/actions/workflows/testes.yml/badge.svg)](https://github.com/otaviofranca/pec-bpa-raas/actions/workflows/testes.yml)

Gera, direto do banco do **PEC e-SUS APS**, os arquivos de produção que a unidade entrega à Fundação Municipal de Saúde (FMS): a **RAAS-PSI**, importada no RAAS3, e o **BPA** (consolidado e individualizado), importado no BPA-Mag. Tudo sai do que já está registrado no PEC, conferido com as tabelas oficiais, sem digitar a produção de novo.

Feito para o CAPS AD II Dr. Clidenor, de Teresina (PI). Outras unidades entram só por configuração.

> [!IMPORTANT]
> **Situação em 01/12/2026:** testado com um banco simulado e dados fictícios; o RAAS3 e o BPA-Mag aceitaram a importação dos arquivos de teste (16/11/2026). **Ainda não rodou no PEC real.** Antes da primeira produção real, siga [verificar_banco_real.md](docs/operacao/verificar_banco_real.md) e [teste_importacao.md](docs/operacao/teste_importacao.md). Situação atualizada em [docs/situacao.md](docs/situacao.md).

## Como funciona

```mermaid
flowchart LR
    PEC[("Banco do PEC<br>somente leitura")] --> SIS["PEC → BPA e RAAS<br>confere com SIGTAP, CNES e BDSIA"]
    SIS -->|sem erro bloqueante| ARQ["RAAS-PSI: AA… e protocolo<br>BPA: PA… e RELEXP.PRN"]
    SIS -->|sempre| REL["Relatório de erros e avisos<br>só com IDs técnicos"]
    ARQ --> OF["Importação no RAAS3<br>e no BPA-Mag"]
    OF --> FMS["Entrega à FMS"]
```

1. **Lê** a produção do mês no PEC, filtrada pelo CNES da unidade: ações individuais, procedimentos, atividades coletivas, pacientes, CIDs, desfechos e cadastros.
2. **Separa** cada procedimento pelo instrumento que o SIGTAP da competência define: RAAS-PSI, BPA-C ou BPA-I.
3. **Confere** tudo (lista abaixo) e escreve o relatório.
4. **Grava** os arquivos só se não houver erro bloqueante.

| Instrumento | Arquivos gerados | Importar em |
|---|---|---|
| RAAS-PSI | `AAxxxxxx.mmm` e o protocolo `AAxxxxxx_PROTOCOLO.mmm` | RAAS3 |
| BPA (BPA-C e BPA-I no mesmo arquivo) | `PAxxxxxx.mmm` e o controle de remessa `RELEXP.PRN` | BPA-Mag |

`xxxxxx` são os 6 primeiros dígitos do CNES; `mmm` é o mês (`JAN` a `DEZ`).

**O que é conferido antes de gerar.** Erros impedem a geração; avisos pedem atenção.

- **Documentos:** CNS e CPF do paciente e CNS do profissional, pelo dígito verificador; paciente sem nenhum documento; cadastro duplicado.
- **Cadastro do paciente:** campos obrigatórios, CEP, município (código IBGE) e etnia.
- **SIGTAP da competência:** CID, sexo, idade e CBO compatíveis com o procedimento; quantidade máxima; procedimento que exige autorização.
- **CNES:** profissional, CBO e serviço da unidade.
- **BDSIA** da competência já publicado pelo DATASUS.
- **Layout oficial**, posição a posição, e campo de controle de cada arquivo.
- **Correções de glosa** ainda válidas, isto é, sem mudança no PEC depois delas.

**O que não faz:** não altera o PEC, não importa nos sistemas oficiais nem envia nada à FMS (essas etapas continuam manuais) e não trata outros instrumentos, como APAC e AIH.

## Proteção de dados (LGPD)

- Dados reais de pacientes **nunca** vão para o Git, logs, mensagens de erro ou conversas com IA: nem o banco, nem os arquivos de produção, nem o conteúdo de `saida/`, `referencia_real/`, `dados/cnes/` e `dados/complementos/`.
- O banco é acessado **somente para leitura**, e o sistema confere isso a cada conexão.
- Relatórios mostram só contagens e IDs técnicos, nunca nome, CNS, CPF ou endereço. O nome do paciente aparece só na tela, buscado no PEC na hora.
- Um gancho de commit e a CI bloqueiam arquivos de produção, pastas proibidas e números com cara de CPF ou CNS válidos.

Regras completas e o que fazer em caso de incidente: [SECURITY.md](SECURITY.md).

## Instalação

No computador da unidade, com Windows. **Precisa de** [Python](https://www.python.org/downloads/) 3.11 ou superior, internet e um acesso **somente leitura** ao banco do PEC, autorizado e fornecido pela TI da FMS.

1. Baixe o projeto: `git clone` deste repositório ou, no GitHub, **Code > Download ZIP**.
2. Dê dois cliques em **`Instalar sistema.bat`**. Ele cria o ambiente `.venv` e instala as dependências com versões fixas. Pode rodar de novo a qualquer momento, por exemplo depois de atualizar o projeto.
3. Copie `.env.example` para `.env` e preencha `PGHOST`, `PGPORT`, `PGDATABASE`, `PGUSER` e `PGPASSWORD` com o acesso somente leitura. A senha fica só nesse arquivo, que nunca vai para o Git.
4. Antes da primeira produção real, confira o banco com [verificar_banco_real.md](docs/operacao/verificar_banco_real.md).

A unidade já vem configurada em `config/caps_ad.yml`; para outra, veja [configuracao.md](docs/operacao/configuracao.md). Para desenvolver, veja [CONTRIBUTING.md](CONTRIBUTING.md#ambiente).

## Uso

### Pela tela

Dois cliques em **`Abrir sistema.bat`**. A tela abre numa janela própria e funciona só neste computador.

- **Produção:** escolha o mês, use **Atualizar base do CNES** (uma vez por mês), clique em **Buscar dados do PEC** e confira o que impede gerar. Depois, **Gerar arquivos** e **Abrir pasta**.
- **Glosas:** quando o faturamento apontar um erro, procure o registro, corrija o campo e salve. Com todas corrigidas, gere de novo a produção completa do mês e reenvie os arquivos. A correção fica só neste computador e não muda o PEC: corrija lá também.

### Pelo terminal

Na pasta do projeto, `.venv\Scripts\python -m pec_bpa_raas <comando>`:

| Comando | Para quê |
|---|---|
| `tela` | Abre a tela (o mesmo que `Abrir sistema.bat`) |
| `raas --unidade U --competencia AAAAMM [--validar-apenas]` | Valida ou gera a RAAS-PSI |
| `bpa --unidade U --competencia AAAAMM [--validar-apenas]` | Valida ou gera o BPA (BPA-C e BPA-I) |
| `cnes --unidade U --competencia AAAAMM` | Atualiza a base do CNES da unidade (uma vez por mês) |
| `sigtap [--competencia AAAAMM]` | Baixa a tabela do SIGTAP (normalmente ela se atualiza sozinha) |
| `diagnostico --unidade U --competencia AAAAMM` | Mostra onde o PEC grava os procedimentos do mês, só com códigos e contagens |

Exemplo, para a competência 10/2026:

```bat
.venv\Scripts\python -m pec_bpa_raas raas --unidade caps_ad --competencia 202610 --validar-apenas
.venv\Scripts\python -m pec_bpa_raas bpa --unidade caps_ad --competencia 202610
```

Cada comando tem a própria ajuda: `--help`.

### O que sai

Tudo fica em `saida/<unidade>/<competência>/`: os arquivos de produção e os relatórios `relatorio_raas.txt` e `relatorio_bpa.txt`.

- **Com qualquer erro bloqueante, o arquivo não é gerado.** O arquivo de uma geração anterior sai da pasta do mês e vai para `anteriores/`, para não ser enviado por engano. Nada é apagado.
- Os arquivos de produção têm dados de pacientes: não copie para fora do computador da unidade, a não ser para a entrega à FMS.

Rotina mensal passo a passo e o que fazer com cada código do relatório: [manual de uso](docs/operacao/uso.md).

## Documentação

| Para quem | Comece por |
|---|---|
| Gera a produção | [Manual de uso](docs/operacao/uso.md) · [Configurar uma unidade](docs/operacao/configuracao.md) · [Testar a importação](docs/operacao/teste_importacao.md) |
| Acompanha o projeto | [Situação e próximos passos](docs/situacao.md) · [Decisões](docs/decisoes.md) · [Pendências com a FMS](docs/pendencias_fms.md) · [Mudanças por versão](CHANGELOG.md) |
| Cuida do acesso ao banco | [Verificar o banco real](docs/operacao/verificar_banco_real.md) · [Segurança e LGPD](SECURITY.md) |
| Desenvolve | [Como contribuir](CONTRIBUTING.md) · [Arquitetura](docs/arquitetura.md) · [Requisitos](docs/requisitos.md) · Layouts da [RAAS](docs/especificacao/layout_raas.md) e do [BPA](docs/especificacao/layout_bpa.md) |

Todos os documentos: [docs/README.md](docs/README.md).

**[Wiki do projeto](wiki/README.md):** a história completa, o contexto do SUS, tutoriais passo a passo, capturas de tela, FAQ, glossário, a API local, a operação e o roadmap até o prontuário único.

## Organização do repositório

| Pasta | Conteúdo |
|---|---|
| `src/pec_bpa_raas/` | Código: núcleo comum (`core/`), `raas/`, `bpa/`, tela (`interface/`), comandos auxiliares (`ferramentas/`), consultas ao PEC (`sql/`) e layouts (`layouts/`) |
| `config/` | Uma configuração por unidade |
| `dados/` | SIGTAP e BDSIA (públicos); a base do CNES e as correções de glosa ficam fora do Git |
| `tests/`, `tools/`, `db_simulado/` | Testes, ferramentas de desenvolvimento e o banco fictício de teste |
| `docs/` | Documentação: a fonte da verdade |
| `wiki/` | Wiki do projeto: explica, conta a história e ensina |
| `saida/`, `referencia_real/` | Arquivos gerados e arquivos reais: só neste computador, fora do Git |

Como as partes se encaixam: [arquitetura.md](docs/arquitetura.md).

## Desenvolvimento

```bat
.venv\Scripts\python -m pip install -r requirements-dev.txt
.venv\Scripts\python -m pip install --no-deps -e .
.venv\Scripts\python -m pytest
.venv\Scripts\ruff check src tests tools
.venv\Scripts\python tools\verifica_seguranca.py --todos
```

Os testes de banco usam o [banco simulado](docs/operacao/banco_simulado.md) e são pulados sem ele. Em todo pull request e envio à `main`, a CI confere segurança, lint e testes no Linux (com banco simulado) e no Windows. As mudanças entram por ramo e pull request, como descrito em [CONTRIBUTING.md](CONTRIBUTING.md#fluxo-de-trabalho).
