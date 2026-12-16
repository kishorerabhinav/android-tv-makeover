# 4. Apple TV-style home screen

![Home screen](../images/home-screen.png)

The look: a large clock and date at the top, the focused app's name in big type, a **frosted-glass dock**
with six apps (Netflix, Prime Video, YouTube, JioHotstar, Play Movies, YouTube Music), the remaining apps in
a **six-column grid** below, and slowly rotating NASA space wallpapers with captions.

It's the [Clean Your TV](https://github.com/Gathin23/cleanyourtv) launcher, built from source on your laptop
(it isn't on the Play Store), plus a theme file and a small config patch from this repo.

> Tried first: **Projectivy Launcher** from the Play Store. It works and is easier, but it couldn't get
> close to the Apple TV look, and its settings only save when you leave with **Back** (not Home). If you
> just want an ad-free launcher in 5 minutes, Projectivy is a fine choice.

## 4.1 Build tools (no install, about 3 GB)

Put these in one folder, for example `buildtools\`:

1. **JDK 17**: the Windows x64 zip from [Adoptium Temurin 17](https://adoptium.net/temurin/releases/?version=17),
   unzipped to `buildtools\jdk17`.
2. **Android command-line tools**: "Command line tools only" for Windows from
   [developer.android.com/studio](https://developer.android.com/studio#command-line-tools-only), unzipped to
   `buildtools\android-sdk\cmdline-tools\latest`.
3. The SDK parts:

```powershell
$env:JAVA_HOME = "$PWD\buildtools\jdk17"
$env:ANDROID_HOME = "$PWD\buildtools\android-sdk"
& "$env:ANDROID_HOME\cmdline-tools\latest\bin\sdkmanager.bat" --licenses
& "$env:ANDROID_HOME\cmdline-tools\latest\bin\sdkmanager.bat" "platforms;android-34" "build-tools;34.0.0" "platform-tools"
```

`--licenses` asks you to accept Google's Android SDK licence. Read it and answer `y`.

4. Clean Your TV's Python helper (it talks to the TV with the same adb key):

```powershell
cd cleanyourtv
py -3 -m venv tools\venv
tools\venv\Scripts\pip install -r tools\requirements.txt
```

## 4.2 Apply the dock/grid patch

The patches were made against Clean Your TV commit `30b33f1` (December 2026). If `git apply` fails on a
newer version, run `git checkout 30b33f1` first, or make the same small edits by hand.

```powershell
cd cleanyourtv
git apply ..\android-tv-makeover\patches\launcher-dock-and-grid.patch
```

It changes `launcher/app/src/main/res/values/config.xml` only:

| Setting | Stock | Ours | Why |
|---|---|---|---|
| `dock_apps` | 4 apps | + Play Movies, YouTube Music | six apps in the dock |
| `columns` | 4 | 6 | six-column grid |
| `rows_below_dock` | 0 | 1 | one row of apps visible under the dock |
| `dock_glass` | false | true | frosted-glass dock |
| `stock_home_redirect` | empty | `com.google.android.apps.tv.launcherx` | see below |

Change `dock_apps` to your own six. Find package names with
`platform-tools\adb.exe -s 192.168.1.50:5555 shell pm list packages -3`.

## 4.3 Build and install

```powershell
$env:JAVA_HOME = "<full path>\buildtools\jdk17"
$env:ANDROID_HOME = "<full path>\buildtools\android-sdk"
powershell -ExecutionPolicy Bypass -File launcher\build-and-install.ps1 -TvHost 192.168.1.50 -StockLauncher none -HomeKeyService
```

The first build downloads Gradle and takes 10-15 minutes. Later builds take about one minute.

**Why `-StockLauncher none -HomeKeyService`:** on TCL, the remote's Netflix, YouTube and Gear buttons are
handled by the stock Google TV launcher, so disabling it makes those buttons dead. This mode **keeps the
stock launcher enabled** and adds a small accessibility service (HomeKeyService) that brings you to the new
home screen whenever the stock one appears. With `stock_home_redirect` set, Home always lands on the new
launcher and every remote button keeps working.

Check: press **Home** on the remote. You should see the new home screen. `check-tv.ps1` will still say
"Home opens: launcherx": that's expected in this mode.

## 4.4 Apply the theme

```powershell
xcopy /e /i themes\aerial my-tv-theme                       # NASA wallpapers, captions and credits
copy /y ..\android-tv-makeover\theme\config.json my-tv-theme\config.json
del my-tv-theme\screenshot.jpg
powershell -ExecutionPolicy Bypass -File tools\theme.ps1 -TvHost 192.168.1.50 my-tv-theme
```

The [theme](../theme/config.json) turns on the cinematic home, glass dock, 12-hour clock, app glow and
wallpaper captions, and hides TCL's own utility apps from the grid (`hidden_apps`). Undo with
`tools\theme.ps1 -TvHost 192.168.1.50 -Reset`.

> Slow TV? Set `advanced_effects`, `app_glow`, `fade_rows` and `wallpaper_true_color` to `false` in
> `config.json` and push the theme again. Those effects cost the most on a 2 GB TV.

Next: [5. Pet screensaver](05-pet-screensaver.md)
