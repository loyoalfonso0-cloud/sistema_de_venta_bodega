"""
Sistema de Gestión de Supermercado - Módulo Principal
====================================================

Este es el módulo principal del sistema de supermercado que contiene
la clase principal y coordina todos los módulos del sistema.

Autor: Sistema de Supermercado
Versión: 2.0.1
"""

import tkinter as tk
from tkinter import ttk, simpledialog
from utils.helpers import DialogHelper
from datetime import datetime
import platform

# Importaciones locales
from config.config import (
    APP_NAME, WINDOW_WIDTH, WINDOW_HEIGHT, WINDOW_MIN_WIDTH, WINDOW_MIN_HEIGHT,
    SIDEBAR_WIDTH, SUPERVISOR_PASSWORD, DEFAULT_USD_RATE, DEFAULT_EUR_RATE,
    KEYBOARD_SHORTCUTS, MODULES, MESSAGES
)
from database.database_manager import DatabaseManager
from ui.styles import Estilos
from utils.helpers import (
    ImageHelper, PrintHelper, FileHelper, ValidationHelper, 
    CacheHelper, DebounceHelper, format_currency, get_system_info
)

# Importaciones de módulos específicos
from modules.cajero.cajero_module import CajeroModule
from modules.productos.productos_module import ProductosModule
from modules.categorias.categorias_module import CategoriasModule
from modules.facturas_module import FacturasModule
from modules.inventario.inventario_module import InventarioModule


