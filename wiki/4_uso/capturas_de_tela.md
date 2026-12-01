# Capturas de tela

As telas do sistema em 01/12/2026, versão 0.4.0. **Todas as imagens usam só dados fictícios**: a unidade de teste `caps_teste` (CNES 9999990) do [banco simulado](../3_instalacao/docker.md), com pacientes "PACIENTE FICTICIO", mães "MAE FICTICIA" e endereços "RUA FICTICIA". A unidade fictícia tem erros de propósito, para mostrar o relatório.

> Capturas de tela com dados reais **nunca** entram no repositório, na wiki ou em conversas com IA ([SECURITY.md](../../SECURITY.md)).

## Produção, antes de buscar

![Produção antes da busca](../imagens/tela_producao_inicio.png)

- No menu lateral: a unidade, o CNES e as duas áreas. Embaixo, a lista de unidades, "Dados buscados no PEC: ainda não" e o link **Atualizar base do CNES**.
- No topo: o mês (outubro de 2026) e **Buscar dados do PEC**.
- Os dois passos: 1, buscar; 2, gerar.
- Um quadro por instrumento, ainda "Aguardando": RAAS (usuários e ações), BPA-I (atendimentos; o arquivo é o mesmo do BPA-C) e BPA-C (linhas e procedimentos).
- **Gerar arquivos** desabilitado, com "Busque os dados do PEC primeiro.", e **Arquivos do mês** vazio.
- No rodapé: "PEC ainda não consultado", "Sem base do CNES" e "Roda só neste computador".

## Produção, depois de buscar

![Produção depois da busca, com erros](../imagens/tela_producao_conferida.png)

- O passo 1 marcado como feito.
- Os quadros com os números: na unidade fictícia, RAAS com 23 usuários e 32 ações; BPA-I com 7 atendimentos; BPA-C com 2 linhas e 8 procedimentos. Cada quadro mostra quantos erros há.
- **O que impede gerar**: uma linha por erro, com onde (RAAS ou BPA), quem (o nome vem do PEC na hora, só para a tela), o campo e o que aconteceu. O link **Corrigir** leva à ficha na área Glosas.
- Os erros da unidade fictícia são os casos de teste do banco simulado: cadastro duplicado, CNS inválido, data de nascimento faltando, paciente sem documento, indígena sem etnia, raça/cor faltando.
- No rodapé: "PEC consultado, somente leitura", SIGTAP 10/2026 e BDSIA 202610A.

## Glosas, sem glosa registrada

![Glosas sem nenhuma glosa](../imagens/tela_glosas_inicio.png)

- "Nenhuma glosa neste mês", com o lembrete de que um erro reprova o arquivo inteiro.
- A busca por nome, CPF ou procedimento; a lista "Informadas pelo faturamento", ainda vazia ("Quando o faturamento informar um erro, procure o registro acima."); e o espaço onde a ficha vai aparecer.
- **Gerar a produção completa de novo**, que só fica ativo quando há glosas e todas estão corrigidas, sem nenhuma em aberto.

## Glosas, procurando um registro

![Resultados da procura na área Glosas](../imagens/tela_glosas_procura.png)

- A procura por "FICTICIO" traz os registros da produção do mês: o nome, o instrumento e o número de ações (RAAS) ou a data do atendimento (BPA-I).
- No máximo 30 resultados, a partir de 3 letras.

## Glosas, ficha aberta

![Ficha da RAAS aberta na área Glosas](../imagens/tela_glosas_ficha.png)

- A glosa registrada aparece na lista "Informadas pelo faturamento", como "Por corrigir".
- **Erro informado pelo faturamento**: campo para anotar o que a FMS apontou.
- A **ficha da RAAS** no formato do formulário oficial "Formulário da Atenção Psicossocial no CAPS": identificação do estabelecimento, do usuário e dados do atendimento, já preenchidos com o que veio do PEC. O que o formulário não tem fica num quadro à parte ([D62](../../docs/decisoes.md#d62-fichas-no-formato-dos-formulários-oficiais)).
- **Salvar correção** e **Remover glosa**.

## Como as imagens foram feitas

Com o sistema rodando sobre o banco simulado, a tela foi aberta no Microsoft Edge sem janela e controlada pelo protocolo de depuração do navegador, sempre com as variáveis `PG*` apontando para o banco simulado. A glosa de teste registrada ao abrir a ficha foi removida em seguida, pela própria tela.

Para atualizar as imagens depois de mudar a tela, repita o processo **só com o banco simulado** e salve em `wiki/imagens/` com os mesmos nomes. Não há GIFs: as imagens estáticas mostram todas as telas.

## Leia também

- [Guia do usuário](guia_do_usuario.md)
- [Exemplos de uso](exemplos_de_uso.md)
- [Funcionalidades detalhadas](funcionalidades.md)

<!-- navegação: gerada por tools/gera_navegacao_wiki.py a partir de _Sidebar.md; não edite à mão -->

---

[← Funcionalidades detalhadas](funcionalidades.md) · [Início](../README.md) · [Índice](../_Sidebar.md) · [Exemplos de uso →](exemplos_de_uso.md)

<sub>Wiki do PEC → BPA e RAAS · sem dados de pacientes (LGPD) · em caso de divergência, valem os documentos de docs/</sub>
<!-- fim da navegação -->
