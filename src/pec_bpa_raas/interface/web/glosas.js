"use strict";
// Aba Glosas: formulários oficiais preenchidos com o que veio do PEC, mais as correções guardadas.
// Usa $, todos, esc, pede, pedido, mensagem, ir e geraProducao de app.js.
const copia = o => JSON.parse(JSON.stringify(o));
const le = (o, caminho) => caminho.reduce((x, k) => x?.[k], o);
const grava = (o, caminho, v) => { le(o, caminho.slice(0, -1))[caminho.at(-1)] = v; };
const aba = { ficha: null, rascunho: null, lista: [], espera: null };

// ---------- peças do formulário ----------
const atributo = caminho => `data-c='${JSON.stringify(caminho)}'`;
const caixa = (rotulo, dentro, flex = "1 1 90px") => `<fieldset class="f" style="flex:${flex}"><legend>${rotulo}</legend>${dentro}</fieldset>`;
const valorDe = caminho => le(aba.rascunho, caminho) ?? "";
const campoTexto = (rotulo, caminho, flex) =>
  caixa(rotulo, `<input type="text" autocomplete="off" ${atributo(caminho)} aria-label="${rotulo}" value="${esc(valorDe(caminho))}">`, flex);
const pente = (rotulo, caminho, n, flex) =>
  caixa(rotulo, `<input type="text" autocomplete="off" class="pente" style="--n:${n}" maxlength="${Math.max(n, 18)}" ${atributo(caminho)} aria-label="${rotulo}" value="${esc(valorDe(caminho))}">`, flex || `0 0 ${n * 13 + 22}px`);
const fixo = (rotulo, valor, flex) => caixa(rotulo, `<div class="fixo" title="${esc(valor)}">${esc(valor)}</div>`, flex);
function marcas(rotulo, caminho, opcoes, flex, vazio = "", multipla = false) {
  const v = valorDe(caminho);
  return caixa(rotulo, `<div class="marcas">` + opcoes.map(([valor, nome]) =>
    `<button type="button" class="marca" ${atributo(caminho)} data-v="${valor}" data-vazio="${vazio}" ${multipla ? "data-multi" : ""} aria-pressed="${multipla ? v.includes(valor) : v === valor}">${nome}</button>`).join("") + `</div>`, flex);
}
const linha = (...caixas) => `<div class="linha">${caixas.join("")}</div>`;
const barra = (titulo, classe = "") => `<div class="barra ${classe}">${titulo}</div>`;
const topo = (sigla, titulo, sub) => `<div class="f-topo"><div class="org">Ministério da Saúde<b>SUS</b>Sistema Único de Saúde</div><div class="titulo"><b>${sigla}</b><span>${titulo}<br><strong>${sub}</strong></span></div></div>`;
const fora = (...linhas) => `<div class="fora"><h3>Campos do arquivo que não estão no formulário impresso</h3>${linhas.join("")}</div>`;
const municipio = (codigo, f) => (f.municipio_ibge && String(codigo).startsWith(f.municipio_ibge.slice(0, 6)) ? f.municipio : "");

