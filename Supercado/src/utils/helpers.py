"""
Utilidades y Funciones Auxiliares del Sistema de Supermercado
===========================================================

Este módulo contiene funciones auxiliares y utilidades que son utilizadas
en diferentes partes del sistema de supermercado.

Autor: Sistema de Supermercado
Versión: 2.0.1
"""

import os
import platform
import subprocess
import webbrowser
from datetime import datetime
from typing import Optional, List, Dict, Any
from tkinter import messagebox, filedialog
# messagebox se mantiene para uso interno de DialogHelper
import tkinter as tk
from config.config import (
    PRINT_ENCODING, PRINT_FALLBACK_ENCODING, 
    INVOICE_FILE_PREFIX, INVOICE_FILE_EXTENSIONS,
    GRAPH_EXPORT_EXTENSIONS, MESSAGES
)

# Importaciones opcionales con manejo de errores
PIL_AVAILABLE = False
MATPLOTLIB_AVAILABLE = False
PYWIN32_AVAILABLE = False

try:
    from PIL import Image, ImageTk, ImageOps
    PIL_AVAILABLE = True
except ImportError:
    print("ADVERTENCIA: PIL/Pillow no está instalado. Las imágenes no se mostrarán.")
    print("Para instalar: pip install Pillow")

try:
    import matplotlib.pyplot as plt
    from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
    MATPLOTLIB_AVAILABLE = True
except ImportError:
    print("ADVERTENCIA: matplotlib no está instalado. Los gráficos no estarán disponibles.")
    print("Para instalar: pip install matplotlib")

# Intentar importar módulos de Windows para impresión
if platform.system() == "Windows":
    try:
        import win32print
        PYWIN32_AVAILABLE = True
    except ImportError:
        PYWIN32_AVAILABLE = False
        print("ADVERTENCIA: Módulo pywin32 no encontrado. La impresión directa en Windows no estará disponible.")
        print("Para habilitar la impresión directa en Windows, instale pywin32: pip install pywin32")

