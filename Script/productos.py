# ============================================================
#  productos.py — Módulo de productos del sistema Café Nova
#
#  Expone 2 funciones para main.py:
#    · ver_menu(ventana_padre)      → Botón 1
#    · administrar(ventana_padre)   → Botón 7
#
#  CAMBIOS:
#    · Validación: precio no puede ser negativo ni cero
#    · Validación: nombre y categoría no pueden estar vacíos
#    · nombre se obtiene con .get().strip() (bug corregido)
#    · Campo "cantidad" eliminado (solo nombre, categoría y precio)
# ============================================================

import tkinter as tk
from tkinter import ttk, messagebox
import json
import os

# ============================================================
#  FUNCIONES JSON
# ============================================================

def _asegurar_archivo():
    """
    Antes esta función creaba datos/productos.json si no existía.
    Con la migración a SQLite ya no se necesita: la DB se crea con
    crear_db.py. La dejamos como no-op por compatibilidad — si algo
    interno la llama, no falla.
    """
    pass


def _cargar_productos():
    """
    Devuelve la lista de productos desde la base de datos.

    ANTES leía datos/productos.json. AHORA hace una consulta SQL
    a la tabla productos a través de database.obtener_productos().

    Mantenemos el mismo nombre y firma para no romper el código
    existente de ver_menu() y administrar(). Esos siguen llamando
    a _cargar_productos() como antes — solo cambia lo que pasa
    por dentro.

    Retorna:
        list: Productos como lista de dicts.
    """
    try:
        from Script import database
        return database.obtener_productos()
    except Exception as e:
        print(f"[productos] Error al leer de la DB: {e}")
        return []


def _guardar_productos(productos):
    """
    Función legada que ya NO se usa.

    Antes guardaba la lista completa a productos.json. Con SQLite
    cada producto se inserta/actualiza/elimina individualmente
    (es más eficiente y seguro). Las funciones internas ahora
    usan database.crear_producto(), database.actualizar_producto(),
    y database.eliminar_producto() directamente.

    La dejamos por si algún código viejo todavía la llama, pero
    no hace nada — sería raro guardar el catálogo entero de vuelta.
    """
    pass


# ============================================================
#  FUNCIÓN PÚBLICA 1 — ver_menu
# ============================================================

def ver_menu(ventana_padre):
    """
    Abre una ventana de solo lectura con el menú actual.
    Muestra nombre, categoría y precio.
    """
    win = tk.Toplevel(ventana_padre)
    win.title("Menú / Carta — Café Nova")
    # Tamaño ajustado a la pantalla y ventana centrada

    _ap = win.winfo_screenwidth()

    _al = win.winfo_screenheight()

    _w = min(720, int(_ap * 0.90))

    _h = min(460, int(_al * 0.90))

    _x = (_ap - _w) // 2

    _y = (_al - _h) // 2

    win.geometry(f"{_w}x{_h}+{_x}+{_y}")

    win.minsize(min(360, _w), min(400, _h))

    win.resizable(True, True)
    win.config(bg="#F5F5F5")
    win.grab_set()

    # ── Encabezado ──
    barra = tk.Frame(win, bg="#1F4E79", height=70)
    barra.pack(fill="x")
    barra.pack_propagate(False)
    tk.Label(barra, text="☕  Menú / Carta",
             font=("Arial", 16, "bold"), bg="#1F4E79", fg="white").pack(expand=True)

    # ── Tabla ──
    frame = tk.Frame(win, bg="#F5F5F5")
    frame.pack(fill="both", expand=True, padx=20, pady=12)

    tabla = ttk.Treeview(frame,
                         columns=("nombre", "categoria", "precio"),
                         show="headings", height=14)
    tabla.heading("nombre",    text="Nombre")
    tabla.heading("categoria", text="Categoría")
    tabla.heading("precio",    text="Precio")
    tabla.column("nombre",    width=260)
    tabla.column("categoria", width=210)
    tabla.column("precio",    width=120, anchor="e")
    tabla.pack(fill="both", expand=True)

    productos = _cargar_productos()
    if not productos:
        tk.Label(frame, text="No hay productos registrados aún.",
                 font=("Arial", 11), bg="#F5F5F5", fg="#888").pack(pady=10)
    else:
        for p in productos:
            tabla.insert("", tk.END,
                         values=(p["nombre"],
                                 p["categoria"],
                                 f"${p['precio']:.2f}"))

    tk.Button(win, text="  Cerrar", font=("Arial", 11, "bold"),
              bg="#CC3300", fg="white", relief="flat", pady=6,
              cursor="hand2", command=win.destroy).pack(pady=10)


