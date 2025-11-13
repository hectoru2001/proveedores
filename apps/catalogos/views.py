from rest_framework.decorators import api_view
from rest_framework.response import Response
from utils.sybase import ejecuta_query
from .serializers import ProveedorSerializer
from django.shortcuts import render, redirect, get_object_or_404
from .models import SolicitudAlta, DocumentosSolicitud, OrdenesPago
from .forms import SolicitudAltaForm
from django.template.loader import render_to_string
from django.http import HttpResponse
from reportlab.lib.pagesizes import A4
from reportlab.lib.units import cm, mm
from reportlab.lib.utils import ImageReader
from reportlab.pdfgen import canvas
from reportlab.lib.pagesizes import letter
from reportlab.lib import colors
from io import BytesIO
from django.core.files.base import ContentFile
from datetime import datetime
from django.conf import settings
from django.contrib import messages
import os



# API listado de proveedores
@api_view(['GET'])
def ver_proveedores(request):
    
    query = "SELECT TOP 50 * FROM rm_cat_proveedores ORDER BY proveedor_id desc"

    params = []
    resultados = ejecuta_query(query, params)
    serializer = ProveedorSerializer(resultados, many=True)
    return Response(serializer.data)

# Vista en template de proveedores
def temp_proveedores(request):
    return render(request, 'gestion/lista_proveedores.html')

def ver_solicitudes(request):

    solicitudes = SolicitudAlta.objects.all().order_by('-fecha_solicitud')
    return render(request, 'gestion/lista_solicitudes.html', {'solicitudes': solicitudes})

def mis_solicitudes(request):
    solicitudes = SolicitudAlta.objects.filter(usuario=request.user).order_by('-fecha_solicitud')
    return render(request, 'gestion/mis_solicitudes.html', {'solicitudes': solicitudes})

def detalles_solicitud(request, pk):
    solicitud = get_object_or_404(SolicitudAlta, pk=pk)
    archivos = solicitud.documentos.all()
    html = render_to_string('gestion/modal/detalle_solicitudes.html', {
        'solicitud': solicitud,
        'archivos': archivos,
        })
    return HttpResponse(html)

def generar_pdf_solicitud(request, solicitud_id):
    solicitud = get_object_or_404(SolicitudAlta, id=solicitud_id)
    documentos = solicitud.documentos.all()

    # Respuesta HTTP como PDF
    response = HttpResponse(content_type='application/pdf')
    response['Content-Disposition'] = f'filename="Solicitud_{solicitud.nombre_persona}.pdf"'

    # Crear canvas
    c = canvas.Canvas(response, pagesize=A4)
    width, height = A4
    margin = 2*cm
    y = height - margin

    # Título
    c.setFont("Helvetica-Bold", 16)
    c.drawString(margin, y, f"Solicitud de Alta: {solicitud.nombre_persona}")
    y -= 1*cm

    # Datos Generales
    c.setFont("Helvetica-Bold", 12)
    c.drawString(margin, y, "Datos Generales")
    y -= 0.7*cm
    c.setFont("Helvetica", 10)
    datos_generales = [
        f"Nombre Comercial: {solicitud.nombre_comercial}",
        f"Tipo Solicitud: {solicitud.get_tipo_solicitud_display()}",
        f"Tipo Empresa: {solicitud.get_tipo_empresa_display()}",
        f"RFC Contribuyente: {solicitud.rfc_contribuyente}",
        f"Tipo Contribuyente: {solicitud.get_tipo_contribuyente_display()}",
        f"Fecha Solicitud: {solicitud.fecha_solicitud.strftime('%d/%m/%Y %H:%M')}",
    ]
    for item in datos_generales:
        c.drawString(margin+0.5*cm, y, item)
        y -= 0.6*cm

    # Domicilio Fiscal
    c.setFont("Helvetica-Bold", 12)
    c.drawString(margin, y, "Domicilio Fiscal")
    y -= 0.7*cm
    c.setFont("Helvetica", 10)
    domicilio_fiscal = [
        f"{solicitud.calle_fiscal} {solicitud.num_ext_fiscal} {('Int ' + solicitud.num_int_fiscal) if solicitud.num_int_fiscal else ''}",
        f"Colonia: {solicitud.colonia_fiscal}",
        f"CP: {solicitud.codigo_postal_fiscal}",
        f"Municipio: {solicitud.municipio_fiscal}",
        f"Entidad: {solicitud.entidad_federativa_fiscal}",
        f"Teléfono: {solicitud.telefono_fiscal}",
    ]
    for item in domicilio_fiscal:
        c.drawString(margin+0.5*cm, y, item)
        y -= 0.5*cm



    # Finalizar PDF
    c.showPage()
    c.save()
    return response

