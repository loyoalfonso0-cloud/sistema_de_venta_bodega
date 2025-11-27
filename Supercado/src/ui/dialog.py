"""
Sistema de Diálogos Personalizados - Diseño Profesional
======================================================

Este módulo proporciona diálogos personalizados con diseño profesional
y moderno para reemplazar los modales estándar de tkinter.

Autor: Sistema de Supermercado
Versión: 1.0.0
"""

import tkinter as tk
from tkinter import ttk
from utils.helpers import DialogHelper


class ProfessionalDialog:
    """
    Clase base para diálogos personalizados con diseño profesional.
    """
    
    def __init__(self, parent, title, width=450, height=350, resizable=False):
        """
        Inicializa un diálogo profesional.
        
        Args:
            parent: Ventana padre
            title: Título del diálogo
            width: Ancho del diálogo
            height: Alto del diálogo
            resizable: Si el diálogo es redimensionable
        """
        self.parent = parent
        self.result = None
        
        # Crear ventana
        self.dialog = tk.Toplevel(parent)
        self.dialog.title(title)
        self.dialog.geometry(f"{width}x{height}")
        self.dialog.resizable(resizable, resizable)
        self.dialog.transient(parent)
        self.dialog.grab_set()
        
        # Configurar estilo
        self.dialog.configure(bg='#ffffff')
        
        # Centrar ventana
        DialogHelper.centrar_ventana(self.dialog, parent)
        
        # Frame principal con padding
        self.main_frame = ttk.Frame(self.dialog, style='Card.TFrame')
        self.main_frame.pack(fill='both', expand=True, padx=0, pady=0)
        
        # Header del diálogo
        self._crear_header(title)
        
        # Frame de contenido
        self.content_frame = ttk.Frame(self.main_frame, style='Card.TFrame')
        self.content_frame.pack(fill='both', expand=True, padx=20, pady=16)
        
        # Frame de botones (se crea en subclases)
        self.button_frame = None
        
        # Configurar el main_frame para que use grid y permita mejor control
        self.main_frame.columnconfigure(0, weight=1)
        self.main_frame.rowconfigure(1, weight=1)  # content_frame puede expandirse
    
    def _crear_header(self, title):
        """Crea el header del diálogo"""
        header = tk.Frame(self.main_frame, bg='#F8F9FA', height=56)
        header.pack(fill='x', padx=0, pady=0)
        header.pack_propagate(False)
        
        # Título
        title_label = tk.Label(
            header,
            text=title,
            font=('Segoe UI', 15, 'bold'),
            bg='#F8F9FA',
            fg='#1E293B',
            anchor='w'
        )
        title_label.pack(side='left', padx=24, pady=18)
        
        # Botón cerrar
        close_btn = tk.Button(
            header,
            text='✕',
            font=('Segoe UI', 16),
            bg='#F8F9FA',
            fg='#64748B',
            activebackground='#E2E8F0',
            activeforeground='#EF4444',
            borderwidth=0,
            relief='flat',
            cursor='hand2',
            command=self._cerrar,
            width=3,
            height=1
        )
        close_btn.pack(side='right', padx=16, pady=16)
        
        # Separador
        separator = tk.Frame(self.main_frame, bg='#E2E8F0', height=1)
        separator.pack(fill='x')
    
    def _crear_botones(self, buttons):
        """
        Crea los botones del diálogo.
        
        Args:
            buttons: Lista de tuplas (texto, comando, estilo)
        """
        if self.button_frame is None:
            self.button_frame = ttk.Frame(self.main_frame, style='Card.TFrame')
            # Asegurar que el frame de botones esté al final y sea visible
            self.button_frame.pack(fill='x', side='bottom', padx=24, pady=(0, 20))
        
        # Separador antes de los botones
        separator = tk.Frame(self.button_frame, bg='#E2E8F0', height=1)
        separator.pack(fill='x', pady=(0, 16))
        
        # Frame para botones
        btn_container = ttk.Frame(self.button_frame, style='Card.TFrame')
        btn_container.pack(fill='x', pady=(0, 4))
        
        # Botones alineados a la derecha con mejor espaciado
        for i, (text, command, style_name) in enumerate(buttons):
            if style_name == 'primary':
                btn_style = 'Primary.TButton'
            elif style_name == 'danger':
                btn_style = 'Danger.TButton'
            elif style_name == 'secondary':
                btn_style = 'Secondary.TButton'
            else:
                btn_style = 'TButton'
            
            btn = ttk.Button(
                btn_container,
                text=text,
                command=command,
                style=btn_style,
                width=16
            )
            btn.pack(side='right', padx=(10, 0) if i > 0 else (0, 0), pady=2)
    
    def _cerrar(self):
        """Cierra el diálogo"""
        if self.result is None:
            # Si se cierra sin seleccionar, retornar False por defecto
            self.result = False
        self.dialog.destroy()
    
    def show(self):
        """Muestra el diálogo y espera respuesta"""
        self.dialog.wait_window()
        # Si no hay resultado (se cerró la ventana), retornar False
        return self.result if self.result is not None else False


