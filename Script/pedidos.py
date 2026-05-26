# ============================================================
#  pedidos.py — Módulo de pedidos del sistema Café Nova
#  Botón 2: tomar_pedido
#  Botón 3: calcular_total
#  Botón 5: historial
# ============================================================

import tkinter as tk
from tkinter import ttk, messagebox
import json
import os

# ── Rutas ──────────────────────────────────────────────────
RUTA_PRODUCTOS = os.path.join("datos", "productos.json")
RUTA_PEDIDOS   = os.path.join("datos", "pedidos.json")

# ── Estilos ────────────────────────────────────────────────
COLOR_PRIMARIO   = "#1F4E79"
COLOR_SECUNDARIO = "#2E75B6"
COLOR_ACENTO     = "#E07B2A"
COLOR_FONDO      = "#F5F5F5"
COLOR_BLANCO     = "#FFFFFF"
COLOR_ERROR      = "#CC3300"
COLOR_EXITO      = "#1A7A5E"
COLOR_TEXTO      = "#222222"

FUENTE_NORMAL = ("Arial", 11)
FUENTE_TITULO = ("Arial", 14, "bold")
FUENTE_BOTON  = ("Arial", 11, "bold")


# ============================================================
#  HELPERS JSON
# ============================================================

def _cargar(ruta):
    try:
        with open(ruta, "r", encoding="utf-8") as f:
            return json.load(f)
    except Exception:
        return []

def _guardar(ruta, datos):
    os.makedirs("datos", exist_ok=True)
    with open(ruta, "w", encoding="utf-8") as f:
        json.dump(datos, f, indent=4, ensure_ascii=False)

def _generar_id(lista, prefijo=""):
    return f"{prefijo}{len(lista) + 1:03d}"

def _hora_actual():
    from datetime import datetime
    return datetime.now().strftime("%d/%m/%Y %H:%M")

def _calcular_iva(subtotal, iva=0.13):
    monto_iva = round(subtotal * iva, 2)
    return {
        "subtotal": round(subtotal, 2),
        "iva":      monto_iva,
        "total":    round(subtotal + monto_iva, 2),
    }

def _guardar_factura_txt(pedido):
    carpeta = os.path.join("datos", "facturas")
    os.makedirs(carpeta, exist_ok=True)
    ruta = os.path.join(carpeta, f"factura_{pedido['id']}.txt")
    lineas = [
        "=" * 46,
        "        CAFE NOVA - FACTURA",
        "=" * 46,
        f"  N Pedido : {pedido['id']}",
        f"  Cliente  : {pedido['cliente']}",
        f"  Fecha    : {pedido['fecha']}",
        "-" * 46,
        f"  {'PRODUCTO':<25} {'CANT':>4}  {'PRECIO':>8}",
        "-" * 46,
    ]
    for item in pedido["items"]:
        lineas.append(f"  {item['nombre']:<25} {item['cantidad']:>4}  ${item['subtotal']:>7.2f}")
    lineas += [
        "-" * 46,
        f"  {'Subtotal':<30} ${pedido['subtotal']:>7.2f}",
        f"  {'IVA (13%)':<30} ${pedido['iva']:>7.2f}",
        f"  {'TOTAL':<30} ${pedido['total']:>7.2f}",
        "=" * 46,
        "  Gracias por su visita!",
        "=" * 46,
    ]
    with open(ruta, "w", encoding="utf-8") as f:
        f.write("\n".join(lineas))
    return ruta


# ============================================================
#  HELPERS UI
# ============================================================

def _encabezado(win, texto):
    barra = tk.Frame(win, bg=COLOR_PRIMARIO, height=70)
    barra.pack(fill="x")
    barra.pack_propagate(False)
    tk.Label(barra, text=texto, font=("Arial", 16, "bold"),
             bg=COLOR_PRIMARIO, fg=COLOR_BLANCO).pack(expand=True)

def _btn(padre, texto, cmd, color=None, ancho=18):
    return tk.Button(padre, text=texto, font=FUENTE_BOTON,
                     bg=color or COLOR_SECUNDARIO, fg=COLOR_BLANCO,
                     activebackground=COLOR_PRIMARIO, activeforeground=COLOR_BLANCO,
                     relief="flat", width=ancho, pady=6, cursor="hand2", command=cmd)


# ============================================================
#  BOTÓN 2 — tomar_pedido
# ============================================================

