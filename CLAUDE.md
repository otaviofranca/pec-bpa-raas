# PROMPT PARA O CLAUDE NO VS CODE — Sistemas PEC → BPA e PEC → RAAS

> Como usar: abra a pasta do projeto no VS Code, crie `docs/` e `referencia_real/` (ver seção 2), cole o texto abaixo da linha `=== COPIAR DAQUI ===` no Claude Code. Peça para ele gravar o conteúdo também em um arquivo `CLAUDE.md` na raiz do projeto (assim ele relê as regras em toda sessão).

=== COPIAR DAQUI ===

# Contexto

Sou profissional de um CAPS em Teresina (PI) que está migrando para o PEC e-SUS APS. A produção precisa chegar à Fundação Municipal de Saúde (FMS) em dois formatos de exportação do DATASUS:

1. **BPA** (Boletim de Produção Ambulatorial, BPA-C consolidado e BPA-I individualizado) — arquivo `PAxxxxxx.mmm`
2. **RAAS-PSI** (Registro das Ações Ambulatoriais de Saúde – Psicossocial) — arquivo `AAxxxxxx.mmm`

(`xxxxxx` = 6 primeiros dígitos do CNES; `mmm` = JAN, FEV, MAR, ABR, MAI, JUN, JUL, AGO, SET, OUT, NOV, DEZ.)

Quero **dois sistemas (um módulo para cada)**, no mesmo repositório, que leiam os dados do banco do PEC (PostgreSQL) e gerem os arquivos de exportação, prontos para importar nos sistemas oficiais (BPA-Mag e RAAS3). O projeto deve ser **escalável para outras unidades**: tudo que for específico da unidade (CNES, CNPJ, órgão, sigla, destino, competência, caminhos) vem de configuração, nunca fixo no código.

# Regras inegociáveis

1. **Os layouts oficiais são a fonte da verdade.** Estão em `docs/` (PDF + texto extraído). Nunca invente posição, tamanho ou domínio de campo. Em caso de dúvida, pare e pergunte.
2. **Nunca invente tabelas ou colunas do PEC.** Antes de escrever qualquer SQL, rode (somente leitura) consultas ao `information_schema` do banco real e/ou leia o esquema documentado em `docs/` e me mostre o mapeamento proposto para eu confirmar. Campo exigido pelo layout que **não existe** no PEC deve ser listado como "não existe no PEC" e resolvido com configuração, tabela auxiliar (CSV) ou regra explícita — jamais com valor chutado.
3. **Banco somente leitura.** Usuário de leitura apenas, nada de INSERT/UPDATE/DELETE/DDL. Preferencialmente rodar contra uma cópia/réplica do banco. Credenciais só em `.env` (fora do Git).
4. **LGPD.** Dados reais de pacientes (banco, arquivos de produção reais, saídas geradas) **nunca** vão para o Git, para logs, para mensagens de erro ou para esta conversa. Crie `.gitignore` desde o primeiro commit (`.env`, `referencia_real/`, `saida/`, `*.csv` de dados, `*.JAN`…`*.DEZ`). Logs mostram apenas contagens e IDs técnicos, nunca nome/CNS/CPF/endereço. Testes usam **somente dados fictícios/anonimizados**.
5. **Não gerar arquivo quando houver erro bloqueante.** Validar tudo antes; produzir relatório de erros/avisos por registro (identificado por ID interno, sem dados pessoais) e só gravar o arquivo final se não houver erro bloqueante.
6. Trabalhe em etapas pequenas, rode os testes a cada etapa e me mostre o que fez antes de seguir para a próxima.

# Entradas disponíveis

- `docs/layout_bpa.pdf` — Layout de Exportação do BPA **atual**.
- `docs/layout_raas.pdf` — Layout de Exportação da RAAS **atual** (agosto/2026).
- `docs/raas_leia_me.pdf` — notas do RAAS3 (03.00 em 05/11/2026 e 03.01 em 06/11/2026).
- `referencia_real/` — **arquivos de produção reais** (já no formato de exportação, de 2020/2021). **Contêm dados pessoais: ficam só na minha máquina, fora do Git. Não imprima o conteúdo das linhas; analise apenas a estrutura.**
- `gerar_raas.py` — protótipo de gerador RAAS (lê CSVs, valida, monta o TXT, calcula o campo de controle). Reaproveite as funções de formatação/validação (CNS, CPF, DV do IBGE, campo de controle). **Atenção:** os formatos de CSV desse protótipo foram definidos por conveniência, não vêm do PEC; devem ser substituídos pela extração real do banco.

