
import sqlite3
import os

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

DATABASE_DIR = os.path.join(BASE_DIR, "database")
DATABASE_PATH = os.path.join(DATABASE_DIR, "stocksmart.db")


# CONEXION CON SQLITE
def get_db_connection():

    connection = sqlite3.connect(DATABASE_PATH)
    connection.row_factory = sqlite3.Row
    connection.execute("PRAGMA foreign_keys = ON")

    return connection


# CREAR LAS TABLAS
def init_db():

    os.makedirs(DATABASE_DIR, exist_ok=True)

    connection = get_db_connection()

    # Tabla original de productos
    connection.execute("""
        CREATE TABLE IF NOT EXISTS productos (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            nombre TEXT NOT NULL,
            categoria TEXT NOT NULL,
            precio REAL NOT NULL,
            cantidad INTEGER NOT NULL DEFAULT 0,
            stock_minimo INTEGER NOT NULL DEFAULT 5,
            fecha_registro TEXT DEFAULT CURRENT_TIMESTAMP
        )
    """)

    # Nueva tabla de movimientos del inventario
    connection.execute("""
        CREATE TABLE IF NOT EXISTS movimientos (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            producto_id INTEGER NOT NULL,
            tipo TEXT NOT NULL
                CHECK(tipo IN ('Entrada', 'Salida')),
            cantidad INTEGER NOT NULL CHECK(cantidad > 0),
            stock_anterior INTEGER NOT NULL,
            stock_actual INTEGER NOT NULL,
            motivo TEXT,
            fecha TEXT DEFAULT
                (datetime('now', 'localtime')),
            FOREIGN KEY (producto_id) REFERENCES productos(id)
        )
    """)

    connection.commit()
    connection.close()


