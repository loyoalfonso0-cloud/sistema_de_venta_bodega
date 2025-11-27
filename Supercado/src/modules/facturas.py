"""Módulo de facturas simplificado para el sistema de supermercado"""

import os
import sys

# Agregar el directorio src al path
src_path = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if src_path not in sys.path:
    sys.path.insert(0, src_path)

from database.database_manager import DatabaseManager

# Instancia global del database manager
_db_manager = None

def get_db_manager():
    """Obtiene la instancia del database manager"""
    global _db_manager
    if _db_manager is None:
        _db_manager = DatabaseManager()
    return _db_manager

def guardar_factura(cajero, productos, cliente=None):
    """
    Guarda una factura con estructura simplificada
    productos: lista de diccionarios con keys: producto, cantidad, precio_unitario
    ejemplo:
    productos = [
        {"producto": "Manzana", "cantidad": 2, "precio_unitario": 0.5},
        {"producto": "Banana", "cantidad": 3, "precio_unitario": 0.3}
    ]
    """
    try:
        db = get_db_manager()
        
        # Calcular total
        total = sum(item["cantidad"] * item["precio_unitario"] for item in productos)
        
        # Crear factura
        factura_id = db.create_factura(cajero=cajero, cliente=cliente, total=total)
        
        # Agregar detalles
        for item in productos:
            db.add_factura_detalle(
                factura_id=factura_id,
                producto_id=0,  # ID genérico para compatibilidad
                nombre_producto=item["producto"],
                cantidad=item["cantidad"],
                precio_unitario=item["precio_unitario"]
            )
        
        # Actualizar total basado en detalles
        db.update_factura_total(factura_id)
        
        return factura_id
        
    except Exception as e:
        raise Exception(f"Error al guardar factura: {e}")


def obtener_facturas(incluir_anuladas: bool = True):
    """
    Devuelve una lista de facturas como diccionarios.
    """
    try:
        db = get_db_manager()
        facturas_raw = db.get_all_facturas(incluir_anuladas=incluir_anuladas)
        
        facturas = []
        for factura in facturas_raw:
            # factura[5] es la columna anulada (0 o 1)
            anulada = factura[5] if len(factura) > 5 else 0
            estado = "Anulada" if anulada == 1 else "Vendida"
            
            facturas.append({
                "id": factura[0],
                "fecha": factura[1],
                "cajero": factura[2],
                "cliente": factura[3] or "-",
                "total": factura[4],
                "anulada": anulada,
                "estado": estado
            })
        
        return facturas
        
    except Exception as e:
        raise Exception(f"Error al obtener facturas: {e}")

def obtener_factura(factura_id):
    """
    Devuelve una tupla (factura, detalles) donde factura es un dict y detalles es una lista de dicts.
    """
    try:
        db = get_db_manager()
        
        # Obtener factura
        factura_result = db.get_factura_by_id(factura_id)
        
        if not factura_result:
            raise Exception("Factura no encontrada")
        
        # Verificar si el resultado es un diccionario o una tupla
        if isinstance(factura_result, dict):
            # El método devuelve un diccionario con 'factura' y 'detalles'
            factura_raw = factura_result['factura']
            detalles_raw = factura_result['detalles']
        else:
            # El método devuelve una tupla simple
            factura_raw = factura_result
            # Obtener detalles por separado
            detalles_raw = db.get_factura_detalles(factura_id)
        
        # Procesar factura
        anulada = factura_raw[5] if len(factura_raw) > 5 else 0
        estado = "Anulada" if anulada == 1 else "Vendida"
        
        factura = {
            "id": factura_raw[0],
            "fecha": factura_raw[1],
            "cajero": factura_raw[2],
            "cliente": factura_raw[3] or "-",
            "total": factura_raw[4],
            "anulada": anulada,
            "estado": estado
        }
        
        # Procesar detalles
        detalles = []
        for detalle in detalles_raw:
            # Los detalles pueden tener diferentes estructuras dependiendo del método
            if len(detalle) >= 7:  # Formato completo: (id, factura_id, producto_id, nombre_producto, cantidad, precio_unitario, subtotal)
                detalles.append({
                    "producto": detalle[3],  # nombre_producto
                    "cantidad": detalle[4],
                    "precio_unitario": detalle[5],
                    "subtotal": detalle[6]
                })
            else:  # Formato simplificado: (producto_id, nombre_producto, cantidad, precio_unitario, subtotal)
                detalles.append({
                    "producto": detalle[1],  # nombre_producto
                    "cantidad": detalle[2],
                    "precio_unitario": detalle[3],
                    "subtotal": detalle[4]
                })
        
        return factura, detalles
        
    except Exception as e:
        raise Exception(f"Error al obtener factura: {e}")

