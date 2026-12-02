document.addEventListener('DOMContentLoaded', function () {
    var destino = document.getElementById('fecha-actual');
    if (destino) {
        var opciones = { weekday: 'long', day: 'numeric', month: 'long', year: 'numeric' };
        destino.textContent = new Date().toLocaleDateString('es-EC', opciones);
    }
});