"""Этап 2: сквозная проверка CLI ассемблера и вывода байтов."""
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

KOREN_ = Path(__file__).resolve().parents[1]


class EtapVtoroy(unittest.TestCase):
    """Сборка файла спецификации через командную строку."""

    def test_mashinnyy_fayl(self):
        with tempfile.TemporaryDirectory() as papka:
            rezul_tat = Path(papka) / 'код.bin'
            args = [sys.executable, str(KOREN_ / 'src/assembler.py'),
                    str(KOREN_ / 'examples/спецификация.asm'),
                    str(rezul_tat), '--тест']
            zapusk = subprocess.run(args, text=True, capture_output=True)
            self.assertEqual(zapusk.returncode, 0, zapusk.stderr)
            self.assertEqual(rezul_tat.read_bytes(),
                             bytes.fromhex('86 31 00 00 77 0c 0b 74'))
            self.assertIn('Ассемблировано команд: 4', zapusk.stdout)
            self.assertIn('0x86, 0x31, 0x00, 0x00', zapusk.stdout)