def tomar_pedido(ventana_padre):
    productos_disponibles = _cargar(RUTA_PRODUCTOS)
    if not productos_disponibles:
        messagebox.showwarning("Sin productos",
            "No hay productos en el menu.\n\nAgrega productos primero desde\n'Administrar Productos'.",
            parent=ventana_padre)
        return

    win = tk.Toplevel(ventana_padre)
    win.title("Tomar Pedido - Cafe Nova")
    win.geometry("750x660")
    win.resizable(False, False)
    win.config(bg=COLOR_FONDO)
    win.grab_set()
    _encabezado(win, "Tomar Pedido")

    carrito = []

    # ── Menú disponible ──
    frame_top = tk.Frame(win, bg=COLOR_FONDO)
    frame_top.pack(fill="x", padx=20, pady=(12, 4))

    tk.Label(frame_top, text="Menu disponible:", font=FUENTE_TITULO,
             bg=COLOR_FONDO, fg=COLOR_TEXTO).grid(row=0, column=0, sticky="w", pady=(0, 4))

    tabla_menu = ttk.Treeview(frame_top, columns=("nombre", "categoria", "precio"),
                               show="headings", height=6, selectmode="browse")
    tabla_menu.heading("nombre",    text="Nombre")
    tabla_menu.heading("categoria", text="Categoria")
    tabla_menu.heading("precio",    text="Precio")
    tabla_menu.column("nombre",    width=230)
    tabla_menu.column("categoria", width=160)
    tabla_menu.column("precio",    width=90, anchor="e")
    tabla_menu.grid(row=1, column=0, columnspan=3, sticky="ew")

    for p in productos_disponibles:
        tabla_menu.insert("", tk.END,
                          values=(p["nombre"], p["categoria"], f"${p['precio']:.2f}"))

    tk.Label(frame_top, text="Cantidad:", font=FUENTE_NORMAL,
             bg=COLOR_FONDO).grid(row=2, column=0, sticky="w", pady=(8, 0))
    spin_cantidad = tk.Spinbox(frame_top, from_=1, to=99, width=6, font=FUENTE_NORMAL)
    spin_cantidad.grid(row=2, column=1, sticky="w", pady=(8, 0), padx=(6, 0))

    # ── Carrito ──
    frame_mid = tk.Frame(win, bg=COLOR_FONDO)
    frame_mid.pack(fill="x", padx=20, pady=(8, 4))

    tk.Label(frame_mid, text="Carrito:", font=FUENTE_TITULO,
             bg=COLOR_FONDO, fg=COLOR_TEXTO).pack(anchor="w")

    tabla_carrito = ttk.Treeview(frame_mid,
                                  columns=("nombre", "cantidad", "precio_unit", "subtotal"),
                                  show="headings", height=5, selectmode="browse")
    tabla_carrito.heading("nombre",      text="Producto")
    tabla_carrito.heading("cantidad",    text="Cant.")
    tabla_carrito.heading("precio_unit", text="P. Unit.")
    tabla_carrito.heading("subtotal",    text="Subtotal")
    tabla_carrito.column("nombre",      width=240)
    tabla_carrito.column("cantidad",    width=60,  anchor="center")
    tabla_carrito.column("precio_unit", width=90,  anchor="e")
    tabla_carrito.column("subtotal",    width=90,  anchor="e")
    tabla_carrito.pack(fill="x")

    # ── Label total (se define antes de actualizar_tabla_carrito) ──
    frame_bot = tk.Frame(win, bg=COLOR_FONDO)
    frame_bot.pack(fill="x", padx=20, pady=8)

    tk.Label(frame_bot, text="Nombre del cliente:", font=FUENTE_NORMAL,
             bg=COLOR_FONDO).grid(row=0, column=0, sticky="w")
    entry_cliente = tk.Entry(frame_bot, width=30, font=FUENTE_NORMAL)
    entry_cliente.grid(row=0, column=1, padx=(8, 0), sticky="w")

    lbl_total = tk.Label(frame_bot, text="Total (con IVA): $0.00",
                         font=("Arial", 12, "bold"), bg=COLOR_FONDO, fg=COLOR_PRIMARIO)
    lbl_total.grid(row=0, column=2, padx=(30, 0))

    def actualizar_tabla_carrito():
        for row in tabla_carrito.get_children():
            tabla_carrito.delete(row)
        for item in carrito:
            tabla_carrito.insert("", tk.END, values=(
                item["nombre"], item["cantidad"],
                f"${item['precio']:.2f}", f"${item['subtotal']:.2f}",
            ))
        subtotal = sum(i["subtotal"] for i in carrito)
        datos = _calcular_iva(subtotal)
        lbl_total.config(text=f"Total (con IVA): ${datos['total']:.2f}")

    def agregar_al_carrito():
        seleccion = tabla_menu.selection()
        if not seleccion:
            messagebox.showwarning("Sin seleccion", "Selecciona un producto del menu.", parent=win)
            return
        valores  = tabla_menu.item(seleccion[0], "values")
        nombre   = valores[0]
        precio   = float(valores[2].replace("$", ""))
        try:
            cantidad = int(spin_cantidad.get())
            if cantidad < 1:
                raise ValueError
        except ValueError:
            messagebox.showerror("Error", "Cantidad invalida.", parent=win)
            return
        for item in carrito:
            if item["nombre"] == nombre:
                item["cantidad"] += cantidad
                item["subtotal"] = round(item["precio"] * item["cantidad"], 2)
                actualizar_tabla_carrito()
                return
        carrito.append({"nombre": nombre, "precio": precio,
                        "cantidad": cantidad, "subtotal": round(precio * cantidad, 2)})
        actualizar_tabla_carrito()

    def quitar_del_carrito():
        seleccion = tabla_carrito.selection()
        if not seleccion:
            messagebox.showwarning("Sin seleccion", "Selecciona un item para quitar.", parent=win)
            return
        nombre = tabla_carrito.item(seleccion[0], "values")[0]
        for item in carrito:
            if item["nombre"] == nombre:
                carrito.remove(item)
                break
        actualizar_tabla_carrito()

    _btn(frame_top, "Agregar al carrito", agregar_al_carrito,
         color=COLOR_ACENTO, ancho=22).grid(row=2, column=2, padx=(16, 0), pady=(8, 0))

    _btn(frame_mid, "Quitar seleccionado", quitar_del_carrito,
         color=COLOR_ERROR, ancho=22).pack(anchor="e", pady=(4, 0))

    def confirmar_pedido():
        cliente = entry_cliente.get().strip()
        if not cliente:
            messagebox.showwarning("Campo vacio", "Ingresa el nombre del cliente.", parent=win)
            return
        if not carrito:
            messagebox.showwarning("Carrito vacio", "Agrega al menos un producto.", parent=win)
            return
        subtotal = sum(i["subtotal"] for i in carrito)
        datos    = _calcular_iva(subtotal)
        pedidos  = _cargar(RUTA_PEDIDOS)
        nuevo_id = _generar_id(pedidos, "PED")
        pedidos.append({
            "id":       nuevo_id,
            "cliente":  cliente,
            "fecha":    _hora_actual(),
            "items":    carrito.copy(),
            "subtotal": datos["subtotal"],
            "iva":      datos["iva"],
            "total":    datos["total"],
            "estado":   "pendiente",
        })
        _guardar(RUTA_PEDIDOS, pedidos)
        messagebox.showinfo("Pedido guardado",
            f"Pedido {nuevo_id} registrado.\n\nCliente : {cliente}\nTotal   : ${datos['total']:.2f}",
            parent=win)
        win.destroy()

    frame_botones = tk.Frame(win, bg=COLOR_FONDO)
    frame_botones.pack(pady=10)
    _btn(frame_botones, "Confirmar pedido", confirmar_pedido,
         color=COLOR_EXITO).pack(side="left", padx=10)
    _btn(frame_botones, "Cancelar", win.destroy,
         color=COLOR_ERROR).pack(side="left", padx=10)


