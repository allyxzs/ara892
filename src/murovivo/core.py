"""Núcleo do ARA 892 — Graffiti & Muralismo.

Planeja uma peça de muro com conceito e permissão: sketch SVG das letras,
paleta de sprays, orçamento de latas por área e checklist de permissão.
Tudo local, só biblioteca padrão, demo determinística offline.
"""
import math
from xml.sax.saxutils import escape

PORTA = 8920
DATA_REFERENCIA = "2026-12-16"

# Catálogo fictício mas plausível de latas de 400 ml: cobertura útil em m²
# por lata (uma demão sobre concreto selado) e preço de referência em R$.
SPRAYS = {
    "preto fosco":    {"hex": "#1c1c22", "cobertura_m2": 2.6, "preco": 38.0, "uso": "contorno"},
    "branco neve":    {"hex": "#f4f1e8", "cobertura_m2": 2.2, "preco": 38.0, "uso": "luz e brilho"},
    "amarelo sol":    {"hex": "#ffc61a", "cobertura_m2": 1.9, "preco": 42.0, "uso": "preenchimento"},
    "magenta choque": {"hex": "#e53888", "cobertura_m2": 2.0, "preco": 44.0, "uso": "preenchimento"},
    "turquesa rio":   {"hex": "#12b5a5", "cobertura_m2": 2.1, "preco": 42.0, "uso": "preenchimento"},
    "azul céu":       {"hex": "#2e7fd9", "cobertura_m2": 2.1, "preco": 40.0, "uso": "preenchimento"},
    "laranja tijolo": {"hex": "#e86a2a", "cobertura_m2": 2.0, "preco": 40.0, "uso": "preenchimento"},
    "verde mata":     {"hex": "#2f9e44", "cobertura_m2": 2.0, "preco": 40.0, "uso": "preenchimento"},
    "roxo uva":       {"hex": "#7b3fa0", "cobertura_m2": 2.0, "preco": 44.0, "uso": "sombra"},
    "cinza concreto": {"hex": "#9a9a94", "cobertura_m2": 2.8, "preco": 34.0, "uso": "fundo"},
}
PRECO_PRIMER = 46.0        # lata de primer/fundo selador
COBERTURA_PRIMER = 3.2     # m² por lata de primer
FRACAO_PECA = 0.65         # a peça ocupa ~65% da área do muro
FRACAO_CONTORNO = 0.12     # contorno/luz são traço, não área cheia

CHECKLIST = [
    ("autorizacao_proprietario", "Autorização escrita do proprietário do muro", 3),
    ("conceito_aprovado", "Conceito/sketch aprovado por quem cede o muro", 2),
    ("sem_patrimonio", "Muro não é patrimônio tombado nem fachada protegida", 3),
    ("vizinhanca_avisada", "Vizinhança e comércio do entorno avisados", 1),
    ("horario_combinado", "Horário de pintura combinado (ruído e calçada livre)", 1),
    ("epi_e_andaime", "EPI, escada/andaime e isolamento da calçada previstos", 2),
    ("residuo_previsto", "Destino das latas vazias e sobras combinado", 1),
    ("registro_fotografico", "Registro fotográfico antes/depois combinado", 1),
]


def _num(v, nome, minimo=0.0):
    try:
        v = float(v)
    except (TypeError, ValueError):
        raise ValueError(f"{nome} precisa ser número") from None
    if not math.isfinite(v) or v <= minimo:
        raise ValueError(f"{nome} precisa ser maior que {minimo}")
    return v


def paleta(nomes):
    """Resolve nomes de cores do catálogo; erro claro se alguma não existir."""
    if not nomes:
        raise ValueError("escolha ao menos uma cor da paleta")
    saida = []
    for n in nomes:
        chave = str(n).strip().lower()
        if chave not in SPRAYS:
            raise ValueError(f"cor fora do catálogo: {n!r} (opções: {', '.join(SPRAYS)})")
        saida.append({"nome": chave, **SPRAYS[chave]})
    return saida


