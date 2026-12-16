# 6. Share with family

The [`kit/`](../kit) folder is a double-click installer for people who will never open a terminal. They need
a Windows laptop on the same Wi-Fi as their Android TV, and about 10 minutes.

## Build the kit

```
kit\
  READ ME FIRST.txt      5 plain steps: developer options, network debugging, IP, Install.bat, debugging off
  Install.bat            asks for the TV's address, installs, copies the pictures, sets the screensaver
  Uninstall.bat          puts their old screensaver back and removes the app
  files\install.ps1      the actual work, readable
  files\PhotoScreensaver.apk   <- copy here: cleanyourtv\addons\photo-screensaver\app\build\outputs\apk\release\app-release.apk
  pictures\              <- copy your 7 scenes here
```

Add a preview picture if you like (the contact sheet of all scenes), add the Clean Your TV `LICENSE` file to
`files\` (the app is MIT-licensed), then zip the folder. Ours was 1.5 MB. Or download the ready-made **Sassy
kit** from the [Releases](https://github.com/kishorerabhinav/android-tv-makeover/releases) page and swap in your own pictures.

## What Install.bat does

1. Downloads Google's platform-tools (adb) the first time, from `dl.google.com`.
2. Connects to the TV and waits for "Allow" on screen. On newer TVs that use **Wireless debugging with a
   pairing code**, it asks for the pairing address and code and runs `adb pair` first.
3. Installs the app, allows it to auto-start (TCL) and allows rough location (temperature).
4. Copies every picture into the app through its file provider.
5. Saves the TV's current screensaver and timeout (so Uninstall can put them back), then sets the new
   screensaver, 60 s per picture, 5 idle minutes.
6. Shows the screensaver once, disconnects, and reminds them to switch network debugging off.

It installs nothing else and disables nothing. We tested the kit end to end on our own TV before sharing it.

Next: [7. Lock it down](07-lock-it-down.md)
