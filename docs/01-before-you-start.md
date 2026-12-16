# 1. Before you start

## Will it work on my TV?

| Works | Does not work |
|---|---|
| Android TV and Google TV: TCL, iFFALCON, Sony, Philips, Hisense (Android models), Xiaomi Mi TV, Nokia, OnePlus, Chromecast with Google TV, most Android TV boxes | Samsung (Tizen), LG (webOS), Fire TV (works partly, not covered here), Apple TV, Roku |

The debloat list in step 3 is exact for the **TCL G07 board** (iFFALCON / TCL Google TV, Android 11).
For other TVs, [Clean Your TV's examples folder](https://github.com/Gathin23/cleanyourtv/tree/main/examples)
has lists for many more boards; the method in this guide is the same.

## What you need

- A **Windows 10/11 laptop** on the same Wi-Fi as the TV. (macOS/Linux work too, with the `.sh` versions
  of Clean Your TV's scripts; this guide shows Windows.)
- The **TV remote**, to press "Allow" and to test buttons.
- For step 4 only: about **3 GB of free disk** for the Java and Android build tools (downloaded, no install).
- For step 5 only: **Python 3** (`winget install Python.Python.3.12`) and one photo of your pet.

## The safety rules

These are the rules we followed. They are the reason nothing broke.

1. **Disable, never uninstall.** Only `pm disable-user --user 0 <package>`. Never `pm uninstall`, never
   `pm clear`. A disabled app comes back with one command (`pm enable <package>`), and a factory reset brings
   everything back anyway.
2. **Never touch** the Google TV launcher (`com.google.android.apps.tv.launcherx` / `tvlauncher`), the
   TCL launcher (`com.tcl.launcherx`, the remote's buttons die without it on TCL), `setupwraith` (it can own
   the saved Wi-Fi network), anything for casting/Chromecast, voice, the Play Store, Settings, inputs/HDMI or
   the firmware updater. `scripts/disable-batch.ps1` refuses all of these.
3. **Back up first.** Save the lists of enabled and disabled packages before changing anything.
4. **Small batches.** Disable 4-6 packages at a time, then check Home, Wi-Fi and the remote. If something
   breaks you know which batch did it.
5. **Test with the real remote.** A key sent from the laptop (`input keyevent`) does not prove the physical
   remote works: TV makers route some remote buttons through their own apps.
6. **Close the door afterwards.** Network debugging lets anyone on your Wi-Fi control the TV. Switch it off
   at the end and check port 5555 is closed (step 7).

## Undo, at any point

- Re-enable everything you disabled: double-click `restore.bat` (written by `scripts/disable-batch.ps1`).
- Stock home screen back: `tools\theme.ps1 -TvHost <ip> -Reset` in Clean Your TV, or uninstall the launcher
  app (`adb shell pm uninstall com.gathin.tvhome`): the Google TV home takes over again.
- Old screensaver back: `kit\Uninstall.bat`, or `sync.ps1 -Off` in Clean Your TV's photo-screensaver folder.

Next: [2. Connect and back up](02-connect-and-backup.md)
