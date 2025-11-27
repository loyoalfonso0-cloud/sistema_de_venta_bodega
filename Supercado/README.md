# Sistema de Gestión de Supermercado

## Descripción

Sistema completo de gestión de supermercado desarrollado en Python con interfaz gráfica Tkinter. El sistema permite gestionar productos con códigos de barras, categorías, facturación completa y visualización de facturas guardadas.

## ✅ Características Implementadas

### 🛒 Módulo Cajero
- ✅ **Creación de facturas completas**: Sistema de facturación con estructura simplificada
- ✅ **Búsqueda avanzada de productos**: Por ID, nombre, categoría y código de barras
- ✅ **Gestión completa del carrito**: Agregar, eliminar, aumentar/disminuir cantidades
- ✅ **Productos por peso**: Soporte para productos vendidos por kilogramo
- ✅ **Cálculo automático de totales**: En bolívares con conversión USD
- ✅ **Actualización automática de stock**: Tras completar la facturación
- ✅ **Escaneo de códigos de barras**: Agregado automático al carrito
- ✅ **Interfaz intuitiva**: Campo de búsqueda con autocompletado

### 📦 Módulo Productos
- ✅ **CRUD completo**: Crear, leer, actualizar, eliminar productos
- ✅ **Códigos de barras únicos**: Generación automática y manual
- ✅ **Productos por peso**: Configuración de precio por kg y unidades de medida
- ✅ **Gestión de categorías**: Asignación a categorías existentes
- ✅ **Control de inventario**: Stock en tiempo real
- ✅ **Búsqueda avanzada**: Por nombre, categoría y código de barras
- ✅ **Validación de datos**: Prevención de duplicados y datos inválidos

### 📋 Módulo Categorías
- ✅ **Gestión completa**: CRUD de categorías
- ✅ **Asignación de productos**: Relación con productos
- ✅ **Estadísticas**: Contador de productos por categoría
- ✅ **Validación**: Prevención de duplicados

### 🧾 Módulo Facturas
- ✅ **Visualización de facturas**: Lista completa de facturas guardadas
- ✅ **Detalles de factura**: Vista detallada con productos, cantidades y precios
- ✅ **Información completa**: ID, fecha, cajero, cliente y total
- ✅ **Interfaz intuitiva**: Doble clic para ver detalles

## Estructura del Proyecto

```
Supercado/
├── main.py                          # Punto de entrada principal
├── supermercado.db                  # Base de datos SQLite (auto-generada)
├── src/
│   ├── core/
│   │   └── sistema_supermercado.py  # Núcleo principal del sistema
│   ├── config/
│   │   └── config.py                # Configuraciones centralizadas
│   ├── database/
│   │   └── database_manager.py      # Gestión completa de base de datos
│   ├── ui/
│   │   └── styles.py                # Estilos empresariales y temas
│   ├── utils/
│   │   └── helpers.py               # Utilidades auxiliares
│   └── modules/
│       ├── cajero/
│       │   └── cajero_module.py     # Módulo completo del cajero
│       ├── productos/
│       │   └── productos_module.py  # Gestión de productos
│       ├── categorias/
│       │   └── categorias_module.py # Gestión de categorías
│       ├── facturas_module.py       # Visualización de facturas
│       └── facturas.py              # Lógica de facturas
└── README.md                        # Este archivo
```

## Requisitos del Sistema

### Dependencias Principales
- ✅ **Python 3.7+**
- ✅ **tkinter** (incluido con Python)
- ✅ **sqlite3** (incluido con Python)
- ✅ **datetime** (incluido con Python)

### Sin Dependencias Externas
El sistema funciona completamente con las librerías estándar de Python, sin necesidad de instalar paquetes adicionales.

## Instalación y Uso

### 1. Clonar o descargar el proyecto
```bash
git clone <url-del-repositorio>
cd Supercado
```

### 2. Ejecutar el sistema
```bash
python main.py
```

### 3. Primera ejecución
- El sistema creará automáticamente la base de datos SQLite
- Se ejecutarán las migraciones necesarias
- La interfaz se abrirá directamente en el módulo Cajero

## Funcionalidades Detalladas

### 🛒 Módulo Cajero
**Ubicación**: `src/modules/cajero/cajero_module.py`

**Características:**
- **Búsqueda inteligente**: Busca por ID, nombre, categoría o código de barras
- **Autocompletado**: Muestra sugerencias mientras escribes
- **Escaneo de códigos**: Detecta códigos de barras y agrega automáticamente
- **Carrito dinámico**: Visualización en tabla con controles de cantidad
- **Productos por peso**: Manejo especial para productos vendidos por kg
- **Cálculo automático**: Totales, IVA, conversión de monedas
- **Generación de facturas**: Guarda en base de datos con detalles completos
- **Actualización de stock**: Descuenta automáticamente del inventario

### 📦 Módulo Productos
**Ubicación**: `src/modules/productos/productos_module.py`

**Características:**
- **Formulario completo**: Nombre, precio, stock, categoría, código de barras
- **Productos por peso**: Checkbox para activar, precio por kg, unidad de medida
- **Códigos de barras**: Generación automática o ingreso manual
- **Validaciones**: Precios positivos, stock no negativo, códigos únicos
- **Tabla interactiva**: Doble clic para editar, tecla Delete para eliminar
- **Búsqueda en tiempo real**: Filtrado instantáneo por cualquier campo

### 📋 Módulo Categorías
**Ubicación**: `src/modules/categorias/categorias_module.py`

