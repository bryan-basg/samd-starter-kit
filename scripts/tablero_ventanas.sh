#!/bin/bash
# ==============================================================================
# Tablero de coordinación entre ventanas de Claude Code (skill /coordinar-ventanas).
# Vive FUERA de git, en $SAMD_VENTANAS_DIR (por defecto ~/.samd_ventanas), así lo ven
# todas las ventanas y copias (worktrees) de la misma máquina.
#
# Uso:
#   bash scripts/tablero_ventanas.sh ver                       # quién hace qué, procesos, candado, ramas sin integrar
#   bash scripts/tablero_ventanas.sh declarar <ventana> <rama> "<qué toca>"
#   bash scripts/tablero_ventanas.sh cerrar <ventana>
#   bash scripts/tablero_ventanas.sh versiones                 # versión de cada documento DHF en cada rama sin integrar
#   bash scripts/tablero_ventanas.sh pesado <ventana> -- <comando...>   # UN proceso pesado a la vez en la máquina
#
# `pesado` NO sustituye el OK del dueño (.claude/rules/orquestacion.md, regla dura 2): solo evita que
# dos ventanas lancen a la vez lo ya aprobado. Lo usa la sesión principal, nunca un subagente.
# Rama principal: SAMD_RAMA_PRINCIPAL (por defecto main).
# ==============================================================================
set -uo pipefail

RAIZ="$(git rev-parse --path-format=absolute --git-common-dir 2>/dev/null | sed 's|/\.git$||')"
[ -n "$RAIZ" ] || { echo "Esto no es un repositorio de git." >&2; exit 2; }
DIR="${SAMD_VENTANAS_DIR:-$HOME/.samd_ventanas}"
# Un tablero por repositorio (nombre + huella de la ruta); el candado de lo pesado es de TODA la máquina.
TABLERO="$DIR/$(basename "$RAIZ")-$(printf %s "$RAIZ" | cksum | cut -d' ' -f1).tsv"
LOCK="$DIR/pesado.lock"
INFO="$DIR/pesado.info"
PRINCIPAL="${SAMD_RAMA_PRINCIPAL:-main}"
BASE="origin/$PRINCIPAL"
git -C "$RAIZ" rev-parse -q --verify "$BASE" >/dev/null 2>&1 || BASE="$PRINCIPAL"

ahora() { date '+%Y-%m-%d %H:%M'; }
sin_tabs() { printf %s "$1" | tr '\t\n' '  '; }
exige_flock() {
  command -v flock >/dev/null || { echo "Falta \`flock\` (Linux: util-linux; macOS: brew install flock)." >&2; exit 2; }
}

# Ramas locales con commits que no están en la principal y actividad reciente (SAMD_VENTANAS_DIAS, 3 por
# defecto; SAMD_VENTANAS_TODAS=1 las muestra todas): las viejas solo meten ruido.
ramas_activas() {
  local desde=$(( $(date +%s) - ${SAMD_VENTANAS_DIAS:-3} * 86400 ))
  git -C "$RAIZ" for-each-ref --format='%(refname:short) %(committerdate:unix)' refs/heads | while read -r b t; do
    [ "${SAMD_VENTANAS_TODAS:-0}" = "1" ] || [ "$t" -ge "$desde" ] || continue
    [ "$(git -C "$RAIZ" rev-list --count "$BASE..$b" 2>/dev/null || echo 0)" -gt 0 ] && echo "$b"
  done
}

ver() {
  echo "== Declaraciones (ventana · rama · desde · qué toca) =="
  if [ -s "$TABLERO" ]; then sed $'s/\t/ · /g; s/^/  /' "$TABLERO"; else echo "  (nadie declarado)"; fi

  echo; echo "== Carpetas con un proceso trabajando dentro (copias y repo principal) =="
  if [ -d /proc/self ]; then
    find /proc -maxdepth 2 -path '/proc/[0-9]*/cwd' -printf '%l\n' 2>/dev/null | awk -v r="$RAIZ" '
      $0 == r {print "(repo principal)"; next}
      index($0, r "/.claude/worktrees/") == 1 {s = substr($0, length(r "/.claude/worktrees/") + 1); sub("/.*", "", s); print s}
    ' | sort | uniq -c
  else echo "  (sin /proc en este sistema: no se puede saber)"; fi

  echo; echo "== Candado de procesos pesados (toda la máquina) =="
  if ! command -v flock >/dev/null; then echo "  sin \`flock\`: el candado no funciona en este equipo"
  elif [ ! -e "$LOCK" ] || ( exec 9<"$LOCK"; flock -n 9 ); then echo "  libre"
  else echo "  OCUPADO: $(cat "$INFO" 2>/dev/null || echo 'sin datos')"; fi

  echo; echo "== Ramas locales activas con commits que no están en $BASE =="
  ramas_activas | while read -r b; do
    printf '  %-34s %s commits · último: %s\n' "$b" "$(git -C "$RAIZ" rev-list --count "$BASE..$b")" "$(git -C "$RAIZ" log -1 --format='%h %cs' "$b")"
  done
}

