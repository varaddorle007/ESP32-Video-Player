/*
 * ESP32 OLED Video Player
 * Author: Varad Dorle (varaddorle007)
 * https://github.com/varaddorle007
 *
 * Plays monochrome video frames (stored in flash / PROGMEM) on a
 * 128x64 SSD1306 OLED over I2C.
 *
 * Wiring (default ESP32 DevKit):
 *   OLED VCC -> 3.3V
 *   OLED GND -> GND
 *   OLED SDA -> GPIO 21
 *   OLED SCL -> GPIO 22
 *
 * Libraries (Arduino Library Manager):
 *   - Adafruit GFX Library
 *   - Adafruit SSD1306
 *   - Adafruit BusIO
 */

#include <Wire.h>
#include <Adafruit_GFX.h>
#include <Adafruit_SSD1306.h>

#include "video_frames.h"

#define SCREEN_WIDTH 128
#define SCREEN_HEIGHT 64
#define OLED_RESET -1
#define OLED_ADDRESS 0x3C

#define I2C_SDA 21
#define I2C_SCL 22

Adafruit_SSD1306 display(SCREEN_WIDTH, SCREEN_HEIGHT, &Wire, OLED_RESET);

void setup() {
  Serial.begin(115200);

  Wire.begin(I2C_SDA, I2C_SCL);
  Wire.setClock(400000);  // Fast I2C for smoother playback

  if (!display.begin(SSD1306_SWITCHCAPVCC, OLED_ADDRESS)) {
    Serial.println(F("SSD1306 not found. Check wiring / I2C address."));
    while (true) {
      delay(1000);
    }
  }

  display.clearDisplay();
  display.setTextColor(SSD1306_WHITE);
  display.setTextSize(1);
  display.setCursor(28, 28);
  display.print(F("ESP32 VIDEO"));
  display.display();

  Serial.println(F("ESP32 OLED Video Player ready"));
  Serial.print(F("Frames: "));
  Serial.println(VIDEO_FRAME_COUNT);
  Serial.print(F("Delay ms: "));
  Serial.println(VIDEO_FRAME_DELAY);

  delay(1500);
}

void playVideo() {
  for (int i = 0; i < VIDEO_FRAME_COUNT; i++) {
    display.clearDisplay();

    // videoFrames is a PROGMEM 2D array: [frame][1024 bytes]
    // On ESP32, PROGMEM maps to flash and drawBitmap can read it directly.
    display.drawBitmap(
      0,
      0,
      videoFrames[i],
      SCREEN_WIDTH,
      SCREEN_HEIGHT,
      SSD1306_WHITE
    );

    display.display();
    delay(VIDEO_FRAME_DELAY);
  }
}

void loop() {
  playVideo();
  delay(500);  // Short pause before looping
}
