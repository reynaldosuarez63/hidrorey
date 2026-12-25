"""Cada texto de tr() y tv() está en el diccionario inglés, con las mismas marcas %."""
import ast
import glob
import os
import re
import sys

AQUI = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "hidrorey")
sys.path.insert(0, os.path.join(AQUI, ".."))
from hidrorey.nucleo import informe, pfafstetter  # noqa: E402
from hidrorey.nucleo.ingles import TEXTOS  # noqa: E402

fallas = []
claves = set(pfafstetter.FALTAN) | set(informe.QUE_HACER) | {x for v in informe.QUE_HACER.values() for x in v}
claves |= set(informe.QUE_COMPRUEBA) | set(informe.QUE_COMPRUEBA.values())
claves |= {x for p in informe.PALABRAS for x in p} | {q for _, q in informe.COLUMNAS}
claves |= {pfafstetter.BIEN, pfafstetter.REVISAR, pfafstetter.QUIETA}
for ruta in glob.glob(AQUI + "/*.py") + glob.glob(AQUI + "/nucleo/*.py"):
    for n in ast.walk(ast.parse(open(ruta, encoding="utf-8").read())):
        if isinstance(n, ast.Call) and getattr(n.func, "id", "") in ("tr", "tv", "ambos"):
            if isinstance(n.args[0], ast.Constant):
                claves.add(n.args[0].value)
for c in sorted(claves - set(TEXTOS)):
    fallas.append("sin inglés: " + c)
marcas = re.compile(r"%(?:%|\.?\d*[sdfg])")
for a, b in TEXTOS.items():
    if marcas.findall(a) != marcas.findall(b) and "% " not in a.replace("%% ", ""):
        fallas.append("marcas distintas: " + a)
print("\n".join(fallas) or "%d textos, todos en inglés" % len(claves))
sys.exit(bool(fallas))
