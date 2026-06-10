import ujson

FILE = "cfg.json"
N = 3

d = {
    "od": 1, "so": 0, "ss": "", "sp": "",
    "cd": 0, "fc": 0, "fo": 0, "tl": 40,
    "ln": 2,
    "cc": 0, "oc": 0,
    "c0": 0, "c1": 0, "c2": 0,
    "o0": 0, "o1": 0, "o2": 0,
}


def load():
    try:
        with open(FILE, "r") as f:
            x = ujson.loads(f.read())
    except Exception:
        return
    if not isinstance(x, dict):
        return
    for k in d:
        if k in x:
            d[k] = x[k]
    if "open_dir" in x:
        d["od"] = x["open_dir"]
    if "cal_done" in x:
        d["cd"] = x["cal_done"]
    if "fb_closed" in x:
        d["fc"] = x["fb_closed"]
    if "fb_open" in x:
        d["fo"] = x["fb_open"]
    if "fb_tol" in x:
        d["tl"] = x["fb_tol"]
    if "closed_samples" in x:
        a = x["closed_samples"]
        d["cc"] = min(len(a), N)
        for i in range(d["cc"]):
            d["c" + str(i)] = a[i]
    if "open_samples" in x:
        a = x["open_samples"]
        d["oc"] = min(len(a), N)
        for i in range(d["oc"]):
            d["o" + str(i)] = a[i]


def save():
    with open(FILE, "w") as f:
        f.write(ujson.dumps(d))


def reset_cal():
    d["cd"] = 0
    d["fc"] = 0
    d["fo"] = 0
    d["tl"] = 40
    d["cc"] = 0
    d["oc"] = 0
    for k in ("c0", "c1", "c2", "o0", "o1", "o2"):
        d[k] = 0
    save()


def reset_all():
    d.update({"od": 1, "so": 0, "ss": "", "sp": ""})
    reset_cal()


def add_closed(v):
    if d["cc"] >= N:
        return 0
    d["c" + str(d["cc"])] = v
    d["cc"] += 1
    d["cd"] = 0
    save()
    return 1


def add_open(v):
    if d["oc"] >= N:
        return 0
    d["o" + str(d["oc"])] = v
    d["oc"] += 1
    d["cd"] = 0
    save()
    return 1


def avg(prefix, count):
    if count <= 0:
        return 0
    s = 0
    for i in range(count):
        s += d[prefix + str(i)]
    return int(s / count)