// ---------- RAAS ----------
function formRaas(ficha) {
  const v = c => ["v", c], f = ficha.fixos;
  const acoes = aba.rascunho.acoes.map((a, i) => {
    const c = k => ["acoes", i, k];
    return `<div class="acao-raas">` + linha(pente("Código da ação realizada", c("ras_acao"), 10), campoTexto("Qtde.", c("ras_qtd"), "0 0 55px"),
      campoTexto("Data (DD/MM)", c("ras_dtexec"), "0 0 80px"), pente("Serviço", c("ras_srv"), 3), pente("Classificação", c("ras_class"), 3, "0 0 90px"),
      campoTexto("Origem*", c("ras_org"), "0 0 60px"), `<div class="nome-proc">${esc(f.procedimentos[a.ras_acao] || "")}</div>`) +
      linha(pente("CBO do executante", c("ras_cbo"), 6, "0 0 118px"), pente("Cartão Nacional de Saúde do profissional executante", c("ras_cns"), 15, "0 0 230px"),
        marcas("Local da ação", c("ras_local_realizacao"), [["C", "No CAPS"], ["T", "No Território"]], "1 1 170px")) + `</div>`;
  }).join("");
  return topo("RAAS", "Registro das Ações Ambulatoriais de Saúde", "Formulário da Atenção Psicossocial no CAPS") +
    barra("IDENTIFICAÇÃO DO ESTABELECIMENTO DE SAÚDE") + linha(fixo("Nome do estabelecimento de saúde", f.estabelecimento, "1 1 260px"), pente("CNES", v("ras_codcnes"), 7)) +
    barra("IDENTIFICAÇÃO DO USUÁRIO DO SUS") +
    linha(campoTexto("Nº do prontuário", v("ras_npront"), "0 0 110px"), campoTexto("Nome do paciente", v("ras_nomepcnte"), "1 1 260px")) +
    linha(pente("Cartão Nacional de Saúde (CNS)", v("ras_cnspct"), 15), marcas("Sexo", v("ras_sexopcnte"), [["M", "M"], ["F", "F"]], "0 0 90px"),
      campoTexto("Data de nascimento", v("ras_datanascim"), "0 0 110px"), campoTexto("Nacionalidade", v("ras_nascpcnte"), "1 1 80px")) +
    linha(campoTexto("Raça/cor", v("ras_raca"), "0 0 70px"), campoTexto("Etnia indígena", v("ras_etnia"), "0 0 100px"), campoTexto("Nome da mãe", v("ras_nomemae"), "1 1 240px")) +
    linha(campoTexto("Nome do responsável", v("ras_nomeresp"), "1 1 220px"), fixo("Município de residência", municipio(valorDe(v("ras_munpcnte")), f), "1 1 160px"), fixo("UF", f.uf, "0 0 50px")) +
    linha(campoTexto("Cód. IBGE município", v("ras_munpcnte"), "0 0 110px"), pente("CEP de residência", v("ras_ceppcnte"), 8), campoTexto("Endereço (rua)", v("ras_logpcnte"), "1 1 200px"), campoTexto("Número", v("ras_numpcnte"), "0 0 65px")) +
    linha(campoTexto("Complemento", v("ras_cplpcnte"), "1 1 160px"), pente("Telefone celular (DDD e nº)", v("ras_celular"), 11), pente("Telefone de contato (DDD e nº)", v("ras_telefone"), 11)) +
    barra("DADOS DO ATENDIMENTO") +
    linha(campoTexto("Data de admissão", v("ras_dtiinval"), "0 0 120px"), campoTexto("Mês atendimento", v("ras_cmp"), "0 0 100px"), pente("Número da autorização", v("ras_autorizacao"), 13, "1 1 200px")) +
    linha(marcas("Usuário de álcool e/ou outras drogas?", v("ras_usu_droga"), [["N", "Não"], ["S", "Sim"]], "1 1 190px"),
      marcas("Em caso positivo, marque", v("ras_usu_tipo_droga"), [["A", "Álcool"], ["C", "Crack"], ["O", "Outras drogas"]], "2 1 260px", "", true)) +
    linha(marcas("Origem do paciente", v("ras_origempcn"), [["01", "Demanda Espontânea"], ["02", "Atenção Básica"], ["03", "Serviço de Urgência"], ["04", "Outro CAPS"], ["05", "Hospital Dia"], ["06", "Hospital Psiquiátrico"]], "1 1 100%")) +
    `<div class="nota" style="color:var(--texto-3)">Regra do sistema: a origem é sempre Demanda Espontânea.</div>` +
    linha(campoTexto("CID10 principal", v("pap_cidp"), "0 0 100px"), campoTexto("CID10 causas ass.", v("ras_cidca"), "0 0 110px")) +
    linha(marcas("Existe cobertura de Estratégia Saúde da Família?", v("ras_cobertura_esf"), [["S", "Sim"], ["N", "Não"]], "1 1 240px"), pente("CNES", v("ras_cnes_esd"), 7)) +
    linha(marcas("Encaminhamento", v("ras_dest_paciente"), [["01", "Continuidade em outro CAPS"], ["02", "Continuidade na Atenção Básica"], ["03", "Alta"], ["04", "Óbito"]], "1 1 360px", "00"),
      campoTexto("Data de conclusão", v("ras_dtobitoalta"), "0 0 120px")) +
    barra("AÇÕES REALIZADAS") + acoes +
    fora(linha(pente("CPF", v("ras_cpfpct"), 11), campoTexto("Sem CPF/registro civil", v("ras_pct_sem_cpf_rgc"), "0 0 130px"), campoTexto("Situação de rua", v("ras_situacao_rua"), "0 0 100px"), campoTexto("E-mail", v("ras_email"), "1 1 220px")),
      linha(campoTexto("Bairro", v("ras_bairro"), "1 1 160px"), campoTexto("Tipo de logradouro", v("ras_cod_logradouro"), "0 0 120px"), campoTexto("CID secundário 1", v("pap_cids1"), "0 0 105px"), campoTexto("CID secundário 2", v("pap_cids2"), "0 0 105px"), campoTexto("CID secundário 3", v("pap_cids3"), "0 0 105px")),
      linha(campoTexto("Caráter", v("ras_carate"), "0 0 70px"), campoTexto("Motivo de saída", v("ras_motsaida"), "0 0 100px"), campoTexto("Fim da validade", v("ras_dtfimval"), "0 0 110px"), campoTexto("Total de ações", v("ras_total_acoes"), "0 0 100px"), campoTexto("UF (código)", v("ras_coduf"), "0 0 80px"), campoTexto("Origem do registro", v("ras_org"), "0 0 115px")));
}

