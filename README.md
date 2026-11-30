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

Desde la raíz de `Batch-Downloader-Memoria`, ejecuta este bloque una vez para clonar el código de la aplicación en una carpeta hermana. Si ya tienes las dos carpetas juntas, pasa al siguiente bloque.

```console
git clone https://github.com/Joseleelsuper/Batch-Downloader.git
```

Con Python 3.10 o posterior, el primer comando comprueba que las referencias de los requisitos apuntan a archivos de código y pruebas existentes. El segundo comprueba que el diccionario de datos y los diagramas relacionales coinciden con el esquema guardado.

```console
python tools/generar_trazabilidad.py --application-root ../Batch-Downloader --check
python tools/generar_diseno_datos.py --check
```

Con `latexmk` instalado y las figuras disponibles en `img/`, estos comandos generan `build/memoria.pdf` y `build/anexos.pdf`.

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
