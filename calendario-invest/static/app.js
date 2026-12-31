import { executarCrud, solicitarAcao, lerConfirmacao } from './crud.js';
import { categoriaMeta, iniciarListaMetas, moeda, percentualMeta } from './metas.js';
import './tema.js';

const elementoPrevia = document.querySelector('#previaUsuario');
const previa = elementoPrevia && JSON.parse(elementoPrevia.textContent);
const estado = { meta: null, metas: [], bancos: [], numero: null, filtro: 'todos', pagina: 1 };
const alternarMetas = document.querySelector('#alternarMetas');
const grid = document.querySelector('#depositGrid');
const abrirBusca = document.querySelector('#openDepositSearch');
const busca = document.querySelector('#depositSearch');
const valorBusca = document.querySelector('#depositSearchValue');
const statusBusca = document.querySelector('#depositSearchStatus');
const selecionarBusca = document.querySelector('#selectDepositSearch');
const paginacao = document.querySelector('#gridPagination');
const paginaAnterior = document.querySelector('#previousGridPage');
const proximaPagina = document.querySelector('#nextGridPage');
const estadoPagina = document.querySelector('#gridPageStatus');
const imprimirMeta = document.querySelector('#printGoal');
const abrirArvore = document.querySelector('#openTree');
const arvoreModal = document.querySelector('#arvoreModal');
const depositModal = document.querySelector('#depositModal');
const goalModal = document.querySelector('#goalModal');
const banksModal = document.querySelector('#banksModal');
const modoSimulacao = document.body.classList.contains('simulacao');
const visitante = document.body.classList.contains('visitante');
const chaveSimulacao = 'calendario-simulacao-v1';
let simulacao;
const requisicoesPendentes = new Set();

function lerSimulacao() {
  try {
    const dados = JSON.parse(sessionStorage.getItem(chaveSimulacao));
    if (dados && /^[\da-f-]{36}$/i.test(dados.id) && typeof dados.nome === 'string' &&
        dados.valor > 0 && dados.valor <= 1000000 && Array.isArray(dados.marcados)) return dados;
  } catch {}
  return { id: crypto.randomUUID(), nome: 'Minha primeira meta', valor: 100, marcados: [] };
}

function renderizarSimulacao() {
  try { sessionStorage.setItem(chaveSimulacao, JSON.stringify(simulacao)); }
  catch { mostrarToast('A simulação pode ser perdida ao sair da página.', true); }
  const { id, nome, valor, marcados } = simulacao;
  const quantidade = Math.ceil((Math.sqrt(1 + 8 * valor) - 1) / 2);
  const depositos = Object.fromEntries(marcados.map((n) => [n, { valor: n, metodo: 'Simulação' }]));
  const total = marcados.reduce((soma, n) => soma + n, 0);
  const meta = { id, nome, meta: valor, quantidade, depositos, total, concluido: marcados.length,
    restante: Math.max(0, valor - total) };
  aplicarDados({ meta_ativa: meta, metas: [], bancos: [] });
}

function abrirAcaoSimulacao(acao) {
  const imprimir = acao === 'imprimir';
  const dialogo = document.querySelector('#simulationDialog');
  const confirmar = document.querySelector('#simulationConfirm');
  const suffix = '?acao=' + acao;
  dialogo.dataset.acao = acao;
  document.querySelector('#simulationTitle').textContent = imprimir ? 'Sua meta está pronta!' : 'Salve sua evolução';
  document.querySelector('#simulationMessage').textContent = imprimir
    ? (visitante ? 'Entre ou crie uma conta gratuita para imprimir seu calendário financeiro.' : 'Sua simulação está pronta para imprimir.')
    : (visitante ? 'Entre ou crie uma conta gratuita para salvar sua meta e continuar de onde parou.' : 'Salvar esta meta e os depósitos marcados como simulação na sua conta?');
  document.querySelector('#simulationError').textContent = '';
  document.querySelector('#simulationSignup').hidden = !visitante;
  document.querySelector('#simulationLogin').hidden = !visitante;
  document.querySelector('#simulationSignup').href = '/cadastro' + suffix;
  document.querySelector('#simulationLogin').href = '/entrar' + suffix;
  confirmar.hidden = visitante;
  confirmar.textContent = imprimir ? 'Imprimir agora' : 'Salvar minha meta';
  dialogo.showModal();
}

