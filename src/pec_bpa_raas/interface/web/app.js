"use strict";
// Tela do sistema. Só conversa com o servidor deste computador; nada é guardado no navegador.
const $ = id => document.getElementById(id);
const todos = seletor => [...document.querySelectorAll(seletor)];
const SENHA = new URLSearchParams(location.search).get("s") || "";
const MESES = ["Janeiro", "Fevereiro", "Março", "Abril", "Maio", "Junho", "Julho", "Agosto", "Setembro", "Outubro", "Novembro", "Dezembro"];
const esc = v => String(v ?? "").replace(/[&<>"]/g, c => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;" }[c]));
const tela = { unidade: "", competencia: "", resultado: null, arquivos: [], ocupada: false };

async function pede(caminho, corpo) {
  const opcoes = { headers: { "X-Senha": SENHA } };
  if (corpo) Object.assign(opcoes, { method: "POST", body: JSON.stringify(corpo) });
  let resposta, dados;
  try {
    resposta = await fetch(caminho, opcoes);
    dados = await resposta.json();
  } catch {
    throw new Error("O sistema não respondeu. Feche a janela e abra de novo pelo atalho.");
  }
  if (!resposta.ok) throw new Error(dados.erro || "Não foi possível concluir.");
  return dados;
}

const pedido = () => ({ unidade: tela.unidade, competencia: tela.competencia });
const nomeMes = () => `${MESES[Number(tela.competencia.slice(4)) - 1]} de ${tela.competencia.slice(0, 4)}`;
const plural = (n, um, varios) => `${n} ${n === 1 ? um : varios}`;

function mensagem(texto, tipo = "") {
  $("mensagem").hidden = !texto;
  $("mensagem").className = `cartao mensagem ${tipo}`;
  $("mensagem").textContent = texto;
}

// ---------- quadros de RAAS, BPA-I e BPA-C ----------
function ocorrencias(sistema, nivel) {
  return (tela.resultado?.sistemas[sistema]?.ocorrencias || []).filter(o => o.nivel === nivel).map(o => ({ ...o, sistema }));
}

function selo(sistema, quantidade) {
  const r = tela.resultado?.sistemas[sistema];
  if (!r) return `<span class="st neutro">Aguardando</span>`;
  if (r.falha) return `<span class="st erro">Falhou</span>`;
  const erros = ocorrencias(sistema, "ERRO").length;
  if (erros) return `<span class="st erro">${plural(erros, "erro", "erros")}</span>`;
  return quantidade ? `<span class="st ok">✓ Pronto</span>` : `<span class="st neutro">Sem produção</span>`;
}

function quadro(titulo, subtitulo, selos, linhas) {
  return `<div class="cartao"><div class="cab"><h2>${titulo}</h2>${selos}</div><div class="sub">${subtitulo}</div><dl>` +
    linhas.map(([rotulo, valor]) => `<dt>${rotulo}</dt><dd>${esc(valor ?? "—")}</dd>`).join("") + `</dl></div>`;
}

function desenhaQuadros() {
  const raas = tela.resultado?.sistemas.raas?.contagem, bpa = tela.resultado?.sistemas.bpa?.contagem;
  $("instrumentos").innerHTML =
    quadro("RAAS", "Atenção psicossocial", selo("raas", raas?.folhas), [["Usuários", raas?.folhas], ["Ações", raas?.acoes]]) +
    quadro("BPA-I", "Individualizado", selo("bpa", bpa?.linhas_i), [["Atendimentos", bpa?.linhas_i], ["Arquivo", "o mesmo do BPA-C"]]) +
    quadro("BPA-C", "Consolidado", selo("bpa", bpa?.linhas_c), [["Linhas", bpa?.linhas_c], ["Procedimentos", bpa?.quantidade_c]]);
}

// ---------- erros, avisos e arquivos ----------
function listaOcorrencias(itens, comAtalho = false) {
  const atalho = o => (comAtalho && o.quem !== o.registro ? ` <button class="link-erro" data-nome="${esc(o.quem)}">Corrigir</button>` : "");
  return `<table class="lista-arq"><thead><tr><th>Onde</th><th>Quem</th><th>Campo</th><th>O que aconteceu</th></tr></thead><tbody>` +
    itens.map(o => `<tr><td>${o.sistema.toUpperCase()}</td><td>${esc(o.quem)}${atalho(o)}</td><td>${esc(o.campo)}</td><td>${esc(o.mensagem)}</td></tr>`).join("") +
    `</tbody></table>`;
}

