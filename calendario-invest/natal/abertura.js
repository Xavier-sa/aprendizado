(function () {
  'use strict';

  const abertura = document.querySelector('[data-abertura-natal]');
  if (!abertura) return;

  const chaveSessao = `calendario-abertura-natal-${abertura.dataset.aberturaNatal}`;
  const movimentoReduzido = window.matchMedia('(prefers-reduced-motion: reduce)').matches;

  try {
    if (window.sessionStorage.getItem(chaveSessao) === 'vista') {
      abertura.hidden = true;
      return;
    }
    window.sessionStorage.setItem(chaveSessao, 'vista');
  } catch (erro) {
    // A abertura continua funcionando quando o armazenamento estiver indisponível.
  }

  const canvas = abertura.querySelector('[data-abertura-natal-canvas]');
  const contexto = canvas.getContext('2d');
  const mes = abertura.querySelector('[data-abertura-natal-mes]');
  const contador = abertura.querySelector('[data-abertura-natal-contador]');
  const progresso = abertura.querySelector('[data-abertura-natal-progresso]');
  const mensagem = abertura.querySelector('[data-abertura-natal-mensagem]');
  const pular = abertura.querySelector('[data-abertura-natal-pular]');
  const focoAnterior = document.activeElement;
  const conteudo = [...document.body.children].filter((elemento) =>
    elemento !== abertura && !elemento.inert && elemento.tagName !== 'SCRIPT'
  );
  const meses = ['JANEIRO', 'FEVEREIRO', 'MARÇO', 'ABRIL', 'MAIO', 'JUNHO', 'JULHO', 'AGOSTO', 'SETEMBRO', 'OUTUBRO', 'NOVEMBRO', 'DEZEMBRO'];
  const codigos = [
    'const natal = true;', 'amor: true', 'paz: true', 'familia: true',
    "console.log('Feliz Natal!');", 'function celebrar() {}',
    'return felicidade;', 'await sonhos();', 'let esperanca = Infinity;',
    '{ }', '</>', '=>', '[ ]', 'gratidão'
  ];
  let largura = 0;
  let altura = 0;
  let escala = 1;
  let particulas = [];
  let mostrarArvore = false;
  let quadro = 0;
  let intervalo = 0;
  let encerrada = false;

  function redimensionar() {
    const densidade = Math.min(window.devicePixelRatio || 1, 2);
    largura = window.innerWidth;
    altura = window.innerHeight;
    canvas.width = Math.round(largura * densidade);
    canvas.height = Math.round(altura * densidade);
    canvas.style.width = largura + 'px';
    canvas.style.height = altura + 'px';
    contexto.setTransform(densidade, 0, 0, densidade, 0, 0);
    escala = Math.min(largura / 500, altura / 750, 1.15);
    particulas = Array.from({ length: movimentoReduzido ? 30 : 100 }, function () {
      return {
        x: Math.random() * largura,
        y: Math.random() * altura,
        velocidade: Math.random() * 0.7 + 0.15,
        tamanho: Math.random() * 2 + 0.5
      };
    });
  }

  function desenharEstrela(tempo) {
    contexto.save();
    contexto.translate(0, -295);
    contexto.fillStyle = '#ffca78';
    contexto.shadowColor = '#ffb34d';
    contexto.shadowBlur = 25 + Math.sin(tempo / 400) * 8;
    contexto.beginPath();
    for (let indice = 0; indice < 10; indice += 1) {
      const angulo = -Math.PI / 2 + indice * Math.PI / 5;
      const raio = indice % 2 === 0 ? 30 : 12;
      contexto.lineTo(Math.cos(angulo) * raio, Math.sin(angulo) * raio);
    }
    contexto.closePath();
    contexto.fill();
    contexto.restore();
  }

  function desenharArvore(tempo) {
    contexto.save();
    contexto.translate(largura / 2, altura / 2 - 18 * escala);
    contexto.scale(escala, escala);
    contexto.textAlign = 'center';
    contexto.font = '12px monospace';

    for (let linha = 0; linha < 34; linha += 1) {
      const y = -245 + linha * 14;
      const faixa = 12 + linha * 12;
      contexto.save();
      contexto.beginPath();
      contexto.rect(-faixa / 2, y - 12, faixa, 15);
      contexto.clip();
      contexto.fillStyle = Math.sin(tempo / 700 + linha) > 0.5 ? '#ffca78' : '#ffb34d';
      contexto.shadowColor = '#ffb34d';
      contexto.shadowBlur = 8;
      contexto.fillText((codigos[linha % codigos.length] + ' ').repeat(5), 0, y);
      contexto.restore();
    }

    const simbolos = ['{}', '</>', '()', '[]', '=>'];
    for (let indice = 0; indice < 15; indice += 1) {
      const y = -175 + indice * 27;
      const x = Math.sin(indice * 2.4) * (35 + indice * 9);
      contexto.font = 'bold 22px monospace';
      contexto.fillStyle = indice % 2 ? '#ffca78' : '#fff';
      contexto.shadowColor = contexto.fillStyle;
      contexto.shadowBlur = 12 + Math.sin(tempo / 300 + indice) * 8;
      contexto.fillText(simbolos[indice % simbolos.length], x, y);
    }

    desenharEstrela(tempo);
    contexto.fillStyle = '#ffb34d';
    contexto.fillRect(-10, 228, 20, 36);
    contexto.restore();
  }

  function animar(tempo) {
    contexto.fillStyle = '#222';
    contexto.fillRect(0, 0, largura, altura);
    particulas.forEach(function (particula) {
      if (!movimentoReduzido) particula.y = (particula.y + particula.velocidade) % altura;
      contexto.fillStyle = '#ffb34d55';
      contexto.fillRect(particula.x, particula.y, particula.tamanho, particula.tamanho);
    });
    if (mostrarArvore) desenharArvore(tempo);
    quadro = window.requestAnimationFrame(animar);
  }

  function encerrar() {
    if (encerrada) return;
    encerrada = true;
    window.clearInterval(intervalo);
    window.removeEventListener('resize', redimensionar);
    document.removeEventListener('keydown', pularComEscape);
    abertura.classList.add('abertura-natal--encerrando');
    document.documentElement.classList.remove('abertura-natal-ativa');
    window.setTimeout(function () {
      window.cancelAnimationFrame(quadro);
      abertura.hidden = true;
      conteudo.forEach((elemento) => { elemento.inert = false; });
      if (focoAnterior instanceof HTMLElement && focoAnterior !== document.body) {
        focoAnterior.focus();
      } else {
        document.querySelector('.inicio-cta')?.focus();
      }
    }, movimentoReduzido ? 10 : 480);
  }

  function revelarArvore() {
    if (encerrada) return;
    mostrarArvore = true;
    if (movimentoReduzido && contexto) {
      contexto.fillStyle = '#222';
      contexto.fillRect(0, 0, largura, altura);
      desenharArvore(0);
    }
    abertura.classList.add('abertura-natal--arvore');
    mensagem.setAttribute('aria-hidden', 'false');
    window.setTimeout(encerrar, movimentoReduzido ? 900 : 2100);
  }

  function iniciarContagem() {
    let indice = 0;
    const duracaoMes = movimentoReduzido ? 40 : 250;
    function atualizar() {
      mes.textContent = meses[indice];
      contador.textContent = String(indice + 1).padStart(2, '0');
      progresso.style.width = ((indice + 1) / meses.length * 100) + '%';
      indice += 1;
      if (indice === meses.length) {
        window.clearInterval(intervalo);
        window.setTimeout(revelarArvore, movimentoReduzido ? 50 : 260);
      }
    }
    atualizar();
    intervalo = window.setInterval(atualizar, duracaoMes);
  }

  function pularComEscape(evento) {
    if (evento.key === 'Escape') encerrar();
  }

  document.addEventListener('keydown', pularComEscape);
  pular.addEventListener('click', encerrar);
  if (contexto) {
    redimensionar();
    window.addEventListener('resize', redimensionar);
    if (!movimentoReduzido) quadro = window.requestAnimationFrame(animar);
  }
  iniciarContagem();
  abertura.hidden = false;
  document.documentElement.classList.add('abertura-natal-ativa');
  conteudo.forEach((elemento) => { elemento.inert = true; });
  pular.focus({ preventScroll: true });
}());
