# ESP32 OLED Video Player

**Author:** [Varad Dorle](https://github.com/varaddorle007) (`varaddorle007`)

Play any video on a **128×64 SSD1306 OLED** connected to an **ESP32**.

This project converts a normal video into monochrome bitmap frames, stores them in flash (`PROGMEM`), and plays them in a loop on the OLED. No SPIFFS upload step. No PlatformIO required. Arduino IDE is enough.

---

## What you get

| File / folder | Purpose |
|---|---|
| `ESP32_video_player/ESP32_video_player.ino` | Firmware — plays frames on the OLED |
| `ESP32_video_player/video_frames.h` | Generated frame data (demo included) |
| `convert_video.py` | Converts your MP4/AVI/etc. into `video_frames.h` |
| `requirements.txt` | Python packages for the converter |

---

## Hardware

### Parts
- ESP32 DevKit (or compatible)
- SSD1306 OLED **128×64**, I2C (address usually `0x3C`)
- 4 jumper wires

### Wiring

```
OLED pin     ESP32 pin
--------     ---------
VCC      ->  3.3V
GND      ->  GND
SDA      ->  GPIO 21
SCL      ->  GPIO 22
```

> Some OLED modules are 5V-tolerant on VCC, but **3.3V is the safe choice** with ESP32.

If your board uses different I2C pins, edit these lines in the sketch:

```cpp
#define I2C_SDA 21
#define I2C_SCL 22
```

If the display address is `0x3D` instead of `0x3C`, change `OLED_ADDRESS`.

---

## Software setup

### 1. Arduino IDE
1. Install [Arduino IDE](https://www.arduino.cc/en/software)
2. Add ESP32 board support: **File → Preferences → Additional boards manager URLs**
   ```
   https://raw.githubusercontent.com/espressif/arduino-esp32/gh-pages/package_esp32_index.json
   ```
3. **Tools → Board → Boards Manager** → search **esp32** → install **esp32 by Espressif Systems**
4. Install libraries (**Tools → Manage Libraries**):
   - **Adafruit GFX Library**
   - **Adafruit SSD1306**
   - **Adafruit BusIO**

### 2. Python (only to convert your own videos)
```bash
pip install -r requirements.txt
```

---

## Quick start (use the included demo)

1. Open `ESP32_video_player/ESP32_video_player.ino` in Arduino IDE  
   *(folder name must match the `.ino` name)*
2. Select your board: **Tools → Board → ESP32 Arduino → ESP32 Dev Module** (or your variant)
3. Select the correct COM port
4. Click **Upload**
5. OLED should show `ESP32 VIDEO`, then play the demo in a loop

---

## Upload your own video

### Step 1 — Convert

```bash
python convert_video.py your_video.mp4
```

That writes `ESP32_video_player/video_frames.h`.

Useful options:

```bash
# 8 FPS = fewer frames = less flash usage
python convert_video.py your_video.mp4 --fps 8

# Custom output path
python convert_video.py your_video.mp4 -o ESP32_video_player/video_frames.h

# Tune black/white look (0–255)
python convert_video.py your_video.mp4 --threshold 120
```

### Step 2 — Flash
Open the sketch again and **Upload**.

---

## How it works

1. **`convert_video.py`**
   - Reads your video with OpenCV
   - Samples frames at the target FPS
   - Letterboxes to 128×64 (keeps aspect ratio)
   - Converts to high-contrast black & white
   - Packs pixels into Adafruit GFX bitmap bytes (8 horizontal pixels per byte, MSB first)
   - Writes a C header: `videoFrames[frame][1024]` in `PROGMEM`

2. **`ESP32_video_player.ino`**
   - Starts I2C + SSD1306
   - Loops through every frame
   - Draws each frame with `display.drawBitmap(...)`
   - Delays by `VIDEO_FRAME_DELAY` (set from your chosen FPS)

Because frames live in flash, playback is simple and reliable. Tradeoff: longer / higher-FPS videos use more flash.

### Flash size tip
Each frame is **1024 bytes**.

| Frames | Approx size |
|---:|---:|
| 100 | ~100 KB |
| 200 | ~200 KB |
| 500 | ~500 KB |

Most ESP32 modules have **4 MB** flash; the Arduino app partition is often ~1.2–1.9 MB. Keep videos short or lower `--fps` if upload fails with a size error.

---

## Troubleshooting

| Problem | Fix |
|---|---|
| Blank OLED | Check wiring, 3.3V power, and I2C address (`0x3C` vs `0x3D`) |
| `SSD1306 not found` in Serial Monitor | Wrong SDA/SCL pins or bad cable |
| Sketch too big | Lower `--fps` or shorten the video, then reconvert |
| Image too dark / bright | Change `--threshold` (try 80–140) |
| Wrong COM port | Device Manager (Windows) → Ports (COM & LPT) |
| Python can't open video | Install `opencv-python` and use a normal `.mp4` |

Open **Tools → Serial Monitor** at **115200 baud** for status messages.

---

## Project structure

```
ESP32-Video-Player/
├── ESP32_video_player/
│   ├── ESP32_video_player.ino   # firmware
│   └── video_frames.h           # frame data (demo included)
├── convert_video.py
├── requirements.txt
├── LICENSE
└── README.md
```

---

## License

MIT License © 2026 **Varad Dorle** ([@varaddorle007](https://github.com/varaddorle007))

---

## Author

Built and maintained by **Varad Dorle**.

- GitHub: [github.com/varaddorle007](https://github.com/varaddorle007)
