# Autos Maipú · Evaluación 4 de Backend

Autos Maipú es una automotriz que ofrece vehículos nuevos y usados. En el catálogo registra marca, modelo, año, precio, estado y fotografía. Cuando un cliente compra, el sistema guarda el precio de ese momento, marca el auto como vendido y muestra la compra en el historial del cliente. La web y la API consultan las mismas tablas de MySQL.

## Ejecutar en Windows

1. Inicia MySQL 8 y comprueba que puedes entrar con el usuario del proyecto (por defecto, `root`). Si es la primera instalación, ejecuta en MySQL:

   ```sql
   CREATE DATABASE IF NOT EXISTS autosDB CHARACTER SET utf8mb4;
   ```

2. Abre PowerShell en la carpeta que contiene `manage.py`. Con Python 3.12 instalado, crea el entorno e instala las dependencias:

   ```powershell
   python -m venv .venv
   .\.venv\Scripts\python.exe -m pip install -r requirements.txt
   ```

3. Tu carpeta de trabajo ya tiene `proyectoautomovil/config_local.py` con la configuración local. **En una copia descargada**, crea ese archivo con estas dos líneas. Sustituye los ejemplos por una clave de Django propia y la contraseña de tu MySQL. Puedes generar la primera con `.\.venv\Scripts\python.exe -c "import secrets; print(secrets.token_urlsafe(50))"`. Mantén este archivo fuera del repositorio.

   ```python
   SECRET_KEY = 'pega-aqui-la-clave-generada'
   DB_PASSWORD = 'tu-contraseña-de-mysql'
   ```

4. Aplica las migraciones existentes y levanta el servidor:

   ```powershell
   .\.venv\Scripts\python.exe manage.py migrate
   .\.venv\Scripts\python.exe manage.py runserver
   ```

La dirección base es `http://127.0.0.1:8000`. Mantén el servidor abierto durante las pruebas.

## Endpoints

Registro y obtención o renovación de tokens son públicos. Para autos y compras envía `Authorization: Bearer <access>`. Las respuestas con contenido están en JSON.

| Método | Ruta | Qué hace | Éxito |
|---|---|---|---|
| POST | `/api/registro/` | Crea una cuenta de cliente con los mismos campos del formulario web. | 201 |
| POST | `/api/token/` | Recibe `username` y `password`. Devuelve `access` y `refresh`. | 200 |
| POST | `/api/token/refresh/` | Recibe `refresh` y devuelve otro `access`. | 200 |
| GET | `/api/autos/` | Lista el catálogo. | 200 |
| POST | `/api/autos/` | Crea un auto y admite una foto. Devuelve el nuevo `id`. | 201 |
| GET | `/api/autos/<id>/` | Consulta un auto por su identificador. | 200 |
| PUT | `/api/autos/<id>/` | Actualiza los datos del auto. Enviar otra foto reemplaza la imagen asociada. | 200 |
| DELETE | `/api/autos/<id>/` | Elimina un auto sin compras. La respuesta queda vacía. | 204 |
| POST | `/api/compras/` | Recibe `{"auto": 1}` con el ID real del auto. Registra la compra a nombre del cliente autenticado. | 201 |
| GET | `/api/compras/` | Devuelve el historial de la cuenta que envió el token. | 200 |

**Campos de auto.** En POST y PUT envía `marca`, `modelo`, `anio`, `precio` y `estado` (`nuevo` o `usado`). Año y precio deben ser enteros mayores que cero. Para adjuntar una foto, usa `form-data` y selecciona un archivo en el campo `imagen` de tipo **File**. Para editar solo los datos, envía los campos obligatorios como JSON y omite `imagen`. La respuesta incluye la ruta de la foto, que puedes abrir añadiéndola a la dirección base. El auto comienza disponible y la compra cambia ese valor.

**Campos de registro.** Envía `username`, `first_name`, `last_name`, `email`, `rut`, `telefono`, `direccion`, `password1` y `password2`. Las contraseñas deben coincidir. Para pedir el token usa la misma clave en el campo `password`.

## Demostración con dos clientes HTTP

**Cliente 1 · Postman.** Importa `Autos_Maipu.postman_collection.json`. En las variables de la colección escribe una contraseña de prueba en `clave`. Para crear otra cuenta usa un `usuario` y un `rut` libres. Ejecuta las solicitudes de cada carpeta en orden:

1. **Cuenta y JWT.** Registra al cliente y pide los tokens. La colección guarda el token de acceso para las solicitudes siguientes. Si ya registraste la cuenta, empieza por **Obtener tokens**.
2. **CRUD de autos.** En **Crear auto con imagen**, abre **Body → form-data** y elige una foto de `imagenes/autos/`. Al enviar, comprueba el **201**, el ID y la ruta de la imagen. En **Editar precio y reemplazar imagen** selecciona una foto distinta y comprueba el nuevo precio y la nueva ruta. Elimina ese auto de prueba y vuelve a consultarlo para obtener **404**. Las siguientes solicitudes prueban precio negativo (**400**) y acceso sin token (**401**).
3. **Compras.** Crea otro auto de prueba, cómpralo y consulta el historial. Repetir la compra o intentar eliminar el auto vendido debe devolver **409**. Si el token caduca, ejecuta **Renovar acceso**.

**Cliente 2 · curl en PowerShell.** Con el servidor activo, copia el valor actual de `access` de Postman y ejecuta estas peticiones desde otra ventana. Utiliza el ID de un auto que siga en el catálogo para consultar su detalle.

```powershell
$token = Read-Host 'Pega el access del cliente'
$api = 'http://127.0.0.1:8000/api'
curl.exe -i -H "Authorization: Bearer $token" "$api/autos/"
$autoId = Read-Host 'ID de un auto del listado'
curl.exe -i -H "Authorization: Bearer $token" "$api/autos/$autoId/"
curl.exe -i "$api/autos/"
```

Las dos primeras respuestas deberían mostrar **200** y datos JSON. La última debería mostrar **401**. Para la evidencia de la pauta captura el método, la ruta, el código HTTP y el cuerpo en ambos clientes. Oculta los tokens y la contraseña en las capturas.

## Para explicar el código en clases

- **¿Qué hace el serializer?** En `appAutos/serializers.py`, `AutoSerializer` comprueba los campos recibidos y transforma el auto en datos que Django REST Framework devuelve como JSON.
- **¿Cómo se decide la operación?** En `appAutos/api.py`, `@api_view` declara los métodos permitidos. En la ruta de colección, GET lista y POST crea. En la ruta con ID, PUT edita y DELETE elimina.
- **¿De dónde salen el comprador y el precio?** El token identifica al cliente y MySQL aporta el precio del auto. En `registrar_compra`, la compra y el cambio de disponibilidad se guardan en una sola transacción. Así, dos clientes que intenten comprar el mismo auto no pueden completar ambas compras.