async function api(url, opcoes = {}) {
  if (previa) throw new Error('Prévia somente para leitura.');
  const metodo = opcoes.method || 'GET';
  const chave = `${metodo} ${url}`;
  if (requisicoesPendentes.has(chave)) throw new Error('Esta operação já está em andamento.');
  const controlador = new AbortController();
  const limite = setTimeout(() => controlador.abort(), 15000);
  requisicoesPendentes.add(chave);
  document.body.setAttribute('aria-busy', 'true');
  try {
    const resposta = await fetch(url, {
      ...opcoes,
      signal: controlador.signal,
      cache: 'no-store',
      headers: opcoes.body ? { 'Content-Type': 'application/json', ...opcoes.headers } : opcoes.headers
    });
    const dados = await resposta.json();
    if (!resposta.ok) throw new Error(dados.erro || 'Não foi possível concluir a operação.');
    return dados;
  } catch (erro) {
    if (erro.name === 'AbortError') throw new Error('O servidor demorou para responder. Tente novamente.');
    throw erro;
  } finally {
    clearTimeout(limite);
    requisicoesPendentes.delete(chave);
    if (!requisicoesPendentes.size) document.body.removeAttribute('aria-busy');
  }
}

function mostrarToast(mensagem, erro = false) {
  const toast = document.querySelector('#toast');
  toast.textContent = mensagem;
  toast.classList.toggle('error', erro);
  toast.classList.add('visible');
  clearTimeout(mostrarToast.timer);
  mostrarToast.timer = setTimeout(() => toast.classList.remove('visible'), 3000);
}

function aplicarDados(dados) {
  estado.meta = dados.meta_ativa;
  estado.metas = dados.metas;
  estado.bancos = dados.bancos;
  atualizarArvore(document.querySelector('#arvoreFinanceira'), estado.meta, moeda);
  imprimirMeta.disabled = !estado.meta;
  abrirArvore.disabled = !estado.meta;
  document.querySelector('#editGoal').disabled = !estado.meta;
  renderizar();
}

function renderizar() {
  const meta = estado.meta;
  if (!meta) return;
  // A4 paisagem com margens de 12 mm e 1 mm de folga vertical.
  const colunas = Math.max(1, Math.round(Math.sqrt(meta.quantidade * 273 / 185)));
  const linhas = Math.max(1, Math.ceil(meta.quantidade / colunas));
  grid.style.setProperty('--colunas-impressao', colunas);
  grid.style.setProperty('--linhas-impressao', linhas);
  grid.style.setProperty('--fonte-impressao', `${Math.min(24, 185 / linhas * 0.85)}pt`);
  document.querySelector('#tituloMeta').textContent = meta.nome;
  document.querySelector('#valorMeta').textContent = moeda.format(meta.meta);
  if (!modoSimulacao) {
    document.querySelector('#contextoMeta').textContent = `Meta ativa · ${categoriaMeta(meta)} · ${meta.situacao}`;
    iniciarListaMetas(estado.metas, meta.id, selecionarMeta);
  }
  document.querySelector('#totalDepositado').textContent = moeda.format(meta.total);
  document.querySelector('#restante').textContent = moeda.format(meta.restante);
  document.querySelector('#concluidos').textContent = `${meta.concluido} / ${meta.quantidade}`;
  const percentual = Math.min(100, (meta.total / meta.meta) * 100);
  document.querySelector('#percentualMeta').textContent = percentualMeta(meta);
  document.querySelector('.progresso-meta .progress-track').setAttribute('aria-valuenow', percentual.toFixed(2));
  document.querySelector('#progressBar').style.width = `${percentual}%`;
  montarMarcaDagua();
  renderizarBancos();
  montarTabela();
}

function montarMarcaDagua() {
  const marca = document.querySelector('#printWatermark');
  const numeroMeta = new Intl.NumberFormat('pt-BR', { maximumFractionDigits: 2 }).format(estado.meta.meta);
  marca.textContent = numeroMeta;
  marca.setAttribute('font-size', Math.min(230, 1700 / numeroMeta.length));
}

function quantidadePorPagina() {
  const colunas = getComputedStyle(grid).gridTemplateColumns.split(' ').length;
  const topo = grid.getBoundingClientRect().top;
  const linhas = Math.max(4, Math.min(10, Math.floor((innerHeight - topo - 86) / 65)));
  return colunas * linhas;
}

