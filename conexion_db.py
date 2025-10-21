#!/usr/bin/env python
# -*- coding: utf-8 -*-

"""
Módulo de conexión a la base de datos SQLite.
Proporciona funciones para establecer y gestionar la conexión con la base de datos.
"""

import sqlite3
from sqlite3 import Error

def obtener_conexion_db():
    """
    Establece y retorna una conexión con la base de datos SQLite.
    
    Returns:
        sqlite3.Connection: Objeto de conexión a la base de datos.
        
    Raises:
        Error: Si ocurre un error al conectar con la base de datos.
    """
    try:
        # Crear conexión con row_factory para obtener resultados como diccionarios
        conexion = sqlite3.connect('registro_entradas.db')
        conexion.row_factory = sqlite3.Row
        return conexion
    except Error as e:
        print(f"Error al conectar a la base de datos: {str(e)}")
        raise