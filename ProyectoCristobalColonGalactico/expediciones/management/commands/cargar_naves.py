from django.core.management import BaseCommand
from faker import Faker
from ...models import *
import random


class Command(BaseCommand):
    help = "Cargando naves espaciales de diferentes tamaños en la tabla Naves"

    def handle(self, *args, **options):
        if Nave.objects.exists():
            self.stdout.write(self.style.WARNING("Ya existen naves en la BD. No se crearán duplicados."))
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

        prefijos = ["SSV", "CSS", "EVE", "USC", "TSS", "NCC"]

        tipos = [
            Nave.PEQUENA, Nave.PEQUENA,
            Nave.MEDIANA, Nave.MEDIANA, Nave.MEDIANA,
            Nave.GRANDE, Nave.GRANDE, Nave.GRANDE,
        ]

        numero_naves = 8
        for i in range(numero_naves):
            faker_aleatorio = random.choice(fakers)

            nombre = f"{random.choice(prefijos)} {faker_aleatorio.word().capitalize()} {i}"

            nave_temporal = Nave(tipo=tipos[i])
            capacidad = random.randint(nave_temporal.minimo_tripulantes(), nave_temporal.maximo_tripulantes())

            nave = Nave.objects.create(
                nombre=nombre,
                tipo=tipos[i],
                capacidad_tripulantes=capacidad,
            )

        self.stdout.write(self.style.SUCCESS(f"Se han creado {numero_naves} naves correctamente."))
