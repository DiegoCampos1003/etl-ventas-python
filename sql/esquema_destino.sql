DROP TABLE IF EXISTS ventas_limpias;
CREATE TABLE ventas_limpias (
    id_venta  INTEGER PRIMARY KEY,
    fecha     TEXT    NOT NULL,            -- ISO AAAA-MM-DD
    cliente   TEXT    NOT NULL,
    email     TEXT    NOT NULL,
    producto  TEXT    NOT NULL,
    categoria TEXT    NOT NULL,
    cantidad  INTEGER NOT NULL CHECK (cantidad > 0),
    precio    REAL    NOT NULL CHECK (precio > 0),
    ciudad    TEXT    NOT NULL,
    total     REAL    NOT NULL
);
CREATE INDEX idx_ventas_fecha ON ventas_limpias(fecha);
