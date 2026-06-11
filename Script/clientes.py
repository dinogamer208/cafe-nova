# ============================================================
#  clientes.py — Módulo de Clientes · Café Nova
#  Funciones:
#    · registrar_cliente(ventana)  → Botón 4
#  Programador: Estudiante 4
# ============================================================

import tkinter as tk
from tkinter import messagebox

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
    ajustar_ventana,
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
    ventana.config(bg=COLORES["fondo"])
    ajustar_ventana(ventana, 520, 600)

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

    # ── Área de resultados (texto con scrollbar) ─────────────
    frame_scroll = tk.Frame(frame_buscar, bg=COLORES["fondo"])
    frame_scroll.pack(fill="both", expand=True, pady=(10, 0))

    scrollbar = tk.Scrollbar(frame_scroll)
    scrollbar.pack(side="right", fill="y")

    lista_resultados = tk.Text(
        frame_scroll,
        font=FUENTE_NORMAL,
        bg="white",
        fg=COLORES["texto"],
        relief="solid",
        bd=1,
        state="disabled",         # Solo lectura
        yscrollcommand=scrollbar.set,
        wrap="word",
    )
    lista_resultados.pack(fill="both", expand=True)
    scrollbar.config(command=lista_resultados.yview)

    def buscar():
        """Filtra clientes por nombre o correo y muestra los resultados."""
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

        lista_resultados.config(state="normal")
        lista_resultados.delete("1.0", tk.END)

        if not encontrados:
            lista_resultados.insert(tk.END, "No se encontraron clientes.")
        else:
            for c in encontrados:
                lista_resultados.insert(tk.END,
                    f"ID: {c.get('id', '—')}\n"
                    f"Nombre:   {c.get('nombre', '—')}\n"
                    f"Correo:   {c.get('correo', '—')}\n"
                    f"Teléfono: {c.get('telefono', '—')}\n"
                    f"Registro: {c.get('fecha_registro', '—')}\n"
                    f"{'─' * 40}\n"
                )

        lista_resultados.config(state="disabled")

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
#  La usa pedidos.py al confirmar un pedido. Envía la factura
#  por correo, con la factura HTML en el cuerpo y como adjunto.
#  Lee la config del correo desde datos/config_correo.json
#  (el Admin la configura desde el botón 8).
# ════════════════════════════════════════════════════════════
import smtplib
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from email.mime.application import MIMEApplication


def enviar_factura(correo_cliente, asunto, mensaje, es_html=True, adjunto_html=None):
    """
    Intenta enviar la factura por correo con smtplib.

    Parámetros:
        correo_cliente (str):  A quién se le manda la factura.
        asunto         (str):  El asunto del correo.
        mensaje        (str):  El cuerpo del correo (HTML o texto).
        es_html        (bool): True si el cuerpo es HTML (default).
        adjunto_html   (str):  Si se pasa, se adjunta como factura.html.

    Retorna:
        bool: True si se envió bien, False si falló.
    """
    try:
        # Leemos la config desde datos/config_correo.json
        # (el Admin la configura desde el botón 8 "Configuración").
        from Script.utils import cargar_config_correo
        config = cargar_config_correo()
        CORREO        = config["correo"]
        CLAVE         = config["clave"]
        SERVIDOR_SMTP = config["servidor"]
        PUERTO_SMTP   = config["puerto"]

        # Si el Admin no ha configurado el correo, no se puede enviar
        if not CORREO or not CLAVE:
            print("No hay correo configurado. El Admin debe ponerlo en Configuración.")
            return False

        # 1. Sobre multipart (puede llevar cuerpo + adjuntos)
        sobre = MIMEMultipart()
        sobre["Subject"] = asunto
        sobre["From"]    = CORREO
        sobre["To"]      = correo_cliente

        # 2. Cuerpo del correo (HTML o texto plano)
        tipo = "html" if es_html else "plain"
        sobre.attach(MIMEText(mensaje, tipo, "utf-8"))

        # 3. Adjunto opcional (la factura como archivo .html)
        if adjunto_html is not None:
            archivo = MIMEApplication(adjunto_html.encode("utf-8"), _subtype="html")
            archivo.add_header(
                "Content-Disposition", "attachment", filename="factura.html"
            )
            sobre.attach(archivo)

        # 4. Conectar a Gmail y enviar
        with smtplib.SMTP_SSL(SERVIDOR_SMTP, PUERTO_SMTP) as servidor:
            servidor.login(CORREO, CLAVE)
            servidor.sendmail(CORREO, correo_cliente, sobre.as_string())

        return True

    except Exception as e:
        # Sin internet, contraseña mal, o config incompleta.
        # El pedido se guarda como pendiente y se reenvía después.
        print(f"No se pudo enviar el correo: {e}")
        return False
