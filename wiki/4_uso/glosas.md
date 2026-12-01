# Glosas

**Glosa** é a recusa, pelo faturamento, de produção informada com erro. No fluxo da FMS, um erro reprova o **arquivo inteiro**: depois da correção, toda a produção do mês é gerada e enviada de novo. A área **Glosas** da tela existe para isso. As regras estão nas decisões [D60](../../docs/decisoes.md#d60-como-a-glosa-funciona) a [D63](../../docs/decisoes.md#d63-ainda-sem-preencher-na-ficha).

## Como funciona

1. O faturamento informa os erros.
2. Na área Glosas, o registro é procurado (nome, CPF ou procedimento) e aberto numa **ficha** no formato do formulário oficial: RAAS (2 páginas), BPA-I ou BPA-C ([D62](../../docs/decisoes.md#d62-fichas-no-formato-dos-formulários-oficiais)).
3. O campo com erro é alterado e salvo. O valor novo passa pelas mesmas validações da geração.
4. A correção fica guardada em `dados/complementos/glosas_<cnes>_<competência>.json`, **fora do Git**, e vale para o arquivo: o PEC não muda, e deve ser corrigido também.
5. Em **toda geração daquele mês**, pela tela ou pelo terminal, as correções são reaplicadas, com o aviso `CORRECAO_APLICADA`.
6. Com todas as glosas corrigidas, **Gerar a produção completa de novo** regera tudo, e todos os arquivos são reenviados.

## O ciclo de uma glosa

```mermaid
stateDiagram-v2
    [*] --> PorCorrigir: registro aberto na área Glosas
    PorCorrigir --> Corrigida: salvar correção válida
    Corrigida --> Aplicada: gerar o mês
    Aplicada --> Aplicada: cada nova geração do mês
    Aplicada --> Desatualizada: o PEC mudou o campo corrigido
    Aplicada --> SemRegistro: o registro sumiu da produção
    Desatualizada --> Corrigida: conferir e salvar de novo
    SemRegistro --> [*]: remover ou refazer
    Corrigida --> [*]: remover glosa
    PorCorrigir --> [*]: remover glosa
```

## Por que a correção bloqueia

A correção guarda também o valor que o PEC tinha quando ela foi feita. A cada geração, o sistema compara ([D61](../../docs/decisoes.md#d61-correção-desatualizada-bloqueia)):

| Situação | Resultado |
|---|---|
| O PEC continua com o valor antigo | A correção é aplicada (`CORRECAO_APLICADA`) |
| O PEC passou a ter o **mesmo** valor da correção | Não bloqueia: o PEC foi corrigido na origem |
| O PEC passou a ter **outro** valor | Erro `CORRECAO_DESATUALIZADA`: abrir a glosa, conferir e salvar de novo ou remover |
| O registro não está mais na produção | Erro `CORRECAO_NAO_APLICADA`: remover ou refazer |

Assim, uma correção antiga nunca sobrescreve em silêncio um dado que mudou no prontuário.

## Regras da ficha

- **Valores conferidos na hora**, com as mesmas regras da geração: CPF com dígito válido, código dentro do domínio do layout, datas no formato certo, etnia para raça/cor indígena, CID e CBO compatíveis com o procedimento.
- **CPF ou cartão SUS, nunca os dois** (`DOIS_DOCUMENTOS`). CPF e CNS aparecem mascarados (`••••••78909`): digitar substitui o valor mascarado.
- **Origem do paciente travada** em `01`, demanda espontânea, porque o PEC não permite informar as outras ([D34](../../docs/decisoes.md#d34-origem-do-paciente-demanda-espontânea)).
- **Destino:** a ficha permite mudar o destino. Alta (`03`) exige a data de conclusão e ajusta o motivo de saída para 18. O destino Atenção Básica (`02`) não tem motivo automático: é preciso informá-lo ([D39](../../docs/decisoes.md#d39-motivo-de-saída-pelo-destino)).
- **Uso de drogas coerente:** "Sim" exige ao menos um tipo; "Não", nenhum (`DROGA_INCOERENTE`).
- Campos que não podem ser alterados são recusados ("Campo que não pode ser alterado").

## Correções no BPA-C

No BPA consolidado, a correção é feita na linha (procedimento, CBO, idade). Se a correção deixar duas linhas iguais, elas são **juntadas** e o campo de controle é **recalculado**. Uma quantidade corrigida não apaga produção nova: se o PEC passou a ter outra quantidade, a correção fica desatualizada e bloqueia.

## Documento de quem não tem nenhum no PEC

É o caso especial. Quando o paciente não tem CPF nem cartão SUS no PEC (`SEM_DOCUMENTO`), o número digitado na ficha:

- é guardado em `dados/complementos/<cnes>.json`, e não no arquivo de glosas do mês;
- vale para **todos os meses**, até o PEC ser preenchido;
- perde a vez para o PEC assim que o PEC tiver um documento ([D30](../../docs/decisoes.md#d30-a-unidade-não-digita-dados-por-paciente)).

Já a correção de um documento que **existe** no PEC é uma correção comum, válida só para o mês da glosa.

## Proteção dos dados

- Os arquivos de correção ficam em `dados/complementos/`, fora do Git, só no computador da unidade: têm dados pessoais.
- O arquivo de correções não guarda nomes de pacientes; há teste automatizado para isso.
- Remover uma glosa desfaz as correções dela, inclusive o CPF ou cartão SUS digitado nela.

## O que ainda não está na ficha

O nome do profissional e a descrição do CID: o sistema não extrai nem guarda esses nomes ([D63](../../docs/decisoes.md#d63-ainda-sem-preencher-na-ficha)).

Uma divergência está registrada: o formulário oficial da RAAS diz "Hospital Geral" na origem 05, e o layout de 08/2026 diz "Hospital Dia". A ficha segue o layout ([D62](../../docs/decisoes.md#d62-fichas-no-formato-dos-formulários-oficiais)).

## Leia também

- [Guia do usuário](guia_do_usuario.md#glosas-quando-o-faturamento-aponta-um-erro)
- [Tutoriais: corrigir uma glosa](tutoriais.md#tutorial-3-corrigir-uma-glosa)
- [Capturas de tela](capturas_de_tela.md)

<!-- navegação: gerada por tools/gera_navegacao_wiki.py a partir de _Sidebar.md; não edite à mão -->

---

[← Relatório de validação](relatorio_de_validacao.md) · [Início](../README.md) · [Índice](../_Sidebar.md) · [Perguntas frequentes →](faq.md)

<sub>Wiki do PEC → BPA e RAAS · sem dados de pacientes (LGPD) · em caso de divergência, valem os documentos de docs/</sub>
<!-- fim da navegação -->