function desenhaOcorrencias() {
  const sistemas = ["raas", "bpa"];
  const falhas = sistemas.filter(s => tela.resultado?.sistemas[s]?.falha)
    .map(s => `<p><b>${s.toUpperCase()}:</b> ${esc(tela.resultado.sistemas[s].falha)}</p>`);
  const erros = sistemas.flatMap(s => ocorrencias(s, "ERRO")), avisos = sistemas.flatMap(s => ocorrencias(s, "AVISO"));
  $("erros").hidden = !erros.length && !falhas.length;
  $("erros").innerHTML = `<h2>O que impede gerar</h2>` + falhas.join("") + (erros.length ? listaOcorrencias(erros, true) : "");
  todos("#erros .link-erro").forEach(b => b.addEventListener("click", () => procuraNaAba(b.dataset.nome)));
  $("avisos").hidden = !avisos.length;
  const aberto = $("avisos").querySelector("details")?.open ? "open" : "";
  $("avisos").innerHTML = `<details ${aberto}><summary>${plural(avisos.length, "aviso que não impede", "avisos que não impedem")} a geração</summary>${listaOcorrencias(avisos)}</details>`;
}

function desenhaArquivos() {
  $("arquivos").innerHTML = !tela.arquivos.length ? `<div class="sub" style="margin-top:8px">Nenhum arquivo gerado ainda para ${esc(nomeMes().toLowerCase())}.</div>` :
    `<table class="lista-arq"><thead><tr><th>Instrumento</th><th>Arquivo</th><th>O que fazer</th><th>Gerado em</th></tr></thead><tbody>` +
    tela.arquivos.map(a => `<tr><td>${esc(a.instrumento)}</td><td><code>${esc(a.nome)}</code></td><td>${esc(a.o_que)}</td><td>${esc(a.gerado_em)}</td></tr>`).join("") +
    `</tbody></table>`;
}

// Sistemas que podem gerar: buscaram sem falha e sem erro.
const prontos = () => ["raas", "bpa"].filter(s => tela.resultado?.sistemas[s] && !tela.resultado.sistemas[s].falha && !ocorrencias(s, "ERRO").length);

function desenha() {
  $("mes").textContent = nomeMes();
  desenhaQuadros();
  desenhaOcorrencias();
  desenhaArquivos();
  desenhaLista();
  const buscou = !!tela.resultado, podem = prontos();
  $("passo-buscar").className = "passo " + (buscou ? "feito" : "atual");
  $("passo-buscar").querySelector(".n").textContent = buscou ? "✓" : "1";
  $("passo-gerar").className = "passo " + (buscou && podem.length ? "atual" : "");
  $("titulo-gerar").textContent = `Gerar a produção de ${nomeMes().toLowerCase()}`;
  $("texto-gerar").textContent = !buscou ? "Busque os dados do PEC primeiro."
    : podem.length === 2 ? "Os arquivos ficam na pasta do mês, prontos para importar."
    : podem.length === 1 ? `Só ${podem[0].toUpperCase()} será gerado: veja abaixo o que impede o outro.`
    : "Resolva o que impede gerar, mostrado acima.";
  const vazios = podem.filter(s => {
    const c = tela.resultado.sistemas[s].contagem;
    return s === "raas" ? !c.folhas : !c.linhas_c && !c.linhas_i;
  });
  if (vazios.length) $("texto-gerar").textContent += ` Atenção: ${vazios.join(" e ").toUpperCase()} não tem produção neste mês; o arquivo sairia só com o cabeçalho.`;
  $("gerar").disabled = !podem.length || tela.ocupada;
  for (const id of ["buscar", "mes-anterior", "mes-seguinte", "unidade", "atualizar-cnes"]) $(id).disabled = tela.ocupada;
}

function mostraEstado(estado) {
  $("nome-unidade").textContent = estado.unidade.nome;
  $("cnes-unidade").textContent = `CNES ${estado.unidade.cnes}`;
  $("base-cnes").textContent = estado.base_cnes ? `CNES ${estado.base_cnes}` : "Sem base do CNES";
  tela.arquivos = estado.arquivos;
}

async function trocaMes() {
  tela.resultado = null;
  limpaGlosas();
  mensagem("");
  $("quando").textContent = "ainda não";
  $("pec").textContent = "PEC ainda não consultado";
  $("sigtap").textContent = $("bdsia").textContent = "";
  try {
    mostraEstado(await pede(`/api/estado?${new URLSearchParams(pedido())}`));
  } catch (e) {
    mensagem(e.message, "erro");
  }
  desenha();
  await carregaGlosas();
}

