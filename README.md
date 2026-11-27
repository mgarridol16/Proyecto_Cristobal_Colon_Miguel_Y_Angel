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

La API quedará disponible en `http://127.0.0.1:8000/api/`.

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

---

## Reparto de tareas del equipo

* **Ángel:**
  * **RF1:** Diseño y creación de todos los modelos en Django (`Caracteristica`, `Usuario`, `Nave`, `Mision`, `AsignacionTripulacion`, `Exoplaneta`) y sus validaciones.
  * **RF3.1:** Desarrollo del CRUD completo de usuarios en la API REST (`obtenerTodosUsuarios`, `obtenerUsuario`, `aniadirUsuario`, `modificarUsuario`, `eliminarUsuario`).
  * **Documentación:** Redacción de los 3 primeros apartados del `README.md` (Descripción del proyecto, Instalación y ejecución, y Documentación de la API).

* **Miguel:**
  * **RF2:** Desarrollo de los comandos personalizados y scripts de generación de datos de prueba con `Faker` (`generar_datos`).
  * **RF3:** Desarrollo de los endpoints 2,3,4,5.
  * **Documentación:** Redacción de los últimos apartados del `README.md`.