# ============================================================
#  BOTÓN 3 — calcular_total
# ============================================================

def calcular_total(ventana_padre):
    pedidos_todos = _cargar(RUTA_PEDIDOS)
    pendientes    = [p for p in pedidos_todos if p.get("estado") == "pendiente"]

    if not pendientes:
        messagebox.showinfo("Sin pedidos pendientes",
                            "No hay pedidos pendientes en este momento.",
                            parent=ventana_padre)
        return

    win = tk.Toplevel(ventana_padre)
    win.title("Calcular Total / Factura - Cafe Nova")
    win.geometry("680x560")
    win.resizable(False, False)
    win.config(bg=COLOR_FONDO)
    win.grab_set()
    _encabezado(win, "Calcular Total y Factura")

    frame_lista = tk.Frame(win, bg=COLOR_FONDO)
    frame_lista.pack(fill="x", padx=20, pady=(12, 4))

    tk.Label(frame_lista, text="Pedidos pendientes:", font=FUENTE_TITULO,
             bg=COLOR_FONDO).pack(anchor="w")

    tabla_pedidos = ttk.Treeview(frame_lista,
                                  columns=("id", "cliente", "fecha", "total"),
                                  show="headings", height=5, selectmode="browse")
    tabla_pedidos.heading("id",      text="ID")
    tabla_pedidos.heading("cliente", text="Cliente")
    tabla_pedidos.heading("fecha",   text="Fecha")
    tabla_pedidos.heading("total",   text="Total")
    tabla_pedidos.column("id",      width=80)
    tabla_pedidos.column("cliente", width=180)
    tabla_pedidos.column("fecha",   width=140)
    tabla_pedidos.column("total",   width=90, anchor="e")
    tabla_pedidos.pack(fill="x")

    for p in pendientes:
        tabla_pedidos.insert("", tk.END,
                             values=(p["id"], p["cliente"], p["fecha"], f"${p['total']:.2f}"),
                             iid=p["id"])

    frame_detalle = tk.Frame(win, bg=COLOR_FONDO)
    frame_detalle.pack(fill="x", padx=20, pady=(8, 4))

    tk.Label(frame_detalle, text="Detalle:", font=FUENTE_TITULO,
             bg=COLOR_FONDO).pack(anchor="w")

    text_detalle = tk.Text(frame_detalle, height=8, font=("Courier", 10),
                           bg=COLOR_BLANCO, relief="flat", state="disabled")
    text_detalle.pack(fill="x")

    pedido_sel = [None]

    def mostrar_detalle(event):
        sel = tabla_pedidos.selection()
        if not sel:
            return
        pedido = next((p for p in pendientes if p["id"] == sel[0]), None)
        if not pedido:
            return
        pedido_sel[0] = pedido
        lineas = [
            f"N Pedido : {pedido['id']}",
            f"Cliente  : {pedido['cliente']}",
            f"Fecha    : {pedido['fecha']}",
            "-" * 44,
            f"{'Producto':<24} {'Cant':>4}  {'Subtotal':>8}",
            "-" * 44,
        ]
        for item in pedido["items"]:
            lineas.append(f"{item['nombre']:<24} {item['cantidad']:>4}  ${item['subtotal']:>7.2f}")
        lineas += [
            "-" * 44,
            f"{'Subtotal':<30} ${pedido['subtotal']:>7.2f}",
            f"{'IVA (13%)':<30} ${pedido['iva']:>7.2f}",
            f"{'TOTAL':<30} ${pedido['total']:>7.2f}",
        ]
        text_detalle.config(state="normal")
        text_detalle.delete("1.0", tk.END)
        text_detalle.insert(tk.END, "\n".join(lineas))
        text_detalle.config(state="disabled")

    tabla_pedidos.bind("<<TreeviewSelect>>", mostrar_detalle)

    frame_correo = tk.Frame(win, bg=COLOR_FONDO)
    frame_correo.pack(fill="x", padx=20, pady=(4, 2))
    tk.Label(frame_correo, text="Correo (opcional, simula envio):",
             font=FUENTE_NORMAL, bg=COLOR_FONDO).grid(row=0, column=0, sticky="w")
    entry_correo = tk.Entry(frame_correo, width=34, font=FUENTE_NORMAL)
    entry_correo.grid(row=0, column=1, padx=(8, 0))

    def generar_factura():
        pedido = pedido_sel[0]
        if not pedido:
            messagebox.showwarning("Sin seleccion", "Selecciona un pedido de la lista.", parent=win)
            return
        ruta_txt = _guardar_factura_txt(pedido)
        todos = _cargar(RUTA_PEDIDOS)
        for p in todos:
            if p["id"] == pedido["id"]:
                p["estado"] = "pagado"
                correo = entry_correo.get().strip()
                if correo:
                    p["correo_factura"] = correo
                break
        _guardar(RUTA_PEDIDOS, todos)
        correo = entry_correo.get().strip()
        msg_correo = f"\n\nFactura 'enviada' a: {correo}\n(simulacion - revisa el archivo .txt)" if correo else ""
        messagebox.showinfo("Factura generada",
                            f"Factura generada correctamente.\n\nGuardada en:\n{ruta_txt}{msg_correo}",
                            parent=win)
        win.destroy()

    frame_botones = tk.Frame(win, bg=COLOR_FONDO)
    frame_botones.pack(pady=12)
    _btn(frame_botones, "Generar factura", generar_factura,
         color=COLOR_EXITO).pack(side="left", padx=10)
    _btn(frame_botones, "Cerrar", win.destroy,
         color=COLOR_ERROR).pack(side="left", padx=10)


