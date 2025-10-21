#!/usr/bin/env python
# -*- coding: utf-8 -*-

"""
Módulo para el registro de entradas de productos.
Contiene la interfaz principal para la creación y gestión de registros.
"""

import tkinter as tk
from tkinter import ttk, messagebox
from conexion_db import obtener_conexion_db
import datetime


from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.platypus import SimpleDocTemplate, Table, TableStyle, Paragraph, Spacer
from reportlab.lib.styles import getSampleStyleSheet

from reportlab.pdfgen import canvas
from reportlab.lib.pagesizes import A4
from reportlab.lib.units import cm

from generar_etiquetas import generar_pdf_etiquetas

import webbrowser
import os

# Ventana emergente para selección en comboboxes con Control+1
class SelectorPopup(tk.Toplevel):
    def __init__(self, parent, combo, tabla, columna_nombre, columna_id=None, filtro=''):
        super().__init__(parent)
        self.combo = combo
        self.tabla = tabla
        self.columna_nombre = columna_nombre
        self.columna_id = columna_id if columna_id else columna_nombre
        
        self.title(f"Seleccionar {tabla.replace('tabla_', '').capitalize()}")
        self.geometry("400x300")
        self.transient(parent)
        self.grab_set()

        self.tree = ttk.Treeview(self, columns=("Nombre",), show="headings", selectmode="browse")
        self.tree.heading("Nombre", text=columna_nombre.replace('_', ' ').capitalize())
        self.tree.pack(expand=True, fill="both")

        self.datos = self._cargar_datos(filtro)
        self._popular_treeview()

        self.tree.bind("<Double-1>", self._seleccionar_item)
        self.tree.bind("<Return>", self._seleccionar_item)
        self.tree.bind("<Up>", self._navegar_con_flechas)
        self.tree.bind("<Down>", self._navegar_con_flechas)

        if self.tree.get_children():
            self.tree.focus(self.tree.get_children()[0])
            self.tree.selection_set(self.tree.get_children()[0])
        
        self.tree.focus_force() # Forzar foco para la navegación por teclado

    def _cargar_datos(self, filtro):
        conn = obtener_conexion_db()
        cursor = conn.cursor()
        query = f"SELECT {self.columna_id}, {self.columna_nombre} FROM {self.tabla}"
        if filtro:
            query += f" WHERE {self.columna_nombre} LIKE ?"
            cursor.execute(query, (f'%{filtro}%',))
        else:
            cursor.execute(query)
        
        datos = cursor.fetchall()
        conn.close()
        return datos

    def _popular_treeview(self):
        for item in self.tree.get_children():
            self.tree.delete(item)
        for dato in self.datos:
            self.tree.insert("", "end", iid=dato[self.columna_id], values=(dato[self.columna_nombre],))

    def _seleccionar_item(self, event=None):
        seleccion = self.tree.selection()
        if seleccion:
            item_seleccionado = self.tree.item(seleccion)
            valor_nombre = item_seleccionado['values'][0]
            self.combo.set(valor_nombre)
            self.destroy()

    def _navegar_con_flechas(self, event):
        """Maneja la navegación con flechas, asegurando que la selección siga al foco."""
        if not self.tree.get_children():
            return "break"

        current_focus = self.tree.focus()
        if not current_focus:
            return "break"

        if event.keysym == 'Down':
            next_item = self.tree.next(current_focus)
        else: # Arriba
            next_item = self.tree.prev(current_focus)

        if next_item:
            self.tree.selection_set(next_item)
            self.tree.focus(next_item)
            self.tree.see(next_item)
        
        return "break" # Previene el comportamiento por defecto del Treeview

# Clase para el campo de fecha con máscara automática
class CampoFecha(tk.Entry):
    def __init__(self, master, **kwargs):
        super().__init__(master, **kwargs)
        self.placeholder = "dd-mm-yyyy"
        self.configure(width=12, fg='grey')
        
        self.bind("<KeyPress>", self._on_key_press)
        self.bind("<FocusIn>", self._on_focus_in)
        self.bind("<FocusOut>", self._on_focus_out)
        
        self._on_focus_out() # Poner placeholder inicial

    def _on_focus_in(self, event=None):
        if self.get() == self.placeholder:
            self.delete(0, tk.END)
            self.config(fg='black')

    def _on_focus_out(self, event=None):
        if not self.get():
            self.insert(0, self.placeholder)
            self.config(fg='grey')

    def _on_key_press(self, event):
        # Ignorar teclas especiales
        if event.keysym in ('Tab', 'Shift_L', 'Shift_R', 'Control_L', 'Control_R', 
                           'Alt_L', 'Alt_R', 'Up', 'Down', 'Left', 'Right', 
                           'Next', 'Prior', 'Home', 'End', 'Return', 'KP_Enter'):
            return
        
        # Permitir BackSpace y Delete
        if event.keysym in ('BackSpace', 'Delete'):
            return
        
        # Solo permitir números
        if not event.char.isdigit():
            return "break"
        
        self.config(fg='black')
        
        # Obtener posición actual del cursor
        cursor_pos = self.index(tk.INSERT)
        texto_actual = self.get()
        
        # Eliminar guiones para trabajar solo con números
        numeros = "".join(filter(str.isdigit, texto_actual))
        
        # Si ya tenemos 8 dígitos, no permitir más
        if len(numeros) >= 8:
            return "break"
        
        # Agregar el nuevo dígito
        numeros += event.char
        
        # Formatear con guiones automáticos
        texto_formateado = ""
        if len(numeros) >= 5:
            texto_formateado = f"{numeros[:2]}-{numeros[2:4]}-{numeros[4:]}"
        elif len(numeros) >= 3:
            texto_formateado = f"{numeros[:2]}-{numeros[2:]}"
        else:
            texto_formateado = numeros
        
        # Actualizar el campo
        self.delete(0, tk.END)
        self.insert(0, texto_formateado)
        
        # Mover cursor al final
        self.icursor(tk.END)
        
        return "break"

