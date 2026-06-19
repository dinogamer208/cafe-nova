# ============================================================
#  database.py — Capa de acceso a la base de datos SQLite
# ============================================================
#  Este módulo es el ÚNICO que habla con SQLite. El resto del
#  proyecto llama a sus funciones sin saber que hay una DB
#  por debajo.
#
#  Ventajas de esta arquitectura:
#    · Si mañana se cambia de SQLite a MySQL, solo se toca
#      este archivo.
#    · El SQL queda concentrado en un solo lugar (más fácil
#      de auditar y mantener).
#    · Los demás módulos siguen viéndolo como "funciones que
#      cargan y guardan datos", igual que antes con JSON.
#
#  Estructura:
#    1. Conexión y helpers internos
#    2. Operaciones de USUARIOS
#    3. Operaciones de PRODUCTOS
#    4. Operaciones de CLIENTES
#    5. Operaciones de MESAS
#    6. Operaciones de PEDIDOS (con sus items)
#    7. Operaciones de CIERRES
#    8. Operaciones de CONFIG_CORREO
# ============================================================

import os
import sqlite3
from contextlib import contextmanager


# ── Ruta de la DB ───────────────────────────────────────────
RUTA_DB = os.path.join("datos", "cafenova.db")


# ════════════════════════════════════════════════════════════
#  1. CONEXIÓN Y HELPERS INTERNOS
# ════════════════════════════════════════════════════════════

@contextmanager
def conexion():
    """
    Context manager para manejar la conexión a la DB.

    Se usa con 'with' para asegurar que la conexión SIEMPRE se
    cierra, aunque ocurra un error. Antes de cerrarla hace commit
    de los cambios automáticamente.

    Uso típico:
        with conexion() as con:
            con.execute("INSERT INTO ...")
            con.execute("UPDATE ...")
        # Aquí ya se hizo commit y se cerró la conexión

    ¿Por qué un context manager? Si abrimos y cerramos a mano,
    es muy fácil olvidar el close() y dejar la DB bloqueada.
    Con 'with' eso no puede pasar.
    """
    con = sqlite3.connect(RUTA_DB)
    # row_factory hace que las filas se comporten como diccionarios:
    # podemos acceder a las columnas por nombre (row["nombre"]) en
    # vez de por índice (row[0]). Mucho más legible.
    con.row_factory = sqlite3.Row
    # Activar claves foráneas (apagadas por defecto en SQLite).
    con.execute("PRAGMA foreign_keys = ON")
    try:
        yield con
        con.commit()
    except Exception:
        # Si algo falla, deshacemos los cambios pendientes
        con.rollback()
        raise
    finally:
        con.close()


def _fila_a_dict(fila):
    """Convierte una sqlite3.Row a un dict normal de Python."""
    if fila is None:
        return None
    return {k: fila[k] for k in fila.keys()}


def _filas_a_lista(filas):
    """Convierte una lista de sqlite3.Row a una lista de dicts."""
    return [_fila_a_dict(f) for f in filas]


# ════════════════════════════════════════════════════════════
#  2. USUARIOS
# ════════════════════════════════════════════════════════════

def obtener_usuarios():
    """Devuelve todos los usuarios como lista de dicts."""
    with conexion() as con:
        filas = con.execute(
            "SELECT id, usuario, clave_hash, rol FROM usuarios"
        ).fetchall()
        return _filas_a_lista(filas)


def obtener_usuario_por_rol(rol):
    """
    Devuelve el primer usuario que tiene el rol indicado.

    Lo usamos en login.py: el usuario elige un rol con un botón,
    y necesitamos el hash de la clave de ese rol para verificar.
    """
    with conexion() as con:
        fila = con.execute(
            "SELECT id, usuario, clave_hash, rol FROM usuarios WHERE rol = ?",
            (rol,)
        ).fetchone()
        return _fila_a_dict(fila)


def actualizar_clave_rol(rol, nuevo_hash):
    """
    Cambia la contraseña de un rol específico.

    La usa configuracion.py cuando el Admin cambia una clave
    desde el botón 8. El parámetro 'nuevo_hash' YA debe venir
    hasheado (no lo hashea esta función — eso es trabajo de utils).
    """
    with conexion() as con:
        con.execute(
            "UPDATE usuarios SET clave_hash = ? WHERE rol = ?",
            (nuevo_hash, rol)
        )


