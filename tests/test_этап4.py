"""Этап 4: проверка побитового И с записью результата в память."""
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'src'))
from assembler import assemblirovat_, razobrat_
from vm import Mashina


class EtapCHetvertyy(unittest.TestCase):
    """Проверить нулевые и разные битовые маски."""

    def test_raznye_maski(self):
        for levyy, pravyy, ozhidaetsya in [(42, 0, 0), (170, 85, 0),
                                         (255, 223, 223), (42, 63, 42)]:
            with self.subTest(levyy=levyy, pravyy=pravyy):
                tekst = (f'КОНСТ 7\nКОНСТ {levyy}\nКОНСТ {pravyy}\n'
                         'И\nЗАПИСАТЬ 0')
                mashina = Mashina(assemblirovat_(razobrat_(tekst)))
                mashina.zapustit_()
                self.assertEqual(mashina.pamyat_[7], ozhidaetsya)
