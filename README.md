# Proyecto Cristóbal Colón Galáctico

API Back-End desarrollada con **Django** para la gestión integral de misiones espaciales destinadas a la exploración y el descubrimiento de nuevos exoplanetas.

## 1. Descripción del proyecto

### Objetivo principal

El objetivo de la aplicación es proporcionar una API REST capaz de administrar los recursos humanos y materiales de una flota espacial, garantizando las reglas de negocio e integridad de los datos en cada expedición.

### Funcionalidades principales

* **Gestión de usuarios y habilidades:** Administración completa (CRUD) de capitanes y tripulantes, asociando a cada perfil sus características y habilidades (`MISIONES_LARGAS`, `EXPLORADOR_CORTAS_DISTANCIAS`, `CONFLICTIVO`, `COCINERO`, `MANTENIMIENTO`).

* **Gestión de naves espaciales:** Control de flotas clasificadas por tamaño (`PEQUENA`, `MEDIANA` y `GRANDE`), aplicando sus límites de capacidad de tripulación (4, de 8 a 10, y de 11 a 30 tripulantes respectivamente) y el número obligatorio de capitanes (1 capitán en naves pequeñas y medianas; 2 capitanes en naves grandes).

* **Planificación y control de misiones:** Asignación de misiones a naves y tripulaciones disponibles, impidiendo que un capitán o tripulante participe simultáneamente en más de una expedición en curso.

* **Finalización de expediciones y registro de exoplanetas:** Cierre de misiones indicando si han finalizado con éxito o fracaso. Únicamente en las misiones finalizadas con éxito se permite registrar los exoplanetas descubiertos.

* **Consultas operativas:** Listado de la tripulación asignada a una misión con su rol desempeñado y consulta de los exoplanetas descubiertos en expediciones lideradas por un capitán concreto.

* **Generación de datos de prueba:** Comandos personalizados de Django (`manage.py generar_datos`) apoyados en `Faker` para poblar la base de datos con usuarios, características, naves, misiones y exoplanetas.

## 2. Instalación y ejecución

### Requisitos previos

* Python 3.10 o superior

* Git

### Pasos para poner en marcha la aplicación

1. **Clonar el repositorio y acceder al directorio del proyecto:**

```bash
git clone <URL_DEL_REPOSITORIO>
cd Proyecto_Cristobal_Colon_Miguel_Y_Angel/ProyectoCristobalColonGalactico
```

2. **Crear y activar el entorno virtual:**

* En **Windows (PowerShell / CMD)**:

```bash
python -m venv .venv
.venv\Scripts\activate
```

* En **Linux / macOS / Git Bash**:

```bash
python3 -m venv .venv
source .venv/bin/activate
```

3. **Instalar las dependencias del proyecto:**

```bash
pip install -r requirements.txt
```

4. **Aplicar las migraciones de la base de datos:**

```bash
python manage.py makemigrations
python manage.py migrate
```

5. **Cargar los datos de prueba en la base de datos:**

```bash
python manage.py generar_datos
```

6. **Iniciar el servidor de desarrollo:**

```bash
python manage.py runserver
```

La API quedará disponible en `http://127.0.0.1:8103/api/`.

## 3. Documentación de la API

Todas las peticiones y respuestas utilizan el formato `application/json`.

### 3.1. CRUD de Usuarios

#### Obtener todos los usuarios

* **Método HTTP:** `GET`

* **URL:** `/api/obtenerTodosUsuarios/`

* **Parámetros:** Ninguno

* **Ejemplo de respuesta JSON (`200 OK`):**

```json
[
  {
    "id": 1,
    "nombre": "Carlos Mendoza",
    "rol": "CAPITAN",
    "disponible": false,
    "caracteristicas": [
      "MISIONES_LARGAS",
      "MANTENIMIENTO"
    ]
  },
  {
    "id": 2,
    "nombre": "Laura Gómez",
    "rol": "TRIPULANTE",
    "disponible": true,
    "caracteristicas": [
      "COCINERO"
    ]
  }
]
```

#### Obtener un usuario por ID

* **Método HTTP:** `GET`

* **URL:** `/api/obtenerUsuario/<int:id>/`

* **Parámetros de ruta:** `id` (entero, identificador del usuario).

* **Ejemplo de respuesta JSON (`200 OK`):**

```json
{
  "id": 1,
  "nombre": "Carlos Mendoza",
  "rol": "CAPITAN",
  "disponible": false,
  "caracteristicas": [
    "MISIONES_LARGAS",
    "MANTENIMIENTO"
  ]
}
```

