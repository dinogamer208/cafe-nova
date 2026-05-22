import tkinter as tk 

from tkinter import messagebox

# ── Importamos las funciones base que hizo el Estudiante 2 ──
# (todo esto ya está listo en utils.py)
from utils import (
    crear_carpeta_datos,
    COLORES,
    FUENTE_NORMAL,
    FUENTE_TITULO,
    FUENTE_BOTON,
)


modulos = {
    "productos": None,
    "pedidos": None,
    "clientes": None,
    "caja": None,
}

try:
    import productos
    modulos["productos"] = productos
except ImportError:
    pass

try:
    import pedidos
    modulos["pedidos"] = pedidos
except ImportError:
    pass

try:
    import clientes
    modulos["clientes"] = clientes
except ImportError:
    pass

try:
    import caja
    modulos["caja"] = caja
except ImportError:
    pass

def abrir_modulo(nombre_modulo, nombre_funcion, ventana_padre):

    modulo = modulo.get(nombre_modulo)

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
        funcion(ventana_padre)
    except Exception as e:
        # Si el módulo del compañero tiene un error interno,
        # lo mostramos sin tumbar todo el programa.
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
        text=f"  {numero}. {texto}",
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
    # EL botón ocupa todo el ancho disponible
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

    # --1. Crear la ventana --
    ventana = tk.Tk()
    ventana.title("Café Nova - Sistema de Gestión")
    ventana.geometry("1920x1080") # Ancho x Alto
    ventana.resizable(False, False) # No se puede redimensionar
    ventana.config(bg=COLORES["fondo"])

        # ── 2. Barra de encabezado (azul oscuro) ──
    encabezado = tk.Frame(ventana, bg=COLORES["primario"], height=100)
    encabezado.pack(fill="x")
    encabezado.pack_propagate(False) # Mantiene la altura fija

    # Logo / Nombre del restaurante
    titulo = tk.Label(
        encabezado,
        text="Café Nova",
        font=("Arial", 22, "bold"),
        bg=COLORES["primario"],
        fg=COLORES["blanco"],
    )
    titulo.pack(pady=(22, 0))

    subtitulo = tk.Label(
        encabezado,
        text="Sistema de Gestión",
        font=FUENTE_NORMAL,
        fg=COLORES["blanco"],
    )

    # ---3. Texto guia ---
    guia = tk.Label(
        ventana,
        text="Selecciona una opción:",
        font=FUENTE_TITULO,
        bg=COLORES["fondo"],
        fg=COLORES["texto"],
    )
    guia.pack(pady=(20, 10))

    # ---4. Contenedor de los botones ---
    contenedor = tk.Frame(ventana, bg=COLORES["fondo"])
    contenedor.pack(fill="both", expand=True)

    # ── 5. Los 7 botones del menú ──
    # Cada botón llama a abrir_modulo con su módulo y función.
    # La función estándar que cada módulo debe tener se llama
    # 'abrir_ventana(ventana_padre)'. Coordina esto con tus
    # compañeros para que todos usen el mismo nombre.

    crear_boton(contenedor, 1, "Ver Menú / Carta",
                lambda: abrir_modulo("Productos", "ver_menu", ventana))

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

def main():

# Paso 1: asegurar que existan la carpeta datos7 y los .json
    crear_carpeta_datos()

# Paso 2: Construir y mostrar la ventana principal
    ventana = construir_ventana_principal()

    # Paso 3: mantener la ventana abierta escuchando clics
    #         (esto se queda corriendo hasta que el usuario sale)
    ventana.mainloop()

# Solo arranca si ejecutas este archivo directamente (no al importarlo)
if __name__ == "__main__":
    main()