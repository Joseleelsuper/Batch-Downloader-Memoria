# Batch Downloader · Memoria y anexos

Trabajo de Fin de Grado de José Gallardo Caballero en la Universidad de Burgos. [Código de la aplicación](https://github.com/Joseleelsuper/Batch-Downloader)

## Compilar desde el código fuente

Abre una terminal en la raíz de `Batch-Downloader-Memoria/`. Desde ahí puedes generar los cuatro PDF o compilar solo el manual que necesites.

### Compilar los PDFs

Con conexión a Internet, ejecuta **uno** de estos comandos. Ambos generan la memoria, los anexos, el [manual de usuario](manual_usuario.tex) y el [manual del programador](manual_programador.tex).

| Terminal | Comando |
| --- | --- |
| PowerShell en Windows | `.\tools\compilar.ps1` |
| Bash en Linux, macOS o Git Bash en Windows | `bash tools/compilar.sh` |

Los scripts descargan LaTeX en una carpeta temporal y la eliminan al terminar. Mantén juntos **`build/memoria.pdf`**, **`build/anexos.pdf`**, **`build/manual_usuario.pdf`** y **`build/manual_programador.pdf`** con esos nombres para conservar los enlaces entre documentos.

### Requisitos y opciones de compilación

<details>
<summary><strong>Obtener las fuentes y consultar los requisitos por sistema</strong></summary>

Si has extraído el ZIP de entrega, basta con la carpeta `Batch-Downloader-Memoria/`. Para obtener las fuentes con Git, ejecuta lo siguiente.

```bash
git clone -b development https://github.com/Joseleelsuper/Batch-Downloader-Memoria.git
cd Batch-Downloader-Memoria
```

- **Windows 10 u 11.** [PowerShell](tools/compilar.ps1) utiliza `curl.exe` y `tar.exe`. Git Bash llama al mismo script.
- **Linux x86-64 y macOS Intel o Apple Silicon.** [Bash](tools/compilar.sh) utiliza `curl`, `tar`, `gzip`, Perl y `sha256sum` en Linux o `shasum` en macOS.
- **Descargas.** Cada ejecución verifica el SHA-256 de [TinyTeX-1 v2026.02](https://github.com/rstudio/tinytex-releases/releases/tag/v2026.02) antes de extraerlo. Su gestor de paquetes obtiene los complementos de [TeX Live 2025](https://ftp.tu-chemnitz.de/pub/tug/historic/systems/texlive/2025/tlnet-final/). La instalación es temporal y se ejecuta con los permisos del usuario.
- **Diagnóstico.** Si falla LaTeX, consulta `build/auxiliares/memoria.log`, `build/auxiliares/anexos.log`, `build/auxiliares/manual_usuario.log` o `build/auxiliares/manual_programador.log`. Si falla la descarga, comprueba el acceso a GitHub y al servidor de TeX Live.

</details>

<details>
<summary><strong>Compilar sin conexión con LaTeX ya instalado</strong></summary>

Necesitas `latexmk`, pdfLaTeX, BibTeX, Latin Modern, TikZ y Babel con soporte para español. En Debian o Ubuntu puedes preparar el entorno con `sudo apt install latexmk texlive-latex-extra texlive-lang-spanish lmodern`.

```bash
latexmk -pdf -interaction=nonstopmode -halt-on-error -outdir=build
```

[.latexmkrc](.latexmkrc) separa los cuatro PDF de los índices, la bibliografía y los registros guardados en `build/auxiliares/`. En VS Code, LaTeX Workshop abre las copias de trabajo junto a los datos de SyncTeX.

</details>

<details>
<summary><strong>Regenerar las figuras si cambias los diagramas</strong></summary>

Ejecuta solo el bloque que corresponda a los archivos que has editado en [diagrams/](diagrams/). Después, vuelve a compilar los documentos.

**TikZ** · En Bash, con LaTeX instalado, ejecuta el siguiente comando. Los diagramas de secuencia comparten [secuencia.tikz](diagrams/secuencia.tikz).

```bash
latexmk -pdf -interaction=nonstopmode -halt-on-error -outdir=img diagrams/*.tex
```

**Mermaid** · Necesitas Node.js 22.13 o posterior con npm. Desde Bash, ejecuta ambos pasos en la misma terminal. El bucle excluye los tres bocetos antiguos de `diagrams/bocetos/`.

```bash
npm install --no-save --no-package-lock @mermaid-js/mermaid-cli@12.2.0 @iconify-json/logos @iconify-json/lucide @iconify-json/simple-icons

for fichero in diagrams/*.mmd; do
  nombre=$(basename "$fichero" .mmd)
  npx --no-install mmdc -i "$fichero" -o "img/$nombre.pdf" \
    -c assets/configuracion_mermaid.json \
    --iconPacks @iconify-json/logos @iconify-json/lucide @iconify-json/simple-icons || exit 1
done
```

Los archivos de configuración de Mermaid y Puppeteer se encuentran en [assets/](assets/). Si Mermaid CLI no encuentra Chrome, ejecuta `npx --no-install puppeteer browsers install chrome` y repite el bucle.

LaTeX utiliza las figuras en PDF. Para renovar las copias de consulta en SVG, cambia la extensión de salida de `mmdc` o usa `pdftocairo -svg img/nombre.pdf img/nombre.svg` con las figuras de TikZ.

</details>

## Verificación y ensayos

<details>
<summary><strong>Verificar las fuentes, el diseño de datos y la extensión</strong></summary>

Ejecuta estas comprobaciones desde `Batch-Downloader-Memoria/` con Python 3.10 o posterior y Poppler.

1. Comprueba que cada requisito de la matriz de trazabilidad de B.4 remite a archivos de código y pruebas existentes. Usa la copia de `Batch-Downloader/` incluida en el ZIP o la revisión local `d7a7586c` con la prueba de alta en MySQL. Ajusta la ruta si las dos carpetas están separadas.

   ```bash
   python tools/generar_trazabilidad.py --application-root ../Batch-Downloader --check
   ```

2. Contrasta el diccionario de datos y los diagramas relacionales con el esquema guardado.

   ```bash
   python tools/generar_diseno_datos.py --check
   ```

3. Cuenta las páginas de los siete capítulos tras compilar. La UBU recomienda 40 páginas. El control avisa a partir de 41 y rechaza más de 45.

   ```bash
   python tools/comprobar_memoria.py paginas build/memoria.pdf
   ```

</details>

<details>
<summary><strong>Verificar las revisiones históricas de los anexos A y D</strong></summary>

El [registro de evidencias](data/referencias_historicas.json) conserva las revisiones originales, sus equivalentes públicos y una selección de los datos de GitHub Actions consultados el 25 de diciembre de 2026. Para el plan de junio se comparó el archivo de planificación (`blob`). Para el código de la aplicación se comparó el árbol completo de archivos (`tree`).

Por ejemplo, desde un clon de la aplicación puedes comprobar la versión 1.0.1 y repetir sus pruebas de contratos y flujos de calidad en una carpeta nueva. Necesitas Python con PyYAML, Bash y un JDK.

```bash
git rev-parse "73121331^{tree}"
git worktree add --detach ../prueba-101 73121331
cd ../prueba-101
python -B -m unittest discover -s scripts/quality/tests -v
```

El primer comando debe devolver `bcf07b2ac44cc76f57dc521e0d6558f758aa33fa`. En el registro, `acciones` recoge la publicación de imágenes de noviembre y `comprobacion_local` recoge las pruebas repetidas en diciembre. Para comprobar la selección de imágenes de la versión 1.0.2 hace falta una etiqueta local en la revisión de prueba. El inicializador utiliza el identificador de esa revisión, que difiere del original en la copia pública.

</details>

<details>
<summary><strong>Recalcular sin conexión los ensayos del 21 de diciembre de 2026</strong></summary>

Los [datos del ensayo](data/ensayo_2026_12) separan la observación de la web pública, la búsqueda sobre un índice local, nueve lotes de Windows y las pruebas de componentes. Las herramientas están en `Batch-Downloader/scripts/tfg/`.

Desde la carpeta de la memoria, con las dos carpetas de la entrega una junto a la otra, ejecuta el resumen con Python 3.10 o posterior. Solo usa la biblioteca estándar.

```bash
python ../Batch-Downloader/scripts/tfg/resumir_ensayos.py
```

- **Rutas.** Si las carpetas están separadas, sustituye `../Batch-Downloader` por la ruta de la aplicación y añade `--datos data/ensayo_2026_12`. Las herramientas de medición y diagnóstico también admiten `--datos`.
- **Registros.** El archivo `ronda_02_tamano_05.json` corresponde a la segunda ronda de cinco aplicaciones. El lector admite los nombres anteriores y detecta duplicados. Los JSON incluyen las huellas de los ficheros verificados. Los ZIP, los instaladores, las direcciones firmadas y los datos de sesión quedan fuera de la entrega.
- **Resultados.** El resumen coteja identificadores, primeras posiciones, revisiones, cobertura y fuentes. Calcula aciertos por grupo y modo, respuestas vacías, errores, respaldos, recuperaciones por aplicación y tiempos por fase. Conserva los valores ausentes.
- **Versiones.** La revisión `9bbbac8` de la memoria fijó las 30 consultas y los 16 instaladores antes de medir sobre la aplicación `22d160b1a93d67a99043ebdc5d0f96d0ee9f311f`. El generador de entornos se ensayó por separado en `f72649786f8598ef8e47b6b18b0a6bf909754195` y se documenta en el apartado 4 del manual del programador y en el apartado D.5.11.

</details>

<details>
<summary><strong>Verificar la entrega y los ensayos del 28 de diciembre de 2026</strong></summary>

La aplicación entregada corresponde a `d7a7586c4aa8899e7e0ac371bf94a4e652b0b88d` en la rama local `development`. Los cambios posteriores a `e716ccf9` afectan a los instrumentos de medida y sus pruebas. La memoria queda abierta hasta el depósito. La revisión `0340ce5` fijó [consultas y fuentes](data/ensayo_2026_12_28) antes de ejecutar la ampliación.

Desde la memoria se pueden recalcular las tablas de D.5.12 con Python 3.10 o posterior, sin acceso a la red.

```bash
python ../Batch-Downloader/scripts/tfg/resumir_ensayos.py --datos data/ensayo_2026_12_28
```

El archivo `alta.json` resume por separado el POST de RF-21, sus dos revisiones y la simulación de compatibilidad. El apartado 5 del manual del programador reproduce la selección de Maven y detalla la ejecución en línea. El recálculo comprueba los registros conservados. Para volver a observar el servicio hay que preparar un entorno de prueba, un solo trabajador y un índice completo.

- **Entorno.** Se usó Docker Desktop con contenedores Linux, puertos de bucle local, modelo E5-base `d1287505`, índice `c2946a7c8debd8a995e3` y umbral 0,82. La copia del catálogo contenía aplicaciones, etiquetas, fuentes y resoluciones. Las URL se protegieron con la clave del entorno aislado. Se reutilizaron los documentos y vectores correspondientes. El campo `huellaDocumentos` identifica los pares ordenados de UUID y huella de contenido. Los servicios se construyeron desde las fuentes, con el planificador y el indexador detenidos durante la medición.
- **Búsqueda.** `consultas.json` enumera las 30 consultas anteriores, 10 tareas traducidas, 4 textos ambiguos y 6 controles de ausencia. Antes de medir se comprobó que existían todas las fichas aceptadas. Se buscaron las seis marcas en identificadores, nombre, editor, descripciones y etiquetas. Si se usa otra copia, hay que repetir estas comprobaciones antes de cerrar las listas. `busqueda.json` conserva 4 controles y 100 respuestas. Los aciertos se calculan por modo solicitado, incluidos los errores como fallos. Las consultas sin respuesta distinguen lista vacía, falso positivo y error.
- **Resolución.** Se eligieron cuatro fichas por cada combinación de `available` o `review` y GitHub u otra URL HTTPS. Se requirieron identificador y versiones de Winstall. Dentro de cada grupo se tomaron las primeras por `CRC32(slug), slug`. El script utiliza las estrategias reales y los datos de Winstall ya guardados. Limita la recopilación directa a 30 segundos, la validación a 96 candidatos directos y 48 alternativos, con hasta 12 resultados por vía. Las respuestas vacías de los colectores no siempre permiten conocer la causa. Las incidencias cuentan intentos de validación, no aplicaciones.
- **Entrega.** Se recorrieron Windows, Linux y macOS en ese orden. Por sistema se tomaron tres referencias de `github_release_expanded_assets`, tres de `href` y tres de `winstall_page` (Windows) o `official_download_page` (Linux y macOS). Se ordenaron por `CRC32(a.slug), a.slug, r.id`, omitiendo fichas ya seleccionadas. Se exigieron `x86_64`, `catalog_available=1`, `catalog_downloadable=1`, `is_latest=1`, caducidad anterior a la medición, versión, nombre, direcciones inicial y protegida y entre 65 536 y 15 000 000 bytes. Se admitieron EXE o MSI, DEB, RPM, AppImage o tar comprimido con gzip, xz o bzip2, y DMG, PKG o ZIP, respectivamente. `candidate_source` describe cómo se descubrió la referencia guardada. No implica que esa estrategia se ejecutara otra vez al pedir el ZIP.
- **Cambio de catálogo.** Para otra muestra se copian los dos protocolos a una carpeta nueva y se actualizan las fichas, las fuentes y los juicios antes de ejecutar los programas. Se mantienen los campos y tamaños de grupo, se fija `revision` al código de la medición y se registra `fijadoUTC` en ISO 8601 con zona UTC. Se versionan esos dos archivos antes del primer intento. No se distribuyen credenciales, URL protegidas, pesos, ZIP ni la base de datos de desarrollo.

</details>

<details>
<summary><strong>Repetir las mediciones en una instancia de prueba</strong></summary>

Para crear registros nuevos hacen falta el catálogo, las mismas fuentes identificadas en `muestra.json` y una copia aislada de la aplicación. La entrega permite recalcular los resultados sin una copia de las bases de datos. Una nueva importación del catálogo puede cambiar los identificadores, las versiones de los archivos y los resultados de la búsqueda. No se debe mezclar con las rondas originales.

1. Conserva `Batch-Downloader/` con las herramientas de la entrega. Desde la memoria, prepara un clon independiente de la revisión ensayada en `../Batch-Downloader-pruebas/`. Los programas verifican con Git que el directorio de trabajo corresponde a esa revisión y está limpio.

   ```console
   git clone https://github.com/Joseleelsuper/Batch-Downloader.git ../Batch-Downloader-pruebas
   git -C ../Batch-Downloader-pruebas checkout --detach 22d160b1a93d67a99043ebdc5d0f96d0ee9f311f
   ```

   Utiliza los iniciadores de esa revisión en `scripts/`, define credenciales propias y asigna puertos libres en la interfaz local y un nombre de volumen de modelos exclusivo en `SEMANTIC_MODELS_VOLUME_NAME`. Usa un nombre de proyecto nuevo con prefijo `tfg-` en todas las llamadas a Compose. Mantén detenido el planificador del scraper.
2. Prepara E5 con `python ../Batch-Downloader/scripts/tfg/preparar_modelo_e5.py ../modelo-e5` desde la carpeta de la memoria. Inicializa los servicios de la aplicación, importa solo el catálogo de prueba y copia el modelo en `/models/current`. Sigue el apartado 5 del manual del programador para preparar los servicios. El paso siguiente genera el índice y comprueba su cobertura. La web y el servicio semántico deben pertenecer al mismo proyecto.
3. Desde la raíz de la memoria, entra en el clon de prueba y crea una carpeta de salida nueva. El script excluye de la comparación las cuatro solicitudes de control. Para evaluar el ejemplo de NordPass consulta después el servicio interno dentro de su contenedor.

   ```console
   cd ../Batch-Downloader-pruebas
   mkdir ../mediciones
   docker compose -p tfg-pruebas run --rm --no-deps -T semantic-indexer python -m app.indexer
   python ../Batch-Downloader/scripts/tfg/medir_busqueda.py tfg-pruebas ../mediciones/busqueda.json
   python ../Batch-Downloader/scripts/tfg/diagnostico_nordpass.py tfg-pruebas ../mediciones/busqueda.json
   ```

   El segundo programa genera `nordpass.json` al lado de los resultados. Para las tres formulaciones de la primera necesidad compara la posición de NordPass antes y después de aplicar el umbral del modelo. El valor alternativo afecta solo a las peticiones de diagnóstico. El control de respaldo que se describe al final de D.5.9 se hizo por separado tras las tres rondas de descargas.

4. Para repetir las descargas se requiere un único trabajador sin otros encargos, acceso a las webs de los editores y las tres colecciones oficiales `tfg-windows-1`, `tfg-windows-5` y `tfg-windows-10` con las aplicaciones de cada lote. El script comprueba la composición y fija la fuente de cada solicitud. Guarda una instantánea de los metadatos de las fuentes antes de la primera ronda. Ejecuta el siguiente comando una vez para cada ronda, cambiando el segundo argumento por `2` y `3` después de reponer el estado de la muestra según D.5.10. Cada ronda genera tráfico de descarga real.

   ```console
   python ../Batch-Downloader/scripts/tfg/medir_descargas.py tfg-pruebas 1 ../mediciones/descargas
   ```

5. Copia `consultas.json` y `muestra.json` desde `../Batch-Downloader-Memoria/data/ensayo_2026_12/` a `../mediciones/`. Desde el clon de prueba, utiliza `python ../Batch-Downloader/scripts/tfg/resumir_ensayos.py --datos ../mediciones`. Conserva por separado los resultados de cada ejecución.

Para repetir la navegación controlada de D.5.8, desde la raíz del clon de prueba en Bash y con la imagen del scraper construida, ejecuta el siguiente bloque. El navegador recibe tres páginas de prueba sin acceso a Internet.

```bash
imagen=$(docker compose -p tfg-pruebas images -q scraper-api)
docker run --rm --network none --entrypoint python -i "$imagen" - < ../Batch-Downloader/scripts/tfg/probar_navegacion_scraper.py
```

</details>

<details>
<summary><strong>Reproducir la demostración histórica de tres fichas</strong></summary>

Se necesitan Docker con Compose, Python 3.10 o posterior e Internet para preparar las imágenes y el modelo. El ensayo usa la API pública de Core, MySQL y PostgreSQL/pgvector. Los pesos de E5 ocupan unos 1,1 GB. Los scripts solo requieren la biblioteca estándar de Python.

1. La demostración del 1 de diciembre se ejecutó con `b4694fb`. Desde la raíz de la memoria, prepara un clon de la revisión pública `f9ce3d6`, que contiene los mismos archivos. Mantén las herramientas en la copia entregada y guarda el modelo en una carpeta nueva.

   ```console
   git clone https://github.com/Joseleelsuper/Batch-Downloader.git ../Batch-Downloader-demo
   git -C ../Batch-Downloader-demo checkout --detach f9ce3d6346c375bc5e3b1df683f9048b197f1a48
   python ../Batch-Downloader/scripts/tfg/preparar_modelo_e5.py ../modelo-e5-demo
   cd ../Batch-Downloader-demo
   ```

2. Ejecuta `.\init-env.ps1` en PowerShell o `sh ./init-env.sh` en Linux y macOS. En el `.env` raíz, pon valores aleatorios independientes en `CORE_API_ADMIN_PASSWORD`, `CORE_API_DOWNLOAD_OWNER_SECRET`, `SCRAPER_INTERNAL_SERVICE_TOKEN` y `SCRAPER_URL_PROTECTION_SECRET`. Para `NOTIFICATION_TOKEN_ENCRYPTION_KEY` usa 32 bytes aleatorios codificados en Base64. La contraseña administrativa exige al menos ocho caracteres, un máximo de 72 bytes UTF-8 y una mayúscula, una minúscula, un dígito y un símbolo. Utiliza un generador local y guarda los valores directamente en ese entorno aislado, sin mostrarlos por consola ni copiarlos a archivos de evidencia. La prueba funciona con las credenciales de los proveedores de correo y de IA vacías.

3. Usa el nombre de proyecto `tfg-tribunal` para un entorno nuevo y asigna `SEMANTIC_MODELS_VOLUME_NAME=tfg-tribunal-modelo` en el mismo `.env`. Este volumen tiene un nombre explícito en Compose y contiene el modelo de la prueba. Si algún puerto ya está ocupado, cambia el correspondiente valor `*_HOST_PORT` en el `.env` raíz. Ejecuta estos comandos desde la raíz de la aplicación.

   ```console
   docker compose -p tfg-tribunal up -d --build postgres rabbitmq core-api semantic-service
   docker compose -p tfg-tribunal cp ../modelo-e5-demo/. semantic-service:/models/current
   docker compose -p tfg-tribunal up -d --wait postgres rabbitmq core-api semantic-service
   python ../Batch-Downloader/scripts/tfg/probar_busqueda_semantica.py tfg-tribunal
   ```

4. El script prepara tres fichas en el MySQL aislado mediante el modelo de datos del scraper, ejecuta el indexador y consulta `GET /api/v1/apps` en los modos literal y semántico. Admite un catálogo vacío o las tres fichas de una ejecución anterior. Usa `status=all` para incluir estas fichas sin instaladores. La consulta «custodiar las claves de mis cuentas» debe recuperar únicamente `tfg-cofre` en modo semántico y dar cero resultados literales. La salida muestra las versiones del modelo y del índice y confirma `appliedMode=semantic`. Para detener el entorno conservando sus datos, ejecuta `docker compose -p tfg-tribunal down`.

El modelo de la demostración es `intfloat/multilingual-e5-base`, revisión `d128750597153bb5987e10b1c3493a34e5a4502a`, con licencia MIT. [Ficha y archivos de la revisión elegida](https://huggingface.co/intfloat/multilingual-e5-base/tree/d128750597153bb5987e10b1c3493a34e5a4502a)

</details>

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