# ════════════════════════════════════════════════════════════
#  3. PRODUCTOS
# ════════════════════════════════════════════════════════════

def obtener_productos(solo_disponibles=False):
    """
    Devuelve los productos. Si solo_disponibles=True, filtra los
    que están marcados como disponibles (útil para mostrar el menú).
    """
    sql = "SELECT id, nombre, precio, categoria, disponible FROM productos"
    if solo_disponibles:
        sql += " WHERE disponible = 1"
    sql += " ORDER BY categoria, nombre"
    with conexion() as con:
        return _filas_a_lista(con.execute(sql).fetchall())


def crear_producto(nombre, precio, categoria=None):
    """
    Inserta un nuevo producto y devuelve su id.

    La DB valida que precio >= 0 (CHECK en el schema).
    Si pones precio negativo, levanta sqlite3.IntegrityError.
    """
    with conexion() as con:
        cur = con.execute(
            "INSERT INTO productos (nombre, precio, categoria) VALUES (?, ?, ?)",
            (nombre, precio, categoria)
        )
        return cur.lastrowid


def actualizar_producto(id_producto, nombre=None, precio=None,
                        categoria=None, disponible=None):
    """
    Actualiza los campos de un producto. Solo cambia los que
    no son None (los demás se quedan como estaban).
    """
    cambios = []
    valores = []
    if nombre is not None:
        cambios.append("nombre = ?")
        valores.append(nombre)
    if precio is not None:
        cambios.append("precio = ?")
        valores.append(precio)
    if categoria is not None:
        cambios.append("categoria = ?")
        valores.append(categoria)
    if disponible is not None:
        cambios.append("disponible = ?")
        valores.append(1 if disponible else 0)

    if not cambios:
        return  # No hay nada que actualizar

    valores.append(id_producto)
    sql = f"UPDATE productos SET {', '.join(cambios)} WHERE id = ?"
    with conexion() as con:
        con.execute(sql, valores)


def eliminar_producto(id_producto):
    """Borra un producto por id."""
    with conexion() as con:
        con.execute("DELETE FROM productos WHERE id = ?", (id_producto,))


# ════════════════════════════════════════════════════════════
#  4. CLIENTES
# ════════════════════════════════════════════════════════════

def obtener_clientes():
    """Devuelve todos los clientes ordenados por nombre."""
    with conexion() as con:
        filas = con.execute(
            "SELECT id, nombre, correo, telefono, fecha_registro "
            "FROM clientes ORDER BY nombre"
        ).fetchall()
        return _filas_a_lista(filas)


def buscar_clientes(termino):
    """
    Busca clientes cuyo nombre o correo contengan el término.
    Útil para la pestaña 'Buscar' de clientes.py.
    """
    patron = f"%{termino}%"  # % son comodines en SQL
    with conexion() as con:
        filas = con.execute(
            "SELECT id, nombre, correo, telefono, fecha_registro "
            "FROM clientes "
            "WHERE nombre LIKE ? OR correo LIKE ? "
            "ORDER BY nombre",
            (patron, patron)
        ).fetchall()
        return _filas_a_lista(filas)


def crear_cliente(nombre, correo, telefono=None):
    """
    Inserta un nuevo cliente y devuelve su id.

    La DB valida que el correo sea UNIQUE: si ya existe un cliente
    con ese correo, levanta sqlite3.IntegrityError. clientes.py
    debe capturar ese error y mostrar mensaje al usuario.
    """
    with conexion() as con:
        cur = con.execute(
            "INSERT INTO clientes (nombre, correo, telefono) VALUES (?, ?, ?)",
            (nombre, correo, telefono)
        )
        return cur.lastrowid


def eliminar_cliente(id_cliente):
    """Borra un cliente por id."""
    with conexion() as con:
        con.execute("DELETE FROM clientes WHERE id = ?", (id_cliente,))


# ════════════════════════════════════════════════════════════
#  5. MESAS
# ════════════════════════════════════════════════════════════