# Reescribe el tablero sin la fila de la ventana y, si llega, con la fila nueva. Bajo candado: dos
# ventanas que declaran a la vez no se pisan. ENVIRON (no -v) porque -v interpreta las barras.
reescribir() {
  exige_flock
  mkdir -p "$DIR"
  (
    flock 8
    touch "$TABLERO"
    V="$1" awk -F'\t' '$1 != ENVIRON["V"]' "$TABLERO" > "$TABLERO.tmp"
    [ -z "${2:-}" ] || printf '%s\n' "$2" >> "$TABLERO.tmp"
    mv "$TABLERO.tmp" "$TABLERO"
  ) 8>"$TABLERO.lock"
}

declarar() {
  [ $# -eq 3 ] || { echo 'Uso: declarar <ventana> <rama> "<qué toca>"' >&2; exit 2; }
  local v r q; v="$(sin_tabs "$1")"; r="$(sin_tabs "$2")"; q="$(sin_tabs "$3")"
  reescribir "$v" "$(printf '%s\t%s\t%s\t%s' "$v" "$r" "$(ahora)" "$q")"
  echo "Declarado: $v → $r ($q)"
}

cerrar() {
  [ $# -eq 1 ] || { echo 'Uso: cerrar <ventana>' >&2; exit 2; }
  local v; v="$(sin_tabs "$1")"
  if [ -s "$TABLERO" ] && V="$v" awk -F'\t' '$1 == ENVIRON["V"] {s=1} END {exit !s}' "$TABLERO"; then
    reescribir "$v"; echo "Cerrado: $v"
  else echo "No había ninguna ventana llamada «$v» en el tablero."; fi
}

versiones() {
  local docs=(docs/00_master/MASTER_MAP.md docs/07_regulatory_and_compliance/ISO_14971_RISK_MATRIX.md docs/07_regulatory_and_compliance/TRACEABILITY_MATRIX_SAMD.md docs/07_regulatory_and_compliance/SOFTWARE_CONFIGURATION_MANAGEMENT_PLAN.md)
  local b d v
  printf '%-34s %-10s %-10s %-10s %-10s\n' RAMA MASTERMAP ISO14971 TRAZ SCMP
  for b in "$BASE" $(ramas_activas); do
    printf '%-34s' "$b"
    for d in "${docs[@]}"; do
      v="$(git -C "$RAIZ" show "$b:$d" 2>/dev/null | head -20 | grep -oE 'v[0-9]+\.[0-9]+' | head -1)"
      printf ' %-10s' "${v:-?}"
    done; echo
  done
  echo "(«?» = el documento todavía no declara versión. Dos ramas con el MISMO número chocan al integrar: quien integra después renumera la suya)"
}

pesado() {
  local v="${1:-}"; [ $# -gt 0 ] && shift
  [ "${1:-}" = "--" ] && shift
  [ -n "$v" ] && [ $# -gt 0 ] || { echo 'Uso: pesado <ventana> -- <comando...>' >&2; exit 2; }
  exige_flock
  mkdir -p "$DIR"
  exec 9>>"$LOCK"
  if ! flock -n 9; then
    echo "Hay otro proceso pesado en la máquina: $(cat "$INFO" 2>/dev/null || echo 'sin datos'). Esperá a que termine o avisale al dueño." >&2
    exit 3
  fi
  printf '%s · %s · desde %s · pid %s' "$v" "$*" "$(ahora)" "$$" > "$INFO"
  "$@"; local rc=$?
  : > "$INFO"
  return $rc
}

case "${1:-}" in
  ver) ver ;;
  declarar) shift; declarar "$@" ;;
  cerrar) shift; cerrar "$@" ;;
  versiones) versiones ;;
  pesado) shift; pesado "$@" ;;
  *) sed -n '3,17p' "${BASH_SOURCE[0]}"; exit 2 ;;
esac
