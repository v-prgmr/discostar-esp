import ujson
import utime
import cfg, hw, wifi, led

MIN_TRAVEL = 500


def dec(s):
    o = ""
    i = 0
    while i < len(s):
        c = s[i]
        if c == "+":
            o += " "
        elif c == "%" and i + 2 < len(s):
            try:
                o += chr(int(s[i + 1:i + 3], 16))
                i += 2
            except Exception:
                o += c
        else:
            o += c
        i += 1
    return o


def parse(path):
    if "?" not in path:
        return path, {}
    p, q = path.split("?", 1)
    d = {}
    for it in q.split("&"):
        if not it:
            continue
        if "=" in it:
            k, v = it.split("=", 1)
            d[dec(k)] = dec(v)
        else:
            d[dec(it)] = ""
    return p, d


def res(code, typ, body):
    return "HTTP/1.1 " + code + "\r\nContent-Type: " + typ + "\r\nAccess-Control-Allow-Origin: *\r\nConnection: close\r\n\r\n" + body


def js(o):
    return res("200 OK", "application/json", ujson.dumps(o))


def status():
    sc, ip = wifi.sta_info()
    c = cfg.d
    ua = -1 if hw.stream_last == 0 else utime.ticks_diff(utime.ticks_ms(), hw.stream_last)
    return js({"ok":1,"s":hw.speed,"rs":hw.run_speed,"m":hw.mode,"tg":hw.target,"uv":hw.stream_value,"ua":ua,"us":1 if hw.stream_active() else 0,"ur":hw.stream_reason,"lr":led.lr,"lg":led.lg,"lb":led.lb,"lv":led.lv,"la":led.age(),"le":led.active,"lm":led.mode,"ln":led.count,"ol":hw.open_hit(),"cl":hw.close_hit(),"fr":hw.fr,"fl":hw.fl,"tn":hw.tn,"fw":hw.fw,"fu":hw.fu,"wt":hw.WRAP_T,"fh":hw.fh,"cd":c["cd"],"fc":c["fc"],"fo":c["fo"],"tr":c["fo"]-c["fc"],"tl":c["tl"],"cc":c["cc"],"oc":c["oc"],"rq":cfg.N,"od":c["od"],"so":c["so"],"sc":sc,"ss":c["ss"],"ip":ip})


