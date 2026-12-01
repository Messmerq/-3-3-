"""Этап 5: проверить три полных XML-дампа векторной задачи."""
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from xml.etree import ElementTree as ET

КОРЕНЬ = Path(__file__).resolve().parents[1]


class ЭтапПятый(unittest.TestCase):
    """Проверить записанные результаты трёх различных наборов данных."""

    def test_векторы_через_cli(self):
        ожидаемые = ([0, 1, 2, 31, 0, 95, 128, 223, 223],
                     [223, 0, 192, 222, 10, 31, 64, 68, 200],
                     [223, 0, 85, 138, 15, 208, 1, 67, 222])
        with tempfile.TemporaryDirectory() as папка:
            код = Path(папка) / 'программа.bin'
            дамп = Path(папка) / 'память.xml'
            for номер, ожидается in enumerate(ожидаемые, 1):
                with self.subTest(номер=номер):
                    вход = КОРЕНЬ / 'examples' / f'вектор{номер}.asm'
                    сборка = [sys.executable, str(КОРЕНЬ / 'src/assembler.py'),
                              str(вход), str(код)]
                    запуск = [sys.executable, str(КОРЕНЬ / 'src/vm.py'),
                              str(код), str(дамп), '0', '8']
                    subprocess.run(сборка, check=True, capture_output=True)
                    subprocess.run(запуск, check=True, capture_output=True)
                    записи = ET.parse(дамп).getroot().findall('ячейка')
                    self.assertEqual([int(x.get('значение')) for x in записи],
                                     ожидается)