// ---------- BPA-I ----------
function formBpai(ficha) {
  const v = c => ["v", c], f = ficha.fixos;
  return topo("BPA-I", "Boletim de Produção Ambulatorial", "Dados Individualizados") +
    barra("IDENTIFICAÇÃO DO ESTABELECIMENTO DE SAÚDE") + linha(fixo("Nome do estabelecimento de saúde", f.estabelecimento, "1 1 260px"), pente("CNES", v("prd_cnes"), 7)) +
    barra("IDENTIFICAÇÃO DO PROFISSIONAL") + linha(pente("Cartão Nacional de Saúde (CNS)", v("prd_cnsmed"), 15)) +
    linha(pente("CBO", v("prd_cbo"), 6, "0 0 120px"), campoTexto("Mês/ano", v("prd_cmp"), "0 0 90px"), campoTexto("Equipe", v("prd_ine"), "1 1 140px"), pente("Folha", v("prd_flh"), 3, "0 0 70px")) +
    barra(`SEQUÊNCIA ${Number(valorDe(v("prd_seq")))}`, "esq") + barra("IDENTIFICAÇÃO DO PACIENTE") +
    linha(pente("Cartão Nacional de Saúde (CNS)", v("prd_cnspac"), 15), campoTexto("Nome do paciente", v("prd_nmpac"), "1 1 220px")) +
    linha(marcas("Sexo", v("prd_sexo"), [["M", "Masc."], ["F", "Fem."]], "0 0 130px"), campoTexto("Data de nascimento", v("prd_dtnasc"), "0 0 115px"), campoTexto("Nacionalidade", v("prd_nac"), "0 0 90px"),
      campoTexto("Raça/cor", v("prd_raca"), "0 0 70px"), campoTexto("Etnia", v("prd_etnia"), "0 0 80px"), pente("CEP", v("prd_cep_pcnte"), 8), campoTexto("Cód. IBGE município", v("prd_ibge"), "1 1 110px")) +
    linha(campoTexto("Cód. logradouro", v("prd_lograd_pcnte"), "0 0 100px"), campoTexto("Endereço", v("prd_end_pcnte"), "1 1 220px"), campoTexto("Número", v("prd_num_pcnte"), "0 0 65px"), campoTexto("Complemento", v("prd_compl_pcnte"), "1 1 140px")) +
    linha(campoTexto("Bairro", v("prd_bairro_pcnte"), "1 1 130px"), pente("Telefone de contato (DDD e nº)", v("prd_ddtel_pcnte"), 11), campoTexto("E-mail", v("prd_email_pcnte"), "1 1 220px")) +
    barra("PROCEDIMENTO REALIZADO") +
    linha(campoTexto("Data do atendimento", v("prd_dtaten"), "0 0 120px"), pente("Código do procedimento", v("prd_pa"), 10), campoTexto("Qtde.", v("prd_qt"), "0 0 55px"), pente("CNPJ", v("prd_cnpj"), 14, "1 1 205px")) +
    linha(pente("Serviço", v("prd_srv"), 3), pente("Class", v("prd_clf"), 3), campoTexto("CID", v("prd_cid"), "0 0 70px"), campoTexto("Caráter de atendimento", v("prd_caten"), "0 0 150px"), pente("Nº da autorização", v("prd_naut"), 13, "1 1 200px")) +
    `<div class="nota" style="color:var(--texto-3)">${esc(f.procedimentos[valorDe(v("prd_pa"))] || "")}</div>` +
    fora(linha(pente("CPF", v("prd_cpf_pcnte"), 11), campoTexto("Sem CPF/registro civil", v("prd_sem_cpf"), "0 0 130px"), campoTexto("Situação de rua", v("prd_situacao_rua"), "0 0 100px"), campoTexto("Idade", v("prd_idade"), "0 0 60px")),
      linha(campoTexto("Sequência", v("prd_seq"), "0 0 80px"), campoTexto("Área da equipe", v("prd_equipe_area"), "0 0 110px"), campoTexto("Seq. da equipe", v("prd_equipe_seq"), "0 0 110px"), campoTexto("Origem do registro", v("prd_org"), "0 0 115px")));
}

