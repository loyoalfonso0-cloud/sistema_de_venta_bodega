"""
Módulo de Productos - Sistema de Gestión de Supermercado
=======================================================

Este módulo maneja todas las funcionalidades relacionadas con la gestión
de productos, incluyendo CRUD completo y búsquedas.

Autor: Sistema de Supermercado
Versión: 2.1.0 (Corregida)
"""

import tkinter as tk
from tkinter import ttk, filedialog
from utils.helpers import DialogHelper
from typing import List, Dict, Any, Optional

# Se asume que estos módulos existen en tu proyecto
# from config.config import MESSAGES, VALIDATION_RULES
# from utils.helpers import ValidationHelper, ImageHelper, format_currency

# --- Clases de Ayuda (Simuladas para que el código sea ejecutable) ---
# En tu proyecto, usa tus propias clases de helpers.
class ValidationHelper:
    @staticmethod
    def validate_product_data(nombre, precio_str, stock_str):
        if not nombre:
            return False, "El nombre del producto no puede estar vacío."
        try:
            p = float(precio_str.replace(',', '.'))
            if p < 0:
                return False, "El precio no puede ser negativo."
        except ValueError:
            return False, "El formato del precio no es válido. Use un número."
        try:
            s = int(stock_str)
            if s < 0:
                return False, "El stock no puede ser negativo."
        except ValueError:
            return False, "El stock debe ser un número entero."
        return True, ""

# --------------------------------------------------------------------

