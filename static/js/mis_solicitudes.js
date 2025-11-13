document.addEventListener('DOMContentLoaded', () => {
    document.querySelectorAll('.ver-detalles').forEach(boton => {
        boton.addEventListener('click', async () => {
            const id = boton.getAttribute('data-id');
            const modalBody = document.getElementById('detalleModalBody');
            modalBody.innerHTML = '<div class="text-center text-muted py-3">Cargando....</div>';

            try {
                const response = await fetch(`/solicitudes/${id}/`);
                const html = await response.text();
                modalBody.innerHTML = html;
            } catch (error) {
                modalBody.innerHTML = '<div class="alert alert-danger">Error al cargar los datos.</div>';
            }
        })
    })
})

document.querySelectorAll('.ver-orden-pago').forEach(btn => {
  btn.addEventListener('click', function() {
      document.getElementById('abrirPDFOrdenPago').href = this.dataset.pdf;
  });
});