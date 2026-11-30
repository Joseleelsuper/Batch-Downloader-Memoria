# Batch-Downloader-Memoria

Memoria del proyecto de mi TFG Batch Downloader. Puedes encontrar el código del proyecto [aquí](https://github.com/joseleelsuper/batch-downloader).

[Descargar la memoria en PDF](memoria.pdf)

## Índice

- [Compilar desde el código fuente](#compilar-desde-el-código-fuente)
- [Verificación de las fuentes](#verificación-de-las-fuentes)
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

La trazabilidad de los 74 requisitos está en `data/trazabilidad_requisitos.json`.
La captura del esquema de noviembre está en `data/esquemas_2026-11-06.json`.
Incluye el contraste aislado de Flyway V29 y recoge 57 tablas funcionales y 501 campos.
Sus límites y versiones se conservan en el propio fichero. Los estados de
verificación de requisitos son una evaluación explícita; no se deducen de que
exista una prueba o un fichero.

El inventario de licencias de la entrega está en `data/inventario_licencias.csv`.
`data/licencias_recursos.csv` recoge los recursos, los servicios externos y las
imágenes de infraestructura. Para repetir el cruce de dependencias, consulta
las opciones de `python tools/generar_inventario_licencias.py --help`.

Con Python 3.10 o posterior, las siguientes órdenes comprueban las referencias
y los documentos generados. Sustituye `RUTA_APLICACION` por el checkout del
repositorio de la aplicación:

```console
python tools/generar_trazabilidad.py --application-root "RUTA_APLICACION" --check
python tools/generar_diseno_datos.py --check
```

Sin `--check`, las órdenes regeneran sus tablas TeX y las vistas relacionales
Mermaid. No ejecutan las suites ni aplican migraciones. Los diagramas E/R usan
`assets/mermaid-pdf-config.json`, al igual que los diagramas de diseño revisados
en noviembre; los demás conservan `assets/mermaid-config.json`. Sus PDF vectoriales se generaron con Mermaid CLI
11.12.0 y deben actualizarse junto con la fuente `.mmd` correspondiente.

Los borradores PDF se compilan con un entorno LaTeX que incluya `latexmk`:

```console
latexmk -pdf -outdir=build memoria.tex
latexmk -pdf -outdir=build anexos.tex
```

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
