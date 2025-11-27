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
    from reportlab.platypus import SimpleDocTemplate, Table, TableStyle, Paragraph, Spacer, HRFlowable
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
        """Crea los controles de búsqueda y exportación con diseño profesional"""
        frame_controles = ttk.Frame(parent, style='Card.TFrame')
        frame_controles.grid(row=0, column=0, sticky='ew', pady=(0, 12))
        frame_controles.columnconfigure(1, weight=1)
        
        # Frame de búsqueda
        frame_busqueda = ttk.Frame(frame_controles, style='Card.TFrame')
        frame_busqueda.grid(row=0, column=0, columnspan=3, sticky='ew', padx=(0, 16))
        frame_busqueda.columnconfigure(1, weight=1)
        
        ttk.Label(frame_busqueda, text="🔍", font=('Segoe UI', 12)).grid(
            row=0, column=0, padx=(0, 8), sticky='w')
        
        self.entry_buscar = ttk.Entry(frame_busqueda, font=('Segoe UI', 10), width=35)
        self.entry_buscar.grid(row=0, column=1, sticky='ew', padx=(0, 8))
        self.entry_buscar.bind('<KeyRelease>', lambda e: self._buscar_productos())
        
        ttk.Button(frame_busqueda, text="Limpiar", style='Secondary.TButton',
                  command=self._limpiar_busqueda, width=10).grid(row=0, column=2)
        
        # Frame de acciones
        frame_acciones = ttk.Frame(frame_controles, style='Card.TFrame')
        frame_acciones.grid(row=0, column=3, columnspan=3, sticky='e')
        
        ttk.Button(frame_acciones, text="📄 PDF", style='Info.TButton',
                  command=self._exportar_pdf, width=10).grid(row=0, column=0, padx=(0, 6))
        
        ttk.Button(frame_acciones, text="📊 Excel", style='Info.TButton',
                  command=self._exportar_excel, width=10).grid(row=0, column=1, padx=(0, 6))
        
        ttk.Button(frame_acciones, text="🔄", style='Info.TButton',
                  command=self._cargar_inventario, width=6).grid(row=0, column=2)
    
    def _crear_estadisticas(self, parent):
        """Crea el frame de estadísticas con diseño profesional"""
        frame_stats = ttk.Frame(parent, style='Card.TFrame')
        frame_stats.grid(row=1, column=0, sticky='ew', pady=(0, 12))
        frame_stats.columnconfigure(0, weight=1)
        
        # Frame interno con padding
        frame_interno = tk.Frame(frame_stats, bg='#FFFFFF', relief='flat')
        frame_interno.pack(fill='x', padx=0, pady=0)
        
        # Obtener estadísticas
        productos = self.db_manager.get_products()
        total_productos = len(productos)
        productos_disponibles = sum(1 for p in productos if p[3] > 0)  # stock > 0
        
        # Calcular productos agregados recientemente
        productos_recientes = 0
        if productos:
            max_id = max(p[0] for p in productos)
            umbral_id = max_id * 0.8
            productos_recientes = sum(1 for p in productos if p[0] > umbral_id)
        
        # Crear tarjetas de estadísticas con diseño profesional
        stats_container = tk.Frame(frame_interno, bg='#FFFFFF')
        stats_container.pack(fill='x', padx=16, pady=12)
        
        # Función para crear tarjeta
        def crear_tarjeta(parent, icono, valor, etiqueta, color_icono='#1E293B'):
            card = tk.Frame(parent, bg='#F8FAFC', relief='flat', bd=1)
            card.pack(side='left', padx=(0, 12), fill='both', expand=True)
            
            # Contenedor interno
            inner = tk.Frame(card, bg='#F8FAFC')
            inner.pack(fill='both', expand=True, padx=16, pady=14)
            
            # Icono
            tk.Label(inner, text=icono, font=('Segoe UI', 20), 
                    bg='#F8FAFC', fg=color_icono).pack(anchor='w', pady=(0, 4))
            
            # Valor
            tk.Label(inner, text=str(valor), font=('Segoe UI', 18, 'bold'),
                    bg='#F8FAFC', fg='#1E293B').pack(anchor='w', pady=(0, 2))
            
            # Etiqueta
            tk.Label(inner, text=etiqueta, font=('Segoe UI', 9),
                    bg='#F8FAFC', fg='#64748B').pack(anchor='w')
            
            return card
        
        # Crear tarjetas
        self.card_total = crear_tarjeta(stats_container, "📦", total_productos, "Total Productos", '#3B82F6')
        self.card_disponibles = crear_tarjeta(stats_container, "✓", productos_disponibles, "Disponibles", '#10B981')
        self.card_recientes = crear_tarjeta(stats_container, "🆕", productos_recientes, "Recientes", '#8B5CF6')
        
        # Label para actualización dinámica (mantener para compatibilidad)
        self.label_estadisticas = ttk.Label(
            frame_interno,
            text="",
            font=('Segoe UI', 9),
            style='TLabel'
        )
        self.label_estadisticas.pack_forget()  # Ocultar, solo para compatibilidad
    
    def _crear_tabla_inventario(self, parent):
        """Crea la tabla de inventario"""
        # Frame para la tabla
        frame_tabla = ttk.Frame(parent, style='Card.TFrame')
        frame_tabla.grid(row=2, column=0, sticky='nsew')
        frame_tabla.columnconfigure(0, weight=1)
        frame_tabla.rowconfigure(0, weight=1)
        
        # Treeview con diseño mejorado
        self.tree_inventario = ttk.Treeview(
            frame_tabla,
            columns=("ID", "Producto", "Categoría", "Stock", "Precio", "Estado"),
            show="headings",
            height=20
        )
        
        # Configurar columnas con mejor formato
        columnas = {
            "ID": {"width": 60, "anchor": "center"},
            "Producto": {"width": 280, "anchor": "w"},
            "Categoría": {"width": 160, "anchor": "w"},
            "Stock": {"width": 90, "anchor": "center"},
            "Precio": {"width": 110, "anchor": "e"},
            "Estado": {"width": 130, "anchor": "center"}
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
        self.tree_inventario.tag_configure('inactivo', foreground='#94A3B8')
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
                activo = producto[11] if len(producto) > 11 else 1  # activo es el último campo
                
                # Determinar estado (prioridad: inactivo > agotado > bajo stock > disponible)
                if activo == 0:
                    estado = "Inactivo"
                    tag = 'inactivo'
                elif stock == 0:
                    estado = "Agotado"
                    tag = 'agotado'
                elif stock <= 10:
                    estado = "Bajo Stock"
                    tag = 'bajo_stock'
                else:
                    estado = "Disponible"
                    tag = 'disponible'
                
                # Tags para colores
                tags = [tag]
                
                # Insertar en tabla con formato mejorado
                self.tree_inventario.insert("", tk.END, values=(
                    producto_id,
                    nombre,
                    categoria or "Sin categoría",
                    stock,
                    f"Bs {precio:,.2f}",
                    estado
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
        """Actualiza las estadísticas mostradas (método mantenido para compatibilidad)"""
        # Las estadísticas ahora se muestran en tarjetas visuales
        # Este método se mantiene para compatibilidad pero no hace nada visible
        pass
    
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
                'estado': valores[5]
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
            
            # Obtener estadísticas para el footer
            productos = self.db_manager.get_products()
            total_productos = len(productos)
            productos_disponibles = sum(1 for p in productos if p[3] > 0)
            
            # Crear documento PDF con función de footer
            def footer_canvas(canvas, doc):
                """Función para dibujar el footer con estadísticas"""
                # Obtener dimensiones de la página
                page_width, page_height = A4
                margin = 1 * inch
                
                # Posición del footer (1 cm desde abajo)
                footer_y = margin
                
                # Línea separadora
                canvas.setStrokeColor(colors.HexColor('#E2E8F0'))
                canvas.setLineWidth(1)
                canvas.line(margin, footer_y + 0.3*inch, page_width - margin, footer_y + 0.3*inch)
                
                # Texto del footer
                canvas.setFont('Helvetica', 9)
                canvas.setFillColor(colors.HexColor('#64748B'))
                
                # Resumen
                resumen_text = f"Resumen: Total de productos: {total_productos} | Productos disponibles: {productos_disponibles}"
                canvas.drawString(margin, footer_y, resumen_text)
                
                # Fecha en el footer (derecha)
                fecha_text = f"Fecha: {datetime.now().strftime('%d/%m/%Y %H:%M:%S')}"
                text_width = canvas.stringWidth(fecha_text, 'Helvetica', 9)
                canvas.drawString(page_width - margin - text_width, footer_y, fecha_text)
            
            doc = SimpleDocTemplate(filename, pagesize=A4, 
                                   leftMargin=1*inch, rightMargin=1*inch,
                                   topMargin=1*inch, bottomMargin=1.2*inch)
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
            elements.append(Spacer(1, 0.15*inch))
            
            # Ya no mostramos la fecha aquí, va en el footer
            
            # Preparar datos de la tabla con formato mejorado
            tabla_datos = [['ID', 'Producto', 'Categoría', 'Stock', 'Precio', 'Estado']]
            
            for item in datos:
                # Extraer solo el número del precio (sin "Bs ")
                precio_limpio = item['precio'].replace('Bs ', '').replace(',', '')
                tabla_datos.append([
                    str(item['id']),
                    item['producto'],
                    item['categoria'],
                    str(item['stock']),
                    f"Bs {precio_limpio}",
                    item['estado']
                ])
            
            # Calcular anchos de columna proporcionales (A4 width = 8.27 inch)
            # Dejando márgenes laterales de 1 inch cada uno = 6.27 inch disponibles
            col_widths = [
                0.6*inch,   # ID
                2.8*inch,   # Producto
                1.4*inch,   # Categoría
                0.7*inch,   # Stock
                1.0*inch,   # Precio
                1.0*inch    # Estado
            ]
            
            # Crear tabla
            tabla = Table(tabla_datos, colWidths=col_widths, repeatRows=1)
            
            # Estilo de la tabla mejorado
            tabla_style = TableStyle([
                # Encabezado
                ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#3B82F6')),
                ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
                ('ALIGN', (0, 0), (-1, 0), 'CENTER'),
                ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
                ('FONTSIZE', (0, 0), (-1, 0), 11),
                ('BOTTOMPADDING', (0, 0), (-1, 0), 12),
                ('TOPPADDING', (0, 0), (-1, 0), 12),
                
                # Datos - alineación específica por columna
                ('ALIGN', (0, 1), (0, -1), 'CENTER'),  # ID centrado
                ('ALIGN', (1, 1), (1, -1), 'LEFT'),     # Producto izquierda
                ('ALIGN', (2, 1), (2, -1), 'LEFT'),     # Categoría izquierda
                ('ALIGN', (3, 1), (3, -1), 'CENTER'),   # Stock centrado
                ('ALIGN', (4, 1), (4, -1), 'RIGHT'),    # Precio derecha
                ('ALIGN', (5, 1), (5, -1), 'CENTER'),   # Estado centrado
                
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
            
            # Generar PDF con footer
            doc.build(elements, onFirstPage=footer_canvas, onLaterPages=footer_canvas)
            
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
            headers = ['ID', 'Producto', 'Categoría', 'Stock', 'Precio', 'Estado']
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
                
                # Color según estado
                estado_cell = ws.cell(row=row_num, column=6)
                if item['estado'] == 'Agotado':
                    estado_cell.fill = PatternFill(start_color="EF4444", end_color="EF4444", fill_type="solid")
                    estado_cell.font = Font(color="FFFFFF", bold=True)
                elif item['estado'] == 'Bajo Stock':
                    estado_cell.fill = PatternFill(start_color="F59E0B", end_color="F59E0B", fill_type="solid")
                    estado_cell.font = Font(color="FFFFFF", bold=True)
                else:
                    estado_cell.fill = PatternFill(start_color="10B981", end_color="10B981", fill_type="solid")
                    estado_cell.font = Font(color="FFFFFF", bold=True)
            
            # Ajustar ancho de columnas
            ws.column_dimensions['A'].width = 10
            ws.column_dimensions['B'].width = 35
            ws.column_dimensions['C'].width = 22
            ws.column_dimensions['D'].width = 12
            ws.column_dimensions['E'].width = 15
            ws.column_dimensions['F'].width = 18
            
            # Guardar
            wb.save(filename)
            
            DialogHelper.showinfo(
                "Exportación Exitosa",
                f"El inventario se ha exportado correctamente a:\n{filename}"
            )
            
        except Exception as e:
            DialogHelper.showerror("Error al Exportar", f"No se pudo exportar a Excel:\n{e}")
    
    def _obtener_estadisticas_para_pdf(self):
        """Obtiene las estadísticas formateadas para PDF (ya no se usa, se muestra en footer)"""
        # Este método ya no se usa, las estadísticas se muestran en el footer
        return []

