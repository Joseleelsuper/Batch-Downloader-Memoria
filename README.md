# Batch-Downloader-Memoria

Memoria del proyecto de mi TFG Batch Downloader. Puedes encontrar el código del proyecto [aquí](https://github.com/joseleelsuper/batch-downloader).

[Descargar la memoria en PDF](memoria.pdf)

## Índice

- [Compilar desde el código fuente](#compilar-desde-el-código-fuente)
- [Licencia](#licencia)
- [Personas](#personas)

## Compilar desde el código fuente

Necesitas Node.js 22.13 o posterior con npm, y una instalación de LaTeX con `latexmk`, `pdflatex`, BibTeX, Latin Modern y el paquete de español de Babel (`babel-spanish`). En Debian o Ubuntu puedes instalar las dependencias de LaTeX con `sudo apt install latexmk texlive-latex-extra texlive-lang-spanish lmodern`.

Clona la rama principal y ejecuta estos comandos desde la raíz del repositorio. Usa Bash (Git Bash en Windows):

```bash
git clone https://github.com/Joseleelsuper/Batch-Downloader-Memoria.git
cd Batch-Downloader-Memoria
npm install --no-save --no-package-lock @mermaid-js/mermaid-cli@12.2.0 @iconify-json/logos @iconify-json/lucide @iconify-json/simple-icons

# 1. Generar los PDF de los diagramas Mermaid.
for fichero in diagrams/*.mmd; do
  nombre=$(basename "$fichero" .mmd)
  npx --no-install mmdc -i "$fichero" -o "img/$nombre.pdf" \
    -c assets/mermaid-config.json \
    --iconPacks @iconify-json/logos @iconify-json/lucide @iconify-json/simple-icons || exit 1
done

# 2. Compilar la memoria, los anexos y la guía de despliegue.
latexmk -pdf -interaction=nonstopmode -halt-on-error -outdir=build \
  memoria.tex anexos.tex coolify-oracle.tex
```

Los resultados quedan en `build/memoria.pdf`, `build/anexos.pdf` y `build/coolify-oracle.pdf`. Si Mermaid CLI no encuentra Chrome, ejecuta `npx --no-install puppeteer browsers install chrome` y repite el paso 1. Si da un error de paquete o de idioma en LaTeX, instala la dependencia indicada en el mensaje y vuelve a compilar.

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
