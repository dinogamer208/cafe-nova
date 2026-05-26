# ============================================================
#  main.py — Archivo principal del sistema Café Nova
#  Lanza el programa, crea la ventana con los 7 botones
#  y llama a cada módulo del equipo.
#  Programador: Estudiante 2
# ============================================================

import tkinter as tk                  # Para crear la ventana y los botones
from tkinter import messagebox        # Para mostrar avisos emergentes

# ── Importamos las funciones base que hizo el Estudiante 2 ──
# (utils.py está dentro de la carpeta Script/, por eso usamos
#  "from Script.utils import ...". El archivo Script/__init__.py
#  es lo que permite importar desde esa carpeta.)
from Script.utils import (
    crear_carpeta_datos,
    COLORES,
    FUENTE_NORMAL,
    FUENTE_TITULO,
    FUENTE_BOTON,
)


# ════════════════════════════════════════════════════════════
#  IMPORTACIONES TOLERANTES DE LOS MÓDULOS DEL EQUIPO
# ════════════════════════════════════════════════════════════
# Los módulos productos.py, pedidos.py, clientes.py y caja.py
# viven dentro de la carpeta Script/ y todavía NO están listos
# (los hacen los Estudiantes 3 y 4).
#
# Para que main.py funcione DESDE YA sin esperar a nadie,
# intentamos importarlos. Si alguno no existe todavía, el
# programa NO crashea: simplemente ese botón mostrará un
# aviso de "módulo en construcción".
#
# Cuando un compañero termine su módulo, solo tiene que poner
# el archivo dentro de Script/ y su botón empezará a funcionar
# automáticamente. No hay que tocar nada más aquí.
# ────────────────────────────────────────────────────────────

# Cada módulo se guarda en este diccionario. Si se importó
# bien, queda el módulo. Si no, queda None.
modulos = {
    "productos": None,
    "pedidos":   None,
    "clientes":  None,
    "caja":      None,
}

# --- Script/productos.py (Estudiante 3) ---
try:
    from Script import productos
    modulos["productos"] = productos
except ImportError:
    pass  # Todavía no existe, no pasa nada

# --- Script/pedidos.py (Estudiante 3) ---
try:
    from Script import pedidos
    modulos["pedidos"] = pedidos
except ImportError:
    pass

# --- Script/clientes.py (Estudiante 4) ---
try:
    from Script import clientes
    modulos["clientes"] = clientes
except ImportError:
    pass

# --- Script/caja.py (Estudiante 4) ---
try:
    from Script import caja
    modulos["caja"] = caja
except ImportError:
    pass


# ════════════════════════════════════════════════════════════
#  FUNCIÓN: _vigilar_ventana
# ════════════════════════════════════════════════════════════
def _vigilar_ventana(ventana_padre):
    """
    Revisa cada 200 ms si quedan ventanas secundarias abiertas.
    Cuando ya no queda ninguna, vuelve a mostrar la ventana principal.
    """
    hijos = [w for w in ventana_padre.winfo_children()
             if isinstance(w, tk.Toplevel) and w.winfo_exists()]
    if hijos:
        ventana_padre.after(200, lambda: _vigilar_ventana(ventana_padre))
    else:
        ventana_padre.deiconify()


