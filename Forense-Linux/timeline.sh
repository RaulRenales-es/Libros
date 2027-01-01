#!/usr/bin/env bash
set -euo pipefail
IFS=$'\n\t'

# =========================
# DFIR Timeline Generator
# Raul Renales Agüero
# =========================

VERSION="1.1"

usage() {
  cat <<'USAGE'
Uso:
  sudo bash timeline.sh [RUTA]

  RUTA   Raíz del sistema que se analiza. Por defecto "/", el sistema en marcha.
         Si es la imagen montada de otro equipo (ej: /mnt/evidencia), se omiten
         los procesos, porque serían los de la estación de análisis.

Variables:
  OUTDIR     Directorio de salida (por defecto ./timeline_output)
  CASE_ID    Identificador del caso
  MAX_DAYS   Ficheros y journal de los últimos X días (por defecto 7)
  MAX_DEPTH  Profundidad máxima de búsqueda (por defecto 6)
  LOG_TZ     Zona horaria de los logs sin zona (por defecto, la del equipo)

Ejemplo:
  sudo LOG_TZ=Europe/Madrid MAX_DAYS=30 bash timeline.sh /mnt/evidencia
USAGE
}

case "${1:-}" in
  -h|--help) usage; exit 0 ;;
esac

# ---- Configuración ----
BASE_PATH="${1:-/}"
OUTDIR="${OUTDIR:-./timeline_output}"
UTC_NOW="$(date -u +%Y%m%dT%H%M%SZ)"
CASE_ID="${CASE_ID:-CASE_${UTC_NOW}}"

MAX_DAYS="${MAX_DAYS:-7}"     # ficheros modificados en los últimos X días
MAX_DEPTH="${MAX_DEPTH:-6}"  # profundidad máxima en búsquedas
LOG_TZ="${LOG_TZ:-}"          # zona horaria de los logs que no la indican

die() { echo "Error: $*" >&2; exit 1; }

[[ -d "$BASE_PATH" ]] || die "no existe el directorio $BASE_PATH"
[[ "$MAX_DAYS" =~ ^[0-9]+$ ]] || die "MAX_DAYS debe ser un número"
[[ "$MAX_DEPTH" =~ ^[0-9]+$ ]] || die "MAX_DEPTH debe ser un número"

BASE_PATH="$(cd "$BASE_PATH" && pwd -P)"
ROOT="${BASE_PATH%/}"         # vacío cuando se analiza el sistema en marcha

# ---- Preparación ----
mkdir -p "$OUTDIR"
OUTDIR="$(cd "$OUTDIR" && pwd -P)"
OUTFILE="$OUTDIR/timeline_${CASE_ID}_${UTC_NOW}.csv"
LOGFILE="$OUTDIR/timeline.log"

WORKDIR="$(mktemp -d)"
trap 'rm -rf "$WORKDIR"' EXIT
EVENTS="$WORKDIR/events.csv"
: > "$EVENTS"

log() {
  echo "[$(date -u +%Y-%m-%dT%H:%M:%SZ)] $*" >> "$LOGFILE"
}

log "Starting timeline generation (v$VERSION)"
log "Base path: $BASE_PATH"
log "Days window: $MAX_DAYS"

# =========================
# Helper functions
# =========================

# Funciones de awk comunes: campo CSV entrecomillado y número de mes.
AWK_LIB='
function q(s) { gsub(/"/, "\"\"", s); return "\"" s "\"" }
function mon(m,  i) {
  i = index("JanFebMarAprMayJunJulAugSepOctNovDec", m)
  return (length(m) == 3 && i % 3 == 1) ? (i + 2) / 3 : 0
}
'

