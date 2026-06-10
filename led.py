import neopixel
import utime
from machine import Pin
import cfg

PIN = 13
TIMEOUT = 500

np = None
count = 0
lr = 0
lg = 0
lb = 0
lv = 0
last = 0
active = 0
mode = 0
anim_until = 0
anim_last = 0
ar = 255
ag = 0
ab = 255
av = 0.7
st_on = 0


def init():
    global np, count
    count = int(clamp(cfg.d.get("ln", 2), 1, 100))
    cfg.d["ln"] = count
    np = neopixel.NeoPixel(Pin(PIN), count)
    off()


def clamp(v, lo, hi):
    if v < lo:
        return lo
    if v > hi:
        return hi
    return v


def set_rgb(r, g, b, v):
    global lr, lg, lb, lv, last, active
    r = int(clamp(r, 0, 255))
    g = int(clamp(g, 0, 255))
    b = int(clamp(b, 0, 255))
    v = clamp(v, 0, 1)
    lr = r
    lg = g
    lb = b
    lv = v
    color = (int(r * v), int(b * v), int(g * v))
    for i in range(count):
        np[i] = color
    np.write()
    last = utime.ticks_ms()
    active = 1


def off():
    global lr, lg, lb, lv, last, active, mode
    mode = 0
    lr = 0
    lg = 0
    lb = 0
    lv = 0
    if np is None:
        return
    for i in range(count):
        np[i] = (0, 0, 0)
    np.write()
    last = 0
    active = 0


def tick():
    global mode, anim_last, st_on
    if mode == 1:
        now = utime.ticks_ms()
        if utime.ticks_diff(now, anim_until) > 0:
            off()
            return
        if utime.ticks_diff(now, anim_last) > 50:
            x = (now * 1103515245 + 12345) & 255
            r = 80 + (x % 120)
            g = x % 24
            b = 150 + ((x * 3) % 105)
            v = av * (0.35 + ((x % 65) / 100))
            set_rgb(r, g, b, v)
            mode = 1
            anim_last = now
        return
    if mode == 2:
        now = utime.ticks_ms()
        if utime.ticks_diff(now, anim_until) > 0:
            off()
            return
        if utime.ticks_diff(now, anim_last) > 120:
            st_on = 0 if st_on else 1
            if st_on:
                set_rgb(ar, ag, ab, av)
            else:
                set_rgb(0, 0, 0, 0)
            mode = 2
            anim_last = now
        return
    if active and last != 0 and utime.ticks_diff(utime.ticks_ms(), last) > TIMEOUT:
        off()


def set_count(n):
    if n < 1:
        n = 1
    if n > 100:
        n = 100
    cfg.d["ln"] = int(n)
    cfg.save()
    init()
    return cfg.d["ln"]


def handle(data):
    global mode
    try:
        mode = 0
        p = data.decode("utf-8", "ignore").strip().split(",")
        set_rgb(int(p[0]), int(p[1]), int(p[2]), float(p[3]))
        return 1
    except Exception:
        return 0


def fire(ms, v=0.7):
    global mode, anim_until, anim_last, av
    if ms < 1000:
        ms = 1000
    if ms > 60000:
        ms = 60000
    av = clamp(v, 0, 1)
    mode = 1
    anim_last = 0
    anim_until = utime.ticks_add(utime.ticks_ms(), int(ms))
    tick()
    return 1


def strobe(r, g, b, v, ms):
    global mode, anim_until, anim_last, ar, ag, ab, av, st_on
    if ms < 1000:
        ms = 1000
    if ms > 60000:
        ms = 60000
    ar = int(clamp(r, 0, 255))
    ag = int(clamp(g, 0, 255))
    ab = int(clamp(b, 0, 255))
    av = clamp(v, 0, 1)
    st_on = 0
    mode = 2
    anim_last = 0
    anim_until = utime.ticks_add(utime.ticks_ms(), int(ms))
    tick()
    return 1


def age():
    if last == 0:
        return -1
    return utime.ticks_diff(utime.ticks_ms(), last)
