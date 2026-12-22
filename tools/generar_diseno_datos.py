"""Genera el diccionario y las vistas relacionales del esquema capturado.

No consulta producción ni aplica migraciones. El JSON conserva la procedencia y
los límites del ensayo aislado. Uso: python tools/generar_diseno_datos.py [--check]
"""
from __future__ import annotations

import argparse
import json
import re
from collections import defaultdict
from pathlib import Path

from generar_trazabilidad import path_tex, tex


ROOT = Path(__file__).resolve().parents[1]
VIEWS = [
    ("01_identidad", "Identidad y sesiones", "MySQL", "core_users identity_tokens pending_magic_link_requests pending_magic_link_guard account_deletion_requests SPRING_SESSION SPRING_SESSION_ATTRIBUTES"),
    ("02_bundles", "Bundles y valoraciones", "MySQL", "bundles bundle_items bundle_tags bundle_custom_tags bundle_stars bundle_semantic_source_state"),
    ("03_catalogo", "Catálogo, fuentes y dependencias", "MySQL", "software_apps software_app_tags download_sources resolved_sources linux_install_profiles software_app_dependencies software_app_dependency_versions catalog_counters"),
    ("04_descargas", "Descargas, reservas e inbox del worker", "MySQL", "download_jobs download_job_items download_job_linux_context download_job_storage download_job_transfers download_job_receipts download_job_capacity_guard download_inbox"),
    ("05_pipeline", "Pipeline y resolución", "MySQL", "scrape_runs scraper_work_items scraper_commands scraper_worker_heartbeats scraper_rate_limits resolver_logs"),
    ("06_evidencias", "Inspecciones, propuestas e historial", "MySQL", "installer_absence_verifications manual_installer_inspections website_app_discoveries website_app_discovery_installers software_inclusion_requests user_download_history"),
    ("07_control", "Mensajería, auditoría y control de acceso", "MySQL", "core_inbox_messages core_outbox_events admin_audit_logs identity_auth_attempt_guard identity_auth_attempts"),
    ("08_semantica_apps", "Proyección semántica de aplicaciones", "PostgreSQL", "semantic_documents embedding_models software_embeddings embedding_jobs semantic_index_state semantic_worker_heartbeats"),
    ("09_semantica_bundles", "Proyección semántica de bundles", "PostgreSQL", "bundle_semantic_documents bundle_embeddings bundle_embedding_jobs bundle_index_state"),
    ("10_notificaciones", "Inbox local de notificaciones", "H2", "notification_inbox"),
]


def columns_list(value: str) -> list[str]:
    return [item.strip().strip('"') for item in value.split(",")]


def keys(table: dict, engine: str) -> tuple[list[str], list[list[str]], list[dict]]:
    if engine == "MySQL":
        indexes: dict[str, list] = defaultdict(list)
        for index in table["indexes"]:
            if not index["nonUnique"]:
                indexes[index["name"]].append(index["columnName"])
        primary = indexes.pop("PRIMARY", [])
        grouped: dict[str, list] = defaultdict(list)
        for key in table["foreignKeys"]:
            grouped[key["name"]].append(key)
        foreign = [dict(columns=[r["columnName"] for r in rows],
                        target=rows[0]["referencedTable"],
                        targetColumns=[r["referencedColumn"] for r in rows],
                        onDelete=rows[0]["onDelete"]) for rows in grouped.values()]
        return primary, list(indexes.values()), foreign
    if engine == "H2":
        return table["primaryKey"], [], []
    primary, unique, foreign = [], [], []
    for constraint in table["constraints"]:
        definition = constraint["definition"]
        if constraint["type"] in {"p", "u"}:
            match = re.search(r"\(([^)]+)\)", definition)
            if not match:
                raise ValueError(definition)
            names = columns_list(match[1])
            if constraint["type"] == "p":
                primary = names
            else:
                unique.append(names)
        elif constraint["type"] == "f":
            match = re.fullmatch(r"FOREIGN KEY \(([^)]+)\) REFERENCES ([\w]+)\(([^)]+)\)(.*)", definition)
            if not match:
                raise ValueError(definition)
            delete = re.search(r"ON DELETE (CASCADE|SET NULL|RESTRICT|NO ACTION)", match[4])
            foreign.append(dict(columns=columns_list(match[1]), target=match[2],
                                targetColumns=columns_list(match[3]),
                                onDelete=delete[1] if delete else "NO ACTION"))
    return primary, unique, foreign


def sql_type(column: dict, engine: str) -> str:
    if engine == "H2" and column["type"] == "CHARACTER VARYING":
        return f"VARCHAR({column['size']})"
    return column["type"]


