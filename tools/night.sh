#!/bin/bash
# Night runner for 2026-11-15 -> 2026-11-16: two unattended `claude -p` runs in this project.
#
#   start:  nohup bash tools/night.sh >> logs/night.log 2>&1 &
#   stop:   bash tools/night.sh stop
#
# Keeps the Mac awake until AWAKE_UNTIL (the lid must stay open; plug in the charger).
# Same model and permission mode as the desktop session that set this up. Never pushes.

set -u
cd "$(dirname "$0")/.." || exit 1
mkdir -p logs

MODEL="claude-fable-5-2"
PERMISSION_MODE="auto"
CLAUDE="$HOME/.local/bin/claude"
RUN1_AT="2026-11-16 01:35:00"
RUN2_EARLIEST="2026-11-16 06:45:00"
AWAKE_UNTIL="2026-11-16 12:00:00"
PIDS="logs/night.pids"   # one "name pid" pair per line

PROMPT1=$(cat <<'EOF'
PROGRESS.md'yi oku. Önce tools/label_gold.html'i plan'daki tanıma göre yaz. Sonra /etiketle partilerine devam et. Kotayı ölçebiliyorsan %88'de dur; ölçemiyorsan en fazla 8 parti yap. Sonunda /kapanis çalıştır, push yapma.
EOF
)

PROMPT2=$(cat <<'EOF'
PROGRESS.md'yi oku. Etiketleme bitmediyse /etiketle partilerine devam et. Bittiyse Aşama 4'e geç: baseline (TF-IDF + lojistik regresyon) ve BERTurk eğitim kodunu yaz. Baseline'ı tam çalıştır, BERTurk'ü bellek ve hız testi için 1 epoch'luk kısa bir denemeyle çalıştır. Altın set henüz etiketlenmedi; değerlendirmeyi sadece doğrulama setinde yap. Yükseltmelere başlama. Kotayı ölçebiliyorsan %88'de dur; ölçemiyorsan en fazla 8 parti ya da Aşama 4 bitince dur. Sonunda /kapanis çalıştır, push yapma.
EOF
)

log() { echo "[$(date '+%Y-%m-%d %H:%M:%S')] $*"; }
epoch() { date -j -f '%Y-%m-%d %H:%M:%S' "$1" +%s; }
alive() { kill -0 "$1" 2>/dev/null; }

if [ "${1:-}" = "stop" ]; then
  [ -f "$PIDS" ] || { echo "no night run is recorded"; exit 0; }
  # The script goes first so it cannot start the next run.
  for name in script claude caffeinate; do
    pid=$(awk -v n="$name" '$1 == n { p = $2 } END { print p }' "$PIDS")
    if [ -n "$pid" ] && alive "$pid"; then kill "$pid" && echo "stopped $name ($pid)"; fi
  done
  rm -f "$PIDS"
  exit 0
fi

if [ -f "$PIDS" ]; then
  old=$(awk '$1 == "script" { p = $2 } END { print p }' "$PIDS")
  if [ -n "$old" ] && alive "$old"; then echo "night run already active (pid $old)"; exit 1; fi
fi
echo "script $$" > "$PIDS"

wait_until() {
  local target
  target=$(epoch "$1")
  while [ "$(date +%s)" -lt "$target" ]; do sleep 30; done
}

run_claude() {  # $1 = label, $2 = prompt
  log "$1 starting (model=$MODEL, permission mode=$PERMISSION_MODE)"
  "$CLAUDE" -p "$2" --model "$MODEL" --permission-mode "$PERMISSION_MODE" < /dev/null &
  local pid=$!
  echo "claude $pid" >> "$PIDS"
  wait "$pid"
  log "$1 finished with exit code $?"
}

awake_seconds=$(( $(epoch "$AWAKE_UNTIL") - $(date +%s) ))
if [ "$awake_seconds" -gt 0 ]; then
  caffeinate -ims -t "$awake_seconds" &
  echo "caffeinate $!" >> "$PIDS"
  log "caffeinate keeps the Mac awake until $AWAKE_UNTIL"
fi

log "night run scheduled: run 1 at $RUN1_AT, run 2 after run 1 and not before $RUN2_EARLIEST"
wait_until "$RUN1_AT"
run_claude "RUN 1" "$PROMPT1"
wait_until "$RUN2_EARLIEST"
run_claude "RUN 2" "$PROMPT2"
log "night run done"
