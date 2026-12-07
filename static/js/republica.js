// Botão "Copiar link de convite" da página da república.
(function () {
  const botao = document.querySelector('[data-copiar]');
  if (!botao) return;

  const textoOriginal = botao.textContent;

  botao.addEventListener('click', function () {
    const link = botao.dataset.copiar;
    const pronto = function () {
      botao.textContent = 'Link copiado!';
      setTimeout(function () { botao.textContent = textoOriginal; }, 2000);
    };

    if (navigator.clipboard && window.isSecureContext) {
      navigator.clipboard.writeText(link).then(pronto);
    } else {
      // Fallback para http sem HTTPS (ex.: acessar pelo IP da máquina).
      window.prompt('Copie o link de convite:', link);
    }
  });
})();
