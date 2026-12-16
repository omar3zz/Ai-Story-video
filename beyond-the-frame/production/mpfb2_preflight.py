import bpy
import sys
import json
from pathlib import Path

def emit(data):
    print("BTF_MPFB_PREFLIGHT=" + json.dumps(data, sort_keys=True))

version = bpy.app.version
if version < (4, 2, 0):
    raise RuntimeError(f"Blender 4.2+ required; found {bpy.app.version_string}")

try:
    bpy.ops.preferences.addon_enable(module="mpfb")
except Exception as exc:
    raise RuntimeError(f"Could not enable MPFB2 add-on: {exc}") from exc

try:
    from mpfb.services.systemservice import SystemService
    from mpfb.services.humanservice import HumanService
    from mpfb.services.rigservice import RigService
except Exception as exc:
    raise RuntimeError(f"MPFB2 service imports failed: {exc}") from exc

if not SystemService.check_for_rigify():
    raise RuntimeError("Rigify is not available/enabled in this Blender runtime")

emit({
    "blender": bpy.app.version_string,
    "mpfb_import": "ok",
    "rigify_available": True,
    "human_service": hasattr(HumanService, "create_human"),
    "rig_service": hasattr(RigService, "generate_rigify_rig"),
    "stage": "preflight-only; no canonical character generated"
})
