"""
Módulo del Cajero - Sistema de Gestión de Supermercado
=====================================================

Este módulo maneja todas las funcionalidades relacionadas con el cajero,
incluyendo la creación de facturas, gestión del carrito y procesamiento de pagos.

Autor: Sistema de Supermercado
Versión: 2.0.1
"""

import tkinter as tk
from tkinter import ttk, filedialog, simpledialog
from datetime import datetime
from typing import List, Dict, Any, Optional

from config.config import (
    PAYMENT_METHODS, MESSAGES, DEBOUNCE_AUTOCOMPLETE, 
    DEBOUNCE_TASA, DEBOUNCE_VUELTO, MIN_SEARCH_CHARS, MAX_SEARCH_RESULTS
)
from utils.helpers import DialogHelper
from utils.helpers import (
    ImageHelper, PrintHelper, FileHelper, ValidationHelper,
    format_currency, truncate_text, is_valid_id
)

class CajeroModule:
    """
    Módulo del cajero que maneja la interfaz y lógica de facturación.
    """
    
    def __init__(self, sistema):
        """
        Inicializa el módulo del cajero.
        
        Args:
            sistema: Referencia al sistema principal
        """
        self.sistema = sistema
        self.db_manager = sistema.db_manager
        self.estilos = sistema.estilos
        
        # Variables de la interfaz
        self.entry_buscar = None
        self.entry_cantidad = None
        self.entry_tasa_dolar = None
        self.entry_recibido = None
        self.entry_recibido_bs = None
        self.listbox_productos = None
        self.label_total_bs = None
        self.label_vuelto_usd = None
        self.label_vuelto_bs = None
        self.label_falta_bs = None
        self.label_falta_usd = None
        self.frame_carrito_area = None
        self.label_sin_productos = None
        
        # Cache de productos
        self.productos_cache = {}
        self.productos_cache_completo = {}
        
        # Inicializar cache
        self._precargar_cache_productos()
    
    def _formatear_stock_limpio(self, stock, es_por_peso=False):
        """Formatea el stock de manera limpia, eliminando decimales innecesarios"""
        if es_por_peso:
            # Para productos por peso, eliminar decimales innecesarios
            if stock == int(stock):
                return f"{int(stock)}"
            else:
                # Usar hasta 2 decimales, pero eliminar ceros al final
                return f"{stock:.2f}".rstrip('0').rstrip('.')
        else:
            # Para productos por unidad, siempre mostrar como entero
            return str(int(stock))
    
    def mostrar_interfaz(self):
        """Muestra la interfaz del cajero"""
        # Recargar cache de productos al mostrar la interfaz para incluir cambios recientes
        self._precargar_cache_productos()
        # Actualizar título
        self.sistema.section_title.config(text="Crear Factura")
        
        # Configurar grid principal con 2 columnas
        self.sistema.area_dinamica.rowconfigure(0, weight=1)
        self.sistema.area_dinamica.columnconfigure(0, weight=2)  # Columna izquierda más ancha
        self.sistema.area_dinamica.columnconfigure(1, weight=1)  # Columna derecha
        
        # Crear columnas
        self._crear_columna_izquierda()
        self._crear_columna_derecha()
        
        # Inicializar variables
        self.sistema.carrito = []
        self.actualizar_carrito()
    
    def _crear_columna_izquierda(self):
        """Crea la columna izquierda para creación de factura"""
        frame_factura = ttk.Frame(self.sistema.area_dinamica, style='CajeroCard.TFrame')
        frame_factura.grid(row=0, column=0, sticky='nsew', padx=(0, 10), pady=0)
        frame_factura.rowconfigure(1, weight=1)
        frame_factura.columnconfigure(0, weight=1)
        
        # Título
        ttk.Label(frame_factura, text="Crear Factura", style='Subtitulo.TLabel').grid(
            row=0, column=0, sticky='w', padx=20, pady=(20, 15))
        
        # Frame para campos
        frame_campos = ttk.Frame(frame_factura)
        frame_campos.grid(row=1, column=0, sticky='nsew', padx=20, pady=(0, 20))
        frame_campos.columnconfigure(1, weight=1)
        
        self._crear_campos_entrada(frame_campos)
        self._crear_lista_productos(frame_campos)
        self._crear_area_carrito(frame_campos)
    
    def _crear_columna_derecha(self):
        """Crea la columna derecha para resumen de venta"""
        frame_resumen = ttk.Frame(self.sistema.area_dinamica, style='CajeroCard.TFrame')
        frame_resumen.grid(row=0, column=1, sticky='nsew', padx=(10, 0), pady=0)
        frame_resumen.columnconfigure(0, weight=1)
        
        # Título
        ttk.Label(frame_resumen, text="Resumen de Venta", style='Subtitulo.TLabel').grid(
            row=0, column=0, sticky='w', padx=20, pady=(20, 15))
        
        # Frame para detalles
        frame_detalles_venta = ttk.Frame(frame_resumen)
        frame_detalles_venta.grid(row=1, column=0, sticky='ew', padx=20, pady=(0, 20))
        frame_detalles_venta.columnconfigure(1, weight=1)
        
        self._crear_detalles_venta(frame_detalles_venta)
        self._crear_botones_accion(frame_resumen)
    
    def _crear_campos_entrada(self, parent):
        """Crea los campos de entrada para productos"""
        # Campo de fecha
        ttk.Label(parent, text="Fecha:", font=('Inter', 10)).grid(
            row=0, column=0, sticky='w', pady=(0, 8))
        fecha_actual = datetime.now().strftime("%d/%m/%Y")
        ttk.Label(parent, text=fecha_actual, font=('Inter', 10, 'bold')).grid(
            row=1, column=0, sticky='w', pady=(0, 15))
        
        # Campo de búsqueda de productos
        ttk.Label(parent, text="Escanear código o buscar producto:", font=('Inter', 10)).grid(
            row=2, column=0, sticky='w', pady=(0, 8))
        
        frame_busqueda_producto = ttk.Frame(parent)
        frame_busqueda_producto.grid(row=3, column=0, columnspan=2, sticky='ew', pady=(0, 15))
        frame_busqueda_producto.columnconfigure(0, weight=1)
        
        # Entry de búsqueda
        self.entry_buscar = ttk.Entry(frame_busqueda_producto, font=('Inter', 10))
        self.entry_buscar.grid(row=0, column=0, sticky='ew', padx=(0, 8))
        self.entry_buscar.bind('<KeyRelease>', lambda _: self._debounce_autocompletar())
        self.entry_buscar.bind('<Return>', lambda _: self.agregar_producto_rapido())
        
        # Placeholder
        self.entry_buscar.insert(0, "Buscar por ID, nombre o categoría...")
        self.entry_buscar.config(foreground='gray')
        
        def on_focus_in(event):
            if self.entry_buscar.get() == "Buscar por ID, nombre o categoría...":
                self.entry_buscar.delete(0, tk.END)
                self.entry_buscar.config(foreground='black')
        
        def on_focus_out(event):
            if not self.entry_buscar.get():
                self.entry_buscar.insert(0, "Buscar por ID, nombre o categoría...")
                self.entry_buscar.config(foreground='gray')
        
        self.entry_buscar.bind('<FocusIn>', on_focus_in)
        self.entry_buscar.bind('<FocusOut>', on_focus_out)
        
        # Campo de cantidad/peso
        ttk.Label(frame_busqueda_producto, text="Cantidad/Peso:", font=('Inter', 10)).grid(
            row=0, column=1, padx=(8, 4), pady=0)
        self.entry_cantidad = ttk.Entry(frame_busqueda_producto, width=8, font=('Inter', 10))
        self.entry_cantidad.grid(row=0, column=2, padx=(0, 8), pady=0)
        self.entry_cantidad.insert(0, "1")
        
        # Label para mostrar unidad
        self.label_unidad = ttk.Label(frame_busqueda_producto, text="unidad", font=('Inter', 9), foreground='gray')
        self.label_unidad.grid(row=0, column=3, padx=(2, 0), pady=0)
        
        # Botón de escanear mejorado
        btn_escanear = ttk.Button(frame_busqueda_producto, text="📷 Escanear", 
                                 style='Info.TButton', command=self._escanear_codigo_barras,
                                 width=12)
        btn_escanear.grid(row=0, column=4, padx=(5, 0))
        
        # Frame para botones de acción
        # Botones generales eliminados - ahora cada fila del carrito tiene sus propios controles
    
    def _crear_lista_productos(self, parent):
        """Crea la lista de productos sugeridos"""
        frame_lista_productos = ttk.Frame(parent)
        frame_lista_productos.grid(row=7, column=0, columnspan=2, sticky='ew', pady=(0, 15))
        frame_lista_productos.columnconfigure(0, weight=1)
        
        # Título de la lista
        ttk.Label(frame_lista_productos, text="Todos los Productos", 
                 font=('Inter', 10, 'bold'), 
                 foreground=self.estilos.get_color('PRIMARY')).grid(
            row=0, column=0, sticky='w', pady=(0, 8))
        
        # Frame para la lista con scrollbar
        frame_lista_contenedor = ttk.Frame(frame_lista_productos)
        frame_lista_contenedor.grid(row=1, column=0, sticky='ew')
        frame_lista_contenedor.columnconfigure(0, weight=1)
        
        # Lista de productos
        self.listbox_productos = tk.Listbox(
            frame_lista_contenedor, 
            height=6, 
            font=('Inter', 10), 
            relief="flat", 
            borderwidth=1, 
            bg='#ffffff', 
            selectbackground=self.estilos.get_color('PRIMARY'),
            selectforeground='white',
            activestyle='none',
            highlightthickness=1,
            highlightcolor=self.estilos.get_color('PRIMARY'),
            highlightbackground='#e0e0e0'
        )
        self.listbox_productos.grid(row=0, column=0, sticky='ew', padx=(0, 2))
        self.listbox_productos.bind('<<ListboxSelect>>', lambda _: self._agregar_producto_desde_lista())
        self.listbox_productos.bind('<Double-Button-1>', lambda _: self._agregar_producto_desde_lista())
        
        # Scrollbar
        scrollbar_productos = ttk.Scrollbar(frame_lista_contenedor, orient="vertical", 
                                           command=self.listbox_productos.yview)
        scrollbar_productos.grid(row=0, column=1, sticky='ns')
        self.listbox_productos.configure(yscrollcommand=scrollbar_productos.set)
        
        # Mensaje cuando no hay productos
        self.label_sin_productos = ttk.Label(
            frame_lista_productos, 
            text="", 
            font=('Inter', 10), 
            foreground='#666666'
        )
        self.label_sin_productos.grid(row=2, column=0, sticky='w', pady=(8, 0))
        
        # Cargar todos los productos al iniciar
        self._cargar_todos_los_productos()
    
    def _crear_area_carrito(self, parent):
        """Crea el área del carrito"""
        self.frame_carrito_area = ttk.Frame(parent, style='CajeroCard.TFrame')
        self.frame_carrito_area.grid(row=8, column=0, columnspan=2, sticky='nsew', pady=(0, 20))
        self.frame_carrito_area.rowconfigure(0, weight=1)
        self.frame_carrito_area.columnconfigure(0, weight=1)
        
        # Mostrar carrito vacío inicial
        self._mostrar_carrito_vacio()
    
    def _crear_detalles_venta(self, parent):
        """Crea los detalles de la venta"""
        # Tasa de cambio (solo para pagos en dólares)
        ttk.Label(parent, text="Tasa USD/BS:", font=('Inter', 10)).grid(
            row=0, column=0, sticky='w', pady=4)
        self.entry_tasa_dolar = ttk.Entry(parent, width=8, font=('Inter', 10))
        self.entry_tasa_dolar.insert(0, str(self.sistema.tasa_dolar))
        self.entry_tasa_dolar.grid(row=0, column=1, sticky='e', pady=4)
        self.entry_tasa_dolar.bind('<KeyRelease>', lambda _: self._debounce_tasa())
        
        # Separador
        ttk.Separator(parent, orient='horizontal').grid(row=1, column=0, columnspan=2, sticky='ew', pady=10)
        
        # Total Principal
        ttk.Label(parent, text="TOTAL:", font=('Inter', 12, 'bold')).grid(
            row=2, column=0, sticky='w', pady=4)
        self.label_total_bs = ttk.Label(parent, text="Bs 0,00", 
                                       font=('Inter', 12, 'bold'), 
                                       foreground=self.estilos.get_color('PRIMARY'))
        self.label_total_bs.grid(row=2, column=1, sticky='e', pady=4)
        
        # Eliminar label_total_usd ya que no se usa
        self.label_total_usd = None
        
        # Separador
        ttk.Separator(parent, orient='horizontal').grid(row=3, column=0, columnspan=2, sticky='ew', pady=10)
        
        # Recibido en Bolívares
        ttk.Label(parent, text="Recibido (Bs):", font=('Inter', 10)).grid(
            row=4, column=0, sticky='w', pady=4)
        self.entry_recibido_bs = ttk.Entry(parent, font=('Inter', 10))
        self.entry_recibido_bs.grid(row=4, column=1, sticky='ew', pady=4)
        self.entry_recibido_bs.bind('<KeyRelease>', lambda e: self._debounce_vuelto())
        
        # Recibido en Dólares
        ttk.Label(parent, text="Recibido (USD):", font=('Inter', 10)).grid(
            row=5, column=0, sticky='w', pady=4)
        self.entry_recibido = ttk.Entry(parent, font=('Inter', 10))
        self.entry_recibido.grid(row=5, column=1, sticky='ew', pady=4)
        self.entry_recibido.bind('<KeyRelease>', lambda e: self._debounce_vuelto())
        
        # Separador
        ttk.Separator(parent, orient='horizontal').grid(row=6, column=0, columnspan=2, sticky='ew', pady=10)
        
        # Vuelto Bs (solo se muestra si se paga en dólares)
        ttk.Label(parent, text="Vuelto (Bs):", font=('Inter', 10)).grid(
            row=7, column=0, sticky='w', pady=4)
        self.label_vuelto_bs = ttk.Label(parent, text="Bs 0,00", 
                                        font=('Inter', 10, 'bold'), 
                                        foreground=self.estilos.get_color('SUCCESS'))
        self.label_vuelto_bs.grid(row=7, column=1, sticky='e', pady=4)
        
        # Vuelto USD (solo se muestra si se paga en dólares)
        ttk.Label(parent, text="Vuelto (USD):", font=('Inter', 10)).grid(
            row=8, column=0, sticky='w', pady=4)
        self.label_vuelto_usd = ttk.Label(parent, text="$0.00", 
                                         font=('Inter', 10, 'bold'), 
                                         foreground=self.estilos.get_color('SUCCESS'))
        self.label_vuelto_usd.grid(row=8, column=1, sticky='e', pady=4)
        
        # Falta en Bolívares (si no alcanza el pago en dólares)
        ttk.Label(parent, text="Falta (Bs):", font=('Inter', 10)).grid(
            row=9, column=0, sticky='w', pady=4)
        self.label_falta_bs = ttk.Label(parent, text="Bs 0,00", 
                                     font=('Inter', 10, 'bold'), 
                                     foreground=self.estilos.get_color('DANGER'))
        self.label_falta_bs.grid(row=9, column=1, sticky='e', pady=4)
        
        # Falta en Dólares (si no alcanza el pago en dólares)
        ttk.Label(parent, text="Falta (USD):", font=('Inter', 10)).grid(
            row=10, column=0, sticky='w', pady=4)
        self.label_falta_usd = ttk.Label(parent, text="$0.00", 
                                         font=('Inter', 10, 'bold'), 
                                         foreground=self.estilos.get_color('DANGER'))
        self.label_falta_usd.grid(row=10, column=1, sticky='e', pady=4)
    
    def _crear_botones_accion(self, parent):
        """Crea los botones de acción"""
        frame_botones = ttk.Frame(parent)
        frame_botones.grid(row=2, column=0, sticky='ew', padx=20, pady=(0, 20))
        
        # Botones apilados verticalmente con iconos mejorados
        ttk.Button(frame_botones, text="✓ Generar Factura", style='Exito.TButton', 
                  command=self._generar_factura, width=18).pack(fill='x', pady=(0, 6))
        ttk.Button(frame_botones, text="👁 Vista Previa", style='Info.TButton', 
                  command=self._mostrar_vista_previa, width=18).pack(fill='x', pady=(0, 6))
        ttk.Button(frame_botones, text="🧹 Limpiar Todo", style='Advertencia.TButton', 
                  command=self._limpiar_todo, width=18).pack(fill='x')
    
    def _precargar_cache_productos(self):
        """Precarga todos los productos en cache para búsquedas más rápidas"""
        try:
            productos = self.db_manager.get_products_with_stock()
            
            # Cache completo para búsquedas exactas
            self.productos_cache_completo = {
                'todos': productos
            }
            
            # Cache por letras iniciales para autocompletado
            for producto in productos:
                nombre = producto[1].lower()
                for i in range(2, min(len(nombre) + 1, 6)):  # Cache hasta 5 caracteres
                    prefijo = nombre[:i]
                    if prefijo not in self.productos_cache:
                        self.productos_cache[prefijo] = []
                    self.productos_cache[prefijo].append(producto)
                     
        except Exception as e:
            print(f"Error al precargar cache: {e}")
            self.productos_cache = {}
            self.productos_cache_completo = {}
    
    def _debounce_autocompletar(self):
        """Debounce para autocompletar productos"""
        if hasattr(self.sistema, '_autocompletar_timer'):
            self.sistema.root.after_cancel(self.sistema._autocompletar_timer)
        self.sistema._autocompletar_timer = self.sistema.root.after(
            DEBOUNCE_AUTOCOMPLETE, self._autocompletar_productos)
    
    def _debounce_tasa(self):
        """Debounce para actualizar tasa"""
        if hasattr(self.sistema, '_tasa_timer'):
            self.sistema.root.after_cancel(self.sistema._tasa_timer)
        self.sistema._tasa_timer = self.sistema.root.after(
            DEBOUNCE_TASA, self._actualizar_tasa_tiempo_real)
    
    def _debounce_vuelto(self):
        """Debounce para calcular vuelto"""
        if hasattr(self.sistema, '_vuelto_timer'):
            self.sistema.root.after_cancel(self.sistema._vuelto_timer)
        self.sistema._vuelto_timer = self.sistema.root.after(
            DEBOUNCE_VUELTO, self._calcular_vuelto_automatico)
    
    def _cargar_todos_los_productos(self):
        """Carga todos los productos activos registrados en el sistema"""
        try:
            self.listbox_productos.delete(0, tk.END)
            
            # Obtener todos los productos activos
            if 'todos' in self.productos_cache_completo:
                productos = self.productos_cache_completo['todos']
            else:
                productos = self.db_manager.get_products()
            
            # Filtrar solo productos activos
            productos_activos = []
            for producto in productos:
                # Verificar si el producto está activo (activo está en el índice 11 si existe)
                activo = producto[11] if len(producto) > 11 else 1
                if activo == 1:  # Solo incluir productos activos
                    productos_activos.append(producto)
            
            if productos_activos:
                # Ocultar mensaje si hay productos
                if hasattr(self, 'label_sin_productos') and self.label_sin_productos:
                    self.label_sin_productos.config(text="")
                
                # Insertar todos los productos activos en la lista
                for producto in productos_activos:
                    categoria = producto[5] if len(producto) > 5 and producto[5] else "Sin categoría"
                    es_por_peso = producto[6] if len(producto) > 6 else False
                    precio_usd = producto[2] if len(producto) > 2 else 0.0
                    precio_por_kg = producto[7] if len(producto) > 7 else 0.0
                    stock = producto[3] if len(producto) > 3 else 0
                    unidad = producto[8] if len(producto) > 8 else 'unidad'
                    
                    # Formatear según tipo de producto
                    if es_por_peso:
                        stock_formateado = self._formatear_stock_limpio(stock, True)
                        self.listbox_productos.insert(tk.END, 
                            f"⚖️ {producto[0]} | {producto[1]} | Bs {precio_por_kg:.2f}/{unidad} | Stock: {stock_formateado} {unidad} | {categoria}")
                    else:
                        stock_formateado = self._formatear_stock_limpio(stock, False)
                        self.listbox_productos.insert(tk.END, 
                            f"📦 {producto[0]} | {producto[1]} | Bs {precio_usd:.2f} c/u | Stock: {stock_formateado} unid | {categoria}")
            else:
                # Mostrar mensaje si no hay productos
                if hasattr(self, 'label_sin_productos') and self.label_sin_productos:
                    self.label_sin_productos.config(text="No hay productos activos registrados en el sistema")
        except Exception as e:
            print(f"Error al cargar productos: {e}")
            if hasattr(self, 'label_sin_productos') and self.label_sin_productos:
                self.label_sin_productos.config(text=f"Error al cargar productos: {e}")
    
    def _autocompletar_productos(self):
        """Filtra productos según el texto ingresado, manteniendo todos visibles cuando no hay búsqueda"""
        texto = self.entry_buscar.get().strip()
        
        # No procesar si es el placeholder o está vacío - mostrar todos los productos
        if not texto or texto == "Buscar por ID, nombre o categoría...":
            self._cargar_todos_los_productos()
            return
        
        # Verificar si es un código de barras (formato típico: 8-13 dígitos o alfanumérico)
        if self._es_codigo_barras(texto):
            producto = self._buscar_por_codigo_barras(texto)
            if producto:
                # Agregar automáticamente al carrito sin limpiar la lista
                self._agregar_producto_por_codigo_barras(producto)
                # Mantener todos los productos visibles
                self._cargar_todos_los_productos()
                return
            else:
                # Si no se encuentra, mantener todos los productos visibles
                self._cargar_todos_los_productos()
                if hasattr(self, 'label_sin_productos') and self.label_sin_productos:
                    self.label_sin_productos.config(text=f"❌ Código de barras no encontrado: {texto}")
                return
        
        # Si es solo 1 carácter y es número, filtrar por ID
        if len(texto) == 1 and texto.isdigit():
            self._filtrar_por_id(texto)
            return
        
        # Si son 2 o más caracteres, filtrar por nombre, categoría, ID o código de barras
        if len(texto) >= MIN_SEARCH_CHARS:
            self._filtrar_multicriterio(texto)
            return
        
        # Si es menos de MIN_SEARCH_CHARS, mostrar todos los productos
        self._cargar_todos_los_productos()
    
    def _es_codigo_barras(self, texto):
        """Detecta si el texto ingresado es un código de barras"""
        # Códigos de barras típicos: 8-13 dígitos, o alfanuméricos de cierta longitud
        if len(texto) >= 8 and len(texto) <= 15:
            # Si es completamente numérico y tiene longitud de código de barras
            if texto.isdigit():
                return True
            # Si es alfanumérico y tiene formato de código de barras
            if texto.isalnum() and len(texto) >= 10:
                return True
        return False
    
    def _buscar_por_codigo_barras(self, codigo_barras):
        """Busca un producto por su código de barras"""
        try:
            # Buscar en cache primero
            if 'todos' in self.productos_cache_completo:
                for prod in self.productos_cache_completo['todos']:
                    if len(prod) > 8 and prod[8] == codigo_barras:  # codigo_barra está en índice 8
                        return prod
            
            # Si no está en cache, buscar en base de datos
            producto = self.db_manager.get_product_by_barcode(codigo_barras)
            return producto
        except Exception as e:
            print(f"Error al buscar por código de barras: {e}")
            return None
    
    def _agregar_producto_por_codigo_barras(self, producto):
        """Agrega automáticamente un producto al carrito cuando se escanea su código de barras"""
        try:
            # Limpiar campo de búsqueda y mostrar producto encontrado
            self.entry_buscar.delete(0, tk.END)
            self.entry_buscar.insert(0, producto[1])  # nombre del producto
            
            # Obtener cantidad del campo (por defecto 1)
            try:
                cantidad = float(self.entry_cantidad.get() or "1")
            except ValueError:
                cantidad = 1
            
            # Extraer información del producto
            producto_id, nombre_db, precio_usd, stock_actual = producto[:4]
            categoria_nombre = producto[4] if len(producto) > 4 else "Sin categoría"
            es_por_peso = producto[5] if len(producto) > 5 else False
            precio_por_kg = producto[6] if len(producto) > 6 else 0.0
            unidad_medida = producto[7] if len(producto) > 7 else 'unidad'
            
            # Validar stock
            if not es_por_peso and stock_actual < cantidad:
                DialogHelper.showwarning("Stock Insuficiente", 
                    f"Stock insuficiente para '{nombre_db}'. Disponible: {stock_actual}")
                return
            
            # Agregar al carrito automáticamente
            self._agregar_producto_al_carrito(producto_id, nombre_db, precio_usd, stock_actual, 
                                            categoria_nombre, cantidad, es_por_peso, 
                                            precio_por_kg, unidad_medida)
            
            # Limpiar campo de búsqueda para el siguiente escaneo
            self.entry_buscar.delete(0, tk.END)
            self.entry_cantidad.delete(0, tk.END)
            self.entry_cantidad.insert(0, "1")
            
            # Actualizar carrito
            self.actualizar_carrito()
            
            # Recargar todos los productos para mantener la lista visible
            self._cargar_todos_los_productos()
            
            # Mostrar mensaje de éxito
            if hasattr(self, 'label_sin_productos') and self.label_sin_productos:
                self.label_sin_productos.config(text=f"✅ Producto '{nombre_db}' agregado al carrito")
            
        except Exception as e:
            DialogHelper.showerror("Error", f"Error al agregar producto: {e}")
    
    def _agregar_producto_al_carrito(self, producto_id, nombre_db, precio_usd, stock_actual, 
                                   categoria_nombre, cantidad, es_por_peso, precio_por_kg, unidad_medida):
        """Método auxiliar para agregar un producto al carrito con todos los cálculos necesarios"""
        try:
            # Los precios ya están en bolívares directamente (no se multiplican por tasa)
            # Cálculos según tipo de producto
            if es_por_peso:
                precio_final_unitario_bs = precio_por_kg  # Ya está en bolívares
                total_item_bs = precio_final_unitario_bs * cantidad
            else:
                precio_final_unitario_bs = precio_usd  # Ya está en bolívares
                total_item_bs = precio_final_unitario_bs * cantidad
            
            # Crear item del carrito
            item_carrito = {
                'producto_id': producto_id,
                'nombre': nombre_db,
                'categoria': categoria_nombre or "Sin categoría",
                'cantidad': cantidad,
                'precio_base_bs': precio_final_unitario_bs,
                'monto_iva_bs': 0.0,
                'monto_igtf_bs': 0.0,
                'precio_final_bs': precio_final_unitario_bs, 
                'total_bs': total_item_bs,
                'es_por_peso': es_por_peso,
                'unidad_medida': unidad_medida,
                'metodo_pago_item': "Efectivo",
                'stock_actual': stock_actual
            }
            
            # Verificar si el producto ya está en el carrito para sumar cantidades
            producto_existente = None
            for i, item in enumerate(self.sistema.carrito):
                if item['producto_id'] == producto_id:
                    producto_existente = i
                    break
            
            if producto_existente is not None:
                # Si el producto ya existe, sumar la cantidad
                self.sistema.carrito[producto_existente]['cantidad'] += cantidad
                self.sistema.carrito[producto_existente]['total_bs'] += total_item_bs
            else:
                # Si es un producto nuevo, agregarlo al carrito
                self.sistema.agregar_al_carrito(item_carrito)
            
        except Exception as e:
            raise Exception(f"Error al procesar producto: {e}")
    
    def _mostrar_mensaje_busqueda(self, mensaje):
        """Muestra un mensaje en la etiqueta sin limpiar la lista"""
        if hasattr(self, 'label_sin_productos') and self.label_sin_productos:
            self.label_sin_productos.config(text=mensaje)
    
    def _filtrar_por_id(self, id_texto):
        """Filtra productos por ID, manteniendo la lista visible"""
        try:
            id_producto = int(id_texto)
            # Cargar todos los productos primero
            self._cargar_todos_los_productos()
            
            # Filtrar por ID (solo productos activos)
            # El cache usa get_products_with_stock que ya filtra activos
            productos_filtrados = []
            if 'todos' in self.productos_cache_completo:
                # Cache ya tiene solo productos activos (de get_products_with_stock)
                productos_filtrados = [
                    prod for prod in self.productos_cache_completo['todos']
                    if str(prod[0]) == id_texto
                ]
            else:
                # Si no hay cache, obtener y filtrar
                todos_productos = self.db_manager.get_products()
                productos_filtrados = [
                    prod for prod in todos_productos
                    if str(prod[0]) == id_texto and (prod[10] if len(prod) > 10 else 1) == 1
                ]
            
            # Si hay resultados filtrados, mostrar solo esos
            if productos_filtrados:
                self.listbox_productos.delete(0, tk.END)
                for producto in productos_filtrados:
                    # get_products_with_stock: id, nombre, precio, stock, categoria, es_por_peso, precio_por_kg, unidad
                    # get_products: id, nombre, precio, stock, categoria_id, categoria, es_por_peso, precio_por_kg, unidad, codigo_barra, activo
                    if len(producto) == 8:  # get_products_with_stock
                        categoria = producto[4] if len(producto) > 4 and producto[4] else "Sin categoría"
                        es_por_peso = producto[5] if len(producto) > 5 else False
                        precio_usd = producto[2] if len(producto) > 2 else 0.0
                        precio_por_kg = producto[6] if len(producto) > 6 else 0.0
                        stock = producto[3] if len(producto) > 3 else 0
                        unidad = producto[7] if len(producto) > 7 else 'unidad'
                    else:  # get_products
                        categoria = producto[5] if len(producto) > 5 and producto[5] else "Sin categoría"
                        es_por_peso = producto[6] if len(producto) > 6 else False
                        precio_usd = producto[2] if len(producto) > 2 else 0.0
                        precio_por_kg = producto[7] if len(producto) > 7 else 0.0
                        stock = producto[3] if len(producto) > 3 else 0
                        unidad = producto[8] if len(producto) > 8 else 'unidad'
                    
                    if es_por_peso:
                        stock_formateado = self._formatear_stock_limpio(stock, True)
                        self.listbox_productos.insert(tk.END, 
                            f"⚖️ {producto[0]} | {producto[1]} | Bs {precio_por_kg:.2f}/{unidad} | Stock: {stock_formateado} {unidad} | {categoria}")
                    else:
                        stock_formateado = self._formatear_stock_limpio(stock, False)
                        self.listbox_productos.insert(tk.END, 
                            f"📦 {producto[0]} | {producto[1]} | Bs {precio_usd:.2f} c/u | Stock: {stock_formateado} unid | {categoria}")
                
                if hasattr(self, 'label_sin_productos') and self.label_sin_productos:
                    self.label_sin_productos.config(text=f"✅ Encontrado: {len(productos_filtrados)} producto(s)")
            else:
                # Si no hay resultados, mantener todos los productos
                if hasattr(self, 'label_sin_productos') and self.label_sin_productos:
                    self.label_sin_productos.config(text=f"❌ No se encontró producto con ID: {id_texto}")
                
        except ValueError:
            self._cargar_todos_los_productos()
            if hasattr(self, 'label_sin_productos') and self.label_sin_productos:
                self.label_sin_productos.config(text="❌ ID inválido")
    
    def _filtrar_multicriterio(self, texto):
        """Filtra productos por nombre, categoría o ID, manteniendo la lista visible"""
        texto_lower = texto.lower()
        
        # Obtener todos los productos primero
        if 'todos' in self.productos_cache_completo:
            todos_productos = self.productos_cache_completo['todos']
        else:
            todos_productos = self.db_manager.get_products()
        
        # Filtrar productos (solo activos)
        productos_filtrados = []
        for prod in todos_productos:
            # Verificar que el producto esté activo
            # get_products_with_stock no tiene activo (ya filtrado), get_products sí
            if len(prod) > 10:  # get_products tiene activo en índice 10
                activo = prod[10] if len(prod) > 10 else 1
                if activo == 0:  # Saltar productos inactivos
                    continue
            
            # Buscar por ID (convertir a string para comparación)
            if str(prod[0]) == texto:
                productos_filtrados.append(prod)
            # Buscar por nombre
            elif texto_lower in prod[1].lower():
                productos_filtrados.append(prod)
            # Buscar por categoría (índice 4 para get_products_with_stock, índice 5 para get_products)
            categoria_idx = 4 if len(prod) == 8 else 5
            if len(prod) > categoria_idx and prod[categoria_idx] and texto_lower in prod[categoria_idx].lower():
                productos_filtrados.append(prod)
            # Buscar por código de barras (solo en get_products, índice 9)
            if len(prod) > 9 and prod[9] and texto in str(prod[9]):
                productos_filtrados.append(prod)
        
        # Limitar resultados si hay muchos
        if len(productos_filtrados) > MAX_SEARCH_RESULTS:
            productos_filtrados = productos_filtrados[:MAX_SEARCH_RESULTS]
        
        # Mostrar productos filtrados
        self.listbox_productos.delete(0, tk.END)
        if productos_filtrados:
            for producto in productos_filtrados:
                # Detectar estructura de datos
                if len(producto) == 8:  # get_products_with_stock
                    categoria = producto[4] if len(producto) > 4 and producto[4] else "Sin categoría"
                    es_por_peso = producto[5] if len(producto) > 5 else False
                    precio_usd = producto[2] if len(producto) > 2 else 0.0
                    precio_por_kg = producto[6] if len(producto) > 6 else 0.0
                    stock = producto[3] if len(producto) > 3 else 0
                    unidad = producto[7] if len(producto) > 7 else 'unidad'
                else:  # get_products
                    categoria = producto[5] if len(producto) > 5 and producto[5] else "Sin categoría"
                    es_por_peso = producto[6] if len(producto) > 6 else False
                    precio_usd = producto[2] if len(producto) > 2 else 0.0
                    precio_por_kg = producto[7] if len(producto) > 7 else 0.0
                    stock = producto[3] if len(producto) > 3 else 0
                    unidad = producto[8] if len(producto) > 8 else 'unidad'
                
                if es_por_peso:
                    stock_formateado = self._formatear_stock_limpio(stock, True)
                    self.listbox_productos.insert(tk.END, 
                        f"⚖️ {producto[0]} | {producto[1]} | Bs {precio_por_kg:.2f}/{unidad} | Stock: {stock_formateado} {unidad} | {categoria}")
                else:
                    stock_formateado = self._formatear_stock_limpio(stock, False)
                    self.listbox_productos.insert(tk.END, 
                        f"📦 {producto[0]} | {producto[1]} | Bs {precio_usd:.2f} c/u | Stock: {stock_formateado} unid | {categoria}")
            
            if hasattr(self, 'label_sin_productos') and self.label_sin_productos:
                self.label_sin_productos.config(text=f"✅ Encontrados: {len(productos_filtrados)} producto(s)")
        else:
            # Si no hay resultados, mostrar todos los productos
            self._cargar_todos_los_productos()
            if hasattr(self, 'label_sin_productos') and self.label_sin_productos:
                self.label_sin_productos.config(text=f"❌ No se encontraron productos para: '{texto}'")
    
    def _seleccionar_producto(self):
        """Selecciona un producto de la lista"""
        seleccion = self.listbox_productos.curselection()
        if not seleccion:
            return
            
        seleccionado_texto_completo = self.listbox_productos.get(seleccion[0])
        
        # Extraer el nombre del producto del texto seleccionado según el formato
        nombre_producto_busqueda = None
        
        if seleccionado_texto_completo.startswith("🆔 "):
            # Formato: "🆔 123 | Nombre Producto | $precio | Stock: X | Categoría"
            partes = seleccionado_texto_completo.split(" | ")
            if len(partes) >= 2:
                nombre_producto_busqueda = partes[1]
        elif seleccionado_texto_completo.startswith("📦 "):
            # Formato: "📦 Nombre Producto | $precio | Stock: X | Categoría"
            partes = seleccionado_texto_completo.split(" | ")
            if len(partes) >= 1:
                nombre_producto_busqueda = partes[0][2:]  # Remover "📦 "
        elif seleccionado_texto_completo.startswith("⚖️ "):
            # Formato para productos por peso: "⚖️ Nombre Producto | $precio/unidad | Stock: X | Categoría"
            partes = seleccionado_texto_completo.split(" | ")
            if len(partes) >= 1:
                # Puede tener ID al inicio o no
                texto_producto = partes[0][2:]  # Remover "⚖️ "
                if texto_producto.split()[0].isdigit():
                    # Tiene ID: "123 Nombre Producto"
                    nombre_producto_busqueda = " ".join(texto_producto.split()[1:])
                else:
                    # No tiene ID: "Nombre Producto"
                    nombre_producto_busqueda = texto_producto
        
        if not nombre_producto_busqueda:
            self._mostrar_mensaje_busqueda("❌ Error al extraer nombre del producto")
            return
        
        # Buscar el producto en cache primero
        producto_encontrado = None
        if 'todos' in self.productos_cache_completo:
            for prod in self.productos_cache_completo['todos']:
                if prod[1] == nombre_producto_busqueda:
                    producto_encontrado = prod
                    break
        
        # Si no está en cache, buscar en base de datos por nombre
        if not producto_encontrado:
            try:
                productos = self.db_manager.search_products(nombre_producto_busqueda, 1)
                if productos:
                    for prod in productos:
                        if prod[1] == nombre_producto_busqueda:
                            producto_encontrado = prod
                            break
            except Exception as e:
                print(f"Error al buscar producto por nombre: {e}")
        
        if producto_encontrado:
            self.entry_buscar.delete(0, tk.END)
            self.entry_buscar.insert(0, producto_encontrado[1]) 
            self.listbox_productos.delete(0, tk.END) 
            self._mostrar_mensaje_busqueda("✅ Producto seleccionado")
            
            # Actualizar unidad mostrada
            if len(producto_encontrado) > 7:
                es_por_peso = producto_encontrado[5] if len(producto_encontrado) > 5 else False
                unidad = producto_encontrado[7] if len(producto_encontrado) > 7 else 'unidad'
                if es_por_peso:
                    self.label_unidad.config(text=unidad, foreground='blue')
                else:
                    self.label_unidad.config(text='unidad', foreground='gray')
        else:
            self._mostrar_mensaje_busqueda(f"❌ No se pudo encontrar el producto: {nombre_producto_busqueda}")
    
    def _anadir_al_carrito(self):
        """Añade un producto al carrito"""
        producto_nombre_raw = self.entry_buscar.get()
        if not producto_nombre_raw.strip():
            DialogHelper.showerror("Error", "Debe seleccionar un producto.")
            return
            
        producto_nombre = producto_nombre_raw.strip()
        
        # Obtener cantidad/peso del campo
        try:
            cantidad_str = self.entry_cantidad.get()
            if not cantidad_str:
                cantidad = 1
            else:
                cantidad = float(cantidad_str)
            if cantidad <= 0:
                DialogHelper.showerror("Error", "La cantidad/peso debe ser mayor a 0.")
                return
        except ValueError:
            DialogHelper.showerror("Error", "Cantidad/peso inválido. Debe ser un número.")
            return
            
        # Buscar producto
        producto_encontrado = None
        if 'todos' in self.productos_cache_completo:
            for prod in self.productos_cache_completo['todos']:
                if prod[1].lower() == producto_nombre.lower():
                    producto_encontrado = prod
                    break
        
        # Si no está en cache, buscar en base de datos
        if not producto_encontrado:
            producto_encontrado = self.db_manager.get_product_by_name(producto_nombre)
            if producto_encontrado:
                producto_encontrado = producto_encontrado[:5]  # Solo los campos necesarios
        
        if not producto_encontrado:
            DialogHelper.showerror("Error", f"Producto '{producto_nombre}' no encontrado en la base de datos.")
            return
        
        producto_id, nombre_db, precio_usd, stock_actual, categoria_nombre = producto_encontrado[:5]
        es_por_peso = producto_encontrado[5] if len(producto_encontrado) > 5 else False
        precio_por_kg = producto_encontrado[6] if len(producto_encontrado) > 6 else 0.0
        unidad_medida = producto_encontrado[7] if len(producto_encontrado) > 7 else 'unidad'
        categoria_nombre = categoria_nombre or "Sin categoría"
        
        # Validar stock (para productos por peso, el stock puede ser ilimitado)
        if not es_por_peso and stock_actual < cantidad:
            DialogHelper.showerror("Error", f"Stock insuficiente para '{nombre_db}'. Disponible: {stock_actual}")
            return
        
        # Los precios ya están en bolívares directamente
        # Cálculos según tipo de producto
        if es_por_peso:
            precio_final_unitario_bs = precio_por_kg  # Ya está en bolívares
            total_item_bs = precio_final_unitario_bs * cantidad
        else:
            precio_final_unitario_bs = precio_usd  # Ya está en bolívares
            total_item_bs = precio_final_unitario_bs * cantidad
        
        # Agregar al carrito
        item_carrito = {
            'producto_id': producto_id,
            'nombre': nombre_db,
            'categoria': categoria_nombre,
            'cantidad': cantidad,
            'precio_base_bs': precio_final_unitario_bs,
            'monto_iva_bs': 0.0,
            'monto_igtf_bs': 0.0,
            'precio_final_bs': precio_final_unitario_bs, 
            'total_bs': total_item_bs,
            'es_por_peso': es_por_peso,
            'unidad_medida': unidad_medida,
            'metodo_pago_item': "Efectivo"
        }
        
        self.sistema.agregar_al_carrito(item_carrito)
        
        # Limpiar campos
        self.entry_buscar.delete(0, tk.END)
        self.entry_cantidad.delete(0, tk.END)
        self.entry_cantidad.insert(0, "1")
        self.listbox_productos.delete(0, tk.END)
    
    def _eliminar_del_carrito(self):
        """Elimina el último producto agregado al carrito"""
        if not self.sistema.carrito:
            DialogHelper.showinfo("Carrito Vacío", "No hay productos en el carrito para eliminar.")
            return
        
        # Eliminar el último producto agregado
        producto_eliminado = self.sistema.carrito.pop()
        self.actualizar_carrito()
        DialogHelper.showinfo("Éxito", f"Producto '{producto_eliminado['nombre']}' eliminado del carrito.")
    
    def actualizar_carrito(self):
        """Actualiza la visualización del carrito"""
        # Calcular totales (solo en bolívares)
        total_general_bs = self.sistema.obtener_total_carrito()
        
        # Actualizar labels del resumen de venta
        if self.label_total_bs:
            self.label_total_bs.config(text=f"Bs {total_general_bs:.2f}")
        
        # Actualizar área del carrito
        self._actualizar_area_carrito()
        
        # Calcular vuelto solo si se paga en dólares
        if self.entry_recibido and self.entry_recibido.get().strip():
            self._calcular_vuelto_automatico()
        else:
            # Si no hay dólares recibidos, limpiar vuelto y falta
            if self.label_vuelto_bs:
                self.label_vuelto_bs.config(text="Bs 0,00")
            if self.label_vuelto_usd:
                self.label_vuelto_usd.config(text="$0.00")
            if self.label_falta_bs:
                self.label_falta_bs.config(text="Bs 0,00")
            if self.label_falta_usd:
                self.label_falta_usd.config(text="$0.00")
    
    def _actualizar_area_carrito(self):
        """Actualiza el área visual del carrito"""
        if not self.frame_carrito_area:
            return
            
        # Limpiar el área del carrito
        for widget in self.frame_carrito_area.winfo_children():
            widget.destroy()
            
        if not self.sistema.carrito:
            self._mostrar_carrito_vacio()
        else:
            self._mostrar_productos_carrito()
    
    def _mostrar_carrito_vacio(self):
        """Muestra el carrito vacío"""
        ttk.Label(self.frame_carrito_area, text="🛒", font=('Inter', 48), 
                 foreground='#cccccc').grid(row=0, column=0, pady=(40, 10))
        ttk.Label(self.frame_carrito_area, text="Aún no hay productos en la factura.", 
                 font=('Inter', 10), foreground='#666666').grid(row=1, column=0, pady=(0, 5))
        ttk.Label(self.frame_carrito_area, text="Utiliza el campo de arriba para añadir.", 
                 font=('Inter', 9), foreground='#999999').grid(row=2, column=0, pady=(0, 40))
    
    def _mostrar_productos_carrito(self):
        """Muestra los productos en el carrito con controles de cantidad y diseño moderno"""
        ttk.Label(self.frame_carrito_area, text="Productos en la Factura", 
                 font=('Inter', 12, 'bold')).grid(row=0, column=0, columnspan=1, pady=(10, 15))
        
        frame_tabla = ttk.Frame(self.frame_carrito_area)
        frame_tabla.grid(row=1, column=0, sticky='ew', padx=10)
        frame_tabla.columnconfigure(0, weight=1)

        # Encabezados
        headers = ["Producto", "Cant.", "Precio", "Total", "", "", ""]
        for col, text in enumerate(headers):
            ttk.Label(frame_tabla, text=text, font=('Inter', 10, 'bold'), anchor='center', background='#f2f2f2').grid(row=0, column=col, sticky='ew', padx=1, pady=(0,4))

        # Filas de productos
        for i, item in enumerate(self.sistema.carrito):
            nombre_corto = truncate_text(item['nombre'], 22)
            unidad = item.get('unidad_medida', 'unidad')
            
            # Formatear cantidad según tipo de producto
            if item.get('es_por_peso', False):
                cantidad_str = f"{item['cantidad']:.2f} {unidad}"
                nombre_corto = f"⚖️ {nombre_corto}"
                precio_str = f"Bs {item['precio_final_bs']:.2f}/{unidad}"
            else:
                cantidad_str = f"{int(item['cantidad'])} unid"
                nombre_corto = f"📦 {nombre_corto}"
                precio_str = f"Bs {item['precio_final_bs']:.2f} c/u"
            
            ttk.Label(frame_tabla, text=nombre_corto, font=('Inter', 10), anchor='w').grid(row=i+1, column=0, sticky='ew', padx=1)
            
            # Cantidad editable para productos por peso, fija para productos por unidad
            if item.get('es_por_peso', False):
                # Entry editable para productos por peso
                cantidad_entry = ttk.Entry(frame_tabla, font=('Inter', 10), justify='center', width=8)
                cantidad_entry.insert(0, f"{item['cantidad']:.2f}")
                cantidad_entry.bind('<FocusOut>', lambda e, idx=i: self._actualizar_cantidad_desde_entry(idx, e.widget.get()))
                cantidad_entry.bind('<Return>', lambda e, idx=i: self._actualizar_cantidad_desde_entry(idx, e.widget.get()))
                cantidad_entry.grid(row=i+1, column=1, padx=1, pady=1)
                # Agregar tooltip
                self._crear_tooltip(cantidad_entry, f"Cantidad en {unidad} - Editable")
            else:
                # Label fijo para productos por unidad
                cantidad_lbl = ttk.Label(frame_tabla, text=cantidad_str, font=('Inter', 10), anchor='center', width=8, background='#f8f8f8', relief='ridge')
                cantidad_lbl.grid(row=i+1, column=1, padx=1)
                # Agregar tooltip
                self._crear_tooltip(cantidad_lbl, "Cantidad fija - Usar botones +/-")
            ttk.Label(frame_tabla, text=precio_str, font=('Inter', 10), anchor='e').grid(row=i+1, column=2, padx=1)
            ttk.Label(frame_tabla, text=f"Bs {item['total_bs']:.2f}", font=('Inter', 10), anchor='e').grid(row=i+1, column=3, padx=1)
            # Botón menos mejorado
            btn_menos = ttk.Button(frame_tabla, text="−", style='Advertencia.TButton', width=3)
            btn_menos.configure(command=self._crear_comando_disminuir(i))
            btn_menos.grid(row=i+1, column=4, padx=(3,1), ipady=2)
            # Botón más mejorado
            btn_mas = ttk.Button(frame_tabla, text="+", style='Exito.TButton', width=3)
            btn_mas.configure(command=self._crear_comando_aumentar(i))
            btn_mas.grid(row=i+1, column=5, padx=(1,3), ipady=2)
            # Botón eliminar mejorado
            btn_del = ttk.Button(frame_tabla, text="🗑", style='Peligro.TButton', width=3)
            btn_del.configure(command=self._crear_comando_eliminar(i))
            btn_del.grid(row=i+1, column=6, padx=(1,3), ipady=2)

        # Si hay muchos productos, agregar un scrollbar (opcional, según tamaño)
        # Aquí se puede agregar lógica para scroll si se desea

    def _crear_comando_aumentar(self, idx):
        """Crea un comando para aumentar cantidad que captura el índice correctamente"""
        def comando():
            self._aumentar_cantidad_fila(idx)
        return comando
    
    def _crear_comando_disminuir(self, idx):
        """Crea un comando para disminuir cantidad que captura el índice correctamente"""
        def comando():
            self._disminuir_cantidad_fila(idx)
        return comando
    
    def _crear_comando_eliminar(self, idx):
        """Crea un comando para eliminar que captura el índice correctamente"""
        def comando():
            self.sistema.eliminar_del_carrito(idx)
            self._actualizar_area_carrito()
        return comando
    
    def _on_carrito_click(self, event):
        """Detecta clicks en las columnas de acción (+/-) y ajusta la cantidad"""
        region = self.tree_carrito.identify('region', event.x, event.y)
        if region != 'cell':
            return
        col = self.tree_carrito.identify_column(event.x)
        row = self.tree_carrito.identify_row(event.y)
        if not row:
            return
        item_idx = int(self.tree_carrito.set(row, '#0'))
        if col == '#5':  # Columna 'Menos'
            self._disminuir_cantidad_fila(item_idx)
        elif col == '#6':  # Columna 'Mas'
            self._aumentar_cantidad_fila(item_idx)

    def _aumentar_cantidad_fila(self, idx):
        """Aumenta la cantidad del producto en la fila idx y refresca la vista"""
        if idx >= len(self.sistema.carrito):
            return
        item = self.sistema.carrito[idx]
        
        # Calcular nueva cantidad
        incremento = 1 if not item.get('es_por_peso', False) else 0.1
        nueva_cantidad = item['cantidad'] + incremento
        
        # Validar stock disponible para TODOS los productos (unidad y peso)
        try:
            # Consultar stock actual desde la base de datos
            producto_actual = self.db_manager.get_product_by_id(item['producto_id'])
            if producto_actual:
                stock_disponible = producto_actual[3]  # stock_actual está en índice 3
            else:
                stock_disponible = 0
            
            if nueva_cantidad > stock_disponible:
                if item.get('es_por_peso', False):
                    # Mensaje para productos por peso
                    unidad = item.get('unidad_medida', 'kg')
                    DialogHelper.showwarning(
                        "Stock Insuficiente", 
                        f"No se puede agregar más cantidad.\n"
                        f"Stock disponible: {stock_disponible:.2f} {unidad}\n"
                        f"Cantidad actual en carrito: {item['cantidad']:.2f} {unidad}"
                    )
                else:
                    # Mensaje para productos por unidad
                    DialogHelper.showwarning(
                        "Stock Insuficiente", 
                        f"No se puede agregar más cantidad.\n"
                        f"Stock disponible: {stock_disponible} unidades\n"
                        f"Cantidad actual en carrito: {int(item['cantidad'])} unidades"
                    )
                return
        except Exception as e:
            print(f"Error al consultar stock: {e}")
            # En caso de error, permitir la operación
            pass
        
        # Si pasa la validación, actualizar cantidad
        item['cantidad'] = nueva_cantidad
        item['total_bs'] = item['precio_final_bs'] * item['cantidad']
        # Actualizar carrito y refrescar vista
        self.actualizar_carrito()

    def _disminuir_cantidad_fila(self, idx):
        """Disminuye la cantidad del producto en la fila idx y refresca la vista"""
        if idx >= len(self.sistema.carrito):
            return
        item = self.sistema.carrito[idx]
        if not item.get('es_por_peso', False):
            if item['cantidad'] > 1:
                item['cantidad'] -= 1
            else:
                self.sistema.eliminar_del_carrito(idx)
                self.actualizar_carrito()
                return
        else:
            if item['cantidad'] > 0.1:
                item['cantidad'] -= 0.1
            else:
                self.sistema.eliminar_del_carrito(idx)
                self.actualizar_carrito()
                return
        item['total_bs'] = item['precio_final_bs'] * item['cantidad']
        # Actualizar carrito y refrescar vista
        self.actualizar_carrito()
        
        seleccion = self.tree_carrito.selection()
        if not seleccion:
            DialogHelper.showinfo("Sin Selección", "Seleccione un producto del carrito.")
            return
        
        try:
            # Obtener el índice del producto seleccionado
            item_id = seleccion[0]
            indice = int(self.tree_carrito.set(item_id, "#0"))
            
            # Obtener el producto del carrito
            if 0 <= indice < len(self.sistema.carrito):
                producto = self.sistema.carrito[indice]
                
                # Incrementar cantidad (1 para productos normales, 0.1 para productos por peso)
                incremento = 0.1 if producto.get('es_por_peso', False) else 1
                nueva_cantidad = producto['cantidad'] + incremento
                
                # Validar stock para productos normales
                if not producto.get('es_por_peso', False):
                    # Buscar el producto en la base de datos para verificar stock
                    producto_db = None
                    if 'todos' in self.productos_cache_completo:
                        for prod in self.productos_cache_completo['todos']:
                            if prod[0] == producto['producto_id']:
                                producto_db = prod
                                break
                    
                    if producto_db and nueva_cantidad > producto_db[3]:  # stock está en índice 3
                        DialogHelper.showwarning("Stock Insuficiente", 
                            f"Stock insuficiente. Disponible: {producto_db[3]}")
                        return
                
                # Actualizar cantidad y total
                producto['cantidad'] = nueva_cantidad
                producto['total_bs'] = producto['precio_final_bs'] * nueva_cantidad
                
                # Actualizar carrito
                self.actualizar_carrito()
                
        except (ValueError, IndexError) as e:
            DialogHelper.showerror("Error", f"Error al aumentar cantidad: {e}")
    
    def _disminuir_cantidad_carrito(self):
        """Disminuye la cantidad del producto seleccionado en el carrito"""
        if not hasattr(self, 'tree_carrito') or not self.sistema.carrito:
            DialogHelper.showinfo("Sin Selección", "No hay productos en el carrito.")
            return
        
        seleccion = self.tree_carrito.selection()
        if not seleccion:
            DialogHelper.showinfo("Sin Selección", "Seleccione un producto del carrito.")
            return
        
        try:
            # Obtener el índice del producto seleccionado
            item_id = seleccion[0]
            indice = int(self.tree_carrito.set(item_id, "#0"))
            
            # Obtener el producto del carrito
            if 0 <= indice < len(self.sistema.carrito):
                producto = self.sistema.carrito[indice]
                
                # Decrementar cantidad (1 para productos normales, 0.1 para productos por peso)
                decremento = 0.1 if producto.get('es_por_peso', False) else 1
                nueva_cantidad = max(decremento, producto['cantidad'] - decremento)
                
                # Si la cantidad llega a 0 o menos, eliminar el producto
                if nueva_cantidad <= decremento:
                    if DialogHelper.askyesno("Eliminar Producto", 
                        f"¿Eliminar '{producto['nombre']}' del carrito?"):
                        self.sistema.carrito.pop(indice)
                        self.actualizar_carrito()
                    return
                
                # Actualizar cantidad y total
                producto['cantidad'] = nueva_cantidad
                producto['total_bs'] = producto['precio_final_bs'] * nueva_cantidad
                
                # Actualizar carrito
                self.actualizar_carrito()
                
        except (ValueError, IndexError) as e:
            DialogHelper.showerror("Error", f"Error al disminuir cantidad: {e}")
    
    def _eliminar_item_carrito(self):
        """Elimina el producto seleccionado del carrito"""
        if not hasattr(self, 'tree_carrito') or not self.sistema.carrito:
            DialogHelper.showinfo("Sin Selección", "No hay productos en el carrito.")
            return
        
        seleccion = self.tree_carrito.selection()
        if not seleccion:
            DialogHelper.showinfo("Sin Selección", "Seleccione un producto del carrito.")
            return
        
        try:
            # Obtener el índice del producto seleccionado
            item_id = seleccion[0]
            indice = int(self.tree_carrito.set(item_id, "#0"))
            
            # Obtener el producto del carrito
            if 0 <= indice < len(self.sistema.carrito):
                producto = self.sistema.carrito[indice]
                
                if DialogHelper.askyesno("Eliminar Producto", 
                    f"¿Eliminar '{producto['nombre']}' del carrito?"):
                    self.sistema.carrito.pop(indice)
                    self.actualizar_carrito()
                    DialogHelper.showinfo("Éxito", f"Producto '{producto['nombre']}' eliminado del carrito.")
                
        except (ValueError, IndexError) as e:
            DialogHelper.showerror("Error", f"Error al eliminar producto: {e}")
    
    def _actualizar_tasa_tiempo_real(self):
        """Actualiza la tasa de cambio en tiempo real"""
        try:
            nueva_tasa = float(self.entry_tasa_dolar.get())
            if nueva_tasa > 0:
                self.sistema.establecer_tasa_cambio("USD", nueva_tasa)
                self.actualizar_carrito()
        except ValueError:
            pass
    
    def _calcular_vuelto_automatico(self):
        """Calcula automáticamente el vuelto solo si se paga en dólares"""
        # Obtener total en bolívares
        total_bs = self.sistema.obtener_total_carrito()
        
        # Verificar si se está pagando en dólares
        recibido_usd_str = self.entry_recibido.get().strip() if self.entry_recibido else ""
        
        if not recibido_usd_str:
            # Si no hay dólares recibidos, limpiar vuelto y falta
            if self.label_vuelto_usd:
                self.label_vuelto_usd.config(text="$0.00")
            if self.label_vuelto_bs:
                self.label_vuelto_bs.config(text="Bs 0,00")
            if self.label_falta_bs:
                self.label_falta_bs.config(text="Bs 0,00")
            if self.label_falta_usd:
                self.label_falta_usd.config(text="$0.00")
            return
        
        try:
            # Convertir dólares recibidos a bolívares
            recibido_usd = float(recibido_usd_str)
            recibido_bs = recibido_usd * self.sistema.tasa_dolar
            
            # Calcular diferencia
            diferencia_bs = recibido_bs - total_bs
            
            if diferencia_bs >= 0:
                # Hay vuelto (se pagó de más)
                vuelto_bs = diferencia_bs
                vuelto_usd = vuelto_bs / self.sistema.tasa_dolar if self.sistema.tasa_dolar > 0 else 0
                
                # Actualizar labels de vuelto
                if self.label_vuelto_usd:
                    self.label_vuelto_usd.config(text=f"${vuelto_usd:.2f}")
                if self.label_vuelto_bs:
                    self.label_vuelto_bs.config(text=f"Bs {vuelto_bs:.2f}")
                
                # Limpiar falta
                if self.label_falta_bs:
                    self.label_falta_bs.config(text="Bs 0,00")
                if self.label_falta_usd:
                    self.label_falta_usd.config(text="$0.00")
            else:
                # Falta dinero (no alcanza el pago)
                falta_bs = abs(diferencia_bs)
                falta_usd = falta_bs / self.sistema.tasa_dolar if self.sistema.tasa_dolar > 0 else 0
                
                # Limpiar vuelto
                if self.label_vuelto_usd:
                    self.label_vuelto_usd.config(text="$0.00")
                if self.label_vuelto_bs:
                    self.label_vuelto_bs.config(text="Bs 0,00")
                
                # Mostrar cuánto falta en ambas monedas
                if self.label_falta_bs:
                    self.label_falta_bs.config(text=f"Bs {falta_bs:.2f}")
                if self.label_falta_usd:
                    self.label_falta_usd.config(text=f"${falta_usd:.2f}")
                    
        except ValueError:
            # Si hay error, limpiar todo
            if self.label_vuelto_usd:
                self.label_vuelto_usd.config(text="$0.00")
            if self.label_vuelto_bs:
                self.label_vuelto_bs.config(text="Bs 0,00")
            if self.label_falta_bs:
                self.label_falta_bs.config(text="Bs 0,00")
            if self.label_falta_usd:
                self.label_falta_usd.config(text="$0.00")
    
    def agregar_producto_rapido(self):
        """Agrega el producto rápidamente cuando se presiona Enter"""
        if self.entry_buscar.get().strip():
            self._anadir_al_carrito()
            # Enfocar el campo de búsqueda para continuar agregando
            self.entry_buscar.focus_set()
    
    def _escanear_codigo_barras(self):
        """Abre el escáner de código de barras"""
        # Enfocar el campo de búsqueda para que el usuario pueda escanear
        if self.entry_buscar:
            self.entry_buscar.focus_set()
            self.entry_buscar.delete(0, tk.END)
            # Mostrar mensaje indicando que está listo para escanear
            self._mostrar_mensaje_busqueda("📷 Listo para escanear código de barras...")
    
    def _generar_factura(self):
        """Genera la factura y procesa la venta"""
        if not self.sistema.carrito:
            DialogHelper.showerror("Error", "El carrito está vacío.")
            return
        
        try:
            # Calcular totales
            total_bs = self.sistema.obtener_total_carrito()
            
            # Obtener cajero (puedes modificar esto si tienes usuario logueado)
            cajero = getattr(self.sistema, 'usuario_actual', 'CAJERO')
            
            # Crear la factura usando el database_manager (simplificado)
            factura_id = self.db_manager.create_factura(
                cajero=cajero,
                total=total_bs
            )
            
            # Agregar los detalles de la factura
            for item in self.sistema.carrito:
                self.db_manager.add_factura_detalle(
                    factura_id=factura_id,
                    producto_id=item.get('producto_id'),
                    nombre_producto=item.get('nombre', ''),
                    cantidad=item.get('cantidad', 1),
                    precio_unitario=item.get('precio_final_bs', 0.0)
                )
            
            # Actualizar total de la factura basado en los detalles
            self.db_manager.update_factura_total(factura_id)
            
            # Actualizar stock de productos - TODOS los productos (por peso y por unidad)
            for item in self.sistema.carrito:
                producto_id = item.get('producto_id')
                cantidad = item.get('cantidad', 1)
                # Obtener producto actual
                producto = self.db_manager.get_product_by_id(producto_id)
                if producto:
                    # Estructura de producto: (id, nombre, precio, stock, categoria_nombre, es_por_peso, precio_por_kg, unidad_medida, codigo_barra)
                    nuevo_stock = max(0, producto[3] - cantidad)  # stock está en índice 3
                    
                    # Obtener el category_id del producto actual
                    # Necesitamos obtener el producto completo con category_id
                    productos_completos = self.db_manager.get_products()
                    category_id = None
                    for p in productos_completos:
                        if p[0] == producto_id:  # p[0] es el id del producto
                            category_id = p[4]  # p[4] es category_id en get_products
                            break
                    
                    if category_id is not None:
                        self.db_manager.update_product(
                            producto_id, 
                            producto[1],  # nombre
                            producto[2],  # precio
                            nuevo_stock,  # nuevo stock
                            category_id,  # category_id
                            producto[5],  # es_por_peso
                            producto[6],  # precio_por_kg
                            producto[7],  # unidad_medida
                            producto[8]   # codigo_barra
                        )
            
            # Mensaje de éxito moderno
            mensaje = (
                f"✅ Factura guardada exitosamente\n\n"
                f"📄 ID de Factura: {factura_id}\n"
                f"💰 Total: Bs {total_bs:.2f}\n\n"
                f"Los productos han sido descontados del inventario."
            )
            DialogHelper.showinfo("Factura Generada", mensaje)
            
            # Limpiar carrito y actualizar interfaz
            self.sistema.limpiar_carrito()
            self.actualizar_carrito()
            
            # Enfocar el campo de búsqueda para continuar
            if self.entry_buscar:
                self.entry_buscar.focus_set()
                
        except Exception as e:
            import traceback
            error_detalle = traceback.format_exc()
            print(f"Error detallado al generar factura: {error_detalle}")
            DialogHelper.showerror("Error", f"No se pudo guardar la factura: {str(e)}")
    
    def _mostrar_vista_previa(self):
        """Muestra una vista previa de la factura"""
        if not self.sistema.carrito:
            DialogHelper.showinfo("Vista Previa", "No hay productos en el carrito para mostrar.")
            return
        
        # Aquí se implementaría la vista previa de la factura
        DialogHelper.showinfo("Vista Previa", "Función de vista previa implementada")
    
    def _limpiar_todo(self):
        """Limpia todo el carrito y los campos"""
        if DialogHelper.askyesno("Limpiar Todo", "¿Está seguro de que desea limpiar todo el carrito?"):
            self.sistema.limpiar_carrito()
            
            # Limpiar campos
            if self.entry_buscar:
                self.entry_buscar.delete(0, tk.END)
            if self.entry_recibido:
                self.entry_recibido.delete(0, tk.END)
            if self.entry_recibido_bs:
                self.entry_recibido_bs.delete(0, tk.END)
    
    def _agregar_producto_desde_lista(self):
        """Agrega el producto seleccionado de la lista directamente al carrito"""
        try:
            # Verificar que hay una selección
            seleccion = self.listbox_productos.curselection()
            if not seleccion:
                return
            
            # Obtener el texto del producto seleccionado
            texto_producto = self.listbox_productos.get(seleccion[0])
            
            # Analizar el formato del texto del producto
            if '|' in texto_producto:
                # Remover emojis
                texto_limpio = texto_producto.replace('⚖️ ', '').replace('📦 ', '').replace('🆔 ', '')
                partes = [p.strip() for p in texto_limpio.split('|')]
                
                producto_encontrado = None
                
                # Determinar si el primer elemento es un ID numérico o un nombre
                primer_elemento = partes[0]
                if primer_elemento.isdigit():
                    # Formato: "ID | Nombre | precio | stock | categoria"
                    id_producto = primer_elemento
                    # Buscar por ID
                    if 'todos' in self.productos_cache_completo:
                        for prod in self.productos_cache_completo['todos']:
                            if str(prod[0]) == id_producto:
                                producto_encontrado = prod
                                break
                    
                    if not producto_encontrado:
                        try:
                            producto_encontrado = self.db_manager.get_product_by_id(int(id_producto))
                        except ValueError:
                            pass
                else:
                    # Formato: "Nombre | precio | stock | categoria"
                    nombre_producto = primer_elemento
                    # Buscar por nombre
                    if 'todos' in self.productos_cache_completo:
                        for prod in self.productos_cache_completo['todos']:
                            if prod[1].lower() == nombre_producto.lower():
                                producto_encontrado = prod
                                break
                    
                    if not producto_encontrado:
                        # Fallback: buscar en base de datos por nombre
                        productos_bd = self.db_manager.search_products(nombre_producto, 1)
                        if productos_bd:
                            producto_encontrado = productos_bd[0]
                
                if producto_encontrado:
                    # Obtener cantidad del campo (por defecto 1)
                    try:
                        cantidad = float(self.entry_cantidad.get() or "1")
                    except ValueError:
                        cantidad = 1
                    
                    # Extraer información del producto
                    producto_id, nombre_db, precio_usd, stock_actual = producto_encontrado[:4]
                    categoria_nombre = producto_encontrado[4] if len(producto_encontrado) > 4 else "Sin categoría"
                    es_por_peso = producto_encontrado[5] if len(producto_encontrado) > 5 else False
                    precio_por_kg = producto_encontrado[6] if len(producto_encontrado) > 6 else 0.0
                    unidad_medida = producto_encontrado[7] if len(producto_encontrado) > 7 else 'unidad'
                    
                    # Validar stock antes de agregar - TODOS los productos (por peso y por unidad)
                    if stock_actual < cantidad:
                        if es_por_peso:
                            unidad = unidad_medida or 'kg'
                            DialogHelper.showwarning("Stock Insuficiente", 
                                f"Stock insuficiente para '{nombre_db}'.\n"
                                f"Disponible: {stock_actual:.2f} {unidad}\n"
                                f"Solicitado: {cantidad:.2f} {unidad}")
                        else:
                            DialogHelper.showwarning("Stock Insuficiente", 
                                f"Stock insuficiente para '{nombre_db}'.\n"
                                f"Disponible: {int(stock_actual)} unidades\n"
                                f"Solicitado: {int(cantidad)} unidades")
                        return
                    
                    # Agregar al carrito
                    self._agregar_producto_al_carrito(producto_id, nombre_db, precio_usd, stock_actual, 
                                                    categoria_nombre, cantidad, es_por_peso, 
                                                    precio_por_kg, unidad_medida)
                    
                    # Limpiar campo de cantidad pero mantener la lista visible
                    self.entry_cantidad.delete(0, tk.END)
                    self.entry_cantidad.insert(0, "1")
                    
                    # Actualizar carrito
                    self.actualizar_carrito()
                    
                    # Mostrar mensaje de éxito sin limpiar la lista
                    if hasattr(self, 'label_sin_productos') and self.label_sin_productos:
                        self.label_sin_productos.config(text=f"✅ '{nombre_db}' agregado al carrito")
                    
                else:
                    DialogHelper.showerror("Error", "No se pudo encontrar el producto seleccionado")
            
        except Exception as e:
            DialogHelper.showerror("Error", f"Error al agregar producto: {e}")
    
    def _actualizar_cantidad_desde_entry(self, idx, nueva_cantidad_str):
        """Actualiza la cantidad de un producto por peso desde el campo editable"""
        try:
            if idx >= len(self.sistema.carrito):
                return
            
            item = self.sistema.carrito[idx]
            
            # Solo permitir edición para productos por peso
            if not item.get('es_por_peso', False):
                return
            
            # Validar y convertir la nueva cantidad
            try:
                nueva_cantidad = float(nueva_cantidad_str.replace(',', '.'))
                if nueva_cantidad <= 0:
                    DialogHelper.showwarning("Cantidad Inválida", "La cantidad debe ser mayor que 0")
                    self.actualizar_carrito()  # Restaurar valor anterior
                    return
            except ValueError:
                DialogHelper.showwarning("Cantidad Inválida", "Ingrese un número válido")
                self.actualizar_carrito()  # Restaurar valor anterior
                return
            
            # Validar stock disponible para productos por peso
            try:
                # Consultar stock actual desde la base de datos
                producto_actual = self.db_manager.get_product_by_id(item['producto_id'])
                if producto_actual:
                    stock_disponible = producto_actual[3]  # stock_actual está en índice 3
                    if nueva_cantidad > stock_disponible:
                        unidad = item.get('unidad_medida', 'kg')
                        DialogHelper.showwarning(
                            "Stock Insuficiente", 
                            f"No se puede establecer esa cantidad.\n"
                            f"Stock disponible: {stock_disponible:.2f} {unidad}\n"
                            f"Cantidad solicitada: {nueva_cantidad:.2f} {unidad}"
                        )
                        self.actualizar_carrito()  # Restaurar valor anterior
                        return
            except Exception as e:
                print(f"Error al consultar stock: {e}")
                # En caso de error, permitir la operación pero mostrar advertencia
                DialogHelper.showwarning("Advertencia", "No se pudo verificar el stock disponible")
            
            # Actualizar cantidad y total
            item['cantidad'] = nueva_cantidad
            item['total_bs'] = item['precio_final_bs'] * nueva_cantidad
            
            # Refrescar carrito
            self.actualizar_carrito()
            
        except Exception as e:
            DialogHelper.showerror("Error", f"Error al actualizar cantidad: {e}")
            self.actualizar_carrito()  # Restaurar estado anterior
    
    def _crear_tooltip(self, widget, texto):
        """Crea un tooltip simple para un widget"""
        def mostrar_tooltip(event):
            # Crear ventana tooltip
            tooltip = tk.Toplevel()
            tooltip.wm_overrideredirect(True)
            tooltip.wm_geometry(f"+{event.x_root+10}+{event.y_root+10}")
            
            label = tk.Label(tooltip, text=texto, background="#ffffe0", 
                           relief="solid", borderwidth=1, font=("Inter", 9))
            label.pack()
            
            # Guardar referencia para poder destruirlo
            widget.tooltip = tooltip
            
            # Destruir tooltip después de 3 segundos
            tooltip.after(3000, lambda: tooltip.destroy() if tooltip.winfo_exists() else None)
        
        def ocultar_tooltip(event):
            if hasattr(widget, 'tooltip') and widget.tooltip.winfo_exists():
                widget.tooltip.destroy()
        
        widget.bind('<Enter>', mostrar_tooltip)
        widget.bind('<Leave>', ocultar_tooltip) 