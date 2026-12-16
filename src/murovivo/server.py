"""Servidor local do ARA 892 — só 127.0.0.1, só biblioteca padrão."""
import json
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from . import __version__
from .core import PORTA, plano, demo_dados, texto_plano
from .web import PAGINA


class Handler(BaseHTTPRequestHandler):
    def log_message(self, *a):
        pass

    def _json(self, obj, status=200):
        corpo = json.dumps(obj, ensure_ascii=False).encode()
        self.send_response(status)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(corpo)))
        self.end_headers()
        self.wfile.write(corpo)

    def do_GET(self):
        if self.path == "/api/health":
            self._json({"ok": True, "agente": "ara892", "porta": PORTA, "versao": __version__})
        elif self.path == "/api/demo":
            p = plano(demo_dados())
            self._json({**p, "texto": texto_plano(p)})
        elif self.path in ("/", "/index.html"):
            corpo = PAGINA.encode()
            self.send_response(200)
            self.send_header("Content-Type", "text/html; charset=utf-8")
            self.send_header("Content-Length", str(len(corpo)))
            self.end_headers()
            self.wfile.write(corpo)
        else:
            self._json({"erro": "rota não encontrada"}, 404)

    def do_POST(self):
        if self.path != "/api/plano":
            return self._json({"erro": "rota não encontrada"}, 404)
        try:
            n = int(self.headers.get("Content-Length", 0))
            dados = json.loads(self.rfile.read(n) or b"{}")
            self._json(plano(dados))
        except (ValueError, TypeError) as e:
            self._json({"erro": str(e)}, 400)


def make_server(porta=PORTA):
    return ThreadingHTTPServer(("127.0.0.1", porta), Handler)


def serve(porta=PORTA):
    srv = make_server(porta)
    print(f"ARA 892 Graffiti & Muralismo em http://127.0.0.1:{porta} (Ctrl+C para parar)")
    try:
        srv.serve_forever()
    except KeyboardInterrupt:
        pass