**Características:**
- **Gestión simple**: Crear, editar, eliminar categorías
- **Contador de productos**: Muestra cuántos productos tiene cada categoría
- **Validación de duplicados**: Previene nombres repetidos
- **Protección de integridad**: No permite eliminar categorías con productos

### 🧾 Módulo Facturas
**Ubicación**: `src/modules/facturas_module.py` y `src/modules/facturas.py`

**Características:**
- **Lista completa**: Todas las facturas guardadas con ID, fecha, total, cajero
- **Vista detallada**: Doble clic muestra productos, cantidades, precios, subtotales
- **Información completa**: ID de factura, fecha/hora, cajero, cliente, total
- **Formato legible**: Presentación clara y organizada de la información

## Base de Datos

### Estructura SQLite Implementada

#### Tabla `productos`
- `id` (INTEGER PRIMARY KEY)
- `nombre` (TEXT NOT NULL)
- `precio` (REAL NOT NULL) - Precio en USD
- `stock` (INTEGER NOT NULL)
- `categoria_id` (INTEGER) - FK a categorias
- `es_por_peso` (BOOLEAN) - Si se vende por peso
- `precio_por_kg` (REAL) - Precio por kilogramo
- `unidad_medida` (TEXT) - kg, lb, etc.
- `codigo_barra` (TEXT UNIQUE) - Código de barras único

#### Tabla `categorias`
- `id` (INTEGER PRIMARY KEY)
- `nombre` (TEXT NOT NULL UNIQUE)

#### Tabla `facturas`
- `id` (INTEGER PRIMARY KEY)
- `fecha` (TEXT NOT NULL) - Fecha y hora
- `cajero` (TEXT NOT NULL)
- `cliente` (TEXT) - Opcional
- `total` (REAL NOT NULL) - Total en bolívares

#### Tabla `factura_detalles`
- `id` (INTEGER PRIMARY KEY)
- `factura_id` (INTEGER) - FK a facturas
- `producto_id` (INTEGER) - FK a productos
- `nombre_producto` (TEXT NOT NULL)
- `cantidad` (REAL NOT NULL)
- `precio_unitario` (REAL NOT NULL)
- `subtotal` (REAL NOT NULL)

#### Tabla `tasas_cambio`
- `id` (INTEGER PRIMARY KEY)
- `moneda` (TEXT NOT NULL)
- `tasa` (REAL NOT NULL)
- `fecha` (TEXT NOT NULL)

### Migraciones Automáticas
- ✅ Agregado de campo `codigo_barra` a productos existentes
- ✅ Simplificación de tablas de facturas
- ✅ Creación de índices para mejor rendimiento

## Arquitectura del Sistema

### Patrón Modular Implementado
```
SistemaSupermercado (Core)
├── DatabaseManager (Gestión completa de datos)
├── Estilos (Tema empresarial)
├── CajeroModule (Facturación completa)
├── ProductosModule (Inventario con códigos de barras)
├── CategoriasModule (Clasificación)
└── FacturasModule (Visualización de facturas)
```

### Características Técnicas
- ✅ **Interfaz empresarial**: Diseño profesional con tema oscuro/claro
- ✅ **Base de datos robusta**: SQLite con integridad referencial
- ✅ **Manejo de errores**: Validaciones y mensajes informativos
- ✅ **Rendimiento optimizado**: Índices y consultas eficientes
- ✅ **Código modular**: Separación clara de responsabilidades

### Índices Optimizados
- Búsqueda por nombre de producto
- Filtrado por categoría
- Consultas de ventas por fecha

## Desarrollo y Contribución

### Estructura de Desarrollo
1. **Fork del repositorio**
2. **Crear rama feature**: `git checkout -b feature/nueva-funcionalidad`
3. **Desarrollar cambios**: Seguir la arquitectura modular existente
4. **Pruebas**: Verificar funcionamiento completo
5. **Pull Request**: Documentar cambios implementados

### Estándares de Código Implementados
- ✅ **Arquitectura modular**: Separación clara de responsabilidades
- ✅ **Docstrings**: Documentación completa de métodos
- ✅ **Manejo de errores**: Try/catch con mensajes informativos
- ✅ **Validación de datos**: Entrada de usuario validada
- ✅ **Código limpio**: Funciones específicas y reutilizables

### Próximas Funcionalidades Sugeridas
- 📊 **Módulo de reportes**: Gráficos de ventas y estadísticas
- 🖨️ **Impresión de facturas**: Formato PDF o impresión directa
- 👥 **Gestión de usuarios**: Login y permisos por rol
- 📤 **Exportación de datos**: CSV, Excel, PDF
- 🔄 **Backup automático**: Respaldo programado de la base de datos
- 📱 **Interfaz responsive**: Mejor adaptación a pantallas pequeñas

## Tecnologías Utilizadas

- **Lenguaje**: Python 3.7+
- **GUI**: Tkinter (nativo)
- **Base de datos**: SQLite3 (nativo)
- **Arquitectura**: Patrón Modular
- **Estilo**: Orientado a Objetos

## Licencia

Este proyecto está disponible como código abierto para fines educativos y comerciales.

## Historial de Versiones

### Versión 2.0.1 (Actual)
- ✅ Sistema de facturación completo
- ✅ Códigos de barras únicos
- ✅ Productos por peso
- ✅ Visualización de facturas
- ✅ Interfaz empresarial
- ✅ Base de datos optimizada

### Versión 1.0.0
- ✅ Gestión básica de productos
- ✅ Categorías
- ✅ Interfaz inicial

---

**Versión Actual**: 2.0.1  
**Última Actualización**: Agosto 2025  
**Estado**: ✅ Completamente Funcional  
**Autor**: Sistema de Supermercado