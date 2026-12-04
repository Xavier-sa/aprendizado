const chaveConfirmacao = 'calendario-confirmacao-crud';

export function lerConfirmacao() {
  try {
    const mensagem = sessionStorage.getItem(chaveConfirmacao);
    sessionStorage.removeItem(chaveConfirmacao);
    return mensagem;
  } catch {
    return null;
  }
}

export async function executarCrud(dialogo, enviar, sucesso) {
  if (dialogo.getAttribute('aria-busy') === 'true') return;
  const formulario = dialogo.querySelector('form');
  let status = formulario.querySelector('.crud-status');
  if (!status) {
    status = document.createElement('p');
    status.className = 'crud-status';
    status.setAttribute('role', 'status');
    formulario.append(status);
  }
  const controles = [...formulario.querySelectorAll('button, input, select')]
    .filter((controle) => !controle.disabled);
  const impedirCancelamento = (evento) => evento.preventDefault();
  dialogo.addEventListener('cancel', impedirCancelamento);
  dialogo.setAttribute('aria-busy', 'true');
  controles.forEach((controle) => { controle.disabled = true; });
  status.textContent = 'Aguarde, enviando alteração…';
  try {
    await enviar();
  } catch (erro) {
    status.textContent = erro.message;
    controles.forEach((controle) => { controle.disabled = false; });
    dialogo.removeAttribute('aria-busy');
    dialogo.removeEventListener('cancel', impedirCancelamento);
    dialogo.addEventListener('close', () => { status.textContent = ''; }, { once: true });
    return;
  }
  status.textContent = sucesso + ' Atualizando painel…';
  try { sessionStorage.setItem(chaveConfirmacao, sucesso); } catch {}
  location.reload();
}

export function solicitarAcao(titulo, textoBotao, nome) {
  const dialogo = document.querySelector('#crudAction');
  const campo = document.querySelector('#crudName');
  const renomeando = nome !== undefined;
  document.querySelector('#crudActionTitle').textContent = titulo;
  document.querySelector('#crudNameField').hidden = !renomeando;
  const confirmar = document.querySelector('#crudConfirm');
  confirmar.textContent = textoBotao;
  confirmar.className = renomeando ? 'primary' : 'danger';
  campo.disabled = !renomeando;
  campo.required = renomeando;
  campo.value = nome ?? '';
  dialogo.returnValue = '';
  dialogo.showModal();
  if (renomeando) { campo.focus(); campo.select(); }
  return new Promise((resolver) => {
    dialogo.addEventListener('close', () => {
      resolver(dialogo.returnValue === 'confirm' && (renomeando ? campo.value.trim() : true));
    }, { once: true });
  });
}
