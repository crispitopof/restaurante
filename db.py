"""Persistencia de pedidos en SQLite (solo biblioteca estándar)."""

from __future__ import annotations

import sqlite3
from contextlib import contextmanager
from datetime import datetime
from pathlib import Path
from typing import Iterator

from menu_restaurante import IVA

DB_PATH = Path(__file__).resolve().parent / "pedidos.db"
FOLIO_BASE = 100
ESTADOS = ("pendiente", "preparando", "listo", "entregado")

_ESQUEMA = """
CREATE TABLE IF NOT EXISTS pedidos (
    id          INTEGER PRIMARY KEY AUTOINCREMENT,
    creado      TEXT NOT NULL,
    actualizado TEXT NOT NULL,
    cliente     TEXT NOT NULL,
    mesa        TEXT NOT NULL,
    subtotal    REAL NOT NULL,
    iva         REAL NOT NULL,
    propina_pct REAL NOT NULL,
    propina     REAL NOT NULL,
    total       REAL NOT NULL,
    estado      TEXT NOT NULL DEFAULT 'pendiente'
);
CREATE TABLE IF NOT EXISTS pedido_items (
    pedido_id       INTEGER NOT NULL REFERENCES pedidos(id) ON DELETE CASCADE,
    codigo          TEXT NOT NULL,
    nombre          TEXT NOT NULL,
    cantidad        INTEGER NOT NULL,
    precio_unitario REAL NOT NULL,
    importe         REAL NOT NULL
);
CREATE INDEX IF NOT EXISTS idx_pedidos_estado ON pedidos(estado);
CREATE INDEX IF NOT EXISTS idx_pedidos_creado ON pedidos(creado);
CREATE INDEX IF NOT EXISTS idx_items_pedido ON pedido_items(pedido_id);
"""


@contextmanager
def _conexion() -> Iterator[sqlite3.Connection]:
    """Abre una conexión por operación (el servidor atiende en varios hilos)."""
    conn = sqlite3.connect(DB_PATH, timeout=5)
    conn.row_factory = sqlite3.Row
    try:
        with conn:  # commit al salir, rollback si hay excepción
            yield conn
    finally:
        conn.close()


def _ahora() -> str:
    return datetime.now().isoformat(timespec="seconds")


def folio(pedido_id: int) -> str:
    return f"LBM-{FOLIO_BASE + pedido_id:04d}"


def inicializar() -> None:
    with _conexion() as conn:
        conn.executescript(_ESQUEMA)


def _items(conn: sqlite3.Connection, where: str, params: tuple = ()) -> dict[int, list[dict]]:
    filas = conn.execute(
        f"SELECT * FROM pedido_items WHERE {where} ORDER BY rowid", params
    ).fetchall()
    agrupados: dict[int, list[dict]] = {}
    for f in filas:
        agrupados.setdefault(f["pedido_id"], []).append(
            {
                "codigo": f["codigo"],
                "nombre": f["nombre"],
                "cantidad": f["cantidad"],
                "precio_unitario": f["precio_unitario"],
                "importe": f["importe"],
            }
        )
    return agrupados


def _serializar(fila: sqlite3.Row, items: list[dict]) -> dict:
    return {
        "id": fila["id"],
        "folio": folio(fila["id"]),
        "creado": fila["creado"],
        "actualizado": fila["actualizado"],
        "fecha": datetime.fromisoformat(fila["creado"]).strftime("%d/%m/%Y %H:%M"),
        "cliente": fila["cliente"],
        "mesa": fila["mesa"],
        "estado": fila["estado"],
        "items": items,
        "subtotal": fila["subtotal"],
        "iva_pct": int(IVA * 100),
        "iva": fila["iva"],
        "propina_pct": fila["propina_pct"],
        "propina": fila["propina"],
        "total": fila["total"],
    }


def obtener_pedido(pedido_id: int) -> dict | None:
    with _conexion() as conn:
        fila = conn.execute("SELECT * FROM pedidos WHERE id = ?", (pedido_id,)).fetchone()
        if fila is None:
            return None
        items = _items(conn, "pedido_id = ?", (pedido_id,))
    return _serializar(fila, items.get(pedido_id, []))


def guardar_pedido(
    *,
    cliente: str,
    mesa: str,
    items: list[dict],
    subtotal: float,
    iva: float,
    propina_pct: float,
    propina: float,
    total: float,
) -> dict:
    ahora = _ahora()
    with _conexion() as conn:
        cur = conn.execute(
            """INSERT INTO pedidos
               (creado, actualizado, cliente, mesa, subtotal, iva, propina_pct, propina, total, estado)
               VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, 'pendiente')""",
            (ahora, ahora, cliente, mesa, subtotal, iva, propina_pct, propina, total),
        )
        pedido_id = cur.lastrowid
        conn.executemany(
            """INSERT INTO pedido_items
               (pedido_id, codigo, nombre, cantidad, precio_unitario, importe)
               VALUES (?, ?, ?, ?, ?, ?)""",
            [
                (pedido_id, i["codigo"], i["nombre"], i["cantidad"], i["precio_unitario"], i["importe"])
                for i in items
            ],
        )
    pedido = obtener_pedido(pedido_id)
    assert pedido is not None
    return pedido


def listar_pedidos_activos() -> list[dict]:
    """Pedidos que la cocina todavía no entrega, del más antiguo al más nuevo."""
    with _conexion() as conn:
        filas = conn.execute(
            "SELECT * FROM pedidos WHERE estado != 'entregado' ORDER BY id"
        ).fetchall()
        items = _items(
            conn, "pedido_id IN (SELECT id FROM pedidos WHERE estado != 'entregado')"
        )
    return [_serializar(f, items.get(f["id"], [])) for f in filas]


def cambiar_estado(pedido_id: int, estado: str) -> dict | None:
    if estado not in ESTADOS:
        raise ValueError(f"Estado no válido: {estado}")
    with _conexion() as conn:
        cur = conn.execute(
            "UPDATE pedidos SET estado = ?, actualizado = ? WHERE id = ?",
            (estado, _ahora(), pedido_id),
        )
        if cur.rowcount == 0:
            return None
    return obtener_pedido(pedido_id)


def resumen_del_dia() -> dict:
    inicio = datetime.now().replace(hour=0, minute=0, second=0, microsecond=0)
    desde = inicio.isoformat(timespec="seconds")
    with _conexion() as conn:
        totales = conn.execute(
            """SELECT COUNT(*) AS pedidos,
                      COALESCE(SUM(total), 0)   AS vendido,
                      COALESCE(SUM(propina), 0) AS propinas
               FROM pedidos WHERE creado >= ?""",
            (desde,),
        ).fetchone()
        top = conn.execute(
            """SELECT i.nombre, SUM(i.cantidad) AS cantidad
               FROM pedido_items i JOIN pedidos p ON p.id = i.pedido_id
               WHERE p.creado >= ?
               GROUP BY i.codigo, i.nombre
               ORDER BY cantidad DESC, i.nombre
               LIMIT 3""",
            (desde,),
        ).fetchall()

    pedidos = totales["pedidos"]
    vendido = round(totales["vendido"], 2)
    return {
        "fecha": inicio.strftime("%d/%m/%Y"),
        "pedidos": pedidos,
        "vendido": vendido,
        "propinas": round(totales["propinas"], 2),
        "ticket_promedio": round(vendido / pedidos, 2) if pedidos else 0.0,
        "top_platillos": [{"nombre": t["nombre"], "cantidad": t["cantidad"]} for t in top],
    }
