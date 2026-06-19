# ============================================================
#  configuracion.py — Panel de Configuración (solo Admin)
#  Botón 8: configuracion(ventana)
#  Responsable: Estudiante 2
# ============================================================
#  Permite al Admin:
#    · Cambiar el correo y la clave de la cuenta que manda facturas
#    · Cambiar las contraseñas de los roles (Admin, Mesero, Cajero)
# ============================================================

import tkinter as tk
from tkinter import messagebox

from Script.utils import (
    COLORES, FUENTE_NORMAL, FUENTE_TITULO, FUENTE_BOTON,
    cargar_json, guardar_json,
    cargar_config_correo, guardar_config_correo,
    RUTA_USUARIOS,
    ajustar_ventana,
    hashear_clave,
)


# ════════════════════════════════════════════════════════════
#  FUNCIÓN: configuracion  (la que llama main.py — Botón 8)
# ════════════════════════════════════════════════════════════
def configuracion(ventana_padre):
    """
    Abre el panel de configuración del Admin, con dos pestañas:
      · Correo: cambiar el correo y clave de envío de facturas.
      · Contraseñas: cambiar las claves de los roles.

    Parámetros:
        ventana_padre (tk.Tk): La ventana principal.
    """
    ventana = tk.Toplevel(ventana_padre)
    ventana.title("Configuración — Café Nova")
    ventana.config(bg=COLORES["fondo"])
    ajustar_ventana(ventana, 480, 560)

    # ── Encabezado ──
    encabezado = tk.Frame(ventana, bg=COLORES["primario"], height=70)
    encabezado.pack(fill="x")
    encabezado.pack_propagate(False)
    tk.Label(
        encabezado, text="⚙  Configuración",
        font=FUENTE_TITULO, bg=COLORES["primario"], fg=COLORES["blanco"]
    ).pack(pady=18)

    # ── Barra de pestañas ──
    barra = tk.Frame(ventana, bg=COLORES["fondo"])
    barra.pack(fill="x", padx=20, pady=(12, 0))

    contenido = tk.Frame(ventana, bg=COLORES["fondo"])
    contenido.pack(fill="both", expand=True, padx=20, pady=10)

    frames = {}

    def mostrar_tab(nombre):
        for f in frames.values():
            f.pack_forget()
        frames[nombre].pack(fill="both", expand=True)
        btn_correo.config(
            bg=COLORES["primario"] if nombre == "correo" else COLORES["secundario"]
        )
        btn_claves.config(
            bg=COLORES["primario"] if nombre == "claves" else COLORES["secundario"]
        )

    btn_correo = tk.Button(
        barra, text="📧 Correo de envío",
        font=FUENTE_BOTON, bg=COLORES["primario"], fg=COLORES["blanco"],
        relief="flat", padx=14, pady=6, cursor="hand2",
        command=lambda: mostrar_tab("correo"),
    )
    btn_correo.pack(side="left", padx=(0, 6))

    btn_claves = tk.Button(
        barra, text="🔑 Contraseñas",
        font=FUENTE_BOTON, bg=COLORES["secundario"], fg=COLORES["blanco"],
        relief="flat", padx=14, pady=6, cursor="hand2",
        command=lambda: mostrar_tab("claves"),
    )
    btn_claves.pack(side="left")

    # ════════════════════════════════════════════════════════
    #  PESTAÑA 1 — CORREO DE ENVÍO
    # ════════════════════════════════════════════════════════
    frame_correo = tk.Frame(contenido, bg=COLORES["fondo"])
    frames["correo"] = frame_correo

    # Cargamos la config actual para mostrarla
    config = cargar_config_correo()

    tk.Label(
        frame_correo,
        text="Cuenta de Gmail que envía las facturas:",
        font=FUENTE_NORMAL, bg=COLORES["fondo"], fg=COLORES["texto"],
        anchor="w", justify="left", wraplength=420,
    ).pack(fill="x", pady=(10, 8))

    tk.Label(
        frame_correo, text="Correo:",
        font=FUENTE_NORMAL, bg=COLORES["fondo"], fg=COLORES["texto"], anchor="w",
    ).pack(fill="x")
    entrada_correo = tk.Entry(frame_correo, font=FUENTE_NORMAL, relief="solid", bd=1)
    entrada_correo.pack(fill="x", ipady=5)
    entrada_correo.insert(0, config.get("correo", ""))

    tk.Label(
        frame_correo, text="Contraseña de aplicación (16 letras):",
        font=FUENTE_NORMAL, bg=COLORES["fondo"], fg=COLORES["texto"], anchor="w",
    ).pack(fill="x", pady=(10, 0))
    entrada_clave = tk.Entry(frame_correo, font=FUENTE_NORMAL, relief="solid", bd=1, show="*")
    entrada_clave.pack(fill="x", ipady=5)
    entrada_clave.insert(0, config.get("clave", ""))

    # Checkbox para mostrar/ocultar la clave
    ver_clave = tk.BooleanVar(value=False)
    def alternar_clave():
        entrada_clave.config(show="" if ver_clave.get() else "*")
    tk.Checkbutton(
        frame_correo, text="Mostrar contraseña", variable=ver_clave,
        bg=COLORES["fondo"], fg=COLORES["texto"], font=("Arial", 9),
        activebackground=COLORES["fondo"], command=alternar_clave,
    ).pack(anchor="w", pady=(4, 0))

    estado_correo = tk.Label(
        frame_correo, text="", font=FUENTE_NORMAL, bg=COLORES["fondo"],
    )
    estado_correo.pack(pady=(8, 0))

    def guardar_correo():
        correo = entrada_correo.get().strip()
        clave  = entrada_clave.get().strip()
        if not correo or not clave:
            estado_correo.config(text="⚠ Llena el correo y la contraseña.", fg="red")
            return
        if "@" not in correo:
            estado_correo.config(text="⚠ El correo no parece válido.", fg="red")
            return
        guardar_config_correo(correo, clave)
        estado_correo.config(text="✓ Correo de envío guardado.", fg="green")

    tk.Button(
        frame_correo, text="💾 Guardar correo",
        font=FUENTE_BOTON, bg=COLORES["secundario"], fg=COLORES["blanco"],
        activebackground=COLORES["primario"], activeforeground=COLORES["blanco"],
        relief="flat", padx=20, pady=10, cursor="hand2",
        command=guardar_correo,
    ).pack(fill="x", pady=(14, 0))

    # ════════════════════════════════════════════════════════
    #  PESTAÑA 2 — CONTRASEÑAS DE LOS ROLES
    # ════════════════════════════════════════════════════════
    frame_claves = tk.Frame(contenido, bg=COLORES["fondo"])
    frames["claves"] = frame_claves

    tk.Label(
        frame_claves,
        text="Cambiar la contraseña de un rol:",
        font=FUENTE_NORMAL, bg=COLORES["fondo"], fg=COLORES["texto"], anchor="w",
    ).pack(fill="x", pady=(10, 8))

    # Menú para elegir el rol
    usuarios = cargar_json(RUTA_USUARIOS)
    # Solo roles que tienen contraseña (no el Cliente, que entra sin clave)
    roles_con_clave = [u["rol"] for u in usuarios if u["rol"] != "Cliente"]

    rol_elegido = tk.StringVar(value=roles_con_clave[0] if roles_con_clave else "")

    tk.Label(
        frame_claves, text="Rol:",
        font=FUENTE_NORMAL, bg=COLORES["fondo"], fg=COLORES["texto"], anchor="w",
    ).pack(fill="x")
    menu_rol = tk.OptionMenu(frame_claves, rol_elegido, *roles_con_clave)
    menu_rol.config(font=FUENTE_NORMAL, bg=COLORES["blanco"], relief="solid", bd=1)
    menu_rol.pack(fill="x", pady=(0, 8))

    tk.Label(
        frame_claves, text="Nueva contraseña:",
        font=FUENTE_NORMAL, bg=COLORES["fondo"], fg=COLORES["texto"], anchor="w",
    ).pack(fill="x")
    entrada_nueva = tk.Entry(frame_claves, font=FUENTE_NORMAL, relief="solid", bd=1, show="*")
    entrada_nueva.pack(fill="x", ipady=5)

    tk.Label(
        frame_claves, text="Repetir contraseña:",
        font=FUENTE_NORMAL, bg=COLORES["fondo"], fg=COLORES["texto"], anchor="w",
    ).pack(fill="x", pady=(10, 0))
    entrada_repetir = tk.Entry(frame_claves, font=FUENTE_NORMAL, relief="solid", bd=1, show="*")
    entrada_repetir.pack(fill="x", ipady=5)

    # Checkbox para mostrar/ocultar las contraseñas mientras se escriben
    ver_clave_rol = tk.BooleanVar(value=False)
    def alternar_clave_rol():
        modo = "" if ver_clave_rol.get() else "*"
        entrada_nueva.config(show=modo)
        entrada_repetir.config(show=modo)
    tk.Checkbutton(
        frame_claves, text="Mostrar contraseña", variable=ver_clave_rol,
        bg=COLORES["fondo"], fg=COLORES["texto"], font=("Arial", 9),
        activebackground=COLORES["fondo"], command=alternar_clave_rol,
    ).pack(anchor="w", pady=(4, 0))

    estado_clave = tk.Label(
        frame_claves, text="", font=FUENTE_NORMAL, bg=COLORES["fondo"],
    )
    estado_clave.pack(pady=(8, 0))

    def guardar_clave():
        rol     = rol_elegido.get()
        nueva   = entrada_nueva.get().strip()
        repetir = entrada_repetir.get().strip()

        if not nueva:
            estado_clave.config(text="⚠ Escribe la nueva contraseña.", fg="red")
            return
        if nueva != repetir:
            estado_clave.config(text="⚠ Las contraseñas no coinciden.", fg="red")
            return
        if len(nueva) < 4:
            estado_clave.config(text="⚠ Mínimo 4 caracteres.", fg="red")
            return

        # Actualizamos la clave en la base de datos.
        # database.actualizar_clave_rol() ejecuta un UPDATE SQL
        # directo, sin tener que cargar todos los usuarios primero.
        # Hasheamos la clave nueva ANTES de guardarla. Nunca se
        # guarda contraseña en texto plano por seguridad.
        try:
            from Script import database
            hash_nuevo = hashear_clave(nueva)
            database.actualizar_clave_rol(rol, hash_nuevo)
            estado_clave.config(text=f"✓ Contraseña de {rol} actualizada.", fg="green")
            entrada_nueva.delete(0, tk.END)
            entrada_repetir.delete(0, tk.END)
        except Exception as e:
            estado_clave.config(text=f"⚠ Error al guardar: {e}", fg="red")

    tk.Button(
        frame_claves, text="💾 Cambiar contraseña",
        font=FUENTE_BOTON, bg=COLORES["secundario"], fg=COLORES["blanco"],
        activebackground=COLORES["primario"], activeforeground=COLORES["blanco"],
        relief="flat", padx=20, pady=10, cursor="hand2",
        command=guardar_clave,
    ).pack(fill="x", pady=(14, 0))

    # ── Botón Cerrar (siempre visible, fuera de las pestañas) ──
    tk.Button(
        ventana, text="✖  Cerrar",
        font=FUENTE_BOTON,
        bg=COLORES["error"], fg=COLORES["blanco"],
        activebackground=COLORES["primario"], activeforeground=COLORES["blanco"],
        relief="flat", pady=8, cursor="hand2",
        command=ventana.destroy,
    ).pack(fill="x", padx=20, pady=(0, 14))

    # ── Mostrar pestaña inicial ──
    mostrar_tab("correo")