class DialogHelper:
    """Clase para manejar diálogos centrados"""
    
    @staticmethod
    def centrar_ventana(ventana, parent=None):
        """
        Centra una ventana Toplevel en la pantalla o relativa a su padre.
        
        Args:
            ventana: Ventana Toplevel a centrar
            parent: Ventana padre (opcional, si se proporciona centra relativo a ella)
        """
        try:
            ventana.update_idletasks()
            
            if parent:
                # Centrar relativo a la ventana padre
                parent_x = parent.winfo_x()
                parent_y = parent.winfo_y()
                parent_width = parent.winfo_width()
                parent_height = parent.winfo_height()
                
                ventana_width = ventana.winfo_width()
                ventana_height = ventana.winfo_height()
                
                x = parent_x + (parent_width // 2) - (ventana_width // 2)
                y = parent_y + (parent_height // 2) - (ventana_height // 2)
            else:
                # Centrar en la pantalla
                screen_width = ventana.winfo_screenwidth()
                screen_height = ventana.winfo_screenheight()
                
                ventana_width = ventana.winfo_width()
                ventana_height = ventana.winfo_height()
                
                # Si las dimensiones son inválidas, usar las requeridas
                if ventana_width <= 1 or ventana_height <= 1:
                    ventana_width = ventana.winfo_reqwidth()
                    ventana_height = ventana.winfo_reqheight()
                
                x = (screen_width // 2) - (ventana_width // 2)
                y = (screen_height // 2) - (ventana_height // 2)
            
            ventana.geometry(f"+{x}+{y}")
        except Exception:
            pass
    
    @staticmethod
    def _centrar_dialogo_messagebox(parent=None):
        """
        Intenta centrar un diálogo messagebox después de que se muestre.
        Usa múltiples intentos para asegurar que funcione.
        """
        def intentar_centrar(intento=0):
            try:
                root = parent if parent else tk._default_root
                if root is None:
                    return
                
                # Buscar todas las ventanas Toplevel
                for widget in root.winfo_children():
                    if isinstance(widget, tk.Toplevel):
                        # Verificar si es un diálogo messagebox (tiene título típico)
                        titulo = widget.title()
                        if titulo and widget.winfo_viewable():
                            DialogHelper.centrar_ventana(widget, parent)
                            return
                
                # Si no se encontró, intentar de nuevo
                if intento < 5:
                    root.after(50, lambda: intentar_centrar(intento + 1))
            except Exception:
                pass
        
        root = parent if parent else tk._default_root
        if root:
            # Intentar inmediatamente y luego con delays
            root.after(1, lambda: intentar_centrar(0))
            root.after(10, lambda: intentar_centrar(1))
            root.after(50, lambda: intentar_centrar(2))
            root.after(100, lambda: intentar_centrar(3))
            root.after(200, lambda: intentar_centrar(4))
    
    @staticmethod
    def showinfo(title, message, parent=None, icon='info'):
        """Muestra un diálogo de información centrado con diseño profesional"""
        try:
            from ui.dialog import InfoDialog
            # Detectar si es un mensaje de éxito
            if 'éxito' in message.lower() or 'exitosamente' in message.lower() or 'generada' in title.lower() or '✅' in message:
                icon = 'success'
            dialog = InfoDialog(parent or tk._default_root, title, message, icon=icon)
            return dialog.show()
        except Exception:
            # Fallback a messagebox estándar
            root = parent if parent else tk._default_root
            if root:
                root.update_idletasks()
                DialogHelper._centrar_dialogo_messagebox(parent)
            return messagebox.showinfo(title, message, parent=parent)
    
    @staticmethod
    def showwarning(title, message, parent=None):
        """Muestra un diálogo de advertencia centrado con diseño profesional"""
        try:
            from ui.dialog import InfoDialog
            dialog = InfoDialog(parent or tk._default_root, title, message, icon='warning')
            return dialog.show()
        except Exception:
            # Fallback a messagebox estándar
            root = parent if parent else tk._default_root
            if root:
                root.update_idletasks()
                DialogHelper._centrar_dialogo_messagebox(parent)
            return messagebox.showwarning(title, message, parent=parent)
    
    @staticmethod
    def showerror(title, message, parent=None):
        """Muestra un diálogo de error centrado con diseño profesional"""
        try:
            from ui.dialog import InfoDialog
            dialog = InfoDialog(parent or tk._default_root, title, message, icon='error')
            return dialog.show()
        except Exception:
            # Fallback a messagebox estándar
            root = parent if parent else tk._default_root
            if root:
                root.update_idletasks()
                DialogHelper._centrar_dialogo_messagebox(parent)
            return messagebox.showerror(title, message, parent=parent)
    
    @staticmethod
    def askyesno(title, message, parent=None):
        """Muestra un diálogo de confirmación centrado con diseño profesional"""
        try:
            from ui.dialog import ConfirmDialog
            dialog = ConfirmDialog(parent or tk._default_root, title, message, icon='question')
            return dialog.show()
        except Exception:
            # Fallback a messagebox estándar
            root = parent if parent else tk._default_root
            if root:
                root.update_idletasks()
                DialogHelper._centrar_dialogo_messagebox(parent)
            return messagebox.askyesno(title, message, parent=parent)
    
    @staticmethod
    def askquestion(title, message, parent=None):
        """Muestra un diálogo de pregunta centrado con diseño profesional"""
        try:
            from ui.dialog import ConfirmDialog
            dialog = ConfirmDialog(parent or tk._default_root, title, message, icon='question')
            return dialog.show()
        except Exception:
            # Fallback a messagebox estándar
            root = parent if parent else tk._default_root
            if root:
                root.update_idletasks()
                DialogHelper._centrar_dialogo_messagebox(parent)
            return messagebox.askquestion(title, message, parent=parent)

class ImageHelper:
    """Clase para manejar operaciones con imágenes"""
    
    @staticmethod
    def load_and_resize_image(image_path: str, max_width: int = 140, max_height: int = 140):
        """
        Carga y redimensiona una imagen.
        
        Args:
            image_path: Ruta de la imagen
            max_width: Ancho máximo
            max_height: Alto máximo
            
        Returns:
            Imagen de tkinter o None si hay error
        """
        if not PIL_AVAILABLE:
            return None
            
        try:
            if not os.path.exists(image_path):
                return None
                
            image = Image.open(image_path)
            image_resized = ImageOps.contain(image, (max_width, max_height))
            return ImageTk.PhotoImage(image_resized)
        except Exception as e:
            print(f"Error al cargar imagen: {e}")
            return None

class PrintHelper:
    """Clase para manejar operaciones de impresión"""
    
    @staticmethod
    def print_direct_windows(text_content: str) -> bool:
        """
        Imprime directamente en Windows usando win32print.
        
        Args:
            text_content: Contenido a imprimir
            
        Returns:
            True si se imprimió correctamente, False en caso contrario
        """
        if not PYWIN32_AVAILABLE:
            DialogHelper.showwarning("Impresión no disponible", 
                                 "La impresión directa requiere 'pywin32' en Windows.")
            return False
            
        try:
            printer_name = win32print.GetDefaultPrinter()
            hPrinter = win32print.OpenPrinter(printer_name)
            
            try:
                hJob = win32print.StartDocPrinter(hPrinter, 1, ("Factura Supermercado", None, "RAW"))
                try:
                    win32print.StartPagePrinter(hPrinter)
                    bytes_to_print = text_content.encode(PRINT_ENCODING, errors="replace")
                    win32print.WritePrinter(hPrinter, bytes_to_print)
                    win32print.EndPagePrinter(hPrinter)
                finally:
                    win32print.EndDocPrinter(hPrinter)
            finally:
                win32print.ClosePrinter(hPrinter)
                
            DialogHelper.showinfo("Impresión Enviada", f"Factura enviada a la impresora: {printer_name}")
            return True
            
        except Exception as e:
            DialogHelper.showerror("Error de Impresión", f"No se pudo imprimir directamente:\n{e}")
            return False

class FileHelper:
    """Clase para manejar operaciones con archivos"""
    
    @staticmethod
    def save_invoice_as_text(invoice_content: str, parent_window=None) -> Optional[str]:
        """
        Guarda la factura como archivo de texto.
        
        Args:
            invoice_content: Contenido de la factura
            parent_window: Ventana padre para el diálogo
            
        Returns:
            Ruta del archivo guardado o None si se canceló
        """
        try:
            filename = f"{INVOICE_FILE_PREFIX}{datetime.now().strftime('%Y%m%d_%H%M%S')}.txt"
            filepath = filedialog.asksaveasfilename(
                initialfile=filename,
                defaultextension=".txt",
                filetypes=[("Text files", "*.txt"), ("All files", "*.*")],
                parent=parent_window
            )
            
            if filepath:
                with open(filepath, "w", encoding="utf-8") as f:
                    f.write(invoice_content)
                    
                DialogHelper.showinfo("Factura Guardada", f"Factura guardada como:\n{filepath}", parent=parent_window)
                
                # Opcional: Abrir el archivo con el visor de texto predeterminado
                if DialogHelper.askyesno("Abrir Factura", "¿Desea abrir el archivo de la factura ahora?", parent=parent_window):
                    FileHelper.open_file_with_default_app(filepath)
                    
                return filepath
                
        except Exception as e:
            DialogHelper.showerror("Error al Guardar", f"No se pudo guardar la factura: {e}", parent=parent_window)
            return None
    
    @staticmethod
    def open_file_with_default_app(filepath: str) -> bool:
        """
        Abre un archivo con la aplicación predeterminada del sistema.
        
        Args:
            filepath: Ruta del archivo a abrir
            
        Returns:
            True si se abrió correctamente, False en caso contrario
        """
        try:
            if platform.system() == 'Windows':
                os.startfile(filepath)
            elif platform.system() == 'Darwin':  # macOS
                subprocess.call(['open', filepath])
            else:  # Linux y otros POSIX
                subprocess.call(['xdg-open', filepath])
            return True
        except Exception as e:
            DialogHelper.showwarning("No se pudo abrir", f"No se pudo abrir el archivo automáticamente: {e}")
            return False
    
    @staticmethod
    def export_graph_as_image(fig, parent_window=None) -> bool:
        """
        Exporta un gráfico como imagen.
        
        Args:
            fig: Figura de matplotlib
            parent_window: Ventana padre para el diálogo
            
        Returns:
            True si se exportó correctamente, False en caso contrario
        """
        if not MATPLOTLIB_AVAILABLE:
            DialogHelper.showwarning("Funcionalidad No Disponible", 
                                 "La exportación de gráficos requiere matplotlib.\n"
                                 "Para instalar: pip install matplotlib")
            return False
            
        if fig is None:
            DialogHelper.showerror("Error", "No hay figura para exportar.")
            return False
            
        try:
            filepath = filedialog.asksaveasfilename(
                defaultextension=".png",
                filetypes=[("PNG", "*.png"), ("PDF", "*.pdf"), ("JPEG", "*.jpg")],
                title="Guardar Informe Gráfico Como...",
                parent=parent_window
            )
            
            if filepath:
                fig.savefig(filepath, bbox_inches='tight', dpi=300)
                DialogHelper.showinfo("Éxito", f"Informe guardado en:\n{filepath}", parent=parent_window)
                return True
                
        except Exception as e:
            DialogHelper.showerror("Error de Exportación", f"No se pudo guardar:\n{str(e)}", parent=parent_window)
            return False

class ValidationHelper:
    """Clase para validaciones de datos"""
    
    @staticmethod
    def validate_product_data(name: str, price: str, stock: str) -> tuple[bool, str]:
        """
        Valida los datos de un producto.
        
        Args:
            name: Nombre del producto
            price: Precio del producto
            stock: Stock del producto
            
        Returns:
            Tupla con (es_válido, mensaje_error)
        """
        if not name.strip():
            return False, "El nombre del producto es obligatorio."
            
        if len(name.strip()) < 2:
            return False, "El nombre del producto debe tener al menos 2 caracteres."
            
        try:
            # Manejar comas y puntos en el precio
            clean_price = price.strip().replace(',', '.')
            price_float = float(clean_price)
            if price_float < 0:
                return False, "El precio no puede ser negativo."
        except ValueError:
            return False, "El precio debe ser un número válido."
            
        try:
            stock_int = int(stock)
            if stock_int < 0:
                return False, "El stock no puede ser negativo."
        except ValueError:
            return False, "El stock debe ser un número entero válido."
            
        return True, ""
    
    @staticmethod
    def validate_category_name(name: str) -> tuple[bool, str]:
        """
        Valida el nombre de una categoría.
        
        Args:
            name: Nombre de la categoría
            
        Returns:
            Tupla con (es_válido, mensaje_error)
        """
        if not name.strip():
            return False, "El nombre de la categoría es obligatorio."
            
        if len(name.strip()) < 2:
            return False, "El nombre de la categoría debe tener al menos 2 caracteres."
            
        if len(name.strip()) > 50:
            return False, "El nombre de la categoría no puede exceder 50 caracteres."
            
        return True, ""
    
    @staticmethod
    def validate_exchange_rate(rate: str) -> tuple[bool, str]:
        """
        Valida una tasa de cambio.
        
        Args:
            rate: Tasa de cambio como string
            
        Returns:
            Tupla con (es_válido, mensaje_error)
        """
        try:
            # Manejar comas y puntos en la tasa de cambio
            clean_rate = rate.strip().replace(',', '.')
            rate_float = float(clean_rate)
            if rate_float <= 0:
                return False, "La tasa de cambio debe ser mayor a 0."
            return True, ""
        except ValueError:
            return False, "La tasa de cambio debe ser un número válido."

class CacheHelper:
    """Clase para manejar cache de datos"""
    
    def __init__(self, max_items: int = 100):
        """
        Inicializa el cache.
        
        Args:
            max_items: Número máximo de elementos en el cache
        """
        self.cache = {}
        self.max_items = max_items
    
    def get(self, key: str) -> Any:
        """
        Obtiene un valor del cache.
        
        Args:
            key: Clave del valor
            
        Returns:
            Valor cacheado o None si no existe
        """
        return self.cache.get(key)
    
    def set(self, key: str, value: Any) -> None:
        """
        Establece un valor en el cache.
        
        Args:
            key: Clave del valor
            value: Valor a cachear
        """
        # Si el cache está lleno, eliminar elementos más antiguos
        if len(self.cache) >= self.max_items:
            # Eliminar el 20% más antiguo
            items_to_remove = int(self.max_items * 0.2)
            keys_to_remove = list(self.cache.keys())[:items_to_remove]
            for k in keys_to_remove:
                del self.cache[k]
        
        self.cache[key] = value
    
    def clear(self) -> None:
        """Limpia todo el cache."""
        self.cache.clear()
    
    def remove(self, key: str) -> None:
        """
        Elimina un elemento del cache.
        
        Args:
            key: Clave del elemento a eliminar
        """
        if key in self.cache:
            del self.cache[key]

class DebounceHelper:
    """Clase para implementar debounce en funciones"""
    
    def __init__(self, delay_ms: int = 300):
        """
        Inicializa el debounce helper.
        
        Args:
            delay_ms: Delay en milisegundos
        """
        self.delay_ms = delay_ms
        self.timer_id = None
    
    def debounce(self, func, *args, **kwargs):
        """
        Ejecuta una función con debounce.
        
        Args:
            func: Función a ejecutar
            *args: Argumentos posicionales
            **kwargs: Argumentos de palabra clave
        """
        if self.timer_id:
            # Cancelar el timer anterior
            func.master.after_cancel(self.timer_id)
        
        # Programar nueva ejecución
        self.timer_id = func.master.after(self.delay_ms, lambda: func(*args, **kwargs))

def format_currency(amount: float, currency: str = "Bs") -> str:
    """
    Formatea una cantidad como moneda.
    
    Args:
        amount: Cantidad a formatear
        currency: Símbolo de la moneda
        
    Returns:
        String formateado de la moneda
    """
    return f"{currency} {amount:.2f}"

def format_percentage(value: float, total: float) -> str:
    """
    Formatea un valor como porcentaje.
    
    Args:
        value: Valor a formatear
        total: Valor total para calcular el porcentaje
        
    Returns:
        String formateado del porcentaje
    """
    if total == 0:
        return "0.0%"
    percentage = (value / total) * 100
    return f"{percentage:.1f}%"

def truncate_text(text: str, max_length: int = 25) -> str:
    """
    Trunca un texto a una longitud máxima.
    
    Args:
        text: Texto a truncar
        max_length: Longitud máxima
        
    Returns:
        Texto truncado con "..." si es necesario
    """
    if len(text) <= max_length:
        return text
    return text[:max_length] + "..."

def is_valid_id(id_str: str) -> bool:
    """
    Verifica si un string es un ID válido (número).
    
    Args:
        id_str: String a verificar
        
    Returns:
        True si es un ID válido, False en caso contrario
    """
    return id_str.isdigit()

def get_system_info() -> Dict[str, str]:
    """
    Obtiene información del sistema.
    
    Returns:
        Diccionario con información del sistema
    """
    return {
        'platform': platform.system(),
        'platform_version': platform.version(),
        'architecture': platform.architecture()[0],
        'python_version': platform.python_version(),
        'pil_available': PIL_AVAILABLE,
        'matplotlib_available': MATPLOTLIB_AVAILABLE,
        'pywin32_available': PYWIN32_AVAILABLE
    } 