file_timeline() {
  local path="$1"
  log "File timeline: $path"

  # Los saltos de línea dentro de un nombre se muestran como \n.
  { TZ=UTC0 find "$path" -xdev -maxdepth "$MAX_DEPTH" \
      -path "$OUTDIR" -prune -o -path "$WORKDIR" -prune -o \
      -type f -mtime "-$MAX_DAYS" \
      -printf '%TY-%Tm-%TdT%TH:%TM:%TS\t%AY-%Am-%AdT%AH:%AM:%AS\t%CY-%Cm-%CdT%CH:%CM:%CS\t%p\0' \
      2>/dev/null || true; } |
  tr '\n\0' '\035\n' |
  LC_ALL=C awk -F '\t' "$AWK_LIB"'
  {
    name = $0
    sub(/^[^\t]*\t[^\t]*\t[^\t]*\t/, "", name)
    gsub(/\035/, "\\n", name)
    name = q(name)
    print substr($1, 1, 19) "Z,FILE," name ",modified"
    print substr($2, 1, 19) "Z,FILE," name ",accessed"
    print substr($3, 1, 19) "Z,FILE," name ",changed"
  }' >> "$EVENTS"
}

# Convierte a UTC una lista de fechas, una por línea.
to_utc() {
  local file="$1" out="$2" line
  if ! { TZ="${LOG_TZ:-${TZ:-$(local_tz)}}" date -f "$file" +%s 2>/dev/null |
         sed 's/^/@/' | date -u -f - +%Y-%m-%dT%H:%M:%SZ > "$out"; }; then
    # Alguna fecha no es válida: se convierten de una en una.
    while read -r line; do
      TZ="${LOG_TZ:-${TZ:-$(local_tz)}}" date -d "$line" +@%s 2>/dev/null |
        date -u -f - +%Y-%m-%dT%H:%M:%SZ 2>/dev/null || echo "-"
    done < "$file" > "$out"
  fi
}

local_tz() { echo ":/etc/localtime"; }

log_timeline() {
  local file="$1"
  local label="$2"
  local ref

  [[ -f "$file" ]] || return 0
  log "Log timeline: $file"

  # El formato clásico (Jan  1 10:00:00) no lleva año. Se deduce de la última
  # modificación del log: lo que quede por delante es del año anterior.
  ref="$(date -d "@$(( $(stat -c %Y "$file") + 86400 ))" '+%Y %m-%d')"

  : > "$WORKDIR/dates"
  : > "$WORKDIR/lines"
  LC_ALL=C SRC="$label" REF="$ref" DATES="$WORKDIR/dates" awk "$AWK_LIB"'
  BEGIN { split(ENVIRON["REF"], r, " "); dates = ENVIRON["DATES"] }
  /^[A-Z][a-z][a-z] +[0-9]+ [0-9][0-9]:[0-9][0-9]:[0-9][0-9] / {
    m = mon($1)
    if (m == 0) next
    md = sprintf("%02d-%02d", m, $2)
    year = r[1]
    if (md > r[2]) year--
    print year "-" md " " $3 > dates
    print "LOG," ENVIRON["SRC"] "," q($0)
    next
  }
  /^[0-9][0-9][0-9][0-9]-[0-9][0-9]-[0-9][0-9]T[0-9][0-9]:[0-9][0-9]:[0-9][0-9][0-9.]*(Z|[+-][0-9][0-9]:?[0-9][0-9]) / {
    print $1 > dates
    print "LOG," ENVIRON["SRC"] "," q($0)
  }' "$file" > "$WORKDIR/lines"

  [[ -s "$WORKDIR/lines" ]] || return 0
  to_utc "$WORKDIR/dates" "$WORKDIR/utc"
  paste -d, "$WORKDIR/utc" "$WORKDIR/lines" | { grep -v '^-,' || true; } >> "$EVENTS"
}

