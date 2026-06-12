<<<<<<< HEAD
# ============================================================
#  pedidos.py — Módulo de pedidos del sistema Café Nova
#  Botón 2: tomar_pedido
#  Botón 3: calcular_total
#  Botón 5: historial
#
#  CAMBIOS:
#  · tomar_pedido: selector de mesa (1-5), estado de mesas,
#    mini-historial de pedidos pendientes editables (ahora a la
#    DERECHA del menú disponible), botones siempre visibles.
#  · tomar_pedido: botón "Para llevar" (sin mesa, ilimitado).
#  · tomar_pedido: desplegable para seleccionar cliente registrado.
#  · calcular_total: campo "pago recibido" y cálculo de vuelto.
#  · historial: columna de mesa, filtro por mesa.
#  · Mesas se liberan automáticamente al pagar; historial conserva
#    el número de mesa.
#  · Cantidades negativas/cero rechazadas en tomar_pedido.
#  · Factura, detalle y historial muestran precio unitario por ítem.
# ============================================================

import tkinter as tk
from tkinter import ttk, messagebox
import json
import os
import smtplib
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart

# ── Rutas ──────────────────────────────────────────────────
RUTA_PRODUCTOS = os.path.join("datos", "productos.json")
RUTA_PEDIDOS   = os.path.join("datos", "pedidos.json")
RUTA_MESAS     = os.path.join("datos", "mesas.json")
RUTA_CLIENTES  = os.path.join("datos", "clientes.json")

# ── Constantes ─────────────────────────────────────────────
TOTAL_MESAS = 5
IVA_TASA    = 0.13

# ── Estilos ────────────────────────────────────────────────
COLOR_PRIMARIO   = "#1F4E79"
COLOR_SECUNDARIO = "#2E75B6"
COLOR_ACENTO     = "#E07B2A"
COLOR_FONDO      = "#F5F5F5"
COLOR_BLANCO     = "#FFFFFF"
COLOR_ERROR      = "#CC3300"
COLOR_EXITO      = "#1A7A5E"
COLOR_TEXTO      = "#222222"
COLOR_OCUPADA    = "#F44336"
COLOR_LIBRE      = "#4CAF50"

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

def _calcular_totales(subtotal, aplicar_iva=True):
    if aplicar_iva:
        monto_iva = round(subtotal * IVA_TASA, 2)
    else:
        monto_iva = 0.0
    return {
        "subtotal":    round(subtotal, 2),
        "iva":         monto_iva,
        "total":       round(subtotal + monto_iva, 2),
        "aplica_iva":  aplicar_iva,
    }


# ── Mesas ───────────────────────────────────────────────────

def _cargar_mesas():
    try:
        with open(RUTA_MESAS, "r", encoding="utf-8") as f:
            datos = json.load(f)
        for i in range(1, TOTAL_MESAS + 1):
            if str(i) not in datos:
                datos[str(i)] = "libre"
        return datos
    except Exception:
        return {str(i): "libre" for i in range(1, TOTAL_MESAS + 1)}

def _guardar_mesas(mesas):
    os.makedirs("datos", exist_ok=True)
    with open(RUTA_MESAS, "w", encoding="utf-8") as f:
        json.dump(mesas, f, indent=4)

def _ocupar_mesa(numero_mesa):
    mesas = _cargar_mesas()
    mesas[str(numero_mesa)] = "ocupada"
    _guardar_mesas(mesas)

def _liberar_mesa(numero_mesa):
    if numero_mesa is None:
        return
    mesas = _cargar_mesas()
    mesas[str(numero_mesa)] = "libre"
    _guardar_mesas(mesas)

def _mesa_esta_libre(numero_mesa):
    mesas = _cargar_mesas()
    return mesas.get(str(numero_mesa), "libre") == "libre"


# ── Factura ─────────────────────────────────────────────────

