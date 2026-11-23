from django.core.management.base import BaseCommand
from ...models import *


class Command(BaseCommand):
    help = "Cargando las características en la tabla Caracteristicas"

    def handle(self, *args, **options):
        if Caracteristica.objects.exists():
            self.stdout.write(self.style.WARNING("Ya existen características en la BD. No se crearán duplicados."))
            return

        caracteristicas = [
            Caracteristica.MISIONES_LARGAS,
            Caracteristica.EXPLORADOR_CORTAS,
            Caracteristica.CONFLICTIVO,
            Caracteristica.COCINERO,
            Caracteristica.MANTENIMIENTO,
        ]

        for nombre in caracteristicas:
            Caracteristica.objects.create(nombre=nombre)

        self.stdout.write(self.style.SUCCESS("Se han creado las 5 características correctamente."))
