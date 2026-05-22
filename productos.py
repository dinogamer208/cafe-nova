# ============================================================
#  productos.py — Módulo de Menú/Carta
#  Responsable: Estudiante 3
# ============================================================
#  Este archivo maneja todo lo del menú: ver productos,
#  agregar nuevos, editar precios y eliminar.
#
#  main.py llama a DOS funciones de aquí:
#     - ver_menu(ventana)     → botón 1
#     - administrar(ventana)  → botón 7
#  No cambies esos nombres o el botón no funcionará.
# ============================================================

import tkinter as tk
from tkinter import messagebox, ttk

# Funciones base que ya hizo el Estudiante 2
from utils import (
    cargar_json, guardar_json, generar_id, validar_precio,
    RUTA_PRODUCTOS, COLORES, FUENTE_TITULO, FUENTE_NORMAL,
)


def ver_menu(ventana_padre):
    """
    Botón 1 — Muestra la carta con todos los productos,
    su categoría y precio.

    Parámetros:
        ventana_padre (tk.Tk): La ventana principal.
    """
    ventana = tk.Toplevel(ventana_padre)
    ventana.title("Ver Menú / Carta")
    ventana.geometry("450x500")
    ventana.config(bg=COLORES["fondo"])

    tk.Label(
        ventana, text="Menú — Café Nova",
        font=FUENTE_TITULO, bg=COLORES["fondo"], fg=COLORES["texto"]
    ).pack(pady=15)

    # TODO (Estudiante 3): cargar productos con cargar_json(RUTA_PRODUCTOS)
    #                      y mostrarlos en una tabla o lista.


def administrar(ventana_padre):
    """
    Botón 7 — Permite agregar, editar y eliminar productos.

    Parámetros:
        ventana_padre (tk.Tk): La ventana principal.
    """
    ventana = tk.Toplevel(ventana_padre)
    ventana.title("Administrar Productos")
    ventana.geometry("450x500")
    ventana.config(bg=COLORES["fondo"])

    tk.Label(
        ventana, text="Administrar Productos",
        font=FUENTE_TITULO, bg=COLORES["fondo"], fg=COLORES["texto"]
    ).pack(pady=15)

    # TODO (Estudiante 3): formulario para agregar/editar/eliminar.
    #   - Para agregar: usar generar_id(lista, "PR") y validar_precio()
    #   - Guardar con guardar_json(RUTA_PRODUCTOS, lista)
