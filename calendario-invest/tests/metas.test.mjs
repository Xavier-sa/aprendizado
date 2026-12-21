import { test } from 'node:test';
import assert from 'node:assert/strict';
import { agruparMetas, percentualMeta } from '../static/metas.js';

const metas = [
  { nome: 'Meta 10', categoria: 'Veículos', situacao: 'Concluída' },
  { nome: 'Meta 2', categoria: 'Veículos', situacao: 'Em andamento' },
  { nome: 'Viagem à praia', categoria: '', situacao: 'Não iniciada' }
];

test('busca ignora acentos e combina nome, categoria e situação', () => {
  assert.deepEqual(agruparMetas(metas, ' VEICULOS ', '', 'Em andamento'), [['Veículos', [metas[1]]]]);
  assert.deepEqual(agruparMetas(metas, 'viagem a', 'Sem categoria', ''), [['Sem categoria', [metas[2]]]]);
  assert.deepEqual(agruparMetas(metas, 'praia', 'Veículos', ''), []);
});

test('ordena por nome e número sem modificar a lista e agrupa por situação antes de classificar', () => {
  const grupos = agruparMetas(metas, '', '', '');
  assert.deepEqual(grupos[1][1].map(meta => meta.nome), ['Meta 2', 'Meta 10']);
  assert.equal(metas[0].nome, 'Meta 10');
  const antigas = metas.map(({ nome, situacao }) => ({ nome, situacao }));
  assert.deepEqual(agruparMetas(antigas, '', '', '').map(([grupo]) => grupo),
    ['Concluída', 'Em andamento', 'Não iniciada']);
});

test('distingue o primeiro depósito e o último centavo e limita o percentual a 100%', () => {
  for (const [total, esperado] of [[0, '0%'], [0.1, '<1%'], [99.99, '99%'], [100, '100%'], [110, '100%']]) {
    assert.equal(percentualMeta({ meta: 100, total }), esperado);
  }
});
