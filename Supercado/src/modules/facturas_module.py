"""
Módulo de Facturas - Sistema de Gestión de Supermercado
======================================================

Este módulo maneja la interfaz de usuario para la visualización de facturas guardadas.

Autor: Sistema de Supermercado
Versión: 1.0.0
"""

import tkinter as tk
from tkinter import ttk, filedialog
from datetime import datetime
from utils.helpers import DialogHelper
from .facturas import obtener_facturas, obtener_factura
from database.database_manager import DatabaseManager

# Importaciones opcionales para exportación PDF
REPORTLAB_AVAILABLE = False
try:
    from reportlab.lib import colors
    from reportlab.lib.pagesizes import A4
    from reportlab.platypus import SimpleDocTemplate, Table, TableStyle, Paragraph, Spacer, HRFlowable
    from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
    from reportlab.lib.units import inch
    REPORTLAB_AVAILABLE = True
except ImportError:
    REPORTLAB_AVAILABLE = False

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
        self.db_manager = DatabaseManager()
    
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
            columns=("ID", "Fecha", "Total", "Cajero", "Estado"),
            show="headings",
            height=15
        )
        columnas = {
            "ID": {"width": 60, "anchor": "center"},
            "Fecha": {"width": 130, "anchor": "center"},
            "Total": {"width": 100, "anchor": "e"},
            "Cajero": {"width": 120, "anchor": "w"},
            "Estado": {"width": 100, "anchor": "center"}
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
            facturas = obtener_facturas(incluir_anuladas=True)
            for factura in facturas:
                estado = factura.get("estado", "Vendida")
                # Configurar color según el estado
                tag = "anulada" if estado == "Anulada" else "vendida"
                
                item = self.tree_facturas.insert("", tk.END, values=(
                    factura["id"],
                    factura["fecha"],
                    f"Bs {factura['total']:.2f}",
                    factura["cajero"],
                    estado
                ), tags=(tag,))
                
                # Configurar colores para las filas
                if estado == "Anulada":
                    self.tree_facturas.set(item, "Estado", "Anulada")
                else:
                    self.tree_facturas.set(item, "Estado", "Vendida")
            
            # Configurar tags con colores
            self.tree_facturas.tag_configure("anulada", foreground="red")
            self.tree_facturas.tag_configure("vendida", foreground="green")
        except Exception as e:
            DialogHelper.showerror("Error", f"No se pudieron cargar las facturas: {e}")
    
    def _ver_detalle_factura(self, event):
        """Muestra el detalle completo de la factura en una ventana"""
        seleccion = self.tree_facturas.selection()
        if not seleccion:
            return
        item = self.tree_facturas.item(seleccion[0])
        factura_id = item['values'][0]
        
        try:
            factura_id = int(factura_id)
            factura, detalles = obtener_factura(factura_id)
            
            # Obtener estado de anulación desde el diccionario factura
            anulada = factura.get("anulada", 0)
            
            self._mostrar_ventana_factura(factura, detalles, factura_id, anulada)
        except Exception as e:
            DialogHelper.showerror("Error", f"No se pudo obtener el detalle de la factura: {e}")
    
    def _mostrar_ventana_factura(self, factura, detalles, factura_id, anulada):
        """Muestra una ventana completa con los detalles de la factura"""
        ventana = tk.Toplevel(self.sistema.root)
        ventana.title(f"Factura #{factura_id}")
        ventana.geometry("750x600")  # Aumentado el ancho para dar más espacio
        ventana.resizable(False, False)
        ventana.grab_set()
        ventana.transient(self.sistema.root)
        DialogHelper.centrar_ventana(ventana, self.sistema.root)
        
        # Configurar grid para la ventana
        ventana.columnconfigure(0, weight=1)
        ventana.rowconfigure(0, weight=1)
        
        # Frame principal con padding aumentado
        frame_principal = ttk.Frame(ventana, padding=30)
        frame_principal.grid(row=0, column=0, sticky='nsew')
        frame_principal.columnconfigure(0, weight=1)
        frame_principal.rowconfigure(3, weight=1)  # Hacer que el frame de detalles sea expandible
        
        # Título con margen
        titulo = ttk.Label(
            frame_principal, 
            text=f"FACTURA #{factura_id}",
            font=('Inter', 16, 'bold')
        )
        titulo.grid(row=0, column=0, pady=(0, 15), padx=(10, 10), sticky='ew')
        
        # Estado de la factura con margen
        estado_texto = "⚠️ FACTURA ANULADA" if anulada else "✓ FACTURA VENDIDA"
        color_estado = 'red' if anulada else 'green'
        estado_label = ttk.Label(
            frame_principal,
            text=estado_texto,
            font=('Inter', 12, 'bold'),
            foreground=color_estado
        )
        estado_label.grid(row=1, column=0, pady=(0, 15), padx=(10, 10), sticky='ew')
        
        # Frame para información de la factura con más padding
        frame_info = ttk.LabelFrame(frame_principal, text="Información de la Factura", padding=15)
        frame_info.grid(row=2, column=0, sticky='ew', pady=(0, 15), padx=(10, 10))
        frame_info.columnconfigure(0, weight=1)
        
        # Información con margen interno
        info_texto = f"Fecha: {factura['fecha']}\nCajero: {factura['cajero']}"
        label_info = ttk.Label(frame_info, text=info_texto, font=('Inter', 10))
        label_info.pack(anchor='w', padx=(5, 5), pady=(5, 5))
        
        # Frame para detalles de productos con más padding
        frame_detalles = ttk.LabelFrame(frame_principal, text="Detalles de Productos", padding=15)
        frame_detalles.grid(row=3, column=0, sticky='nsew', pady=(0, 15), padx=(10, 10))
        frame_detalles.columnconfigure(0, weight=1)
        frame_detalles.rowconfigure(0, weight=1)
        
        # Frame interno para el treeview y scrollbars con margen aumentado a la derecha
        frame_tree = ttk.Frame(frame_detalles, padding=5)
        frame_tree.grid(row=0, column=0, sticky='nsew', padx=(5, 15), pady=(5, 5))  # Margen derecho aumentado
        frame_tree.columnconfigure(0, weight=1)
        frame_tree.rowconfigure(0, weight=1)
        frame_tree.rowconfigure(1, weight=0)  # Fila para scrollbar horizontal
        
        # Treeview para mostrar los detalles con tamaño fijo (8 filas)
        tree_detalles = ttk.Treeview(
            frame_tree,
            columns=("Producto", "Cantidad", "Precio Unit.", "Subtotal"),
            show="headings",
            height=8  # Tamaño fijo de 8 filas
        )
        
        # Configurar columnas con anchos apropiados
        tree_detalles.heading("Producto", text="Producto")
        tree_detalles.heading("Cantidad", text="Cantidad")
        tree_detalles.heading("Precio Unit.", text="Precio Unit. (Bs)")
        tree_detalles.heading("Subtotal", text="Subtotal (Bs)")
        
        # Configurar anchos de columnas (ajustados para que se vean completas con márgenes)
        tree_detalles.column("#0", width=0, stretch=False)  # Ocultar columna #0
        tree_detalles.column("Producto", width=300, anchor='w', minwidth=200, stretch=False)
        tree_detalles.column("Cantidad", width=100, anchor='center', minwidth=80, stretch=False)
        tree_detalles.column("Precio Unit.", width=160, anchor='e', minwidth=130, stretch=False)
        tree_detalles.column("Subtotal", width=170, anchor='e', minwidth=140, stretch=False)  # Aumentado para "Subtotal (Bs)"
        
        # Insertar detalles primero
        for detalle in detalles:
            tree_detalles.insert("", tk.END, values=(
                detalle['producto'],
                f"{detalle['cantidad']:.2f}",
                f"Bs {detalle['precio_unitario']:.2f}",
                f"Bs {detalle['subtotal']:.2f}"
            ))
        
        # Crear scrollbars
        scrollbar_vertical = ttk.Scrollbar(frame_tree, orient='vertical', command=tree_detalles.yview)
        tree_detalles.configure(yscrollcommand=scrollbar_vertical.set)
        
        scrollbar_horizontal = ttk.Scrollbar(frame_tree, orient='horizontal', command=tree_detalles.xview)
        tree_detalles.configure(xscrollcommand=scrollbar_horizontal.set)
        
        # Posicionar treeview
        tree_detalles.grid(row=0, column=0, sticky='nsew')
        
        # Función para verificar y mostrar scrollbars solo cuando sea necesario
        def verificar_scrollbars():
            ventana.update_idletasks()
            
            # Verificar si se necesita scrollbar vertical (más de 8 elementos)
            num_items = len(tree_detalles.get_children())
            if num_items > 8:
                scrollbar_vertical.grid(row=0, column=1, sticky='ns')
            else:
                scrollbar_vertical.grid_remove()
            
            # Verificar scrollbar horizontal después de que se renderice
            ventana.after(50, lambda: verificar_scroll_horizontal())
        
        def verificar_scroll_horizontal():
            ventana.update_idletasks()
            # Verificar si el contenido es más ancho que el espacio disponible
            ancho_tree = tree_detalles.winfo_width()
            if ancho_tree > 1:  # Si ya se ha renderizado
                ancho_necesario = 300 + 100 + 160 + 170  # Suma de anchos de columnas
                # Verificar si el scrollbar vertical está visible (usando grid_info)
                try:
                    scroll_vertical_info = scrollbar_vertical.grid_info()
                    scroll_vertical_visible = len(scroll_vertical_info) > 0 and scroll_vertical_info.get('in', None) is not None
                except:
                    scroll_vertical_visible = False
                
                columnspan = 2 if scroll_vertical_visible else 1
                
                if ancho_tree < ancho_necesario:
                    scrollbar_horizontal.grid(row=1, column=0, sticky='ew', columnspan=columnspan)
                else:
                    scrollbar_horizontal.grid_remove()
            else:
                # Reintentar después
                ventana.after(50, verificar_scroll_horizontal)
        
        # Verificar scrollbars después del renderizado inicial
        ventana.after(10, verificar_scrollbars)
        
        # Frame para total y botones (fijo en la parte inferior) con márgenes
        frame_inferior = ttk.Frame(frame_principal)
        frame_inferior.grid(row=4, column=0, sticky='ew', pady=(15, 0), padx=(10, 10))
        frame_inferior.columnconfigure(0, weight=1)
        
        # Frame para total con margen
        frame_total = ttk.Frame(frame_inferior)
        frame_total.pack(fill='x', pady=(0, 20))
        
        total_label = ttk.Label(
            frame_total,
            text=f"TOTAL: Bs {factura['total']:.2f}",
            font=('Inter', 14, 'bold')
        )
        total_label.pack(side='right', padx=(10, 10))
        
        # Frame para botones (siempre visible en la parte inferior) con márgenes
        frame_botones = ttk.Frame(frame_inferior, padding=5)
        frame_botones.pack(fill='x', side='bottom', pady=(10, 0))
        
        # Botón Anular (solo si no está anulada) - a la izquierda con margen
        if not anulada:
            btn_anular = ttk.Button(
                frame_botones,
                text="⚠ Anular Factura",
                command=lambda: self._anular_factura(ventana, factura_id),
                width=16
            )
            btn_anular.pack(side='left', padx=(10, 12))
            
            # Configurar estilo para el botón de anular (rojo)
            try:
                style = ttk.Style()
                style.configure('Danger.TButton', foreground='white', background='#dc3545')
                btn_anular.configure(style='Danger.TButton')
            except:
                pass  # Si no se puede configurar el estilo, usar el predeterminado
            
            # Botón Imprimir PDF - al lado del botón anular
            btn_imprimir = ttk.Button(
                frame_botones,
                text="📄 Imprimir PDF",
                command=lambda: self._exportar_factura_pdf(factura, detalles, factura_id, anulada),
                width=16
            )
            btn_imprimir.pack(side='left', padx=(0, 12))
        else:
            # Si está anulada, mostrar un mensaje con margen
            ttk.Label(
                frame_botones,
                text="⚠ Esta factura ya está anulada",
                font=('Segoe UI', 9),
                foreground='#dc3545'
            ).pack(side='left', padx=(10, 12))
            
            # Botón Imprimir PDF - también disponible para facturas anuladas
            btn_imprimir = ttk.Button(
                frame_botones,
                text="📄 Imprimir PDF",
                command=lambda: self._exportar_factura_pdf(factura, detalles, factura_id, anulada),
                width=16
            )
            btn_imprimir.pack(side='left', padx=(0, 12))
        
        # Botón Cerrar (siempre visible) - a la derecha con margen
        btn_cerrar = ttk.Button(
            frame_botones,
            text="✕ Cerrar",
            command=ventana.destroy,
            width=12
        )
        btn_cerrar.pack(side='right', padx=(10, 10))
    
    def _anular_factura(self, ventana, factura_id):
        """Anula una factura y restaura el stock"""
        if not DialogHelper.askyesno(
            "Confirmar Anulación",
            "¿Está seguro de que desea anular esta factura?\n\n"
            "Esta acción restaurará el stock de los productos y no se puede deshacer."
        ):
            return
        
        try:
            self.db_manager.anular_factura(factura_id)
            DialogHelper.showinfo(
                "Factura Anulada",
                f"La factura #{factura_id} ha sido anulada exitosamente.\n"
                "El stock de los productos ha sido restaurado."
            )
            ventana.destroy()
            self._cargar_facturas()  # Recargar la lista de facturas
        except Exception as e:
            DialogHelper.showerror("Error", f"No se pudo anular la factura: {e}")
    
    def _exportar_factura_pdf(self, factura, detalles, factura_id, anulada):
        """Exporta la factura a PDF"""
        if not REPORTLAB_AVAILABLE:
            DialogHelper.showwarning(
                "Biblioteca Requerida",
                "Para exportar a PDF necesita instalar reportlab.\n\n"
                "Instale con: pip install reportlab"
            )
            return
        
        try:
            # Solicitar ubicación de guardado
            fecha_str = datetime.now().strftime("%Y%m%d_%H%M%S")
            filename = filedialog.asksaveasfilename(
                defaultextension=".pdf",
                filetypes=[("PDF", "*.pdf")],
                initialfile=f"factura_{factura_id}_{fecha_str}.pdf",
                title="Guardar Factura como PDF"
            )
            
            if not filename:
                return
            
            # Crear documento PDF
            doc = SimpleDocTemplate(filename, pagesize=A4,
                                   leftMargin=1*inch, rightMargin=1*inch,
                                   topMargin=1*inch, bottomMargin=1*inch)
            elements = []
            
            # Estilos
            styles = getSampleStyleSheet()
            title_style = ParagraphStyle(
                'CustomTitle',
                parent=styles['Heading1'],
                fontSize=20,
                textColor=colors.HexColor('#1E293B'),
                spaceAfter=20,
                alignment=1  # Centrado
            )
            
            # Título
            title = Paragraph(f"FACTURA #{factura_id}", title_style)
            elements.append(title)
            elements.append(Spacer(1, 0.2*inch))
            
            # Estado de la factura
            estado_texto = "⚠️ FACTURA ANULADA" if anulada else "✓ FACTURA VENDIDA"
            estado_color = colors.HexColor('#EF4444') if anulada else colors.HexColor('#10B981')
            estado_style = ParagraphStyle(
                'EstadoStyle',
                parent=styles['Heading2'],
                fontSize=12,
                textColor=estado_color,
                alignment=1,
                spaceAfter=15
            )
            estado_para = Paragraph(estado_texto, estado_style)
            elements.append(estado_para)
            elements.append(Spacer(1, 0.15*inch))
            
            # Información de la factura
            info_style = ParagraphStyle(
                'InfoStyle',
                parent=styles['Normal'],
                fontSize=10,
                textColor=colors.HexColor('#64748B'),
                spaceAfter=10
            )
            info_text = f"Fecha: {factura['fecha']}<br/>Cajero: {factura['cajero']}"
            info_para = Paragraph(info_text, info_style)
            elements.append(info_para)
            elements.append(Spacer(1, 0.2*inch))
            
            # Línea separadora
            elements.append(HRFlowable(width="100%", thickness=1, color=colors.HexColor('#E2E8F0')))
            elements.append(Spacer(1, 0.15*inch))
            
            # Tabla de detalles
            tabla_datos = [['Producto', 'Cantidad', 'Precio Unit. (Bs)', 'Subtotal (Bs)']]
            
            for detalle in detalles:
                tabla_datos.append([
                    detalle['producto'],
                    f"{detalle['cantidad']:.2f}",
                    f"{detalle['precio_unitario']:.2f}",
                    f"{detalle['subtotal']:.2f}"
                ])
            
            # Anchos de columna
            col_widths = [
                3.0*inch,   # Producto
                0.9*inch,   # Cantidad
                1.3*inch,   # Precio Unit.
                1.3*inch    # Subtotal
            ]
            
            # Crear tabla
            tabla = Table(tabla_datos, colWidths=col_widths, repeatRows=1)
            
            # Estilo de la tabla
            tabla_style = TableStyle([
                # Encabezado
                ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#3B82F6')),
                ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
                ('ALIGN', (0, 0), (-1, 0), 'CENTER'),
                ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
                ('FONTSIZE', (0, 0), (-1, 0), 11),
                ('BOTTOMPADDING', (0, 0), (-1, 0), 12),
                ('TOPPADDING', (0, 0), (-1, 0), 12),
                
                # Datos - alineación específica
                ('ALIGN', (0, 1), (0, -1), 'LEFT'),     # Producto izquierda
                ('ALIGN', (1, 1), (1, -1), 'CENTER'),   # Cantidad centrado
                ('ALIGN', (2, 1), (2, -1), 'RIGHT'),    # Precio derecha
                ('ALIGN', (3, 1), (3, -1), 'RIGHT'),   # Subtotal derecha
                
                # Estilo de datos
                ('BACKGROUND', (0, 1), (-1, -1), colors.white),
                ('TEXTCOLOR', (0, 1), (-1, -1), colors.black),
                ('FONTNAME', (0, 1), (-1, -1), 'Helvetica'),
                ('FONTSIZE', (0, 1), (-1, -1), 9),
                ('TOPPADDING', (0, 1), (-1, -1), 8),
                ('BOTTOMPADDING', (0, 1), (-1, -1), 8),
                ('LEFTPADDING', (0, 0), (-1, -1), 8),
                ('RIGHTPADDING', (0, 0), (-1, -1), 8),
                
                # Bordes
                ('GRID', (0, 0), (-1, -1), 0.5, colors.HexColor('#E2E8F0')),
                ('LINEBELOW', (0, 0), (-1, 0), 2, colors.HexColor('#1E40AF')),
                
                # Filas alternadas
                ('ROWBACKGROUNDS', (0, 1), (-1, -1), [colors.white, colors.HexColor('#F8FAFC')])
            ])
            
            tabla.setStyle(tabla_style)
            elements.append(tabla)
            elements.append(Spacer(1, 0.3*inch))
            
            # Total
            total_style = ParagraphStyle(
                'TotalStyle',
                parent=styles['Heading2'],
                fontSize=14,
                textColor=colors.HexColor('#1E293B'),
                alignment=2,  # Derecha
                spaceAfter=10
            )
            total_text = f"TOTAL: Bs {factura['total']:.2f}"
            total_para = Paragraph(total_text, total_style)
            elements.append(total_para)
            
            # Generar PDF
            doc.build(elements)
            
            DialogHelper.showinfo(
                "Exportación Exitosa",
                f"La factura se ha exportado correctamente a:\n{filename}"
            )
            
        except Exception as e:
            DialogHelper.showerror("Error al Exportar", f"No se pudo exportar la factura a PDF:\n{e}")
