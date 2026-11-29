import json
from django.http import JsonResponse
from django.utils import timezone
from django.views.decorators.csrf import csrf_exempt
from .models import Usuario, Caracteristica, AsignacionTripulacion, Mision, Nave, Exoplaneta

@csrf_exempt
def get_all_usuarios(request):
    if request.method == 'GET':
        usuarios = Usuario.objects.all()
        lista_usuarios = []

        # Recorremos cada usuario para montar el diccionario con sus características
        for usuario in usuarios:
            lista_caracteristicas = []
            for caracteristica in usuario.caracteristicas.all():
                lista_caracteristicas.append(caracteristica.nombre)

            lista_usuarios.append({
                'id': usuario.id,
                'nombre': usuario.nombre,
                'rol': usuario.rol,
                'disponible': usuario.esta_disponible(),
                'caracteristicas': lista_caracteristicas
            })

        return JsonResponse(lista_usuarios, safe=False, status=200)
    else:
        return JsonResponse({'error': 'Operación no soportada'}, status=405)

@csrf_exempt
def get_usuario(request, id):
    if request.method == 'GET':
        try:
            usuario = Usuario.objects.get(id=id)
        except Usuario.DoesNotExist:
            return JsonResponse({'error': 'Usuario no encontrado'}, status=404)

        lista_caracteristicas = []
        for caracteristica in usuario.caracteristicas.all():
            lista_caracteristicas.append(caracteristica.nombre)

        datos_usuario = {
            'id': usuario.id,
            'nombre': usuario.nombre,
            'rol': usuario.rol,
            'disponible': usuario.esta_disponible(),
            'caracteristicas': lista_caracteristicas
        }

        return JsonResponse(datos_usuario, status=200)
    else:
        return JsonResponse({'error': 'Operación no soportada'}, status=405)


@csrf_exempt
def add_usuario(request):
    if request.method == 'POST':
        try:
            datos = json.loads(request.body)
        except json.JSONDecodeError:
            return JsonResponse({'error': 'JSON inválido'}, status=400)

        nombre = datos.get('nombre')
        rol = datos.get('rol')
        caracteristicas_enviadas = datos.get('caracteristicas', [])

        # Comprobar campos obligatorios
        if not nombre or not rol:
            return JsonResponse({'error': 'Los campos nombre y rol son obligatorios'}, status=400)

        # Validar rol
        roles_validos = [Usuario.CAPITAN, Usuario.TRIPULANTE]
        if rol not in roles_validos:
            return JsonResponse({'error': 'Rol no válido. Debe ser CAPITAN o TRIPULANTE'}, status=400)
        #buscar caracteristicas para asignarlas al usuario
        objetos_caracteristicas = []
        for nombre_caract in caracteristicas_enviadas:
            try:
                caract_obj = Caracteristica.objects.get(nombre=nombre_caract)
                objetos_caracteristicas.append(caract_obj)
            except Caracteristica.DoesNotExist:
                return JsonResponse({'error': f'La característica {nombre_caract} no existe'}, status=400)

        # Creamos el usuario y le asignamos sus características ManyToMany
        usuario = Usuario.objects.create(nombre=nombre, rol=rol)
        for caract_obj in objetos_caracteristicas:
            usuario.caracteristicas.add(caract_obj)

        return JsonResponse({
            'mensaje': 'Usuario creado correctamente',
            'id': usuario.id,
            'nombre': usuario.nombre,
            'rol': usuario.rol
        }, status=201)
    else:
        return JsonResponse({'error': 'Operación no soportada'}, status=405)

@csrf_exempt
def update_usuario(request, id):
    if request.method == 'PUT':
        try:
            usuario = Usuario.objects.get(id=id)
        except Usuario.DoesNotExist:
            return JsonResponse({'error': 'Usuario no encontrado'}, status=404)

        try:
            datos = json.loads(request.body)
        except json.JSONDecodeError:
            return JsonResponse({'error': 'JSON inválido'}, status=400)

        # Si envían un rol nuevo, comprobamos que sea válido y que no esté en una misión en curso
        if 'rol' in datos:
            nuevo_rol = datos['rol']
            if nuevo_rol not in [Usuario.CAPITAN, Usuario.TRIPULANTE]:
                return JsonResponse({'error': 'Rol no válido. Debe ser CAPITAN o TRIPULANTE'}, status=400)
            if not usuario.esta_disponible() and nuevo_rol != usuario.rol:
                return JsonResponse({'error': 'No se puede cambiar el rol de un usuario que está en una misión en curso'}, status=400)
            usuario.rol = nuevo_rol

        # Actualizar nombre
        usuario.nombre = datos.get('nombre', usuario.nombre)

        # Si envían lista de características,reemplazar anteriores por nuevas
        if 'caracteristicas' in datos:
            objetos_caracteristicas = []
            for nombre_caract in datos['caracteristicas']:
                try:
                    caract_obj = Caracteristica.objects.get(nombre=nombre_caract)
                    objetos_caracteristicas.append(caract_obj)
                except Caracteristica.DoesNotExist:
                    return JsonResponse({'error': f'La característica {nombre_caract} no existe'}, status=400)

            usuario.caracteristicas.clear()
            for caract_obj in objetos_caracteristicas:
                usuario.caracteristicas.add(caract_obj)

        usuario.save()

        return JsonResponse({
            'mensaje': f'Usuario {usuario.id} modificado correctamente',
            'id': usuario.id,
            'nombre': usuario.nombre,
            'rol': usuario.rol
        }, status=200)
    else:
        return JsonResponse({'error': 'Operación no soportada'}, status=405)

