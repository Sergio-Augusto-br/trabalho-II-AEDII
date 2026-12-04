"""Testes determinísticos das três fronteiras."""

import unittest

from src.fronteiras import (
    FronteiraFIFO,
    FronteiraLIFO,
    FronteiraPrioridade,
)


class TesteFronteiras(unittest.TestCase):
    """Confere remoção, vazio e desempate sem executar buscas."""

    def test_fila_fifo(self) -> None:
        fronteira: FronteiraFIFO[str] = FronteiraFIFO()
        self.assertTrue(fronteira.esta_vazia())
        for item in ("A", "B", "C"):
            fronteira.adicionar(item)
        self.assertFalse(fronteira.esta_vazia())
        self.assertEqual([fronteira.remover() for _ in range(3)],
                         ["A", "B", "C"])
        self.assertTrue(fronteira.esta_vazia())
        with self.assertRaises(IndexError):
            fronteira.remover()

    def test_pilha_lifo(self) -> None:
        fronteira: FronteiraLIFO[str] = FronteiraLIFO()
        self.assertTrue(fronteira.esta_vazia())
        for item in ("A", "B", "C"):
            fronteira.adicionar(item)
        self.assertEqual([fronteira.remover() for _ in range(3)],
                         ["C", "B", "A"])
        self.assertTrue(fronteira.esta_vazia())
        with self.assertRaises(IndexError):
            fronteira.remover()

    def test_heap_prioriza_menor_custo(self) -> None:
        fronteira = FronteiraPrioridade()
        self.assertTrue(fronteira.esta_vazia())
        fronteira.adicionar("A", 8.0)
        fronteira.adicionar("B", 2.0)
        fronteira.adicionar("C", 5.0)
        self.assertEqual(fronteira.remover(), (2.0, "B"))
        self.assertEqual(fronteira.remover(), (5.0, "C"))
        self.assertEqual(fronteira.remover(), (8.0, "A"))
        self.assertTrue(fronteira.esta_vazia())
        with self.assertRaises(IndexError):
            fronteira.remover()

    def test_heap_desempata_pela_insercao(self) -> None:
        fronteira = FronteiraPrioridade()
        for item in ("Z", "B", "A"):
            fronteira.adicionar(item, 3.0)
        self.assertEqual([fronteira.remover()[1] for _ in range(3)],
                         ["Z", "B", "A"])

    def test_heap_permite_multiplas_entradas_do_mesmo_id(self) -> None:
        fronteira = FronteiraPrioridade()
        fronteira.adicionar("A", 9.0)
        fronteira.adicionar("A", 4.0)
        self.assertEqual(fronteira.remover(), (4.0, "A"))
        self.assertEqual(fronteira.remover(), (9.0, "A"))

    def test_heap_rejeita_custos_invalidos(self) -> None:
        for custo, erro in ((-1, ValueError), (10**1000, ValueError),
                            (float("inf"), ValueError),
                            (float("nan"), ValueError), (True, TypeError),
                            ("3", TypeError)):
            with self.subTest(custo=custo):
                with self.assertRaises(erro):
                    FronteiraPrioridade().adicionar("A", custo)


if __name__ == "__main__":
    unittest.main()