class FormDialog(ProfessionalDialog):
    """
    Diálogo para formularios con diseño profesional.
    """
    
    def __init__(self, parent, title, fields, width=480, height=None):
        """
        Inicializa un diálogo de formulario.
        
        Args:
            parent: Ventana padre
            title: Título del diálogo
            fields: Lista de diccionarios con configuración de campos
                   Ejemplo: [{'label': 'Nombre', 'type': 'entry', 'var': var, 'required': True}]
            width: Ancho del diálogo
            height: Alto del diálogo (calculado automáticamente si None)
        """
        # Calcular altura basada en campos
        if height is None:
            height = min(550, 180 + len(fields) * 60)
        
        super().__init__(parent, title, width, height, resizable=False)
        
        self.fields = {}
        self.vars = {}
        self._field_configs = fields  # Guardar configuración para validación
        
        # Crear campos del formulario
        self._crear_campos(fields)
        
        # Crear botones por defecto
        self._crear_botones([
            ('Cancelar', self._cancelar, 'secondary'),
            ('Guardar', self._guardar, 'primary')
        ])
    
    def _crear_campos(self, fields):
        """Crea los campos del formulario"""
        for i, field in enumerate(fields):
            field_frame = ttk.Frame(self.content_frame, style='Card.TFrame')
            field_frame.pack(fill='x', pady=(0, 16))
            
            # Label
            label_text = field.get('label', '')
            if field.get('required', False):
                label_text += ' *'
            
            label = ttk.Label(
                field_frame,
                text=label_text,
                font=('Segoe UI', 9, 'bold'),
                style='TLabel'
            )
            label.pack(anchor='w', pady=(0, 5))
            
            # Campo según tipo
            field_type = field.get('type', 'entry')
            var = field.get('var')
            
            if field_type == 'entry':
                entry = ttk.Entry(field_frame, font=('Segoe UI', 10), width=35)
                entry.pack(fill='x', ipady=6)
                if var:
                    entry.config(textvariable=var)
                self.fields[field.get('name', f'field_{i}')] = entry
                self.vars[field.get('name', f'field_{i}')] = var
                
            elif field_type == 'combobox':
                values = field.get('values', [])
                combo = ttk.Combobox(field_frame, font=('Segoe UI', 10), width=32, values=values, state='readonly')
                combo.pack(fill='x', ipady=6)
                if var:
                    combo.config(textvariable=var)
                self.fields[field.get('name', f'field_{i}')] = combo
                self.vars[field.get('name', f'field_{i}')] = var
                
            elif field_type == 'checkbutton':
                check = ttk.Checkbutton(field_frame, text=field.get('check_text', ''), variable=var)
                check.pack(anchor='w')
                self.fields[field.get('name', f'field_{i}')] = check
                self.vars[field.get('name', f'field_{i}')] = var
    
    def _guardar(self):
        """Valida y guarda el formulario"""
        # Validar campos requeridos
        for field_name, field_config in zip(self.fields.keys(), 
                                           [f for f in getattr(self, '_field_configs', [])]):
            if field_config.get('required', False):
                var = self.vars.get(field_name)
                if var and not var.get():
                    DialogHelper.showerror("Error de Validación", 
                                         f"El campo '{field_config.get('label')}' es requerido.",
                                         parent=self.dialog)
                    return
        
        self.result = 'ok'
        self._cerrar()
    
    def _cancelar(self):
        """Cancela el formulario"""
        self.result = 'cancel'
        self._cerrar()


