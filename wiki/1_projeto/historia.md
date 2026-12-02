# História do projeto

Do primeiro texto, em 09/11/2026, à reorganização e a esta wiki, em 01/12/2026. As fontes são o diário de [docs/situacao.md](../../docs/situacao.md), o registro de [decisões](../../docs/decisoes.md), o [CHANGELOG](../../CHANGELOG.md) e o histórico do Git. Nenhum dado de paciente aparece aqui: os arquivos reais citados foram analisados só na estrutura.

## Linha do tempo

```mermaid
flowchart LR
    A["09/11<br>Início<br>v0.1.0"] --> B["10 a 15/11<br>Primeiros testes<br>de importação"]
    B --> C["11/11<br>Primeiro envio<br>ao GitHub, v0.2.0"]
    C --> D["16/11<br>Formato aceito<br>pelo RAAS3 e BPA-Mag"]
    D --> E["25/11<br>Banco simulado<br>refeito"]
    E --> F["27/11<br>Tela nova e glosas<br>v0.3.0"]
    F --> G["01/12<br>Reorganização<br>v0.4.0 e wiki"]
```

| Data | Marco | Versão |
|---|---|---|
| 09/11/2026 | Início: núcleo, RAAS, BPA, janela tkinter, banco simulado e testes | 0.1.0 |
| 10 a 15/11/2026 | Primeiros testes de importação: recusas do BPA-Mag e do RAAS3 | — |
| 11/11/2026 | CID do histórico, CPF primeiro, digitação de CNS ou CPF e primeiro envio ao GitHub | 0.2.0 |
| 16/11/2026 | O RAAS3 e o BPA-Mag aceitam os arquivos de teste no formato dos programas oficiais | — |
| 25/11/2026 | Banco simulado refeito depois de uma limpeza da pasta temporária | — |
| 27/11/2026 | Tela no navegador, glosas, RELEXP e protocolo da RAAS | 0.3.0 |
| 01/12/2026 | Reorganização do projeto, CI, verificação de LGPD, README novo e esta wiki | 0.4.0 |

## Antes do projeto

Um CAPS de Teresina (PI) estava migrando o registro dos atendimentos para o **PEC e-SUS APS**. A produção, porém, precisava continuar chegando à Fundação Municipal de Saúde (FMS) nos formatos do DATASUS, o **BPA** e a **RAAS-PSI**, que são capturados por programas próprios, o BPA-Mag e o RAAS3. Ficava a pergunta: dá para tirar esses arquivos direto do PEC?

O responsável pelo sistema reuniu o material de partida:

- os **PDFs oficiais** dos layouts de exportação do BPA e da RAAS (agosto/2026) e as notas do RAAS3 (versões 03.00, de 05/11/2026, e 03.01, de 06/11/2026);
- **arquivos de produção reais de 2020/2021**, no formato antigo, para conferir estrutura e campo de controle. Eles ficaram só na máquina, fora do Git, analisados apenas na estrutura;
- um **protótipo**, `gerar_raas.py`, que lia planilhas CSV, validava, montava o texto e calculava o campo de controle;
- o repositório **`esus-mapeamento-sql`**, um mapa externo do banco do PEC, usado como ponto de partida para as consultas.

## 09/11/2026: o início

O projeto começou com um texto de instruções, guardado em [prompt_original.md](../../docs/historico/prompt_original.md). Ele já trazia as **seis regras inegociáveis** que valem até hoje: layouts oficiais como fonte da verdade; nunca inventar tabelas ou colunas do PEC; banco somente leitura; LGPD; não gerar arquivo com erro bloqueante; e trabalhar em etapas pequenas, com testes. O trabalho foi dividido em etapas, de 0 a 6:

