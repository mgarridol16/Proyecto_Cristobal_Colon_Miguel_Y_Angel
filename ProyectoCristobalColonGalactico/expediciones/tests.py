import json

from django.core.exceptions import ValidationError
from django.db import IntegrityError
from django.test import TestCase, Client

from .models import *


# =====================================================================
# TESTS DE LOS MODELOS Y SUS RESTRICCIONES
# =====================================================================


# TESTS DEL MODELO NAVE
class PruebasModeloNave(TestCase):
    def setUp(self):
        self.nave_pequena = Nave(nombre='SSV Pequena', tipo=Nave.PEQUENA)
        self.nave_mediana = Nave(nombre='SSV Mediana', tipo=Nave.MEDIANA)
        self.nave_grande = Nave(nombre='SSV Grande', tipo=Nave.GRANDE)

    def test_capitanes_necesarios(self):
        # Las naves pequeñas y medianas necesitan un solo capitán
        self.assertEqual(self.nave_pequena.capitanes_necesarios(), 1)
        self.assertEqual(self.nave_mediana.capitanes_necesarios(), 1)
        # Las naves grandes necesitan dos capitanes
        self.assertEqual(self.nave_grande.capitanes_necesarios(), 2)

    def test_minimo_y_maximo_de_tripulantes(self):
        # Pequeña: de 4 a 4 tripulantes
        self.assertEqual(self.nave_pequena.minimo_tripulantes(), 4)
        self.assertEqual(self.nave_pequena.maximo_tripulantes(), 4)
        # Mediana: de 8 a 10 tripulantes
        self.assertEqual(self.nave_mediana.minimo_tripulantes(), 8)
        self.assertEqual(self.nave_mediana.maximo_tripulantes(), 10)
        # Grande: de 11 a 30 tripulantes
        self.assertEqual(self.nave_grande.minimo_tripulantes(), 11)
        self.assertEqual(self.nave_grande.maximo_tripulantes(), 30)

    def test_clean_capacidad_valida(self):
        # Una nave pequeña con 4 tripulantes es correcta
        self.nave_pequena.capacidad_tripulantes = 4
        self.nave_pequena.full_clean()

    def test_clean_capacidad_invalida(self):
        # Una nave pequeña no puede tener 5 tripulantes
        self.nave_pequena.capacidad_tripulantes = 5
        with self.assertRaises(ValidationError):
            self.nave_pequena.full_clean()

    def test_clean_capacidad_invalida_nave_grande(self):
        # Una nave grande necesita como mínimo 11 tripulantes
        self.nave_grande.capacidad_tripulantes = 10
        with self.assertRaises(ValidationError):
            self.nave_grande.full_clean()

    def test_el_nombre_de_la_nave_es_unico(self):
        # No pueden existir dos naves con el mismo nombre
        Nave.objects.create(nombre='SSV Repetida', tipo=Nave.PEQUENA, capacidad_tripulantes=4)
        with self.assertRaises(IntegrityError):
            Nave.objects.create(nombre='SSV Repetida', tipo=Nave.MEDIANA, capacidad_tripulantes=8)


# TESTS DEL MODELO MISION
class PruebasModeloMision(TestCase):
    def setUp(self):
        self.nave1 = Nave.objects.create(nombre='SSV Uno', tipo=Nave.PEQUENA, capacidad_tripulantes=4)
        self.nave2 = Nave.objects.create(nombre='SSV Dos', tipo=Nave.MEDIANA, capacidad_tripulantes=8)

    def test_una_mision_debe_tener_nave(self):
        # Consideración 3: una misión debe tener una nave asignada
        mision = Mision(nombre='Mision sin nave')
        with self.assertRaises(ValidationError):
            mision.full_clean()

    def test_solo_una_mision_en_curso_por_nave(self):
        # Una nave no puede tener dos misiones en curso a la vez
        Mision.objects.create(nombre='Primera', nave=self.nave1)
        mision_nueva = Mision(nombre='Segunda', nave=self.nave1)
        with self.assertRaises(ValidationError):
            mision_nueva.full_clean()

    def test_finalizada_con_resultado_pendiente_invalida(self):
        # Una misión finalizada debe decir si fue Éxito o Fracaso
        mision = Mision(nombre='Mision', nave=self.nave2, estado=Mision.FINALIZADA, resultado=Mision.PENDIENTE)
        with self.assertRaises(ValidationError):
            mision.full_clean()

    def test_finalizada_con_exito_valida(self):
        # Consideración 5: una misión puede finalizar con éxito
        mision = Mision(nombre='Mision', nave=self.nave2, estado=Mision.FINALIZADA, resultado=Mision.EXITO)
        mision.full_clean()

    def test_finalizada_con_fracaso_valida(self):
        # Consideración 5: una misión puede finalizar sin éxito
        mision = Mision(nombre='Otra', nave=self.nave2, estado=Mision.FINALIZADA, resultado=Mision.FRACASO)
        mision.full_clean()

    def test_una_mision_finalizada_no_se_puede_modificar(self):
        # Consideración 4: una misión finalizada no puede volver a modificarse
        mision = Mision.objects.create(
            nombre='Cerrada', nave=self.nave2, estado=Mision.FINALIZADA, resultado=Mision.EXITO
        )
        mision.estado = Mision.EN_CURSO
        mision.resultado = Mision.PENDIENTE
        with self.assertRaises(ValidationError):
            mision.full_clean()