def orcamento(largura_m, altura_m, nomes_cores, demoes=2):
    """Latas e custo por área: primer no muro todo, preenchimento na peça.

    Cores de preenchimento dividem a área da peça; contorno/luz/fundo entram
    como traço (fração pequena). Sempre arredonda lata para cima e soma uma
    lata reserva de contorno — ficar sem preto no meio da peça é clássico.
    """
    largura = _num(largura_m, "largura_m")
    altura = _num(altura_m, "altura_m")
    demoes = int(demoes)
    if demoes < 1 or demoes > 4:
        raise ValueError("demões entre 1 e 4")
    cores = paleta(nomes_cores)
    area_muro = largura * altura
    area_peca = area_muro * FRACAO_PECA
    preenchimento = [c for c in cores if c["uso"] == "preenchimento"] or cores
    itens = []
    latas_primer = math.ceil(area_muro / COBERTURA_PRIMER - 1e-9)
    itens.append({"item": "primer selador", "hex": "#d8d4c8", "area_m2": round(area_muro, 2),
                  "latas": latas_primer, "preco_un": PRECO_PRIMER,
                  "subtotal": round(latas_primer * PRECO_PRIMER, 2)})
    for c in cores:
        if c in preenchimento and c["uso"] == "preenchimento":
            area = area_peca / len(preenchimento) * demoes
        elif c["uso"] == "fundo":
            area = area_muro * 0.35
        else:  # contorno, luz, sombra: traço
            area = area_peca * FRACAO_CONTORNO * demoes
        latas = max(1, math.ceil(area / c["cobertura_m2"] - 1e-9))
        if c["uso"] == "contorno":
            latas += 1  # reserva
        itens.append({"item": f"spray {c['nome']}", "hex": c["hex"], "uso": c["uso"],
                      "area_m2": round(area, 2), "latas": latas, "preco_un": c["preco"],
                      "subtotal": round(latas * c["preco"], 2)})
    return {
        "largura_m": largura, "altura_m": altura,
        "area_muro_m2": round(area_muro, 2), "area_peca_m2": round(area_peca, 2),
        "demoes": demoes, "itens": itens,
        "total_latas": sum(i["latas"] for i in itens),
        "custo_total": round(sum(i["subtotal"] for i in itens), 2),
    }


def checklist_permissao(respostas):
    """Pontua a prontidão legal/prática do muro a partir das respostas sim/não."""
    respostas = respostas or {}
    total = sum(p for _, _, p in CHECKLIST)
    feitos, faltantes = [], []
    pontos = 0
    for chave, rotulo, peso in CHECKLIST:
        if respostas.get(chave):
            feitos.append(rotulo); pontos += peso
        else:
            faltantes.append({"item": rotulo, "peso": peso,
                              "critico": peso >= 3})
    pct = round(100 * pontos / total)
    criticos = [f["item"] for f in faltantes if f["critico"]]
    if criticos:
        veredito = "não pinte ainda: falta item crítico de permissão"
    elif pct >= 80:
        veredito = "muro liberado para pintar"
    elif pct >= 50:
        veredito = "quase lá: feche os itens restantes antes da data"
    else:
        veredito = "cedo demais: resolva a permissão antes de comprar tinta"
    return {"prontidao_pct": pct, "feitos": feitos, "faltantes": faltantes,
            "criticos_faltando": criticos, "veredito": veredito}


