# Two ESP Manual Control

Use these endpoints when calibration is not working. These commands drive the motor directly with speed, so they do not depend on `open-full`, `close-full`, `open-to`, homing, or calibration.

## ESP 1: 192.168.1.38

Run forward:

```text
http://192.168.1.38/api/speed?value=50
```

Run reverse:

```text
http://192.168.1.38/api/speed?value=-50
```

Stop:

```text
http://192.168.1.38/api/stop
```

## ESP 2: 192.168.1.24

Run forward:

```text
http://192.168.1.24/api/speed?value=50
```

Run reverse:

```text
http://192.168.1.24/api/speed?value=-50
```

Stop:

```text
http://192.168.1.24/api/stop
```

## Speed Notes

Speed range is `-100..100`.

Examples:

```text
25   slow forward
50   medium forward
100  full forward
-25  slow reverse
-50  medium reverse
-100 full reverse
0    stop
```

`/api/stop` is preferred for stopping, but this also stops the motor:

```text
/api/speed?value=0
```

## Browser Use

Open any URL directly in a phone or laptop browser while connected to the same WiFi network as the ESPs.

For manual operation, press a run URL, then press the matching stop URL when the mechanism reaches the desired position.
