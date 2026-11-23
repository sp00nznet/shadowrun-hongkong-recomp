#!/bin/sh
# smoke.sh REPO PREFSKEY EXE DATADIR NAME SECS SCALE
# Plays tools/newgame-input.txt load-tolerantly: starts once the game log shows the main
# menu, feeds one command at a time (its waits scaled by SCALE), and as soon as the log
# shows the first map loading, stops and asks the game for screenshots at +45/+75/+105 s.
# Prefs are snapshotted and put back.
R=$1; KEY=$2; EXE=$3; DATA=$4; N=$5; S=$6; K=$7
cd "$R" || exit 1
W=$(cygpath -m "$R/work"); LOG="$R/game/$DATA/output_log.txt"; IN="work/${N}_input.txt"
MSYS_NO_PATHCONV=1 reg export "HKCU\\Software\\$KEY" "work/${N}_prefs.reg" /y >/dev/null 2>&1 && had=1 || had=0
rm -f "$LOG"
(
  until grep -q "FileLoader switching to project" "$LOG" 2>/dev/null; do sleep 2; done; sleep 20
  while IFS= read -r l; do
    l=${l%$'\r'}
    grep -q "Load map file" "$LOG" && break
    case "$l" in
      "wait "*) sleep $(awk -v ms="${l#wait }" -v k=$K 'BEGIN { printf "%.1f", ms * k / 1000 }');;
      "") ;;
      *) echo "$l" >> "$IN";;
    esac
  done < tools/newgame-input.txt
  until grep -q "Load map file" "$LOG" 2>/dev/null; do sleep 2; done
  for t in 45 75 105; do sleep 30; [ $t = 45 ] && sleep 15; echo "shot $W/${N}_map$t.png" >> "$IN"; done
) &
FEED=$!
py -3 tools/hiddenrun.py --prefs "$KEY" --pref Settings.IsFullScreen=0 --pref Settings.ResolutionFullScreen=0 \
  --secs $S --out work/$N -- $EXE -force-d3d11 -screen-width 1280 -screen-height 720 | tail -1
kill $FEED 2>/dev/null
MSYS_NO_PATHCONV=1 reg delete "HKCU\\Software\\$KEY" /f >/dev/null 2>&1
[ $had = 1 ] && MSYS_NO_PATHCONV=1 reg import "work/${N}_prefs.reg" >/dev/null 2>&1
echo "prefs restored (existed before: $had)"
