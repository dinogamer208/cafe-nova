# ============================================================
#  caja.py — Módulo de Control de Caja · Café Nova
#  Funciones:
#    · control_caja(ventana)  → Botón 6
#
#  Cambios:
#    · Fix: filtra pedidos comparando solo DD/MM/YYYY aunque
#           pedidos.py guarde fecha y hora juntas.
#    · Nuevo: calendario para filtrar historial por fecha.
#    · Nuevo: botón Cerrar en cada pestaña.
#
#  Programador: Estudiante 4
# ============================================================

import tkinter as tk
import csv
import os
from tkinter import messagebox
from datetime import datetime
import calendar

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
    RUTA_PEDIDOS,   # datos/pedidos.json  — lo escribe el Estudiante 3
    RUTA_CIERRES,   # datos/cierres.json  — donde guardamos los cierres
    ajustar_ventana,
)

# Alias para que el código interno sea más claro
RUTA_CAJA = RUTA_CIERRES


# ════════════════════════════════════════════════════════════
#  HELPERS INTERNOS
# ════════════════════════════════════════════════════════════

def _solo_fecha(cadena):
    """
    Extrae solo DD/MM/YYYY de una cadena que puede ser
    "DD/MM/YYYY HH:MM" o ya solo "DD/MM/YYYY".
    Así el filtro funciona sin importar cómo guardó pedidos.py.
    """
    return cadena.strip()[:10]


def _pedidos_de_dia(dia):
    """
    Devuelve los pedidos cuya fecha (primeros 10 chars) coincide
    con el día indicado en formato DD/MM/YYYY.
    """
    todos = cargar_json(RUTA_PEDIDOS)
    return [p for p in todos if _solo_fecha(p.get("fecha", "")) == dia
            and p.get("estado") == "pagado"]


def _pedidos_de_hoy():
    return _pedidos_de_dia(fecha_hoy())


def _resumen_productos(pedidos):
    """
    Recorre los 'items' de una lista de pedidos y suma cuántas
    unidades se vendieron de cada producto, y el subtotal generado.

    Retorna:
        dict: { "Café Americano": {"cantidad": 5, "subtotal": 12.50}, ... }
    """
    resumen = {}
    for p in pedidos:
        for item in p.get("items", []):
            nombre = item.get("nombre", "—")
            cantidad = item.get("cantidad", 0)
            subtotal = item.get("subtotal", 0)
            if nombre not in resumen:
                resumen[nombre] = {"cantidad": 0, "subtotal": 0.0}
            resumen[nombre]["cantidad"] += cantidad
            resumen[nombre]["subtotal"] += float(subtotal)
    return resumen


def _esta_cerrada_hoy(cierres):
    hoy = fecha_hoy()
    return any(c.get("fecha", "") == hoy for c in cierres)


