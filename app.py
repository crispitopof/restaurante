"""Servidor web local para el menú interactivo del restaurante 'La Buena Mesa'."""

from __future__ import annotations

import json
import math
import mimetypes
import re
import sqlite3
from http import HTTPStatus
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import urlparse

import db
from menu_restaurante import CATEGORIAS, IVA, MENU, PLATILLOS_POR_CODIGO

BASE_DIR = Path(__file__).resolve().parent
STATIC_DIR = BASE_DIR / "static"
HOST = "127.0.0.1"
PORT = 8000

MAX_BODY_BYTES = 64 * 1024
MAX_CANTIDAD = 99
MAX_PROPINA_PCT = 100.0
MAX_TEXTO = 60

PAGINAS = {
    "/": "index.html",
    "/index.html": "index.html",
    "/cocina": "cocina.html",
    "/cocina.html": "cocina.html",
}
RUTA_ESTADO = re.compile(r"/api/pedidos/(\d+)/estado")


def _a_porcentaje(valor: object) -> float:
    try:
        pct = float(valor)  # type: ignore[arg-type]
    except (TypeError, ValueError):
        return 0.0
    if not math.isfinite(pct):
        return 0.0
    return min(max(pct, 0.0), MAX_PROPINA_PCT)


def _texto(valor: object, por_defecto: str) -> str:
    limpio = " ".join(str(valor or "").split())[:MAX_TEXTO]
    return limpio or por_defecto


