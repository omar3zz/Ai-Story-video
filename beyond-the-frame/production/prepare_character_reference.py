#!/usr/bin/env python3
"""Stage the canonical Beyond The Frame character reference in Google Colab."""
from pathlib import Path
import hashlib
import shutil

TARGET = Path("/content/Beyond_The_Frame/reference/BTF_Explorer_Reference_Turnaround.png")
EXPECTED_SHA256 = "f13f60e1649d2571929a111a22986005cb7a4c3cc587b092c19291f80e46907b"
EXPECTED_SIZE = 2_439_801
CANDIDATES = [
    Path("/content/BTF_Explorer_Reference_Turnaround.png"),
    Path("/content/drive/MyDrive/Beyond_The_Frame/reference/BTF_Explorer_Reference_Turnaround.png"),
    Path("/content/drive/MyDrive/BTF_Explorer_Reference_Turnaround.png"),
    Path("/content/Ai-Story-video/beyond-the-frame/production/references/BTF_Explorer_Reference_Turnaround.png"),
]

def sha256(path):
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(1024 * 1024), b""):
            h.update(chunk)
    return h.hexdigest()

def main():
    TARGET.parent.mkdir(parents=True, exist_ok=True)
    source = TARGET if TARGET.is_file() else next((p for p in CANDIDATES if p.is_file()), None)

    if source is None:
        try:
            from google.colab import files
        except Exception:
            print("REFERENCE_NOT_FOUND: not running in Google Colab.")
            print(f"Upload the original PNG to: {TARGET}")
            return 2
        print("Select BTF_Explorer_Reference_Turnaround.png from your device.")
        uploaded = files.upload()
        matches = [name for name in uploaded if name.lower().endswith(".png")]
        if not matches:
            print("REFERENCE_NOT_FOUND: no PNG was uploaded.")
            return 2
        source = Path(matches[0])

    if source != TARGET:
        shutil.copy2(source, TARGET)

    digest = sha256(TARGET)
    size = TARGET.stat().st_size
    try:
        from PIL import Image
        with Image.open(TARGET) as im:
            im.verify()
        with Image.open(TARGET) as im:
            dimensions = im.size
    except Exception as exc:
        print(f"REFERENCE_INVALID: {exc}")
        return 3

    print(f"REFERENCE_READY={TARGET}")
    print(f"SIZE_BYTES={size}")
    print(f"SHA256={digest}")
    print(f"DIMENSIONS={dimensions[0]}x{dimensions[1]}")
    print(f"ORIGINAL_MATCH={'YES' if digest == EXPECTED_SHA256 and size == EXPECTED_SIZE else 'NO - inspect source/re-encoding'}")
    return 0

if __name__ == "__main__":
    raise SystemExit(main())
