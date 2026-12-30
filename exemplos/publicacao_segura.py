"""Planeja a gravação de um dashboard sem apagar a edição de outra pessoa.

Compara três versões do JSON do dashboard:
    base   o que você gravou da última vez
    atual  o que está no rascunho agora
    nova   o que você quer gravar
Só calcula o plano. Não acessa o Databricks.
"""


def visuais(painel):
    return {(p["name"], i["widget"]["name"]): i for p in painel.get("pages", []) for i in p.get("layout", [])}


def consultas(painel):
    return {d["name"]: d for d in painel.get("datasets", [])}


def planejar(base, atual, nova):
    plano = {"gravar": [], "remover": [], "conflitos": [], "manter_do_colega": []}
    for ler in (visuais, consultas):
        b, a, n = ler(base), ler(atual), ler(nova)
        for k in sorted(b.keys() | a.keys() | n.keys(), key=str):
            eu, colega = n.get(k) != b.get(k), a.get(k) != b.get(k)
            if eu and colega and n.get(k) != a.get(k):
                plano["conflitos"].append(k)
            elif eu and n.get(k) != a.get(k):
                plano["gravar" if k in n else "remover"].append(k)
            elif colega and not eu:
                plano["manter_do_colega"].append(k)
    # se o colega mudou algo, gravar o arquivo "nova" inteiro apagaria essa mudança
    plano["pode_gravar_inteiro"] = not plano["conflitos"] and not plano["manter_do_colega"]
    return plano
