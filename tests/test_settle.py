import unittest
from fractions import Fraction as F

from handicap_asiatico import lucro, linhas_validas, settle
import tabela
import frequencias


def cod(line, d):
    return settle(line, d).codigo


class LinhaInteira(unittest.TestCase):
    def test_zero(self):
        self.assertEqual([cod(0, d) for d in (-1, 0, 1)], ["P", "D", "V"])

    def test_menos_um(self):
        self.assertEqual([cod(-1, d) for d in (0, 1, 2)], ["P", "D", "V"])

    def test_mais_dois(self):
        self.assertEqual([cod(2, d) for d in (-3, -2, -1)], ["P", "D", "V"])


class LinhaMeia(unittest.TestCase):
    def test_menos_meio(self):
        self.assertEqual([cod(-0.5, d) for d in (-1, 0, 1)], ["P", "P", "V"])

    def test_mais_meio(self):
        self.assertEqual([cod(0.5, d) for d in (-1, 0, 1)], ["P", "V", "V"])

    def test_mais_um_e_meio(self):
        self.assertEqual([cod(1.5, d) for d in (-3, -2, -1, 0)], ["P", "P", "V", "V"])


class LinhaQuarto(unittest.TestCase):
    def test_zero_virgula_vinte_e_cinco_positivo(self):
        self.assertEqual([cod(0.25, d) for d in (-1, 0, 1)], ["P", "MV", "V"])

    def test_menos_zero_virgula_vinte_e_cinco(self):
        self.assertEqual([cod(-0.25, d) for d in (-1, 0, 1)], ["P", "MP", "V"])

    def test_menos_zero_virgula_setenta_e_cinco(self):
        self.assertEqual([cod(-0.75, d) for d in (-1, 0, 1, 2)], ["P", "P", "MV", "V"])

    def test_mais_zero_virgula_setenta_e_cinco(self):
        self.assertEqual([cod(0.75, d) for d in (-2, -1, 0, 1)], ["P", "MP", "V", "V"])

    def test_menos_um_virgula_vinte_e_cinco(self):
        self.assertEqual([cod(-1.25, d) for d in (0, 1, 2)], ["P", "MP", "V"])

    def test_mais_um_virgula_setenta_e_cinco(self):
        self.assertEqual([cod(1.75, d) for d in (-3, -2, -1)], ["P", "MP", "V"])

    def test_partes_somam_um(self):
        for ln in linhas_validas(-3.5, 3.5):
            for d in range(-6, 7):
                s = settle(ln, d)
                self.assertEqual(s.ganho + s.devolvida + s.perdida, 1)


class Simetria(unittest.TestCase):
    def test_lados_opostos(self):
        # Quem aposta na linha L com diferença d e quem aposta na linha -L
        # com diferença -d ocupam lados opostos: ganho de um é perda do outro.
        for ln in linhas_validas(-3.5, 3.5):
            for d in range(-6, 7):
                a, b = settle(ln, d), settle(-ln, -d)
                self.assertEqual(a.ganho, b.perdida)
                self.assertEqual(a.perdida, b.ganho)
                self.assertEqual(a.devolvida, b.devolvida)

    def test_mais_gols_nunca_piora(self):
        for ln in linhas_validas(-3.5, 3.5):
            for d in range(-6, 6):
                a, b = settle(ln, d), settle(ln, d + 1)
                self.assertGreaterEqual(b.ganho - b.perdida, a.ganho - a.perdida)


class Lucro(unittest.TestCase):
    def test_vitoria(self):
        self.assertEqual(lucro(-0.5, 1, 1.85, 100), F(85))
        self.assertEqual(lucro(-0.5, 1, 1.85, 10.5), F(85) * F(21, 200))

    def test_devolucao(self):
        self.assertEqual(lucro(-1, 1, 1.85, 100), 0)

    def test_perda(self):
        self.assertEqual(lucro(-0.5, 0, 1.85, 100), -100)

    def test_meia_vitoria(self):
        # -0,75 com +1: metade paga 1,85, metade volta.
        self.assertEqual(lucro(-0.75, 1, 1.85, 100), F(85, 2))

    def test_meia_perda(self):
        self.assertEqual(lucro(-0.25, 0, 2, 100), -50)

    def test_odd_invalida(self):
        with self.assertRaises(ValueError):
            lucro(0, 1, 1)

    def test_stake_negativa(self):
        with self.assertRaises(ValueError):
            lucro(0, 1, 2, -1)


class Validacao(unittest.TestCase):
    def test_linha_fora_da_grade(self):
        for ruim in (0.1, 0.3, 1 / 3, -0.6):
            with self.assertRaises(ValueError):
                settle(ruim, 0)

    def test_tipos(self):
        with self.assertRaises(TypeError):
            settle("0.5", 0)
        with self.assertRaises(TypeError):
            settle(0.5, 1.0)
        with self.assertRaises(TypeError):
            settle(True, 0)
        with self.assertRaises(TypeError):
            settle(0, True)

    def test_nan_e_inf(self):
        for ruim in (float("nan"), float("inf")):
            with self.assertRaises(ValueError):
                settle(ruim, 0)

    def test_fracao_e_int(self):
        self.assertEqual(settle(F(-3, 4), 1), settle(-0.75, 1))
        self.assertEqual(settle(1, -1).codigo, "D")

    def test_nome(self):
        self.assertEqual(settle(-0.75, 1).nome, "meia vitória")


class Tabela(unittest.TestCase):
    def test_numero_de_linhas(self):
        self.assertEqual(len(linhas_validas(-3.5, 3.5)), 29)
        self.assertEqual(len(list(tabela.linhas_tabela())), 29)

    def test_markdown_tem_cabecalho_e_29_linhas(self):
        linhas = [l for l in tabela.markdown().splitlines() if l.startswith("| ")]
        self.assertEqual(len(linhas), 30)

    def test_linha_conhecida(self):
        self.assertIn("| −0,75 | P | P | P | P | P | MV | V | V | V |", tabela.markdown())

    def test_csv(self):
        linhas = list(tabela.csv_linhas())
        self.assertEqual(linhas[0][0], "linha")
        self.assertEqual(len(linhas), 30)
        self.assertEqual(linhas[1][0], "-3.5")


class Frequencias(unittest.TestCase):
    def test_total_de_jogos(self):
        self.assertEqual(len(frequencias.diferencas()), 380)

    def test_distribuicao_soma_jogos(self):
        difs = frequencias.diferencas()
        for ln in frequencias.LINHAS_EXEMPLO:
            self.assertEqual(sum(frequencias.distribuicao(difs, ln).values()), len(difs))


if __name__ == "__main__":
    unittest.main()
