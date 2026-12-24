# Camera plugin for OVOS PHAL
<!-- agent-hint
covers: what the camera PHAL plugin does, how to install it, its configuration keys and one bus example
source: ovos_PHAL_plugin_camera/__init__.py, pyproject.toml
generated: no
verify: python3 docs/check_examples.py
see: docs/index.md
-->

This [OpenVoiceOS](https://github.com/OpenVoiceOS) PHAL plugin lets other programs use a camera through the message bus. A program can take a picture, open the camera and close it. The plugin also has an option that serves the video as an MJPEG stream over HTTP.

[ovos-skill-camera](https://github.com/OpenVoiceOS/ovos-skill-camera) is a voice skill that uses this plugin.

## Install

```bash
uv pip install --prerelease=allow ovos-PHAL-plugin-camera
```

Use `--prerelease=allow`, because the stable release 0.2.1 requires `ovos-plugin-manager` older than 2.0.0.

The plugin runs inside [ovos-PHAL](https://github.com/OpenVoiceOS/ovos-PHAL), and this package does not install `ovos-PHAL`. Install the plugin in the environment that runs the PHAL service, then restart that service.

The plugin opens the camera when it loads. If the camera does not open, the plugin does not load.

On a Raspberry Pi, also do the [libcamera setup](docs/raspberry-pi.md).

## Configuration

The plugin has a default for each key, so the section is optional. To change a value, put this section in `mycroft.conf`:

```json
{
  "PHAL": {
    "ovos-PHAL-plugin-camera": {
      "video_source": 0,
      "start_open": false,
      "serve_mjpeg": false,
      "mjpeg_port": 5000
    }
  }
}
```

The section name is case sensitive.

| Key | Default | Effect |
|---|---|---|
| `enabled` | `true` | Set it to `false` to stop PHAL from loading the plugin. |
| `video_source` | `0` | Index of the camera for OpenCV. The libcamera backend does not use it. |
| `start_open` | `false` | Set it to `true` to keep the camera open after the plugin loads. |
| `serve_mjpeg` | `false` | Set it to `true` to start the MJPEG server. Read the [limits of the stream](docs/configuration.md#mjpeg-stream) first. |
| `mjpeg_port` | `5000` | Port of the MJPEG server. |

## Example

Run this program on the device that runs the PHAL service. It asks the plugin to take a picture and prints the answer.

```python
from ovos_bus_client import MessageBusClient
from ovos_bus_client.message import Message

bus = MessageBusClient()
bus.run_in_thread()

reply = bus.wait_for_response(
    Message("ovos.phal.camera.get", {"path": "~/Pictures/photo.jpg"}),
    timeout=10)
print(reply.data if reply else "no answer")
bus.close()
```

## Documentation

| Page | What you get there |
|---|---|
| [Configuration](docs/configuration.md) | The keys, the two camera backends and the MJPEG stream |
| [Bus messages](docs/bus-messages.md) | The messages, the session rule and HiveMind satellites |
| [Raspberry Pi](docs/raspberry-pi.md) | Access to libcamera from a virtual environment |
| [OVOS technical manual: PHAL](https://openvoiceos.github.io/beta-technical-manual/phal/) | How PHAL loads its plugins |

## License

Apache-2.0, as [pyproject.toml](pyproject.toml) declares.
