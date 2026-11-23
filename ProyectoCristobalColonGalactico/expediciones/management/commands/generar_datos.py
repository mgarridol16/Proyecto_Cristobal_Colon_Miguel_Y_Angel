from django.core.management import BaseCommand, call_command


class Command(BaseCommand):
    help = "Genera todos los datos de prueba del proyecto en el orden correcto"

    def handle(self, *args, **options):
        self.stdout.write("Generando datos de prueba (RF2)...")

        call_command("cargar_caracteristicas")
        call_command("cargar_usuarios_diferentes")
        call_command("cargar_naves")
        call_command("cargar_misiones")
        call_command("cargar_asignaciones")
        call_command("cargar_exoplanetas")

        self.stdout.write(self.style.SUCCESS("Todos los datos de prueba se han generado correctamente."))