def sketch_svg(palavra, nomes_cores, largura_m=10.0, altura_m=3.0):
    """Sketch da peça em SVG: letras blocadas sobre concreto, com escala."""
    palavra = (str(palavra).strip() or "MURO")[:18].upper()
    cores = paleta(nomes_cores)
    hexes = [c["hex"] for c in cores if c["uso"] == "preenchimento"] or [c["hex"] for c in cores]
    contorno = next((c["hex"] for c in cores if c["uso"] == "contorno"), "#1c1c22")
    luz = next((c["hex"] for c in cores if c["uso"] == "luz e brilho"), "#f4f1e8")
    W, H = 960, 540
    tijolos = []
    for y in range(0, H, 45):
        tijolos.append(f'<line x1="0" y1="{y}" x2="{W}" y2="{y}" stroke="#00000022" stroke-width="2"/>')
        desloc = 60 if (y // 45) % 2 else 0
        for x in range(desloc, W, 120):
            tijolos.append(f'<line x1="{x}" y1="{y}" x2="{x}" y2="{y+45}" stroke="#00000018" stroke-width="2"/>')
    # letras uma a uma, cada uma numa cor da paleta, leve rotação alternada
    n = len(palavra)
    fonte = min(190, int(840 / max(n, 1) * 1.55))
    passo = 840 / max(n, 1)
    letras, escorridos = [], []
    for i, ch in enumerate(palavra):
        if ch == " ":
            continue
        x = 60 + passo * i + passo / 2
        rot = (-4, 3, -2, 4)[i % 4]
        cor = hexes[i % len(hexes)]
        letras.append(
            f'<g transform="rotate({rot} {x:.0f} 300)">'
            f'<text x="{x+7:.0f}" y="377" font-family="Arial Black,Arial" font-size="{fonte}" '
            f'font-weight="900" text-anchor="middle" fill="{contorno}">{escape(ch)}</text>'
            f'<text x="{x:.0f}" y="370" font-family="Arial Black,Arial" font-size="{fonte}" '
            f'font-weight="900" text-anchor="middle" fill="{cor}" stroke="{contorno}" '
            f'stroke-width="5">{escape(ch)}</text>'
            f'<text x="{x-fonte*0.16:.0f}" y="{370-fonte*0.42:.0f}" font-family="Arial" '
            f'font-size="{fonte//4}" fill="{luz}" opacity="0.85">✦</text></g>')
        escorridos.append(
            f'<rect x="{x-3:.0f}" y="378" width="6" height="{26 + (i * 13) % 40}" rx="3" '
            f'fill="{cor}" opacity="0.75"/>')
    latas = "".join(
        f'<g><rect x="{70+i*64}" y="468" width="34" height="56" rx="5" fill="{c["hex"]}" '
        f'stroke="#1c1c22" stroke-width="2"/><rect x="{70+i*64}" y="456" width="34" height="14" '
        f'rx="4" fill="#2b2b33"/><rect x="{76+i*64}" y="486" width="22" height="18" fill="#f4f1e8"/></g>'
        for i, c in enumerate(cores[:8]))
    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}">'
        f'<rect width="{W}" height="{H}" fill="#b9b4a8"/>{"".join(tijolos)}'
        f'<rect y="440" width="{W}" height="100" fill="#8f8a7e"/>'
        f'<rect y="440" width="{W}" height="8" fill="#6f6a5f"/>'
        f'{"".join(escorridos)}{"".join(letras)}{latas}'
        f'<text x="930" y="34" font-family="monospace" font-size="19" text-anchor="end" '
        f'fill="#33302a">muro {largura_m:g} × {altura_m:g} m · sketch ARA 892</text></svg>')


def plano(dados):
    """Plano completo do mural a partir de um dict (JSON da CLI/API)."""
    dados = dados or {}
    palavra = str(dados.get("palavra", "MURO VIVO")).strip() or "MURO VIVO"
    cores = dados.get("cores") or ["turquesa rio", "magenta choque", "amarelo sol",
                                   "preto fosco", "branco neve"]
    orc = orcamento(dados.get("largura_m", 10), dados.get("altura_m", 3),
                    cores, dados.get("demoes", 2))
    chk = checklist_permissao(dados.get("permissao"))
    # sessões de ~3h: primer 1 dia antes; pintura ~6 m² de peça por sessão
    sessoes = max(1, math.ceil(orc["area_peca_m2"] / 6))
    return {
        "agente": "ara892", "palavra": palavra.upper(),
        "conceito": str(dados.get("conceito", "letras blocadas com brilho e escorrido")),
        "orcamento": orc, "permissao": chk,
        "cronograma": {"dia_1": "limpeza, reparo e primer selador",
                       "sessoes_pintura_3h": sessoes,
                       "dia_final": "contorno, luz, assinatura e foto do depois"},
        "sketch_svg": sketch_svg(palavra, cores, orc["largura_m"], orc["altura_m"]),
    }


