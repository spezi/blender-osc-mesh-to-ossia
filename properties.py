#
# Properties and UI Panels for OSC Mesh Transform Sync
#

import bpy
from bpy.props import BoolProperty, StringProperty, IntProperty, FloatProperty, EnumProperty


class OscMeshTransformSettings(bpy.types.PropertyGroup):
    """Settings for mesh transform OSC sync"""
    
    active: BoolProperty(
        name="Sync Active",
        description="True if transform parameters are being sent via OSC",
        default=False,
        options={'SKIP_SAVE'}
    )
    
    host: StringProperty(
        name="Host",
        description="OSC target host/IP address",
        default="127.0.0.1",
        maxlen=256
    )
    
    port: IntProperty(
        name="Port",
        description="OSC target port",
        default=9000,
        min=1,
        max=65535
    )
    
    address_prefix: StringProperty(
        name="Address Prefix",
        description="OSC address prefix (e.g. /mesh results in /mesh/position, /mesh/rotation, etc.)",
        default="/mesh",
        maxlen=256
    )
    
    send_bundled: BoolProperty(
        name="Send as Bundle",
        description="Send all parameters as a single OSC bundle (atomic update)",
        default=True
    )
    
    # What to send
    send_position: BoolProperty(
        name="Position",
        description="Send position/location",
        default=True
    )
    
    send_rotation: BoolProperty(
        name="Rotation",
        description="Send rotation (Euler angles in degrees)",
        default=True
    )
    
    send_scale: BoolProperty(
        name="Scale",
        description="Send scale",
        default=True
    )
    
    rotation_unit: EnumProperty(
        name="Rotation Unit",
        description="Unit for rotation values",
        items=[
            ('DEG', "Degrees", "Send rotation in degrees"),
            ('RAD', "Radians", "Send rotation in radians"),
        ],
        default='DEG'
    )


class OSC_PT_mesh_transform_panel(bpy.types.Panel):
    """Panel for OSC mesh transform sync settings"""
    bl_space_type = "PROPERTIES"
    bl_region_type = "WINDOW"
    bl_context = "object"
    bl_label = "OSC Transform Sync"
    bl_idname = "OSC_PT_mesh_transform_panel"

    @classmethod
    def poll(cls, context):
        obj = context.active_object
        return obj and obj.type == 'MESH'

    def draw(self, context):
        layout = self.layout
        obj = context.active_object
        settings = obj.osc_transform
        
        # Import status
        from . import OSC_AVAILABLE, OSC_ERROR
        if not OSC_AVAILABLE:
            box = layout.box()
            box.alert = True
            box.label(text="python-osc not found!", icon='ERROR')
            box.label(text="Install: pip install python-osc")
            return
        
        # Main controls
        row = layout.row(align=True)
        if settings.active:
            row.operator("osc.mesh_transform_sync", text="Stop Sync", icon='PAUSE')
            row.alert = True
        else:
            row.operator("osc.mesh_transform_sync", text="Start Sync", icon='PLAY')
        
        # Connection settings
        box = layout.box()
        box.label(text="OSC Connection:", icon='URL')
        col = box.column(align=True)
        col.prop(settings, "host")
        col.prop(settings, "port")
        
        # OSC settings
        box = layout.box()
        box.label(text="OSC Settings:", icon='PREFERENCES')
        col = box.column(align=True)
        col.prop(settings, "address_prefix")
        col.prop(settings, "send_bundled")
        
        # What to send
        box = layout.box()
        box.label(text="Send Parameters:", icon='EXPORT')
        col = box.column(align=True)
        col.prop(settings, "send_position")
        col.prop(settings, "send_rotation")
        if settings.send_rotation:
            row = col.row()
            row.prop(settings, "rotation_unit", expand=True)
        col.prop(settings, "send_scale")
        
        # Info - show OSC addresses
        if settings.active:
            box = layout.box()
            box.label(text="Sending to:", icon='CHECKMARK')
            prefix = settings.address_prefix
            col = box.column(align=True)
            col.scale_y = 0.8
            if settings.send_position:
                col.label(text=f"{prefix}/position  [x, y, z]")
            if settings.send_rotation:
                unit = "deg" if settings.rotation_unit == 'DEG' else "rad"
                col.label(text=f"{prefix}/rotation  [x, y, z] ({unit})")
            if settings.send_scale:
                col.label(text=f"{prefix}/scale     [x, y, z]")


# Registration
classes = [
    OscMeshTransformSettings,
    OSC_PT_mesh_transform_panel,
]


def register():
    for cls in classes:
        bpy.utils.register_class(cls)
    
    bpy.types.Object.osc_transform = bpy.props.PointerProperty(type=OscMeshTransformSettings)


def unregister():
    del bpy.types.Object.osc_transform
    
    for cls in reversed(classes):
        bpy.utils.unregister_class(cls)
