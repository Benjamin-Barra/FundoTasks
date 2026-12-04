from django.db import models
from django.core.exceptions import ValidationError
from django.utils import timezone
from usuarios.models import Personal

# Create your models here.

class Tarea(models.Model):
    class TipoTarea(models.TextChoices):
        DIARIA = 'diaria', 'Diaria'
        SEMANAL = 'semanal', 'Semanal'
        MENSUAL = 'mensual', 'Mensual'
    
    nombreTarea = models.CharField(max_length=100)
    descripcion = models.TextField()
    fechaProgramada = models.DateField()
    tipo_tarea_tiempo = models.CharField(max_length=30, choices=TipoTarea.choices, default=TipoTarea.DIARIA)
    
    def __str__(self):
        return f"{self.nombreTarea} - {self.fechaProgramada}"

    
class AsignacionTarea(models.Model):
    class EstadoTarea(models.TextChoices):
        COMPLETADA = 'completada','Completada'
        PENDIENTE = 'pendiente', 'Pendiente'
        CANCELADA = 'cancelada', 'Cancelada'
    
    class Meta:
        unique_together = ('personal', 'tarea')
        
    personal = models.ForeignKey(Personal, on_delete=models.CASCADE)
    tarea = models.ForeignKey(Tarea, on_delete=models.CASCADE)
    fechaAsignacion = models.DateField(default=timezone.localdate)
    fechaCompletada = models.DateTimeField(null=True, blank=True)
    estadoAsignacion = models.CharField(max_length=20, choices=EstadoTarea.choices , default=EstadoTarea.PENDIENTE)
    
    @property
    def completada(self):
        return self.estadoAsignacion == self.EstadoTarea.COMPLETADA
    
    @property
    def cancelada(self):
        return self.estadoAsignacion == self.EstadoTarea.CANCELADA
    
    def puede_completarse(self):
        return (
            self.estadoAsignacion == self.EstadoTarea.PENDIENTE
            and self.tarea.fechaProgramada <= timezone.localdate()
        )

    def completar(self):
        if self.completada:
            raise ValidationError("La tarea ya está completada.")
        if self.cancelada:
            raise ValidationError("La tarea fue cancelada y no se puede completar.")
        if self.tarea.fechaProgramada > timezone.localdate():
            raise ValidationError("Aún no es el día programado de esta tarea.")
        self.estadoAsignacion = self.EstadoTarea.COMPLETADA
        self.fechaCompletada = timezone.now()
        self.save(update_fields=['estadoAsignacion', 'fechaCompletada'])
    
    def cancelar(self):
        if self.completada:
            raise ValidationError("La tarea ya está completada y no se puede cancelar.")
        if self.cancelada:
            raise ValidationError("La tarea ya estaba cancelada.")
        if self.tarea.fechaProgramada < timezone.localdate():
            raise ValidationError("El plazo de la tarea ya terminó, no se puede cancelar.")
        self.estadoAsignacion = self.EstadoTarea.CANCELADA
        self.save(update_fields=['estadoAsignacion'])
        
    def __str__(self):
        return f"{self.tarea} -> {self.personal} ({self.get_estadoAsignacion_display()})"
    
