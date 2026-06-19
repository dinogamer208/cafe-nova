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

        # ── Crear el cliente en la base de datos ─────────────
        # La DB tiene UNIQUE en correo, así que si ya existe un
        # cliente con ese mismo correo, levanta IntegrityError.
        # Capturamos el error y mostramos mensaje en vez de crashear.
        try:
            from Script import database
            nuevo_id = database.crear_cliente(nombre, correo, telefono)
        except Exception as e:
            # Detectamos el caso específico de correo duplicado
            mensaje = str(e).lower()
            if "unique" in mensaje and "correo" in mensaje:
                etiqueta_estado.config(
                    text="⚠ Ya existe un cliente con ese correo.", fg="red"
                )
            else:
                etiqueta_estado.config(
                    text=f"⚠ Error al guardar: {e}", fg="red"
                )
            return

        # ── Limpiar campos y mostrar éxito ───────────────────
        entrada_nombre.delete(0, tk.END)
        entrada_correo.delete(0, tk.END)
        entrada_telefono.delete(0, tk.END)

        etiqueta_estado.config(
            text=f"✓ Cliente '{nombre}' registrado con ID {nuevo_id}.",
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
        """
        Filtra clientes por nombre o correo y los muestra en la tabla.

        Usa database.buscar_clientes() que ejecuta un SQL con LIKE.
        Si el término está vacío, muestra todos los clientes con
        database.obtener_clientes().
        """
        termino = entrada_busqueda.get().strip()
        try:
            from Script import database
            if termino:
                encontrados = database.buscar_clientes(termino)
            else:
                encontrados = database.obtener_clientes()
        except Exception as e:
            print(f"[clientes] Error al buscar: {e}")
            encontrados = []

        # Limpiar tabla
        for fila in tabla_resultados.get_children():
            tabla_resultados.delete(fila)

        for c in encontrados:
            tabla_resultados.insert("", tk.END, iid=str(c.get("id")), values=(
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

        # El id en la tabla viene como string (lo guardamos así en
        # buscar()). Lo convertimos a int para la consulta SQL.
        try:
            id_cliente = int(seleccion[0])
        except ValueError:
            etiqueta_estado_buscar.config(text="⚠ ID inválido.", fg="red")
            return

        # Buscar el cliente para mostrar su nombre en la confirmación
        from Script import database
        clientes_actuales = database.obtener_clientes()
        cliente = next((c for c in clientes_actuales if c.get("id") == id_cliente), None)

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

        try:
            database.eliminar_cliente(id_cliente)
        except Exception as e:
            etiqueta_estado_buscar.config(
                text=f"⚠ Error al eliminar: {e}", fg="red"
            )
            return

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


# ════════════════════════════════════════════════════════════
#  FUNCIÓN: enviar_factura
# ════════════════════════════════════════════════════════════
#  Esta es la ÚNICA función que se conecta con SMTP en todo el
#  proyecto. Antes había dos copias (una aquí y otra en
#  pedidos.py), lo que provocaba que si había un bug en el envío
#  había que arreglarlo en dos sitios. Ahora pedidos.py delega
#  aquí, manteniendo el código del envío en un solo lugar.
#
#  ¿Por qué vive en clientes.py? Porque "clientes" es el módulo
#  que se comunica con el mundo exterior (los clientes finales),
#  así que el envío de correos pertenece aquí semánticamente.
# ════════════════════════════════════════════════════════════
import smtplib
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from email.mime.application import MIMEApplication


def enviar_factura(correo_destino, asunto, html, nombre_adjunto="factura.html"):
    """
    Envía un correo HTML con una factura adjunta.

    Esta es la única función del proyecto que se conecta con SMTP.
    Lee la configuración del correo desde datos/config_correo.json
    (el Admin la configura desde el botón 8 "Configuración").

    Parámetros:
        correo_destino (str): Email del cliente que recibe la factura.
        asunto         (str): Asunto del correo.
        html           (str): HTML de la factura (cuerpo del correo).
        nombre_adjunto (str): Nombre del archivo .html adjunto.

    Retorna:
        bool: True si se envió, False si falló.
    """
    # Importamos aquí adentro porque cargar_config_correo lee un JSON
    # y queremos hacer eso solo cuando realmente vamos a enviar.
    from Script.utils import cargar_config_correo

    try:
        cfg = cargar_config_correo()
        remitente = cfg.get("correo", "")
        clave     = cfg.get("clave", "")
        servidor  = cfg.get("servidor", "smtp.gmail.com")
        puerto    = int(cfg.get("puerto", 465))

        # Si el Admin no ha configurado el correo todavía, no podemos
        # enviar. Devolvemos False sin lanzar excepción para que el
        # programa siga funcionando (el pedido se guarda igual).
        if not remitente or not clave:
            print("[enviar_factura] Correo no configurado en Admin → Configuración.")
            return False

        # Armamos el sobre del correo: cuerpo HTML + adjunto HTML.
        # Multipart "mixed" permite mezclar texto y archivos adjuntos.
        sobre = MIMEMultipart("mixed")
        sobre["From"]    = remitente
        sobre["To"]      = correo_destino
        sobre["Subject"] = asunto

        # Cuerpo: el HTML se muestra directamente en el cliente de correo
        sobre.attach(MIMEText(html, "html", "utf-8"))

        # Adjunto: la misma factura como archivo descargable (.html)
        adjunto = MIMEApplication(html.encode("utf-8"), _subtype="html")
        adjunto.add_header(
            "Content-Disposition", "attachment", filename=nombre_adjunto
        )
        sobre.attach(adjunto)

        # SSL en el puerto 465 (Gmail). Más seguro que SMTP sin cifrar.
        with smtplib.SMTP_SSL(servidor, puerto) as srv:
            srv.login(remitente, clave)
            srv.sendmail(remitente, correo_destino, sobre.as_string())

        return True

    except Exception as e:
        # Sin internet, contraseña mal, o red institucional bloqueando.
        # No relanzamos la excepción para que el pedido se guarde igual.
        print(f"[enviar_factura] Error: {e}")
        return False