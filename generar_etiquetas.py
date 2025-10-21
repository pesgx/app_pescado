#!/usr/bin/env python
# -*- coding: utf-8 -*-

"""
Generador de etiquetas PDF centradas en A4:
- Dos columnas iguales, centradas, con espacio central proporcional a los márgenes.
- Columna izquierda centrada (especie + PVP grandes).
- Columna derecha ajustada sin solapamientos.
- Espacio vertical entre filas reducido a la mitad.
"""

import webbrowser
import os
import sqlite3
from tkinter import messagebox

from reportlab.platypus import SimpleDocTemplate, Table, TableStyle, Paragraph, Spacer, KeepTogether
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.pagesizes import A4
from reportlab.lib import colors
from reportlab.lib.units import mm
from reportlab.lib.enums import TA_CENTER, TA_LEFT


from conexion_db import obtener_conexion_db


def fetch_all_records():
    """Recupera todos los registros de la base de datos con nombres en lugar de IDs."""
    try:
        conn = obtener_conexion_db()
        cursor = conn.cursor()

        query = """
            SELECT
                r.id_registro,
                r.fecha,
                r.factura,
                r.pvp,
                r.lote_interno,
                r.nota_externa,
                e.nombre_especie,
                e.nombre_cientifico,
                p.nrs_proveedor,
                f.nombre_frescura,
                m.nombre_metodo,
                a.nombre_arte,
                proc.nombre_procedencia,
                sub.nombre_subzona,
                exp.nombre_expedidor,
                pres.nombre_presentacion
            FROM tabla_registro r
            LEFT JOIN tabla_especies e ON r.especie_codigo = e.codigo_especie
            LEFT JOIN tabla_proveedor p ON r.proveedor_codigo = p.codigo_proveedor
            LEFT JOIN tabla_frescura f ON r.registro_frescura = f.id_frescura
            LEFT JOIN tabla_metodo m ON r.registro_metodo = m.id_metodo
            LEFT JOIN tabla_arte a ON r.registro_arte = a.id_arte
            LEFT JOIN tabla_procedencia proc ON r.registro_procedencia = proc.id_procedencia
            LEFT JOIN tabla_subzona sub ON r.registro_subzona = sub.id_subzona
            LEFT JOIN tabla_expedidor exp ON r.registro_expedidor = exp.id_expedidor
            LEFT JOIN tabla_presentacion pres ON r.registro_presentacion = pres.id_presentacion
            ORDER BY r.id_registro DESC
        """

        cursor.execute(query)
        columns = [desc[0] for desc in cursor.description]
        records = [dict(zip(columns, row)) for row in cursor.fetchall()]

        conn.close()
        return records

    except sqlite3.Error as e:
        messagebox.showerror("Error de Base de Datos", f"No se pudieron cargar los registros: {e}")
        return []