def demo_dados():
    return {
        "palavra": "MURO VIVO", "largura_m": 12, "altura_m": 3.2, "demoes": 2,
        "conceito": "letras blocadas turquesa/magenta/amarelo sobre concreto aparente",
        "cores": ["turquesa rio", "magenta choque", "amarelo sol", "preto fosco", "branco neve"],
        "permissao": {c: True for c, _, _ in CHECKLIST if c != "registro_fotografico"},
    }


def texto_plano(p):
    o, c = p["orcamento"], p["permissao"]
    linhas = [
        f"ARA 892 Graffiti & Muralismo — peça “{p['palavra']}” ({DATA_REFERENCIA})",
        f"conceito: {p['conceito']}",
        f"muro {o['largura_m']:g} × {o['altura_m']:g} m = {o['area_muro_m2']:.2f} m² · "
        f"peça ≈ {o['area_peca_m2']:.2f} m² · {o['demoes']} demões",
        "orçamento de latas:",
    ]
    for i in o["itens"]:
        linhas.append(f"  {i['item']:<24} {i['latas']:>2} lata(s)  R$ {i['subtotal']:>7.2f}")
    linhas += [
        f"  total: {o['total_latas']} latas · R$ {o['custo_total']:.2f}",
        f"permissão: {c['prontidao_pct']}% pronta — {c['veredito']}",
    ]
    for f in c["faltantes"]:
        linhas.append(f"  falta: {f['item']}")
    linhas.append(f"cronograma: primer + {p['cronograma']['sessoes_pintura_3h']} sessão(ões) "
                  f"de pintura de ~3h + contorno/luz")
    return "\n".join(linhas)


def grafico_svg():
    """Gráfico determinístico: latas por item no orçamento da demo."""
    o = plano(demo_dados())["orcamento"]
    itens = o["itens"]
    W, H, base = 880, 460, 380
    maxv = max(i["latas"] for i in itens)
    passo = 760 / len(itens)
    barras = []
    for i, it in enumerate(itens):
        h = int(280 * it["latas"] / maxv)
        x = 70 + i * passo
        barras.append(
            f'<rect x="{x:.0f}" y="{base-h}" width="{passo-18:.0f}" height="{h}" rx="4" '
            f'fill="{it["hex"]}" stroke="#1c1c22" stroke-width="2"/>'
            f'<text x="{x+(passo-18)/2:.0f}" y="{base-h-10}" font-family="monospace" '
            f'font-size="20" text-anchor="middle" fill="#26241f">{it["latas"]}</text>'
            f'<text x="{x+(passo-18)/2:.0f}" y="{base+24}" font-family="monospace" font-size="13" '
            f'text-anchor="middle" fill="#26241f">{escape(it["item"].replace("spray ", ""))}</text>')
    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}">'
        f'<rect width="{W}" height="{H}" fill="#efe9dc"/>'
        f'<text x="40" y="48" font-family="Arial" font-size="26" font-weight="bold" '
        f'fill="#26241f">ARA 892 · latas por item (demo MURO VIVO, 12 × 3,2 m)</text>'
        f'<line x1="50" y1="{base}" x2="840" y2="{base}" stroke="#26241f" stroke-width="3"/>'
        f'{"".join(barras)}'
        f'<text x="40" y="436" font-family="monospace" font-size="15" fill="#55503f">'
        f'total {o["total_latas"]} latas · R$ {o["custo_total"]:.2f} · gerado pelo próprio código</text></svg>\n')
