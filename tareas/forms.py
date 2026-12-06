from django import forms
from .models import Tarea, AsignacionTarea


from usuarios.forms import ESTILO
from usuarios.models import Personal


class CrearTareaForm(forms.ModelForm):
    class Meta:
        model = Tarea
        fields = ['nombreTarea', 'descripcion', 'tipo_tarea_tiempo', 'momentoTurno', 'fecha_inicio']
        labels = {
            'nombreTarea': 'Nombre de la tarea',
            'descripcion': 'Descripción',
            'tipo_tarea_tiempo': 'Frecuencia',
            'momentoTurno': 'Momento del turno',
            'fecha_inicio': 'Comienza el',
        }
        help_texts = {
            'fecha_inicio': 'Diaria: todos los días desde esta fecha. Semanal: se repite el mismo día de la semana. Mensual: se repite el mismo día del mes.',
        }
        widgets = {
            'nombreTarea': forms.TextInput(attrs={'placeholder': 'Ingrese el nombre de la tarea'}),
            'descripcion': forms.Textarea(attrs={'rows': 4, 'placeholder': 'Ingrese la descripción de la tarea'}),
            'fecha_inicio': forms.DateInput(attrs={'type': 'date'}),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        for campo in self.fields.values():
            campo.widget.attrs['class'] = ESTILO


class AsignarTareaForm(forms.ModelForm):
    class Meta:
        model = AsignacionTarea
        fields = ('personal', 'tarea')

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        for campo in self.fields.values():
            campo.widget.attrs['class'] = ESTILO

        # Solo personal activo
        self.fields['personal'].queryset = Personal.objects.filter(
            estado=Personal.Estado.ACTIVO
        ).order_by('nombre')
        self.fields['personal'].empty_label = 'Seleccione una persona'

        # Solo tareas activas, ordenadas por nombre
        self.fields['tarea'].queryset = Tarea.objects.filter(activa=True).order_by('nombreTarea')
        self.fields['tarea'].empty_label = 'Seleccione una tarea'