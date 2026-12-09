# Tienda de cómics

Aplicación Django para una tienda de cómics. Tiene catálogo público, cuentas de usuario, reservas con control de stock y comprobante, una API REST pública de lectura y una API privada con JWT para operar con reservas y stock.

**URL pública:** https://hgabrielbenavides.pythonanywhere.com

## Integrantes

- Gabriel Benavides Ramirez (GitHub: [HGabriel-Academic](https://github.com/HGabriel-Academic))

## Ejecutar en local

```bash
git clone [https://github.com/HGabriel-Academic/SUMATIVA3_C1_GBR.git](https://github.com/HGabriel-Academic/SUMATIVA3_C1_GBR.git)
cd SUMATIVA3_C1_GBR
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
python manage.py migrate
python manage.py runserver
```

El sitio queda en http://127.0.0.1:8000. Sin variables de entorno el proyecto funciona en modo desarrollo, con `DEBUG` activo.

Para probar la configuración de producción:

```bash
export DJANGO_DEBUG=0
export DJANGO_SECRET_KEY="una-clave-larga-de-prueba"
python manage.py check --deploy
```

Pruebas automatizadas:

```bash
python manage.py test catalogo
```

## Configuración por variables de entorno

| Variable | Qué controla |
|---|---|
| `DJANGO_DEBUG` | Modo depuración (`0` lo desactiva) |
| `DJANGO_SECRET_KEY` | Clave secreta del proyecto |
| `DJANGO_ALLOWED_HOSTS` | Dominios permitidos, separados por coma |
| `DJANGO_CSRF_TRUSTED_ORIGINS` | Orígenes confiables para formularios con HTTPS |

La clave del servidor no está en el repositorio. Se define solo en el archivo WSGI del servidor.

## Usuarios de prueba

Contraseña de todos: `Inacap.2026`

| Usuario | Grupo | Staff | Superusuario |
|---|---|---|---|
| admin | Ninguno | Sí | Sí |
| tienda | Tienda | Sí | No |
| cliente1 | Ninguno | No | No |
| cliente2 | Ninguno | No | No |

## Rutas del sitio

| Ruta | Qué hace |
|---|---|
| `/` | Catálogo con búsqueda por título y filtro por editorial |
| `/comics/<id>/` | Detalle de un cómic |
| `/comics/<id>/reservar/` | Reservar un cómic (exige sesión) |
| `/reservas/<código>/comprobante/` | Comprobante de una reserva propia |
| `/registro/` | Crear una cuenta |
| `/entrar/` | Iniciar sesión |
| `/salir/` | Cerrar sesión |
| `/mis-reservas/` | Reservas de la cuenta con sesión iniciada |
| `/admin/` | Panel de administración |

## API REST

Base: `https://hgabrielbenavides.pythonanywhere.com`

| Método | Ruta | Token | Qué hace |
|---|---|---|---|
| GET | `/api/editoriales/` | No | Lista las editoriales |
| GET | `/api/editoriales/{id}/` | No | Detalle de una editorial |
| GET | `/api/comics/` | No | Lista los cómics disponibles. Admite `?editorial=ID` y `?buscar=TEXTO`, combinables |
| GET | `/api/comics/{id}/` | No | Detalle de un cómic disponible. 404 si no existe o no está disponible |
| POST | `/api/token/` | No | Entrega el token de acceso (30 minutos) y el de renovación |
| POST | `/api/token/refresh/` | No | Renueva el token de acceso |
| GET | `/api/reservas/` | Sí | Lista solo las reservas propias, de la más reciente a la más antigua |
| GET | `/api/reservas/{id}/` | Sí | Detalle de una reserva propia. Una ajena responde 404 |
| POST | `/api/reservas/` | Sí | Crea una reserva a nombre del dueño del token |
| PATCH | `/api/comics/{id}/` | Sí, solo staff | Modifica precio, stock o disponibilidad de un cómic |

### Códigos de respuesta

- Sin token, o con token vencido, las rutas privadas responden 401.
- Una cuenta sin permiso de staff que intenta hacer PATCH recibe 403.
- Una reserva que no cumple las reglas responde 400 con un mensaje que explica el error.
- Ninguna ruta permite eliminar registros (405), y las reservas no se modifican por la API.
- El staff con token ve también los cómics no disponibles. El público solo ve los disponibles.

### Reglas de las reservas

- Cantidad entre 1 y 3.
- RUT con formato y dígito verificador válidos, por ejemplo `12.345.678-5`.
- La cantidad no puede superar el stock, que se descuenta al reservar.
- No se puede reservar un cómic agotado o no disponible.
- El nombre y el correo de la reserva se toman de la cuenta. El dueño se toma del token, no de los datos enviados. La cuenta debe tener correo registrado.

### Ejemplos con curl

Catálogo público filtrado por editorial y título:

```bash
curl "[https://hgabrielbenavides.pythonanywhere.com/api/comics/?editorial=2&buscar=batman](https://hgabrielbenavides.pythonanywhere.com/api/comics/?editorial=2&buscar=batman)"
```

Obtener los tokens:

```bash
curl -X POST [https://hgabrielbenavides.pythonanywhere.com/api/token/](https://hgabrielbenavides.pythonanywhere.com/api/token/) \
  -H "Content-Type: application/json" \
  -d '{"username": "cliente1", "password": "Inacap.2026"}'
```

La respuesta trae `access` y `refresh`. Reemplaza `TOKEN_DE_ACCESO` en los siguientes ejemplos por el valor de `access`. Dura 30 minutos.

Renovar el token de acceso:

```bash
curl -X POST [https://hgabrielbenavides.pythonanywhere.com/api/token/refresh/](https://hgabrielbenavides.pythonanywhere.com/api/token/refresh/) \
  -H "Content-Type: application/json" \
  -d '{"refresh": "TOKEN_DE_RENOVACION"}'
```

Listar mis reservas:

```bash
curl [https://hgabrielbenavides.pythonanywhere.com/api/reservas/](https://hgabrielbenavides.pythonanywhere.com/api/reservas/) \
  -H "Authorization: Bearer TOKEN_DE_ACCESO"
```

Crear una reserva:

```bash
curl -X POST [https://hgabrielbenavides.pythonanywhere.com/api/reservas/](https://hgabrielbenavides.pythonanywhere.com/api/reservas/) \
  -H "Authorization: Bearer TOKEN_DE_ACCESO" \
  -H "Content-Type: application/json" \
  -d '{"comic": 1, "cantidad": 2, "rut": "12.345.678-5"}'
```

Reponer stock (solo staff, con el token del usuario `tienda`):

```bash
curl -X PATCH [https://hgabrielbenavides.pythonanywhere.com/api/comics/2/](https://hgabrielbenavides.pythonanywhere.com/api/comics/2/) \
  -H "Authorization: Bearer TOKEN_DE_ACCESO" \
  -H "Content-Type: application/json" \
  -d '{"stock": 10}'
```

## Despliegue

La aplicación está publicada en PythonAnywhere con HTTPS. En el servidor el modo depuración está desactivado, la clave secreta y los hosts se leen desde variables de entorno, y las cookies de sesión y CSRF son seguras.