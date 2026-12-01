"""Этап 4: проверка побитового И с записью результата в память."""
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'src'))
from assembler import ассемблировать, разобрать
from vm import Машина


class ЭтапЧетвертый(unittest.TestCase):
    """Проверить нулевые и разные битовые маски."""

    def test_разные_маски(self):
        for левый, правый, ожидается in [(42, 0, 0), (170, 85, 0),
                                         (255, 223, 223), (42, 63, 42)]:
            with self.subTest(левый=левый, правый=правый):
                текст = (f'КОНСТ 7\nКОНСТ {левый}\nКОНСТ {правый}\n'
                         'И\nЗАПИСАТЬ 0')
                машина = Машина(ассемблировать(разобрать(текст)))
                машина.запустить()
                self.assertEqual(машина.память[7], ожидается)
