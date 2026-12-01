# Solução de problemas

Mensagens e situações reais, com a causa e o que fazer. Os erros e avisos do relatório de validação têm página própria: [Relatório de validação](../4_uso/relatorio_de_validacao.md).

> Ao pedir ajuda, **nunca envie dados de pacientes**: nem o arquivo gerado, nem trechos de linha, nem capturas de tela com nomes. Descreva a mensagem e onde ela aparece.

## Instalação

| Sintoma | Causa | O que fazer |
|---|---|---|
| "Python 3.11 ou superior nao encontrado." | Python ausente ou antigo | Instalar o Python 3.11 ou superior pelo python.org e rodar `Instalar sistema.bat` de novo |
| "Nao foi possivel instalar. Confira a internet e tente de novo." | Sem internet, ou o `pip` falhou | Conferir a conexão e repetir. O instalador pode rodar quantas vezes for preciso |
| O Windows bloqueia o `psycopg` na primeira execução | Controle Inteligente de Aplicativos do Windows (aconteceu uma vez, em 09/11/2026) | Repetir: na segunda vez, foi liberado |
| "Falta instalar o sistema" ao abrir | O `.venv` não existe ou está incompleto | Rodar `Instalar sistema.bat` |

## Tela

| Sintoma | Causa | O que fazer |
|---|---|---|
| "Abra o sistema pelo atalho" | O endereço foi aberto sem a senha da sessão, por exemplo de um favorito antigo | Abrir sempre por `Abrir sistema.bat`: cada abertura sorteia porta e senha novas |
| "Acesso recusado" | Pedido sem a senha certa ou feito por outro nome de endereço | Fechar e abrir de novo pelo atalho |
| "O sistema não respondeu. Feche a janela e abra de novo pelo atalho." | A tela fecha sozinha 3 minutos depois que a janela é fechada ou deixa de dar sinal | Abrir de novo pelo atalho |
| "Aguarde: já há uma busca ou geração em andamento." | Só uma busca, geração ou correção roda por vez | Esperar terminar |
| "Erro inesperado no programa. Detalhes omitidos por segurança (LGPD): rode pelo terminal para investigar." | Falha não prevista; o texto original pode ter dados de pacientes, então não é mostrado | Rodar o mesmo comando pelo terminal ([Atalhos e comandos](../4_uso/comandos_e_atalhos.md)) e ver a mensagem |
| "Unidade desconhecida" ou "Competência inválida" | Pedido com unidade fora de `config/` ou competência fora do formato `AAAAMM` | Escolher a unidade na lista e o mês pelas setas |
| A tela avisa que o arquivo sairia só com o cabeçalho | Nenhuma ação encontrada na competência ([D20](../../docs/decisoes.md#d20-arquivo-sem-produção)) | Conferir o mês, a carga noturna do PEC e o CNES da unidade |
| "Abrir pasta" não abre nada | A pasta do mês ainda não existe | Buscar ou gerar primeiro |

## Bases públicas (SIGTAP, BDSIA, CNES)

| Sintoma | Causa | O que fazer |
|---|---|---|
| Erro `BDSIA_INDISPONIVEL` | O DATASUS ainda não publicou o BDSIA da competência | **Aguardar.** A geração da RAAS fica bloqueada até a publicação, sem contorno ([D17](../../docs/decisoes.md#d17-bdsia-automático-e-sem-contorno)) |
| Aviso `SIGTAP_SEM_ACESSO` ou `BDSIA_LISTA_ANTIGA` | Sem internet | Conferir a conexão antes de gerar o arquivo final |
| Aviso `BDSIA_SEM_VERSAO` | Sem versão publicada para o `RELEXP.PRN` | "Versao banco" sai em branco no `RELEXP.PRN`, sem bloquear |
| Aviso `CNES_SEM_BASE` | Nenhuma base do CNES salva até a competência | "Atualizar base do CNES" na tela, ou `python -m pec_bpa_raas cnes` |
| A atualização do CNES demora | O download da base nacional do mês leva de 13 a 22 minutos | Esperar; termina na hora se a base do mês já estiver salva |
| "Não foi possível atualizar a base do CNES." | Sem internet ou FTP indisponível | Tentar de novo mais tarde |
| Avisos `CNES_PROFISSIONAL_AUSENTE` ou `CNES_CBO_DIFERENTE` | A base pública do CNES pode estar atrasada | Conferir o cadastro no CNES; são só avisos |

## Banco de dados

| Sintoma | Causa | O que fazer |
|---|---|---|
| Mensagem de que falta `PGHOST`, `PGDATABASE` ou `PGUSER` | `.env` ausente ou incompleto | Criar ou completar o `.env` ([Variáveis de ambiente](variaveis_de_ambiente.md)) |
| Conexão recusada | Rede, porta ou endereço | Conferir com a TI |
| Recusa por sessão que não é somente leitura | O servidor ou o usuário impedem a opção | Falar com a TI; o sistema não roda sem somente leitura |
| Consulta interrompida por tempo | Passou de 120 segundos | Avaliar com a TI a carga do servidor |
| Testes de banco pulados | Variáveis `PG*` não definidas no terminal | Definir as variáveis apontando para o banco simulado |

## Banco simulado (desenvolvimento)

| Sintoma | Causa | O que fazer |
|---|---|---|
| O PostgreSQL embutido sumiu | A limpeza da pasta temporária apagou o ambiente e os dados (aconteceu em 25/11/2026) | Repetir a receita de [banco_simulado.md](../../docs/operacao/banco_simulado.md#sem-docker-postgresql-embutido-pgserver) |
| O terminal fica preso ao iniciar o servidor | O `pg_ctl` segura a saída do terminal | Iniciar com `Start-Process`, como na receita |
| O populador recusa o banco | Proteção: só aceita o `pec_simulado` com a tabela marcadora | Conferir as variáveis `SIMULADO_PG*`. **Nunca** rodar no banco real |

## Programas oficiais

| Sintoma | Causa | O que fazer |
|---|---|---|
| BPA-Mag: `Column unknown PRD_SEM_CPF` | O programa e a base local do BPA-Mag estão em versões diferentes; o campo entrou na versão 05.00 | Atualizar o BPA-Mag e a base para a mesma versão. **Não alterar o arquivo** para contornar ([D07](../../docs/decisoes.md#d07-não-contornar-erro-dos-sistemas-oficiais)) |
| BPA-Mag: a exportação sai só com o cabeçalho | Kit do SIA da competência ausente ou consistência não rodada: registro com crítica não é exportado | Importar o kit do SIA da competência pelo menu Operação > Importar Tabelas Nacionais do KIT SIA (a partir de uma pasta de nome curto), conferir a versão no rodapé (por exemplo, `202611a`) e rodar a consistência |
| RAAS3: "ERRO AO LER A LINHA: 2" | Arquivo num formato diferente do que o RAAS3 grava (era o caso antes de 16/11/2026) | Usar a versão atual do sistema e a configuração da unidade com os `layout_overrides` ([D10](../../docs/decisoes.md#d10-formato-dos-programas-oficiais)) |
| RAAS3: falha no login (`Table unknown TB_USUARIO`) | Um backup antigo foi restaurado sobre a base (incidente de 10/11/2026) | Com o RAAS3 fechado e com cópia de tudo, renomear os arquivos da base, sem apagar ([Backup e recuperação](../8_operacao/backup_e_recuperacao.md)) |
| RAAS3 marcou "sem CPF" = S num paciente só com CNS | Observado numa importação antiga; o arquivo traz `N` | Em avaliação ([teste_importacao.md](../../docs/operacao/teste_importacao.md)) |
| Pacientes fictícios aparecem na exportação do RAAS3 | Restos de testes antigos na base do programa | **Tirar da base antes de exportar qualquer produção real** |

## Geração

| Sintoma | Causa | O que fazer |
|---|---|---|
| O arquivo não foi gerado | Há erro bloqueante | Ver o relatório; corrigir no PEC ou na aba Glosas e gerar de novo |
| O arquivo do mês "sumiu" | Uma geração bloqueada moveu o arquivo anterior para `anteriores/<data-hora>/` (aviso `ARQUIVO_ANTERIOR_RETIRADO`) | Nada foi apagado. Corrigir os erros e gerar de novo |
| Muitos avisos `PROCEDIMENTO_FORA_DA_LISTA` | Procedimentos fora da lista da unidade | Conferir o lançamento ou incluir o código em `procedimentos_permitidos`, com decisão registrada |
| Erro `CORRECAO_DESATUALIZADA` | O PEC mudou depois de uma correção de glosa | Abrir a glosa, conferir e salvar de novo ou remover ([Glosas](../4_uso/glosas.md)) |

## Git e segurança (desenvolvimento)

| Sintoma | Causa | O que fazer |
|---|---|---|
| "BLOQUEADO (LGPD): possível dado pessoal ou segredo." no commit | O verificador achou caminho proibido, arquivo de produção, número com cara de CPF ou CNS válido, ou segredo | Tirar o arquivo do commit (`git restore --staged <arquivo>`). Se for número **sabidamente fictício**, marcar a linha com `lgpd: ficticio`. Ver [SECURITY.md](../../SECURITY.md) |
| Acentos trocados nas mensagens do gancho | Codificação do terminal do Windows | O gancho já define `PYTHONIOENCODING=utf-8`; rodar pelo `.venv` |
| Um dado pessoal foi para o Git | Incidente | Seguir o roteiro de [SECURITY.md](../../SECURITY.md#se-um-dado-pessoal-for-parar-no-git) |

## Leia também

- [Perguntas frequentes](../4_uso/faq.md)
- [Relatório de validação](../4_uso/relatorio_de_validacao.md)
- [Monitoramento e logs](../8_operacao/monitoramento_e_logs.md)

<!-- navegação: gerada por tools/gera_navegacao_wiki.py a partir de _Sidebar.md; não edite à mão -->

---

[← Configuração da unidade](configuracao_da_unidade.md) · [Início](../README.md) · [Índice](../_Sidebar.md) · [4. Uso →](../4_uso/README.md)

<sub>Wiki do PEC → BPA e RAAS · sem dados de pacientes (LGPD) · em caso de divergência, valem os documentos de docs/</sub>
<!-- fim da navegação -->
