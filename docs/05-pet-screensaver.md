# 5. Pet screensaver

![Screensaver on the TV](../images/screensaver-on-tv.png)

Seven scenes of your pet rotate one a minute, each with a big iOS lock-screen-style clock, the date and the
live temperature where the TV is. It starts after 5 minutes without a button press; any button wakes the TV
back to where it was.

## 5.1 Make the scenes from one photo

```powershell
py -3 -m pip install pillow
py -3 scripts\make_pet_scenes.py --photo my-dog.png --name Bruno --subtitle "Golden Retriever" --out scenes
```

You get `scenes\01-bruno-dusk.jpg` … `07-bruno-monsoon.jpg` (1920×1080): dusk, starry night, northern
lights, snowy mountains, golden hour, black-and-white portrait and monsoon rain. The caption reads
"Bruno's TV"; change it with `--title "The Sharma Family"`.

**Getting a clean cut-out:**

| Your photo | Use |
|---|---|
| Already a PNG with a transparent background | `--mode alpha` (picked automatically) |
| On an iPhone: open the photo, **touch and hold the pet**, choose **Copy** or **Share**, save as PNG | `--mode alpha`. Best results |
| Pet in front of a plain wall, sheet or sky | `--mode plain`; if pale fur gets eaten, lower `--tolerance` (default 18), if background stays, raise it |
| Busy background (sofa, garden) | Remove the background first (iPhone as above, or any background remover), then `--mode alpha` |

The Sassy example uses the cartoon-sky photo from her app:

```powershell
py -3 scripts\make_pet_scenes.py --photo examples\sassy\sassy-source.png --name Sassy --subtitle "Saint Bernard" --mode sky --out scenes
```

Design notes: the pet stands on the right and the top-left stays dark, because that's where the clock
goes. The caption sits bottom-left but **inside** the area the screensaver's slow zoom-and-drift never crops.
Our first version had it at the edge and the zoom cut it off.

## 5.2 Patch the screensaver: big clock and weather

The screensaver is Clean Your TV's [photo-screensaver add-on](https://github.com/Gathin23/cleanyourtv/tree/main/addons/photo-screensaver).
Out of the box it shows a small time line at the bottom, with the clock and weather switched off. Our patch
makes it look like an iPhone lock screen:

```powershell
cd cleanyourtv
git apply ..\android-tv-makeover\patches\photo-screensaver-ios-clock.patch
```

- the clock moves to the **top-left**: date and temperature on a small line (`Wednesday, 16 December  15° ☾`),
  then the time in **128sp medium weight, 12-hour** (`7:15`), no AM/PM, like iOS;
- **clock and weather are on by default** (Google TV has no settings screen for third-party screensavers,
  so defaults are what you get);
- a soft dark fade behind the clock so it stays readable on bright pictures.

Files changed: `res/layout/overlay.xml`, `Options.java`, `SettingsActivity.java`, `res/values/strings.xml`.

### Optional: Wi-Fi and internet card

A second patch, applied after the first, adds a small glass card under the clock with the TV's own connection:

```powershell
git apply ..\android-tv-makeover\patches\photo-screensaver-network-card.patch
```

![Screensaver with the Wi-Fi and internet card](../images/screensaver-network-card.png)

- **Line 1:** signal bars, then `Wi-Fi · Excellent · 5 GHz · 780 Mbps` (or `Ethernet · Connected`);
- **Line 2:** `Internet · Online · 11 ms`, with a green dot (amber while checking, red when offline);
- refreshed every minute, only while the screensaver runs.

**Privacy.** It never reads the Wi-Fi name, the TV's address or your public IP. The only request is Android's own
connectivity check (`https://connectivitycheck.gstatic.com/generate_204`, an empty reply); the latency is the
quickest of three tries on one kept-alive connection. It adds two permissions Android grants without asking,
`ACCESS_WIFI_STATE` and `ACCESS_NETWORK_STATE`. There is no speed test: a real one downloads several MB each time.

**Why not router insights?** Connected devices, total traffic and router uptime live behind the router's admin
login. Reading them would mean storing the router password on the TV, and an ISP firmware update can break it
silently. This card sticks to what the TV can measure about itself.

Files: new `NetworkStatus.java`, `SignalBars.java`, `res/drawable/net_card.xml` and a unit test; changes to
`Scene.java`, `Options.java`, `SettingsActivity.java` (an on-by-default switch), `overlay.xml`, `strings.xml` and
`AndroidManifest.xml`.

### Optional: animations that follow the weather and the time

A third patch, applied after the network card, adds a particle layer around the pet:

```powershell
git apply ..\android-tv-makeover\patches\photo-screensaver-weather-effects.patch
```

![Six looks of the weather animations](../images/screensaver-weather-effects.jpg)

| Temperature | Effect |
|---|---|
| below 8° | snow |
| 8–15° | autumn leaves, spinning and flipping |
| 16–24° | fireflies (drifting dandelion seeds by day) |
| 25–31° | sun motes and slow sun rays (amber fireflies at night) |
| 32° and above | rising embers with trails and a heat glow |