@csrf_exempt
def delete_usuario(request, id):
    if request.method == 'DELETE':
        try:
            usuario = Usuario.objects.get(id=id)
        except Usuario.DoesNotExist:
            return JsonResponse({'error': 'Usuario no encontrado'}, status=404)

        #comprobar si el usuario esta en una misión en curso
        en_mision_activa = AsignacionTripulacion.objects.filter(
            usuario=usuario,
            mision__estado=Mision.EN_CURSO
        ).exists()

        if en_mision_activa:
            return JsonResponse({'error': 'No se puede eliminar un usuario que está en una misión en curso'}, status=403)

        usuario.delete()
        return JsonResponse({'mensaje': 'Usuario eliminado correctamente'}, status=200)
    else:
        return JsonResponse({'error': 'Operación no soportada'}, status=405)



@csrf_exempt
def asignar_mision(request):
    if request.method == 'POST':
        try:
            datos = json.loads(request.body)
        except json.JSONDecodeError:
            return JsonResponse({'error': 'JSON inválido'}, status=400)

        nombre = datos.get('nombre')
        nave_id = datos.get('nave_id')
        tripulacion = datos.get('tripulacion', [])

        if not nombre:
            return JsonResponse({'error': 'El nombre de la misión es obligatorio'}, status=400)

        if not nave_id:
            return JsonResponse({'error': 'Debes indicar la nave (nave_id) de la misión'}, status=400)

        try:
            nave = Nave.objects.get(id=nave_id)
        except Nave.DoesNotExist:
            return JsonResponse({'error': 'Nave no encontrada'}, status=404)

        if Mision.objects.filter(nave=nave, estado=Mision.EN_CURSO).exists():
            return JsonResponse({'error': f'La nave {nave.nombre} ya tiene una misión en curso'}, status=400)

        if not tripulacion:
            return JsonResponse({'error': 'Debes indicar la tripulación de la misión'}, status=400)

        num_tripulantes = 0
        num_capitanes = 0
        ids_repetidos = []

        for miembro in tripulacion:
            id_usuario = miembro.get('id_usuario')
            rol_mision = miembro.get('rol_en_mision')

            if id_usuario in ids_repetidos:
                return JsonResponse({'error': f'El usuario {id_usuario} aparece más de una vez en la tripulación'}, status=400)
            ids_repetidos.append(id_usuario)

            try:
                usuario = Usuario.objects.get(id=id_usuario)
            except Usuario.DoesNotExist:
                return JsonResponse({'error': f'El usuario {id_usuario} no existe'}, status=404)

            roles_validos = [Usuario.CAPITAN, Usuario.TRIPULANTE]
            if rol_mision not in roles_validos:
                return JsonResponse({'error': 'El rol_en_mision debe ser CAPITAN o TRIPULANTE'}, status=400)

            if rol_mision == Usuario.CAPITAN and usuario.rol != Usuario.CAPITAN:
                return JsonResponse({'error': f'El usuario {usuario.nombre} no tiene rango de capitán'}, status=400)

            if not usuario.esta_disponible():
                return JsonResponse({'error': f'El usuario {usuario.nombre} ya participa en otra misión en curso'}, status=400)

            num_tripulantes = num_tripulantes + 1

            if rol_mision == Usuario.CAPITAN:
                num_capitanes = num_capitanes + 1

        if num_tripulantes < nave.minimo_tripulantes():
            return JsonResponse({'error': f'La nave {nave.nombre} necesita al menos {nave.minimo_tripulantes()} tripulantes'}, status=400)

        if num_tripulantes > nave.maximo_tripulantes():
            return JsonResponse({'error': f'La nave {nave.nombre} admite como máximo {nave.maximo_tripulantes()} tripulantes'}, status=400)

        if num_capitanes < nave.capitanes_necesarios():
            return JsonResponse({'error': f'La nave {nave.nombre} necesita {nave.capitanes_necesarios()} capitanes'}, status=400)

        mision = Mision.objects.create(
            nombre=nombre,
            nave=nave,
            estado=Mision.EN_CURSO,
            resultado=Mision.PENDIENTE,
        )

        for miembro in tripulacion:
            usuario = Usuario.objects.get(id=miembro['id_usuario'])
            AsignacionTripulacion.objects.create(
                mision=mision,
                usuario=usuario,
                rol_en_mision=miembro['rol_en_mision'],
            )

        return JsonResponse({
            'mensaje': 'Misión asignada correctamente',
            'id_mision': mision.id,
            'nombre': mision.nombre,
            'nave': nave.nombre,
            'estado': mision.estado,
            'num_tripulantes': num_tripulantes
        }, status=201)
    else:
        return JsonResponse({'error': 'Operación no soportada'}, status=405)



