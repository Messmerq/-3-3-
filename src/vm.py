"""Интерпретатор команд УВМ с отдельной памятью данных."""
import argparse
import sys
from pathlib import Path
from xml.etree import ElementTree as et

from instructions import Komanda, MASKA_KODA, PO_KODU

RAZMER_PAMYATI = 1024


class OshibkaUVM(ValueError):
    """Некорректная команда или состояние виртуальной машины."""


def dekodirovat_(kod, pozitsiya):
    """Считать одну команду и вернуть её с позицией следующей команды."""
    opcode = kod[pozitsiya] & MASKA_KODA
    if opcode not in PO_KODU:
        raise OshibkaUVM(f'неизвестный код {opcode} по адресу {pozitsiya}')
    imya, format = PO_KODU[opcode]
    konets = pozitsiya + format.razmer
    if konets > len(kod):
        raise OshibkaUVM(f'неполная команда по адресу {pozitsiya}')
    slovo = int.from_bytes(kod[pozitsiya:konets], byteorder='little')
    zanyato = 7 + format.bity
    if slovo >> zanyato:
        raise OshibkaUVM(f'ненулевые резервные биты по адресу {pozitsiya}')
    return Komanda(imya, slovo >> 7), konets


class Mashina:
    """Стековая машина с независимыми памятью команд и памятью данных."""

    def __init__(self, kod, razmer=RAZMER_PAMYATI):
        self.kod = kod
        self.pamyat_ = [0] * razmer
        self.stek = []
        self.pozitsiya = 0

    def adres(self, adres):
        """Проверить адрес ячейки памяти."""
        if not 0 <= adres < len(self.pamyat_):
            raise OshibkaUVM(f'адрес памяти вне диапазона: {adres}')
        return adres

    def vzyat_(self):
        """Снять число с вершины стека."""
        if not self.stek:
            raise OshibkaUVM('недостаточно значений на стеке')
        return self.stek.pop()

    def vypolnit_(self, komanda):
        """Выполнить одну декодированную команду."""
        deystviya = {'КОНСТ': self.konstanta, 'ЧИТАТЬ': self.chitat_,
                    'ЗАПИСАТЬ': self.zapisat_, 'И': self.i}
        deystviya[komanda.imya](komanda.operand)

    def konstanta(self, znachenie):
        """Положить константу на стек."""
        self.stek.append(znachenie)

    def chitat_(self, _):
        """Заменить адрес на стеке значением из памяти."""
        self.stek.append(self.pamyat_[self.adres(self.vzyat_())])

    def zapisat_(self, smeshchenie):
        """Снять значение, затем адрес и записать по адресу со смещением."""
        znachenie = self.vzyat_()
        adres = self.adres(self.vzyat_() + smeshchenie)
        self.pamyat_[adres] = znachenie

    def i(self, _):
        """Заменить два операнда результатом побитового И."""
        pravyy = self.vzyat_()
        levyy = self.vzyat_()
        self.stek.append(levyy & pravyy)

    def zapustit_(self):
        """Выполнять команды последовательно до конца памяти команд."""
        while self.pozitsiya < len(self.kod):
            komanda, self.pozitsiya = dekodirovat_(self.kod, self.pozitsiya)
            self.vypolnit_(komanda)


def sokhranit__damp(pamyat_, nachalo, konets, put_):
    """Сохранить включительный диапазон адресов в формате XML."""
    if not 0 <= nachalo <= konets < len(pamyat_):
        raise OshibkaUVM('некорректный диапазон дампа')
    atributy = {'начало': str(nachalo), 'конец': str(konets)}
    koren_ = et.Element('память', atributy)
    for adres in range(nachalo, konets + 1):
        et.SubElement(koren_, 'ячейка', {
            'адрес': str(adres), 'значение': str(pamyat_[adres])})
    et.indent(koren_, space='  ')
    et.ElementTree(koren_).write(put_, encoding='utf-8', xml_declaration=True)


def main(argv=None):
    """Выполнить программу и сохранить указанный диапазон памяти."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('programma', help='двоичный файл программы')
    parser.add_argument('damp', help='путь к XML-файлу памяти')
    parser.add_argument('nachalo', type=int, help='первый адрес включительно')
    parser.add_argument('konets', type=int, help='последний адрес включительно')
    args = parser.parse_args(argv)
    try:
        mashina = Mashina(Path(args.programma).read_bytes())
        mashina.zapustit_()
        sokhranit__damp(mashina.pamyat_, args.nachalo, args.konets, args.damp)
    except (OSError, OshibkaUVM) as oshibka:
        print(f'Ошибка интерпретатора: {oshibka}', file=sys.stderr)
        return 1
    return 0


if __name__ == '__main__':
    sys.exit(main())
