document.addEventListener('DOMContentLoaded', function() {
    var selectAmbito = document.getElementById('select-ambito');
    var grupoEspecialidad = document.getElementById('grupo-especialidad');
    var selectTipo = document.getElementById('select-tipo');
    var seccionOpciones = document.getElementById('seccion-opciones');
    var contenedorOpciones = document.getElementById('contenedor-opciones');
    var btnAgregar = document.getElementById('btn-agregar-opcion');
    var contadorOpciones = 2; // Ya tenemos 2 en el HTML inicial

    // 1. Mostrar/Ocultar especialidad
    selectAmbito.addEventListener('change', function() {
        if (this.value === 'especifica') {
            grupoEspecialidad.style.display = 'block';
        } else {
            grupoEspecialidad.style.display = 'none';
        }
    });

    // 2. Mostrar/Ocultar opciones según el tipo
    selectTipo.addEventListener('change', function() {
        if (this.value === 'abierta') {
            seccionOpciones.style.display = 'none';
            // Deshabilitar los inputs de opciones para que no se envíen
            contenedorOpciones.querySelectorAll('input[type="text"]').forEach(i => i.required = false);
        } else if (this.value === 'verdadero_falso') {
            seccionOpciones.style.display = 'block';
            // Lógica para poner Verdadero y Falso automáticamente (opcional)
            // Por ahora lo dejamos manual para no complicarlo
        } else {
            seccionOpciones.style.display = 'block';
        }
    });

    // 3. Agregar nueva opción
    btnAgregar.addEventListener('click', function() {
        var nuevoGrupo = document.createElement('div');
        nuevoGrupo.className = 'input-group mb-2 opcion-row';
        nuevoGrupo.innerHTML = `
            <div class="input-group-prepend">
                <div class="input-group-text">
                    <input type="radio" name="opcion_correcta" value="${contadorOpciones}" required>
                </div>
            </div>
            <input type="text" class="form-control" name="opcion_texto[]" placeholder="Opción ${contadorOpciones + 1}" required>
            <div class="input-group-append">
                <button class="btn btn-outline-danger" type="button" onclick="this.closest('.opcion-row').remove()">
                    <i class="fas fa-trash"></i>
                </button>
            </div>
        `;
        contenedorOpciones.appendChild(nuevoGrupo);
        contadorOpciones++;
    });
});