# TESTS DEL MODELO ASIGNACION TRIPULACION
class PruebasModeloAsignacionTripulacion(TestCase):
    def setUp(self):
        self.capitan = Usuario.objects.create(nombre='Capitan', rol=Usuario.CAPITAN)
        self.tripulante = Usuario.objects.create(nombre='Tripulante', rol=Usuario.TRIPULANTE)
        self.nave1 = Nave.objects.create(nombre='SSV A', tipo=Nave.PEQUENA, capacidad_tripulantes=4)
        self.nave2 = Nave.objects.create(nombre='SSV B', tipo=Nave.MEDIANA, capacidad_tripulantes=8)
        self.mision1 = Mision.objects.create(nombre='Mision 1', nave=self.nave1)
        self.mision2 = Mision.objects.create(nombre='Mision 2', nave=self.nave2)

    def test_asignacion_valida(self):
        # Un capitán puede asignarse a una misión en curso
        asignacion = AsignacionTripulacion(mision=self.mision1, usuario=self.capitan, rol_en_mision=Usuario.CAPITAN)
        asignacion.full_clean()

    def test_un_tripulante_no_puede_ser_capitan(self):
        # Consideración 2: un usuario con rango de tripulante no puede mandar una misión
        asignacion = AsignacionTripulacion(mision=self.mision1, usuario=self.tripulante, rol_en_mision=Usuario.CAPITAN)
        with self.assertRaises(ValidationError):
            asignacion.full_clean()

    def test_un_usuario_no_puede_estar_en_dos_misiones_en_curso(self):
        # Consideración 1: un usuario no puede estar asignado a dos misiones en curso simultáneamente
        AsignacionTripulacion.objects.create(mision=self.mision1, usuario=self.capitan, rol_en_mision=Usuario.CAPITAN)
        asignacion = AsignacionTripulacion(mision=self.mision2, usuario=self.capitan, rol_en_mision=Usuario.CAPITAN)
        with self.assertRaises(ValidationError):
            asignacion.full_clean()

    def test_un_usuario_no_puede_replicarse_en_la_misma_mision(self):
        # Un usuario no puede aparecer dos veces en la misma misión
        AsignacionTripulacion.objects.create(mision=self.mision1, usuario=self.capitan, rol_en_mision=Usuario.CAPITAN)
        with self.assertRaises(IntegrityError):
            AsignacionTripulacion.objects.create(mision=self.mision1, usuario=self.capitan, rol_en_mision=Usuario.TRIPULANTE)

    def test_no_se_pueden_hacer_asignaciones_a_mision_finalizada(self):
        # Una misión finalizada no admite nuevas asignaciones
        self.mision1.estado = Mision.FINALIZADA
        self.mision1.resultado = Mision.EXITO
        self.mision1.save()
        asignacion = AsignacionTripulacion(mision=self.mision1, usuario=self.capitan, rol_en_mision=Usuario.CAPITAN)
        with self.assertRaises(ValidationError):
            asignacion.full_clean()


# TESTS DEL MODELO EXOPLANETA
class PruebasModeloExoplaneta(TestCase):
    def setUp(self):
        self.nave1 = Nave.objects.create(nombre='SSV P1', tipo=Nave.PEQUENA, capacidad_tripulantes=4)
        self.nave2 = Nave.objects.create(nombre='SSV P2', tipo=Nave.MEDIANA, capacidad_tripulantes=8)
        self.nave3 = Nave.objects.create(nombre='SSV P3', tipo=Nave.GRANDE, capacidad_tripulantes=11)
        self.mision_en_curso = Mision.objects.create(nombre='En curso', nave=self.nave1)
        self.mision_exito = Mision.objects.create(
            nombre='Exito', nave=self.nave2, estado=Mision.FINALIZADA, resultado=Mision.EXITO
        )
        self.mision_fracaso = Mision.objects.create(
            nombre='Fracaso', nave=self.nave3, estado=Mision.FINALIZADA, resultado=Mision.FRACASO
        )

    def test_exoplaneta_en_mision_con_exito_valido(self):
        # Consideración 6: solo se registran exoplanetas en misiones finalizadas con éxito
        exoplaneta = Exoplaneta(nombre='Kepler 442b', mision=self.mision_exito)
        exoplaneta.full_clean()

    def test_exoplaneta_en_mision_en_curso_invalido(self):
        # No se puede registrar un exoplaneta en una misión que sigue en curso
        exoplaneta = Exoplaneta(nombre='Proxima b', mision=self.mision_en_curso)
        with self.assertRaises(ValidationError):
            exoplaneta.full_clean()

    def test_exoplaneta_en_mision_con_fracaso_invalido(self):
        # No se puede registrar un exoplaneta en una misión que fracasó
        exoplaneta = Exoplaneta(nombre='Gliese 581 g', mision=self.mision_fracaso)
        with self.assertRaises(ValidationError):
            exoplaneta.full_clean()

    def test_el_nombre_del_exoplaneta_es_unico(self):
        # No pueden existir dos exoplanetas con el mismo nombre
        Exoplaneta.objects.create(nombre='Tau Ceti e', mision=self.mision_exito)
        with self.assertRaises(IntegrityError):
            Exoplaneta.objects.create(nombre='Tau Ceti e', mision=self.mision_fracaso)


# TESTS DEL MODELO USUARIO
class PruebasModeloUsuario(TestCase):
    def setUp(self):
        self.nave1 = Nave.objects.create(nombre='SSV U1', tipo=Nave.PEQUENA, capacidad_tripulantes=4)
        self.nave2 = Nave.objects.create(nombre='SSV U2', tipo=Nave.MEDIANA, capacidad_tripulantes=8)
        self.mision_en_curso = Mision.objects.create(nombre='Activa', nave=self.nave1)
        self.mision_finalizada = Mision.objects.create(
            nombre='Cerrada', nave=self.nave2, estado=Mision.FINALIZADA, resultado=Mision.EXITO
        )
        self.usuario = Usuario.objects.create(nombre='Crew', rol=Usuario.TRIPULANTE)

    def test_un_usuario_sin_misiones_esta_disponible(self):
        self.assertTrue(self.usuario.esta_disponible())

    def test_un_usuario_con_mision_en_curso_no_esta_disponible(self):
        # Consideración 1: si participa en una misión en curso, no está disponible
        AsignacionTripulacion.objects.create(
            mision=self.mision_en_curso, usuario=self.usuario, rol_en_mision=Usuario.TRIPULANTE
        )
        self.assertFalse(self.usuario.esta_disponible())

    def test_un_usuario_con_mision_finalizada_sigue_disponible(self):
        # Si la misión ya terminó, vuelve a estar disponible
        AsignacionTripulacion.objects.create(
            mision=self.mision_finalizada, usuario=self.usuario, rol_en_mision=Usuario.TRIPULANTE
        )
        self.assertTrue(self.usuario.esta_disponible())

    def test_un_usuario_puede_tener_caracteristicas(self):
        # Relación muchos a muchos con Caracteristica
        cocinero = Caracteristica.objects.create(nombre=Caracteristica.COCINERO)
        self.usuario.caracteristicas.add(cocinero)
        self.assertIn(cocinero, self.usuario.caracteristicas.all())

