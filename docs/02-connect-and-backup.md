# 2. Connect and back up

## 2.1 Switch on network debugging on the TV

1. **Settings → System → About**, scroll to **Android TV OS build** and press OK on it **7 times** until it
   says "You are now a developer".
2. **Settings → System → Developer options**, switch on **Network debugging** (on some TVs "ADB debugging"
   or "Wireless debugging").
3. **Settings → Network & Internet → your Wi-Fi** and note the **IP address**, for example `192.168.1.50`.
   Tip: reserve that address for the TV in your router, so it doesn't change between steps.

## 2.2 Get the repo and connect

```powershell
git clone https://github.com/kishorerabhinav/android-tv-makeover
cd android-tv-makeover
powershell -ExecutionPolicy Bypass -File scripts\connect.ps1 -TvHost 192.168.1.50
```

The first run downloads Google's platform-tools (adb) into `platform-tools\`. Nothing is installed on
Windows. When the TV shows **"Allow network debugging?"**, tick **Always allow from this computer** and
choose **Allow**.

> If it says `unauthorized`, the prompt timed out or was answered too late. Run `connect.ps1` again and
> press Allow on the fresh prompt. That happened to us the first time.

The script prints what the TV is. Ours:

```
Model:        Smart TV
Device/board: G07 / rtd2851a
Android:      11 (SDK 30)
Fingerprint:  TCL/G07_4K_GB_NF/G07:11/RP1A.200622.001/AR13:user/release-keys
Launcher:     com.google.android.apps.tv.launcherx/.home.HomeActivity
```

The **device/board** (`G07`) and **Android version** tell you which debloat list fits your TV.

## 2.3 Back up the package lists

```powershell
powershell -ExecutionPolicy Bypass -File scripts\backup-packages.ps1 -TvHost 192.168.1.50
```

This writes `backup\enabled-packages.txt` and `backup\disabled-packages.txt`. Ours had 121 enabled
packages; 3 came disabled from the factory (`au.com.stan.and`, `tv.wuaki.apptv`, `com.tcl.smartalexa`).
Keep these files: they are the "before" picture of your TV.

Next: [3. Remove the bloat](03-remove-bloat.md)
