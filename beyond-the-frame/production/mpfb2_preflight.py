import bpy
import importlib
import json

def emit(data):
    print("BTF_MPFB_PREFLIGHT=" + json.dumps(data, sort_keys=True))

version = bpy.app.version
if version < (4, 2, 0):
    raise RuntimeError(f"Blender 4.2+ required; found {bpy.app.version_string}")

# MPFB2 is installed as a Blender Extension in the btf_local repository.
# Blender exposes extension packages below bl_ext.<repository_id>.<extension_id>.
package_root = "bl_ext.btf_local.mpfb"
try:
    mpfb = importlib.import_module(package_root)
    system_module = importlib.import_module(package_root + ".services.systemservice")
    human_module = importlib.import_module(package_root + ".services.humanservice")
    rig_module = importlib.import_module(package_root + ".services.rigservice")
except Exception as exc:
    raise RuntimeError(f"MPFB2 extension/service imports failed: {exc}") from exc

SystemService = system_module.SystemService
HumanService = human_module.HumanService
RigService = rig_module.RigService

if not SystemService.check_for_rigify():
    raise RuntimeError("Rigify is not available/enabled in this Blender runtime")

emit({
    "blender": bpy.app.version_string,
    "mpfb_extension": "imported",
    "mpfb_version": ".".join(map(str, getattr(mpfb, "VERSION", (0, 0, 0)))),
    "rigify_available": True,
    "human_service": hasattr(HumanService, "create_human"),
    "rig_service": hasattr(RigService, "generate_rigify_rig"),
    "stage": "preflight-only; no canonical character generated"
})
