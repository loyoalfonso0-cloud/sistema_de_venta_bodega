"""
Configuración del Sistema de Supermercado
========================================

Este módulo contiene todas las configuraciones, constantes y parámetros
del sistema de supermercado.

Autor: Sistema de Supermercado
Versión: 2.0.1
"""

import os
from pathlib import Path

# Configuración de la aplicación
APP_NAME = "bodega.py - Sistema de Gestión"
APP_VERSION = "2.0.1"
APP_AUTHOR = "Sistema de Supermercado"

# Configuración de la ventana principal (compacto para pantallas pequeñas)
WINDOW_WIDTH = 900
WINDOW_HEIGHT = 600
WINDOW_MIN_WIDTH = 800
WINDOW_MIN_HEIGHT = 500

# Configuración de la barra lateral (más compacta)
SIDEBAR_WIDTH = 180

# Configuración de la base de datos
DATABASE_NAME = "supermercado.db"
DATABASE_PATH = os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(__file__))), DATABASE_NAME)

# Configuración de imágenes
IMAGES_DIR = os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(__file__))), "assets", "images")

# Configuración de seguridad
SUPERVISOR_PASSWORD = "123456789"

# Configuración de tasas de cambio por defecto
DEFAULT_USD_RATE = 36.0
DEFAULT_EUR_RATE = 40.0

# Configuración de impresión
PRINT_ENCODING = "cp1252"  # Para Windows
PRINT_FALLBACK_ENCODING = "cp850"  # Para impresoras más antiguas

# Configuración de cache
CACHE_CLEANUP_INTERVAL = 300000  # 5 minutos en milisegundos
CACHE_MAX_ITEMS = 100

# Configuración de animaciones y efectos visuales
ANIMATION_DURATION = 300  # milisegundos
HOVER_DELAY = 150  # milisegundos
TRANSITION_DURATION = 200  # milisegundos
SHADOW_BLUR = 10  # píxeles
BORDER_RADIUS = 6  # píxeles
CARD_PADDING = 16  # píxeles
BUTTON_BORDER_RADIUS = 4  # píxeles

# Configuración de debounce
DEBOUNCE_AUTOCOMPLETE = 300  # milisegundos
DEBOUNCE_TASA = 500  # milisegundos
DEBOUNCE_VUELTO = 300  # milisegundos

# Configuración de búsqueda
MIN_SEARCH_CHARS = 2
MAX_SEARCH_RESULTS = 8

# Configuración de gráficos
GRAPH_FIGSIZE = (12, 9.5)
GRAPH_DPI = 300

# Configuración de colores (tema claro - diseño profesional moderno)
COLORS_LIGHT = {
    'PRIMARY': "#007ACC",  # Azul Cursor claro
    'PRIMARY_DARK': "#005A9E",
    'PRIMARY_LIGHT': "#1E8AD6",
    'SECONDARY': "#8B5CF6",  # Violeta
    'SECONDARY_DARK': "#7C3AED",
    'SECONDARY_LIGHT': "#A78BFA",
    'SUCCESS': "#10B981",  # Verde esmeralda
    'SUCCESS_DARK': "#059669",
    'SUCCESS_LIGHT': "#34D399",
    'DANGER': "#EF4444",  # Rojo moderno
    'DANGER_DARK': "#DC2626",
    'DANGER_LIGHT': "#F87171",
    'WARNING': "#F59E0B",  # Ámbar
    'WARNING_DARK': "#D97706",
    'WARNING_LIGHT': "#FBBF24",
    'INFO': "#06B6D4",  # Cian
    'INFO_DARK': "#0891B2",
    'INFO_LIGHT': "#22D3EE",
    'SIDEBAR': "#F3F3F3",  # Gris claro estilo Cursor
    'SIDEBAR_DARK': "#E8E8E8",
    'SIDEBAR_LIGHT': "#F8F8F8",
    'SIDEBAR_TEXT': "#333333",  # Texto oscuro estilo Cursor
    'SIDEBAR_TEXT_SECONDARY': "#666666",
    'DARK_TEXT': "#1E293B",
    'BACKGROUND': "#F8FAFC",  # Slate muy claro
    'BACKGROUND_SECONDARY': "#F1F5F9",
    'CARD_BACKGROUND': "#FFFFFF",
    'CARD_BORDER': "#E2E8F0",
    'CARD_SHADOW': "#1E293B",
    'TEXT_PRIMARY': "#1E293B",
    'TEXT_SECONDARY': "#64748B",
    'TEXT_MUTED': "#94A3B8",
    'BORDER': "#E0E0E0",  # Bordes estilo Cursor
    'BORDER_LIGHT': "#F0F0F0",
    'HOVER': "#F5F5F5",  # Hover estilo Cursor
    'ACTIVE': "#E8F4FD",  # Activo estilo Cursor (azul claro)
    'GRADIENT_PRIMARY': "linear-gradient(135deg, #6366F1 0%, #8B5CF6 100%)",
    'GRADIENT_SECONDARY': "linear-gradient(135deg, #8B5CF6 0%, #EC4899 100%)",
    'GRADIENT_SUCCESS': "linear-gradient(135deg, #10B981 0%, #059669 100%)",
    'GRADIENT_DANGER': "linear-gradient(135deg, #EF4444 0%, #DC2626 100%)",
    'GRADIENT_SIDEBAR': "linear-gradient(180deg, #1E293B 0%, #0F172A 100%)",
    'SHADOW_SM': "0 1px 2px 0 rgba(0, 0, 0, 0.05)",
    'SHADOW_MD': "0 4px 6px -1px rgba(0, 0, 0, 0.1), 0 2px 4px -1px rgba(0, 0, 0, 0.06)",
    'SHADOW_LG': "0 10px 15px -3px rgba(0, 0, 0, 0.1), 0 4px 6px -2px rgba(0, 0, 0, 0.05)",
    'SHADOW_XL': "0 20px 25px -5px rgba(0, 0, 0, 0.1), 0 10px 10px -5px rgba(0, 0, 0, 0.04)"
}

