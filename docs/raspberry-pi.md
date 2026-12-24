# Raspberry Pi
<!-- agent-hint
covers: access to the system libcamera module from a Python virtual environment
source: ovos_PHAL_plugin_camera/__init__.py, pyproject.toml
generated: no
verify: python3 docs/check_examples.py
see: configuration.md
-->

This page shows how to let the plugin use libcamera on a Raspberry Pi.

The plugin uses `picamera2` when Python can import `libcamera`, and OpenCV when it cannot. On Linux with an `armv7l` or `aarch64` processor, the package installs `picamera2` as a dependency. Raspberry Pi OS installs the `libcamera` module as a system package, and a virtual environment does not see system packages by default.

The commands below use `~/.venvs/ovos`, the virtual environment that ovos-installer makes. Change the path if yours is different.

1. Install the system packages:

   ```bash
   sudo apt install -y python3-libcamera python3-kms++ libcap-dev
   ```

2. Open `~/.venvs/ovos/pyvenv.cfg` and set this line:

   ```ini
   include-system-site-packages = true
   ```

3. Make sure that the environment can import the module:

   ```bash
   ~/.venvs/ovos/bin/python -c "import libcamera; print('libcamera is accessible')"
   ```

4. [Install the plugin](../README.md#install) and restart the PHAL service.

---
[← Prev](bus-messages.md) · [Home](index.md)
