#!/usr/bin/env python
# -*- coding: utf-8 -*-

"""
Módulo para la conexión y configuración de la base de datos SQLite.
"""

import sqlite3
import os

# Nombre del archivo de la base de datos
DB_NAME = "pescaderia.db"
# Ruta completa al archivo de la base de datos en el mismo directorio que este script
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DB_PATH = os.path.join(BASE_DIR, DB_NAME)

def crear_tablas(conn):
    """
    Crea todas las tablas necesarias en la base de datos si no existen.
    Usa 'CREATE TABLE IF NOT EXISTS' para evitar errores si ya existen.
    """
    cursor = conn.cursor()

    # Tablas de catálogo simples (frescura, método, arte, etc.)
    tablas_catalogo = {
        "tabla_frescura": ("id_frescura", "nombre_frescura"),
        "tabla_metodo": ("id_metodo", "nombre_metodo"),
        "tabla_arte": ("id_arte", "nombre_arte"),
        "tabla_procedencia": ("id_procedencia", "nombre_procedencia"),
        "tabla_subzona": ("id_subzona", "nombre_subzona"),
        "tabla_expedidor": ("id_expedidor", "nombre_expedidor"),
        "tabla_presentacion": ("id_presentacion", "nombre_presentacion"),
    }

    for nombre_tabla, (id_col, nombre_col) in tablas_catalogo.items():
        cursor.execute(f"""
            CREATE TABLE IF NOT EXISTS {nombre_tabla} (
                {id_col} INTEGER PRIMARY KEY AUTOINCREMENT,
                {nombre_col} TEXT NOT NULL UNIQUE
            )
        """)

    # Tabla de Especies
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS tabla_especies (
            id_especie INTEGER PRIMARY KEY AUTOINCREMENT,
            codigo_especie TEXT NOT NULL UNIQUE,
            nombre_especie TEXT NOT NULL,
            nombre_cientifico TEXT
        )
    """)

    # Tabla de Proveedores
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS tabla_proveedor (
            id_proveedor INTEGER PRIMARY KEY AUTOINCREMENT,
            codigo_proveedor TEXT NOT NULL UNIQUE,
            nombre_proveedor TEXT NOT NULL,
            nif_proveedor TEXT,
            nrs_proveedor TEXT
        )
    """)

    # Tabla principal de Registros con claves foráneas
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS tabla_registro (
            id_registro INTEGER PRIMARY KEY AUTOINCREMENT,
            fecha TEXT, factura TEXT, proveedor_codigo TEXT, especie_codigo TEXT,
            cantidad REAL, precio REAL, impuesto REAL, costo REAL, margen REAL,
            beneficio REAL, pvp REAL, registro_frescura INTEGER, registro_metodo INTEGER,
            registro_arte INTEGER, registro_procedencia INTEGER, registro_subzona INTEGER,
            registro_expedidor INTEGER, registro_presentacion INTEGER, lote_interno TEXT,
            lote_externo TEXT, nota_interna TEXT, nota_externa TEXT,
            FOREIGN KEY (proveedor_codigo) REFERENCES tabla_proveedor(codigo_proveedor) ON DELETE SET NULL,
            FOREIGN KEY (especie_codigo) REFERENCES tabla_especies(codigo_especie) ON DELETE SET NULL,
            FOREIGN KEY (registro_frescura) REFERENCES tabla_frescura(id_frescura) ON DELETE SET NULL,
            FOREIGN KEY (registro_metodo) REFERENCES tabla_metodo(id_metodo) ON DELETE SET NULL,
            FOREIGN KEY (registro_arte) REFERENCES tabla_arte(id_arte) ON DELETE SET NULL,
            FOREIGN KEY (registro_procedencia) REFERENCES tabla_procedencia(id_procedencia) ON DELETE SET NULL,
            FOREIGN KEY (registro_subzona) REFERENCES tabla_subzona(id_subzona) ON DELETE SET NULL,
            FOREIGN KEY (registro_expedidor) REFERENCES tabla_expedidor(id_expedidor) ON DELETE SET NULL,
            FOREIGN KEY (registro_presentacion) REFERENCES tabla_presentacion(id_presentacion) ON DELETE SET NULL
        )
    """)

    conn.commit()

def obtener_conexion_db():
    """
    Establece la conexión con la base de datos SQLite y crea las tablas si no existen.
    """
    try:
        conn = sqlite3.connect(DB_PATH)
        conn.execute("PRAGMA foreign_keys = ON") # Habilitar soporte para claves foráneas
        conn.row_factory = sqlite3.Row # Para poder acceder a las columnas por su nombre
        crear_tablas(conn) # Crea las tablas si es la primera vez que se conecta
        return conn
    except sqlite3.Error as e:
        print(f"Error al conectar con la base de datos: {e}")
        return None