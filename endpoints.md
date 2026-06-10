# DiscoStar Endpoints

## Base URLs

Direct ESP AP:

```text
http://192.168.4.1
```

Router/STA example:

```text
http://192.168.0.65
```

Replace `192.168.0.65` with the ESP `ip` shown by `/api/status`.

## HTTP API

### Status

```text
GET /api/status
```

Example:

```bash
curl "http://192.168.0.65/api/status"
```

### Open Full

```text
GET /api/open-full
```

Example:

```bash
curl "http://192.168.0.65/api/open-full"
```

Requires calibration done (`cd=1`) and feedback homed (`fh=1`).

### Close Full

```text
GET /api/close-full
```

Example:

```bash
curl "http://192.168.0.65/api/close-full"
```

### Open To Value

```text
GET /api/open-to?value=0..1
```

Examples:

```bash
curl "http://192.168.0.65/api/open-to?value=0"
curl "http://192.168.0.65/api/open-to?value=0.5"
curl "http://192.168.0.65/api/open-to?value=1"
```

`0` means closed calibration point. `1` means open calibration point.

### Set Run Speed

```text
GET /api/run-speed?value=1..100
```

Example:

```bash
curl "http://192.168.0.65/api/run-speed?value=50"
```

This speed is reused by `open-full`, `close-full`, `open-to`, and motor UDP streaming.

## UDP Streaming

### Motor Gesture Stream

Port:

```text
4210
```

Packet format:

```text
plain ASCII float, 0.0 to 1.0
```

Packet examples:

```text
0
0.25
0.75
1
```

Python sine wave example:

```python
import math
import socket
import time

addr = ("192.168.0.65", 4210)
sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)

while True:
    v = (math.sin(time.time()) + 1) / 2
    sock.sendto(("%.3f" % v).encode("ascii"), addr)
    time.sleep(0.1)
```

Notes:

- Requires calibration done (`cd=1`) and feedback homed (`fh=1`).
- Reuses the current `/api/run-speed` value.
- If UDP packets stop for 500 ms, the motor starts a full close.
- Status fields: `uv` last UDP value, `ua` ms since packet, `us` stream active, `ur` stream reason, `tg` target.

Test script example:

```bash
python3 udp_stream_test.py --host 192.168.0.65 --mode sine --hz 10
```

### LED Color Stream

Port:

```text
4211
```

Packet format:

```text
r,g,b,brightness
```

Where:

```text
r,g,b      = 0..255
brightness = 0.0..1.0
```

Packet examples:

```text
255,0,0,1
0,255,0,0.5
255,120,20,0.8
```

Python fire example:

```python
import random
import socket
import time

addr = ("192.168.0.65", 4211)
sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)

while True:
    r = 255
    g = random.randint(35, 130)
    b = random.randint(0, 18)
    brightness = random.uniform(0.35, 1.0)
    msg = "%d,%d,%d,%.3f" % (r, g, b, brightness)
    sock.sendto(msg.encode("ascii"), addr)
    time.sleep(0.05)
```

Notes:

- LED data pin: D7 / GPIO13.
- LED output order: RBG.
- LED count is configured by `ln` in `cfg.json`.
- Current intended LED count: 2.
- If LED UDP packets stop for 500 ms, LEDs turn off.
- Status fields: `lr`, `lg`, `lb` last RGB; `lv` brightness; `la` ms since LED packet; `le` LED active; `ln` LED count.

Test script example:

```bash
python3 udp_led_test.py --host 192.168.0.65 --mode fire --hz 20 --brightness 0.7
```

### LED Set Color

```text
GET /api/led/set?r=R&g=G&b=B&v=BRIGHTNESS
```

Example:

```bash
curl "http://192.168.0.65/api/led/set?r=255&g=0&b=255&v=0.7"
```

### LED Strobe

```text
GET /api/led/strobe?r=R&g=G&b=B&v=BRIGHTNESS&ms=10000
```

Example:

```bash
curl "http://192.168.0.65/api/led/strobe?r=255&g=0&b=255&v=0.7&ms=10000"
```

The master panel uses a fixed 10 second strobe.

### LED Purple Fire Test

```text
GET /api/led/fire?ms=10000&v=BRIGHTNESS
```

Example:

```bash
curl "http://192.168.0.65/api/led/fire?ms=10000&v=0.7"
```

This plays an ESP-side purple fire animation for the requested duration in milliseconds. The SPA has a **Test Purple Fire** button for this endpoint and uses the LED brightness field.

Turn LEDs off manually:

```bash
curl "http://192.168.0.65/api/led/off"
```