def diagram(tables: dict, selected: list[str], engine: str) -> str:
    included = set(selected)
    for name in selected:
        included.update(key["target"] for key in keys(tables[name], engine)[2])
    lines = ["%% Generado desde data/esquemas_2026-11-06.json; PK y FK, salvo H2 completo.",
             "%% Los nodos externos se repiten para mostrar las FK, sin trasladar su propiedad.",
             "erDiagram", "    direction LR"]
    for name in sorted(included):
        table = tables[name]
        primary, _, foreign = keys(table, engine)
        foreign_columns = {col for key in foreign for col in key["columns"]}
        shown = {column["name"] for column in table["columns"]} if engine == "H2" else set(primary) | foreign_columns
        lines.append(f"    {name} {{")
        for column in table["columns"]:
            col = column["name"]
            if col not in shown:
                continue
            datatype = re.sub(r"[^A-Za-z0-9_]", "_", sql_type(column, engine)).strip("_")
            flags = [flag for flag, yes in (("PK", col in primary), ("FK", col in foreign_columns)) if yes]
            lines.append((f"        {datatype} {col} " + ", ".join(flags)).rstrip())
        lines.append("    }")
    for name in selected:
        table = tables[name]
        primary, unique, foreign = keys(table, engine)
        cols = {col["name"]: col for col in table["columns"]}
        for key in foreign:
            optional = any(cols[c]["nullable"] for c in key["columns"])
            one_child = any(set(key["columns"]) == set(candidate) for candidate in [primary, *unique])
            line = "--" if set(key["columns"]).issubset(primary) else ".."
            parent_end = "|o" if optional else "||"
            child_end = "o|" if one_child else "o{"
            label = ",".join(key["columns"])
            lines.append(f'    {key["target"]} {parent_end}{line}{child_end} {name} : "{label}"')
    return "\n".join(lines) + "\n"


