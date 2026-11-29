from django.db import models
from django.core.exceptions import ValidationError


class Caracteristica(models.Model):
    MISIONES_LARGAS = 'MISIONES_LARGAS'
    EXPLORADOR_CORTAS = 'EXPLORADOR_CORTAS_DISTANCIAS'
    CONFLICTIVO = 'CONFLICTIVO'
    COCINERO = 'COCINERO'
    MANTENIMIENTO = 'MANTENIMIENTO'

    OPCIONES = [
        (MISIONES_LARGAS, 'Misiones largas'),
        (EXPLORADOR_CORTAS, 'Explorador de cortas distancias'),
        (CONFLICTIVO, 'Conflictivo'),
        (COCINERO, 'Cocinero'),
        (MANTENIMIENTO, 'Mantenimiento'),
    ]

    nombre = models.CharField(max_length=50, choices=OPCIONES, unique=True)

    class Meta:
        verbose_name = 'Característica'
        verbose_name_plural = 'Características'

    def __str__(self):
        return self.get_nombre_display()


class Usuario(models.Model):
    CAPITAN = 'CAPITAN'
    TRIPULANTE = 'TRIPULANTE'

    ROLES = [
        (CAPITAN, 'Capitán'),
        (TRIPULANTE, 'Tripulante'),
    ]

    nombre = models.CharField(max_length=100)
    rol = models.CharField(max_length=20, choices=ROLES)
    caracteristicas = models.ManyToManyField(Caracteristica, blank=True, related_name='usuarios')

    class Meta:#asigna el nombre del modelo en singular y plural para que se muestre correctamente en el admin
        verbose_name = 'Usuario'
        verbose_name_plural = 'Usuarios'

    def esta_disponible(self):
        misiones_activas = AsignacionTripulacion.objects.filter(
            usuario=self,
            mision__estado=Mision.EN_CURSO
        )
        return not misiones_activas.exists() #si no hay misiones activas, devuelve true por que esta disponible

    def __str__(self):
        return f"{self.nombre} ({self.get_rol_display()})"


class Nave(models.Model):
    PEQUENA = 'PEQUENA'
    MEDIANA = 'MEDIANA'
    GRANDE = 'GRANDE'

    TIPOS = [
        (PEQUENA, 'Pequeña'),
        (MEDIANA, 'Mediana'),
        (GRANDE, 'Grande'),
    ]

    nombre = models.CharField(max_length=100, unique=True)
    tipo = models.CharField(max_length=20, choices=TIPOS)
    capacidad_tripulantes = models.PositiveIntegerField()

    class Meta:
        verbose_name = 'Nave'
        verbose_name_plural = 'Naves'

    def capitanes_necesarios(self):
        capitanes = 1
        if self.tipo == self.GRANDE:
            capitanes = 2
        return capitanes

    def minimo_tripulantes(self):
        minimo = 0
        if self.tipo == self.PEQUENA:
            minimo = 4
        elif self.tipo == self.MEDIANA:
            minimo = 8
        elif self.tipo == self.GRANDE:
            minimo = 11
        return minimo

    def maximo_tripulantes(self):
        maximo = 0
        if self.tipo == self.PEQUENA:
            maximo = 4
        elif self.tipo == self.MEDIANA:
            maximo = 10
        elif self.tipo == self.GRANDE:
            maximo = 30
        return maximo

    def clean(self):
        minimo = self.minimo_tripulantes()
        maximo = self.maximo_tripulantes()
        if self.capacidad_tripulantes < minimo or self.capacidad_tripulantes > maximo:
            raise ValidationError(
                f"Una nave {self.get_tipo_display().lower()} debe tener entre {minimo} y {maximo} tripulantes."
            )

    def __str__(self):
        return f"{self.nombre} [{self.get_tipo_display()} - Cap: {self.capacidad_tripulantes}]"


