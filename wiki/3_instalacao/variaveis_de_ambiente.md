# Variáveis de ambiente

O sistema lê o acesso ao banco de variáveis de ambiente. Nenhuma senha fica no código ou na configuração das unidades.

## Acesso ao banco do PEC: `PG*`

Usadas pelo sistema, pela tela, pelos comandos e pelos testes.

| Variável | Obrigatória | Padrão | Conteúdo |
|---|:-:|---|---|
| `PGHOST` | Sim | — | Endereço do servidor do PostgreSQL |
| `PGPORT` | Não | `5432` | Porta |
| `PGDATABASE` | Sim | — | Nome do banco |
| `PGUSER` | Sim | — | Usuário **somente leitura** |
| `PGPASSWORD` | Não | — | Senha do usuário |

Se faltar `PGHOST`, `PGDATABASE` ou `PGUSER`, a conexão é recusada com uma mensagem que diz qual falta. Sem elas, os testes da marca `banco` são pulados.

Além do que vem das variáveis, a conexão sempre abre a sessão com:

| Opção | Efeito |
|---|---|
| `default_transaction_read_only=on` | Sessão somente leitura; o sistema confere com `SHOW transaction_read_only` e recusa se não estiver |
| `statement_timeout=120000` | Nenhuma consulta passa de 120 segundos |
| `connect_timeout=10` | Desiste de conectar depois de 10 segundos |

## O arquivo `.env`

Na raiz do projeto, o `.env` guarda as variáveis `PG*` da unidade. O modelo é o `.env.example`:

```ini
# Use um usuário SOMENTE LEITURA, de preferência em uma cópia ou réplica do PEC, com autorização da FMS.
PGHOST=endereco_do_servidor
PGPORT=5432
PGDATABASE=nome_do_banco
PGUSER=usuario_leitura
PGPASSWORD=senha
```

Regras do `.env`:

- **Nunca versione.** Está no `.gitignore`, e o gancho de commit e a CI bloqueiam `.env` e `.env.*`, exceto o `.env.example`.
- **O ambiente tem prioridade.** O `.env` não sobrescreve uma variável já definida no terminal. Assim dá para apontar, só numa sessão, para o banco simulado sem editar o arquivo.
- Formato simples: `CHAVE=valor`, uma por linha; linhas vazias e começadas por `#` são ignoradas; aspas em volta do valor são retiradas.

Para trocar de banco (por exemplo, do simulado para o real), altere só o `.env`.

## Banco simulado: as mesmas `PG*`, com outros valores

```powershell
$env:PGHOST = "127.0.0.1"; $env:PGPORT = "55432"; $env:PGDATABASE = "pec_simulado"
$env:PGUSER = "pec_leitura"; $env:PGPASSWORD = "leitura_simulado"
```

As mesmas linhas estão comentadas no `.env.example`.

## Populador do banco simulado: `SIMULADO_PG*`

`tools/popula_banco_ficticio.py` usa variáveis próprias, **nunca as `PG*`**, para não correr o risco de escrever no banco que está no `.env`.

| Variável | Padrão |
|---|---|
| `SIMULADO_PGHOST` | `127.0.0.1` |
| `SIMULADO_PGPORT` | `55432` |
| `SIMULADO_PGDATABASE` | `pec_simulado` |
| `SIMULADO_PGUSER` | `simulado` |
| `SIMULADO_PGPASSWORD` | `simulado` |

Mesmo assim, o populador recusa qualquer banco que não seja o `pec_simulado` com a tabela marcadora do ambiente simulado.

## Outras

| Variável | Onde | Para quê |
|---|---|---|
| `PYTHONIOENCODING=utf-8` | Gancho de commit (`.githooks/pre-commit`) | Acentos corretos nas mensagens do verificador de segurança no terminal do Windows |

## Na CI

O job Linux define as `PG*` apontando para o PostgreSQL de serviço, com o usuário `pec_leitura`, e usa `PGUSER=simulado` só no passo que carrega o esquema ([Pipeline de CI/CD](../8_operacao/ci_cd.md)).

## Leia também

- [Configuração de banco de dados](banco_de_dados.md)
- [Configuração via Docker](docker.md)
- [Segurança e autenticação](../5_tecnico/seguranca.md)

<!-- navegação: gerada por tools/gera_navegacao_wiki.py a partir de _Sidebar.md; não edite à mão -->

---

[← Configuração via Docker](docker.md) · [Início](../README.md) · [Índice](../_Sidebar.md) · [Configuração de banco de dados →](banco_de_dados.md)

<sub>Wiki do PEC → BPA e RAAS · sem dados de pacientes (LGPD) · em caso de divergência, valem os documentos de docs/</sub>
<!-- fim da navegação -->
