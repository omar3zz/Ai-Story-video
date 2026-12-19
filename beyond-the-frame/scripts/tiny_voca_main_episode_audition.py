#!/usr/bin/env python3
"""Create an Egyptian Arabic Tiny-Voca audition; never approve voice or commercial rights."""
from __future__ import annotations
import hashlib, json, os, shutil, subprocess, sys, tempfile, wave
from pathlib import Path
import numpy as np
import soundfile as sf

ROOT=Path(__file__).resolve().parents[1]
SPEC=ROOT/"episodes"/"episode-001-main-voice-script.json"
VOICE_ROOT=ROOT/"production"/"voice"/"episode-001-main"
MODEL_DIR=Path(os.environ.get("TINY_VOCA_MODEL_DIR","/content/tiny-voca-neural-egyptian-code-switching"))
SPEAKER_DIR=VOICE_ROOT/"TinyVoca_Male"
MODEL_FILE=MODEL_DIR/"tiny-voca-neural-egyptian-code-switching.pt"
SAMPLE_RATE=24000
VOICE="arzcs_male"
SPEEDS={"narrator":0.98,"explorer":1.03,"statue":0.90,"whisper":0.88}

def audio_array(value):
    if hasattr(value,"detach"):
        value=value.detach().cpu().numpy()
    result=np.asarray(value,dtype=np.float32).squeeze()
    if result.ndim!=1 or result.size==0:
        raise ValueError("Tiny-Voca returned an empty or non-mono audio array")
    if not np.isfinite(result).all():
        raise ValueError("Tiny-Voca returned NaN or infinite audio samples")
    return np.clip(result,-1.0,1.0)

def main():
    if not MODEL_FILE.is_file():
        raise SystemExit(f"Missing model checkpoint: {MODEL_FILE}")
    espeak_root=Path(os.environ.get("ARZ_ESPEAK_ROOT",""))
    phonemizer=MODEL_DIR/"phonemizer"
    if not (espeak_root/"bin"/"espeak-ng").exists() and not (espeak_root/"espeak-ng").exists():
        # Some CMake builds place the binary directly in the build directory.
        if not any(espeak_root.rglob("espeak-ng")):
            raise SystemExit("Custom Cairene espeak-ng build not found; set ARZ_ESPEAK_ROOT to its build directory")
    os.environ["ARZ_ESPEAK_ROOT"]=str(espeak_root)
    os.environ["DIZIONE_DATA"]=str(phonemizer)
    sys.path.insert(0,str(MODEL_DIR/"code"))
    try:
        import tiny_voca_neural as tvn
    except Exception as exc:
        raise SystemExit("Could not import Tiny-Voca runtime from model/code: "+str(exc))
    model=tvn.load(str(MODEL_FILE))
    spec=json.loads(SPEC.read_text(encoding="utf-8"))
    SPEAKER_DIR.mkdir(parents=True,exist_ok=True)
    manifest={
        "status":"AUDITION_ONLY","provider":"oddadmix/tiny-voca-neural-egyptian-code-switching",
        "model_revision":os.environ.get("TINY_VOCA_REVISION","UNPINNED_RUNTIME_REVISION"),
        "voice":VOICE,"locale":"arz-EG","sample_rate":SAMPLE_RATE,
        "license":{"weights_and_python_code":"Apache-2.0","bundled_cairene_espeak_fork":"GPL-3.0"},
        "scenes":[],"rights_notice":"Audition only. Preserve Apache-2.0 and GPL-3.0 notices; confirm dataset/model provenance and output rights before monetized release."
    }
    ffmpeg=shutil.which("ffmpeg")
    if not ffmpeg: raise SystemExit("FFmpeg is required to normalize 24kHz mono takes to the production 48kHz stereo contract")
    with tempfile.TemporaryDirectory(prefix="btf-tiny-voca-") as tmpdir:
        tmp=Path(tmpdir)
        for scene in spec["scenes"]:
            print(f"Generating {scene['id']} with {len(scene['lines'])} lines...",flush=True)
            chunks=[]; line_manifest=[]; line_cursor=0.0
            for index,line in enumerate(scene["lines"],1):
                role=line["role"]
                speed=SPEEDS.get(role,1.0)
                print(f"  {index}/{len(scene['lines'])} {role} speed={speed}",flush=True)
                samples=audio_array(tvn.speak(model,line["text"],VOICE,speed=speed))
                line_duration=len(samples)/SAMPLE_RATE
                chunks.append(samples)
                line_manifest.append({
                    "line":index,"role":role,"text":line["text"],
                    "english_text":line["english_text"],"speed":speed,
                    "start_seconds":round(line_cursor,3),
                    "end_seconds":round(line_cursor+line_duration,3),
                    "duration_seconds":round(line_duration,3)
                })
                line_cursor+=line_duration
                if index<len(scene["lines"]):
                    pause_seconds=0.22
                    chunks.append(np.zeros(int(pause_seconds*SAMPLE_RATE),dtype=np.float32))
                    line_cursor+=pause_seconds
            scene_audio=np.concatenate(chunks)
            raw=tmp/(scene["id"]+"-24k-mono.wav")
            normalized=SPEAKER_DIR/(scene["id"]+".wav")
            sf.write(str(raw),scene_audio,SAMPLE_RATE,subtype="PCM_16")
            subprocess.run([ffmpeg,"-y","-i",str(raw),"-ar","48000","-ac","2","-c:a","pcm_s16le",str(normalized)],check=True,capture_output=True,text=True)
            with wave.open(str(normalized),"rb") as wav:
                duration=wav.getnframes()/wav.getframerate()
                if wav.getframerate()!=48000 or wav.getnchannels()!=2:
                    raise SystemExit("Expected stereo 48kHz WAV for "+scene["id"])
            if duration>float(scene["duration_seconds"])+0.25:
                raise SystemExit(f"{scene['id']} voice is {duration:.2f}s but its slot is {scene['duration_seconds']}s")
            manifest["scenes"].append({"id":scene["id"],"duration_seconds":scene["duration_seconds"],"actual_duration_seconds":round(duration,3),"wav":str(normalized.relative_to(ROOT)),"bytes":normalized.stat().st_size,"sha256":hashlib.sha256(normalized.read_bytes()).hexdigest(),"lines":line_manifest})
    (VOICE_ROOT/"audition_manifest.json").write_text(json.dumps(manifest,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
    review={
        "status":"NEEDS_REVIEW","selected_speaker":"TinyVoca_Male","reviewer":"","reviewed_at":"","approved_takes":{},
        "usage_rights":{"commercial_use_cleared":False,"evidence":""},
        "license_review":{"weights_and_python_code":"Apache-2.0","cairene_espeak_fork":"GPL-3.0","status":"NEEDS_REVIEW"},
        "notes":"Listen to all seven scene WAVs. This audition is not approved for publication. Verify exact model revision, dataset provenance, Apache/GPL notices and commercial-output position before changing any rights field."
    }
    (VOICE_ROOT/"voice_review.json").write_text(json.dumps(review,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
    print("TINY-VOCA AUDITION COMPLETE: seven WAVs generated; human review and commercial rights remain pending.")

if __name__=="__main__": main()
