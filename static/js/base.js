// Avisos do topo da página: botão de fechar e sumiço automático.
(function () {
  const avisos = document.querySelectorAll('.aviso');
  if (!avisos.length) return;

  function fechar(aviso) {
    aviso.classList.add('saindo');
    setTimeout(function () { aviso.remove(); }, 300);
  }

  avisos.forEach(function (aviso) {
    aviso.querySelector('.aviso-fechar').addEventListener('click', function () { fechar(aviso); });
    // Avisos de erro ficam na tela até a pessoa fechar.
    if (!aviso.classList.contains('aviso-error')) {
      setTimeout(function () { fechar(aviso); }, 6000);
    }
  });
})();
