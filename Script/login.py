# ============================================================
#  login.py — Inicio de sesión con roles (por botones)
#  Responsable: Estudiante 2
# ============================================================
#  Muestra una ventana con un botón por cada rol.
#   - Cliente entra DIRECTO, sin contraseña.
#   - Mesero, Cajero y Admin piden contraseña al elegirlos.
#
#  Las contraseñas están en datos/usuarios.json.
# ============================================================

import os
import json
import tkinter as tk
from tkinter import messagebox

from Script.utils import (
    COLORES, FUENTE_NORMAL, FUENTE_TITULO, FUENTE_BOTON,
    RUTA_USUARIOS,
    ajustar_ventana,
)


# La ruta del archivo de usuarios viene de utils.py (RUTA_USUARIOS).
# Apunta a datos/usuarios.json — todos los archivos JSON viven en datos/.


# ════════════════════════════════════════════════════════════
#  PERMISOS POR ROL
# ════════════════════════════════════════════════════════════
# Qué botones del menú principal (1 a 7) ve cada rol.
# Para cambiar qué ve un rol, solo edita su lista de números.
#
#   1 = Ver Menú          5 = Historial de Pedidos
#   2 = Tomar Pedido      6 = Control de Caja
#   3 = Calcular Total    7 = Administrar Productos
#   4 = Registrar Cliente
# ────────────────────────────────────────────────────────────
PERMISOS = {
    "Admin":    [1, 2, 3, 4, 5, 6, 7, 8],   # Ve TODO, incluida Configuración
    "Cliente":  [1],
    "Mesero":   [1, 2],
    "Cajero":   [3, 4, 5],
}

# Roles que entran SIN contraseña (solo Cliente).
ROLES_SIN_CLAVE = ["Cliente"]


# ════════════════════════════════════════════════════════════
#  FUNCIÓN: cargar_usuarios
# ════════════════════════════════════════════════════════════
def cargar_usuarios():
    """
    Lee la lista de usuarios desde la base de datos SQLite.

    Esta función ANTES leía datos/usuarios.json. Ahora consulta
    la tabla 'usuarios' de la DB usando database.obtener_usuarios().

    Las contraseñas se guardan hasheadas (SHA-256 + salt) en la
    columna 'clave_hash' de la tabla.

    Si la DB no existe todavía (alguien borró cafenova.db o es
    la primera vez), devolvemos lista vacía. El sistema mostrará
    "usuario o clave incorrectos" en el login en lugar de crashear.
    El usuario tendrá que correr 'python crear_db.py' para arrancar.

    Retorna:
        list: Lista de usuarios. Cada elemento es un dict con
            keys: id, usuario, clave_hash, rol.
    """
    try:
        # Importamos aquí adentro para que el resto del módulo
        # se pueda cargar aunque database.py tenga un error de
        # importación (por ejemplo, si falta el módulo sqlite3).
        from Script import database
        usuarios = database.obtener_usuarios()

        # Normalizamos el formato para que el resto del código siga
        # funcionando igual: antes el JSON tenía la key "clave",
        # ahora la DB usa "clave_hash". Cambiamos el nombre aquí.
        for u in usuarios:
            u["clave"] = u.pop("clave_hash", "")
        return usuarios
    except Exception as e:
        # Si la DB no existe o hay error de conexión, devolvemos
        # lista vacía para no crashear el programa entero.
        print(f"[login] Error al leer usuarios de la DB: {e}")
        return []


# ════════════════════════════════════════════════════════════
#  FUNCIÓN: clave_correcta
# ════════════════════════════════════════════════════════════
def clave_correcta(rol, clave):
    """
    Revisa si la clave coincide con la del rol indicado.

    Las contraseñas en usuarios.json están guardadas como hash SHA-256
    con salt único. Usamos verificar_clave() de utils para comparar
    el hash guardado con la contraseña que escribió el usuario.

    Esta función va directo a database.obtener_usuario_por_rol()
    en lugar de cargar TODOS los usuarios y filtrarlos. Es más
    eficiente: una sola consulta SQL en vez de leer toda la tabla.

    Parámetros:
        rol   (str): El rol elegido ("Cajero", etc.).
        clave (str): La contraseña que escribió la persona.

    Retorna:
        bool: True si la clave es correcta para ese rol.
    """
    try:
        from Script.utils import verificar_clave
        from Script import database
        usuario = database.obtener_usuario_por_rol(rol)
        if usuario is None:
            return False
        return verificar_clave(clave, usuario["clave_hash"])
    except Exception as e:
        print(f"[login] Error al verificar clave: {e}")
        return False