class ConfirmDialog:
    """
    Diálogo de confirmación simple estilo modal.
    """
    
    def __init__(self, parent, title, message, icon='question'):
        """
        Inicializa un diálogo de confirmación.
        
        Args:
            parent: Ventana padre
            title: Título del diálogo
            message: Mensaje a mostrar
            icon: Tipo de icono ('question', 'warning', 'error', 'info')
        """
        self.result = None
        
        # Crear ventana modal simple
        self.dialog = tk.Toplevel(parent)
        self.dialog.title(title)
        
        # Calcular altura dinámica según el mensaje (más compacto)
        lineas = len(message.split('\n'))
        altura_base = 220  # Aumentada para que los botones se vean completos
        altura_extra = max(0, (lineas - 1) * 22)  # Espacio por línea
        altura = altura_base + altura_extra
        
        self.dialog.geometry(f"420x{altura}")
        self.dialog.grab_set()
        self.dialog.resizable(False, False)
        self.dialog.transient(parent)
        
        # Centrar la ventana
        from utils.helpers import DialogHelper
        DialogHelper.centrar_ventana(self.dialog, parent)
        
        # Frame principal con márgenes adecuados
        frame_principal = ttk.Frame(self.dialog, padding=24)
        frame_principal.pack(expand=True, fill="both")
        
        # Icono más pequeño y compacto
        icon_text = {
            'question': '❓',
            'warning': '⚠',
            'error': '✕',
            'info': 'ℹ️'
        }.get(icon, '❓')
        
        icon_color = {
            'question': '#3B82F6',
            'warning': '#F59E0B',
            'error': '#EF4444',
            'info': '#06B6D4'
        }.get(icon, '#3B82F6')
        
        icon_label = tk.Label(
            frame_principal,
            text=icon_text,
            font=('Segoe UI', 28),
            fg=icon_color
        )
        icon_label.pack(pady=(0, 12))
        
        # Mensaje con márgenes y wrap ajustado
        msg_label = tk.Label(
            frame_principal,
            text=message,
            font=('Segoe UI', 10),
            wraplength=340,  # Ajustado para el ancho del diálogo
            justify='center'
        )
        msg_label.pack(pady=(0, 20))
        
        # Botones con márgenes adecuados - más espacio para que se vean completos
        frame_botones = ttk.Frame(frame_principal)
        frame_botones.pack(fill='x', pady=(12, 0))
        
        ttk.Button(
            frame_botones,
            text="Aceptar",
            style="Exito.TButton",
            command=self._si,
            width=12
        ).pack(side='right', padx=(6, 0))
        
        ttk.Button(
            frame_botones,
            text="Cancelar",
            style="Peligro.TButton",
            command=self._no,
            width=12
        ).pack(side='right')
    
    def _si(self):
        """Confirma la acción"""
        self.result = True
        self.dialog.destroy()
    
    def _no(self):
        """Cancela la acción"""
        self.result = False
        self.dialog.destroy()
    
    def show(self):
        """Muestra el diálogo y espera respuesta"""
        self.dialog.wait_window()
        return self.result if self.result is not None else False


class InfoDialog(ProfessionalDialog):
    """
    Diálogo de información con diseño profesional moderno.
    """
    
    def __init__(self, parent, title, message, icon='info'):
        """
        Inicializa un diálogo de información.
        
        Args:
            parent: Ventana padre
            title: Título del diálogo
            message: Mensaje a mostrar
            icon: Tipo de icono ('info', 'success', 'warning', 'error')
        """
        # Ajustar tamaño según el tipo de icono
        if icon == 'success':
            width, height = 450, 220
        else:
            width, height = 400, 180
            
        super().__init__(parent, title, width=width, height=height, resizable=False)
        
        # Configurar colores según el tipo
        self.icon_type = icon
        self._configurar_colores()
        
        # Frame de contenido del mensaje
        msg_frame = ttk.Frame(self.content_frame, style='Card.TFrame')
        msg_frame.pack(fill='both', expand=True, pady=20)
        
        # Contenedor del icono con fondo circular (solo para success)
        if icon == 'success':
            icon_container = tk.Frame(
                msg_frame,
                bg='#10B981',
                width=80,
                height=80,
                relief='flat'
            )
            icon_container.pack(pady=(0, 16))
            icon_container.pack_propagate(False)
            
            # Icono de éxito grande
            icon_label = tk.Label(
                icon_container,
                text='✓',
                font=('Segoe UI', 48, 'bold'),
                bg='#10B981',
                fg='#ffffff'
            )
            icon_label.pack(expand=True)
        else:
            # Iconos normales
            icon_text = {
                'info': 'ℹ️',
                'warning': '⚠️',
                'error': '❌'
            }.get(icon, 'ℹ️')
            
            icon_label = tk.Label(
                msg_frame,
                text=icon_text,
                font=('Segoe UI', 32),
                bg='#ffffff',
                fg=self.icon_color
            )
            icon_label.pack(pady=(0, 12))
        
        # Título del mensaje (solo para success)
        if icon == 'success':
            title_label = tk.Label(
                msg_frame,
                text=title,
                font=('Segoe UI', 16, 'bold'),
                bg='#ffffff',
                fg='#1E293B'
            )
            title_label.pack(pady=(0, 8))
        
        # Mensaje
        msg_label = tk.Label(
            msg_frame,
            text=message,
            font=('Segoe UI', 11) if icon == 'success' else ('Segoe UI', 10),
            bg='#ffffff',
            fg='#64748B' if icon == 'success' else '#212529',
            wraplength=380 if icon == 'success' else 330,
            justify='center'
        )
        msg_label.pack()
        
        # Botón OK con estilo mejorado
        self._crear_botones([
            ('OK', self._ok, 'primary')
        ])
        
        # Auto-cerrar después de 2 segundos si es un mensaje de éxito
        if icon == 'success':
            self.dialog.after(2000, self._cerrar_automatico)
    
    def _configurar_colores(self):
        """Configura los colores según el tipo de icono"""
        color_map = {
            'success': '#10B981',
            'info': '#3B82F6',
            'warning': '#F59E0B',
            'error': '#EF4444'
        }
        self.icon_color = color_map.get(self.icon_type, '#495057')
    
    def _cerrar_automatico(self):
        """Cierra el diálogo automáticamente después de 2 segundos"""
        if self.dialog.winfo_exists():
            self.result = 'ok'
            self._cerrar()
    
    def _ok(self):
        """Cierra el diálogo"""
        self.result = 'ok'
        self._cerrar()