function atualizarPaginacao() {
  const visiveis = [...grid.children].filter((item) => item.dataset.filtroOculto !== 'true');
  const porPagina = quantidadePorPagina();
  const totalPaginas = Math.max(1, Math.ceil(visiveis.length / porPagina));
  estado.pagina = Math.min(estado.pagina, totalPaginas);
  const inicio = (estado.pagina - 1) * porPagina;
  const fim = inicio + porPagina;

  [...grid.children].forEach((item) => { item.hidden = true; });
  visiveis.forEach((item, indice) => { item.hidden = indice < inicio || indice >= fim; });
  paginacao.hidden = grid.hidden || totalPaginas <= 1;
  estadoPagina.textContent = `${estado.pagina} / ${totalPaginas}`;
  paginaAnterior.disabled = estado.pagina === 1;
  proximaPagina.disabled = estado.pagina === totalPaginas;
}

function renderizarBancos() {
  const select = document.querySelector('#banco');
  select.replaceChildren(new Option('Selecione um banco', ''), ...estado.bancos.map((banco) => new Option(banco.nome, banco.id)));
  const lista = document.querySelector('#bankList');
  lista.replaceChildren(...estado.bancos.map((banco) => {
    const item = document.createElement('div');
    item.className = 'bank-item';
    const inicial = banco.nome.trim().charAt(0).toUpperCase();
    item.innerHTML = '<span class="bank-avatar"></span><strong></strong><span class="bank-actions"><button class="rename-bank" type="button" title="Renomear">&#9998;</button><button class="remove-bank" type="button" title="Remover">&times;</button></span>';
    item.querySelector('.bank-avatar').textContent = inicial;
    item.querySelector('strong').textContent = banco.nome;
    if (previa) {
      item.querySelector('.bank-actions').remove();
      return item;
    }
    item.querySelector('.rename-bank').setAttribute('aria-label', `Renomear ${banco.nome}`);
    item.querySelector('.remove-bank').setAttribute('aria-label', `Remover ${banco.nome}`);
    item.querySelector('.rename-bank').addEventListener('click', () => renomearBanco(banco));
    item.querySelector('.remove-bank').addEventListener('click', () => removerBanco(banco));
    return item;
  }));
  if (!estado.bancos.length) {
    const vazio = document.createElement('p');
    vazio.className = 'list-empty';
    vazio.textContent = 'Nenhum banco cadastrado ainda.';
    lista.appendChild(vazio);
  }
  document.querySelector('#emptyBanks').hidden = modoSimulacao || estado.bancos.length > 0;
  grid.hidden = !modoSimulacao && estado.bancos.length === 0;
  abrirBusca.disabled = grid.hidden;
}

function atualizarBusca() {
  const numero = valorBusca.valueAsNumber;
  const encontrado = Number.isInteger(numero) && numero >= 1 && numero <= estado.meta.quantidade;
  selecionarBusca.disabled = !encontrado;
  const concluido = encontrado && Boolean(estado.meta.depositos[numero]);
  if (encontrado) {
    statusBusca.textContent = `${moeda.format(numero)} · ${concluido ? 'Concluído' : 'Pendente'}`;
    selecionarBusca.textContent = modoSimulacao
      ? (concluido ? 'Desmarcar' : 'Marcar')
      : (concluido ? 'Editar depósito' : 'Selecionar');
  } else {
    statusBusca.textContent = valorBusca.value || valorBusca.validity.badInput
      ? 'Nenhum número da meta corresponde a esse valor.'
      : `Informe um valor inteiro de 1 a ${estado.meta.quantidade}.`;
    selecionarBusca.textContent = 'Selecionar';
  }
}

abrirBusca.addEventListener('click', () => {
  valorBusca.value = '';
  atualizarBusca();
  busca.showModal();
});
valorBusca.addEventListener('input', atualizarBusca);
document.querySelector('#depositSearchForm').addEventListener('submit', (evento) => {
  evento.preventDefault();
  atualizarBusca();
  if (selecionarBusca.disabled) return;
  busca.close();
  abrirDeposito(valorBusca.valueAsNumber);
});