// ---------- BPA-C ----------
function formBpac(ficha) {
  const f = ficha.fixos;
  const celula = (i, k, n) => `<td class="f"><input type="text" autocomplete="off" class="pente" style="--n:${n};width:${n * 13 + 6}px" maxlength="${n}" ${atributo(["linhas", i, k])} aria-label="${k} linha ${i + 1}" value="${esc(valorDe(["linhas", i, k]))}"></td>`;
  let corpo = "";
  for (let i = 0; i < 20; i++) {
    const existe = i < aba.rascunho.linhas.length;
    const sequencia = existe ? Number(valorDe(["linhas", i, "prd_seq"])) : i + 1;
    corpo += `<tr class="${i === ficha.glosada ? "glosada" : ""}"><td class="seq">${String(sequencia).padStart(2, "0")}</td>` +
      (existe ? celula(i, "prd_pa", 10) + celula(i, "prd_cbo", 6) + celula(i, "prd_idade", 3) + celula(i, "prd_qt", 6) +
        `<td class="f"><input type="text" autocomplete="off" ${atributo(["linhas", i, "prd_org"])} aria-label="origem linha ${i + 1}" value="${esc(valorDe(["linhas", i, "prd_org"]))}" style="width:34px"></td>`
        : "<td></td>".repeat(5)) + "</tr>";
  }
  const total = aba.rascunho.linhas.reduce((s, l) => s + (Number(l.prd_qt) || 0), 0);
  return topo("BPA-C", "Boletim de Produção Ambulatorial", "Dados Consolidados") + barra("DADOS OPERACIONAIS", "esq") +
    linha(pente("CNES do estabelecimento", ["linhas", 0, "prd_cnes"], 7), fixo("Nome do estabelecimento de saúde", f.estabelecimento, "1 1 260px")) +
    linha(fixo("UF", f.uf, "0 0 60px"), fixo("Mês", f.mes, "0 0 60px"), fixo("Ano", f.ano, "0 0 80px"), pente("Folha", ["linhas", 0, "prd_flh"], 3, "0 0 70px")) +
    barra("ATENDIMENTO REALIZADO", "esq") +
    `<table class="bpac"><thead><tr><th>Seqüência</th><th>Procedimento</th><th>CBO</th><th>Idade</th><th>Quantidade</th><th>Origem*</th></tr></thead><tbody>${corpo}</tbody>
     <tfoot><tr><td colspan="4" style="text-align:right;font-weight:700">TOTAL</td><td style="font:700 13px Consolas">${total}</td><td></td></tr></tfoot></table>` +
    `<div class="nota" style="color:var(--texto-3)">Linha em vermelho: o registro procurado. * Origem não está no formulário impresso.</div>`;
}

const FORMULARIOS = { "RAAS": formRaas, "BPA-I": formBpai, "BPA-C": formBpac };

// ---------- comportamento da ficha ----------
const chaveDe = caminho => (caminho[0] === "v" ? aba.ficha.chaves.v : aba.ficha.chaves[caminho[0]][caminho[1]]);
const alterado = caminho => (valorDe(caminho) ?? "") !== (le(aba.ficha.dados, caminho) ?? "");

function caminhosAlterados() {
  const vistos = new Map();
  todos("#ficha [data-c]").forEach(e => { const c = JSON.parse(e.dataset.c); if (alterado(c)) vistos.set(e.dataset.c, c); });
  return [...vistos.values()];
}

