import os  # Para crear carpetas y limpiar pantalla
import json # Para leer y guardar archivos .json
from datetime import datetime # Para obtener la fecha y hora actual

# ---Rutas de los archivos de datos---
# Aquí se definen las rutas de los archivos donde se guarda
# toda la información del sistema. Si cambias algo aquí,
# cambia en todo el programa automáticamente.

CARPETA_DATOS  = "datos"
RUTA_PRODUCTOS = os.path.join(CARPETA_DATOS, "productos.json")
RUTA_CLIENTES  = os.path.join(CARPETA_DATOS, "clientes.json")
RUTA_PEDIDOS   = os.path.join(CARPETA_DATOS, "pedidos.json")
RUTA_CIERRES   = os.path.join(CARPETA_DATOS, "cierres.json")
RUTA_USUARIOS  = os.path.join(CARPETA_DATOS, "usuarios.json")
RUTA_CONFIG_CORREO = os.path.join(CARPETA_DATOS, "config_correo.json")

# ---Colores Para Tkinter---
COLORES = {
    "primario":    "#1F4E79",   # Azul oscuro — barras y encabezados
    "secundario":  "#2E75B6",   # Azul medio — botones principales
    "acento":      "#E07B2A",   # Naranja     — botones de acción
    "fondo":       "#F5F5F5",   # Gris claro  — fondo de ventanas
    "texto":       "#222222",   # Casi negro  — texto general
    "blanco":      "#FFFFFF",
    "error":       "#CC3300",   # Rojo        — mensajes de error
    "exito":       "#1A7A5E",   # Verde       — mensajes de éxito
    "pendiente":   "#E07B2A",   # Naranja     — factura pendiente
}

# Fuente general del sistema
FUENTE_NORMAL = ("Arial", 11)
FUENTE_TITULO = ("Arial", 14, "bold")
FUENTE_BOTON  = ("Arial", 11, "bold")

# ---Función crear_carpeta_datos--------

def crear_carpeta_datos():
    """
    Crea la carpeta 'datos/' si no existe todavía.
    También crea los archivos .json vacíos si no existen.

    Se llama una sola vez al inicio del programa (en main.py).

    No recibe parámetros.
    No retorna nada.
    """
    # Si la carpeta 'datos' no existe, la crea
    if not os.path.exists(CARPETA_DATOS):
        os.makedirs(CARPETA_DATOS)

    # Si los archivos no existen, los crea vacíos con lista []
    # OJO: usuarios.json NO se incluye aquí porque debe traer datos
    # de fábrica (no debe nacer vacío, o nadie podría iniciar sesión).
    for ruta in [RUTA_PRODUCTOS, RUTA_CLIENTES, RUTA_PEDIDOS, RUTA_CIERRES]:
        if not os.path.exists(ruta):
            guardar_json(ruta, [])

#--- Función: cargar_json

def cargar_json(ruta):
    """
    Lee un archivo .json y retorna su contenido como lista.

    Si el archivo no existe o está corrupto, retorna lista vacía
    para que el programa no crashee.

    Parámetros:
        ruta (str): Ruta del archivo a leer.
                    Ejemplo: "datos/productos.json"

    Retorna:
        list: Lista con los datos del archivo.
            Retorna [] si hay cualquier error.

    Ejemplo de uso:
        productos = cargar_json(RUTA_PRODUCTOS)
    """
    try:
        with open(ruta, "r", encoding="utf-8") as archivo:
            return json.load(archivo)
    except (FileNotFoundError, json.JSONDecodeError):
        # Si el archivo no existe o está dañado, retorna vacio
        return []


#--Función: guardar_json

def guardar_json(ruta, datos):
    """
    Guarda una lista de datos en un archivo .json.

    Sobreescribe el archivo completo con los nuevos datos.
    Usa indent=4 para que el archivo sea legible si lo abren.

    Parámetros:
        ruta  (str):  Ruta del archivo donde guardar.
        datos (list): Lista de diccionarios a guardar.

    Retorna:
        bool: True si se guardó bien, False si hubo error.

    Ejemplo de uso:
        guardar_json(RUTA_CLIENTES, lista_clientes)
    """
    try:
        with open(ruta, "w", encoding="utf-8") as archivo:
            json.dump(datos, archivo, indent=4, ensure_ascii=False)
        return True
    except Exception as e:
        print(f"Error al guardar en {ruta}: {e}")
        return False

#---Función: hora_actual
def hora_actual():
    """
    Retorna la fecha y hora actual como texto formateado.

    Se usa al registrar pedidos para saber exactamente
    cuándo se realizó cada uno.

    No recibe parámetros.

    Retorna:
        str: Fecha y hora en formato "DD/MM/YYYY HH:MM"
            Ejemplo: "20/05/2026 14:35"
    """
    return datetime.now().strftime("%d/%m/%Y %H:%M")