class ProductosModule:
    """
    Módulo de productos que maneja la interfaz y lógica de gestión de productos.
    """
    
    def __init__(self, sistema):
        """
        Inicializa el módulo de productos.
        
        Args:
            sistema: Referencia al sistema principal
        """
        self.sistema = sistema
        self.db_manager = sistema.db_manager
        self.estilos = sistema.estilos
        
        # Variables de la interfaz
        self.tree_productos = None
        self.entry_buscar = None
    
    def mostrar_interfaz(self):
        """Muestra la interfaz de gestión de productos"""
        self.sistema.section_title.config(text="Gestión de Productos")
        
        frame = ttk.Frame(self.sistema.area_dinamica, style='Card.TFrame', padding=18)
        frame.grid(row=0, column=0, sticky='nsew')
        frame.columnconfigure(0, weight=1)
        frame.rowconfigure(0, weight=1)
        
        self._crear_tabla_productos(frame)
        self._crear_barra_busqueda(frame)
        self._crear_botones_accion(frame)
        
        self._cargar_productos()
    
    def _crear_tabla_productos(self, parent):
        """Crea la tabla de productos"""
        self.tree_productos = ttk.Treeview(
            parent, 
            columns=("ID", "Nombre", "Precio", "Stock", "Código Barras", "Categoría"), 
            show="headings", 
            height=15
        )
        
        columnas = {
            "ID": {"width": 60, "anchor": "center"},
            "Nombre": {"width": 180, "anchor": "w"},
            "Precio": {"width": 100, "anchor": "e"},
            "Stock": {"width": 80, "anchor": "center"},
            "Código Barras": {"width": 120, "anchor": "center"},
            "Categoría": {"width": 130, "anchor": "w"}
        }
        
        for col, config in columnas.items():
            self.tree_productos.heading(col, text=col)
            self.tree_productos.column(col, **config)
        
        sb_y = ttk.Scrollbar(parent, orient='vertical', command=self.tree_productos.yview)
        sb_x = ttk.Scrollbar(parent, orient='horizontal', command=self.tree_productos.xview)
        self.tree_productos.configure(yscrollcommand=sb_y.set, xscrollcommand=sb_x.set)
        
        self.tree_productos.grid(row=0, column=0, sticky='nsew')
        sb_y.grid(row=0, column=1, sticky='ns')
        sb_x.grid(row=1, column=0, sticky='ew')
        
        self.tree_productos.bind('<Double-Button-1>', lambda e: self._editar_producto())
        self.tree_productos.bind('<Delete>', lambda e: self._desactivar_producto())
    
    def _crear_barra_busqueda(self, parent):
        """Crea la barra de búsqueda"""
        frame_busqueda = ttk.Frame(parent)
        frame_busqueda.grid(row=2, column=0, columnspan=2, sticky='ew', pady=(10, 0))
        
        ttk.Label(frame_busqueda, text="Buscar:", font=('Inter', 10)).pack(side='left', padx=(0, 5))
        
        self.entry_buscar = ttk.Entry(frame_busqueda, font=('Inter', 10), width=30)
        self.entry_buscar.pack(side='left', padx=(0, 10))
        self.entry_buscar.bind('<KeyRelease>', lambda e: self._buscar_productos())
        
        ttk.Button(frame_busqueda, text="🗑 Limpiar", style='Advertencia.TButton',
                  command=self._limpiar_busqueda, width=10).pack(side='left', padx=(5, 0))
    
    def _crear_botones_accion(self, parent):
        """Crea los botones de acción con diseño mejorado"""
        btn_frame = ttk.Frame(parent)
        btn_frame.grid(row=3, column=0, columnspan=2, sticky='ew', pady=(10, 0))
        
        ttk.Button(btn_frame, text="➕ Añadir", style="Exito.TButton", 
                  command=self._abrir_formulario_producto, width=12).pack(side='left', padx=(0, 4))
        ttk.Button(btn_frame, text="✏️ Editar", style="Accent.TButton", 
                  command=self._editar_producto, width=10).pack(side='left', padx=(0, 4))
        ttk.Button(btn_frame, text="🚫 Desactivar", style="Peligro.TButton", 
                  command=self._desactivar_producto, width=12).pack(side='left', padx=(0, 4))
        ttk.Button(btn_frame, text="🔄 Actualizar", style="Info.TButton", 
                  command=self._cargar_productos, width=12).pack(side='left', padx=(0, 4))
    
    def _cargar_productos(self, productos=None):
        """
        Carga los productos en la tabla.
        Si no se proporcionan productos, los obtiene de la DB.
        """
        for item in self.tree_productos.get_children():
            self.tree_productos.delete(item)
        
        try:
            if productos is None:
                productos = self.db_manager.get_products()

            # Estructura de datos esperada de la DB:
            # producto[0]: id, producto[1]: nombre, producto[2]: precio_unitario,
            # producto[3]: stock, producto[4]: categoria_id, producto[5]: nombre_categoria, 
            # producto[6]: es_por_peso (bool), producto[7]: precio_por_kg, 
            # producto[8]: unidad_medida, producto[9]: codigo_barra
            for producto in productos:
                es_por_peso = producto[6]  # es_por_peso está en índice 6
                
                if es_por_peso:
                    precio_mostrar = f"Bs {producto[7]:.2f} / {producto[8]}" # Precio por kg
                    stock_mostrar = f"{producto[3]} {producto[8]}"
                else:
                    precio_mostrar = f"Bs {producto[2]:.2f}" # Precio unitario
                    stock_mostrar = str(producto[3])
                
                codigo_barra = producto[9] if producto[9] else "Sin código"
                
                self.tree_productos.insert("", tk.END, values=(
                    producto[0],
                    producto[1],
                    precio_mostrar,
                    stock_mostrar,
                    codigo_barra,
                    producto[5] or "Sin categoría" # nombre_categoria está en índice 5
                ))
        except Exception as e:
            DialogHelper.showerror("Error", f"No se pudieron cargar los productos: {e}")
    
    def _buscar_productos(self):
        """Busca productos según el texto ingresado"""
        texto = self.entry_buscar.get().strip().lower()
        
        if not texto:
            self._cargar_productos()
            return
        
        try:
            productos = self.db_manager.search_products(texto, 50)
            self._cargar_productos(productos) # Reutilizamos la función de carga
        except Exception as e:
            DialogHelper.showerror("Error", f"Error en la búsqueda: {e}")

    def _limpiar_busqueda(self):
        """Limpia la búsqueda y muestra todos los productos"""
        if self.entry_buscar:
            self.entry_buscar.delete(0, tk.END)
        self._cargar_productos()
    
    def _abrir_formulario_producto(self, producto_id=None):
        """Abre el formulario para añadir/editar producto"""
        ventana = tk.Toplevel(self.sistema.root)
        ventana.title("Añadir Producto" if producto_id is None else "Editar Producto")
        ventana.geometry("450x550")
        ventana.grab_set()
        ventana.resizable(False, False)
        ventana.transient(self.sistema.root)
        
        # Centrar la ventana
        from utils.helpers import DialogHelper
        DialogHelper.centrar_ventana(ventana, self.sistema.root)

        frame_principal = ttk.Frame(ventana, padding=20)
        frame_principal.pack(expand=True, fill="both")
        
        var_nombre = tk.StringVar()
        var_precio = tk.StringVar(value='0.0')
        var_stock = tk.StringVar()
        var_codigo_barra = tk.StringVar()
        var_categoria_id = tk.IntVar()
        var_es_por_peso = tk.BooleanVar(value=False)
        var_precio_por_kg = tk.StringVar(value='0.0')
        var_unidad_medida = tk.StringVar(value='unidad')
        
        # Cargar datos para edición
        if producto_id is not None:
            try:
                producto = self.db_manager.get_product_by_id(producto_id)
                if producto:
                    # Estructura: id, nombre, precio, stock, cat_nombre, es_por_peso, precio_por_kg, unidad_medida, codigo_barra
                    var_nombre.set(producto[1])
                    
                    # Establecer los valores según si es por peso o no
                    if bool(producto[5]):  # Si es_por_peso es True
                        var_es_por_peso.set(True)
                        var_precio_por_kg.set(f"{float(producto[6]):.2f}")
                        if float(var_precio.get()) == 0.0:
                            var_precio.set("")
                    else:
                        var_es_por_peso.set(False)
                        var_precio.set(f"{float(producto[2]):.2f}")
                        if float(var_precio_por_kg.get()) == 0.0:
                            var_precio_por_kg.set("")

                    var_stock.set(str(int(producto[3])))
                    var_codigo_barra.set(producto[8] if producto[8] else '')
                    var_unidad_medida.set(producto[7] if producto[7] else 'unidad')
            except Exception as e:
                DialogHelper.showerror("Error", f"No se pudo cargar el producto: {e}")
                ventana.destroy()
                return

        # --- Creación de campos del formulario ---
        
        # Nombre
        self._crear_campo_formulario(frame_principal, "Nombre:", var_nombre, 0)
        
        # Stock
        self._crear_campo_formulario(frame_principal, "Stock:", var_stock, 1)
        
        # Código de Barras (Opcional)
        ttk.Label(frame_principal, text="Código de Barras (Opcional):", font=('Inter', 10)).grid(row=2, column=0, sticky='w', pady=(10, 5))
        frame_codigo = ttk.Frame(frame_principal)
        frame_codigo.grid(row=2, column=1, sticky='ew', pady=(10, 5))
        frame_codigo.columnconfigure(0, weight=1)
        
        entry_codigo = ttk.Entry(frame_codigo, textvariable=var_codigo_barra, font=('Inter', 10))
        entry_codigo.grid(row=0, column=0, sticky='ew', padx=(0, 5))
        
        def generar_codigo():
            if producto_id is None:  # Solo para productos nuevos
                # Generar un código temporal que se actualizará después de guardar
                import random
                codigo_temp = f"TEMP{random.randint(100000, 999999)}"
                var_codigo_barra.set(codigo_temp)
        
        ttk.Button(frame_codigo, text="🎲 Generar", command=generar_codigo, width=10).grid(row=0, column=1, padx=(5, 0))

        # Categoría (Combobox)
        ttk.Label(frame_principal, text="Categoría:", font=('Inter', 10)).grid(row=3, column=0, sticky='w', pady=(10, 5))
        categorias = self.db_manager.get_categories() # Asume que retorna [(id, nombre), ...]
        nombre_a_id = {cat[1]: cat[0] for cat in categorias}
        combo_categoria = ttk.Combobox(frame_principal, textvariable=tk.StringVar(), state="readonly", font=('Inter', 10))
        combo_categoria['values'] = list(nombre_a_id.keys())
        combo_categoria.grid(row=3, column=1, sticky='ew', pady=(10, 5))
        
        def on_categoria_selected(event=None):
            nombre_cat = combo_categoria.get()
            if nombre_cat in nombre_a_id:
                var_categoria_id.set(nombre_a_id[nombre_cat])
        combo_categoria.bind('<<ComboboxSelected>>', on_categoria_selected)
        
        # Venta por peso (Checkbox)
        check_por_peso = ttk.Checkbutton(frame_principal, text="Vender por peso (kg)", variable=var_es_por_peso)
        check_por_peso.grid(row=4, column=0, columnspan=2, sticky='w', pady=(15, 5))

        # Precio por Unidad
        label_precio = ttk.Label(frame_principal, text="Precio por Unidad (Bs):", font=('Inter', 10))
        label_precio.grid(row=5, column=0, sticky='w', pady=(5, 5))
        entry_precio = ttk.Entry(frame_principal, textvariable=var_precio, font=('Inter', 10))
        entry_precio.grid(row=5, column=1, sticky='ew', pady=(5, 5))

        # Precio por KG
        label_precio_kg = ttk.Label(frame_principal, text="Precio por KG (Bs):", font=('Inter', 10))
        label_precio_kg.grid(row=6, column=0, sticky='w', pady=(5, 5))
        entry_precio_kg = ttk.Entry(frame_principal, textvariable=var_precio_por_kg, font=('Inter', 10))
        entry_precio_kg.grid(row=6, column=1, sticky='ew', pady=(5, 5))
        
        # Lógica para habilitar/deshabilitar campos de precio
        def toggle_campos_peso(*args):
            if var_es_por_peso.get():
                entry_precio.config(state='disabled')
                label_precio.config(state='disabled')
                entry_precio_kg.config(state='normal')
                label_precio_kg.config(state='normal')
                var_unidad_medida.set('kg')
            else:
                entry_precio.config(state='normal')
                label_precio.config(state='normal')
                entry_precio_kg.config(state='disabled')
                label_precio_kg.config(state='disabled')
                var_unidad_medida.set('unidad')
        
        var_es_por_peso.trace_add("write", toggle_campos_peso)
        
        # Configuración inicial de campos y categoría
        toggle_campos_peso() # Llamada inicial para establecer el estado correcto
        if producto_id and producto:
            cat_nombre_actual = producto[5]
            if cat_nombre_actual in nombre_a_id:
                combo_categoria.set(cat_nombre_actual)
                var_categoria_id.set(nombre_a_id[cat_nombre_actual])
        elif categorias:
            combo_categoria.current(0)
            on_categoria_selected()

        # Botones de acción
        frame_botones = ttk.Frame(frame_principal)
        frame_botones.grid(row=7, column=0, columnspan=2, pady=(16, 0), sticky='ew')
        
        ttk.Button(frame_botones, text="💾 Guardar", style="Exito.TButton",
                   command=lambda: self._guardar_producto(
                       ventana, producto_id, var_nombre, var_precio, var_stock, 
                       var_categoria_id, var_es_por_peso, var_precio_por_kg, var_unidad_medida, var_codigo_barra
                   ), width=14).pack(side='right', padx=(8, 0))
        
        ttk.Button(frame_botones, text="✕ Cancelar", style="Peligro.TButton",
                  command=ventana.destroy, width=14).pack(side='right')
        
        frame_principal.columnconfigure(1, weight=1)

    def _crear_campo_formulario(self, parent, label, variable, row):
        """Crea un campo de entrada de texto en el formulario."""
        ttk.Label(parent, text=label, font=('Inter', 10)).grid(row=row, column=0, sticky='w', pady=(10, 5))
        ttk.Entry(parent, textvariable=variable, font=('Inter', 10)).grid(row=row, column=1, sticky='ew', pady=(10, 5))

    def _guardar_producto(self, ventana, producto_id, var_nombre, var_precio, 
                      var_stock, var_categoria_id, var_es_por_peso, 
                      var_precio_por_kg, var_unidad_medida, var_codigo_barra):
        """
        Valida y guarda el producto en la base de datos con la lógica correcta.
        """
        def parse_float(value_str):
            if not value_str or not value_str.strip(): return 0.0
            return float(value_str.strip().replace(',', '.'))

        nombre = var_nombre.get().strip()
        stock_str = var_stock.get().strip()
        codigo_barra = var_codigo_barra.get().strip() or None
        categoria_id = var_categoria_id.get()
        es_por_peso = var_es_por_peso.get()

        # Determinar precios y validar el campo correcto
        precio_final = 0.0
        precio_kg_final = 0.0
        precio_a_validar = "0.0"
        unidad = 'unidad'

        if es_por_peso:
            precio_kg_final = parse_float(var_precio_por_kg.get())
            precio_a_validar = var_precio_por_kg.get()
            unidad = 'kg'
            # Para productos por peso, el precio unitario se deja en 0.0
        else:
            # Para productos normales, el precio unitario es obligatorio
            precio_final = parse_float(var_precio.get())
            precio_a_validar = var_precio.get()
            unidad = 'unidad'
        
        is_valid, error_msg = ValidationHelper.validate_product_data(nombre, precio_a_validar, stock_str)
        if not is_valid:
            DialogHelper.showerror("Error de Validación", error_msg, parent=ventana)
            return
        
        if not categoria_id or categoria_id == 0:
            DialogHelper.showerror("Error", "Debe seleccionar una categoría válida.", parent=ventana)
            return

        try:
            stock = int(stock_str)
            if producto_id is None:
                # Generar código de barras automático si no se proporcionó
                if not codigo_barra or codigo_barra.startswith('TEMP'):
                    # Se generará después de obtener el ID del producto
                    codigo_barra = None
                
                self.db_manager.add_product(
                    nombre, precio_final, stock, categoria_id, 
                    es_por_peso, precio_kg_final, unidad, codigo_barra
                )
                
                # NO generar códigos de barras automáticamente
                # El usuario debe ingresar manualmente los códigos de barras cuando sea necesario
                # Todos los productos (por peso y por unidad) quedan sin código si no se especifica
                
                DialogHelper.showinfo("Éxito", f"Producto '{nombre}' añadido correctamente.")
            else:
                self.db_manager.update_product(
                    producto_id, nombre, precio_final, stock, categoria_id,
                    es_por_peso, precio_kg_final, unidad, codigo_barra
                )
                DialogHelper.showinfo("Éxito", f"Producto '{nombre}' actualizado correctamente.")
            ventana.destroy()
            self._cargar_productos()
        except Exception as e:
            DialogHelper.showerror("Error", f"No se pudo guardar el producto: {e}", parent=ventana)
    
    def _editar_producto(self):
        """Edita el producto seleccionado en la tabla."""
        seleccion = self.tree_productos.selection()
        if not seleccion:
            DialogHelper.showwarning("Selección Requerida", "Por favor, seleccione un producto para editar.")
            return
        
        producto_id = self.tree_productos.item(seleccion[0])['values'][0]
        self._abrir_formulario_producto(producto_id)
    
    def _eliminar_producto(self):
        """Elimina el producto seleccionado (deprecated - usar _desactivar_producto)"""
        self._desactivar_producto()
    
    def _desactivar_producto(self):
        """Desactiva el producto seleccionado de la tabla."""
        seleccion = self.tree_productos.selection()
        if not seleccion:
            DialogHelper.showwarning("Selección Requerida", "Por favor, seleccione un producto para desactivar.")
            return
        
        item = self.tree_productos.item(seleccion[0])
        producto_id = item['values'][0]
        producto_nombre = item['values'][1]
        
        if not DialogHelper.askyesno("Confirmar Desactivación", 
                                 f"¿Está seguro de que desea desactivar el producto '{producto_nombre}'?\n\n"
                                 "El producto aparecerá como inactivo en el inventario."):
            return
        
        try:
            self.db_manager.desactivar_producto(producto_id)
            DialogHelper.showinfo("Éxito", f"✅ Producto '{producto_nombre}' desactivado correctamente.")
            self._cargar_productos()
        except Exception as e:
            import traceback
            error_detalle = traceback.format_exc()
            print(f"Error detallado al desactivar producto: {error_detalle}")
            DialogHelper.showerror("Error", f"No se pudo desactivar el producto: {str(e)}")

    # --- Otras funciones del módulo (sin cambios) ---
    def obtener_producto_seleccionado(self):
        seleccion = self.tree_productos.selection()
        if not seleccion: return None
        producto_id = self.tree_productos.item(seleccion[0])['values'][0]
        try:
            return self.db_manager.get_product_by_id(producto_id)
        except Exception as e:
            print(f"Error al obtener producto: {e}")
            return None
    
    def actualizar_tabla(self):
        self._cargar_productos()
    
    def buscar_producto_por_nombre(self, nombre):
        try:
            return self.db_manager.get_product_by_name(nombre)
        except Exception as e:
            print(f"Error al buscar producto: {e}")
            return None
    
    def obtener_productos_con_stock(self):
        try:
            return self.db_manager.get_products_with_stock()
        except Exception as e:
            print(f"Error al obtener productos con stock: {e}")
            return []
    
    def actualizar_stock_producto(self, producto_id, nueva_cantidad):
        try:
            producto = self.db_manager.get_product_by_id(producto_id)
            if producto:
                # Asume que update_product puede actualizar solo algunos campos,
                # o que se le pasan todos los campos originales.
                self.db_manager.update_product(
                    producto_id, producto[1], producto[2], nueva_cantidad, 
                    producto[5], producto[6], producto[7], producto[8]
                )
                return True
        except Exception as e:
            print(f"Error al actualizar stock: {e}")
        return False