# Instalação local

## Na unidade (Windows)

### 1. Baixar o projeto

Uma das duas formas:

- **Com Git:** `git clone` do repositório, numa pasta de nome curto, como `D:\SISTEMA_arquivo`.
- **Sem Git:** no GitHub, **Code > Download ZIP**, e extrair. O instalador funciona sem Git; só o gancho de commit, que é de desenvolvimento, fica de fora.

### 2. Rodar o instalador

Dois cliques em **`Instalar sistema.bat`**. Ele:

1. procura o Python (o lançador `py -3`, se existir, ou `python`) e exige a versão 3.11 ou superior;
2. cria o ambiente `.venv`, se ainda não existir;
3. instala as dependências com as versões fixas de `requirements.txt`;
4. instala o próprio sistema em modo editável (`pip install --no-deps -e .`);
5. ativa o gancho de commit (`git config core.hooksPath .githooks`), quando há Git;
6. lembra de criar o `.env`, se ele ainda não existir.

O instalador pode ser rodado de novo a qualquer momento, por exemplo depois de atualizar o projeto. Mensagens possíveis:

| Mensagem | O que fazer |
|---|---|
| "Sistema instalado. Para abrir: dois cliques em "Abrir sistema.bat"." | Pronto |
| "Python 3.11 ou superior nao encontrado." | Instalar o Python pelo site python.org e rodar de novo |
| "Nao foi possivel instalar. Confira a internet e tente de novo." | Conferir a internet; ver [Solução de problemas](solucao_de_problemas.md) |

### 3. Criar o `.env`

Copie `.env.example` para `.env` e preencha com o acesso **somente leitura** fornecido pela TI da FMS:

```ini
PGHOST=endereco_do_servidor
PGPORT=5432
PGDATABASE=nome_do_banco
PGUSER=usuario_leitura
PGPASSWORD=senha
```

O `.env` fica só neste computador: está no `.gitignore` e o gancho de commit o bloqueia. Detalhes em [Variáveis de ambiente](variaveis_de_ambiente.md).

### 4. Conferir a instalação

```bat
.venv\Scripts\python -m pec_bpa_raas --version
.venv\Scripts\python -m pec_bpa_raas --help
```

A primeira linha mostra a versão (por exemplo, `0.4.0`); a segunda, os comandos disponíveis.

### 5. Antes da primeira produção real

1. Verifique o banco real com [verificar_banco_real.md](../../docs/operacao/verificar_banco_real.md).
2. Confira a configuração da unidade ([Configuração da unidade](configuracao_da_unidade.md)).
3. Faça o teste de importação ([Tutoriais](../4_uso/tutoriais.md)).

### 6. Abrir

Dois cliques em **`Abrir sistema.bat`**. Ele confere se o ambiente está instalado (senão, mostra "Falta instalar o sistema") e abre a tela sem janela de terminal. Uso em [Guia do usuário](../4_uso/guia_do_usuario.md).

## Atualizar

1. Atualize o código: `git pull` (ou baixe o ZIP novo e substitua os arquivos, **preservando** `.env`, `config/`, `dados/` e `saida/`).
2. Rode `Instalar sistema.bat` de novo.
3. Confira a versão com `--version` e leia as [notas de versão](../9_comunidade/notas_de_versao.md).

Detalhes, inclusive como voltar à versão anterior, em [Processo de implantação](../8_operacao/deploy.md) e [Reversão](../8_operacao/rollback.md).

## Remover

O sistema não instala nada fora da própria pasta, exceto o Python. Para remover, apague a pasta. Antes, faça cópia de segurança do que não está no Git e ainda importa ([Backup e recuperação](../8_operacao/backup_e_recuperacao.md)):

- `dados/complementos/`: correções de glosa e documentos digitados, que têm dados pessoais;
- `saida/`: os arquivos de produção já entregues, se a unidade precisar guardá-los;
- `.env`, se não for fácil pedir o acesso de novo à TI.

## Para desenvolvimento

```bat
python -m venv .venv
.venv\Scripts\python -m pip install -r requirements-dev.txt
.venv\Scripts\python -m pip install --no-deps -e .
git config core.hooksPath .githooks
```

Em Linux ou macOS, troque `.venv\Scripts\python` por `.venv/bin/python`. O pacote fica em modo editável: mudanças em `src/` valem na hora. Para os testes de banco, suba o banco simulado ([Configuração via Docker](docker.md)). Fluxo de trabalho em [Guia de contribuição](../7_desenvolvimento/guia_de_contribuicao.md).

Conferência do ambiente de desenvolvimento:

```bat
.venv\Scripts\python -m pytest
.venv\Scripts\ruff check src tests tools
.venv\Scripts\python tools\verifica_seguranca.py --todos
```

## Leia também

- [Pré-requisitos do sistema](pre_requisitos.md)
- [Variáveis de ambiente](variaveis_de_ambiente.md)
- [Solução de problemas](solucao_de_problemas.md)

<!-- navegação: gerada por tools/gera_navegacao_wiki.py a partir de _Sidebar.md; não edite à mão -->

---

[← Pré-requisitos do sistema](pre_requisitos.md) · [Início](../README.md) · [Índice](../_Sidebar.md) · [Configuração via Docker →](docker.md)

<sub>Wiki do PEC → BPA e RAAS · sem dados de pacientes (LGPD) · em caso de divergência, valem os documentos de docs/</sub>
<!-- fim da navegação -->
