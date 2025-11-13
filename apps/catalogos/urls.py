from django.urls import path
from .views import *
from django.conf import settings
from django.conf.urls.static import static

urlpatterns = [
    #Endpints
    path('api/proveedores/', ver_proveedores),

    #Vistas
    path('proveedores/', temp_proveedores, name='proveedores'),
    path('solicitud/', solicitud_proveedor, name='solicitud_proveedor'),
    path('solicitudes/', ver_solicitudes, name='ver_solicitudes'),
    path('mis_solicitudes/', mis_solicitudes, name='mis_solicitudes'),
    path('solicitudes/<int:pk>/', detalles_solicitud, name='detalle_solicitud'),
    path('solicitud/<int:solicitud_id>/pdf/', generar_pdf_solicitud, name='generar_pdf_solicitud'),

    #Formulario
    path('nuevo/<str:tipo>/', formulario_alta, name='ir_formulario'),

    #Formulario guardar
    path('guardar/', guardar_formulario, name='guardar_formulario'),
]

if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)