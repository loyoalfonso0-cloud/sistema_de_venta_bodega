"""
Módulo de Facturas - Sistema de Gestión de Supermercado
======================================================

Este módulo maneja la interfaz de usuario para la visualización de facturas guardadas.

Autor: Sistema de Supermercado
Versión: 1.0.0
"""

import tkinter as tk
from tkinter import ttk
from utils.helpers import DialogHelper
from .facturas import obtener_facturas, obtener_factura

class FacturasModule:
    """
    Módulo de facturas que maneja la interfaz y lógica de visualización de facturas.
    """
    def __init__(self, sistema):
        """
        Inicializa el módulo de facturas.
        Args:
            sistema: Referencia al sistema principal
        """
        self.sistema = sistema
        self.tree_facturas = None
    
    def mostrar_interfaz(self):
        """Muestra la interfaz de gestión de facturas"""
        self.sistema.section_title.config(text="Facturas Guardadas")
        frame = ttk.Frame(self.sistema.area_dinamica, style='Card.TFrame', padding=18)
        frame.grid(row=0, column=0, sticky='nsew')
        frame.columnconfigure(0, weight=1)
        frame.rowconfigure(0, weight=1)
        self._crear_tabla_facturas(frame)
        self._cargar_facturas()
    
    def _crear_tabla_facturas(self, parent):
        """Crea la tabla de facturas"""
        self.tree_facturas = ttk.Treeview(
            parent,
            columns=("ID", "Fecha", "Total", "Cajero", "Cliente"),
            show="headings",
            height=15
        )
        columnas = {
            "ID": {"width": 60, "anchor": "center"},
            "Fecha": {"width": 130, "anchor": "center"},
            "Total": {"width": 100, "anchor": "e"},
            "Cajero": {"width": 120, "anchor": "w"},
            "Cliente": {"width": 160, "anchor": "w"}
        }
        for col, opts in columnas.items():
            self.tree_facturas.heading(col, text=col)
            self.tree_facturas.column(col, width=opts["width"], anchor=opts["anchor"])
        sb_y = ttk.Scrollbar(parent, orient='vertical', command=self.tree_facturas.yview)
        self.tree_facturas.configure(yscrollcommand=sb_y.set)
        self.tree_facturas.grid(row=0, column=0, sticky='nsew')
        sb_y.grid(row=0, column=1, sticky='ns')
        self.tree_facturas.bind('<Double-Button-1>', self._ver_detalle_factura)
    
    def _cargar_facturas(self):
        """Carga todas las facturas en la tabla"""
        for item in self.tree_facturas.get_children():
            self.tree_facturas.delete(item)
        try:
            facturas = obtener_facturas()
            for factura in facturas:
                self.tree_facturas.insert("", tk.END, values=(
                    factura["id"],
                    factura["fecha"],
                    f"Bs {factura['total']:.2f}",
                    factura["cajero"],
                    factura.get("cliente", "-")
                ))
        except Exception as e:
            DialogHelper.showerror("Error", f"No se pudieron cargar las facturas: {e}")
    
    def _ver_detalle_factura(self, event):
        """Muestra el detalle de la factura seleccionada"""
        seleccion = self.tree_facturas.selection()
        if not seleccion:
            return
        item = self.tree_facturas.item(seleccion[0])
        factura_id = item['values'][0]
        
        try:
            # Asegurar que factura_id es un entero
            factura_id = int(factura_id)
            
            factura, detalles = obtener_factura(factura_id)
            detalle_texto = f"Factura ID: {factura['id']}\nFecha: {factura['fecha']}\nTotal: Bs {factura['total']:.2f}\nCajero: {factura['cajero']}\nCliente: {factura.get('cliente', '-') or '-'}\n\nDetalles:\n"
            for d in detalles:
                detalle_texto += f"- {d['producto']} x{d['cantidad']} @ Bs {d['precio_unitario']:.2f} = Bs {d['subtotal']:.2f}\n"
            DialogHelper.showinfo("Detalle de Factura", detalle_texto)
        except Exception as e:
            DialogHelper.showerror("Error", f"No se pudo obtener el detalle de la factura: {e}")
