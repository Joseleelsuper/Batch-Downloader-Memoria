"""Comprueba la estructura y la extensión de la memoria en CI."""

import argparse
import re
import subprocess
from difflib import unified_diff
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
LINEA_ESTRUCTURAL = re.compile(
    r"\\(?:documentclass(?:\[[^]]*\])?\{[^}]+\}|(?:begin|end)\{(?:document|abstract)\}|"
    r"renewcommand\*?\s*\\abstractname\s*\{[^}]+\}|"
    r"(?:include|includeonly|bibliography)\s*\{[^}]+\}|"
    r"(?:maketitle|frontmatter|tableofcontents|listoffigures|listoftables|mainmatter|"
    r"backmatter|appendix)\b)"
)


def estructura(fichero: Path) -> list[str]:
    marcas = []
    for linea in fichero.read_text(encoding="utf-8-sig").splitlines():
        marca = LINEA_ESTRUCTURAL.match(linea.lstrip())
        if marca:
            # La impresión a una o dos caras no cambia la estructura.
            comando = re.sub(r"\[[^]]*\]", "", marca[0])
            marcas.append(comando.replace("{./", "{"))
    return marcas


def comprobar_estructura(plantilla: Path) -> None:
    esperada = estructura(plantilla)
    actual = estructura(ROOT / "memoria.tex")
    if not esperada or esperada != actual:
        diferencias = "\n".join(unified_diff(
            esperada, actual, fromfile="plantilla UBU", tofile="memoria.tex", lineterm=""
        ))
        raise SystemExit(f"La estructura de la memoria no coincide con la plantilla.\n{diferencias}")
    print("La portada, los resúmenes, los índices, los capítulos y la bibliografía siguen la plantilla.")


def comprobar_paginas(pdf: Path) -> None:
    # Los destinos del índice identifican páginas físicas incluso si cambia la numeración.
    toc = pdf.parent / "auxiliares" / pdf.with_suffix(".toc").name
    if not toc.is_file():
        toc = pdf.with_suffix(".toc")
    indice = toc.read_text(encoding="utf-8")
    entradas = re.findall(r"^\\contentsline\s*\{chapter\}\{(.*)\}\{\d+\}\{([^}]+)\}", indice, re.M)
    if not entradas or not entradas[-1][0].startswith("Bibliograf"):
        raise SystemExit("No se encontró la bibliografía al final del índice de capítulos.")

    numeros = [titulo.partition(".")[0] for titulo, _ in entradas[:-1]]
    if numeros != list("1234567"):
        raise SystemExit(f"El índice compilado debe contener los capítulos 1 a 7 en orden: {numeros}")

    salida = subprocess.check_output(["pdfinfo", "-dests", str(pdf)], text=True, encoding="utf-8")
    destinos = {
        nombre: int(pagina)
        for pagina, nombre in re.findall(r'^\s*(\d+)\s+\[[^\]\n]+\]\s+"([^"\n]+)"', salida, re.M)
    }
    paginas = [destinos.get(destino, 0) for _, destino in entradas]
    if any(pagina == 0 for pagina in paginas) or paginas != sorted(set(paginas)):
        raise SystemExit("Los destinos de los capítulos y la bibliografía deben existir y aparecer en orden en el PDF.")

    total = paginas[-1] - paginas[0]
    if total > 45:
        raise SystemExit(f"Los capítulos ocupan {total} páginas y superan el máximo interno de 45.")
    if total > 40:
        print(f"Aviso. Los capítulos ocupan {total} páginas y superan las 40 recomendadas por la UBU.")
    print(f"Los siete capítulos ocupan {total} páginas (páginas físicas {paginas[0]} a {paginas[-1] - 1}).")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("comprobacion", choices=("estructura", "paginas"))
    parser.add_argument("fichero", type=Path, help="plantilla .tex de referencia o PDF recién compilado")
    argumentos = parser.parse_args()
    if argumentos.comprobacion == "estructura":
        comprobar_estructura(argumentos.fichero)
    else:
        comprobar_paginas(argumentos.fichero)
