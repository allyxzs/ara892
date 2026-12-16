"""CLI do ARA 892: demo, plano, sketch, grafico, serve, --version."""
import json
import sys
from . import __version__
from .core import plano, demo_dados, texto_plano, grafico_svg, sketch_svg
from .server import serve

USO = """ARA 892 Graffiti & Muralismo
uso:
  ara892 demo                     plano de demonstração (determinístico, offline)
  ara892 plano exemplo/muro.json  plano a partir de um JSON
  ara892 sketch [saida.svg]       sketch SVG das letras da demo
  ara892 grafico [saida.svg]      gráfico de latas da demo
  ara892 serve                    página local em 127.0.0.1:8920
  ara892 --version"""


def main(argv=None):
    argv = list(sys.argv[1:] if argv is None else argv)
    if not argv or argv[0] in ("-h", "--help", "ajuda"):
        print(USO); return 0
    cmd, resto = argv[0], argv[1:]
    try:
        if cmd == "--version":
            print(f"ara892 {__version__}")
        elif cmd == "demo":
            print(texto_plano(plano(demo_dados())))
        elif cmd == "plano":
            if not resto:
                print("informe o arquivo JSON do muro", file=sys.stderr); return 2
            with open(resto[0], encoding="utf-8") as f:
                print(texto_plano(plano(json.load(f))))
        elif cmd == "sketch":
            d = demo_dados()
            svg = sketch_svg(d["palavra"], d["cores"], d["largura_m"], d["altura_m"])
            if resto:
                open(resto[0], "w", encoding="utf-8").write(svg + "\n")
                print(f"sketch gravado em {resto[0]}")
            else:
                print(svg)
        elif cmd == "grafico":
            destino = resto[0] if resto else "assets/grafico.svg"
            open(destino, "w", encoding="utf-8").write(grafico_svg())
            print(f"gráfico gravado em {destino}")
        elif cmd == "serve":
            serve()
        else:
            print(f"comando desconhecido: {cmd}\n{USO}", file=sys.stderr); return 2
    except (ValueError, OSError) as e:
        print(f"erro: {e}", file=sys.stderr); return 1
    return 0