# ============================================================
#  FUNCIÓN PÚBLICA 2 — administrar
# ============================================================

def administrar(ventana_padre):
    """
    Abre la ventana completa de administración de productos.
    Permite agregar, editar y eliminar productos del menú.
    Validaciones:
      - Nombre y categoría no pueden estar vacíos.
      - Precio debe ser numérico y mayor que 0.
    """
    win = tk.Toplevel(ventana_padre)
    win.title("Administrar Productos — Café Nova")
    # Tamaño ajustado a la pantalla y ventana centrada

    _ap = win.winfo_screenwidth()

    _al = win.winfo_screenheight()

    _w = min(950, int(_ap * 0.90))

    _h = min(540, int(_al * 0.90))

    _x = (_ap - _w) // 2

    _y = (_al - _h) // 2

    win.geometry(f"{_w}x{_h}+{_x}+{_y}")

    win.minsize(min(360, _w), min(400, _h))

    win.resizable(True, True)
    win.config(bg="#F5F5F5")
    win.grab_set()

    # ── Encabezado ──
    barra = tk.Frame(win, bg="#1F4E79", height=70)
    barra.pack(fill="x")
    barra.pack_propagate(False)
    tk.Label(barra, text="☕  Administrar Productos",
             font=("Arial", 16, "bold"), bg="#1F4E79", fg="white").pack(expand=True)

    # ── Formulario ──
    frame_form = tk.Frame(win, bg="#F5F5F5")
    frame_form.pack(pady=10)

    tk.Label(frame_form, text="Nombre:",    font=("Arial", 12), bg="#F5F5F5").grid(row=0, column=0, padx=10, pady=5)
    entry_nombre = tk.Entry(frame_form, width=25)
    entry_nombre.grid(row=0, column=1)

    tk.Label(frame_form, text="Categoría:", font=("Arial", 12), bg="#F5F5F5").grid(row=1, column=0, padx=10, pady=5)
    entry_categoria = tk.Entry(frame_form, width=25)
    entry_categoria.grid(row=1, column=1)

    tk.Label(frame_form, text="Precio ($):", font=("Arial", 12), bg="#F5F5F5").grid(row=2, column=0, padx=10, pady=5)
    entry_precio = tk.Entry(frame_form, width=25)
    entry_precio.grid(row=2, column=1)
    tk.Label(frame_form, text="(debe ser mayor que $0.00)",
             font=("Arial", 9), bg="#F5F5F5", fg="#888").grid(row=2, column=2, padx=6)

    # ── Tabla ──
    tabla = ttk.Treeview(win,
                         columns=("Nombre", "Categoria", "Precio"),
                         show="headings", height=10)
    tabla.heading("Nombre",    text="Nombre")
    tabla.heading("Categoria", text="Categoría")
    tabla.heading("Precio",    text="Precio")
    tabla.column("Nombre",    width=310)
    tabla.column("Categoria", width=250)
    tabla.column("Precio",    width=130)

    # ── Funciones internas ──
    def actualizar_tabla():
        for fila in tabla.get_children():
            tabla.delete(fila)
        for p in _cargar_productos():
            tabla.insert("", tk.END,
                         values=(p["nombre"],
                                 p["categoria"],
                                 f"${p['precio']:.2f}"))

    def limpiar_campos():
        entry_nombre.delete(0, tk.END)
        entry_categoria.delete(0, tk.END)
        entry_precio.delete(0, tk.END)

    def _validar_campos():
        """
        Valida nombre, categoría y precio.
        Retorna (nombre, categoria, precio) si todo es válido,
        o None si hay algún error (ya muestra el messagebox).
        """
        nombre    = entry_nombre.get().strip()
        categoria = entry_categoria.get().strip()

        if not nombre or not categoria:
            messagebox.showwarning("Campos vacíos",
                                   "El nombre y la categoría no pueden estar vacíos.",
                                   parent=win)
            return None

        precio_str = entry_precio.get().strip()
        try:
            precio = float(precio_str)
        except ValueError:
            messagebox.showerror("Precio inválido",
                                 "El precio debe ser un número (ej: 3.50).",
                                 parent=win)
            return None

        if precio <= 0:
            messagebox.showerror("Precio inválido",
                                 "El precio debe ser mayor que $0.00.\n"
                                 "No se permiten valores negativos ni cero.",
                                 parent=win)
            return None

        return nombre, categoria, precio

    def agregar_producto():
        resultado = _validar_campos()
        if resultado is None:
            return
        nombre, categoria, precio = resultado

        productos = _cargar_productos()
        if any(p["nombre"].lower() == nombre.lower() for p in productos):
            messagebox.showwarning("Duplicado",
                                   f"Ya existe un producto llamado '{nombre}'.",
                                   parent=win)
            return

        # Insertar en la DB. database.crear_producto() ejecuta el
        # INSERT SQL y devuelve el id del nuevo registro. La DB
        # valida automáticamente que precio >= 0 (CHECK en schema).
        try:
            from Script import database
            database.crear_producto(nombre, precio, categoria)
        except Exception as e:
            messagebox.showerror("Error",
                                 f"No se pudo guardar:\n{e}", parent=win)
            return
        actualizar_tabla()
        limpiar_campos()
        messagebox.showinfo("Éxito", "Producto agregado correctamente.", parent=win)

    def seleccionar_producto(event):
        seleccion = tabla.selection()
        if seleccion:
            valores = tabla.item(seleccion[0], "values")
            limpiar_campos()
            entry_nombre.insert(0, valores[0])
            entry_categoria.insert(0, valores[1])
            entry_precio.insert(0, valores[2].replace("$", ""))

    def editar_producto():
        seleccion = tabla.selection()
        if not seleccion:
            messagebox.showwarning("Sin selección", "Selecciona un producto.", parent=win)
            return
        resultado = _validar_campos()
        if resultado is None:
            return
        nuevo_nombre, nueva_categoria, nuevo_precio = resultado

        nombre_original = tabla.item(seleccion[0], "values")[0]

        productos = _cargar_productos()
        if nuevo_nombre.lower() != nombre_original.lower():
            if any(p["nombre"].lower() == nuevo_nombre.lower() for p in productos):
                messagebox.showwarning("Duplicado",
                                       f"Ya existe un producto llamado '{nuevo_nombre}'.",
                                       parent=win)
                return

        # Buscar el producto por nombre para obtener su id de la DB.
        # (En la DB cada producto tiene id único; en la vista usamos
        # nombre para identificarlo).
        productos = _cargar_productos()
        id_a_editar = None
        for p in productos:
            if p["nombre"] == nombre_original:
                id_a_editar = p["id"]
                break
        if id_a_editar is None:
            messagebox.showerror("Error",
                                 "No se encontró el producto en la DB.", parent=win)
            return

        try:
            from Script import database
            database.actualizar_producto(
                id_a_editar,
                nombre=nuevo_nombre,
                precio=nuevo_precio,
                categoria=nueva_categoria,
            )
        except Exception as e:
            messagebox.showerror("Error",
                                 f"No se pudo editar:\n{e}", parent=win)
            return
        actualizar_tabla()
        limpiar_campos()
        messagebox.showinfo("Éxito", "Producto editado correctamente.", parent=win)

    def eliminar_producto():
        seleccion = tabla.selection()
        if not seleccion:
            messagebox.showwarning("Sin selección", "Selecciona un producto.", parent=win)
            return
        nombre    = tabla.item(seleccion[0], "values")[0]
        confirmar = messagebox.askyesno("Confirmar",
                                        f"¿Eliminar '{nombre}'?",
                                        parent=win)
        if not confirmar:
            return
        # Buscar el id por nombre y borrar usando la DB
        productos = _cargar_productos()
        id_a_borrar = None
        for p in productos:
            if p["nombre"] == nombre:
                id_a_borrar = p["id"]
                break
        if id_a_borrar is None:
            messagebox.showerror("Error",
                                 "No se encontró el producto en la DB.", parent=win)
            return
        try:
            from Script import database
            database.eliminar_producto(id_a_borrar)
        except Exception as e:
            messagebox.showerror("Error",
                                 f"No se pudo eliminar:\n{e}", parent=win)
            return
        actualizar_tabla()
        limpiar_campos()
        messagebox.showinfo("Éxito", "Producto eliminado.", parent=win)

    # ── Botones ──
    frame_botones = tk.Frame(win, bg="#F5F5F5")
    frame_botones.pack(pady=10)

    tk.Button(frame_botones, text="Agregar",  bg="#4CAF50", fg="white", width=15,
              command=agregar_producto).grid(row=0, column=0, padx=10)
    tk.Button(frame_botones, text="Editar",   bg="#2196F3", fg="white", width=15,
              command=editar_producto).grid(row=0, column=1, padx=10)
    tk.Button(frame_botones, text="Eliminar", bg="#F44336", fg="white", width=15,
              command=eliminar_producto).grid(row=0, column=2, padx=10)
    tk.Button(frame_botones, text="Cerrar",   bg="#CC3300", fg="white", width=15,
              command=win.destroy).grid(row=0, column=3, padx=10)

    tabla.pack(pady=10)
    tabla.bind("<<TreeviewSelect>>", seleccionar_producto)

    actualizar_tabla()