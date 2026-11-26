document.addEventListener('DOMContentLoaded', function () {
  const inputFiltro = document.getElementById('filtroTabla');
  const tabla = document.getElementById('tablaCatalogo');

  if (!inputFiltro || !tabla) {
    return;
  }

  inputFiltro.addEventListener('keyup', function () {
    const termino = this.value.toLowerCase().trim();
    const filas = tabla.querySelectorAll('tbody tr');

    filas.forEach(function (fila) {
      const textoFila = fila.textContent.toLowerCase();
      fila.style.display = textoFila.indexOf(termino) !== -1 ? '' : 'none';
    });
  });
});