function montarTabela() {
  grid.replaceChildren();
  for (let numero = 1; numero <= estado.meta.quantidade; numero += 1) {
    const item = estado.meta.depositos[numero];
    const botao = document.createElement('button');
    botao.type = 'button';
    botao.className = `deposit${item ? ' completed' : ''}`;
    botao.dataset.numero = numero;
    botao.setAttribute('aria-label', moeda.format(numero));
    const valor = document.createElement('span');
    valor.textContent = numero;
    const unidade = document.createElement('small');
    unidade.textContent = 'R$';
    botao.append(valor, unidade);
    if (modoSimulacao) {
      botao.setAttribute('aria-label', `Simular depósito de ${moeda.format(numero)}`);
      botao.setAttribute('aria-pressed', Boolean(item));
    }
    if (item) {
      const marca = document.createElement('span');
      marca.className = 'deposit-mark';
      marca.textContent = '✓';
      marca.setAttribute('aria-hidden', 'true');
      botao.firstElementChild.appendChild(marca);
      if (previa) {
        botao.title = 'Marcação ilustrativa';
      } else if (!modoSimulacao) {
        botao.title = `${item.metodo} · ${moeda.format(item.valor)} · ${item.banco}`;
        botao.setAttribute('aria-label', `Depósito ${numero} concluído em ${item.banco}. Editar.`);
      }
    }
    botao.dataset.filtroOculto = estado.filtro === 'pendentes' ? String(Boolean(item)) : estado.filtro === 'concluidos' ? String(!item) : 'false';
    botao.addEventListener('click', () => abrirDeposito(numero));
    grid.appendChild(botao);
  }
  atualizarPaginacao();
}

alternarMetas?.addEventListener('click', (evento) => {
  const abrir = alternarMetas.getAttribute('aria-expanded') !== 'true';
  alternarMetas.setAttribute('aria-expanded', abrir);
  if (abrir && evento.detail === 0) document.querySelector('#buscaMetas').focus();
  atualizarPaginacao();
});

function definirFiltroDepositos(filtro) {
  estado.pagina = 1;
  estado.filtro = filtro;
  document.querySelectorAll('[data-filter]').forEach(botao => {
    const selecionado = botao.dataset.filter === filtro;
    botao.classList.toggle('active', selecionado);
    botao.setAttribute('aria-pressed', String(selecionado));
  });
}

async function selecionarMeta(metaId) {
  const painel = document.querySelector('main');
  if (painel.inert) return;
  let foco = document.activeElement;
  painel.inert = true;
  try {
    const dados = metaId === estado.meta.id ? null :
      previa ? { ...previa, meta_ativa: previa.metas.find(meta => meta.id === metaId) } :
      await api(`/api/metas/${metaId}/selecionar`, { method: 'POST' });
    alternarMetas.setAttribute('aria-expanded', 'false');
    if (dados) {
      definirFiltroDepositos('todos');
      aplicarDados(dados);
    } else atualizarPaginacao();
    foco = alternarMetas.offsetWidth ? alternarMetas :
      document.querySelector('.item-meta[aria-pressed="true"]') || document.querySelector('#buscaMetas');
  } catch (erro) {
    mostrarToast(erro.message, true);
  } finally {
    painel.inert = false;
    foco.focus();
  }
}

function dataLocal() {
  const agora = new Date();
  agora.setMinutes(agora.getMinutes() - agora.getTimezoneOffset());
  return agora.toISOString().slice(0, 10);
}

function abrirDeposito(numero) {
  if (modoSimulacao) {
    const marcados = simulacao.marcados;
    simulacao.marcados = marcados.includes(numero) ? marcados.filter((n) => n !== numero) : [...marcados, numero];
    renderizarSimulacao();
    const botao = grid.querySelector(`[data-numero="${numero}"]:not([hidden])`);
    (botao || document.querySelector('.filter.active')).focus();
    return;
  }
  if (!estado.bancos.length) return banksModal.showModal();
  estado.numero = numero;
  const item = previa ? null : estado.meta.depositos[numero];
  document.querySelector('#modalTitle').textContent = `Número ${numero} · ${moeda.format(numero)}`;
  document.querySelector('#valor').value = item?.valor ?? numero;
  document.querySelector('#banco').value = item?.banco_id || '';
  document.querySelector('#metodo').value = item?.metodo || 'Pix';
  document.querySelector('#data').value = item?.data || dataLocal();
  depositModal.dataset.registrado = String(Boolean(item));
  depositStatus.checked = true;
  atualizarStatusDeposito();
  depositModal.showModal();
}

