# Batch-Downloader-Memoria

Memoria del proyecto de mi TFG Batch Downloader. Puedes encontrar el código del proyecto [aquí](https://github.com/joseleelsuper/batch-downloader).

[Descargar la memoria en PDF](memoria.pdf)

## Índice

- [Compilar desde el código fuente](#compilar-desde-el-código-fuente)
- [Verificación de las fuentes](#verificación-de-las-fuentes)
- [Prueba de búsqueda semántica](#prueba-de-búsqueda-semántica)
- [Licencia](#licencia)
- [Personas](#personas)

## Compilar desde el código fuente

Necesitas Node.js 22.13 o posterior con npm, y una instalación de LaTeX con `latexmk`, `pdflatex`, BibTeX, Latin Modern y el paquete de español de Babel (`babel-spanish`). En Debian o Ubuntu puedes instalar las dependencias de LaTeX con `sudo apt install latexmk texlive-latex-extra texlive-lang-spanish lmodern`.

Ejecuta estos tres pasos en Bash (Git Bash en Windows). Mantén abierta la misma terminal.

### 1. Clonar el repositorio e instalar las dependencias de Mermaid

```bash
git clone https://github.com/Joseleelsuper/Batch-Downloader-Memoria.git
cd Batch-Downloader-Memoria
npm install --no-save --no-package-lock @mermaid-js/mermaid-cli@12.2.0 @iconify-json/logos @iconify-json/lucide @iconify-json/simple-icons
```

### 2. Generar los PDF de los diagramas Mermaid

```bash
for fichero in diagrams/*.mmd; do
  nombre=$(basename "$fichero" .mmd)
  npx --no-install mmdc -i "$fichero" -o "img/$nombre.pdf" \
    -c assets/mermaid-config.json \
    --iconPacks @iconify-json/logos @iconify-json/lucide @iconify-json/simple-icons || exit 1
done
```

### 3. Compilar la memoria y los anexos

```bash
latexmk -pdf -interaction=nonstopmode -halt-on-error -outdir=build \
  memoria.tex anexos.tex
```

Los resultados quedan en `build/memoria.pdf` y `build/anexos.pdf`. Si Mermaid CLI no encuentra Chrome, ejecuta `npx --no-install puppeteer browsers install chrome` y repite el paso 2. Si da un error de paquete o de idioma en LaTeX, instala la dependencia indicada en el mensaje y vuelve a compilar.

## Verificación de las fuentes

Desde la raíz de `Batch-Downloader-Memoria`, ejecuta este bloque una vez para clonar el código de la aplicación en una carpeta hermana. Si ya tienes las dos carpetas juntas, pasa al siguiente bloque.

```console
git clone --branch main https://github.com/Joseleelsuper/Batch-Downloader.git ../Batch-Downloader
```

Con Python 3.10 o posterior, el primer comando comprueba que las referencias de los requisitos apuntan a archivos de código y pruebas existentes. El segundo comprueba que el diccionario de datos y los diagramas relacionales coinciden con el esquema guardado.

```console
python tools/generar_trazabilidad.py --application-root ../Batch-Downloader --check
python tools/generar_diseno_datos.py --check
```

## Prueba de búsqueda semántica

Se necesitan Docker con Compose, Python 3.10 o posterior e Internet para preparar las imágenes y el modelo. El ensayo usa la API pública de Core, MySQL y PostgreSQL/pgvector. Los pesos de E5 ocupan unos 1,1 GB. Los scripts solo requieren la biblioteca estándar de Python.

1. Desde la raíz de la memoria, con el clon de la aplicación en la carpeta hermana indicada arriba, prepara el modelo en una carpeta nueva. Para repetir exactamente el código del tribunal, el commit de `main` utilizado es `b4694fb81043cf3dd95e77db63ecf31ea230a53a`.

   ```console
   git -C ../Batch-Downloader checkout --detach b4694fb81043cf3dd95e77db63ecf31ea230a53a
   python tools/preparar_modelo_e5.py ../modelo-e5
   cd ../Batch-Downloader
   ```

2. Ejecuta `.\init-env.ps1` en PowerShell o `sh ./init-env.sh` en Linux y macOS. En el `.env` raíz, pon valores aleatorios independientes en `CORE_API_ADMIN_PASSWORD`, `CORE_API_DOWNLOAD_OWNER_SECRET`, `SCRAPER_INTERNAL_SERVICE_TOKEN` y `SCRAPER_URL_PROTECTION_SECRET`. Para `NOTIFICATION_TOKEN_ENCRYPTION_KEY` usa 32 bytes aleatorios codificados en Base64. La contraseña administrativa exige al menos ocho caracteres, un máximo de 72 bytes UTF-8 y una mayúscula, una minúscula, un dígito y un símbolo. Para una contraseña local válida puedes usar `python -c "import secrets; print('Tf7-' + secrets.token_hex(24))"`. Genera los otros tres secretos por separado con `python -c "import secrets; print(secrets.token_hex(32))"` y la clave Base64 con `python -c "import base64,secrets; print(base64.b64encode(secrets.token_bytes(32)).decode())"`. La prueba funciona con las credenciales de los proveedores de correo y de IA vacías.

3. Usa el nombre de proyecto `tfg-tribunal` para un entorno nuevo y asigna `SEMANTIC_MODELS_VOLUME_NAME=tfg-tribunal-modelo` en el mismo `.env`. Este volumen tiene un nombre explícito en Compose y contiene el modelo de la prueba. Si algún puerto ya está ocupado, cambia el correspondiente valor `*_HOST_PORT` en el `.env` raíz. Desde la raíz de la aplicación ejecuta:

   ```console
   docker compose -p tfg-tribunal up -d --build postgres rabbitmq core-api semantic-service
   docker compose -p tfg-tribunal cp ../modelo-e5/. semantic-service:/models/current
   docker compose -p tfg-tribunal up -d --wait postgres rabbitmq core-api semantic-service
   python ../Batch-Downloader-Memoria/tools/probar_busqueda_semantica.py tfg-tribunal
   ```

4. El script prepara tres fichas en el MySQL aislado mediante el modelo de datos del scraper, ejecuta el indexador y consulta `GET /api/v1/apps` en los modos literal y semántico. Admite un catálogo vacío o las tres fichas de una ejecución anterior. Usa `status=all` para incluir estas fichas sin instaladores. La consulta «custodiar las claves de mis cuentas» debe recuperar únicamente `tfg-cofre` en modo semántico y dar cero resultados literales. La salida muestra las versiones del modelo y del índice y confirma `appliedMode=semantic`. Para detener el entorno conservando sus datos, ejecuta `docker compose -p tfg-tribunal down`.

El modelo de la demostración es `intfloat/multilingual-e5-base`, revisión `d128750597153bb5987e10b1c3493a34e5a4502a`, con licencia MIT. [Ficha y archivos de la revisión elegida](https://huggingface.co/intfloat/multilingual-e5-base/tree/d128750597153bb5987e10b1c3493a34e5a4502a)

## Licencia

Esta memoria está licenciada bajo la licencia Creative Commons Attribution-NonCommercial-NoDerivatives 4.0 International License. Para más información, abre [LICENSE](LICENSE).

<a href="https://creativecommons.org/licenses/by-nc-nd/4.0/">
    <img src="https://mirrors.creativecommons.org/presskit/buttons/88x31/svg/by-nc-nd.svg" alt="BY-NC-ND 4.0" />
</a>

## Personas

### Autor

<table>
    <tr>
        <td align="center">
            <a href="https://joseleelportfolio.vercel.app/">
                <img src="https://github.com/Joseleelsuper.png" width="100px;" alt="José Gallardo"/>
                <br />
                <sub><b>José Gallardo Caballero</b></sub>
            </a>
        </td>
    </tr>
</table>

### Tutores

<table>
    <tr>
        <td align="center">
            <a href="https://github.com/JoseManuelAroca">
                <img src="https://github.com/JoseManuelAroca.png" width="100px;" alt="José Manuel Aroca Fernández"/>
                <br />
                <sub><b>José Manuel Aroca Fernández</b></sub>
            </a>
        </td>
        <td align="center">
            <a href="https://github.com/RodrigoPascual">
                <img src="https://github.com/RodrigoPascual.png" width="100px;" alt="Rodrigo Pascual García"/>
                <br />
                <sub><b>Rodrigo Pascual García</b></sub>
            </a>
        </td>
    </tr>
</table>

---

> Volver al [índice](#índice)
