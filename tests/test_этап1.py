"""Этап 1: проверка промежуточного представления и диагностики."""
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'src'))
from assembler import ОшибкаАссемблера, разобрать


class ЭтапПервый(unittest.TestCase):
    """Разбор входного языка и проверка его полей."""

    def test_поля_команд(self):
        команды = разобрать('конст 99 ; комментарий\nчитать\n'
                            'записать 22\nи')
        поля = [(команда.формат.код, команда.операнд)
                for команда in команды]
        self.assertEqual(поля, [(6, 99), (119, 0), (12, 22), (116, 0)])

    def test_номер_ошибочной_строки(self):
        with self.assertRaisesRegex(ОшибкаАссемблера, 'строка 2'):
            разобрать('КОНСТ 1\nЗАПИСАТЬ 32')
