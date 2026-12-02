"""Этап 5: проверить три полных XML-дампа векторной задачи."""
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from xml.etree import ElementTree as et

KOREN_ = Path(__file__).resolve().parents[1]


class EtapPyatyy(unittest.TestCase):
    """Проверить записанные результаты трёх различных наборов данных."""

    def test_vektory_cherez_cli(self):
        ozhidaemye = ([0, 1, 2, 31, 0, 95, 128, 223, 223],
                     [223, 0, 192, 222, 10, 31, 64, 68, 200],
                     [223, 0, 85, 138, 15, 208, 1, 67, 222])
        with tempfile.TemporaryDirectory() as papka:
            kod = Path(papka) / 'программа.bin'
            damp = Path(papka) / 'память.xml'
            for nomer, ozhidaetsya in enumerate(ozhidaemye, 1):
                with self.subTest(nomer=nomer):
                    vkhod = KOREN_ / 'examples' / f'вектор{nomer}.asm'
                    sborka = [sys.executable, str(KOREN_ / 'src/assembler.py'),
                              str(vkhod), str(kod)]
                    zapusk = [sys.executable, str(KOREN_ / 'src/vm.py'),
                              str(kod), str(damp), '0', '8']
                    subprocess.run(sborka, check=True, capture_output=True)
                    subprocess.run(zapusk, check=True, capture_output=True)
                    zapisi = et.parse(damp).getroot().findall('ячейка')
                    self.assertEqual([int(x.get('значение')) for x in zapisi],
                                     ozhidaetsya)
