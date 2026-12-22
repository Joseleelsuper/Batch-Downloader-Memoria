"""Genera la matriz de requisitos sin convertir referencias en pruebas ejecutadas.

Uso: python tools/generar_trazabilidad.py --application-root RUTA [--check]
Los estados son una evaluación explícita del autor, no se deducen de que exista
un fichero. La comprobación automática valida cobertura, referencias y salida.
"""
from __future__ import annotations

import argparse
import json
import re
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]


def tex(value: str) -> str:
    """Escapa prosa; las rutas se escriben por separado con path."""
    replacements = {"&": r"\&", "%": r"\%", "_": r"\_", "#": r"\#"}
    return "".join(replacements.get(char, char) for char in value)


def path_tex(value: str) -> str:
    """Permite partir rutas y CamelCase sin insertar guiones en los nombres."""
    chunks = []
    for index, char in enumerate(value):
        if index and char.isupper() and value[index - 1].islower():
            chunks.append(r"\allowbreak ")
        chunks.append(tex(char))
        if char in "/._-,()":
            chunks.append(r"\allowbreak ")
    return r"\texttt{" + "".join(chunks) + "}"


def generate(data: dict) -> str:
    lines = [
        "% Generado desde data/trazabilidad_requisitos.json. No editar a mano.",
        r"\subsection{Referencias de implementación y pruebas}",
        r"Cada fila cuenta los ficheros de código y pruebas citados por grupo. "
        r"Las rutas completas se conservan en \path{data/trazabilidad_requisitos.json}. "
        r"Una referencia permite localizar una prueba y no acredita su ejecución.",
        r"\begingroup\small\setlength{\tabcolsep}{4pt}",
        r"\begin{longtable}{@{}lp{.56\linewidth}rr@{}}",
        r"\caption{Referencias de implementación y pruebas por grupo.}\\",
        r"\toprule\textbf{Grupo} & \textbf{Funcionalidad} & \textbf{Código} & \textbf{Pruebas}\\\midrule\endhead",
    ]
    for group in data["groups"]:
        anchor = r"\hypertarget{traza-" + group["id"] + "}{" + group["id"] + "}"
        lines.append(" & ".join((anchor, tex(group["title"]), str(len(group["code"])),
                                 str(len(group["tests"])))) + r"\\")
    lines.extend([r"\bottomrule\end{longtable}", r"\textbf{Límites de la evidencia por grupo}\par"])
    for group in data["groups"]:
        if group.get("limit"):
            lines.append(r"\noindent\textbf{" + group["id"] + "}. " + tex(group["limit"]) + r"\par")
    lines.append(r"\endgroup")

    lines.extend([
        r"\subsection{Matriz completa}",
        r"Cada identificador de grupo enlaza con la tabla anterior. "
        r"El balance distingue los requisitos verificados (V), parciales (P) y retirados (R).",
        r"\begin{center}\small",
        r"\begin{tabular}{@{}lrrr@{}}\toprule Tipo & V & P & R\\\midrule",
    ])
    for prefix, title in (("RF-", "Funcionales"), ("RNF-", "No funcionales")):
        states = [item["status"] for item in data["requirements"] if item["id"].startswith(prefix)]
        lines.append(title + " & " + " & ".join(str(states.count(state)) for state in "VPR") + r"\\")
    lines.extend([
        r"\bottomrule\end{tabular}\end{center}",
        r"\begingroup\small\setlength{\tabcolsep}{3pt}",
        r"\begin{longtable}{@{}p{0.14\textwidth}p{0.14\textwidth}p{0.12\textwidth}>{\raggedright\arraybackslash}p{0.51\textwidth}@{}}",
        r"\caption{Requisitos, casos de uso y alcance de la verificación.}\label{tabla:trazabilidad-requisitos}\\",
        r"\toprule\textbf{Requisito} & \textbf{CU} & \textbf{Grupo} & \textbf{Estado y alcance comprobado}\\\midrule",
        r"\endfirsthead",
        r"\toprule\textbf{Requisito} & \textbf{CU} & \textbf{Grupo} & \textbf{Estado y alcance comprobado}\\\midrule",
        r"\endhead",
    ])
    colors = {"V": "bdMar", "P": "bdOcre", "R": "bdLinea"}
    for item in data["requirements"]:
        cases = ", ".join(case.removeprefix("CU-") for case in item["useCases"]) or "---"
        groups = ", ".join(r"\hyperlink{traza-" + group + "}{" + group + "}"
                           for group in item["groups"]) or "---"
        lines.append(tex(item["id"]) + " & " + cases + " & " + groups
                     + r" & \textcolor{" + colors[item["status"]] + r"}{\textbf{"
                     + tex(item["status"]) + "}}. " + tex(item["assessment"]) + r"\\")
    lines.extend([r"\bottomrule\end{longtable}\endgroup", ""])
    return "\n".join(lines)


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--application-root", type=Path, required=True)
    parser.add_argument("--check", action="store_true")
    args = parser.parse_args()
    data = json.loads((ROOT / "data/trazabilidad_requisitos.json").read_text(encoding="utf-8"))
    source = (ROOT / "tex/B_Requisitos.tex").read_text(encoding="utf-8")
    definitions = []
    for label in ("tabla:requisitos-funcionales", "tabla:requisitos-no-funcionales"):
        table = source.split(r"\label{" + label + "}", 1)[1].split(r"\end{longtable}", 1)[0]
        definitions.extend(re.findall(r"^(RF-\d+|RNF-\d+) & ", table, re.M))
    expected = [f"RF-{number:02d}" for number in range(1, 48)]
    expected += [f"RNF-{number:02d}" for number in range(1, 28)]
    actual = [item["id"] for item in data["requirements"]]
    if definitions != expected or actual != expected:
        raise SystemExit("Los requisitos deben aparecer exactamente una vez y en el orden RF/RNF.")
    group_ids = [group["id"] for group in data["groups"]]
    if len(set(group_ids)) != len(group_ids):
        raise SystemExit("Hay grupos duplicados.")
    for group in data["groups"]:
        for path in group["code"] + group["tests"]:
            target = args.application_root / path
            if not target.resolve().is_relative_to(args.application_root.resolve()) or not target.is_file():
                raise SystemExit(f"Referencia inexistente o fuera del repositorio: {path}")
    for item in data["requirements"]:
        if item["status"] not in {"V", "P", "R"} or not item["assessment"]:
            raise SystemExit(f"Estado o evaluación inválidos: {item['id']}")
        if set(item["groups"]) - set(group_ids):
            raise SystemExit(f"Grupo desconocido en {item['id']}")
        if any(not re.fullmatch(r"CU-(0[1-9]|1[0-5])", case) for case in item["useCases"]):
            raise SystemExit(f"Caso de uso desconocido en {item['id']}")
        if item["status"] != "R" and not item["groups"]:
            raise SystemExit(f"Requisito vigente sin referencias: {item['id']}")
    output = ROOT / "tex/fragmentos/trazabilidad_requisitos.tex"
    rendered = generate(data)
    if args.check:
        if not output.exists() or output.read_text(encoding="utf-8") != rendered:
            raise SystemExit("La matriz generada no coincide con los datos.")
    else:
        output.write_text(rendered, encoding="utf-8", newline="\n")
    print(f"74 requisitos y {len(group_ids)} grupos coherentes; referencias existentes.")
    print("Esta comprobación no ejecuta las pruebas ni certifica sus resultados.")


if __name__ == "__main__":
    main()