def obtener_mesas():
    """Devuelve todas las mesas ordenadas por número."""
    with conexion() as con:
        filas = con.execute(
            "SELECT id, numero, capacidad, ocupada FROM mesas ORDER BY numero"
        ).fetchall()
        return _filas_a_lista(filas)


def cambiar_estado_mesa(numero_mesa, ocupada):
    """Marca una mesa como ocupada (True) o libre (False)."""
    with conexion() as con:
        con.execute(
            "UPDATE mesas SET ocupada = ? WHERE numero = ?",
            (1 if ocupada else 0, numero_mesa)
        )


def mesa_libre(numero_mesa):
    """Devuelve True si la mesa está libre, False si está ocupada."""
    with conexion() as con:
        fila = con.execute(
            "SELECT ocupada FROM mesas WHERE numero = ?", (numero_mesa,)
        ).fetchone()
        if fila is None:
            return False  # No existe la mesa
        return fila["ocupada"] == 0


# ════════════════════════════════════════════════════════════
#  6. PEDIDOS (con sus items)
# ════════════════════════════════════════════════════════════
#  Los pedidos son la parte más compleja: cada pedido tiene
#  varios items (productos). Por eso usamos dos tablas que se
#  relacionan, y crear/leer un pedido implica las dos.
# ════════════════════════════════════════════════════════════

def crear_pedido(cliente_id, mesa_id, items, subtotal, iva, total,
                 aplica_iva=True):
    """
    Crea un pedido COMPLETO con sus items en una sola operación.

    Esto es importante: usamos UNA transacción para insertar el
    pedido y sus items. Si algo falla a mitad de camino, se
    deshacen TODOS los cambios (no queda un pedido sin items, o
    items huérfanos).

    Parámetros:
        cliente_id (int o None): ID del cliente, None si no hay.
        mesa_id    (int): ID de la mesa.
        items      (list): Lista de dicts con 'producto_id',
                          'nombre', 'precio_unitario', 'cantidad'.
        subtotal, iva, total (float): Los totales calculados.
        aplica_iva (bool): True si el pedido lleva IVA.

    Retorna:
        int: El id del pedido creado.
    """
    with conexion() as con:
        # 1. Insertar la cabecera del pedido
        cur = con.execute("""
            INSERT INTO pedidos
                (cliente_id, mesa_id, subtotal, iva, total, aplica_iva)
            VALUES (?, ?, ?, ?, ?, ?)
        """, (cliente_id, mesa_id, subtotal, iva, total,
              1 if aplica_iva else 0))
        pedido_id = cur.lastrowid

        # 2. Insertar cada item asociado al pedido
        for item in items:
            subtotal_item = item["precio_unitario"] * item["cantidad"]
            con.execute("""
                INSERT INTO pedidos_items
                    (pedido_id, producto_id, nombre,
                     precio_unitario, cantidad, subtotal_item)
                VALUES (?, ?, ?, ?, ?, ?)
            """, (pedido_id, item["producto_id"], item["nombre"],
                  item["precio_unitario"], item["cantidad"], subtotal_item))

        return pedido_id


def obtener_pedido_completo(pedido_id):
    """
    Devuelve un pedido CON todos sus items.

    Hace dos consultas: una a la tabla pedidos (cabecera) y otra
    a pedidos_items (líneas). Devuelve un dict que contiene los
    datos del pedido más una lista 'items' con los productos.
    """
    with conexion() as con:
        cabecera = con.execute(
            "SELECT * FROM pedidos WHERE id = ?", (pedido_id,)
        ).fetchone()
        if cabecera is None:
            return None

        items = con.execute(
            "SELECT * FROM pedidos_items WHERE pedido_id = ?", (pedido_id,)
        ).fetchall()

        pedido = _fila_a_dict(cabecera)
        pedido["items"] = _filas_a_lista(items)
        return pedido


def obtener_pedidos_del_dia(fecha=None):
    """
    Devuelve los pedidos de un día. Si fecha es None, usa HOY.

    El SQL filtra por la parte de fecha del campo 'fecha' (que
    incluye también hora). DATE() de SQLite extrae solo la fecha.
    """
    if fecha is None:
        sql = """
            SELECT * FROM pedidos
            WHERE DATE(fecha) = DATE('now', 'localtime')
            ORDER BY fecha
        """
        params = ()
    else:
        sql = """
            SELECT * FROM pedidos
            WHERE DATE(fecha) = ?
            ORDER BY fecha
        """
        params = (fecha,)

    with conexion() as con:
        return _filas_a_lista(con.execute(sql, params).fetchall())