# ════════════════════════════════════════════════════════════
#  FUNCIÓN: _exportar_cierre_csv
#  Guarda el cierre del día como archivo CSV (Excel lo abre directo).
#  No requiere instalar nada — csv viene con Python.
# ════════════════════════════════════════════════════════════
def _exportar_cierre_csv(cierre, pedidos):
    """
    Crea un archivo CSV en datos/cierres_excel/ con el detalle del cierre.

    El archivo se llama "cierre_DD-MM-YYYY.csv" (ej. cierre_11-06-2026.csv).
    Excel y Google Sheets lo abren con doble clic.

    Parámetros:
        cierre  (dict): El cierre que se acaba de guardar.
        pedidos (list): Lista de los pedidos del día.

    Retorna:
        str: Ruta del archivo creado. None si falló.
    """
    try:
        # Carpeta donde guardar los CSV (la crea si no existe)
        carpeta = os.path.join("datos", "cierres_excel")
        os.makedirs(carpeta, exist_ok=True)

        # Nombre del archivo: cierre_11-06-2026.csv
        fecha_archivo = cierre["fecha"].replace("/", "-")
        ruta = os.path.join(carpeta, f"cierre_{fecha_archivo}.csv")

        # csv.writer maneja las comillas, comas y demás detalles
        with open(ruta, "w", newline="", encoding="utf-8-sig") as f:
            # utf-8-sig: con BOM, para que Excel muestre las tildes bien
            w = csv.writer(f)

            # Encabezado del archivo
            w.writerow(["CIERRE DE CAJA - CAFÉ NOVA"])
            w.writerow(["Fecha del cierre", cierre["fecha"]])
            w.writerow(["Hora del cierre",  cierre["hora_cierre"]])
            w.writerow(["ID del cierre",    cierre["id"]])
            w.writerow([])
            w.writerow(["DETALLE DE PEDIDOS DEL DÍA"])
            w.writerow(["ID pedido", "Cliente", "Fecha y hora", "Total ($)"])

            # Una fila por cada pedido del día
            for p in pedidos:
                w.writerow([
                    p.get("id", "—"),
                    p.get("cliente", p.get("nombre_cliente", "—")),
                    p.get("fecha", "—"),
                    f"{float(p.get('total', 0)):.2f}",
                ])

            # Resumen al final
            w.writerow([])
            w.writerow(["RESUMEN"])
            w.writerow(["Cantidad de pedidos", cierre["num_pedidos"]])
            w.writerow(["TOTAL DEL DÍA",       f"${cierre['total_ventas']:.2f}"])

        return ruta

    except Exception as e:
        print(f"No se pudo exportar el CSV: {e}")
        return None


# ════════════════════════════════════════════════════════════
#  WIDGET: CalendarioSimple
#  Mini-calendario tkinter sin dependencias externas.
# ════════════════════════════════════════════════════════════

class CalendarioSimple(tk.Frame):
    """
    Muestra un mes con botones de día. Al hacer clic en un día
    llama a on_seleccion(fecha_str) con formato DD/MM/YYYY.
    """
    DIAS_SEMANA = ["Lu", "Ma", "Mi", "Ju", "Vi", "Sa", "Do"]

    def __init__(self, parent, on_seleccion, **kwargs):
        super().__init__(parent, bg=COLORES["fondo"], **kwargs)
        self.on_seleccion = on_seleccion
        hoy = datetime.now()
        self.año  = hoy.year
        self.mes  = hoy.month
        self._construir()

    def _construir(self):
        for w in self.winfo_children():
            w.destroy()

        # ── Fila de navegación ──
        nav = tk.Frame(self, bg=COLORES["fondo"])
        nav.pack(fill="x")

        tk.Button(nav, text="◀", font=("Arial", 10, "bold"),
                  bg=COLORES["secundario"], fg=COLORES["blanco"],
                  relief="flat", cursor="hand2", width=2,
                  command=self._mes_anterior).pack(side="left")

        nombre_mes = datetime(self.año, self.mes, 1).strftime("%B %Y").capitalize()
        tk.Label(nav, text=nombre_mes,
                 font=("Arial", 10, "bold"),
                 bg=COLORES["fondo"], fg=COLORES["texto"],
                 width=16).pack(side="left", expand=True)

        tk.Button(nav, text="▶", font=("Arial", 10, "bold"),
                  bg=COLORES["secundario"], fg=COLORES["blanco"],
                  relief="flat", cursor="hand2", width=2,
                  command=self._mes_siguiente).pack(side="right")

        # ── Cabecera días de la semana ──
        cabecera = tk.Frame(self, bg=COLORES["fondo"])
        cabecera.pack(fill="x", pady=(4, 0))
        for i, d in enumerate(self.DIAS_SEMANA):
            tk.Label(cabecera, text=d, font=("Arial", 8, "bold"),
                     bg=COLORES["fondo"], fg=COLORES["primario"],
                     width=3).grid(row=0, column=i, padx=1)

        # ── Cuadrícula de días ──
        grilla = tk.Frame(self, bg=COLORES["fondo"])
        grilla.pack()

        primer_dia, total_dias = calendar.monthrange(self.año, self.mes)
        col = primer_dia  # lunes=0
        fila = 0

        for dia in range(1, total_dias + 1):
            fecha_str = f"{dia:02d}/{self.mes:02d}/{self.año}"
            btn = tk.Button(
                grilla, text=str(dia),
                font=("Arial", 8),
                bg="white", fg=COLORES["texto"],
                relief="solid", bd=1,
                width=3, cursor="hand2",
                command=lambda f=fecha_str: self.on_seleccion(f),
            )
            btn.grid(row=fila, column=col, padx=1, pady=1)
            col += 1
            if col > 6:
                col = 0
                fila += 1

    def _mes_anterior(self):
        if self.mes == 1:
            self.mes = 12
            self.año -= 1
        else:
            self.mes -= 1
        self._construir()

    def _mes_siguiente(self):
        if self.mes == 12:
            self.mes = 1
            self.año += 1
        else:
            self.mes += 1
        self._construir()


