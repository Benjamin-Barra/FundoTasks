from django.db import models


class Cisterna(models.Model):
    class EstadoAlerta(models.TextChoices):
        LLENO = 'lleno', 'Lleno'
        MEDIO = 'medio', 'Medio'
        CRITICO = 'critico', 'Crítico'

    idCisterna = models.AutoField(primary_key=True)
    nivelMinimo = models.FloatField(default=40)      # % bajo el cual es crítico
    capacidad = models.FloatField(default=30000)     # litros
    estadoAlerta = models.CharField(max_length=15, choices=EstadoAlerta.choices, default=EstadoAlerta.LLENO)

    def __str__(self):
        return f"Cisterna {self.idCisterna}"

    def estadoSegunPorcentaje(self, porcentaje):
        if porcentaje >= 90:
            return self.EstadoAlerta.LLENO
        if porcentaje >= self.nivelMinimo:   # 40 por defecto
            return self.EstadoAlerta.MEDIO
        return self.EstadoAlerta.CRITICO

    def evaluarAlertas(self, lectura):
        """Devuelve True si el estado cambió (hay que avisar)."""
        anterior = self.estadoAlerta
        nuevo = self.estadoSegunPorcentaje(lectura.porcentajeLlenado)

        if nuevo == anterior:
            return False

        self.estadoAlerta = nuevo
        self.save()
        Alerta.objects.create(
            cisterna=self,
            nivelAlerta=nuevo,
            descripcion=f"Cisterna {anterior} → {nuevo} ({lectura.porcentajeLlenado}%)",
        )
        return True
    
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

    class Meta:
        db_table = 'LECTURA_SENSOR'
        verbose_name = 'Lectura de Sensor'
        verbose_name_plural = 'Lecturas de Sensores'


class Alerta(models.Model):
    idAlerta = models.AutoField(primary_key=True)
    cisterna = models.ForeignKey(Cisterna, on_delete=models.CASCADE, db_column='idCisterna')
    nivelAlerta = models.CharField(max_length=15)
    descripcion = models.CharField(max_length=250)
    fechaHora = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"ALERTA: {self.descripcion}"

    class Meta:
        db_table = 'ALERTA'
        verbose_name = 'Alerta'
        verbose_name_plural = 'Alertas'