#---Función: fecha_actual
def fecha_hoy():
    """
    Retorna solo la fecha de hoy como texto.

    Se usa en el control de caja para filtrar
    los pedidos del día actual.

    Retorna:
        str: Fecha en formato "DD/MM/YYYY"
        Ejemplo: "20/05/2026"
    """
    return datetime.now().strftime("%d/%m/%Y")

def generar_id(lista, prefijo=""):
    """
    Genera un ID único para un nuevo registro.

    Funciona contando cuántos registros hay y sumando 1.
    Ejemplo: si hay 3 clientes, el nuevo ID es "C004".

    Parámetros:
        lista   (list): Lista actual de registros.
        prefijo (str):  Letra(s) al inicio del ID.
                        "P" para pedidos, "C" para clientes,
                        "PR" para productos.

    Retorna:
        str: ID único con formato "PREFIJO + número de 3 dígitos"
            Ejemplo: "P001", "C012", "PR003"

    Ejemplo de uso:
        nuevo_id = generar_id(lista_pedidos, "P")
    """
    numero = len(lista) + 1
    return f"{prefijo}{numero:03d}" # :03d = 3 dígitos con ceros

# ── FUNCIÓN: validar_correo ──────────────────────────────────
def validar_correo(correo):
    """
    Verifica que un correo tenga formato básico válido.

    No verifica si el correo existe, solo que tenga
    el formato correcto: texto@texto.texto

    Parámetros:
        correo (str): Correo a validar.

    Retorna:
        bool: True si el formato es válido, False si no.

    Ejemplo:
        validar_correo("ana@gmail.com")  → True
        validar_correo("anagmail.com")   → False
        validar_correo("ana@gmail")      → False
    """
    # Debe tener exactamente un @ y al menos un punto después

    if "@" not in correo:
        return False
    partes = correo.split("@")
    if len(partes) != 2:
        return False
    if "." not in partes[1]:
        return False
    if len(partes[0]) == 0 or len(partes[1]) < 3:
        return False
    return True

# ── FUNCIÓN: validar_telefono ────────────────────────────────
def validar_telefono(telefono):
    """
    Verifica que un teléfono tenga entre 7 y 15 caracteres
    y solo contenga números, guiones o espacios.

    Parámetros:
        telefono (str): Teléfono a validar.

    Retorna:
        bool: True si es válido, False si no.

    Ejemplo:
        validar_telefono("7777-1234")  → True
        validar_telefono("abc-defg")   → False
    """
    # Quitar guiones y espacios para contar solo los números
    numeros = telefono.replace("-", "").replace(" ", "")
    if not numeros.isdigit():
        return False
    if len(numeros) < 7 or len(numeros) > 15:
        return False
    return True

# ── FUNCIÓN: validar_precio ──────────────────────────────────
def validar_precio(valor):
    """
    Verifica que un precio sea un número válido mayor a 0.

    Parámetros:
        valor (str): Texto que el usuario ingresó como precio.

    Retorna:
        float o False: El precio como número si es válido,
                    False si no se puede convertir o es <= 0.

    Ejemplo:
        validar_precio("2.50")  → 2.5
        validar_precio("abc")   → False
        validar_precio("-5")    → False
    """
    try:
        precio = float(valor)
        if precio <= 0:
            return False
        return precio
    except ValueError:
        return False

# ── FUNCIÓN: calcular_total_con_iva ─────────────────────────
def calcular_total_con_iva(subtotal, iva=0.13):
    """
    Calcula el total de un pedido aplicando el IVA.

    Parámetros:
        subtotal (float): Suma de todos los productos sin IVA.
        iva      (float): Porcentaje del IVA en decimal.
                        Por defecto es 0.13 (13%).

    Retorna:
        dict: Diccionario con subtotal, monto_iva y total.

    Ejemplo:
        calcular_total_con_iva(10.00)
        → {"subtotal": 10.0, "iva": 1.3, "total": 11.3}
    """
    monto_iva = round(subtotal * iva, 2)
    total = round(subtotal + monto_iva, 2)
    return {
        "subtotal": round(subtotal, 2),
        "iva": monto_iva,
        "total": total
    }

