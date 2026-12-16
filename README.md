<p align="center"><img src="assets/demo.gif" alt="ARA 892 pintando a peça MURO VIVO letra a letra" width="720"></p>

<p align="center"><img src="assets/logo.svg" alt="Logo do ARA 892" width="120"></p>

# ARA 892 — Graffiti & Muralismo

**Muro com conceito, permissão e lata contada — antes de abrir a primeira lata.**

Agente local e privado da família ARA (Criação & Mídia) que planeja uma peça
de graffiti/muralismo de ponta a ponta: sketch SVG das letras sobre o concreto,
paleta de sprays, orçamento de latas calculado pela área do muro e checklist
de permissão para pintar sem dor de cabeça. Roda só na sua máquina, em
`127.0.0.1:8920`, sem nuvem, sem conta, sem telemetria — só Python padrão.

## O que ele faz

- **Sketch da peça em SVG** — letras blocadas nas cores da paleta, com contorno,
  brilho, escorrido, latas no chão e a escala do muro anotada.
- **Paleta de sprays** — catálogo de 10 cores com cobertura (m²/lata) e preço
  de referência, separadas por uso: preenchimento, contorno, luz, sombra, fundo.
- **Orçamento de latas por área** — primer no muro todo, preenchimento dividido
  entre as cores, contorno/luz como traço e uma lata reserva de preto.
- **Checklist de permissão** — autorização do proprietário, patrimônio tombado,
  vizinhança, EPI/andaime, resíduo e registro; itens críticos bloqueiam o veredito.
- **Cronograma** — dia de primer, sessões de pintura de ~3h e dia de contorno/luz.

## Demo (saída real, determinística e offline)

```text
ARA 892 Graffiti & Muralismo — peça “MURO VIVO” (2026-12-16)
conceito: letras blocadas turquesa/magenta/amarelo sobre concreto aparente
muro 12 × 3.2 m = 38.40 m² · peça ≈ 24.96 m² · 2 demões
orçamento de latas:
  primer selador           12 lata(s)  R$  552.00
  spray turquesa rio        8 lata(s)  R$  336.00
  spray magenta choque      9 lata(s)  R$  396.00
  spray amarelo sol         9 lata(s)  R$  378.00
  spray preto fosco         4 lata(s)  R$  152.00
  spray branco neve         3 lata(s)  R$  114.00
  total: 45 latas · R$ 1928.00
permissão: 93% pronta — muro liberado para pintar
  falta: Registro fotográfico antes/depois combinado
cronograma: primer + 5 sessão(ões) de pintura de ~3h + contorno/luz
```

## A página: o próprio muro

![Print da interface: muro de concreto com a peça MURO VIVO e latas no chão](assets/print.png)

A interface é o muro: concreto com fiadas de tijolo, a peça em letras blocadas
com sombra dura, latas enfileiradas no chão e a folha de planejamento colada
por cima. Nada de painel genérico.

## Gráfico gerado pelo próprio código

![Gráfico de latas por item da demo](assets/grafico.svg)

## Como rodar

Requer Python 3.10+ (só biblioteca padrão, zero dependências).

```bash
./bin/ara892 demo                      # plano de demonstração
./bin/ara892 plano exemplo/muro.json   # plano a partir do seu JSON
./bin/ara892 sketch sketch.svg         # sketch SVG das letras
./bin/ara892 grafico assets/grafico.svg
./bin/ara892 serve                     # http://127.0.0.1:8920
make test                              # testes
make check                             # testes + demo + gráfico byte a byte
```

O JSON do muro aceita `palavra`, `conceito`, `largura_m`, `altura_m`, `demoes`,
`cores` (nomes do catálogo) e `permissao` (mapa de itens sim/não) — veja
[`exemplo/muro.json`](exemplo/muro.json).

## API local

| Rota | O que devolve |
|---|---|
| `GET /api/health` | `{"ok": true, "agente": "ara892", "porta": 8920, ...}` |
| `GET /api/demo` | plano da demo em JSON, com texto e sketch SVG |
| `POST /api/plano` | plano completo a partir do JSON do muro |

## Testes

```bash
python3 -m unittest discover -s tests -v
```

Cobrem orçamento (áreas, primer, reserva de contorno, totais), checklist
(bloqueio por item crítico), sketch, determinismo da demo/gráfico e o servidor
(health, demo, POST e página).

## Privacidade

Tudo roda em `127.0.0.1`, sem rede externa, sem CDN e sem telemetria. Os dados
do seu muro nunca saem da máquina. Preços e coberturas são referências para
planejar — confira na loja antes de comprar; e pinte só com permissão: o
checklist ajuda a organizar, mas quem autoriza é o proprietário do muro e as
regras da sua cidade.

## Licença

MIT © 2026 allyxzs — veja [LICENSE](LICENSE).
