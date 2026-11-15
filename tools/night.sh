#!/bin/bash
# Scheduled single run: one unattended `claude -p` session in this project at RUN_AT.
#
#   start:  nohup bash tools/night.sh >> logs/night.log 2>&1 &
#   stop:   bash tools/night.sh stop
#
# - Keeps the Mac awake (caffeinate) from start until the run ends. The lid must stay open.
# - Does not start if logs/claude.lock exists at RUN_AT (another Claude Code session is working here).
# - Same model and permission mode as the desktop session that set this up. Never pushes.

set -u
cd "$(dirname "$0")/.." || exit 1
mkdir -p logs

MODEL="claude-fable-5-2"
PERMISSION_MODE="auto"
CLAUDE="$HOME/.local/bin/claude"
RUN_AT="2026-11-16 04:30:00"
LOCK="logs/claude.lock"
PIDS="logs/night.pids"   # one "name pid" pair per line

# read -d '' instead of $(cat <<EOF): macOS bash 3.2 miscounts apostrophes inside $(...).
IFS= read -r -d '' PROMPT <<'EOF'
PROGRESS.md'yi oku. ÖNCE şunu yap (Eren onayladı): data/samples/gold_pool.jsonl içindeki 240 altın set yorumunu (140 puzzle + 100 Okey) plan/taxonomy.md'ye göre, sadece metne bakarak (yıldızı kullanmadan) etiketle ve data/labels/fable_gold.jsonl dosyasına yaz (fable_labels.jsonl ile aynı format, labeler fable-5.2, metin yok). Sadece bu iş için gold_pool.jsonl'u okuman serbest; data/labels/gold_puzzle.jsonl ve data/labels/gold_okey.jsonl dosyalarını (Eren'in etiketleri) ASLA okuma. fable_gold.jsonl eğitime girmez, onu sadece src/evaluate.py okur. Gerekirse src/label_batch.py'yi bu dosyalarla çalışacak şekilde uyarla. Bu işi ayrı commit'le. SONRA 1. yükseltmeyi yap: Fable havuzunu oyun başına 400'e çıkar (eldeki yorum yetmeyen oyunlarda olabildiğince). Altın set ve her metinden tek yorum kuralları geçerli. Yeni yorumları /etiketle ile etiketle. Doğrulama setindeki 280 yorumu değiştirme, yeni etiketlerin hepsi eğitim setine girsin. Etiketleme bitince BERTurk'ü tüm eğitim setiyle yeniden eğit ve öğrenme eğrisini çiz (350/700/1.120/tüm eğitim), her nokta aynı doğrulama setiyle ölçülsün. Her parti öncesinde ve sonrasında kotayı ölç, %88'de dur. Ayrı commit at, sonunda /kapanis çalıştır, push yapma.
EOF

log() { echo "[$(date '+%Y-%m-%d %H:%M:%S')] $*"; }
epoch() { date -j -f '%Y-%m-%d %H:%M:%S' "$1" +%s; }
alive() { kill -0 "$1" 2>/dev/null; }
pid_of() { awk -v n="$1" '$1 == n { p = $2 } END { print p }' "$PIDS" 2>/dev/null; }
drop_own_lock() { if grep -q '^owner=night run$' "$LOCK" 2>/dev/null; then rm -f "$LOCK"; fi; }

if [ "${1:-}" = "stop" ]; then
  [ -f "$PIDS" ] || { echo "no scheduled run is recorded"; exit 0; }
  # The script goes first so it cannot start the run.
  for name in script claude caffeinate; do
    pid=$(pid_of "$name")
    if [ -n "$pid" ] && alive "$pid"; then kill "$pid" && echo "stopped $name ($pid)"; fi
  done
  pkill -P "$(pid_of script)" sleep 2>/dev/null
  drop_own_lock
  rm -f "$PIDS"
  exit 0
fi

old=$(pid_of script)
if [ -n "$old" ] && alive "$old"; then echo "a scheduled run is already active (pid $old)"; exit 1; fi
echo "script $$" > "$PIDS"

caffeinate -ims -w $$ &
echo "caffeinate $!" >> "$PIDS"
log "scheduled: one run at $RUN_AT (model=$MODEL, permission mode=$PERMISSION_MODE); Mac kept awake until it ends"

target=$(epoch "$RUN_AT")
while [ "$(date +%s)" -lt "$target" ]; do sleep 30; done

if [ -e "$LOCK" ]; then
  log "not starting: $LOCK exists (another Claude Code session is working in this folder)"
  rm -f "$PIDS"
  exit 0
fi

log "RUN starting"
"$CLAUDE" -p "$PROMPT" --model "$MODEL" --permission-mode "$PERMISSION_MODE" < /dev/null &
pid=$!
echo "claude $pid" >> "$PIDS"
printf 'pid=%s\nowner=night run\nstarted=%s\n' "$pid" "$(date '+%Y-%m-%d %H:%M:%S')" > "$LOCK"
wait "$pid"
log "RUN finished with exit code $?"
drop_own_lock
rm -f "$PIDS"