@csrf_exempt
def finalizar_mision(request):
    if request.method == 'POST':
        try:
            datos = json.loads(request.body)
        except json.JSONDecodeError:
            return JsonResponse({'error': 'JSON inválido'}, status=400)

        id_mision = datos.get('id_mision')
        resultado = datos.get('resultado')
        exoplanetas = datos.get('exoplanetas', [])

        if not id_mision:
            return JsonResponse({'error': 'Debes indicar el id de la misión'}, status=400)

        try:
            mision = Mision.objects.get(id=id_mision)
        except Mision.DoesNotExist:
            return JsonResponse({'error': 'Misión no encontrada'}, status=404)

        if mision.estado == Mision.FINALIZADA:
            return JsonResponse({'error': 'La misión ya está finalizada, no se puede modificar'}, status=400)
        resultados_validos = [Mision.EXITO, Mision.FRACASO]
        if resultado not in resultados_validos:
            return JsonResponse({'error': 'El resultado debe ser EXITO o FRACASO'}, status=400)

        # Antes de modificar la misión, comprobamos que los nombres de exoplaneta sean válidos
        if resultado == Mision.EXITO:
            nombres_repetidos = []
            for nombre_planeta in exoplanetas:
                if nombre_planeta in nombres_repetidos:
                    return JsonResponse({'error': f'El exoplaneta {nombre_planeta} aparece más de una vez'}, status=400)

                nombres_repetidos.append(nombre_planeta)

                if Exoplaneta.objects.filter(nombre=nombre_planeta).exists():
                    return JsonResponse({'error': f'Ya existe un exoplaneta llamado {nombre_planeta}'}, status=400)

        mision.estado = Mision.FINALIZADA
        mision.resultado = resultado
        mision.fecha_fin = timezone.now()
        mision.save()

        exoplanetas_creados = []

        if resultado == Mision.EXITO:
            for nombre_planeta in exoplanetas:
                exoplaneta = Exoplaneta.objects.create(nombre=nombre_planeta, mision=mision)
                exoplanetas_creados.append(exoplaneta.nombre)

        return JsonResponse({
            'mensaje': 'Misión finalizada correctamente',
            'id_mision': mision.id,
            'nombre': mision.nombre,
            'estado': mision.estado,
            'resultado': mision.resultado,
            'exoplanetas_creados': exoplanetas_creados
        }, status=200)
    else:
        return JsonResponse({'error': 'Operación no soportada'}, status=405)



@csrf_exempt
def consultar_tripulacion_mision(request, id):
    if request.method == 'GET':
        try:
            mision = Mision.objects.get(id=id)
        except Mision.DoesNotExist:
            return JsonResponse({'error': 'Misión no encontrada'}, status=404)

        lista_tripulacion = []
        for asignacion in mision.asignaciones.all():
            lista_tripulacion.append({
                'id_usuario': asignacion.usuario.id,
                'nombre': asignacion.usuario.nombre,
                'rol': asignacion.usuario.rol,
                'rol_en_mision': asignacion.rol_en_mision
            })

        return JsonResponse(lista_tripulacion, safe=False, status=200)
    else:
        return JsonResponse({'error': 'Operación no soportada'}, status=405)



@csrf_exempt
def consultar_exoplanetas_capitan(request, id):
    if request.method == 'GET':
        try:
            capitan = Usuario.objects.get(id=id)
        except Usuario.DoesNotExist:
            return JsonResponse({'error': 'Usuario no encontrado'}, status=404)

        if capitan.rol != Usuario.CAPITAN:
            return JsonResponse({'error': f'El usuario {capitan.nombre} no tiene rango de capitán'}, status=400)

        # Solo cuentan las misiones en las que participó con rol de capitán
        exoplanetas = Exoplaneta.objects.filter(
            mision__asignaciones__usuario=capitan,
            mision__asignaciones__rol_en_mision=Usuario.CAPITAN
        )

        lista_exoplanetas = []
        for exoplaneta in exoplanetas:
            lista_exoplanetas.append({
                'id': exoplaneta.id,
                'nombre': exoplaneta.nombre,
                'fecha_descubrimiento': exoplaneta.fecha_descubrimiento,
                'mision': exoplaneta.mision.nombre
            })

        return JsonResponse(lista_exoplanetas, safe=False, status=200)
    else:
        return JsonResponse({'error': 'Operación no soportada'}, status=405)
