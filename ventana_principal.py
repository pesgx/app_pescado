#!/usr/bin/env python
# -*- coding: utf-8 -*-

"""
Módulo principal de la aplicación de gestión de registros de entrada.
Contiene la ventana principal con acceso a todos los módulos de gestión.
"""

import tkinter as tk
from tkinter import messagebox
from registro import VentanaRegistro

class VentanaPrincipal(tk.Tk):
    """
    Clase que representa la ventana principal de la aplicación.
    Hereda de tk.Tk para crear una ventana raíz.
    """
    
    def __init__(self):
        """Inicializa la ventana principal con todos sus componentes."""
        super().__init__()

        # Configuración básica de la ventana
        self.title("Gestión de Registros de Entrada")
        self.geometry("1280x720") # Aumentamos el tamaño para el nuevo formulario
        self.configure(bg="#f0f0f0")
        self.resizable(True, True)

        # Crear la barra de menú
        self._crear_menu()

        # Frame principal para el formulario de registro
        # La clase VentanaRegistro ya es un Frame, la instanciamos directamente
        registro_frame = VentanaRegistro(self, bg="#f0f0f0")
        registro_frame.pack(expand=True, fill='both', padx=10, pady=10)

    def _crear_menu(self):
        """Crea la barra de menú superior con acceso a los módulos de gestión."""
        self.menu_bar = tk.Menu(self)
        self.config(menu=self.menu_bar)

        # Menú de Gestión
        menu_gestion = tk.Menu(self.menu_bar, tearoff=0)
        self.menu_bar.add_cascade(label="Gestión", menu=menu_gestion)

        # Opciones del menú de Gestión
        menu_gestion.add_command(label="Especies", command=self.abrir_especies)
        menu_gestion.add_command(label="Proveedores", command=self.abrir_proveedores)
        menu_gestion.add_separator()
        menu_gestion.add_command(label="Categorías de Frescura", command=self.abrir_frescura)
        menu_gestion.add_command(label="Métodos de Producción", command=self.abrir_metodos)
        menu_gestion.add_command(label="Artes de Pesca", command=self.abrir_artes)
        menu_gestion.add_command(label="Procedencias", command=self.abrir_procedencia)
        menu_gestion.add_command(label="Subzonas", command=self.abrir_subzonas)
        menu_gestion.add_command(label="Expedidores", command=self.abrir_expedidores)
        menu_gestion.add_command(label="Presentaciones", command=self.abrir_presentacion)
        menu_gestion.add_separator()
        menu_gestion.add_command(label="Salir", command=self.quit)

    # --- Métodos para abrir las diferentes ventanas de gestión ---

    def _abrir_ventana_crud(self, clase_crud):
        """Método genérico para abrir una ventana CRUD."""
        try:
            ventana = clase_crud(self)
            ventana.grab_set() # Modal
        except Exception as e:
            messagebox.showerror("Error", f"No se pudo abrir el módulo: {e}")

    def abrir_especies(self):
        from crud_especies import CrudEspecies
        self._abrir_ventana_crud(CrudEspecies)

    def abrir_proveedores(self):
        from crud_proveedores import CrudProveedores
        self._abrir_ventana_crud(CrudProveedores)

    def abrir_frescura(self):
        from crud_frescura import CrudFrescura
        self._abrir_ventana_crud(CrudFrescura)

    def abrir_metodos(self):
        from crud_metodos import CrudMetodos
        self._abrir_ventana_crud(CrudMetodos)

    def abrir_artes(self):
        from crud_artes import CrudArtes
        self._abrir_ventana_crud(CrudArtes)

    def abrir_procedencia(self):
        from crud_procedencia import CrudProcedencia
        self._abrir_ventana_crud(CrudProcedencia)

    def abrir_subzonas(self):
        from crud_subzonas import CrudSubzonas
        self._abrir_ventana_crud(CrudSubzonas)

    def abrir_expedidores(self):
        from crud_expedidores import CrudExpedidores
        self._abrir_ventana_crud(CrudExpedidores)

    def abrir_presentacion(self):
        from crud_presentacion import CrudPresentacion
        self._abrir_ventana_crud(CrudPresentacion)

if __name__ == "__main__":
    app = VentanaPrincipal()
    app.mainloop()