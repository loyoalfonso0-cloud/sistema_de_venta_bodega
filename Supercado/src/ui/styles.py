"""
Estilos y Temas del Sistema de Supermercado - Diseño Profesional Moderno
======================================================================

Este módulo maneja todos los estilos, temas y configuraciones visuales
del sistema de supermercado con un diseño profesional y moderno.

Autor: Sistema de Supermercado
Versión: 3.0.0 - Diseño Profesional
"""

import tkinter as tk
from tkinter import ttk
from config.config import get_colors, FONTS, BUTTON_STYLES
import math

class Estilos:
    """
    Clase para gestionar los estilos y temas de la aplicación con diseño profesional.
    """
    
    def __init__(self, root):
        """
        Inicializa los estilos del sistema con diseño profesional.
        
        Args:
            root: La ventana principal de tkinter
        """
        self.root = root
        self.colors = get_colors(False)  # Tema claro estilo Cursor por defecto
        self._configurar_estilos()
    

    
    def _configurar_estilos(self):
        """Configura todos los estilos de la aplicación con diseño profesional"""
        style = ttk.Style(self.root)
        style.theme_use('clam')
        
        # Configurar colores según el tema
        self._configurar_estilos_generales(style)
        self._configurar_estilos_botones(style)
        self._configurar_estilos_tablas(style)
        self._configurar_estilos_barra_lateral(style)
        self._configurar_estilos_barra_superior(style)
        self._configurar_estilos_titulos(style)
        self._configurar_estilos_tarjetas(style)
        self._configurar_estilos_formularios(style)
        self._configurar_estilos_navegacion(style)
        self._configurar_estilos_estados(style)
    
    def _configurar_estilos_generales(self, style):
        """Configura estilos generales de widgets con diseño moderno"""
        # Frame principal con gradiente sutil
        style.configure('TFrame', 
                       background=self.colors['BACKGROUND'])
        
        # Labels con tipografía moderna
        style.configure('TLabel', 
                       background=self.colors['BACKGROUND'], 
                       foreground=self.colors['TEXT_PRIMARY'], 
                       font=FONTS['PRIMARY'])
        
        # Entries con diseño moderno y bordes redondeados
        style.configure('TEntry', 
                       font=FONTS['PRIMARY'], 
                       padding=(10, 8), 
                       relief='flat', 
                       borderwidth=1,
                       fieldbackground=self.colors['CARD_BACKGROUND'])
        style.map('TEntry',
                  foreground=[('disabled', self.colors['TEXT_MUTED']),
                              ('!disabled', self.colors['TEXT_PRIMARY'])],
                  bordercolor=[('focus', self.colors['PRIMARY']),
                               ('!focus', self.colors['BORDER'])],
                  fieldbackground=[('!disabled', self.colors['CARD_BACKGROUND'])])
        
        # Combobox con diseño moderno
        style.configure('TCombobox', 
                       font=FONTS['PRIMARY'], 
                       padding=(10, 8), 
                       borderwidth=1,
                       fieldbackground=self.colors['CARD_BACKGROUND'])
        style.map('TCombobox',
                  foreground=[('disabled', self.colors['TEXT_MUTED']),
                              ('readonly', self.colors['TEXT_PRIMARY']),
                              ('!disabled', '!readonly', self.colors['TEXT_PRIMARY'])],
                  bordercolor=[('focus', self.colors['PRIMARY']),
                               ('!focus', self.colors['BORDER'])],
                  fieldbackground=[('!disabled', '!readonly', self.colors['CARD_BACKGROUND'])],
                  selectbackground=[('!disabled', self.colors['PRIMARY'])],
                  selectforeground=[('!disabled', 'white')])
        
        # Notebook (pestañas) con diseño moderno
        style.configure('TNotebook.Tab', 
                       font=FONTS['SUBTITLE'], 
                       padding=[20, 12], 
                       background=self.colors['CARD_BACKGROUND'], 
                       foreground=self.colors['TEXT_PRIMARY'],
                       borderwidth=0)
        style.map('TNotebook.Tab', 
                  background=[('selected', self.colors['PRIMARY']), 
                              ('active', self.colors['HOVER'])], 
                  foreground=[('selected', 'white'),
                              ('active', self.colors['TEXT_PRIMARY'])])
        
        # Labelframe con diseño moderno
        style.configure('TLabelframe', 
                       background=self.colors['BACKGROUND'], 
                       font=FONTS['PRIMARY'], 
                       borderwidth=1, 
                       relief='flat',
                       bordercolor=self.colors['BORDER'])
        style.configure('TLabelframe.Label', 
                       background=self.colors['BACKGROUND'], 
                       foreground=self.colors['TEXT_PRIMARY'], 
                       font=FONTS['SUBTITLE'])
    
    def _configurar_estilos_botones(self, style):
        """Configura estilos de botones con diseño profesional moderno"""
        # Botón primario con gradiente
        style.configure(BUTTON_STYLES['PRIMARY'], 
                       font=FONTS['BUTTON'], 
                       padding=(20, 12), 
                       relief='flat', 
                       borderwidth=0, 
                       background=self.colors['PRIMARY'],
                       foreground='white')
        style.map(BUTTON_STYLES['PRIMARY'], 
                  background=[('active', self.colors['PRIMARY_DARK']),
                              ('pressed', self.colors['PRIMARY_DARK'])],
                  foreground=[('active', 'white'),
                              ('pressed', 'white')])
        
        # Botón secundario
        style.configure(BUTTON_STYLES['SECONDARY'], 
                       font=FONTS['BUTTON'], 
                       padding=(20, 12), 
                       relief='flat', 
                       borderwidth=0, 
                       background=self.colors['SECONDARY'],
                       foreground='white')
        style.map(BUTTON_STYLES['SECONDARY'], 
                  background=[('active', self.colors['SECONDARY_DARK']),
                              ('pressed', self.colors['SECONDARY_DARK'])],
                  foreground=[('active', 'white'),
                              ('pressed', 'white')])
        
        # Botón de contorno
        style.configure(BUTTON_STYLES['OUTLINE'], 
                       font=FONTS['BUTTON'], 
                       padding=(20, 12), 
                       relief='flat', 
                       borderwidth=2, 
                       background='transparent',
                       foreground=self.colors['PRIMARY'],
                       bordercolor=self.colors['PRIMARY'])
        style.map(BUTTON_STYLES['OUTLINE'], 
                  background=[('active', self.colors['PRIMARY']),
                              ('pressed', self.colors['PRIMARY_DARK'])],
                  foreground=[('active', 'white'),
                              ('pressed', 'white')])
        
        # Botón fantasma
        style.configure(BUTTON_STYLES['GHOST'], 
                       font=FONTS['BUTTON'], 
                       padding=(20, 12), 
                       relief='flat', 
                       borderwidth=0, 
                       background='transparent',
                       foreground=self.colors['TEXT_PRIMARY'])
        style.map(BUTTON_STYLES['GHOST'], 
                  background=[('active', self.colors['HOVER']),
                              ('pressed', self.colors['ACTIVE'])],
                  foreground=[('active', self.colors['TEXT_PRIMARY']),
                              ('pressed', self.colors['TEXT_PRIMARY'])])
        
        # Botón grande
        style.configure(BUTTON_STYLES['LARGE'], 
                       font=FONTS['TITLE'], 
                       padding=(30, 16), 
                       relief='flat', 
                       borderwidth=0, 
                       background=self.colors['PRIMARY'],
                       foreground='white')
        style.map(BUTTON_STYLES['LARGE'], 
                  background=[('active', self.colors['PRIMARY_DARK']),
                              ('pressed', self.colors['PRIMARY_DARK'])],
                  foreground=[('active', 'white'),
                              ('pressed', 'white')])
        
        # Botón pequeño
        style.configure(BUTTON_STYLES['SMALL'], 
                       font=FONTS['SECONDARY'], 
                       padding=(12, 8), 
                       relief='flat', 
                       borderwidth=0, 
                       background=self.colors['PRIMARY'],
                       foreground='white')
        style.map(BUTTON_STYLES['SMALL'], 
                  background=[('active', self.colors['PRIMARY_DARK']),
                              ('pressed', self.colors['PRIMARY_DARK'])],
                  foreground=[('active', 'white'),
                              ('pressed', 'white')])
        
        # Botón de icono
        style.configure(BUTTON_STYLES['ICON'], 
                       font=FONTS['ICON'], 
                       padding=(12, 12), 
                       relief='flat', 
                       borderwidth=0, 
                       background='transparent',
                       foreground=self.colors['TEXT_PRIMARY'])
        style.map(BUTTON_STYLES['ICON'], 
                  background=[('active', self.colors['HOVER']),
                              ('pressed', self.colors['ACTIVE'])],
                  foreground=[('active', self.colors['PRIMARY']),
                              ('pressed', self.colors['PRIMARY_DARK'])])
        
        # Botón flotante
        style.configure(BUTTON_STYLES['FLOATING'], 
                       font=FONTS['BUTTON'], 
                       padding=(16, 16), 
                       relief='flat', 
                       borderwidth=0, 
                       background=self.colors['PRIMARY'],
                       foreground='white')
        style.map(BUTTON_STYLES['FLOATING'], 
                  background=[('active', self.colors['PRIMARY_DARK']),
                              ('pressed', self.colors['PRIMARY_DARK'])],
                  foreground=[('active', 'white'),
                              ('pressed', 'white')])
        
        # Botón con gradiente
        style.configure(BUTTON_STYLES['GRADIENT'], 
                       font=FONTS['BUTTON'], 
                       padding=(20, 12), 
                       relief='flat', 
                       borderwidth=0, 
                       background=self.colors['PRIMARY'],
                       foreground='white')
        style.map(BUTTON_STYLES['GRADIENT'], 
                  background=[('active', self.colors['PRIMARY_DARK']),
                              ('pressed', self.colors['PRIMARY_DARK'])],
                  foreground=[('active', 'white'),
                              ('pressed', 'white')])
        
        # Botones para diálogos personalizados
        style.configure('Primary.TButton',
                       font=FONTS['BUTTON'],
                       padding=(14, 8),
                       relief='flat',
                       borderwidth=0,
                       background=self.colors['PRIMARY'],
                       foreground='white')
        style.map('Primary.TButton',
                  background=[('active', self.colors['PRIMARY_DARK']),
                              ('pressed', self.colors['PRIMARY_DARK'])],
                  foreground=[('active', 'white'),
                              ('pressed', 'white')])
        
        style.configure('Secondary.TButton',
                       font=FONTS['BUTTON'],
                       padding=(14, 8),
                       relief='flat',
                       borderwidth=1,
                       background='white',
                       foreground=self.colors['TEXT_PRIMARY'],
                       bordercolor=self.colors['BORDER'])
        style.map('Secondary.TButton',
                  background=[('active', self.colors['HOVER']),
                              ('pressed', self.colors['ACTIVE'])],
                  foreground=[('active', self.colors['TEXT_PRIMARY']),
                              ('pressed', self.colors['TEXT_PRIMARY'])],
                  bordercolor=[('active', self.colors['BORDER']),
                               ('pressed', self.colors['BORDER'])])
        
        style.configure('Danger.TButton',
                       font=FONTS['BUTTON'],
                       padding=(14, 8),
                       relief='flat',
                       borderwidth=0,
                       background='#dc3545',
                       foreground='white')
        style.map('Danger.TButton',
                  background=[('active', '#c82333'),
                              ('pressed', '#bd2130')],
                  foreground=[('active', 'white'),
                              ('pressed', 'white')])
        
        # Botones de éxito (mejorados)
        style.configure(BUTTON_STYLES['SUCCESS'], 
                       background=self.colors['SUCCESS'], 
                       foreground='white', 
                       borderwidth=0,
                       font=FONTS['BUTTON'],
                       padding=(16, 10))
        style.map(BUTTON_STYLES['SUCCESS'], 
                  background=[('active', self.colors['SUCCESS_DARK']),
                              ('pressed', self.colors['SUCCESS_DARK'])])
        
        # Botones de peligro (mejorados)
        style.configure(BUTTON_STYLES['DANGER'], 
                       background=self.colors['DANGER'], 
                       foreground='white', 
                       borderwidth=0,
                       font=FONTS['BUTTON'],
                       padding=(16, 10))
        style.map(BUTTON_STYLES['DANGER'], 
                  background=[('active', self.colors['DANGER_DARK']),
                              ('pressed', self.colors['DANGER_DARK'])])
        
        # Botones de información (mejorados)
        style.configure(BUTTON_STYLES['INFO'], 
                       background=self.colors['INFO'], 
                       foreground='white', 
                       borderwidth=0,
                       font=FONTS['BUTTON'],
                       padding=(16, 10))
        style.map(BUTTON_STYLES['INFO'], 
                  background=[('active', self.colors['INFO_DARK']),
                              ('pressed', self.colors['INFO_DARK'])])
        
        # Botones de advertencia (mejorados)
        style.configure(BUTTON_STYLES['WARNING'], 
                       background=self.colors['WARNING'], 
                       foreground=self.colors['DARK_TEXT'], 
                       borderwidth=0,
                       font=FONTS['BUTTON'],
                       padding=(16, 10))
        style.map(BUTTON_STYLES['WARNING'], 
                  background=[('active', self.colors['WARNING_DARK']),
                              ('pressed', self.colors['WARNING_DARK'])])
        
        # Botones de acento (mejorados)
        style.configure(BUTTON_STYLES['ACCENT'], 
                       background=self.colors['PRIMARY'], 
                       foreground='white', 
                       borderwidth=0,
                       font=FONTS['BUTTON'],
                       padding=(16, 10))
        style.map(BUTTON_STYLES['ACCENT'], 
                  background=[('active', self.colors['PRIMARY_DARK']),
                              ('pressed', self.colors['PRIMARY_DARK'])])
        
        # Configurar estilos de botones de menú
        self._configurar_estilos_botones_menu(style)
    
    def _configurar_estilos_botones_menu(self, style):
        """Configura estilos específicos para botones de menú con diseño moderno mejorado"""
        # Menú básico con hover moderno (mejorado)
        style.configure(BUTTON_STYLES['MENU'],
                       font=FONTS['MENU'],
                       background=self.colors['PRIMARY'],
                       borderwidth=0,
                       anchor='w',
                       padding=(18, 12),
                       relief='flat')
        
        style.configure('MenuMejoradoHover.TButton',
                       font=FONTS['MENU'],
                       foreground='white',
                       background=self.colors['PRIMARY_LIGHT'],
                       borderwidth=0,
                       anchor='w',
                       padding=(22, 16),
                       relief='flat')
        
        style.configure('MenuMejoradoActivo.TButton',
                       font=FONTS['MENU'],
                       foreground='white',
                       background=self.colors['PRIMARY_DARK'],
                       borderwidth=0,
                       anchor='w',
                       padding=(22, 16),
                       relief='flat')
        
        # Menú premium con diseño elegante
        style.configure(BUTTON_STYLES['MENU_PREMIUM'],
                       font=FONTS['CARD_TITLE'],
                       foreground='white',
                       background=self.colors['SECONDARY'],
                       borderwidth=0,
                       anchor='w',
                       padding=(25, 18),
                       relief='flat')
        
        style.configure('MenuPremiumHover.TButton',
                       font=FONTS['CARD_TITLE'],
                       foreground='white',
                       background=self.colors['SECONDARY_LIGHT'],
                       borderwidth=0,
                       anchor='w',
                       padding=(25, 18),
                       relief='flat')
        
        style.configure('MenuPremiumActivo.TButton',
                       font=FONTS['CARD_TITLE'],
                       foreground='white',
                       background=self.colors['SECONDARY_DARK'],
                       borderwidth=0,
                       anchor='w',
                       padding=(25, 18),
                       relief='flat')
        
        # Menú empresarial con diseño profesional mejorado
        style.configure(BUTTON_STYLES['MENU_ENTERPRISE'],
                       font=FONTS['MENU'],
                       foreground='white',
                       background=self.colors['SIDEBAR'],
                       borderwidth=0,
                       anchor='w',
                       padding=(16, 12),
                       relief='flat')
        
        style.configure('MenuEmpresarialHover.TButton',
                       font=FONTS['MENU'],
                       foreground='white',
                       background=self.colors['SIDEBAR_LIGHT'],
                       borderwidth=0,
                       anchor='w',
                       padding=(16, 12),
                       relief='flat')
        
        style.configure('MenuEmpresarialActivo.TButton',
                       font=FONTS['MENU'],
                       foreground='white',
                       background=self.colors['PRIMARY'],
                       borderwidth=0,
                       anchor='w',
                       padding=(16, 12),
                       relief='flat')
    
    def _configurar_estilos_tablas(self, style):
        """Configura estilos para tablas y treeviews con diseño moderno"""
        style.configure('Treeview', 
                       font=FONTS['SECONDARY'], 
                       rowheight=32, 
                       background=self.colors['CARD_BACKGROUND'], 
                       fieldbackground=self.colors['CARD_BACKGROUND'], 
                       bordercolor=self.colors['BORDER'], 
                       relief='flat',
                       borderwidth=1)
        
        style.configure('Treeview.Heading', 
                       font=FONTS['SUBTITLE'], 
                       padding=10, 
                       background=self.colors['PRIMARY'], 
                       foreground='white',
                       relief='flat',
                       borderwidth=0)
        style.map('Treeview',
                  background=[('selected', self.colors['PRIMARY'])],
                  foreground=[('selected', 'white')])
    
    def _configurar_estilos_barra_lateral(self, style):
        """Configura estilos para la barra lateral con diseño ultra moderno y profesional"""
        # Frame de la barra lateral
        style.configure('Sidebar.TFrame', 
                       background=self.colors['SIDEBAR'], 
                       relief='flat')
        
        # Header moderno
        style.configure('SidebarHeader.TFrame', 
                       background=self.colors['SIDEBAR'], 
                       relief='flat')
        
        # Logo moderno estilo Cursor (compacto)
        style.configure('LogoModerno.TLabel', 
                       background=self.colors['SIDEBAR'], 
                       foreground=self.colors['PRIMARY'], 
                       font=('Segoe UI', 24))
        
        # Título moderno estilo Cursor (compacto)
        style.configure('TituloModerno.TLabel', 
                       background=self.colors['SIDEBAR'], 
                       foreground=self.colors['SIDEBAR_TEXT'], 
                       font=('Segoe UI', 12, 'bold'))
        
        # Subtítulo moderno estilo Cursor (compacto)
        style.configure('SubtituloModerno.TLabel', 
                       background=self.colors['SIDEBAR'], 
                       foreground=self.colors['SIDEBAR_TEXT_SECONDARY'], 
                       font=('Segoe UI', 8))
        
        # Separador moderno
        style.configure('SeparatorModerno.TFrame', 
                       background=self.colors['SIDEBAR_LIGHT'], 
                       relief='flat', 
                       borderwidth=0, 
                       height=1)
        
        # Título de navegación
        style.configure('NavTitle.TLabel', 
                       background=self.colors['SIDEBAR'], 
                       foreground=self.colors['SIDEBAR_TEXT_SECONDARY'], 
                       font=('Segoe UI', 8, 'bold'),
                       padding=(0, 0, 0, 0))
        
        # Footer moderno
        style.configure('SidebarFooter.TFrame', 
                       background=self.colors['SIDEBAR'], 
                       relief='flat')
        
        style.configure('FooterModerno.TLabel', 
                       background=self.colors['SIDEBAR'], 
                       foreground=self.colors['SIDEBAR_TEXT_SECONDARY'], 
                       font=('Segoe UI', 8))
        
        # Status moderno
        style.configure('StatusModerno.TLabel', 
                       background=self.colors['SIDEBAR'], 
                       foreground=self.colors['SUCCESS'], 
                       font=('Segoe UI', 9))
        
        # Status dot moderno
        style.configure('StatusDotModerno.TLabel', 
                       background=self.colors['SIDEBAR'], 
                       foreground=self.colors['SUCCESS'], 
                       font=('Segoe UI', 10))
        
        # Botones de menú estilo Cursor (compactos)
        style.configure('MenuModerno.TButton',
                       font=('Segoe UI', 9),
                       foreground=self.colors['SIDEBAR_TEXT'],
                       background=self.colors['SIDEBAR'],
                       borderwidth=0,
                       anchor='w',
                       padding=(12, 8),
                       relief='flat')
        style.map('MenuModerno.TButton',
                  background=[('active', self.colors['HOVER']),
                              ('pressed', self.colors['HOVER'])],
                  foreground=[('active', self.colors['SIDEBAR_TEXT']),
                              ('pressed', self.colors['SIDEBAR_TEXT'])])
        
        # Botón hover estilo Cursor (compacto)
        style.configure('MenuModernoHover.TButton',
                       font=('Segoe UI', 9),
                       foreground=self.colors['SIDEBAR_TEXT'],
                       background=self.colors['HOVER'],
                       borderwidth=0,
                       anchor='w',
                       padding=(12, 8),
                       relief='flat')
        
        # Botón activo estilo Cursor (compacto)
        style.configure('MenuModernoActivo.TButton',
                       font=('Segoe UI', 9),
                       foreground='white',
                       background=self.colors['ACTIVE'],
                       borderwidth=0,
                       anchor='w',
                       padding=(12, 8),
                       relief='flat')
        style.map('MenuModernoActivo.TButton',
                  background=[('active', self.colors['ACTIVE']),
                              ('pressed', self.colors['ACTIVE'])],
                  foreground=[('active', 'white'),
                              ('pressed', 'white')])
    
    def _configurar_estilos_barra_superior(self, style):
        """Configura estilos para la barra superior con diseño moderno"""
        style.configure('Topbar.TFrame', 
                       background=self.colors['CARD_BACKGROUND'], 
                       relief='flat', 
                       borderwidth=0)
        
        style.configure('TopbarToggle.TButton',
                       font=FONTS['ICON'],
                       foreground=self.colors['TEXT_PRIMARY'],
                       background=self.colors['CARD_BACKGROUND'],
                       borderwidth=0,
                       padding=12)
        style.map('TopbarToggle.TButton',
                  background=[('active', self.colors['HOVER'])],
                  foreground=[('active', self.colors['PRIMARY'])])
    
    def _configurar_estilos_titulos(self, style):
        """Configura estilos para títulos y subtítulos con diseño moderno"""
        style.configure('Titulo.TLabel', 
                       font=FONTS['TITLE'], 
                       foreground=self.colors['PRIMARY'], 
                       background=self.colors['BACKGROUND'])
        
        style.configure('Subtitulo.TLabel', 
                       font=FONTS['SUBTITLE'], 
                       foreground=self.colors['TEXT_SECONDARY'], 
                       background=self.colors['BACKGROUND'])
        
        style.configure('TextoOscuro.TLabel', 
                       background=self.colors['CARD_BACKGROUND'], 
                       foreground=self.colors['TEXT_PRIMARY'], 
                       font=FONTS['SUBTITLE'])
        
        # Títulos de tarjetas
        style.configure('CardTitle.TLabel', 
                       font=FONTS['CARD_TITLE'], 
                       foreground=self.colors['TEXT_PRIMARY'], 
                       background=self.colors['CARD_BACKGROUND'])
        
        style.configure('CardSubtitle.TLabel', 
                       font=FONTS['CARD_SUBTITLE'], 
                       foreground=self.colors['TEXT_SECONDARY'], 
                       background=self.colors['CARD_BACKGROUND'])
        
        # Estadísticas
        style.configure('StatsLarge.TLabel', 
                       font=FONTS['STATS_LARGE'], 
                       foreground=self.colors['PRIMARY'], 
                       background=self.colors['CARD_BACKGROUND'])
        
        style.configure('StatsMedium.TLabel', 
                       font=FONTS['STATS_MEDIUM'], 
                       foreground=self.colors['TEXT_PRIMARY'], 
                       background=self.colors['CARD_BACKGROUND'])
        
        style.configure('StatsSmall.TLabel', 
                       font=FONTS['STATS_SMALL'], 
                       foreground=self.colors['TEXT_SECONDARY'], 
                       background=self.colors['CARD_BACKGROUND'])
    
    def _configurar_estilos_tarjetas(self, style):
        """Configura estilos para tarjetas y contenedores con diseño moderno"""
        style.configure('Card.TFrame', 
                       background=self.colors['CARD_BACKGROUND'], 
                       relief='flat', 
                       borderwidth=1,
                       bordercolor=self.colors['CARD_BORDER'])
        
        style.configure('Card.TLabel', 
                       background=self.colors['CARD_BACKGROUND'], 
                       foreground=self.colors['TEXT_PRIMARY'])
        
        # Tarjeta de cajero
        style.configure('CajeroCard.TFrame', 
                       background=self.colors['CARD_BACKGROUND'], 
                       relief='flat', 
                       borderwidth=1,
                       bordercolor=self.colors['CARD_BORDER'])
        
        style.configure('CajeroCard.TLabel', 
                       background=self.colors['CARD_BACKGROUND'], 
                       foreground=self.colors['TEXT_PRIMARY'], 
                       font=FONTS['SECONDARY'])
        
        # Tarjeta con sombra
        style.configure('CardShadow.TFrame', 
                       background=self.colors['CARD_BACKGROUND'], 
                       relief='flat', 
                       borderwidth=0)
        
        # Tarjeta de estadísticas
        style.configure('StatsCard.TFrame', 
                       background=self.colors['CARD_BACKGROUND'], 
                       relief='flat', 
                       borderwidth=1,
                       bordercolor=self.colors['CARD_BORDER'])
        
        # Tarjeta de acción
        style.configure('ActionCard.TFrame', 
                       background=self.colors['CARD_BACKGROUND'], 
                       relief='flat', 
                       borderwidth=1,
                       bordercolor=self.colors['PRIMARY'])
    
    def _configurar_estilos_formularios(self, style):
        """Configura estilos para formularios con diseño moderno"""
        # Labels de formulario
        style.configure('FormLabel.TLabel', 
                       font=FONTS['SUBTITLE'], 
                       foreground=self.colors['TEXT_PRIMARY'], 
                       background=self.colors['BACKGROUND'])
        
        # Entradas de formulario
        style.configure('FormEntry.TEntry', 
                       font=FONTS['PRIMARY'], 
                       padding=(12, 10), 
                       relief='flat', 
                       borderwidth=1,
                       fieldbackground=self.colors['CARD_BACKGROUND'])
        style.map('FormEntry.TEntry',
                  bordercolor=[('focus', self.colors['PRIMARY']),
                               ('!focus', self.colors['BORDER'])])
        
        # Botones de formulario
        style.configure('FormButton.TButton', 
                       font=FONTS['BUTTON'], 
                       padding=(20, 12), 
                       relief='flat', 
                       borderwidth=0, 
                       background=self.colors['PRIMARY'],
                       foreground='white')
        style.map('FormButton.TButton', 
                  background=[('active', self.colors['PRIMARY_DARK']),
                              ('pressed', self.colors['PRIMARY_DARK'])])
    
    def _configurar_estilos_navegacion(self, style):
        """Configura estilos para navegación con diseño moderno"""
        # Breadcrumb
        style.configure('Breadcrumb.TLabel', 
                       font=FONTS['SECONDARY'], 
                       foreground=self.colors['TEXT_SECONDARY'], 
                       background=self.colors['BACKGROUND'])
        
        # Navegación activa
        style.configure('NavActive.TLabel', 
                       font=FONTS['SUBTITLE'], 
                       foreground=self.colors['PRIMARY'], 
                       background=self.colors['BACKGROUND'])
        
        # Navegación inactiva
        style.configure('NavInactive.TLabel', 
                       font=FONTS['SUBTITLE'], 
                       foreground=self.colors['TEXT_SECONDARY'], 
                       background=self.colors['BACKGROUND'])
    
    def _configurar_estilos_estados(self, style):
        """Configura estilos para diferentes estados con diseño moderno"""
        # Estado de éxito
        style.configure('Success.TLabel', 
                       font=FONTS['SUBTITLE'], 
                       foreground=self.colors['SUCCESS'], 
                       background=self.colors['BACKGROUND'])
        
        # Estado de error
        style.configure('Error.TLabel', 
                       font=FONTS['SUBTITLE'], 
                       foreground=self.colors['DANGER'], 
                       background=self.colors['BACKGROUND'])
        
        # Estado de advertencia
        style.configure('Warning.TLabel', 
                       font=FONTS['SUBTITLE'], 
                       foreground=self.colors['WARNING'], 
                       background=self.colors['BACKGROUND'])
        
        # Estado de información
        style.configure('Info.TLabel', 
                       font=FONTS['SUBTITLE'], 
                       foreground=self.colors['INFO'], 
                       background=self.colors['BACKGROUND'])
    
    def get_color(self, color_name: str) -> str:
        """
        Obtiene un color específico del tema actual.
        
        Args:
            color_name: Nombre del color a obtener
            
        Returns:
            El valor hexadecimal del color
        """
        return self.colors.get(color_name, '#000000')
    

    

    
    def get_gradient_colors(self, gradient_name: str) -> tuple:
        """
        Obtiene los colores de un gradiente específico.
        
        Args:
            gradient_name: Nombre del gradiente
            
        Returns:
            Tupla con los colores del gradiente
        """
        gradients = {
            'PRIMARY': (self.colors['PRIMARY'], self.colors['PRIMARY_DARK']),
            'SECONDARY': (self.colors['SECONDARY'], self.colors['SECONDARY_DARK']),
            'SUCCESS': (self.colors['SUCCESS'], self.colors['SUCCESS_DARK']),
            'DANGER': (self.colors['DANGER'], self.colors['DANGER_DARK']),
            'SIDEBAR': (self.colors['SIDEBAR'], self.colors['SIDEBAR_DARK'])
        }
        return gradients.get(gradient_name, (self.colors['PRIMARY'], self.colors['PRIMARY_DARK']))
    
    def get_shadow(self, shadow_name: str) -> str:
        """
        Obtiene una sombra específica del tema actual.
        
        Args:
            shadow_name: Nombre de la sombra
            
        Returns:
            El valor CSS de la sombra
        """
        return self.colors.get(shadow_name, 'none') 