* **Ejemplo de respuesta de error (`404 Not Found`):**

```json
{
  "error": "Usuario no encontrado"
}
```

#### Crear un nuevo usuario

* **Método HTTP:** `POST`

* **URL:** `/api/aniadirUsuario/`

* **Parámetros del cuerpo (JSON):**

  * `nombre` *(string, obligatorio)*: Nombre completo del usuario.

  * `rol` *(string, obligatorio)*: `CAPITAN` o `TRIPULANTE`.

  * `caracteristicas` *(array de strings, opcional)*: Valores permitidos: `MISIONES_LARGAS`, `EXPLORADOR_CORTAS_DISTANCIAS`, `CONFLICTIVO`, `COCINERO`, `MANTENIMIENTO`.

* **Ejemplo de petición JSON:**

```json
{
  "nombre": "Cristóbal Colón",
  "rol": "CAPITAN",
  "caracteristicas": [
    "MISIONES_LARGAS",
    "MANTENIMIENTO"
  ]
}
```

* **Ejemplo de respuesta JSON (`201 Created`):**

```json
{
  "mensaje": "Usuario creado correctamente",
  "id": 61,
  "nombre": "Cristóbal Colón",
  "rol": "CAPITAN"
}
```

#### Modificar un usuario existente

* **Método HTTP:** `PUT`

* **URL:** `/api/modificarUsuario/<int:id>/`

* **Parámetros de ruta:** `id` (entero, identificador del usuario).

* **Parámetros del cuerpo (JSON, todos opcionales):**

  * `nombre` *(string)*: Nuevo nombre del usuario.

  * `rol` *(string)*: `CAPITAN` o `TRIPULANTE` (no se permite cambiar si el usuario está en una misión en curso).

  * `caracteristicas` *(array de strings)*: Nueva lista de características que sustituye a las anteriores.

* **Ejemplo de petición JSON:**

```json
{
  "nombre": "Cristóbal Colón Actualizado",
  "rol": "TRIPULANTE",
  "caracteristicas": [
    "COCINERO"
  ]
}
```

* **Ejemplo de respuesta JSON (`200 OK`):**

```json
{
  "mensaje": "Usuario 61 modificado correctamente",
  "id": 61,
  "nombre": "Cristóbal Colón Actualizado",
  "rol": "TRIPULANTE"
}
```

#### Eliminar un usuario

* **Método HTTP:** `DELETE`

* **URL:** `/api/eliminarUsuario/<int:id>/`

* **Parámetros de ruta:** `id` (entero, identificador del usuario).

* **Ejemplo de respuesta JSON (`200 OK`):**

```json
{
  "mensaje": "Usuario eliminado correctamente"
}
```

* **Ejemplo de respuesta de error (`403 Forbidden` si está en una misión en curso):**

```json
{
  "error": "No se puede eliminar un usuario que está en una misión en curso"
}
```

#### Asignar una misión a una nave

* **Método HTTP:** `POST`

* **URL:** `/api/asignarMision/`

* **Parámetros del cuerpo (JSON):**

  * `nombre` *(string, obligatorio)*: Nombre de la misión.

  * `nave_id` *(entero, obligatorio)*: Identificador de la nave. No debe tener ninguna misión en curso.

  * `tripulacion` *(array de objetos, obligatorio)*: Cada objeto contiene:
    * `id_usuario` *(entero)*: Identificador del usuario, que debe estar disponible (sin otras misiones en curso).
    * `rol_en_mision` *(string)*: `CAPITAN` o `TRIPULANTE`. Solo un usuario con rango `CAPITAN` puede ocupar el rol de capitán.

  La tripulación debe cumplir los límites de la nave: una `PEQUENA` admite 4 tripulantes, una `MEDIANA` de 8 a 10 y una `GRANDE` de 11 a 30, además de 1 capitán (2 en el caso de las naves grandes).

* **Ejemplo de petición JSON** (nave pequeña: 1 capitán + 3 tripulantes):

```json
{
  "nombre": "Misión a Proxima Centauri",
  "nave_id": 3,
  "tripulacion": [
    {
      "id_usuario": 1,
      "rol_en_mision": "CAPITAN"
    },
    {
      "id_usuario": 2,
      "rol_en_mision": "TRIPULANTE"
    },
    {
      "id_usuario": 5,
      "rol_en_mision": "TRIPULANTE"
    },
    {
      "id_usuario": 7,
      "rol_en_mision": "TRIPULANTE"
    }
  ]
}
```

