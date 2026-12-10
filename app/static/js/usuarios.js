document.addEventListener('DOMContentLoaded', function() {
    // Escuchar el input de archivos (Carga masiva)
    var fileInput = document.getElementById('archivo_csv');
    
    if (fileInput) {
        fileInput.addEventListener('change', function(e) {
            var fileName = e.target.files[0].name;
            var label = e.target.nextElementSibling; // El label del custom-file
            label.innerHTML = fileName;
        });
    }
    // 2. Lógica para confirmar eliminación de usuarios
    var formsEliminar = document.querySelectorAll('.form-eliminar');
    formsEliminar.forEach(function(form) {
        form.addEventListener('submit', function(e) {
            // Muestra una ventana de confirmación nativa del navegador
            if (!confirm('¿Estás seguro de que deseas eliminar este usuario? Esta acción no se puede deshacer.')) {
                e.preventDefault(); // Cancela el envío del formulario si el usuario dice "No"
            }
        });
    });
});