"""Converte número em formato brasileiro e recusa o que não reconhece."""
import re
from decimal import Decimal

FORMATO = re.compile(r"-?(\d{1,3}(\.\d{3})+|\d+)(,\d+)?", re.ASCII)


def numero_br(texto):
    limpo = texto.strip()
    if not FORMATO.fullmatch(limpo):
        raise ValueError(f"não é um número brasileiro: {texto!r}")
    return Decimal(limpo.replace(".", "").replace(",", "."))


if __name__ == "__main__":
    print(numero_br("1.234,56"))  # 1234.56
