#!/usr/bin/env python3
"""Prepare the canonical Beyond The Frame character-reference path in Colab.

This helper never fabricates a reference image. It copies an existing file from
one of the documented local/Drive paths into the canonical workspace location.
"""
from pathlib import Path
import shutil
import sys

TARGET = Path("/content/Beyond_The_Frame/reference/BTF_Explorer_Reference_Turnaround.png")
CANDIDATES = [
    Path("/content/BTF_Explorer_Reference_Turnaround.png"),
    Path("/content/drive/MyDrive/Beyond_The_Frame/reference/BTF_Explorer_Reference_Turnaround.png"),
    Path("/content/drive/MyDrive/BTF_Explorer_Reference_Turnaround.png"),
    Path("/content/Ai-Story-video/beyond-the-frame/production/references/BTF_Explorer_Reference_Turnaround.png"),
    Path("/content/Beyond_The_Frame/reference/BTF_Explorer_Reference_Turnaround.png"),
]

def main():
    TARGET.parent.mkdir(parents=True, exist_ok=True)
    if TARGET.is_file() and TARGET.stat().st_size > 100_000:
        print(f"REFERENCE_READY={TARGET}")
        print(f"SIZE_BYTES={TARGET.stat().st_size}")
        return 0
    for source in CANDIDATES:
        if source == TARGET or not source.is_file():
            continue
        if source.stat().st_size < 100_000:
            print(f"SKIP_SUSPICIOUS_SMALL_FILE={source} ({source.stat().st_size} bytes)")
            continue
        shutil.copy2(source, TARGET)
        print(f"REFERENCE_READY={TARGET}")
        print(f"SOURCE={source}")
        print(f"SIZE_BYTES={TARGET.stat().st_size}")
        return 0
    print("REFERENCE_NOT_FOUND")
    print("Expected canonical path:")
    print(str(TARGET))
    print("Upload the original PNG once to this path, or place it in one of the documented Drive/repository paths.")
    return 2

if __name__ == "__main__":
    raise SystemExit(main())