# Configuración de colores (tema oscuro estilo Cursor - diseño ultra moderno)
COLORS_DARK = {
    'PRIMARY': "#3B82F6",  # Azul Cursor
    'PRIMARY_DARK': "#2563EB",
    'PRIMARY_LIGHT': "#60A5FA",
    'SECONDARY': "#8B5CF6",  # Violeta
    'SECONDARY_DARK': "#7C3AED",
    'SECONDARY_LIGHT': "#A78BFA",
    'SUCCESS': "#10B981",  # Verde esmeralda
    'SUCCESS_DARK': "#059669",
    'SUCCESS_LIGHT': "#34D399",
    'DANGER': "#EF4444",  # Rojo moderno
    'DANGER_DARK': "#DC2626",
    'DANGER_LIGHT': "#F87171",
    'WARNING': "#F59E0B",  # Ámbar
    'WARNING_DARK': "#D97706",
    'WARNING_LIGHT': "#FBBF24",
    'INFO': "#06B6D4",  # Cian
    'INFO_DARK': "#0891B2",
    'INFO_LIGHT': "#22D3EE",
    'SIDEBAR': "#1E1E1E",  # Gris muy oscuro estilo Cursor
    'SIDEBAR_DARK': "#181818",
    'SIDEBAR_LIGHT': "#252526",
    'SIDEBAR_TEXT': "#CCCCCC",  # Texto claro estilo Cursor
    'SIDEBAR_TEXT_SECONDARY': "#858585",
    'DARK_TEXT': "#E5E5E5",
    'BACKGROUND': "#1E1E1E",  # Fondo principal estilo Cursor
    'BACKGROUND_SECONDARY': "#252526",
    'CARD_BACKGROUND': "#252526",  # Cards estilo Cursor
    'CARD_BORDER': "#3E3E42",
    'CARD_SHADOW': "#000000",
    'TEXT_PRIMARY': "#CCCCCC",  # Texto principal estilo Cursor
    'TEXT_SECONDARY': "#858585",
    'TEXT_MUTED': "#6A6A6A",
    'BORDER': "#3E3E42",  # Bordes estilo Cursor
    'BORDER_LIGHT': "#464647",
    'HOVER': "#2A2D2E",  # Hover estilo Cursor
    'ACTIVE': "#094771",  # Activo estilo Cursor (azul oscuro)
    'GRADIENT_PRIMARY': "linear-gradient(135deg, #3B82F6 0%, #8B5CF6 100%)",
    'GRADIENT_SECONDARY': "linear-gradient(135deg, #8B5CF6 0%, #EC4899 100%)",
    'GRADIENT_SUCCESS': "linear-gradient(135deg, #10B981 0%, #059669 100%)",
    'GRADIENT_DANGER': "linear-gradient(135deg, #EF4444 0%, #DC2626 100%)",
    'GRADIENT_SIDEBAR': "linear-gradient(180deg, #1E1E1E 0%, #181818 100%)",
    'SHADOW_SM': "0 1px 2px 0 rgba(0, 0, 0, 0.5)",
    'SHADOW_MD': "0 4px 6px -1px rgba(0, 0, 0, 0.6), 0 2px 4px -1px rgba(0, 0, 0, 0.5)",
    'SHADOW_LG': "0 10px 15px -3px rgba(0, 0, 0, 0.6), 0 4px 6px -2px rgba(0, 0, 0, 0.5)",
    'SHADOW_XL': "0 20px 25px -5px rgba(0, 0, 0, 0.6), 0 10px 10px -5px rgba(0, 0, 0, 0.5)"
}

