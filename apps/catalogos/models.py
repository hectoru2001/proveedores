from django.db import models
from .utils import formato_nombres
from django.core.validators import RegexValidator, MinLengthValidator, MaxLengthValidator

TIPO_SOLI = [
    ('ALTA', 'Alta'),
    ('RENOVACION', 'Renovación'),
]
TIPO_EMP = [
    ('MICRO', 'Micro'),
    ('PEQUENA', 'Pequeña'),
    ('MEDIANA', 'Mediana'),
]
TIPO_CONTRI = [
    ('MORAL', 'Moral'),
    ('FISICA', 'Física'),
]
GIRO_PROVE = [
    ('1', 'Artículos de Oficina'),
    ('2', 'Área de Salud'),
    ('3', 'Ferretería, Refacciones y/o Combustibles'),
    ('4', 'Artículos Computacionales'),
    ('5', 'Otros'),
]
ESTATUS = [
    (0, 0),
    (1, 1),
    (2, 2)
]

class SolicitudAlta(models.Model):
    # Validadores
    rfc_validador = RegexValidator(
    regex=r'^[A-ZÑ&]{3,4}\d{6}[A-Z0-9]{3}$',
    message='RFC inválido. Debe tener el formato correcto (ej. ABCD010203XYZ).'
)


    # --- Generales ---
    fecha_solicitud = models.DateTimeField(auto_now_add=True)
    tipo_solicitud = models.CharField(max_length=10, choices=TIPO_SOLI)
    nombre_persona = models.CharField(max_length=100)
    nombre_comercial = models.CharField(max_length=100)
    tipo_empresa = models.CharField(max_length=10, choices=TIPO_EMP)
    nombre_camara = models.CharField(max_length=100)
    numero_camara = models.CharField(max_length=15)
    rfc_contribuyente = models.CharField(max_length=13, unique=True, validators=[rfc_validador])
    tipo_contribuyente = models.CharField(max_length=7, choices=TIPO_CONTRI)
    numero_licencia_municipal = models.CharField(max_length=20)
    fecha_inicio_operaciones = models.DateField()

    # --- Domicilio Fiscal ---
    calle_fiscal = models.CharField(max_length=100)
    num_ext_fiscal = models.CharField(max_length=10)
    num_int_fiscal = models.CharField(max_length=10, blank=True, null=True)
    colonia_fiscal = models.CharField(max_length=100)
    codigo_postal_fiscal = models.CharField(max_length=5, validators=[MinLengthValidator(5)])
    municipio_fiscal = models.CharField(max_length=100)
    entidad_federativa_fiscal = models.CharField(max_length=100)
    telefono_fiscal = models.CharField(max_length=20)
    fax_fiscal = models.CharField(max_length=20, blank=True, null=True)

    # --- Domicilio de Notificación ---
    calle_notifi = models.CharField(max_length=100)
    num_ext_notifi = models.CharField(max_length=10)
    num_int_notifi = models.CharField(max_length=10, blank=True, null=True)
    colonia_notifi = models.CharField(max_length=100)
    codigo_postal_notifi = models.CharField(max_length=5, validators=[MinLengthValidator(5)])
    municipio_notifi = models.CharField(max_length=100)
    entidad_federativa_notifi = models.CharField(max_length=100)
    telefono_notifi = models.CharField(max_length=20)
    fax_notifi = models.CharField(max_length=20, blank=True, null=True)

    # --- Contacto y web ---
    direccion_correo = models.EmailField(max_length=100)
    pagina_web = models.URLField(max_length=100, blank=True, null=True)

    # --- Bancarios ---
    nombre_banco = models.CharField(max_length=100)
    numero_cuenta = models.CharField(max_length=20)
    clabe_interbancaria = models.CharField(max_length=18, validators=[MinLengthValidator(18)])
    cuatro_digitos_banco = models.CharField(max_length=4, validators=[MinLengthValidator(4)])
    referencia_bancaria = models.CharField(max_length=50, blank=True, null=True)

    # --- Actividades ---
    actividades_principales = models.TextField()
    giro_del_proveedor = models.CharField(max_length=1, choices=GIRO_PROVE)
    campo_otro = models.CharField(max_length=50, blank=True, null=True)
    subcontrata = models.BooleanField()

    # --- Representante legal ---
    apellido_paterno_representante = models.CharField(max_length=50)
    apellido_materno_representante = models.CharField(max_length=50, blank=True, null=True)
    nombre_representante = models.CharField(max_length=100)
    rfc_representante = models.CharField(max_length=13, unique=True, validators=[rfc_validador])
    telefono_representante = models.CharField(max_length=20)
    correo_representante = models.EmailField(max_length=100)

    fecha_actualizacion = models.DateTimeField(auto_now=True)
    estatus = models.IntegerField(choices=ESTATUS, default=0)

    usuario = models.ForeignKey('auth.User', on_delete=models.SET_NULL, null=True, blank=True)
    def __str__(self):
        return f"{self.nombre_persona} ({self.rfc_contribuyente})"


class DocumentosSolicitud(models.Model):
    solicitud = models.ForeignKey(SolicitudAlta, on_delete=models.CASCADE, related_name='documentos')
    tipo_contribuyente = models.CharField(max_length=7, choices=TIPO_CONTRI)
    tipo_documento = models.CharField(max_length=100)
    archivo = models.FileField(upload_to=formato_nombres)
    fecha_subida = models.DateTimeField(auto_now_add=True)

    def formato_nombre(self):
        return self.tipo_documento.replace("_", " ").capitalize()
    
class OrdenesPago(models.Model):
    solicitud = models.ForeignKey("SolicitudAlta", on_delete=models.CASCADE, related_name='ordenes_pago')
    archivo = models.FileField(upload_to="ordenes_pago/", null=True, blank=True)
    fecha_creacion = models.DateTimeField(auto_now_add=True)
    regenerada = models.BooleanField(default=False)

    def __str__(self):
        return f"Orden de pago {self.id} - {self.solicitud.nombre_persona}"