# O que descobrimos sobre os layouts (confira nos PDFs)

**Arquivos reais de referência são do layout ANTIGO** (2020/2021) e os layouts atuais são maiores. Eles servem para validar *estrutura, ordem das linhas, CRLF, convenções de nome e lógica do campo de controle*, mas **não** são byte-a-byte comparáveis com a saída do layout atual:

| Linha | Real (sem CRLF) | Layout atual (com CRLF) |
|---|---|---|
| BPA 01 cabeçalho | 126 | 132 |
| BPA 02 (BPA-C) | 48 | 50 |
| BPA 03 (BPA-I) | 338 | 353 |
| RAAS 01 cabeçalho | 144 | 159 |
| RAAS 15 paciente | 395 | 409 |
| RAAS 16 ação | 99 | 112 |

(Os números reais acima são o que medi nos arquivos sem contar CR+LF; some 2 para comparar com o layout.) Os arquivos reais mostram: terminador CR+LF; BPA-C tem linhas `02` (uma por folha/procedimento/CBO/idade) e BPA-I linhas `03`; RAAS tem 1 linha `15` por paciente seguida de linhas `16` das ações; cabeçalho `#BPA#` / `#RAS#` com competência AAAAMM.

**Novidades do BPA atual que o antigo não tinha:** BPA-I passa a ter CPF do paciente (pos. 339–349), situação de rua (350, N/S, válido a partir da competência 12/2024) e sem CPF/registro civil (351, N/S, válido a partir da competência 07/2026); regra: identificar o paciente por **CPF ou CNS, nunca os dois**.

**Campo de controle (BPA e RAAS):** (soma dos códigos de procedimento + quantidades) mod 1111, + 1111. Na RAAS, soma também CNES + CNS das linhas 15 — conferir no PDF. Valide a fórmula contra os arquivos reais (esse é um bom teste: recalcular o controle dos arquivos reais e comparar com o do cabeçalho).

# Tarefas, em ordem

**Etapa 0 — Inspeção (sem escrever código de produção)**
1. Extraia o texto dos PDFs de `docs/` e gere `docs/layout_bpa.md` e `docs/layout_raas.md` com tabelas posição-a-posição. Compare com o que está acima e me aponte divergências.
2. Analise `referencia_real/` (**só estrutura**): tipos de linha, comprimentos, contagens, nomes de arquivo, cabeçalhos, e se o campo de controle recalculado bate com o do cabeçalho. Não exiba dados pessoais.
3. **Analise o repositório `esus-mapeamento-sql` (a pasta aberta no VS Code, ou a pasta indicada por mim em `repos/esus-mapeamento-sql`).** Leia o README, o esquema/tabelas e as consultas existentes. Faça um inventário: quais tabelas e colunas do PEC ele documenta (cidadão, profissional, unidade/CNES, equipe/INE, atendimento individual, procedimentos SIGTAP, CID/CIAP, CBO, datas) e para qual versão do PEC o mapeamento foi feito. Gere `docs/inventario_esus_mapeamento.md` com: (a) o que já cobre campos de BPA/RAAS, (b) o que falta, (c) o que parece desatualizado ou duvidoso. Esse repositório é **ponto de partida**, não verdade absoluta: toda tabela/coluna que você for usar nas consultas deve ser confirmada no banco real do CAPS (passo seguinte) e na versão do PEC instalada. Reaproveite as consultas dele como base das extrações, citando de qual arquivo vieram.
4. Crie um script `tools/inspeciona_banco.py` que conecta (somente leitura) ao PostgreSQL do PEC via variáveis de ambiente e imprime: versão do PEC (se houver tabela de versão), lista de tabelas `tb_*`, `tb_fat_*`, `tb_dim_*`, `tb_cds_*` e suas colunas. Eu rodo e devolvo o resultado.

