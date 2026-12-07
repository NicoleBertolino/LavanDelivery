// Estimativa de valor ao vivo no formulário "Pedir coleta".
// As regras são as mesmas de pedidos/precos.py; o valor salvo é sempre o calculado no servidor.
(function () {
  const form = document.getElementById('form-pedido');
  const quadro = document.getElementById('estimativa');
  if (!form || !quadro) return;

  const precos = {
    lavanderia: Number(form.dataset.precoLavanderia),
    lavadeira: Number(form.dataset.precoLavadeira)
  };
  const taxaAvulsa = Number(form.dataset.taxa);
  const temPlano = form.dataset.kgRestantes !== '';
  const kgRestantes = temPlano ? Number(form.dataset.kgRestantes) : 0;

  const reais = new Intl.NumberFormat('pt-BR', { style: 'currency', currency: 'BRL' });
  const kg = new Intl.NumberFormat('pt-BR', { maximumFractionDigits: 1 });

  function mostrar(campo, texto) {
    quadro.querySelector('[data-valor="' + campo + '"]').textContent = texto;
  }

  function atualizar() {
    const servico = form.querySelector('input[name="servico"]:checked');
    const peso = Number(form.elements.peso_estimado.value.replace(',', '.'));
    if (!servico || !peso || peso <= 0) { quadro.hidden = true; return; }

    const doPlano = temPlano ? Math.min(peso, kgRestantes) : 0;
    const cobrados = peso - doPlano;
    const valorKg = Math.round(cobrados * precos[servico.value] * 100) / 100;
    const taxa = temPlano ? 0 : taxaAvulsa;

    quadro.querySelector('[data-linha="plano"]').hidden = !temPlano;
    mostrar('kg_do_plano', kg.format(doPlano) + ' kg');
    mostrar('valor_kg', kg.format(cobrados) + ' kg · ' + reais.format(valorKg));
    mostrar('taxa', taxa ? reais.format(taxa) : 'grátis');
    mostrar('total', reais.format(valorKg + taxa));
    quadro.hidden = false;
  }

  form.addEventListener('input', atualizar);
  form.addEventListener('change', atualizar);
  atualizar();
})();