The time of day shades it: a moonlit glow and slower particles at night (8 pm–5 am), rose-gold at dawn,
amber at dusk. Particles have depth (near ones bigger, faster, haloed) and a shared wind with gusts. They stay on
the right side and fade out before the clock. Measured on the TCL G07: 60 fps, 0 janky frames.

An on-by-default switch in the screensaver's settings turns it off. To preview a look:
`adb shell am start -n com.gathin.photodream/.SlideshowActivity --ei fx_temp 35 --ei fx_hour 18`.

### Optional: live 3D scenes

A fourth patch, applied after the weather animations, swaps the pictures for real-time 3D scenes drawn on the TV's
GPU, with your pet's cut-out standing over them:

```powershell
git apply ..\android-tv-makeover\patches\photo-screensaver-live-3d.patch
```

![The five live 3D scenes on the TV, with frame rates](../images/screensaver-live-3d.jpg)

| Scene | What moves |
|---|---|
| Open ocean | rolling swell, sky reflections, sun or moon glitter; blue by day, gold at sunset, moonlit at night |
| Aurora lake | aurora curtains over snowy ridges, mirrored in a rippling lake |
| Liquid chrome | polished metal blobs merging and splitting under studio lights |
| Deep nebula | a slow flight into glowing gas and dust, stars streaming past |
| Silk | a satin sheet in slow waves; teal by day, wine at sunset, navy at night |

Each scene runs 4 minutes and fades into the next. They are fragment shaders drawn at a reduced size and scaled
up; each scene steps its size down by itself until it runs at 30 fps or better. On the TCL G07 (Mali-G31): ocean
32 fps, aurora 31, chrome 36, nebula 31, silk 44.

**The pet's cut-out.** Make a transparent PNG once and send it to the app as `pet.png`:

```powershell
cd android-tv-makeover\scripts
python -c "import make_pet_scenes as m; p=m.cutout(r'..\examples\sassy\sassy-source.png','sky'); p.resize((round(p.width*900/p.height),900)).save('pet.png')"
adb push pet.png /data/local/tmp/pet.png
adb shell "content write --uri content://com.gathin.photodream.files/pet.png < /data/local/tmp/pet.png; rm /data/local/tmp/pet.png"
```

Use your own photo and `--mode` as in 5.1 (`'alpha'` for a PNG with transparency, `'plain'` for an even
background). The caption under the scene is the TV's device name (5.4). The switch **Live 3D scenes** in the
screensaver's settings turns it off and brings the pictures back. Preview one scene at an hour:
`adb shell am start -n com.gathin.photodream/.SlideshowActivity --ei live_scene 0 --ei fx_hour 18`.

## 5.3 Build, install and send the pictures

```powershell
$env:JAVA_HOME = "<full path>\buildtools\jdk17"
$env:ANDROID_HOME = "<full path>\buildtools\android-sdk"
powershell -ExecutionPolicy Bypass -File addons\photo-screensaver\build-and-install.ps1 -TvHost 192.168.1.50

# rough location, for the temperature only
..\android-tv-makeover\platform-tools\adb.exe -s 192.168.1.50:5555 shell pm grant com.gathin.photodream android.permission.ACCESS_COARSE_LOCATION

mkdir addons\photo-screensaver\pictures
copy ..\android-tv-makeover\scenes\*.jpg addons\photo-screensaver\pictures\
powershell -ExecutionPolicy Bypass -File addons\photo-screensaver\sync.ps1 -TvHost 192.168.1.50 -Seconds 60 -IdleMinutes 5 -Start
```

`sync.ps1` copies the pictures into the app, makes it the TV's screensaver, sets 60 s per picture and 5 idle
minutes, and starts it so you can look. Undo with `sync.ps1 -TvHost 192.168.1.50 -Off`.

If you use the Clean Your TV launcher, also set `"home_idle_clock_minutes": 0` in your theme. Otherwise the
launcher shows its own clock screen before the screensaver gets a chance.

**Replacing pictures later:** on Android 11 the adb shell can't list the app's picture folder, so `sync.ps1`
can't see old files to delete them. Remove one yourself:

```powershell
platform-tools\adb.exe -s 192.168.1.50:5555 shell content delete --uri content://com.gathin.photodream.files/pictures/OLD-NAME.jpg
```

## 5.4 Optional: rename the TV

The name your phone, Chromecast and Bluetooth show ("Sassy's TV" for us):

```powershell
platform-tools\adb.exe -s 192.168.1.50:5555 shell "settings put global device_name \"Sassy's TV\""
platform-tools\adb.exe -s 192.168.1.50:5555 shell "settings put secure bluetooth_name \"Sassy's TV\""
```

Or on the TV: **Settings → System → About → Device name**.

Next: [6. Share with family](06-share-with-family.md)