class RestauranteHandler(BaseHTTPRequestHandler):
    def log_request(self, code: int | str = "-", size: int | str = "-") -> None:
        # La pantalla de cocina consulta la API cada pocos segundos: no llenar la consola.
        if self.command == "GET" and self.path.startswith("/api/"):
            return
        super().log_request(code, size)

    def _send_json(self, payload: dict, status: HTTPStatus = HTTPStatus.OK) -> None:
        body = json.dumps(payload, ensure_ascii=False).encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.send_header("Cache-Control", "no-store")
        self.end_headers()
        self.wfile.write(body)

    def _error(self, mensaje: str, status: HTTPStatus = HTTPStatus.BAD_REQUEST) -> None:
        self._send_json({"error": mensaje}, status)

    def _leer_json(self) -> dict | None:
        """Lee el cuerpo como objeto JSON; si no es válido responde 400 y devuelve None."""
        try:
            length = int(self.headers.get("Content-Length", "0"))
        except ValueError:
            length = -1
        if length <= 0 or length > MAX_BODY_BYTES:
            self._error("Cuerpo de la petición vacío o demasiado grande")
            return None
        try:
            data = json.loads(self.rfile.read(length).decode("utf-8"))
        except (UnicodeDecodeError, json.JSONDecodeError):
            data = None
        if not isinstance(data, dict):
            self._error("JSON inválido")
            return None
        return data

    def _serve_file(self, rel_path: str) -> None:
        target = (STATIC_DIR / rel_path.lstrip("/")).resolve()
        if not target.is_relative_to(STATIC_DIR.resolve()) or not target.is_file():
            self.send_error(HTTPStatus.NOT_FOUND, "Archivo no encontrado")
            return

        content_type, _ = mimetypes.guess_type(str(target))
        if not content_type:
            content_type = "application/octet-stream"
        if content_type.startswith(("text/", "application/javascript")):
            content_type += "; charset=utf-8"

        data = target.read_bytes()
        self.send_response(HTTPStatus.OK)
        self.send_header("Content-Type", content_type)
        self.send_header("Content-Length", str(len(data)))
        self.end_headers()
        self.wfile.write(data)

    # ---------- GET ----------

    def do_GET(self) -> None:
        path = urlparse(self.path).path
        try:
            self._rutear_get(path)
        except sqlite3.Error:
            self._error("Error al leer la base de datos", HTTPStatus.INTERNAL_SERVER_ERROR)

    def _rutear_get(self, path: str) -> None:
        if path == "/api/menu":
            platillos = [
                {
                    "codigo": p.codigo,
                    "nombre": p.nombre,
                    "categoria": p.categoria,
                    "precio": p.precio,
                    "descripcion": p.descripcion,
                }
                for p in MENU
            ]
            self._send_json(
                {
                    "restaurante": "La Buena Mesa",
                    "iva": IVA,
                    "categorias": CATEGORIAS,
                    "platillos": platillos,
                }
            )
            return

        if path == "/api/pedidos":
            self._send_json({"pedidos": db.listar_pedidos_activos()})
            return

        if path == "/api/resumen":
            self._send_json(db.resumen_del_dia())
            return

        if path in PAGINAS:
            self._serve_file(PAGINAS[path])
            return

        if path.startswith("/static/"):
            self._serve_file(path.removeprefix("/static/"))
            return

        self._serve_file(path.lstrip("/"))

    # ---------- POST ----------

    def do_POST(self) -> None:
        path = urlparse(self.path).path
        try:
            if path == "/api/pedido":
                self._crear_pedido()
                return
            coincidencia = RUTA_ESTADO.fullmatch(path)
            if coincidencia:
                self._cambiar_estado(int(coincidencia.group(1)))
                return
            self._error("Ruta no encontrada", HTTPStatus.NOT_FOUND)
        except sqlite3.Error:
            self._error("Error al guardar en la base de datos", HTTPStatus.INTERNAL_SERVER_ERROR)

    def _crear_pedido(self) -> None:
        data = self._leer_json()
        if data is None:
            return

        items_req = data.get("items")
        if not isinstance(items_req, list) or not items_req:
            self._error("El pedido está vacío")
            return

        propina_pct = _a_porcentaje(data.get("propina_pct", 0))
        cliente = _texto(data.get("cliente"), "Invitado")
        mesa = _texto(data.get("mesa"), "Mostrador")

        cantidades: dict[str, int] = {}
        for entry in items_req:
            if not isinstance(entry, dict):
                continue
            codigo = str(entry.get("codigo", "")).upper()
            try:
                cantidad = int(entry.get("cantidad", 0))
            except (TypeError, ValueError, OverflowError):
                continue
            if codigo in PLATILLOS_POR_CODIGO and cantidad > 0:
                cantidades[codigo] = cantidades.get(codigo, 0) + cantidad

        if not cantidades:
            self._error("No se encontraron platillos válidos")
            return
        if any(c > MAX_CANTIDAD for c in cantidades.values()):
            self._error(f"Máximo {MAX_CANTIDAD} unidades por platillo")
            return

        detalle = []
        subtotal = 0.0
        for codigo, cantidad in cantidades.items():
            platillo = PLATILLOS_POR_CODIGO[codigo]
            importe = round(platillo.precio * cantidad, 2)
            subtotal += importe
            detalle.append(
                {
                    "codigo": platillo.codigo,
                    "nombre": platillo.nombre,
                    "cantidad": cantidad,
                    "precio_unitario": platillo.precio,
                    "importe": importe,
                }
            )

        subtotal = round(subtotal, 2)
        impuesto = round(subtotal * IVA, 2)
        propina = round(subtotal * (propina_pct / 100.0), 2)
        total = round(subtotal + impuesto + propina, 2)

        pedido = db.guardar_pedido(
            cliente=cliente,
            mesa=mesa,
            items=detalle,
            subtotal=subtotal,
            iva=impuesto,
            propina_pct=propina_pct,
            propina=propina,
            total=total,
        )
        self._send_json(pedido, HTTPStatus.CREATED)

    def _cambiar_estado(self, pedido_id: int) -> None:
        data = self._leer_json()
        if data is None:
            return
        estado = data.get("estado")
        if estado not in db.ESTADOS:
            self._error("Estado no válido")
            return
        pedido = db.cambiar_estado(pedido_id, estado)
        if pedido is None:
            self._error("Pedido no encontrado", HTTPStatus.NOT_FOUND)
            return
        self._send_json(pedido)


def run_server(host: str = HOST, port: int = PORT) -> None:
    db.inicializar()
    server = ThreadingHTTPServer((host, port), RestauranteHandler)
    print(f"Servidor del restaurante activo en http://localhost:{port}", flush=True)
    print(f"Pantalla de cocina en           http://localhost:{port}/cocina", flush=True)
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        print("\nServidor detenido.")
    finally:
        server.server_close()


if __name__ == "__main__":
    run_server()