def crear_etiqueta(record, label_width):
    """Crea una tabla con el nuevo formato de 2 columnas (izquierda/derecha)."""
    styles = getSampleStyleSheet()

    # Estilos
    style_small_left = ParagraphStyle("SmallLeft", parent=styles["Normal"], fontSize=7, leading=8, alignment=TA_LEFT)
    style_small_center = ParagraphStyle("SmallCenter", parent=styles["Normal"], fontSize=7, leading=8, alignment=TA_CENTER)
    style_especie = ParagraphStyle("Especie", parent=styles["Normal"], fontName="Helvetica-Bold",
                                   fontSize=16, leading=18, alignment=TA_CENTER)
    style_pvp = ParagraphStyle("PVP", parent=styles["Normal"], fontName="Helvetica-Bold",
                               fontSize=24, leading=24, alignment=TA_CENTER)

    col_left_width = label_width * 0.55
    col_right_width = label_width * 0.45

    # Valores columna izquierda
    especie = record.get("nombre_especie", "-")
    cientifico = record.get("nombre_cientifico", "-")
    pvp = record.get("pvp")
    pvp_text = f"{pvp:.2f} €/KG" if pvp is not None else "-.-- €/KG"
    fecha = record.get("fecha", "-")
    factura = record.get("factura", "-")
    nrs = record.get("nrs_proveedor", "-")
    lote = record.get("lote_interno", "-")

    # Valores columna derecha
    frescura = record.get("nombre_frescura", "-")
    metodo = record.get("nombre_metodo", "-")
    arte = record.get("nombre_arte", "-")
    procedencia = record.get("nombre_procedencia", "-")
    subzona = record.get("nombre_subzona", "-")
    expedidor = record.get("nombre_expedidor", "-")
    presentacion = record.get("nombre_presentacion", "-")
    nota = record.get("nota_externa", "-")
    id_registro = record.get("id_registro", "-")

    # --- Columna izquierda (centrada) ---
    col_izquierda = Table(
        [
            [Paragraph(f"<b>{especie}</b>", style_especie)],   # grande
            [Paragraph(cientifico, style_small_center)],
            [Paragraph(pvp_text, style_pvp)],                  # grande
            [Paragraph("", style_small_center)],
            [Paragraph(f"Factura: {factura}", style_small_center)],
            [Paragraph(f"Fecha: {fecha}", style_small_center)],
            [Paragraph(f"NRS: {nrs}", style_small_center)],
            [Paragraph(f"Lote: {lote}", style_small_center)],
        ],
        colWidths=[col_left_width],
        rowHeights=[21, 8, 24, 2, 7, 7, 7, 7]
    )
    col_izquierda.setStyle(TableStyle([("VALIGN", (0, 0), (-1, -1), "MIDDLE")]))

    # --- Columna derecha (sin solapamiento) ---
    col_derecha = Table(
        [
            [Paragraph(f"Frescura: {frescura}", style_small_left)],
            [Paragraph(f"Método: {metodo}", style_small_left)],
            [Paragraph(f"Arte: {arte}", style_small_left)],
            [Paragraph(f"Procedencia: {procedencia}", style_small_left)],
            [Paragraph(f"Subzona: {subzona}", style_small_left)],
            [Paragraph(f"Expedidor: {expedidor}", style_small_left)],
            [Paragraph(f"Presentación: {presentacion}", style_small_left)],
            [Paragraph(f"Nota: {nota}", style_small_left)],
            [Paragraph(f"ID: {id_registro}", style_small_left)],
        ],
        colWidths=[col_right_width],
        rowHeights=[9.22] * 9   # más altura para evitar solapamiento
    )
    col_derecha.setStyle(TableStyle([("VALIGN", (0, 0), (-1, -1), "MIDDLE")]))

    # --- Tabla principal etiqueta ---
    etiqueta = Table(
        [[col_izquierda, col_derecha]],
        colWidths=[col_left_width, col_right_width]
    )
    etiqueta.setStyle(TableStyle([
        ("BOX", (0, 0), (-1, -1), 0.5, colors.black),
        ("VALIGN", (0, 0), (-1, -1), "TOP"),
        ("LEFTPADDING", (0, 0), (-1, -1), 2),
        ("RIGHTPADDING", (0, 0), (-1, -1), 2),
        ("TOPPADDING", (0, 0), (-1, -1), 1),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 1),
    ]))

    return etiqueta


def generar_pdf_etiquetas():
    """Genera el PDF con las etiquetas centradas en A4."""
    records = fetch_all_records()
    if not records:
        messagebox.showinfo("Sin Datos", "No hay registros para generar las etiquetas.")
        return

    file_path = "etiquetas_productos.pdf"

    margen_h = 8 * mm
    margen_v = 8 * mm

    doc = SimpleDocTemplate(
        file_path,
        pagesize=A4,
        leftMargin=margen_h,
        rightMargin=margen_h,
        topMargin=margen_v,
        bottomMargin=margen_v,
    )

    total_ancho = A4[0] - 2 * margen_h
    espacio_central = 2 * margen_h
    etiqueta_width = (total_ancho - espacio_central) / 2

    story = []
    espacio_entre_filas = 1.5 * mm  # reducido a la mitad

    for record in records:
        etiqueta1 = crear_etiqueta(record, etiqueta_width)
        etiqueta2 = crear_etiqueta(record, etiqueta_width)

        fila = Table(
            [[etiqueta1, "", etiqueta2]],
            colWidths=[etiqueta_width, espacio_central, etiqueta_width],
        )
        fila.setStyle(TableStyle([("VALIGN", (0, 0), (-1, -1), "TOP")]))
        story.append(KeepTogether([fila, Spacer(1, espacio_entre_filas)]))

    try:
        doc.build(story)
        file_full_path = os.path.abspath(file_path)

        if os.name == "nt":
            os.startfile(file_full_path)
        elif os.name == "posix":
            os.system(f'open "{file_full_path}"' if os.uname().sysname == "Darwin" else f'xdg-open "{file_full_path}"')
        else:
            webbrowser.open_new(f"file://{file_full_path}")

        messagebox.showinfo("Éxito", f"PDF generado correctamente: {file_path}")
    except Exception as e:
        messagebox.showerror("Error al Generar PDF", f"No se pudo crear el archivo PDF: {e}")


if __name__ == "__main__":
    import tkinter as tk
    root = tk.Tk()
    root.withdraw()
    generar_pdf_etiquetas()
    root.destroy()
