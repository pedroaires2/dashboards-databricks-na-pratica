"""Compara o mesmo resultado vindo de dois ambientes e devolve só o que difere.

As linhas chegam como listas de dicionários, então serve para qualquer origem:
DAX do Power BI, Athena, Databricks ou um CSV exportado.
"""
import math
from collections import Counter


def texto(v):
    """Espaço sobrando e maiúsculas são as falsas diferenças mais comuns entre motores."""
    return None if v is None else " ".join(str(v).split()).upper()


def numero(v):
    if v is None or v == "":
        return None
    return float(v)  # o texto 'nan' vira NaN e é denunciado abaixo, não escondido


def comparar(a, b, chaves, medidas, abs_tol=0.01, rel_tol=1e-9):
    def indexar(linhas):
        contagem = Counter(tuple(texto(r[c]) for c in chaves) for r in linhas)
        return {tuple(texto(r[c]) for c in chaves): r for r in linhas}, sorted((k for k, n in contagem.items() if n > 1), key=str)

    ia, repetidas_a = indexar(a)
    ib, repetidas_b = indexar(b)
    diferentes, invalidos = [], []
    for k in sorted(ia.keys() & ib.keys(), key=str):
        for m in medidas:
            x, y = numero(ia[k][m]), numero(ib[k][m])
            if any(v is not None and math.isnan(v) for v in (x, y)):
                invalidos.append((k, m, x, y))
            elif (x is None) != (y is None) or (x is not None and not math.isclose(x, y, abs_tol=abs_tol, rel_tol=rel_tol)):
                diferentes.append((k, m, x, y))
    r = {"comparadas": len(ia.keys() & ib.keys()), "so_em_a": sorted(ia.keys() - ib.keys(), key=str), "so_em_b": sorted(ib.keys() - ia.keys(), key=str),
         "repetidas_a": repetidas_a, "repetidas_b": repetidas_b, "diferentes": diferentes, "invalidos": invalidos}
    r["igual"] = r["comparadas"] > 0 and not any(r[c] for c in r if c != "comparadas")
    return r


if __name__ == "__main__":
    power_bi = [{"mes": "2026-01", "categoria": "Bebidas", "venda": 1000.0}, {"mes": "2026-01", "categoria": "Limpeza", "venda": 500.0}]
    databricks = [{"mes": "2026-01", "categoria": "BEBIDAS ", "venda": "1000.004"}, {"mes": "2026-01", "categoria": "Limpeza", "venda": "nan"}]
    for campo, valor in comparar(power_bi, databricks, ["mes", "categoria"], ["venda"]).items():
        print(f"{campo}: {valor}")
