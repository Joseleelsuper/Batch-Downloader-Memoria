# Compila los cuatro documentos con una copia temporal de TinyTeX.
$ErrorActionPreference = 'Stop'
$root = Split-Path -Parent $PSScriptRoot
$version = 'v2026.02'
$url = "https://github.com/rstudio/tinytex-releases/releases/download/$version/TinyTeX-1-$version.zip"
$sha256 = 'c41d032fd3f3d88de1d1dc9cb7776c7463f6cfb1aa2b250db9328ec978fcecf7'
$repository = 'https://ftp.tu-chemnitz.de/pub/tug/historic/systems/texlive/2025/tlnet-final'
$packages = 'babel-spanish colortbl hyphen-spanish memoir microtype multirow pdflscape pgf placeins xpatch xtab' -split ' '

$originalPath = $env:Path
$tempPath = Join-Path ([IO.Path]::GetTempPath()) "batch-tfg-$([guid]::NewGuid())"
$temp = New-Item -ItemType Directory -Path $tempPath
try {
    # Git Bash incluye un tar para Unix que interpreta la letra de unidad como un servidor.
    $env:Path = "$env:SystemRoot\System32;$env:SystemRoot"
    $archive = Join-Path $temp.FullName 'tinytex.zip'
    Write-Host "Descargando TinyTeX $version..."
    curl.exe --fail --silent --show-error --location --retry 3 --output $archive $url
    if ($LASTEXITCODE -ne 0) { throw 'No se pudo descargar TinyTeX.' }
    if ((Get-FileHash -LiteralPath $archive -Algorithm SHA256).Hash -ne $sha256) {
        throw 'El SHA-256 de TinyTeX no coincide. Se cancela la extracción.'
    }
    tar.exe -xf $archive -C $temp.FullName
    if ($LASTEXITCODE -ne 0) { throw 'No se pudo extraer TinyTeX.' }

    $bin = Join-Path $temp.FullName 'TinyTeX\bin\windows'
    $env:Path = "$bin;$env:Path"
    Write-Host 'Preparando los paquetes de LaTeX...'
    & "$bin\tlmgr.bat" --no-execute-actions --repository $repository install @packages
    if ($LASTEXITCODE -ne 0) { throw 'No se pudieron preparar los paquetes de LaTeX.' }

    # El paso automático de tlmgr pierde las rutas con espacios al preparar la separación silábica.
    & "$bin\tlmgr.bat" generate language.dat > $null
    if ($LASTEXITCODE -ne 0) { throw 'No se pudo preparar el idioma español.' }
    & "$bin\mktexlsr.exe" > $null
    if ($LASTEXITCODE -ne 0) { throw 'No se pudo actualizar el índice de archivos de LaTeX.' }
    & "$bin\fmtutil-sys.exe" --quiet --byfmt pdflatex > $null
    if ($LASTEXITCODE -ne 0) { throw 'No se pudo preparar el formato de pdfLaTeX.' }

    Push-Location -LiteralPath $root
    try {
        Write-Host 'Compilando la memoria, los anexos y los dos manuales...'
        [IO.Directory]::CreateDirectory((Join-Path $root 'build\auxiliares\tex')) | Out-Null
        & "$bin\latexmk.exe" -pdf -g -silent -interaction=nonstopmode -halt-on-error -outdir=build
        if ($LASTEXITCODE -ne 0) { throw 'Falló la compilación. Consulta los registros de build/auxiliares/.' }
        foreach ($pdf in 'build/memoria.pdf', 'build/anexos.pdf', 'build/manual_usuario.pdf', 'build/manual_programador.pdf') {
            if ((Get-Item -LiteralPath $pdf).Length -eq 0) { throw "El archivo $pdf está vacío." }
        }
        Write-Host 'PDF generados en build/memoria.pdf, build/anexos.pdf, build/manual_usuario.pdf y build/manual_programador.pdf.'
    } finally {
        Pop-Location
    }
} finally {
    $env:Path = $originalPath
    if ($temp.FullName -eq [IO.Path]::GetFullPath($tempPath)) {
        Remove-Item -LiteralPath $temp.FullName -Recurse -Force
    }
}