def solicitud_proveedor(request):
    return render(request, 'requisitos_nuevo.html')

def formulario_alta(request, tipo=None):
    initial_data = {}
    
    if tipo in ['FISICA', 'MORAL']:
        initial_data['tipo_contribuyente'] = tipo
    form = SolicitudAltaForm(initial=initial_data)


    return render(request, 'formularios/formulario_alta.html', {'formulario': form, 'tipo': tipo})

# Vista para procesar y guardar el formulario
def guardar_formulario(request):
    if request.method == 'POST':
        form = SolicitudAltaForm(request.POST)
        if form.is_valid():
            solicitud = form.save()
            solicitud.usuario = request.user
            solicitud.save()
            subir_archivos(solicitud, request.FILES)
            generar_orden_pago(solicitud)
            messages.success(request, "Su solicitud ha sido registrada con éxito.")
            return redirect('mis_solicitudes')
        else:
            for errores in form.errors:
                print(f"Este campo es inválido: {errores}")

            return render(request, 'formularios/formulario_alta.html', {'formulario': form})
    return redirect('formulario_alta')

def subir_archivos(solicitud, archivos):
    # Recibimos la instancia y guardamos en el modelo los archivos
    for campo, archivo in archivos.items():
        try:
            if archivo:

                DocumentosSolicitud.objects.create(
                    solicitud=solicitud,
                    tipo_contribuyente=solicitud.tipo_contribuyente,
                    tipo_documento=campo,
                    archivo=archivo
                )
                print(f"Archivo guardado con éxito '{campo}' ")
            else:
                print(f"No se encontraró el archivo '{campo}' ")
        except Exception as e:
                print(f"Error al guardar el archivo '{campo}': {e}")

