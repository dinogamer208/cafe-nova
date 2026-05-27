# ============================================================
#  caja.py — Módulo de Control de Caja · Café Nova
#  Funciones:
#    · control_caja(ventana)  → Botón 6
#
#  Los ingresos se leen desde datos/pedidos.json,
#  que genera el Estudiante 3 con pedidos.py.
#  Los cierres de caja se guardan en datos/caja.json.
#
#  Programador: Estudiante 4
# ============================================================

import tkinter as tk
from tkinter import messagebox
from datetime import datetime

from Script.utils import (
    COLORES,
    FUENTE_NORMAL,
    FUENTE_TITULO,
    FUENTE_BOTON,
    cargar_json,
    guardar_json,
    generar_id,
    fecha_hoy,
    hora_actual,
    RUTA_PEDIDOS,   # datos/pedidos.json  → lo escribe el Estudiante 3
    RUTA_CIERRES,   # datos/cierres.json  → donde guardamos los cierres de caja
)

# ════════════════════════════════════════════════════════════
#  HELPERS INTERNOS
# ════════════════════════════════════════════════════════════

def _pedidos_de_hoy():
    """
    Lee pedidos.json y devuelve solo los pedidos cuya fecha
    coincide con hoy. Cada pedido debe tener al menos:
        { "id", "fecha", "total", "estado" }
    Si el archivo no existe o está vacío, devuelve lista vacía.
    """
    hoy = fecha_hoy()
    todos = cargar_json(RUTA_PEDIDOS)
    return [p for p in todos if p.get("fecha", "") == hoy]


def _esta_cerrada_hoy(cierres):
    """
    Devuelve True si ya se hizo un cierre de caja hoy.
    Impide cerrar la caja dos veces en el mismo día.
    """
    hoy = fecha_hoy()
    return any(c.get("fecha", "") == hoy for c in cierres)


# ════════════════════════════════════════════════════════════
#  FUNCIÓN PRINCIPAL: control_caja
# ════════════════════════════════════════════════════════════