class VentanaRegistro(tk.Frame):
    def __init__(self, master, **kwargs):
        super().__init__(master, **kwargs)
        self.configure(bg="#f0f0f0")
        
        self.datos_combos = {}
        self.id_registro_seleccionado = None

        self._crear_widgets()
        self._vincular_eventos()
        self._cargar_datos_iniciales()

    def _crear_frame_etiquetado(self, texto):
        return tk.LabelFrame(self, text=texto, padx=10, pady=10, bg="#f0f0f0", font=('Arial', 10, 'bold'))

    def _enter_como_tab(self, event):
        """Convierte la tecla Enter en Tab para navegar entre campos."""
        # Si estamos en el último campo (nota_externa), volver al primero (fecha)
        if event.widget == self.entry_nota_externa:
            self.entry_fecha.focus()
        else:
            event.widget.tk_focusNext().focus()
        return "break"

    def _crear_widgets(self):
        # --- Frame 1: Datos Principales ---
        frame1 = self._crear_frame_etiquetado("Datos Principales")
        frame1.pack(side="top", fill="x", padx=10, pady=5, ipady=5)
        
        tk.Label(frame1, text="ID Registro:", bg="#f0f0f0").grid(row=0, column=0, padx=5, pady=5, sticky="w")
        self.label_id_registro = tk.Label(frame1, text="N/A", bg="#f0f0f0", font=('Arial', 10, 'bold'))
        self.label_id_registro.grid(row=0, column=1, padx=5, pady=5, sticky="w")

        tk.Label(frame1, text="Fecha:", bg="#f0f0f0").grid(row=0, column=2, padx=5, pady=5, sticky="w")
        self.entry_fecha = CampoFecha(frame1)
        self.entry_fecha.grid(row=0, column=3, padx=5, pady=5, sticky="w")

        tk.Label(frame1, text="Factura:", bg="#f0f0f0").grid(row=0, column=4, padx=5, pady=5, sticky="w")
        self.entry_factura = tk.Entry(frame1)
        self.entry_factura.grid(row=0, column=5, padx=5, pady=5, sticky="w")

        tk.Label(frame1, text="Proveedor:", bg="#f0f0f0").grid(row=0, column=6, padx=5, pady=5, sticky="w")
        self.combo_proveedor = ttk.Combobox(frame1, width=30)
        self.combo_proveedor.grid(row=0, column=7, padx=5, pady=5, sticky="ew")

        tk.Label(frame1, text="Especie:", bg="#f0f0f0").grid(row=0, column=8, padx=5, pady=5, sticky="w")
        self.combo_especie = ttk.Combobox(frame1, width=30)
        self.combo_especie.grid(row=0, column=9, padx=5, pady=5, sticky="ew")
        frame1.grid_columnconfigure(7, weight=1)
        frame1.grid_columnconfigure(9, weight=1)

        # --- Frame 2: Cálculos ---
        frame2 = self._crear_frame_etiquetado("Cálculos de Costo y Precio")
        frame2.pack(side="top", fill="x", padx=10, pady=5, ipady=5)
        
        tk.Label(frame2, text="Precio:", bg="#f0f0f0").grid(row=0, column=0, padx=5, pady=5, sticky="w")
        self.entry_precio = tk.Entry(frame2, width=10)
        self.entry_precio.grid(row=0, column=1, padx=5, pady=5)

        tk.Label(frame2, text="Cantidad:", bg="#f0f0f0").grid(row=0, column=2, padx=5, pady=5, sticky="w")
        self.entry_cantidad = tk.Entry(frame2, width=10)
        self.entry_cantidad.grid(row=0, column=3, padx=5, pady=5)

        tk.Label(frame2, text="Impuesto (%):", bg="#f0f0f0").grid(row=0, column=4, padx=5, pady=5, sticky="w")
        self.entry_impuesto = tk.Entry(frame2, width=10)
        self.entry_impuesto.grid(row=0, column=5, padx=5, pady=5)

        tk.Label(frame2, text="Costo:", bg="#f0f0f0").grid(row=0, column=6, padx=5, pady=5, sticky="w")
        self.entry_costo = tk.Entry(frame2, width=10, state="readonly")
        self.entry_costo.grid(row=0, column=7, padx=5, pady=5)

        tk.Label(frame2, text="Margen (%):", bg="#f0f0f0").grid(row=0, column=8, padx=5, pady=5, sticky="w")
        self.entry_margen = tk.Entry(frame2, width=10)
        self.entry_margen.grid(row=0, column=9, padx=5, pady=5)

        tk.Label(frame2, text="Beneficio:", bg="#f0f0f0").grid(row=0, column=10, padx=5, pady=5, sticky="w")
        self.entry_beneficio = tk.Entry(frame2, width=10, state="readonly")
        self.entry_beneficio.grid(row=0, column=11, padx=5, pady=5)

        tk.Label(frame2, text="PVP:", bg="#f0f0f0").grid(row=0, column=12, padx=5, pady=5, sticky="w")
        self.entry_pvp = tk.Entry(frame2, width=10, state="readonly")
        self.entry_pvp.grid(row=0, column=13, padx=5, pady=5)

        # --- Frame 3: Clasificación ---
        frame3 = self._crear_frame_etiquetado("Clasificación del Producto")
        frame3.pack(side="top", fill="x", padx=10, pady=5, ipady=5)
        
        campos_frame3 = [
            "Frescura", "Metodo", "Arte", "Procedencia", 
            "Subzona", "Expedidor", "Presentacion"
        ]
        self.combos_frame3 = {}
        for i, campo in enumerate(campos_frame3):
            tk.Label(frame3, text=f"{campo}:", bg="#f0f0f0").grid(row=0, column=i*2, padx=5, pady=5, sticky="w")
            combo = ttk.Combobox(frame3, width=15)
            combo.grid(row=0, column=i*2+1, padx=5, pady=5, sticky="ew")
            self.combos_frame3[f"registro_{campo.lower()}"] = combo
            frame3.grid_columnconfigure(i*2+1, weight=1)

        # --- Frame 4: Lotes y Notas ---
        frame4 = self._crear_frame_etiquetado("Lotes y Notas")
        frame4.pack(side="top", fill="x", padx=10, pady=5, ipady=5)

        tk.Label(frame4, text="Lote Interno:", bg="#f0f0f0").grid(row=0, column=0, padx=5, pady=5, sticky="w")
        self.entry_lote_interno = tk.Entry(frame4, state="readonly", width=30)
        self.entry_lote_interno.grid(row=0, column=1, padx=5, pady=5, sticky="ew")

        tk.Label(frame4, text="Lote Externo:", bg="#f0f0f0").grid(row=0, column=2, padx=5, pady=5, sticky="w")
        self.entry_lote_externo = tk.Entry(frame4, width=30)
        self.entry_lote_externo.grid(row=0, column=3, padx=5, pady=5, sticky="ew")

        tk.Label(frame4, text="Nota Interna:", bg="#f0f0f0").grid(row=1, column=0, padx=5, pady=5, sticky="w")
        self.entry_nota_interna = tk.Entry(frame4, width=50)
        self.entry_nota_interna.grid(row=1, column=1, columnspan=3, padx=5, pady=5, sticky="ew")

        tk.Label(frame4, text="Nota Externa:", bg="#f0f0f0").grid(row=2, column=0, padx=5, pady=5, sticky="w")
        self.entry_nota_externa = tk.Entry(frame4, width=50)
        self.entry_nota_externa.grid(row=2, column=1, columnspan=3, padx=5, pady=5, sticky="ew")
        frame4.grid_columnconfigure(1, weight=1)
        frame4.grid_columnconfigure(3, weight=1)

        # --- Frame 5: Botones de Acción ---
        frame5 = tk.Frame(self, bg="#f0f0f0")
        frame5.pack(side="top", fill="x", padx=10, pady=10)

        estilo_boton = {
            'font': ('Arial', 10, 'bold'),
            'bg': "#6dbaec",
            'fg': 'white',
            'relief': 'raised',
            'cursor': 'hand2',
            'pady': 5,
            'padx': 10
        }

        self.btn_guardar = tk.Button(frame5, text="Guardar (Ctrl+Alt+0)", command=self.guardar, **estilo_boton)
        self.btn_guardar.pack(side="left", padx=5)

        self.btn_actualizar = tk.Button(frame5, text="Actualizar (Ctrl+Alt+4)", command=self.actualizar, **estilo_boton)
        self.btn_actualizar.pack(side="left", padx=5)

        self.btn_eliminar = tk.Button(frame5, text="Eliminar (Ctrl+Alt+7)", command=self.eliminar, **estilo_boton)
        self.btn_eliminar.pack(side="left", padx=5)

        self.btn_limpiar = tk.Button(frame5, text="Limpiar (F9)", command=self.limpiar_formulario, **estilo_boton)
        self.btn_limpiar.pack(side="left", padx=5)
        
        self.btn_listado = tk.Button(frame5, text="Listado", command=self.generar_pdf, **estilo_boton)
        self.btn_listado.pack(side="left", padx=5)

        self.btn_etiquetas = tk.Button(frame5, text="Etiquetas", command=generar_pdf_etiquetas, **estilo_boton)
        self.btn_etiquetas.pack(side="left", padx=5)

        # --- Frame 6: Treeview para mostrar registros ---
        frame6 = self._crear_frame_etiquetado("Registros Existentes")
        frame6.pack(side="top", fill="both", expand=True, padx=10, pady=5)

        # Aumentar la altura de las filas para evitar solapamiento
        style = ttk.Style()
        style.configure("Treeview", rowheight=35)

        self.tree = ttk.Treeview(
            frame6,
            columns=("Fecha", "Proveedor", "Especie", "Lote Interno", "PVP", "Nota Interna", "Nota Externa"),
            show="headings"
        )
        self.tree.heading("Fecha", text="Fecha")
        self.tree.heading("Proveedor", text="Proveedor")
        self.tree.heading("Especie", text="Especie")
        self.tree.heading("Lote Interno", text="Lote Interno")
        self.tree.heading("PVP", text="PVP")
        self.tree.heading("Nota Interna", text="Nota Interna")
        self.tree.heading("Nota Externa", text="Nota Externa")

        self.tree.column("Fecha", width=80, anchor=tk.W)
        self.tree.column("Proveedor", width=150, anchor=tk.W)
        self.tree.column("Especie", width=150, anchor=tk.W)
        self.tree.column("Lote Interno", width=120, anchor=tk.W)
        self.tree.column("PVP", width=80, anchor=tk.E)
        self.tree.column("Nota Interna", width=200, anchor=tk.W)
        self.tree.column("Nota Externa", width=200, anchor=tk.W)

        scrollbar = ttk.Scrollbar(frame6, orient=tk.VERTICAL, command=self.tree.yview)
        self.tree.configure(yscrollcommand=scrollbar.set)

        self.tree.pack(side=tk.LEFT, fill="both", expand=True)
        scrollbar.pack(side=tk.RIGHT, fill="y")

    def _vincular_eventos(self):
        # --- Vincular Enter como Tab en todos los campos de entrada ---
        campos_entrada = [
            self.entry_fecha, self.entry_factura, self.combo_proveedor, self.combo_especie,
            self.entry_precio, self.entry_cantidad, self.entry_impuesto, self.entry_margen,
            self.entry_lote_externo, self.entry_nota_interna, self.entry_nota_externa
        ]
        
        for campo in campos_entrada:
            campo.bind("<Return>", self._enter_como_tab)
            campo.bind("<KP_Enter>", self._enter_como_tab)
        
        for combo in self.combos_frame3.values():
            combo.bind("<Return>", self._enter_como_tab)
            combo.bind("<KP_Enter>", self._enter_como_tab)
        
        # Quitar de la tabulación los campos calculados (readonly)
        self.entry_costo.config(takefocus=False)
        self.entry_beneficio.config(takefocus=False)
        self.entry_pvp.config(takefocus=False)
        self.entry_lote_interno.config(takefocus=False)

        # --- Vinculación para cálculos ---
        for entry in [self.entry_precio, self.entry_cantidad, self.entry_impuesto, self.entry_margen]:
            entry.bind("<KeyRelease>", self._calcular_costos)

        # --- Vinculación para lote interno ---
        self.entry_fecha.bind("<KeyRelease>", self._calcular_lote_interno)
        self.combo_proveedor.bind("<<ComboboxSelected>>", self._calcular_lote_interno)
        self.combo_especie.bind("<<ComboboxSelected>>", self._calcular_lote_interno)
        self.combo_proveedor.bind("<KeyRelease>", self._calcular_lote_interno)
        self.combo_especie.bind("<KeyRelease>", self._calcular_lote_interno)

        # --- Vinculación para refrescar comboboxes al hacer clic ---
        self.combo_proveedor.bind("<Button-1>", lambda e: self._cargar_datos_combobox())
        self.combo_especie.bind("<Button-1>", lambda e: self._cargar_datos_combobox())
        for combo in self.combos_frame3.values():
            combo.bind("<Button-1>", lambda e: self._cargar_datos_combobox())

        # --- Vinculación para popups Control+1 ---

        self.combo_proveedor.bind("<Control-Key-1>", lambda e: self._abrir_selector(self.combo_proveedor, 'tabla_proveedor', 'nombre_proveedor', 'codigo_proveedor'))
        self.combo_proveedor.bind("<Control-KP_1>", lambda e: self._abrir_selector(self.combo_proveedor, 'tabla_proveedor', 'nombre_proveedor', 'codigo_proveedor'))
        self.combo_especie.bind("<Control-Key-1>", lambda e: self._abrir_selector(self.combo_especie, 'tabla_especies', 'nombre_especie', 'codigo_especie'))
        self.combo_especie.bind("<Control-KP_1>", lambda e: self._abrir_selector(self.combo_especie, 'tabla_especies', 'nombre_especie', 'codigo_especie'))

        for campo, combo in self.combos_frame3.items():
            tabla = f"tabla_{campo.replace('registro_', '')}"
            col_nombre = f"nombre_{campo.replace('registro_', '')}"
            col_id = f"id_{campo.replace('registro_', '')}"
            combo.bind("<Control-Key-1>", lambda e, c=combo, t=tabla, cn=col_nombre, ci=col_id: self._abrir_selector(c, t, cn, ci))
            combo.bind("<Control-KP_1>", lambda e, c=combo, t=tabla, cn=col_nombre, ci=col_id: self._abrir_selector(c, t, cn, ci))
        
        # --- Vinculación para botones de acción con teclas F ---
        top_level = self.winfo_toplevel()
        top_level.bind("<Control-Alt-Key-0>", lambda e: self.guardar())
        top_level.bind("<Control-Alt-KP_0>", lambda e: self.guardar())
        top_level.bind("<Control-Alt-KP_4>", lambda e: self.actualizar())
        top_level.bind("<Control-Alt-Key-4>", lambda e: self.actualizar())
        top_level.bind("<Control-Alt-KP_7>", lambda e: self.eliminar())
        top_level.bind("<Control-Alt-Key-7>", lambda e: self.eliminar())
        top_level.bind("<F9>", lambda e: self.limpiar_formulario())

        # --- Vinculación para el Treeview ---
        self.tree.bind("<<TreeviewSelect>>", self._item_seleccionado)
        self.tree.bind("<Return>", self._item_seleccionado)
        self.tree.bind("<Up>", self._navegar_treeview_principal)
        self.tree.bind("<Down>", self._navegar_treeview_principal)
        top_level.bind("<F4>", self._enfocar_treeview)

    def _navegar_treeview_principal(self, event):
        """Maneja la navegación con flechas en el treeview principal."""
        if not self.tree.get_children():
            return "break"

        current_focus = self.tree.focus()
        if not current_focus:
            # Si no hay foco, enfocar y seleccionar el primero
            first_item = self.tree.get_children()[0]
            self.tree.focus(first_item)
            self.tree.selection_set(first_item)
            self.tree.see(first_item)
            return "break"

        if event.keysym == 'Down':
            next_item = self.tree.next(current_focus)
        else: # Up
            next_item = self.tree.prev(current_focus)

        if next_item:
            self.tree.selection_set(next_item)
            self.tree.focus(next_item)
            self.tree.see(next_item)
        
        return "break" # Previene el comportamiento por defecto

    def _cargar_datos_iniciales(self):
        self._cargar_datos_combobox()
        self._cargar_registros_treeview()

    def _cargar_datos_combobox(self):
        try:
            conn = obtener_conexion_db()
            cursor = conn.cursor()

            # Proveedores
            cursor.execute("SELECT codigo_proveedor, nombre_proveedor FROM tabla_proveedor")
            self.datos_combos['proveedor'] = {nombre: codigo for codigo, nombre in cursor.fetchall()}
            self.combo_proveedor['values'] = list(self.datos_combos['proveedor'].keys())

            # Especies
            cursor.execute("SELECT codigo_especie, nombre_especie FROM tabla_especies")
            self.datos_combos['especie'] = {nombre: codigo for codigo, nombre in cursor.fetchall()}
            self.combo_especie['values'] = list(self.datos_combos['especie'].keys())

            # Combos del frame 3
            for campo, combo in self.combos_frame3.items():
                tabla = f"tabla_{campo.replace('registro_', '')}"
                col_nombre = f"nombre_{campo.replace('registro_', '')}"
                col_id = f"id_{campo.replace('registro_', '')}"
                cursor.execute(f"SELECT {col_id}, {col_nombre} FROM {tabla}")
                # Guardamos mapeo de nombre a ID
                self.datos_combos[campo] = {nombre: id_ for id_, nombre in cursor.fetchall()}
                combo['values'] = list(self.datos_combos[campo].keys())

            conn.close()
        except Exception as e:
            print(f"Error al cargar datos para comboboxes: {e}")

    def _cargar_registros_treeview(self):
        """Carga los registros de la base de datos en el Treeview ordenados por especie."""
        for item in self.tree.get_children():
            self.tree.delete(item)
        
        try:
            conn = obtener_conexion_db()
            cursor = conn.cursor()
            # Cambiado el ORDER BY para ordenar por especie (alfabéticamente) y luego por fecha descendente
            cursor.execute("""
                SELECT 
                    r.id_registro, r.fecha, p.nombre_proveedor, e.nombre_especie, 
                    r.lote_interno, r.pvp, r.nota_interna, r.nota_externa
                FROM tabla_registro r
                LEFT JOIN tabla_proveedor p ON r.proveedor_codigo = p.codigo_proveedor
                LEFT JOIN tabla_especies e ON r.especie_codigo = e.codigo_especie
                ORDER BY e.nombre_especie ASC, r.fecha DESC
            """)
            for row in cursor.fetchall():
                pvp_formateado = f"{row['pvp']:.2f} €" if row['pvp'] is not None else ""
                self.tree.insert("", "end", iid=row['id_registro'], values=(
                    row['fecha'],
                    row['nombre_proveedor'] or 'N/A',
                    row['nombre_especie'] or 'N/A',
                    row['lote_interno'],
                    pvp_formateado,
                    row['nota_interna'],
                    row['nota_externa']
                ))
            conn.close()
        except Exception as e:
            messagebox.showerror("Error de Carga", f"No se pudieron cargar los registros: {e}")

    def _item_seleccionado(self, event=None):
        """Se ejecuta al seleccionar un item en el Treeview. Carga los datos en el formulario."""
        selected_items = self.tree.selection()
        if not selected_items:
            return

        id_registro = selected_items[0]
        try:
            conn = obtener_conexion_db()
            cursor = conn.cursor()
            cursor.execute("SELECT * FROM tabla_registro WHERE id_registro = ?", (id_registro,))
            registro = cursor.fetchone()
            conn.close()

            if registro:
                self._poblar_formulario(registro)

        except Exception as e:
            messagebox.showerror("Error", f"No se pudo cargar el registro seleccionado: {e}")

    def _poblar_formulario(self, registro):
        """Rellena todos los campos del formulario con los datos de un registro."""
        self.limpiar_formulario(deseleccionar_tree=False, devolver_foco=False)
        self.id_registro_seleccionado = registro['id_registro']
        self.label_id_registro.config(text=self.id_registro_seleccionado)

        # --- Poblar campos ---
        self.entry_fecha.delete(0, tk.END)
        self.entry_fecha.insert(0, registro['fecha'] or '')
        self.entry_fecha.config(fg='black')
        self.entry_factura.delete(0, tk.END)
        self.entry_factura.insert(0, registro['factura'] or '')
        
        # Entries numéricas
        self.entry_cantidad.delete(0, tk.END)
        self.entry_cantidad.insert(0, registro['cantidad'] or '')
        self.entry_precio.delete(0, tk.END)
        self.entry_precio.insert(0, registro['precio'] or '')
        self.entry_impuesto.delete(0, tk.END)
        self.entry_impuesto.insert(0, registro['impuesto'] or '')
        self.entry_margen.delete(0, tk.END)
        self.entry_margen.insert(0, registro['margen'] or '')

        # Entries de texto
        self.entry_lote_externo.delete(0, tk.END)
        self.entry_lote_externo.insert(0, registro['lote_externo'] or '')
        self.entry_nota_interna.delete(0, tk.END)
        self.entry_nota_interna.insert(0, registro['nota_interna'] or '')
        self.entry_nota_externa.delete(0, tk.END)
        self.entry_nota_externa.insert(0, registro['nota_externa'] or '')

        # Campos calculados
        self._actualizar_campo_calculado(self.entry_costo, registro['costo'] or '')
        self._actualizar_campo_calculado(self.entry_beneficio, registro['beneficio'] or '')
        self._actualizar_campo_calculado(self.entry_pvp, registro['pvp'] or '')
        self._actualizar_campo_calculado(self.entry_lote_interno, registro['lote_interno'] or '')

        # --- Poblar Comboboxes (requiere búsqueda inversa) ---
        # Proveedor y Especie (código -> nombre)
        for nombre, codigo in self.datos_combos.get('proveedor', {}).items():
            if codigo == registro['proveedor_codigo']:
                self.combo_proveedor.set(nombre)
                break
        for nombre, codigo in self.datos_combos.get('especie', {}).items():
            if codigo == registro['especie_codigo']:
                self.combo_especie.set(nombre)
                break

        # Combos de clasificación (id -> nombre)
        for campo, combo in self.combos_frame3.items():
            for nombre, id_ in self.datos_combos.get(campo, {}).items():
                if id_ == registro[campo]:
                    combo.set(nombre)
                    break

    def _enfocar_treeview(self, event=None):
        """Pone el foco en el treeview y selecciona el primer elemento."""
        if self.tree.get_children():
            self.tree.focus_set()
            first_item = self.tree.get_children()[0]
            self.tree.focus(first_item)
            self.tree.selection_set(first_item)
            self.tree.see(first_item)

    def _abrir_selector(self, combo, tabla, col_nombre, col_id):
        filtro = combo.get()
        SelectorPopup(self, combo, tabla, col_nombre, col_id, filtro)

    def _calcular_costos(self, event=None):
        try:
            precio = float(self.entry_precio.get() or 0)
            cantidad = float(self.entry_cantidad.get() or 1) # Evitar división por cero
            impuesto = float(self.entry_impuesto.get() or 0)
            margen = float(self.entry_margen.get() or 0)

            if cantidad == 0:
                costo = 0
            else:
                costo = (precio / cantidad) * (1 + impuesto / 100)
            
            beneficio = costo * (margen / 100)
            pvp = costo + beneficio

            self._actualizar_campo_calculado(self.entry_costo, f"{costo:.2f}")
            self._actualizar_campo_calculado(self.entry_beneficio, f"{beneficio:.2f}")
            self._actualizar_campo_calculado(self.entry_pvp, f"{pvp:.2f}")

        except (ValueError, ZeroDivisionError):
            self._actualizar_campo_calculado(self.entry_costo, "Error")
            self._actualizar_campo_calculado(self.entry_beneficio, "Error")
            self._actualizar_campo_calculado(self.entry_pvp, "Error")

    def _actualizar_campo_calculado(self, campo, valor):
        campo.config(state="normal")
        campo.delete(0, tk.END)
        campo.insert(0, str(valor))
        campo.config(state="readonly")

    def _calcular_lote_interno(self, event=None):
        try:
            nombre_proveedor = self.combo_proveedor.get()
            codigo_proveedor = self.datos_combos.get('proveedor', {}).get(nombre_proveedor, '')

            nombre_especie = self.combo_especie.get()
            codigo_especie = self.datos_combos.get('especie', {}).get(nombre_especie, '')

            fecha_str = self.entry_fecha.get()
            if fecha_str != self.entry_fecha.placeholder and len(fecha_str) >= 5:
                dia_mes = fecha_str[:2] + fecha_str[3:5]
            else:
                dia_mes = ""
            
            if codigo_proveedor and codigo_especie and dia_mes:
                lote = f"{codigo_proveedor}-{codigo_especie}-{dia_mes}"
                self._actualizar_campo_calculado(self.entry_lote_interno, lote)
            else:
                self._actualizar_campo_calculado(self.entry_lote_interno, "")

        except Exception as e:
            self._actualizar_campo_calculado(self.entry_lote_interno, "Error")
            print(f"Error calculando lote: {e}")

    def _recoger_datos_formulario(self):
        """Recoge y valida los datos de todos los campos del formulario."""
        datos = {}
        try:
            # Validar y recoger fecha
            fecha_str = self.entry_fecha.get()
            if fecha_str == self.entry_fecha.placeholder or not fecha_str:
                messagebox.showerror("Error de Validación", "El campo 'Fecha' es obligatorio.")
                return None
            datetime.datetime.strptime(fecha_str, '%d-%m-%Y')
            datos['fecha'] = fecha_str

            # Recoger campos de texto
            datos['factura'] = self.entry_factura.get()
            datos['lote_externo'] = self.entry_lote_externo.get()
            datos['nota_interna'] = self.entry_nota_interna.get()
            datos['nota_externa'] = self.entry_nota_externa.get()
            datos['lote_interno'] = self.entry_lote_interno.get()

            # Recoger campos numéricos
            datos['cantidad'] = float(self.entry_cantidad.get() or 0)
            datos['precio'] = float(self.entry_precio.get() or 0)
            datos['impuesto'] = float(self.entry_impuesto.get() or 0)
            datos['margen'] = float(self.entry_margen.get() or 0)
            datos['costo'] = float(self.entry_costo.get() or 0)
            datos['beneficio'] = float(self.entry_beneficio.get() or 0)
            datos['pvp'] = float(self.entry_pvp.get() or 0)

            # Recoger códigos de comboboxes
            datos['proveedor_codigo'] = self.datos_combos['proveedor'].get(self.combo_proveedor.get())
            datos['especie_codigo'] = self.datos_combos['especie'].get(self.combo_especie.get())

            # Recoger IDs de comboboxes de clasificación
            for campo, combo in self.combos_frame3.items():
                datos[campo] = self.datos_combos[campo].get(combo.get())

            # Filtrar claves nulas que no deben ir a la BBDD
            return {k: v for k, v in datos.items() if v is not None}

        except ValueError as ve:
            messagebox.showerror("Error de Validación", f"Error en el formato de un campo numérico o de fecha: {ve}")
            return None
        except Exception as e:
            messagebox.showerror("Error Inesperado", f"Ocurrió un error al recoger los datos: {e}")
            return None

    def guardar(self):
        """Guarda un nuevo registro en la base de datos."""
        self._cargar_datos_combobox()
        datos = self._recoger_datos_formulario()
        if datos is None:
            return

        try:
            conn = obtener_conexion_db()
            cursor = conn.cursor()
            
            campos = ', '.join(datos.keys())
            placeholders = ', '.join(['?'] * len(datos))
            valores = list(datos.values())

            cursor.execute(f"INSERT INTO tabla_registro ({campos}) VALUES ({placeholders})", valores)
            conn.commit()
            conn.close()

            messagebox.showinfo("Éxito", "Registro guardado correctamente.")
            self.limpiar_formulario()
            self._cargar_registros_treeview()

        except Exception as e:
            messagebox.showerror("Error en Base de Datos", f"No se pudo guardar el registro: {e}")

    def actualizar(self):
        """Actualiza un registro existente en la base de datos."""
        if self.id_registro_seleccionado is None:
            messagebox.showwarning("Sin Selección", "Por favor, seleccione un registro de la lista para actualizar.")
            return

        self._cargar_datos_combobox()
        datos = self._recoger_datos_formulario()
        if datos is None:
            return

        if not messagebox.askyesno("Confirmar Actualización", "¿Está seguro de que desea actualizar este registro?"):
            return

        try:
            conn = obtener_conexion_db()
            cursor = conn.cursor()

            set_clause = ', '.join([f"{campo} = ?" for campo in datos.keys()])
            valores = list(datos.values()) + [self.id_registro_seleccionado]

            cursor.execute(f"UPDATE tabla_registro SET {set_clause} WHERE id_registro = ?", valores)
            conn.commit()
            conn.close()

            messagebox.showinfo("Éxito", "Registro actualizado correctamente.")
            self.limpiar_formulario()
            self._cargar_registros_treeview()

        except Exception as e:
            messagebox.showerror("Error en Base de Datos", f"No se pudo actualizar el registro: {e}")

    def eliminar(self):
        """Elimina un registro de la base de datos."""
        if self.id_registro_seleccionado is None:
            messagebox.showwarning("Sin Selección", "Por favor, seleccione un registro de la lista para eliminar.")
            return

        if not messagebox.askyesno("Confirmar Eliminación", "¿Está seguro de que desea eliminar este registro? Esta acción no se puede deshacer."):
            return

        try:
            conn = obtener_conexion_db()
            cursor = conn.cursor()
            cursor.execute("DELETE FROM tabla_registro WHERE id_registro = ?", (self.id_registro_seleccionado,))
            conn.commit()
            conn.close()

            messagebox.showinfo("Éxito", "Registro eliminado correctamente.")
            self.limpiar_formulario()
            self._cargar_registros_treeview()

        except Exception as e:
            messagebox.showerror("Error en Base de Datos", f"No se pudo eliminar el registro: {e}")

    def limpiar_formulario(self, event=None, deseleccionar_tree=True, devolver_foco=True):
        """Limpia todos los campos del formulario."""
        self.id_registro_seleccionado = None
        self.label_id_registro.config(text="N/A")

        # Limpiar entries
        self.entry_factura.delete(0, tk.END)
        self.entry_precio.delete(0, tk.END)
        self.entry_cantidad.delete(0, tk.END)
        self.entry_impuesto.delete(0, tk.END)
        self.entry_margen.delete(0, tk.END)
        self.entry_lote_externo.delete(0, tk.END)
        self.entry_nota_interna.delete(0, tk.END)
        self.entry_nota_externa.delete(0, tk.END)
        self.entry_fecha.delete(0, tk.END)
        self.entry_fecha._on_focus_out() # Poner placeholder

        # Limpiar campos calculados
        for entry in [self.entry_costo, self.entry_beneficio, self.entry_pvp, self.entry_lote_interno]:
            self._actualizar_campo_calculado(entry, "")

        # Limpiar comboboxes
        self.combo_proveedor.set('')
        self.combo_especie.set('')
        for combo in self.combos_frame3.values():
            combo.set('')
        
        if deseleccionar_tree and self.tree.selection():
            self.tree.selection_remove(self.tree.selection()[0])

        if devolver_foco:
            self.entry_fecha.focus_set()


    def generar_pdf(self):
        try:
            conn = obtener_conexion_db()
            cursor = conn.cursor()
            cursor.execute("""
                SELECT r.fecha, e.nombre_especie, r.pvp, r.nota_externa
                FROM tabla_registro r
                LEFT JOIN tabla_especies e ON r.especie_codigo = e.codigo_especie
                ORDER BY e.nombre_especie ASC
                                    """)
            datos = cursor.fetchall()
            conn.close()

            if not datos:
                messagebox.showinfo("Sin datos", "No hay registros para generar el informe.")
                return

            file_path = "informe_precios.pdf"
            # Márgenes de 1 cm
            doc = SimpleDocTemplate(file_path, pagesize=A4,
                                    leftMargin=1*cm, rightMargin=1*cm,
                                    topMargin=1*cm, bottomMargin=1*cm)

            # Cabecera
            data = [["Fecha", "Especie", "PVP", "Nota Externa"]]

            # Contenido
            for dato in datos:
                fecha = dato['fecha'] or ''
                especie = dato['nombre_especie'] or ''
                pvp = f"{dato['pvp']:.2f} €" if dato['pvp'] is not None else ''
                nota = dato['nota_externa'] or ''
                data.append([fecha, especie, pvp, nota])

            # Definir la tabla (alineada a la izquierda, columnas autoajustadas)
            table = Table(data, hAlign='LEFT')

            # Estilo de la tabla
            table.setStyle(TableStyle([
                ('BACKGROUND', (0,0), (-1,0), colors.grey),          # Cabecera gris
                ('TEXTCOLOR', (0,0), (-1,0), colors.whitesmoke),     # Texto cabecera blanco
                ('ALIGN', (0,0), (-1,-1), 'LEFT'),
                ('FONTNAME', (0,0), (-1,0), 'Helvetica-Bold'),
                ('FONTSIZE', (0,0), (-1,0), 9),
                ('FONTSIZE', (0,1), (-1,-1), 8),                     # Filas más pequeñas
                ('BOTTOMPADDING', (0,0), (-1,0), 4),                 # Compactar cabecera
                ('TOPPADDING', (0,0), (-1,0), 4),
                ('BOTTOMPADDING', (0,1), (-1,-1), 2),                # Compactar filas
                ('TOPPADDING', (0,1), (-1,-1), 2),
                ('GRID', (0,0), (-1,-1), 0.5, colors.black),         # Líneas entre celdas
            ]))

            # Construir PDF con la tabla en la parte superior
            doc.build([table])

            # Abrir PDF en navegador
            webbrowser.open_new(f"file://{os.path.realpath(file_path)}")

        except Exception as e:
            messagebox.showerror("Error", f"No se pudo generar el PDF: {e}")


if __name__ == '__main__':
    # Para pruebas
    root = tk.Tk()
    root.title("Prueba de Ventana de Registro")
    root.geometry("1200x800")
    
    # Modificar ventana_principal para usar este frame
    # Por ahora, lo añadimos directamente a una ventana raíz
    registro_frame = VentanaRegistro(root)
    registro_frame.pack(expand=True, fill="both")
    
    root.mainloop()