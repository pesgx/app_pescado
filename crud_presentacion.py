#!/usr/bin/env python
# -*- coding: utf-8 -*-

"""
Módulo de gestión de presentaciones.
Proporciona una interfaz para administrar el catálogo de presentaciones en la base de datos.
"""

import tkinter as tk
from tkinter import ttk, messagebox
from conexion_db import obtener_conexion_db

class CrudPresentacion(tk.Toplevel):
    """
    Clase para la gestión de presentaciones.
    Permite crear, leer, actualizar y eliminar registros de presentaciones.
    """

    def __init__(self, master):
        """
        Inicializa la ventana de gestión de presentaciones.
        
        Args:
            master: Ventana padre
        """
        super().__init__(master)

        self.id_presentacion_seleccionada = None

        self.title("Gestión de Presentaciones")
        self.geometry("800x500")
        self.configure(bg="#f0f0f0")
        self.resizable(True, True)
        
        self.grid_columnconfigure(0, weight=1)
        self.grid_rowconfigure(0, weight=1)

        self.frame_principal = tk.Frame(self, bg="#f0f0f0")
        self.frame_principal.pack(expand=True, fill=tk.BOTH, padx=20, pady=20)

        self.frame_entrada = tk.Frame(self.frame_principal, bg="#f0f0f0")
        self.frame_entrada.pack(fill=tk.X, pady=(0, 20))

        self.frame_entrada.grid_columnconfigure(1, weight=1)

        tk.Label(self.frame_entrada, text="Nombre:", bg="#f0f0f0", font=('Arial', 10)).grid(row=0, column=0, padx=(0,5), pady=10, sticky='e')
        self.entry_nombre = tk.Entry(self.frame_entrada, width=40, font=('Arial', 10))
        self.entry_nombre.grid(row=0, column=1, padx=15, pady=10, sticky='ew')

        self.frame_botones = tk.Frame(self.frame_principal, bg="#f0f0f0")
        self.frame_botones.pack(fill=tk.X, pady=(0, 20))

        estilo_boton = {
            'width': 15,
            'font': ('Arial', 10, 'bold'),
            'bg': '#3498db',
            'fg': 'white',
            'relief': 'raised',
            'cursor': 'hand2',
            'pady': 5
        }

        self.btn_guardar = tk.Button(self.frame_botones, text="Guardar", command=self.guardar, takefocus=1, **estilo_boton)
        self.btn_guardar.grid(row=0, column=0, padx=5)

        self.btn_actualizar = tk.Button(self.frame_botones, text="Actualizar", command=self.actualizar, state='disabled', takefocus=1, **estilo_boton)
        self.btn_actualizar.grid(row=0, column=1, padx=5)

        self.btn_eliminar = tk.Button(self.frame_botones, text="Eliminar", command=self.eliminar, state='disabled', takefocus=1, **estilo_boton)
        self.btn_eliminar.grid(row=0, column=2, padx=5)

        self.btn_limpiar = tk.Button(self.frame_botones, text="Limpiar", command=self.limpiar_campos, takefocus=1, **estilo_boton)
        self.btn_limpiar.grid(row=0, column=3, padx=5)

        self.frame_treeview = tk.Frame(self.frame_principal, bg="#f0f0f0")
        self.frame_treeview.pack(fill=tk.BOTH, expand=True, pady=(0, 10))

        style = ttk.Style()
        style.configure("Treeview", font=('Arial', 9), rowheight=25, padding=2)
        style.configure("Treeview.Heading", font=('Arial', 9, 'bold'), padding=5)
        style.map('Treeview', background=[('selected', '#0078D7')], foreground=[('selected', 'white')])

        self.tree = ttk.Treeview(self.frame_treeview, columns=("ID", "Nombre"), show="headings", selectmode="browse")

        self.tree.heading("ID", text="ID")
        self.tree.heading("Nombre", text="Nombre")

        self.tree.column("ID", width=50, minwidth=50)
        self.tree.column("Nombre", width=400, minwidth=200)

        self.tree.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)

        self.scrollbar = ttk.Scrollbar(self.frame_treeview, orient=tk.VERTICAL, command=self.tree.yview)
        self.scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        self.tree.configure(yscrollcommand=self.scrollbar.set)

        self.tree.bind("<<TreeviewSelect>>", self.item_seleccionado)
        self.entry_nombre.bind("<KeyRelease>", self.validar_campos)

        self.cargar_datos()

    def cargar_datos(self):
        for item in self.tree.get_children():
            self.tree.delete(item)
        try:
            conn = obtener_conexion_db()
            cursor = conn.cursor()
            cursor.execute("SELECT id_presentacion, nombre_presentacion FROM tabla_presentacion ORDER BY nombre_presentacion")
            rows = cursor.fetchall()
            for row in rows:
                self.tree.insert("", tk.END, values=(row['id_presentacion'], row['nombre_presentacion']))
            conn.close()
        except Exception as e:
            messagebox.showerror("Error", f"Error al cargar los datos: {str(e)}")

    def guardar(self):
        nombre = self.entry_nombre.get().strip()
        if not nombre:
            messagebox.showerror("Error", "El nombre es obligatorio", parent=self)
            return
        try:
            conn = obtener_conexion_db()
            cursor = conn.cursor()
            cursor.execute("INSERT INTO tabla_presentacion (nombre_presentacion) VALUES (?)", (nombre,))
            conn.commit()
            conn.close()
            self.limpiar_campos()
            self.cargar_datos()
            messagebox.showinfo("Éxito", "Presentación guardada correctamente", parent=self)
        except Exception as e:
            messagebox.showerror("Error", f"Error al guardar la presentación: {str(e)}", parent=self)

    def validar_campos(self, event=None):
        nombre = self.entry_nombre.get().strip()
        if self.id_presentacion_seleccionada and nombre:
            self.btn_actualizar.config(state='normal')
            self.btn_eliminar.config(state='normal')
        else:
            self.btn_actualizar.config(state='disabled')
            self.btn_eliminar.config(state='disabled')

    def actualizar(self):
        if not self.id_presentacion_seleccionada:
            messagebox.showerror("Error", "Por favor, seleccione una presentación para actualizar", parent=self)
            return
        nombre = self.entry_nombre.get().strip()
        if not nombre:
            messagebox.showerror("Error", "El nombre es obligatorio", parent=self)
            return
        try:
            conn = obtener_conexion_db()
            cursor = conn.cursor()
            cursor.execute("UPDATE tabla_presentacion SET nombre_presentacion = ? WHERE id_presentacion = ?", (nombre, self.id_presentacion_seleccionada))
            conn.commit()
            conn.close()
            self.limpiar_campos()
            self.cargar_datos()
            messagebox.showinfo("Éxito", "Presentación actualizada correctamente", parent=self)
        except Exception as e:
            messagebox.showerror("Error", f"Error al actualizar la presentación: {str(e)}", parent=self)

    def eliminar(self):
        if not self.id_presentacion_seleccionada:
            messagebox.showerror("Error", "Por favor, seleccione una presentación para eliminar", parent=self)
            return
        if messagebox.askyesno("Confirmar", "¿Está seguro de que desea eliminar esta presentación?", parent=self):
            try:
                conn = obtener_conexion_db()
                cursor = conn.cursor()
                cursor.execute("SELECT COUNT(*) as count FROM tabla_registro WHERE registro_presentacion = ?", (self.id_presentacion_seleccionada,))
                if cursor.fetchone()['count'] > 0:
                    messagebox.showerror("Error", "No se puede eliminar la presentación porque está siendo utilizada en registros existentes", parent=self)
                    conn.close()
                    return
                cursor.execute("DELETE FROM tabla_presentacion WHERE id_presentacion = ?", (self.id_presentacion_seleccionada,))
                conn.commit()
                conn.close()
                self.limpiar_campos()
                self.cargar_datos()
                messagebox.showinfo("Éxito", "Presentación eliminada correctamente", parent=self)
            except Exception as e:
                messagebox.showerror("Error", f"Error al eliminar la presentación: {str(e)}", parent=self)

    def item_seleccionado(self, event):
        selected_item = self.tree.selection()
        if selected_item:
            values = self.tree.item(selected_item)['values']
            self.id_presentacion_seleccionada = values[0]
            self.entry_nombre.delete(0, tk.END)
            self.entry_nombre.insert(0, values[1])
            self.btn_actualizar.config(state='normal')
            self.btn_eliminar.config(state='normal')
        else:
            self.id_presentacion_seleccionada = None
            self.btn_actualizar.config(state='disabled')
            self.btn_eliminar.config(state='disabled')

    def limpiar_campos(self):
        self.entry_nombre.delete(0, tk.END)
        self.id_presentacion_seleccionada = None
        for item in self.tree.selection():
            self.tree.selection_remove(item)
        self.btn_actualizar.config(state='disabled')
        self.btn_eliminar.config(state='disabled')
        self.entry_nombre.focus()
