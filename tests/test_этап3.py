"""Этап 3: копирование массива и дамп из CLI интерпретатора."""
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from xml.etree import ElementTree as ET

КОРЕНЬ = Path(__file__).resolve().parents[1]


class ЭтапТретий(unittest.TestCase):
    """Выполнить программу копирования от исходного текста до XML."""

    def test_копирование_через_cli(self):
        with tempfile.TemporaryDirectory() as папка:
            код = Path(папка) / 'код.bin'
            дамп = Path(папка) / 'память.xml'
            источник = КОРЕНЬ / 'examples/копирование.asm'
            сборка = [sys.executable, str(КОРЕНЬ / 'src/assembler.py'),
                      str(источник), str(код)]
            выполнение = [sys.executable, str(КОРЕНЬ / 'src/vm.py'),
                          str(код), str(дамп), '20', '22']
            subprocess.run(сборка, check=True, capture_output=True)
            subprocess.run(выполнение, check=True, capture_output=True)
            записи = ET.parse(дамп).getroot().findall('ячейка')
            self.assertEqual([x.get('значение') for x in записи],
                             ['7', '42', '223'])
