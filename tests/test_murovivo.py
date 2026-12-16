
import json
import os
import sys
import threading
import unittest
import urllib.request

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "src"))
from murovivo.core import (orcamento, checklist_permissao, sketch_svg, plano,
                           demo_dados, texto_plano, grafico_svg, CHECKLIST)
from murovivo.server import make_server
class TestOrcamento(unittest.TestCase):
    def test_areas(self):
        o = orcamento(12, 3.2, ["turquesa rio", "preto fosco"])
        self.assertAlmostEqual(o["area_muro_m2"], 38.4)
        self.assertAlmostEqual(o["area_peca_m2"], 24.96)

    def test_primer_cobre_muro_todo(self):
        o = orcamento(10, 3, ["azul céu"])
        primer = o["itens"][0]
        self.assertEqual(primer["item"], "primer selador")
        self.assertEqual(primer["latas"], 10)  # ceil(30 / 3.2)

    def test_contorno_tem_reserva(self):
        o = orcamento(4, 2, ["preto fosco"])
        preto = [i for i in o["itens"] if "preto" in i["item"]][0]
        self.assertGreaterEqual(preto["latas"], 2)

    def test_total_bate_com_itens(self):
        o = orcamento(12, 3.2, demo_dados()["cores"])
        self.assertEqual(o["total_latas"], sum(i["latas"] for i in o["itens"]))
        self.assertAlmostEqual(o["custo_total"],
                               round(sum(i["subtotal"] for i in o["itens"]), 2))

    def test_cor_desconhecida(self):
        with self.assertRaises(ValueError):
            orcamento(10, 3, ["cor-de-burro-fugido"])

    def test_dimensao_invalida(self):
        with self.assertRaises(ValueError):
            orcamento(0, 3, ["azul céu"])
        with self.assertRaises(ValueError):
            orcamento(10, 3, ["azul céu"], demoes=9)


class TestPermissao(unittest.TestCase):
    def test_tudo_certo_libera(self):
        c = checklist_permissao({k: True for k, _, _ in CHECKLIST})
        self.assertEqual(c["prontidao_pct"], 100)
        self.assertIn("liberado", c["veredito"])

    def test_sem_autorizacao_bloqueia(self):
        resp = {k: True for k, _, _ in CHECKLIST}
        resp["autorizacao_proprietario"] = False
        c = checklist_permissao(resp)
        self.assertIn("não pinte ainda", c["veredito"])
        self.assertTrue(c["criticos_faltando"])

    def test_vazio(self):
        c = checklist_permissao({})
        self.assertEqual(c["prontidao_pct"], 0)
        self.assertEqual(len(c["faltantes"]), len(CHECKLIST))


class TestSketchEPlano(unittest.TestCase):
    def test_sketch_tem_letras_e_escala(self):
        svg = sketch_svg("MURO VIVO", demo_dados()["cores"], 12, 3.2)
        self.assertTrue(svg.startswith("<svg"))
        for ch in "MUROVIO":
            self.assertIn(f">{ch}</text>", svg)
        self.assertIn("12 × 3.2 m", svg)

    def test_demo_deterministica(self):
        self.assertEqual(texto_plano(plano(demo_dados())),
                         texto_plano(plano(demo_dados())))
        self.assertIn("MURO VIVO", texto_plano(plano(demo_dados())))

    def test_grafico_deterministico(self):
        self.assertEqual(grafico_svg(), grafico_svg())
        self.assertIn("latas por item", grafico_svg())


class TestServidor(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.srv = make_server(0)
        cls.porta = cls.srv.server_address[1]
        cls.t = threading.Thread(target=cls.srv.serve_forever, daemon=True)
        cls.t.start()

    @classmethod
    def tearDownClass(cls):
        cls.srv.shutdown()

    def _get(self, rota):
        with urllib.request.urlopen(f"http://127.0.0.1:{self.porta}{rota}") as r:
            return r.status, r.read().decode()

    def test_health(self):
        status, corpo = self._get("/api/health")
        d = json.loads(corpo)
        self.assertEqual(status, 200)
        self.assertEqual(d, {"ok": True, "agente": "ara892", "porta": 8920,
                             "versao": d["versao"]})

    def test_demo_e_pagina(self):
        _, corpo = self._get("/api/demo")
        self.assertIn("MURO VIVO", json.loads(corpo)["texto"])
        _, pagina = self._get("/")
        self.assertIn("MURO", pagina)
        self.assertIn("latas-chao", pagina)

    def test_post_plano(self):
        req = urllib.request.Request(
            f"http://127.0.0.1:{self.porta}/api/plano",
            data=json.dumps(demo_dados()).encode(),
            headers={"Content-Type": "application/json"}, method="POST")
        with urllib.request.urlopen(req) as r:
            p = json.loads(r.read())
        self.assertGreater(p["orcamento"]["total_latas"], 0)
        self.assertIn("<svg", p["sketch_svg"])


if __name__ == "__main__":
    unittest.main()
