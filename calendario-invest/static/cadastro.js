for (const link of document.querySelectorAll('[data-documento]')) {
  const dialogo = document.querySelector('#documento-' + link.dataset.documento);
  if (!dialogo?.showModal) continue;
  link.setAttribute('aria-haspopup', 'dialog');
  link.setAttribute('aria-controls', dialogo.id);
  link.addEventListener('click', (evento) => {
    if (evento.ctrlKey || evento.metaKey || evento.shiftKey || evento.altKey) return;
    evento.preventDefault();
    dialogo.showModal();
  });
}