# =====================================================================
# TESTS DE LA API REST
# =====================================================================


# TESTS DEL CRUD DE USUARIO
class PruebasCRUDUsuario(TestCase):
    def setUp(self):
        self.client = Client()
        self.url_add = '/api/aniadirUsuario/'
        self.url_get_all = '/api/obtenerTodosUsuarios/'
        self.caracteristica = Caracteristica.objects.create(nombre=Caracteristica.COCINERO)
        self.usuario = Usuario.objects.create(nombre='Miguel', rol=Usuario.CAPITAN)
        self.usuario.caracteristicas.add(self.caracteristica)
        # Nave y misión en curso para dejar al usuario ocupado en algunos tests
        self.nave = Nave.objects.create(nombre='SSV Ocupada', tipo=Nave.PEQUENA, capacidad_tripulantes=4)
        self.mision_activa = Mision.objects.create(nombre='Mision activa', nave=self.nave)

    def test_add_usuario_EXITO(self):
        # Test caso de éxito: crear un usuario con sus características
        datos_json = {"nombre": "Angel", "rol": Usuario.TRIPULANTE, "caracteristicas": [Caracteristica.COCINERO]}
        response = self.client.post(self.url_add, data=json.dumps(datos_json), content_type='application/json')

        self.assertEqual(response.status_code, 201)
        self.assertEqual(response.json()['mensaje'], 'Usuario creado correctamente')
        self.assertEqual(Usuario.objects.count(), 2)
        self.assertIn(self.caracteristica, Usuario.objects.get(nombre='Angel').caracteristicas.all())

    def test_add_usuario_FALLO_campos_obligatorios(self):
        # Test caso de fallo: falta el nombre
        datos_json = {"rol": Usuario.CAPITAN}
        response = self.client.post(self.url_add, data=json.dumps(datos_json), content_type='application/json')

        self.assertEqual(response.status_code, 400)
        self.assertEqual(response.json()['error'], 'Los campos nombre y rol son obligatorios')
        self.assertEqual(Usuario.objects.count(), 1)

    def test_add_usuario_FALLO_rol_invalido(self):
        # Test caso de fallo: el rol no es CAPITAN ni TRIPULANTE
        datos_json = {"nombre": "Malo", "rol": "RECLUTA"}
        response = self.client.post(self.url_add, data=json.dumps(datos_json), content_type='application/json')

        self.assertEqual(response.status_code, 400)
        self.assertEqual(response.json()['error'], 'Rol no válido. Debe ser CAPITAN o TRIPULANTE')
        self.assertEqual(Usuario.objects.count(), 1)

    def test_add_usuario_FALLO_caracteristica_inexistente(self):
        # Test caso de fallo: la característica no existe
        datos_json = {"nombre": "Paco", "rol": Usuario.TRIPULANTE, "caracteristicas": ["INVENTADA"]}
        response = self.client.post(self.url_add, data=json.dumps(datos_json), content_type='application/json')

        self.assertEqual(response.status_code, 400)
        self.assertEqual(response.json()['error'], 'La característica INVENTADA no existe')

    def test_get_usuario_EXITO(self):
        # Test caso de éxito: consultar un usuario que existe
        response = self.client.get(f'/api/obtenerUsuario/{self.usuario.id}/')

        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json()['nombre'], 'Miguel')
        self.assertEqual(response.json()['rol'], Usuario.CAPITAN)
        self.assertTrue(response.json()['disponible'])
        self.assertIn(Caracteristica.COCINERO, response.json()['caracteristicas'])

    def test_get_usuario_FALLO_inexistente(self):
        # Test caso de fallo: el usuario no existe
        response = self.client.get('/api/obtenerUsuario/9999/')

        self.assertEqual(response.status_code, 404)
        self.assertEqual(response.json()['error'], 'Usuario no encontrado')

    def test_get_all_usuarios_EXITO(self):
        # Test caso de éxito: obtener la lista de todos los usuarios
        response = self.client.get(self.url_get_all)

        self.assertEqual(response.status_code, 200)
        self.assertEqual(len(response.json()), 1)
        self.assertEqual(response.json()[0]['nombre'], 'Miguel')

    def test_update_usuario_EXITO(self):
        # Test caso de éxito: modificar el nombre de un usuario
        datos_json = {"nombre": "Miguelito", "rol": Usuario.CAPITAN}
        response = self.client.put(
            f'/api/modificarUsuario/{self.usuario.id}/', data=json.dumps(datos_json), content_type='application/json'
        )

        self.assertEqual(response.status_code, 200)
        self.usuario.refresh_from_db()
        self.assertEqual(self.usuario.nombre, 'Miguelito')

    def test_update_usuario_FALLO_inexistente(self):
        # Test caso de fallo: el usuario no existe
        datos_json = {"nombre": "Cualquiera"}
        response = self.client.put('/api/modificarUsuario/9999/', data=json.dumps(datos_json), content_type='application/json')

        self.assertEqual(response.status_code, 404)
        self.assertEqual(response.json()['error'], 'Usuario no encontrado')

    def test_update_usuario_FALLO_rol_invalido(self):
        # Test caso de fallo: el rol no es válido
        datos_json = {"rol": "MARCIAL"}
        response = self.client.put(
            f'/api/modificarUsuario/{self.usuario.id}/', data=json.dumps(datos_json), content_type='application/json'
        )

        self.assertEqual(response.status_code, 400)
        self.assertEqual(response.json()['error'], 'Rol no válido. Debe ser CAPITAN o TRIPULANTE')

    def test_update_usuario_FALLO_mision_en_curso(self):
        # Consideración 1: no se puede cambiar el rol de un usuario que está en una misión en curso
        AsignacionTripulacion.objects.create(
            mision=self.mision_activa, usuario=self.usuario, rol_en_mision=Usuario.CAPITAN
        )
        datos_json = {"rol": Usuario.TRIPULANTE}
        response = self.client.put(
            f'/api/modificarUsuario/{self.usuario.id}/', data=json.dumps(datos_json), content_type='application/json'
        )

        self.assertEqual(response.status_code, 400)
        self.assertEqual(response.json()['error'], 'No se puede cambiar el rol de un usuario que está en una misión en curso')
        self.usuario.refresh_from_db()
        self.assertEqual(self.usuario.rol, Usuario.CAPITAN)

    def test_delete_usuario_EXITO(self):
        # Test caso de éxito: eliminar un usuario que no está en misiones
        response = self.client.delete(f'/api/eliminarUsuario/{self.usuario.id}/')

        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json()['mensaje'], 'Usuario eliminado correctamente')
        self.assertFalse(Usuario.objects.filter(id=self.usuario.id).exists())

    def test_delete_usuario_FALLO_mision_en_curso(self):
        # Consideración 1: no se puede eliminar a un usuario que está en una misión en curso
        AsignacionTripulacion.objects.create(
            mision=self.mision_activa, usuario=self.usuario, rol_en_mision=Usuario.CAPITAN
        )
        response = self.client.delete(f'/api/eliminarUsuario/{self.usuario.id}/')

        self.assertEqual(response.status_code, 403)
        self.assertEqual(Usuario.objects.count(), 1)

    def test_add_usuario_FALLO_metodo_no_permitido(self):
        # Con GET no se puede crear un usuario
        response = self.client.get(self.url_add)

        self.assertEqual(response.status_code, 405)
        self.assertEqual(response.json()['error'], 'Operación no soportada')