# ════════════════════════════════════════════════════════════
#  FUNCIÓN: mostrar_login
# ════════════════════════════════════════════════════════════
def mostrar_login():
    """
    Muestra la ventana de login con un botón por cada rol.

    - Si se elige Cliente, entra directo (sin clave).
    - Si se elige Mesero, Cajero o Admin, pide la contraseña.

    Retorna:
        str o None: El rol elegido si entró bien.
                    None si cerró la ventana sin entrar.
    """
    # Guardamos el rol elegido en un dict (no en una variable directa)
    # porque las funciones internas necesitan poder modificarlo desde
    # adentro. Si fuera una variable simple "resultado = None",
    # asignar dentro de elegir_rol() crearía una variable local en vez
    # de cambiar la externa. Con un dict, modificamos su contenido
    # sin reasignar la referencia. Es un truco común en tkinter.
    resultado = {"rol": None}

    ventana = tk.Tk()
    ventana.title("Café Nova — Iniciar Sesión")
    ventana.config(bg=COLORES["fondo"])
    ajustar_ventana(ventana, 400, 560)

    # La ventana sale al frente del resto. Sin esto, en algunos
    # Windows puede aparecer escondida detrás de VS Code u otras
    # ventanas, y el usuario cree que el programa no abrió.
    # Quitamos topmost después de 100ms para no estorbar al usuario.
    ventana.lift()
    ventana.attributes("-topmost", True)
    ventana.after(100, lambda: ventana.attributes("-topmost", False))

    # ── Encabezado azul ──
    encabezado = tk.Frame(ventana, bg=COLORES["primario"], height=100)
    encabezado.pack(fill="x")
    encabezado.pack_propagate(False)
    tk.Label(
        encabezado, text="☕  CAFÉ NOVA",
        font=("Arial", 20, "bold"),
        bg=COLORES["primario"], fg=COLORES["blanco"]
    ).pack(pady=(30, 0))
    tk.Label(
        encabezado, text="¿Quién eres?",
        font=FUENTE_NORMAL, bg=COLORES["primario"], fg=COLORES["blanco"]
    ).pack()

    # ── Función que maneja la elección de un rol ──
    def elegir_rol(rol):
        # Si el rol NO necesita clave (Cliente), entra directo
        if rol in ROLES_SIN_CLAVE:
            resultado["rol"] = rol
            ventana.destroy()
            return

        # Si necesita clave, abrimos un cuadro propio para pedirla.
        # (Hacemos nuestro propio cuadro en vez de simpledialog para
        #  que funcione bien en todas las versiones de Python.)
        pedir_clave(rol)

    # ── Función: cuadro para pedir la contraseña de un rol ──
    def pedir_clave(rol):
        # Ventana pequeña encima del login
        cuadro = tk.Toplevel(ventana)
        cuadro.title("Contraseña")
        cuadro.config(bg=COLORES["fondo"])
        ajustar_ventana(cuadro, 320, 180, redimensionable=False)
        cuadro.transient(ventana)   # Queda ligada a la ventana de login
        cuadro.grab_set()           # Bloquea el login hasta cerrar este cuadro
        cuadro.lift()
        cuadro.attributes("-topmost", True)

        tk.Label(
            cuadro, text=f"Contraseña para {rol}:",
            font=FUENTE_NORMAL, bg=COLORES["fondo"], fg=COLORES["texto"]
        ).pack(pady=(20, 8))

        entrada = tk.Entry(cuadro, font=FUENTE_NORMAL, width=22, show="*")
        entrada.pack()
        entrada.focus_set()         # El cursor arranca aquí

        def comprobar():
            clave = entrada.get().strip()
            if clave_correcta(rol, clave):
                resultado["rol"] = rol
                cuadro.destroy()
                ventana.destroy()   # Cierra el login y entra al sistema
            else:
                messagebox.showerror(
                    "Acceso denegado",
                    f"Contraseña incorrecta para {rol}.",
                    parent=cuadro
                )
                entrada.delete(0, tk.END)
                entrada.focus_set()

        tk.Button(
            cuadro, text="Entrar",
            font=FUENTE_BOTON,
            bg=COLORES["acento"], fg=COLORES["blanco"],
            activebackground=COLORES["primario"], activeforeground=COLORES["blanco"],
            relief="flat", padx=20, pady=6, cursor="hand2",
            command=comprobar
        ).pack(pady=15)

        # Permite entrar con la tecla Enter
        cuadro.bind("<Return>", lambda evento: comprobar())

    # ── Texto guía ──
    tk.Label(
        ventana, text="Selecciona tu rol:",
        font=FUENTE_TITULO, bg=COLORES["fondo"], fg=COLORES["texto"]
    ).pack(pady=(25, 15))

    # ── Un botón por cada rol ──
    roles = ["Cliente", "Mesero", "Cajero", "Admin"]

    for rol in roles:
        # El Cliente lo pintamos verde porque entra sin clave
        if rol in ROLES_SIN_CLAVE:
            color = COLORES["exito"]
        else:
            color = COLORES["secundario"]

        tk.Button(
            ventana, text=rol,
            font=FUENTE_BOTON,
            bg=color, fg=COLORES["blanco"],
            activebackground=COLORES["primario"], activeforeground=COLORES["blanco"],
            relief="flat", width=22, pady=10, cursor="hand2",
            command=lambda r=rol: elegir_rol(r)
        ).pack(pady=6)

    # ── Botón Salir (cierra el programa) ──
    tk.Button(
        ventana, text="Salir del programa",
        font=FUENTE_NORMAL,
        bg=COLORES["error"], fg=COLORES["blanco"],
        activebackground=COLORES["primario"], activeforeground=COLORES["blanco"],
        relief="flat", width=22, pady=6, cursor="hand2",
        command=lambda: ventana.destroy()   # Cierra sin guardar rol → main termina
    ).pack(pady=(20, 10))

    # Mantenemos la ventana abierta hasta que elija o la cierre
    ventana.mainloop()

    return resultado["rol"]