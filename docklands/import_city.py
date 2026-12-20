"""Import the Dublin SDZ FBX with local texture search. Run in Blender."""

from pathlib import Path

import bpy

dock = Path(__file__).resolve().parents[2] / "dock"
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.fbx(
    filepath=str(dock / "scene.fbx"), use_image_search=True, use_anim=False
)
bpy.ops.wm.save_as_mainfile(filepath=str(dock / "map.blend"))
