#!/usr/bin/env python
# -*- coding: utf-8 -*-

"""
Módulo de gestión de especies.
Proporciona una interfaz para administrar el catálogo de especies en la base de datos.
"""

import tkinter as tk
from tkinter import ttk, messagebox
from conexion_db import obtener_conexion_db

class CrudEspecies(tk.Toplevel):
    """
    Clase para la gestión de especies.
    Permite crear, leer, actualizar y eliminar registros de especies.
    """

    def __init__(self, master):
        """
        Inicializa la ventana de gestión de especies.
        
        Args:
            master: Ventana padre
        """
        super().__init__(master)

        # Variable para mantener el ID de la especie seleccionada
        self.id_especie_seleccionada = None

        # Configuración de la ventana
        self.title("Gestión de Especies")
        self.geometry("1200x600")
        self.configure(bg="#f0f0f0")
        self.resizable(True, True)  # Permitir redimensionar
        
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
        self.frame_entrada.grid_columnconfigure(3, weight=2)
        self.frame_entrada.grid_columnconfigure(5, weight=2)

        # Campos de entrada con mejor espaciado
        # Código
        tk.Label(self.frame_entrada, text="Código:", bg="#f0f0f0", font=('Arial', 10)).grid(row=0, column=0, padx=(0,5), pady=10, sticky='e')
        self.entry_codigo = tk.Entry(self.frame_entrada, width=15, font=('Arial', 10))
        self.entry_codigo.grid(row=0, column=1, padx=15, pady=10, sticky='ew')

        # Nombre
        tk.Label(self.frame_entrada, text="Nombre:", bg="#f0f0f0", font=('Arial', 10)).grid(row=0, column=2, padx=(15,5), pady=10, sticky='e')
        self.entry_nombre = tk.Entry(self.frame_entrada, width=30, font=('Arial', 10))
        self.entry_nombre.grid(row=0, column=3, padx=15, pady=10, sticky='ew')

        # Nombre Científico
        tk.Label(self.frame_entrada, text="Nombre Científico:", bg="#f0f0f0", font=('Arial', 10)).grid(row=0, column=4, padx=(15,5), pady=10, sticky='e')
        self.entry_nombre_cientifico = tk.Entry(self.frame_entrada, width=30, font=('Arial', 10))
        self.entry_nombre_cientifico.grid(row=0, column=5, padx=15, pady=10, sticky='ew')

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

        # Frame para el Treeview
        self.frame_treeview = tk.Frame(self.frame_principal, bg="#f0f0f0")
        self.frame_treeview.pack(fill=tk.BOTH, expand=True, pady=(0, 10))

        # Configurar el estilo del Treeview
        style = ttk.Style()
        # Configurar el estilo general del Treeview
        style.configure("Treeview", 
                       font=('Arial', 9),     # Reducir ligeramente el tamaño de la fuente
                       rowheight=25,          # Aumentar la altura de las filas
                       padding=2)             # Añadir un poco de padding interno
        
        # Configurar el estilo de los encabezados
        style.configure("Treeview.Heading", 
                       font=('Arial', 9, 'bold'),
                       padding=5)

        # Configurar colores alternados para las filas
        style.map('Treeview',
                 background=[('selected', '#0078D7')],
                 foreground=[('selected', 'white')])

        self.tree = ttk.Treeview(
            self.frame_treeview,
            columns=("ID", "Código", "Nombre", "Nombre Científico"),
            show="headings",
            selectmode="browse"  # Permitir solo una selección a la vez
        )

        # Configurar las columnas
        self.tree.heading("ID", text="ID")
        self.tree.heading("Código", text="Código")
        self.tree.heading("Nombre", text="Nombre")
        self.tree.heading("Nombre Científico", text="Nombre Científico")

        self.tree.column("ID", width=50, minwidth=50)
        self.tree.column("Código", width=150, minwidth=100)
        self.tree.column("Nombre", width=400, minwidth=200)
        self.tree.column("Nombre Científico", width=400, minwidth=200)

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
        """Carga los datos de especies desde la base de datos al Treeview."""
        # Limpiar treeview
        for item in self.tree.get_children():
            self.tree.delete(item)

        try:
            # Obtener datos de la base de datos
            conn = obtener_conexion_db()
            cursor = conn.cursor()
            cursor.execute("""
                SELECT id_especie, codigo_especie, nombre_especie, nombre_cientifico 
                FROM tabla_especies
                ORDER BY codigo_especie
            """)
            rows = cursor.fetchall()

            # Insertar datos en el treeview
            for row in rows:
                self.tree.insert("", tk.END, values=(
                    row['id_especie'],
                    row['codigo_especie'],
                    row['nombre_especie'],
                    row['nombre_cientifico']
                ))

            conn.close()
        except Exception as e:
            messagebox.showerror("Error", f"Error al cargar los datos: {str(e)}")

    def guardar(self):
        """Guarda una nueva especie en la base de datos."""
        codigo = self.entry_codigo.get().strip()
        nombre = self.entry_nombre.get().strip()
        nombre_cientifico = self.entry_nombre_cientifico.get().strip()

        if not codigo or not nombre:
            messagebox.showerror("Error", "El código y el nombre son obligatorios", parent=self)
            return

        try:
            conn = obtener_conexion_db()
            cursor = conn.cursor()
            cursor.execute("""
                INSERT INTO tabla_especies (codigo_especie, nombre_especie, nombre_cientifico) 
                VALUES (?, ?, ?)
            """, (codigo, nombre, nombre_cientifico))
            conn.commit()
            conn.close()

            self.limpiar_campos()
            self.cargar_datos()
            messagebox.showinfo("Éxito", "Especie guardada correctamente", parent=self)
        except Exception as e:
            messagebox.showerror("Error", f"Error al guardar la especie: {str(e)}", parent=self)

    def validar_campos(self, event=None):
        """Valida los campos y habilita/deshabilita botones según corresponda."""
        codigo = self.entry_codigo.get().strip()
        nombre = self.entry_nombre.get().strip()
        
        # Si hay un elemento seleccionado y los campos obligatorios están llenos
        if self.id_especie_seleccionada and codigo and nombre:
            self.btn_actualizar.config(state='normal')
            self.btn_eliminar.config(state='normal')
        else:
            self.btn_actualizar.config(state='disabled')
            self.btn_eliminar.config(state='disabled')

    def actualizar(self):
        """Actualiza una especie existente en la base de datos."""
        if not self.id_especie_seleccionada:
            messagebox.showerror("Error", "Por favor, seleccione una especie para actualizar", parent=self)
            return

        codigo = self.entry_codigo.get().strip()
        nombre = self.entry_nombre.get().strip()
        nombre_cientifico = self.entry_nombre_cientifico.get().strip()

        if not codigo or not nombre:
            messagebox.showerror("Error", "El código y el nombre son obligatorios", parent=self)
            return

        try:
            conn = obtener_conexion_db()
            cursor = conn.cursor()
            
            # Verificar si el código ya existe en otro registro
            cursor.execute("""
                SELECT id_especie FROM tabla_especies 
                WHERE codigo_especie = ? AND id_especie != ?
            """, (codigo, self.id_especie_seleccionada))
            if cursor.fetchone():
                messagebox.showerror("Error", "Ya existe otra especie con ese código")
                conn.close()
                return

            cursor.execute("""
                UPDATE tabla_especies 
                SET codigo_especie = ?, nombre_especie = ?, nombre_cientifico = ? 
                WHERE id_especie = ?
            """, (codigo, nombre, nombre_cientifico, self.id_especie_seleccionada))
            conn.commit()
            conn.close()

            self.limpiar_campos()
            self.cargar_datos()
            messagebox.showinfo("Éxito", "Especie actualizada correctamente", parent=self)
        except Exception as e:
            messagebox.showerror("Error", f"Error al actualizar la especie: {str(e)}", parent=self)

    def eliminar(self):
        """Elimina una especie de la base de datos."""
        if not self.id_especie_seleccionada:
            messagebox.showerror("Error", "Por favor, seleccione una especie para eliminar", parent=self)
            return

        if messagebox.askyesno("Confirmar", "¿Está seguro de que desea eliminar esta especie?", parent=self):
            try:
                conn = obtener_conexion_db()
                cursor = conn.cursor()
                
                # Verificar si la especie está siendo utilizada
                cursor.execute("""
                    SELECT COUNT(*) as count FROM tabla_registro 
                    WHERE especie_codigo = (
                        SELECT codigo_especie FROM tabla_especies 
                        WHERE id_especie = ?
                    )
                """, (self.id_especie_seleccionada,))
                
                if cursor.fetchone()['count'] > 0:
                    messagebox.showerror(
                        "Error",
                        "No se puede eliminar la especie porque está siendo utilizada en registros existentes",
                        parent=self
                    )
                    conn.close()
                    return

                cursor.execute(
                    "DELETE FROM tabla_especies WHERE id_especie = ?",
                    (self.id_especie_seleccionada,)
                )
                conn.commit()
                conn.close()

                self.limpiar_campos()
                self.cargar_datos()
                messagebox.showinfo("Éxito", "Especie eliminada correctamente", parent=self)
            except Exception as e:
                messagebox.showerror("Error", f"Error al eliminar la especie: {str(e)}", parent=self)

    def item_seleccionado(self, event):
        """Maneja el evento de selección de un item en el Treeview."""
        selected_item = self.tree.selection()
        if selected_item:
            # Obtener los valores del item seleccionado
            values = self.tree.item(selected_item)['values']
            
            # Guardar el ID de la especie seleccionada
            self.id_especie_seleccionada = values[0]
            
            # Limpiar los campos sin afectar la selección
            self.entry_codigo.delete(0, tk.END)
            self.entry_nombre.delete(0, tk.END)
            self.entry_nombre_cientifico.delete(0, tk.END)
            
            # Rellenar los campos con los valores seleccionados
            self.entry_codigo.insert(0, values[1])
            self.entry_nombre.insert(0, values[2])
            self.entry_nombre_cientifico.insert(0, values[3] if values[3] else "")
            
            # Habilitar los botones ya que tenemos una selección válida
            self.btn_actualizar.config(state='normal')
            self.btn_eliminar.config(state='normal')
        else:
            self.id_especie_seleccionada = None
            self.btn_actualizar.config(state='disabled')
            self.btn_eliminar.config(state='disabled')

    def limpiar_campos(self):
        """Limpia todos los campos de entrada y reinicia la selección."""
        self.entry_codigo.delete(0, tk.END)
        self.entry_nombre.delete(0, tk.END)
        self.entry_nombre_cientifico.delete(0, tk.END)
        
        # Reiniciar la selección
        self.id_especie_seleccionada = None
        for item in self.tree.selection():
            self.tree.selection_remove(item)
        
        # Deshabilitar botones
        self.btn_actualizar.config(state='disabled')
        self.btn_eliminar.config(state='disabled')
        
        # Devolver el foco al primer campo
        self.entry_codigo.focus()