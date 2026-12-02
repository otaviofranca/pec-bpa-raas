# Segurança e proteção de dados (LGPD)

O sistema lê dados de saúde de pacientes, que a LGPD (Lei 13.709/2018) classifica como **dados pessoais sensíveis** (art. 5º, II, e art. 11). Este documento reúne as regras e as proteções. Ele vale para quem usa, para quem desenvolve e para assistentes de IA.

## Regras

1. **Acesso mínimo.** O banco do PEC é acessado só para leitura, com usuário próprio, de preferência numa cópia ou réplica, com autorização formal da FMS.
2. **Dado pessoal só onde é indispensável:** nos arquivos de produção (`saida/`), nas correções de glosa (`dados/complementos/`), na base do CNES (`dados/cnes/`) e, na tela, em memória.
3. **Nunca** em: Git, logs, mensagens de erro, relatórios do sistema, conversas com IA, e-mails de suporte.
4. **Testes só com dados fictícios.** Os arquivos reais de `referencia_real/` são lidos só para conferir estrutura e contagens.
5. **Sem contorno:** nenhuma proteção abaixo é desligada para "resolver rápido". Se uma atrapalhar, registre o problema e decida com o responsável.

## Onde estão os dados

| Dado | Onde | Proteção |
|---|---|---|
| Acesso ao banco (senha) | `.env` | Fora do Git; só neste computador |
| Arquivos de produção e relatórios | `saida/<unidade>/<competência>/` | Fora do Git; entregues só à FMS |
| Correções de glosa e CNS/CPF digitados | `dados/complementos/` | Fora do Git; não copiar nem enviar |
| CNS e CBO dos profissionais | `dados/cnes/` | Fora do Git |
| Arquivos reais antigos (2020/2021) | `referencia_real/` | Fora do Git; só estrutura |
| SIGTAP, BDSIA, configuração, código | `dados/sigtap/`, `dados/bdsia.json`, `config/`, `src/` | Públicos ou sem dado pessoal; versionados |

## Proteções no sistema

### Banco

- A conexão abre a sessão com `default_transaction_read_only=on` e confere que ficou assim; senão, recusa (`core/banco.py`).
- Limite de 120 segundos por consulta.
- Erros do driver viram mensagens sem detalhes, porque o texto original pode conter valores de pacientes.

### Relatórios e mensagens

- O relatório só aceita ID técnico (`paciente:<co_cidadao>`, `acao:<ficha>:<id>`); recusa qualquer identificador com 11 dígitos ou mais, que poderia ser CPF ou CNS (`core/relatorio.py`).
- Validadores devolvem só verdadeiro ou falso e nunca registram o valor conferido.
- Erro inesperado aparece como "detalhes omitidos (LGPD)"; o rastreamento não chega à tela.

### Tela local

- Servidor só em 127.0.0.1, em porta sorteada; não aceita conexão de outro computador.
- Senha aleatória nova a cada abertura, exigida na página inicial e em toda chamada de dados.
- Confere o endereço pedido (`Host`), contra sites que tentem se passar pelo próprio computador.
- Cabeçalhos de segurança: `Content-Security-Policy` restrita ao próprio servidor, `Cache-Control: no-store`, `X-Content-Type-Options: nosniff`, `Referrer-Policy: no-referrer`.
- Sem log de pedidos e sem rastreamento de erro; pedidos maiores que 100 KB são recusados.
- Unidade e competência são conferidas antes de virar caminho de pasta.
- Fecha sozinha 3 minutos depois que a janela é fechada.
- Nomes de pacientes aparecem só na tela, buscados no PEC na hora (exceção autorizada pelo responsável); CPF e CNS aparecem mascarados nas fichas.

**Riscos aceitos:** a senha da tela aparece na linha de comando do navegador e pode ser vista por outros programas do mesmo usuário do Windows enquanto a janela está aberta. Quem tem esse acesso já tem acesso aos arquivos da unidade; por isso o risco foi aceito.

### Arquivos gerados

- Com erro bloqueante, o arquivo não é gravado, e o arquivo de uma geração anterior sai da pasta do mês (vai para `anteriores/`), para não ser enviado por engano.

### Git

- `.gitignore` exclui tudo o que está fora do Git na tabela acima e os arquivos de produção e relatórios dos sistemas oficiais (extensões de mês, `.PRN`, `.csv`, bancos `.FDB`/`.GDB`).
- **Gancho de commit** (`.githooks/pre-commit`, ativado por `Instalar sistema.bat` ou por `git config core.hooksPath .githooks`): roda `tools/verifica_seguranca.py` no que foi preparado e bloqueia:
  - caminhos proibidos e arquivos de produção;
  - números com dígito verificador válido de CPF ou CNS, exceto os prefixos fictícios dos testes;
  - tokens do GitHub, chaves privadas e URLs de banco com senha.
  Os valores encontrados nunca são mostrados. Linha com número sabidamente fictício pode ser liberada com o comentário `lgpd: ficticio`.
- A **CI** roda a mesma verificação em todos os arquivos a cada envio, e `tests/test_verifica_seguranca.py` confere que o `.gitignore` continua protegendo os dados.
- O histórico do Git foi conferido em 01/12/2026: nenhum arquivo sensível foi versionado.

### Dependências

- Versões fixas em `requirements.txt` e `requirements-dev.txt`; faixas aceitas em `pyproject.toml`.
- As ações da CI são fixadas pelo hash do commit, não por nome de versão.
- O Dependabot avisa uma vez por mês quando há versão nova. Para receber na hora os alertas de vulnerabilidade, ative-os no GitHub, em Settings > Code security > Dependabot alerts.

### Assistentes de IA (Claude)

- Não cole dados reais no chat; descreva a estrutura.
- Ferramentas que leem arquivos reais (`tools/analisa_referencia.py`, `tests/test_referencia_real.py`) mostram só estrutura e contagens. Não rode os testes com `pytest -l`, que mostraria variáveis locais.
- As regras para o Claude Code estão em [CLAUDE.md](CLAUDE.md).

## Antes de enviar ao GitHub

- [ ] `python tools/verifica_seguranca.py --todos` sem achados.
- [ ] `git status` sem nada de `saida/`, `referencia_real/`, `dados/cnes/`, `dados/complementos/` ou `.env`.
- [ ] Testes passando.

## Se um dado pessoal for parar no Git

1. **Não envie** (`git push`).
2. Ainda não houve commit: `git restore --staged <arquivo>`.
3. Houve commit, mas não envio: `git reset --soft HEAD~1` desfaz o commit e mantém os arquivos; tire o arquivo e faça o commit de novo.
4. Já foi enviado: avise o responsável e a FMS, porque é incidente de segurança (LGPD, art. 48). Remova o arquivo de todo o histórico (`git filter-repo`), envie de novo com `--force`, peça ao suporte do GitHub a limpeza dos caches e troque qualquer senha exposta.

## Como relatar um problema de segurança

Fale direto com o responsável pelo sistema. **Não abra issue**: o repositório é público, e qualquer pessoa leria o relato. Não inclua dados de pacientes no relato: descreva o problema e onde ele acontece.
