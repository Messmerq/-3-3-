"""Команды и форматы машинного кода учебной виртуальной машины."""
from dataclasses import dataclass


@dataclass(frozen=True)
class Format:
    """Код операции, размер в байтах и число битов операнда."""
    kod: int
    razmer: int
    bity: int = 0


FORMATY = {
    'КОНСТ': Format(6, 4, 19),
    'ЧИТАТЬ': Format(119, 1),
    'ЗАПИСАТЬ': Format(12, 2, 5),
    'И': Format(116, 1),
}
PO_KODU = {format.kod: (imya, format)
           for imya, format in FORMATY.items()}
MASKA_KODA = (1 << 7) - 1


@dataclass(frozen=True)
class Komanda:
    """Промежуточное представление одной команды."""
    imya: str
    operand: int = 0

    @property
    def format(self):
        """Вернуть формат команды."""
        return FORMATY[self.imya]