# ════════════════════════════════════════════════════════════
#  FUNCIÓN PRINCIPAL: control_caja
# ════════════════════════════════════════════════════════════

def control_caja(ventana_padre):
    """
    Abre la ventana de Control de Caja con tres pestañas:
      · Resumen del día  — pedidos de hoy y total.
      · Cierre de caja   — botón para cerrar el día.
      · Historial        — cierres anteriores con filtro por calendario.
    """

    ventana = tk.Toplevel(ventana_padre)
    ventana.title("Control de Caja — Café Nova")
    ventana.config(bg=COLORES["fondo"])
    ajustar_ventana(ventana, 580, 660)

    # ── Encabezado ───────────────────────────────────────────
    enc = tk.Frame(ventana, bg=COLORES["primario"], height=70)
    enc.pack(fill="x")
    enc.pack_propagate(False)
    tk.Label(enc, text="💰  Control de Caja",
             font=FUENTE_TITULO,
             bg=COLORES["primario"], fg=COLORES["blanco"]).pack(pady=18)

    # ── Pestañas ─────────────────────────────────────────────
    barra = tk.Frame(ventana, bg=COLORES["fondo"])
    barra.pack(fill="x", padx=20, pady=(12, 0))

    area = tk.Frame(ventana, bg=COLORES["fondo"])
    area.pack(fill="both", expand=True, padx=20, pady=8)

    frames = {}
    botones_tab = {}

    def mostrar_tab(nombre):
        for f in frames.values():
            f.pack_forget()
        frames[nombre].pack(fill="both", expand=True)
        for n, b in botones_tab.items():
            b.config(bg=COLORES["primario"] if n == nombre else COLORES["secundario"])
        if nombre == "resumen":
            _cargar_resumen()
        elif nombre == "historial":
            _cargar_historial()

    for etiq, clave in [("📋 Resumen del día", "resumen"),
                         ("🔒 Cierre de caja",  "cierre"),
                         ("📂 Historial",        "historial")]:
        b = tk.Button(barra, text=etiq,
                      font=("Arial", 10, "bold"),
                      bg=COLORES["secundario"], fg=COLORES["blanco"],
                      relief="flat", padx=10, pady=6, cursor="hand2",
                      command=lambda c=clave: mostrar_tab(c))
        b.pack(side="left", padx=(0, 5))
        botones_tab[clave] = b

    # ════════════════════════════════════════════════════════
    #  PESTAÑA 1 — RESUMEN DEL DÍA
    # ════════════════════════════════════════════════════════
    frame_resumen = tk.Frame(area, bg=COLORES["fondo"])
    frames["resumen"] = frame_resumen

    tk.Label(frame_resumen, text=f"Fecha: {fecha_hoy()}",
             font=FUENTE_NORMAL, bg=COLORES["fondo"],
             fg=COLORES["texto"], anchor="w").pack(fill="x", pady=(4, 6))

    frame_lista = tk.Frame(frame_resumen, bg=COLORES["fondo"])
    frame_lista.pack(fill="both", expand=True)

    sb_res = tk.Scrollbar(frame_lista)
    sb_res.pack(side="right", fill="y")

    txt_resumen = tk.Text(frame_lista, font=FUENTE_NORMAL,
                          bg="white", fg=COLORES["texto"],
                          relief="solid", bd=1, state="disabled",
                          yscrollcommand=sb_res.set, wrap="word")
    txt_resumen.pack(fill="both", expand=True)
    sb_res.config(command=txt_resumen.yview)

    lbl_total = tk.Label(frame_resumen, text="Total del día: $0.00",
                         font=("Arial", 13, "bold"),
                         bg=COLORES["fondo"], fg=COLORES["primario"])
    lbl_total.pack(pady=(6, 0))

    def _cargar_resumen():
        pedidos = _pedidos_de_hoy()
        txt_resumen.config(state="normal")
        txt_resumen.delete("1.0", tk.END)
        if not pedidos:
            txt_resumen.insert(tk.END, "No hay pedidos registrados hoy.")
            lbl_total.config(text="Total del día: $0.00")
        else:
            total_dia = 0.0
            for p in pedidos:
                monto = float(p.get("total", 0))
                total_dia += monto
                txt_resumen.insert(tk.END,
                    f"ID Pedido : {p.get('id', '—')}\n"
                    f"Fecha/Hora: {p.get('fecha', '—')}\n"
                    f"Cliente   : {p.get('cliente', 'Consumidor final')}\n"
                    f"Total     : ${monto:.2f}\n"
                    f"Estado    : {p.get('estado', '—')}\n"
                    f"{'─' * 42}\n"
                )
            lbl_total.config(text=f"Total del día: ${total_dia:.2f}")
        txt_resumen.config(state="disabled")

    # Botón cerrar — pestaña resumen
    tk.Button(frame_resumen, text="✖  Cerrar",
              font=FUENTE_BOTON,
              bg=COLORES["error"], fg=COLORES["blanco"],
              relief="flat", pady=6, cursor="hand2",
              command=ventana.destroy).pack(fill="x", pady=(8, 0))

    # ════════════════════════════════════════════════════════
    #  PESTAÑA 2 — CIERRE DE CAJA
    # ════════════════════════════════════════════════════════
    frame_cierre = tk.Frame(area, bg=COLORES["fondo"])
    frames["cierre"] = frame_cierre

    tk.Label(frame_cierre, text="Cierre de caja del día",
             font=FUENTE_TITULO,
             bg=COLORES["fondo"], fg=COLORES["texto"]).pack(pady=(20, 6))

    tk.Label(frame_cierre,
             text="Al cerrar la caja se guardará un resumen del día\n"
                  "con el total de ventas. Esta acción no se puede deshacer.",
             font=FUENTE_NORMAL, bg=COLORES["fondo"],
             fg=COLORES["texto"], justify="center").pack(pady=(0, 16))

    lbl_preview = tk.Label(frame_cierre, text="",
                           font=("Arial", 12, "bold"),
                           bg=COLORES["fondo"], fg=COLORES["primario"])
    lbl_preview.pack(pady=(0, 8))

    lbl_estado_cierre = tk.Label(frame_cierre, text="",
                                 font=FUENTE_NORMAL, bg=COLORES["fondo"])
    lbl_estado_cierre.pack()

    def _preview_cierre():
        pedidos = _pedidos_de_hoy()
        total = sum(float(p.get("total", 0)) for p in pedidos)
        lbl_preview.config(
            text=f"Pedidos hoy: {len(pedidos)}   |   Total: ${total:.2f}")

    def _cerrar_caja():
        cierres = cargar_json(RUTA_CAJA)
        if _esta_cerrada_hoy(cierres):
            lbl_estado_cierre.config(
                text="⚠ La caja ya fue cerrada hoy.", fg="orange")
            return
        pedidos = _pedidos_de_hoy()
        if not pedidos:
            lbl_estado_cierre.config(
                text="⚠ No hay pedidos hoy. No se puede cerrar una caja vacía.",
                fg="red")
            return
        total_dia = sum(float(p.get("total", 0)) for p in pedidos)
        confirmar = messagebox.askyesno(
            "Confirmar cierre",
            f"¿Cerrar la caja del {fecha_hoy()}?\n\n"
            f"Pedidos: {len(pedidos)}\n"
            f"Total:   ${total_dia:.2f}"
        )
        if not confirmar:
            return
        cierre = {
            "id":           generar_id(cierres, "CJ"),
            "fecha":        fecha_hoy(),
            "hora_cierre":  hora_actual(),
            "total_ventas": round(total_dia, 2),
            "num_pedidos":  len(pedidos),
            "productos":    _resumen_productos(pedidos),
        }
        cierres.append(cierre)
        guardar_json(RUTA_CAJA, cierres)

        # Exportar el cierre a un archivo CSV (lo abre Excel directo)
        ruta_excel = _exportar_cierre_csv(cierre, pedidos)
        if ruta_excel:
            lbl_estado_cierre.config(
                text=f"✓ Caja cerrada. Total: ${total_dia:.2f}\nExcel: {ruta_excel}",
                fg="green")
        else:
            lbl_estado_cierre.config(
                text=f"✓ Caja cerrada. Total del día: ${total_dia:.2f}", fg="green")

    tk.Button(frame_cierre, text="👁  Ver resumen antes de cerrar",
              font=FUENTE_BOTON,
              bg=COLORES["secundario"], fg=COLORES["blanco"],
              relief="flat", padx=20, pady=8, cursor="hand2",
              command=_preview_cierre).pack(fill="x", padx=40, pady=(0, 8))

    tk.Button(frame_cierre, text="🔒  Cerrar Caja del Día",
              font=FUENTE_BOTON,
              bg=COLORES["acento"], fg=COLORES["blanco"],
              relief="flat", padx=20, pady=10, cursor="hand2",
              command=_cerrar_caja).pack(fill="x", padx=40)

    # Botón cerrar — pestaña cierre
    tk.Button(frame_cierre, text="✖  Cerrar",
              font=FUENTE_BOTON,
              bg=COLORES["error"], fg=COLORES["blanco"],
              relief="flat", pady=6, cursor="hand2",
              command=ventana.destroy).pack(fill="x", padx=40, pady=(16, 0))

    # ════════════════════════════════════════════════════════
    #  PESTAÑA 3 — HISTORIAL CON CALENDARIO
    # ════════════════════════════════════════════════════════
    frame_historial = tk.Frame(area, bg=COLORES["fondo"])
    frames["historial"] = frame_historial

    # ── Fila superior: calendario izquierda, resultados derecha ──
    fila_hist = tk.Frame(frame_historial, bg=COLORES["fondo"])
    fila_hist.pack(fill="both", expand=True)

    # Columna izquierda — calendario
    col_cal = tk.Frame(fila_hist, bg=COLORES["fondo"])
    col_cal.pack(side="left", anchor="n", padx=(0, 10))

    tk.Label(col_cal, text="Filtrar por fecha:",
             font=("Arial", 9, "bold"),
             bg=COLORES["fondo"], fg=COLORES["texto"]).pack(anchor="w")

    lbl_fecha_sel = tk.Label(col_cal, text="Mostrando: todos",
                             font=("Arial", 8),
                             bg=COLORES["fondo"], fg=COLORES["primario"])
    lbl_fecha_sel.pack(anchor="w", pady=(0, 4))

    # Columna derecha — lista de cierres
    col_lista = tk.Frame(fila_hist, bg=COLORES["fondo"])
    col_lista.pack(side="left", fill="both", expand=True)

    tk.Label(col_lista, text="Cierres de caja",
             font=FUENTE_TITULO,
             bg=COLORES["fondo"], fg=COLORES["texto"],
             anchor="w").pack(fill="x")

    sb_hist = tk.Scrollbar(col_lista)
    sb_hist.pack(side="right", fill="y")

    txt_historial = tk.Text(col_lista, font=("Arial", 9),
                            bg="white", fg=COLORES["texto"],
                            relief="solid", bd=1, state="disabled",
                            yscrollcommand=sb_hist.set, wrap="word")
    txt_historial.pack(fill="both", expand=True)
    sb_hist.config(command=txt_historial.yview)

    lbl_acumulado = tk.Label(frame_historial, text="",
                             font=("Arial", 10, "bold"),
                             bg=COLORES["fondo"], fg=COLORES["primario"])
    lbl_acumulado.pack(pady=(4, 0))

    # Estado del filtro activo (None = mostrar todos)
    filtro_fecha = [None]

    def _mostrar_cierres(cierres_filtrados, todos):
        txt_historial.config(state="normal")
        txt_historial.delete("1.0", tk.END)
        if not cierres_filtrados:
            txt_historial.insert(tk.END, "No hay cierres para la fecha seleccionada.")
            lbl_acumulado.config(text="")
        else:
            for c in reversed(cierres_filtrados):
                txt_historial.insert(tk.END,
                    f"ID Cierre : {c.get('id', '—')}\n"
                    f"Fecha     : {c.get('fecha', '—')}\n"
                    f"Hora      : {c.get('hora_cierre', '—')}\n"
                    f"Pedidos   : {c.get('num_pedidos', 0)}\n"
                    f"Total     : ${float(c.get('total_ventas', 0)):.2f}\n"
                )
                productos = c.get("productos", {})
                if productos:
                    txt_historial.insert(tk.END, "  Productos vendidos:\n")
                    for nombre, datos in productos.items():
                        cant = datos.get("cantidad", 0)
                        sub  = float(datos.get("subtotal", 0))
                        txt_historial.insert(tk.END,
                            f"   · {nombre:<22} x{cant:<3}  ${sub:>6.2f}\n")
                txt_historial.insert(tk.END, f"{'─' * 38}\n")
            total_filtrado = sum(float(c.get("total_ventas", 0)) for c in cierres_filtrados)
            total_global   = sum(float(c.get("total_ventas", 0)) for c in todos)
            if filtro_fecha[0]:
                lbl_acumulado.config(
                    text=f"Total del día seleccionado: ${total_filtrado:.2f}   "
                         f"(acumulado global: ${total_global:.2f})")
            else:
                lbl_acumulado.config(
                    text=f"Total acumulado (todos los días): ${total_global:.2f}")
        txt_historial.config(state="disabled")

    def _cargar_historial(fecha=None):
        todos = cargar_json(RUTA_CAJA)
        if fecha:
            filtrados = [c for c in todos if c.get("fecha", "") == fecha]
        else:
            filtrados = todos
        _mostrar_cierres(filtrados, todos)

    def _al_seleccionar_fecha(fecha_str):
        filtro_fecha[0] = fecha_str
        lbl_fecha_sel.config(text=f"Mostrando: {fecha_str}")
        _cargar_historial(fecha_str)

    def _mostrar_todos():
        filtro_fecha[0] = None
        lbl_fecha_sel.config(text="Mostrando: todos")
        _cargar_historial()

    # Montar calendario
    cal = CalendarioSimple(col_cal, on_seleccion=_al_seleccionar_fecha)
    cal.pack()

    tk.Button(col_cal, text="Ver todos",
              font=("Arial", 8, "bold"),
              bg=COLORES["secundario"], fg=COLORES["blanco"],
              relief="flat", cursor="hand2",
              command=_mostrar_todos).pack(fill="x", pady=(4, 0))

    # Botón cerrar — pestaña historial
    tk.Button(frame_historial, text="✖  Cerrar",
              font=FUENTE_BOTON,
              bg=COLORES["error"], fg=COLORES["blanco"],
              relief="flat", pady=6, cursor="hand2",
              command=ventana.destroy).pack(fill="x", pady=(8, 0))

    # ── Mostrar pestaña inicial ──────────────────────────────
    mostrar_tab("resumen")
