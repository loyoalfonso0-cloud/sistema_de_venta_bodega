"""
Script para corregir productos por peso en la base de datos
========================================================

Este script corrige los productos que tienen unidades de medida incorrectas
y asegura que los productos por peso tengan la configuración correcta.

Autor: Sistema de Supermercado
Versión: 1.0
"""

import sqlite3
import os

def corregir_productos_peso():
    """Corrige los productos por peso en la base de datos"""
    db_path = 'supermercado.db'
    
    if not os.path.exists(db_path):
        print("❌ No se encontró la base de datos")
        return False
    
    try:
        conn = sqlite3.connect(db_path)
        cursor = conn.cursor()
        
        print("🔧 Corrigiendo productos por peso...")
        
        # Verificar si existen las columnas necesarias
        cursor.execute("PRAGMA table_info(productos)")
        columns = [col[1] for col in cursor.fetchall()]
        
        if 'es_por_peso' not in columns:
            print("❌ La columna 'es_por_peso' no existe. Ejecute migrate_productos_peso.py primero.")
            return False
        
        # Obtener todos los productos
        cursor.execute("SELECT id, nombre, precio, stock, es_por_peso, precio_por_kg, unidad_medida FROM productos")
        productos = cursor.fetchall()
        
        print(f"📊 Encontrados {len(productos)} productos")
        
        # Corregir cada producto
        for producto in productos:
            id_producto, nombre, precio, stock, es_por_peso, precio_por_kg, unidad_medida = producto
            
            if es_por_peso:
                # Producto por peso: corregir unidad de medida y precio por kg
                nueva_unidad = 'kg'
                nuevo_precio_por_kg = precio  # Usar el precio como precio por kg
                
                cursor.execute("""
                    UPDATE productos 
                    SET unidad_medida = ?, precio_por_kg = ?
                    WHERE id = ?
                """, (nueva_unidad, nuevo_precio_por_kg, id_producto))
                
                print(f"✅ Corregido: {nombre} - Unidad: {nueva_unidad}, Precio/kg: ${nuevo_precio_por_kg:.2f}")
            else:
                # Producto normal: asegurar unidad correcta
                nueva_unidad = 'unidad'
                nuevo_precio_por_kg = 0.0
                
                cursor.execute("""
                    UPDATE productos 
                    SET unidad_medida = ?, precio_por_kg = ?
                    WHERE id = ?
                """, (nueva_unidad, nuevo_precio_por_kg, id_producto))
                
                print(f"✅ Corregido: {nombre} - Unidad: {nueva_unidad}")
        
        conn.commit()
        conn.close()
        
        print("✅ Corrección completada exitosamente")
        return True
        
    except Exception as e:
        print(f"❌ Error al corregir productos: {e}")
        return False

if __name__ == "__main__":
    print("🔧 Script de Corrección de Productos por Peso")
    print("=" * 50)
    
    respuesta = input("¿Desea corregir los productos por peso? (s/n): ").lower()
    
    if respuesta in ['s', 'si', 'sí', 'y', 'yes']:
        if corregir_productos_peso():
            print("🎉 Corrección completada. Ahora puede usar el sistema normalmente.")
        else:
            print("❌ No se pudo completar la corrección.")
    else:
        print("❌ Operación cancelada.") 