# TESTS DEL SERVICIO ASIGNAR MISION
class PruebasServicioAsignarMision(TestCase):
    def setUp(self):
        self.client = Client()
        self.url = '/api/asignarMision/'

        # Capitanes libres
        self.capitan1 = Usuario.objects.create(nombre='Capitan 1', rol=Usuario.CAPITAN)
        self.capitan2 = Usuario.objects.create(nombre='Capitan 2', rol=Usuario.CAPITAN)
        # Tripulantes libres
        self.tripulante1 = Usuario.objects.create(nombre='Tripulante 1', rol=Usuario.TRIPULANTE)
        self.tripulante2 = Usuario.objects.create(nombre='Tripulante 2', rol=Usuario.TRIPULANTE)
        self.tripulante3 = Usuario.objects.create(nombre='Tripulante 3', rol=Usuario.TRIPULANTE)
        self.tripulante4 = Usuario.objects.create(nombre='Tripulante 4', rol=Usuario.TRIPULANTE)

        # Naves disponibles
        self.nave_pequena = Nave.objects.create(nombre='SSV Pequena', tipo=Nave.PEQUENA, capacidad_tripulantes=4)
        self.nave_mediana = Nave.objects.create(nombre='SSV Mediana', tipo=Nave.MEDIANA, capacidad_tripulantes=8)
        self.nave_grande = Nave.objects.create(nombre='SSV Grande', tipo=Nave.GRANDE, capacidad_tripulantes=11)

        # Nave con misión en curso y un tripulante ocupado
        self.nave_ocupada = Nave.objects.create(nombre='SSV Ocupada', tipo=Nave.PEQUENA, capacidad_tripulantes=4)
        self.mision_ocupada = Mision.objects.create(nombre='Mision en curso', nave=self.nave_ocupada)
        self.tripulante_ocupado = Usuario.objects.create(nombre='Tripulante Ocupado', rol=Usuario.TRIPULANTE)
        AsignacionTripulacion.objects.create(
            mision=self.mision_ocupada, usuario=self.tripulante_ocupado, rol_en_mision=Usuario.TRIPULANTE
        )

    def test_asignar_mision_EXITO(self):
        # Test caso de éxito: nave pequeña con 1 capitán y 3 tripulantes
        tripulacion = [
            {"id_usuario": self.capitan1.id, "rol_en_mision": Usuario.CAPITAN},
            {"id_usuario": self.tripulante1.id, "rol_en_mision": Usuario.TRIPULANTE},
            {"id_usuario": self.tripulante2.id, "rol_en_mision": Usuario.TRIPULANTE},
            {"id_usuario": self.tripulante3.id, "rol_en_mision": Usuario.TRIPULANTE},
        ]
        datos_json = {"nombre": "Mision Alfa", "nave_id": self.nave_pequena.id, "tripulacion": tripulacion}
        response = self.client.post(self.url, data=json.dumps(datos_json), content_type='application/json')

        self.assertEqual(response.status_code, 201)
        self.assertEqual(response.json()['mensaje'], 'Misión asignada correctamente')
        self.assertEqual(response.json()['num_tripulantes'], 4)
        self.assertTrue(Mision.objects.filter(nombre='Mision Alfa', estado=Mision.EN_CURSO).exists())
        self.assertEqual(AsignacionTripulacion.objects.filter(mision__nombre='Mision Alfa').count(), 4)

    def test_asignar_mision_EXITO_nave_grande_con_dos_capitanes(self):
        # Test caso de éxito: nave grande con 2 capitanes y 10 tripulantes
        tripulacion = [
            {"id_usuario": self.capitan1.id, "rol_en_mision": Usuario.CAPITAN},
            {"id_usuario": self.capitan2.id, "rol_en_mision": Usuario.CAPITAN},
            {"id_usuario": self.tripulante1.id, "rol_en_mision": Usuario.TRIPULANTE},
            {"id_usuario": self.tripulante2.id, "rol_en_mision": Usuario.TRIPULANTE},
            {"id_usuario": self.tripulante3.id, "rol_en_mision": Usuario.TRIPULANTE},
            {"id_usuario": self.tripulante4.id, "rol_en_mision": Usuario.TRIPULANTE},
        ]
        # El resto de la tripulación la creamos aquí (6 más: de 5 a 10)
        for i in range(5, 11):
            tripulante = Usuario.objects.create(nombre=f'Tripulante {i}', rol=Usuario.TRIPULANTE)
            tripulacion.append({"id_usuario": tripulante.id, "rol_en_mision": Usuario.TRIPULANTE})

        datos_json = {"nombre": "Mision Beta", "nave_id": self.nave_grande.id, "tripulacion": tripulacion}
        response = self.client.post(self.url, data=json.dumps(datos_json), content_type='application/json')

        self.assertEqual(response.status_code, 201)
        self.assertEqual(response.json()['num_tripulantes'], 12)

    def test_asignar_mision_FALLO_nave_con_mision_en_curso(self):
        # Consideración 2: la nave ya tiene una misión en curso
        tripulacion = [
            {"id_usuario": self.capitan2.id, "rol_en_mision": Usuario.CAPITAN},
            {"id_usuario": self.tripulante1.id, "rol_en_mision": Usuario.TRIPULANTE},
            {"id_usuario": self.tripulante2.id, "rol_en_mision": Usuario.TRIPULANTE},
            {"id_usuario": self.tripulante3.id, "rol_en_mision": Usuario.TRIPULANTE},
        ]
        datos_json = {"nombre": "Nueva", "nave_id": self.nave_ocupada.id, "tripulacion": tripulacion}
        response = self.client.post(self.url, data=json.dumps(datos_json), content_type='application/json')

        self.assertEqual(response.status_code, 400)
        self.assertEqual(response.json()['error'], f'La nave {self.nave_ocupada.nombre} ya tiene una misión en curso')
        self.assertFalse(Mision.objects.filter(nombre='Nueva').exists())

    def test_asignar_mision_FALLO_usuario_ocupado(self):
        # Consideración 1: un usuario ya participa en otra misión en curso
        tripulacion = [
            {"id_usuario": self.capitan1.id, "rol_en_mision": Usuario.CAPITAN},
            {"id_usuario": self.tripulante_ocupado.id, "rol_en_mision": Usuario.TRIPULANTE},
            {"id_usuario": self.tripulante1.id, "rol_en_mision": Usuario.TRIPULANTE},
            {"id_usuario": self.tripulante2.id, "rol_en_mision": Usuario.TRIPULANTE},
        ]
        datos_json = {"nombre": "Nueva", "nave_id": self.nave_pequena.id, "tripulacion": tripulacion}
        response = self.client.post(self.url, data=json.dumps(datos_json), content_type='application/json')

        self.assertEqual(response.status_code, 400)
        self.assertEqual(response.json()['error'], f'El usuario {self.tripulante_ocupado.nombre} ya participa en otra misión en curso')
        self.assertFalse(Mision.objects.filter(nombre='Nueva').exists())

    def test_asignar_mision_FALLO_tripulante_como_capitan(self):
        # Consideración 2: un usuario con rango de tripulante no puede ser capitán de la misión
        tripulacion = [
            {"id_usuario": self.tripulante1.id, "rol_en_mision": Usuario.CAPITAN},
            {"id_usuario": self.capitan1.id, "rol_en_mision": Usuario.CAPITAN},
            {"id_usuario": self.tripulante2.id, "rol_en_mision": Usuario.TRIPULANTE},
            {"id_usuario": self.tripulante3.id, "rol_en_mision": Usuario.TRIPULANTE},
        ]
        datos_json = {"nombre": "Nueva", "nave_id": self.nave_pequena.id, "tripulacion": tripulacion}
        response = self.client.post(self.url, data=json.dumps(datos_json), content_type='application/json')

        self.assertEqual(response.status_code, 400)
        self.assertEqual(response.json()['error'], f'El usuario {self.tripulante1.nombre} no tiene rango de capitán')

    def test_asignar_mision_FALLO_supera_la_capacidad(self):
        # Consideración 2: la nave pequeña admite como máximo 4 tripulantes
        tripulacion = [
            {"id_usuario": self.capitan1.id, "rol_en_mision": Usuario.CAPITAN},
            {"id_usuario": self.capitan2.id, "rol_en_mision": Usuario.CAPITAN},
            {"id_usuario": self.tripulante1.id, "rol_en_mision": Usuario.TRIPULANTE},
            {"id_usuario": self.tripulante2.id, "rol_en_mision": Usuario.TRIPULANTE},
            {"id_usuario": self.tripulante3.id, "rol_en_mision": Usuario.TRIPULANTE},
        ]
        datos_json = {"nombre": "Nueva", "nave_id": self.nave_pequena.id, "tripulacion": tripulacion}
        response = self.client.post(self.url, data=json.dumps(datos_json), content_type='application/json')

        self.assertEqual(response.status_code, 400)
        self.assertEqual(response.json()['error'], f'La nave {self.nave_pequena.nombre} admite como máximo 4 tripulantes')

    def test_asignar_mision_FALLO_poca_tripulacion(self):
        # Consideración 2: la nave pequeña necesita al menos 4 tripulantes
        tripulacion = [
            {"id_usuario": self.capitan1.id, "rol_en_mision": Usuario.CAPITAN},
            {"id_usuario": self.tripulante1.id, "rol_en_mision": Usuario.TRIPULANTE},
            {"id_usuario": self.tripulante2.id, "rol_en_mision": Usuario.TRIPULANTE},
        ]
        datos_json = {"nombre": "Nueva", "nave_id": self.nave_pequena.id, "tripulacion": tripulacion}
        response = self.client.post(self.url, data=json.dumps(datos_json), content_type='application/json')

        self.assertEqual(response.status_code, 400)
        self.assertEqual(response.json()['error'], f'La nave {self.nave_pequena.nombre} necesita al menos 4 tripulantes')

    def test_asignar_mision_FALLO_faltan_capitanes(self):
        # Consideración 2: la nave grande necesita 2 capitanes
        tripulacion = [{"id_usuario": self.capitan1.id, "rol_en_mision": Usuario.CAPITAN}]
        for i in range(1, 11):
            tripulante = Usuario.objects.create(nombre=f'Tripulante extra {i}', rol=Usuario.TRIPULANTE)
            tripulacion.append({"id_usuario": tripulante.id, "rol_en_mision": Usuario.TRIPULANTE})

        datos_json = {"nombre": "Nueva", "nave_id": self.nave_grande.id, "tripulacion": tripulacion}
        response = self.client.post(self.url, data=json.dumps(datos_json), content_type='application/json')

        self.assertEqual(response.status_code, 400)
        self.assertEqual(response.json()['error'], f'La nave {self.nave_grande.nombre} necesita 2 capitanes')

    def test_asignar_mision_FALLO_nave_inexistente(self):
        # Test caso de fallo: la nave no existe
        tripulacion = [
            {"id_usuario": self.capitan1.id, "rol_en_mision": Usuario.CAPITAN},
            {"id_usuario": self.tripulante1.id, "rol_en_mision": Usuario.TRIPULANTE},
            {"id_usuario": self.tripulante2.id, "rol_en_mision": Usuario.TRIPULANTE},
            {"id_usuario": self.tripulante3.id, "rol_en_mision": Usuario.TRIPULANTE},
        ]
        datos_json = {"nombre": "Nueva", "nave_id": 9999, "tripulacion": tripulacion}
        response = self.client.post(self.url, data=json.dumps(datos_json), content_type='application/json')

        self.assertEqual(response.status_code, 404)
        self.assertEqual(response.json()['error'], 'Nave no encontrada')

    def test_asignar_mision_FALLO_usuario_inexistente(self):
        # Test caso de fallo: un miembro de la tripulación no existe
        tripulacion = [
            {"id_usuario": self.capitan1.id, "rol_en_mision": Usuario.CAPITAN},
            {"id_usuario": 9999, "rol_en_mision": Usuario.TRIPULANTE},
            {"id_usuario": self.tripulante1.id, "rol_en_mision": Usuario.TRIPULANTE},
            {"id_usuario": self.tripulante2.id, "rol_en_mision": Usuario.TRIPULANTE},
        ]
        datos_json = {"nombre": "Nueva", "nave_id": self.nave_pequena.id, "tripulacion": tripulacion}
        response = self.client.post(self.url, data=json.dumps(datos_json), content_type='application/json')

        self.assertEqual(response.status_code, 404)
        self.assertEqual(response.json()['error'], 'El usuario 9999 no existe')

    def test_asignar_mision_FALLO_sin_nombre(self):
        # Test caso de fallo: falta el nombre de la misión
        tripulacion = [{"id_usuario": self.capitan1.id, "rol_en_mision": Usuario.CAPITAN}]
        datos_json = {"nave_id": self.nave_pequena.id, "tripulacion": tripulacion}
        response = self.client.post(self.url, data=json.dumps(datos_json), content_type='application/json')

        self.assertEqual(response.status_code, 400)
        self.assertEqual(response.json()['error'], 'El nombre de la misión es obligatorio')

    def test_asignar_mision_FALLO_sin_nave(self):
        # Test caso de fallo: falta la nave (consideración 3)
        tripulacion = [{"id_usuario": self.capitan1.id, "rol_en_mision": Usuario.CAPITAN}]
        datos_json = {"nombre": "Nueva", "tripulacion": tripulacion}
        response = self.client.post(self.url, data=json.dumps(datos_json), content_type='application/json')

        self.assertEqual(response.status_code, 400)
        self.assertEqual(response.json()['error'], 'Debes indicar la nave (nave_id) de la misión')

    def test_asignar_mision_FALLO_sin_tripulacion(self):
        # Test caso de fallo: falta la tripulación
        datos_json = {"nombre": "Nueva", "nave_id": self.nave_pequena.id}
        response = self.client.post(self.url, data=json.dumps(datos_json), content_type='application/json')

        self.assertEqual(response.status_code, 400)
        self.assertEqual(response.json()['error'], 'Debes indicar la tripulación de la misión')

    def test_asignar_mision_FALLO_usuario_repetido(self):
        # Test caso de fallo: un usuario aparece dos veces en la tripulación
        tripulacion = [
            {"id_usuario": self.capitan1.id, "rol_en_mision": Usuario.CAPITAN},
            {"id_usuario": self.capitan1.id, "rol_en_mision": Usuario.TRIPULANTE},
        ]
        datos_json = {"nombre": "Nueva", "nave_id": self.nave_pequena.id, "tripulacion": tripulacion}
        response = self.client.post(self.url, data=json.dumps(datos_json), content_type='application/json')

        self.assertEqual(response.status_code, 400)
        self.assertEqual(response.json()['error'], f'El usuario {self.capitan1.id} aparece más de una vez en la tripulación')

    def test_asignar_mision_FALLO_json_invalido(self):
        # Test caso de fallo: el cuerpo de la petición no es un JSON válido
        response = self.client.post(self.url, data='{no es un json', content_type='application/json')

        self.assertEqual(response.status_code, 400)
        self.assertEqual(response.json()['error'], 'JSON inválido')

    def test_asignar_mision_FALLO_metodo_no_permitido(self):
        # Con GET no se puede asignar una misión
        response = self.client.get(self.url)

        self.assertEqual(response.status_code, 405)
        self.assertEqual(response.json()['error'], 'Operación no soportada')

