# Batch-Downloader-Memoria

Memoria del proyecto de mi TFG Batch Downloader. Puedes encontrar el código del proyecto [aquí](https://github.com/joseleelsuper/batch-downloader).

La raíz de `build/` contiene solo PDF. `latexmk` guarda los índices, la bibliografía y los registros de compilación en `build/auxiliares/`. Para conservar los enlaces entre ambos documentos, guárdalos juntos con los nombres `memoria.pdf` y `anexos.pdf`.

En el paquete de entrega, las carpetas `Batch-Downloader` y `Batch-Downloader-Memoria` contienen las fuentes de la aplicación y de los documentos. Al descomprimirlo, ya se dispone de las figuras en PDF. Para recompilar sin modificarlas basta con el paso 3 desde el directorio de la memoria. Los dos primeros pasos permiten regenerarlas si se modifican los archivos de `diagrams/`. Las configuraciones de Mermaid y Puppeteer se guardan en `assets/`. Los tres bocetos antiguos de `diagrams/bocetos/` quedan fuera del bucle de generación.

## Índice

- [Compilar desde el código fuente](#compilar-desde-el-código-fuente)
- [Verificación de las fuentes](#verificación-de-las-fuentes)
- [Ensayos del 21 de diciembre de 2026](#ensayos-del-21-de-diciembre-de-2026)
- [Demostración histórica de tres fichas](#demostración-histórica-de-tres-fichas)
- [Licencia](#licencia)
- [Personas](#personas)

## Compilar desde el código fuente

Necesitas Node.js 22.13 o posterior con npm, y una instalación de LaTeX con `latexmk`, `pdflatex`, BibTeX, Latin Modern y el paquete de español de Babel (`babel-spanish`). En Debian o Ubuntu puedes instalar las dependencias de LaTeX con `sudo apt install latexmk texlive-latex-extra texlive-lang-spanish lmodern`.

Ejecuta estos tres pasos en Bash (Git Bash en Windows). Mantén abierta la misma terminal.

### 1. Clonar el repositorio e instalar las dependencias de Mermaid

Si ya has descomprimido el paquete, omite la orden de clonado y sitúate en el directorio que contiene ambas carpetas.

```bash
git clone https://github.com/Joseleelsuper/Batch-Downloader-Memoria.git
cd Batch-Downloader-Memoria
npm install --no-save --no-package-lock @mermaid-js/mermaid-cli@12.2.0 @iconify-json/logos @iconify-json/lucide @iconify-json/simple-icons
```

### 2. Generar los PDF de Mermaid y TikZ

```bash
for fichero in diagrams/*.mmd; do
  nombre=$(basename "$fichero" .mmd)
  npx --no-install mmdc -i "$fichero" -o "img/$nombre.pdf" \
    -c assets/configuracion_mermaid.json \
    --iconPacks @iconify-json/logos @iconify-json/lucide @iconify-json/simple-icons || exit 1
done

latexmk -pdf -interaction=nonstopmode -halt-on-error -outdir=build diagrams/*.tex || exit 1
for fichero in diagrams/*.tex; do
  nombre=$(basename "$fichero" .tex)
  cp "build/$nombre.pdf" "img/$nombre.pdf"
done
```

### 3. Compilar la memoria y los anexos

```bash
latexmk -pdf -interaction=nonstopmode -halt-on-error -outdir=build \
  memoria.tex anexos.tex
```

Los resultados quedan en `build/memoria.pdf` y `build/anexos.pdf`. Al abrir el repositorio en VS Code, LaTeX Workshop utiliza una copia de trabajo del PDF en `build/auxiliares/` junto a los datos de SyncTeX. La configuración de `.latexmkrc` publica el PDF en `build/`.

Los diagramas de secuencia comparten `diagrams/secuencia.tikz`. Los SVG de `img/` son copias para consulta, mientras que LaTeX incluye los PDF. Para actualizar un SVG de Mermaid, cambia la extensión de salida de `mmdc`. Para un diagrama en TikZ puedes utilizar `pdftocairo -svg img/nombre.pdf img/nombre.svg`.

Si Mermaid CLI no encuentra Chrome, ejecuta `npx --no-install puppeteer browsers install chrome` y repite el paso 2. Si da un error de paquete o de idioma en LaTeX, instala la dependencia indicada en el mensaje y vuelve a compilar.

## Verificación de las fuentes

La matriz B.10 recoge también el generador de entornos de la revisión local `f7264978`. Usa una carpeta con esa revisión o una que la incluya al ejecutar `generar_trazabilidad.py`. Mientras el cambio siga siendo local, un clon de la rama pública por sí solo carece de esas rutas. Si tienes los repositorios en directorios distintos, sustituye `../Batch-Downloader` por la ruta de la aplicación.

La copia de la aplicación incluida en el paquete permite ejecutar las verificaciones sin clonar ningún repositorio. Cuando el cambio del generador esté disponible en la rama pública, también se podrá obtener desde la raíz de la memoria con este comando.

```console
git clone --branch main https://github.com/Joseleelsuper/Batch-Downloader.git ../Batch-Downloader
```

Con Python 3.10 o posterior y Poppler, el primer comando comprueba que las referencias de los requisitos apuntan a archivos de código y pruebas existentes. El segundo comprueba que el diccionario de datos y los diagramas relacionales coinciden con el esquema guardado. El tercero usa los destinos del PDF para contar las páginas de los siete capítulos. La guía y las preguntas frecuentes recomiendan 40 páginas. El control de la memoria avisa a partir de 41 y rechaza más de 45.

```console
python tools/generar_trazabilidad.py --application-root ../Batch-Downloader --check
python tools/generar_diseno_datos.py --check
python tools/comprobar_memoria.py paginas build/memoria.pdf
```

## Ensayos del 21 de diciembre de 2026

Los registros de [data/ensayo_2026_12](data/ensayo_2026_12) separan la observación de la web pública, la búsqueda sobre un índice local, nueve lotes de Windows y las pruebas de componentes. La revisión de la aplicación fue `22d160b1a93d67a99043ebdc5d0f96d0ee9f311f`. La revisión `9bbbac8` de la memoria fijó las 30 consultas y los 16 instaladores antes de las mediciones. El cambio del generador de entornos se ensayó por separado en `f72649786f8598ef8e47b6b18b0a6bf909754195` y se documenta en D.4 y F.11.

### Comprobar los resultados sin conexión

Las nueve herramientas de demostración y ensayo están en `Batch-Downloader/scripts/tfg/`. Los datos se conservan en esta memoria. Con las carpetas de la entrega una junto a la otra, ejecuta desde la raíz de la memoria con Python 3.10 o posterior. Solo se utiliza la biblioteca estándar.

```console
python ../Batch-Downloader/scripts/tfg/resumir_ensayos.py
```

Si las carpetas están separadas, sustituye `../Batch-Downloader` por la ruta de la aplicación y añade `--datos data/ensayo_2026_12` al comando anterior. Las herramientas de medición y diagnóstico también aceptan `--datos` con la ruta a esa carpeta. Cada archivo de descarga identifica la ronda y el tamaño del lote. Por ejemplo, `ronda_02_tamano_05.json` corresponde a la segunda ronda de cinco aplicaciones. El lector admite los nombres anteriores y detecta si hay dos archivos para el mismo lote.

El programa coteja los identificadores, las primeras posiciones, las revisiones, la cobertura y las fuentes de las tres rondas. Calcula aciertos por grupo y modo, respuestas vacías, errores y respaldos, recuperaciones por aplicación y los tiempos de cada fase. Conserva los valores ausentes. Los JSON incluyen las huellas de los archivos verificados. Los ZIP, los instaladores, las direcciones firmadas y los datos de sesión quedan fuera de la entrega.

### Repetir las mediciones en una instancia de prueba

Para crear registros nuevos hacen falta el catálogo, las mismas fuentes identificadas en `muestra.json` y una copia aislada de la aplicación. La entrega permite recalcular los resultados sin una copia de las bases de datos. Una nueva importación del catálogo puede cambiar los identificadores, las versiones de los archivos y los resultados de la búsqueda. No se debe mezclar con las rondas originales.

1. Conserva `Batch-Downloader/` con las herramientas de la entrega. Desde la memoria, prepara un clon independiente de la revisión ensayada en `../Batch-Downloader-pruebas/`. Los programas verifican con Git que el directorio de trabajo corresponde a esa revisión y está limpio.

   ```console
   git clone https://github.com/Joseleelsuper/Batch-Downloader.git ../Batch-Downloader-pruebas
   git -C ../Batch-Downloader-pruebas checkout --detach 22d160b1a93d67a99043ebdc5d0f96d0ee9f311f
   ```

   Utiliza los iniciadores de esa revisión en `scripts/`, define credenciales propias y asigna puertos libres en la interfaz local y un nombre de volumen de modelos exclusivo en `SEMANTIC_MODELS_VOLUME_NAME`. Usa un nombre de proyecto nuevo con prefijo `tfg-` en todas las llamadas a Compose. Mantén detenido el planificador del scraper.
2. Prepara E5 con `python ../Batch-Downloader/scripts/tfg/preparar_modelo_e5.py ../modelo-e5` desde la carpeta de la memoria. Inicializa los servicios de la aplicación, importa solo el catálogo de prueba y copia el modelo en `/models/current`. Sigue D.5 para preparar los servicios. El paso siguiente genera el índice y comprueba su cobertura. La web y el servicio semántico deben pertenecer al mismo proyecto.
3. Desde la raíz de la memoria, entra en el clon de prueba y crea una carpeta de salida nueva. El script excluye de la comparación las cuatro solicitudes de control. Para evaluar el ejemplo de NordPass consulta después el servicio interno dentro de su contenedor.

   ```console
   cd ../Batch-Downloader-pruebas
   mkdir ../mediciones
   docker compose -p tfg-pruebas run --rm --no-deps -T semantic-indexer python -m app.indexer
   python ../Batch-Downloader/scripts/tfg/medir_busqueda.py tfg-pruebas ../mediciones/busqueda.json
   python ../Batch-Downloader/scripts/tfg/diagnostico_nordpass.py tfg-pruebas ../mediciones/busqueda.json
   ```

   El segundo programa genera `nordpass.json` al lado de los resultados. Para las tres formulaciones de la primera necesidad compara la posición de NordPass antes y después de aplicar el umbral del modelo. El valor alternativo afecta solo a las peticiones de diagnóstico. El control de respaldo que se describe al final de F.9 se hizo por separado tras las tres rondas de descargas.

4. Para repetir las descargas se requiere un único trabajador sin otros encargos, acceso a las webs de los editores y las tres colecciones oficiales `tfg-windows-1`, `tfg-windows-5` y `tfg-windows-10` con las aplicaciones de cada lote. El script comprueba la composición y fija la fuente de cada solicitud. Guarda una instantánea de los metadatos de las fuentes antes de la primera ronda. Ejecuta el siguiente comando una vez para cada ronda, cambiando el segundo argumento por `2` y `3` después de reponer el estado de la muestra según F.10. Cada ronda genera tráfico de descarga real.

   ```console
   python ../Batch-Downloader/scripts/tfg/medir_descargas.py tfg-pruebas 1 ../mediciones/descargas
   ```

5. Copia `consultas.json` y `muestra.json` desde `../Batch-Downloader-Memoria/data/ensayo_2026_12/` a `../mediciones/`. Desde el clon de prueba, utiliza `python ../Batch-Downloader/scripts/tfg/resumir_ensayos.py --datos ../mediciones`. Conserva por separado los resultados de cada ejecución.

Para repetir la navegación controlada de F.8, desde la raíz del clon de prueba en Bash y con la imagen del scraper construida, ejecuta el siguiente bloque. El navegador recibe tres páginas de prueba sin acceso a Internet.

```bash
imagen=$(docker compose -p tfg-pruebas images -q scraper-api)
docker run --rm --network none --entrypoint python -i "$imagen" - < ../Batch-Downloader/scripts/tfg/probar_navegacion_scraper.py
```

## Demostración histórica de tres fichas

Se necesitan Docker con Compose, Python 3.10 o posterior e Internet para preparar las imágenes y el modelo. El ensayo usa la API pública de Core, MySQL y PostgreSQL/pgvector. Los pesos de E5 ocupan unos 1,1 GB. Los scripts solo requieren la biblioteca estándar de Python.

1. Desde la raíz de la memoria, prepara otro clon para la demostración histórica de `main`. Mantén las herramientas en la copia entregada y guarda el modelo en una carpeta nueva.

   ```console
   git clone https://github.com/Joseleelsuper/Batch-Downloader.git ../Batch-Downloader-demo
   git -C ../Batch-Downloader-demo checkout --detach b4694fb81043cf3dd95e77db63ecf31ea230a53a
   python ../Batch-Downloader/scripts/tfg/preparar_modelo_e5.py ../modelo-e5-demo
   cd ../Batch-Downloader-demo
   ```

2. Ejecuta `.\init-env.ps1` en PowerShell o `sh ./init-env.sh` en Linux y macOS. En el `.env` raíz, pon valores aleatorios independientes en `CORE_API_ADMIN_PASSWORD`, `CORE_API_DOWNLOAD_OWNER_SECRET`, `SCRAPER_INTERNAL_SERVICE_TOKEN` y `SCRAPER_URL_PROTECTION_SECRET`. Para `NOTIFICATION_TOKEN_ENCRYPTION_KEY` usa 32 bytes aleatorios codificados en Base64. La contraseña administrativa exige al menos ocho caracteres, un máximo de 72 bytes UTF-8 y una mayúscula, una minúscula, un dígito y un símbolo. Utiliza un generador local y guarda los valores directamente en ese entorno aislado, sin mostrarlos por consola ni copiarlos a archivos de evidencia. La prueba funciona con las credenciales de los proveedores de correo y de IA vacías.

3. Usa el nombre de proyecto `tfg-tribunal` para un entorno nuevo y asigna `SEMANTIC_MODELS_VOLUME_NAME=tfg-tribunal-modelo` en el mismo `.env`. Este volumen tiene un nombre explícito en Compose y contiene el modelo de la prueba. Si algún puerto ya está ocupado, cambia el correspondiente valor `*_HOST_PORT` en el `.env` raíz. Desde la raíz de la aplicación ejecuta:

   ```console
   docker compose -p tfg-tribunal up -d --build postgres rabbitmq core-api semantic-service
   docker compose -p tfg-tribunal cp ../modelo-e5-demo/. semantic-service:/models/current
   docker compose -p tfg-tribunal up -d --wait postgres rabbitmq core-api semantic-service
   python ../Batch-Downloader/scripts/tfg/probar_busqueda_semantica.py tfg-tribunal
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
