# ============================================================
#  caja.py — Módulo de Control de Caja
#  Responsable: Estudiante 4
# ============================================================
#  main.py llama a UNA función de aquí:
#     - control_caja(ventana)  → botón 6
#  No cambies ese nombre o el botón no funcionará.
# ============================================================

import tkinter as tk
from tkinter import messagebox

from utils import (
    cargar_json, fecha_hoy,
    RUTA_PEDIDOS, COLORES, FUENTE_TITULO, FUENTE_NORMAL,
)


def control_caja(ventana_padre):
    """
    Botón 6 — Muestra los ingresos del día y permite cerrar caja.
    Usa fecha_hoy() para filtrar solo los pedidos de hoy.
    """
    ventana = tk.Toplevel(ventana_padre)
    ventana.title("Control de Caja")
    ventana.geometry("450x450")
    ventana.config(bg=COLORES["fondo"])

    tk.Label(
        ventana, text="Control de Caja",
        font=FUENTE_TITULO, bg=COLORES["fondo"], fg=COLORES["texto"]
    ).pack(pady=15)

    # TODO (Estudiante 4):
    #   - cargar pedidos con cargar_json(RUTA_PEDIDOS)
    #   - sumar los totales de los pedidos cuya fecha == fecha_hoy()
    #   - mostrar el total del día y un botón "Cerrar Caja"