# TESTS DEL SERVICIO FINALIZAR MISION
class PruebasServicioFinalizarMision(TestCase):
    def setUp(self):
        self.client = Client()
        self.url = '/api/finalizarMision/'
        self.nave1 = Nave.objects.create(nombre='SSV M1', tipo=Nave.PEQUENA, capacidad_tripulantes=4)
        self.nave2 = Nave.objects.create(nombre='SSV M2', tipo=Nave.MEDIANA, capacidad_tripulantes=8)
        self.mision = Mision.objects.create(nombre='Mision a cerrar', nave=self.nave1)

    def test_finalizar_mision_EXITO_sin_exoplanetas(self):
        # Test caso de éxito: finalizar con éxito sin descubrir exoplanetas
        datos_json = {"id_mision": self.mision.id, "resultado": Mision.EXITO}
        response = self.client.post(self.url, data=json.dumps(datos_json), content_type='application/json')

        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json()['mensaje'], 'Misión finalizada correctamente')
        self.mision.refresh_from_db()
        self.assertEqual(self.mision.estado, Mision.FINALIZADA)
        self.assertEqual(self.mision.resultado, Mision.EXITO)
        self.assertIsNotNone(self.mision.fecha_fin)
        self.assertEqual(Exoplaneta.objects.count(), 0)

    def test_finalizar_mision_EXITO_con_exoplanetas(self):
        # Test caso de éxito: finalizar con éxito y registrar los exoplanetas descubiertos
        datos_json = {
            "id_mision": self.mision.id,
            "resultado": Mision.EXITO,
            "exoplanetas": ["Kepler 442b", "Proxima b"],
        }
        response = self.client.post(self.url, data=json.dumps(datos_json), content_type='application/json')

        self.assertEqual(response.status_code, 200)
        self.mision.refresh_from_db()
        self.assertEqual(self.mision.estado, Mision.FINALIZADA)
        self.assertEqual(self.mision.resultado, Mision.EXITO)
        # Consideración 6: solo se registran exoplanetas en misiones con éxito
        self.assertEqual(Exoplaneta.objects.count(), 2)
        self.assertIn('Kepler 442b', response.json()['exoplanetas_creados'])
        self.assertIn('Proxima b', response.json()['exoplanetas_creados'])

    def test_finalizar_mision_EXITO_fracaso_no_crea_exoplanetas(self):
        # Consideración 6: aunque envíen exoplanetas, si la misión fracasó no se registran
        datos_json = {
            "id_mision": self.mision.id,
            "resultado": Mision.FRACASO,
            "exoplanetas": ["Kepler 442b"],
        }
        response = self.client.post(self.url, data=json.dumps(datos_json), content_type='application/json')

        self.assertEqual(response.status_code, 200)
        self.mision.refresh_from_db()
        self.assertEqual(self.mision.estado, Mision.FINALIZADA)
        self.assertEqual(self.mision.resultado, Mision.FRACASO)
        self.assertEqual(Exoplaneta.objects.count(), 0)

    def test_finalizar_mision_FALLO_ya_finalizada(self):
        # Consideración 4: una misión finalizada no puede modificarse de nuevo
        datos_json = {"id_mision": self.mision.id, "resultado": Mision.EXITO}
        self.client.post(self.url, data=json.dumps(datos_json), content_type='application/json')

        datos_json = {"id_mision": self.mision.id, "resultado": Mision.FRACASO}
        response = self.client.post(self.url, data=json.dumps(datos_json), content_type='application/json')

        self.assertEqual(response.status_code, 400)
        self.assertEqual(response.json()['error'], 'La misión ya está finalizada, no se puede modificar')
        self.mision.refresh_from_db()
        self.assertEqual(self.mision.resultado, Mision.EXITO)

    def test_finalizar_mision_FALLO_resultado_pendiente(self):
        # El resultado debe ser EXITO o FRACASO
        datos_json = {"id_mision": self.mision.id, "resultado": Mision.PENDIENTE}
        response = self.client.post(self.url, data=json.dumps(datos_json), content_type='application/json')

        self.assertEqual(response.status_code, 400)
        self.assertEqual(response.json()['error'], 'El resultado debe ser EXITO o FRACASO')
        self.mision.refresh_from_db()
        self.assertEqual(self.mision.estado, Mision.EN_CURSO)

    def test_finalizar_mision_FALLO_mision_inexistente(self):
        # Test caso de fallo: la misión no existe
        datos_json = {"id_mision": 9999, "resultado": Mision.EXITO}
        response = self.client.post(self.url, data=json.dumps(datos_json), content_type='application/json')

        self.assertEqual(response.status_code, 404)
        self.assertEqual(response.json()['error'], 'Misión no encontrada')

    def test_finalizar_mision_FALLO_sin_id(self):
        # Test caso de fallo: falta el id de la misión
        datos_json = {"resultado": Mision.EXITO}
        response = self.client.post(self.url, data=json.dumps(datos_json), content_type='application/json')

        self.assertEqual(response.status_code, 400)
        self.assertEqual(response.json()['error'], 'Debes indicar el id de la misión')

    def test_finalizar_mision_FALLO_exoplaneta_repetido(self):
        # Test caso de fallo: el mismo exoplaneta aparece dos veces
        datos_json = {
            "id_mision": self.mision.id,
            "resultado": Mision.EXITO,
            "exoplanetas": ["Kepler 442b", "Kepler 442b"],
        }
        response = self.client.post(self.url, data=json.dumps(datos_json), content_type='application/json')

        self.assertEqual(response.status_code, 400)
        self.assertEqual(response.json()['error'], 'El exoplaneta Kepler 442b aparece más de una vez')
        # La misión sigue en curso porque se valida antes de guardar
        self.mision.refresh_from_db()
        self.assertEqual(self.mision.estado, Mision.EN_CURSO)
        self.assertEqual(Exoplaneta.objects.count(), 0)

    def test_finalizar_mision_FALLO_exoplaneta_ya_existe(self):
        # Test caso de fallo: ya existe un exoplaneta con ese nombre
        mision_otra = Mision.objects.create(
            nombre='Mision vieja', nave=self.nave2, estado=Mision.FINALIZADA, resultado=Mision.EXITO
        )
        Exoplaneta.objects.create(nombre='Kepler 442b', mision=mision_otra)

        datos_json = {
            "id_mision": self.mision.id,
            "resultado": Mision.EXITO,
            "exoplanetas": ["Kepler 442b"],
        }
        response = self.client.post(self.url, data=json.dumps(datos_json), content_type='application/json')

        self.assertEqual(response.status_code, 400)
        self.assertEqual(response.json()['error'], 'Ya existe un exoplaneta llamado Kepler 442b')
        self.mision.refresh_from_db()
        self.assertEqual(self.mision.estado, Mision.EN_CURSO)

    def test_finalizar_mision_FALLO_json_invalido(self):
        # Test caso de fallo: el cuerpo de la petición no es un JSON válido
        response = self.client.post(self.url, data='{no es un json', content_type='application/json')

        self.assertEqual(response.status_code, 400)
        self.assertEqual(response.json()['error'], 'JSON inválido')

    def test_finalizar_mision_FALLO_metodo_no_permitido(self):
        # Con GET no se puede finalizar una misión
        response = self.client.get(self.url)

        self.assertEqual(response.status_code, 405)
        self.assertEqual(response.json()['error'], 'Operación no soportada')


