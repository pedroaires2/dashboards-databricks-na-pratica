import copy
import json
import re
import sys
import unittest
from decimal import Decimal
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "exemplos"))
import painel
from comparar import comparar
from numero_br import numero_br
from publicacao_segura import planejar


class Comparar(unittest.TestCase):
    def linhas(self, *valores):
        return [{"c": c, "v": v} for c, v in valores]

    def test_ignora_espaco_maiuscula_e_centavo(self):
        self.assertTrue(comparar(self.linhas(("Pão ", 10)), self.linhas(("PÃO", "10.004")), ["c"], ["v"])["igual"])

    def test_denuncia_nan(self):
        r = comparar(self.linhas(("a", 1)), self.linhas(("a", "nan")), ["c"], ["v"])
        self.assertFalse(r["igual"])
        self.assertEqual(len(r["invalidos"]), 1)

    def test_vazio_nao_e_zero(self):
        self.assertEqual(len(comparar(self.linhas(("a", 0)), self.linhas(("a", None)), ["c"], ["v"])["diferentes"]), 1)

    def test_linha_faltando_e_repetida(self):
        r = comparar(self.linhas(("a", 1), ("a", 1), ("b", 2)), self.linhas(("a", 1)), ["c"], ["v"])
        self.assertEqual((r["so_em_a"], r["repetidas_a"]), ([("B",)], [("A",)]))

    def test_nada_comparado_nao_e_igual(self):
        self.assertFalse(comparar([], [], ["c"], ["v"])["igual"])


class Publicar(unittest.TestCase):
    def setUp(self):
        self.base = painel.dashboard(painel.dados())

    def mudar(self, indice, titulo):
        novo = copy.deepcopy(self.base)
        novo["pages"][0]["layout"][indice]["widget"]["spec"]["frame"]["title"] = titulo
        return novo

    def test_so_eu_mudei(self):
        p = planejar(self.base, self.base, self.mudar(1, "novo"))
        self.assertEqual(p["gravar"], [("visao", "evolucao")])
        self.assertTrue(p["pode_gravar_inteiro"])

    def test_colega_mudou_outro_visual(self):
        p = planejar(self.base, self.mudar(2, "colega"), self.mudar(1, "eu"))
        self.assertEqual(p["manter_do_colega"], [("visao", "tabela")])
        self.assertFalse(p["pode_gravar_inteiro"])

    def test_os_dois_mudaram_o_mesmo(self):
        self.assertEqual(planejar(self.base, self.mudar(1, "colega"), self.mudar(1, "eu"))["conflitos"], [("visao", "evolucao")])


class NumeroBr(unittest.TestCase):
    def test_converte(self):
        self.assertEqual([numero_br(t) for t in ("1.234,56", "-7", " 0,5 ")], [Decimal("1234.56"), Decimal("-7"), Decimal("0.5")])

    def test_recusa_o_que_nao_entende(self):
        for t in ("1234.56", "nan", "", "1,2,3", "12.34", "1e9"):
            with self.assertRaises(ValueError):
                numero_br(t)


class Seguranca(unittest.TestCase):
    def test_texto_nao_vira_sql(self):
        self.assertEqual(painel.literal("D'Água"), r"'D\'Água'")
        self.assertEqual(painel.literal("x\\' OR 1=1 --"), r"'x\\\' OR 1=1 --'")
        for v in (float("nan"), [1], True):
            with self.assertRaises(ValueError):
                painel.literal(v)

    def test_texto_nao_fecha_o_script(self):
        linhas = painel.dados()
        normal = painel.previa(linhas).count("<")
        linhas[0]["produto"] = "</script><script>alert(1)</script><!-- __VISUAIS__"
        self.assertEqual(painel.previa(linhas).count("<"), normal)

    def test_bibliotecas_com_versao_e_integridade(self):
        tags = re.findall(r"<script src=[^>]+>", painel.HTML)
        self.assertEqual(len(tags), 3)
        for t in tags:
            self.assertRegex(t, r'@\d+\.\d+\.\d+/.+ integrity="sha256-[^"]{44}" crossorigin="anonymous"')


class Painel(unittest.TestCase):
    def test_previa_e_dashboard_usam_o_mesmo_desenho(self):
        itens = {i["widget"]["name"]: i["widget"] for i in painel.dashboard(painel.dados())["pages"][0]["layout"]}
        for nome, _, _, spec, _, _ in painel.VISUAIS:
            self.assertEqual(json.loads(itens[nome]["spec"]["jsonSpec"]["spec"]), spec)

    def test_grade_sem_sobreposicao(self):
        usados = set()
        for i in painel.dashboard(painel.dados())["pages"][0]["layout"]:
            p = i["position"]
            celulas = {(x, y) for x in range(p["x"], p["x"] + p["width"]) for y in range(p["y"], p["y"] + p["height"])}
            self.assertFalse(usados & celulas)
            self.assertLessEqual(max(x for x, _ in celulas), 11)
            usados |= celulas


if __name__ == "__main__":
    unittest.main()
