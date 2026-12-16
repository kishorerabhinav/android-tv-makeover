# Troubleshooting

Everything here actually happened during the makeover, with the fix that worked.

| Problem | Cause | Fix |
|---|---|---|
| `adb connect` says **unauthorized** after pressing Allow | The prompt was answered late, or an old prompt was answered | `adb disconnect`, `adb connect` again, press Allow on the fresh prompt |
| Netflix / YouTube / Gear buttons do nothing after a launcher change | On TCL these buttons are handled by the stock launcher | Keep the stock launcher enabled: install with `-StockLauncher none -HomeKeyService` and set `stock_home_redirect` (step 4) |
| Home goes to the old Google TV home | Stock launcher still owns HOME | Make sure HomeKeyService is on: `adb shell settings get secure enabled_accessibility_services` should list `com.gathin.tvhome/...HomeKeyService` |
| Sponsored rows / ads still on the Google TV home | They come from Google's launcher, not from TCL apps | A different launcher is the only real fix (step 4) |
| Projectivy settings don't stick | Projectivy saves only when you leave its settings with **Back** | Use Back, not Home |
| `settings put secure enabled_accessibility_services '""'` → "Bad arguments" | Empty value through adb quoting | `settings delete secure enabled_accessibility_services` |
| Gradle build fails with a duplicate resource | A backup file (e.g. `config.xml.orig`) was left inside `res/values` | Keep backups outside `res/` |
| `gradlew.bat is not recognized` | Run from the wrong folder | Use the full path, or the `build-and-install.ps1` script |
| `java -version` shows up as an error in PowerShell | Java prints its version on stderr | Not a problem |
| Screensaver caption cut off at the edge | The slow zoom (Ken Burns) crops the edges | Keep text at least ~13% in from the edges (`make_pet_scenes.py` does) |
| Old picture keeps appearing after a new sync | Android 11 hides the app's folder from adb, so sync can't delete old files | `adb shell content delete --uri content://com.gathin.photodream.files/pictures/<name>` |
| The launcher's own clock shows instead of the screensaver | Launcher idle clock beats the system screensaver | `"home_idle_clock_minutes": 0` in the theme |
| No temperature on the screensaver | Location permission or location consent missing | `adb shell pm grant com.gathin.photodream android.permission.ACCESS_COARSE_LOCATION`; TV Settings → Location on |
| `adb push` from Git Bash goes to `C:/Program Files/Git/data/...` | Git Bash rewrites `/data/...` paths | Put `MSYS_NO_PATHCONV=1` in front, or use PowerShell |
| Wi-Fi drops after disabling setup apps (other TCL firmware) | `setupwraith` owned the saved network | Forget and re-join Wi-Fi in Settings before disabling (step 3.2). We never disable setupwraith |
| `notereminder` / `usercenter` enabled again after reboot | AR07 firmware re-enables them at boot | Harmless; hide them with `hidden_apps` |

## A note on "RAM booster" / "performance" buttons

We were asked for a one-click "boost" widget and decided against it. On Android 11 such buttons only kill
background apps, which Android restarts within minutes; the gain is tiny and short-lived. What really helped
was disabling the TCL services (step 3) and, on a 2 GB TV, turning down the heaviest launcher effects
(step 4.4).