# TESTS DEL SERVICIO CONSULTAR TRIPULACION
class PruebasServicioConsultarTripulacion(TestCase):
    def setUp(self):
        self.client = Client()
        self.capitan = Usuario.objects.create(nombre='Capitan', rol=Usuario.CAPITAN)
        self.tripulante = Usuario.objects.create(nombre='Tripulante', rol=Usuario.TRIPULANTE)
        self.nave = Nave.objects.create(nombre='SSV C1', tipo=Nave.PEQUENA, capacidad_tripulantes=4)
        self.mision = Mision.objects.create(nombre='Mision C', nave=self.nave)
        AsignacionTripulacion.objects.create(mision=self.mision, usuario=self.capitan, rol_en_mision=Usuario.CAPITAN)
        AsignacionTripulacion.objects.create(mision=self.mision, usuario=self.tripulante, rol_en_mision=Usuario.TRIPULANTE)

    def test_consultar_tripulacion_EXITO(self):
        # Test caso de éxito: la tripulación con sus roles en la misión
        response = self.client.get(f'/api/consultarTripulacionMision/{self.mision.id}/')

        self.assertEqual(response.status_code, 200)
        self.assertEqual(len(response.json()), 2)
        self.assertEqual(response.json()[0]['nombre'], 'Capitan')
        self.assertEqual(response.json()[0]['rol_en_mision'], Usuario.CAPITAN)
        self.assertEqual(response.json()[1]['nombre'], 'Tripulante')
        self.assertEqual(response.json()[1]['rol_en_mision'], Usuario.TRIPULANTE)

    def test_consultar_tripulacion_FALLO_mision_inexistente(self):
        # Test caso de fallo: la misión no existe
        response = self.client.get('/api/consultarTripulacionMision/9999/')

        self.assertEqual(response.status_code, 404)
        self.assertEqual(response.json()['error'], 'Misión no encontrada')

    def test_consultar_tripulacion_FALLO_metodo_no_permitido(self):
        # Con POST no se puede consultar
        response = self.client.post(f'/api/consultarTripulacionMision/{self.mision.id}/')

        self.assertEqual(response.status_code, 405)
        self.assertEqual(response.json()['error'], 'Operación no soportada')


