// Variables globales
    let proveedoresData = [];
    let currentPage = 1;
    const itemsPerPage = 10;

    // Función para cargar proveedores
    async function cargarProveedores() {
        mostrarLoading(true);
        
        try {
            const response = await fetch('/api/proveedores/');
            if (!response.ok) throw new Error('Error al cargar proveedores');
            
            proveedoresData = await response.json();
            mostrarProveedores();
            actualizarContador();
        } catch (error) {
            mostrarError('Error al cargar los proveedores: ' + error.message);
        } finally {
            mostrarLoading(false);
        }
    }

    // Función para mostrar proveedores en la tabla
    function mostrarProveedores(page = 1) {
        currentPage = page;
        const tbody = document.querySelector('#tabla-body');
        tbody.innerHTML = '';

        const filteredData = filtrarDatos();
        const paginatedData = paginarDatos(filteredData, page);

        if (paginatedData.data.length === 0) {
            tbody.innerHTML = `
                <tr>
                    <td colspan="9" class="text-center py-4">
                        <i class="bi bi-inbox fs-1 text-muted d-block mb-2"></i>
                        No se encontraron proveedores
                    </td>
                </tr>
            `;
            generarPaginacion(filteredData.length, page);
            return;
        }

        paginatedData.data.forEach(p => {
            const row = document.createElement('tr');
            row.innerHTML = `
                <td>${p.proveedor_id}</td>
                <td>
                    <div class="fw-semibold">${p.nombre || 'N/A'}</div>
                    ${p.email ? `<small class="text-muted">${p.email}</small>` : ''}
                </td>
                <td>${p.nombre_comercial || 'N/A'}</td>
                <td>
                    <span class="badge bg-light text-dark font-monospace">${p.rfc || 'N/A'}</span>
                </td>
                <td>
                    <span class="badge ${p.tipo === 'FISICA' ? 'bg-info' : 'bg-warning'}">
                        ${p.tipo === 'FISICA' ? 'Persona Física' : 'Persona Moral'}
                    </span>
                </td>
                <td>${p.telefono || 'N/A'}</td>
                <td>
                    <span class="badge ${p.activo ? 'bg-success' : 'bg-danger'}">
                        ${p.activo ? 'Activo' : 'Inactivo'}
                    </span>
                </td>
                <td>${formatearFecha(p.fecha_alta)}</td>
                <td>
                    <div class="btn-group btn-group-sm">
                        <button class="btn btn-outline-primary" onclick="editarProveedor(${p.proveedor_id})" 
                                title="Editar">
                            <i class="bi bi-pencil"></i>
                        </button>
                        <button class="btn btn-outline-info" onclick="verDetalles(${p.proveedor_id})" 
                                title="Ver detalles">
                            <i class="bi bi-eye"></i>
                        </button>
                        <button class="btn ${p.activo ? 'btn-outline-warning' : 'btn-outline-success'}" 
                                onclick="cambiarEstado(${p.proveedor_id}, ${!p.activo})"
                                title="${p.activo ? 'Desactivar' : 'Activar'}">
                            <i class="bi ${p.activo ? 'bi-pause' : 'bi-play'}"></i>
                        </button>
                    </div>
                </td>
            `;
            tbody.appendChild(row);
        });

        generarPaginacion(filteredData.length, page);
    }

    // Funciones de utilidad
    function formatearFecha(fechaString) {
        if (!fechaString) return 'N/A';
        const fecha = new Date(fechaString);
        return fecha.toLocaleDateString('es-MX');
    }

    function mostrarLoading(mostrar) {
        const spinner = document.getElementById('loadingSpinner');
        const tabla = document.querySelector('.table-responsive');
        
        if (mostrar) {
            spinner.classList.remove('d-none');
            tabla.classList.add('d-none');
        } else {
            spinner.classList.add('d-none');
            tabla.classList.remove('d-none');
        }
    }

    function mostrarError(mensaje) {
        alert(mensaje);
    }

    function actualizarContador() {
        const contador = document.getElementById('contadorProveedores');
        const total = proveedoresData.length;
        contador.textContent = `${total} proveedor${total !== 1 ? 'es' : ''}`;
    }

    // Funciones de filtrado
    function filtrarDatos() {
        const searchTerm = document.getElementById('searchInput').value.toLowerCase();
        const tipoFilter = document.getElementById('tipoFilter').value;
        const estadoFilter = document.getElementById('estadoFilter').value;

        return proveedoresData.filter(p => {
            const matchesSearch = !searchTerm || 
                (p.nombre && p.nombre.toLowerCase().includes(searchTerm)) ||
                (p.nombre_comercial && p.nombre_comercial.toLowerCase().includes(searchTerm)) ||
                (p.rfc && p.rfc.toLowerCase().includes(searchTerm));

            const matchesTipo = !tipoFilter || p.tipo === tipoFilter;
            const matchesEstado = estadoFilter === '' || p.activo === (estadoFilter === 'true');

            return matchesSearch && matchesTipo && matchesEstado;
        });
    }

    function filtrarTabla() {
        mostrarProveedores(1);
    }

    function limpiarFiltros() {
        document.getElementById('searchInput').value = '';
        document.getElementById('tipoFilter').value = '';
        document.getElementById('estadoFilter').value = '';
        filtrarTabla();
    }

    // Funciones de paginación
    function paginarDatos(data, page) {
        const start = (page - 1) * itemsPerPage;
        const end = start + itemsPerPage;
        return {
            data: data.slice(start, end),
            totalPages: Math.ceil(data.length / itemsPerPage)
        };
    }

    function generarPaginacion(totalItems, currentPage) {
        const totalPages = Math.ceil(totalItems / itemsPerPage);
        const pagination = document.getElementById('pagination');
        
        if (totalPages <= 1) {
            pagination.innerHTML = '';
            return;
        }

        let html = '';
        
        // Botón anterior
        html += `
            <li class="page-item ${currentPage === 1 ? 'disabled' : ''}">
                <a class="page-link" href="#" onclick="cambiarPagina(${currentPage - 1})"><</a>
            </li>
        `;

        // Números de página
        for (let i = 1; i <= totalPages; i++) {
            if (i === 1 || i === totalPages || (i >= currentPage - 2 && i <= currentPage + 2)) {
                html += `
                    <li class="page-item ${i === currentPage ? 'active' : ''}">
                        <a class="page-link" href="#" onclick="cambiarPagina(${i})">${i}</a>
                    </li>
                `;
            } else if (i === currentPage - 3 || i === currentPage + 3) {
                html += '<li class="page-item disabled"><span class="page-link">...</span></li>';
            }
        }

        // Botón siguiente
        html += `
            <li class="page-item ${currentPage === totalPages ? 'disabled' : ''}">
                <a class="page-link" href="#" onclick="cambiarPagina(${currentPage + 1})">></a>
            </li>
        `;

        pagination.innerHTML = html;
    }

    function cambiarPagina(page) {
        mostrarProveedores(page);
    }

    function abrirModalCrear() {
        alert('Funcionalidad de crear proveedor - Implementar según tu backend');
    }

    function editarProveedor(id) {
        alert(`Editar proveedor ID: ${id} - Implementar según tu backend`);
    }

    function verDetalles(id) {
        alert(`Ver detalles proveedor ID: ${id} - Implementar según tu backend`);
    }

    async function cambiarEstado(id, nuevoEstado) {
        if (!confirm(`¿Estás seguro de que quieres ${nuevoEstado ? 'activar' : 'desactivar'} este proveedor?`)) {
            return;
        }

        try {
            const response = await fetch(`/api/proveedores/${id}/`, {
                method: 'PATCH',
                headers: {
                    'Content-Type': 'application/json',
                },
                body: JSON.stringify({ activo: nuevoEstado })
            });

            if (response.ok) {
                cargarProveedores(); 
            } else {
                throw new Error('Error al cambiar estado');
            }
        } catch (error) {
            mostrarError('Error al cambiar el estado: ' + error.message);
        }
    }

    document.addEventListener('DOMContentLoaded', function() {
        cargarProveedores();
    });