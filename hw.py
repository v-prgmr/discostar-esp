import utime
from machine import ADC, Pin, PWM
import cfg

SERVO_PIN = 14
BTN_PIN = 12
LO_PIN = 5
LC_PIN = 4
STOP_D = 77
MIN_D = 51
MAX_D = 102
RUN_SPEED = 25
RUN_TIMEOUT = 20000
RESET_HOLD_MS = 5000
ADC_MAX = 1023
WRAP_T = 500

IDLE = 0
OPEN = 1
CLOSE = 2
TO_POS = 3
STREAM = 4
STREAM_TIMEOUT = 500

servo = None
btn = None
lo = None
lc = None
adc = None
speed = 0
run_speed = RUN_SPEED
mode = IDLE
move_start = 0
target = -1
stream_value = -1
stream_last = 0
stream_reason = "none"
bs = -1
bl = 0
fr = -1
fl = -1
tn = 0
fu = -1
fw = 0
fh = 0


def init():
    global servo, btn, lo, lc, adc
    servo = PWM(Pin(SERVO_PIN), freq=50)
    btn = Pin(BTN_PIN, Pin.IN)
    lo = Pin(LO_PIN, Pin.IN, Pin.PULL_UP)
    lc = Pin(LC_PIN, Pin.IN, Pin.PULL_UP)
    adc = ADC(0)


def duty(v):
    if v > 100:
        v = 100
    if v < -100:
        v = -100
    if v == 0:
        return STOP_D
    if v > 0:
        return int(STOP_D + (MAX_D - STOP_D) * v / 100)
    return int(STOP_D + (STOP_D - MIN_D) * v / 100)


def set_speed(v):
    global speed
    if v > 100:
        v = 100
    if v < -100:
        v = -100
    speed = int(v)
    servo.duty(duty(speed))


def set_run_speed(v):
    global run_speed
    if v > 100:
        v = 100
    if v < 1:
        v = 1
    run_speed = int(v)
    return run_speed


def open_hit():
    return lo.value() == 0


def close_hit():
    return lc.value() == 0


def fb_reset():
    global fr, fl, tn, fu, fw
    fr = adc.read()
    fl = fr
    tn = 0
    fw = 0
    fu = fr


def home_if_closed():
    global fh
    if close_hit():
        fb_reset()
        fh = 1
    else:
        fh = 0
    return fh


def fb_tick():
    global fr, fl, tn, fu, fw
    r = adc.read()
    if fl >= 0:
        d = r - fl
        if d < -WRAP_T:
            tn += 1
            fw += 1
        elif d > WRAP_T:
            tn -= 1
            fw += 1
    fr = r
    fl = r
    fu = tn * (ADC_MAX + 1) + r


def stop():
    global mode
    mode = IDLE
    set_speed(0)


def ospeed():
    return run_speed if cfg.d["od"] > 0 else -run_speed


def cspeed():
    return -ospeed()


def start_open():
    global mode, move_start
    if not (cfg.d["cd"] and fh):
        return 0
    if open_hit():
        stop()
        return 1
    mode = OPEN
    move_start = utime.ticks_ms()
    set_speed(ospeed())
    return 1


def start_close():
    global mode, move_start
    if close_hit():
        home_if_closed()
        stop()
        return 1
    mode = CLOSE
    move_start = utime.ticks_ms()
    set_speed(cspeed())
    return 1


def start_to(v):
    global mode, move_start, target
    if not (cfg.d["cd"] and fh):
        return 0
    if v < 0:
        v = 0
    if v > 1:
        v = 1
    target = int(cfg.d["fc"] + (cfg.d["fo"] - cfg.d["fc"]) * v)
    if abs(fu - target) <= cfg.d["tl"]:
        stop()
        return 1
    mode = TO_POS
    move_start = utime.ticks_ms()
    if fu < target:
        set_speed(ospeed())
    else:
        set_speed(cspeed())
    return 1


def stream_to(v):
    global mode, target, stream_value, stream_last, stream_reason
    if not (cfg.d["cd"] and fh):
        stream_reason = "not_ready"
        return 0
    if v < 0:
        v = 0
    if v > 1:
        v = 1
    stream_value = v
    target = int(cfg.d["fc"] + (cfg.d["fo"] - cfg.d["fc"]) * v)
    stream_last = utime.ticks_ms()
    mode = STREAM
    if abs(fu - target) <= cfg.d["tl"]:
        set_speed(0)
        stream_reason = "near"
    elif fu < target:
        set_speed(ospeed())
        stream_reason = "open"
    else:
        set_speed(cspeed())
        stream_reason = "close"
    return 1


def stream_active():
    return stream_last != 0 and utime.ticks_diff(utime.ticks_ms(), stream_last) <= STREAM_TIMEOUT


def tick_stream():
    global mode, stream_last, stream_reason
    if stream_last == 0:
        return
    if not stream_active():
        if mode == STREAM:
            stream_reason = "timeout_close"
            stream_last = 0
            start_close()
        return
    mode = STREAM
    if abs(fu - target) <= cfg.d["tl"]:
        set_speed(0)
        stream_reason = "near"
    elif open_hit() and fu < target:
        stream_reason = "open_limit"
        stop()
    elif close_hit() and fu > target:
        home_if_closed()
        stream_reason = "close_limit"
        stop()
    elif fu < target:
        set_speed(ospeed())
        stream_reason = "open"
    else:
        set_speed(cspeed())
        stream_reason = "close"


def tick_move():
    global stream_reason
    tick_stream()
    if mode == STREAM:
        return
    if mode == IDLE:
        return
    if utime.ticks_diff(utime.ticks_ms(), move_start) > RUN_TIMEOUT:
        stop()
    elif mode == OPEN and open_hit():
        stop()
    elif mode == CLOSE and close_hit():
        home_if_closed()
        stop()
    elif mode == TO_POS:
        if abs(fu - target) <= cfg.d["tl"]:
            stop()
        elif open_hit() and speed * ospeed() > 0:
            stop()
        elif close_hit() and speed * cspeed() > 0:
            home_if_closed()
            stop()
    elif mode == STREAM:
        if utime.ticks_diff(utime.ticks_ms(), stream_last) > STREAM_TIMEOUT:
            stream_reason = "timeout"
            stop()
        elif abs(fu - target) <= cfg.d["tl"]:
            set_speed(0)
            stream_reason = "near"
        elif open_hit() and fu < target:
            stream_reason = "open_limit"
            stop()
        elif close_hit() and fu > target:
            home_if_closed()
            stream_reason = "close_limit"
            stop()
        elif fu < target:
            set_speed(ospeed())
            stream_reason = "open"
        else:
            set_speed(cspeed())
            stream_reason = "close"


def tick_guard():
    if mode == IDLE and speed != 0:
        if open_hit() and speed * ospeed() > 0:
            stop()
        elif close_hit() and speed * cspeed() > 0:
            home_if_closed()
            stop()


def tick_btn(reset_cb):
    global bs, bl
    n = utime.ticks_ms()
    if btn.value() == 1:
        if bs < 0:
            bs = n
        elif not bl and utime.ticks_diff(n, bs) >= RESET_HOLD_MS:
            bl = 1
            stop()
            reset_cb()
    else:
        bs = -1
        bl = 0
