"""Gera assets/print.png e assets/demo.gif do ARA 892 com PIL (offline).

Cena: muro de concreto com a peça MURO VIVO colorida e latas no chão.
O GIF mostra as letras sendo pintadas uma a uma, com respingos de spray.
"""
import os
import random
from PIL import Image, ImageDraw, ImageFont

RAIZ = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
FONTE = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
MONO = "/usr/share/fonts/truetype/dejavu/DejaVuSansMono.ttf"
CORES = [(18, 181, 165), (229, 56, 136), (255, 198, 26), (46, 127, 217)]
PALAVRA = "MURO VIVO"


def fonte(tam, mono=False):
    return ImageFont.truetype(MONO if mono else FONTE, tam)


def cena(W, H, letras_visiveis, respingos=0):
    img = Image.new("RGB", (W, H), (185, 180, 168))
    d = ImageDraw.Draw(img)
    bh = H // 12
    for y in range(0, H, bh):
        d.line([(0, y), (W, y)], fill=(150, 144, 130), width=2)
        desloc = 60 if (y // bh) % 2 else 0
        for x in range(desloc, W, 120):
            d.line([(x, y), (x, y + bh)], fill=(158, 152, 138), width=2)
    chao = int(H * 0.82)
    d.rectangle([0, chao, W, H], fill=(143, 138, 126))
    d.rectangle([0, chao, W, chao + 6], fill=(111, 106, 95))
    # letras da peça
    tam = int(W / len(PALAVRA) * 1.35)
    f = fonte(tam)
    passo = (W - 80) / len(PALAVRA)
    rng = random.Random(892)
    for i, ch in enumerate(PALAVRA[:letras_visiveis]):
        if ch == " ":
            continue
        x = 40 + passo * i
        y = H * 0.30 + (8 if i % 2 else -6)
        cor = CORES[i % len(CORES)]
        d.text((x + 6, y + 7), ch, font=f, fill=(28, 28, 34))
        d.text((x, y), ch, font=f, fill=cor, stroke_width=4, stroke_fill=(28, 28, 34))
        d.rectangle([x + passo * 0.42, y + tam * 0.98,
                     x + passo * 0.42 + 6, y + tam * 0.98 + 18 + (i * 13) % 34], fill=cor)
    # respingos de spray ao redor da última letra
    if respingos and letras_visiveis:
        i = letras_visiveis - 1
        cx, cy = 40 + passo * i + passo / 2, H * 0.30 + tam / 2
        for _ in range(respingos):
            a, r = rng.uniform(0, 6.28), rng.uniform(10, tam * 0.75)
            px, py = cx + r * 0.9 * rng.uniform(-1, 1), cy + r * rng.uniform(-1, 1)
            d.ellipse([px, py, px + 4, py + 4], fill=CORES[i % len(CORES)])
    # latas no chão
    for i, cor in enumerate(CORES + [(244, 241, 232)]):
        x = 60 + i * 64
        d.rectangle([x, chao - 14, x + 38, chao], fill=(43, 43, 51))
        d.rectangle([x, chao, x + 38, chao + 58], fill=cor, outline=(28, 28, 34), width=3)
        d.rectangle([x + 7, chao + 20, x + 31, chao + 40], fill=(244, 241, 232))
        d.text((x + 10, chao + 24), "ARA", font=fonte(11), fill=(28, 28, 34))
    d.rectangle([W - 330, 18, W - 18, 58], fill=(244, 241, 232), outline=(28, 28, 34), width=2)
    d.text((W - 318, 27), "ARA 892 · MURO VIVO", font=fonte(19, mono=True), fill=(38, 36, 31))
    return img


def main():
    os.makedirs(os.path.join(RAIZ, "assets"), exist_ok=True)
    cena(1280, 720, len(PALAVRA)).save(os.path.join(RAIZ, "assets", "print.png"))
    quadros = []
    for n in range(1, len(PALAVRA) + 1):
        quadros.append(cena(640, 360, n, respingos=90))
    quadros += [cena(640, 360, len(PALAVRA))] * 4
    quadros[0].save(os.path.join(RAIZ, "assets", "demo.gif"), save_all=True,
                    append_images=quadros[1:], duration=260, loop=0)
    print("assets gerados: print.png, demo.gif")


if __name__ == "__main__":
    main()
