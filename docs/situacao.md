# Situação do projeto

Documento vivo. A cada sessão de trabalho, atualize o quadro **Agora** e acrescente uma entrada no **Diário**, a mais recente primeiro. Decisões vão para [decisoes.md](decisoes.md); perguntas à FMS, para [pendencias_fms.md](pendencias_fms.md).

## Agora (02/12/2026)

| Frente | Situação | Próximo passo |
|---|---|---|
| Código | Organizado em pacote (`src/pec_bpa_raas/`), 380 testes passando, inclusive os 32 de banco no banco simulado; cobertura de 85% | Mudanças novas por ramo e pull request, com a CI passando |
| Documentação | `docs/` como fonte da verdade; README novo; wiki do projeto em `wiki/`, com 72 páginas | Manter a wiki em dia a cada mudança (`tools/gera_navegacao_wiki.py` quando o índice mudar) |
| PEC real | Sem acesso: as consultas só rodaram no banco simulado | Pedir à TI da FMS um usuário somente leitura e seguir [verificar_banco_real.md](operacao/verificar_banco_real.md); o primeiro item é `co_dim_procedimento_avaliado` |
| BPA-Mag | O BPA de teste de 11/2026 entra na base, mas a exportação sai só com o cabeçalho | Importar o kit do SIA 202611a no BPA-Mag, rodar a consistência e trazer o relatório |
| RAAS3 | Formato aceito em 16/11; o arquivo atual (admissões corrigidas em 27/11) ainda não foi importado | Importar o AA de 10/2026. **Antes de exportar para a FMS, tirar da base do RAAS3 os 7 pacientes fictícios** |
| FMS | Respostas pendentes | Levar as perguntas de [pendencias_fms.md](pendencias_fms.md) |
| GitHub | Repositório **público** desde 02/12/2026. `main` com reorganização, README e wiki (pull requests #1 a #3), CI verde, marca `v0.4.0`; histórico sem coautoria do assistente (reescrito em 02/12) | Definir a licença ([Licença e créditos](../wiki/9_comunidade/licenca_e_creditos.md)); considerar proteger a `main` e ativar o relato privado de vulnerabilidades, agora disponíveis |

### Ambiente desta máquina

- `.venv` com Python 3.12, recriado em 01/12/2026 por `Instalar sistema.bat` (o anterior, de 09/11, sumiu na reorganização de 27/11).
- Gancho de commit ativo (`git config core.hooksPath .githooks`).
- O Controle Inteligente de Aplicativos do Windows bloqueou o `psycopg` uma vez, em 09/11, e liberou ao repetir.
- O banco simulado roda num PostgreSQL de pasta temporária (pacote `pgserver`, porta 55432), que some entre sessões. Como recriar: [banco_simulado.md](operacao/banco_simulado.md#sem-docker-postgresql-embutido-pgserver).
- Cópia do histórico do Git anterior à reescrita de 02/12/2026, fora do projeto: `D:\backup-git-pec-bpa-raas-2026-12-02.git` (espelho com todos os ramos). Pode ser apagada quando a `main` nova estiver confirmada.

## Diário

### 02/12/2026: repositório público e histórico sem coautoria

- O responsável tornou o repositório público. Antes de mexer no GitHub, todo o histórico (380 versões de arquivo, 283 caminhos, inclusive os ramos já juntados) foi conferido com as regras de `tools/verifica_seguranca.py`: nenhum CPF, CNS, arquivo de produção ou segredo; o `.env.example` só tem valores de exemplo e a senha do banco simulado, que já está na CI.
- A pedido do responsável, o histórico foi reescrito para tirar a linha `Co-Authored-By` dos três commits de 09/11 e 11/11 (D06). Só as mensagens mudaram: cada commit manteve a árvore de arquivos, o autor e a data. A `main` foi enviada com push forçado, e os códigos dos commits citados em `docs/` e na wiki foram atualizados. Os pull requests #1 a #3 continuam mostrando os commits antigos, que o GitHub guarda nas referências dos pull requests.
- Ramos já juntados apagados (`refatoracao/organizacao-do-projeto`, `docs/melhora-readme`, `docs/wiki`) e ligada a opção do GitHub que apaga o ramo ao juntar o pull request.
- Marca `v0.4.0` criada no merge do pull request #1, que é o estado da versão 0.4.0 do CHANGELOG.
- Backups da reorganização apagados (`antes-da-organizacao-27-11-2026/`, `sobras/` e `git-antigo/`), depois de conferir pelo conteúdo, arquivo a arquivo, que tudo já estava no Git ou no projeto: os textos diferiam só no fim de linha (CRLF), o `tests/test_glosas.py` só nas marcas `lgpd: ficticio`, e os dados de `sobras/saida/` eram idênticos aos de `saida/`.
- Textos que diziam que o repositório é privado foram corrigidos. Em `SECURITY.md`, problema de segurança passa a ser relatado só direto ao responsável, nunca em issue, que agora é pública.

### 01/12/2026: projeto reorganizado

- O projeto voltou para a raiz de `D:\SISTEMA_arquivo`, com o histórico do Git, e foi organizado: pacote `src/pec_bpa_raas/`, ponto de entrada único `python -m pec_bpa_raas <comando>`, `pyproject.toml`, dependências com versões fixas, `Instalar sistema.bat`, lint (ruff) e CI no GitHub (Linux com banco simulado e Windows).
- Segurança: `tools/verifica_seguranca.py` bloqueia, no commit e na CI, caminhos proibidos, arquivos de produção e números com dígito verificador válido de CPF ou CNS, sem mostrar o valor; [SECURITY.md](../SECURITY.md) reúne as regras de LGPD. O histórico do Git foi conferido: nenhum arquivo sensível versionado.
- Correção: geração bloqueada tira da pasta do mês o arquivo da geração anterior (D09). A RAAS deixou de alterar a configuração recebida para devolver a versão do BDSIA.
- Removidas sobras da janela tkinter (`interface/acoes.py` e o arquivo `pendencias_documento_*.txt`, que nada lia), o protótipo `gerar_raas.py` e a cópia do prompt (`PROMPT_VSCODE_BPA_RAAS.md`, igual ao início do `CLAUDE.md` antigo).
- Documentação revista: o `CLAUDE.md` virou só as regras de trabalho; decisões, situação, requisitos e arquitetura ganharam documentos próprios em `docs/`.
- Os arquivos de teste de `saida/caps_ad/` (o `AA378803.OUT` de 10/2026 e o `PA378803.NOV` de 11/2026) não estavam no backup de 27/11. Para gerar de novo, use o cenário de importação de [banco_simulado.md](operacao/banco_simulado.md#cenário-para-testar-a-importação-no-bpa-mag-e-no-raas3).
- Commit e envio a pedido do responsável, no ramo `refatoracao/organizacao-do-projeto`, com pull request para a `main` ([fluxo](../CONTRIBUTING.md#fluxo-de-trabalho)). Primeiro commit: o estado de 27/11, tirado do backup, com os protótipos de tela; a única mudança foi a marca `lgpd: ficticio` nas 4 linhas com o CPF de exemplo de `tests/test_glosas.py`. Esse estado passa nos próprios testes (282 aprovados, 49 pulados por falta de banco e de arquivos reais). Segundo commit: a reorganização. Os dois passaram pelo gancho de segurança, e um cruzamento de uso único dos nomes dos arquivos reais com tudo o que foi enviado só achou rótulos de relatório e nomes de instituição, nenhum nome de pessoa. Commits sem coautoria do assistente (D06).
- O responsável juntou o pull request #1 à `main` com commit de merge, que preserva os dois commits; a CI passou no Linux (358 testes com banco) e no Windows (326 sem banco). Depois, README reescrito no ramo `docs/melhora-readme`: o que o sistema confere antes de gerar, diagrama do fluxo, comandos do terminal numa tabela e documentação por público; juntado pelo pull request #2, com a CI verde.
- **Wiki do projeto**, a pedido do responsável, na pasta `wiki/` do repositório (escolha do responsável: a aba Wiki do GitHub exigiria plano pago num repositório privado). São 72 páginas em 9 seções, com a história completa, a visão do prontuário único e o roadmap (outras unidades, APAC e RAAS-AD no SIA, AIH no SIH), todas as páginas sugeridas pelo responsável e outras. As capturas de tela e os exemplos de comandos e da API são reais, feitos com o banco simulado e a unidade fictícia `caps_teste`; a glosa de teste registrada ao abrir uma ficha foi removida em seguida. Novos: `tools/gera_navegacao_wiki.py` (rodapé de navegação) e `tests/test_documentacao.py` (links, âncoras, índice e navegação). Corrigida a contagem de testes do CA03 em `requisitos.md`.

### 27/11/2026

- **BPA-Mag:** o responsável importou o BPA fictício de 11/2026 e exportou. Saiu só o cabeçalho, sem produção; os nomes fictícios aparecem na `BPAMAG.GDB`, e o relatório veio com "Versao banco" em branco, possível falta do BDSIA 202611a no BPA-Mag. O `PA378803.NOV` foi gerado de novo, idêntico ao de 25/11 (14 linhas BPA-C, 12 BPA-I, 5 folhas, controle 1171), agora com o `RELEXP.PRN`. Nova importação e exportação (em `D:\`) saíram iguais. Pelo manual do BPA-Mag: importar o kit pelo menu Operação > Importar Tabelas Nacionais do KIT SIA (pasta de nome curto); o rodapé deve mostrar a versão (`202611a`); a consistência é obrigatória antes de exportar, e registro com crítica não é exportado. Aguardando o relatório de consistência. O `docs/oficiais/Layout_Exportacao_BPA.pdf` é idêntico ao que vem instalado no BPA-Mag 05.00.
- **RAAS3, exportação em `D:\raas`** (competência 10/2026, dados reais, analisada só na estrutura): 188 pacientes, sendo 7 dos 10 fictícios **misturados na base do RAAS3 com 181 que não são de teste**; não enviar à FMS sem removê-los. Os 29 atendimentos dos 7 voltaram idênticos. Faltam os 3 fictícios do cenário com alta, encaminhamento e óbito: o responsável confirmou que os dados são de uma importação antiga, sem erro na tela, e o arquivo atual ainda não foi testado no RAAS3. A admissão de 2 pacientes voltou como a data do 1º atendimento porque o arquivo tinha ação anterior à admissão; corrigido no mesmo dia (D35), com a RAAS fictícia de 10/2026 gerada de novo, com protocolo. O RAAS3 marcou "sem CPF" = S no paciente só com CNS (o nosso: N).
- Tela nova aprovada (D04): Produção e Glosas, no navegador, substituindo a janela tkinter. Glosas definidas (D60 a D63). Decisões revistas: admissão (D35), origem confirmada (D34), destino permanência para todos (D38), documento digitado vale em todos os meses (D30).
- Mapa `esus-mapeamento-sql` atualizado para o PEC 5.6.1 (commit `a0a6fb0`; a 5.5.28 está na marca `v1.0.0`): as colunas usadas em `sql/` são iguais nas duas. Perguntar à TI a versão do PEC do CAPS.
- Uma reorganização de pastas foi iniciada e interrompida; o estado anterior ficou em `antes-da-organizacao-27-11-2026/` (concluída em 01/12).

### 25/11/2026

- A limpeza da pasta temporária apagou as DLLs do ambiente do PostgreSQL e os dados do banco simulado: ambiente recriado com `pip install pgserver`, `initdb` e o banco refeito.
- `PA378803.NOV` de teste gerado: 14 linhas BPA-C, 12 BPA-I, 5 folhas, controle 1171.

### 16/11/2026

- **O responsável confirmou que os arquivos gerados no formato novo são compatíveis com o RAAS3 e o BPA-Mag** (RAAS de teste 10/2026 e BPA de teste 11/2026, com dados fictícios). Isso encerrou as dúvidas de formato: cabeçalhos, município, caráter e controle com CPF (D10, D19).
- **Referências oficiais** em `%USERPROFILE%\Downloads\arquivos produção\` (dados reais, só estrutura; nunca copiar para o projeto): pasta `0235`, com RAAS 02.35 (`AACAPSAD.OUT` e protocolo) e BPA-Mag 05.00 (`PACAPSAD.OUT` e `RELEXP.PRN`, produção real de 10/2026); pasta `300`, com RAAS3 03.00 (`AATESTE0` e protocolo).
  - RAAS 02.35: cabeçalho de 146 posições (não 159) e `cbc_lin` = pacientes + 1; linha 15 com 408 posições; município com 6 dígitos + espaço; caráter `01`; prontuário preenchido; todos os pacientes por CPF com CNS zerado; `RAS` na linha 15 e brancos na linha 16 como origem; sem acentos. As 4 posições reservadas depois do CPF trazem um código interno do RAAS, fora do layout público: **não reproduzir**. O controle do cabeçalho não fecha com nenhuma soma das colunas públicas. `AACAPSAD_ERRO.OUT` parece ser a lista do RAAS3 com 2 atendimentos que não importaram (tem documentos de pacientes: não exibir).
  - RAAS3 03.00 (os mesmos dados reais reimportados e exportados com gestor de teste): cabeçalho de **146** posições com `cbc_lin` = pacientes; linha 15 com **409** (com `ras_pct_sem_cpf_rgc`); linha 16 com 112 e `RAS` como origem; município 6 dígitos + espaço; caráter `01`; código interno nas posições reservadas. Comparado com o 02.35, com os mesmos 181 pacientes, muda só: "sem CPF" (`N`) na linha 15, origem da linha 16 (brancos para `RAS`), `cbc_lin` (pacientes + 1 para pacientes) e BDSIA em maiúscula (`202610A`). Os 2 atendimentos recusados pelo RAAS3 eram o mesmo CPF em duas linhas 15.
  - BPA-Mag 05.00: cabeçalho de **128** posições com versão `D05.00` (os BPA de 2020/2021 também têm 128 e `D02.9x`); `cbc_lin` = linhas + 1; `cbc_flh` conta folhas por profissional no BPA-I (corrigido no nosso); controle público confere; confirma BPA-C para 0301080259, 0301080267 e 0301080305, BPA-I para 0301080232, idade `000`, caráter `01`, CPF com CNS em branco, INE em branco, 115/002, nacionalidade `010`, origem `BPA`.
  - Destino nos dois sistemas reais: FUNDACAO MUNICIPAL DE SAUDE, `M`; órgão "CENTRO DE ATENCAO PSICOSSOCIAL".
- Mudanças aplicadas (D10, D11). Dados fictícios do cenário de importação passaram a ter nomes completos ("TESTE MARIA SILVA") e todos os campos de cadastro preenchidos com TESTE. Nova RAAS de teste (BDSIA 202610B; o RAAS3 de teste tem o KitSIA 202610A) e novo BPA de teste. As variações A a G de diagnóstico ficaram obsoletas.
- Guia de códigos trazido pelo responsável conferido no SIGTAP (D52). Regras de preenchimento revistas (D33, D36, D37, D38).

### 10/11 a 15/11/2026: primeiros testes de importação

- **BPA-Mag:** o `PA378803.NOV` de teste passou da leitura do cabeçalho e da competência, mas a importação parou com erro do próprio BPA-Mag, `Column unknown PRD_SEM_CPF` na tabela `S_PRD_TEMP`. O campo entrou na versão 05.00 (07/07/2026, obrigatória): programa e base local em versões diferentes. Superado: em 16/11 o responsável confirmou a compatibilidade do BPA de teste. Regra mantida: não alterar o arquivo para contornar nem mexer na base do BPA-Mag (D07).
- **RAAS3:** o `AA378803.OUT` de teste (10 pacientes fictícios, 39 ações, BDSIA 202610a), importado no RAAS3 03.00 em 10/11, teve o cabeçalho lido e depois "ERRO AO LER A LINHA: 2" (primeira linha 15). Suspeitas testadas em variações (A: linha 15 com 408; B: caráter `01`; C: as duas; D: município com 6 dígitos + espaço; E: D + caráter; F: formato 02.35; G: formato 03.00). Os textos do `RAAS3.exe` mostram que a importação grava `ST_PACIENTE_SEM_CPF_REGCIVIL` e `CO_CARATER_ATENDIMENTO`, e que há um menu LAYOUT. O RAAS antigo 02.35 não funciona nesta máquina. Superado em 16/11, com o formato dos programas oficiais (D10).
- **Incidente no RAAS3 (10/11):** o backup antigo `.GBK` foi renomeado para `.FBK` e restaurado, e o RAAS3 passou a falhar no login (`Table unknown TB_USUARIO`/`TB_GESTOR`). Em `C:\Datasus\RAAS3\BANCO`, `BDRAAS.FDB` (185 MB) virou o banco antigo, com dados reais, e o banco do RAAS3 ficou em `BDRAAS20261110.FDB` (2,6 MB); há backup em `C:\Datasus\RAAS3\BACKUP`. Correção indicada, com o RAAS3 fechado: renomear `BDRAAS.FDB` para `BDRAAS_ANTIGO_NAO_USAR.FDB` (sem apagar) e `BDRAAS20261110.FDB` para `BDRAAS.FDB`. **Não confirmado se foi feito.** Risco a observar: o RAAS3 procura paciente por `NU_CNS = ... OR NU_CPF = ...`; com CNS zerado, pacientes identificados por CPF podem ser confundidos entre si.
- Novembro bloqueado até o DATASUS publicar o BDSIA de 11/2026 (D17).

### 11/11/2026

- Primeiro envio ao GitHub, em repositório privado: https://github.com/otaviofranca/pec-bpa-raas (branch `main`, commits `5e8e38b`, `cf19650` e `f48b665`).
- CID do histórico, CPF primeiro, digitação de CNS/CPF e cenário de importação para testar o BPA-Mag e o RAAS3 sem o PEC.

### 09/11/2026

- Início do projeto, a partir do [prompt original](historico/prompt_original.md): Etapas 0 a 6 feitas, exceto a importação manual no BPA-Mag e no RAAS3, que depende do PEC real.
- Análise estrutural dos arquivos reais de 2020/2021 ([analise_referencia_real.md](historico/analise_referencia_real.md)) e inventário do mapa do PEC ([inventario_esus_mapeamento.md](historico/inventario_esus_mapeamento.md)).
- `.venv` criado (Python 3.12) e banco simulado montado.
