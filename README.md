# ☕ Café Nova — Sistema de Gestión

Sistema de escritorio en **Python + tkinter** para una cafetería.
Permite ver el menú, tomar pedidos, registrar clientes, generar facturas,
enviarlas por correo y llevar el control de caja del día.

> Proyecto de equipo — 6 integrantes · Python 2026

---

## 🚀 Cómo correr el programa

1. Tener Python 3 instalado.
2. Descargar o clonar este repositorio.
3. Abrir una terminal **en la carpeta raíz del proyecto** (donde está `main.py`).
4. Ejecutar:

```bash
python main.py
```

> ⚠️ **IMPORTANTE:** ejecuta el programa SIEMPRE desde la carpeta raíz
> (`cafe-nova`), NO desde adentro de `Script/`. Si lo corres desde otra
> carpeta, va a fallar con un error de importación.

> No hay que instalar nada extra. Todas las librerías
> (`tkinter`, `json`, `os`, `datetime`, `smtplib`) vienen con Python.

---

## 📂 Estructura del proyecto

```
cafe-nova/
├── main.py          ← archivo principal (en la raíz)
├── README.md
├── GUIA_GITHUB.docx
├── .gitignore
├── datos/           ← se crea sola al correr el programa
└── Script/          ← aquí van TODOS los módulos
    ├── __init__.py  ← NO borrar (permite importar desde Script/)
    ├── utils.py
    ├── productos.py
    ├── pedidos.py
    ├── clientes.py
    └── caja.py
```

| Archivo | Para qué sirve | Responsable |
| --- | --- | --- |
| `main.py`            | Ventana principal con los 7 botones. Conecta todos los módulos. | Estudiante 2 |
| `Script/utils.py`    | Funciones base que todos usan (JSON, fecha, validaciones, colores). | Estudiante 2 |
| `Script/productos.py`| Ver menú/carta, agregar, editar y eliminar productos. | Estudiante 3 |
| `Script/pedidos.py`  | Tomar pedido, calcular total con IVA, factura e historial. | Estudiante 3 |
| `Script/clientes.py` | Registrar y buscar clientes. Envío de correo con `smtplib`. | Estudiante 4 |
| `Script/caja.py`     | Ingresos del día, total acumulado y cierre de caja. | Estudiante 4 |
| `datos/`             | Carpeta donde se guardan los `.json`. **Se crea sola.** | — |

---

## 🔌 Cómo importar entre archivos

Como los módulos viven dentro de `Script/`, las importaciones llevan el
prefijo `Script.`:

```python
# Dentro de cualquier módulo, para usar funciones de utils.py:
from Script.utils import cargar_json, guardar_json, COLORES
```

El archivo `Script/__init__.py` (vacío) es lo que hace que esto funcione.
**No lo borres.**

---

## ⚠️ REGLA DE ORO — Nombres de las funciones

`main.py` ya está hecho y llama a cada módulo con un **nombre de función fijo**.
Para que tu botón funcione, tu módulo **debe tener una función con ese
nombre exacto**, y esa función **debe recibir la ventana principal**
como parámetro.

| Botón | Archivo | Función que TÚ debes crear |
| --- | --- | --- |
| 1. Ver Menú | `Script/productos.py` | `ver_menu(ventana)` |
| 2. Tomar Pedido | `Script/pedidos.py` | `tomar_pedido(ventana)` |
| 3. Calcular Total | `Script/pedidos.py` | `calcular_total(ventana)` |
| 4. Registrar Cliente | `Script/clientes.py` | `registrar_cliente(ventana)` |
| 5. Historial | `Script/pedidos.py` | `historial(ventana)` |
| 6. Control de Caja | `Script/caja.py` | `control_caja(ventana)` |
| 7. Administrar Productos | `Script/productos.py` | `administrar(ventana)` |

**Ejemplo mínimo** de cómo debe verse tu función:

```python
import tkinter as tk

def ver_menu(ventana_padre):
    """Abre la ventana del menú."""
    ventana = tk.Toplevel(ventana_padre)   # Ventana nueva encima de la principal
    ventana.title("Ver Menú")
    ventana.geometry("400x500")
    # ... aquí va tu código ...
```

> 💡 Mientras tu archivo no tenga la función, el botón muestra un aviso de
> "módulo en construcción". **No crashea el programa.** Apenas crees tu
> función con el nombre correcto, tu botón funciona solo.

---

## 🔄 Cómo trabajar en equipo (flujo básico)

Cada vez que vayas a trabajar:

```bash
git pull            # 1. Baja los últimos cambios del equipo
# ... trabajas en TU archivo dentro de Script/ ...
git add .           # 2. Marca tus cambios
git commit -m "Avance en productos.py"   # 3. Guarda con un mensaje
git push            # 4. Sube tus cambios a GitHub
```

**Reglas para no pelear con los archivos:**
- Cada quien trabaja **solo en su archivo**. No toques el de otro.
- Haz `git pull` **antes** de empezar a trabajar.
- Haz `git push` cuando termines, con un mensaje claro.

---

## ❌ Lo del correo (importante para Estudiante 4)

La contraseña del Gmail del equipo **NO se sube a GitHub**.
Guárdala en un archivo aparte (ej. `config_correo.py`) que ya está
en el `.gitignore`. Si la subes, queda pública para cualquiera.
