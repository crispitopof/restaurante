"""Servidor web local para el menú interactivo del restaurante 'La Buena Mesa'."""

from __future__ import annotations

import json
import mimetypes
from datetime import datetime
from http import HTTPStatus
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import urlparse

from menu_restaurante import CATEGORIAS, IVA, MENU, PLATILLOS_POR_CODIGO

BASE_DIR = Path(__file__).resolve().parent
STATIC_DIR = BASE_DIR / "static"
HOST = "127.0.0.1"
PORT = 8000

_contador_ordenes = 100


class RestauranteHandler(BaseHTTPRequestHandler):
    def _send_json(self, payload: dict, status: HTTPStatus = HTTPStatus.OK) -> None:
        body = json.dumps(payload, ensure_ascii=False).encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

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

    def do_GET(self) -> None:
        parsed = urlparse(self.path)
        path = parsed.path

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

        if path in ("/", "/index.html"):
            self._serve_file("index.html")
            return

        if path.startswith("/static/"):
            self._serve_file(path.removeprefix("/static/"))
            return

        self._serve_file(path.lstrip("/"))

    def do_POST(self) -> None:
        global _contador_ordenes
        parsed = urlparse(self.path)
        if parsed.path != "/api/pedido":
            self._send_json({"error": "Ruta no encontrada"}, HTTPStatus.NOT_FOUND)
            return

        try:
            length = int(self.headers.get("Content-Length", "0"))
            raw = self.rfile.read(length)
            data = json.loads(raw.decode("utf-8"))
        except (ValueError, json.JSONDecodeError):
            self._send_json({"error": "JSON inválido"}, HTTPStatus.BAD_REQUEST)
            return

        items_req = data.get("items", [])
        if not isinstance(items_req, list) or not items_req:
            self._send_json({"error": "El pedido está vacío"}, HTTPStatus.BAD_REQUEST)
            return

        try:
            propina_pct = max(0.0, float(data.get("propina_pct", 0)))
        except (TypeError, ValueError):
            propina_pct = 0.0

        cliente = str(data.get("cliente", "")).strip() or "Invitado"
        mesa = str(data.get("mesa", "")).strip() or "Mostrador"

        detalle = []
        subtotal = 0.0
        for entry in items_req:
            codigo = str(entry.get("codigo", "")).upper()
            try:
                cantidad = int(entry.get("cantidad", 0))
            except (TypeError, ValueError):
                continue

            if codigo not in PLATILLOS_POR_CODIGO or cantidad <= 0:
                continue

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

        if not detalle:
            self._send_json({"error": "No se encontraron platillos válidos"}, HTTPStatus.BAD_REQUEST)
            return

        subtotal = round(subtotal, 2)
        impuesto = round(subtotal * IVA, 2)
        propina = round(subtotal * (propina_pct / 100.0), 2)
        total = round(subtotal + impuesto + propina, 2)

        _contador_ordenes += 1
        ticket = {
            "folio": f"LBM-{_contador_ordenes:04d}",
            "fecha": datetime.now().strftime("%d/%m/%Y %H:%M"),
            "cliente": cliente,
            "mesa": mesa,
            "items": detalle,
            "subtotal": subtotal,
            "iva_pct": int(IVA * 100),
            "iva": impuesto,
            "propina_pct": propina_pct,
            "propina": propina,
            "total": total,
        }
        self._send_json(ticket, HTTPStatus.CREATED)


def run_server(host: str = HOST, port: int = PORT) -> None:
    server = ThreadingHTTPServer((host, port), RestauranteHandler)
    print(f"Servidor del restaurante activo en http://localhost:{port}", flush=True)
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        print("\nServidor detenido.")
    finally:
        server.server_close()


if __name__ == "__main__":
    run_server()
