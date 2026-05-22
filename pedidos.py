# ============================================================
#  pedidos.py — Módulo de Pedidos y Facturación
#  Responsable: Estudiante 3
# ============================================================
#  main.py llama a TRES funciones de aquí:
#     - tomar_pedido(ventana)    → botón 2
#     - calcular_total(ventana)  → botón 3
#     - historial(ventana)       → botón 5
#  No cambies esos nombres o el botón no funcionará.
# ============================================================

import tkinter as tk
from tkinter import messagebox, ttk

from utils import (
    cargar_json, guardar_json, generar_id, hora_actual,
    calcular_total_con_iva,
    RUTA_PEDIDOS, RUTA_PRODUCTOS, RUTA_CLIENTES,
    COLORES, FUENTE_TITULO, FUENTE_NORMAL,
)


def tomar_pedido(ventana_padre):
    """
    Botón 2 — Seleccionar productos, asignar a un cliente
    y confirmar el pedido.
    """
    ventana = tk.Toplevel(ventana_padre)
    ventana.title("Tomar Pedido")
    ventana.geometry("500x550")
    ventana.config(bg=COLORES["fondo"])

    tk.Label(
        ventana, text="Tomar Pedido",
        font=FUENTE_TITULO, bg=COLORES["fondo"], fg=COLORES["texto"]
    ).pack(pady=15)

    # TODO (Estudiante 3): elegir cliente + productos, generar_id("P"),
    #                      guardar el pedido con hora_actual().


def calcular_total(ventana_padre):
    """
    Botón 3 — Suma los productos, aplica IVA 13% y muestra la factura.
    Usa calcular_total_con_iva() de utils.py.
    """
    ventana = tk.Toplevel(ventana_padre)
    ventana.title("Calcular Total / Factura")
    ventana.geometry("450x500")
    ventana.config(bg=COLORES["fondo"])

    tk.Label(
        ventana, text="Factura",
        font=FUENTE_TITULO, bg=COLORES["fondo"], fg=COLORES["texto"]
    ).pack(pady=15)

    # TODO (Estudiante 3): mostrar subtotal, IVA y total.


def historial(ventana_padre):
    """
    Botón 5 — Lista todos los pedidos con fecha, cliente y
    si la factura fue enviada (en rojo si está pendiente).
    """
    ventana = tk.Toplevel(ventana_padre)
    ventana.title("Historial de Pedidos")
    ventana.geometry("550x500")
    ventana.config(bg=COLORES["fondo"])

    tk.Label(
        ventana, text="Historial de Pedidos",
        font=FUENTE_TITULO, bg=COLORES["fondo"], fg=COLORES["texto"]
    ).pack(pady=15)

    # TODO (Estudiante 3): listar pedidos. Los que tengan
    #   factura_enviada == False se muestran con COLORES["pendiente"].
