"""Prueba de extremo a extremo del anexo D. Ejecutar desde el clon de la aplicación."""
import argparse
import getpass
import json
import os
import subprocess
import time
from http.cookiejar import CookieJar
from urllib.parse import urlencode
from urllib.request import HTTPCookieProcessor, Request, build_opener

from preparar_modelo_e5 import MODEL, REVISION


APPS = {
    "tfg-cofre": ("Cofre", "Administrador de contraseñas que almacena credenciales cifradas y protege los accesos personales."),
    "tfg-onda": ("Onda", "Editor de audio para mezclar música, recortar grabaciones y ajustar el volumen de varias pistas."),
    "tfg-lente": ("Lente", "Editor de fotografía para corregir el color, ajustar el brillo y recortar imágenes."),
}
QUERY = "custodiar las claves de mis cuentas"
EXPECTED = "tfg-cofre"


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("proyecto", help="Nombre del proyecto Docker Compose de la prueba")
    parser.add_argument("--usuario", default="admin", help="Usuario administrador de esa instalación")
    args = parser.parse_args()
    compose = ["docker", "compose", "-p", args.proyecto]
    address = subprocess.check_output([*compose, "port", "core-api", "8080"], text=True).strip()
    if not address.startswith("127.0.0.1:"):
        raise SystemExit("La prueba requiere que Core esté publicado en 127.0.0.1.")
    root = f"http://{address}/api/v1"
    client = build_opener(HTTPCookieProcessor(CookieJar()))

    def api(path, body=None, headers=None):
        data = json.dumps(body).encode("utf-8") if body is not None else None
        request = Request(root + path, data=data, headers={"Content-Type": "application/json", **(headers or {})})
        with client.open(request, timeout=60) as response:
            return json.load(response)

    def post(path, body):
        csrf = api("/auth/csrf")
        return api(path, body, {csrf["headerName"]: csrf["token"]})

    catalog = api("/apps?status=all")
    existing = {app["slug"] for app in catalog["data"]}
    if catalog["total"] != len(existing) or existing - APPS.keys():
        raise SystemExit("Usa el catálogo vacío de un proyecto Compose independiente para esta prueba.")
    if existing != APPS.keys():
        password = os.environ.get("TFG_PRUEBA_PASSWORD") or getpass.getpass("Contraseña del administrador local: ")
        post("/admin/auth/login", {"username": args.usuario, "password": password})
        for slug, (name, description) in APPS.items():
            if slug not in existing:
                post("/admin/apps", {"slug": slug, "name": name, "description": description})

    subprocess.run([*compose, "run", "--build", "--no-deps", "--rm", "-T",
                    "semantic-indexer", "python", "-m", "app.indexer"], check=True)

    def search(mode):
        return api("/apps?" + urlencode({"query": QUERY, "status": "all", "searchMode": mode}))

    literal = search("lexical")
    # El proceso HTTP carga los pesos en su primera consulta. Core puede conservar
    # durante unos segundos la respuesta de degradación de ese primer intento.
    deadline = time.monotonic() + 90
    while True:
        result = search("semantic")
        if result["appliedMode"] == "semantic" or time.monotonic() >= deadline:
            break
        time.sleep(5)
    found = [app["slug"] for app in result["data"]]
    report = {
        "query": QUERY, "expected": EXPECTED, "results": found, "lexicalTotal": literal["total"],
        **{key: result.get(key) for key in ("requestedMode", "appliedMode", "modelVersion", "indexVersion", "degradedReason")},
    }
    print(json.dumps(report, ensure_ascii=False, indent=2))
    if (EXPECTED not in found or literal["total"] != 0
            or result["requestedMode"] != "semantic" or result["appliedMode"] != "semantic"
            or result.get("modelVersion") != f"{MODEL}@{REVISION}"
            or not result.get("indexVersion") or result.get("degradedReason")):
        raise SystemExit("La respuesta del catálogo no cumple los criterios de la demostración.")


if __name__ == "__main__":
    main()
