#
# Blender OSC Mesh Transform Sync
#
# Sends mesh transform parameters (location, rotation, scale) via OSC
#

bl_info = {
    "name": "OSC Mesh Transform Sync",
    "author": "Based on ossia score Camera Sync",
    "version": (1, 0, 0),
    "blender": (4, 0, 0),
    "location": "Properties > Object > OSC Transform Sync",
    "description": "Send mesh transform parameters via OSC (for ossia score)",
    "category": "Import-Export",
}

import bpy

# Check for python-osc
OSC_AVAILABLE = False
OSC_ERROR = ""

try:
    from pythonosc import udp_client
    OSC_AVAILABLE = True
except ImportError as e:
    OSC_ERROR = str(e)


def register():
    from . import properties
    from . import operators
    
    properties.register()
    operators.register()


def unregister():
    from . import operators
    from . import properties
    
    operators.unregister()
    properties.unregister()


if __name__ == "__main__":
    register()