def call(path, q):
    c = cfg.d
    if path == "/api/status":
        return status()
    if path == "/api/calibration/status":
        return js({"ok":1,"c0":c["c0"],"c1":c["c1"],"c2":c["c2"],"o0":c["o0"],"o1":c["o1"],"o2":c["o2"],"fc":c["fc"],"fo":c["fo"],"cd":c["cd"]})
    if path == "/api/speed":
        hw.stop()
        try:
            hw.set_speed(int(q.get("value", "0")))
        except Exception:
            hw.set_speed(0)
        return js({"ok":1,"s":hw.speed})
    if path == "/api/run-speed":
        try:
            v = int(q.get("value", "25"))
        except Exception:
            v = 25
        return js({"ok":1,"rs":hw.set_run_speed(v)})
    if path == "/api/led/count":
        try:
            n = int(q.get("value", "2"))
        except Exception:
            n = 2
        return js({"ok":1,"ln":led.set_count(n)})
    if path == "/api/led/set":
        try:
            r = int(q.get("r", "255"))
            g = int(q.get("g", "0"))
            b = int(q.get("b", "255"))
            v = float(q.get("v", "1"))
        except Exception:
            return js({"ok":0,"r":"bad_value"})
        led.mode = 0
        led.set_rgb(r, g, b, v)
        return js({"ok":1,"lr":led.lr,"lg":led.lg,"lb":led.lb,"lv":led.lv})
    if path == "/api/led/strobe":
        try:
            r = int(q.get("r", "255"))
            g = int(q.get("g", "0"))
            b = int(q.get("b", "255"))
            v = float(q.get("v", "1"))
            ms = int(q.get("ms", "10000"))
        except Exception:
            return js({"ok":0,"r":"bad_value"})
        return js({"ok":led.strobe(r, g, b, v, ms),"lm":led.mode})
    if path == "/api/led/fire":
        try:
            ms = int(q.get("ms", "10000"))
        except Exception:
            ms = 10000
        try:
            v = float(q.get("v", "0.7"))
        except Exception:
            v = 0.7
        return js({"ok":led.fire(ms, v),"lm":led.mode})
    if path == "/api/led/off":
        led.off()
        return js({"ok":1})
    if path == "/api/stop":
        hw.stop()
        return js({"ok":1})
    if path == "/api/feedback/reset":
        if not hw.home_if_closed():
            hw.fb_reset()
        return js({"ok":1,"fr":hw.fr,"fu":hw.fu,"fh":hw.fh})
    if path == "/api/calibration/capture-closed":
        if not hw.close_hit():
            return js({"ok":0,"r":"close_limit"})
        hw.home_if_closed()
        if not cfg.add_closed(hw.fu):
            return js({"ok":0,"r":"closed_full"})
        return js({"ok":1,"v":hw.fu,"cc":c["cc"],"rq":cfg.N})
    if path == "/api/calibration/capture-open":
        if not hw.fh:
            return js({"ok":0,"r":"not_homed"})
        if not hw.open_hit():
            return js({"ok":0,"r":"open_limit"})
        if not cfg.add_open(hw.fu):
            return js({"ok":0,"r":"open_full"})
        return js({"ok":1,"v":hw.fu,"oc":c["oc"],"rq":cfg.N})
    if path == "/api/calibration/finalize":
        if c["cc"] < cfg.N or c["oc"] < cfg.N:
            return js({"ok":0,"r":"need_samples"})
        fc = cfg.avg("c", c["cc"])
        fo = cfg.avg("o", c["oc"])
        if abs(fo - fc) < MIN_TRAVEL:
            return js({"ok":0,"r":"travel_small","tr":fo-fc})
        c["fc"] = fc
        c["fo"] = fo
        c["cd"] = 1
        cfg.save()
        return js({"ok":1,"fc":fc,"fo":fo,"tr":fo-fc,"cd":1})
    if path == "/api/calibration/reset":
        cfg.reset_cal()
        return js({"ok":1})
    if path == "/api/calibration/set-direction":
        c["od"] = -1 if q.get("open", "forward") == "backward" else 1
        cfg.save()
        return js({"ok":1,"od":c["od"]})
    if path == "/api/open-full":
        return js({"ok":hw.start_open()})
    if path == "/api/open-to":
        try:
            v = float(q.get("value", "0"))
        except Exception:
            return js({"ok":0,"r":"bad_value"})
        return js({"ok":hw.start_to(v),"v":v,"tg":hw.target})
    if path == "/api/close-full" or path == "/api/open-close":
        return js({"ok":hw.start_close()})
    if path == "/api/wifi/save":
        if q.get("mode", "ap") == "apsta" and q.get("ssid", ""):
            c["so"] = 1
            c["ss"] = q.get("ssid", "")
            c["sp"] = q.get("password", "")
        else:
            c["so"] = 0
            c["ss"] = ""
            c["sp"] = ""
        cfg.save()
        wifi.apply()
        return js({"ok":1,"so":c["so"]})
    return res("404 Not Found", "application/json", "{\"ok\":0}")


def handle(req):
    try:
        first = req.split("\r\n", 1)[0]
        p = first.split(" ")
        if len(p) < 2:
            return res("400 Bad Request", "text/plain", "bad")
        if p[0] == "OPTIONS":
            return res("204 No Content", "text/plain", "")
        path, q = parse(p[1])
        if path.startswith("/api/"):
            return call(path, q)
        return res("200 OK", "text/plain", "ESP API only")
    except Exception as e:
        return js({"ok":0,"e":str(e)})
