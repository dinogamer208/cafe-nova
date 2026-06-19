-- ============================================================
--  schema.sql — Esquema de la base de datos de Café Nova
-- ============================================================
--  Este archivo define TODAS las tablas del sistema.
--  Se ejecuta una sola vez para crear la base de datos.
--
--  Convenciones:
--    · Las claves primarias se llaman "id" y son AUTOINCREMENT.
--    · Las fechas se guardan como TEXT en formato ISO.
--    · Los booleanos se guardan como INTEGER (0 o 1) porque
--      SQLite no tiene tipo BOOLEAN nativo.
-- ============================================================

-- Activamos las claves foráneas (en SQLite están apagadas
-- por defecto por razones históricas).
PRAGMA foreign_keys = ON;


-- ── Tabla: usuarios ─────────────────────────────────────────
-- Los usuarios del sistema con sus roles y contraseñas hasheadas.
-- El Cliente tiene clave_hash vacía porque entra sin contraseña.
CREATE TABLE IF NOT EXISTS usuarios (
    id          INTEGER PRIMARY KEY AUTOINCREMENT,
    usuario     TEXT    NOT NULL UNIQUE,
    clave_hash  TEXT    NOT NULL,
    rol         TEXT    NOT NULL,
    creado_en   TEXT    DEFAULT CURRENT_TIMESTAMP
);


-- ── Tabla: productos ────────────────────────────────────────
-- Catálogo de productos de la cafetería.
-- precio >= 0 lo valida la DB (no se puede guardar negativo).
CREATE TABLE IF NOT EXISTS productos (
    id          INTEGER PRIMARY KEY AUTOINCREMENT,
    nombre      TEXT    NOT NULL,
    precio      REAL    NOT NULL CHECK (precio >= 0),
    categoria   TEXT,
    disponible  INTEGER DEFAULT 1,
    creado_en   TEXT    DEFAULT CURRENT_TIMESTAMP
);


-- ── Tabla: clientes ─────────────────────────────────────────
-- Clientes registrados. El correo es UNIQUE para evitar
-- duplicados (antes esto se validaba a mano en clientes.py).
CREATE TABLE IF NOT EXISTS clientes (
    id              INTEGER PRIMARY KEY AUTOINCREMENT,
    nombre          TEXT    NOT NULL,
    correo          TEXT    UNIQUE,
    telefono        TEXT,
    fecha_registro  TEXT    DEFAULT CURRENT_DATE
);


-- ── Tabla: mesas ────────────────────────────────────────────
-- Mesas del establecimiento. "numero" es el visible al usuario,
-- "id" es el interno de la DB.
CREATE TABLE IF NOT EXISTS mesas (
    id          INTEGER PRIMARY KEY AUTOINCREMENT,
    numero      INTEGER NOT NULL UNIQUE,
    capacidad   INTEGER DEFAULT 4,
    ocupada     INTEGER DEFAULT 0
);


-- ── Tabla: pedidos ──────────────────────────────────────────
-- Cabecera del pedido. Los productos que tiene están en
-- pedidos_items (relación 1 a muchos).
-- Las claves foráneas garantizan que cliente_id y mesa_id
-- existan en sus tablas — la DB no permite valores inconsistentes.
CREATE TABLE IF NOT EXISTS pedidos (
    id             INTEGER PRIMARY KEY AUTOINCREMENT,
    cliente_id     INTEGER,
    mesa_id        INTEGER,
    fecha          TEXT    DEFAULT CURRENT_TIMESTAMP,
    estado         TEXT    DEFAULT 'pendiente',
    subtotal       REAL    NOT NULL,
    iva            REAL    NOT NULL,
    total          REAL    NOT NULL,
    aplica_iva     INTEGER DEFAULT 1,
    correo_enviado INTEGER DEFAULT 0,
    FOREIGN KEY (cliente_id) REFERENCES clientes(id),
    FOREIGN KEY (mesa_id)    REFERENCES mesas(id)
);


-- ── Tabla: pedidos_items ────────────────────────────────────
-- Líneas del pedido. Cada pedido tiene 1+ items.
-- Guardamos nombre y precio_unitario en la línea (no solo
-- producto_id) para "congelar" el precio al momento del pedido.
-- Si mañana sube el precio del café, las facturas viejas
-- siguen mostrando el precio que tenía cuando se vendió.
-- ON DELETE CASCADE: si se borra el pedido, los items se borran solos.
CREATE TABLE IF NOT EXISTS pedidos_items (
    id              INTEGER PRIMARY KEY AUTOINCREMENT,
    pedido_id       INTEGER NOT NULL,
    producto_id     INTEGER NOT NULL,
    nombre          TEXT    NOT NULL,
    precio_unitario REAL    NOT NULL,
    cantidad        INTEGER NOT NULL CHECK (cantidad > 0),
    subtotal_item   REAL    NOT NULL,
    FOREIGN KEY (pedido_id)   REFERENCES pedidos(id) ON DELETE CASCADE,
    FOREIGN KEY (producto_id) REFERENCES productos(id)
);


-- ── Tabla: cierres ──────────────────────────────────────────
-- Cierres de caja por día. La fecha es UNIQUE — la DB no
-- permite cerrar dos veces el mismo día.
CREATE TABLE IF NOT EXISTS cierres (
    id            INTEGER PRIMARY KEY AUTOINCREMENT,
    fecha         TEXT    NOT NULL UNIQUE,
    hora_cierre   TEXT    DEFAULT CURRENT_TIMESTAMP,
    num_pedidos   INTEGER NOT NULL,
    total_ventas  REAL    NOT NULL
);


-- ── Tabla: config_correo ────────────────────────────────────
-- Configuración del envío de correo. CHECK (id = 1) garantiza
-- que solo exista una fila — no tiene sentido tener varias
-- configuraciones de correo.
CREATE TABLE IF NOT EXISTS config_correo (
    id        INTEGER PRIMARY KEY CHECK (id = 1),
    correo    TEXT    DEFAULT '',
    clave     TEXT    DEFAULT '',
    servidor  TEXT    DEFAULT 'smtp.gmail.com',
    puerto    INTEGER DEFAULT 465
);


-- ── Índices para mejorar el rendimiento de búsquedas ────────
-- Cuando la cafetería tenga miles de pedidos, estos índices
-- harán las búsquedas mucho más rápidas.
CREATE INDEX IF NOT EXISTS idx_pedidos_fecha    ON pedidos(fecha);
CREATE INDEX IF NOT EXISTS idx_pedidos_cliente  ON pedidos(cliente_id);
CREATE INDEX IF NOT EXISTS idx_clientes_correo  ON clientes(correo);
CREATE INDEX IF NOT EXISTS idx_items_pedido     ON pedidos_items(pedido_id);


-- ── Datos iniciales (los 4 usuarios del sistema) ────────────
-- Insertamos los usuarios por defecto. Las claves se guardan
-- vacías aquí; el script Python crear_db.py las hashea y rellena.
-- (No podemos hashear en SQL puro, hay que pasar por Python.)