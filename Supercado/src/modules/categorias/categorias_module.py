"""
Módulo de Categorías - Sistema de Gestión de Supermercado
========================================================

Este módulo maneja todas las funcionalidades relacionadas con la gestión
de categorías de productos.

Autor: Sistema de Supermercado
Versión: 2.0.1
"""

import tkinter as tk
from tkinter import ttk
from utils.helpers import DialogHelper
from typing import List, Dict, Any, Optional

from config.config import MESSAGES, VALIDATION_RULES
from utils.helpers import ValidationHelper

class CategoriasModule:
    """
    Módulo de categorías que maneja la interfaz y lógica de gestión de categorías.
    """
    
    def __init__(self, sistema):
        """
        Inicializa el módulo de categorías.
        
        Args:
            sistema: Referencia al sistema principal
        """
        self.sistema = sistema
        self.db_manager = sistema.db_manager
        self.estilos = sistema.estilos
        
        # Variables de la interfaz
        self.tree_categorias = None
        self.entry_buscar = None
    
    def mostrar_interfaz(self):
        """Muestra la interfaz de gestión de categorías"""
        # Actualizar título
        self.sistema.section_title.config(text="Gestión de Categorías")
        
        # Frame principal
        frame = ttk.Frame(self.sistema.area_dinamica, style='Card.TFrame', padding=18)
        frame.grid(row=0, column=0, sticky='nsew')
        frame.columnconfigure(0, weight=1)
        frame.rowconfigure(0, weight=1)
        
        # Crear componentes
        self._crear_tabla_categorias(frame)
        self._crear_botones_accion(frame)
        self._crear_barra_busqueda(frame)
        
        # Cargar categorías
        self._cargar_categorias()
    
    def _crear_tabla_categorias(self, parent):
        """Crea la tabla de categorías"""
        # Tabla de categorías
        self.tree_categorias = ttk.Treeview(
            parent, 
            columns=("ID", "Nombre", "Productos"), 
            show="headings", 
            height=15
        )
        
        # Configurar columnas
        columnas = {
            "ID": {"width": 80, "anchor": "center"},
            "Nombre": {"width": 250, "anchor": "w"},
            "Productos": {"width": 100, "anchor": "center"}
        }
        
        for col, config in columnas.items():
            self.tree_categorias.heading(col, text=col)
            self.tree_categorias.column(col, **config)
        
        # Scrollbars
        sb_y = ttk.Scrollbar(parent, orient='vertical', command=self.tree_categorias.yview)
        sb_x = ttk.Scrollbar(parent, orient='horizontal', command=self.tree_categorias.xview)
        self.tree_categorias.configure(yscrollcommand=sb_y.set, xscrollcommand=sb_x.set)
        
        # Grid
        self.tree_categorias.grid(row=0, column=0, sticky='nsew')
        sb_y.grid(row=0, column=1, sticky='ns')
        sb_x.grid(row=1, column=0, sticky='ew')
        
        # Eventos
        self.tree_categorias.bind('<Double-Button-1>', lambda e: self._editar_categoria())
        self.tree_categorias.bind('<Delete>', lambda e: self._eliminar_categoria())
    
    def _crear_barra_busqueda(self, parent):
        """Crea la barra de búsqueda"""
        frame_busqueda = ttk.Frame(parent)
        frame_busqueda.grid(row=2, column=0, columnspan=2, sticky='ew', pady=(10, 0))
        
        ttk.Label(frame_busqueda, text="Buscar:", font=('Inter', 10)).pack(side='left', padx=(0, 5))
        
        self.entry_buscar = ttk.Entry(frame_busqueda, font=('Inter', 10), width=30)
        self.entry_buscar.pack(side='left', padx=(0, 10))
        self.entry_buscar.bind('<KeyRelease>', lambda e: self._buscar_categorias())
        
        ttk.Button(frame_busqueda, text="🗑 Limpiar", style='Advertencia.TButton',
                  command=self._limpiar_busqueda, width=10).pack(side='left', padx=(5, 0))
    
    def _crear_botones_accion(self, parent):
        """Crea los botones de acción con diseño mejorado"""
        btn_frame = ttk.Frame(parent)
        btn_frame.grid(row=3, column=0, columnspan=2, sticky='ew', pady=(10, 0))
        
        ttk.Button(btn_frame, text="➕ Añadir", style="Exito.TButton", 
                  command=self._abrir_formulario_categoria, width=12).pack(side='left', padx=(0, 4))
        ttk.Button(btn_frame, text="✏️ Editar", style="Accent.TButton", 
                  command=self._editar_categoria, width=10).pack(side='left', padx=(0, 4))
        ttk.Button(btn_frame, text="🗑 Eliminar", style="Peligro.TButton", 
                  command=self._eliminar_categoria, width=10).pack(side='left', padx=(0, 4))
        ttk.Button(btn_frame, text="🔄 Actualizar", style="Info.TButton", 
                  command=self._cargar_categorias, width=12).pack(side='left', padx=(0, 4))
    
    def _cargar_categorias(self):
        """Carga todas las categorías en la tabla"""
        # Limpiar tabla
        for item in self.tree_categorias.get_children():
            self.tree_categorias.delete(item)
        
        try:
            categorias = self.db_manager.get_categories()
            for categoria in categorias:
                # Contar productos en esta categoría
                try:
                    productos_count = self._contar_productos_categoria(categoria[0])
                except:
                    productos_count = 0
                
                self.tree_categorias.insert("", tk.END, values=(
                    categoria[0],  # ID
                    categoria[1],  # Nombre
                    productos_count  # Cantidad de productos
                ))
        except Exception as e:
            DialogHelper.showerror("Error", f"No se pudieron cargar las categorías: {e}")
    
    def _contar_productos_categoria(self, categoria_id):
        """Cuenta los productos en una categoría usando el ID de la categoría"""
        try:
            productos = self.db_manager.get_products()
            count = 0
            for producto in productos:
                # producto[4] es el ID de la categoría
                if len(producto) > 4 and producto[4] == categoria_id:
                    count += 1
            return count
        except Exception as e:
            print(f"Error al contar productos de la categoría {categoria_id}: {e}")
            return 0
    
    def _buscar_categorias(self):
        """Busca categorías según el texto ingresado"""
        texto = self.entry_buscar.get().strip().lower()
        
        # Limpiar tabla
        for item in self.tree_categorias.get_children():
            self.tree_categorias.delete(item)
        
        if not texto:
            self._cargar_categorias()
            return
        
        try:
            categorias = self.db_manager.get_categories()
            for categoria in categorias:
                if texto in categoria[1].lower():
                    # Contar productos en esta categoría
                    try:
                        productos_count = self._contar_productos_categoria(categoria[0])
                    except:
                        productos_count = 0
                    
                    self.tree_categorias.insert("", tk.END, values=(
                        categoria[0],  # ID
                        categoria[1],  # Nombre
                        productos_count  # Cantidad de productos
                    ))
        except Exception as e:
            DialogHelper.showerror("Error", f"Error en la búsqueda: {e}")
    
    def _limpiar_busqueda(self):
        """Limpia la búsqueda y muestra todas las categorías"""
        if self.entry_buscar:
            self.entry_buscar.delete(0, tk.END)
        self._cargar_categorias()
    
    def _abrir_formulario_categoria(self, categoria_id=None):
        """Abre el formulario para añadir/editar categoría"""
        ventana = tk.Toplevel(self.sistema.root)
        ventana.title("Añadir Categoría" if categoria_id is None else "Editar Categoría")
        ventana.geometry("350x200")
        ventana.grab_set()
        ventana.resizable(False, False)
        ventana.transient(self.sistema.root)
        
        # Centrar la ventana
        from utils.helpers import DialogHelper
        DialogHelper.centrar_ventana(ventana, self.sistema.root)
        
        # Frame principal
        frame_principal = ttk.Frame(ventana, padding=20)
        frame_principal.pack(fill='both', expand=True)
        
        # Variable para el nombre
        var_nombre = tk.StringVar()
        
        # Cargar datos si es edición
        if categoria_id is not None:
            try:
                categoria = self.db_manager.get_category_by_id(categoria_id)
                if categoria:
                    var_nombre.set(categoria[1])
            except Exception as e:
                DialogHelper.showerror("Error", f"No se pudo cargar la categoría: {e}")
                ventana.destroy()
                return
        
        # Campo del formulario
        ttk.Label(frame_principal, text="Nombre de la Categoría:", 
                 font=('Inter', 10, 'bold')).pack(anchor='w', pady=(0, 5))
        
        entry_nombre = ttk.Entry(frame_principal, textvariable=var_nombre, 
                                font=('Inter', 12), width=30)
        entry_nombre.pack(fill='x', pady=(0, 20))
        entry_nombre.focus_set()
        
        # Información adicional
        if categoria_id is not None:
            try:
                productos_count = self._contar_productos_categoria(categoria_id)
                ttk.Label(frame_principal, 
                         text=f"Esta categoría tiene {productos_count} producto(s) asociado(s).",
                         font=('Inter', 9), foreground='gray').pack(anchor='w', pady=(0, 10))
            except:
                pass
        
        # Botones de acción
        frame_botones = ttk.Frame(frame_principal)
        frame_botones.pack(fill='x', pady=(10, 0))
        
        ttk.Button(frame_botones, text="💾 Guardar", style="Exito.TButton",
                  command=lambda: self._guardar_categoria(
                      ventana, categoria_id, var_nombre
                  ), width=14).pack(side='right', padx=(8, 0))
        
        ttk.Button(frame_botones, text="✕ Cancelar", style="Peligro.TButton",
                  command=ventana.destroy, width=14).pack(side='right')
        
        # Evento Enter para guardar
        entry_nombre.bind('<Return>', lambda e: self._guardar_categoria(
            ventana, categoria_id, var_nombre))
    
    def _guardar_categoria(self, ventana, categoria_id, var_nombre):
        """Guarda la categoría en la base de datos"""
        nombre = var_nombre.get().strip()
        
        # Validaciones
        is_valid, error_msg = ValidationHelper.validate_category_name(nombre)
        if not is_valid:
            DialogHelper.showerror("Error de Validación", error_msg)
            return
        
        try:
            if categoria_id is None:
                # Nueva categoría
                self.db_manager.add_category(nombre)
                DialogHelper.showinfo("Éxito", f"Categoría '{nombre}' añadida correctamente.")
            else:
                # Editar categoría existente
                self.db_manager.update_category(categoria_id, nombre)
                DialogHelper.showinfo("Éxito", f"Categoría '{nombre}' actualizada correctamente.")
            
            # Cerrar ventana y actualizar tabla
            ventana.destroy()
            self._cargar_categorias()
            
        except Exception as e:
            DialogHelper.showerror("Error", f"No se pudo guardar la categoría: {e}")
    
    def _editar_categoria(self):
        """Edita la categoría seleccionada"""
        seleccion = self.tree_categorias.selection()
        if not seleccion:
            DialogHelper.showwarning("Selección Requerida", 
                                 "Por favor, seleccione una categoría para editar.")
            return
        
        # Obtener ID de la categoría seleccionada
        item = self.tree_categorias.item(seleccion[0])
        categoria_id = item['values'][0]
        
        # Abrir formulario de edición
        self._abrir_formulario_categoria(categoria_id)
    
    def _eliminar_categoria(self):
        """Elimina la categoría seleccionada"""
        seleccion = self.tree_categorias.selection()
        if not seleccion:
            DialogHelper.showwarning("Selección Requerida", 
                                 "Por favor, seleccione una categoría para eliminar.")
            return
        
        # Obtener información de la categoría
        item = self.tree_categorias.item(seleccion[0])
        categoria_id = item['values'][0]
        categoria_nombre = item['values'][1]
        productos_count = item['values'][2]
        
        # Verificar si tiene productos asociados
        if productos_count > 0:
            DialogHelper.showwarning("No se puede eliminar", 
                                 f"La categoría '{categoria_nombre}' tiene {productos_count} producto(s) asociado(s).\n\n"
                                 "Debe eliminar o mover los productos antes de eliminar la categoría.")
            return
        
        # Confirmar eliminación
        if not DialogHelper.askyesno("Confirmar Eliminación", 
                                 f"¿Está seguro de que desea eliminar la categoría '{categoria_nombre}'?\n\n"
                                 "Esta acción no se puede deshacer."):
            return
        
        try:
            self.db_manager.delete_category(categoria_id)
            DialogHelper.showinfo("Éxito", f"✅ Categoría '{categoria_nombre}' eliminada correctamente.")
            self._cargar_categorias()
        except Exception as e:
            import traceback
            error_detalle = traceback.format_exc()
            print(f"Error detallado al eliminar categoría: {error_detalle}")
            DialogHelper.showerror("Error", f"No se pudo eliminar la categoría: {str(e)}")
    
    def obtener_categoria_seleccionada(self):
        """Obtiene la categoría actualmente seleccionada"""
        seleccion = self.tree_categorias.selection()
        if not seleccion:
            return None
        
        item = self.tree_categorias.item(seleccion[0])
        categoria_id = item['values'][0]
        
        try:
            return self.db_manager.get_category_by_id(categoria_id)
        except Exception as e:
            print(f"Error al obtener categoría: {e}")
            return None
    
    def actualizar_tabla(self):
        """Actualiza la tabla de categorías"""
        self._cargar_categorias()
    
    def obtener_todas_categorias(self):
        """Obtiene todas las categorías"""
        try:
            return self.db_manager.get_categories()
        except Exception as e:
            print(f"Error al obtener categorías: {e}")
            return []
    
    def buscar_categoria_por_nombre(self, nombre):
        """Busca una categoría por nombre"""
        try:
            return self.db_manager.get_category_by_name(nombre)
        except Exception as e:
            print(f"Error al buscar categoría: {e}")
            return None
    
    def crear_categoria_si_no_existe(self, nombre):
        """Crea una categoría si no existe y retorna su ID"""
        try:
            categoria = self.db_manager.get_category_by_name(nombre)
            if categoria:
                return categoria[0]  # Retornar ID existente
            else:
                # Crear nueva categoría
                self.db_manager.add_category(nombre)
                categoria = self.db_manager.get_category_by_name(nombre)
                if categoria:
                    return categoria[0]  # Retornar ID de la nueva categoría
        except Exception as e:
            print(f"Error al crear categoría: {e}")
        return None 