* **Ejemplo de respuesta JSON (`201 Created`):**

```json
{
  "mensaje": "Misión asignada correctamente",
  "id_mision": 25,
  "nombre": "Misión a Proxima Centauri",
  "nave": "SSV Santa María",
  "estado": "EN_CURSO",
  "num_tripulantes": 4
}
```

* **Ejemplos de respuestas de error (`400 Bad Request`):**

```json
{
  "error": "La nave SSV Santa María ya tiene una misión en curso"
}
```

```json
{
  "error": "El usuario Laura Gómez ya participa en otra misión en curso"
}
```

```json
{
  "error": "La nave SSV Santa María necesita 2 capitanes"
}
```

* **Ejemplo de respuesta de error (`404 Not Found` si la nave no existe):**

```json
{
  "error": "Nave no encontrada"
}
```

#### Finalizar una misión

* **Método HTTP:** `POST`

* **URL:** `/api/finalizarMision/`

* **Parámetros del cuerpo (JSON):**

  * `id_mision` *(entero, obligatorio)*: Identificador de la misión a cerrar.

  * `resultado` *(string, obligatorio)*: `EXITO` o `FRACASO`.

  * `exoplanetas` *(array de strings, opcional)*: Nombres de los exoplanetas descubiertos. Solo se registran si `resultado` es `EXITO`. Los nombres no pueden repetirse dentro de la petición ni coincidir con exoplanetas ya existentes en la base de datos.

* **Ejemplo de petición JSON:**

```json
{
  "id_mision": 25,
  "resultado": "EXITO",
  "exoplanetas": [
    "Proxima Centauri b"
  ]
}
```

* **Ejemplo de respuesta JSON (`200 OK`):**

```json
{
  "mensaje": "Misión finalizada correctamente",
  "id_mision": 25,
  "nombre": "Misión a Proxima Centauri",
  "estado": "FINALIZADA",
  "resultado": "EXITO",
  "exoplanetas_creados": [
    "Proxima Centauri b"
  ]
}
```

* **Ejemplos de respuestas de error (`400 Bad Request`):**

```json
{
  "error": "La misión ya está finalizada, no se puede modificar"
}
```

```json
{
  "error": "El resultado debe ser EXITO o FRACASO"
}
```

```json
{
  "error": "Ya existe un exoplaneta llamado Proxima Centauri b"
}
```

* **Ejemplo de respuesta de error (`404 Not Found` si la misión no existe):**

```json
{
  "error": "Misión no encontrada"
}
```

#### Consultar la tripulación de una misión

* **Método HTTP:** `GET`

* **URL:** `/api/consultarTripulacionMision/<int:id>/`

* **Parámetros de ruta:** `id` (entero, identificador de la misión).

* **Ejemplo de respuesta JSON (`200 OK`):**

```json
[
  {
    "id_usuario": 1,
    "nombre": "Carlos Mendoza",
    "rol": "CAPITAN",
    "rol_en_mision": "CAPITAN"
  },
  {
    "id_usuario": 2,
    "nombre": "Laura Gómez",
    "rol": "TRIPULANTE",
    "rol_en_mision": "TRIPULANTE"
  }
]
```

* **Ejemplo de respuesta de error (`404 Not Found` si la misión no existe):**

```json
{
  "error": "Misión no encontrada"
}
```

#### Consultar los exoplanetas descubiertos por un capitán

* **Método HTTP:** `GET`

* **URL:** `/api/consultarExoplanetasCapitan/<int:id>/`

* **Parámetros de ruta:** `id` (entero, identificador del usuario). Debe tener rango `CAPITAN`.

* **Nota:** Solo se devuelven los exoplanetas descubiertos en las misiones finalizadas con éxito en las que el usuario participó **con el rol de capitán a bordo**.

* **Ejemplo de respuesta JSON (`200 OK`):**

```json
[
  {
    "id": 5,
    "nombre": "Proxima Centauri b",
    "fecha_descubrimiento": "2026-11-20T09:41:27.123456Z",
    "mision": "Misión a Proxima Centauri"
  }
]
```

* **Ejemplos de respuestas de error (`400 Bad Request` si el usuario no tiene rango de capitán):**

```json
{
  "error": "El usuario Laura Gómez no tiene rango de capitán"
}
```

