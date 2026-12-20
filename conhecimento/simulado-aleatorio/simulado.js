const form = document.querySelector("form");
const painel = document.querySelector("#questoes");
const resumo = document.querySelector("#resumo");
const resultado = document.querySelector("#resultado");
const corrigir = form.querySelector("button");
const novo = document.querySelector("#novo");
let rodada = [];

async function ler(arquivo) {
  const resposta = await fetch("../" + arquivo, {headers: {Accept: "text/markdown"}});
  if (!resposta.ok) throw Error(arquivo);
  return (await resposta.text()).replaceAll("\r", "");
}

function embaralhar(lista) {
  for (let i = lista.length - 1; i > 0; i--) {
    const j = Math.floor(Math.random() * (i + 1));
    [lista[i], lista[j]] = [lista[j], lista[i]];
  }
  return lista;
}

function sortear(indice) {
  const escolhidas = [];
  for (const bloco of indice.split(/^## /m)) {
    const materia = bloco.match(/^(.+) — \d+ quest(?:ão|ões)/)?.[1];
    if (!materia) continue;
    const itens = new Map();
    for (const [, id, arquivo] of bloco.matchAll(/^- \[([A-Z0-9-]+) — .+?\]\(([a-z-]+\/[\w-]+\.md)#.+\)/gm)) {
      itens.set(id, {id, materia, arquivo});
    }
    if (itens.size >= 2) escolhidas.push(...embaralhar([...itens.values()]).slice(0, 2));
  }
  return embaralhar(escolhidas);
}

function limpar(texto) {
  return texto.replace(/\*|^> /gm, "").replace(/\s+/g, " ").trim();
}

// As aulas antigas de morfologia trazem a resposta logo após as alternativas.
function extrair(item, aula) {
  const {id} = item;
  const [corpo, gabarito] = aula.split(/^#{2,3} Gabarito.*$/m);
  let texto, correta, comentario;
  if (id.startsWith("POR-MOR-") && !gabarito) {
    const secao = corpo.split(/^## .+$/m)[Number(id.split("-").pop())];
    const partes = secao.split(/\*\*Resposta: ([a-e])\).*?\*\*/);
    texto = partes[0].replace("**Questão:**", "");
    correta = partes[1].toUpperCase();
    comentario = partes[2].split(/^### /m)[0];
  } else {
    const blocos = corpo.split(/^### /m).filter(bloco => /^[A-Z0-9-]+ — /.test(bloco));
    const i = blocos.findIndex(b => b.startsWith(id + " — "));
    texto = blocos[i].slice(blocos[i].indexOf("\n")).replace(/^\[Reler o aviso\].*$/m, "");
    const resposta = gabarito.split(/^## /m)[0].split(/^\d+\. /m)[i + 1];
    correta = resposta.match(/^\*\*([A-E])\.\*\*/)?.[1];
    comentario = resposta.replace(/^\*\*[\w-]+\.\*\* /, "");
  }
  const partes = texto.trim().split(/(?:^|\s)(?:- )?([A-Ea-e])\)\s+/);
  const enunciado = limpar(partes.shift());
  const opcoes = {};
  for (let i = 0; i < partes.length; i += 2) opcoes[partes[i].toUpperCase()] = limpar(partes[i + 1]);
  const apoio = aula.match(/^## Texto de apoio\n([^]*?)^## /m)?.[1].replaceAll("**", "").trim();
  if (!enunciado || !comentario.trim() || (correta ? !opcoes[correta] : partes.length)) throw Error(id);
  return {...item, enunciado, opcoes, correta, comentario:limpar(comentario), apoio};
}

function inserir(pai, tag, texto) {
  const el = document.createElement(tag);
  el.textContent = texto;
  pai.append(el);
  return el;
}

function escolha(pai, nome, valor, texto) {
  const label = inserir(pai, "label", texto);
  const radio = document.createElement("input");
  Object.assign(radio, {type:"radio", name:nome, value:valor, required:true});
  label.prepend(radio);
}

function mostrar(q, i) {
  const card = inserir(painel, "article", "");
  inserir(card, "small", (i + 1) + " / " + rodada.length + " · " + q.materia);
  if (q.apoio) inserir(card, "blockquote", q.apoio);
  const titulo = inserir(card, "h2", q.enunciado);
  titulo.id = q.id;
  if (q.correta) {
    const grupo = inserir(card, "div", "");
    grupo.setAttribute("role", "radiogroup");
    grupo.setAttribute("aria-labelledby", q.id);
    for (const [letra, texto] of Object.entries(q.opcoes)) escolha(grupo, q.id, letra, letra + ") " + texto);
  } else {
    const campo = inserir(card, "textarea", "");
    campo.setAttribute("aria-labelledby", q.id);
    Object.assign(campo, {name:q.id, required:true, maxLength:2000, rows:3, placeholder:"Escreva sua resposta para comparar com o gabarito."});
    campo.oninput = () => campo.setCustomValidity(campo.value.trim() ? "" : "Escreva sua resposta.");
  }
  q.card = card;
}

const nome = document.querySelector("#nome");
const progresso = document.querySelector("#progresso");
const classificacao = document.querySelector("#classificacao");
const gravacao = document.querySelector("#gravacao");
const aviso = document.querySelector("#aviso");
const baixar = document.querySelector("#baixar");
const repetir = document.querySelector("#repetir");
let historico = [], envio, consulta = 0;

function identificador(bytes) {
  return Array.from(crypto.getRandomValues(new Uint8Array(bytes)), n => n.toString(16).padStart(2, "0")).join("");
}

function credencial() {
  const chave = "simulado.perfil";
  let token = localStorage.getItem(chave);
  if (!token) {
    token = identificador(32);
    localStorage.setItem(chave, token);
  }
  return token;
}

function validarNome() {
  const valor = nome.value.trim();
  const valido = /^[\p{L}\p{N} ._'-]+$/u.test(valor) && /[\p{L}\p{N}]/u.test(valor);
  nome.setCustomValidity(valido ? "" : "Digite um nome ou apelido usando letras ou números.");
  return valido;
}

function tabela(pai, titulos, linhas) {
  const tabela = inserir(pai, "table", "");
  const cabecalho = inserir(tabela, "tr", "");
  for (const titulo of titulos) inserir(cabecalho, "th", titulo);
  for (const {valores, meu} of linhas) {
    const tr = inserir(tabela, "tr", "");
    if (meu) tr.className = "meu";
    for (const valor of valores) inserir(tr, "td", valor);
  }
}

function mostrarDados(dados) {
  historico = dados.historico;
  aviso.replaceChildren();
  progresso.replaceChildren();
  classificacao.replaceChildren();
  baixar.hidden = !historico.length;
  if (!dados.ranking.length) inserir(classificacao, "p", "Ainda não há rodadas registradas.");
  else {
    let posicao;
    tabela(classificacao, ["Participante", "Acertos", "Taxa", "Rodadas"], dados.ranking.map((p, i, lista) => {
      const anterior = lista[i - 1];
      if (!anterior || p.total !== anterior.total || p.acertos !== anterior.acertos) posicao = i + 1;
      return {meu:p.meu, valores:[posicao + "º · " + p.nome + " #" + p.numero + (p.meu ? " (você)" : ""),
        p.acertos + "/" + p.total, percentual(p.acertos, p.total), p.rodadas]};
    }));
  }
  if (!historico.length) {
    inserir(progresso, "p", nome.value.trim() ? "Seu histórico começa ao concluir a primeira rodada." : "Digite seu nome para consultar seu histórico.");
    return;
  }
  const porMateria = new Map();
  const notas = historico.map(r => {
    const itens = Object.values(r.respostas);
    for (const item of itens) {
      const m = porMateria.get(item.materia) || {acertos:0, total:0};
      m.total++;
      if (item.acerto) m.acertos++;
      porMateria.set(item.materia, m);
    }
    const acertos = itens.filter(item => item.acerto).length;
    return {data:new Date(r.data).toLocaleString("pt-BR", {dateStyle:"short", timeStyle:"short"}),
      acertos, total:itens.length, taxa:acertos / itens.length};
  });
  const ultima = notas.at(-1);
  let resumo = "Última rodada · " + percentual(ultima.acertos, ultima.total);
  if (notas.length > 1) {
    const delta = Math.round(100 * (ultima.taxa - notas[0].taxa));
    resumo += " · " + (delta > 0 ? "+" : "") + delta + " pontos percentuais desde a primeira";
  }
  inserir(progresso, "p", resumo);
  for (const [materia, m] of porMateria) {
    const texto = materia + " · " + m.acertos + "/" + m.total + " · " + percentual(m.acertos, m.total);
    inserir(progresso, "small", texto);
    const barra = inserir(progresso, "progress", "");
    barra.setAttribute("aria-label", texto);
    barra.max = m.total;
    barra.value = m.acertos;
  }
  tabela(progresso, ["Rodada", "Acertos", "Taxa"], notas.reverse().map(n => ({
    valores:[n.data, n.acertos + "/" + n.total, percentual(n.acertos, n.total)]
  })));
}

function percentual(acertos, total) {
  return (acertos / total).toLocaleString("pt-BR", {style:"percent", maximumFractionDigits:1});
}

async function requisicao(campos) {
  const resposta = await fetch("historico.php", {
    method:"POST", headers:{"Content-Type":"application/json"},
    body:JSON.stringify({...campos, token:credencial()})
  });
  const dados = await resposta.json();
  if (!resposta.ok || dados.erro) throw Error(dados.erro);
  return dados;
}

async function consultar() {
  const atual = ++consulta;
  const valor = nome.value.trim();
  if (valor && !validarNome()) return;
  try {
    const dados = await requisicao({nome:valor});
    if (atual === consulta) mostrarDados(dados);
  } catch {
    if (atual === consulta) aviso.textContent = "Não foi possível consultar o histórico. Confira o servidor e o armazenamento do navegador.";
  }
}

async function salvar() {
  ++consulta;
  repetir.hidden = true;
  novo.disabled = true;
  gravacao.textContent = "Salvando rodada…";
  try {
    const dados = await requisicao(envio);
    mostrarDados(dados);
    gravacao.textContent = "Rodada salva. Confira Minha evolução e Ranking geral acima.";
    document.querySelector("#evolucao").open = true;
  } catch {
    gravacao.textContent = "Rodada sem confirmação de salvamento. Tente novamente antes de sair.";
    repetir.hidden = false;
  } finally {
    novo.disabled = false;
  }
}

baixar.onclick = () => {
  const json = JSON.stringify({nome:nome.value.trim(), rodadas:historico}, null, 2);
  const link = document.createElement("a");
  link.href = URL.createObjectURL(new Blob([json], {type:"application/json"}));
  link.download = "minhas-respostas.json";
  link.click();
  setTimeout(() => URL.revokeObjectURL(link.href), 1000);
};
repetir.onclick = salvar;
let espera;
nome.oninput = () => {
  ++consulta;
  validarNome();
  baixar.hidden = true;
  progresso.replaceChildren();
  clearTimeout(espera);
  espera = setTimeout(consultar, 400);
};
try { nome.value = localStorage.getItem("simulado.nome") || ""; } catch {}
consultar();

async function iniciar() {
  nome.disabled = false;
  envio = null;
  repetir.hidden = true;
  gravacao.replaceChildren();
  document.querySelector("#evolucao").open = false;
  novo.hidden = corrigir.hidden = true;
  painel.replaceChildren();
  resultado.replaceChildren();
  resumo.textContent = "Sorteando questões…";
  window.scrollTo(0, 0);
  try {
    const itens = sortear(await ler("QUESTOES.md"));
    if (!itens.length) throw Error("Nenhuma disciplina com duas questões.");
    const aulas = new Map();
    rodada = await Promise.all(itens.map(async item => {
      if (!aulas.has(item.arquivo)) aulas.set(item.arquivo, ler(item.arquivo));
      return extrair(item, await aulas.get(item.arquivo));
    }));
    resumo.textContent = rodada.length + " questões autorais · 2 de cada disciplina disponível. Responda a todas para ver o gabarito.";
    rodada.forEach(mostrar);
    corrigir.hidden = false;
  } catch (erro) {
    console.error(erro);
    resumo.textContent = "Não foi possível montar a rodada. Confira o índice e as aulas e tente novamente.";
    novo.hidden = false;
  }
}

form.onsubmit = evento => {
  evento.preventDefault();
  if (corrigir.hidden || !validarNome()) return nome.reportValidity();
  clearTimeout(espera);
  nome.value = nome.value.trim().replace(/ +/g, " ");
  nome.disabled = true;
  try { localStorage.setItem("simulado.nome", nome.value); } catch {}
  const respostas = new FormData(form);
  corrigir.hidden = true;
  for (const campo of form.querySelectorAll("input, textarea")) campo.disabled = true;
  for (const q of rodada) {
    q.resposta = respostas.get(q.id);
    const bloco = inserir(q.card, "div", "");
    q.status = inserir(bloco, "h3", "");
    if (q.correta) {
      q.acerto = respostas.get(q.id) === q.correta;
      inserir(bloco, "strong", "Gabarito · " + q.correta + ") " + q.opcoes[q.correta]);
    } else {
      inserir(bloco, "strong", "Compare sua resposta com o gabarito");
    }
    inserir(bloco, "p", q.comentario);
    if (!q.correta) {
      escolha(bloco, q.id + "-avaliacao", "sim", "Acertei");
      escolha(bloco, q.id + "-avaliacao", "nao", "Preciso revisar");
      bloco.onchange = e => {
        q.acerto = e.target.value === "sim";
        atualizar();
      };
    }
  }
  atualizar();
  resultado.focus();
  novo.hidden = rodada.some(q => q.acerto === undefined);
};

function atualizar() {
  const placar = new Map();
  let total = 0, pendentes = 0;
  for (const q of rodada) {
    if (q.acerto === undefined) pendentes++;
    if (q.acerto) total++;
    placar.set(q.materia, (placar.get(q.materia) || 0) + (q.acerto ? 1 : 0));
    q.status.textContent = q.acerto === undefined ? "Autoavaliação pendente" : q.acerto ? "Acertou" : "Revisar";
    q.status.className = q.acerto ? "certo" : "errado";
  }
  resultado.replaceChildren();
  if (pendentes) {
    inserir(resultado, "h2", "Falta avaliar " + pendentes + (pendentes === 1 ? " resposta aberta" : " respostas abertas"));
    inserir(resultado, "p", "Compare com o gabarito e marque se acertou para concluir a nota.");
  } else {
    for (const campo of form.querySelectorAll("input")) campo.disabled = true;
    novo.hidden = false;
    envio = {nome:nome.value, rodada:identificador(16), respostas:rodada.map(q => ({
      id:q.id, resposta:q.resposta, autoavaliacao:q.correta ? undefined : q.acerto
    }))};
    salvar();
    inserir(resultado, "h2", "Resultado · " + total + " de " + rodada.length + " acertos");
    inserir(resultado, "p", [...placar].map(([nome, pontos]) => nome + " " + pontos + "/2").join(" · "));
  }
}

novo.onclick = iniciar;
iniciar();
