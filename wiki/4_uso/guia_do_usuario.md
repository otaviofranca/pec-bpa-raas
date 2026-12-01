# Guia do usuário

Para quem gera a produção do mês. O manual de referência é [docs/operacao/uso.md](../../docs/operacao/uso.md); este guia explica a tela com mais calma e com as [capturas](capturas_de_tela.md).

## Abrir a tela

Dois cliques em **`Abrir sistema.bat`**. A tela abre numa janela própria, sem barra de endereço, e funciona **só neste computador**: ninguém de outra máquina consegue acessá-la. Cada abertura usa uma senha nova, invisível para quem usa.

Se aparecer "Falta instalar o sistema", rode antes `Instalar sistema.bat` ([Instalação local](../3_instalacao/instalacao_local.md)).

A tela fecha sozinha uns 3 minutos depois que a janela é fechada.

## As partes da tela

![Área Produção antes de buscar os dados, com a unidade fictícia de teste](../imagens/tela_producao_inicio.png)

| Onde | O que tem |
|---|---|
| Menu lateral, em cima | Nome e CNES da unidade; as duas áreas, **Produção** e **Glosas** |
| Menu lateral, embaixo | A unidade (lista de `config/`), quando os dados foram buscados no PEC e o link **Atualizar base do CNES** |
| Topo | O mês, com as setas para trocar, e o botão **Buscar dados do PEC** |
| Centro | Os dois passos (buscar e gerar), um quadro por instrumento, o que impede gerar, os avisos e os arquivos do mês |
| Rodapé | Situação do PEC ("PEC consultado, somente leitura"), versão do SIGTAP e do BDSIA, base do CNES e "Roda só neste computador" |

## Produção: a rotina do mês

1. **Escolha o mês** nas setas. A tela já abre no mês anterior, que é a produção que costuma ser enviada.
2. **Atualize a base do CNES** uma vez por mês. Leva de 13 a 22 minutos quando há base nova e precisa de internet. A tela pergunta antes de começar.
3. Clique em **Buscar dados do PEC**. O sistema lê o PEC, aplica as regras e confere tudo, **sem gerar arquivo**. Depois:
   - cada quadro (RAAS, BPA-I e BPA-C) mostra usuários, ações, atendimentos ou linhas, e quantos erros há;
   - **O que impede gerar** lista os erros: onde (RAAS ou BPA), quem (o nome do paciente, buscado no PEC só para a tela), o campo e o que aconteceu;
   - os **avisos** aparecem à parte: não impedem, mas pedem atenção.

   ![Área Produção depois da busca: quadros por instrumento e a lista do que impede gerar](../imagens/tela_producao_conferida.png)

4. **Corrija no PEC** o que é erro de registro (cadastro, CID, CBO, participantes) e busque de novo. O link **Corrigir** de um erro leva à ficha do registro na área Glosas, para os casos que se resolvem ali, como o CPF ou o cartão SUS de quem não tem nenhum dos dois no PEC.
5. Sem erros, clique em **Gerar arquivos**. Se o arquivo fosse sair só com o cabeçalho, sem nenhuma ação, a tela avisa antes ([D20](../../docs/decisoes.md#d20-arquivo-sem-produção)).
6. Clique em **Abrir pasta**. Os arquivos estão prontos para importar:

| Arquivo | O que fazer |
|---|---|
| `AAxxxxxx.mmm` | Importar no RAAS3 |
| `AAxxxxxx_PROTOCOLO.mmm` | Entregar junto com a RAAS |
| `PAxxxxxx.mmm` | Importar no BPA-Mag (BPA-C e BPA-I no mesmo arquivo) |
| `RELEXP.PRN` | Entregar junto com o BPA |

7. **Importe** no RAAS3 e no BPA-Mag (no BPA-Mag, rode a consistência antes de exportar) e **entregue** à FMS.

> Os arquivos de produção têm dados de pacientes. Não copie para fora do computador da unidade, a não ser para a entrega à FMS.

### Se a geração for bloqueada

Com qualquer erro bloqueante, o arquivo novo não é gravado. Se havia na pasta do mês um arquivo de uma geração anterior (por exemplo, um que o faturamento recusou), ele vai para `anteriores/<data-hora>/`, com o aviso `ARQUIVO_ANTERIOR_RETIRADO`, para não ser enviado por engano. Nada é apagado. Só buscar os dados não mexe em nenhum arquivo.

## Glosas: quando o faturamento aponta um erro

![Área Glosas com a ficha da RAAS aberta, preenchida com dados fictícios](../imagens/tela_glosas_ficha.png)

1. Abra **Glosas** no menu lateral.
2. **Procure** o registro pelo nome, CPF ou procedimento (pelo menos 3 letras). Os resultados mostram o instrumento e as ações ou o atendimento.
3. Clique no registro: a **ficha** abre no formato do formulário oficial (RAAS, BPA-I ou BPA-C), já preenchida com o que veio do PEC. CPF e cartão SUS aparecem mascarados.
4. Anote em **Erro informado pelo faturamento** o que a FMS apontou.
5. Altere o campo com erro e clique em **Salvar correção**. A ficha confere o valor na hora, com as mesmas regras da geração.
6. Corrija também **no PEC**: a correção da tela vale para o arquivo; o PEC não muda.
7. Com todas as glosas corrigidas, clique em **Gerar a produção completa de novo** e reenvie **todos** os arquivos do mês: um erro reprova o arquivo inteiro.

A correção fica guardada neste computador e é aplicada em toda geração daquele mês, inclusive pelo terminal. Se o PEC mudar depois, ou se o registro sumir da produção, a geração é bloqueada até a glosa ser conferida ou removida. Detalhes em [Glosas](glosas.md).

## Quem não tem CPF nem cartão SUS no PEC

O erro `SEM_DOCUMENTO` aparece em **O que impede gerar**. Clique em **Corrigir**, digite o CPF ou o cartão SUS na ficha (nunca os dois) e salve. O número digitado vale **para todos os meses**, até o PEC ser preenchido; o PEC sempre tem prioridade ([D30](../../docs/decisoes.md#d30-a-unidade-não-digita-dados-por-paciente)). Complete o cadastro no PEC assim que possível.

## Mensagens da tela

| Mensagem | Significado |
|---|---|
| "Buscando os dados no PEC e conferindo... aguarde." | Busca em andamento |
| "Gerando os arquivos... aguarde." | Geração em andamento |
| "Busque os dados do PEC primeiro." | O botão de gerar só funciona depois da busca |
| "Resolva o que impede gerar, mostrado acima." | Há erros bloqueantes |
| "Os arquivos ficam na pasta do mês, prontos para importar." | Geração concluída |
| "Aguarde: já há uma busca ou geração em andamento." | Uma operação por vez |
| "O sistema não respondeu. Feche a janela e abra de novo pelo atalho." | A tela fechou; abra de novo |

Mais casos em [Solução de problemas](../3_instalacao/solucao_de_problemas.md).

## Leia também

- [Tutoriais passo a passo](tutoriais.md)
- [Relatório de validação](relatorio_de_validacao.md)
- [Perguntas frequentes](faq.md)

<!-- navegação: gerada por tools/gera_navegacao_wiki.py a partir de _Sidebar.md; não edite à mão -->

---

[← 4. Uso](README.md) · [Início](../README.md) · [Índice](../_Sidebar.md) · [Tutoriais passo a passo →](tutoriais.md)

<sub>Wiki do PEC → BPA e RAAS · sem dados de pacientes (LGPD) · em caso de divergência, valem os documentos de docs/</sub>
<!-- fim da navegação -->
