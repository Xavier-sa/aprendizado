const ordem = new Intl.Collator('pt-BR', { numeric: true, sensitivity: 'base' });
export const moeda = new Intl.NumberFormat('pt-BR', { style: 'currency', currency: 'BRL' });

export function normalizar(texto) {
  return texto.normalize('NFD').replace(/\p{M}/gu, '').toLowerCase().trim();
}

export function percentualMeta(meta) {
  if (meta.total >= meta.meta) return '100%';
  const percentual = meta.total / meta.meta * 100;
  if (percentual > 0 && percentual < 1) return '<1%';
  return `${Math.min(99, Math.round(percentual))}%`;
}

export function categoriaMeta(meta) {
  return meta.categoria || 'Sem categoria';
}

export function agruparMetas(metas, busca, categoria, situacao) {
  const termo = normalizar(busca);
  const porCategoria = metas.some(meta => meta.categoria);
  const grupos = new Map();
  for (const meta of metas) {
    const nomeCategoria = categoriaMeta(meta);
    if (categoria && nomeCategoria !== categoria) continue;
    if (situacao && meta.situacao !== situacao) continue;
    if (!normalizar(`${meta.nome} ${nomeCategoria}`).includes(termo)) continue;
    const grupo = porCategoria ? nomeCategoria : meta.situacao;
    if (!grupos.has(grupo)) grupos.set(grupo, []);
    grupos.get(grupo).push(meta);
  }
  for (const itens of grupos.values()) itens.sort((a, b) => ordem.compare(a.nome, b.nome));
  return [...grupos].sort(([a], [b]) => ordem.compare(a, b));
}

function criarItem(meta, ativaId, selecionar) {
  const item = document.querySelector('#modeloMeta').content.firstElementChild.cloneNode(true);
  item.querySelector('.nome-meta').textContent = meta.nome;
  item.querySelector('.percentual-meta').textContent = percentualMeta(meta);
  item.querySelector('.barra-meta span').style.width = `${Math.min(100, meta.total / meta.meta * 100)}%`;
  item.querySelector('.valores-meta').textContent = `${moeda.format(meta.total)} de ${moeda.format(meta.meta)}`;
  if (selecionar) {
    item.setAttribute('aria-pressed', meta.id === ativaId);
    item.addEventListener('click', () => selecionar(meta.id));
  } else {
    item.querySelector('.saldo-meta').textContent = `Falta guardar ${moeda.format(meta.restante)}`;
    item.querySelector('.andamento-meta').textContent = `${meta.situacao} · ${meta.concluido} de ${meta.quantidade} depósitos`;
  }
  return item;
}

function preencherFiltro(campo, valores) {
  const selecionado = campo.value;
  const opcoes = [...new Set(valores)].sort(ordem.compare);
  campo.replaceChildren(campo.options[0], ...opcoes.map(valor => new Option(valor, valor)));
  if (opcoes.includes(selecionado)) campo.value = selecionado;
}

export function iniciarListaMetas(metas, ativaId, selecionar) {
  const busca = document.querySelector('#buscaMetas');
  const categoria = document.querySelector('#filtroCategoria');
  const situacao = document.querySelector('#filtroSituacao');
  const limpar = document.querySelector('#limparFiltros');
  const lista = document.querySelector('#gruposMetas');
  const contagem = document.querySelector('#contagemMetas');
  categoria.hidden = !metas.some(meta => meta.categoria);
  preencherFiltro(categoria, metas.map(categoriaMeta));
  preencherFiltro(situacao, metas.map(meta => meta.situacao));
  if (selecionar) {
    document.querySelector('#totalMetas').textContent = metas.length;
    document.querySelector('.dica-categoria').hidden = !categoria.hidden;
  }

  function renderizar() {
    const grupos = agruparMetas(metas, busca.value, categoria.value, situacao.value);
    let quantidade = 0;
    lista.replaceChildren();
    for (const [nome, itens] of grupos) {
      const grupo = document.createElement('section');
      const titulo = document.createElement(selecionar ? 'h3' : 'h2');
      titulo.textContent = nome;
      const numero = document.createElement('span');
      numero.textContent = itens.length;
      titulo.append(numero);
      grupo.append(titulo, ...itens.map(meta => criarItem(meta, ativaId, selecionar)));
      lista.append(grupo);
      quantidade += itens.length;
    }
    limpar.hidden = !(busca.value || categoria.value || situacao.value);
    const total = metas.length === 1 ? '1 meta' : `${metas.length} metas`;
    contagem.textContent = limpar.hidden ? total : quantidade ? `${quantidade} de ${total}` : 'Nenhuma meta encontrada.';
    lista.scrollTop = 0;
  }

  busca.oninput = categoria.onchange = situacao.onchange = renderizar;
  limpar.onclick = () => {
    busca.value = categoria.value = situacao.value = '';
    renderizar();
    busca.focus();
  };
  renderizar();
  const ativa = lista.querySelector('[aria-pressed="true"]');
  if (ativa && ativa.offsetTop + ativa.offsetHeight > lista.clientHeight) {
    lista.scrollTop = ativa.offsetTop + ativa.offsetHeight - lista.clientHeight + 6;
  }
}