def control_caja(ventana_padre):
    """
    Abre la ventana de Control de Caja con tres pestañas:
      · Resumen del día  — ingresos de hoy y total acumulado.
      · Cierre de caja   — botón para cerrar y registrar el cierre.
      · Historial        — cierres anteriores guardados en caja.json.

    Parámetros:
        ventana_padre (tk.Tk): Ventana principal de Café Nova.
    """

    # ── Ventana ──────────────────────────────────────────────
    ventana = tk.Toplevel(ventana_padre)
    ventana.title("Control de Caja — Café Nova")
    ventana.geometry("560x620")
    ventana.resizable(False, False)
    ventana.config(bg=COLORES["fondo"])

    # ── Encabezado ───────────────────────────────────────────
    enc = tk.Frame(ventana, bg=COLORES["primario"], height=70)
    enc.pack(fill="x")
    enc.pack_propagate(False)
    tk.Label(
        enc, text="💰  Control de Caja",
        font=FUENTE_TITULO,
        bg=COLORES["primario"], fg=COLORES["blanco"],
    ).pack(pady=18)

    # ── Barra de pestañas ────────────────────────────────────
    barra = tk.Frame(ventana, bg=COLORES["fondo"])
    barra.pack(fill="x", padx=20, pady=(12, 0))

    area = tk.Frame(ventana, bg=COLORES["fondo"])
    area.pack(fill="both", expand=True, padx=20, pady=10)

    frames = {}

    def mostrar_tab(nombre):
        for f in frames.values():
            f.pack_forget()
        frames[nombre].pack(fill="both", expand=True)
        for n, b in botones_tab.items():
            b.config(bg=COLORES["primario"] if n == nombre else COLORES["secundario"])
        # Refrescar datos al cambiar de pestaña
        if nombre == "resumen":
            _cargar_resumen()
        elif nombre == "historial":
            _cargar_historial()

    botones_tab = {}
    for etiq, clave in [("📋 Resumen del día", "resumen"),
                         ("🔒 Cierre de caja",  "cierre"),
                         ("📂 Historial",        "historial")]:
        b = tk.Button(
            barra, text=etiq,
            font=("Arial", 10, "bold"),
            bg=COLORES["secundario"], fg=COLORES["blanco"],
            relief="flat", padx=10, pady=6, cursor="hand2",
            command=lambda c=clave: mostrar_tab(c),
        )
        b.pack(side="left", padx=(0, 5))
        botones_tab[clave] = b

    # ════════════════════════════════════════════════════════
    #  PESTAÑA 1 — RESUMEN DEL DÍA
    # ════════════════════════════════════════════════════════
    frame_resumen = tk.Frame(area, bg=COLORES["fondo"])
    frames["resumen"] = frame_resumen

    # Etiqueta de fecha
    tk.Label(
        frame_resumen,
        text=f"Fecha: {fecha_hoy()}",
        font=FUENTE_NORMAL,
        bg=COLORES["fondo"], fg=COLORES["texto"],
        anchor="w",
    ).pack(fill="x", pady=(4, 8))

    # Área scrollable para la lista de pedidos
    frame_lista = tk.Frame(frame_resumen, bg=COLORES["fondo"])
    frame_lista.pack(fill="both", expand=True)

    sb_resumen = tk.Scrollbar(frame_lista)
    sb_resumen.pack(side="right", fill="y")

    txt_resumen = tk.Text(
        frame_lista,
        font=FUENTE_NORMAL,
        bg="white", fg=COLORES["texto"],
        relief="solid", bd=1, state="disabled",
        yscrollcommand=sb_resumen.set, wrap="word",
    )
    txt_resumen.pack(fill="both", expand=True)
    sb_resumen.config(command=txt_resumen.yview)

    # Etiqueta de total (abajo del listado)
    lbl_total = tk.Label(
        frame_resumen, text="Total del día: $0.00",
        font=("Arial", 13, "bold"),
        bg=COLORES["fondo"], fg=COLORES["primario"],
    )
    lbl_total.pack(pady=(8, 0))

    def _cargar_resumen():
        """Rellena el área de texto con los pedidos de hoy."""
        pedidos = _pedidos_de_hoy()
        txt_resumen.config(state="normal")
        txt_resumen.delete("1.0", tk.END)

        if not pedidos:
            txt_resumen.insert(tk.END, "No hay pedidos registrados hoy.")
            lbl_total.config(text="Total del día: $0.00")
        else:
            total_dia = 0.0
            for p in pedidos:
                total_pedido = float(p.get("total", 0))
                total_dia += total_pedido
                txt_resumen.insert(tk.END,
                    f"ID Pedido : {p.get('id', '—')}\n"
                    f"Hora      : {p.get('hora', '—')}\n"
                    f"Cliente   : {p.get('cliente', 'Consumidor final')}\n"
                    f"Total     : ${total_pedido:.2f}\n"
                    f"Estado    : {p.get('estado', '—')}\n"
                    f"{'─' * 42}\n"
                )
            lbl_total.config(text=f"Total del día: ${total_dia:.2f}")

        txt_resumen.config(state="disabled")

    # ════════════════════════════════════════════════════════
    #  PESTAÑA 2 — CIERRE DE CAJA
    # ════════════════════════════════════════════════════════
    frame_cierre = tk.Frame(area, bg=COLORES["fondo"])
    frames["cierre"] = frame_cierre

    tk.Label(
        frame_cierre,
        text="Cierre de caja del día",
        font=FUENTE_TITULO,
        bg=COLORES["fondo"], fg=COLORES["texto"],
    ).pack(pady=(20, 6))

    tk.Label(
        frame_cierre,
        text=(
            "Al cerrar la caja se guardará un resumen del día\n"
            "con el total de ventas. Esta acción no se puede deshacer."
        ),
        font=FUENTE_NORMAL,
        bg=COLORES["fondo"], fg=COLORES["texto"],
        justify="center",
    ).pack(pady=(0, 20))

    # Etiqueta que muestra el resumen antes de confirmar
    lbl_preview = tk.Label(
        frame_cierre, text="",
        font=("Arial", 12, "bold"),
        bg=COLORES["fondo"], fg=COLORES["primario"],
    )
    lbl_preview.pack(pady=(0, 10))

    lbl_estado_cierre = tk.Label(
        frame_cierre, text="",
        font=FUENTE_NORMAL,
        bg=COLORES["fondo"],
    )
    lbl_estado_cierre.pack()

    def _preview_cierre():
        """Muestra el total calculado antes de confirmar el cierre."""
        pedidos = _pedidos_de_hoy()
        total = sum(float(p.get("total", 0)) for p in pedidos)
        lbl_preview.config(
            text=f"Pedidos hoy: {len(pedidos)}   |   Total: ${total:.2f}"
        )

    def _cerrar_caja():
        """Guarda el cierre en caja.json si no se ha cerrado hoy."""
        cierres = cargar_json(RUTA_CIERRES)

        if _esta_cerrada_hoy(cierres):
            lbl_estado_cierre.config(
                text="⚠ La caja ya fue cerrada hoy.", fg="orange"
            )
            return

        pedidos = _pedidos_de_hoy()
        if not pedidos:
            lbl_estado_cierre.config(
                text="⚠ No hay pedidos hoy. No se puede cerrar una caja vacía.",
                fg="red",
            )
            return

        confirmar = messagebox.askyesno(
            "Confirmar cierre",
            f"¿Cerrar la caja del {fecha_hoy()}?\n\n"
            f"Pedidos: {len(pedidos)}\n"
            f"Total:   ${sum(float(p.get('total',0)) for p in pedidos):.2f}"
        )
        if not confirmar:
            return

        total_dia = sum(float(p.get("total", 0)) for p in pedidos)
        cierre = {
            "id":             generar_id(cierres, "CJ"),
            "fecha":          fecha_hoy(),
            "hora_cierre":    hora_actual(),
            "total_ventas":   round(total_dia, 2),
            "num_pedidos":    len(pedidos),
        }
        cierres.append(cierre)
        guardar_json(RUTA_CIERRES, cierres)

        lbl_estado_cierre.config(
            text=f"✓ Caja cerrada. Total del día: ${total_dia:.2f}", fg="green"
        )

    tk.Button(
        frame_cierre,
        text="👁  Ver resumen antes de cerrar",
        font=FUENTE_BOTON,
        bg=COLORES["secundario"], fg=COLORES["blanco"],
        relief="flat", padx=20, pady=8,
        cursor="hand2",
        command=_preview_cierre,
    ).pack(fill="x", padx=40, pady=(0, 8))

    tk.Button(
        frame_cierre,
        text="🔒  Cerrar Caja del Día",
        font=FUENTE_BOTON,
        bg=COLORES["acento"], fg=COLORES["blanco"],
        activebackground=COLORES.get("error", "#c0392b"),
        activeforeground=COLORES["blanco"],
        relief="flat", padx=20, pady=10,
        cursor="hand2",
        command=_cerrar_caja,
    ).pack(fill="x", padx=40)

    # ════════════════════════════════════════════════════════
    #  PESTAÑA 3 — HISTORIAL DE CIERRES
    # ════════════════════════════════════════════════════════
    frame_historial = tk.Frame(area, bg=COLORES["fondo"])
    frames["historial"] = frame_historial

    tk.Label(
        frame_historial,
        text="Cierres de caja anteriores",
        font=FUENTE_TITULO,
        bg=COLORES["fondo"], fg=COLORES["texto"],
        anchor="w",
    ).pack(fill="x", pady=(4, 8))

    frame_hist_scroll = tk.Frame(frame_historial, bg=COLORES["fondo"])
    frame_hist_scroll.pack(fill="both", expand=True)

    sb_hist = tk.Scrollbar(frame_hist_scroll)
    sb_hist.pack(side="right", fill="y")

    txt_historial = tk.Text(
        frame_hist_scroll,
        font=FUENTE_NORMAL,
        bg="white", fg=COLORES["texto"],
        relief="solid", bd=1, state="disabled",
        yscrollcommand=sb_hist.set, wrap="word",
    )
    txt_historial.pack(fill="both", expand=True)
    sb_hist.config(command=txt_historial.yview)

    # Etiqueta de total acumulado histórico
    lbl_acumulado = tk.Label(
        frame_historial, text="",
        font=("Arial", 11, "bold"),
        bg=COLORES["fondo"], fg=COLORES["primario"],
    )
    lbl_acumulado.pack(pady=(6, 0))

    def _cargar_historial():
        """Rellena el historial con todos los cierres guardados."""
        cierres = cargar_json(RUTA_CIERRES)
        txt_historial.config(state="normal")
        txt_historial.delete("1.0", tk.END)

        if not cierres:
            txt_historial.insert(tk.END, "Aún no hay cierres de caja registrados.")
            lbl_acumulado.config(text="")
        else:
            # Mostrar del más reciente al más antiguo
            for c in reversed(cierres):
                txt_historial.insert(tk.END,
                    f"ID Cierre : {c.get('id', '—')}\n"
                    f"Fecha     : {c.get('fecha', '—')}\n"
                    f"Hora      : {c.get('hora_cierre', '—')}\n"
                    f"Pedidos   : {c.get('num_pedidos', 0)}\n"
                    f"Total     : ${float(c.get('total_ventas', 0)):.2f}\n"
                    f"{'─' * 42}\n"
                )
            total_acum = sum(float(c.get("total_ventas", 0)) for c in cierres)
            lbl_acumulado.config(
                text=f"Total acumulado (todos los días): ${total_acum:.2f}"
            )

        txt_historial.config(state="disabled")

    # ── Mostrar pestaña inicial y cargar datos ───────────────
    mostrar_tab("resumen")
