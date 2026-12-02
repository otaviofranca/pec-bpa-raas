# Registro de decisões

Decisões do responsável e escolhas de projeto, com data, situação e onde estão no código ou na configuração. Antes de mudar uma regra, leia a decisão correspondente. Para mudar uma decisão, registre a nova com data e marque a antiga como substituída: nada é apagado.

**Situação:** *em vigor*; *em vigor, a confirmar com a FMS* (ver [pendencias_fms.md](pendencias_fms.md)); *substituída* (aponta a nova).

**Datas:** "até 11/11/2026" indica decisão já registrada no primeiro envio ao GitHub (commit `f48b665`), sem data exata.

**Caminhos de código** são relativos a `src/pec_bpa_raas/`.

## Índice

| Tema | Decisões |
|---|---|
| [Arquitetura, segurança e processo](#arquitetura-segurança-e-processo) | D01 a D09 |
| [Formato dos arquivos](#formato-dos-arquivos) | D10 a D21 |
| [Preenchimento dos dados do paciente](#preenchimento-dos-dados-do-paciente) | D30 a D41 |
| [Procedimentos e instrumentos](#procedimentos-e-instrumentos) | D50 a D54 |
| [Glosas](#glosas) | D60 a D63 |
| [Fontes externas: SIGTAP, BDSIA e CNES](#fontes-externas-sigtap-bdsia-e-cnes) | D70 a D72 |
| [Ideias não decididas](#ideias-não-decididas) | — |

## Arquitetura, segurança e processo

### D01. Banco do PEC só para leitura, com conexão só no `.env`
- **Data:** até 11/11/2026. **Situação:** em vigor.
- A conexão vem só do `.env`, fora do Git. A sessão é aberta em modo somente leitura e isso é conferido a cada conexão. Cada consulta fica em um arquivo de `sql/`. `tools/popula_banco_ficticio.py` é o único script que grava, e só no banco simulado (exige o banco `pec_simulado` e a tabela marcadora).
- **Onde:** `core/banco.py`, `sql/`, `tools/popula_banco_ficticio.py`.

### D02. Nenhum dado pessoal em relatório, log ou mensagem de erro
- **Data:** até 11/11/2026. **Situação:** em vigor.
- Relatórios mostram só IDs técnicos (`paciente:<co_cidadao>`, `acao:<ficha>:<id>`); o relatório recusa identificador com 11 dígitos ou mais. Erros do driver saem sem detalhes. **Exceção autorizada:** o nome do paciente aparece na tela, buscado no PEC na hora, sem ir para arquivo, relatório ou log.
- **Onde:** `core/relatorio.py`, `core/banco.py`, `interface/servico.py`.

### D03. Banco simulado enquanto o PEC real não está acessível
- **Data:** até 11/11/2026. **Situação:** em vigor.
- As consultas foram escritas com o esquema do mapa `esus-mapeamento-sql` e rodam num banco fictício. Antes de usar o PEC real, seguir [verificar_banco_real.md](operacao/verificar_banco_real.md); o primeiro item é confirmar `co_dim_procedimento_avaliado`.
- **Onde:** `db_simulado/`, [banco_simulado.md](operacao/banco_simulado.md).

### D04. Tela no navegador, servida só neste computador
- **Data:** 27/11/2026. **Situação:** em vigor. **Substitui** a janela tkinter (até 11/11/2026).
- Servidor Python em 127.0.0.1, porta sorteada, senha nova a cada abertura, sem log, aberto em janela própria (`msedge --app`). Visual aprovado em 27/11/2026: menu lateral com **Produção** (buscar no PEC e gerar) e **Glosas** (corrigir após o envio). Sem painel, gráficos nem consultas. A tela só chama os mesmos comandos de RAAS, BPA e CNES.
- **Onde:** `interface/`, [SECURITY.md](../SECURITY.md#tela-local).

### D05. Tudo que é da unidade vem de configuração
- **Data:** até 11/11/2026 (requisito inicial). **Situação:** em vigor.
- CNES, CNPJ, órgão, sigla, destino, procedimentos e preferências ficam em `config/<unidade>.yml`; o código é o mesmo para todas as unidades. Ajustes de layout por unidade ficam em `layout_overrides`, sem alterar a especificação oficial.
- **Onde:** `config/`, `core/config.py`, [configuracao.md](operacao/configuracao.md).

### D06. Commit e push só quando o responsável pedir
- **Data:** 11/11/2026; sem coautoria desde 01/12/2026; histórico reescrito em 02/12/2026. **Situação:** em vigor.
- Antes de cada envio, conferir que `.env`, `referencia_real/`, `saida/`, `dados/cnes/` e `dados/complementos/` continuam fora do Git. Desde 01/12/2026 isso é automático no gancho de commit e na CI (`tools/verifica_seguranca.py`).
- O assistente de IA não aparece como coautor: commits sem linha `Co-Authored-By` e pull requests sem "Generated with" (pedido do responsável, 01/12/2026). Os três commits de 09/11 e 11/11 que tinham essa linha foram reescritos em 02/12/2026, quando o repositório ficou público (pedido do responsável): só a mensagem mudou, e a `main` foi enviada com push forçado.

### D07. Não contornar erro dos sistemas oficiais
- **Data:** entre 09/11 e 16/11/2026 (testes de importação). **Situação:** em vigor.
- Não alterar o arquivo gerado para contornar erro do BPA-Mag ou do RAAS3 e não mexer na base deles. Arquivos reais de referência (produção exportada, bases do RAAS3) são analisados só na estrutura e nunca copiados para o projeto.

### D08. Organização do projeto
- **Data:** 01/12/2026. **Situação:** em vigor.
- Código como pacote Python em `src/pec_bpa_raas/`, com ponto de entrada único (`python -m pec_bpa_raas <comando>`), `pyproject.toml` como fonte de metadados e configuração, testes, lint e verificação de LGPD na CI. Detalhes em [arquitetura.md](arquitetura.md).

### D09. Geração bloqueada tira da pasta o arquivo da geração anterior
- **Data:** 01/12/2026. **Situação:** em vigor.
- Com erro bloqueante, o arquivo novo não é gravado (regra inegociável 5) e o `PA`/`AA` da geração anterior, com `RELEXP.PRN` ou protocolo, vai para `anteriores/<data-hora>/` dentro da pasta do mês, com aviso `ARQUIVO_ANTERIOR_RETIRADO`. Assim um arquivo recusado não fica ao lado do relatório novo como se fosse a produção atual. Nada é apagado; só validar (`--validar-apenas`) não mexe em nada.
- **Onde:** `core/arquivo.py` (`retira_anteriores`), `bpa/__main__.py`, `raas/__main__.py`.

## Formato dos arquivos

### D10. Formato dos programas oficiais
- **Data:** 16/11/2026. **Situação:** em vigor; compatibilidade confirmada pelo responsável em 16/11/2026 (RAAS de teste 10/2026 e BPA de teste 11/2026, com dados fictícios, importados no RAAS3 e no BPA-Mag). **Substitui** "cabeçalho da RAAS com 159 posições, como no PDF" (até 11/11/2026).
- Cabeçalho do BPA com 128 posições e da RAAS com 146 (o PDF descreve brancos que os programas não gravam); RAAS com município de 6 dígitos mais espaço, caráter `01` e BDSIA em maiúscula; total de folhas do BPA contando cada folha de cada profissional.
- **Onde:** `config/caps_ad.yml` (`layout_overrides`, `raas.municipio_sem_dv`, `raas.carater_padrao`), `bpa/gerador.py`.

### D11. Destino e órgão como nas remessas reais
- **Data:** 16/11/2026. **Situação:** em vigor.
- Destino FUNDACAO MUNICIPAL DE SAUDE, indicador `M`; órgão CENTRO DE ATENCAO PSICOSSOCIAL, sigla CAPSAD.
- **Onde:** `config/caps_ad.yml`.

### D12. Origem `EXT` e versão própria no cabeçalho
- **Data:** até 11/11/2026 (linha 16 da RAAS); estendida em 16/11/2026. **Situação:** em vigor, a confirmar com a FMS (itens 4 e 5).
- O campo de origem do registro é `EXT` (sistema externo) no BPA e nas linhas 15 e 16 da RAAS. O código interno que BPA-Mag e RAAS3 gravam nas posições reservadas não é reproduzido: arquivo de sistema externo deixa em branco, como manda o layout.
- **Onde:** `config/caps_ad.yml` (`bpa.org`, `raas.org_linha_15`, `raas.org_linha_16`).

### D13. Autorização da RAAS em branco no CAPS
- **Data:** até 11/11/2026. **Situação:** em vigor, a confirmar com a FMS (item 1).
- CAPS não emite autorização: `ras_autorizacao` deixa de ser obrigatório na unidade. Ação com atributo 036 no SIGTAP (residência terapêutica, comunidade terapêutica, unidade de acolhimento) é erro bloqueante `AUTORIZACAO_OBRIGATORIA`, porque o PEC não guarda o número.
- **Onde:** `config/caps_ad.yml` (`layout_overrides.raas."15"`), `raas/gerador.py`.

### D14. INE no BPA-I só na Atenção Primária
- **Data:** até 11/11/2026. **Situação:** em vigor, a confirmar com a FMS (item 2).
- `bpa.preenche_ine: true` na Atenção Primária (obrigatório, de `tb_dim_equipe.nu_ine`); `false` fora dela, como no CAPS (em branco e não exigido).
- **Onde:** `config/<unidade>.yml`, `bpa/__main__.py` (`ajustes_da_unidade`).

### D15. `RELEXP.PRN` junto com o arquivo do BPA
- **Data:** entre 16/11 e 27/11/2026. **Situação:** em vigor.
- Obrigatório junto com a produção do BPA, segundo o responsável. Gravado com o PA no formato do BPA-Mag 05.00, com uma linha identificando que não saiu do BPA-Mag. "Versao banco" vem de `bpa.versao_bdsia`; sem versão publicada fica em branco, sem bloquear.
- **Onde:** `bpa/relexp.py`.

### D16. Protocolo junto com o arquivo da RAAS
- **Data:** até 27/11/2026. **Situação:** em vigor.
- `AAxxxxxx_PROTOCOLO.mmm` no formato do RAAS3 03.00 (o campo "NOME" traz o caminho do próprio protocolo), com uma linha identificando que não saiu do RAAS3.
- **Onde:** `raas/protocolo.py`.

### D17. BDSIA automático e sem contorno
- **Data:** até 11/11/2026. **Situação:** em vigor.
- `raas.versao_bdsia: auto` busca a última revisão da competência no FTP do DATASUS a cada execução. Competência sem versão publicada é erro bloqueante `BDSIA_INDISPONIVEL`: aguardar o DATASUS, não contornar.
- **Onde:** `core/bdsia.py`.

### D18. Nacionalidade brasileira para todos
- **Data:** até 11/11/2026. **Situação:** em vigor.
- `010` (brasileira, com zero à esquerda) no BPA e na RAAS, inclusive para estrangeiros.
- **Onde:** `config/caps_ad.yml` (`nacionalidade_padrao`).

### D19. Campo de controle da RAAS com paciente identificado por CPF
- **Data:** até 11/11/2026. **Situação:** em vigor; aceito no teste de 16/11/2026.
- O PDF soma CNES + CNS das linhas 15; paciente identificado por CPF (CNS zerado) soma 0 nessa parcela. Não há regra publicada para o caso; o teste de importação de 16/11/2026 foi aceito.
- **Onde:** `core/controle.py`.

### D20. Arquivo sem produção
- **Data:** até 27/11/2026. **Situação:** em vigor.
- O sistema grava o arquivo mesmo sem atendimentos (só cabeçalho), mas a tela avisa antes de gerar que o arquivo sairia só com o cabeçalho.
- **Onde:** `interface/web/app.js`.

### D21. Arquivos RAAS de janeiro/2021 com controle que não fecha
- **Data:** até 11/11/2026. **Situação:** a confirmar com a FMS (item 3).
- Dois arquivos reais antigos não batem com a fórmula pública; ficam fora da conferência automática até a FMS esclarecer.
- **Onde:** `tests/test_referencia_real.py` (`CONTROLE_RAAS_SEM_FECHAR`).

## Preenchimento dos dados do paciente

### D30. A unidade não digita dados por paciente
- **Data:** até 11/11/2026; complemento confirmado em 27/11/2026. **Situação:** em vigor.
- Sem CSV complementar: tudo que é por paciente vem do PEC, direto ou por regra explícita (status REGRA em [mapeamento_raas.md](especificacao/mapeamento_raas.md)), sujeita à aprovação da FMS. **Única exceção:** CNS ou CPF de paciente sem nenhum dos dois no PEC, digitado na ficha da tela e guardado em `dados/complementos/<cnes>.json` (fora do Git). Vale em todos os meses, e o PEC sempre tem prioridade.
- **Onde:** `core/complementos.py`.

### D31. Identificação do paciente: CPF primeiro
- **Data:** até 11/11/2026. **Situação:** em vigor (decisão do responsável), a confirmar com a FMS (item 18).
- CPF válido primeiro; sem ele, CNS válido; nunca os dois no mesmo registro (RAAS e BPA-I). CPF inválido com CNS válido vira aviso e o CNS é usado.
- **Onde:** `core/producao.py` (`identifica`).

### D32. Paciente sem documento bloqueia
- **Data:** até 11/11/2026. **Situação:** em vigor.
- Sem CNS e sem CPF, a RAAS e o BPA-I não são gerados (`SEM_DOCUMENTO`), até o PEC ser corrigido ou o número ser digitado na ficha (D30).

### D33. CID principal da RAAS
- **Data:** até 11/11/2026; mantido na revisão de 16/11/2026. **Situação:** em vigor, a confirmar com a FMS (item 15).
- O mais recente do mês entre os aceitos pelo SIGTAP para os procedimentos do paciente. Sem CID no mês (quem foi só a grupos, por exemplo), o mais recente do paciente na unidade, com aviso `CID_DO_HISTORICO`; sem CID também no histórico, bloqueia.
- **Onde:** `raas/gerador.py`.

### D34. Origem do paciente: demanda espontânea
- **Data:** até 11/11/2026; confirmado em 27/11/2026. **Situação:** em vigor, a confirmar com a FMS (item 7a).
- `01` para todos, inclusive nas fichas de glosa, onde o campo fica travado. O PEC não permite informar 02 a 06.
- **Onde:** `config/caps_ad.yml` (`raas.origem_padrao`), `interface/ficha.py`.

### D35. Data de admissão
- **Data:** revista em 27/11/2026. **Situação:** em vigor.
- Primeira consulta (atendimento individual) do usuário no CAPS, nunca posterior ao primeiro atendimento. Na prática: a data mais antiga de qualquer ficha em todo o histórico, com aviso quando não é de uma consulta (`ADMISSAO_SEM_CONSULTA`, `ADMISSAO_ANTES_DA_CONSULTA`).
- **Onde:** `raas/gerador.py` (`_admissao`), `sql/primeira_acao_unidade.sql`.

### D36. Prontuário em branco
- **Data:** 16/11/2026. **Situação:** em vigor.
- O número do prontuário não é obrigatório e fica em branco.

### D37. Uso de drogas pela regra original
- **Data:** 16/11/2026. **Situação:** em vigor.
- Pelo CID e pelo cadastro; sem registro, "Não". O responsável desistiu do "Sim sempre". Tipos: F10 álcool (A); F14 cocaína (C); F11, F12, F13, F15, F16, F18 e F19 outras (O); F17 (tabaco) não conta.
- **Onde:** `raas/regras.py` (`tipos_de_droga`).

### D38. Destino: permanência para todos
- **Data:** 16/11/2026; confirmado em 27/11/2026. **Situação:** em vigor, a confirmar com a FMS (item 7c).
- Todos saem como permanência (`00`), mesmo com alta ou encaminhamento: as condutas do PEC não são lidas (`raas.destino_pelas_condutas: false`). Só o óbito do cadastro muda o destino (`04`), automaticamente. A ficha de glosa continua permitindo mudar o destino.
- **Onde:** `raas/regras.py` (`destino`), `config/caps_ad.yml`.

### D39. Motivo de saída pelo destino
- **Data:** até 11/11/2026. **Situação:** em vigor, a confirmar com a FMS (item 7b).
- Permanência 21, outro CAPS 31, alta 18, óbito 41 (Portarias 719/2007 e 384/2010). `motivo_saida_por_destino` não tem o destino `02` (Atenção Básica): ao escolher esse destino na ficha de glosa, o motivo precisa ser informado.
- **Onde:** `config/caps_ad.yml` (`raas.motivo_saida_por_destino`), `interface/glosas_tela.py`.

### D40. Local da ação sempre no CAPS
- **Data:** até 11/11/2026. **Situação:** em vigor, a confirmar com a FMS (item 14).
- Sempre `C`, inclusive em atendimento domiciliar e promoção de contratualidade no território.
- **Onde:** `config/caps_ad.yml` (`raas.local_padrao`).

### D41. Códigos oficiais vêm de fonte oficial
- **Data:** até 11/11/2026. **Situação:** em vigor.
- Códigos de origem, motivo e procedimento vêm do SIGTAP e das portarias, nunca de contagem nos arquivos de `referencia_real/`.

## Procedimentos e instrumentos

### D50. Foco inicial no CAPS AD II
- **Data:** até 11/11/2026. **Situação:** em vigor, a confirmar com a FMS (item 8a).
- CAPS AD II Dr. Clidenor, Teresina (CNES 3788032), só com os 18 procedimentos de `procedimentos_permitidos`. O que estiver fora da lista não entra no arquivo e vira aviso. Terceiro turno e acolhimento noturno ficam de fora (são de CAPS III).
- **Onde:** `config/caps_ad.yml`, `core/producao.py` (`restringe_procedimentos`).

### D51. O SIGTAP é a referência
- **Data:** até 11/11/2026. **Situação:** em vigor.
- Código, nome e instrumento de cada procedimento vêm do SIGTAP da competência, acima de listas ou textos externos. Instrumento 09 vai para a RAAS; só 01, BPA-C; só 02, BPA-I.
- **Onde:** `core/sigtap.py`, `bpa/regras.py`, [procedimentos_caps.md](especificacao/procedimentos_caps.md).

### D52. Guia de códigos trazido pelo responsável, conferido no SIGTAP
- **Data:** 16/11/2026. **Situação:** em vigor.
- O guia "Codigos_SIGTAP_CAPS_AD_II.pdf" (gerado por IA) foi conferido no SIGTAP 11/2026:
  - a classificação 115/004 é SRT tipo I, não CAPS AD II, que usa 115/002;
  - os testes rápidos 0214010040, 0214010090 e 0214010104 não existem; os corretos são HIV 0214010058, hepatite C 0214010295 e hepatite B 0214010228; sífilis 0214010074 existe;
  - Z00.4, Z71.4 e Z71.5 não são aceitos no acolhimento inicial;
  - 0301080372 é de Unidade de Acolhimento (115/006), não de CAPS;
  - o SIGTAP habilita 0301080038 e 0301080020 também para CAPSad (0619), mas eles seguem fora por decisão do responsável.
- Procedimentos complementares (consultas 03.01.01, medicação, aferição, testes) só entram se o responsável confirmar que o CAPS os realiza.

### D53. Um instrumento por procedimento na competência
- **Data:** até 11/11/2026. **Situação:** em vigor, a confirmar com a FMS (itens 8 e 10b).
- Quando o SIGTAP aceita BPA-C e BPA-I, vale um só por procedimento na competência: padrão BPA-I (`bpa.instrumento_quando_ambos: I`), com exceções por código em `bpa.instrumento_por_procedimento`. BPA-C e BPA-I saem no mesmo arquivo PA. Atividade sem participantes identificados não entra no BPA-I e gera aviso.
- **Onde:** `bpa/regras.py`, `config/caps_ad.yml`.

### D54. Contagem no BPA-C
- **Data:** até 11/11/2026. **Situação:** em vigor, a confirmar com a FMS (item 10a).
- Ação institucional conta 1 por atividade; matriciamento (`bpa.contagem_por_usuario`), 1 por usuário. Regra do guia de saúde mental da SMS de Porto Alegre (2024), não de norma nacional.
- **Onde:** `bpa/regras.py` (`conta_por_atividade`).

## Glosas

### D60. Como a glosa funciona
- **Data:** 27/11/2026. **Situação:** em vigor.
- O faturamento informa os erros. Um erro reprova o arquivo inteiro: depois da correção, **toda a produção do mês é gerada e enviada de novo**. A correção feita na tela vale para o arquivo, fica guardada em `dados/complementos/glosas_<cnes>_<competência>.json` (fora do Git) e é aplicada em toda geração daquele mês, pela tela ou pelo terminal. O PEC não muda: corrija lá também.
- **Onde:** `core/glosas.py`, `interface/glosas_tela.py`.

### D61. Correção desatualizada bloqueia
- **Data:** 27/11/2026. **Situação:** em vigor.
- A geração é bloqueada se o PEC passar a ter outro valor no campo corrigido (`CORRECAO_DESATUALIZADA`) ou se o registro sumir da produção (`CORRECAO_NAO_APLICADA`), até a glosa ser conferida ou removida. O valor corrigido passa pelas mesmas validações. Correção de documento que existe no PEC vale só para o mês da glosa.

### D62. Fichas no formato dos formulários oficiais
- **Data:** 27/11/2026. **Situação:** em vigor; uma divergência a confirmar com o faturamento.
- Fichas da RAAS (2 páginas), do BPA-I e do BPA-C como os formulários oficiais, com todos os campos do layout. O que o formulário não tem (CPF, e-mail, bairro na RAAS etc.) fica num quadro à parte. Divergência: o formulário da RAAS diz "Hospital Geral" na origem 05, e o layout de 08/2026 diz "Hospital Dia"; a ficha usa o layout.
- **Onde:** `interface/web/glosas.js`, `interface/ficha.py`.

### D63. Ainda sem preencher na ficha
- **Data:** 27/11/2026. **Situação:** pendente.
- Nome do profissional e descrição do CID: o sistema não extrai nem guarda esses nomes.

## Fontes externas: SIGTAP, BDSIA e CNES

### D70. SIGTAP automático
- **Data:** até 11/11/2026. **Situação:** em vigor.
- Com `sigtap_automatico: true`, a tabela da competência é baixada do FTP oficial a cada execução e salva em `dados/sigtap/` (dado público, versionado). Sem internet, usa a salva e avisa. Manual: `python -m pec_bpa_raas sigtap`.

### D71. Conferência com o CNES
- **Data:** até 11/11/2026. **Situação:** em vigor.
- Com `conferir_cnes: true`, profissional, CBO e serviço são cruzados com a última base salva, só com avisos. A base vem do FTP oficial uma vez por mês (13 a 22 minutos) e fica em `dados/cnes/`, fora do Git, porque tem CNS de profissionais. Não usar os endpoints internos do site do CNES.
- **Onde:** `core/cnes.py`, `ferramentas/atualiza_cnes.py`.

### D72. Dicionário de dados para a chefia
- **Data:** até 27/11/2026. **Situação:** em vigor.
- Documento no Claude Docs, "Dicionário de dados: BPA e RAAS a partir do PEC": https://claude.ai/artifact/KdJRBkFCVdA8yhL2TqqaUJ. Atualizar quando uma regra mudar.

## Ideias não decididas

- Aviso no relatório quando paciente do CAPS AD sair como não usuário de drogas (oferecida, sem resposta).
- Formatação automática do código (`ruff format`): mudaria cerca de 1.900 linhas só de estilo; fica para decisão do responsável, se quiser, num commit separado.
