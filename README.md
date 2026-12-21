# La Buena Mesa

Aplicación interactiva de menú y pedidos para el restaurante **La Buena Mesa** (Cocina Mexicana Contemporánea), desarrollada en Python sin dependencias externas, con interfaz web y modo consola (CLI).

## Características

- **Menú organizado por categorías**: Entradas, Platos Fuertes, Bebidas y Postres.
- **Interfaz web interactiva** (`app.py`):
  - Filtrado por categoría y búsqueda de platillos o ingredientes.
  - Carrito de compras con cálculo automático de subtotal, IVA (16%) y propina sugerida (0%, 10%, 15%, 20%).
  - Generación de ticket con folio, fecha, cliente y mesa, con opción de impresión.
- **Versión de consola** (`menu_restaurante.py`):
  - Gestión completa de pedidos desde la terminal.

## Estructura del proyecto

```text
.
├── app.py                 # Servidor HTTP local y API (/api/menu, /api/pedido)
├── menu_restaurante.py    # Catálogo de platillos y aplicación CLI
└── static/
    ├── index.html         # Interfaz web principal
    ├── styles.css         # Estilos de la aplicación
    └── app.js             # Lógica del frontend y carrito
```

## Requisitos

- Python 3.10 o superior (solo biblioteca estándar, no requiere instalar paquetes).

## Cómo ejecutar

### Versión web

```bash
python3 app.py
```

Luego abre en tu navegador: [http://localhost:8000](http://localhost:8000)

### Versión en consola (CLI)

```bash
python3 menu_restaurante.py
```
