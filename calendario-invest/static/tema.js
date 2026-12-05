const chave = 'calendario-tema';
const temas = ['claro', 'escuro'];

function lerTema() {
  try {
    const salvo = localStorage.getItem(chave);
    if (temas.includes(salvo)) return salvo;
    const anterior = localStorage.getItem('tema-claro');
    if (anterior === 'true') return 'claro';
    if (anterior === 'false') return 'escuro';
  } catch {}
  return 'claro';
}

let tema = lerTema();
const seletor = document.querySelector('#homeTheme');
const opcoes = seletor?.querySelectorAll('input[type="radio"]') ?? [];
const botao = document.querySelector('#themeButton');

function aplicarTema() {
  const claro = tema === 'claro';
  document.body.classList.toggle('soft-theme', claro);
  opcoes.forEach((opcao) => { opcao.checked = opcao.value === tema; });
  if (botao) botao.setAttribute('aria-pressed', String(claro));
}

function salvarTema(valor) {
  tema = valor;
  try { localStorage.setItem(chave, tema); } catch {}
  aplicarTema();
}

if (seletor) {
  seletor.hidden = false;
  opcoes.forEach((opcao) => opcao.addEventListener('change', () => salvarTema(opcao.value)));
}
botao?.addEventListener('click', () => salvarTema(
  document.body.classList.contains('soft-theme') ? 'escuro' : 'claro'
));
window.addEventListener('pageshow', () => {
  tema = lerTema();
  aplicarTema();
});
aplicarTema();