| Etapa | O que foi feito |
|---|---|
| 0. Inspeção | Transcrição dos PDFs em tabelas posição a posição; análise estrutural dos arquivos reais; inventário do mapa do PEC; ferramenta de inspeção do banco |
| 1. Mapeamento | Para cada campo do layout, a coluna do PEC ou a solução proposta (configuração, regra ou "não existe no PEC") |
| 2. Núcleo comum | Linhas de largura fixa geradas de especificações, validadores (CNS, CPF, CNES, CBO, IBGE, CID), campo de controle, relatório |
| 3. RAAS | Extração, validação e geração da RAAS-PSI |
| 4. BPA | Geração do BPA-C e do BPA-I, com folhas e sequências |
| 5. Testes | Testes unitários, de ida e volta com os arquivos reais e de ponta a ponta num banco simulado |
| 6. Documentação | README, configuração, relatório e aviso de LGPD |

Achados da inspeção:

- Os **arquivos reais** (29, sendo 14 de produção: 5 RAAS e 9 BPA) eram do layout antigo, menores que o atual. Quatro tinham dois CNES no mesmo arquivo, e alguns eram cópias idênticas. O campo de controle recalculado conferiu, exceto em dois arquivos RAAS de janeiro/2021, que ficaram como pergunta à FMS ([D21](../../docs/decisoes.md#d21-arquivos-raas-de-janeiro2021-com-controle-que-não-fecha)).
- O **mapa do PEC** cobria a versão 5.5.28, com 1.180 tabelas, mas nada sobre CAPS, BPA ou RAAS. Serviu de padrão de junção, não de extração pronta.
- Sem acesso ao banco real, as consultas foram testadas num **banco simulado** com dados 100% fictícios ([D03](../../docs/decisoes.md#d03-banco-simulado-enquanto-o-pec-real-não-está-acessível)).

Nesse dia nasceu a primeira versão: núcleo comum, geração da RAAS-PSI e do BPA, configuração por unidade, **janela tkinter**, banco simulado, testes e documentação. Commit `5e8e38b`, "Sistemas PEC para BPA e RAAS-PSI".

## 10 a 15/11/2026: os primeiros testes de importação

A teoria encontrou os programas oficiais:

- **BPA-Mag:** o arquivo de teste passou da leitura do cabeçalho e da competência, mas a importação parou com um erro interno do próprio programa, `Column unknown PRD_SEM_CPF`. O campo tinha entrado na versão 05.00, obrigatória desde 07/07/2026: o programa e a base local estavam em versões diferentes. A regra adotada ali vale até hoje: **não alterar o arquivo para contornar erro de programa oficial nem mexer na base dele** ([D07](../../docs/decisoes.md#d07-não-contornar-erro-dos-sistemas-oficiais)).
- **RAAS3:** o arquivo de teste (10 pacientes fictícios, 39 ações) teve o cabeçalho lido e depois falhou com "ERRO AO LER A LINHA: 2". Sete variações foram testadas, de A a G (tamanho da linha 15, caráter, município, formato 02.35, formato 03.00). Os textos internos do RAAS3 mostraram que a importação grava campos como "paciente sem CPF" e "caráter do atendimento".
- **Incidente no RAAS3 (10/11):** um backup antigo foi restaurado sobre a base, e o RAAS3 passou a falhar no login. A correção indicada foi renomear os arquivos da base com o programa fechado, sem apagar nada; não há registro de que tenha sido feita. Lição registrada em [Backup e recuperação](../8_operacao/backup_e_recuperacao.md).
- **Novembro bloqueado:** o DATASUS ainda não tinha publicado o BDSIA de 11/2026. O sistema bloqueia em vez de contornar ([D17](../../docs/decisoes.md#d17-bdsia-automático-e-sem-contorno)).

## 11/11/2026: primeiro envio ao GitHub (0.2.0)

- **CID do histórico:** paciente sem CID no mês (quem só foi a grupos, por exemplo) passa a usar o CID mais recente registrado na unidade, com aviso.
- **CPF primeiro:** CPF válido tem prioridade sobre o CNS; paciente sem nenhum dos dois bloqueia.
- **Digitação de CNS ou CPF** para quem não tem nenhum dos dois no PEC, guardada fora do Git: a única exceção à regra de não digitar dados por paciente ([D30](../../docs/decisoes.md#d30-a-unidade-não-digita-dados-por-paciente)).
- **Cenário de importação** no banco simulado, para testar o BPA-Mag e o RAAS3 sem o PEC.
- Repositório privado criado no GitHub (commits `cf19650` e `f48b665`).

## 16/11/2026: o formato aceito

O dia da virada. O responsável trouxe arquivos exportados pelos próprios programas oficiais (RAAS 02.35, RAAS3 03.00 e BPA-Mag 05.00), analisados só na estrutura. A comparação revelou que **os programas não gravam exatamente o que os PDFs descrevem**:

| Ponto | Como os programas oficiais gravam |
|---|---|
| Cabeçalho da RAAS | 146 posições, e não as 159 do PDF |
| Cabeçalho do BPA | 128 posições, e não as 132 do PDF |
| Município na RAAS | 6 dígitos e um espaço, sem o dígito verificador (o layout aceita) |
| Caráter do atendimento | `01` |
| Versão do BDSIA | Em maiúscula (`202610A`) |
| Folhas do BPA-I | Contadas por profissional |
| Posições reservadas | Um código interno dos programas, que o projeto decidiu **não reproduzir**: arquivo de sistema externo deixa em branco, como manda o layout ([D12](../../docs/decisoes.md#d12-origem-ext-e-versão-própria-no-cabeçalho)) |

O sistema passou a gravar como os programas, por ajustes de configuração (`layout_overrides`), sem alterar a especificação oficial ([D10](../../docs/decisoes.md#d10-formato-dos-programas-oficiais)). Destino e órgão foram copiados das remessas reais: FUNDACAO MUNICIPAL DE SAUDE, indicador `M` ([D11](../../docs/decisoes.md#d11-destino-e-órgão-como-nas-remessas-reais)).

**Resultado: o RAAS3 e o BPA-Mag aceitaram a importação dos arquivos de teste**, com dados fictícios (RAAS de 10/2026 e BPA de 11/2026). Isso encerrou as dúvidas de formato.

No mesmo dia:

- os dados fictícios ganharam nomes completos ("TESTE MARIA SILVA") e cadastros preenchidos;
- um guia de códigos trazido pelo responsável, gerado por IA, foi conferido no SIGTAP e tinha erros: classificação de serviço trocada, códigos de teste rápido inexistentes, CIDs não aceitos ([D52](../../docs/decisoes.md#d52-guia-de-códigos-trazido-pelo-responsável-conferido-no-sigtap)). A lição: **o SIGTAP é a referência**, acima de qualquer lista externa;
- regras de preenchimento foram revistas: CID principal, prontuário em branco, uso de drogas pela regra original e destino ([D33](../../docs/decisoes.md#d33-cid-principal-da-raas), [D36](../../docs/decisoes.md#d36-prontuário-em-branco), [D37](../../docs/decisoes.md#d37-uso-de-drogas-pela-regra-original), [D38](../../docs/decisoes.md#d38-destino-permanência-para-todos)).

## 25/11/2026: o banco simulado refeito

Uma limpeza da pasta temporária do Windows apagou o ambiente do PostgreSQL de teste e seus dados. O banco foi recriado do zero com os scripts do projeto, o que provou que ele é reproduzível. Foi gerado um BPA de teste de 11/2026: 14 linhas de BPA-C, 12 de BPA-I, 5 folhas, campo de controle 1171.

## 27/11/2026: tela nova e glosas (0.3.0)

- **BPA-Mag:** o BPA fictício de 11/2026 foi importado, mas a exportação saiu só com o cabeçalho. O manual mostrou o caminho: importar o kit do SIA da competência e rodar a consistência, que é obrigatória antes de exportar. O `RELEXP.PRN` passou a ser gerado junto com o arquivo ([D15](../../docs/decisoes.md#d15-relexpprn-junto-com-o-arquivo-do-bpa)).
- **RAAS3:** a análise estrutural de uma exportação mostrou 7 pacientes fictícios de testes antigos misturados a 181 pacientes que não são de teste, na base do programa. Alerta registrado: **tirar os fictícios antes de exportar qualquer produção real**. A admissão de dois pacientes voltou errada, porque havia ação anterior à data de admissão; a regra foi corrigida no mesmo dia ([D35](../../docs/decisoes.md#d35-data-de-admissão)).
- **Tela nova, aprovada pelo responsável:** a janela tkinter deu lugar a uma tela no navegador, servida só no próprio computador, com duas áreas, **Produção** e **Glosas** ([D04](../../docs/decisoes.md#d04-tela-no-navegador-servida-só-neste-computador)).
- **Glosas:** a correção feita na tela é guardada e reaplicada em toda geração do mês, e bloqueia se o PEC mudar depois ([D60](../../docs/decisoes.md#d60-como-a-glosa-funciona) a [D63](../../docs/decisoes.md#d63-ainda-sem-preencher-na-ficha)).
- **Decisões revistas:** documento digitado vale em todos os meses (D30), origem confirmada como demanda espontânea (D34), admissão pela ficha mais antiga (D35) e destino permanência para todos, salvo óbito (D38).
- O mapa do PEC foi atualizado para a **versão 5.6.1**; as colunas usadas pelo sistema são iguais nas duas versões.
- Uma reorganização de pastas foi iniciada e interrompida; o estado do projeto ficou guardado numa cópia de segurança.

## 01/12/2026: reorganização e wiki (0.4.0)

O responsável pediu que o projeto ficasse "o mais organizado possível", com métodos de engenharia de software, segurança mínima e documentação completa.

- **Estrutura:** código como pacote Python em `src/pec_bpa_raas/`, com um ponto de entrada único (`python -m pec_bpa_raas <comando>`), `pyproject.toml`, dependências com versões fixas e `Instalar sistema.bat` ([D08](../../docs/decisoes.md#d08-organização-do-projeto)).
- **Qualidade:** lint (ruff), 375 testes com cobertura de 85% e CI no GitHub (Linux com banco simulado e Windows), mais Dependabot.
- **Segurança:** verificador de LGPD (`tools/verifica_seguranca.py`) no gancho de commit e na CI, que bloqueia caminhos proibidos, arquivos de produção e números com dígito verificador válido de CPF ou CNS, sem nunca mostrar o valor. O histórico inteiro do Git foi conferido.
- **Correção:** geração bloqueada passou a tirar da pasta do mês o arquivo da geração anterior, para não ser enviado por engano ([D09](../../docs/decisoes.md#d09-geração-bloqueada-tira-da-pasta-o-arquivo-da-geração-anterior)).
- **Documentação:** `docs/` reorganizada (requisitos, arquitetura, decisões, situação, operação, especificação, oficiais e histórico), `SECURITY.md`, `CONTRIBUTING.md` e `CHANGELOG.md`.
- **Git:** o trabalho de 11/11 a 27/11, que ainda não tinha commit, foi registrado num commit próprio, copiado da cópia de segurança (`1662c51`), e a reorganização em outro (`9c32847`). Os dois entraram na `main` pelo pull request #1, com a CI verde.
- **Coautoria:** a pedido do responsável, commits e pull requests não levam o assistente de IA como coautor ([D06](../../docs/decisoes.md#d06-commit-e-push-só-quando-o-responsável-pedir)). Em 02/12/2026, quando o repositório ficou público, o histórico foi reescrito para tirar a coautoria dos três primeiros commits.
- **README** reescrito (pull request #2) e **esta wiki** criada, contando a história e ampliando a documentação.

## O que esta história ensina

Os aprendizados estão reunidos em [Lições aprendidas](licoes_aprendidas.md). Os três principais: **só o teste de importação diz se o formato está certo**; **regra que o PEC não cobre vira decisão registrada, nunca valor inventado**; e **dado real se analisa só na estrutura**.

## Leia também

- [Status do projeto](status.md)
- [Roadmap](roadmap.md)
- [Notas de versão](../9_comunidade/notas_de_versao.md)

<!-- navegação: gerada por tools/gera_navegacao_wiki.py a partir de _Sidebar.md; não edite à mão -->

---

[← A visão do prontuário único](prontuario_unico.md) · [Início](../README.md) · [Índice](../_Sidebar.md) · [Público-alvo e personas →](publico_alvo_e_personas.md)

<sub>Wiki do PEC → BPA e RAAS · sem dados de pacientes (LGPD) · em caso de divergência, valem os documentos de docs/</sub>
<!-- fim da navegação -->
