# ============================================================
#  clientes.py — Módulo de Clientes y Correo
#  Responsable: Estudiante 4
# ============================================================
#  main.py llama a UNA función de aquí:
#     - registrar_cliente(ventana)  → botón 4
#  No cambies ese nombre o el botón no funcionará.
#
#  Aquí también va el envío de correo con smtplib (lo usa
#  pedidos.py al confirmar un pedido).
# ============================================================

import tkinter as tk
from tkinter import messagebox

from utils import (
    cargar_json, guardar_json, generar_id,
    validar_correo, validar_telefono,
    RUTA_CLIENTES, COLORES, FUENTE_TITULO, FUENTE_NORMAL,
)


def registrar_cliente(ventana_padre):
    """
    Botón 4 — Guarda nombre, teléfono y correo de un cliente nuevo.
    Usa validar_correo() y validar_telefono() de utils.py.
    """
    ventana = tk.Toplevel(ventana_padre)
    ventana.title("Registrar Cliente")
    ventana.geometry("420x450")
    ventana.config(bg=COLORES["fondo"])

    tk.Label(
        ventana, text="Registrar Cliente",
        font=FUENTE_TITULO, bg=COLORES["fondo"], fg=COLORES["texto"]
    ).pack(pady=15)

    # TODO (Estudiante 4): formulario con nombre, teléfono, correo.
    #   - Validar con validar_correo() y validar_telefono()
    #   - generar_id(lista, "C") y guardar_json(RUTA_CLIENTES, lista)


# ── Envío de correo (lo usa pedidos.py) ──────────────────────
def enviar_factura(correo_cliente, asunto, mensaje):
    """
    Intenta enviar la factura por correo con smtplib.

    Retorna:
        bool: True si se envió, False si no hay internet/falla.

    OJO: la contraseña del Gmail NO va aquí en el código.
    Guárdala en config_correo.py (ya está en .gitignore).
    """
    try:
        # TODO (Estudiante 4): import smtplib + email.mime y enviar.
        # from config_correo import CORREO, CLAVE
        return True
    except Exception:
        return False   # Sin internet → el pedido queda pendiente
