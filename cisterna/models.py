from datetime import timedelta

from django.db import models
from django.utils import timezone


class Cisterna(models.Model):
    class EstadoAlerta(models.TextChoices):
        LLENO = 'lleno', 'Lleno'
        MEDIO = 'medio', 'Medio'
        CRITICO = 'critico', 'Crítico'

    UMBRAL_LLENO = 90          # % desde el cual la cisterna se considera llena
    MINUTOS_SIN_SENAL = 10     # sin lecturas por más de esto = el sensor no reporta

    idCisterna = models.AutoField(primary_key=True)
    nivelMinimo = models.FloatField(default=40)      # % bajo el cual es crítico
    capacidad = models.FloatField(default=30000)     # litros
    estadoAlerta = models.CharField(max_length=15, choices=EstadoAlerta.choices, default=EstadoAlerta.LLENO)

    def __str__(self):
        return f"Cisterna {self.idCisterna}"

    @property
    def capacidad_litros(self):
        return self.capacidad

    def estadoSegunPorcentaje(self, porcentaje):
        if porcentaje >= self.UMBRAL_LLENO:
            return self.EstadoAlerta.LLENO
        if porcentaje >= self.nivelMinimo:   # 40 por defecto
            return self.EstadoAlerta.MEDIO
        return self.EstadoAlerta.CRITICO

    def evaluarAlertas(self, lectura):
        anterior = self.estadoAlerta
        nuevo = self.estadoSegunPorcentaje(lectura.porcentajeLlenado).value

        if nuevo == anterior:
            return False

        self.estadoAlerta = nuevo
        self.save(update_fields=['estadoAlerta'])
        Alerta.objects.create(
            cisterna=self,
            nivelAlerta=nuevo,
            descripcion=f"Cisterna {anterior} → {nuevo} ({lectura.porcentajeLlenado}%)",
        )
        return True

    def estado_actual(self):
        lectura = self.lecturasensor_set.order_by('-fechaHora').first()
        if not lectura:
            return None

        porcentaje = lectura.porcentajeLlenado
        return {
            'porcentaje': porcentaje,
            'litros': round(self.capacidad * porcentaje / 100),
            'capacidad': round(self.capacidad),
            'estado': self.estadoSegunPorcentaje(porcentaje).value,
            'fecha': lectura.fechaHora,
            'desactualizada': timezone.now() - lectura.fechaHora > timedelta(minutes=self.MINUTOS_SIN_SENAL),
        }

    @classmethod
    def obtener(cls):
        cisterna, _ = cls.objects.get_or_create(pk=1)
        return cisterna

    class Meta:
        db_table = 'CISTERNA'
        verbose_name = 'Cisterna'
        verbose_name_plural = 'Cisternas'


class LecturaSensor(models.Model):
    idLectura = models.AutoField(primary_key=True)
    cisterna = models.ForeignKey(Cisterna, on_delete=models.CASCADE, db_column='idCisterna')
    fechaHora = models.DateTimeField(auto_now_add=True)
    nivelAgua = models.FloatField()                
    porcentajeLlenado = models.IntegerField()       

    def __str__(self):
        return f"Lectura {self.porcentajeLlenado}% - {self.fechaHora}"

    @property
    def fecha(self):
        return self.fechaHora

    @property
    def porcentaje(self):
        return self.porcentajeLlenado

    @property
    def litros(self):
        return self.cisterna.capacidad * self.porcentajeLlenado / 100

    @property
    def estado(self):
        return self.cisterna.estadoSegunPorcentaje(self.porcentajeLlenado).value

    def get_estado_display(self):
        return Cisterna.EstadoAlerta(self.estado).label

    class Meta:
        db_table = 'LECTURA_SENSOR'
        verbose_name = 'Lectura de Sensor'
        verbose_name_plural = 'Lecturas de Sensores'
        indexes = [
            models.Index(fields=['cisterna', '-fechaHora'], name='lectura_cist_fecha_idx'),
        ]


class Alerta(models.Model):
    idAlerta = models.AutoField(primary_key=True)
    cisterna = models.ForeignKey(Cisterna, on_delete=models.CASCADE, db_column='idCisterna')
    nivelAlerta = models.CharField(max_length=15)
    descripcion = models.CharField(max_length=250)
    fechaHora = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"ALERTA: {self.descripcion}"

    @property
    def fecha(self):
        return self.fechaHora

    @property
    def estado(self):
        return self.nivelAlerta

    def get_estado_display(self):
        try:
            return Cisterna.EstadoAlerta(self.nivelAlerta).label
        except ValueError:
            return self.nivelAlerta

    class Meta:
        db_table = 'ALERTA'
        verbose_name = 'Alerta'
        verbose_name_plural = 'Alertas'