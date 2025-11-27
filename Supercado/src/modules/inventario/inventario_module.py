"""
Módulo de Inventario - Sistema de Gestión de Supermercado
========================================================

Este módulo maneja la visualización del inventario completo,
mostrando todos los productos con su stock disponible y
productos agregados recientemente.

Autor: Sistema de Supermercado
Versión: 1.0.0
"""

import tkinter as tk
from tkinter import ttk, filedialog
from datetime import datetime, timedelta
from utils.helpers import DialogHelper
import os

# Importaciones opcionales para exportación
REPORTLAB_AVAILABLE = False
OPENPYXL_AVAILABLE = False

try:
    from reportlab.lib import colors
    from reportlab.lib.pagesizes import letter, A4
    from reportlab.platypus import SimpleDocTemplate, Table, TableStyle, Paragraph, Spacer
    from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
    from reportlab.lib.units import inch
    REPORTLAB_AVAILABLE = True
except ImportError:
    REPORTLAB_AVAILABLE = False

try:
    from openpyxl import Workbook
    from openpyxl.styles import Font, Alignment, PatternFill, Border, Side
    OPENPYXL_AVAILABLE = True
except ImportError:
    OPENPYXL_AVAILABLE = False


class InventarioModule:
    """
    Módulo de inventario que maneja la interfaz y lógica de visualización del inventario.
    """
    
    def __init__(self, sistema):
        """
        Inicializa el módulo de inventario.
        Args:
            sistema: Referencia al sistema principal
        """
        self.sistema = sistema
        self.db_manager = sistema.db_manager
        self.tree_inventario = None
        self.entry_buscar = None
        self.label_estadisticas = None
    
    def mostrar_interfaz(self):
        """Muestra la interfaz de gestión de inventario"""
        self.sistema.section_title.config(text="Inventario de Productos")
        
        # Limpiar área dinámica
        for widget in self.sistema.area_dinamica.winfo_children():
            widget.destroy()
        
        # Frame principal
        frame = ttk.Frame(self.sistema.area_dinamica, style='Card.TFrame', padding=16)
        frame.grid(row=0, column=0, sticky='nsew')
        frame.columnconfigure(0, weight=1)
        frame.rowconfigure(2, weight=1)
        
        # Frame de controles
        self._crear_controles(frame)
        
        # Frame de estadísticas
        self._crear_estadisticas(frame)
        
        # Frame de tabla
        self._crear_tabla_inventario(frame)
        
        # Cargar datos
        self._cargar_inventario()
    
    def _crear_controles(self, parent):
        """Crea los controles de búsqueda y exportación"""
        frame_controles = ttk.Frame(parent, style='Card.TFrame')
        frame_controles.grid(row=0, column=0, sticky='ew', pady=(0, 12))
        frame_controles.columnconfigure(1, weight=1)
        
        # Búsqueda
        ttk.Label(frame_controles, text="🔍 Buscar:", font=('Segoe UI', 10)).grid(
            row=0, column=0, padx=(0, 8), sticky='w')
        
        self.entry_buscar = ttk.Entry(frame_controles, font=('Segoe UI', 10), width=30)
        self.entry_buscar.grid(row=0, column=1, padx=(0, 12), sticky='ew')
        self.entry_buscar.bind('<KeyRelease>', lambda e: self._buscar_productos())
        
        # Botón limpiar búsqueda
        ttk.Button(frame_controles, text="🗑 Limpiar", style='Advertencia.TButton',
                  command=self._limpiar_busqueda, width=10).grid(row=0, column=2, padx=(0, 12))
        
        # Botón exportar a PDF
        ttk.Button(frame_controles, text="📄 Exportar PDF", style='Info.TButton',
                  command=self._exportar_pdf, width=14).grid(row=0, column=3, padx=(0, 8))
        
        # Botón exportar a Excel
        ttk.Button(frame_controles, text="📊 Exportar Excel", style='Info.TButton',
                  command=self._exportar_excel, width=14).grid(row=0, column=4, padx=(0, 12))
        
        # Botón actualizar
        ttk.Button(frame_controles, text="🔄 Actualizar", style='Info.TButton',
                  command=self._cargar_inventario, width=12).grid(row=0, column=5)
    
    def _crear_estadisticas(self, parent):
        """Crea el frame de estadísticas"""
        frame_stats = ttk.Frame(parent, style='Card.TFrame')
        frame_stats.grid(row=1, column=0, sticky='ew', pady=(0, 12))
        
        # Obtener estadísticas
        productos = self.db_manager.get_products()
        total_productos = len(productos)
        productos_disponibles = sum(1 for p in productos if p[3] > 0)  # stock > 0
        productos_bajo_stock = sum(1 for p in productos if 0 < p[3] <= 10)  # stock <= 10
        productos_agotados = sum(1 for p in productos if p[3] == 0)
        
        # Calcular productos agregados recientemente (últimos 7 días)
        # Nota: Como no tenemos fecha de creación, usaremos una aproximación
        # basada en el ID del producto (asumiendo que IDs más altos son más recientes)
        productos_recientes = 0
        if productos:
            max_id = max(p[0] for p in productos)
            # Asumir que productos con ID > 80% del máximo son recientes
            umbral_id = max_id * 0.8
            productos_recientes = sum(1 for p in productos if p[0] > umbral_id)
        
        # Crear labels de estadísticas
        stats_text = (
            f"📦 Total: {total_productos} | "
            f"✓ Disponibles: {productos_disponibles} | "
            f"⚠ Bajo Stock: {productos_bajo_stock} | "
            f"✕ Agotados: {productos_agotados} | "
            f"🆕 Recientes: {productos_recientes}"
        )
        
        self.label_estadisticas = ttk.Label(
            frame_stats,
            text=stats_text,
            font=('Segoe UI', 10, 'bold'),
            style='TLabel'
        )
        self.label_estadisticas.pack(anchor='w', padx=8, pady=8)
    
    def _crear_tabla_inventario(self, parent):
        """Crea la tabla de inventario"""
        # Frame para la tabla
        frame_tabla = ttk.Frame(parent, style='Card.TFrame')
        frame_tabla.grid(row=2, column=0, sticky='nsew')
        frame_tabla.columnconfigure(0, weight=1)
        frame_tabla.rowconfigure(0, weight=1)
        
        # Treeview
        self.tree_inventario = ttk.Treeview(
            frame_tabla,
            columns=("ID", "Producto", "Categoría", "Stock", "Precio", "Estado", "Reciente"),
            show="headings",
            height=18
        )
        
        # Configurar columnas
        columnas = {
            "ID": {"width": 50, "anchor": "center"},
            "Producto": {"width": 250, "anchor": "w"},
            "Categoría": {"width": 150, "anchor": "w"},
            "Stock": {"width": 80, "anchor": "center"},
            "Precio": {"width": 100, "anchor": "e"},
            "Estado": {"width": 120, "anchor": "center"},
            "Reciente": {"width": 80, "anchor": "center"}
        }
        
        for col, opts in columnas.items():
            self.tree_inventario.heading(col, text=col)
            self.tree_inventario.column(col, width=opts["width"], anchor=opts["anchor"])
        
        # Scrollbars
        scrollbar_y = ttk.Scrollbar(frame_tabla, orient='vertical', command=self.tree_inventario.yview)
        scrollbar_x = ttk.Scrollbar(frame_tabla, orient='horizontal', command=self.tree_inventario.xview)
        self.tree_inventario.configure(yscrollcommand=scrollbar_y.set, xscrollcommand=scrollbar_x.set)
        
        # Grid
        self.tree_inventario.grid(row=0, column=0, sticky='nsew')
        scrollbar_y.grid(row=0, column=1, sticky='ns')
        scrollbar_x.grid(row=1, column=0, sticky='ew')
        
        # Configurar tags para colores
        self.tree_inventario.tag_configure('disponible', foreground='#10B981')
        self.tree_inventario.tag_configure('bajo_stock', foreground='#F59E0B')
        self.tree_inventario.tag_configure('agotado', foreground='#EF4444')
        self.tree_inventario.tag_configure('reciente', background='#EEF2FF')
    
    def _cargar_inventario(self):
        """Carga todos los productos en el inventario"""
        # Limpiar tabla
        for item in self.tree_inventario.get_children():
            self.tree_inventario.delete(item)
        
        try:
            productos = self.db_manager.get_products()
            
            if not productos:
                return
            
            # Calcular umbral para productos recientes
            max_id = max(p[0] for p in productos) if productos else 0
            umbral_id = max_id * 0.8 if max_id > 0 else 0
            
            # Aplicar filtros
            productos_filtrados = self._aplicar_filtros_internos(productos, umbral_id)
            
            # Insertar productos
            for producto in productos_filtrados:
                producto_id = producto[0]
                nombre = producto[1]
                precio = producto[2]
                stock = producto[3]
                categoria = producto[5] if len(producto) > 5 else "Sin categoría"
                
                # Determinar estado
                if stock == 0:
                    estado = "Agotado"
                    tag = 'agotado'
                elif stock <= 10:
                    estado = "Bajo Stock"
                    tag = 'bajo_stock'
                else:
                    estado = "Disponible"
                    tag = 'disponible'
                
                # Verificar si es reciente
                es_reciente = producto_id > umbral_id
                reciente_text = "Sí" if es_reciente else "No"
                
                # Tags combinados
                tags = [tag]
                if es_reciente:
                    tags.append('reciente')
                
                # Insertar en tabla
                self.tree_inventario.insert("", tk.END, values=(
                    producto_id,
                    nombre,
                    categoria or "Sin categoría",
                    stock,
                    f"Bs {precio:.2f}",
                    estado,
                    reciente_text
                ), tags=tuple(tags))
            
            # Actualizar estadísticas
            self._actualizar_estadisticas(productos_filtrados, max_id)
            
        except Exception as e:
            DialogHelper.showerror("Error", f"No se pudieron cargar los productos: {e}")
    
    def _aplicar_filtros_internos(self, productos, umbral_id):
        """Aplica el filtro de búsqueda a la lista de productos"""
        filtrados = productos
        
        # Solo filtro de búsqueda
        busqueda = self.entry_buscar.get().strip().lower() if self.entry_buscar else ""
        if busqueda:
            filtrados = [
                p for p in filtrados
                if busqueda in p[1].lower() or  # nombre
                   (p[5] and busqueda in p[5].lower()) or  # categoría
                   busqueda == str(p[0])  # ID
            ]
        
        return filtrados
    
    def _buscar_productos(self):
        """Busca productos mientras se escribe"""
        self._cargar_inventario()
    
    def _limpiar_busqueda(self):
        """Limpia la búsqueda y recarga"""
        if self.entry_buscar:
            self.entry_buscar.delete(0, tk.END)
        self._cargar_inventario()
    
    def _actualizar_estadisticas(self, productos, max_id):
        """Actualiza las estadísticas mostradas"""
        if not productos:
            self.label_estadisticas.config(text="No hay productos que mostrar")
            return
        
        total = len(productos)
        disponibles = sum(1 for p in productos if p[3] > 10)
        bajo_stock = sum(1 for p in productos if 0 < p[3] <= 10)
        agotados = sum(1 for p in productos if p[3] == 0)
        recientes = sum(1 for p in productos if p[0] > max_id * 0.8) if max_id > 0 else 0
        
        stats_text = (
            f"📦 Total: {total} | "
            f"✓ Disponibles: {disponibles} | "
            f"⚠ Bajo Stock: {bajo_stock} | "
            f"✕ Agotados: {agotados} | "
            f"🆕 Recientes: {recientes}"
        )
        
        self.label_estadisticas.config(text=stats_text)
    
    def _obtener_datos_tabla(self):
        """Obtiene los datos actuales de la tabla (filtrados)"""
        datos = []
        for item in self.tree_inventario.get_children():
            valores = self.tree_inventario.item(item, 'values')
            datos.append({
                'id': valores[0],
                'producto': valores[1],
                'categoria': valores[2],
                'stock': valores[3],
                'precio': valores[4],
                'estado': valores[5],
                'reciente': valores[6]
            })
        return datos
    
    def _exportar_pdf(self):
        """Exporta el inventario a PDF"""
        if not REPORTLAB_AVAILABLE:
            DialogHelper.showwarning(
                "Biblioteca Requerida",
                "Para exportar a PDF necesita instalar reportlab.\n\n"
                "Instale con: pip install reportlab"
            )
            return
        
        try:
            # Obtener datos
            datos = self._obtener_datos_tabla()
            
            if not datos:
                DialogHelper.showwarning("Sin Datos", "No hay datos para exportar.")
                return
            
            # Solicitar ubicación de guardado
            fecha_str = datetime.now().strftime("%Y%m%d_%H%M%S")
            filename = filedialog.asksaveasfilename(
                defaultextension=".pdf",
                filetypes=[("PDF", "*.pdf")],
                initialfile=f"inventario_{fecha_str}.pdf",
                title="Guardar Inventario como PDF"
            )
            
            if not filename:
                return
            
            # Crear documento PDF
            doc = SimpleDocTemplate(filename, pagesize=A4)
            elements = []
            
            # Estilos
            styles = getSampleStyleSheet()
            title_style = ParagraphStyle(
                'CustomTitle',
                parent=styles['Heading1'],
                fontSize=18,
                textColor=colors.HexColor('#1E293B'),
                spaceAfter=30,
                alignment=1  # Centrado
            )
            
            # Título
            title = Paragraph("Reporte de Inventario", title_style)
            elements.append(title)
            elements.append(Spacer(1, 0.2*inch))
            
            # Fecha
            fecha_text = f"Fecha: {datetime.now().strftime('%d/%m/%Y %H:%M:%S')}"
            fecha_para = Paragraph(fecha_text, styles['Normal'])
            elements.append(fecha_para)
            elements.append(Spacer(1, 0.2*inch))
            
            # Preparar datos de la tabla
            tabla_datos = [['ID', 'Producto', 'Categoría', 'Stock', 'Precio', 'Estado']]
            
            for item in datos:
                tabla_datos.append([
                    str(item['id']),
                    item['producto'],
                    item['categoria'],
                    str(item['stock']),
                    item['precio'],
                    item['estado']
                ])
            
            # Crear tabla
            tabla = Table(tabla_datos, colWidths=[0.5*inch, 2.5*inch, 1.5*inch, 0.8*inch, 1*inch, 1*inch])
            
            # Estilo de la tabla
            tabla_style = TableStyle([
                ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#3B82F6')),
                ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
                ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
                ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
                ('FONTSIZE', (0, 0), (-1, 0), 10),
                ('BOTTOMPADDING', (0, 0), (-1, 0), 12),
                ('BACKGROUND', (0, 1), (-1, -1), colors.beige),
                ('TEXTCOLOR', (0, 1), (-1, -1), colors.black),
                ('FONTNAME', (0, 1), (-1, -1), 'Helvetica'),
                ('FONTSIZE', (0, 1), (-1, -1), 9),
                ('GRID', (0, 0), (-1, -1), 1, colors.grey),
                ('ROWBACKGROUNDS', (0, 1), (-1, -1), [colors.white, colors.lightgrey])
            ])
            
            tabla.setStyle(tabla_style)
            elements.append(tabla)
            
            # Estadísticas
            elementos_stats = self._obtener_estadisticas_para_pdf()
            if elementos_stats:
                elements.append(Spacer(1, 0.3*inch))
                for stat in elementos_stats:
                    elements.append(stat)
            
            # Generar PDF
            doc.build(elements)
            
            DialogHelper.showinfo(
                "Exportación Exitosa",
                f"El inventario se ha exportado correctamente a:\n{filename}"
            )
            
        except Exception as e:
            DialogHelper.showerror("Error al Exportar", f"No se pudo exportar a PDF:\n{e}")
    
    def _exportar_excel(self):
        """Exporta el inventario a Excel"""
        if not OPENPYXL_AVAILABLE:
            DialogHelper.showwarning(
                "Biblioteca Requerida",
                "Para exportar a Excel necesita instalar openpyxl.\n\n"
                "Instale con: pip install openpyxl"
            )
            return
        
        try:
            # Obtener datos
            datos = self._obtener_datos_tabla()
            
            if not datos:
                DialogHelper.showwarning("Sin Datos", "No hay datos para exportar.")
                return
            
            # Solicitar ubicación de guardado
            fecha_str = datetime.now().strftime("%Y%m%d_%H%M%S")
            filename = filedialog.asksaveasfilename(
                defaultextension=".xlsx",
                filetypes=[("Excel", "*.xlsx")],
                initialfile=f"inventario_{fecha_str}.xlsx",
                title="Guardar Inventario como Excel"
            )
            
            if not filename:
                return
            
            # Crear libro de trabajo
            wb = Workbook()
            ws = wb.active
            ws.title = "Inventario"
            
            # Estilos
            header_fill = PatternFill(start_color="3B82F6", end_color="3B82F6", fill_type="solid")
            header_font = Font(bold=True, color="FFFFFF", size=11)
            border_style = Side(style='thin', color='000000')
            border = Border(left=border_style, right=border_style, top=border_style, bottom=border_style)
            
            # Encabezados
            headers = ['ID', 'Producto', 'Categoría', 'Stock', 'Precio', 'Estado', 'Reciente']
            for col_num, header in enumerate(headers, 1):
                cell = ws.cell(row=1, column=col_num)
                cell.value = header
                cell.fill = header_fill
                cell.font = header_font
                cell.alignment = Alignment(horizontal='center', vertical='center')
                cell.border = border
            
            # Datos
            for row_num, item in enumerate(datos, 2):
                ws.cell(row=row_num, column=1, value=item['id']).border = border
                ws.cell(row=row_num, column=2, value=item['producto']).border = border
                ws.cell(row=row_num, column=3, value=item['categoria']).border = border
                ws.cell(row=row_num, column=4, value=item['stock']).border = border
                ws.cell(row=row_num, column=5, value=item['precio']).border = border
                ws.cell(row=row_num, column=6, value=item['estado']).border = border
                ws.cell(row=row_num, column=7, value=item['reciente']).border = border
                
                # Color según estado
                if item['estado'] == 'Agotado':
                    ws.cell(row=row_num, column=6).fill = PatternFill(start_color="EF4444", end_color="EF4444", fill_type="solid")
                elif item['estado'] == 'Bajo Stock':
                    ws.cell(row=row_num, column=6).fill = PatternFill(start_color="F59E0B", end_color="F59E0B", fill_type="solid")
                else:
                    ws.cell(row=row_num, column=6).fill = PatternFill(start_color="10B981", end_color="10B981", fill_type="solid")
            
            # Ajustar ancho de columnas
            ws.column_dimensions['A'].width = 8
            ws.column_dimensions['B'].width = 30
            ws.column_dimensions['C'].width = 20
            ws.column_dimensions['D'].width = 10
            ws.column_dimensions['E'].width = 12
            ws.column_dimensions['F'].width = 15
            ws.column_dimensions['G'].width = 12
            
            # Agregar información adicional
            ws.cell(row=len(datos) + 3, column=1, value="Fecha de Exportación:").font = Font(bold=True)
            ws.cell(row=len(datos) + 3, column=2, value=datetime.now().strftime('%d/%m/%Y %H:%M:%S'))
            
            # Guardar
            wb.save(filename)
            
            DialogHelper.showinfo(
                "Exportación Exitosa",
                f"El inventario se ha exportado correctamente a:\n{filename}"
            )
            
        except Exception as e:
            DialogHelper.showerror("Error al Exportar", f"No se pudo exportar a Excel:\n{e}")
    
    def _obtener_estadisticas_para_pdf(self):
        """Obtiene las estadísticas formateadas para PDF"""
        try:
            productos = self.db_manager.get_products()
            total = len(productos)
            disponibles = sum(1 for p in productos if p[3] > 10)
            bajo_stock = sum(1 for p in productos if 0 < p[3] <= 10)
            agotados = sum(1 for p in productos if p[3] == 0)
            
            styles = getSampleStyleSheet()
            stats = []
            
            stats.append(Paragraph("<b>Estadísticas:</b>", styles['Heading2']))
            stats.append(Spacer(1, 0.1*inch))
            stats.append(Paragraph(f"Total de productos: {total}", styles['Normal']))
            stats.append(Paragraph(f"Disponibles: {disponibles}", styles['Normal']))
            stats.append(Paragraph(f"Bajo stock: {bajo_stock}", styles['Normal']))
            stats.append(Paragraph(f"Agotados: {agotados}", styles['Normal']))
            
            return stats
        except:
            return []

