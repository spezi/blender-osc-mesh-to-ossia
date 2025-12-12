#
# Operators for OSC Mesh Transform Sync
#

import bpy
import math
from bpy.types import Operator
from mathutils import Vector, Euler
from typing import Dict, Optional

# OSC Import
try:
    from pythonosc import udp_client
    from pythonosc import osc_bundle_builder
    from pythonosc import osc_message_builder
    OSC_OK = True
except ImportError:
    udp_client = None
    osc_bundle_builder = None
    osc_message_builder = None
    OSC_OK = False


# ============================================================================
# Coordinate Conversion
# ============================================================================

def blender_to_ossia_coords(blender_vec):
    """
    Konvertiert Blender Koordinaten zu ossia score.
    Keine Achsen-Transformation - direkte Übergabe.
    mit Achsen-Transformation
    """
    x, y, z = blender_vec
    #return (x, y, z)
    return (x, z, y)


def blender_to_ossia_rotation(blender_euler):
    """
    Konvertiert Blender Euler-Rotation zu ossia.
    Keine Achsen-Transformation - direkte Übergabe.
    Achsen-Transformation
    """
    rx, ry, rz = blender_euler
    #return (rx, ry, rz)
    return (rx, rz, ry)


def blender_to_ossia_scale(blender_scale):
    """
    Konvertiert Blender Scale zu ossia.
    Keine Achsen-Transformation - direkte Übergabe.
    Achsen-Transformation
    """
    sx, sy, sz = blender_scale
    #return (sx, sy, sz)
    return (sx, sz, sy)



# ============================================================================
# Mesh Transform OSC Sync
# ============================================================================

class MeshOscTarget:
    """Represents an active OSC mesh transform sync"""
    
    def __init__(self, object_name: str, client, address_prefix: str,
                 send_bundled: bool, send_position: bool, send_rotation: bool,
                 send_scale: bool, rotation_unit: str):
        self.object_name = object_name
        self.client = client
        self.address_prefix = address_prefix.rstrip('/')
        self.send_bundled = send_bundled
        self.send_position = send_position
        self.send_rotation = send_rotation
        self.send_scale = send_scale
        self.rotation_unit = rotation_unit  # 'DEG' or 'RAD'
        self.last_data = None


