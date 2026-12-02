# Histórico de mudanças

Mudanças visíveis do sistema, da mais recente para a mais antiga. Formato baseado no [Keep a Changelog](https://keepachangelog.com/pt-BR/1.1.0/); versões no [versionamento semântico](https://semver.org/lang/pt-BR/), em `0.x` enquanto o sistema não estiver em uso real. As versões anteriores à 0.4.0 foram numeradas na reorganização de 01/12/2026, a partir do histórico do projeto.

## [Não lançado]

### Adicionado

- Wiki do projeto em `wiki/`: 72 páginas em 9 seções (projeto, contexto do SUS, instalação, uso, técnico, API local, desenvolvimento, operação e comunidade), com a história completa, capturas de tela feitas com o banco simulado e exemplos reais de comandos e da API.
- `tools/gera_navegacao_wiki.py`: rodapé de navegação das páginas da wiki, gerado do índice `wiki/_Sidebar.md`.
- `tests/test_documentacao.py`: confere os links e as âncoras de toda a documentação e da wiki, o índice da wiki e a navegação.

### Mudou

- README reescrito: o que o sistema confere antes de gerar, diagrama do fluxo, comandos do terminal numa tabela e documentação organizada por público.
- Repositório público: problema de segurança passa a ser relatado só direto ao responsável, nunca em issue (`SECURITY.md`); a wiki deixa de dizer que o repositório é privado.

## [0.4.0] - 2026-12-01

### Mudou

- **Comandos:** ponto de entrada único `python -m pec_bpa_raas <comando>`, com os comandos `tela`, `raas`, `bpa`, `cnes`, `sigtap` e `diagnostico`. Deixam de existir `python -m raas`, `python -m bpa`, `python -m interface` e os scripts `tools/atualiza_cnes.py`, `tools/atualiza_sigtap.py` e `tools/diagnostico_procedimentos.py`. `Abrir sistema.bat` continua igual para quem usa a tela.
- Código organizado como pacote em `src/pec_bpa_raas/`, com as consultas (`sql/`) e os layouts (`layouts/`) dentro do pacote e todos os caminhos em `caminhos.py`.
- `pyproject.toml` passa a ser a fonte de metadados, dependências e configuração (pytest, ruff, cobertura) e substitui o `pytest.ini`. Dependências com versões fixas em `requirements.txt` e `requirements-dev.txt`.
- Documentação reorganizada: `docs/` com índice, requisitos, arquitetura, registro de decisões, situação, operação, especificação, documentos oficiais e histórico; `CLAUDE.md` só com as regras de trabalho; `README.md`, `CONTRIBUTING.md` e `SECURITY.md` novos.
- `docker-compose.yml` do banco simulado movido para `db_simulado/`.
- Mensagens que citavam caminhos e comandos antigos.

### Adicionado

- `Instalar sistema.bat`: cria o ambiente, instala as dependências fixas e ativa o gancho de commit.
- Verificação de LGPD e segredos (`tools/verifica_seguranca.py`) no gancho de commit (`.githooks/pre-commit`) e na CI.
- CI no GitHub Actions: segurança, lint e testes em Linux (com banco simulado) e Windows. Dependabot mensal.
- `.editorconfig` e `.gitattributes` (fim de linha LF; `.bat` com CR+LF).
- Testes do ponto de entrada, dos caminhos e consultas, da execução completa sem banco e do verificador de segurança.

### Corrigido

- Geração bloqueada deixava na pasta do mês o arquivo da geração anterior, que podia ser enviado por engano. Agora ele vai para `anteriores/<data-hora>/`, com o aviso `ARQUIVO_ANTERIOR_RETIRADO`.
- A RAAS alterava a configuração recebida para devolver a versão do BDSIA; agora a versão volta nas contagens.

### Removido

- `interface/acoes.py`, sobra da janela tkinter, e o arquivo `pendencias_documento_*.txt`, que nada lia.
- `gerar_raas.py` (protótipo inicial), `PROMPT_VSCODE_BPA_RAAS.md` (cópia do início do `CLAUDE.md` antigo, guardado em `docs/historico/prompt_original.md`) e `prototipo/` (protótipos da tela, que ficam no histórico do Git, no commit da versão 0.3.0).

## [0.3.0] - 2026-11-27

Trabalho feito entre 11/11 e 27/11/2026 e registrado no Git só em 01/12/2026, num commit próprio, a partir da cópia de segurança de 27/11.

### Adicionado

- Tela no navegador, com Produção e Glosas, servida só neste computador, no lugar da janela tkinter.
- Correções de glosa guardadas e reaplicadas em toda geração do mês, com bloqueio quando o PEC muda.
- `RELEXP.PRN` do BPA e protocolo da RAAS, no formato dos programas oficiais.
- Diagnóstico de onde o PEC grava os procedimentos do atendimento individual.

### Mudou

- Formato dos programas oficiais (16/11): cabeçalho do BPA com 128 posições e da RAAS com 146, município com 6 dígitos, caráter `01`, BDSIA em maiúscula, folhas contadas por profissional; destino FUNDACAO MUNICIPAL DE SAUDE (`M`).
- Admissão pela data mais antiga de qualquer ficha; destino permanência para todos, salvo óbito (27/11).
- Consultas conferidas com o mapa do PEC 5.6.1.

## [0.2.0] - 2026-11-11

### Adicionado

- CID do histórico do paciente quando não há CID no mês.
- CPF como identificador preferencial; digitação de CNS ou CPF para quem não tem nenhum dos dois no PEC.
- Cenário de importação no banco simulado para testar o BPA-Mag e o RAAS3 sem o PEC.
- Repositório privado no GitHub.

## [0.1.0] - 2026-11-09

### Adicionado

- Primeira versão: núcleo comum (layout de largura fixa, validadores, campo de controle, relatório, banco somente leitura, SIGTAP, CNES e BDSIA), geração da RAAS-PSI e do BPA, configuração por unidade, janela tkinter, banco simulado, testes, layouts e mapeamentos documentados.