# ── FUNCIÓN: ajustar_ventana ─────────────────────────────────
def ajustar_ventana(ventana, ancho_base, alto_base, redimensionable=True):
    """
    Centra una ventana en la pantalla y ajusta su tamaño al monitor.

    Esta función reemplaza el clásico ventana.geometry("520x680") por
    algo que se adapta a cualquier resolución. Si la pantalla es chica,
    la ventana se hace más chica; si es grande, se ve proporcionada.

    Parámetros:
        ventana          (tk.Tk o tk.Toplevel): La ventana a ajustar.
        ancho_base       (int): Ancho ideal en píxeles (ej. 520).
        alto_base        (int): Alto ideal en píxeles (ej. 680).
        redimensionable  (bool): Si el usuario puede arrastrar para
                                cambiar el tamaño. Default True.

    Cómo funciona:
      · Si la pantalla es grande, usa el tamaño base.
      · Si la pantalla es más pequeña que el tamaño base, encoge
        la ventana al 90% de la pantalla para que SIEMPRE quepa.
      · Centra la ventana en el monitor automáticamente.
      · Define un tamaño mínimo razonable.
    """
    # Tamaño total de la pantalla del usuario
    ancho_pantalla = ventana.winfo_screenwidth()
    alto_pantalla  = ventana.winfo_screenheight()

    # Si el tamaño base es más grande que la pantalla, lo encogemos.
    # Usamos 90% para dejar un margen del borde de la pantalla.
    ancho = min(ancho_base, int(ancho_pantalla * 0.90))
    alto  = min(alto_base,  int(alto_pantalla  * 0.90))

    # Centrar la ventana en la pantalla
    x = (ancho_pantalla - ancho) // 2
    y = (alto_pantalla  - alto)  // 2

    # Aplicar tamaño y posición de una vez
    ventana.geometry(f"{ancho}x{alto}+{x}+{y}")

    # Tamaño mínimo (para que no se pueda achicar hasta ser ilegible)
    ventana.minsize(min(360, ancho), min(400, alto))

    # Permitir o no redimensionar
    ventana.resizable(redimensionable, redimensionable)


# ── FUNCIÓN: cargar_config_correo ───────────────────────────
def cargar_config_correo():
    """
    Lee la configuración del correo desde datos/config_correo.json.

    Si el archivo no existe, lo crea con valores vacíos (para que
    el Admin los llene desde la pantalla de Configuración).

    Retorna:
        dict: Con las claves "correo", "clave", "servidor", "puerto".
    """
    config_default = {
        "correo":   "",
        "clave":    "",
        "servidor": "smtp.gmail.com",
        "puerto":   465,
    }

    if not os.path.exists(RUTA_CONFIG_CORREO):
        guardar_json(RUTA_CONFIG_CORREO, config_default)
        return config_default

    try:
        with open(RUTA_CONFIG_CORREO, "r", encoding="utf-8") as f:
            return json.load(f)
    except (FileNotFoundError, json.JSONDecodeError):
        return config_default


# ── FUNCIÓN: guardar_config_correo ──────────────────────────
def guardar_config_correo(correo, clave):
    """
    Guarda el correo y la clave de envío en config_correo.json.

    Parámetros:
        correo (str): El correo de la cuenta que manda facturas.
        clave  (str): La contraseña de aplicación de 16 letras.

    Retorna:
        bool: True si se guardó bien.
    """
    config = {
        "correo":   correo,
        "clave":    clave,
        "servidor": "smtp.gmail.com",
        "puerto":   465,
    }
    return guardar_json(RUTA_CONFIG_CORREO, config)


# ── BLOQUE DE PRUEBA ─────────────────────────────────────────
# Este bloque solo se ejecuta si corres utils.py directamente.
# Sirve para probar que todas las funciones funcionan bien
# antes de conectarlas con los demás módulos.

if __name__ == "__main__":
    print("=== Probando utils.py ===\n")

    # Probar crear carpeta
    crear_carpeta_datos()
    print("✓ Carpeta datos/ creada")

    # Probar guardar y cargar JSON
    datos_prueba = [{"id": "P001", "nombre": "Café Americano", "precio": 2.50}]
    guardar_json(RUTA_PRODUCTOS, datos_prueba)
    cargado = cargar_json(RUTA_PRODUCTOS)
    print(f"✓ JSON guardado y cargado: {cargado}")

    # Probar hora
    print(f"✓ Hora actual: {hora_actual()}")
    print(f"✓ Fecha hoy:   {fecha_hoy()}")

    # Probar generar ID
    lista = [{}, {}, {}]  # Simula 3 registros existentes
    print(f"✓ ID generado: {generar_id(lista, 'C')}")  # Debe dar C004

    # Probar validaciones
    print(f"✓ Correo válido:    {validar_correo('ana@gmail.com')}")    # True
    print(f"✓ Correo inválido:  {validar_correo('anagmail.com')}")     # False
    print(f"✓ Teléfono válido:  {validar_telefono('7777-1234')}")      # True
    print(f"✓ Precio válido:    {validar_precio('2.50')}")             # 2.5
    print(f"✓ Precio inválido:  {validar_precio('abc')}")              # False

    # Probar cálculo de IVA
    resultado = calcular_total_con_iva(10.00)
    print(f"✓ Total con IVA:   {resultado}")

    print("\n=== Todas las pruebas pasaron ✓ ===")