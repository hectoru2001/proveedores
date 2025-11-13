document.addEventListener('DOMContentLoaded', () => {
  const checkbox = document.getElementById('igualFiscal');
  if (!checkbox) {
    return;
  }

  checkbox.addEventListener('change', function() {
    const campos = [
      'id_calle', 'id_num_ext', 'id_num_int',
      'id_colonia', 'id_codigo_postal',
      'id_municipio', 'id_entidad_federativa',
      'id_telefono', 'id_fax'
    ];

    // Primero, validar que todos los campos fiscales estén llenos
    const incompletos = campos.filter(campo => {
      const fiscal = document.getElementById(`${campo}_fiscal`);
      return !fiscal || !fiscal.value.trim();
    });

    if (this.checked && incompletos.length > 0) {
      // Mostrar advertencia
      alert('Debes llenar todos los campos del domicilio fiscal antes de copiar al domicilio de notificación.');

      // Marcar los campos vacíos visualmente
      incompletos.forEach(campo => {
        const input = document.getElementById(`${campo}_fiscal`);
        if (input) {
          input.classList.add('border', 'border-danger');
          input.addEventListener('input', () => {
            if (input.value.trim()) input.classList.remove('border', 'border-danger');
          });
        }
      });

      // Cancelar el switch
      this.checked = false;
      return;
    }

    // Si pasa la validación, proceder a copiar o limpiar
    campos.forEach(campo => {
      const fiscal = document.getElementById(`${campo}_fiscal`);
      const notifi = document.getElementById(`${campo}_notifi`);

      if (fiscal && notifi) {
        if (this.checked) {
          notifi.value = fiscal.value;
          notifi.setAttribute('readonly', true);
          notifi.classList.add('bg-light', 'text-muted');
        } else {
          notifi.removeAttribute('readonly');
          notifi.classList.remove('bg-light', 'text-muted');
          notifi.value = '';
        }

        // Sincronización en tiempo real
        fiscal.addEventListener('input', () => {
          if (checkbox.checked) notifi.value = fiscal.value;
        });
      }
    });
  });
});

const datosEjemplo = {
    tipo_solicitud: "ALTA",
    nombre_persona: "Hector Jesus Uribe Medrano",
    nombre_comercial: "Hector SA de CV",
    tipo_empresa: "MICRO",
    nombre_camara: "Municipio",
    numero_camara: "00002214568",
    rfc_contribuyente: "AAAA123456XXG",
    tipo_contribuyente: "FISICA",
    numero_licencia_municipal: "01514014105",
    fecha_inicio_operaciones: "2025-11-10",

    // Domicilio Fiscal
    calle_fiscal: "Sol del encanto",
    num_ext_fiscal: "3927",
    num_int_fiscal: "x",
    colonia_fiscal: "Praderas del Sol",
    codigo_postal_fiscal: "32576",
    municipio_fiscal: "Juárez",
    entidad_federativa_fiscal: "Chihuahua",
    telefono_fiscal: "6561109207",
    fax_fiscal: "x",

    // Domicilio Notificación
    calle_notifi: "Sol del encanto",
    num_ext_notifi: "3927",
    num_int_notifi: "x",
    colonia_notifi: "Praderas del Sol",
    codigo_postal_notifi: "32576",
    municipio_notifi: "Juárez",
    entidad_federativa_notifi: "Chihuahua",
    telefono_notifi: "6561109207",
    fax_notifi: "x",

    direccion_correo: "eletoruribe@gmail.com",
    pagina_web: "https://www.facebook.com",

    nombre_banco: "1111111111111111",
    numero_cuenta: "1111111111111111",
    clabe_interbancaria: "111111111111111111",
    cuatro_digitos_banco: "1111",
    referencia_bancaria: "Referencia prueba",

    actividades_principales: "Vender drogas",
    giro_del_proveedor: "1",
    campo_otro: "",
    subcontrata: true,

    apellido_paterno_representante: "Uribe",
    apellido_materno_representante: "Medrano",
    nombre_representante: "Hector Jesus",
    rfc_representante: "ZXXX123456XXG",
    telefono_representante: "6561109207",
    correo_representante: "eletoruribe@gamil.com"
};


document.getElementById("llenarAuto").addEventListener("click", function () {
    Object.entries(datosEjemplo).forEach(([campo, valor]) => {
        const input = document.querySelector(`[name="${campo}"]`);
        if (input) {
            if (input.type === "checkbox") {
                input.checked = Boolean(valor);
            } else {
                input.value = valor;
            }
        }
    });
});