* **Ejemplo de respuesta de error (`404 Not Found` si el usuario no existe):**

```json
{
  "error": "Usuario no encontrado"
}
```

---

## 4. Pruebas

El proyecto incluye una batería de **74 pruebas automatizadas** escritas con el framework `django.test` del propio Django y ubicadas en el fichero `expediciones/tests.py`. Las pruebas se organizan en 10 clases `TestCase` agrupadas en dos bloques.

### 4.1. Pruebas de los modelos y sus restricciones (25 pruebas)

* **`PruebasModeloNave` (6):** número de capitanes necesarios por tipo de nave, límites de tripulación y validación de la capacidad mediante `full_clean()`, además de la unicidad del nombre.

* **`PruebasModeloMision` (6):** misión sin nave, solo una misión en curso por nave, resultado obligatorio al finalizar, finalización con éxito o fracaso y misión finalizada inmutable.

* **`PruebasModeloAsignacionTripulacion` (5):** tripulante sin rango de capitán, usuario en dos misiones en curso simultáneas, duplicados de usuario en la misma misión y asignaciones a misiones finalizadas.

* **`PruebasModeloExoplaneta` (4):** registro de exoplanetas únicamente en misiones finalizadas con éxito y unicidad del nombre.

* **`PruebasModeloUsuario` (4):** disponibilidad del usuario según sus misiones y relación de características.

### 4.2. Pruebas de la API REST (49 pruebas)

* **`PruebasCRUDUsuario` (14):** creación, consulta, modificación y eliminación de usuarios, validando además los errores de campos, roles inválidos y usuarios en misión en curso.

* **`PruebasServicioAsignarMision` (16):** asignación correcta de la tripulación y todas las reglas de negocio (nave ocupada, usuario ocupado, rango de capitán, capacidad mínima/máxima, capitanes insuficientes, inexistentes, JSON inválido, etc.).

* **`PruebasServicioFinalizarMision` (11):** finalización con éxito o fracaso, registro de exoplanetas, misiones ya finalizadas, resultados inválidos y nombres de exoplaneta repetidos o existentes.

* **`PruebasServicioConsultarTripulacion` (3):** listado de la tripulación con sus roles, misión inexistente y método no permitido.

* **`PruebasServicioConsultarExoplanetasCapitan` (5):** consulta de exoplanetas según la participación como capitán, usuario sin rango de capitán, inexistente y método no permitido.

Cada clase sigue la misma estructura: un método `setUp()` que crea los datos de prueba y métodos de prueba de éxito (`test_..._EXITO`) y de fallo (`test_..._FALLO`) que llaman a los endpoints con `json.dumps` y `content_type='application/json'`, comprobando el código HTTP devuelto y el contenido de la respuesta.

### 4.3. Cómo ejecutar las pruebas

Con el entorno virtual activado y desde el directorio `ProyectoCristobalColonGalactico/`:

```bash
python manage.py test expediciones
```

Django crea una base de datos de prueba aislada (no afecta a la base de datos del proyecto) y muestra el resultado de las 74 pruebas:

```
Ran 74 tests in 0.053s

OK
```

---

## 5. Trabajo realizado

* **Ángel:**
  * **RF1:** Diseño y creación de todos los modelos en Django (`Caracteristica`, `Usuario`, `Nave`, `Mision`, `AsignacionTripulacion`, `Exoplaneta`) y sus validaciones.
  * **RF3.1:** Desarrollo del CRUD completo de usuarios en la API REST (`obtenerTodosUsuarios`, `obtenerUsuario`, `aniadirUsuario`, `modificarUsuario`, `eliminarUsuario`).
  * **Documentación:** Redacción de los apartados 1, 2 y 3.1 del `README.md` (Descripción del proyecto, Instalación y ejecución, y documentación del CRUD de usuarios).

* **Miguel:**
  * **RF2:** Desarrollo de los comandos personalizados y scripts de generación de datos de prueba con `Faker` (`generar_datos`).
  * **RF3:** Desarrollo de los endpoints 2, 3, 4 y 5 (`asignarMision`, `finalizarMision`, `consultarTripulacionMision`, `consultarExoplanetasCapitan`).
  * **RA5:** Desarrollo de la batería de 74 pruebas automatizadas de modelos y API REST (`expediciones/tests.py`).
  * **Documentación:** Redacción de la documentación de los endpoints 3.2 a 3.5 y del apartado 4 (Pruebas) del `README.md`.
