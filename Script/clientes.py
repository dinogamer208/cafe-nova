# ============================================================
#  clientes.py — Módulo de Clientes · Café Nova
#  Funciones:
#    · registrar_cliente(ventana)  → Botón 4
#  Programador: Estudiante 4
# ============================================================

import tkinter as tk
from tkinter import ttk, messagebox

# Importamos las herramientas base que ya hizo el Estudiante 2
from Script.utils import (
    COLORES,
    FUENTE_NORMAL,
    FUENTE_TITULO,
    FUENTE_BOTON,
    cargar_json,
    guardar_json,
    generar_id,
    validar_correo,
    validar_telefono,
    hora_actual,
    fecha_hoy,
    RUTA_CLIENTES,   # Ruta al archivo datos/clientes.json
)


# ════════════════════════════════════════════════════════════
#  FUNCIÓN: registrar_cliente
#  Llamada por main.py cuando el usuario hace clic en
#  el Botón 4 "Registrar Cliente".
# ════════════════════════════════════════════════════════════
def registrar_cliente(ventana_padre):
    """
    Abre una ventana con dos pestañas:
      · Pestaña 1 — Registrar: formulario para agregar un cliente nuevo.
      · Pestaña 2 — Buscar: busca clientes ya guardados por nombre o correo.

    Parámetros:
        ventana_padre (tk.Tk): La ventana principal de Café Nova.
    """

    # ── Crear la ventana secundaria ──────────────────────────
    ventana = tk.Toplevel(ventana_padre)
    ventana.title("Clientes — Café Nova")
    ventana.geometry("630x600")
    ventana.resizable(False, False)
    ventana.config(bg=COLORES["fondo"])

    # ── Encabezado ───────────────────────────────────────────
    encabezado = tk.Frame(ventana, bg=COLORES["primario"], height=70)
    encabezado.pack(fill="x")
    encabezado.pack_propagate(False)

    tk.Label(
        encabezado,
        text="👤  Clientes",
        font=FUENTE_TITULO,
        bg=COLORES["primario"],
        fg=COLORES["blanco"],
    ).pack(pady=18)

    # ── Barra de pestañas (manual, sin ttk) ─────────────────
    barra_tabs = tk.Frame(ventana, bg=COLORES["fondo"])
    barra_tabs.pack(fill="x", padx=20, pady=(12, 0))

    # Contenedor donde se mostrará el contenido activo
    contenido = tk.Frame(ventana, bg=COLORES["fondo"])
    contenido.pack(fill="both", expand=True, padx=20, pady=10)

    # Guardamos referencias a los frames de cada pestaña
    frames = {}

    def mostrar_tab(nombre):
        """Esconde todos los frames y muestra solo el seleccionado."""
        for n, f in frames.items():
            f.pack_forget()
        frames[nombre].pack(fill="both", expand=True)
        # Resaltar botón activo
        btn_registrar.config(
            bg=COLORES["primario"] if nombre == "registrar" else COLORES["secundario"]
        )
        btn_buscar.config(
            bg=COLORES["primario"] if nombre == "buscar" else COLORES["secundario"]
        )

    btn_registrar = tk.Button(
        barra_tabs,
        text="➕ Registrar",
        font=FUENTE_BOTON,
        bg=COLORES["primario"],
        fg=COLORES["blanco"],
        relief="flat",
        padx=16, pady=6,
        cursor="hand2",
        command=lambda: mostrar_tab("registrar"),
    )
    btn_registrar.pack(side="left", padx=(0, 6))

    btn_buscar = tk.Button(
        barra_tabs,
        text="🔍 Buscar",
        font=FUENTE_BOTON,
        bg=COLORES["secundario"],
        fg=COLORES["blanco"],
        relief="flat",
        padx=16, pady=6,
        cursor="hand2",
        command=lambda: mostrar_tab("buscar"),
    )
    btn_buscar.pack(side="left")

    # ════════════════════════════════════════════════════════
    #  PESTAÑA 1 — REGISTRAR CLIENTE
    # ════════════════════════════════════════════════════════
    frame_registrar = tk.Frame(contenido, bg=COLORES["fondo"])
    frames["registrar"] = frame_registrar

    def campo(parent, etiqueta):
        """Crea una etiqueta + campo de texto y devuelve el Entry."""
        tk.Label(
            parent,
            text=etiqueta,
            font=FUENTE_NORMAL,
            bg=COLORES["fondo"],
            fg=COLORES["texto"],
            anchor="w",
        ).pack(fill="x", pady=(8, 2))
        entrada = tk.Entry(
            parent,
            font=FUENTE_NORMAL,
            bg="white",
            fg=COLORES["texto"],
            relief="solid",
            bd=1,
        )
        entrada.pack(fill="x", ipady=5)
        return entrada

    entrada_nombre   = campo(frame_registrar, "Nombre completo *")
    entrada_correo   = campo(frame_registrar, "Correo electrónico *")
    entrada_telefono = campo(frame_registrar, "Teléfono")

    etiqueta_estado = tk.Label(
        frame_registrar,
        text="",
        font=FUENTE_NORMAL,
        bg=COLORES["fondo"],
        fg=COLORES["error"] if "error" in COLORES else "red",
    )
    etiqueta_estado.pack(pady=(6, 0))

    def guardar_cliente():
        """Valida los campos y guarda el cliente en clientes.json."""
        nombre   = entrada_nombre.get().strip()
        correo   = entrada_correo.get().strip()
        telefono = entrada_telefono.get().strip()

        # ── Validaciones ────────────────────────────────────
        if not nombre:
            etiqueta_estado.config(text="⚠ El nombre es obligatorio.", fg="red")
            return

        if not correo:
            etiqueta_estado.config(text="⚠ El correo es obligatorio.", fg="red")
            return

        if not validar_correo(correo):
            etiqueta_estado.config(text="⚠ El correo no tiene un formato válido.", fg="red")
            return

        if telefono and not validar_telefono(telefono):
            etiqueta_estado.config(text="⚠ El teléfono no es válido (ej: 7777-1234).", fg="red")
            return

        # ── Cargar lista actual y revisar duplicado ──────────
        clientes = cargar_json(RUTA_CLIENTES)

        for c in clientes:
            if c.get("correo", "").lower() == correo.lower():
                etiqueta_estado.config(
                    text="⚠ Ya existe un cliente con ese correo.", fg="red"
                )
                return

        # ── Crear el nuevo cliente ───────────────────────────
        nuevo = {
            "id":        generar_id(clientes, "C"),
            "nombre":    nombre,
            "correo":    correo,
            "telefono":  telefono,
            "fecha_registro": fecha_hoy(),
            "hora_registro":  hora_actual(),
        }

        clientes.append(nuevo)
        guardar_json(RUTA_CLIENTES, clientes)

        # ── Limpiar campos y mostrar éxito ───────────────────
        entrada_nombre.delete(0, tk.END)
        entrada_correo.delete(0, tk.END)
        entrada_telefono.delete(0, tk.END)

        etiqueta_estado.config(
            text=f"✓ Cliente '{nombre}' registrado con ID {nuevo['id']}.",
            fg="green",
        )

    tk.Button(
        frame_registrar,
        text="💾  Guardar Cliente",
        font=FUENTE_BOTON,
        bg=COLORES["secundario"],
        fg=COLORES["blanco"],
        activebackground=COLORES["primario"],
        activeforeground=COLORES["blanco"],
        relief="flat",
        padx=20, pady=10,
        cursor="hand2",
        command=guardar_cliente,
    ).pack(fill="x", pady=(14, 0))

    tk.Button(
        frame_registrar,
        text="✖  Cerrar",
        font=FUENTE_BOTON,
        bg=COLORES["error"], fg=COLORES["blanco"],
        relief="flat", pady=6, cursor="hand2",
        command=ventana.destroy,
    ).pack(fill="x", pady=(6, 0))

    # ════════════════════════════════════════════════════════
    #  PESTAÑA 2 — BUSCAR CLIENTE
    # ════════════════════════════════════════════════════════
    frame_buscar = tk.Frame(contenido, bg=COLORES["fondo"])
    frames["buscar"] = frame_buscar

    tk.Label(
        frame_buscar,
        text="Buscar por nombre o correo:",
        font=FUENTE_NORMAL,
        bg=COLORES["fondo"],
        fg=COLORES["texto"],
        anchor="w",
    ).pack(fill="x", pady=(8, 2))

    fila_busqueda = tk.Frame(frame_buscar, bg=COLORES["fondo"])
    fila_busqueda.pack(fill="x")

    entrada_busqueda = tk.Entry(
        fila_busqueda,
        font=FUENTE_NORMAL,
        bg="white",
        fg=COLORES["texto"],
        relief="solid",
        bd=1,
    )
    entrada_busqueda.pack(side="left", fill="x", expand=True, ipady=5)

    # ── Área de resultados (tabla seleccionable) ─────────────
    frame_scroll = tk.Frame(frame_buscar, bg=COLORES["fondo"])
    frame_scroll.pack(fill="both", expand=True, pady=(10, 0))

    scrollbar = tk.Scrollbar(frame_scroll)
    scrollbar.pack(side="right", fill="y")

    tabla_resultados = ttk.Treeview(
        frame_scroll,
        columns=("id", "nombre", "correo", "telefono", "registro"),
        show="headings",
        selectmode="browse",
        yscrollcommand=scrollbar.set,
    )
    tabla_resultados.heading("id",       text="ID")
    tabla_resultados.heading("nombre",   text="Nombre")
    tabla_resultados.heading("correo",   text="Correo")
    tabla_resultados.heading("telefono", text="Teléfono")
    tabla_resultados.heading("registro", text="Registro")
    tabla_resultados.column("id",       width=55,  anchor="center")
    tabla_resultados.column("nombre",   width=130)
    tabla_resultados.column("correo",   width=160)
    tabla_resultados.column("telefono", width=90)
    tabla_resultados.column("registro", width=90,  anchor="center")
    tabla_resultados.pack(fill="both", expand=True)
    scrollbar.config(command=tabla_resultados.yview)

    def buscar():
        """Filtra clientes por nombre o correo y los muestra en la tabla."""
        termino = entrada_busqueda.get().strip().lower()
        clientes = cargar_json(RUTA_CLIENTES)

        if termino:
            encontrados = [
                c for c in clientes
                if termino in c.get("nombre", "").lower()
                or termino in c.get("correo", "").lower()
            ]
        else:
            encontrados = clientes  # Sin filtro → mostrar todos

        # Limpiar tabla
        for fila in tabla_resultados.get_children():
            tabla_resultados.delete(fila)

        for c in encontrados:
            tabla_resultados.insert("", tk.END, iid=c.get("id"), values=(
                c.get("id", "—"),
                c.get("nombre", "—"),
                c.get("correo", "—"),
                c.get("telefono", "—"),
                c.get("fecha_registro", "—"),
            ))

    tk.Button(
        fila_busqueda,
        text="Buscar",
        font=FUENTE_BOTON,
        bg=COLORES["secundario"],
        fg=COLORES["blanco"],
        relief="flat",
        padx=12, pady=4,
        cursor="hand2",
        command=buscar,
    ).pack(side="left", padx=(6, 0))

    # Buscar también al presionar Enter
    entrada_busqueda.bind("<Return>", lambda e: buscar())

    # ── Eliminar cliente seleccionado ────────────────────────
    etiqueta_estado_buscar = tk.Label(
        frame_buscar, text="",
        font=FUENTE_NORMAL, bg=COLORES["fondo"],
    )
    etiqueta_estado_buscar.pack(pady=(6, 0))

    def eliminar_cliente_seleccionado():
        seleccion = tabla_resultados.selection()
        if not seleccion:
            etiqueta_estado_buscar.config(
                text="⚠ Selecciona un cliente de la lista para eliminar.",
                fg="red",
            )
            return

        id_cliente = seleccion[0]
        clientes = cargar_json(RUTA_CLIENTES)
        cliente = next((c for c in clientes if c.get("id") == id_cliente), None)

        if cliente is None:
            etiqueta_estado_buscar.config(
                text="⚠ El cliente ya no existe.", fg="red",
            )
            return

        confirmar = messagebox.askyesno(
            "Confirmar eliminación",
            f"¿Eliminar al cliente '{cliente.get('nombre', '—')}' "
            f"(ID {id_cliente})?\n\nEsta acción no se puede deshacer.",
            parent=ventana,
        )
        if not confirmar:
            return

        clientes = [c for c in clientes if c.get("id") != id_cliente]
        guardar_json(RUTA_CLIENTES, clientes)

        tabla_resultados.delete(seleccion[0])
        etiqueta_estado_buscar.config(
            text=f"✓ Cliente '{cliente.get('nombre', '—')}' eliminado.",
            fg="green",
        )

    tk.Button(
        frame_buscar,
        text="🗑  Eliminar seleccionado",
        font=FUENTE_BOTON,
        bg=COLORES["error"], fg=COLORES["blanco"],
        relief="flat", padx=12, pady=6, cursor="hand2",
        command=eliminar_cliente_seleccionado,
    ).pack(fill="x", pady=(6, 0))

    tk.Button(
        frame_buscar,
        text="✖  Cerrar",
        font=FUENTE_BOTON,
        bg=COLORES["error"], fg=COLORES["blanco"],
        relief="flat", pady=6, cursor="hand2",
        command=ventana.destroy,
    ).pack(fill="x", pady=(8, 0))

    # ── Mostrar pestaña inicial ──────────────────────────────
    mostrar_tab("registrar")