def generar_orden_pago(instancia, regenerada=False):
    buffer = BytesIO()
    c = canvas.Canvas(buffer, pagesize=letter)
    
    # Configuración de márgenes y posiciones
    width, height = letter
    left_margin = 20 * mm
    top_margin = height - 30 * mm

    # ========== AGREGAR LOGO ==========
    try:
        # Ruta del logo - ajusta según donde tengas tu logo
        logo_path = os.path.join(settings.BASE_DIR, 'static', 'img', 'logo_orden.jpg')
        # Alternativas si no encuentras el logo en la primera ubicación
        if not os.path.exists(logo_path):
            logo_path = os.path.join(settings.BASE_DIR, 'static', 'img', 'logo.png')
        
        if os.path.exists(logo_path):
            # Cargar y dibujar el logo
            logo = ImageReader(logo_path)
            
            # Tamaño del logo (ajustar según necesites)
            logo_width = 40 * mm
            logo_height = 25 * mm
            
            # Posición: esquina superior derecha
            logo_x = width - left_margin - logo_width  # Derecha con margen
            logo_y = height - 40 * mm  # Parte superior
            
            # Dibujar el logo
            c.drawImage(logo_path, logo_x, logo_y, 
                       width=logo_width, height=logo_height,
                       preserveAspectRatio=True, mask='auto')
            
            print("Logo agregado correctamente")
        else:
            print(f"Logo no encontrado en: {logo_path}")
            # Puedes crear un rectángulo placeholder si quieres
            c.setFillColor(colors.lightgrey)
            c.rect(width - 70 * mm, height - 35 * mm, 50 * mm, 20 * mm, fill=1)
            c.setFillColor(colors.black)
            c.setFont("Helvetica", 8)
            c.drawString(width - 65 * mm, height - 25 * mm, "LOGO")
            
    except Exception as e:
        print(f"Error al cargar el logo: {e}")
        # Continuar sin logo si hay error
    
    # Datos dinámicos
    nombre = instancia.nombre_persona or "NOMBRE DEL PROVEEDOR"
    rfc = instancia.rfc_contribuyente or "RFC"
    domicilio = f"{instancia.calle_fiscal or ''} {instancia.colonia_fiscal or ''}".strip()
    
    # Fecha actual
    fecha_actual = datetime.now()
    dia = fecha_actual.day
    mes = fecha_actual.strftime("%B").upper()  # Mes en español
    año = fecha_actual.year
    
    # CONCEPTOS Y CUENTAS (según tu Excel)
    conceptos = [
        {
            'descripcion': '1.7 PAGO POR DERECHO DE INSCRIPCION AL PADRON DE PROVEEDORES',
            'cuenta': '010000010000044120',
            'importe': '2828.5'
        },
        {
            'descripcion': '1.8 PAGO POR DERECHO DE REVALIDACION AL PADRON DE PROVEEDORES',
            'cuenta': '010000010000044119',
            'importe': 'xxxxxxxxxx'
        },
        {
            'descripcion': '1.9 PAGO UNICO',
            'cuenta': '010000010000044124',
            'importe': 'xxxxxxxxxx'
        },
        {
            'descripcion': '1.10 PAGO POR VALIDACION DE REGISTRO EN EL PADRON DE CONTRATISTAS',
            'cuenta': '010000010000044129',
            'importe': 'xxxxxxxxxx'
        }
    ]

    # ENCABEZADO (Réplica exacta del Excel)
    y_position = top_margin
    
    # CONTRALORIA MUNICIPAL
    c.setFont("Helvetica-Bold", 14)
    c.drawString(left_margin, y_position, "CONTRALORIA MUNICIPAL")
    y_position -= 10 * mm
    
    # Espacio
    y_position -= 5 * mm
    
    # Título principal
    c.setFont("Helvetica-Bold", 12)
    c.drawString(left_margin, y_position, "Orden de Pago para el Registro de Proveedores")
    y_position -= 15 * mm
    
    # Lugar y fecha (alineado a la derecha)
    c.setFont("Helvetica", 10)
    fecha_texto = f"CD. JUAREZ CHIHUAHUA, A {dia} DE {mes} DE {año}"
    fecha_width = c.stringWidth(fecha_texto, "Helvetica", 10)
    c.drawString(width - left_margin - fecha_width, y_position, fecha_texto)
    y_position -= 15 * mm
    
    # A NOMBRE DE:
    c.setFont("Helvetica-Bold", 10)
    c.drawString(left_margin, y_position, "A NOMBRE DE:")
    y_position -= 8 * mm
    
    # Nombre del proveedor
    c.setFont("Helvetica", 10)
    c.drawString(left_margin + 5 * mm, y_position, nombre)
    y_position -= 10 * mm
    
    # DOMICILIO
    c.setFont("Helvetica-Bold", 10)
    c.drawString(left_margin, y_position, "DOMICILIO")
    y_position -= 8 * mm
    
    # Dirección específica
    c.setFont("Helvetica", 10)
    c.drawString(left_margin + 5 * mm, y_position, f"DIRECCION: {domicilio}")
    y_position -= 8 * mm
    
    # RFC (alineado a la derecha)
    rfc_text = f"R.F.C: {rfc}"
    rfc_width = c.stringWidth(rfc_text, "Helvetica", 10)
    c.drawString(width - left_margin - rfc_width, y_position, rfc_text)
    y_position -= 15 * mm
    
    # ENCABEZADO DE TABLA DE CONCEPTOS
    c.setFont("Helvetica-Bold", 10)
    c.drawString(left_margin, y_position, "CONCEPTO")
    c.drawString(width - 100 * mm, y_position, "CUENTA")
    c.drawString(width - 60 * mm, y_position, "IMPORTE")
    y_position -= 8 * mm
    
    # Línea separadora
    c.line(left_margin, y_position, width - left_margin, y_position)
    y_position -= 5 * mm
    
    # CONCEPTOS DE PAGO
    c.setFont("Helvetica", 9)
    for concepto in conceptos:
        # Concepto (con salto de línea si es muy largo)
        lines = []
        current_line = ""
        words = concepto['descripcion'].split()
        
        for word in words:
            test_line = f"{current_line} {word}".strip()
            if c.stringWidth(test_line, "Helvetica", 9) < 250:  # Ancho máximo para concepto
                current_line = test_line
            else:
                lines.append(current_line)
                current_line = word
        if current_line:
            lines.append(current_line)
        
        # Dibujar líneas del concepto
        for i, line in enumerate(lines):
            c.drawString(left_margin, y_position - (i * 4 * mm), line)
        
        # Cuenta bancaria
        c.drawString(width - 100 * mm, y_position, concepto['cuenta'])
        
        # Importe
        importe_x = width - 60 * mm
        c.drawString(importe_x, y_position, concepto['importe'])
        
        # Ajustar posición Y para el siguiente concepto
        y_position -= max(10 * mm, len(lines) * 4 * mm + 5 * mm)
    
    # FIRMAS (si necesitas espacio para firmas)
    y_position -= 20 * mm
    
    
    # Pie de página
    c.setFont("Helvetica", 8)
    c.drawString(left_margin, 20 * mm, f"Generado el: {fecha_actual.strftime('%d/%m/%Y %H:%M')}")
    
    c.showPage()
    c.save()

    pdf_bytes = buffer.getvalue()
    buffer.close()

    archivo_pdf = ContentFile(pdf_bytes, f"orden_pago_{instancia.id}_{fecha_actual.strftime('%Y%m%d_%H%M%S')}.pdf")
    
    OrdenesPago.objects.create(
        solicitud=instancia,
        archivo=archivo_pdf,
        regenerada=regenerada
    )

    print("Orden de pago generada y guardada en historial.")
    return pdf_bytes