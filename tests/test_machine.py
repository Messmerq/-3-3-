"""Проверки кодирования, интерпретации и ошибок УВМ."""
import sys
import tempfile
import unittest
from pathlib import Path
from xml.etree import ElementTree as et

KOREN_ = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(KOREN_ / 'src'))
from assembler import OshibkaAssemblera, assemblirovat_, razobrat_
from vm import Mashina, OshibkaUVM, dekodirovat_, sokhranit__damp


class ProverkaKoda(unittest.TestCase):
    """Тесты байтов из спецификации и предельных случаев."""

    def test_bayty_spetsifikatsii(self):
        tekst = 'КОНСТ 99\nЧИТАТЬ\nЗАПИСАТЬ 22\nИ\n'
        self.assertEqual(assemblirovat_(razobrat_(tekst)),
                         bytes.fromhex('86 31 00 00 77 0c 0b 74'))

    def test_predely_i_dekodirovanie(self):
        komandy = razobrat_('КОНСТ 524287\nЗАПИСАТЬ 31')
        dannye = assemblirovat_(komandy)
        pervaya, pozitsiya = dekodirovat_(dannye, 0)
        vtoraya, pozitsiya = dekodirovat_(dannye, pozitsiya)
        self.assertEqual((pervaya.operand, vtoraya.operand), (524287, 31))
        self.assertEqual(pozitsiya, len(dannye))

    def test_oshibki_assemblera(self):
        for tekst in ('КОНСТ 524288', 'ЗАПИСАТЬ 32', 'КОНСТ -1',
                      'ЧИТАТЬ 1', 'СТОП', 'КОНСТ привет'):
            with self.subTest(tekst=tekst):
                with self.assertRaises(OshibkaAssemblera):
                    razobrat_(tekst)

    def test_nevernyy_mashinnyy_kod(self):
        for kod in (b'\x00', b'\x06', b'\x86\x31\x00\x80', b'\xf7'):
            with self.subTest(kod=kod):
                with self.assertRaises(OshibkaUVM):
                    Mashina(kod).zapustit_()


class ProverkaMashiny(unittest.TestCase):
    """Тесты операций стека, памяти, И и сохранения дампа."""

    def vypolnit_(self, tekst):
        """Ассемблировать и выполнить программу."""
        mashina = Mashina(assemblirovat_(razobrat_(tekst)))
        mashina.zapustit_()
        return mashina

    def test_kopirovanie_i_smeshchenie(self):
        tekst = ('КОНСТ 10\nКОНСТ 123\nЗАПИСАТЬ 2\n'
                 'КОНСТ 20\nКОНСТ 12\nЧИТАТЬ\nЗАПИСАТЬ 1')
        mashina = self.vypolnit_(tekst)
        self.assertEqual(mashina.pamyat_[12], 123)
        self.assertEqual(mashina.pamyat_[21], 123)
        self.assertEqual(mashina.stek, [])

    def test_pobitovoe_i(self):
        mashina = self.vypolnit_('КОНСТ 7\nКОНСТ 255\nКОНСТ 223\nИ\n'
                                'ЗАПИСАТЬ 0')
        self.assertEqual(mashina.pamyat_[7], 223)

    def test_nedopustimye_operatsii(self):
        for tekst in ('И', 'ЧИТАТЬ', 'ЗАПИСАТЬ 0',
                      'КОНСТ 1024\nЧИТАТЬ'):
            with self.subTest(tekst=tekst):
                with self.assertRaises(OshibkaUVM):
                    self.vypolnit_(tekst)

    def test_damp_xml(self):
        mashina = self.vypolnit_('КОНСТ 3\nКОНСТ 7\nЗАПИСАТЬ 0')
        with tempfile.TemporaryDirectory() as papka:
            put_ = Path(papka) / 'dump.xml'
            sokhranit__damp(mashina.pamyat_, 3, 4, put_)
            yacheyki = et.parse(put_).getroot().findall('ячейка')
            self.assertEqual([x.get('значение') for x in yacheyki], ['7', '0'])
            with self.assertRaises(OshibkaUVM):
                sokhranit__damp(mashina.pamyat_, 4, 3, put_)

    def test_tri_vektora(self):
        nabory = ([0, 1, 2, 31, 32, 127, 128, 223, 255],
                  [511, 256, 224, 222, 42, 63, 64, 100, 200],
                  [1023, 0, 85, 170, 15, 240, 33, 99, 222])
        for nomer, iskhodnyy in enumerate(nabory, 1):
            fayl = KOREN_ / 'examples' / f'вектор{nomer}.asm'
            mashina = self.vypolnit_(fayl.read_text(encoding='utf-8'))
            self.assertEqual(mashina.pamyat_[:9], [x & 223 for x in iskhodnyy])
            self.assertEqual(mashina.stek, [])

    def test_kopirovanie_massiva(self):
        put_ = KOREN_ / 'examples' / 'копирование.asm'
        mashina = self.vypolnit_(put_.read_text(encoding='utf-8'))
        self.assertEqual(mashina.pamyat_[20:23], [7, 42, 223])


if __name__ == '__main__':
    unittest.main()