**Etapa 1 — Mapeamento (documento, sem código ainda)**
Com o inventário do `esus-mapeamento-sql` e o resultado da inspeção do banco (Etapa 0), produza `docs/mapeamento_bpa.md` e `docs/mapeamento_raas.md`: para **cada campo do layout** → tabela.coluna do PEC (ou "não existe no PEC → solução proposta"), transformação, e se é obrigatório. Marque o que é incerto. **Pare e espere minha confirmação.**
Pontos de atenção conhecidos do PEC: datas em `tb_fat_*` como inteiro `co_dim_tempo` (AAAAMMDD) ligado a `tb_dim_tempo`; duplicação ao juntar subfatos; mesma pessoa repetida no DW (usar `tb_cidadao`/CNS mais recente, deduplicar); procedimentos em SIGTAP e CBO/CNES/INE vindos das dimensões de profissional/unidade/equipe; CID10/CIAP2 vêm de problemas/condições avaliados; verificar de onde vem o "caráter do atendimento", "origem", "destino", "tipo de droga" (RAAS) — provavelmente **não** existem no PEC.

**Etapa 2 — Núcleo comum (`core/`)**
Biblioteca para: montar linhas de largura fixa a partir de especificação (nome, início, fim, tipo NUM/ALFA, default, obrigatório), validação de CNS/CPF/CNES/CBO/IBGE (com DV)/CID/SIGTAP, normalização de texto (maiúsculas, sem acento, caracteres permitidos), campo de controle, CRLF, nomes de arquivo (`PAxxxxxx.mmm`, `AAxxxxxx.mmm`), encoding (confirmar nos reais; provavelmente ASCII/Latin-1), relatório de erros. Specs dos layouts em arquivos de dados (YAML/JSON) gerados dos PDFs, não espalhados no código.

**Etapa 3 — Sistema RAAS (`raas/`)**
Extração SQL → validação → TXT. Config por unidade (`config/<unidade>.yml`). CLI: `python -m raas --unidade caps_ad --competencia 202610 --validar-apenas` e sem a flag para gerar. Relatório de pendências para eu corrigir no cadastro do PEC. Seguir as regras de pendência do RAAS3 (leia o `raas_leia_me`).

**Etapa 4 — Sistema BPA (`bpa/`)**
Mesmo padrão. Decidir comigo, por procedimento SIGTAP, se vai em BPA-C (consolidado) ou BPA-I (individualizado), conforme a exigência da FMS. Gerar linhas 02/03 com folhas (máx. de linhas por folha conforme o layout) e sequência.

**Etapa 5 — Testes**
- Unitários dos validadores e do montador de linhas (dados fictícios).
- Teste de "ida e volta": parsear os arquivos de `referencia_real/` com as specs **do layout antigo** e checar que os campos fazem sentido e o controle recalculado bate (valida minha leitura do layout).
- Teste de ponta a ponta com um banco PostgreSQL fictício de teste (script que cria um schema mínimo com dados inventados).
- Verificação final manual: importar o arquivo gerado no BPA-Mag / RAAS3 em ambiente de teste, com a TI da FMS e backup.

**Etapa 6 — Documentação**
`README.md` com instalação, `.env.example`, como configurar nova unidade, como rodar, como interpretar o relatório de erros, e o aviso de LGPD.

# Como quero que você trabalhe

- Português nas mensagens, comentários e documentação.
- Python 3.11+, `psycopg` (ou `psycopg2`), `pyyaml`, `pytest`. Sem frameworks pesados. Código simples e legível; funções pequenas.
- Antes de cada etapa, diga em 3–5 linhas o que vai fazer. Ao final, o que mudou e o que falta.
- Se algo exigir decisão minha (ex.: qual procedimento vai em BPA-C vs BPA-I, qual valor padrão usar para campo ausente no PEC), **pergunte** em vez de assumir.
- Comece agora pela **Etapa 0**.

