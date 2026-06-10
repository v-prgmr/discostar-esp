import gc
import socket
import cfg, hw, wifi, api, led


def reset_all():
    cfg.reset_all()
    wifi.apply()


def run():
    hw.init()
    cfg.load()
    hw.stop()
    if not hw.home_if_closed():
        hw.fb_reset()
    led.init()
    wifi.apply()
    s = socket.socket()
    s.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
    s.bind(("0.0.0.0", 80))
    s.listen(1)
    s.settimeout(0.1)
    u = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    u.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
    u.bind(("0.0.0.0", 4210))
    u.settimeout(0)
    ul = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    ul.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
    ul.bind(("0.0.0.0", 4211))
    ul.settimeout(0)
    print("API ready", wifi.AP_SSID)
    while 1:
        hw.tick_btn(reset_all)
        hw.fb_tick()
        try:
            b, _ = u.recvfrom(32)
            hw.stream_to(float(b.decode("utf-8", "ignore").strip()))
        except OSError:
            pass
        except Exception:
            pass
        try:
            b, _ = ul.recvfrom(48)
            led.handle(b)
        except OSError:
            pass
        except Exception:
            pass
        led.tick()
        hw.tick_guard()
        hw.tick_move()
        try:
            c, _ = s.accept()
        except OSError:
            gc.collect()
            continue
        try:
            c.settimeout(1)
            b = c.recv(768)
            if b:
                c.send(api.handle(b.decode("utf-8", "ignore")).encode("utf-8"))
        except Exception:
            pass
        try:
            c.close()
        except Exception:
            pass
        gc.collect()
