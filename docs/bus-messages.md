# Bus messages
<!-- agent-hint
covers: received and sent bus messages, reply fields, the session rule and HiveMind satellites
source: ovos_PHAL_plugin_camera/__init__.py
generated: no
verify: python3 docs/check_examples.py
see: configuration.md
-->

This page lists the messages that the camera plugin receives and sends.

## Session rule

The plugin acts on a message only when its session ID is the same as the session ID of the plugin's bus client. A message with no session has the `default` session. The plugin ignores a message from a different session and sends no reply.

## Messages that the plugin receives

| Message the plugin receives | Data | Effect |
|---|---|---|
| `ovos.phal.camera.ping` | none | The plugin replies with `ovos.phal.camera.pong`. |
| `ovos.phal.camera.open` | none | Opens the camera. |
| `ovos.phal.camera.close` | none | Closes the camera. |
| `ovos.phal.camera.get` | `path` (optional) | Takes one picture and replies with `ovos.phal.camera.get.response`. |

The plugin adds these handlers before it checks the camera. When the camera does not open at load, a ping still gets a pong.

## Messages that the plugin sends

| Message the plugin sends | When |
|---|---|
| `ovos.phal.camera.pong` | After the plugin loads, and as the reply to a ping |
| `ovos.phal.camera.get.response` | As the reply to a get request |

## The get request

Give `path` to save the picture as a file. The file is on the device that runs the PHAL service.

- The path must have a directory part, such as `~/Pictures/photo.jpg`. A file name alone gives an error reply.
- `~` is the home directory of the user that runs the PHAL service.
- The plugin makes the directory if it does not exist.
- The file name extension selects the image format.

Without `path`, the reply holds the picture itself. `b64_frame` is the Base64 text of the raw pixel bytes of the frame, in blue, green, red order. It is not a JPEG or PNG file, and the reply does not give the width or the height.

| Reply field | Content |
|---|---|
| `path` | The path of the saved file, with `~` expanded |
| `b64_frame` | The raw pixel bytes as Base64 text, when the request has no `path` |
| `error` | The error text, when the plugin cannot save the file |

The plugin sends no reply when the camera does not open for a get request. Use a timeout when you wait for the reply.

## HiveMind satellites

[HiveMind-voice-sat](https://github.com/JarbasHiveMind/HiveMind-voice-sat) starts `ovos-PHAL` when it is installed, so this plugin can run on a satellite. The satellite sends the messages of the plugin to hivemind-core. hivemind-core denies a message type that the client is not permitted to send.

Permit the pong on the server, so that the satellite can report its camera:

```bash
hivemind-core allow-msg ovos.phal.camera.pong <node_id>
```

`<node_id>` is the Node ID of the satellite, which `hivemind-core add-client` prints. If a program on the server reads the get reply, also permit `ovos.phal.camera.get.response`.

---
[← Prev](configuration.md) · [Home](index.md) · [Next →](raspberry-pi.md)
