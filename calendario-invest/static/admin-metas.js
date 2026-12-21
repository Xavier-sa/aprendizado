import './tema.js';
import { iniciarListaMetas, normalizar } from './metas.js';

const resumos = document.querySelector('#resumosMetas');
if (resumos) iniciarListaMetas(JSON.parse(resumos.textContent));

const busca = document.querySelector('#buscaUsuarios');
if (busca) {
  const contas = [...document.querySelectorAll('.user-card')].map(cartao => ({
    cartao,
    texto: normalizar([...cartao.querySelectorAll('[name="nome"], [name="email"]')]
      .map(campo => campo.defaultValue).join(' '))
  }));
  busca.addEventListener('input', () => {
    const termo = normalizar(busca.value);
    for (const { cartao, texto } of contas) cartao.hidden = !texto.includes(termo);
    document.querySelector('#semUsuarios').hidden = contas.some(({ cartao }) => !cartao.hidden);
  });
}
