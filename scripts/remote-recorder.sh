# Records, for 15 minutes, which app comes to the front while you press buttons on the REAL remote, so a
# remote test can be checked afterwards (an `input keyevent` from adb proves nothing about the real remote).
#
#   adb push scripts/remote-recorder.sh /data/local/tmp/remote-recorder.sh
#   adb shell sh /data/local/tmp/remote-recorder.sh > remote-test-log.txt
#   (press the buttons, then Ctrl+C)          adb shell rm /data/local/tmp/remote-recorder.sh
#
# On Git Bash for Windows put MSYS_NO_PATHCONV=1 in front of the adb push, or it rewrites /data/... paths.
last=""
i=0
while [ $i -lt 900 ]; do
  a=$(dumpsys activity activities | grep -m1 mResumedActivity | sed 's/.* u0 //; s/ t[0-9]*}//')
  if [ "$a" != "$last" ]; then echo "$(date +%H:%M:%S) $a"; last="$a"; fi
  sleep 1
  i=$((i+1))
done
