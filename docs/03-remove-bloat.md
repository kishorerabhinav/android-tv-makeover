# 3. Remove the bloat

## 3.1 Find the list for your TV

[Clean Your TV](https://github.com/Gathin23/cleanyourtv) keeps tested lists per board in its
`examples/` folder. Clone it next to this repo (you need it for step 4 anyway):

```powershell
git clone https://github.com/Gathin23/cleanyourtv
```

Open the list whose header matches your board from step 2 (ours: `examples\tcl-g07-google-tv\debloat.txt`).
Every line names a package and says what it does. **Read it before disabling anything**, and leave out
whatever you use.

For the TCL G07 we disabled 14 packages. They are listed with explanations in
[examples/tcl-g07/disabled-packages.md](../examples/tcl-g07/disabled-packages.md).

## 3.2 Re-join Wi-Fi first (TCL / Google TV)

On some TCL firmware the Wi-Fi network saved during first setup belongs to the setup wizard
(`setupwraith`). Before disabling anything: **Settings → Network & Internet → your Wi-Fi → Forget**, then
join it again. Now Settings owns the network and it survives whatever happens to the wizard. (We don't
disable `setupwraith` at all, but this costs a minute and removes the risk.)

## 3.3 Disable in small batches

```powershell
# batch 1: TCL tracking, agreement prompts, retail sticker, reminders, Google feedback
powershell -ExecutionPolicy Bypass -File scripts\disable-batch.ps1 -TvHost 192.168.1.50 com.tcl.guard com.tcl.useragreement com.google.android.feedback com.tcl.esticker com.tcl.notereminder
```

`disable-batch.ps1`:

- refuses any protected package (launchers, setupwraith, casting, voice, Play Store, Settings, inputs/HDMI,
  updater, remote, Bluetooth, Wi-Fi) and batches of more than 6;
- runs `pm disable-user --user 0` for each package (nothing is uninstalled or cleared);
- records each one in `disabled-by-me.txt` and rewrites **`restore.bat`**, which re-enables all of them;
- prints a health check: Wi-Fi connected, what Home opens, what's on screen, every disabled package's state.

**Then pick up the real remote** and check Home, Back, the Netflix/YouTube buttons and Input. Only then run
the next batch:

```powershell
# batch 2: partner setup, one-time init, Play auto-installs, calendar sync
powershell -ExecutionPolicy Bypass -File scripts\disable-batch.ps1 -TvHost 192.168.1.50 com.google.android.partnersetup com.google.android.onetimeinitializer android.autoinstalls.config.google.gtvpai com.google.android.syncadapters.calendar

# batch 3: TCL "waterfall" recommendations, dashboard promos, pushed messages, TCL home content, TCL account
powershell -ExecutionPolicy Bypass -File scripts\disable-batch.ps1 -TvHost 192.168.1.50 com.tcl.waterfall.overseas com.tcl.dashboard com.tcl.messagebox com.tcl.tv.tclhome_passive com.tcl.usercenter
```

## 3.4 Reboot and check

```powershell
platform-tools\adb.exe -s 192.168.1.50:5555 reboot
# wait about a minute, then
platform-tools\adb.exe connect 192.168.1.50:5555
powershell -ExecutionPolicy Bypass -File scripts\check-tv.ps1 -TvHost 192.168.1.50
```

All 14 stayed disabled after the reboot, Wi-Fi reconnected, and Home, the remote and HDMI worked.

> Some TCL firmware (AR07) re-enables `com.tcl.notereminder` and `com.tcl.usercenter` at every boot.
> `check-tv.ps1` shows them as "ENABLED again". It's harmless; hide them from the app grid instead (step 4's
> theme has a `hidden_apps` list).

## Something broke?

Double-click **`restore.bat`** (or run `adb shell pm enable <package>` for just the last batch) and reboot.

Next: [4. Apple TV-style home screen](04-apple-tv-home.md)
