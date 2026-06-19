# ============================================================
#  crear_db.py — Crea la base de datos de Café Nova
# ============================================================
#  Este script se corre UNA sola vez para crear la base de datos
#  desde cero. Si ya existe, no hace nada (las tablas tienen
#  IF NOT EXISTS).
#
#  Uso:
#      python crear_db.py
#
#  Crea el archivo datos/cafenova.db con todas las tablas vacías,
#  excepto los 4 usuarios por defecto y las 5 mesas iniciales.
# ============================================================

import os
import sqlite3
import sys
import hashlib
import secrets


# ── Rutas ───────────────────────────────────────────────────
# Asumimos que se corre desde la raíz del proyecto.
CARPETA_DATOS = "datos"
RUTA_DB       = os.path.join(CARPETA_DATOS, "cafenova.db")
RUTA_SCHEMA   = "schema.sql"


# ── Funciones de hash (copia de las de utils.py para no
#   depender de él durante la creación inicial) ──────────────
def hashear_clave(clave_texto, salt=None):
    """Genera hash SHA-256 con salt único. Igual que utils.hashear_clave."""
    if salt is None:
        salt = secrets.token_hex(8)
    combinado = (salt + clave_texto).encode("utf-8")
    hash_resultado = hashlib.sha256(combinado).hexdigest()
    return f"{salt}${hash_resultado}"


def crear_base_datos():
    """
    Crea la base de datos ejecutando schema.sql y rellenando los
    datos iniciales (usuarios por defecto + 5 mesas).
    """
    # 1. Verificar que existe el schema.sql
    if not os.path.exists(RUTA_SCHEMA):
        print(f"❌ Error: no se encuentra {RUTA_SCHEMA}")
        print("   Asegúrate de correr este script desde la raíz del proyecto.")
        sys.exit(1)

    # 2. Crear la carpeta datos/ si no existe
    os.makedirs(CARPETA_DATOS, exist_ok=True)

    # 3. Avisar si la DB ya existe (no la borramos por seguridad)
    if os.path.exists(RUTA_DB):
        print(f"⚠  La base de datos ya existe en {RUTA_DB}")
        respuesta = input("   ¿Quieres BORRARLA y crearla de nuevo? (escribe 'si' para confirmar): ")
        if respuesta.lower() != "si":
            print("   Cancelado. La base de datos NO se modificó.")
            return
        os.remove(RUTA_DB)
        print("   Base de datos anterior borrada.")

    # 4. Conectarse a la DB (la crea si no existe)
    print(f"\n📦 Creando base de datos en {RUTA_DB}...")
    conexion = sqlite3.connect(RUTA_DB)

    # IMPORTANTE: activar claves foráneas (apagadas por defecto en SQLite)
    conexion.execute("PRAGMA foreign_keys = ON")

    # 5. Leer y ejecutar el schema
    with open(RUTA_SCHEMA, "r", encoding="utf-8") as f:
        sql = f.read()

    # executescript ejecuta todas las instrucciones de una vez
    conexion.executescript(sql)
    print("✓ Tablas creadas.")

    # 6. Insertar usuarios por defecto (con claves hasheadas)
    print("\n👥 Insertando usuarios por defecto...")
    usuarios = [
        ("admin",   hashear_clave("admin"), "Admin"),
        ("cliente", "",                      "Cliente"),  # Sin clave
        ("mesero",  hashear_clave("12345"),  "Mesero"),
        ("cajero",  hashear_clave("1234"),   "Cajero"),
    ]
    conexion.executemany(
        "INSERT INTO usuarios (usuario, clave_hash, rol) VALUES (?, ?, ?)",
        usuarios
    )
    print(f"✓ {len(usuarios)} usuarios insertados:")
    for u in usuarios:
        clave_visible = "(sin clave)" if not u[1] else "(hasheada)"
        print(f"     · {u[0]:<10} → rol: {u[2]:<8} {clave_visible}")

    # 7. Insertar las 5 mesas iniciales
    print("\n🪑 Insertando 5 mesas...")
    mesas = [(i, 4, 0) for i in range(1, 6)]  # mesas 1-5, capacidad 4, libres
    conexion.executemany(
        "INSERT INTO mesas (numero, capacidad, ocupada) VALUES (?, ?, ?)",
        mesas
    )
    print(f"✓ {len(mesas)} mesas insertadas.")

    # 7b. Insertar productos demo del menú
    # Esto da al sistema un menú inicial para que el equipo pueda
    # probar y demostrar el sistema sin tener que crear productos
    # a mano cada vez. El Admin puede agregar/quitar productos
    # desde el botón "Administrar Productos" del menú principal.
    print("\n🍰 Insertando productos demo...")
    productos = [
        # (nombre, precio, categoria)
        ("Café Americano",      1.50, "Bebidas calientes"),
        ("Capuchino",           2.25, "Bebidas calientes"),
        ("Latte",               2.50, "Bebidas calientes"),
        ("Espresso",            1.25, "Bebidas calientes"),
        ("Chocolate caliente",  2.00, "Bebidas calientes"),
        ("Té helado",           1.75, "Bebidas frías"),
        ("Limonada",            1.50, "Bebidas frías"),
        ("Frappé de café",      3.00, "Bebidas frías"),
        ("Croissant",           1.75, "Postres"),
        ("Cheesecake",          3.50, "Postres"),
        ("Brownie",             2.00, "Postres"),
        ("Sandwich de pollo",   3.75, "Salados"),
    ]
    conexion.executemany(
        "INSERT INTO productos (nombre, precio, categoria) VALUES (?, ?, ?)",
        productos
    )
    print(f"✓ {len(productos)} productos demo insertados.")

    # 8. Insertar la fila de config_correo (vacía)
    print("\n📧 Insertando config_correo vacía...")
    conexion.execute(
        "INSERT INTO config_correo (id, correo, clave) VALUES (1, '', '')"
    )
    print("✓ Configuración del correo inicializada (el Admin la llena después).")

    # 9. Guardar los cambios y cerrar
    conexion.commit()
    conexion.close()

    # 10. Mostrar resumen
    print("\n" + "=" * 50)
    print("  ✅ BASE DE DATOS CREADA EXITOSAMENTE")
    print("=" * 50)
    print(f"  📁 Ubicación: {os.path.abspath(RUTA_DB)}")
    print(f"  💾 Tamaño:    {os.path.getsize(RUTA_DB)} bytes")
    print()
    print("  Credenciales para probar el login:")
    print("    · admin     / admin   (rol: Admin)")
    print("    · mesero    / 12345   (rol: Mesero)")
    print("    · cajero    / 1234    (rol: Cajero)")
    print("    · cliente             (rol: Cliente, sin clave)")
    print()


def verificar_db():
    """
    Función opcional: verifica que la DB se creó bien
    listando las tablas y contando las filas.
    """
    if not os.path.exists(RUTA_DB):
        print(f"❌ La DB no existe en {RUTA_DB}")
        return

    conexion = sqlite3.connect(RUTA_DB)
    cursor = conexion.cursor()

    # Listar todas las tablas
    cursor.execute(
        "SELECT name FROM sqlite_master WHERE type='table' ORDER BY name"
    )
    tablas = [row[0] for row in cursor.fetchall()]

    print(f"\n📋 Tablas en la DB ({len(tablas)}):")
    for tabla in tablas:
        cursor.execute(f"SELECT COUNT(*) FROM {tabla}")
        n = cursor.fetchone()[0]
        print(f"   · {tabla:<20} ({n} filas)")

    conexion.close()


# ── Punto de entrada ────────────────────────────────────────
if __name__ == "__main__":
    crear_base_datos()
    verificar_db()