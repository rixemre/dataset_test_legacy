#!/bin/bash
# Runs the pilot in the FOREGROUND (WSL ends background jobs when wsl.exe exits, so keep this
# terminal open). Run inside WSL:
#   bash "/mnt/c/.../TransAgent-master/flowguided/start_pilot.sh"
# Progress: tail -f "<repo>/flowguided/results/pilot_final_dotfix/run.log". Re-running resumes where it stopped.
FG="$(cd "$(dirname "$0")" && pwd)"
RUN=pilot_final_dotfix
LOG="$FG/results/$RUN/run.log"
cd ~/transagent && source venv/bin/activate && export PATH=$HOME/transagent/joern/joern-cli:$PATH
if pgrep -f run_pilot.py >/dev/null; then echo "a pilot is already running"; exit 1; fi
mkdir -p "$FG/results/$RUN"
rc=0
# default: Python->Java only (V0 and V1, then V2). `start_pilot.sh all` adds C++->Java. Finished work is skipped
if [ "$1" = "all" ]; then
  steps=("--direction cpp2java --variants v0,v1" "--direction py2java --direction cpp2java")
else
  steps=("--direction py2java --variants v0,v1" "--direction py2java")
fi
for args in "${steps[@]}"; do
  echo "##### $(date '+%F %T') start: $args" >> "$LOG"
  python "$FG/run_pilot.py" --run $RUN $args >> "$LOG" 2>&1 < /dev/null; rc=$?
  echo "##### $(date '+%F %T') exit code $rc: $args" >> "$LOG"
  [ $rc -eq 0 ] || break
done
# put Ollama's normal unload timer back
curl -s -m 600 localhost:11434/api/generate -d '{"model":"deepseek-coder:6.7b-instruct","keep_alive":"5m","options":{"num_ctx":6144}}' >/dev/null
exit $rc