def dictionary(data: dict) -> str:
    tables = [table for store in data["stores"] for table in store["tables"]
              if not table["frameworkMetadata"]]
    columns = sum(len(table["columns"]) for table in tables)
    lines = ["% Generado desde data/esquemas_2026-11-06.json. No editar a mano.",
             r"\subsection{Diccionario de datos}", r"\label{sec:diccionario-datos}",
             f"El inventario recoge los {columns} campos de las {len(tables)} tablas funcionales. PK indica "
             "clave primaria, FK una restricción referencial física y U pertenencia a una "
             "clave única, que puede ser compuesta. Nulo indica si SQL admite NULL. "
             "El JSON conserva además valores predeterminados, expresiones generadas, "
             "índices y restricciones CHECK. No contiene filas de usuarios. "
             "Los cuatro historiales de migración se conservan en el JSON y se omiten aquí."]
    for store in data["stores"]:
        engine = store["engine"]
        heading = r"\textbf{Campo} & \textbf{Tipo SQL} & \textbf{Nulo} & \textbf{Clave}\\\midrule"
        lines.extend([
            r"\begingroup\small\setlength{\tabcolsep}{3pt}",
            r"\begin{longtable}{@{}>{\raggedright\arraybackslash}p{0.42\textwidth}>{\raggedright\arraybackslash}p{0.28\textwidth}p{0.09\textwidth}p{0.12\textwidth}@{}}",
            r"\caption{Diccionario de datos de " + tex(engine) + r".}\\",
            r"\toprule" + heading + r"\endfirsthead",
            r"\toprule\multicolumn{4}{@{}l}{\textbf{" + tex(engine) + r"} (continuación)}\\",
            heading + r"\endhead",
        ])
        for table in store["tables"]:
            if table["frameworkMetadata"]:
                continue
            name = table["name"]
            primary, unique, foreign = keys(table, engine)
            fk_columns = {col for key in foreign for col in key["columns"]}
            u_columns = {col for key in unique for col in key}
            # Mantener cada bloque con su nombre aunque cambie la página.
            title = r"\textbf{" + path_tex(name) + "}"
            full_row = r"\multicolumn{4}{@{}p{\linewidth}@{}}{"
            for index, column in enumerate(table["columns"]):
                if index % 12 == 0:
                    if index:
                        detail = " (continuación)"
                    else:
                        detail = ". " + tex(table["purpose"]) + " Propiedad: " + tex(table["owner"])
                    lines.append(r"\rowcolor{bdFondo}" + full_row + title + detail + r"}\\*")
                col = column["name"]
                flags = [flag for flag, yes in (("PK", col in primary), ("FK", col in fk_columns),
                                                ("U", col in u_columns and col not in primary)) if yes]
                lines.append(path_tex(col) + " & " + path_tex(sql_type(column, engine)) + " & "
                             + ("Sí" if column["nullable"] else "No") + " & "
                             + (", ".join(flags) or "---") + r"\\*")
                if (index + 1) % 12 == 0 and index + 1 < len(table["columns"]):
                    lines[-1] = lines[-1].removesuffix("*")
            for key in foreign:
                lines.append(full_row + "FK " + path_tex(", ".join(key["columns"])) + " a "
                             + path_tex(key["target"]) + " (" + path_tex(", ".join(key["targetColumns"]))
                             + "); borrado " + tex(key["onDelete"]) + r".}\\*")
            if unique:
                lines.append(full_row + "Claves únicas: " + "; ".join(
                    "(" + path_tex(", ".join(columns)) + ")" for columns in unique) + r".}\\*")
            lines[-1] = lines[-1].removesuffix("*")
        lines.append(r"\bottomrule\end{longtable}\endgroup")
    return "\n".join(lines) + "\n"


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true")
    args = parser.parse_args()
    data = json.loads((ROOT / "data/esquemas_2026-11-06.json").read_text(encoding="utf-8"))
    outputs = {ROOT / "tex/fragmentos/diccionario_datos.tex": dictionary(data)}
    view_tex = ["% Generado desde tools/generar_diseno_datos.py. No editar a mano."]
    all_tables = {(s["engine"], t["name"]): t for s in data["stores"] for t in s["tables"]
                  if not t["frameworkMetadata"]}
    covered = []
    for identifier, _title, engine, names in VIEWS:
        tables = {name: table for (kind, name), table in all_tables.items() if kind == engine}
        selected = names.split()
        covered.extend((engine, name) for name in selected)
        outputs[ROOT / f"diagrams/C_Relacional_{identifier}.mmd"] = diagram(tables, selected, engine)
        if identifier in {"07_control", "10_notificaciones"}:
            continue
        view_tex.extend([
            r"\clearpage\begin{landscape}",
            r"\begin{figure}[p]\centering",
            r"\includegraphics[width=0.98\linewidth,height=0.88\textheight,keepaspectratio]{C_Relacional_" + identifier + ".pdf}",
            r"\caption{Modelo relacional de " + _title[0].lower() + tex(_title[1:]) + ".}",
            r"\label{fig:relacional-" + identifier.replace("_", "-") + "}",
            r"\end{figure}\end{landscape}",
        ])
    # Las dos vistas estrechas se leen juntas, sin sugerir relaciones entre motores.
    view_tex.extend([
        r"\clearpage\begin{figure}[p]\centering",
        r"\begin{minipage}{.41\linewidth}\centering",
        r"\includegraphics[width=\linewidth]{C_Relacional_07_control.pdf}",
        r"\caption{Mensajería, auditoría y control de acceso en MySQL.}\label{fig:relacional-07-control}",
        r"\end{minipage}\hfill",
        r"\begin{minipage}{.54\linewidth}\centering",
        r"\includegraphics[width=\linewidth]{C_Relacional_10_notificaciones.pdf}",
        r"\caption{Registro local de notificaciones en H2.}\label{fig:relacional-10-notificaciones}",
        r"\end{minipage}\end{figure}\clearpage",
    ])
    outputs[ROOT / "tex/fragmentos/modelo_relacional.tex"] = "\n".join(view_tex) + "\n"
    if len(covered) != len(set(covered)) or set(covered) != set(all_tables):
        raise SystemExit("Las vistas no cubren cada tabla funcional exactamente una vez.")
    if len(all_tables) != data["functionalTables"] or sum(len(t["columns"]) for t in all_tables.values()) != data["functionalColumns"]:
        raise SystemExit("El inventario no coincide con sus recuentos.")
    for (engine, name), table in all_tables.items():
        primary, unique, foreign = keys(table, engine)
        columns = {col["name"] for col in table["columns"]}
        if not primary or len(columns) != len(table["columns"]):
            raise SystemExit(f"Clave primaria ausente o campos duplicados: {name}")
        used = set(primary) | {c for key in unique for c in key} | {c for key in foreign for c in key["columns"]}
        if used - columns:
            raise SystemExit(f"Clave con campos desconocidos: {name}")
        for key in foreign:
            target = all_tables[(engine, key["target"])]
            if set(key["targetColumns"]) - {col["name"] for col in target["columns"]}:
                raise SystemExit(f"Destino de FK desconocido: {name}")
    for path, content in outputs.items():
        if args.check:
            if not path.exists() or path.read_text(encoding="utf-8") != content:
                raise SystemExit(f"Salida desactualizada: {path.relative_to(ROOT)}")
        else:
            path.write_text(content, encoding="utf-8", newline="\n")
    print(f"{len(all_tables)} tablas, {data['functionalColumns']} campos y {len(VIEWS)} vistas coherentes.")
    print("Verifica referencias del snapshot; no ejecuta migraciones ni comprueba producción.")


if __name__ == "__main__":
    main()
