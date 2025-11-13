from django import forms
from .models import SolicitudAlta
from django.core.exceptions import ValidationError
import re


class FormControlMixin:
    """Agrega automáticamente la clase Bootstrap 'form-control' a los inputs."""
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        for field_name, field in self.fields.items():
            if not isinstance(field.widget, (forms.CheckboxInput, forms.RadioSelect)):
                css_class = field.widget.attrs.get("class", "")
                if "form-control" not in css_class:
                    field.widget.attrs["class"] = (css_class + " form-control").strip()


class SolicitudAltaForm(FormControlMixin, forms.ModelForm):
    class Meta:
        model = SolicitudAlta
        fields = '__all__'
        exclude = ('estatus',)
        widgets = {
            'fecha_solicitud': forms.DateTimeInput(attrs={'type': 'datetime-local', 'class': 'form-control'}),
            'fecha_inicio_operaciones': forms.DateInput(attrs={'type': 'date', 'class': 'form-control'}),
            'actividades_principales': forms.Textarea(attrs={'rows': 4, 'class': 'form-control'}),
            'tipo_contribuyente': forms.Select(attrs={'class':'form-control', 'readonly':'readonly', 'style':'pointer-events: none; background-color: #e9ecef;'})
        }

    # --- Validaciones específicas de campos individuales ---

    def clean_rfc_contribuyente(self):
        rfc = self.cleaned_data.get('rfc_contribuyente', '').strip().upper()
        if not rfc:
            raise ValidationError("El RFC del contribuyente es obligatorio.")

        pattern = r'^[A-ZÑ&]{3,4}\d{6}[A-Z0-9]{3}$'
        if not re.match(pattern, rfc):
            raise ValidationError("El RFC del contribuyente no tiene un formato válido.")

        return rfc

    def clean_rfc_representante(self):
        rfc = self.cleaned_data.get('rfc_representante', '').strip().upper()
        if not rfc:
            raise ValidationError("El RFC del representante es obligatorio.")

        pattern = r'^[A-ZÑ&]{3,4}\d{6}[A-Z0-9]{3}$'
        if not re.match(pattern, rfc):
            raise ValidationError("El RFC del representante no tiene un formato válido.")
        return rfc

    def clean_clabe_interbancaria(self):
        clabe = self.cleaned_data.get('clabe_interbancaria', '').strip()
        if not clabe.isdigit() or len(clabe) != 18:
            raise ValidationError("La CLABE interbancaria debe tener exactamente 18 dígitos numéricos.")
        return clabe

    def clean_cuatro_digitos_banco(self):
        digitos = self.cleaned_data.get('cuatro_digitos_banco', '').strip()
        if not digitos.isdigit() or len(digitos) != 4:
            raise ValidationError("Debe ingresar exactamente 4 dígitos del banco.")
        return digitos

    def _validar_telefono(self, telefono, campo):
        telefono = telefono.strip()
        if not re.match(r'^[0-9+\-\s()]+$', telefono):
            raise ValidationError(f"El teléfono {campo} solo puede contener números, espacios, paréntesis, guiones o el signo +.")
        return telefono

    def clean_telefono_fiscal(self):
        return self._validar_telefono(self.cleaned_data.get('telefono_fiscal', ''), "fiscal")

    def clean_telefono_notifi(self):
        return self._validar_telefono(self.cleaned_data.get('telefono_notifi', ''), "de notificación")

    def clean_telefono_representante(self):
        return self._validar_telefono(self.cleaned_data.get('telefono_representante', ''), "del representante")

    # --- Validaciones combinadas ---
    def clean(self):
        cleaned_data = super().clean()
        tipo_contribuyente = cleaned_data.get('tipo_contribuyente')
        rfc = cleaned_data.get('rfc_contribuyente')

        # Si no hay RFC o tipo, no intentamos validar longitud
        if not rfc or not tipo_contribuyente:
            return cleaned_data

        # Validación de longitud según tipo de contribuyente
        if tipo_contribuyente == 'FISICA' and len(rfc) != 13:
            self.add_error('rfc_contribuyente', "El RFC de persona física debe tener 13 caracteres.")
        elif tipo_contribuyente == 'MORAL' and len(rfc) != 12:
            self.add_error('rfc_contribuyente', "El RFC de persona moral debe tener 12 caracteres.")

        return cleaned_data

