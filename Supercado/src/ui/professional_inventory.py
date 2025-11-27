"""
Interfaz Profesional de Inventario
==================================

Este módulo proporciona una interfaz moderna y profesional para el sistema
de gestión de inventario del supermercado.

Autor: Sistema de Supermercado
Versión: 3.0.0 - Diseño Profesional
"""

import tkinter as tk
from tkinter import ttk
from utils.helpers import DialogHelper
from typing import Dict, List, Optional, Callable
import math
from datetime import datetime
from config.config import get_colors, FONTS, BUTTON_STYLES, ICONS, get_icon, MESSAGES
from .components import ModernCard, StatsCard, ProductCard, ModernSearchBar, ModernButton

class ProfessionalInventoryInterface(tk.Frame):
    """
    Interfaz profesional para el sistema de inventario.
    """
    
    def __init__(self, parent, **kwargs):
        super().__init__(parent, **kwargs)
        self.colors = get_colors()
        self.products = []
        self.filtered_products = []
        self.selected_product = None
        self.on_product_save = None
        self.on_product_delete = None
        self._create_widgets()
        self._load_sample_products()
    
    def _create_widgets(self):
        """Crea los widgets de la interfaz de inventario"""
        self.configure(background=self.colors['BACKGROUND'])
        
        # Frame principal con scroll
        main_canvas = tk.Canvas(self, background=self.colors['BACKGROUND'])
        scrollbar = ttk.Scrollbar(self, orient="vertical", command=main_canvas.yview)
        self.scrollable_frame = tk.Frame(main_canvas, background=self.colors['BACKGROUND'])
        
        self.scrollable_frame.bind(
            "<Configure>",
            lambda e: main_canvas.configure(scrollregion=main_canvas.bbox("all"))
        )
        
        main_canvas.create_window((0, 0), window=self.scrollable_frame, anchor="nw")
        main_canvas.configure(yscrollcommand=scrollbar.set)
        
        # Layout principal
        main_canvas.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")
        
        # Header con estadísticas
        self._create_header()
        
        # Sección de búsqueda y filtros
        self._create_search_section()
        
        # Lista de productos
        self._create_products_section()
        
        # Formulario de producto
        self._create_product_form()
        
        # Botones de acción
        self._create_action_buttons()
    
    def _create_header(self):
        """Crea el header con estadísticas"""
        header_frame = tk.Frame(self.scrollable_frame, background=self.colors['BACKGROUND'])
        header_frame.pack(fill='x', padx=20, pady=20)
        
        # Título principal
        title_label = tk.Label(header_frame, text="Gestión de Inventario",
                              font=FONTS['TITLE'],
                              background=self.colors['BACKGROUND'],
                              foreground=self.colors['PRIMARY'])
        title_label.pack(anchor='w', pady=(0, 20))
        
        # Estadísticas en tarjetas
        stats_frame = tk.Frame(header_frame, background=self.colors['BACKGROUND'])
        stats_frame.pack(fill='x')
        
        # Tarjeta de total de productos
        total_products_card = StatsCard(stats_frame, 
                                       title="Total de Productos",
                                       value="0",
                                       icon=get_icon('PRODUCTS'),
                                       color="PRIMARY")
        total_products_card.pack(side='left', fill='x', expand=True, padx=(0, 10))
        
        # Tarjeta de productos con stock bajo
        low_stock_card = StatsCard(stats_frame,
                                  title="Stock Bajo",
                                  value="0",
                                  icon=get_icon('WARNING'),
                                  color="WARNING")
        low_stock_card.pack(side='left', fill='x', expand=True, padx=(0, 10))
        
        # Tarjeta de valor total del inventario
        inventory_value_card = StatsCard(stats_frame,
                                        title="Valor del Inventario",
                                        value="$0.00",
                                        icon=get_icon('MONEY'),
                                        color="SUCCESS")
        inventory_value_card.pack(side='left', fill='x', expand=True)
    
    def _create_search_section(self):
        """Crea la sección de búsqueda y filtros"""
        search_frame = tk.Frame(self.scrollable_frame, background=self.colors['BACKGROUND'])
        search_frame.pack(fill='x', padx=20, pady=10)
        
        # Título de la sección
        section_title = tk.Label(search_frame, text="Buscar y Filtrar Productos",
                                font=FONTS['CARD_TITLE'],
                                background=self.colors['BACKGROUND'],
                                foreground=self.colors['TEXT_PRIMARY'])
        section_title.pack(anchor='w', pady=(0, 15))
        
        # Barra de búsqueda
        self.search_bar = ModernSearchBar(search_frame, 
                                         placeholder="Buscar productos por nombre, categoría o código...",
                                         on_search=self._on_product_search)
        self.search_bar.pack(fill='x')
        
        # Filtros adicionales
        filters_frame = tk.Frame(search_frame, background=self.colors['BACKGROUND'])
        filters_frame.pack(fill='x', pady=(15, 0))
        
        # Filtro por categoría
        category_label = tk.Label(filters_frame, text="Categoría:",
                                 font=FONTS['SUBTITLE'],
                                 background=self.colors['BACKGROUND'],
                                 foreground=self.colors['TEXT_PRIMARY'])
        category_label.pack(side='left', padx=(0, 10))
        
        self.category_var = tk.StringVar(value="Todas")
        category_combo = ttk.Combobox(filters_frame, textvariable=self.category_var,
                                     values=["Todas", "Alimentos", "Bebidas", "Limpieza", "Higiene Personal", "Electrónicos"],
                                     font=FONTS['PRIMARY'], state="readonly")
        category_combo.pack(side='left', padx=(0, 20))
        category_combo.bind('<<ComboboxSelected>>', self._on_category_filter)
        
        # Filtro por stock
        stock_label = tk.Label(filters_frame, text="Stock:",
                              font=FONTS['SUBTITLE'],
                              background=self.colors['BACKGROUND'],
                              foreground=self.colors['TEXT_PRIMARY'])
        stock_label.pack(side='left', padx=(0, 10))
        
        self.stock_var = tk.StringVar(value="Todos")
        stock_combo = ttk.Combobox(filters_frame, textvariable=self.stock_var,
                                  values=["Todos", "Con Stock", "Stock Bajo", "Sin Stock"],
                                  font=FONTS['PRIMARY'], state="readonly")
        stock_combo.pack(side='left', padx=(0, 20))
        stock_combo.bind('<<ComboboxSelected>>', self._on_stock_filter)
        
        # Botón de limpiar filtros
        clear_filters_btn = ttk.Button(filters_frame, 
                                      text=f"{get_icon('REFRESH')} Limpiar Filtros",
                                      style=BUTTON_STYLES['GHOST'],
                                      command=self._clear_filters)
        clear_filters_btn.pack(side='right')
    
    def _create_products_section(self):
        """Crea la sección de lista de productos"""
        products_frame = tk.Frame(self.scrollable_frame, background=self.colors['BACKGROUND'])
        products_frame.pack(fill='x', padx=20, pady=20)
        
        # Header de la sección
        header_frame = tk.Frame(products_frame, background=self.colors['BACKGROUND'])
        header_frame.pack(fill='x', pady=(0, 15))
        
        # Título
        title_label = tk.Label(header_frame, text="Productos del Inventario",
                              font=FONTS['CARD_TITLE'],
                              background=self.colors['BACKGROUND'],
                              foreground=self.colors['TEXT_PRIMARY'])
        title_label.pack(side='left')
        
        # Botón de agregar producto
        add_btn = ttk.Button(header_frame, 
                            text=f"{get_icon('ADD')} Agregar Producto",
                            style=BUTTON_STYLES['SUCCESS'],
                            command=self._add_new_product)
        add_btn.pack(side='right')
        
        # Frame para productos (scrollable)
        self.products_canvas = tk.Canvas(products_frame, 
                                        background=self.colors['BACKGROUND'],
                                        height=400)
        products_scrollbar = ttk.Scrollbar(products_frame, orient="vertical", 
                                          command=self.products_canvas.yview)
        self.products_container = tk.Frame(self.products_canvas, background=self.colors['BACKGROUND'])
        
        self.products_container.bind(
            "<Configure>",
            lambda e: self.products_canvas.configure(scrollregion=self.products_canvas.bbox("all"))
        )
        
        self.products_canvas.create_window((0, 0), window=self.products_container, anchor="nw")
        self.products_canvas.configure(yscrollcommand=products_scrollbar.set)
        
        self.products_canvas.pack(side="left", fill="both", expand=True)
        products_scrollbar.pack(side="right", fill="y")
    
    def _create_product_form(self):
        """Crea el formulario de producto"""
        form_frame = tk.Frame(self.scrollable_frame, background=self.colors['BACKGROUND'])
        form_frame.pack(fill='x', padx=20, pady=20)
        
        # Título del formulario
        form_title = tk.Label(form_frame, text="Detalles del Producto",
                             font=FONTS['CARD_TITLE'],
                             background=self.colors['BACKGROUND'],
                             foreground=self.colors['TEXT_PRIMARY'])
        form_title.pack(anchor='w', pady=(0, 15))
        
        # Frame del formulario
        form_container = tk.Frame(form_frame, background=self.colors['CARD_BACKGROUND'],
                                 relief='flat', borderwidth=1,
                                 highlightbackground=self.colors['CARD_BORDER'],
                                 highlightthickness=1)
        form_container.pack(fill='x', padx=0, pady=0)
        
        # Campos del formulario
        fields_frame = tk.Frame(form_container, background=self.colors['CARD_BACKGROUND'])
        fields_frame.pack(fill='x', padx=20, pady=20)
        
        # Nombre del producto
        name_frame = tk.Frame(fields_frame, background=self.colors['CARD_BACKGROUND'])
        name_frame.pack(fill='x', pady=(0, 15))
        
        name_label = tk.Label(name_frame, text="Nombre del Producto:",
                             font=FONTS['SUBTITLE'],
                             background=self.colors['CARD_BACKGROUND'],
                             foreground=self.colors['TEXT_PRIMARY'])
        name_label.pack(anchor='w', pady=(0, 5))
        
        self.name_var = tk.StringVar()
        name_entry = tk.Entry(name_frame, textvariable=self.name_var,
                             font=FONTS['PRIMARY'],
                             background=self.colors['CARD_BACKGROUND'],
                             foreground=self.colors['TEXT_PRIMARY'],
                             relief='flat', borderwidth=1,
                             highlightbackground=self.colors['BORDER'],
                             highlightthickness=1)
        name_entry.pack(fill='x', pady=(0, 0))
        
        # Categoría
        category_frame = tk.Frame(fields_frame, background=self.colors['CARD_BACKGROUND'])
        category_frame.pack(fill='x', pady=(0, 15))
        
        category_label = tk.Label(category_frame, text="Categoría:",
                                 font=FONTS['SUBTITLE'],
                                 background=self.colors['CARD_BACKGROUND'],
                                 foreground=self.colors['TEXT_PRIMARY'])
        category_label.pack(anchor='w', pady=(0, 5))
        
        self.category_form_var = tk.StringVar()
        category_combo = ttk.Combobox(category_frame, textvariable=self.category_form_var,
                                     values=["Alimentos", "Bebidas", "Limpieza", "Higiene Personal", "Electrónicos", "Ropa", "Hogar", "Otros"],
                                     font=FONTS['PRIMARY'], state="readonly")
        category_combo.pack(fill='x')
        
        # Precio y Stock
        price_stock_frame = tk.Frame(fields_frame, background=self.colors['CARD_BACKGROUND'])
        price_stock_frame.pack(fill='x', pady=(0, 15))
        
        # Precio
        price_frame = tk.Frame(price_stock_frame, background=self.colors['CARD_BACKGROUND'])
        price_frame.pack(side='left', fill='x', expand=True, padx=(0, 10))
        
        price_label = tk.Label(price_frame, text="Precio ($):",
                              font=FONTS['SUBTITLE'],
                              background=self.colors['CARD_BACKGROUND'],
                              foreground=self.colors['TEXT_PRIMARY'])
        price_label.pack(anchor='w', pady=(0, 5))
        
        self.price_var = tk.StringVar()
        price_entry = tk.Entry(price_frame, textvariable=self.price_var,
                              font=FONTS['PRIMARY'],
                              background=self.colors['CARD_BACKGROUND'],
                              foreground=self.colors['TEXT_PRIMARY'],
                              relief='flat', borderwidth=1,
                              highlightbackground=self.colors['BORDER'],
                              highlightthickness=1)
        price_entry.pack(fill='x')
        
        # Stock
        stock_frame = tk.Frame(price_stock_frame, background=self.colors['CARD_BACKGROUND'])
        stock_frame.pack(side='right', fill='x', expand=True)
        
        stock_label = tk.Label(stock_frame, text="Stock:",
                              font=FONTS['SUBTITLE'],
                              background=self.colors['CARD_BACKGROUND'],
                              foreground=self.colors['TEXT_PRIMARY'])
        stock_label.pack(anchor='w', pady=(0, 5))
        
        self.stock_var_form = tk.StringVar()
        stock_entry = tk.Entry(stock_frame, textvariable=self.stock_var_form,
                              font=FONTS['PRIMARY'],
                              background=self.colors['CARD_BACKGROUND'],
                              foreground=self.colors['TEXT_PRIMARY'],
                              relief='flat', borderwidth=1,
                              highlightbackground=self.colors['BORDER'],
                              highlightthickness=1)
        stock_entry.pack(fill='x')
        
        # Descripción
        desc_frame = tk.Frame(fields_frame, background=self.colors['CARD_BACKGROUND'])
        desc_frame.pack(fill='x', pady=(0, 15))
        
        desc_label = tk.Label(desc_frame, text="Descripción:",
                             font=FONTS['SUBTITLE'],
                             background=self.colors['CARD_BACKGROUND'],
                             foreground=self.colors['TEXT_PRIMARY'])
        desc_label.pack(anchor='w', pady=(0, 5))
        
        self.desc_var = tk.StringVar()
        desc_entry = tk.Entry(desc_frame, textvariable=self.desc_var,
                             font=FONTS['PRIMARY'],
                             background=self.colors['CARD_BACKGROUND'],
                             foreground=self.colors['TEXT_PRIMARY'],
                             relief='flat', borderwidth=1,
                             highlightbackground=self.colors['BORDER'],
                             highlightthickness=1)
        desc_entry.pack(fill='x')
        
        # Botones del formulario
        form_buttons_frame = tk.Frame(fields_frame, background=self.colors['CARD_BACKGROUND'])
        form_buttons_frame.pack(fill='x', pady=(15, 0))
        
        # Botón de guardar
        save_btn = ttk.Button(form_buttons_frame, 
                             text=f"{get_icon('SAVE')} Guardar Producto",
                             style=BUTTON_STYLES['SUCCESS'],
                             command=self._save_product)
        save_btn.pack(side='left', padx=(0, 10))
        
        # Botón de cancelar
        cancel_btn = ttk.Button(form_buttons_frame, 
                               text=f"{get_icon('CLOSE')} Cancelar",
                               style=BUTTON_STYLES['GHOST'],
                               command=self._clear_form)
        cancel_btn.pack(side='left')
    
    def _create_action_buttons(self):
        """Crea los botones de acción"""
        buttons_frame = tk.Frame(self.scrollable_frame, background=self.colors['BACKGROUND'])
        buttons_frame.pack(fill='x', padx=20, pady=20)
        
        # Botón de exportar inventario
        export_btn = ttk.Button(buttons_frame, 
                               text=f"{get_icon('EXPORT')} Exportar Inventario",
                               style=BUTTON_STYLES['INFO'],
                               command=self._export_inventory)
        export_btn.pack(side='left', padx=(0, 10))
        
        # Botón de importar inventario
        import_btn = ttk.Button(buttons_frame, 
                               text=f"{get_icon('IMPORT')} Importar Inventario",
                               style=BUTTON_STYLES['INFO'],
                               command=self._import_inventory)
        import_btn.pack(side='left', padx=(0, 10))
        
        # Botón de generar reporte
        report_btn = ttk.Button(buttons_frame, 
                               text=f"{get_icon('REPORTS')} Generar Reporte",
                               style=BUTTON_STYLES['PRIMARY'],
                               command=self._generate_report)
        report_btn.pack(side='right')
    
    def _load_sample_products(self):
        """Carga productos de ejemplo"""
        self.products = [
            {'id': 1, 'nombre': 'Arroz Costeño', 'precio': 2.50, 'stock': 50, 'categoria': 'Alimentos', 'descripcion': 'Arroz de grano largo'},
            {'id': 2, 'nombre': 'Aceite de Oliva', 'precio': 8.99, 'stock': 30, 'categoria': 'Alimentos', 'descripcion': 'Aceite extra virgen'},
            {'id': 3, 'nombre': 'Leche Entera', 'precio': 1.25, 'stock': 100, 'categoria': 'Lácteos', 'descripcion': 'Leche fresca'},
            {'id': 4, 'nombre': 'Pan Integral', 'precio': 0.75, 'stock': 25, 'categoria': 'Panadería', 'descripcion': 'Pan de trigo integral'},
            {'id': 5, 'nombre': 'Manzanas Rojas', 'precio': 3.99, 'stock': 40, 'categoria': 'Frutas', 'descripcion': 'Manzanas frescas'},
            {'id': 6, 'nombre': 'Pollo Entero', 'precio': 12.50, 'stock': 15, 'categoria': 'Carnes', 'descripcion': 'Pollo fresco'},
            {'id': 7, 'nombre': 'Queso Manchego', 'precio': 6.75, 'stock': 20, 'categoria': 'Lácteos', 'descripcion': 'Queso curado'},
            {'id': 8, 'nombre': 'Aguacates', 'precio': 4.50, 'stock': 35, 'categoria': 'Frutas', 'descripcion': 'Aguacates maduros'},
            {'id': 9, 'nombre': 'Detergente Líquido', 'precio': 5.99, 'stock': 45, 'categoria': 'Limpieza', 'descripcion': 'Detergente para ropa'},
            {'id': 10, 'nombre': 'Shampoo', 'precio': 4.25, 'stock': 60, 'categoria': 'Higiene Personal', 'descripcion': 'Shampoo para cabello normal'}
        ]
        
        self.filtered_products = self.products.copy()
        self._update_products_display()
    
    def _update_products_display(self):
        """Actualiza la visualización de productos"""
        # Limpiar productos existentes
        for widget in self.products_container.winfo_children():
            widget.destroy()
        
        if not self.filtered_products:
            # Mostrar mensaje de no productos
            no_products_label = tk.Label(self.products_container, 
                                        text="No se encontraron productos que coincidan con los filtros.",
                                        font=FONTS['SECONDARY'],
                                        background=self.colors['BACKGROUND'],
                                        foreground=self.colors['TEXT_SECONDARY'])
            no_products_label.pack(pady=20)
            return
        
        # Crear tarjetas de productos
        for product in self.filtered_products:
            product_card = ProductCard(self.products_container, 
                                     product_data=product,
                                     on_edit=self._edit_product,
                                     on_delete=self._delete_product)
            product_card.pack(fill='x', pady=5)
    
    def _on_product_search(self, search_term):
        """Maneja la búsqueda de productos"""
        self._apply_filters()
    
    def _on_category_filter(self, event):
        """Maneja el filtro por categoría"""
        self._apply_filters()
    
    def _on_stock_filter(self, event):
        """Maneja el filtro por stock"""
        self._apply_filters()
    
    def _apply_filters(self):
        """Aplica todos los filtros"""
        search_term = self.search_bar.search_entry.get().lower()
        category_filter = self.category_var.get()
        stock_filter = self.stock_var.get()
        
        self.filtered_products = []
        
        for product in self.products:
            # Filtro de búsqueda
            if search_term and search_term not in product['nombre'].lower():
                continue
            
            # Filtro de categoría
            if category_filter != "Todas" and product['categoria'] != category_filter:
                continue
            
            # Filtro de stock
            if stock_filter == "Con Stock" and product['stock'] <= 0:
                continue
            elif stock_filter == "Stock Bajo" and product['stock'] > 10:
                continue
            elif stock_filter == "Sin Stock" and product['stock'] > 0:
                continue
            
            self.filtered_products.append(product)
        
        self._update_products_display()
    
    def _clear_filters(self):
        """Limpia todos los filtros"""
        self.search_bar.search_entry.delete(0, tk.END)
        self.category_var.set("Todas")
        self.stock_var.set("Todos")
        self.filtered_products = self.products.copy()
        self._update_products_display()
    
    def _add_new_product(self):
        """Agrega un nuevo producto"""
        self.selected_product = None
        self._clear_form()
        DialogHelper.showinfo("Nuevo Producto", "Complete los datos del nuevo producto")
    
    def _edit_product(self, product_data):
        """Edita un producto existente"""
        self.selected_product = product_data
        self._load_product_to_form(product_data)
        DialogHelper.showinfo("Editar Producto", f"Editando: {product_data['nombre']}")
    
    def _delete_product(self, product_data):
        """Elimina un producto"""
        if DialogHelper.askyesno("Eliminar Producto", 
                              f"¿Está seguro de que desea eliminar '{product_data['nombre']}'?"):
            self.products = [p for p in self.products if p['id'] != product_data['id']]
            self._apply_filters()
            DialogHelper.showinfo("Producto Eliminado", 
                              f"Se eliminó '{product_data['nombre']}' del inventario")
    
    def _load_product_to_form(self, product_data):
        """Carga los datos de un producto al formulario"""
        self.name_var.set(product_data.get('nombre', ''))
        self.category_form_var.set(product_data.get('categoria', ''))
        self.price_var.set(str(product_data.get('precio', '')))
        self.stock_var_form.set(str(product_data.get('stock', '')))
        self.desc_var.set(product_data.get('descripcion', ''))
    
    def _clear_form(self):
        """Limpia el formulario"""
        self.selected_product = None
        self.name_var.set('')
        self.category_form_var.set('')
        self.price_var.set('')
        self.stock_var_form.set('')
        self.desc_var.set('')
    
    def _save_product(self):
        """Guarda el producto"""
        # Validar campos requeridos
        if not self.name_var.get().strip():
            DialogHelper.showerror("Error", "El nombre del producto es requerido")
            return
        
        if not self.price_var.get().strip():
            DialogHelper.showerror("Error", "El precio es requerido")
            return
        
        if not self.stock_var_form.get().strip():
            DialogHelper.showerror("Error", "El stock es requerido")
            return
        
        try:
            precio = float(self.price_var.get())
            stock = int(self.stock_var_form.get())
        except ValueError:
            DialogHelper.showerror("Error", "El precio y stock deben ser números válidos")
            return
        
        product_data = {
            'nombre': self.name_var.get().strip(),
            'categoria': self.category_form_var.get(),
            'precio': precio,
            'stock': stock,
            'descripcion': self.desc_var.get().strip()
        }
        
        if self.selected_product:
            # Actualizar producto existente
            product_data['id'] = self.selected_product['id']
            for i, product in enumerate(self.products):
                if product['id'] == self.selected_product['id']:
                    self.products[i] = product_data
                    break
            DialogHelper.showinfo("Producto Actualizado", 
                              f"Se actualizó '{product_data['nombre']}' exitosamente")
        else:
            # Crear nuevo producto
            product_data['id'] = max([p['id'] for p in self.products], default=0) + 1
            self.products.append(product_data)
            DialogHelper.showinfo("Producto Creado", 
                              f"Se creó '{product_data['nombre']}' exitosamente")
        
        self._clear_form()
        self._apply_filters()
    
    def _export_inventory(self):
        """Exporta el inventario"""
        DialogHelper.showinfo("Exportar Inventario", "Funcionalidad de exportación en desarrollo")
    
    def _import_inventory(self):
        """Importa el inventario"""
        DialogHelper.showinfo("Importar Inventario", "Funcionalidad de importación en desarrollo")
    
    def _generate_report(self):
        """Genera un reporte del inventario"""
        total_products = len(self.products)
        low_stock_products = len([p for p in self.products if p['stock'] < 10])
        total_value = sum(p['precio'] * p['stock'] for p in self.products)
        
        report = f"""
Reporte de Inventario:
- Total de Productos: {total_products}
- Productos con Stock Bajo: {low_stock_products}
- Valor Total del Inventario: ${total_value:.2f}
- Fecha del Reporte: {datetime.now().strftime('%d/%m/%Y %H:%M')}
        """
        
        DialogHelper.showinfo("Reporte de Inventario", report) 