# ════════════════════════════════════════════════════════════
#  FUNCIÓN: abrir_modulo
# ════════════════════════════════════════════════════════════
def abrir_modulo(nombre_modulo, nombre_funcion, ventana_padre):
    """
    Intenta abrir la ventana de un módulo del equipo.

    Si el módulo todavía no está listo (porque el compañero
    no lo ha entregado), muestra un aviso amable en vez de
    crashear el programa.

    Parámetros:
        nombre_modulo  (str): Clave del módulo en el diccionario
                              'modulos'. Ej: "productos".
        nombre_funcion (str): Nombre de la función que el módulo
                              debe tener para abrir su ventana.
                              Ej: "abrir_ventana".
        ventana_padre  (tk.Tk): La ventana principal, para que
                                la ventana del módulo dependa de ella.

    No retorna nada.
    """
    modulo = modulos.get(nombre_modulo)

    # Caso 1: el módulo todavía no existe (no se pudo importar)
    if modulo is None:
        messagebox.showinfo(
            "Módulo en construcción",
            f"El módulo '{nombre_modulo}.py' todavía no está listo.\n\n"
            f"Cuando tu compañero lo entregue, este botón\n"
            f"funcionará automáticamente."
        )
        return

    # Caso 2: el módulo existe, pero le falta la función esperada
    if not hasattr(modulo, nombre_funcion):
        messagebox.showwarning(
            "Función no encontrada",
            f"El módulo '{nombre_modulo}.py' sí existe, pero le falta\n"
            f"la función '{nombre_funcion}()'.\n\n"
            f"Avísale a tu compañero que debe crear esa función\n"
            f"para que el botón funcione."
        )
        return

    # Caso 3: todo bien → llamamos a la función del módulo
    try:
        funcion = getattr(modulo, nombre_funcion)
        ventana_padre.withdraw()          # Ocultar ventana principal
        ventana_secundaria = funcion(ventana_padre)
        # Al cerrar la ventana secundaria, volver a mostrar la principal
        def _restaurar():
            ventana_padre.deiconify()
        # Buscamos la ventana secundaria recién creada
        ventana_padre.after(100, lambda: _vigilar_ventana(ventana_padre))
    except Exception as e:
        ventana_padre.deiconify()         # Restaurar si hubo error
        messagebox.showerror(
            "Error en el módulo",
            f"Ocurrió un error dentro de '{nombre_modulo}.py':\n\n{e}"
        )


# ════════════════════════════════════════════════════════════
#  FUNCIÓN: crear_boton
# ════════════════════════════════════════════════════════════
def crear_boton(contenedor, numero, texto, comando):
    """
    Crea un botón con el estilo del sistema y lo coloca
    en el contenedor que se le pase.

    Sirve para no repetir el mismo código 7 veces.

    Parámetros:
        contenedor (tk.Frame): Dónde se coloca el botón.
        numero     (int):      Número que se muestra al inicio (1-7).
        texto      (str):      Texto del botón.
        comando    (function): Función que se ejecuta al hacer clic.

    Retorna:
        tk.Button: El botón ya creado.
    """
    boton = tk.Button(
        contenedor,
        text=f"  {numero}.  {texto}",
        font=FUENTE_BOTON,
        bg=COLORES["secundario"],
        fg=COLORES["blanco"],
        activebackground=COLORES["primario"],
        activeforeground=COLORES["blanco"],
        relief="flat",
        anchor="w",            # Texto alineado a la izquierda
        padx=20,
        pady=12,
        cursor="hand2",        # Manita al pasar el mouse
        command=comando,
    )
    # El botón ocupa todo el ancho disponible
    boton.pack(fill="x", pady=5, padx=40)
    return boton


# ════════════════════════════════════════════════════════════
#  FUNCIÓN: salir
# ════════════════════════════════════════════════════════════
def salir(ventana):
    """
    Pregunta al usuario si de verdad quiere salir.
    Si dice que sí, cierra el programa.

    (Los datos ya se guardan automáticamente en cada módulo,
    así que aquí solo cerramos la ventana.)

    Parámetros:
        ventana (tk.Tk): La ventana principal a cerrar.
    """
    confirmar = messagebox.askyesno(
        "Salir",
        "¿Seguro que quieres cerrar Café Nova?"
    )
    if confirmar:
        ventana.destroy()


