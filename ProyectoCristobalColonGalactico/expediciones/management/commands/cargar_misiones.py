from django.core.management import BaseCommand
from django.utils import timezone
from faker import Faker
from ...models import *
import random
from datetime import timedelta


class Command(BaseCommand):
    help = "Cargando misiones espaciales (expediciones en curso y finalizadas) en la tabla Misiones"

    def handle(self, *args, **options):
        if Mision.objects.exists():
            self.stdout.write(self.style.WARNING("Ya existen misiones en la BD. No se crearán duplicados."))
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

        contador = 0
        creadas = 0

        for nave in Nave.objects.all():
            contador = contador + 1
            nombre = f"Expedición {contador} a {random.choice(fakers).word().capitalize()} {random.choice(fakers).word().capitalize()}"
            mision = Mision.objects.create(
                nombre=nombre,
                nave=nave,
                estado=Mision.EN_CURSO,
                resultado=Mision.PENDIENTE,
            )
            creadas = creadas + 1

            for i in range(2):
                contador = contador + 1
                nombre = f"Expedición {contador} a {random.choice(fakers).word().capitalize()} {random.choice(fakers).word().capitalize()}"
                resultado = random.choice([Mision.EXITO, Mision.EXITO, Mision.FRACASO])
                fecha_fin = timezone.now() + timedelta(hours=random.randint(1, 72))

                mision = Mision.objects.create(
                    nombre=nombre,
                    nave=nave,
                    estado=Mision.FINALIZADA,
                    resultado=resultado,
                    fecha_fin=fecha_fin,
                )
                creadas = creadas + 1

        self.stdout.write(self.style.SUCCESS(f"Se han creado {creadas} misiones correctamente."))
