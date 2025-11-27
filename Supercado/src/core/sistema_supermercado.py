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
        """Crea el header de la barra lateral"""
        header_frame = ttk.Frame(self.sidebar, style='SidebarHeader.TFrame')
        header_frame.pack(fill='x', padx=0, pady=0)
        
        # Logo container
        logo_container = ttk.Frame(header_frame, style='SidebarHeader.TFrame')
        logo_container.pack(fill='x', padx=16, pady=18)
        
        # Logo
        logo_label = ttk.Label(logo_container, text="🏢", style='LogoEmpresarial.TLabel')
        logo_label.pack(side='left', padx=(0, 12))
        
        # Título container
        titulo_container = ttk.Frame(logo_container, style='SidebarHeader.TFrame')
        titulo_container.pack(side='left', fill='y')
        
        titulo_label = ttk.Label(titulo_container, text="SUPERMERCADO", style='TituloEmpresarial.TLabel')
        titulo_label.pack(side='top')
        

        
        # Separador
        separator_frame = ttk.Frame(self.sidebar, style='SeparatorEmpresarial.TFrame')
        separator_frame.pack(fill='x', padx=16, pady=12)
    
    def _crear_navegacion_sidebar(self):
        """Crea la navegación de la barra lateral"""
        nav_frame = ttk.Frame(self.sidebar, style='Sidebar.TFrame')
        nav_frame.pack(fill='both', expand=True, padx=12, pady=16)
        
        # Botones de menú con iconos mejorados
        self._crear_boton_menu_empresarial(nav_frame, "Cajero", "💵", 
                                          lambda: self.cambiar_modulo(MODULES['CAJERO']), "cajero")
        self._crear_boton_menu_empresarial(nav_frame, "Productos", "📦", 
                                          lambda: self.cambiar_modulo(MODULES['PRODUCTOS']), "productos")
        self._crear_boton_menu_empresarial(nav_frame, "Categorías", "📁", 
                                          lambda: self.cambiar_modulo(MODULES['CATEGORIAS']), "categorias")
        self._crear_boton_menu_empresarial(nav_frame, "Inventario", "📋", 
                                          lambda: self.cambiar_modulo(MODULES['INVENTARIO']), "inventario")
        self._crear_boton_menu_empresarial(nav_frame, "Facturas", "🧾", 
                                          lambda: self.cambiar_modulo('FACTURAS'), "facturas")
    
    def _crear_footer_sidebar(self):
        """Crea el footer de la barra lateral"""
        footer_frame = ttk.Frame(self.sidebar, style='SidebarFooter.TFrame')
        footer_frame.pack(fill='x', padx=16, pady=16)
        
        # Separador antes del footer
        ttk.Frame(footer_frame, style='SeparatorEmpresarial.TFrame').pack(fill='x', pady=(0, 12))
        
        # Información corporativa
        info_frame = ttk.Frame(footer_frame, style='SidebarFooter.TFrame')
        info_frame.pack(fill='x')
        

    
    def _crear_boton_menu_empresarial(self, parent, texto, icono, comando, modulo_id):
        """Crea un botón de menú con estilo empresarial"""
        button_frame = ttk.Frame(parent, style='Sidebar.TFrame')
        button_frame.pack(fill='x', pady=2)
        
        btn = ttk.Button(button_frame, text=f" {icono}  {texto}", 
                        style='MenuEmpresarial.TButton', 
                        command=lambda: self._activar_modulo_empresarial(comando, modulo_id))
        
        btn.pack(fill='x', ipady=10, ipadx=14)
        
        # Guardar referencia para animaciones
        if not hasattr(self, 'botones_menu_empresarial'):
            self.botones_menu_empresarial = {}
        self.botones_menu_empresarial[modulo_id] = btn
        
        # Configurar eventos de hover
        btn.bind('<Enter>', lambda e, b=btn: self._animar_hover_entrada_empresarial(b))
        btn.bind('<Leave>', lambda e, b=btn: self._animar_hover_salida_empresarial(b))
    
    def _activar_modulo_empresarial(self, comando, modulo_id):
        """Activa un módulo empresarial"""
        # Desactivar todos los botones
        for btn_id, btn in self.botones_menu_empresarial.items():
            btn.configure(style='MenuEmpresarial.TButton')
        
        # Activar el botón seleccionado
        if modulo_id in self.botones_menu_empresarial:
            self.botones_menu_empresarial[modulo_id].configure(style='MenuEmpresarialActivo.TButton')
        
        # Ejecutar el comando
        comando()
    
    def _animar_hover_entrada_empresarial(self, boton):
        """Animación al entrar el mouse sobre el botón"""
        boton.configure(style='MenuEmpresarialHover.TButton')
        
        def escalar_empresarial():
            try:
                boton.configure(style='MenuEmpresarialHover.TButton')
            except:
                pass
        
        self.root.after(150, escalar_empresarial)
    
    def _animar_hover_salida_empresarial(self, boton):
        """Animación al salir el mouse del botón"""
        if boton.cget('style') != 'MenuEmpresarialActivo.TButton':
            boton.configure(style='MenuEmpresarial.TButton')
    
    def _crear_barra_superior(self):
        """Crea la barra superior"""
        self.topbar = ttk.Frame(self.main_frame, height=50, style='Topbar.TFrame')
        self.topbar.grid(row=0, column=1, sticky='nsew')
        self.topbar.grid_propagate(False)
        
        topbar_content = ttk.Frame(self.topbar, style='Topbar.TFrame')
        topbar_content.pack(fill='both', expand=True, padx=20, pady=6)
        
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
        
        # Título de sección
        self.section_title = ttk.Label(self.toolbar, text="Sistema de Gestión", style='Titulo.TLabel')
        self.section_title.pack(side='left', padx=(0, 12))
        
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