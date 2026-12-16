import bpy
import importlib
import json

def emit(data):
    print("BTF_MPFB_PREFLIGHT=" + json.dumps(data, sort_keys=True))

if bpy.app.version < (4, 2, 0):
    raise RuntimeError(f"Blender 4.2+ required; found {bpy.app.version_string}")

package_root = "bl_ext.btf_local.mpfb"
try:
    mpfb = importlib.import_module(package_root)
    system_module = importlib.import_module(package_root + ".services.systemservice")
    human_module = importlib.import_module(package_root + ".services.humanservice")
    rig_module = importlib.import_module(package_root + ".services.rigservice")
except Exception as exc:
    raise RuntimeError(f"MPFB2 extension/service imports failed: {exc}") from exc

# Rigify is shipped as a core add-on in Blender 4.2; it must still be enabled.
try:
    bpy.ops.preferences.addon_enable(module="rigify")
except Exception as exc:
    raise RuntimeError(f"Could not enable Blender's bundled Rigify add-on: {exc}") from exc

SystemService = system_module.SystemService
HumanService = human_module.HumanService
RigService = rig_module.RigService

if not SystemService.check_for_rigify():
    raise RuntimeError("Rigify did not pass MPFB2's availability check after enable")

emit({
    "blender": bpy.app.version_string,
    "mpfb_extension": "imported",
    "mpfb_version": ".".join(map(str, getattr(mpfb, "VERSION", (0, 0, 0)))),
    "rigify_enabled": True,
    "rigify_available": True,
    "human_service": hasattr(HumanService, "create_human"),
    "rig_service": hasattr(RigService, "generate_rigify_rig"),
    "stage": "preflight-only; no canonical character generated"
})
