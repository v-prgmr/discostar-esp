import argparse
import math
import socket
import time


def clamp(v):
    if v < 0:
        return 0.0
    if v > 1:
        return 1.0
    return v


def value_for_mode(mode, t, fixed, min_value, max_value):
    if mode == "fixed":
        return clamp(fixed)
    return min_value + ((math.sin(t) + 1.0) / 2.0) * (max_value - min_value)


def main():
    p = argparse.ArgumentParser(description="Stream 0..1 float values to ESP UDP gesture endpoint.")
    p.add_argument("--host", default="192.168.4.1", help="ESP IP address")
    p.add_argument("--port", type=int, default=4210, help="ESP UDP port")
    p.add_argument("--hz", type=float, default=10.0, help="send rate")
    p.add_argument("--mode", choices=("sine", "ramp", "fixed"), default="sine")
    p.add_argument("--value", type=float, default=0.5, help="fixed mode value")
    p.add_argument("--min", type=float, default=0.0, help="minimum value for ramp/sine")
    p.add_argument("--max", type=float, default=1.0, help="maximum value for ramp/sine")
    p.add_argument("--step", type=float, default=0.01, help="step size for ramp mode")
    args = p.parse_args()

    delay = 1.0 / args.hz if args.hz > 0 else 0.1
    min_value = clamp(min(args.min, args.max))
    max_value = clamp(max(args.min, args.max))
    step = abs(args.step) if args.step != 0 else 0.01
    ramp_value = min_value
    ramp_dir = 1
    addr = (args.host, args.port)
    sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)

    print("Streaming to %s:%d mode=%s hz=%s range=%.3f..%.3f step=%.3f" % (args.host, args.port, args.mode, args.hz, min_value, max_value, step))
    try:
        while True:
            if args.mode == "ramp":
                v = ramp_value
                ramp_value += step * ramp_dir
                if ramp_value >= max_value:
                    ramp_value = max_value
                    ramp_dir = -1
                elif ramp_value <= min_value:
                    ramp_value = min_value
                    ramp_dir = 1
            else:
                v = value_for_mode(args.mode, time.time(), args.value, min_value, max_value)
            msg = ("%.3f" % v).encode("ascii")
            sock.sendto(msg, addr)
            print(msg.decode("ascii"))
            time.sleep(delay)
    except KeyboardInterrupt:
        print("\nstopped")


if __name__ == "__main__":
    main()
