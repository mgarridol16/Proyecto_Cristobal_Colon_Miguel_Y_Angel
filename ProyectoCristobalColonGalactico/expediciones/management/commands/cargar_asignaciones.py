from django.core.management import BaseCommand
from ...models import *


class Command(BaseCommand):
    help = "Cargando tripulaciones para las misiones en curso en la tabla AsignacionTripulacion"

    def handle(self, *args, **options):
        if AsignacionTripulacion.objects.exists():
            self.stdout.write(self.style.WARNING("Ya existen asignaciones en la BD. No se crearán duplicados."))
            return

        usuarios_ocupados = []

        creadas = 0

        for mision in Mision.objects.all():
            if mision.estado != Mision.EN_CURSO:
                continue

            nave = mision.nave
            num_capitanes = nave.capitanes_necesarios()

            if nave.tipo == Nave.PEQUENA:
                num_tripulantes = 3
            elif nave.tipo == Nave.MEDIANA:
                num_tripulantes = 3
            else:
                num_tripulantes = 5

            num_asignados = 0

            for usuario in Usuario.objects.all():
                if num_asignados == num_capitanes:
                    break
                if usuario.rol != Usuario.CAPITAN:
                    continue
                if usuario.pk in usuarios_ocupados:
                    continue
                if not usuario.esta_disponible():
                    continue

                AsignacionTripulacion.objects.create(
                    mision=mision,
                    usuario=usuario,
                    rol_en_mision=Usuario.CAPITAN,
                )
                usuarios_ocupados.append(usuario.pk)
                num_asignados = num_asignados + 1
                creadas = creadas + 1

            for usuario in Usuario.objects.all():
                if num_asignados == num_capitanes + num_tripulantes:
                    break
                if usuario.rol != Usuario.TRIPULANTE:
                    continue
                if usuario.pk in usuarios_ocupados:
                    continue
                if not usuario.esta_disponible():
                    continue

                AsignacionTripulacion.objects.create(
                    mision=mision,
                    usuario=usuario,
                    rol_en_mision=Usuario.TRIPULANTE,
                )
                usuarios_ocupados.append(usuario.pk)
                num_asignados = num_asignados + 1
                creadas = creadas + 1

        self.stdout.write(self.style.SUCCESS(f"Se han creado {creadas} asignaciones de tripulación correctamente."))