function confere() {
  const guardados = new Set(aba.ficha.corrigidos.map(([chave, campo]) => `${chave}|${campo}`));
  todos("#ficha [data-c]").forEach(e => {
    const c = JSON.parse(e.dataset.c), moldura = e.closest("fieldset, td");
    moldura.classList.toggle("alterado", alterado(c));
    moldura.classList.toggle("corrigido", !alterado(c) && guardados.has(`${chaveDe(c)}|${c.at(-1)}`));
  });
  $("salvar").disabled = !caminhosAlterados().length && $("erro").value === aba.ficha.erro;
}

function desenhaFicha() {
  $("ficha").innerHTML = FORMULARIOS[aba.ficha.tipo](aba.ficha);
  const travados = new Set(aba.ficha.somente_leitura);
  todos("#ficha input").forEach(campo => {
    const caminho = JSON.parse(campo.dataset.c);
    campo.readOnly = travados.has(caminho.at(-1));
    campo.addEventListener("input", () => { grava(aba.rascunho, caminho, campo.value); confere(); });
    campo.addEventListener("focus", () => { if (campo.value.includes("•")) campo.select(); });  // digitar substitui o mascarado
  });
  todos("#ficha .marca").forEach(botao => {
    const caminho = JSON.parse(botao.dataset.c);
    botao.disabled = travados.has(caminho.at(-1));
    botao.addEventListener("click", () => {
      const v = botao.dataset.v, antes = valorDe(caminho), iguais = todos("#ficha .marca").filter(x => x.dataset.c === botao.dataset.c);
      // Várias marcas: o código sai na ordem das opções do formulário (A, C, O).
      const novo = "multi" in botao.dataset ? iguais.map(x => x.dataset.v).filter(x => (x === v) !== antes.includes(x)).join("")
        : (antes === v ? botao.dataset.vazio : v);
      grava(aba.rascunho, caminho, novo);
      iguais.forEach(x => x.setAttribute("aria-pressed", String("multi" in x.dataset ? novo.includes(x.dataset.v) : novo === x.dataset.v)));
      confere();
    });
  });
  confere();
}

async function abreFicha(id) {
  try {
    aba.ficha = await pede("/api/ficha", { ...pedido(), id });
  } catch (e) {
    aba.ficha = { id, somenteRemover: true };
    avisoFicha(e.message, "erro");
    $("area-ficha").hidden = false;
    $("sem-ficha").hidden = true;
    $("ficha").innerHTML = "";
    $("salvar").disabled = true;
    desenhaLista();
    return;
  }
  aba.rascunho = copia(aba.ficha.dados);
  consultado();
  $("erro").value = aba.ficha.erro;
  $("sem-ficha").hidden = true;
  $("area-ficha").hidden = false;
  const velhos = aba.ficha.desatualizados;
  avisoFicha(velhos.length ? `O PEC mudou depois da correção (valor atual: ${velhos.map(d => d[2] || "vazio").join(", ")}). Confira e salve de novo, ou remova a glosa.` : "", "erro");
  if (!velhos.length && aba.ficha.pec_sem_documento) {
    avisoFicha("O PEC não tem CPF nem cartão SUS desta pessoa. O número digitado aqui vale para todos os meses, até o PEC ser preenchido.");
  }
  desenhaFicha();
  desenhaLista();
}

// A aba Glosas também consulta o PEC: o rodapé não pode dizer que não.
function consultado() {
  if (tela.resultado) return;
  $("pec").innerHTML = `<i class="luz"></i>PEC consultado, somente leitura`;
  $("quando").textContent = new Date().toLocaleString("pt-BR", { dateStyle: "short", timeStyle: "short" });
}

function avisoFicha(texto, tipo = "") {
  $("aviso-ficha").hidden = !texto;
  $("aviso-ficha").className = `cartao mensagem ${tipo}`;
  $("aviso-ficha").textContent = texto;
}

