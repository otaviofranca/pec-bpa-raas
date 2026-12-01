# Perguntas frequentes

## Sobre o projeto

**O sistema substitui o BPA-Mag e o RAAS3?**
Não. Ele gera os arquivos que esses programas importam. A importação, a consistência e a exportação continuam nos programas oficiais, e a entrega à FMS continua manual.

**O sistema altera o PEC?**
Não. O acesso é somente leitura, conferido a cada conexão. O que estiver errado no PEC precisa ser corrigido no próprio PEC.

**Já dá para usar com a produção real?**
Ainda não. O formato foi aceito pelo RAAS3 e pelo BPA-Mag com dados fictícios, mas as consultas só rodaram num banco simulado. Antes, é preciso o acesso ao PEC real e a verificação de [verificar_banco_real.md](../../docs/operacao/verificar_banco_real.md) ([Status](../1_projeto/status.md)).

**Serve para outras unidades?**
Sim, por configuração: cada unidade tem um `config/<unidade>.yml`, e o código é o mesmo ([Configuração da unidade](../3_instalacao/configuracao_da_unidade.md)). Cada unidade nova precisa verificar o banco e fazer o teste de importação.

**E APAC e AIH?**
Estão no [Roadmap](../1_projeto/roadmap.md). A APAC é do SIA (ambulatorial de alta complexidade); a AIH é do SIH (internação). Os dois dependem de números de autorização que, até onde o projeto verificou, o PEC não guarda.

**Por que o sistema é tão rígido com o layout?**
Porque o arquivo só é útil se o programa oficial aceitar. Os layouts oficiais são a fonte da verdade, e nenhuma posição ou domínio é inventado. As diferenças entre o PDF e o que os programas gravam ficam documentadas e configuradas ([Layouts dos arquivos](../5_tecnico/layouts.md)).

## Sobre o uso

**Quando rodar a produção do mês?**
Depois do último dia do mês e da carga noturna do PEC. A RAAS depende ainda da publicação do BDSIA da competência pelo DATASUS.

**Por que a tela abre no mês anterior?**
Porque a produção enviada costuma ser a do mês que acabou.

**Preciso atualizar a base do CNES todo mês?**
Sim, uma vez por mês. Ela confere profissional, CBO e serviço; sem ela, aparece o aviso `CNES_SEM_BASE`. Os problemas apontados com o CNES são só avisos.

**E o SIGTAP e o BDSIA?**
Atualizam-se sozinhos a cada execução, com internet. Sem internet, o sistema usa o que já está salvo e avisa no relatório.

**Qual a diferença entre "Buscar dados do PEC" e "Gerar arquivos"?**
Buscar confere tudo e mostra o que impede gerar, **sem gravar nem mover arquivo**. Gerar grava os arquivos, se não houver erro bloqueante.

