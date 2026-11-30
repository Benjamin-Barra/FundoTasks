from django.db import models
from django.core.exceptions import ValidationError
from django.utils import timezone
from usuarios.models import Personal

# Create your models here.

class Tarea(models.Model):
    
    nombreTarea = models.CharField(max_length=100)
    descripcion = models.TextField()
    fechaProgramada = models.DateField()
    
    def __str__(self):
        return f"{self.nombreTarea} - {self.fechaProgramada}"

    
class AsignacionTarea(models.Model):
    class EstadoTarea(models.TextChoices):
        COMPLETADA = 'completada','Completada'
        PENDIENTE = 'pendiente', 'Pendiente'
    
    class Meta:
        unique_together = ('personal', 'tarea')
        
    personal = models.ForeignKey(Personal, on_delete=models.CASCADE)
    tarea = models.ForeignKey(Tarea, on_delete=models.CASCADE)
    fechaAsignacion = models.DateField(default=timezone.localdate)
    fechaCompletada = models.DateTimeField(null=True, blank=True)
    estadoAsignacion = models.CharField(max_length=20, choices=EstadoTarea.choices , default=EstadoTarea.PENDIENTE)
    
    def puede_completarse(self):
        return (
            self.estadoAsignacion == self.EstadoTarea.PENDIENTE
            and self.tarea.fechaProgramada <= timezone.localdate()
        )

    def completar(self):
        if self.estadoAsignacion == self.EstadoTarea.COMPLETADA:
            raise ValidationError("La tarea ya está completada.")
        if self.tarea.fechaProgramada > timezone.localdate():
            raise ValidationError("Solo se puede completar el día programado.")
        self.estadoAsignacion = self.EstadoTarea.COMPLETADA
        self.fechaCompletada = timezone.now()
        self.save(update_fields=['estadoAsignacion', 'fechaCompletada'])
    
    def __str__(self):
        return f"{self.tarea} -> {self.personal} ({self.get_estadoAsignacion_display()})"
    