# Configuración de fuentes (diseño profesional moderno - compacto)
FONTS = {
    'PRIMARY': ('Segoe UI', 10),
    'SECONDARY': ('Segoe UI', 9),
    'TITLE': ('Segoe UI', 20, 'bold'),
    'SUBTITLE': ('Segoe UI', 12, 'bold'),
    'BUTTON': ('Segoe UI', 10, 'bold'),
    'MENU': ('Segoe UI', 11, 'bold'),
    'SIDEBAR_TITLE': ('Segoe UI', 16, 'bold'),
    'SIDEBAR_LOGO': ('Segoe UI', 28, 'bold'),
    'CARD_TITLE': ('Segoe UI', 14, 'bold'),
    'CARD_SUBTITLE': ('Segoe UI', 11),
    'STATS_LARGE': ('Segoe UI', 28, 'bold'),
    'STATS_MEDIUM': ('Segoe UI', 18, 'bold'),
    'STATS_SMALL': ('Segoe UI', 12, 'bold'),
    'ICON': ('Segoe UI', 14),
    'CODE': ('Consolas', 9),
    'DISPLAY': ('Segoe UI', 40, 'bold')
}

# Configuración de estilos de botones (diseño profesional moderno)
BUTTON_STYLES = {
    'SUCCESS': 'Exito.TButton',
    'DANGER': 'Peligro.TButton',
    'WARNING': 'Advertencia.TButton',
    'INFO': 'Info.TButton',
    'ACCENT': 'Accent.TButton',
    'MENU': 'Menu.TButton',
    'MENU_IMPROVED': 'MenuMejorado.TButton',
    'MENU_PREMIUM': 'MenuPremium.TButton',
    'MENU_ENTERPRISE': 'MenuEmpresarial.TButton',
    'PRIMARY': 'Primario.TButton',
    'SECONDARY': 'Secundario.TButton',
    'OUTLINE': 'Contorno.TButton',
    'GHOST': 'Fantasma.TButton',
    'LARGE': 'Grande.TButton',
    'SMALL': 'Pequeno.TButton',
    'ICON': 'Icono.TButton',
    'FLOATING': 'Flotante.TButton',
    'GRADIENT': 'Gradiente.TButton'
}

# Configuración de atajos de teclado
KEYBOARD_SHORTCUTS = {
    'EXIT': '<Control-q>',
    'ADMIN_MODE': '<Control-e>',
    'CASHIER_MODE': '<Control-a>',
    'CLOSE_WINDOW': '<Escape>',
    'REFRESH': '<Control-r>',
    'NEW_PRODUCT': '<Control-n>',
    'SAVE': '<Control-s>',
    'DELETE': '<Delete>',
    'SEARCH': '<Control-f>',
    'PRINT': '<Control-p>',
    'THEME_TOGGLE': '<Control-t>'
}

# Configuración de módulos
MODULES = {
    'CAJERO': 'cajero',
    'PRODUCTOS': 'productos',
    'CATEGORIAS': 'categorias',
    'INVENTARIO': 'inventario',
}

# Configuración de métodos de pago
PAYMENT_METHODS = [
    "Efectivo",
    "Tarjeta de Débito",
    "Tarjeta de Crédito",
    "Transferencia",
    "Pago Móvil"
]

# Configuración de categorías por defecto
DEFAULT_CATEGORIES = [
    "Alimentos",
    "Bebidas",
    "Limpieza",
    "Higiene Personal",
    "Electrónicos",
    "Ropa",
    "Hogar",
    "Otros"
]

# Configuración de archivos de factura
INVOICE_FILE_PREFIX = "factura_"
INVOICE_FILE_EXTENSIONS = [".txt", ".pdf"]

# Configuración de exportación de gráficos
GRAPH_EXPORT_EXTENSIONS = [".png", ".pdf", ".jpg"]

