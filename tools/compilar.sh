#!/usr/bin/env bash
# Compila los cuatro documentos con una copia temporal de TinyTeX.
set -euo pipefail
cd -- "$(dirname -- "${BASH_SOURCE[0]}")/.."

version=v2026.02
repository=https://ftp.tu-chemnitz.de/pub/tug/historic/systems/texlive/2025/tlnet-final
packages=(babel-spanish colortbl hyphen-spanish memoir microtype multirow pdflscape pgf placeins xpatch xtab)

case "$(uname -s)-$(uname -m)" in
    MINGW*|MSYS*|CYGWIN*)
        # Windows PowerShell debe cargar sus módulos, incluso si Bash heredó los de PowerShell 7.
        unset PSModulePath
        exec powershell.exe -NoProfile -File ./tools/compilar.ps1
        ;;
    Linux-x86_64)
        archive="TinyTeX-1-$version.tar.gz"
        sha256=b56079da87a6d26a18fe8f4a751fde7a5f3596c93260bc1dd3663f7590aef44c
        checksum=(sha256sum)
        bin=.TinyTeX/bin/x86_64-linux
        ;;
    Darwin-arm64|Darwin-x86_64)
        archive="TinyTeX-1-$version.tgz"
        sha256=23a48c590516c9ee44c0e190df5da6bfb709d218ac89e67172b9a7c43fbee4dc
        checksum=(shasum -a 256)
        bin=TinyTeX/bin/universal-darwin
        ;;
    *)
        echo "Plataforma no compatible. Usa la compilación manual del README." >&2
        exit 1
        ;;
esac

for cmd in curl tar gzip perl "${checksum[0]}"; do
    command -v "$cmd" >/dev/null || { echo "Falta el comando $cmd." >&2; exit 1; }
done
tmp=$(mktemp -d "${TMPDIR:-/tmp}/batch-tfg.XXXXXXXX")
trap 'rm -rf -- "${tmp:?}"' EXIT
export TMPDIR="$tmp"

echo "Descargando TinyTeX $version..."
curl --fail --silent --show-error --location --retry 3 --output "$tmp/$archive" \
    "https://github.com/rstudio/tinytex-releases/releases/download/$version/$archive"
(cd "$tmp" && printf '%s  %s\n' "$sha256" "$archive" | "${checksum[@]}" -c -)
tar -xzf "$tmp/$archive" -C "$tmp"

export PATH="$tmp/$bin:$PATH"
echo "Preparando los paquetes de LaTeX..."
"$tmp/$bin/tlmgr" --no-execute-actions --repository "$repository" install "${packages[@]}"
# Regenera solo el formato de pdfLaTeX con los patrones de separación silábica en español.
"$tmp/$bin/tlmgr" generate language.dat >/dev/null
mktexlsr >/dev/null
fmtutil-sys --quiet --byfmt pdflatex >/dev/null

echo "Compilando la memoria, los anexos y los dos manuales..."
mkdir -p build/auxiliares/tex
"$tmp/$bin/latexmk" -pdf -g -silent -interaction=nonstopmode -halt-on-error -outdir=build
for pdf in build/memoria.pdf build/anexos.pdf build/manual_usuario.pdf build/manual_programador.pdf; do
    [[ -s "$pdf" ]] || { echo "No se ha generado $pdf." >&2; exit 1; }
done
echo "PDF generados en build/memoria.pdf, build/anexos.pdf, build/manual_usuario.pdf y build/manual_programador.pdf."
