# Lições aprendidas

O que três semanas de testes de importação, decisões e incidentes ensinaram. Cada lição diz o que aconteceu e o que o projeto faz hoje por causa dela. Quem for estender o sistema para APAC ou AIH deve ler esta página antes.

## Sobre formatos e programas oficiais

### 1. Só o teste de importação diz se o formato está certo

**O que aconteceu:** os arquivos seguiam o PDF à risca, e o RAAS3 recusou: "ERRO AO LER A LINHA: 2". Sete variações depois, a causa apareceu nos arquivos exportados pelos próprios programas: eles gravam um cabeçalho de 146 posições, e não as 159 do PDF, além de outras diferenças.

**Hoje:** as diferenças ficam em `layout_overrides`, na configuração da unidade, sem alterar a especificação oficial ([D10](../../docs/decisoes.md#d10-formato-dos-programas-oficiais)). Todo instrumento novo passa por um teste de importação antes do uso real.

### 2. Não se contorna erro de programa oficial

**O que aconteceu:** o BPA-Mag parou com `Column unknown PRD_SEM_CPF`, um erro interno, porque o programa e a base local estavam em versões diferentes. Mudar o arquivo para "passar" teria escondido o problema.

**Hoje:** é regra não alterar o arquivo gerado para contornar erro do BPA-Mag ou do RAAS3 e não mexer na base deles ([D07](../../docs/decisoes.md#d07-não-contornar-erro-dos-sistemas-oficiais)).

### 3. Código interno de programa não se copia

**O que aconteceu:** os programas oficiais gravam um código próprio nas posições reservadas do layout.

**Hoje:** o sistema deixa essas posições em branco, como manda o layout para sistema externo, e identifica a origem como `EXT` ([D12](../../docs/decisoes.md#d12-origem-ext-e-versão-própria-no-cabeçalho)).

## Sobre dados

### 4. Campo que o PEC não tem vira decisão registrada

**O que aconteceu:** origem do paciente, destino, caráter do atendimento, autorização e uso de drogas não têm coluna direta no PEC.

**Hoje:** cada um tem uma regra explícita ou um valor de configuração, com decisão datada em [docs/decisoes.md](../../docs/decisoes.md) e, quando cabe, uma pergunta à FMS. Nunca um valor chutado.

### 5. Lista externa não substitui a tabela oficial

**O que aconteceu:** um guia de códigos gerado por IA trazia classificação de serviço trocada, códigos de teste rápido que não existem e CIDs não aceitos.

**Hoje:** o SIGTAP da competência é a referência para código, nome e instrumento de cada procedimento ([D51](../../docs/decisoes.md#d51-o-sigtap-é-a-referência), [D52](../../docs/decisoes.md#d52-guia-de-códigos-trazido-pelo-responsável-conferido-no-sigtap)).

### 6. Banco simulado prova a consulta, não o PEC

**O que aconteceu:** os testes passam no banco simulado porque ele grava o procedimento realizado na coluna que a consulta lê. Mas o mapa do PEC sugere que essa coluna pode guardar resultados de exames.

**Hoje:** a dúvida é o primeiro item da verificação do banco real, com o comando `diagnostico` pronto para respondê-la ([verificar_banco_real.md](../../docs/operacao/verificar_banco_real.md)).

### 7. Dado real se analisa só na estrutura

**O que aconteceu:** o projeto precisou estudar arquivos reais de produção e exportações dos programas oficiais, cheios de dados pessoais.

**Hoje:** as ferramentas mostram só estrutura e contagens; nenhum conteúdo de linha é exibido, copiado para o projeto ou levado a conversas com IA ([Segurança e autenticação](../5_tecnico/seguranca.md)).

## Sobre operação

### 8. Dado de teste contamina base oficial

**O que aconteceu:** pacientes fictícios de testes antigos ficaram misturados a pacientes reais na base do RAAS3.

**Hoje:** os testes de importação usam instalação de teste ou backup, e há um alerta registrado para tirar os fictícios antes de exportar produção real ([teste_importacao.md](../../docs/operacao/teste_importacao.md)).

### 9. Backup antes de mexer em base de programa oficial

**O que aconteceu:** restaurar um backup antigo sobre a base do RAAS3 fez o programa falhar no login.

**Hoje:** qualquer teste começa com backup ou instalação de teste, e correções na base são feitas com o programa fechado, renomeando arquivos em vez de apagar ([Backup e recuperação](../8_operacao/backup_e_recuperacao.md)).

### 10. Arquivo recusado não pode ficar parecendo atual

**O que aconteceu:** quando uma geração era bloqueada, o arquivo da geração anterior continuava na pasta do mês, ao lado do relatório novo, e poderia ser enviado por engano.

**Hoje:** ele é movido para `anteriores/<data-hora>/`, com o aviso `ARQUIVO_ANTERIOR_RETIRADO`, e nada é apagado ([D09](../../docs/decisoes.md#d09-geração-bloqueada-tira-da-pasta-o-arquivo-da-geração-anterior)).

### 11. Um erro reprova o arquivo inteiro

**O que aconteceu:** a glosa não recusa só um registro: o arquivo todo volta.

**Hoje:** a correção de glosa é guardada e reaplicada em toda geração do mês, e a produção inteira é gerada e enviada de novo ([D60](../../docs/decisoes.md#d60-como-a-glosa-funciona)).

### 12. A tabela oficial pode atrasar

**O que aconteceu:** novembro ficou bloqueado até o DATASUS publicar o BDSIA da competência.

**Hoje:** o sistema bloqueia e espera, sem contornar ([D17](../../docs/decisoes.md#d17-bdsia-automático-e-sem-contorno)). O fechamento do mês precisa contar com isso.

## Sobre o projeto

### 13. Pasta temporária some

**O que aconteceu:** uma limpeza do Windows apagou o banco simulado, que morava numa pasta temporária.

**Hoje:** o banco simulado se recria por scripts, e a receita está em [banco_simulado.md](../../docs/operacao/banco_simulado.md). Nada que precise durar fica em pasta temporária.

### 14. Trabalho sem commit é trabalho em risco

**O que aconteceu:** o trabalho de 11/11 a 27/11 ficou semanas sem commit, e uma reorganização interrompida só não causou perda porque havia uma cópia de segurança.

**Hoje:** mudanças entram por ramo e pull request, com a CI verde ([Fluxo de Git](../7_desenvolvimento/fluxo_de_git.md)).

### 15. Proteção automática vale mais que lembrete

**O que aconteceu:** a regra de não versionar dados pessoais dependia de atenção a cada envio.

**Hoje:** um gancho de commit e a CI bloqueiam caminhos proibidos, arquivos de produção e números com cara de CPF ou CNS válidos, sem mostrar o valor encontrado ([Segurança e autenticação](../5_tecnico/seguranca.md)).

## Leia também

- [História do projeto](historia.md)
- [Como estender o sistema](../5_tecnico/como_estender.md)
- [Solução de problemas](../3_instalacao/solucao_de_problemas.md)

<!-- navegação: gerada por tools/gera_navegacao_wiki.py a partir de _Sidebar.md; não edite à mão -->

---

[← Glossário](glossario.md) · [Início](../README.md) · [Índice](../_Sidebar.md) · [2. Contexto do SUS →](../2_contexto/README.md)

<sub>Wiki do PEC → BPA e RAAS · sem dados de pacientes (LGPD) · em caso de divergência, valem os documentos de docs/</sub>
<!-- fim da navegação -->
