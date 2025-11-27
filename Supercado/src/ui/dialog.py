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
    
    def _crear_header(self, title):
        """Crea el header del diálogo"""
        header = tk.Frame(self.main_frame, bg='#f8f9fa', height=50)
        header.pack(fill='x', padx=0, pady=0)
        header.pack_propagate(False)
        
        # Título
        title_label = tk.Label(
            header,
            text=title,
            font=('Segoe UI', 14, 'bold'),
            bg='#f8f9fa',
            fg='#212529',
            anchor='w'
        )
        title_label.pack(side='left', padx=20, pady=14)
        
        # Botón cerrar
        close_btn = tk.Button(
            header,
            text='✕',
            font=('Inter', 14),
            bg='#f8f9fa',
            fg='#6c757d',
            activebackground='#e9ecef',
            activeforeground='#dc3545',
            borderwidth=0,
            relief='flat',
            cursor='hand2',
            command=self._cerrar,
            width=3,
            height=1
        )
        close_btn.pack(side='right', padx=12, pady=12)
        
        # Separador
        separator = tk.Frame(self.main_frame, bg='#dee2e6', height=1)
        separator.pack(fill='x')
    
    def _crear_botones(self, buttons):
        """
        Crea los botones del diálogo.
        
        Args:
            buttons: Lista de tuplas (texto, comando, estilo)
        """
        if self.button_frame is None:
            self.button_frame = ttk.Frame(self.main_frame, style='Card.TFrame')
            self.button_frame.pack(fill='x', padx=24, pady=(0, 24))
        
        # Separador antes de los botones
        separator = tk.Frame(self.button_frame, bg='#dee2e6', height=1)
        separator.pack(fill='x', pady=(0, 12))
        
        # Frame para botones
        btn_container = ttk.Frame(self.button_frame, style='Card.TFrame')
        btn_container.pack(fill='x')
        
        # Botones alineados a la derecha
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
                width=12
            )
            btn.pack(side='right', padx=(8, 0) if i > 0 else (0, 0))
    
    def _cerrar(self):
        """Cierra el diálogo"""
        self.dialog.destroy()
    
    def show(self):
        """Muestra el diálogo y espera respuesta"""
        self.dialog.wait_window()
        return self.result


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


class ConfirmDialog(ProfessionalDialog):
    """
    Diálogo de confirmación con diseño profesional.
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
        super().__init__(parent, title, width=450, height=200, resizable=False)
        
        # Frame de contenido del mensaje
        msg_frame = ttk.Frame(self.content_frame, style='Card.TFrame')
        msg_frame.pack(fill='both', expand=True, pady=20)
        
        # Icono
        icon_text = {
            'question': '❓',
            'warning': '⚠️',
            'error': '❌',
            'info': 'ℹ️'
        }.get(icon, '❓')
        
        icon_label = tk.Label(
            msg_frame,
            text=icon_text,
            font=('Segoe UI', 28),
            bg='#ffffff',
            fg='#495057'
        )
        icon_label.pack(pady=(0, 12))
        
        # Mensaje
        msg_label = tk.Label(
            msg_frame,
            text=message,
            font=('Segoe UI', 10),
            bg='#ffffff',
            fg='#212529',
            wraplength=350,
            justify='center'
        )
        msg_label.pack()
        
        # Botones
        self._crear_botones([
            ('No', self._no, 'secondary'),
            ('Sí', self._si, 'primary')
        ])
    
    def _si(self):
        """Confirma la acción"""
        self.result = True
        self._cerrar()
    
    def _no(self):
        """Cancela la acción"""
        self.result = False
        self._cerrar()


class InfoDialog(ProfessionalDialog):
    """
    Diálogo de información con diseño profesional.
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
        super().__init__(parent, title, width=400, height=180, resizable=False)
        
        # Frame de contenido del mensaje
        msg_frame = ttk.Frame(self.content_frame, style='Card.TFrame')
        msg_frame.pack(fill='both', expand=True, pady=20)
        
        # Icono
        icon_text = {
            'info': 'ℹ️',
            'success': '✅',
            'warning': '⚠️',
            'error': '❌'
        }.get(icon, 'ℹ️')
        
        icon_label = tk.Label(
            msg_frame,
            text=icon_text,
            font=('Segoe UI', 28),
            bg='#ffffff',
            fg='#495057'
        )
        icon_label.pack(pady=(0, 12))
        
        # Mensaje
        msg_label = tk.Label(
            msg_frame,
            text=message,
            font=('Segoe UI', 10),
            bg='#ffffff',
            fg='#212529',
            wraplength=330,
            justify='center'
        )
        msg_label.pack()
        
        # Botón OK
        self._crear_botones([
            ('OK', self._ok, 'primary')
        ])
    
    def _ok(self):
        """Cierra el diálogo"""
        self.result = 'ok'
        self._cerrar()

