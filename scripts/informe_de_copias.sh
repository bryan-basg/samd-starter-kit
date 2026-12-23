#!/bin/bash
# ==============================================================================
# Informe de SOLO LECTURA de las copias de trabajo (git worktree) del proyecto.
# Skill: /limpiar-copias. No borra nada, no modifica ninguna copia.
#
#   NO TOCAR = hay un proceso trabajando dentro, o una ventana declaró esa rama (/coordinar-ventanas)
#   REVISAR  = hay algo que se perdería al borrar la carpeta: cambios sin guardar, archivos que git
#              ignora y no se regeneran solos (un `.env`, una base local), o commits sin rama
#   SEGURA*  = nada sin guardar; tiene commits que no están en GitHub, pero viven en su rama
#   SEGURA   = nada sin guardar y todo está en GitHub
#
# Ante la duda (git falla, no se puede saber si hay procesos dentro) cae a REVISAR, nunca a SEGURA.
# ==============================================================================
set -uo pipefail

RAIZ="$(git rev-parse --path-format=absolute --git-common-dir 2>/dev/null | sed 's|/\.git$||')"
[ -n "$RAIZ" ] || { echo "Esto no es un repositorio de git." >&2; exit 2; }

# Lo que se regenera solo (o es un enlace a la copia principal) no cuenta como trabajo.
REGENERABLE='(^|/)(\.?venv|node_modules|__pycache__|\.pytest_cache|\.mypy_cache|\.ruff_cache|dist|build|coverage|htmlcov|\.coverage|\.stryker-tmp|\.mutmut-cache)(/|$)|\.pyc$|\.tsbuildinfo$'
TABLERO="${SAMD_VENTANAS_DIR:-$HOME/.samd_ventanas}/$(basename "$RAIZ")-$(printf %s "$RAIZ" | cksum | cut -d' ' -f1).tsv"

SE_SABE_EL_USO=1
# `find` y no `readlink /proc/[0-9]*/cwd`: hay versiones de readlink que cortan en el primer enlace
# ilegible (los procesos de root) y dejaban la lista vacía, o sea «no hay nadie dentro».
if [ -d /proc/self ]; then EN_USO="$(find /proc -maxdepth 2 -path '/proc/[0-9]*/cwd' -printf '%l\n' 2>/dev/null | grep .)"
elif command -v lsof >/dev/null; then EN_USO="$(lsof -a -d cwd -Fn 2>/dev/null | sed -n 's/^n//p')"
else EN_USO=""; fi
# Este mismo script tiene una carpeta de trabajo: si no aparece, la lista no sirve.
grep -qxF "$(pwd -P)" <<< "$EN_USO" || SE_SABE_EL_USO=0

clasificar() {
  local ruta="$1" rama="$2" estado singuardar ignorados locales uso="no" declarada="" clase c
  if [ ! -d "$ruta" ]; then printf '%-32s %s\n' "$(basename "$ruta")" "FALTA la carpeta (git worktree prune limpia el registro)"; return; fi

  if estado="$(git -C "$ruta" --no-optional-locks status --porcelain --ignored 2>/dev/null)"; then
    singuardar="$(printf '%s\n' "$estado" | grep -v '^!!' | cut -c4- | grep -vE "$REGENERABLE" | grep -c .)"
    ignorados="$(printf '%s\n' "$estado" | grep '^!!' | cut -c4- | grep -vE "$REGENERABLE" | grep -c .)"
  else singuardar="?"; ignorados="?"; fi
  locales="$(git -C "$ruta" rev-list --count HEAD --not --remotes 2>/dev/null || echo '?')"

  [ "$SE_SABE_EL_USO" = 1 ] || uso="?"
  while IFS= read -r c; do
    if [[ "$c" == "$ruta" || "$c" == "$ruta"/* ]]; then uso="SI"; break; fi
  done <<< "$EN_USO"
  [ -n "$rama" ] && [ -f "$TABLERO" ] && declarada="$(R="$rama" awk -F'\t' '$2 == ENVIRON["R"] {print $1; exit}' "$TABLERO")"

  if [ -n "$declarada" ]; then clase="NO TOCAR (la declaró «$declarada»)"
  elif [ "$uso" = "SI" ]; then clase="NO TOCAR (hay un proceso dentro)"
  elif [ "$singuardar" = "?" ] || [ "$locales" = "?" ]; then clase="REVISAR (git no pudo leerla)"
  elif [ "$singuardar" -gt 0 ]; then clase="REVISAR (cambios sin guardar)"
  elif [ "$ignorados" -gt 0 ]; then clase="REVISAR (archivos ignorados por git que se perderían)"
  elif [ -z "$rama" ] && [ "$locales" != "0" ]; then clase="REVISAR (commits sin rama)"
  elif [ "$uso" = "?" ]; then clase="REVISAR (no se puede saber si hay un proceso dentro)"
  elif [ "$locales" != "0" ]; then clase="SEGURA* (la rama conserva los commits)"
  else clase="SEGURA"; fi
  printf '%-32s %-8s %-12s %-10s %-11s %-7s %s\n' "$(basename "$ruta")" "$(du -sh "$ruta" 2>/dev/null | cut -f1)" "$singuardar" "$ignorados" "$locales" "$uso" "$clase"
}

printf '%-32s %-8s %-12s %-10s %-11s %-7s %s\n' COPIA TAMANO SIN_GUARDAR IGNORADOS SOLO_LOCAL EN_USO CLASE
ruta=""; rama=""; primera=1
while IFS= read -r l; do
  case "$l" in
    "worktree "*) ruta="${l#worktree }"; rama="" ;;
    "branch "*) rama="${l#branch refs/heads/}" ;;
    "") # La 1.ª entrada es siempre el repo principal: no es una copia.
        if [ "$primera" = 1 ]; then primera=0; elif [ -n "$ruta" ]; then clasificar "$ruta" "$rama"; fi
        ruta="" ;;
  esac
done < <(git -C "$RAIZ" worktree list --porcelain)
echo
echo "Libre en disco: $(df -h "$RAIZ" | awk 'NR==2{print $4}')"
