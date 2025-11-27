#!/usr/bin/env python3
"""
Sistema de Gestión de Supermercado
==================================

Archivo principal que inicia la aplicación del sistema de supermercado.
Este archivo importa y ejecuta el sistema principal desde el módulo core.

Autor: Sistema de Supermercado
Versión: 2.0.1
"""

import tkinter as tk
import sys
import os

# Agregar el directorio src al path para poder importar los módulos
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'src'))

from core.sistema_supermercado import SistemaSupermercado

def main():
    """
    Función principal que inicia la aplicación del sistema de supermercado.
    """
    try:
        # Crear la ventana principal
        root = tk.Tk()
        
        # Inicializar y ejecutar el sistema
        app = SistemaSupermercado(root)
        
        # Iniciar el loop principal de la aplicación
        root.mainloop()
        
    except Exception as e:
        print(f"Error al iniciar la aplicación: {e}")
        sys.exit(1)

if __name__ == "__main__":
    main() 