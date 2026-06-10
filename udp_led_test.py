import argparse
import colorsys
import math
import random
import socket
import time


def clamp(v, lo, hi):
    if v < lo:
        return lo
    if v > hi:
        return hi
    return v


def parse_rgb(s):
    p = s.split(",")
    if len(p) != 3:
        raise ValueError("RGB must be r,g,b")
    return [int(clamp(int(x), 0, 255)) for x in p]


def scaled_rgb(rgb, scale):
    return [int(clamp(c * scale, 0, 255)) for c in rgb]


def main():
    p = argparse.ArgumentParser(description="Stream RGB brightness packets to ESP LED UDP endpoint.")
    p.add_argument("--host", default="192.168.4.1", help="ESP IP address")
    p.add_argument("--port", type=int, default=4211, help="ESP LED UDP port")
    p.add_argument("--hz", type=float, default=20.0, help="send rate")
    p.add_argument(
        "--mode",
        choices=("fixed", "hue", "pulse", "breathe", "strobe", "fire", "sparkle"),
        default="fixed",
    )
    p.add_argument("--rgb", default="255,255,255", help="RGB value r,g,b")
    p.add_argument("--brightness", type=float, default=1.0, help="brightness 0..1")
    p.add_argument("--speed", type=float, default=1.0, help="animation speed multiplier")
    args = p.parse_args()

    rgb = parse_rgb(args.rgb)
    bri = clamp(args.brightness, 0.0, 1.0)
    delay = 1.0 / args.hz if args.hz > 0 else 0.05
    sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    addr = (args.host, args.port)
    hue = 0.0
    pulse = 0.0
    pulse_dir = 1.0
    strobe_on = False
    start = time.time()

    print("Streaming LED to %s:%d mode=%s rgb=%s bri=%.2f" % (args.host, args.port, args.mode, args.rgb, bri))
    try:
        while True:
            if args.mode == "hue":
                r, g, b = colorsys.hsv_to_rgb(hue, 1.0, 1.0)
                rgb = [int(r * 255), int(g * 255), int(b * 255)]
                v = bri
                hue = (hue + 0.01 * args.speed) % 1.0
            elif args.mode == "pulse":
                pulse += 0.03 * args.speed * pulse_dir
                if pulse >= bri:
                    pulse = bri
                    pulse_dir = -1.0
                elif pulse <= 0:
                    pulse = 0
                    pulse_dir = 1.0
                v = pulse
            elif args.mode == "breathe":
                phase = (time.time() - start) * args.speed
                v = ((math.sin(phase * math.pi * 2) + 1.0) / 2.0) * bri
            elif args.mode == "strobe":
                strobe_on = not strobe_on
                v = bri if strobe_on else 0.0
            elif args.mode == "fire":
                heat = random.uniform(0.35, 1.0) * bri
                rgb = [255, random.randint(35, 130), random.randint(0, 18)]
                v = heat
            elif args.mode == "sparkle":
                if random.random() < 0.25 * args.speed:
                    rgb = scaled_rgb(parse_rgb(args.rgb), random.uniform(0.4, 1.0))
                    v = bri
                else:
                    v = 0.05 * bri
            else:
                v = bri

            msg = "%d,%d,%d,%.3f" % (rgb[0], rgb[1], rgb[2], v)
            sock.sendto(msg.encode("ascii"), addr)
            print(msg)
            time.sleep(delay)
    except KeyboardInterrupt:
        print("\nstopped")


if __name__ == "__main__":
    main()
