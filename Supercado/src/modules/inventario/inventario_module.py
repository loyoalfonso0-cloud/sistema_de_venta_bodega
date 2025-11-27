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
from tkinter import ttk
from datetime import datetime, timedelta
from utils.helpers import DialogHelper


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
        self.filtro_stock = tk.StringVar(value="todos")
        self.filtro_recientes = tk.BooleanVar(value=False)
    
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
        """Crea los controles de búsqueda y filtros"""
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
        
        # Filtro de stock
        ttk.Label(frame_controles, text="Filtro Stock:", font=('Segoe UI', 10)).grid(
            row=0, column=3, padx=(12, 8), sticky='w')
        
        combo_stock = ttk.Combobox(frame_controles, textvariable=self.filtro_stock,
                                   values=["todos", "disponible", "bajo", "agotado"],
                                   state='readonly', width=12, font=('Segoe UI', 10))
        combo_stock.grid(row=0, column=4, padx=(0, 12))
        combo_stock.bind('<<ComboboxSelected>>', lambda e: self._aplicar_filtros())
        
        # Checkbox productos recientes
        check_recientes = ttk.Checkbutton(frame_controles, text="Solo recientes (últimos 7 días)",
                                         variable=self.filtro_recientes,
                                         command=self._aplicar_filtros)
        check_recientes.grid(row=0, column=5, padx=(0, 12))
        
        # Botón actualizar
        ttk.Button(frame_controles, text="🔄 Actualizar", style='Info.TButton',
                  command=self._cargar_inventario, width=12).grid(row=0, column=6)
    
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
        """Aplica los filtros seleccionados a la lista de productos"""
        filtrados = productos
        
        # Filtro de stock
        filtro_stock = self.filtro_stock.get()
        if filtro_stock == "disponible":
            filtrados = [p for p in filtrados if p[3] > 10]
        elif filtro_stock == "bajo":
            filtrados = [p for p in filtrados if 0 < p[3] <= 10]
        elif filtro_stock == "agotado":
            filtrados = [p for p in filtrados if p[3] == 0]
        
        # Filtro de productos recientes
        if self.filtro_recientes.get():
            filtrados = [p for p in filtrados if p[0] > umbral_id]
        
        # Filtro de búsqueda
        busqueda = self.entry_buscar.get().strip().lower() if self.entry_buscar else ""
        if busqueda:
            filtrados = [
                p for p in filtrados
                if busqueda in p[1].lower() or  # nombre
                   (p[5] and busqueda in p[5].lower()) or  # categoría
                   busqueda == str(p[0])  # ID
            ]
        
        return filtrados
    
    def _aplicar_filtros(self):
        """Aplica los filtros y recarga la tabla"""
        self._cargar_inventario()
    
    def _buscar_productos(self):
        """Busca productos mientras se escribe"""
        self._cargar_inventario()
    
    def _limpiar_busqueda(self):
        """Limpia la búsqueda y recarga"""
        if self.entry_buscar:
            self.entry_buscar.delete(0, tk.END)
        self.filtro_stock.set("todos")
        self.filtro_recientes.set(False)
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

