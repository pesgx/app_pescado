#!/usr/bin/env python
# -*- coding: utf-8 -*-

"""
Módulo de gestión de proveedores.
Proporciona una interfaz para administrar el catálogo de proveedores en la base de datos.
"""

import tkinter as tk
from tkinter import ttk, messagebox
from conexion_db import obtener_conexion_db

class CrudProveedores(tk.Toplevel):
    """
    Clase para la gestión de proveedores.
    Permite crear, leer, actualizar y eliminar registros de proveedores.
    """

    def __init__(self, master):
        """
        Inicializa la ventana de gestión de proveedores.
        
        Args:
            master: Ventana padre
        """
        super().__init__(master)

        # Variable para mantener el ID del proveedor seleccionado
        self.id_proveedor_seleccionado = None

        # Configuración de la ventana
        self.title("Gestión de Proveedores")
        self.geometry("1200x600")
        self.configure(bg="#f0f0f0")
        self.resizable(True, True)
        
        # Configurar peso de las columnas para redimensionado
        self.grid_columnconfigure(0, weight=1)
        self.grid_rowconfigure(0, weight=1)

        # Frame principal para organizar todo el contenido
        self.frame_principal = tk.Frame(self, bg="#f0f0f0")
        self.frame_principal.pack(expand=True, fill=tk.BOTH, padx=20, pady=20)

        # Frame para los campos de entrada
        self.frame_entrada = tk.Frame(self.frame_principal, bg="#f0f0f0")
        self.frame_entrada.pack(fill=tk.X, pady=(0, 20))

        # Configurar el peso de las columnas para que se expandan proporcionalmente
        self.frame_entrada.grid_columnconfigure(1, weight=1)
        self.frame_entrada.grid_columnconfigure(3, weight=1)
        self.frame_entrada.grid_columnconfigure(5, weight=1)
        self.frame_entrada.grid_columnconfigure(7, weight=1)

        # Campos de entrada con mejor espaciado
        # Código Proveedor
        tk.Label(self.frame_entrada, text="Código:", bg="#f0f0f0", font=('Arial', 10)).grid(row=0, column=0, padx=(0,5), pady=10, sticky='e')
        self.entry_codigo = tk.Entry(self.frame_entrada, width=15, font=('Arial', 10))
        self.entry_codigo.grid(row=0, column=1, padx=15, pady=10, sticky='ew')

        # Nombre
        tk.Label(self.frame_entrada, text="Nombre:", bg="#f0f0f0", font=('Arial', 10)).grid(row=0, column=2, padx=(15,5), pady=10, sticky='e')
        self.entry_nombre = tk.Entry(self.frame_entrada, width=30, font=('Arial', 10))
        self.entry_nombre.grid(row=0, column=3, padx=15, pady=10, sticky='ew')

        # NIF
        tk.Label(self.frame_entrada, text="NIF:", bg="#f0f0f0", font=('Arial', 10)).grid(row=0, column=4, padx=(15,5), pady=10, sticky='e')
        self.entry_nif = tk.Entry(self.frame_entrada, width=15, font=('Arial', 10))
        self.entry_nif.grid(row=0, column=5, padx=15, pady=10, sticky='ew')

        # NRS (Número de Registro Sanitario)
        tk.Label(self.frame_entrada, text="NRS:", bg="#f0f0f0", font=('Arial', 10)).grid(row=0, column=6, padx=(15,5), pady=10, sticky='e')
        self.entry_nrs = tk.Entry(self.frame_entrada, width=20, font=('Arial', 10))
        self.entry_nrs.grid(row=0, column=7, padx=15, pady=10, sticky='ew')

        # Frame para los botones
        self.frame_botones = tk.Frame(self.frame_principal, bg="#f0f0f0")
        self.frame_botones.pack(fill=tk.X, pady=(0, 20))

        # Estilo de botones
        estilo_boton = {
            'width': 15,
            'font': ('Arial', 10, 'bold'),
            'bg': '#3498db',
            'fg': 'white',
            'relief': 'raised',
            'cursor': 'hand2',
            'pady': 5
        }

        # Botones
        self.btn_guardar = tk.Button(self.frame_botones, text="Guardar", command=self.guardar, takefocus=1, **estilo_boton)
        self.btn_guardar.grid(row=0, column=0, padx=5)

        self.btn_actualizar = tk.Button(self.frame_botones, text="Actualizar", command=self.actualizar, state='disabled', takefocus=1, **estilo_boton)
        self.btn_actualizar.grid(row=0, column=1, padx=5)

        self.btn_eliminar = tk.Button(self.frame_botones, text="Eliminar", command=self.eliminar, state='disabled', takefocus=1, **estilo_boton)
        self.btn_eliminar.grid(row=0, column=2, padx=5)

        self.btn_limpiar = tk.Button(self.frame_botones, text="Limpiar", command=self.limpiar_campos, takefocus=1, **estilo_boton)
        self.btn_limpiar.grid(row=0, column=3, padx=5)

        # Centrar los botones
        self.frame_botones.grid_columnconfigure(4, weight=1)

        # Frame para el Treeview
        self.frame_treeview = tk.Frame(self.frame_principal, bg="#f0f0f0")
        self.frame_treeview.pack(fill=tk.BOTH, expand=True, pady=(0, 10))

        # Configurar el estilo del Treeview
        style = ttk.Style()
        style.configure("Treeview", 
                       font=('Arial', 9),
                       rowheight=25,
                       padding=2)
        
        style.configure("Treeview.Heading", 
                       font=('Arial', 9, 'bold'),
                       padding=5)

        style.map('Treeview',
                 background=[('selected', '#0078D7')],
                 foreground=[('selected', 'white')])

        # Crear Treeview
        self.tree = ttk.Treeview(
            self.frame_treeview,
            columns=("ID", "Código", "Nombre", "NIF", "NRS"),
            show="headings",
            selectmode="browse"
        )

        # Configurar las columnas
        self.tree.heading("ID", text="ID")
        self.tree.heading("Código", text="Código")
        self.tree.heading("Nombre", text="Nombre")
        self.tree.heading("NIF", text="NIF")
        self.tree.heading("NRS", text="NRS")

        self.tree.column("ID", width=50, minwidth=50)
        self.tree.column("Código", width=120, minwidth=100)
        self.tree.column("Nombre", width=300, minwidth=200)
        self.tree.column("NIF", width=100, minwidth=100)
        self.tree.column("NRS", width=150, minwidth=120)

        self.tree.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)

        # Scrollbar
        self.scrollbar = ttk.Scrollbar(self.frame_treeview, orient=tk.VERTICAL, command=self.tree.yview)
        self.scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        self.tree.configure(yscrollcommand=self.scrollbar.set)

        # Vincular eventos
        self.tree.bind("<<TreeviewSelect>>", self.item_seleccionado)
        self.entry_codigo.bind("<KeyRelease>", self.validar_campos)
        self.entry_nombre.bind("<KeyRelease>", self.validar_campos)

        # Cargar datos iniciales
        self.cargar_datos()

    def cargar_datos(self):
        """Carga los datos de proveedores desde la base de datos al Treeview."""
        # Limpiar treeview
        for item in self.tree.get_children():
            self.tree.delete(item)

        try:
            conn = obtener_conexion_db()
            cursor = conn.cursor()
            cursor.execute("""
                SELECT id_proveedor, codigo_proveedor, nombre_proveedor, nif_proveedor, nrs_proveedor 
                FROM tabla_proveedor
                ORDER BY codigo_proveedor
            """)
            rows = cursor.fetchall()

            for row in rows:
                self.tree.insert("", tk.END, values=(
                    row['id_proveedor'],
                    row['codigo_proveedor'],
                    row['nombre_proveedor'],
                    row['nif_proveedor'],
                    row['nrs_proveedor']
                ))

            conn.close()
        except Exception as e:
            messagebox.showerror("Error", f"Error al cargar los datos: {str(e)}", parent=self)

    def guardar(self):
        """Guarda un nuevo proveedor en la base de datos."""
        codigo = self.entry_codigo.get().strip()
        nombre = self.entry_nombre.get().strip()
        nif = self.entry_nif.get().strip()
        nrs = self.entry_nrs.get().strip()

        if not codigo or not nombre:
            messagebox.showerror("Error", "El código y el nombre son obligatorios", parent=self)
            return

        try:
            conn = obtener_conexion_db()
            cursor = conn.cursor()
            cursor.execute("""
                INSERT INTO tabla_proveedor (codigo_proveedor, nombre_proveedor, nif_proveedor, nrs_proveedor) 
                VALUES (?, ?, ?, ?)
            """, (codigo, nombre, nif, nrs))
            conn.commit()
            conn.close()

            self.limpiar_campos()
            self.cargar_datos()
            messagebox.showinfo("Éxito", "Proveedor guardado correctamente", parent=self)
        except Exception as e:
            messagebox.showerror("Error", f"Error al guardar el proveedor: {str(e)}", parent=self)

    def validar_campos(self, event=None):
        """Valida los campos y habilita/deshabilita botones según corresponda."""
        codigo = self.entry_codigo.get().strip()
        nombre = self.entry_nombre.get().strip()
        
        if self.id_proveedor_seleccionado and codigo and nombre:
            self.btn_actualizar.config(state='normal')
            self.btn_eliminar.config(state='normal')
        else:
            self.btn_actualizar.config(state='disabled')
            self.btn_eliminar.config(state='disabled')

    def actualizar(self):
        """Actualiza un proveedor existente en la base de datos."""
        if not self.id_proveedor_seleccionado:
            messagebox.showerror("Error", "Por favor, seleccione un proveedor para actualizar", parent=self)
            return

        codigo = self.entry_codigo.get().strip()
        nombre = self.entry_nombre.get().strip()
        nif = self.entry_nif.get().strip()
        nrs = self.entry_nrs.get().strip()

        if not codigo or not nombre:
            messagebox.showerror("Error", "El código y el nombre son obligatorios", parent=self)
            return

        try:
            conn = obtener_conexion_db()
            cursor = conn.cursor()
            
            # Verificar si el código ya existe en otro registro
            cursor.execute("""
                SELECT id_proveedor FROM tabla_proveedor 
                WHERE codigo_proveedor = ? AND id_proveedor != ?
            """, (codigo, self.id_proveedor_seleccionado))
            
            if cursor.fetchone():
                messagebox.showerror("Error", "Ya existe otro proveedor con ese código", parent=self)
                conn.close()
                return

            cursor.execute("""
                UPDATE tabla_proveedor 
                SET codigo_proveedor = ?, nombre_proveedor = ?, nif_proveedor = ?, nrs_proveedor = ? 
                WHERE id_proveedor = ?
            """, (codigo, nombre, nif, nrs, self.id_proveedor_seleccionado))
            
            conn.commit()
            conn.close()

            self.limpiar_campos()
            self.cargar_datos()
            messagebox.showinfo("Éxito", "Proveedor actualizado correctamente", parent=self)
        except Exception as e:
            messagebox.showerror("Error", f"Error al actualizar el proveedor: {str(e)}", parent=self)

    def eliminar(self):
        """Elimina un proveedor de la base de datos."""
        if not self.id_proveedor_seleccionado:
            messagebox.showerror("Error", "Por favor, seleccione un proveedor para eliminar", parent=self)
            return

        if messagebox.askyesno("Confirmar", "¿Está seguro de que desea eliminar este proveedor?", parent=self):
            try:
                conn = obtener_conexion_db()
                cursor = conn.cursor()
                
                # Verificar si el proveedor está siendo utilizado en registros
                cursor.execute("""
                    SELECT COUNT(*) as count FROM tabla_registro 
                    WHERE proveedor_codigo = (
                        SELECT codigo_proveedor FROM tabla_proveedor 
                        WHERE id_proveedor = ?
                    )
                """, (self.id_proveedor_seleccionado,))
                
                if cursor.fetchone()['count'] > 0:
                    messagebox.showerror(
                        "Error",
                        "No se puede eliminar el proveedor porque está siendo utilizado en registros existentes",
                        parent=self
                    )
                    conn.close()
                    return

                cursor.execute(
                    "DELETE FROM tabla_proveedor WHERE id_proveedor = ?",
                    (self.id_proveedor_seleccionado,)
                )
                conn.commit()
                conn.close()

                self.limpiar_campos()
                self.cargar_datos()
                messagebox.showinfo("Éxito", "Proveedor eliminado correctamente", parent=self)
            except Exception as e:
                messagebox.showerror("Error", f"Error al eliminar el proveedor: {str(e)}", parent=self)

    def item_seleccionado(self, event):
        """Maneja el evento de selección de un item en el Treeview."""
        selected_item = self.tree.selection()
        if selected_item:
            values = self.tree.item(selected_item)['values']
            
            self.id_proveedor_seleccionado = values[0]
            
            # Limpiar los campos sin afectar la selección
            self.entry_codigo.delete(0, tk.END)
            self.entry_nombre.delete(0, tk.END)
            self.entry_nif.delete(0, tk.END)
            self.entry_nrs.delete(0, tk.END)
            
            # Rellenar los campos con los valores seleccionados
            self.entry_codigo.insert(0, values[1])
            self.entry_nombre.insert(0, values[2])
            self.entry_nif.insert(0, values[3] if values[3] else "")
            self.entry_nrs.insert(0, values[4] if values[4] else "")
            
            # Habilitar los botones
            self.btn_actualizar.config(state='normal')
            self.btn_eliminar.config(state='normal')
        else:
            self.id_proveedor_seleccionado = None
            self.btn_actualizar.config(state='disabled')
            self.btn_eliminar.config(state='disabled')

    def limpiar_campos(self):
        """Limpia todos los campos de entrada y reinicia la selección."""
        self.entry_codigo.delete(0, tk.END)
        self.entry_nombre.delete(0, tk.END)
        self.entry_nif.delete(0, tk.END)
        self.entry_nrs.delete(0, tk.END)
        
        # Reiniciar la selección
        self.id_proveedor_seleccionado = None
        for item in self.tree.selection():
            self.tree.selection_remove(item)
        
        # Deshabilitar botones
        self.btn_actualizar.config(state='disabled')
        self.btn_eliminar.config(state='disabled')
        
        # Devolver el foco al primer campo
        self.entry_codigo.focus()