class MeshOscSyncer:
    """Manages mesh transform OSC sync"""
    
    targets: Dict[str, MeshOscTarget] = {}
    _handler_registered = False
    
    @classmethod
    def add_target(cls, target: MeshOscTarget):
        cls.targets[target.object_name] = target
        cls._ensure_handler()
        # Send initial data
        cls._send_transform_data(target)
    
    @classmethod
    def remove_target(cls, object_name: str):
        if object_name in cls.targets:
            del cls.targets[object_name]
        
        if not cls.targets:
            cls._remove_handler()
    
    @classmethod
    def _ensure_handler(cls):
        if not cls._handler_registered:
            bpy.app.handlers.depsgraph_update_post.append(cls._depsgraph_callback)
            cls._handler_registered = True
    
    @classmethod
    def _remove_handler(cls):
        if cls._handler_registered:
            try:
                bpy.app.handlers.depsgraph_update_post.remove(cls._depsgraph_callback)
            except:
                pass
            cls._handler_registered = False
    
    @classmethod
    def _depsgraph_callback(cls, scene, depsgraph):
        """Called when scene updates"""
        if not cls.targets:
            return
        
        for update in depsgraph.updates:
            obj_name = None
            
            if isinstance(update.id, bpy.types.Object):
                obj_name = update.id.name
            
            if obj_name and obj_name in cls.targets:
                target = cls.targets[obj_name]
                cls._send_transform_data(target)
    
    @classmethod
    def _send_transform_data(cls, target: MeshOscTarget):
        """Send transform parameters via OSC"""
        try:
            obj = bpy.data.objects.get(target.object_name)
            if obj is None:
                return
            
            # Get transform data
            blender_pos = tuple(obj.location)
            blender_rot = tuple(obj.rotation_euler)
            blender_scale = tuple(obj.scale)
            
            # Convert to ossia coordinates
            ossia_pos = blender_to_ossia_coords(blender_pos)
            ossia_rot = blender_to_ossia_rotation(blender_rot)
            ossia_scale = blender_to_ossia_scale(blender_scale)
            
            # Convert rotation to degrees if needed
            if target.rotation_unit == 'DEG':
                ossia_rot = tuple(math.degrees(r) for r in ossia_rot)
            
            # Create data tuple for comparison
            current_data = (ossia_pos, ossia_rot, ossia_scale)
            
            # Skip if data hasn't changed
            if target.last_data == current_data:
                return
            target.last_data = current_data
            
            prefix = target.address_prefix
            
            if target.send_bundled:
                # Send as OSC bundle (atomic)
                bundle = osc_bundle_builder.OscBundleBuilder(osc_bundle_builder.IMMEDIATELY)
                
                if target.send_position:
                    msg = osc_message_builder.OscMessageBuilder(address=f"{prefix}/position")
                    msg.add_arg(float(ossia_pos[0]))
                    msg.add_arg(float(ossia_pos[1]))
                    msg.add_arg(float(ossia_pos[2]))
                    bundle.add_content(msg.build())
                
                if target.send_rotation:
                    msg = osc_message_builder.OscMessageBuilder(address=f"{prefix}/rotation")
                    msg.add_arg(float(ossia_rot[0]))
                    msg.add_arg(float(ossia_rot[1]))
                    msg.add_arg(float(ossia_rot[2]))
                    bundle.add_content(msg.build())
                
                if target.send_scale:
                    msg = osc_message_builder.OscMessageBuilder(address=f"{prefix}/scale")
                    msg.add_arg(float(ossia_scale[0]))
                    msg.add_arg(float(ossia_scale[1]))
                    msg.add_arg(float(ossia_scale[2]))
                    bundle.add_content(msg.build())
                
                target.client.send(bundle.build())
            else:
                # Send as individual messages
                if target.send_position:
                    target.client.send_message(f"{prefix}/position", list(ossia_pos))
                if target.send_rotation:
                    target.client.send_message(f"{prefix}/rotation", list(ossia_rot))
                if target.send_scale:
                    target.client.send_message(f"{prefix}/scale", list(ossia_scale))
                
        except Exception as e:
            print(f"[OSC Mesh Transform] Error sending data: {e}")


# ============================================================================
# Operator
# ============================================================================

class OSC_OT_mesh_transform_sync(Operator):
    """Sync mesh transform parameters via OSC"""
    bl_idname = "osc.mesh_transform_sync"
    bl_label = "Sync Mesh Transform via OSC"
    
    def execute(self, context):
        if not OSC_OK:
            self.report({'ERROR'}, "python-osc library not available")
            return {'CANCELLED'}
        
        obj = context.active_object
        if obj is None or obj.type != 'MESH':
            self.report({'ERROR'}, "Select a mesh object")
            return {'CANCELLED'}
        
        settings = obj.osc_transform
        
        if settings.active:
            # Stop sync
            settings.active = False
            MeshOscSyncer.remove_target(obj.name)
            self.report({'INFO'}, f"Stopped OSC sync for {obj.name}")
        else:
            # Start sync
            try:
                # Create OSC client
                client = udp_client.SimpleUDPClient(settings.host, settings.port)
                
                target = MeshOscTarget(
                    object_name=obj.name,
                    client=client,
                    address_prefix=settings.address_prefix,
                    send_bundled=settings.send_bundled,
                    send_position=settings.send_position,
                    send_rotation=settings.send_rotation,
                    send_scale=settings.send_scale,
                    rotation_unit=settings.rotation_unit
                )
                
                MeshOscSyncer.add_target(target)
                settings.active = True
                
                self.report({'INFO'}, f"OSC sync started: {settings.host}:{settings.port}{settings.address_prefix}")
                
            except Exception as e:
                self.report({'ERROR'}, f"Failed to start OSC sync: {e}")
                return {'CANCELLED'}
        
        return {'FINISHED'}


# Registration
classes = [
    OSC_OT_mesh_transform_sync,
]


def register():
    for cls in classes:
        bpy.utils.register_class(cls)


def unregister():
    # Stop all active syncs
    for name in list(MeshOscSyncer.targets.keys()):
        MeshOscSyncer.remove_target(name)
    
    for cls in reversed(classes):
        bpy.utils.unregister_class(cls)
