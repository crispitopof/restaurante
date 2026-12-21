# La Buena Mesa

Aplicación interactiva de menú y pedidos para el restaurante **La Buena Mesa** (Cocina Mexicana Contemporánea), desarrollada en Python sin dependencias externas, con interfaz web y modo consola (CLI).

## Características

- **Menú organizado por categorías**: Entradas, Platos Fuertes, Bebidas y Postres.
- **Interfaz web interactiva** (`app.py`):
  - Filtrado por categoría y búsqueda de platillos o ingredientes.
  - Carrito de compras con cálculo automático de subtotal, IVA (16%) y propina sugerida (0%, 10%, 15%, 20%).
  - Generación de ticket con folio, fecha, cliente y mesa, con opción de impresión.
  - Los pedidos se guardan en una base de datos SQLite (`pedidos.db`, se crea sola).
- **Pantalla de cocina** (`/cocina`):
  - Tablero con los pedidos en curso: Pendientes → Preparando → Listos → Entregado.
  - Se actualiza sola cada 5 segundos y marca en rojo los pedidos con más de 15 minutos.
  - Resumen del día: pedidos, total vendido, ticket promedio y platillos más pedidos.
- **Tema visual de flor de sakura**: ramas de cerezo en el encabezado, flores en el fondo y pétalos que caen
  (se desactivan si el sistema tiene activada la opción de reducir movimiento).
- **Versión de consola** (`menu_restaurante.py`):
  - Gestión completa de pedidos desde la terminal.

## Estructura del proyecto

```text
.
├── app.py                 # Servidor HTTP local y API
├── db.py                  # Guardado de pedidos en SQLite
├── menu_restaurante.py    # Catálogo de platillos y aplicación CLI
└── static/
    ├── index.html         # Menú y carrito
    ├── cocina.html        # Pantalla de cocina
    ├── styles.css         # Estilos (tema sakura)
    ├── app.js             # Lógica del menú y carrito
    ├── cocina.js          # Lógica de la pantalla de cocina
    └── sakura.js          # Ramas, flores y pétalos de sakura
```

## API

| Método | Ruta                         | Descripción                                   |
| ------ | ---------------------------- | --------------------------------------------- |
| GET    | `/api/menu`                  | Catálogo de platillos                         |
| POST   | `/api/pedido`                | Crea un pedido y devuelve el ticket           |
| GET    | `/api/pedidos`               | Pedidos aún no entregados                     |
| POST   | `/api/pedidos/<id>/estado`   | Cambia el estado (`{"estado": "listo"}`)      |
| GET    | `/api/resumen`               | Resumen de ventas del día                     |

## Requisitos

- Python 3.10 o superior (solo biblioteca estándar, no requiere instalar paquetes).

## Cómo ejecutar

### Versión web

```bash
python3 app.py      # en Windows: python app.py
```

Luego abre en tu navegador:

- Menú: [http://localhost:8000](http://localhost:8000)
- Cocina: [http://localhost:8000/cocina](http://localhost:8000/cocina)

### Versión en consola (CLI)

```bash
python3 menu_restaurante.py
```
