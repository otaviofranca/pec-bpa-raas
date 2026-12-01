# Regras de negócio

As regras que o sistema aplica, em linguagem direta. Cada uma vem de uma decisão registrada, com data e situação, em [docs/decisoes.md](../../docs/decisoes.md), que é a fonte e prevalece sobre esta página. As decisões estruturais (D01 a D09) estão em [Decisões de arquitetura](adrs.md).

**Situação:** "em vigor" vale sem ressalva; "a confirmar com a FMS" está em vigor, mas é uma das [pendências com a FMS](../../docs/pendencias_fms.md).

> Quando uma regra de preenchimento mudar, atualize também o dicionário de dados da chefia, mantido fora do repositório ([D72](../../docs/decisoes.md#d72-dicionário-de-dados-para-a-chefia)), e esta página.

## Formato dos arquivos

| Decisão | Regra | Situação |
|---|---|---|
| [D10](../../docs/decisoes.md#d10-formato-dos-programas-oficiais) | Gravar como os programas oficiais: cabeçalho do BPA com 128 posições e da RAAS com 146; RAAS com município de 6 dígitos e espaço, caráter `01` e BDSIA em maiúscula; folhas do BPA contadas por profissional | Em vigor; aceito em 16/11/2026 |
| [D11](../../docs/decisoes.md#d11-destino-e-órgão-como-nas-remessas-reais) | Destino FUNDACAO MUNICIPAL DE SAUDE, indicador `M`; órgão CENTRO DE ATENCAO PSICOSSOCIAL, sigla CAPSAD | Em vigor |
| [D12](../../docs/decisoes.md#d12-origem-ext-e-versão-própria-no-cabeçalho) | Origem do registro `EXT` no BPA e nas linhas 15 e 16 da RAAS; o código interno dos programas oficiais não é reproduzido | A confirmar com a FMS |
| [D13](../../docs/decisoes.md#d13-autorização-da-raas-em-branco-no-caps) | Autorização da RAAS em branco no CAPS; ação com atributo 036 do SIGTAP bloqueia (`AUTORIZACAO_OBRIGATORIA`) | A confirmar com a FMS |
| [D14](../../docs/decisoes.md#d14-ine-no-bpa-i-só-na-atenção-primária) | INE no BPA-I só na Atenção Primária; em branco no CAPS | A confirmar com a FMS |
| [D15](../../docs/decisoes.md#d15-relexpprn-junto-com-o-arquivo-do-bpa) | `RELEXP.PRN` junto com o BPA, no formato do BPA-Mag 05.00, identificando que não saiu do BPA-Mag | Em vigor |
| [D16](../../docs/decisoes.md#d16-protocolo-junto-com-o-arquivo-da-raas) | Protocolo junto com a RAAS, no formato do RAAS3 03.00, identificando que não saiu do RAAS3 | Em vigor |
| [D17](../../docs/decisoes.md#d17-bdsia-automático-e-sem-contorno) | BDSIA buscado a cada execução; sem versão publicada para a competência, a RAAS bloqueia (`BDSIA_INDISPONIVEL`) | Em vigor |
| [D18](../../docs/decisoes.md#d18-nacionalidade-brasileira-para-todos) | Nacionalidade `010` (brasileira) para todos, inclusive estrangeiros | Em vigor |
| [D19](../../docs/decisoes.md#d19-campo-de-controle-da-raas-com-paciente-identificado-por-cpf) | No campo de controle da RAAS, paciente identificado por CPF (CNS zerado) soma 0 na parcela do CNS | Em vigor; aceito em 16/11/2026 |
| [D20](../../docs/decisoes.md#d20-arquivo-sem-produção) | Arquivo sem produção é gravado só com o cabeçalho, mas a tela avisa antes | Em vigor |
| [D21](../../docs/decisoes.md#d21-arquivos-raas-de-janeiro2021-com-controle-que-não-fecha) | Dois arquivos RAAS reais de janeiro/2021 ficam fora da conferência do campo de controle | A confirmar com a FMS |

## Dados do paciente

| Decisão | Regra | Situação |
|---|---|---|
| [D30](../../docs/decisoes.md#d30-a-unidade-não-digita-dados-por-paciente) | A unidade não digita dados por paciente. Única exceção: CNS ou CPF de quem não tem nenhum dos dois no PEC, digitado na ficha, válido para todos os meses, com prioridade do PEC | Em vigor |
| [D31](../../docs/decisoes.md#d31-identificação-do-paciente-cpf-primeiro) | CPF válido primeiro; sem ele, CNS válido; nunca os dois. CPF inválido com CNS válido vira aviso | A confirmar com a FMS |
| [D32](../../docs/decisoes.md#d32-paciente-sem-documento-bloqueia) | Sem CNS e sem CPF, a RAAS e o BPA-I não são gerados (`SEM_DOCUMENTO`) | Em vigor |
| [D33](../../docs/decisoes.md#d33-cid-principal-da-raas) | CID principal: o mais recente do mês entre os aceitos pelo SIGTAP para os procedimentos; sem CID no mês, o mais recente na unidade, com aviso; sem nenhum, bloqueia | A confirmar com a FMS |
| [D34](../../docs/decisoes.md#d34-origem-do-paciente-demanda-espontânea) | Origem `01`, demanda espontânea, para todos, travada na ficha de glosa: o PEC não permite informar 02 a 06 | A confirmar com a FMS |
| [D35](../../docs/decisoes.md#d35-data-de-admissão) | Admissão: a data mais antiga de qualquer ficha do paciente na unidade, nunca posterior ao primeiro atendimento, com aviso quando não é uma consulta | Em vigor |
| [D36](../../docs/decisoes.md#d36-prontuário-em-branco) | Número do prontuário em branco | Em vigor |
| [D37](../../docs/decisoes.md#d37-uso-de-drogas-pela-regra-original) | Uso de drogas pelo CID e pelo cadastro; sem registro, "Não". F10 álcool; F14 crack; F11, F12, F13, F15, F16, F18 e F19 outras; F17 (tabaco) não conta | Em vigor |
| [D38](../../docs/decisoes.md#d38-destino-permanência-para-todos) | Destino permanência (`00`) para todos; só o óbito do cadastro muda para `04`. As condutas do PEC não são lidas; a ficha de glosa pode mudar o destino | A confirmar com a FMS |
| [D39](../../docs/decisoes.md#d39-motivo-de-saída-pelo-destino) | Motivo de saída pelo destino: permanência 21, outro CAPS 31, alta 18, óbito 41 (Portarias 719/2007 e 384/2010); o destino `02` exige informar o motivo | A confirmar com a FMS |
| [D40](../../docs/decisoes.md#d40-local-da-ação-sempre-no-caps) | Local da ação sempre `C` (CAPS), inclusive em atendimento domiciliar e promoção de contratualidade no território | A confirmar com a FMS |
| [D41](../../docs/decisoes.md#d41-códigos-oficiais-vêm-de-fonte-oficial) | Códigos de origem, motivo e procedimento vêm do SIGTAP e das portarias, nunca de contagem em arquivos reais | Em vigor |

## Procedimentos e instrumentos

| Decisão | Regra | Situação |
|---|---|---|
| [D50](../../docs/decisoes.md#d50-foco-inicial-no-caps-ad-ii) | Foco inicial no CAPS AD II, com 18 procedimentos permitidos; fora da lista, aviso e fora do arquivo. Terceiro turno e acolhimento noturno ficam de fora (CAPS III) | A confirmar com a FMS |
| [D51](../../docs/decisoes.md#d51-o-sigtap-é-a-referência) | O SIGTAP da competência é a referência de código, nome e instrumento: 09 RAAS; só 01 BPA-C; só 02 BPA-I | Em vigor |
| [D52](../../docs/decisoes.md#d52-guia-de-códigos-trazido-pelo-responsável-conferido-no-sigtap) | Guia de códigos externo conferido no SIGTAP; erros corrigidos (classificação 115/002 para CAPS AD II; códigos de teste rápido corretos; CIDs não aceitos). Procedimentos complementares só com confirmação do responsável | Em vigor |
| [D53](../../docs/decisoes.md#d53-um-instrumento-por-procedimento-na-competência) | Quando o SIGTAP aceita BPA-C e BPA-I, um só por procedimento na competência: padrão BPA-I, com exceções por código; os dois no mesmo arquivo PA; atividade sem participantes não entra no BPA-I | A confirmar com a FMS |
| [D54](../../docs/decisoes.md#d54-contagem-no-bpa-c) | BPA-C: ação institucional conta 1 por atividade; matriciamento, 1 por usuário (guia de saúde mental da SMS de Porto Alegre, 2024) | A confirmar com a FMS |

## Glosas

| Decisão | Regra | Situação |
|---|---|---|
| [D60](../../docs/decisoes.md#d60-como-a-glosa-funciona) | Um erro reprova o arquivo inteiro: toda a produção do mês é gerada e enviada de novo. A correção da tela vale para o arquivo, fica fora do Git e é aplicada em toda geração do mês; o PEC não muda | Em vigor |
| [D61](../../docs/decisoes.md#d61-correção-desatualizada-bloqueia) | Correção bloqueia se o PEC mudou o campo (`CORRECAO_DESATUALIZADA`) ou se o registro sumiu (`CORRECAO_NAO_APLICADA`); o valor corrigido passa pelas mesmas validações | Em vigor |
| [D62](../../docs/decisoes.md#d62-fichas-no-formato-dos-formulários-oficiais) | Fichas da RAAS, do BPA-I e do BPA-C como os formulários oficiais; o que o formulário não tem fica num quadro à parte | Em vigor; uma divergência a confirmar |
| [D63](../../docs/decisoes.md#d63-ainda-sem-preencher-na-ficha) | Nome do profissional e descrição do CID ainda não aparecem na ficha | Pendente |

## Bases externas

| Decisão | Regra | Situação |
|---|---|---|
| [D70](../../docs/decisoes.md#d70-sigtap-automático) | SIGTAP baixado a cada execução e salvo em `dados/sigtap/` (público, versionado); sem internet, usa o salvo e avisa | Em vigor |
| [D71](../../docs/decisoes.md#d71-conferência-com-o-cnes) | Profissional, CBO e serviço cruzados com a base do CNES, só com avisos; base mensal fora do Git; nada de endpoints internos do site do CNES | Em vigor |
| [D72](../../docs/decisoes.md#d72-dicionário-de-dados-para-a-chefia) | Dicionário de dados para a chefia, mantido fora do repositório e atualizado quando uma regra muda | Em vigor |

## Ideias ainda não decididas

- Aviso no relatório quando um paciente do CAPS AD sair como não usuário de drogas.
- Formatação automática do código (`ruff format`).

Estão em [docs/decisoes.md](../../docs/decisoes.md#ideias-não-decididas) e no [Roadmap](../1_projeto/roadmap.md#fase-2-consolidação-e-versão-10).

## Leia também

- [Decisões de arquitetura (ADRs)](adrs.md)
- [Mapeamento do PEC](mapeamento_pec.md)
- [Funcionalidades detalhadas](../4_uso/funcionalidades.md)

<!-- navegação: gerada por tools/gera_navegacao_wiki.py a partir de _Sidebar.md; não edite à mão -->

---

[← Decisões de arquitetura (ADRs)](adrs.md) · [Início](../README.md) · [Índice](../_Sidebar.md) · [Layouts dos arquivos →](layouts.md)

<sub>Wiki do PEC → BPA e RAAS · sem dados de pacientes (LGPD) · em caso de divergência, valem os documentos de docs/</sub>
<!-- fim da navegação -->
