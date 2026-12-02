"""Этап 1: проверка промежуточного представления и диагностики."""
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'src'))
from assembler import OshibkaAssemblera, razobrat_


class EtapPervyy(unittest.TestCase):
    """Разбор входного языка и проверка его полей."""

    def test_polya_komand(self):
        komandy = razobrat_('конст 99 ; комментарий\nчитать\n'
                            'записать 22\nи')
        polya = [(komanda.format.kod, komanda.operand)
                for komanda in komandy]
        self.assertEqual(polya, [(6, 99), (119, 0), (12, 22), (116, 0)])

    def test_nomer_oshibochnoy_stroki(self):
        with self.assertRaisesRegex(OshibkaAssemblera, 'строка 2'):
            razobrat_('КОНСТ 1\nЗАПИСАТЬ 32')
