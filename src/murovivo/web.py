"""Página do ARA 892: o muro de concreto em si, com a peça e as latas no chão."""
from .core import SPRAYS, CHECKLIST

def _cores_options():
    return "".join(
        f'<label class="lata"><input type="checkbox" name="cor" value="{n}"'
        f'{" checked" if n in ("turquesa rio","magenta choque","amarelo sol","preto fosco","branco neve") else ""}>'
        f'<span class="corpo" style="background:{c["hex"]}"></span>{n}</label>'
        for n, c in SPRAYS.items())

def _checklist():
    return "".join(
        f'<label class="item"><input type="checkbox" name="perm" value="{c}"'
        f'{" checked" if c != "registro_fotografico" else ""}> {r}</label>'
        for c, r, _ in CHECKLIST)

PAGINA = """<!DOCTYPE html>
<html lang="pt-BR"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>ARA 892 · Graffiti &amp; Muralismo</title>
<style>
*{box-sizing:border-box}body{margin:0;font-family:Verdana,Geneva,sans-serif;background:#6f6a5f;color:#26241f}
.muro{position:relative;padding:34px 4vw 0;background:
 repeating-linear-gradient(0deg,transparent 0 43px,#0003 43px 45px),
 repeating-linear-gradient(90deg,transparent 0 118px,#0002 118px 120px),
 linear-gradient(#c2bcb0,#a9a294)}
.muro h1{margin:0;font-family:'Arial Black',Arial,sans-serif;font-size:clamp(44px,9vw,118px);
 letter-spacing:2px;transform:rotate(-2deg);color:#12b5a5;
 text-shadow:5px 5px 0 #1c1c22,-3px -3px 0 #e53888,10px 12px 0 #ffc61a}
.muro h1 b{color:#e53888}.slogan{font-family:'Courier New',monospace;font-weight:bold;
 background:#f4f1e8;display:inline-block;padding:4px 10px;transform:rotate(-1deg);
 box-shadow:3px 3px 0 #1c1c22;margin:14px 0 26px}
.chao{background:linear-gradient(#8f8a7e,#767165);padding:0 4vw 40px;border-top:8px solid #5d594f}
.latas-chao{display:flex;gap:14px;margin:-34px 0 22px 6px}
.latao{width:44px;height:72px;border:3px solid #1c1c22;border-radius:6px;position:relative}
.latao:before{content:"";position:absolute;top:-16px;left:-3px;right:-3px;height:14px;
 background:#2b2b33;border-radius:5px 5px 0 0}
.latao:after{content:"ARA";position:absolute;left:6px;right:6px;top:24px;background:#f4f1e8;
 font-size:11px;font-weight:bold;text-align:center;padding:3px 0}
.papel{background:#f7f3e7;max-width:1060px;margin:auto;padding:22px 26px;
 box-shadow:6px 6px 0 #0006;transform:rotate(-.3deg)}
.papel h2{font-family:'Courier New',monospace;margin:4px 0 14px}
.grade{display:grid;grid-template-columns:repeat(auto-fit,minmax(240px,1fr));gap:18px}
label.campo{display:block;font-size:13px;font-weight:bold;margin-bottom:12px}
input[type=text],input[type=number]{width:100%;padding:9px;margin-top:5px;border:2px solid #26241f;
 background:#fff;font:inherit}
.lata{display:inline-flex;align-items:center;gap:6px;margin:0 12px 8px 0;font-size:13px;cursor:pointer}
.lata .corpo{width:16px;height:26px;border:2px solid #1c1c22;border-radius:3px;display:inline-block}
.item{display:block;font-size:13px;margin:7px 0;cursor:pointer}
button{background:#e53888;color:#fff;border:3px solid #1c1c22;box-shadow:4px 4px 0 #1c1c22;
 font:inherit;font-weight:bold;padding:12px 22px;cursor:pointer;margin-top:14px}
button:active{transform:translate(3px,3px);box-shadow:1px 1px 0 #1c1c22}
#saida{white-space:pre-wrap;font-family:'Courier New',monospace;background:#26241f;color:#ffe9a8;
 padding:16px;margin-top:18px;display:none}
#sketch{margin-top:18px}#sketch svg{width:100%;height:auto;border:3px solid #1c1c22}
.rodape{text-align:center;color:#efe9dc;font-family:'Courier New',monospace;padding:16px;font-size:13px}
</style></head><body>
<header class="muro"><h1>MURO <b>VIVO</b></h1>
<p class="slogan">ARA 892 · Graffiti &amp; Muralismo — conceito, permissão e lata contada</p></header>
<main class="chao">
<div class="latas-chao" aria-hidden="true">
<div class="latao" style="background:#12b5a5"></div><div class="latao" style="background:#e53888"></div>
<div class="latao" style="background:#ffc61a"></div><div class="latao" style="background:#1c1c22"></div>
<div class="latao" style="background:#f4f1e8"></div></div>
<section class="papel"><h2>folha de planejamento da peça</h2>
<div class="grade">
<div>
<label class="campo">Palavra da peça <input type="text" id="palavra" value="MURO VIVO" maxlength="18"></label>
<label class="campo">Largura do muro (m) <input type="number" id="largura" value="12" step="0.1" min="0.5"></label>
<label class="campo">Altura do muro (m) <input type="number" id="altura" value="3.2" step="0.1" min="0.5"></label>
<label class="campo">Demões <input type="number" id="demoes" value="2" min="1" max="4"></label>
</div>
<div><strong style="font-size:13px">Paleta de sprays</strong><div id="cores" style="margin-top:10px">__CORES__</div></div>
<div><strong style="font-size:13px">Checklist de permissão</strong><div id="perm" style="margin-top:6px">__CHECK__</div></div>
</div>
<button id="planejar">Planejar a peça</button>
<div id="saida"></div><div id="sketch"></div>
</section></main>
<footer class="rodape">local e privado · 127.0.0.1:8920 · nenhum dado sai desta máquina</footer>
<script>
const $=id=>document.getElementById(id);
async function planejar(){
 const cores=[...document.querySelectorAll('input[name=cor]:checked')].map(e=>e.value);
 const perm={};document.querySelectorAll('input[name=perm]').forEach(e=>perm[e.value]=e.checked);
 const r=await fetch('/api/plano',{method:'POST',headers:{'Content-Type':'application/json'},
  body:JSON.stringify({palavra:$('palavra').value,largura_m:+$('largura').value,
   altura_m:+$('altura').value,demoes:+$('demoes').value,cores,permissao:perm})});
 const p=await r.json(),s=$('saida');s.style.display='block';
 if(!r.ok){s.textContent='erro: '+(p.erro||r.status);return}
 const o=p.orcamento,c=p.permissao;
 s.textContent='peça “'+p.palavra+'” · muro '+o.area_muro_m2+' m² · peça ≈ '+o.area_peca_m2+' m²\\n'
  +o.itens.map(i=>'  '+i.item+': '+i.latas+' lata(s) — R$ '+i.subtotal.toFixed(2)).join('\\n')
  +'\\ntotal: '+o.total_latas+' latas · R$ '+o.custo_total.toFixed(2)
  +'\\npermissão: '+c.prontidao_pct+'% — '+c.veredito
  +(c.faltantes.length?'\\nfalta: '+c.faltantes.map(f=>f.item).join('; '):'')
  +'\\ncronograma: primer + '+p.cronograma.sessoes_pintura_3h+' sessão(ões) de ~3h + contorno/luz';
 $('sketch').innerHTML=p.sketch_svg;
}
$('planejar').addEventListener('click',planejar);planejar();
</script></body></html>""".replace("__CORES__", _cores_options()).replace("__CHECK__", _checklist())
