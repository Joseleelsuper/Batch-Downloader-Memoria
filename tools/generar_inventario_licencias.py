"""Cruza los lockfiles y los metadatos resueltos del corte entregado."""
from __future__ import annotations

import argparse
import csv
import json
import re
from pathlib import Path
from xml.etree import ElementTree as ET

ROOT = Path(__file__).resolve().parents[1]
COLUMNS = ("ecosistema", "componente", "version", "uso", "licencia_declarada", "evidencia")
PRIMARY_LICENSES = {
    ("Maven", "com.h2database:h2", "2.3.232"): (
        "MPL-2.0 OR EPL-1.0", "https://h2database.com/html/license.html",
    ),
    ("Maven", "org.bouncycastle:bcprov-jdk18on", "1.86"): (
        "Bouncy Castle License (tipo MIT)", "https://www.bouncycastle.org/license.html",
    ),
    ("Python", "batch-downloader-semantic-service", "0.1.0"): (
        "GNU GPLv3", "https://github.com/Joseleelsuper/Batch-Downloader/blob/7312133167d2bca3eb39a85c60402f07fa2cf3cc/LICENSE",
    ),
}


def load(path: Path):
    return json.loads(path.read_text(encoding="utf-8-sig"))


def csv_cell(value: object) -> object:
    """Fuerza texto en celdas que una hoja de cálculo podría evaluar."""
    if isinstance(value, str) and re.match(r"[\s\ufeff]*[=+@＝＋－＠\t\r\n-]", value):
        return "'" + value
    return value


def npm_rows(application: Path):
    for label, lock in (
        ("Frontend", application / "services/webapp/src/main/resources/frontend/package-lock.json"),
        ("Calidad y contratos", application / "scripts/quality/package-lock.json"),
    ):
        for path, meta in load(lock)["packages"].items():
            if not path:
                continue
            name = meta.get("name", path.rsplit("node_modules/", 1)[-1])
            version = meta["version"]
            yield (
                "npm", name, version, label + (" (desarrollo)" if meta.get("dev") else ""),
                meta.get("license", ""), meta.get("resolved", str(lock.relative_to(application))),
            )


def python_rows(captures: Path):
    for path in sorted(captures.glob("*.json")):
        for package in load(path)["installed"]:
            meta = package["metadata"]
            name, version = meta["name"], meta["version"]
            classifiers = [
                classifier.split(" :: ")[-1]
                for classifier in meta.get("classifier", []) if classifier.startswith("License :: ")
            ]
            raw_license = (meta.get("license") or "").strip()
            license_name = (
                meta.get("license_expression") or (raw_license if len(raw_license) < 180 else "")
                or ", ".join(classifiers)
            )
            material = ", ".join(meta.get("license_file", []))
            evidence = f"METADATA de {name}-{version}"
            if material:
                evidence += f" ({material})"
            yield "Python", name, version, path.stem, license_name, evidence


def pom_path(repository: Path, group: str, artifact: str, version: str) -> Path:
    return repository.joinpath(*group.split("."), artifact, version, f"{artifact}-{version}.pom")


def maven_license(repository: Path, pom: Path) -> tuple[str, str]:
    repository = repository.resolve()
    ns = {"m": "http://maven.apache.org/POM/4.0.0"}
    checked = set()
    while True:
        pom = pom.resolve()
        if not pom.is_relative_to(repository):
            raise SystemExit(f"POM fuera del repositorio Maven: {str(pom)!r}")
        if pom in checked or not pom.is_file():
            break
        checked.add(pom)
        project = ET.parse(pom).getroot()
        licenses = project.findall("m:licenses/m:license", ns)
        if licenses:
            names = [item.findtext("m:name", "", ns).strip() for item in licenses]
            urls = [item.findtext("m:url", "", ns).strip() for item in licenses]
            evidence = " | ".join([str(pom.relative_to(repository)), *filter(None, urls)])
            return " | ".join(filter(None, names)), evidence
        parent = project.find("m:parent", ns)
        if parent is None:
            break
        group, artifact, version = (
            parent.findtext(f"m:{key}", "", ns) for key in ("groupId", "artifactId", "version")
        )
        pom = pom_path(repository, group, artifact, version)
    return "", ""


def maven_rows(trees: Path, repository: Path):
    modules = (
        "shared/java-contracts", "services/core-api", "services/download-worker",
        "services/notification-service", "services/translation-service",
    )
    for module in modules:
        tree = load(trees / module / "target/dependency-tree.json")
        pending = list(tree.get("children", []))
        while pending:
            node = pending.pop()
            pending.extend(node.get("children", []))
            group, artifact, version = (node[key] for key in ("groupId", "artifactId", "version"))
            name = f"{group}:{artifact}"
            if group == "es.ubu.batchdownloader":
                license_name, evidence = "GPLv3", "LICENSE del repositorio de la aplicación"
            else:
                license_name, evidence = maven_license(repository, pom_path(repository, group, artifact, version))
            yield "Maven", name, version, f"{module} ({node.get('scope', 'compile')})", license_name, evidence


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    for flag in ("application", "pip-metadata", "maven-trees", "maven-repository"):
        parser.add_argument(f"--{flag}", type=Path, required=True)
    args = parser.parse_args()
    with (ROOT / "data/licencias_recursos.csv").open(encoding="utf-8", newline="") as resource:
        fixed_rows = [tuple(row[field] for field in COLUMNS) for row in csv.DictReader(resource)]
    source_rows = [
        *fixed_rows, *npm_rows(args.application), *python_rows(args.pip_metadata),
        *maven_rows(args.maven_trees, args.maven_repository),
    ]
    rows = set()
    for kind, name, version, use, license_name, evidence in source_rows:
        if not license_name:
            license_name, evidence = PRIMARY_LICENSES.get((kind, name, version), ("", evidence))
        rows.add((kind, name, version, use, license_name, evidence))
    with (ROOT / "data/inventario_licencias.csv").open("w", encoding="utf-8", newline="") as handle:
        writer = csv.writer(handle)
        writer.writerow(COLUMNS)
        writer.writerows([csv_cell(value) for value in row] for row in sorted(rows))
    missing = sorted({(kind, name, version) for kind, name, version, _, license_name, _ in rows if not license_name})
    print(f"{len(rows)} registros; {len(missing)} componentes sin declaración en sus metadatos.")
    for kind, name, version in missing:
        print(kind, name, version)


if __name__ == "__main__":
    main()