journal_timeline() {
  local src=()
  if ! command -v journalctl >/dev/null; then
    log "Journalctl not available"
    return 0
  fi
  if [[ -n "$ROOT" ]]; then
    [[ -d "$ROOT/var/log/journal" ]] || return 0
    src=(-D "$ROOT/var/log/journal")
  fi
  log "Journalctl timeline"

  # Las líneas sin fecha son continuación del mensaje anterior.
  { journalctl ${src[@]+"${src[@]}"} -q --since "$MAX_DAYS days ago" --utc \
      -o short-iso --no-pager 2>/dev/null || true; } |
  LC_ALL=C awk "$AWK_LIB"'
  function flush() { if (ts != "") print ts ",LOG,journalctl," q(msg); ts = "" }
  /^-- / { next }
  /^[0-9][0-9][0-9][0-9]-[0-9][0-9]-[0-9][0-9]T/ {
    flush(); ts = substr($1, 1, 19) "Z"; msg = $0; next
  }
  ts != "" { sub(/^[ \t]+/, ""); msg = msg " " $0 }
  END { flush() }' >> "$EVENTS"
}

process_timeline() {
  log "Process timeline"

  { TZ=UTC0 LC_ALL=C ps -ww -eo lstart=,pid=,ppid=,user:32=,args= || true; } |
  LC_ALL=C awk "$AWK_LIB"'
  {
    m = mon($2)
    if (m == 0) next
    ts = sprintf("%04d-%02d-%02dT%sZ", $5, m, $3, $4)
    rest = $0
    for (i = 1; i <= 8; i++) sub(/^ *[^ ]+ +/, "", rest)
    print ts ",PROCESS,PID=" $6 "," q("PPID=" $7 " " $8 " " rest)
  }' >> "$EVENTS"
}

login_timeline() {
  local src=()
  if ! command -v last >/dev/null; then
    log "Command last not available"
    return 0
  fi
  if [[ -n "$ROOT" ]]; then
    [[ -f "$ROOT/var/log/wtmp" ]] || return 0
    src=(-f "$ROOT/var/log/wtmp")
  fi
  log "Login timeline"

  # Se usa la primera fecha de cada línea, que es la de inicio de sesión.
  { TZ=UTC0 LC_ALL=C last -Faiw ${src[@]+"${src[@]}"} 2>/dev/null || true; } |
  LC_ALL=C awk "$AWK_LIB"'
  / begins / { next }
  match($0, /[A-Z][a-z][a-z] [A-Z][a-z][a-z] [ 0-9][0-9] [0-9][0-9]:[0-9][0-9]:[0-9][0-9] [0-9][0-9][0-9][0-9]/) {
    split(substr($0, RSTART, RLENGTH), d, " ")
    m = mon(d[2])
    if (m == 0) next
    printf "%04d-%02d-%02dT%sZ,AUTH,last,%s\n", d[5], m, d[3], d[4], q($0)
  }' >> "$EVENTS"
}

# =========================
# Timeline sources
# =========================

# File system (zonas críticas)
zones=0
for p in /etc /var/log /home /root /tmp /dev/shm; do
  if [[ -d "$ROOT$p" ]]; then
    file_timeline "$ROOT$p"
    zones=1
  fi
done
# La ruta no es la raíz de un sistema: se recorre entera
if [[ "$zones" -eq 0 ]]; then
  file_timeline "$BASE_PATH"
fi

# Logs clásicos
log_timeline "$ROOT/var/log/auth.log" auth.log
log_timeline "$ROOT/var/log/secure" secure
log_timeline "$ROOT/var/log/syslog" syslog
log_timeline "$ROOT/var/log/messages" messages

# Journald
journal_timeline

# Procesos (solo en el sistema en marcha)
if [[ -z "$ROOT" ]]; then
  process_timeline
fi

# Logins
login_timeline

# =========================
# Normalización
# =========================
log "Sorting timeline"
{
  echo "timestamp_utc,type,source,details"
  LC_ALL=C sort -u "$EVENTS"
} > "$OUTFILE"

log "Timeline completed"
log "Output: $OUTFILE"

echo "Timeline: $OUTFILE ($(wc -l < "$EVENTS") eventos)"

exit 0
