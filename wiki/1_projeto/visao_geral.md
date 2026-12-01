# Visão geral

O **PEC → BPA e RAAS** lê a produção registrada no banco de dados do **PEC e-SUS APS** e gera os arquivos que os programas oficiais do DATASUS importam: a **RAAS-PSI**, no RAAS3, e o **BPA**, no BPA-Mag. Antes de gravar qualquer arquivo, confere cada registro com as tabelas oficiais (SIGTAP, CNES e BDSIA) e com o layout publicado. Se algo impede o envio, nada é gravado, e um relatório aponta o problema sem expor dados de pacientes.

## Em uma frase

> O que a equipe registra no prontuário vira, sem nova digitação, o arquivo de produção que o SUS exige.

## O que o sistema gera

| Instrumento | Para que serve | Arquivos | Programa oficial |
|---|---|---|---|
| **RAAS-PSI** (Registro das Ações Ambulatoriais de Saúde, psicossocial) | Ações dos CAPS por paciente: atendimentos individuais, em grupo, familiares, domiciliares, práticas, acolhimento diurno, crise e reabilitação | `AAxxxxxx.mmm` e o protocolo `AAxxxxxx_PROTOCOLO.mmm` | RAAS3 |
| **BPA-C** (Boletim de Produção Ambulatorial consolidado) | Ações contadas por procedimento, ocupação (CBO) e idade, sem identificar o paciente: articulação de redes, matriciamento, redução de danos e outras | `PAxxxxxx.mmm`, com o BPA-I no mesmo arquivo, e o controle de remessa `RELEXP.PRN` | BPA-Mag |
| **BPA-I** (Boletim de Produção Ambulatorial individualizado) | Ações por paciente, como o acolhimento inicial por CAPS | `PAxxxxxx.mmm` | BPA-Mag |

`xxxxxx` são os 6 primeiros dígitos do CNES da unidade; `mmm` é o mês da competência, de `JAN` a `DEZ`. Os arquivos são ASCII, com linhas de largura fixa terminadas em CR+LF, exatamente como os programas oficiais esperam. Detalhes em [Layouts dos arquivos](../5_tecnico/layouts.md).

## Para quem

- **Quem gera a produção no CAPS:** busca os dados, confere, gera os arquivos e corrige glosas, pela tela ou pelo terminal.
- **Faturamento da Fundação Municipal de Saúde (FMS):** recebe arquivos que os sistemas oficiais aceitam e informa as glosas.
- **TI da FMS:** fornece o acesso somente leitura ao banco do PEC.
- **Quem mantém o código:** encontra regras, decisões e testes documentados.

Personas completas em [Público-alvo e personas](publico_alvo_e_personas.md).

## Como funciona

```mermaid
flowchart LR
    PEC[("Banco do PEC<br>somente leitura")] -->|15 consultas SQL| EXT["Extração da<br>competência"]
    PUB["SIGTAP, BDSIA e CNES<br>(DATASUS)"] --> VAL
    CFG["config/&lt;unidade&gt;.yml"] --> VAL
    GL["Correções de glosa"] --> VAL
    EXT --> VAL["Regras e<br>conferências"]
    VAL -->|sem erro bloqueante| ARQ["AA… e protocolo<br>PA… e RELEXP.PRN"]
    VAL -->|sempre| REL["Relatório<br>só com IDs técnicos"]
    ARQ --> OF["RAAS3 e BPA-Mag"] --> FMS["Entrega à FMS"]
```

1. **Lê** do PEC, só para leitura, a produção da competência, filtrada pelo CNES da unidade: ações individuais, procedimentos, atividades coletivas, pacientes, CIDs, desfechos e cadastros.
2. **Separa** cada procedimento pelo instrumento que o SIGTAP da competência define: RAAS-PSI, BPA-C ou BPA-I.
3. **Confere** documentos, cadastro, compatibilidades do SIGTAP, CNES, BDSIA, layout e correções de glosa. Cada problema vira uma linha do relatório, com um dos [53 códigos](../4_uso/relatorio_de_validacao.md).
4. **Grava** os arquivos só se não houver erro bloqueante. Se houver, o arquivo de uma geração anterior sai da pasta do mês, para não ser enviado por engano.

O mesmo processo roda pela **tela** (dois cliques em `Abrir sistema.bat`) ou pelo **terminal** (`python -m pec_bpa_raas raas|bpa ...`). A tela não tem regra própria: chama as mesmas funções.

## O que o sistema garante

São as seis **regras inegociáveis** do projeto, presentes desde o primeiro dia:

1. **Os layouts oficiais são a fonte da verdade.** Nenhuma posição, tamanho ou domínio de campo é inventado.
2. **Nenhuma tabela ou coluna do PEC é inventada.** Campo que o PEC não tem vira configuração ou regra explícita aprovada, nunca valor chutado.
3. **Banco somente leitura.** A sessão é aberta e conferida em modo somente leitura a cada conexão.
4. **LGPD.** Dados reais de pacientes nunca vão para o Git, logs, mensagens de erro ou conversas com IA.
5. **Nenhum arquivo com erro bloqueante.** Tudo é validado antes de gravar.
6. **Etapas pequenas, com testes a cada etapa.**

## Escopo

**Dentro:** leitura do PEC; geração da RAAS-PSI e do BPA (C e I); validação com relatório; conferência com SIGTAP, BDSIA e CNES; tela local para gerar e corrigir glosas; configuração por unidade; ferramentas para verificar o banco real.

**Fora, por enquanto:** alterar o PEC; digitar dados por paciente (exceto CNS ou CPF de quem não tem nenhum dos dois); enviar os arquivos à FMS; importar nos sistemas oficiais; outros instrumentos, como APAC e AIH, que estão no [Roadmap](roadmap.md).

## Onde está hoje

Em 01/12/2026, na versão 0.4.0: o formato foi aceito pelo RAAS3 e pelo BPA-Mag em testes com dados fictícios (16/11/2026), e os 380 testes automatizados passam. **O sistema ainda não rodou no banco real do PEC**: as consultas foram escritas a partir do mapa do PEC (`esus-mapeamento-sql`) e testadas num banco simulado. O passo seguinte é a verificação no banco real. Situação completa em [Status do projeto](status.md).

## Leia também

- [Problema e solução](problema_e_solucao.md)
- [História do projeto](historia.md)
- [Guia do usuário](../4_uso/guia_do_usuario.md)
- [Arquitetura do sistema](../5_tecnico/arquitetura.md)

<!-- navegação: gerada por tools/gera_navegacao_wiki.py a partir de _Sidebar.md; não edite à mão -->

---

[← 1. O projeto](README.md) · [Início](../README.md) · [Índice](../_Sidebar.md) · [Problema e solução →](problema_e_solucao.md)

<sub>Wiki do PEC → BPA e RAAS · sem dados de pacientes (LGPD) · em caso de divergência, valem os documentos de docs/</sub>
<!-- fim da navegação -->