// ---------- lista, busca e gravação ----------
function desenhaLista() {
  const abertas = aba.lista.filter(g => !g.feito).length, total = aba.lista.length;
  $("contador").textContent = abertas;
  $("contador").hidden = abertas === 0;
  $("resumo-glosas").textContent = !total ? "Nenhuma glosa neste mês"
    : abertas ? `${abertas} ${abertas === 1 ? "glosa" : "glosas"} por corrigir` : `${total} ${total === 1 ? "glosa corrigida" : "glosas corrigidas"}`;
  $("regerar").disabled = !total || abertas > 0 || tela.ocupada;
  $("lista").innerHTML = !total ? `<div class="cartao vazio">Quando o faturamento informar um erro, procure o registro acima.</div>` :
    aba.lista.map(g => `<button class="pend ${g.id === aba.ficha?.id ? "sel" : ""}" data-id="${esc(g.id)}"><span class="cab"><b>${esc(g.titulo)}</b><span class="st ${g.feito ? "ok" : "erro"}">${g.feito ? "✓" : g.tipo}</span></span><small>${g.feito ? "Corrigido" : "Por corrigir"} · ${esc(g.detalhe)}</small></button>`).join("");
  todos("#lista .pend").forEach(b => b.addEventListener("click", () => abreFicha(b.dataset.id)));
}

async function carregaGlosas() {
  try {
    aba.lista = (await pede("/api/glosas", pedido())).glosas;
  } catch (e) {
    mensagem(e.message, "erro");
    aba.lista = [];
  }
  desenhaLista();
}

function limpaGlosas() {
  aba.ficha = aba.rascunho = null;
  aba.lista = [];
  $("busca").value = "";
  $("achados").innerHTML = "";
  $("area-ficha").hidden = true;
  $("sem-ficha").hidden = false;
  desenhaLista();
}

async function procura() {
  const termo = $("busca").value.trim();
  if (termo.length < 3) { $("achados").innerHTML = ""; return; }
  $("achados").innerHTML = `<div class="vazio">Procurando...</div>`;
  try {
    const { achados } = await pede("/api/procurar", { ...pedido(), termo });
    if (termo !== $("busca").value.trim()) return;
    $("achados").innerHTML = !achados.length ? `<div class="vazio">Nada encontrado na produção deste mês.</div>` :
      achados.map(a => `<button class="achado" data-id="${esc(a.id)}">${esc(a.titulo)}<small>${a.tipo} · ${esc(a.detalhe)}</small></button>`).join("");
    todos("#achados .achado").forEach(b => b.addEventListener("click", () => registra(b.dataset.id)));
  } catch (e) {
    $("achados").innerHTML = `<div class="vazio">${esc(e.message)}</div>`;
  }
}

async function registra(id) {
  try {
    if (!aba.lista.some(g => g.id === id)) await pede("/api/salvar", { ...pedido(), id, erro: "", mudancas: [] });
    $("busca").value = "";
    $("achados").innerHTML = "";
    await carregaGlosas();
    await abreFicha(id);
  } catch (e) {
    mensagem(e.message, "erro");
  }
}

async function salva() {
  const mudancas = caminhosAlterados().map(c => ({ chave: chaveDe(c), campo: c.at(-1), valor: valorDe(c) }));
  try {
    await pede("/api/salvar", { ...pedido(), id: aba.ficha.id, erro: $("erro").value, mudancas });
  } catch (e) {
    avisoFicha(e.message, "erro");
    return;
  }
  await carregaGlosas();
  await abreFicha(aba.ficha.id);
  if (mudancas.length) avisoFicha("Correção salva. Ela entra em toda geração deste mês.", "ok");
}

async function remove() {
  if (!confirm("Remover esta glosa e desfazer as correções dela, inclusive CPF ou cartão SUS digitado nela?")) return;
  try {
    await pede("/api/remover", { ...pedido(), id: aba.ficha.id });
  } catch (e) {
    avisoFicha(e.message, "erro");
    return;
  }
  aba.ficha = null;
  $("area-ficha").hidden = true;
  $("sem-ficha").hidden = false;
  await carregaGlosas();
}

/** Atalho a partir de um erro da Produção: abre a aba com o nome já procurado. */
function procuraNaAba(nome) {
  ir("correcoes");
  $("busca").value = nome;
  procura();
}

function iniciaGlosas() {
  $("busca").addEventListener("input", () => { clearTimeout(aba.espera); aba.espera = setTimeout(procura, 350); });
  $("salvar").addEventListener("click", salva);
  $("remover").addEventListener("click", remove);
  $("erro").addEventListener("input", () => { if (aba.ficha && !aba.ficha.somenteRemover) confere(); });
  $("regerar").addEventListener("click", () => geraProducao("Toda a produção foi gerada de novo, com as correções. Reenvie todos os arquivos ao faturamento."));
}
