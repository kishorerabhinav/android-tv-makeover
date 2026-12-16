# Android TV makeover

Turn a cluttered, ad-filled Android TV / Google TV into something that feels like an Apple TV: a clean
home screen with a big clock and a glass dock of your favourite apps, none of the maker's tracking and
promo apps, and a screensaver starring your pet, with an iOS-style clock and the local temperature.

All of it is done **from a Windows laptop over your home Wi-Fi**. No rooting, no factory reset and nothing
uninstalled: every change can be undone, and the guide checks the TV after every step.

[![Intro video: before vs after (click for the full 60-second video)](images/intro-preview.gif)](https://github.com/kishorerabhinav/android-tv-makeover/raw/main/media/intro.mp4)

*Click the preview for the full 60-second intro video ([MP4](media/intro.mp4)).*

| Before: the stock Google TV home | After: the new home screen |
|---|---|
| ![Stock Google TV home with a sponsored ad](images/before-stock-home.png) | ![Apple TV-style home screen](images/home-screen.png) |

| Pet screensaver |
|---|
| ![Screensaver with clock and temperature](images/screensaver-on-tv.png) |

![Seven screensaver scenes made from one photo](images/sassy-scenes.jpg)

*The worked example is a TCL / iFFALCON Google TV (Android 11) and Sassy, a Saint Bernard. The seven scenes
above were all made from [one photo](examples/sassy/sassy-source.png) with
[`scripts/make_pet_scenes.py`](scripts/make_pet_scenes.py).*

## What you get

- **Less bloat**: the TV maker's tracking, "recommendation", promo and message apps switched off (disabled,
  never uninstalled), in small batches, with a check of Home, Wi-Fi and the remote after each one.
- **Apple TV-style home screen**: large clock and date, a frosted-glass dock with your six main apps, the
  rest in a tidy grid, NASA space wallpapers. Built from the open-source
  [Clean Your TV](https://github.com/Gathin23/cleanyourtv) launcher, with all remote buttons still working.
- **Pet screensaver**: seven cinematic scenes of your pet (dusk, starry night, northern lights, snowy
  mountains, golden hour, black-and-white portrait, monsoon rain), a big iOS lock-screen clock, the date and
  the live temperature. Starts after 5 idle minutes.
- **A family kit**: a zip anyone can double-click to put the same screensaver on their own TV.
- **A safe finish**: network debugging switched off again and the port checked closed.

## The steps

| # | Step | Time |
|---|---|---|
| 1 | [Before you start](docs/01-before-you-start.md): what works, what you need, the safety rules | 5 min |
| 2 | [Connect and back up](docs/02-connect-and-backup.md): adb over Wi-Fi, identify the TV, save package lists | 10 min |
| 3 | [Remove the bloat](docs/03-remove-bloat.md): disable in small batches, test after each | 20 min |
| 4 | [Apple TV-style home screen](docs/04-apple-tv-home.md): build and install the launcher, apply the theme | 45 min |
| 5 | [Pet screensaver](docs/05-pet-screensaver.md): make the scenes, add the big clock and weather | 30 min |
| 6 | [Share with family](docs/06-share-with-family.md): the double-click kit | 10 min |
| 7 | [Lock it down](docs/07-lock-it-down.md): remote test, debugging off, port 5555 closed | 5 min |
| - | [Troubleshooting](docs/troubleshooting.md): everything that went wrong for us, and the fix | |

Only want the screensaver? Do steps 1, 2 (connect only), 5 and 7.

## What's in this repo

```
docs/                  the guide, one page per step
scripts/               connect, backup, disable-batch (with a protected list), check-tv, check-port,
                       remote-recorder.sh, make_pet_scenes.py
patches/               screensaver patches (big clock, Wi-Fi/internet card, weather animations, live 3D scenes) and the dock/grid launcher patch
theme/config.json      the Apple TV-style theme used on the home screen
kit/                   the family installer (Install.bat / Uninstall.bat / READ ME FIRST.txt)
examples/tcl-g07/      the exact 14 packages disabled on the TCL G07 board, with what each one does
examples/sassy/        the source photo and the seven scenes
```

Ready-made downloads (the screensaver app with the big clock, and the Sassy family kit) are on the
[Releases](https://github.com/kishorerabhinav/android-tv-makeover/releases) page.

## Credits

- [Clean Your TV](https://github.com/Gathin23/cleanyourtv) by Gathin (MIT): the launcher, the debloat lists and
  the photo screensaver this guide builds on. This repo only adds documentation, helper scripts, a theme and
  two small patches.
- Google [platform-tools](https://developer.android.com/tools/releases/platform-tools) (adb), downloaded from
  Google by the scripts.
- Weather from [Open-Meteo](https://open-meteo.com). Wallpapers in the launcher theme are NASA photos.
- Not affiliated with Apple, Google, TCL or any TV maker. "Apple TV-style" describes the look only.

## License

MIT, see [LICENSE](LICENSE). The pictures of Sassy are shared for personal use with this guide.