def _guardar_factura_txt(pedido):
    carpeta = os.path.join("datos", "facturas")
    os.makedirs(carpeta, exist_ok=True)
    ruta = os.path.join(carpeta, f"factura_{pedido['id']}.txt")
    aplica_iva = pedido.get("aplica_iva", True)
    mesa_str   = f"Mesa {pedido['mesa']}" if pedido.get("mesa") else "Para llevar"

    lineas = [
        "=" * 50,
        "          CAFE NOVA - FACTURA",
        "=" * 50,
        f"  N Pedido : {pedido['id']}",
        f"  Cliente  : {pedido['cliente']}",
        f"  Mesa     : {mesa_str}",
        f"  Fecha    : {pedido['fecha']}",
        f"  IVA      : {'Sí (13%)' if aplica_iva else 'No aplica'}",
        "-" * 50,
        f"  {'PRODUCTO':<20} {'CANT':>4}  {'P.UNIT':>7}  {'SUBTOTAL':>8}",
        "-" * 50,
    ]
    for item in pedido["items"]:
        precio_unit = item.get("precio", item["subtotal"] / item["cantidad"])
        lineas.append(
            f"  {item['nombre']:<20} {item['cantidad']:>4}  ${precio_unit:>6.2f}  ${item['subtotal']:>7.2f}"
        )
    lineas += [
        "-" * 50,
        f"  {'Subtotal':<34} ${pedido['subtotal']:>7.2f}",
    ]
    if aplica_iva:
        lineas.append(f"  {'IVA (13%)':<34} ${pedido['iva']:>7.2f}")
    else:
        lineas.append(f"  {'IVA':<34} No aplica")
    lineas += [
        f"  {'TOTAL':<34} ${pedido['total']:>7.2f}",
        "=" * 50,
        "  Gracias por su visita!",
        "=" * 50,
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
            "No hay productos en el menú.\n\nAgrega productos primero desde\n'Administrar Productos'.",
            parent=ventana_padre)
        return

    win = tk.Toplevel(ventana_padre)
    win.title("Tomar Pedido - Café Nova")
    # Tamaño ajustado a la pantalla y ventana centrada

    _ap = win.winfo_screenwidth()

    _al = win.winfo_screenheight()

    _w = min(980, int(_ap * 0.90))

    _h = min(780, int(_al * 0.90))

    _x = (_ap - _w) // 2

    _y = (_al - _h) // 2

    win.geometry(f"{_w}x{_h}+{_x}+{_y}")

    win.minsize(min(360, _w), min(400, _h))

    win.resizable(True, True)
    win.config(bg=COLOR_FONDO)
    win.grab_set()
    _encabezado(win, "☕  Tomar Pedido")

    carrito = []

    # ════════════════════════════════════════════════════════
    #  SECCIÓN SUPERIOR: mesa + cliente + IVA
    # ════════════════════════════════════════════════════════
    frame_cabecera = tk.Frame(win, bg=COLOR_FONDO, bd=1, relief="groove")
    frame_cabecera.pack(fill="x", padx=20, pady=(10, 4))

    # ── Fila 1: Mesa + Para llevar ──
    frame_mesa = tk.Frame(frame_cabecera, bg=COLOR_FONDO)
    frame_mesa.pack(fill="x", padx=10, pady=(8, 4))

    tk.Label(frame_mesa, text="Mesa:", font=("Arial", 12, "bold"),
             bg=COLOR_FONDO, fg=COLOR_TEXTO).pack(side="left")

    botones_mesa = {}

    def _color_mesa(numero):
        estado = _cargar_mesas().get(str(numero), "libre")
        return COLOR_OCUPADA if estado == "ocupada" else COLOR_LIBRE

    # 0 = sin mesa seleccionada, -1 = Para llevar
    mesa_seleccionada = tk.IntVar(value=0)
    btn_para_llevar_ref = [None]   # referencia para poder resaltarlo

    def _deseleccionar_todos():
        """Quita el relieve de todos los botones de mesa y Para llevar."""
        for n, b in botones_mesa.items():
            b.config(relief="flat", bd=1, bg=_color_mesa(n))
        if btn_para_llevar_ref[0]:
            btn_para_llevar_ref[0].config(relief="flat", bd=1, bg=COLOR_SECUNDARIO)

    def seleccionar_mesa(num):
        estado = _cargar_mesas().get(str(num), "libre")
        if estado == "ocupada":
            messagebox.showwarning("Mesa ocupada",
                f"La Mesa {num} ya está ocupada.\n"
                "Puedes editar su pedido desde el panel de la derecha.",
                parent=win)
            return
        _deseleccionar_todos()
        mesa_seleccionada.set(num)
        botones_mesa[num].config(relief="sunken", bd=3, bg=COLOR_LIBRE)

    def seleccionar_para_llevar():
        _deseleccionar_todos()
        mesa_seleccionada.set(-1)
        btn_para_llevar_ref[0].config(relief="sunken", bd=3, bg=COLOR_PRIMARIO)

    frame_botones_mesa = tk.Frame(frame_mesa, bg=COLOR_FONDO)
    frame_botones_mesa.pack(side="left", padx=(12, 0))

    for i in range(1, TOTAL_MESAS + 1):
        color = _color_mesa(i)
        b = tk.Button(frame_botones_mesa,
                      text=f"Mesa {i}",
                      font=("Arial", 10, "bold"),
                      bg=color, fg=COLOR_BLANCO,
                      width=8, relief="flat", cursor="hand2",
                      command=lambda n=i: seleccionar_mesa(n))
        b.pack(side="left", padx=4)
        botones_mesa[i] = b

    # Botón Para llevar
    btn_pl = tk.Button(frame_botones_mesa,
                       text="🥡 Para llevar",
                       font=("Arial", 10, "bold"),
                       bg=COLOR_SECUNDARIO, fg=COLOR_BLANCO,
                       width=12, relief="flat", cursor="hand2",
                       command=seleccionar_para_llevar)
    btn_pl.pack(side="left", padx=(12, 4))
    btn_para_llevar_ref[0] = btn_pl

    tk.Label(frame_mesa, text="  ● Libre", font=("Arial", 9),
             bg=COLOR_FONDO, fg=COLOR_LIBRE).pack(side="left", padx=(20, 0))
    tk.Label(frame_mesa, text="  ● Ocupada", font=("Arial", 9),
             bg=COLOR_FONDO, fg=COLOR_OCUPADA).pack(side="left")

    # ── Fila 2: Cliente (desplegable + texto libre) + IVA ──
    frame_cli_iva = tk.Frame(frame_cabecera, bg=COLOR_FONDO)
    frame_cli_iva.pack(fill="x", padx=10, pady=(4, 8))

    tk.Label(frame_cli_iva, text="Cliente:", font=FUENTE_NORMAL,
             bg=COLOR_FONDO).pack(side="left")

    # Cargar clientes registrados para el desplegable
    def _nombres_clientes():
        clientes = _cargar(RUTA_CLIENTES)
        return [c.get("nombre", "") for c in clientes if c.get("nombre")]

    entry_cliente = tk.Entry(frame_cli_iva, width=22, font=FUENTE_NORMAL)
    entry_cliente.pack(side="left", padx=(6, 4))

    nombres = _nombres_clientes()
    combo_cliente = ttk.Combobox(frame_cli_iva,
                                  values=nombres,
                                  width=22,
                                  font=FUENTE_NORMAL,
                                  state="readonly")
    combo_cliente.set("— Clientes registrados —")
    combo_cliente.pack(side="left", padx=(0, 16))

    def _al_elegir_cliente(event):
        nombre = combo_cliente.get()
        if nombre and nombre != "— Clientes registrados —":
            entry_cliente.delete(0, tk.END)
            entry_cliente.insert(0, nombre)

    combo_cliente.bind("<<ComboboxSelected>>", _al_elegir_cliente)

    var_iva = tk.BooleanVar(value=True)
    tk.Checkbutton(frame_cli_iva, text="Aplicar IVA (13%)",
                   variable=var_iva, font=FUENTE_NORMAL,
                   bg=COLOR_FONDO, fg=COLOR_TEXTO,
                   activebackground=COLOR_FONDO).pack(side="left")

    # ════════════════════════════════════════════════════════
    #  SECCIÓN MEDIA: menú (izquierda) + historial pendientes (derecha)
    # ════════════════════════════════════════════════════════
    frame_medio = tk.Frame(win, bg=COLOR_FONDO)
    frame_medio.pack(fill="x", padx=20, pady=(4, 2))

    # ── Columna izquierda: menú disponible ──
    frame_top = tk.Frame(frame_medio, bg=COLOR_FONDO)
    frame_top.pack(side="left", fill="both", expand=True)

    tk.Label(frame_top, text="Menú disponible:", font=FUENTE_TITULO,
             bg=COLOR_FONDO, fg=COLOR_TEXTO).grid(row=0, column=0, sticky="w", pady=(0, 4))

    tabla_menu = ttk.Treeview(frame_top, columns=("nombre", "categoria", "precio"),
                               show="headings", height=6, selectmode="browse")
    tabla_menu.heading("nombre",    text="Nombre")
    tabla_menu.heading("categoria", text="Categoría")
    tabla_menu.heading("precio",    text="Precio")
    tabla_menu.column("nombre",    width=210)
    tabla_menu.column("categoria", width=140)
    tabla_menu.column("precio",    width=80, anchor="e")
    tabla_menu.grid(row=1, column=0, columnspan=3, sticky="ew")

    for p in productos_disponibles:
        tabla_menu.insert("", tk.END,
                          values=(p["nombre"], p["categoria"], f"${p['precio']:.2f}"))

    tk.Label(frame_top, text="Cantidad:", font=FUENTE_NORMAL,
             bg=COLOR_FONDO).grid(row=2, column=0, sticky="w", pady=(6, 0))
    spin_cantidad = tk.Spinbox(frame_top, from_=1, to=99, width=6, font=FUENTE_NORMAL)
    spin_cantidad.grid(row=2, column=1, sticky="w", pady=(6, 0), padx=(6, 0))

    # ── Columna derecha: historial pendientes ──
    frame_hist = tk.LabelFrame(frame_medio,
                                text=" Pedidos pendientes (click para editar) ",
                                font=("Arial", 10, "bold"),
                                bg=COLOR_FONDO, fg=COLOR_PRIMARIO, bd=2)
    frame_hist.pack(side="left", fill="both", padx=(16, 0))

    tabla_pend = ttk.Treeview(frame_hist,
                               columns=("id", "cliente", "mesa", "items", "total", "iva"),
                               show="headings", height=7, selectmode="browse")
    tabla_pend.heading("id",      text="ID")
    tabla_pend.heading("cliente", text="Cliente")
    tabla_pend.heading("mesa",    text="Mesa")
    tabla_pend.heading("items",   text="Ítems")
    tabla_pend.heading("total",   text="Total")
    tabla_pend.heading("iva",     text="IVA")
    tabla_pend.column("id",      width=58)
    tabla_pend.column("cliente", width=100)
    tabla_pend.column("mesa",    width=52, anchor="center")
    tabla_pend.column("items",   width=130)
    tabla_pend.column("total",   width=62, anchor="e")
    tabla_pend.column("iva",     width=38, anchor="center")
    tabla_pend.pack(fill="both", padx=6, pady=(6, 2))

    lbl_edit_modo = tk.Label(frame_hist,
                             text="",
                             font=("Arial", 9, "italic"),
                             bg=COLOR_FONDO, fg=COLOR_ACENTO)
    lbl_edit_modo.pack(anchor="w", padx=8, pady=(0, 4))

    pedido_en_edicion = [None]

    # ── Botón agregar (dentro de frame_top, fila 2) ──
    def agregar_al_carrito():
        seleccion = tabla_menu.selection()
        if not seleccion:
            messagebox.showwarning("Sin selección", "Selecciona un producto del menú.", parent=win)
            return
        valores = tabla_menu.item(seleccion[0], "values")
        nombre  = valores[0]
        precio  = float(valores[2].replace("$", ""))
        try:
            cantidad = int(spin_cantidad.get())
            if cantidad <= 0:
                raise ValueError
        except ValueError:
            messagebox.showerror("Cantidad inválida",
                                 "La cantidad debe ser un número entero mayor que 0.",
                                 parent=win)
            return
        for item in carrito:
            if item["nombre"] == nombre:
                item["cantidad"] += cantidad
                item["subtotal"]  = round(item["precio"] * item["cantidad"], 2)
                actualizar_tabla_carrito()
                return
        carrito.append({"nombre": nombre, "precio": precio,
                        "cantidad": cantidad, "subtotal": round(precio * cantidad, 2)})
        actualizar_tabla_carrito()

    _btn(frame_top, "Agregar al carrito", agregar_al_carrito,
         color=COLOR_ACENTO, ancho=18).grid(row=2, column=2, padx=(12, 0), pady=(6, 0))

    # ════════════════════════════════════════════════════════
    #  SECCIÓN: Carrito del pedido nuevo
    # ════════════════════════════════════════════════════════
    frame_mid = tk.Frame(win, bg=COLOR_FONDO)
    frame_mid.pack(fill="x", padx=20, pady=(6, 2))

    tk.Label(frame_mid, text="Carrito (pedido actual):", font=FUENTE_TITULO,
             bg=COLOR_FONDO, fg=COLOR_TEXTO).pack(anchor="w")

    tabla_carrito = ttk.Treeview(frame_mid,
                                  columns=("nombre", "cantidad", "precio_unit", "subtotal"),
                                  show="headings", height=4, selectmode="browse")
    tabla_carrito.heading("nombre",      text="Producto")
    tabla_carrito.heading("cantidad",    text="Cant.")
    tabla_carrito.heading("precio_unit", text="P. Unit.")
    tabla_carrito.heading("subtotal",    text="Subtotal")
    tabla_carrito.column("nombre",      width=300)
    tabla_carrito.column("cantidad",    width=60,  anchor="center")
    tabla_carrito.column("precio_unit", width=100, anchor="e")
    tabla_carrito.column("subtotal",    width=100, anchor="e")
    tabla_carrito.pack(fill="x")

    lbl_total = tk.Label(frame_mid, text="Total: $0.00",
                         font=("Arial", 12, "bold"), bg=COLOR_FONDO, fg=COLOR_PRIMARIO)
    lbl_total.pack(anchor="e", pady=(2, 0))

    def _recalcular_label():
        subtotal = sum(i["subtotal"] for i in carrito)
        datos = _calcular_totales(subtotal, var_iva.get())
        iva_txt = f"  (IVA: ${datos['iva']:.2f})" if datos["aplica_iva"] else "  (Sin IVA)"
        lbl_total.config(text=f"Total: ${datos['total']:.2f}{iva_txt}")

    var_iva.trace_add("write", lambda *_: _recalcular_label())

    def actualizar_tabla_carrito():
        for row in tabla_carrito.get_children():
            tabla_carrito.delete(row)
        for item in carrito:
            tabla_carrito.insert("", tk.END, values=(
                item["nombre"], item["cantidad"],
                f"${item['precio']:.2f}", f"${item['subtotal']:.2f}",
            ))
        _recalcular_label()

    def quitar_del_carrito():
        seleccion = tabla_carrito.selection()
        if not seleccion:
            messagebox.showwarning("Sin selección", "Selecciona un ítem para quitar.", parent=win)
            return
        nombre = tabla_carrito.item(seleccion[0], "values")[0]
        for item in carrito:
            if item["nombre"] == nombre:
                carrito.remove(item)
                break
        actualizar_tabla_carrito()

    _btn(frame_mid, "Quitar seleccionado", quitar_del_carrito,
         color=COLOR_ERROR, ancho=22).pack(anchor="e", pady=(2, 0))

    # ════════════════════════════════════════════════════════
    #  LÓGICA: cargar pendientes y editar
    # ════════════════════════════════════════════════════════
    def cargar_pendientes():
        for row in tabla_pend.get_children():
            tabla_pend.delete(row)
        for p in _cargar(RUTA_PEDIDOS):
            if p.get("estado") == "pendiente":
                resumen = ", ".join(
                    f"{i['nombre']}x{i['cantidad']}" for i in p.get("items", [])
                )
                mesa_txt = f"Mesa {p['mesa']}" if p.get("mesa") else "—"
                iva_txt  = "Sí" if p.get("aplica_iva", True) else "No"
                tabla_pend.insert("", tk.END,
                                  values=(p["id"], p["cliente"], mesa_txt,
                                          resumen, f"${p['total']:.2f}", iva_txt),
                                  iid=p["id"])

    def cargar_pedido_para_editar(event):
        sel = tabla_pend.selection()
        if not sel:
            return
        ped_id  = sel[0]
        pedidos = _cargar(RUTA_PEDIDOS)
        pedido  = next((p for p in pedidos if p["id"] == ped_id), None)
        if not pedido:
            return

        resp = messagebox.askyesno(
            "Editar pedido",
            f"¿Cargar el pedido {ped_id} ({pedido['cliente']}) para editar?\n\n"
            "El carrito actual se reemplazará.",
            parent=win)
        if not resp:
            return

        pedido_en_edicion[0] = pedido
        carrito.clear()
        for item in pedido["items"]:
            carrito.append(item.copy())

        entry_cliente.delete(0, tk.END)
        entry_cliente.insert(0, pedido["cliente"])
        var_iva.set(pedido.get("aplica_iva", True))

        mesa_num = pedido.get("mesa")
        if mesa_num:
            mesa_seleccionada.set(mesa_num)
            _deseleccionar_todos()
            botones_mesa[mesa_num].config(relief="sunken", bd=3, bg=_color_mesa(mesa_num))
        else:
            # Era para llevar
            seleccionar_para_llevar()

        actualizar_tabla_carrito()
        mesa_txt = f"Mesa {mesa_num}" if mesa_num else "Para llevar"
        lbl_edit_modo.config(
            text=f"✏  Editando {ped_id} — {mesa_txt} — {pedido['cliente']}")

    tabla_pend.bind("<<TreeviewSelect>>", cargar_pedido_para_editar)
    cargar_pendientes()

    # ════════════════════════════════════════════════════════
    #  BOTONES FINALES: Confirmar (verde) y Cancelar (rojo)
    # ════════════════════════════════════════════════════════
    def confirmar_pedido():
        cliente  = entry_cliente.get().strip()
        mesa_num = mesa_seleccionada.get()

        if not cliente:
            messagebox.showwarning("Campo vacío", "Ingresa el nombre del cliente.", parent=win)
            return
        if mesa_num == 0:
            messagebox.showwarning("Sin mesa",
                "Selecciona una mesa o elige 'Para llevar'.", parent=win)
            return
        if not carrito:
            messagebox.showwarning("Carrito vacío", "Agrega al menos un producto.", parent=win)
            return

        # Para llevar: mesa = None en el JSON
        mesa_real = None if mesa_num == -1 else mesa_num

        subtotal   = sum(i["subtotal"] for i in carrito)
        datos      = _calcular_totales(subtotal, var_iva.get())
        pedidos    = _cargar(RUTA_PEDIDOS)
        aplica_iva = var_iva.get()

        if pedido_en_edicion[0] is not None:
            # ── MODO EDICIÓN ──
            ped_original  = pedido_en_edicion[0]
            mesa_anterior = ped_original.get("mesa")

            for p in pedidos:
                if p["id"] == ped_original["id"]:
                    p["cliente"]    = cliente
                    p["mesa"]       = mesa_real
                    p["items"]      = carrito.copy()
                    p["subtotal"]   = datos["subtotal"]
                    p["iva"]        = datos["iva"]
                    p["total"]      = datos["total"]
                    p["aplica_iva"] = aplica_iva
                    break

            if mesa_anterior and mesa_anterior != mesa_real:
                _liberar_mesa(mesa_anterior)
            if mesa_real:
                _ocupar_mesa(mesa_real)
            _guardar(RUTA_PEDIDOS, pedidos)

            mesa_txt = f"Mesa {mesa_real}" if mesa_real else "Para llevar"
            messagebox.showinfo("Pedido actualizado",
                f"Pedido {ped_original['id']} actualizado.\n"
                f"{mesa_txt} — {cliente}\nTotal: ${datos['total']:.2f}",
                parent=win)
        else:
            # ── MODO NUEVO ──
            if mesa_real and not _mesa_esta_libre(mesa_real):
                messagebox.showwarning("Mesa ocupada",
                    f"La Mesa {mesa_real} ya está ocupada.", parent=win)
                return

            nuevo_id = _generar_id(pedidos, "PED")
            pedidos.append({
                "id":         nuevo_id,
                "cliente":    cliente,
                "mesa":       mesa_real,
                "fecha":      _hora_actual(),
                "items":      carrito.copy(),
                "subtotal":   datos["subtotal"],
                "iva":        datos["iva"],
                "total":      datos["total"],
                "aplica_iva": aplica_iva,
                "estado":     "pendiente",
            })
            if mesa_real:
                _ocupar_mesa(mesa_real)
            _guardar(RUTA_PEDIDOS, pedidos)

            mesa_txt = f"Mesa {mesa_real}" if mesa_real else "Para llevar"
            messagebox.showinfo("Pedido guardado",
                f"Pedido {nuevo_id} registrado.\n"
                f"{mesa_txt} — {cliente}\nTotal: ${datos['total']:.2f}",
                parent=win)

        win.destroy()

    frame_botones = tk.Frame(win, bg=COLOR_FONDO)
    frame_botones.pack(pady=12)
    _btn(frame_botones, "✔  Guardar pedido", confirmar_pedido,
         color=COLOR_EXITO, ancho=20).pack(side="left", padx=14)
    _btn(frame_botones, "✖  Cancelar", win.destroy,
         color=COLOR_ERROR, ancho=14).pack(side="left", padx=14)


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
    win.title("Calcular Total / Factura - Café Nova")
    # Tamaño ajustado a la pantalla y ventana centrada

    _ap = win.winfo_screenwidth()

    _al = win.winfo_screenheight()

    _w = min(700, int(_ap * 0.90))

    _h = min(620, int(_al * 0.90))

    _x = (_ap - _w) // 2

    _y = (_al - _h) // 2

    win.geometry(f"{_w}x{_h}+{_x}+{_y}")

    win.minsize(min(360, _w), min(400, _h))

    win.resizable(True, True)
    win.config(bg=COLOR_FONDO)
    win.grab_set()
    _encabezado(win, "💵  Calcular Total y Factura")

    # ── Lista de pendientes ──
    frame_lista = tk.Frame(win, bg=COLOR_FONDO)
    frame_lista.pack(fill="x", padx=20, pady=(12, 4))

    tk.Label(frame_lista, text="Pedidos pendientes:", font=FUENTE_TITULO,
             bg=COLOR_FONDO).pack(anchor="w")

    tabla_pedidos = ttk.Treeview(frame_lista,
                                  columns=("id", "cliente", "mesa", "fecha", "total", "iva"),
                                  show="headings", height=5, selectmode="browse")
    tabla_pedidos.heading("id",      text="ID")
    tabla_pedidos.heading("cliente", text="Cliente")
    tabla_pedidos.heading("mesa",    text="Mesa")
    tabla_pedidos.heading("fecha",   text="Fecha")
    tabla_pedidos.heading("total",   text="Total")
    tabla_pedidos.heading("iva",     text="IVA")
    tabla_pedidos.column("id",      width=70)
    tabla_pedidos.column("cliente", width=150)
    tabla_pedidos.column("mesa",    width=65, anchor="center")
    tabla_pedidos.column("fecha",   width=130)
    tabla_pedidos.column("total",   width=80, anchor="e")
    tabla_pedidos.column("iva",     width=50, anchor="center")
    tabla_pedidos.pack(fill="x")

    for p in pendientes:
        mesa_txt = f"Mesa {p['mesa']}" if p.get("mesa") else "—"
        iva_txt  = "Sí" if p.get("aplica_iva", True) else "No"
        tabla_pedidos.insert("", tk.END,
                             values=(p["id"], p["cliente"], mesa_txt,
                                     p["fecha"], f"${p['total']:.2f}", iva_txt),
                             iid=p["id"])

    # ── Detalle ──
    frame_detalle = tk.Frame(win, bg=COLOR_FONDO)
    frame_detalle.pack(fill="x", padx=20, pady=(8, 4))

    tk.Label(frame_detalle, text="Detalle del pedido:", font=FUENTE_TITULO,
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
        aplica_iva = pedido.get("aplica_iva", True)
        mesa_txt   = f"Mesa {pedido['mesa']}" if pedido.get("mesa") else "Para llevar"
        lineas = [
            f"N Pedido : {pedido['id']}",
            f"Cliente  : {pedido['cliente']}",
            f"Mesa     : {mesa_txt}",
            f"Fecha    : {pedido['fecha']}",
            f"IVA      : {'Sí (13%)' if aplica_iva else 'No aplica'}",
            "-" * 48,
            f"{'Producto':<20} {'Cant':>4}  {'P.Unit':>7}  {'Subtotal':>8}",
            "-" * 48,
        ]
        for item in pedido["items"]:
            precio_unit = item.get("precio", item["subtotal"] / item["cantidad"])
            lineas.append(
                f"{item['nombre']:<20} {item['cantidad']:>4}  ${precio_unit:>6.2f}  ${item['subtotal']:>7.2f}"
            )
        lineas += [
            "-" * 48,
            f"{'Subtotal':<34} ${pedido['subtotal']:>7.2f}",
        ]
        if aplica_iva:
            lineas.append(f"{'IVA (13%)':<34} ${pedido['iva']:>7.2f}")
        else:
            lineas.append(f"{'IVA':<34} No aplica")
        lineas.append(f"{'TOTAL A PAGAR':<34} ${pedido['total']:>7.2f}")
        text_detalle.config(state="normal")
        text_detalle.delete("1.0", tk.END)
        text_detalle.insert(tk.END, "\n".join(lineas))
        text_detalle.config(state="disabled")
        _actualizar_vuelto()

    tabla_pedidos.bind("<<TreeviewSelect>>", mostrar_detalle)

    # ── Pago y vuelto ──
    frame_pago = tk.Frame(win, bg=COLOR_FONDO, bd=1, relief="groove")
    frame_pago.pack(fill="x", padx=20, pady=(4, 4))

    tk.Label(frame_pago, text="Pago del cliente ($):", font=("Arial", 12, "bold"),
             bg=COLOR_FONDO).grid(row=0, column=0, padx=12, pady=8, sticky="w")

    entry_pago = tk.Entry(frame_pago, width=14, font=("Arial", 12))
    entry_pago.grid(row=0, column=1, padx=(0, 20), pady=8)

    lbl_vuelto = tk.Label(frame_pago,
                          text="Vuelto: —",
                          font=("Arial", 13, "bold"),
                          bg=COLOR_FONDO, fg=COLOR_EXITO)
    lbl_vuelto.grid(row=0, column=2, padx=12, pady=8)

    def _actualizar_vuelto(*args):
        pedido = pedido_sel[0]
        if not pedido:
            lbl_vuelto.config(text="Vuelto: —", fg=COLOR_EXITO)
            return
        pago_str = entry_pago.get().strip()
        try:
            pago = float(pago_str)
        except ValueError:
            lbl_vuelto.config(text="Vuelto: —", fg=COLOR_EXITO)
            return
        total  = pedido["total"]
        vuelto = round(pago - total, 2)
        if vuelto < 0:
            lbl_vuelto.config(text=f"Faltan: ${abs(vuelto):.2f}", fg=COLOR_ERROR)
        else:
            lbl_vuelto.config(text=f"Vuelto: ${vuelto:.2f}", fg=COLOR_EXITO)

    entry_pago.bind("<KeyRelease>", _actualizar_vuelto)

    # ── Correo ──
    frame_correo = tk.Frame(win, bg=COLOR_FONDO)
    frame_correo.pack(fill="x", padx=20, pady=(2, 2))
    tk.Label(frame_correo, text="Correo (opcional, simula envío):",
             font=FUENTE_NORMAL, bg=COLOR_FONDO).grid(row=0, column=0, sticky="w")
    entry_correo = tk.Entry(frame_correo, width=34, font=FUENTE_NORMAL)
    entry_correo.grid(row=0, column=1, padx=(8, 0))

    def generar_factura():
        pedido = pedido_sel[0]
        if not pedido:
            messagebox.showwarning("Sin selección", "Selecciona un pedido de la lista.", parent=win)
            return

        pago_str = entry_pago.get().strip()
        try:
            pago = float(pago_str)
        except ValueError:
            messagebox.showerror("Pago inválido",
                                 "Ingresa el monto recibido del cliente.", parent=win)
            return
        if pago < pedido["total"]:
            messagebox.showerror("Pago insuficiente",
                f"El pago (${pago:.2f}) es menor al total (${pedido['total']:.2f}).",
                parent=win)
            return

        vuelto   = round(pago - pedido["total"], 2)
        ruta_txt = _guardar_factura_txt(pedido)

        todos = _cargar(RUTA_PEDIDOS)
        for p in todos:
            if p["id"] == pedido["id"]:
                p["estado"]         = "pagado"
                p["pago_recibido"]  = pago
                p["vuelto"]         = vuelto
                correo = entry_correo.get().strip()
                if correo:
                    p["correo_factura"] = correo
                break
        _guardar(RUTA_PEDIDOS, todos)

        if pedido.get("mesa"):
            _liberar_mesa(pedido["mesa"])

        correo     = entry_correo.get().strip()
        msg_correo = ""
        if correo:
            try:
                enviado = enviar_factura_pedido(pedido, correo, pedido.get("cliente", "Cliente"))
                if enviado:
                    msg_correo = f"\n\n✉ Factura enviada a: {correo}"
                else:
                    msg_correo = "\n\n⚠ No se pudo enviar el correo.\nVerifica la config en Configuración (Admin)."
            except Exception as e:
                msg_correo = f"\n\n⚠ Error al enviar el correo:\n{e}"

        mesa_txt   = f"Mesa {pedido['mesa']}" if pedido.get("mesa") else "—"
        messagebox.showinfo("Factura generada",
            f"✔ Factura generada correctamente.\n\n"
            f"Pedido : {pedido['id']}\n"
            f"Mesa   : {mesa_txt}\n"
            f"Total  : ${pedido['total']:.2f}\n"
            f"Pago   : ${pago:.2f}\n"
            f"Vuelto : ${vuelto:.2f}\n\n"
            f"Guardada en:\n{ruta_txt}{msg_correo}",
            parent=win)
        win.destroy()

    frame_botones = tk.Frame(win, bg=COLOR_FONDO)
    frame_botones.pack(pady=10)
    _btn(frame_botones, "🖨 Generar factura", generar_factura,
         color=COLOR_EXITO).pack(side="left", padx=10)
    _btn(frame_botones, "✖ Cerrar", win.destroy,
         color=COLOR_ERROR).pack(side="left", padx=10)


# ============================================================
#  BOTÓN 5 — historial
# ============================================================

def historial(ventana_padre):
    win = tk.Toplevel(ventana_padre)
    win.title("Historial de Pedidos - Café Nova")
    # Tamaño ajustado a la pantalla y ventana centrada

    _ap = win.winfo_screenwidth()

    _al = win.winfo_screenheight()

    _w = min(820, int(_ap * 0.90))

    _h = min(580, int(_al * 0.90))

    _x = (_ap - _w) // 2

    _y = (_al - _h) // 2

    win.geometry(f"{_w}x{_h}+{_x}+{_y}")

    win.minsize(min(360, _w), min(400, _h))

    win.resizable(True, True)
    win.config(bg=COLOR_FONDO)
    win.grab_set()
    _encabezado(win, "📋  Historial de Pedidos")

    # ── Filtros ──
    frame_filtro = tk.Frame(win, bg=COLOR_FONDO)
    frame_filtro.pack(fill="x", padx=20, pady=(10, 2))

    tk.Label(frame_filtro, text="Estado:", font=FUENTE_NORMAL,
             bg=COLOR_FONDO).pack(side="left")

    var_filtro = tk.StringVar(value="todos")

    for valor, etiqueta in [("todos", "Todos"), ("pendiente", "Pendientes"), ("pagado", "Pagados")]:
        tk.Radiobutton(frame_filtro, text=etiqueta, variable=var_filtro, value=valor,
                       font=FUENTE_NORMAL, bg=COLOR_FONDO,
                       command=lambda: cargar_tabla()).pack(side="left", padx=8)

    tk.Label(frame_filtro, text="   Mesa:", font=FUENTE_NORMAL,
             bg=COLOR_FONDO).pack(side="left")

    var_mesa_filtro = tk.StringVar(value="todas")
    opciones_mesa = ["todas"] + [str(i) for i in range(1, TOTAL_MESAS + 1)]
    combo_mesa = ttk.Combobox(frame_filtro, textvariable=var_mesa_filtro,
                               values=opciones_mesa, width=8,
                               state="readonly", font=FUENTE_NORMAL)
    combo_mesa.pack(side="left", padx=6)
    combo_mesa.bind("<<ComboboxSelected>>", lambda e: cargar_tabla())

    # ── Tabla historial ──
    frame_tabla = tk.Frame(win, bg=COLOR_FONDO)
    frame_tabla.pack(fill="x", padx=20, pady=(4, 4))

    tabla_hist = ttk.Treeview(frame_tabla,
                               columns=("id", "cliente", "mesa", "fecha", "total", "iva", "estado"),
                               show="headings", height=8, selectmode="browse")
    tabla_hist.heading("id",      text="ID")
    tabla_hist.heading("cliente", text="Cliente")
    tabla_hist.heading("mesa",    text="Mesa")
    tabla_hist.heading("fecha",   text="Fecha")
    tabla_hist.heading("total",   text="Total")
    tabla_hist.heading("iva",     text="IVA")
    tabla_hist.heading("estado",  text="Estado")
    tabla_hist.column("id",      width=70)
    tabla_hist.column("cliente", width=150)
    tabla_hist.column("mesa",    width=65, anchor="center")
    tabla_hist.column("fecha",   width=130)
    tabla_hist.column("total",   width=80,  anchor="e")
    tabla_hist.column("iva",     width=45,  anchor="center")
    tabla_hist.column("estado",  width=90,  anchor="center")
    tabla_hist.pack(fill="x")

    def cargar_tabla():
        for row in tabla_hist.get_children():
            tabla_hist.delete(row)
        filtro_estado = var_filtro.get()
        filtro_mesa   = var_mesa_filtro.get()
        for p in _cargar(RUTA_PEDIDOS):
            if filtro_estado != "todos" and p.get("estado") != filtro_estado:
                continue
            if filtro_mesa != "todas" and str(p.get("mesa", "")) != filtro_mesa:
                continue
            mesa_txt = f"Mesa {p['mesa']}" if p.get("mesa") else "—"
            iva_txt  = "Sí" if p.get("aplica_iva", True) else "No"
            tabla_hist.insert("", tk.END,
                              values=(p["id"], p["cliente"], mesa_txt, p["fecha"],
                                      f"${p['total']:.2f}", iva_txt,
                                      p.get("estado", "-").capitalize()),
                              iid=p["id"])

    cargar_tabla()

    # ── Detalle ──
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
        aplica_iva = pedido.get("aplica_iva", True)
        mesa_txt   = f"Mesa {pedido['mesa']}" if pedido.get("mesa") else "Para llevar"
        lineas = [
            f"N Pedido : {pedido['id']}   Estado: {pedido.get('estado','-').upper()}",
            f"Cliente  : {pedido['cliente']}   Fecha: {pedido['fecha']}",
            f"Mesa     : {mesa_txt}",
            f"IVA      : {'Sí (13%)' if aplica_iva else 'No aplica'}",
            "-" * 50,
            f"{'Producto':<20} {'Cant':>4}  {'P.Unit':>7}  {'Subtotal':>8}",
            "-" * 50,
        ]
        for item in pedido.get("items", []):
            precio_unit = item.get("precio", item["subtotal"] / item["cantidad"])
            lineas.append(
                f"{item['nombre']:<20} {item['cantidad']:>4}  ${precio_unit:>6.2f}  ${item['subtotal']:>7.2f}"
            )
        lineas += [
            "-" * 50,
            f"{'Subtotal':<34} ${pedido['subtotal']:>7.2f}",
        ]
        if aplica_iva:
            lineas.append(f"{'IVA (13%)':<34} ${pedido['iva']:>7.2f}")
        else:
            lineas.append(f"{'IVA':<34} No aplica")
        lineas.append(f"{'TOTAL':<34} ${pedido['total']:>7.2f}")
        if pedido.get("pago_recibido") is not None:
            lineas.append(f"{'Pago recibido':<34} ${pedido['pago_recibido']:>7.2f}")
            lineas.append(f"{'Vuelto':<34} ${pedido.get('vuelto', 0):>7.2f}")
        text_det.config(state="normal")
        text_det.delete("1.0", tk.END)
        text_det.insert(tk.END, "\n".join(lineas))
        text_det.config(state="disabled")

    tabla_hist.bind("<<TreeviewSelect>>", mostrar_det)
    _btn(win, "✖ Cerrar", win.destroy, color=COLOR_ERROR).pack(pady=10)


# ════════════════════════════════════════════════════════════
#  FUNCIONES DE FACTURA HTML — Agregadas por Estudiante 2
# ════════════════════════════════════════════════════════════
#  Para que el Estudiante 3 las use al confirmar un pedido:
#
#    from Script.clientes import enviar_factura
#    html = generar_html_factura(pedido, nombre_cliente)
#    enviar_factura(
#        correo_cliente,
#        "Tu factura - Café Nova",
#        html,
#        adjunto_html=html
#    )
#
#  El correo y la clave los configura el Admin desde el botón 8.
# ════════════════════════════════════════════════════════════

def generar_html_factura(pedido, nombre_cliente="Cliente"):
    """
    Arma la factura del pedido como HTML con diseño.

    Espera que el 'pedido' tenga (al menos):
      - "id"         : ej. "P001"
      - "fecha"      : ej. "21/05/2026 14:35"
      - "productos"  : lista de dicts con "nombre" y "precio"
      - "subtotal", "iva", "total" : números (si no, los calcula)

    Retorna:
        str: HTML de la factura, listo para mandar por correo.
    """
    # Si el pedido ya tiene los totales calculados (que es lo que
    # hace el Estudiante 3 en su _calcular_totales), los usamos.
    # Si no, los calculamos a partir de los productos.
    productos = pedido.get("items", pedido.get("productos", []))

    if "subtotal" in pedido:
        subtotal = pedido["subtotal"]
        iva      = pedido.get("iva", 0)
        total    = pedido.get("total", subtotal + iva)
    else:
        subtotal = sum(p.get("precio", 0) for p in productos)
        iva      = round(subtotal * 0.13, 2)
        total    = round(subtotal + iva, 2)

    # Filas de productos
    filas = ""
    for p in productos:
        nombre   = p.get("nombre", "—")
        cantidad = p.get("cantidad", 1)
        precio   = p.get("precio", 0)
        subtotal_item = round(precio * cantidad, 2)
        filas += (
            '<tr>'
            f'<td style="padding:10px 0; color:#333; border-bottom:1px solid #f0f0f0;">{nombre} x{cantidad}</td>'
            f'<td style="padding:10px 0; color:#333; text-align:right; border-bottom:1px solid #f0f0f0;">${subtotal_item:.2f}</td>'
            '</tr>'
        )

    html = f"""
    <div style="max-width:480px; margin:0 auto; font-family:Arial,sans-serif;
                border:1px solid #e8e8e8; border-radius:12px; overflow:hidden;">
        <div style="background:#1F4E79; padding:24px; text-align:center;">
            <div style="font-size:22px; color:#fff; font-weight:bold;">Café Nova</div>
            <div style="font-size:12px; color:#a9c4e0; margin-top:4px;">Factura de compra</div>
        </div>
        <div style="padding:18px 24px; border-bottom:1px solid #eee; font-size:13px; color:#444;">
            <p style="margin:4px 0;"><b>Factura:</b> {pedido.get('id', '—')}</p>
            <p style="margin:4px 0;"><b>Fecha:</b> {pedido.get('fecha', '—')}</p>
            <p style="margin:4px 0;"><b>Cliente:</b> {nombre_cliente}</p>
        </div>
        <div style="padding:16px 24px;">
            <table style="width:100%; font-size:14px;">
                <tr>
                    <td style="padding:8px 0; color:#888; font-size:12px; border-bottom:2px solid #1F4E79;">Producto</td>
                    <td style="padding:8px 0; color:#888; font-size:12px; text-align:right; border-bottom:2px solid #1F4E79;">Precio</td>
                </tr>
                {filas}
            </table>
        </div>
        <div style="padding:0 24px 16px; font-size:14px; color:#444;">
            <p style="margin:4px 0; text-align:right;">Subtotal: ${subtotal:.2f}</p>
            <p style="margin:4px 0; text-align:right;">IVA (13%): ${iva:.2f}</p>
            <p style="margin:10px 0 0; text-align:right; font-size:16px; color:#1F4E79;"><b>TOTAL: ${total:.2f}</b></p>
        </div>
        <div style="background:#f5f5f5; padding:14px; text-align:center; font-size:13px; color:#888;">
            ¡Gracias por tu compra en Café Nova!
        </div>
    </div>
    """
    return html


def enviar_factura_pedido(pedido, correo_cliente, nombre_cliente="Cliente"):
    """
    Envía por correo la factura de un pedido.

    Es una función "todo en uno": genera el HTML y lo manda.
    El Estudiante 3 la llama al confirmar un pedido, así:

        enviar_factura_pedido(pedido, correo_cliente, nombre_cliente)

    Retorna:
        bool: True si se envió, False si no (sin internet o sin config).
    """
    from Script.clientes import enviar_factura

    html = generar_html_factura(pedido, nombre_cliente)
    return enviar_factura(
        correo_cliente,
        "Tu factura - Café Nova",
        html,
        es_html=True,
        adjunto_html=html,
    )
=======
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
>>>>>>> 40318cf (o)