const depositStatus = document.querySelector('#depositStatus');
const depositForm = document.querySelector('#depositForm');

function atualizarStatusDeposito() {
  const concluido = depositStatus.checked;
  const registrado = depositModal.dataset.registrado === 'true';
  document.querySelector('#depositFields').disabled = !concluido;
  document.querySelector('#depositStatusHelp').hidden = concluido || !registrado;
  const salvar = depositForm.querySelector('[type="submit"]');
  salvar.disabled = Boolean(previa) || !concluido && !registrado;
  salvar.textContent = concluido ? 'Salvar depósito' : 'Marcar como pendente';
}

depositStatus.addEventListener('change', atualizarStatusDeposito);
depositForm.addEventListener('submit', (evento) => {
  evento.preventDefault();
  if (!depositStatus.checked && depositModal.dataset.registrado !== 'true') return;
  const url = `/api/metas/${estado.meta.id}/depositos/${estado.numero}`;
  const concluido = depositStatus.checked;
  const opcoes = concluido
    ? { method: 'POST', body: JSON.stringify(Object.fromEntries(new FormData(depositForm))) }
    : { method: 'DELETE' };
  executarCrud(depositModal, () => api(url, opcoes),
    concluido ? 'Depósito salvo com sucesso.' : 'Depósito marcado como pendente.');
});

function abrirMeta(nova) {
  document.querySelector('#goalForm').reset();
  document.querySelector('#goalEyebrow').textContent = nova ? 'Nova meta' : 'Editar meta';
  document.querySelector('#goalModalTitle').textContent = nova ? 'Crie um objetivo' : estado.meta.nome;
  document.querySelector('#goalName').value = nova ? `Meta ${estado.metas.length + 1}` : estado.meta.nome;
  document.querySelector('#goalValue').value = nova ? '' : estado.meta.meta;
  if (!modoSimulacao) document.querySelector('#categoriaMeta').value = nova ? '' : estado.meta.categoria;
  document.querySelector('#removeGoal').hidden = previa || modoSimulacao || nova || estado.metas.length === 1;
  goalModal.dataset.mode = nova ? 'create' : 'edit';
  atualizarPreviaMeta();
  goalModal.showModal();
  document.querySelector('#goalName').focus();
}

function atualizarPreviaMeta() {
  const valor = Number(document.querySelector('#goalValue').value);
  const preview = document.querySelector('#calculationPreview');
  if (valor <= 0) return preview.textContent = '';
  const total = Math.ceil((Math.sqrt(1 + 8 * valor) - 1) / 2);
  preview.textContent = `${total} depósitos · tabela cobre ${moeda.format(total * (total + 1) / 2)}`;
}

document.querySelector('#goalForm').addEventListener('submit', async (evento) => {
  evento.preventDefault();
  const payload = Object.fromEntries(new FormData(evento.currentTarget));
  if (modoSimulacao) {
    const valor = Number(payload.valor);
    const nome = payload.nome.trim();
    if (!nome || !(valor > 0 && valor <= 1000000)) return mostrarToast('Informe um nome e um valor válido.', true);
    const quantidade = Math.ceil((Math.sqrt(1 + 8 * valor) - 1) / 2);
    Object.assign(simulacao, { nome, valor, marcados: simulacao.marcados.filter((n) => n <= quantidade) });
    renderizarSimulacao();
    goalModal.close();
    return;
  }
  const criando = goalModal.dataset.mode === 'create';
  executarCrud(goalModal, () => api(criando ? '/api/metas' : `/api/metas/${estado.meta.id}`, {
    method: criando ? 'POST' : 'PUT', body: JSON.stringify(payload)
  }), criando ? 'Nova meta criada.' : 'Meta atualizada.');
});

document.querySelector('#removeGoal').addEventListener('click', async () => {
  const { id, nome } = estado.meta;
  if (await solicitarAcao(`Excluir a meta “${nome}” e todos os seus depósitos?`, 'Excluir meta')) {
    executarCrud(goalModal, () => api(`/api/metas/${id}`, { method: 'DELETE' }), 'Meta excluída.');
  }
});