async function processa(caminho, aguarde) {
  tela.ocupada = true;
  mensagem(aguarde);
  desenha();
  try {
    const r = await pede(caminho, pedido());
    tela.resultado = r;
    mostraEstado(r);
    const falhou = Object.values(r.sistemas).some(s => s.falha);
    $("pec").innerHTML = falhou ? "Consulta com falha" : `<i class="luz"></i>PEC consultado, somente leitura`;
    $("sigtap").textContent = r.sigtap ? `SIGTAP ${String(r.sigtap).slice(4)}/${String(r.sigtap).slice(0, 4)}` : "";
    if (r.bdsia) $("bdsia").textContent = `BDSIA ${r.bdsia}`;
    $("quando").textContent = new Date().toLocaleString("pt-BR", { dateStyle: "short", timeStyle: "short" });
    mensagem("");
    carregaGlosas();
    return r;
  } catch (e) {
    mensagem(e.message, "erro");
    return null;
  } finally {
    tela.ocupada = false;
    desenha();
  }
}

const buscar = () => processa("/api/buscar", "Buscando os dados no PEC e conferindo... aguarde.");

async function geraProducao(textoSucesso) {
  ir("producao");
  if (tela.arquivos.length && !confirm(`Já existem arquivos de ${nomeMes().toLowerCase()}. Gerar de novo e substituir?`)) return;
  const r = await processa("/api/gerar", "Gerando os arquivos... aguarde.");
  if (!r) return;
  const gerados = Object.values(r.sistemas).map(s => s.arquivo).filter(Boolean);
  const bloqueados = Object.entries(r.sistemas).filter(([, s]) => !s.arquivo).map(([nome]) => nome.toUpperCase());
  if (!bloqueados.length) mensagem(textoSucesso || `Pronto: ${gerados.join(" e ")} gerados, com os relatórios que acompanham.`, "ok");
  else mensagem(`${bloqueados.join(" e ")} NÃO foi gerado. Se havia arquivo de geração anterior, ele foi movido para a pasta "anteriores", para não ser enviado por engano.`, "erro");
}

function mudaMes(passo) {
  const data = new Date(Number(tela.competencia.slice(0, 4)), Number(tela.competencia.slice(4)) - 1 + passo, 1);
  tela.competencia = `${data.getFullYear()}${String(data.getMonth() + 1).padStart(2, "0")}`;
  trocaMes();
}

async function acompanhaCnes() {
  try {
    const s = await pede("/api/cnes");
    $("cnes-situacao").textContent = s.mensagem;
  } catch { /* o próximo sinal tenta de novo */ }
}

function ir(pagina) {
  todos(".pagina").forEach(p => p.classList.toggle("visivel", p.id === pagina));
  todos(".menu").forEach(m => m.classList.toggle("ativo", m.dataset.pag === pagina));
  $("titulo").textContent = pagina === "producao" ? "Produção do mês" : "Correção de glosas";
  if (pagina === "correcoes" && tela.competencia) carregaGlosas();
}

async function comeca() {
  todos(".menu").forEach(m => m.addEventListener("click", () => ir(m.dataset.pag)));
  $("buscar").addEventListener("click", buscar);
  $("gerar").addEventListener("click", () => geraProducao());
  iniciaGlosas();
  $("mes-anterior").addEventListener("click", () => mudaMes(-1));
  $("mes-seguinte").addEventListener("click", () => mudaMes(1));
  $("unidade").addEventListener("change", () => { tela.unidade = $("unidade").value; trocaMes(); });
  $("abrir-pasta").addEventListener("click", async () => {
    try {
      if (!(await pede("/api/abrir-pasta", pedido())).aberta) mensagem("Ainda não há resultados para este mês.");
    } catch (e) { mensagem(e.message, "erro"); }
  });
  $("atualizar-cnes").addEventListener("click", async () => {
    if (!confirm("A busca leva de 13 a 22 minutos quando há base nova. Precisa de internet. Continuar?")) return;
    try { $("cnes-situacao").textContent = (await pede("/api/cnes", pedido())).mensagem; } catch (e) { mensagem(e.message, "erro"); }
  });
  try {
    const inicio = await pede("/api/inicio");
    $("unidade").innerHTML = inicio.unidades.map(u => `<option>${esc(u)}</option>`).join("");
    tela.unidade = $("unidade").value = inicio.unidade;
    tela.competencia = inicio.competencia;
  } catch (e) {
    mensagem(e.message, "erro");
    return;
  }
  // Mantém o servidor aberto enquanto a janela existir.
  setInterval(acompanhaCnes, 15000);
  await trocaMes();
}

comeca();
