# ============================================================
#  login.py — Inicio de sesión con roles (por botones)
#  Responsable: Estudiante 2
# ============================================================
#  Muestra una ventana con un botón por cada rol.
#   - Cliente entra DIRECTO, sin contraseña.
#   - Mesero, Cajero y Admin piden contraseña al elegirlos.
#
#  Las contraseñas están en Script/usuarios.json.
# ============================================================

import os
import json
import tkinter as tk
from tkinter import messagebox, simpledialog

from Script.utils import (
    Colores, Fuente_Normal, Fuente_TiTulo, Fuente_Boton,
)


# ── Ruta del archivo de usuarios (está junto a este archivo) ──
RUTA_USUARIOS = os.path.join(os.path.dirname(__file__), "..", "datos", "usuarios.json")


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
Permisos = {
    "Admin":    [1, 2, 3, 4, 5, 6, 7],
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
    Lee la lista de usuarios desde usuarios.json.

    Retorna:
        list: Lista de usuarios. Lista vacía si falla.
    """
    try:
        with open(RUTA_USUARIOS, "r", encoding="utf-8") as f:
            return json.load(f)
    except (FileNotFoundError, json.JSONDecodeError):
        return []


# ════════════════════════════════════════════════════════════
#  FUNCIÓN: clave_correcta
# ════════════════════════════════════════════════════════════
def clave_correcta(rol, clave):
    """
    Revisa si la clave coincide con la del rol indicado.

    Parámetros:
        rol   (str): El rol elegido ("Cajero", etc.).
        clave (str): La contraseña que escribió la persona.

    Retorna:
        bool: True si la clave es correcta para ese rol.
    """
    usuarios = cargar_usuarios()
    for u in usuarios:
        if u["rol"] == rol and u["clave"] == clave:
            return True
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
    resultado = {"rol": None}

    ventana = tk.Tk()
    ventana.title("Café Nova — Iniciar Sesión")
    ventana.geometry("400x480")
    ventana.resizable(False, False)
    ventana.config(bg=Colores["fondo"])

    # Forzar que la ventana aparezca al frente (no escondida detrás)
    ventana.lift()
    ventana.attributes("-topmost", True)
    ventana.after(100, lambda: ventana.attributes("-topmost", False))

    # ── Encabezado azul ──
    encabezado = tk.Frame(ventana, bg=Colores["primario"], height=100)
    encabezado.pack(fill="x")
    encabezado.pack_propagate(False)
    tk.Label(
        encabezado, text="☕  CAFÉ NOVA",
        font=("Arial", 20, "bold"),
        bg=Colores["primario"], fg=Colores["blanco"]
    ).pack(pady=(30, 0))
    tk.Label(
        encabezado, text="¿Quién eres?",
        font=Fuente_Normal, bg=Colores["primario"], fg=Colores["blanco"]
    ).pack()

    # ── Función que maneja la elección de un rol ──
    def elegir_rol(rol):
        # Si el rol NO necesita clave (Cliente), entra directo
        if rol in ROLES_SIN_CLAVE:
            resultado["rol"] = rol
            ventana.destroy()
            return

        # Si necesita clave, la pedimos en una ventanita
        clave = simpledialog.askstring(
            "Contraseña",
            f"Contraseña para {rol}:",
            show="*",
            parent=ventana
        )

        # Si canceló el cuadro de la clave, no hacemos nada
        if clave is None:
            return

        # Revisamos la clave
        if clave_correcta(rol, clave):
            resultado["rol"] = rol
            ventana.destroy()
        else:
            messagebox.showerror(
                "Acceso denegado",
                f"Contraseña incorrecta para {rol}."
            )

    # ── Texto guía ──
    tk.Label(
        ventana, text="Selecciona tu rol:",
        font=Fuente_TiTulo, bg=Colores["fondo"], fg=Colores["texto"]
    ).pack(pady=(25, 15))

    # ── Un botón por cada rol ──
    roles = ["Cliente", "Mesero", "Cajero", "Admin"]

    for rol in roles:
        # El Cliente lo pintamos verde porque entra sin clave
        if rol in ROLES_SIN_CLAVE:
            color = Colores["exito"]
            texto = f"{rol} "
        else:
            color = Colores["secundario"]
            texto = f"{rol} "

        tk.Button(
            ventana, text=texto,
            font=Fuente_Boton,
            bg=color, fg=Colores["blanco"],
            activebackground=Colores["primario"], activeforeground=Colores["blanco"],
            relief="flat", width=22, pady=10, cursor="hand2",
            command=lambda r=rol: elegir_rol(r)
        ).pack(pady=6)

    # Mantenemos la ventana abierta hasta que elija o la cierre
    ventana.mainloop()

    return resultado["rol"]