# Estado do projeto e decisões já tomadas

- Etapas 0 a 6 feitas, exceto a importação manual no BPA-Mag e no RAAS3 (roteiro em `docs/teste_importacao.md`), que depende do PEC real. `tests/test_referencia_real.py` lê `referencia_real/` e só pode expor contagens e nomes de campo; não rodar com `pytest -l`. O banco real do PEC ainda não está acessível: o trabalho usa o **banco SIMULADO** (`db_simulado/`, `docs/banco_simulado.md`). Antes de usar o real, seguir `docs/verificar_banco_real.md`.
- A conexão fica só no `.env`; cada consulta fica em um arquivo de `sql/`. `tools/popula_banco_ficticio.py` é o único script que grava, e só no banco simulado.
- Origem na RAAS linha 16: `EXT`, em configuração por unidade, pendente de confirmação da FMS.
- Cabeçalho da RAAS: segue o PDF atual (159 posições), configurável em `layout_overrides`. Só o teste de importação no RAAS3 decide.
- RAAS de janeiro: pendência em `docs/pendencias_fms.md`.
- Autorização na RAAS: em branco no CAPS (`layout_overrides`); ação com atributo 036 no SIGTAP é erro bloqueante.
- INE no BPA-I: `bpa.preenche_ine` por unidade. `true` na Atenção Primária (obrigatório); `false` fora dela, como no CAPS (em branco).
- A unidade não fará digitação por paciente: sem CSV complementar. Tudo que for por paciente vem do PEC, direto ou por regra explícita (status REGRA em `docs/mapeamento_raas.md`), sujeita à aprovação da FMS.
- Origem do paciente na RAAS: `01` (demanda espontânea) para todos, em `raas.origem_padrao`. Códigos oficiais vêm do SIGTAP (automático com `sigtap_automatico: true`; manual em `tools/atualiza_sigtap.py`) e das Portarias 719/2007 e 384/2010; não contar códigos em `referencia_real/`.
- Nacionalidade: brasileira (`010`) para todos, em `nacionalidade_padrao` (BPA e RAAS), confirmado pelo responsável.
- Foco inicial: CAPS AD II de Teresina, `config/caps_ad.yml`, só os procedimentos de `procedimentos_permitidos`. O restante vira aviso no relatório. Local da ação sempre C (`raas.local_padrao`).
- BDSIA da RAAS: `versao_bdsia: auto` busca a última revisão da competência no FTP do DATASUS a cada execução (`core/bdsia.py`). Competência sem versão publicada é erro bloqueante.
- CNES: `conferir_cnes: true` cruza profissional, CBO e serviço com a última base salva (`core/cnes.py`), só com avisos. A base vem do FTP oficial por `tools/atualiza_cnes.py`, uma vez por mês (cerca de 15 minutos). `dados/cnes/` guarda CNS e CBOs e fica fora do Git. Não usar os endpoints internos do site do CNES.
- Janela do Windows: `interface/` (tkinter), aberta por `Abrir sistema.bat`; só chama os comandos de RAAS, BPA e CNES.
- O SIGTAP é sempre a referência para código, nome e instrumento de procedimento, acima de listas ou textos externos.

=== FIM ===

---

## Antes de colar — checklist rápido (para você)

1. Na pasta do projeto: `docs/` com os 3 PDFs (BPA, RAAS, leia-me RAAS) e `referencia_real/` com a PRODUÇÃO (extrair o .rar). Copie também o `gerar_raas.py`.
2. Crie o `.gitignore` **antes** do primeiro commit (o próprio Claude fará, mas confira): `referencia_real/`, `saida/`, `.env`.
3. Peça à TI da FMS: (a) autorização formal de acesso ao banco do PEC do CAPS; (b) um usuário PostgreSQL só de leitura; (c) idealmente uma cópia/réplica; (d) a versão do PEC instalada.
4. Defina com a FMS: quais procedimentos vão em BPA-C e quais em BPA-I, e quem recebe o arquivo (destino M/E no cabeçalho).
5. Não cole dados reais de pacientes no chat do Claude; para dúvidas, descreva a estrutura.