# ============================================================
#  BOTÓN 5 — historial
# ============================================================

def historial(ventana_padre):
    win = tk.Toplevel(ventana_padre)
    win.title("Historial de Pedidos - Cafe Nova")
    win.geometry("720x540")
    win.resizable(False, False)
    win.config(bg=COLOR_FONDO)
    win.grab_set()
    _encabezado(win, "Historial de Pedidos")

    frame_filtro = tk.Frame(win, bg=COLOR_FONDO)
    frame_filtro.pack(fill="x", padx=20, pady=(10, 2))
    tk.Label(frame_filtro, text="Filtrar:", font=FUENTE_NORMAL,
             bg=COLOR_FONDO).pack(side="left")

    var_filtro = tk.StringVar(value="todos")

    frame_tabla = tk.Frame(win, bg=COLOR_FONDO)
    frame_tabla.pack(fill="x", padx=20, pady=(4, 4))

    tabla_hist = ttk.Treeview(frame_tabla,
                               columns=("id", "cliente", "fecha", "total", "estado"),
                               show="headings", height=8, selectmode="browse")
    tabla_hist.heading("id",      text="ID")
    tabla_hist.heading("cliente", text="Cliente")
    tabla_hist.heading("fecha",   text="Fecha")
    tabla_hist.heading("total",   text="Total")
    tabla_hist.heading("estado",  text="Estado")
    tabla_hist.column("id",      width=80)
    tabla_hist.column("cliente", width=170)
    tabla_hist.column("fecha",   width=140)
    tabla_hist.column("total",   width=90,  anchor="e")
    tabla_hist.column("estado",  width=100, anchor="center")
    tabla_hist.pack(fill="x")

    def cargar_tabla():
        for row in tabla_hist.get_children():
            tabla_hist.delete(row)
        filtro = var_filtro.get()
        for p in _cargar(RUTA_PEDIDOS):
            if filtro == "todos" or p.get("estado") == filtro:
                tabla_hist.insert("", tk.END,
                                  values=(p["id"], p["cliente"], p["fecha"],
                                          f"${p['total']:.2f}", p.get("estado", "-")),
                                  iid=p["id"])

    for valor, etiqueta in [("todos", "Todos"), ("pendiente", "Pendientes"), ("pagado", "Pagados")]:
        tk.Radiobutton(frame_filtro, text=etiqueta, variable=var_filtro, value=valor,
                       font=FUENTE_NORMAL, bg=COLOR_FONDO,
                       command=cargar_tabla).pack(side="left", padx=10)

    cargar_tabla()

    frame_det = tk.Frame(win, bg=COLOR_FONDO)
    frame_det.pack(fill="x", padx=20, pady=(4, 4))
    tk.Label(frame_det, text="Detalle:", font=FUENTE_TITULO,
             bg=COLOR_FONDO).pack(anchor="w")

    text_det = tk.Text(frame_det, height=7, font=("Courier", 10),
                       bg=COLOR_BLANCO, relief="flat", state="disabled")
    text_det.pack(fill="x")

    def mostrar_det(event):
        sel = tabla_hist.selection()
        if not sel:
            return
        pedido = next((p for p in _cargar(RUTA_PEDIDOS) if p["id"] == sel[0]), None)
        if not pedido:
            return
        lineas = [
            f"N Pedido : {pedido['id']}   Estado: {pedido.get('estado','-').upper()}",
            f"Cliente  : {pedido['cliente']}   Fecha: {pedido['fecha']}",
            "-" * 46,
            f"{'Producto':<24} {'Cant':>4}  {'Subtotal':>8}",
            "-" * 46,
        ]
        for item in pedido.get("items", []):
            lineas.append(f"{item['nombre']:<24} {item['cantidad']:>4}  ${item['subtotal']:>7.2f}")
        lineas += [
            "-" * 46,
            f"{'Subtotal':<30} ${pedido['subtotal']:>7.2f}",
            f"{'IVA (13%)':<30} ${pedido['iva']:>7.2f}",
            f"{'TOTAL':<30} ${pedido['total']:>7.2f}",
        ]
        text_det.config(state="normal")
        text_det.delete("1.0", tk.END)
        text_det.insert(tk.END, "\n".join(lineas))
        text_det.config(state="disabled")

    tabla_hist.bind("<<TreeviewSelect>>", mostrar_det)
    _btn(win, "Cerrar", win.destroy, color=COLOR_ERROR).pack(pady=10)