class SistemaSupermercado:
    """
    Clase principal del sistema de supermercado.
    Coordina todos los módulos y maneja la interfaz principal.
    """
    
    def __init__(self, root):
        """
        Inicializa el sistema de supermercado.
        
        Args:
            root: La ventana principal de tkinter
        """
        self.root = root
        self.root.title(APP_NAME)
        self.root.geometry(f"{WINDOW_WIDTH}x{WINDOW_HEIGHT}")
        self.root.minsize(WINDOW_MIN_WIDTH, WINDOW_MIN_HEIGHT)
        
        # Inicializar componentes principales
        self._inicializar_componentes()
        self._configurar_interfaz_principal()
        self._configurar_atajos_teclado()
        self._inicializar_modulos()
        
        # Mostrar módulo inicial
        self.cambiar_modulo(MODULES['CAJERO'])
    
    def _inicializar_componentes(self):
        """Inicializa los componentes principales del sistema"""
        # Estilos
        self.estilos = Estilos(self.root)
        
        # Base de datos
        self.db_manager = DatabaseManager()
        
        # Cache y utilidades
        self.cache = CacheHelper()
        self.debounce_autocompletar = DebounceHelper(300)
        self.debounce_tasa = DebounceHelper(500)
        self.debounce_vuelto = DebounceHelper(300)
        
        # Variables de estado
        self.modulo_actual = tk.StringVar(value=MODULES['CAJERO'])
        self.menu_abierto = True
        self.ancho_menu = SIDEBAR_WIDTH
        self.admin_autenticado = False

        
        # Tasas de cambio
        self.tasa_dolar = self.db_manager.get_exchange_rate("USD")
        self.tasa_euro = self.db_manager.get_exchange_rate("EUR")
        
        # Carrito de compras
        self.carrito = []
        
        # Información del sistema
        self.system_info = get_system_info()
    
    def _configurar_interfaz_principal(self):
        """Configura la interfaz principal del sistema"""
        # Configurar grid principal
        self.root.columnconfigure(0, weight=1)
        self.root.rowconfigure(0, weight=1)
        
        # Frame principal
        self.main_frame = ttk.Frame(self.root, style='TFrame')
        self.main_frame.grid(row=0, column=0, sticky='nsew', padx=0, pady=0)
        self.main_frame.columnconfigure(1, weight=1)
        self.main_frame.rowconfigure(1, weight=1)
        
        # Crear componentes de la interfaz
        self._crear_barra_lateral()
        self._crear_barra_superior()
        self._crear_area_contenido()
    
    def _crear_barra_lateral(self):
        """Crea la barra lateral de navegación"""
        self.sidebar = ttk.Frame(self.main_frame, width=self.ancho_menu, style='Sidebar.TFrame')
        self.sidebar.grid(row=0, column=0, rowspan=2, sticky='nsew')
        self.sidebar.grid_propagate(False)
        
        # Header empresarial
        self._crear_header_sidebar()
        
        # Navegación
        self._crear_navegacion_sidebar()
        
        # Footer
        self._crear_footer_sidebar()
    
    def _crear_header_sidebar(self):
        """Crea el header de la barra lateral con diseño estilo Cursor (compacto)"""
        header_frame = ttk.Frame(self.sidebar, style='SidebarHeader.TFrame')
        header_frame.pack(fill='x', padx=0, pady=0)
        
        # Contenedor principal del header (más compacto)
        header_content = ttk.Frame(header_frame, style='SidebarHeader.TFrame')
        header_content.pack(fill='x', padx=14, pady=14)
        
        # Logo y título en contenedor horizontal
        logo_title_frame = ttk.Frame(header_content, style='SidebarHeader.TFrame')
        logo_title_frame.pack(fill='x')
        
        # Logo estilo Cursor (compacto)
        logo_label = ttk.Label(logo_title_frame, text="📦", style='LogoModerno.TLabel')
        logo_label.pack(side='left', padx=(0, 10))
        
        # Título y subtítulo
        title_frame = ttk.Frame(logo_title_frame, style='SidebarHeader.TFrame')
        title_frame.pack(side='left', fill='y')
        
        titulo_label = ttk.Label(title_frame, text="bodega.py", style='TituloModerno.TLabel')
        titulo_label.pack(side='top', anchor='w')
        
        subtitulo_label = ttk.Label(title_frame, text="Sistema de Gestión", style='SubtituloModerno.TLabel')
        subtitulo_label.pack(side='top', anchor='w', pady=(0, 0))
        
        # Separador estilo Cursor
        separator_frame = ttk.Frame(self.sidebar, style='SeparatorModerno.TFrame')
        separator_frame.pack(fill='x', padx=14, pady=(0, 4))
    
    def _crear_navegacion_sidebar(self):
        """Crea la navegación de la barra lateral con diseño estilo Cursor (compacta)"""
        nav_frame = ttk.Frame(self.sidebar, style='Sidebar.TFrame')
        nav_frame.pack(fill='both', expand=True, padx=10, pady=4)
        
        # Título de sección de navegación (más sutil estilo Cursor)
        nav_title = ttk.Label(nav_frame, text="EXPLORADOR", style='NavTitle.TLabel')
        nav_title.pack(fill='x', pady=(0, 6))
        
        # Botones de menú con diseño estilo Cursor (compactos)
        self._crear_boton_menu_moderno(nav_frame, "Cajero", "💵", 
                                      lambda: self.cambiar_modulo(MODULES['CAJERO']), "cajero")
        self._crear_boton_menu_moderno(nav_frame, "Productos", "📦", 
                                      lambda: self.cambiar_modulo(MODULES['PRODUCTOS']), "productos")
        self._crear_boton_menu_moderno(nav_frame, "Categorías", "📁", 
                                      lambda: self.cambiar_modulo(MODULES['CATEGORIAS']), "categorias")
        self._crear_boton_menu_moderno(nav_frame, "Inventario", "📋", 
                                      lambda: self.cambiar_modulo(MODULES['INVENTARIO']), "inventario")
        self._crear_boton_menu_moderno(nav_frame, "Facturas", "🧾", 
                                      lambda: self.cambiar_modulo('FACTURAS'), "facturas")
    
    def _crear_footer_sidebar(self):
        """Crea el footer de la barra lateral con diseño moderno"""
        footer_frame = ttk.Frame(self.sidebar, style='SidebarFooter.TFrame')
        footer_frame.pack(fill='x', side='bottom', padx=20, pady=20)
        
        # Separador antes del footer
        separator = ttk.Frame(self.sidebar, style='SeparatorModerno.TFrame')
        separator.pack(fill='x', side='bottom', padx=20, pady=(0, 16))
        
        # Información del sistema
        info_frame = ttk.Frame(footer_frame, style='SidebarFooter.TFrame')
        info_frame.pack(fill='x')
        
        version_label = ttk.Label(info_frame, text="v2.0.1", style='FooterModerno.TLabel')
        version_label.pack(side='top', anchor='w', pady=(0, 4))
        
        status_frame = ttk.Frame(info_frame, style='SidebarFooter.TFrame')
        status_frame.pack(fill='x')
        
        status_dot = ttk.Label(status_frame, text="●", style='StatusDotModerno.TLabel')
        status_dot.pack(side='left', padx=(0, 6))
        
        status_text = ttk.Label(status_frame, text="Sistema Activo", style='StatusModerno.TLabel')
        status_text.pack(side='left')
    
    def _crear_boton_menu_moderno(self, parent, texto, icono, comando, modulo_id):
        """Crea un botón de menú con diseño estilo Cursor (compacto)"""
        # Frame contenedor con padding más compacto
        button_container = ttk.Frame(parent, style='Sidebar.TFrame')
        button_container.pack(fill='x', pady=1)
        
        # Frame interno para el botón
        button_frame = ttk.Frame(button_container, style='Sidebar.TFrame')
        button_frame.pack(fill='x')
        
        # Botón estilo Cursor (compacto para pantalla pequeña)
        btn = ttk.Button(button_frame, 
                        text=f"{icono}  {texto}", 
                        style='MenuModerno.TButton', 
                        command=lambda: self._activar_modulo_moderno(comando, modulo_id))
        btn.pack(fill='x', ipady=8, ipadx=12)
        
        # Guardar referencia para animaciones
        if not hasattr(self, 'botones_menu_moderno'):
            self.botones_menu_moderno = {}
        self.botones_menu_moderno[modulo_id] = btn
        
        # Configurar eventos de hover
        btn.bind('<Enter>', lambda e, b=btn, m=modulo_id: self._animar_hover_entrada_moderno(b, m))
        btn.bind('<Leave>', lambda e, b=btn, m=modulo_id: self._animar_hover_salida_moderno(b, m))
    
    def _activar_modulo_moderno(self, comando, modulo_id):
        """Activa un módulo con estilo moderno"""
        # Desactivar todos los botones
        for btn_id, btn in self.botones_menu_moderno.items():
            btn.configure(style='MenuModerno.TButton')
        
        # Activar el botón seleccionado
        if modulo_id in self.botones_menu_moderno:
            self.botones_menu_moderno[modulo_id].configure(style='MenuModernoActivo.TButton')
        
        # Ejecutar el comando
        comando()
    
    def _animar_hover_entrada_moderno(self, boton, modulo_id):
        """Animación al entrar el mouse sobre el botón"""
        # Solo cambiar si no está activo
        if boton.cget('style') != 'MenuModernoActivo.TButton':
            boton.configure(style='MenuModernoHover.TButton')
    
    def _animar_hover_salida_moderno(self, boton, modulo_id):
        """Animación al salir el mouse del botón"""
        # Solo cambiar si no está activo
        if boton.cget('style') != 'MenuModernoActivo.TButton':
            boton.configure(style='MenuModerno.TButton')
    
    def _crear_barra_superior(self):
        """Crea la barra superior (compacta)"""
        self.topbar = ttk.Frame(self.main_frame, height=42, style='Topbar.TFrame')
        self.topbar.grid(row=0, column=1, sticky='nsew')
        self.topbar.grid_propagate(False)
        
        topbar_content = ttk.Frame(self.topbar, style='Topbar.TFrame')
        topbar_content.pack(fill='both', expand=True, padx=16, pady=4)
        
        # Botón toggle menú
        self.btn_toggle_menu = ttk.Button(topbar_content, text="☰",
                                          style='TopbarToggle.TButton',
                                          command=self._toggle_sidebar)
        self.btn_toggle_menu.pack(side='left', padx=(0, 10))
        

        
        # Espacio flexible
        ttk.Frame(topbar_content, style='Topbar.TFrame').pack(side='left', expand=True)
    
    def _crear_area_contenido(self):
        """Crea el área de contenido principal"""
        self.content = ttk.Frame(self.main_frame, style='TFrame')
        self.content.grid(row=1, column=1, sticky='nsew', padx=20, pady=18)
        self.content.columnconfigure(0, weight=1)
        self.content.rowconfigure(1, weight=1)
        
        # Toolbar
        self.toolbar = ttk.Frame(self.content, style='TFrame')
        self.toolbar.grid(row=0, column=0, sticky='nsew', pady=(0, 14))
        
        # Título de sección estilo Cursor (compacto)
        self.section_title = ttk.Label(self.toolbar, text="bodega.py", style='Titulo.TLabel')
        self.section_title.pack(side='left', padx=(0, 10))
        
        # Área dinámica
        self.area_dinamica = ttk.Frame(self.content, style='TFrame')
        self.area_dinamica.grid(row=1, column=0, sticky='nsew')
        self.area_dinamica.columnconfigure(0, weight=1)
        self.area_dinamica.rowconfigure(0, weight=1)
    
    def _configurar_atajos_teclado(self):
        """Configura los atajos de teclado"""
        self.root.bind(KEYBOARD_SHORTCUTS['EXIT'], lambda e: self._confirmar_cierre_sesion())
        self.root.bind(KEYBOARD_SHORTCUTS['ADMIN_MODE'], lambda e: self._cambiar_modo_admin())
        self.root.bind(KEYBOARD_SHORTCUTS['CASHIER_MODE'], lambda e: self.cambiar_modulo(MODULES['CAJERO']))
        self.root.bind(KEYBOARD_SHORTCUTS['CLOSE_WINDOW'], lambda e: self._cerrar_ventana())
        self.root.bind(KEYBOARD_SHORTCUTS['REFRESH'], lambda e: self._actualizar_interfaz())
    
    def _inicializar_modulos(self):
        """Inicializa todos los módulos del sistema"""
        self.modulos = {
            MODULES['CAJERO']: CajeroModule(self),
            MODULES['PRODUCTOS']: ProductosModule(self),
            MODULES['CATEGORIAS']: CategoriasModule(self),
            MODULES['INVENTARIO']: InventarioModule(self),
            'FACTURAS': FacturasModule(self)
        }
    
    def _confirmar_cierre_sesion(self):
        """Confirma el cierre de sesión"""
        if DialogHelper.askyesno("Confirmar Salida", MESSAGES['EXIT_CONFIRM']):
            self.root.quit()
    
    def _cambiar_modo_admin(self):
        """Cambia al modo administrador"""
        # Implementar lógica de modo administrador
        pass
    
    def _cerrar_ventana(self):
        """Cierra la ventana actual"""
        if self.root.focus_get() != self.root:
            ventana_actual = self.root.focus_get().winfo_toplevel()
            if ventana_actual != self.root:
                ventana_actual.destroy()
    
    def _actualizar_interfaz(self):
        """Actualiza la interfaz"""
        self.cambiar_modulo(self.modulo_actual.get())
    
    def _toggle_sidebar(self):
        """Alterna la visibilidad de la barra lateral"""
        if self.sidebar.winfo_ismapped():
            self.sidebar.grid_remove()
        else:
            self.sidebar.grid()
    

    
    def cambiar_modulo(self, modulo):
        """
        Cambia al módulo especificado.
        
        Args:
            modulo: Nombre del módulo a activar
        """
        self.modulo_actual.set(modulo)
        
        # Limpiar área dinámica
        for widget in self.area_dinamica.winfo_children():
            widget.destroy()
        
        # Mostrar módulo correspondiente
        if modulo in self.modulos:
            self.modulos[modulo].mostrar_interfaz()
        else:
            # Módulo no encontrado
            ttk.Label(self.area_dinamica, text="Módulo no disponible", 
                     style='Titulo.TLabel').pack(expand=True)
    
    def obtener_tasa_cambio(self, moneda: str) -> float:
        """
        Obtiene la tasa de cambio para una moneda.
        
        Args:
            moneda: Código de la moneda (USD, EUR, etc.)
            
        Returns:
            Tasa de cambio actual
        """
        return self.db_manager.get_exchange_rate(moneda)
    
    def establecer_tasa_cambio(self, moneda: str, tasa: float) -> bool:
        """
        Establece la tasa de cambio para una moneda.
        
        Args:
            moneda: Código de la moneda
            tasa: Nueva tasa de cambio
            
        Returns:
            True si se estableció correctamente
        """
        try:
            self.db_manager.set_exchange_rate(moneda, tasa)
            
            # Actualizar variables locales
            if moneda == "USD":
                self.tasa_dolar = tasa
            elif moneda == "EUR":
                self.tasa_euro = tasa
                
            return True
        except Exception as e:
            DialogHelper.showerror("Error", f"No se pudo establecer la tasa de cambio: {e}")
            return False
    
    def limpiar_carrito(self):
        """Limpia el carrito de compras"""
        self.carrito.clear()
        if hasattr(self, 'modulos') and MODULES['CAJERO'] in self.modulos:
            self.modulos[MODULES['CAJERO']].actualizar_carrito()
    
    def obtener_carrito(self):
        """Obtiene el carrito de compras actual"""
        return self.carrito
    
    def agregar_al_carrito(self, item):
        """
        Agrega un item al carrito. Si el producto ya existe, suma la cantidad y actualiza el total.
        Args:
            item: Item a agregar al carrito
        """
        # Buscar si ya existe el producto por producto_id
        producto_id = item.get('producto_id')
        indice_existente = None
        for i, prod in enumerate(self.carrito):
            if prod.get('producto_id') == producto_id and not prod.get('es_por_peso', False):
                indice_existente = i
                break
        if indice_existente is not None:
            # Sumar cantidad y actualizar total
            self.carrito[indice_existente]['cantidad'] += item['cantidad']
            self.carrito[indice_existente]['total_bs'] = self.carrito[indice_existente]['precio_final_bs'] * self.carrito[indice_existente]['cantidad']
        else:
            self.carrito.append(item)
        if hasattr(self, 'modulos') and MODULES['CAJERO'] in self.modulos:
            self.modulos[MODULES['CAJERO']].actualizar_carrito()
    
    def eliminar_del_carrito(self, index=None):
        """
        Elimina un item del carrito.
        
        Args:
            index: Índice del item a eliminar (None para el último)
        """
        if not self.carrito:
            return
            
        if index is None:
            self.carrito.pop()
        else:
            self.carrito.pop(index)
            
        if hasattr(self, 'modulos') and MODULES['CAJERO'] in self.modulos:
            self.modulos[MODULES['CAJERO']].actualizar_carrito()
    
    def obtener_total_carrito(self) -> float:
        """
        Calcula el total del carrito.
        
        Returns:
            Total del carrito en bolívares
        """
        return sum(item.get('total_bs', 0) for item in self.carrito)
    
    def obtener_total_carrito_usd(self) -> float:
        """
        Calcula el total del carrito en dólares.
        
        Returns:
            Total del carrito en dólares
        """
        total_bs = self.obtener_total_carrito()
        return total_bs / self.tasa_dolar if self.tasa_dolar > 0 else 0
    
    def cerrar_sistema(self):
        """Cierra el sistema y libera recursos"""
        try:
            if hasattr(self, 'db_manager'):
                self.db_manager.close()
        except Exception as e:
            print(f"Error al cerrar el sistema: {e}")
    
    def __del__(self):
        """Destructor de la clase"""
        self.cerrar_sistema() 