Here is the English translation:

---

# Blender OSC Mesh Transform Sync

Blender add-on for sending mesh transform parameters via OSC (Open Sound Control).

Ideal for integration with ossia score, Resolume, TouchDesigner, and other OSC-capable applications.

## Features

* **Real-time sync**: Sends transform parameters whenever they change
* **Coordinate conversion**: Automatically converts Blender’s Z-up to ossia/OpenGL Y-up
* **OSC bundle support**: Atomic updates of all parameters
* **Configurable**: Adjustable host, port, OSC addresses, and parameter selection

## Sent Parameters

| OSC Address      | Data        | Description                          |
| ---------------- | ----------- | ------------------------------------ |
| `/mesh/position` | `[x, y, z]` | Position (Y-up)                      |
| `/mesh/rotation` | `[x, y, z]` | Rotation (Euler, degrees or radians) |
| `/mesh/scale`    | `[x, y, z]` | Scale                                |

The address prefix (`/mesh`) is configurable.

## Installation

### 1. Install python-osc in Blender’s Python

```bash
# Find Blender's Python
/path/to/blender/4.5/python/bin/python3 -m pip install python-osc
```

### 2. Install the add-on

1. Edit → Preferences → Add-ons → Install
2. Select `blender-osc-mesh.zip`
3. Activate "OSC Mesh Transform Sync"

## Usage

1. Select a mesh object
2. Properties Panel → Object → **OSC Transform Sync**
3. Configure host and port (default: `127.0.0.1:9000`)
4. Adjust the OSC address prefix (default: `/mesh`)
5. Enable the desired parameters (Position, Rotation, Scale)
6. Click “Start Sync”

## ossia score Configuration

In ossia score:

1. Add OSC device with matching port
2. Parameters appear automatically under the configured prefix
3. Use learning mode or enter addresses manually

## Coordinates

Transform parameters are sent directly without axis transformation:

* Position: `(x, y, z)`
* Rotation: `(rx, ry, rz)` Euler angles
* Scale: `(sx, sy, sz)`

## Options

* **Send as Bundle**: Send all parameters as an atomic OSC bundle
* **Position/Rotation/Scale**: Enable/disable individual parameters
* **Rotation Unit**: Degrees or radians for rotation values

## License

GPL v3

---
