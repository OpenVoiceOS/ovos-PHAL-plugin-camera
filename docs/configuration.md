# Configuration
<!-- agent-hint
covers: configuration keys, camera backend selection, open and closed camera, the MJPEG stream and the Camera class
source: ovos_PHAL_plugin_camera/__init__.py, pyproject.toml
generated: no
verify: python3 docs/check_examples.py
see: bus-messages.md
-->

This page tells you how to configure the camera plugin and how it uses the camera.

## Keys

The PHAL service reads the section `PHAL` → `ovos-PHAL-plugin-camera` of `mycroft.conf`. The section name is the entry point name of the plugin, and it is case sensitive.

| Key | Default | Effect |
|---|---|---|
| `enabled` | `true` | PHAL loads the plugin only when the value is `true`. |
| `video_source` | `0` | Index of the camera for OpenCV. The libcamera backend does not use it. |
| `start_open` | `false` | When `true`, the camera stays open after the plugin loads. |
| `serve_mjpeg` | `false` | When `true`, the plugin starts the MJPEG server. |
| `mjpeg_port` | `5000` | Port of the MJPEG server. |

## Camera backend

The plugin selects the backend when it loads.

- If Python can import `libcamera`, the plugin uses `picamera2`.
- If not, the plugin uses OpenCV through the `VideoStream` class of `imutils`.

When the plugin selects libcamera and `picamera2` does not start, the plugin does not try OpenCV.

## Open and closed camera

When it loads, the plugin opens the camera as a check. If the check fails, the plugin does not load. If `start_open` is `false`, the plugin then closes the camera.

An `ovos.phal.camera.get` message on a closed camera opens it, takes one picture and closes it again. After an `ovos.phal.camera.open` message, the camera stays open until an `ovos.phal.camera.close` message.

## MJPEG stream

To serve the video over HTTP, set these keys:

```json
{
  "PHAL": {
    "ovos-PHAL-plugin-camera": {
      "start_open": true,
      "serve_mjpeg": true,
      "mjpeg_port": 5000
    }
  }
}
```

The stream is at `http://<device address>:5000/video_feed`. A program that reads MJPEG can use this address, for example the [MJPEG integration of Home Assistant](https://www.home-assistant.io/integrations/mjpeg/).

Read these limits before you enable the server:

- The server listens on all network interfaces (`0.0.0.0`). No key changes this address.
- The server asks for no password. Enable it only on a network that you trust.

The stream also has these limits:

- The server does not open the camera. The stream gives no picture while the camera is closed.
- The plugin starts the server thread before it creates the camera object. For this reason, the thread can stop with an `AttributeError` when the plugin loads. The stream is then not available.

## Use the camera class from Python

The package has a `Camera` class that you can use without the message bus. The `with` block opens the camera and closes it at the end. If the camera does not open, the block raises `RuntimeError`.

```python
from ovos_PHAL_plugin_camera import Camera

with Camera(0) as camera:
    frame = camera.get_frame()
    print(frame.shape)
```

The argument is the camera index for OpenCV. `get_frame()` returns a NumPy array.

---
[Home](index.md) · [Next →](bus-messages.md)
