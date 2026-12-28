#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")"
if command -v tectonic >/dev/null 2>&1; then
  tectonic --keep-logs rapport-minibank.tex
elif command -v latexmk >/dev/null 2>&1; then
  latexmk -pdf -interaction=nonstopmode -halt-on-error rapport-minibank.tex
elif command -v pdflatex >/dev/null 2>&1; then
  pdflatex -interaction=nonstopmode -halt-on-error rapport-minibank.tex
  pdflatex -interaction=nonstopmode -halt-on-error rapport-minibank.tex
else
  printf 'Installer un compilateur LaTeX ou importer la source dans Overleaf.\n' >&2
  exit 1
fi
if command -v pdfinfo >/dev/null 2>&1; then
  pages=$(pdfinfo rapport-minibank.pdf | awk '/^Pages:/ {print $2}')
  if [[ "$pages" != 8 ]]; then
    printf 'Le PDF contient %s pages au lieu de 8 : vérifier la mise en page.\n' "$pages" >&2
    exit 1
  fi
fi