# ════════════════════════════════════════════════════════════
#  FUNCIÓN: construir_ventana_principal
# ════════════════════════════════════════════════════════════
def construir_ventana_principal():
    """
    Crea y configura la ventana principal del sistema con
    los 7 botones del menú (más el botón de salir).

    Esta es la pantalla que ve el usuario al abrir el programa.

    No recibe parámetros.

    Retorna:
        tk.Tk: La ventana principal ya armada.
    """
    # ── 1. Crear la ventana ──
    ventana = tk.Tk()
    ventana.title("Café Nova — Sistema de Gestión")
    ventana.geometry("520x680")          # Ancho x alto
    ventana.resizable(False, False)      # No se puede redimensionar
    ventana.config(bg=COLORES["fondo"])

    # ── 2. Barra de encabezado (azul oscuro) ──
    encabezado = tk.Frame(ventana, bg=COLORES["primario"], height=110)
    encabezado.pack(fill="x")
    encabezado.pack_propagate(False)     # Mantiene la altura fija

    # Logo / nombre del restaurante
    titulo = tk.Label(
        encabezado,
        text="☕  CAFÉ NOVA",
        font=("Arial", 22, "bold"),
        bg=COLORES["primario"],
        fg=COLORES["blanco"],
    )
    titulo.pack(pady=(22, 0))

    subtitulo = tk.Label(
        encabezado,
        text="Sistema de Gestión",
        font=FUENTE_NORMAL,
        bg=COLORES["primario"],
        fg=COLORES["blanco"],
    )
    subtitulo.pack()

    # ── 3. Texto guía ──
    guia = tk.Label(
        ventana,
        text="Selecciona una opción:",
        font=FUENTE_TITULO,
        bg=COLORES["fondo"],
        fg=COLORES["texto"],
    )
    guia.pack(pady=(20, 10))

    # ── 4. Contenedor de los botones ──
    contenedor = tk.Frame(ventana, bg=COLORES["fondo"])
    contenedor.pack(fill="both", expand=True)

    # ── 5. Los 7 botones del menú ──
    # Cada botón llama a abrir_modulo con su módulo y función.
    # La función estándar que cada módulo debe tener se llama
    # 'abrir_ventana(ventana_padre)'. Coordina esto con tus
    # compañeros para que todos usen el mismo nombre.

    crear_boton(contenedor, 1, "Ver Menú / Carta",
                lambda: abrir_modulo("productos", "ver_menu", ventana))

    crear_boton(contenedor, 2, "Tomar Pedido",
                lambda: abrir_modulo("pedidos", "tomar_pedido", ventana))

    crear_boton(contenedor, 3, "Calcular Total / Factura",
                lambda: abrir_modulo("pedidos", "calcular_total", ventana))

    crear_boton(contenedor, 4, "Registrar Cliente",
                lambda: abrir_modulo("clientes", "registrar_cliente", ventana))

    crear_boton(contenedor, 5, "Historial de Pedidos",
                lambda: abrir_modulo("pedidos", "historial", ventana))

    crear_boton(contenedor, 6, "Control de Caja",
                lambda: abrir_modulo("caja", "control_caja", ventana))

    crear_boton(contenedor, 7, "Administrar Productos",
                lambda: abrir_modulo("productos", "administrar", ventana))

    # ── 6. Botón de salir (color naranja/acento, separado) ──
    boton_salir = tk.Button(
        contenedor,
        text="  0.  Salir",
        font=FUENTE_BOTON,
        bg=COLORES["acento"],
        fg=COLORES["blanco"],
        activebackground=COLORES["error"],
        activeforeground=COLORES["blanco"],
        relief="flat",
        anchor="w",
        padx=20,
        pady=12,
        cursor="hand2",
        command=lambda: salir(ventana),
    )
    boton_salir.pack(fill="x", pady=(15, 5), padx=40)

    # ── 7. Pie de página ──
    pie = tk.Label(
        ventana,
        text="Café Nova © 2026  ·  Proyecto Python",
        font=("Arial", 9),
        bg=COLORES["fondo"],
        fg=COLORES["texto"],
    )
    pie.pack(side="bottom", pady=8)

    return ventana


# ════════════════════════════════════════════════════════════
#  PUNTO DE ENTRADA DEL PROGRAMA
# ════════════════════════════════════════════════════════════
# Esto es lo PRIMERO que se ejecuta cuando corres el programa
# con "python main.py". Sigue el orden del diagrama de flujo:
#   1. Crear carpeta y archivos de datos
#   2. Lanzar la ventana principal
#   3. Esperar a que el usuario use los botones
#   4. Al cerrar, el programa termina (los datos ya están guardados)

def main():
    """
    Función principal. Arranca todo el sistema en orden.
    """
    # Paso 1: asegurar que existan la carpeta datos/ y los .json
    crear_carpeta_datos()

    # Paso 2: construir y mostrar la ventana principal
    ventana = construir_ventana_principal()

    # Paso 3: mantener la ventana abierta escuchando clics
    #         (esto se queda corriendo hasta que el usuario sale)
    ventana.mainloop()


# Solo arranca si ejecutas este archivo directamente
if __name__ == "__main__":
    main()
