import os
from django.utils.timezone import now

def formato_nombres(instancia, archivo):
    ext = archivo.split('.')[-1]
    tipo = getattr(instancia, 'tipo_documento', 'doc')
    fecha = now().strftime('%Y-%m-%d')
    id = instancia.solicitud.id if instancia.solicitud else '0'
    nombre = f"{tipo}_{fecha}_{id}.{ext}"

    return os.path.join('solicitudes', tipo, nombre)