# 📋 CHANGELOG — Café Nova

Historial de cambios del Sistema de Gestión Café Nova.

El formato sigue las recomendaciones de [Keep a Changelog](https://keepachangelog.com/),
y el proyecto usa [versionado semántico](https://semver.org/lang/es/) (MAJOR.MINOR.PATCH).

---

## [1.5.0] — 2026-06-12 · "Refactor y seguridad"

### Agregado
- **Hash SHA-256 con salt** para todas las contraseñas en `usuarios.json`.
  Antes se guardaban en texto plano, ahora se hashean con un salt único
  por usuario usando el módulo `hashlib` de Python (sin librerías externas).
- Función `hashear_clave()` y `verificar_clave()` en `utils.py`.
- `CHANGELOG.md` (este archivo) para registrar la evolución del proyecto.

### Cambiado
- **Refactor de `pedidos.py`**: el módulo ya no duplica las funciones
  `cargar_json`, `guardar_json`, `generar_id` ni los colores. Ahora
  importa todo desde `utils.py`. Se mantuvieron aliases (`_cargar`,
  `_guardar`, etc.) para no romper las cientos de llamadas existentes.
- **Envío de correo unificado**: antes la lógica SMTP estaba duplicada
  en `clientes.py` y `pedidos.py`. Ahora vive solo en
  `clientes.enviar_factura()`, y `pedidos.enviar_factura_pedido()`
  arma el HTML y delega el envío.
- **`validar_correo()` mejorada**: ahora usa una expresión regular
  más estricta que rechaza casos como `ana@@gmail.com`, `ana@gmail` o
  `@gmail.com` que la versión anterior aceptaba por error.

### Seguridad
- Las contraseñas ya no se pueden leer del archivo JSON. Aunque alguien
  acceda al archivo, solo verá hashes que no se pueden revertir.

---

## [1.4.0] — 2026-06-11 · "Polish para la defensa"

### Agregado
- Exportación del cierre de caja a **CSV** (lo abre Excel directo).
  Cada cierre genera un archivo `datos/cierres_excel/cierre_DD-MM-YYYY.csv`.
- Botón **"Cerrar"** en la ventana de Configuración (antes había que usar la X).
- Checkbox **"Mostrar contraseña"** al cambiar la clave de un rol,
  para verificar que se escribió bien antes de guardar.
- **Precio unitario** en la factura HTML del correo. Antes mostraba
  solo `producto x6 → $1.50`, ahora tiene 4 columnas:
  Producto / Cantidad / P. unitario / Subtotal.

### Cambiado
- Tamaño de la ventana principal ajustado para mostrar los 8 botones
  del Admin sin huecos entre ellos.

---

## [1.3.0] — 2026-06-10 · "Responsive"

### Agregado
- Función `ajustar_ventana()` en `utils.py` que centra cualquier ventana
  en la pantalla y la ajusta al monitor. Reemplaza el clásico
  `geometry("400x500")` fijo.
- Comportamiento responsive en TODAS las ventanas del sistema:
  login, menú principal, configuración, caja, clientes, productos, pedidos.
- Las ventanas se pueden redimensionar (antes estaban bloqueadas).
- Tamaño mínimo de seguridad para que ninguna ventana sea ilegible.

### Cambiado
- En pantallas chicas (laptop 13", netbooks), las ventanas se encogen
  automáticamente al 90% de la pantalla para que siempre quepan completas.

---

## [1.2.0] — 2026-06-09 · "Panel de administración"

### Agregado
- **Botón 8 "Configuración"** (solo visible para Admin) con dos pestañas:
  - **Correo de envío**: configurar el Gmail y la contraseña de aplicación
    que manda las facturas. Antes había que editar un archivo `.py` a mano.
  - **Contraseñas**: el Admin puede cambiar las claves de los demás roles
    desde la interfaz, sin tocar el JSON.
- Migración de la configuración del correo de `config_correo.py` (código)
  a `datos/config_correo.json` (datos), que sí se puede editar desde el programa.

### Eliminado
- Archivo `Script/config_correo.py` (reemplazado por el JSON).

---

## [1.1.0] — 2026-06-08 · "Cerrar sesión sin reabrir"

### Agregado
- Función `main()` ahora es un bucle login → menú → login.
  Permite cambiar de usuario sin cerrar el programa.
- Botón **"Cerrar sesión"** en el menú principal (vuelve al login).
- Botón **"Salir del programa"** (cierra todo con `sys.exit`).
- Botón **"Salir"** en la ventana de login.

---

## [1.0.0] — 2026-06-07 · "Primera versión funcional"

### Agregado
- Sistema de login con 4 roles: Admin, Cliente, Mesero, Cajero.
- Diccionario `PERMISOS` que controla qué botones ve cada rol.
- El **Cliente** entra sin contraseña (botón verde). Los demás piden clave.
- Importaciones tolerantes en `main.py` (try/except) para que el sistema
  funcione aunque algún módulo del equipo no esté listo todavía.
- Módulos: `productos`, `pedidos`, `clientes`, `caja`.
- Envío de facturas por correo con `smtplib` y Gmail SMTP.
- Factura en HTML con diseño y adjunto.
- Control de caja con cierre del día guardado en `cierres.json`.
- Almacenamiento de datos en archivos JSON dentro de `datos/`.
- Trabajo en equipo con Git y GitHub.

### Decisiones de diseño
- **Solo librerías estándar de Python** (sin `pip install`), porque la
  computadora de desarrollo tiene bloqueado pip por Device Guard.
- **Tkinter** para la interfaz (viene con Python).
- **JSON** para persistencia (legible por humanos, fácil de depurar).
- **Convención PEP 8**: constantes en MAYÚSCULAS, funciones en minúsculas.

---

## Mejoras pendientes (no implementadas)

Cosas que se podrían mejorar en futuras versiones:

- Migrar de JSON a **SQLite** para integridad referencial.
- **Backups automáticos** diarios de los archivos JSON.
- **Tests unitarios** con pytest.
- **Logging real** con el módulo `logging` (actualmente usa `print`).
- **Type hints** en todas las funciones.
- **Refactor a Programación Orientada a Objetos** (clases).
- **Internacionalización** (i18n) para soportar otros idiomas.
- Reenvío manual de facturas desde el historial.
- Mapa visual de mesas ocupadas/libres en colores.

---

## Equipo

- **Estudiante 1**: documentación del proyecto.
- **Estudiante 2**: `utils.py`, `login.py`, `main.py`, `configuracion.py`.
- **Estudiante 3**: `productos.py`, `pedidos.py`.
- **Estudiante 4**: `clientes.py`, `caja.py`.
- **Estudiante 5**: diseño visual y presentación.
