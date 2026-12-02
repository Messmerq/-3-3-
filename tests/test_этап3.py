"""Этап 3: копирование массива и дамп из CLI интерпретатора."""
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from xml.etree import ElementTree as et

KOREN_ = Path(__file__).resolve().parents[1]


class EtapTretiy(unittest.TestCase):
    """Выполнить программу копирования от исходного текста до XML."""

    def test_kopirovanie_cherez_cli(self):
        with tempfile.TemporaryDirectory() as papka:
            kod = Path(papka) / 'код.bin'
            damp = Path(papka) / 'память.xml'
            istochnik = KOREN_ / 'examples/копирование.asm'
            sborka = [sys.executable, str(KOREN_ / 'src/assembler.py'),
                      str(istochnik), str(kod)]
            vypolnenie = [sys.executable, str(KOREN_ / 'src/vm.py'),
                          str(kod), str(damp), '20', '22']
            subprocess.run(sborka, check=True, capture_output=True)
            subprocess.run(vypolnenie, check=True, capture_output=True)
            zapisi = et.parse(damp).getroot().findall('ячейка')
            self.assertEqual([x.get('значение') for x in zapisi],
                             ['7', '42', '223'])
