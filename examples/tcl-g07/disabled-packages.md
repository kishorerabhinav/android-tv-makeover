# TCL G07 (iFFALCON / TCL Google TV, Android 11): what we disabled

Board `G07`, platform `rtd2851a`, Android 11 (SDK 30), build `RP1A.200622.001/AR13`, 2 GB RAM, TCL IR/BT
remote `RC902V`. All 14 were disabled with `pm disable-user --user 0`, in three batches, with Home, Wi-Fi and
the remote checked after each. All stayed disabled after a reboot. Home, Wi-Fi, every remote button and HDMI
kept working.

| Batch | Package | What it is |
|---|---|---|
| 1 | `com.tcl.guard` | TCL "TGuard": device-use tracking and a "cleaner" |
| 1 | `com.tcl.useragreement` | Privacy-agreement prompts feeding TCL's business data service |
| 1 | `com.google.android.feedback` | Google's crash/feedback reporter |
| 1 | `com.tcl.esticker` | Retail-demo sticker overlay |
| 1 | `com.tcl.notereminder` | Reminders fed by TCL's message box |
| 2 | `com.google.android.partnersetup` | Partner (OEM) setup and client-ID customisation |
| 2 | `com.google.android.onetimeinitializer` | Runs once after first setup |
| 2 | `android.autoinstalls.config.google.gtvpai` | Pushes partner "recommended" app installs |
| 2 | `com.google.android.syncadapters.calendar` | Calendar sync, unused on a TV |
| 3 | `com.tcl.waterfall.overseas` | TCL's content "waterfall" recommendations |
| 3 | `com.tcl.dashboard` | TCL Home panel with promos |
| 3 | `com.tcl.messagebox` | Pushed messages and promos |
| 3 | `com.tcl.tv.tclhome_passive` | TCL home content, starts at boot |
| 3 | `com.tcl.usercenter` | TCL account |

[`disabled-packages.txt`](disabled-packages.txt) has the plain list, ready for `disable-batch.ps1`.

**Kept on purpose:** `com.tcl.launcherx`, `com.google.android.apps.tv.launcherx`, `setupwraith`, `com.tcl.ttvs`
(firmware updates), voice (`katniss`, `com.tcl.assistant`), Chromecast (`mediashell`),
`com.google.android.tv.remote.service` (phone remote via the Google TV app), Play Store, Settings, inputs.

Undo all: `restore.bat`, or

```powershell
foreach ($p in Get-Content examples\tcl-g07\disabled-packages.txt) { platform-tools\adb.exe -s 192.168.1.50:5555 shell pm enable $p }
```
