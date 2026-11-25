import json
from django.http import JsonResponse
from django.views.decorators.csrf import csrf_exempt
from .models import Usuario, Caracteristica, AsignacionTripulacion, Mision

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