class Mision(models.Model):
    EN_CURSO = 'EN_CURSO'
    FINALIZADA = 'FINALIZADA'

    ESTADOS = [
        (EN_CURSO, 'En curso'),
        (FINALIZADA, 'Finalizada'),
    ]

    PENDIENTE = 'PENDIENTE'
    EXITO = 'EXITO'
    FRACASO = 'FRACASO'

    RESULTADOS = [
        (PENDIENTE, 'Pendiente'),
        (EXITO, 'Éxito'),
        (FRACASO, 'Fracaso'),
    ]

    nombre = models.CharField(max_length=150)
    nave = models.ForeignKey(Nave, on_delete=models.PROTECT, related_name='misiones')
    fecha_inicio = models.DateTimeField(auto_now_add=True)
    fecha_fin = models.DateTimeField(null=True, blank=True)
    estado = models.CharField(max_length=20, choices=ESTADOS, default=EN_CURSO)
    resultado = models.CharField(max_length=20, choices=RESULTADOS, default=PENDIENTE)

    class Meta:
        verbose_name = 'Misión'
        verbose_name_plural = 'Misiones'

    def clean(self):#esto valida que la misión sea correcta
        if self.pk:
            mision_anterior = Mision.objects.get(pk=self.pk)
            if mision_anterior.estado == self.FINALIZADA:
                raise ValidationError("No se puede modificar una misión que ya ha finalizado.")

        if self.nave_id is None:
            raise ValidationError("Una misión debe tener una nave asignada.")

        if self.estado == self.EN_CURSO:
            otras_misiones_nave = Mision.objects.filter(nave=self.nave, estado=self.EN_CURSO)
            if self.pk:
                otras_misiones_nave = otras_misiones_nave.exclude(pk=self.pk)
            if otras_misiones_nave.exists():
                raise ValidationError("Esta nave ya tiene otra misión en curso.")

        if self.estado == self.FINALIZADA and self.resultado == self.PENDIENTE:
            raise ValidationError("Una misión finalizada debe tener resultado de Éxito o Fracaso.")

    def __str__(self):
        return f"{self.nombre} ({self.get_estado_display()})"


class AsignacionTripulacion(models.Model):
    mision = models.ForeignKey(Mision, on_delete=models.CASCADE, related_name='asignaciones')
    usuario = models.ForeignKey(Usuario, on_delete=models.CASCADE, related_name='asignaciones')
    rol_en_mision = models.CharField(max_length=20, choices=Usuario.ROLES)

    class Meta:
        unique_together = ('mision', 'usuario')
        verbose_name = 'Asignación de tripulación'
        verbose_name_plural = 'Asignaciones de tripulación'

    def clean(self):#esto valida que la asignación sea correcta
        if self.mision.estado == Mision.FINALIZADA:
            raise ValidationError("No se pueden alterar asignaciones de una misión finalizada.")

        if self.rol_en_mision == Usuario.CAPITAN and self.usuario.rol != Usuario.CAPITAN:
            raise ValidationError(f"El usuario {self.usuario.nombre} no tiene rango de Capitán.")

        misiones_activas = AsignacionTripulacion.objects.filter(
            usuario=self.usuario,
            mision__estado=Mision.EN_CURSO
        ).exclude(mision=self.mision)

        if misiones_activas.exists():
            raise ValidationError(f"El usuario {self.usuario.nombre} ya participa en otra misión en curso.")

    def __str__(self):
        return f"{self.usuario.nombre} -> {self.mision.nombre} ({self.rol_en_mision})"


class Exoplaneta(models.Model):
    nombre = models.CharField(max_length=100, unique=True)
    mision = models.ForeignKey(Mision, on_delete=models.CASCADE, related_name='exoplanetas')
    fecha_descubrimiento = models.DateTimeField(auto_now_add=True)

    class Meta:
        verbose_name = 'Exoplaneta'
        verbose_name_plural = 'Exoplanetas'

    def clean(self):#esto valida que el exoplaneta sea correcto
        if self.mision.estado != Mision.FINALIZADA or self.mision.resultado != Mision.EXITO:
            raise ValidationError("Solo se pueden registrar exoplanetas en misiones finalizadas con éxito.")

    def __str__(self):
        return f"{self.nombre} (Descubierto en {self.mision.nombre})"