document.querySelector('#bankForm').addEventListener('submit', (evento) => {
  evento.preventDefault();
  const body = JSON.stringify(Object.fromEntries(new FormData(evento.currentTarget)));
  executarCrud(banksModal, () => api('/api/bancos', { method: 'POST', body }), 'Banco cadastrado.');
});

async function removerBanco(banco) {
  if (await solicitarAcao(`Remover o banco “${banco.nome}”?`, 'Remover banco')) {
    executarCrud(banksModal, () => api(`/api/bancos/${banco.id}`, { method: 'DELETE' }), 'Banco removido.');
  }
}

async function renomearBanco(banco) {
  const nome = await solicitarAcao('Renomear banco', 'Salvar nome', banco.nome);
  if (!nome || nome === banco.nome) return;
  executarCrud(banksModal, () => api(`/api/bancos/${banco.id}`, {
    method: 'PUT', body: JSON.stringify({ nome })
  }), 'Banco renomeado.');
}

document.querySelector('#newGoal')?.addEventListener('click', () => abrirMeta(true));
abrirArvore.addEventListener('click', () => arvoreModal.showModal());
arvoreModal.addEventListener('close', () => abrirArvore.focus());
document.querySelector('#editGoal').addEventListener('click', () => abrirMeta(false));
document.querySelector('#manageBanks').addEventListener('click', () => banksModal.showModal());
document.querySelectorAll('[data-open-banks]').forEach((botao) => botao.addEventListener('click', () => banksModal.showModal()));
document.querySelector('#goalValue').addEventListener('input', atualizarPreviaMeta);
document.querySelectorAll('[data-close]').forEach((botao) => botao.addEventListener('click', () => botao.closest('dialog').close()));
document.querySelectorAll('dialog').forEach((dialogo) => dialogo.addEventListener('click', (evento) => {
  if (evento.target === dialogo && dialogo.getAttribute('aria-busy') !== 'true') dialogo.close();
}));
document.querySelectorAll('[data-filter]').forEach((botao) => botao.addEventListener('click', () => {
  definirFiltroDepositos(botao.dataset.filter);
  montarTabela();
}));
paginaAnterior.addEventListener('click', () => { estado.pagina -= 1; atualizarPaginacao(); });
proximaPagina.addEventListener('click', () => { estado.pagina += 1; atualizarPaginacao(); });
let temporizadorRedimensionamento;
addEventListener('resize', () => {
  clearTimeout(temporizadorRedimensionamento);
  temporizadorRedimensionamento = setTimeout(atualizarPaginacao, 120);
});

if (modoSimulacao) {
  simulacao = lerSimulacao();
  renderizarSimulacao();
  document.querySelector('#saveSimulation').addEventListener('click', () => abrirAcaoSimulacao('salvar'));
  imprimirMeta.addEventListener('click', () => abrirAcaoSimulacao('imprimir'));
  document.querySelector('#simulationConfirm').addEventListener('click', async (evento) => {
    const botao = evento.currentTarget;
    const dialogo = botao.closest('dialog');
    if (dialogo.dataset.acao === 'imprimir') {
      dialogo.close();
      window.print();
      return;
    }
    botao.disabled = true;
    try {
      await api('/api/simulacoes', { method: 'POST', body: JSON.stringify(simulacao) });
      try { sessionStorage.removeItem(chaveSimulacao); } catch {}
      location.assign('/painel?simulacao=salva');
    } catch (erro) {
      document.querySelector('#simulationError').textContent = erro.message;
    } finally {
      botao.disabled = false;
    }
  });
  const url = new URL(location.href);
  const acao = url.searchParams.get('acao');
  if (!visitante && ['salvar', 'imprimir'].includes(acao)) abrirAcaoSimulacao(acao);
} else {
  if (previa) {
    document.querySelectorAll('#goalForm [type="submit"], #bankForm [type="submit"]').forEach(botao => {
      botao.disabled = true;
    });
  }
  const carregar = previa ? Promise.resolve(previa) : api('/api/dados');
  carregar.then(aplicarDados).then(() => {
    if (previa) return;
    const confirmacao = lerConfirmacao();
    if (confirmacao) mostrarToast(confirmacao);
    if (new URL(location.href).searchParams.get('simulacao') === 'salva') mostrarToast('Simulação salva na sua conta.');
  }).catch((erro) => mostrarToast(erro.message, true));
  imprimirMeta.addEventListener('click', () => window.print());
}