**O arquivo do mês sumiu da pasta. O que houve?**
Uma geração foi bloqueada, e o arquivo da geração anterior foi movido para `anteriores/<data-hora>/`, para não ser enviado por engano. Nada foi apagado ([D09](../../docs/decisoes.md#d09-geração-bloqueada-tira-da-pasta-o-arquivo-da-geração-anterior)).

**Por que o nome do paciente aparece na tela, mas não no relatório?**
É a única exceção autorizada: o nome é buscado no PEC na hora, só para a tela, e não vai para arquivo, relatório ou log ([D02](../../docs/decisoes.md#d02-nenhum-dado-pessoal-em-relatório-log-ou-mensagem-de-erro)).

**Um paciente não tem CPF nem cartão SUS no PEC. E agora?**
Clique em **Corrigir** no erro `SEM_DOCUMENTO` e digite um dos dois na ficha. O número vale para todos os meses, até o PEC ser preenchido ([D30](../../docs/decisoes.md#d30-a-unidade-não-digita-dados-por-paciente)).

**Por que o CPF tem prioridade sobre o cartão SUS?**
É decisão do responsável, a confirmar com a FMS: CPF válido primeiro; sem ele, o CNS; nunca os dois no mesmo registro ([D31](../../docs/decisoes.md#d31-identificação-do-paciente-cpf-primeiro)). O teste de importação de 16/11/2026 aceitou pacientes identificados por CPF.

**Uma atividade em grupo não entrou no BPA-I. Por quê?**
Porque não tinha participantes identificados. Registre os participantes no PEC (aviso `ATIVIDADE_SEM_PARTICIPANTE`).

**Por que todos os pacientes saem como "permanência", mesmo com alta?**
Por decisão do responsável, a confirmar com a FMS: as condutas do PEC não são lidas para o destino; só o óbito do cadastro o muda. A ficha de glosa permite mudar o destino de um paciente ([D38](../../docs/decisoes.md#d38-destino-permanência-para-todos)).

**Por que a origem é sempre "demanda espontânea"?**
Porque o PEC não permite informar as outras origens ([D34](../../docs/decisoes.md#d34-origem-do-paciente-demanda-espontânea)).

**O faturamento recusou o arquivo por um erro. Reenvio só o registro corrigido?**
Não: um erro reprova o arquivo inteiro. Corrija na área Glosas e no PEC, gere de novo a produção completa do mês e reenvie todos os arquivos ([Glosas](glosas.md)).

**Corrigi o PEC depois de corrigir a glosa e a geração bloqueou. É defeito?**
Não, é proteção. Se o PEC passou a ter **o mesmo** valor da correção, não bloqueia. Se passou a ter **outro**, a correção está desatualizada: abra a glosa, confira e salve de novo ou remova.

**Posso usar o arquivo gerado com o banco simulado para testar o RAAS3?**
Sim, numa instalação de teste ou com backup. **Nunca** envie esse arquivo à FMS, e tire os pacientes fictícios da base do programa antes de exportar produção real.

## Sobre segurança e dados

**Onde ficam os dados pessoais?**
Só nos arquivos de produção (`saida/`), nas correções de glosa (`dados/complementos/`), na base do CNES (`dados/cnes/`, com CNS de profissionais) e, em memória, na tela. Nada disso vai para o Git ([Segurança e autenticação](../5_tecnico/seguranca.md)).

**Alguém de outro computador pode acessar a tela?**
Não. O servidor escuta só em 127.0.0.1, numa porta sorteada, com senha nova a cada abertura e conferência do endereço.

**Posso mandar o relatório para alguém me ajudar?**
O relatório só tem IDs técnicos e códigos, então pode, se necessário. Os arquivos de produção, não: eles têm dados de pacientes.

**Posso colar um trecho do arquivo gerado numa conversa com IA para tirar uma dúvida?**
Não. Descreva a estrutura (tipo de linha, posição, mensagem), nunca o conteúdo.

**O que acontece se alguém tentar fazer commit de um arquivo de produção?**
O gancho de commit bloqueia, assim como a CI. O verificador também bloqueia números com cara de CPF ou CNS válidos, sem mostrar o valor ([SECURITY.md](../../SECURITY.md)).

## Sobre desenvolvimento

**Como rodo os testes sem o banco simulado?**
`python -m pytest -m "not banco"`, ou só `python -m pytest`: sem as variáveis `PG*`, os testes de banco são pulados.

**Posso editar os arquivos YAML de `layouts/`?**
Não à mão: eles são gerados das tabelas de `docs/especificacao/layout_*.md` por `tools/gera_specs.py`.

**Onde está a regra X?**
Em [docs/decisoes.md](../../docs/decisoes.md), com data e lugar no código; resumo em [Regras de negócio](../5_tecnico/regras_de_negocio.md).

**Como proponho uma mudança?**
Num ramo, com teste, documentação e pull request ([Guia de contribuição](../7_desenvolvimento/guia_de_contribuicao.md)).

## Leia também

- [Solução de problemas](../3_instalacao/solucao_de_problemas.md)
- [Glossário](../1_projeto/glossario.md)
- [Guia do usuário](guia_do_usuario.md)

<!-- navegação: gerada por tools/gera_navegacao_wiki.py a partir de _Sidebar.md; não edite à mão -->

---

[← Glosas](glosas.md) · [Início](../README.md) · [Índice](../_Sidebar.md) · [5. Técnico →](../5_tecnico/README.md)

<sub>Wiki do PEC → BPA e RAAS · sem dados de pacientes (LGPD) · em caso de divergência, valem os documentos de docs/</sub>
<!-- fim da navegação -->
