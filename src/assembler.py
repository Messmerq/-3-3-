"""Ассемблер: текст программы, промежуточный формат и машинные байты."""
import argparse
import sys
from pathlib import Path

from instructions import Komanda, FORMATY


class OshibkaAssemblera(ValueError):
    """Неверная команда или недопустимый операнд."""


def razobrat__stroku(stroka, nomer):
    """Прочитать команду, проверяя мнемонику и диапазон операнда."""
    tekst = stroka.split(';', 1)[0].strip()
    if not tekst:
        return None
    chasti = tekst.upper().split()
    imya = chasti[0]
    if imya not in FORMATY:
        raise OshibkaAssemblera(f'строка {nomer}: неизвестная команда {imya}')
    format = FORMATY[imya]
    ozhidalos_ = 2 if format.bity else 1
    if len(chasti) != ozhidalos_:
        raise OshibkaAssemblera(f'строка {nomer}: неверное число аргументов')
    operand = 0
    if format.bity:
        operand = prochitat__operand(chasti[1], format.bity, nomer)
    return Komanda(imya, operand)


def prochitat__operand(tekst, bity, nomer):
    """Прочитать целое десятичное или шестнадцатеричное число."""
    try:
        chislo = int(tekst, 0) if tekst.startswith('0X') else int(tekst, 10)
    except ValueError as oshibka:
        raise OshibkaAssemblera(f'строка {nomer}: неверное число') from oshibka
    if not 0 <= chislo < (1 << bity):
        raise OshibkaAssemblera(f'строка {nomer}: операнд вне диапазона')
    return chislo


def razobrat_(tekst):
    """Преобразовать исходный текст в список команд."""
    komandy = []
    for nomer, stroka in enumerate(tekst.splitlines(), 1):
        komanda = razobrat__stroku(stroka, nomer)
        if komanda is not None:
            komandy.append(komanda)
    return komandy


def kodirovat_(komanda):
    """Упаковать поля A и B в little-endian машинную команду."""
    format = komanda.format
    slovo = format.kod | (komanda.operand << 7)
    return slovo.to_bytes(format.razmer, byteorder='little')


def assemblirovat_(komandy):
    """Закодировать список команд в последовательность байтов."""
    return b''.join(kodirovat_(komanda) for komanda in komandy)


def main(argv=None):
    """Прочитать исходный файл и сохранить машинный код."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('istochnik', help='путь к тексту программы')
    parser.add_argument('rezul_tat', help='путь к двоичному файлу')
    parser.add_argument('--тест', dest='test', action='store_true',
                         help='показать поля и байты')
    args = parser.parse_args(argv)
    try:
        komandy = razobrat_(Path(args.istochnik).read_text(encoding='utf-8'))
        kod = assemblirovat_(komandy)
        Path(args.rezul_tat).write_bytes(kod)
        pokazat__rezul_tat(komandy, args.test)
    except (OSError, UnicodeError, OshibkaAssemblera) as oshibka:
        print(f'Ошибка ассемблера: {oshibka}', file=sys.stderr)
        return 1
    return 0


def pokazat__rezul_tat(komandy, test):
    """Вывести число команд и по запросу поля и байты каждой команды."""
    print(f'Ассемблировано команд: {len(komandy)}')
    if test:
        for komanda in komandy:
            bayty = ', '.join(f'0x{bayt:02X}' for bayt in kodirovat_(komanda))
            pole = f', B={komanda.operand}' if komanda.format.bity else ''
            print(f'{komanda.imya}: A={komanda.format.kod}{pole}; {bayty}')


if __name__ == '__main__':
    sys.exit(main())
