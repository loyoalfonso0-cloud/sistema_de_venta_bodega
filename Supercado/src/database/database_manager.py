"""
Gestor de Base de Datos del Sistema de Supermercado
==================================================

Este módulo maneja todas las operaciones de base de datos del sistema,
incluyendo conexión, creación de tablas, consultas y transacciones.

Autor: Sistema de Supermercado
Versión: 2.0.1
"""

import sqlite3
import os
from datetime import datetime
from typing import List, Tuple, Optional, Dict, Any
from config.config import get_database_path, ensure_directories

class DatabaseManager:
    """
    Clase principal para gestionar la base de datos del sistema de supermercado.
    """
    
    def __init__(self):
        """Inicializa el gestor de base de datos"""
        ensure_directories()
        self.db_path = get_database_path()
        self.connection = None
        self.cursor = None
        self.connect()
        self.create_tables()
        self.create_indexes()
    
    def connect(self):
        """Establece la conexión con la base de datos"""
        try:
            self.connection = sqlite3.connect(self.db_path)
            self.cursor = self.connection.cursor()
            
            # Habilitar claves foráneas
            self.cursor.execute("PRAGMA foreign_keys = ON")
            
            # Configurar para mejor rendimiento
            self.cursor.execute("PRAGMA journal_mode = WAL")
            self.cursor.execute("PRAGMA synchronous = NORMAL")
            self.cursor.execute("PRAGMA cache_size = 10000")
            self.cursor.execute("PRAGMA temp_store = MEMORY")
            
        except sqlite3.Error as e:
            raise Exception(f"Error al conectar con la base de datos: {e}")
    
    def create_tables(self):
        """Crea las tablas necesarias si no existen"""
        try:
            # Tabla de categorías
            self.cursor.execute('''
                CREATE TABLE IF NOT EXISTS categorias (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    nombre TEXT NOT NULL UNIQUE
                )
            ''')
            
            # Tabla de productos
            self.cursor.execute('''
                CREATE TABLE IF NOT EXISTS productos (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    nombre TEXT NOT NULL,
                    precio REAL NOT NULL,
                    stock INTEGER NOT NULL,
                    codigo_barra TEXT UNIQUE,
                    categoria_id INTEGER,
                    es_por_peso INTEGER DEFAULT 0,
                    precio_por_kg REAL DEFAULT 0.0,
                    unidad_medida TEXT DEFAULT 'unidad',
                    FOREIGN KEY (categoria_id) REFERENCES categorias(id)
                )
            ''')
            
            # Tabla de ventas
            self.cursor.execute('''
                CREATE TABLE IF NOT EXISTS ventas (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    producto_id INTEGER,
                    cantidad INTEGER,
                    total REAL,
                    fecha TEXT,
                    anulada INTEGER DEFAULT 0,
                    metodo_pago TEXT,
                    FOREIGN KEY (producto_id) REFERENCES productos(id)
                )
            ''')
            
            # Tabla de facturas (simplificada)
            self.cursor.execute('''
                CREATE TABLE IF NOT EXISTS facturas (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    fecha TEXT NOT NULL,
                    cajero TEXT NOT NULL,
                    total REAL NOT NULL,
                    anulada INTEGER DEFAULT 0
                )
            ''')
            
            # Tabla de detalles de facturas (simplificada)
            self.cursor.execute('''
                CREATE TABLE IF NOT EXISTS factura_detalles (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    factura_id INTEGER NOT NULL,
                    producto_id INTEGER NOT NULL,
                    nombre_producto TEXT NOT NULL,
                    cantidad REAL NOT NULL,
                    precio_unitario REAL NOT NULL,
                    subtotal REAL NOT NULL,
                    FOREIGN KEY (factura_id) REFERENCES facturas(id),
                    FOREIGN KEY (producto_id) REFERENCES productos(id)
                )
            ''')
            
            # Tabla de tasas de cambio
            self.cursor.execute('''
                CREATE TABLE IF NOT EXISTS tasas_cambio (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    moneda TEXT NOT NULL,
                    tasa REAL NOT NULL,
                    fecha TEXT NOT NULL,
                    UNIQUE (moneda, fecha)
                )
            ''')
            
            # Ejecutar migraciones necesarias
            self._run_migrations()
            
            self.connection.commit()
            
        except sqlite3.Error as e:
            raise Exception(f"Error al crear las tablas: {e}")
    
    def _run_migrations(self):
        """Ejecuta las migraciones necesarias para la base de datos"""
        try:
            # Migración 1: Agregar columna codigo_barra a productos si no existe
            self.cursor.execute("PRAGMA table_info(productos)")
            columns = [column[1] for column in self.cursor.fetchall()]
            
            if 'codigo_barra' not in columns:
                # SQLite no permite agregar columnas UNIQUE a tablas existentes
                # Agregamos la columna sin UNIQUE primero
                self.cursor.execute("ALTER TABLE productos ADD COLUMN codigo_barra TEXT")
                print("[OK] Migracion: Columna 'codigo_barra' agregada a la tabla productos")
            
            # Migración 2: Agregar columna activo a productos si no existe
            if 'activo' not in columns:
                self.cursor.execute("ALTER TABLE productos ADD COLUMN activo INTEGER DEFAULT 1")
                # Marcar todos los productos existentes como activos
                self.cursor.execute("UPDATE productos SET activo = 1 WHERE activo IS NULL")
                print("[OK] Migracion: Columna 'activo' agregada a la tabla productos")
            
            # Migración 3: Simplificar tablas de facturas
            self._migrate_simplify_factura_tables()
            
            # Migración 4: Agregar columna anulada a facturas si no existe
            self.cursor.execute("PRAGMA table_info(facturas)")
            factura_columns = [column[1] for column in self.cursor.fetchall()]
            if 'anulada' not in factura_columns:
                self.cursor.execute("ALTER TABLE facturas ADD COLUMN anulada INTEGER DEFAULT 0")
                print("[OK] Migracion: Columna 'anulada' agregada a la tabla facturas")
            
            # Migración 4: Eliminar columna cliente si existe (crear nueva tabla sin cliente)
            if 'cliente' in factura_columns:
                print("[INFO] Migrando tabla facturas para eliminar columna 'cliente'...")
                try:
                    # Guardar estado de foreign keys
                    self.cursor.execute("PRAGMA foreign_keys")
                    fk_result = self.cursor.fetchone()
                    fk_state = fk_result[0] if fk_result else 1
                    
                    # Deshabilitar temporalmente las claves foráneas
                    self.cursor.execute("PRAGMA foreign_keys = OFF")
                    
                    # Eliminar tabla temporal si existe (limpiar intentos anteriores)
                    self.cursor.execute("DROP TABLE IF EXISTS facturas_temp")
                    self.connection.commit()
                    
                    # Guardar datos de factura_detalles antes de eliminar facturas
                    self.cursor.execute("SELECT * FROM factura_detalles")
                    detalles_data = self.cursor.fetchall()
                    
                    # Crear tabla temporal sin cliente
                    self.cursor.execute('''
                        CREATE TABLE facturas_temp (
                            id INTEGER PRIMARY KEY AUTOINCREMENT,
                            fecha TEXT NOT NULL,
                            cajero TEXT NOT NULL,
                            total REAL NOT NULL,
                            anulada INTEGER DEFAULT 0
                        )
                    ''')
                    
                    # Migrar datos existentes (sin cliente)
                    self.cursor.execute('''
                        INSERT INTO facturas_temp (id, fecha, cajero, total, anulada)
                        SELECT id, fecha, cajero, total, COALESCE(anulada, 0) FROM facturas
                    ''')
                    
                    # Eliminar tabla antigua y factura_detalles
                    self.cursor.execute("DROP TABLE IF EXISTS factura_detalles")
                    self.cursor.execute("DROP TABLE facturas")
                    
                    # Renombrar tabla temporal
                    self.cursor.execute("ALTER TABLE facturas_temp RENAME TO facturas")
                    
                    # Recrear la tabla factura_detalles con la referencia correcta
                    self.cursor.execute('''
                        CREATE TABLE factura_detalles (
                            id INTEGER PRIMARY KEY AUTOINCREMENT,
                            factura_id INTEGER NOT NULL,
                            producto_id INTEGER NOT NULL,
                            nombre_producto TEXT NOT NULL,
                            cantidad REAL NOT NULL,
                            precio_unitario REAL NOT NULL,
                            subtotal REAL NOT NULL,
                            FOREIGN KEY (factura_id) REFERENCES facturas(id),
                            FOREIGN KEY (producto_id) REFERENCES productos(id)
                        )
                    ''')
                    
                    # Restaurar datos de factura_detalles
                    if detalles_data:
                        for detalle in detalles_data:
                            # detalle puede tener diferentes estructuras
                            if len(detalle) >= 7:
                                self.cursor.execute('''
                                    INSERT INTO factura_detalles 
                                    (id, factura_id, producto_id, nombre_producto, cantidad, precio_unitario, subtotal)
                                    VALUES (?, ?, ?, ?, ?, ?, ?)
                                ''', detalle[:7])
                    
                    # Rehabilitar las claves foráneas
                    self.cursor.execute(f"PRAGMA foreign_keys = {fk_state}")
                    
                    self.connection.commit()
                    print("[OK] Migracion: Columna 'cliente' eliminada de la tabla facturas")
                except sqlite3.Error as e:
                    # Rehabilitar las claves foráneas en caso de error
                    try:
                        self.cursor.execute(f"PRAGMA foreign_keys = {fk_state}")
                    except:
                        self.cursor.execute("PRAGMA foreign_keys = ON")
                    # Eliminar tabla temporal si existe
                    self.cursor.execute("DROP TABLE IF EXISTS facturas_temp")
                    self.connection.rollback()
                    print(f"[ERROR] Error en migración de columna cliente: {e}")
                    # No lanzar excepción para permitir que la aplicación continúe
            
        except sqlite3.Error as e:
            print(f"[ERROR] Error en migracion: {e}")
    
    def _migrate_simplify_factura_tables(self):
        """Migra las tablas de facturas a la estructura simplificada"""
        try:
            # Verificar si las tablas necesitan migración
            self.cursor.execute("PRAGMA table_info(facturas)")
            factura_columns = [column[1] for column in self.cursor.fetchall()]
            
            # Si la tabla tiene columnas extra, necesita migración
            if 'numero_factura' in factura_columns or 'subtotal' in factura_columns:
                print("[INFO] Migrando tabla facturas a estructura simplificada...")
                
                # Crear tabla temporal con estructura nueva
                self.cursor.execute('''
                    CREATE TABLE facturas_new (
                        id INTEGER PRIMARY KEY AUTOINCREMENT,
                        fecha TEXT NOT NULL,
                        cajero TEXT NOT NULL,
                        total REAL NOT NULL
                    )
                ''')
                
                # Migrar datos existentes
                self.cursor.execute('''
                    INSERT INTO facturas_new (id, fecha, cajero, total)
                    SELECT id, fecha, cajero, total FROM facturas
                ''')
                
                # Reemplazar tabla antigua
                self.cursor.execute("DROP TABLE facturas")
                self.cursor.execute("ALTER TABLE facturas_new RENAME TO facturas")
                
                print("[OK] Tabla facturas migrada exitosamente")
            
            # Verificar tabla factura_detalles
            self.cursor.execute("PRAGMA table_info(factura_detalles)")
            detalle_columns = [column[1] for column in self.cursor.fetchall()]
            
            if 'codigo_barra' in detalle_columns or 'es_por_peso' in detalle_columns:
                print("[INFO] Migrando tabla factura_detalles a estructura simplificada...")
                
                # Crear tabla temporal con estructura nueva
                self.cursor.execute('''
                    CREATE TABLE factura_detalles_new (
                        id INTEGER PRIMARY KEY AUTOINCREMENT,
                        factura_id INTEGER NOT NULL,
                        producto_id INTEGER NOT NULL,
                        nombre_producto TEXT NOT NULL,
                        cantidad REAL NOT NULL,
                        precio_unitario REAL NOT NULL,
                        subtotal REAL NOT NULL,
                        FOREIGN KEY (factura_id) REFERENCES facturas(id),
                        FOREIGN KEY (producto_id) REFERENCES productos(id)
                    )
                ''')
                
                # Migrar datos existentes
                self.cursor.execute('''
                    INSERT INTO factura_detalles_new (id, factura_id, producto_id, nombre_producto, cantidad, precio_unitario, subtotal)
                    SELECT id, factura_id, producto_id, nombre_producto, cantidad, precio_unitario, subtotal FROM factura_detalles
                ''')
                
                # Reemplazar tabla antigua
                self.cursor.execute("DROP TABLE factura_detalles")
                self.cursor.execute("ALTER TABLE factura_detalles_new RENAME TO factura_detalles")
                
                print("[OK] Tabla factura_detalles migrada exitosamente")
                
        except sqlite3.Error as e:
            print(f"[ERROR] Error en migración de tablas de facturas: {e}")
    
    def create_indexes(self):
        """Crea índices para mejorar el rendimiento"""
        try:
            # Índices para ventas (verificar que la tabla existe)
            self._create_index_if_table_exists("ventas", "idx_ventas_fecha", "fecha")
            self._create_index_if_table_exists("ventas", "idx_ventas_producto", "producto_id")
            self._create_index_if_column_exists("ventas", "anulada", "idx_ventas_anulada", "anulada")
            
            # Índices para productos
            self._create_index_if_table_exists("productos", "idx_productos_categoria", "categoria_id")
            self._create_index_if_table_exists("productos", "idx_productos_nombre", "nombre")
            self._create_index_if_table_exists("productos", "idx_productos_stock", "stock")
            
            # Índice para codigo_barra solo si la columna existe
            self._create_index_if_column_exists("productos", "codigo_barra", "idx_productos_codigo_barra", "codigo_barra")
            
            # Índices para facturas
            self._create_index_if_table_exists("facturas", "idx_facturas_fecha", "fecha")
            self._create_index_if_table_exists("facturas", "idx_facturas_cajero", "cajero")
            
            # Índices para factura_detalles
            self._create_index_if_table_exists("factura_detalles", "idx_factura_detalles_factura", "factura_id")
            self._create_index_if_table_exists("factura_detalles", "idx_factura_detalles_producto", "producto_id")
            
            # Índices para categorías
            self._create_index_if_table_exists("categorias", "idx_categorias_nombre", "nombre")
            
            # Índices para tasas de cambio
            self._create_index_if_table_exists("tasas_cambio", "idx_tasas_moneda_fecha", "moneda, fecha")
            
            self.connection.commit()
            
        except sqlite3.Error as e:
            print(f"[WARNING] Error al crear algunos índices: {e}")
            # No lanzar excepción para permitir que la aplicación continúe
    
    def _create_index_if_table_exists(self, table_name: str, index_name: str, columns: str):
        """Crea un índice solo si la tabla existe"""
        try:
            # Verificar si la tabla existe
            self.cursor.execute("SELECT name FROM sqlite_master WHERE type='table' AND name=?", (table_name,))
            if self.cursor.fetchone():
                self.cursor.execute(f"CREATE INDEX IF NOT EXISTS {index_name} ON {table_name}({columns})")
        except sqlite3.Error as e:
            print(f"[WARNING] No se pudo crear índice {index_name}: {e}")
    
    def _create_index_if_column_exists(self, table_name: str, column_name: str, index_name: str, columns: str):
        """Crea un índice solo si la tabla y columna existen"""
        try:
            # Verificar si la tabla existe
            self.cursor.execute("SELECT name FROM sqlite_master WHERE type='table' AND name=?", (table_name,))
            if not self.cursor.fetchone():
                return
            
            # Verificar si la columna existe
            self.cursor.execute(f"PRAGMA table_info({table_name})")
            columns_info = [column[1] for column in self.cursor.fetchall()]
            if column_name in columns_info:
                self.cursor.execute(f"CREATE INDEX IF NOT EXISTS {index_name} ON {table_name}({columns})")
        except sqlite3.Error as e:
            print(f"[WARNING] No se pudo crear índice {index_name}: {e}")
    
    def close(self):
        """Cierra la conexión con la base de datos"""
        if self.connection:
            self.connection.close()
    
    def commit(self):
        """Confirma los cambios en la base de datos"""
        if self.connection:
            self.connection.commit()
    
    def rollback(self):
        """Revierte los cambios en la base de datos"""
        if self.connection:
            self.connection.rollback()
    
    # Métodos para categorías
    def get_categories(self) -> List[Tuple[int, str]]:
        """Obtiene todas las categorías"""
        try:
            self.cursor.execute("SELECT id, nombre FROM categorias ORDER BY nombre")
            return self.cursor.fetchall()
        except sqlite3.Error as e:
            raise Exception(f"Error al obtener categorías: {e}")
    
    def add_category(self, name: str) -> bool:
        """Añade una nueva categoría"""
        try:
            self.cursor.execute("INSERT INTO categorias (nombre) VALUES (?)", (name.strip(),))
            self.connection.commit()
            return True
        except sqlite3.IntegrityError:
            raise Exception(f"La categoría '{name}' ya existe")
        except sqlite3.Error as e:
            raise Exception(f"Error al añadir categoría: {e}")
    
    def update_category(self, category_id: int, name: str) -> bool:
        """Actualiza una categoría existente"""
        try:
            self.cursor.execute("UPDATE categorias SET nombre = ? WHERE id = ?", (name.strip(), category_id))
            self.connection.commit()
            return True
        except sqlite3.IntegrityError:
            raise Exception(f"La categoría '{name}' ya existe")
        except sqlite3.Error as e:
            raise Exception(f"Error al actualizar categoría: {e}")
    
    def delete_category(self, category_id: int) -> bool:
        """Elimina una categoría"""
        try:
            self.cursor.execute("DELETE FROM categorias WHERE id = ?", (category_id,))
            self.connection.commit()
            return True
        except sqlite3.IntegrityError:
            raise Exception("No se puede eliminar. La categoría tiene productos asociados")
        except sqlite3.Error as e:
            raise Exception(f"Error al eliminar categoría: {e}")
    
    def get_category_by_id(self, category_id: int) -> Optional[Tuple[int, str]]:
        """Obtiene una categoría por ID"""
        try:
            self.cursor.execute("SELECT id, nombre FROM categorias WHERE id = ?", (category_id,))
            return self.cursor.fetchone()
        except sqlite3.Error as e:
            raise Exception(f"Error al obtener categoría: {e}")
    
    def get_category_by_name(self, name: str) -> Optional[Tuple[int, str]]:
        """Obtiene una categoría por nombre"""
        try:
            self.cursor.execute("SELECT id, nombre FROM categorias WHERE nombre = ?", (name.strip(),))
            return self.cursor.fetchone()
        except sqlite3.Error as e:
            raise Exception(f"Error al obtener categoría: {e}")
    
    # Métodos para productos
    def get_products(self) -> List[Tuple[int, str, float, int, Optional[int], Optional[str], Optional[str], bool, float, str, Optional[str], int]]:
        """Obtiene todos los productos con información de categoría"""
        try:
            self.cursor.execute("""
                SELECT p.id, p.nombre, p.precio, p.stock, p.categoria_id, c.nombre,
                       p.es_por_peso, p.precio_por_kg, p.unidad_medida, p.codigo_barra, 
                       COALESCE(p.activo, 1) as activo
                FROM productos p 
                LEFT JOIN categorias c ON p.categoria_id = c.id
                ORDER BY p.nombre
            """)
            return self.cursor.fetchall()
        except sqlite3.Error as e:
            raise Exception(f"Error al obtener productos: {e}")
    
    def get_products_with_stock(self) -> List[Tuple[int, str, float, int, Optional[str], bool, float, str]]:
        """Obtiene productos con stock disponible"""
        try:
            self.cursor.execute("""
                SELECT p.id, p.nombre, p.precio, p.stock, c.nombre, p.es_por_peso, p.precio_por_kg, p.unidad_medida
                FROM productos p 
                LEFT JOIN categorias c ON p.categoria_id = c.id
                WHERE p.stock > 0
                ORDER BY p.nombre
            """)
            return self.cursor.fetchall()
        except sqlite3.Error as e:
            raise Exception(f"Error al obtener productos con stock: {e}")
    
    def add_product(self, name: str, price: float, stock: int, category_id: int,
                   es_por_peso: bool = False, precio_por_kg: float = 0.0, unidad_medida: str = 'unidad', codigo_barra: str = None) -> bool:
        """Añade un nuevo producto"""
        try:
            self.cursor.execute("""
                INSERT INTO productos (nombre, precio, stock, categoria_id, es_por_peso, precio_por_kg, unidad_medida, codigo_barra) 
                VALUES (?, ?, ?, ?, ?, ?, ?, ?)
            """, (name.strip(), price, stock, category_id, es_por_peso, precio_por_kg, unidad_medida, codigo_barra))
            self.connection.commit()
            return True
        except sqlite3.Error as e:
            raise Exception(f"Error al añadir producto: {e}")
    
    def update_product(self, product_id: int, name: str, price: float, stock: int, 
                      category_id: int, es_por_peso: bool = False, 
                      precio_por_kg: float = 0.0, unidad_medida: str = 'unidad', codigo_barra: str = None) -> bool:
        """Actualiza un producto existente"""
        try:
            self.cursor.execute("""
                UPDATE productos 
                SET nombre = ?, precio = ?, stock = ?, categoria_id = ?, 
                    es_por_peso = ?, precio_por_kg = ?, unidad_medida = ?, codigo_barra = ?
                WHERE id = ?
            """, (name.strip(), price, stock, category_id, es_por_peso, precio_por_kg, unidad_medida, codigo_barra, product_id))
            self.connection.commit()
            return True
        except sqlite3.Error as e:
            raise Exception(f"Error al actualizar producto: {e}")
    
    def delete_product(self, product_id: int) -> bool:
        """Elimina un producto (deprecated - usar desactivar_producto)"""
        return self.desactivar_producto(product_id)
    
    def desactivar_producto(self, product_id: int) -> bool:
        """Desactiva un producto (marca como inactivo)"""
        try:
            self.cursor.execute("UPDATE productos SET activo = 0 WHERE id = ?", (product_id,))
            self.connection.commit()
            return True
        except sqlite3.Error as e:
            raise Exception(f"Error al desactivar producto: {e}")
    
    def activar_producto(self, product_id: int) -> bool:
        """Activa un producto (marca como activo)"""
        try:
            self.cursor.execute("UPDATE productos SET activo = 1 WHERE id = ?", (product_id,))
            self.connection.commit()
            return True
        except sqlite3.Error as e:
            raise Exception(f"Error al activar producto: {e}")
    
    def get_product_by_id(self, product_id: int) -> Optional[Tuple[int, str, float, int, Optional[str], Optional[str], bool, float, str, Optional[str]]]:
        """Obtiene un producto por ID"""
        try:
            self.cursor.execute("""
                SELECT p.id, p.nombre, p.precio, p.stock, c.nombre, p.es_por_peso, p.precio_por_kg, p.unidad_medida, p.codigo_barra
                FROM productos p 
                LEFT JOIN categorias c ON p.categoria_id = c.id
                WHERE p.id = ?
            """, (product_id,))
            return self.cursor.fetchone()
        except sqlite3.Error as e:
            raise Exception(f"Error al obtener producto: {e}")
    
    def get_product_by_name(self, name: str) -> Optional[Tuple[int, str, float, int, Optional[str], Optional[str], bool, float, str]]:
        """Obtiene un producto por nombre"""
        try:
            self.cursor.execute("""
                SELECT p.id, p.nombre, p.precio, p.stock, c.nombre, p.es_por_peso, p.precio_por_kg, p.unidad_medida
                FROM productos p 
                LEFT JOIN categorias c ON p.categoria_id = c.id
                WHERE lower(p.nombre) = ?
            """, (name.lower().strip(),))
            return self.cursor.fetchone()
        except sqlite3.Error as e:
            raise Exception(f"Error al obtener producto: {e}")
    
    def search_products(self, search_term: str, limit: int = 8) -> List[Tuple[int, str, float, int, Optional[str], bool, float, str, Optional[str]]]:
        """Busca productos activos por nombre, categoría, ID o código de barras"""
        try:
            search_term_lower = search_term.lower()
            
            # Si es un número, buscar por ID
            if search_term.isdigit():
                self.cursor.execute("""
                    SELECT p.id, p.nombre, p.precio, p.stock, c.nombre, p.es_por_peso, p.precio_por_kg, p.unidad_medida, p.codigo_barra
                    FROM productos p 
                    LEFT JOIN categorias c ON p.categoria_id = c.id
                    WHERE p.id = ? AND p.stock > 0 AND COALESCE(p.activo, 1) = 1
                """, (int(search_term),))
            else:
                # Buscar por nombre, categoría o código de barras (solo productos activos)
                self.cursor.execute("""
                    SELECT p.id, p.nombre, p.precio, p.stock, c.nombre, p.es_por_peso, p.precio_por_kg, p.unidad_medida, p.codigo_barra
                    FROM productos p 
                    LEFT JOIN categorias c ON p.categoria_id = c.id
                    WHERE (lower(p.nombre) LIKE ? OR lower(c.nombre) LIKE ? OR p.codigo_barra LIKE ?) 
                    AND p.stock > 0 AND COALESCE(p.activo, 1) = 1
                    ORDER BY p.nombre
                    LIMIT ?
                """, (f'%{search_term_lower}%', f'%{search_term_lower}%', f'%{search_term}%', limit))
            
            return self.cursor.fetchall()
        except sqlite3.Error as e:
            raise Exception(f"Error al buscar productos: {e}")
    
    def update_product_stock(self, product_id: int, quantity: int) -> bool:
        """Actualiza el stock de un producto"""
        try:
            self.cursor.execute("""
                UPDATE productos 
                SET stock = stock - ? 
                WHERE id = ? AND stock >= ?
            """, (quantity, product_id, quantity))
            
            if self.cursor.rowcount == 0:
                raise Exception("Stock insuficiente")
            
            self.connection.commit()
            return True
        except sqlite3.Error as e:
            raise Exception(f"Error al actualizar stock: {e}")
    
    def restore_product_stock(self, product_id: int, quantity: int) -> bool:
        """Restaura el stock de un producto (para anulaciones)"""
        try:
            self.cursor.execute("""
                UPDATE productos 
                SET stock = stock + ? 
                WHERE id = ?
            """, (quantity, product_id))
            self.connection.commit()
            return True
        except sqlite3.Error as e:
            raise Exception(f"Error al restaurar stock: {e}")
    
    # Métodos para ventas
    def add_sale(self, product_id: int, quantity: int, total: float, 
                 payment_method: str, sale_date: Optional[str] = None) -> int:
        """Añade una nueva venta y retorna el ID de la venta"""
        try:
            if sale_date is None:
                sale_date = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
            
            self.cursor.execute("""
                INSERT INTO ventas (producto_id, cantidad, total, fecha, metodo_pago)
                VALUES (?, ?, ?, ?, ?)
            """, (product_id, quantity, total, sale_date, payment_method))
            
            sale_id = self.cursor.lastrowid
            self.connection.commit()
            return sale_id
        except sqlite3.Error as e:
            raise Exception(f"Error al añadir venta: {e}")
    
    def get_recent_sales(self, limit: int = 10) -> List[Tuple[int, str, int, int, float, str]]:
        """Obtiene las ventas más recientes"""
        try:
            self.cursor.execute("""
                SELECT v.id, v.fecha, v.producto_id, v.cantidad, v.total, p.nombre
                FROM ventas v
                JOIN productos p ON v.producto_id = p.id
                WHERE v.anulada = 0
                ORDER BY v.id DESC
                LIMIT ?
            """, (limit,))
            return self.cursor.fetchall()
        except sqlite3.Error as e:
            raise Exception(f"Error al obtener ventas recientes: {e}")
    
    def cancel_sale(self, sale_id: int) -> bool:
        """Anula una venta y restaura el stock"""
        try:
            # Obtener información de la venta
            self.cursor.execute("""
                SELECT producto_id, cantidad FROM ventas WHERE id = ?
            """, (sale_id,))
            sale_info = self.cursor.fetchone()
            
            if not sale_info:
                raise Exception("Venta no encontrada")
            
            product_id, quantity = sale_info
            
            # Marcar venta como anulada
            self.cursor.execute("""
                UPDATE ventas SET anulada = 1 WHERE id = ?
            """, (sale_id,))
            
            # Restaurar stock
            self.restore_product_stock(product_id, quantity)
            
            self.connection.commit()
            return True
        except sqlite3.Error as e:
            raise Exception(f"Error al anular venta: {e}")
    
    def get_daily_sales_summary(self) -> List[Tuple[str, float, float, float]]:
        """Obtiene resumen de ventas diarias"""
        try:
            self.cursor.execute("""
                SELECT
                    strftime('%Y-%m-%d', fecha) AS dia,
                    SUM(total) as total_bruto,
                    SUM(CASE WHEN anulada = 1 THEN total ELSE 0 END) as ventas_anuladas,
                    SUM(CASE WHEN anulada = 0 THEN total ELSE 0 END) as ventas_netas
                FROM ventas
                GROUP BY dia
                ORDER BY dia DESC
            """)
            return self.cursor.fetchall()
        except sqlite3.Error as e:
            raise Exception(f"Error al obtener resumen de ventas: {e}")
    
    def get_sales_by_category(self) -> List[Tuple[str, float]]:
        """Obtiene ventas por categoría"""
        try:
            self.cursor.execute("""
                SELECT IFNULL(c.nombre, 'Sin Categoría') as categoria, 
                       SUM(v.total) as total_ventas 
                FROM ventas v 
                JOIN productos p ON v.producto_id = p.id 
                LEFT JOIN categorias c ON p.categoria_id = c.id 
                WHERE v.anulada = 0 
                GROUP BY categoria 
                ORDER BY total_ventas DESC
            """)
            return self.cursor.fetchall()
        except sqlite3.Error as e:
            raise Exception(f"Error al obtener ventas por categoría: {e}")

    def get_sales_by_payment_method(self) -> List[Tuple[str, float]]:
        """Obtiene ventas por método de pago"""
        try:
            self.cursor.execute("""
                SELECT IFNULL(metodo_pago, 'No Especificado') as metodo, 
                       SUM(total) as total_ventas 
                FROM ventas 
                WHERE anulada = 0 
                GROUP BY metodo_pago 
                ORDER BY total_ventas DESC
            """)
            return self.cursor.fetchall()
        except sqlite3.Error as e:
            raise Exception(f"Error al obtener ventas por método de pago: {e}")

    def get_payment_methods(self) -> List[str]:
        """Obtiene la lista de métodos de pago disponibles"""
        try:
            self.cursor.execute("""
                SELECT DISTINCT metodo_pago 
                FROM ventas 
                WHERE metodo_pago IS NOT NULL 
                ORDER BY metodo_pago
            """)
            return [row[0] for row in self.cursor.fetchall()]
        except sqlite3.Error as e:
            raise Exception(f"Error al obtener métodos de pago: {e}")

    # Métodos para tasas de cambio
    def get_exchange_rate(self, currency: str, date: Optional[str] = None) -> float:
        """Obtiene la tasa de cambio para una moneda y fecha específica"""
        try:
            if date is None:
                date = datetime.now().strftime("%Y-%m-%d")
            
            self.cursor.execute("""
                SELECT tasa FROM tasas_cambio 
                WHERE moneda = ? AND fecha = ? 
                ORDER BY id DESC LIMIT 1
            """, (currency, date))
            
            result = self.cursor.fetchone()
            if result:
                return result[0]
            else:
                # Retornar tasa por defecto
                if currency == "USD":
                    return 36.0
                elif currency == "EUR":
                    return 40.0
                else:
                    return 1.0
        except sqlite3.Error as e:
            raise Exception(f"Error al obtener tasa de cambio: {e}")
    
    def set_exchange_rate(self, currency: str, rate: float, date: Optional[str] = None) -> bool:
        """Establece la tasa de cambio para una moneda y fecha específica"""
        try:
            if date is None:
                date = datetime.now().strftime("%Y-%m-%d")
            
            self.cursor.execute("""
                INSERT INTO tasas_cambio (moneda, tasa, fecha) VALUES (?, ?, ?)
                ON CONFLICT(moneda, fecha) DO UPDATE SET tasa = excluded.tasa
            """, (currency, rate, date))
            
            self.connection.commit()
            return True
        except sqlite3.Error as e:
            raise Exception(f"Error al establecer tasa de cambio: {e}")
    
    def get_products_by_category(self) -> List[Tuple[str, int]]:
        """Obtiene distribución de productos por categoría"""
        try:
            self.cursor.execute("""
                SELECT IFNULL(c.nombre, 'Sin Categoría') as categoria, 
                       COUNT(p.id) as cantidad 
                FROM productos p 
                LEFT JOIN categorias c ON p.categoria_id = c.id 
                GROUP BY categoria 
                ORDER BY cantidad DESC
            """)
            return self.cursor.fetchall()
        except sqlite3.Error as e:
            raise Exception(f"Error al obtener productos por categoría: {e}")
    
    # Métodos para códigos de barras
    def get_product_by_barcode(self, codigo_barra: str):
        """Obtiene un producto activo por código de barras"""
        try:
            self.cursor.execute("""
                SELECT p.id, p.nombre, p.precio, p.stock, p.categoria_id, c.nombre, 
                       p.es_por_peso, p.precio_por_kg, p.unidad_medida, p.codigo_barra
                FROM productos p 
                LEFT JOIN categorias c ON p.categoria_id = c.id
                WHERE p.codigo_barra = ? AND COALESCE(p.activo, 1) = 1
            """, (codigo_barra,))
            return self.cursor.fetchone()
        except sqlite3.Error as e:
            raise Exception(f"Error al obtener producto por código de barras: {e}")
    
    def generate_barcode(self, product_id: int) -> str:
        """Genera un código de barras único para un producto"""
        import random
        import string
        
        # Generar código de barras de 13 dígitos (EAN-13 simplificado)
        # Formato: 123 + ID_PRODUCTO (6 dígitos) + 4 dígitos aleatorios
        base_code = f"123{product_id:06d}"
        random_digits = ''.join(random.choices(string.digits, k=4))
        return base_code + random_digits
    
    # Métodos para facturas (simplificados)
    def create_factura(self, cajero: str, total: float = 0.0) -> int:
        """Crea una nueva factura con estructura simplificada"""
        try:
            fecha = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
            
            self.cursor.execute("""
                INSERT INTO facturas (fecha, cajero, total)
                VALUES (?, ?, ?)
            """, (fecha, cajero, total))
            
            factura_id = self.cursor.lastrowid
            self.connection.commit()
            return factura_id
        except sqlite3.Error as e:
            raise Exception(f"Error al crear factura: {e}")
    
    def add_factura_detalle(self, factura_id: int, producto_id: int, nombre_producto: str, 
                           cantidad: float, precio_unitario: float) -> bool:
        """Agrega un detalle a una factura"""
        try:
            subtotal = cantidad * precio_unitario
            
            self.cursor.execute("""
                INSERT INTO factura_detalles 
                (factura_id, producto_id, nombre_producto, cantidad, precio_unitario, subtotal)
                VALUES (?, ?, ?, ?, ?, ?)
            """, (factura_id, producto_id, nombre_producto, cantidad, precio_unitario, subtotal))
            
            self.connection.commit()
            return True
        except sqlite3.Error as e:
            raise Exception(f"Error al agregar detalle de factura: {e}")
    
    def update_factura_total(self, factura_id: int) -> bool:
        """Actualiza el total de una factura basado en sus detalles"""
        try:
            # Calcular total desde los detalles
            self.cursor.execute("""
                SELECT SUM(subtotal) FROM factura_detalles WHERE factura_id = ?
            """, (factura_id,))
            
            result = self.cursor.fetchone()
            total = result[0] if result and result[0] else 0.0
            
            # Actualizar el total en la factura
            self.cursor.execute("""
                UPDATE facturas SET total = ? WHERE id = ?
            """, (total, factura_id))
            
            self.connection.commit()
            return True
        except sqlite3.Error as e:
            raise Exception(f"Error al actualizar total de factura: {e}")
    
    def get_factura_by_id(self, factura_id: int):
        """Obtiene una factura por su ID"""
        try:
            self.cursor.execute("""
                SELECT id, fecha, cajero, total, anulada
                FROM facturas WHERE id = ?
            """, (factura_id,))
            return self.cursor.fetchone()
        except sqlite3.Error as e:
            raise Exception(f"Error al obtener factura: {e}")
    
    def get_factura_detalles(self, factura_id: int):
        """Obtiene los detalles de una factura"""
        try:
            self.cursor.execute("""
                SELECT producto_id, nombre_producto, cantidad, precio_unitario, subtotal
                FROM factura_detalles WHERE factura_id = ?
                ORDER BY id
            """, (factura_id,))
            return self.cursor.fetchall()
        except sqlite3.Error as e:
            raise Exception(f"Error al obtener detalles de factura: {e}")
    
    def get_all_facturas(self, limit: int = 100, incluir_anuladas: bool = True):
        """Obtiene todas las facturas"""
        try:
            if incluir_anuladas:
                self.cursor.execute("""
                    SELECT id, fecha, cajero, total, anulada
                    FROM facturas 
                    ORDER BY fecha DESC 
                    LIMIT ?
                """, (limit,))
            else:
                self.cursor.execute("""
                    SELECT id, fecha, cajero, total, anulada
                    FROM facturas 
                    WHERE anulada = 0
                    ORDER BY fecha DESC 
                    LIMIT ?
                """, (limit,))
            return self.cursor.fetchall()
        except sqlite3.Error as e:
            raise Exception(f"Error al obtener facturas: {e}")
    
    def anular_factura(self, factura_id: int) -> bool:
        """Anula una factura y restaura el stock de los productos"""
        try:
            # Verificar que la factura existe y no está anulada
            self.cursor.execute("""
                SELECT anulada FROM facturas WHERE id = ?
            """, (factura_id,))
            result = self.cursor.fetchone()
            
            if not result:
                raise Exception("Factura no encontrada")
            
            if result[0] == 1:
                raise Exception("La factura ya está anulada")
            
            # Obtener los detalles de la factura
            detalles = self.get_factura_detalles(factura_id)
            
            # Restaurar el stock de cada producto
            for detalle in detalles:
                producto_id = detalle[0]  # producto_id está en el índice 0
                cantidad = detalle[2]     # cantidad está en el índice 2
                
                # Restaurar stock usando el método existente
                self.restore_product_stock(producto_id, int(cantidad))
            
            # Marcar la factura como anulada
            self.cursor.execute("""
                UPDATE facturas SET anulada = 1 WHERE id = ?
            """, (factura_id,))
            
            self.connection.commit()
            return True
        except sqlite3.Error as e:
            self.connection.rollback()
            raise Exception(f"Error al anular factura: {e}")
    
    def search_products_with_barcode(self, search_term: str, limit: int = 8):
        """Busca productos por nombre, categoría, ID o código de barras"""
        try:
            search_term_lower = search_term.lower()
            
            # Si es un número, buscar por ID o código de barras
            if search_term.isdigit():
                self.cursor.execute("""
                    SELECT p.id, p.nombre, p.precio, p.stock, c.nombre, p.es_por_peso, p.precio_por_kg, p.unidad_medida, p.codigo_barra
                    FROM productos p 
                    LEFT JOIN categorias c ON p.categoria_id = c.id
                    WHERE (p.id = ? OR p.codigo_barra = ?) AND p.stock > 0
                    LIMIT ?
                """, (int(search_term), search_term, limit))
            else:
                # Buscar por nombre o categoría
                self.cursor.execute("""
                    SELECT p.id, p.nombre, p.precio, p.stock, c.nombre, p.es_por_peso, p.precio_por_kg, p.unidad_medida, p.codigo_barra
                    FROM productos p 
                    LEFT JOIN categorias c ON p.categoria_id = c.id
                    WHERE (lower(p.nombre) LIKE ? OR lower(c.nombre) LIKE ?) 
                    AND p.stock > 0
                    ORDER BY p.nombre
                    LIMIT ?
                """, (f'%{search_term_lower}%', f'%{search_term_lower}%', limit))
            
            return self.cursor.fetchall()
        except sqlite3.Error as e:
            raise Exception(f"Error al buscar productos: {e}")
    
    # Métodos para facturas
    def add_factura_detalle(self, factura_id: int, producto_id: int, nombre_producto: str, 
                           cantidad: float, precio_unitario: float) -> bool:
        """Agrega un detalle a una factura"""
        try:
            subtotal = cantidad * precio_unitario
            
            self.cursor.execute("""
                INSERT INTO factura_detalles 
                (factura_id, producto_id, nombre_producto, cantidad, precio_unitario, subtotal)
                VALUES (?, ?, ?, ?, ?, ?)
            """, (factura_id, producto_id, nombre_producto, cantidad, precio_unitario, subtotal))
            
            self.connection.commit()
            return True
        except sqlite3.Error as e:
            raise Exception(f"Error al agregar detalle de factura: {e}")
    
    def update_factura_totals(self, factura_id: int) -> bool:
        """Actualiza los totales de una factura basado en sus detalles"""
        try:
            # Calcular subtotal desde los detalles
            self.cursor.execute("""
                SELECT SUM(subtotal) FROM factura_detalles WHERE factura_id = ?
            """, (factura_id,))
            
            result = self.cursor.fetchone()
            subtotal = result[0] if result and result[0] else 0.0
            
            # Por ahora no calculamos IVA, pero se puede agregar después
            iva = 0.0
            total = subtotal + iva
            
            # Actualizar la factura
            self.cursor.execute("""
                UPDATE facturas SET subtotal = ?, iva = ?, total = ? WHERE id = ?
            """, (subtotal, iva, total, factura_id))
            
            self.connection.commit()
            return True
        except sqlite3.Error as e:
            raise Exception(f"Error al actualizar totales de factura: {e}")
    
    def get_factura_by_id(self, factura_id: int):
        """Obtiene una factura por ID con sus detalles"""
        try:
            # Obtener datos de la factura
            self.cursor.execute("""
                SELECT * FROM facturas WHERE id = ?
            """, (factura_id,))
            factura = self.cursor.fetchone()
            
            if not factura:
                return None
            
            # Obtener detalles de la factura
            self.cursor.execute("""
                SELECT * FROM factura_detalles WHERE factura_id = ? ORDER BY id
            """, (factura_id,))
            detalles = self.cursor.fetchall()
            
            return {
                'factura': factura,
                'detalles': detalles
            }
        except sqlite3.Error as e:
            raise Exception(f"Error al obtener factura: {e}")
    
    def get_facturas_by_date_range(self, fecha_inicio: str, fecha_fin: str):
        """Obtiene facturas en un rango de fechas"""
        try:
            self.cursor.execute("""
                SELECT * FROM facturas 
                WHERE fecha BETWEEN ? AND ? AND anulada = 0
                ORDER BY fecha DESC
            """, (fecha_inicio, fecha_fin))
            return self.cursor.fetchall()
        except sqlite3.Error as e:
            raise Exception(f"Error al obtener facturas por fecha: {e}")
    
    def generate_factura_number(self) -> str:
        """Genera un número de factura único"""
        try:
            # Obtener el último número de factura del día
            today = datetime.now().strftime("%Y-%m-%d")
            self.cursor.execute("""
                SELECT COUNT(*) FROM facturas 
                WHERE DATE(fecha) = ? AND anulada = 0
            """, (today,))
            
            count = self.cursor.fetchone()[0]
            # Formato: YYYYMMDD-NNNN
            return f"{datetime.now().strftime('%Y%m%d')}-{count + 1:04d}"
        except sqlite3.Error as e:
            raise Exception(f"Error al generar número de factura: {e}")
    
    def __enter__(self):
        """Context manager entry"""
        return self
    
    def __exit__(self, exc_type, exc_val, exc_tb):
        """Context manager exit"""
        self.close() 