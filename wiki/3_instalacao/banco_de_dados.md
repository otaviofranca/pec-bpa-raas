# Configuração de banco de dados

O sistema lê o banco PostgreSQL do PEC e-SUS APS **somente para leitura**. Esta página é para quem vai liberar o acesso (a TI da FMS) e para quem vai fazer a primeira conexão.

> **Regra inegociável:** nada de INSERT, UPDATE, DELETE ou DDL. Credenciais só no `.env`, fora do Git. A única ferramenta do projeto que grava em banco é o populador do banco **simulado**, e ele recusa qualquer outro banco.

## O que pedir à TI da FMS

1. **Autorização formal** de acesso ao banco do PEC do CAPS.
2. Um **usuário PostgreSQL só de leitura**, exclusivo do sistema.
3. De preferência, acesso a uma **cópia ou réplica**, e não ao banco de produção.
4. A **versão do PEC** instalada e a versão do PostgreSQL.
5. O **horário da carga noturna** do armazém de dados, para fechar a competência depois dela.

## Papel somente leitura: exemplo

O banco simulado cria o papel de leitura assim (`db_simulado/02_papel_leitura.sql`):

```sql
CREATE ROLE pec_leitura LOGIN PASSWORD 'leitura_simulado';
GRANT USAGE ON SCHEMA public TO pec_leitura;
GRANT SELECT ON ALL TABLES IN SCHEMA public TO pec_leitura;
```

No banco real, a TI pode seguir o mesmo modelo, com nome e senha próprios e o esquema correto do PEC. Duas opções reforçam a segurança:

- **Mínimo privilégio:** conceder `SELECT` só nas 26 tabelas que o sistema usa ([O PEC e-SUS APS](../2_contexto/pec_esus_aps.md#as-tabelas-usadas)), em vez de todas.
- **Somente leitura no próprio papel:** `ALTER ROLE <usuario> SET default_transaction_read_only = on`. O sistema já abre a sessão assim e confere a cada conexão, mas a proteção no banco vale para qualquer programa que use o mesmo usuário.

> Os comandos acima são um **exemplo a adaptar pela TI**: o esquema e os nomes das tabelas do PEC instalado precisam ser confirmados.

## Proteções do lado do sistema

| Proteção | Como |
|---|---|
| Sessão somente leitura | `default_transaction_read_only=on` na abertura; conferida com `SHOW transaction_read_only`; sem isso, a conexão é recusada |
| Tempo limite | 120 segundos por consulta; 10 segundos para conectar |
| Consultas conhecidas | Cada consulta fica num arquivo de `src/pec_bpa_raas/sql/`, com cabeçalho de título, status, tabelas e parâmetros. Não há SQL montado a partir de texto do usuário |
| Parâmetros | Passados ao driver (`%(cnes)s`, `%(inicio)s`, `%(fim)s`), nunca concatenados |
| Mensagens | Erros do driver viram mensagens sem detalhes, porque o texto original pode trazer valores de pacientes |

## Primeira conexão com o banco real

1. Preencha o `.env` com o acesso recebido ([Variáveis de ambiente](variaveis_de_ambiente.md)).
2. **Inspecione a estrutura:**

   ```bat
   .venv\Scripts\python tools\inspeciona_banco.py
   ```

   A ferramenta lê **só o catálogo** do banco (tabelas, colunas e tipos), nunca dados de pacientes, e grava `inspecao_banco.txt`, que fica fora do Git. Funciona sozinha, com `psycopg` ou `psycopg2`, e pode ser entregue à TI para rodar.
3. Compare o resultado com `db_simulado/01_schema.sql` e ajuste o que divergir nos arquivos de `sql/` e nos mapeamentos, sem mudar o código. Troque o status do cabeçalho de cada consulta conferida de SIMULADO para confirmada.
4. **Antes de gerar produção real**, responda à dúvida do procedimento do atendimento individual:

   ```bat
   .venv\Scripts\python -m pec_bpa_raas diagnostico --unidade caps_ad --competencia AAAAMM
   ```

   A saída tem só códigos de procedimento e contagens, por fonte: consulta (avaliado e solicitado) e ficha de procedimentos.
5. Siga o restante de [verificar_banco_real.md](../../docs/operacao/verificar_banco_real.md): onde a produção do CAPS está registrada, valores que o banco simulado apenas supôs, fontes das regras da RAAS, pessoas e carga.

## O banco simulado

Enquanto não há acesso ao PEC real, as consultas rodam num banco fictício, com o esquema inferido do mapa `esus-mapeamento-sql`:

| Item | Valor |
|---|---|
| Endereço | 127.0.0.1, porta 55432 |
| Banco | `pec_simulado` |
| Dono (só para criar e popular) | `simulado` / `simulado` |
| Leitura (sistema e testes) | `pec_leitura` / `leitura_simulado` |

Como subir: [Configuração via Docker](docker.md) ou [banco_simulado.md](../../docs/operacao/banco_simulado.md).

> O banco simulado prova que as consultas funcionam com o esquema do mapa, **não** que o PEC do CAPS seja igual.

## Problemas de conexão

| Sintoma | Causa provável | O que fazer |
|---|---|---|
| Mensagem dizendo que falta `PGHOST`, `PGDATABASE` ou `PGUSER` | `.env` ausente ou incompleto | Criar ou completar o `.env` |
| Conexão recusada ou esgotada | Servidor fora do ar, porta bloqueada ou endereço errado | Conferir com a TI a rede e a porta |
| Recusa por a sessão não estar somente leitura | O servidor ou o usuário impedem a opção | Falar com a TI; o sistema não roda sem somente leitura |
| Consulta interrompida por tempo | Consulta acima de 120 segundos | Conferir índices e carga do servidor com a TI; registrar no [verificar_banco_real.md](../../docs/operacao/verificar_banco_real.md#carga-e-operação) |
| Testes de banco pulados | Variáveis `PG*` não definidas no terminal | Definir as variáveis ([Variáveis de ambiente](variaveis_de_ambiente.md)) |

## Leia também

- [O PEC e-SUS APS](../2_contexto/pec_esus_aps.md)
- [Mapeamento do PEC](../5_tecnico/mapeamento_pec.md)
- [Segurança e autenticação](../5_tecnico/seguranca.md)

<!-- navegação: gerada por tools/gera_navegacao_wiki.py a partir de _Sidebar.md; não edite à mão -->

---

[← Variáveis de ambiente](variaveis_de_ambiente.md) · [Início](../README.md) · [Índice](../_Sidebar.md) · [Configuração da unidade →](configuracao_da_unidade.md)

<sub>Wiki do PEC → BPA e RAAS · sem dados de pacientes (LGPD) · em caso de divergência, valem os documentos de docs/</sub>
<!-- fim da navegação -->
