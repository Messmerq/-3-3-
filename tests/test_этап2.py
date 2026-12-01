"""Этап 2: сквозная проверка CLI ассемблера и вывода байтов."""
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

КОРЕНЬ = Path(__file__).resolve().parents[1]


class ЭтапВторой(unittest.TestCase):
    """Сборка файла спецификации через командную строку."""

    def test_машинный_файл(self):
        with tempfile.TemporaryDirectory() as папка:
            результат = Path(папка) / 'код.bin'
            args = [sys.executable, str(КОРЕНЬ / 'src/assembler.py'),
                    str(КОРЕНЬ / 'examples/спецификация.asm'),
                    str(результат), '--тест']
            запуск = subprocess.run(args, text=True, capture_output=True)
            self.assertEqual(запуск.returncode, 0, запуск.stderr)
            self.assertEqual(результат.read_bytes(),
                             bytes.fromhex('86 31 00 00 77 0c 0b 74'))
            self.assertIn('Ассемблировано команд: 4', запуск.stdout)
            self.assertIn('0x86, 0x31, 0x00, 0x00', запуск.stdout)