# Configuración de iconos y elementos visuales (mejorados)
ICONS = {
    'HOME': '🏠',
    'PRODUCTS': '📦',
    'CATEGORIES': '📁',
    'CASHIER': '💵',
    'ACCOUNTING': '📊',
    'SETTINGS': '⚙️',
    'USER': '👤',
    'SEARCH': '🔍',
    'ADD': '➕',
    'EDIT': '✏️',
    'DELETE': '🗑️',
    'SAVE': '💾',
    'PRINT': '🖨️',
    'EXPORT': '📤',
    'IMPORT': '📥',
    'REFRESH': '🔄',
    'CLOSE': '✕',
    'SUCCESS': '✓',
    'ERROR': '✕',
    'WARNING': '⚠',
    'INFO': 'ℹ',
    'MONEY': '💰',
    'CHART': '📈',
    'CALENDAR': '📅',
    'CLOCK': '🕐',
    'SHOPPING_CART': '🛒',
    'RECEIPT': '🧾',
    'INVENTORY': '📋',
    'REPORTS': '📊',
    'BACKUP': '💾',
    'RESTORE': '🔄',
    'THEME': '🎨',
    'LANGUAGE': '🌐',
    'HELP': '❓',
    'ABOUT': 'ℹ',
    'SCAN': '📷',
    'PREVIEW': '👁',
    'CLEAR': '🧹',
    'INCREASE': '▲',
    'DECREASE': '▼',
    'CANCEL': '✕',
    'CONFIRM': '✓',
    'ANNULLED': '⚠'
}

# Configuración de validación
VALIDATION_RULES = {
    'MIN_PRODUCT_NAME_LENGTH': 2,
    'MAX_PRODUCT_NAME_LENGTH': 100,
    'MIN_PRICE': 0.0,
    'MAX_PRICE': 999999.99,
    'MIN_STOCK': 0,
    'MAX_STOCK': 999999,
    'MIN_CATEGORY_NAME_LENGTH': 2,
    'MAX_CATEGORY_NAME_LENGTH': 50
}

# Configuración de mensajes
MESSAGES = {
    'WELCOME': "Bienvenido al Sistema de Gestión de Supermercado",
    'EXIT_CONFIRM': "¿Estás seguro de que quieres cerrar sesión?",
    'SUCCESS_SAVE': "✅ Datos guardados correctamente",
    'ERROR_SAVE': "❌ Error al guardar los datos",
    'CONFIRM_DELETE': "⚠️ ¿Está seguro de que desea eliminar este elemento?",
    'SUCCESS_DELETE': "✅ Elemento eliminado correctamente",
    'ERROR_DELETE': "❌ Error al eliminar el elemento",
    'INVALID_INPUT': "⚠️ Por favor, verifique los datos ingresados",
    'NO_SELECTION': "ℹ️ Por favor, seleccione un elemento",
    'DATABASE_ERROR': "❌ Error en la base de datos",
    'NETWORK_ERROR': "❌ Error de conexión",
    'PRINT_SUCCESS': "✅ Documento enviado a la impresora",
    'PRINT_ERROR': "❌ Error al imprimir el documento",
    'THEME_CHANGED': "🎨 Tema cambiado correctamente",
    'SETTINGS_SAVED': "✅ Configuración guardada",
    'BACKUP_SUCCESS': "✅ Respaldo creado exitosamente",
    'RESTORE_SUCCESS': "✅ Restauración completada",
    'IMPORT_SUCCESS': "✅ Datos importados correctamente",
    'EXPORT_SUCCESS': "✅ Datos exportados correctamente",
    'LOADING': "⏳ Cargando...",
    'PROCESSING': "⚙️ Procesando...",
    'CONNECTING': "🌐 Conectando...",
    'SYNCING': "🔄 Sincronizando..."
}

def get_database_path():
    """Retorna la ruta completa de la base de datos"""
    return DATABASE_PATH

def get_images_path():
    """Retorna la ruta completa del directorio de imágenes"""
    return IMAGES_DIR

def ensure_directories():
    """Asegura que los directorios necesarios existan"""
    directories = [
        os.path.dirname(DATABASE_PATH),
        IMAGES_DIR
    ]
    
    for directory in directories:
        Path(directory).mkdir(parents=True, exist_ok=True)

def get_colors(dark_theme=False):
    """Retorna el diccionario de colores según el tema"""
    return COLORS_DARK if dark_theme else COLORS_LIGHT

def get_icon(icon_name: str) -> str:
    """
    Obtiene un icono específico.
    
    Args:
        icon_name: Nombre del icono a obtener
        
    Returns:
        El emoji del icono
    """
    return ICONS.get(icon_name, "❓") 