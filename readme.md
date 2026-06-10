# DiscoStar Setup & Servo Control (README)

## Overview

This guide shows how to:

* Flash MicroPython onto an ESP8266
* Upload `boot.py` and `main.py`
* Connect a servo
* Send commands over HTTP

---

## 1. Setup Python Environment

```bash
python3 -m venv esptool
source esptool/bin/activate
pip install --upgrade pip
pip install esptool mpremote
```

---

## 2. Download Firmware

Download the latest ESP8266 firmware:

```
https://micropython.org/download/ESP8266_GENERIC/
```

Example file:

```
ESP8266_GENERIC-xxxxxx.bin
```

---

## 3. Find Serial Port

```bash
ls /dev/ttyUSB* /dev/ttyACM*
```

Example:

```
/dev/ttyUSB0
```

---

## 4. Erase Flash

```bash
esptool --port /dev/ttyUSB0 erase-flash
```

---

## 5. Flash Firmware

```bash
esptool --port /dev/ttyUSB0 --baud 460800 write-flash --flash-size=detect 0x0 ~/Downloads/ESP8266_GENERIC.bin
```

---

## 6. Test MicroPython

```bash
mpremote connect /dev/ttyUSB0 repl
```

You should see:

```
>>>
```

Exit:

```
Ctrl + X
```

---

## 7. Upload Files

Place `boot.py` and `main.py` in your working directory.

```bash
mpremote connect /dev/ttyUSB0 fs cp boot.py :boot.py
mpremote connect /dev/ttyUSB0 fs cp main.py :main.py
```

Verify:

```bash
mpremote connect /dev/ttyUSB0 fs ls
```

---

## 8. Reset ESP

```bash
mpremote connect /dev/ttyUSB0 reset
```

Check logs:

```bash
mpremote connect /dev/ttyUSB0 repl
```

---

## 9. Get IP Address

Inside REPL:

```python
import network
wlan = network.WLAN(network.STA_IF)
print(wlan.ifconfig())
```

Example:

```
('192.168.1.77', '255.255.255.0', '192.168.1.1', '192.168.1.1')
```

---

## 10. Send Commands

From your laptop:

```bash
curl "http://192.168.1.77/status"
curl "http://192.168.1.77/api/status"
curl "http://192.168.1.77/api/open-full"
```

API is exposed at:

```bash
http://192.168.4.1/api/status
```

---

## Servo Wiring (3-pin servo)

```
Servo Signal  → D5 (GPIO14)
Servo VCC     → 5V
Servo GND     → GND
```

---

## Notes

* `boot.py` runs first (WiFi setup)
* `main.py` runs automatically after boot
* ESP starts AP mode with SSID `DiscoStar#1` (password `420goldenstar69`)
* A long-press button on D6 (GPIO12), held for 5s, clears calibration + STA Wi-Fi config
* UI is meant to run on client device (`client_spa.html`) and call ESP API
* Use external 5V supply for servo (recommended)
* Always connect **common GND**
* Avoid using D0 for PWM
* Recommended pins: D5, D6, D7

### API Endpoints

* `GET /api/status`
* `GET /api/feedback`
* `GET /api/speed?value=-100..100`
* `GET /api/stop`
* `GET /api/open-full`
* `GET /api/close-full`
* `GET /api/open-close` (legacy alias for `close-full`)
* `GET /api/calibration/set-direction?open=forward|backward`
* `GET /api/calibration/reset`
* `GET /api/wifi/save?mode=ap|apsta&ssid=...&password=...`

### Limit Switch Wiring

* Open limit switch on `D1` (GPIO5), input pull-up, switch to GND
* Close limit switch on `D2` (GPIO4), input pull-up, switch to GND

### Client SPA

Use `client_spa.html` from your laptop/phone browser and set base URL to `http://192.168.4.1`.
If needed, serve it with a local static server:

```bash
python3 -m http.server 8080
```

---

## Useful Commands

List files:

```bash
mpremote connect /dev/ttyUSB0 fs ls
```

Delete file:

```bash
mpremote connect /dev/ttyUSB0 fs rm main.py
```

Reset board:

```bash
mpremote connect /dev/ttyUSB0 reset
```

Open REPL:

```bash
mpremote connect /dev/ttyUSB0 repl
```

---

## Troubleshooting

**No REPL:**

* Check correct port
* Close other serial tools

**Servo not moving:**

* Check signal → D5
* Check power supply
* Verify PWM code

**WiFi not connecting:**

* Check SSID/password in `boot.py`

---
