import cfg

AP_SSID = "DiscoStar#2"
AP_PASS = "420goldenstar69"


def apply():
    import network
    ap = network.WLAN(network.AP_IF)
    ap.active(True)
    try:
        ap.config(essid=AP_SSID, password=AP_PASS, authmode=network.AUTH_WPA_WPA2_PSK)
    except Exception:
        ap.config(essid=AP_SSID)
    sta = network.WLAN(network.STA_IF)
    sta.active(True)
    try:
        if cfg.d["so"] and cfg.d["ss"]:
            if not sta.isconnected():
                sta.connect(cfg.d["ss"], cfg.d["sp"])
        else:
            sta.disconnect()
    except Exception:
        pass


def sta_info():
    import network
    sta = network.WLAN(network.STA_IF)
    ip = ""
    try:
        ip = sta.ifconfig()[0]
    except Exception:
        pass
    return sta.isconnected(), ip
