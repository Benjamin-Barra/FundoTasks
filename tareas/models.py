import calendar
from django.db import models
from django.core.exceptions import ValidationError
from django.utils import timezone
from usuarios.models import Personal


class Tarea(models.Model):
    class TipoTarea(models.TextChoices):
        DIARIA = 'diaria', 'Diaria'
        SEMANAL = 'semanal', 'Semanal'
        MENSUAL = 'mensual', 'Mensual'

    class MomentoTurno(models.TextChoices):
        INICIO_TURNO = 'inicio', 'Inicio del turno'
        DURANTE_TURNO = 'durante', 'Durante el turno'
        FIN_TURNO = 'fin', 'Fin del turno'

    nombreTarea = models.CharField(max_length=100)
    descripcion = models.TextField()
    momentoTurno = models.CharField(max_length=20, choices=MomentoTurno.choices, default=MomentoTurno.INICIO_TURNO)
    tipo_tarea_tiempo = models.CharField(max_length=30, choices=TipoTarea.choices, default=TipoTarea.DIARIA)
    fecha_inicio = models.DateField()
    activa = models.BooleanField(default=True)

    def ocurre_en(self, fecha):
        if not self.activa or fecha < self.fecha_inicio:
            return False
        if self.tipo_tarea_tiempo == self.TipoTarea.DIARIA:
            return True
        if self.tipo_tarea_tiempo == self.TipoTarea.SEMANAL:
            return fecha.weekday() == self.fecha_inicio.weekday()
        if self.tipo_tarea_tiempo == self.TipoTarea.MENSUAL:
            ultimo_dia = calendar.monthrange(fecha.year, fecha.month)[1]
            return fecha.day == min(self.fecha_inicio.day, ultimo_dia)
        return False

    def __str__(self):
        return f"{self.nombreTarea} ({self.get_tipo_tarea_tiempo_display()})"


class AsignacionTarea(models.Model):
    class Meta:
        unique_together = ('personal', 'tarea')

    personal = models.ForeignKey(Personal, on_delete=models.CASCADE)
    tarea = models.ForeignKey(Tarea, on_delete=models.CASCADE)
    fechaAsignacion = models.DateField(default=timezone.localdate)

    def __str__(self):
        return f"{self.tarea} -> {self.personal}"


class EjecucionTarea(models.Model):

    class EstadoTarea(models.TextChoices):
        COMPLETADA = 'completada', 'Completada'
        PENDIENTE = 'pendiente', 'Pendiente'
        CANCELADA = 'cancelada', 'Cancelada'

    class Meta:
        unique_together = ('asignacion', 'fecha')
        ordering = ['fecha']

    asignacion = models.ForeignKey(AsignacionTarea, on_delete=models.CASCADE, related_name='ejecuciones')
    fecha = models.DateField()
    estadoEjecucion = models.CharField(max_length=20, choices=EstadoTarea.choices, default=EstadoTarea.PENDIENTE)
    fechaCompletada = models.DateTimeField(null=True, blank=True)

    @property
    def completada(self):
        return self.estadoEjecucion == self.EstadoTarea.COMPLETADA

    @property
    def cancelada(self):
        return self.estadoEjecucion == self.EstadoTarea.CANCELADA

    def puede_completarse(self):
        return self.estadoEjecucion == self.EstadoTarea.PENDIENTE and self.fecha <= timezone.localdate()

    def completar(self):
        if self.completada:
            raise ValidationError("La tarea ya está completada.")
        if self.cancelada:
            raise ValidationError("La tarea fue cancelada y no se puede completar.")
        if self.fecha > timezone.localdate():
            raise ValidationError("Aún no es el día programado de esta tarea.")
        self.estadoEjecucion = self.EstadoTarea.COMPLETADA
        self.fechaCompletada = timezone.now()
        self.save(update_fields=['estadoEjecucion', 'fechaCompletada'])

    def cancelar(self):
        if self.completada:
            raise ValidationError("La tarea ya está completada y no se puede cancelar.")
        if self.cancelada:
            raise ValidationError("La tarea ya estaba cancelada.")
        if self.fecha < timezone.localdate():
            raise ValidationError("El plazo de la tarea ya terminó, no se puede cancelar.")
        self.estadoEjecucion = self.EstadoTarea.CANCELADA
        self.save(update_fields=['estadoEjecucion'])

    def __str__(self):
        return f"{self.asignacion} · {self.fecha} ({self.get_estadoEjecucion_display()})"