def obtener_historial_pedidos(limite=100):
    """
    Devuelve los últimos N pedidos (por defecto los últimos 100).
    Los más recientes primero.
    """
    with conexion() as con:
        filas = con.execute(
            "SELECT * FROM pedidos ORDER BY fecha DESC LIMIT ?", (limite,)
        ).fetchall()
        return _filas_a_lista(filas)


def marcar_correo_enviado(pedido_id):
    """Marca que la factura de este pedido ya se envió por correo."""
    with conexion() as con:
        con.execute(
            "UPDATE pedidos SET correo_enviado = 1 WHERE id = ?", (pedido_id,)
        )


# ════════════════════════════════════════════════════════════
#  7. CIERRES DE CAJA
# ════════════════════════════════════════════════════════════

def crear_cierre(fecha, num_pedidos, total_ventas):
    """
    Registra el cierre de caja del día.

    La DB tiene UNIQUE en 'fecha', así que si ya se cerró hoy
    levanta sqlite3.IntegrityError. caja.py debe capturarlo y
    avisar al usuario.
    """
    with conexion() as con:
        cur = con.execute("""
            INSERT INTO cierres (fecha, num_pedidos, total_ventas)
            VALUES (?, ?, ?)
        """, (fecha, num_pedidos, total_ventas))
        return cur.lastrowid


def obtener_cierres():
    """Devuelve todos los cierres ordenados del más reciente al más viejo."""
    with conexion() as con:
        filas = con.execute(
            "SELECT * FROM cierres ORDER BY fecha DESC"
        ).fetchall()
        return _filas_a_lista(filas)


def caja_cerrada_hoy():
    """Devuelve True si la caja del día actual ya está cerrada."""
    with conexion() as con:
        fila = con.execute("""
            SELECT 1 FROM cierres
            WHERE fecha = DATE('now', 'localtime') LIMIT 1
        """).fetchone()
        return fila is not None


# ════════════════════════════════════════════════════════════
#  8. CONFIG DEL CORREO
# ════════════════════════════════════════════════════════════
#  Solo hay UNA fila en esta tabla (CHECK id = 1 en el schema).
#  Por eso las funciones son simples: siempre id=1.
# ════════════════════════════════════════════════════════════

def obtener_config_correo():
    """Devuelve la config del correo como dict."""
    with conexion() as con:
        fila = con.execute(
            "SELECT correo, clave, servidor, puerto "
            "FROM config_correo WHERE id = 1"
        ).fetchone()
        return _fila_a_dict(fila) or {
            "correo": "", "clave": "",
            "servidor": "smtp.gmail.com", "puerto": 465,
        }


def guardar_config_correo(correo, clave):
    """
    Actualiza el correo y la clave del envío de facturas.
    Mantiene servidor y puerto como están (Gmail por defecto).
    """
    with conexion() as con:
        con.execute("""
            UPDATE config_correo SET correo = ?, clave = ? WHERE id = 1
        """, (correo, clave))


# ════════════════════════════════════════════════════════════
#  BLOQUE DE PRUEBA — corre si ejecutas: python database.py
# ════════════════════════════════════════════════════════════
if __name__ == "__main__":
    print("=== Probando database.py ===\n")

    print("Usuarios:")
    for u in obtener_usuarios():
        print(f"  · id={u['id']}, rol={u['rol']}")

    print("\nMesas:")
    for m in obtener_mesas():
        estado = "ocupada" if m["ocupada"] else "libre"
        print(f"  · Mesa {m['numero']} ({estado})")

    print("\nProductos:")
    productos = obtener_productos()
    if not productos:
        print("  (ninguno todavía)")
    else:
        for p in productos:
            print(f"  · {p['nombre']} - ${p['precio']:.2f}")

    print("\nConfig correo:")
    cfg = obtener_config_correo()
    print(f"  · Correo: {cfg['correo'] or '(vacío)'}")
    print(f"  · Servidor: {cfg['servidor']}:{cfg['puerto']}")

    print("\n✓ Pruebas básicas pasaron")