# 7. Lock it down

## 7.1 Test with the real remote

Record what comes on screen while you press buttons, so the test is checked rather than assumed:

```powershell
platform-tools\adb.exe -s 192.168.1.50:5555 push scripts\remote-recorder.sh /data/local/tmp/remote-recorder.sh
platform-tools\adb.exe -s 192.168.1.50:5555 shell sh /data/local/tmp/remote-recorder.sh > remote-test-log.txt
```

With the real remote, about 3 seconds apart: **Home**, **Netflix** button then **Back**, **Home**, **YouTube**
button then **Home**, **Input** (pick HDMI) then **Home**, **mic** (say "weather") then **Back**, **power
off and on**, then **Home**. Stop with Ctrl+C and read `remote-test-log.txt`:

```
19:19:31 com.gathin.tvhome/.MainActivity                          <- new home screen
19:20:22 com.gathin.photodream/android.service.dreams.DreamActivity  <- screensaver started by itself
19:26:01 com.google.android.katniss/...SearchResultActivity        <- mic / voice search
19:26:21 com.google.android.youtube.tv/...MainActivity              <- YouTube button
19:27:45 com.gathin.tvhome/.MainActivity                          <- Home from YouTube
```

The Input list is an overlay, so it doesn't show up as an app. Then remove the recorder:
`platform-tools\adb.exe -s 192.168.1.50:5555 shell rm /data/local/tmp/remote-recorder.sh`.

## 7.2 Switch off network debugging

On the TV: **Settings → System → Developer options → Network debugging: OFF**. For extra safety, tap
**Revoke USB debugging authorisations**, then switch **Developer options** off at the top.

## 7.3 Prove the port is closed

```powershell
powershell -ExecutionPolicy Bypass -File scripts\check-port.ps1 -TvHost 192.168.1.50
```

```
TV reachable on the network: yes
Port 5555 is CLOSED: network debugging is off. Done.
```

If it says **OPEN**, debugging is still on: go back to 7.2.

That's it. Enjoy your TV.
