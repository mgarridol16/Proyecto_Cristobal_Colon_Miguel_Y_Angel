from django.core.management import BaseCommand
from faker import Faker
from ...models import *
import random


class Command(BaseCommand):
    help = "Cargando usuarios con diferentes características y habilidades en la tabla Usuarios"

    def handle(self, *args, **options):
        if Usuario.objects.exists():
            self.stdout.write(self.style.WARNING("Ya existen usuarios en la BD. No se crearán duplicados."))
            return

        fake_es = Faker('es_ES')
        fake_en = Faker('en_GB')
        fake_it = Faker('it_IT')
        fake_de = Faker('de_DE')
        fake_fr = Faker('fr_FR')
        fake_nl = Faker('nl_NL')
        fake_pt = Faker('pt_PT')
        fake_as = Faker('ar_SA')
        fake_us = Faker()

        fakers = [
            fake_es, fake_en, fake_it,
            fake_de, fake_fr, fake_nl,
            fake_pt, fake_as, fake_us
        ]

        numero_capitanes = 15
        numero_usuarios = 60
        for i in range(numero_usuarios):
            faker_aleatorio = random.choice(fakers)

            if i < numero_capitanes:
                rol = Usuario.CAPITAN
            else:
                rol = Usuario.TRIPULANTE

            usuario = Usuario.objects.create(
                nombre=f"{faker_aleatorio.first_name()} {faker_aleatorio.last_name()}",
                rol=rol,
            )

            if Caracteristica.objects.exists():
                for j in range(random.randint(1, 3)):
                    caracteristica = random.choice(Caracteristica.objects.all())
                    usuario.caracteristicas.add(caracteristica)

        self.stdout.write(self.style.SUCCESS(
            f"Se han creado {numero_usuarios} usuarios correctamente "
            f"({numero_capitanes} capitanes y {numero_usuarios - numero_capitanes} tripulantes)."
        ))