# TESTS DEL SERVICIO CONSULTAR EXOPLANETAS DEL CAPITAN
class PruebasServicioConsultarExoplanetasCapitan(TestCase):
    def setUp(self):
        self.client = Client()
        # El capitán de la mision1 también participó como tripulante en la mision2
        self.capitan = Usuario.objects.create(nombre='Capitan', rol=Usuario.CAPITAN)
        self.tripulante = Usuario.objects.create(nombre='Tripulante', rol=Usuario.TRIPULANTE)
        self.nave1 = Nave.objects.create(nombre='SSV E1', tipo=Nave.PEQUENA, capacidad_tripulantes=4)
        self.nave2 = Nave.objects.create(nombre='SSV E2', tipo=Nave.MEDIANA, capacidad_tripulantes=8)
        self.nave3 = Nave.objects.create(nombre='SSV E3', tipo=Nave.GRANDE, capacidad_tripulantes=11)

        self.mision1 = Mision.objects.create(
            nombre='Mision 1', nave=self.nave1, estado=Mision.FINALIZADA, resultado=Mision.EXITO
        )
        self.mision2 = Mision.objects.create(
            nombre='Mision 2', nave=self.nave2, estado=Mision.FINALIZADA, resultado=Mision.EXITO
        )
        self.mision3 = Mision.objects.create(
            nombre='Mision 3', nave=self.nave3, estado=Mision.FINALIZADA, resultado=Mision.FRACASO
        )

        # El capitán mandó la mision1 y fue tripulante en la mision2
        AsignacionTripulacion.objects.create(mision=self.mision1, usuario=self.capitan, rol_en_mision=Usuario.CAPITAN)
        AsignacionTripulacion.objects.create(mision=self.mision2, usuario=self.capitan, rol_en_mision=Usuario.TRIPULANTE)
        # Un tripulante participó en la mision1
        AsignacionTripulacion.objects.create(mision=self.mision1, usuario=self.tripulante, rol_en_mision=Usuario.TRIPULANTE)

        Exoplaneta.objects.create(nombre='Planeta 1', mision=self.mision1)
        Exoplaneta.objects.create(nombre='Planeta 2', mision=self.mision1)
        Exoplaneta.objects.create(nombre='Planeta 3', mision=self.mision2)

    def test_consultar_exoplanetas_EXITO(self):
        # Consideración 7: el capitán ve los exoplanetas de las misiones en las que participó como capitán
        response = self.client.get(f'/api/consultarExoplanetasCapitan/{self.capitan.id}/')

        self.assertEqual(response.status_code, 200)
        self.assertEqual(len(response.json()), 2)
        self.assertIn('Planeta 1', response.json()[0]['nombre'])
        self.assertIn('Planeta 2', response.json()[1]['nombre'])

    def test_consultar_exoplanetas_FALLO_solo_cuentan_como_capitan(self):
        # El capitán también fue tripulante en la mision2, pero esos planetas no le aparecen
        nombres = []
        response = self.client.get(f'/api/consultarExoplanetasCapitan/{self.capitan.id}/')
        for exoplaneta in response.json():
            nombres.append(exoplaneta['nombre'])

        self.assertNotIn('Planeta 3', nombres)

    def test_consultar_exoplanetas_FALLO_no_es_capitan(self):
        # Test caso de fallo: el usuario no tiene rango de capitán
        response = self.client.get(f'/api/consultarExoplanetasCapitan/{self.tripulante.id}/')

        self.assertEqual(response.status_code, 400)
        self.assertEqual(response.json()['error'], f'El usuario {self.tripulante.nombre} no tiene rango de capitán')

    def test_consultar_exoplanetas_FALLO_inexistente(self):
        # Test caso de fallo: el usuario no existe
        response = self.client.get('/api/consultarExoplanetasCapitan/9999/')

        self.assertEqual(response.status_code, 404)
        self.assertEqual(response.json()['error'], 'Usuario no encontrado')

    def test_consultar_exoplanetas_FALLO_metodo_no_permitido(self):
        # Con POST no se puede consultar
        response = self.client.post(f'/api/consultarExoplanetasCapitan/{self.capitan.id}/')

        self.assertEqual(response.status_code, 405)
        self.assertEqual(response.json()['error'], 'Operación no soportada')
