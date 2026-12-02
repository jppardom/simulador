document.addEventListener('DOMContentLoaded', function () {
    var boton = document.getElementById('btn-sidebar');
    var sidebar = document.getElementById('sidebar');

    if (boton && sidebar) {
        boton.addEventListener('click', function () {
            // Si la pantalla es grande (Escritorio >= 992px)
            if (window.innerWidth >= 992) {
                document.body.classList.toggle('sidebar-colapsado');
            } else {
                // Si es pantalla pequeña (Móvil/Tablet)
                sidebar.classList.toggle('abierto');
            }
        });
    }
});