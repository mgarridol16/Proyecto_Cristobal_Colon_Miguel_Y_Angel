from django.core.management import BaseCommand
from ...models import *
import random


class Command(BaseCommand):
    help = "Cargando exoplanetas descubiertos en las misiones finalizadas con éxito en la tabla Exoplanetas"

    def handle(self, *args, **options):
        if Exoplaneta.objects.exists():
            self.stdout.write(self.style.WARNING("Ya existen exoplanetas en la BD. No se crearán duplicados."))
            return

        prefijos = ["Kepler", "HD", "TOI", "Gliese", "Proxima", "Wolf", "Lacaille"]
        sufijos = ["b", "c", "d", "e", "f"]

        contador = 0
        creados = 0

        for mision in Mision.objects.all():
            if mision.estado != Mision.FINALIZADA:
                continue
            if mision.resultado != Mision.EXITO:
                continue

            for i in range(random.randint(1, 3)):
                contador = contador + 1
                nombre = f"{random.choice(prefijos)}-{contador}{random.choice(sufijos)}"

                exoplaneta = Exoplaneta.objects.create(
                    nombre=nombre,
                    mision=mision,
                )
                creados = creados + 1

        self.stdout.write(self.style.SUCCESS(f"Se han creado {creados} exoplanetas correctamente."))
