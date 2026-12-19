#!/usr/bin/env python3
"""Create an Egyptian Arabic main-episode voice audition, never an approved master."""
from __future__ import annotations
import argparse, asyncio, hashlib, json, shutil, subprocess, tempfile, wave
from pathlib import Path

ROOT=Path(__file__).resolve().parents[1]
SPEC=ROOT/"episodes"/"episode-001-main-voice-script.json"
VOICE_ROOT=ROOT/"production"/"voice"/"episode-001-main"
VOICE="ar-EG-ShakirNeural"
SPEAKER="Shakir"

async def synthesize(text,target,rate,pitch):
    import edge_tts
    communicate=edge_tts.Communicate(
        text=text,voice=VOICE,rate=rate,pitch=pitch,
        connect_timeout=10,receive_timeout=30,max_retries=1,retry_delay=1,
    )
    await communicate.save(str(target))

async def synthesize_scene(scene,tmp):
    semaphore=asyncio.Semaphore(3)
    async def one(index,line):
        async with semaphore:
            print(f"  {scene['id']} line {index}/{len(scene['lines'])}: {line['role']}",flush=True)
            mp3=tmp/f"{scene['id']}-{index:02d}.mp3"
            await synthesize(line["text"],mp3,line["rate"],line["pitch"])
    await asyncio.gather(*(one(index,line) for index,line in enumerate(scene["lines"],1)))

def run(command):
    subprocess.run(command,check=True)

def main():
    ap=argparse.ArgumentParser()
    ap.add_argument("--out-root",default=str(VOICE_ROOT))
    args=ap.parse_args()
    try: import edge_tts
    except ImportError: raise SystemExit("Install edge-tts with: pip install edge-tts")
    ffmpeg=shutil.which("ffmpeg")
    if not ffmpeg: raise SystemExit("FFmpeg is required")
    spec=json.loads(SPEC.read_text(encoding="utf-8"))
    out=Path(args.out_root); speaker_dir=out/SPEAKER
    speaker_dir.mkdir(parents=True,exist_ok=True)
    manifest={"status":"AUDITION_ONLY","provider":spec["voice_provider"],"voice":VOICE,"locale":"ar-EG","scenes":[],"rights_notice":spec["notes"]}
    with tempfile.TemporaryDirectory(prefix="btf-voice-audition-") as tmp:
        tmp=Path(tmp)
        for scene in spec["scenes"]:
            print(f"Generating {scene['id']} ({len(scene['lines'])} dialogue lines)...",flush=True)
            parts=[]; line_manifest=[]; line_cursor=0.0
            asyncio.run(synthesize_scene(scene,tmp))
            for index,line in enumerate(scene["lines"],1):
                mp3=tmp/f"{scene['id']}-{index:02d}.mp3"
                wav=tmp/f"{scene['id']}-{index:02d}.wav"
                run([ffmpeg,"-y","-i",str(mp3),"-ar","48000","-ac","2","-c:a","pcm_s16le",str(wav)])
                with wave.open(str(wav),"rb") as line_audio:
                    line_duration=line_audio.getnframes()/line_audio.getframerate()
                parts.append(wav)
                line_manifest.append({
                    "line":index,"role":line["role"],"text":line["text"],
                    "english_text":line["english_text"],"rate":line["rate"],"pitch":line["pitch"],
                    "start_seconds":round(line_cursor,3),
                    "end_seconds":round(line_cursor+line_duration,3),
                    "duration_seconds":round(line_duration,3)
                })
                line_cursor+=line_duration
                if index<len(scene["lines"]):
                    pause=tmp/f"{scene['id']}-pause-{index:02d}.wav"
                    run([ffmpeg,"-y","-f","lavfi","-i","anullsrc=channel_layout=stereo:sample_rate=48000","-t","0.22","-c:a","pcm_s16le",str(pause)])
                    parts.append(pause)
                    line_cursor+=0.22
            listing=tmp/f"{scene['id']}-concat.txt"
            listing.write_text("".join("file '"+str(p)+"'\n" for p in parts),encoding="utf-8")
            target=speaker_dir/(scene["id"]+".wav")
            run([ffmpeg,"-y","-f","concat","-safe","0","-i",str(listing),"-ar","48000","-ac","2","-c:a","pcm_s16le",str(target)])
            try:
                with wave.open(str(target),"rb") as audio:
                    duration=audio.getnframes()/audio.getframerate()
                    if audio.getframerate()!=48000 or audio.getnchannels()!=2:
                        raise SystemExit("Expected stereo 48kHz WAV for "+scene["id"])
            except wave.Error as exc:
                raise SystemExit("Invalid audio for "+scene["id"]+": "+str(exc))
            if duration>float(scene["duration_seconds"])+0.25:
                raise SystemExit("%s voice is %.2fs but scene slot is %.2fs. Shorten or retime the lines before audition export."%(scene["id"],duration,scene["duration_seconds"]))
            try:
                wav_reference=str(target.relative_to(ROOT))
            except ValueError:
                wav_reference=str(target)
            manifest["scenes"].append({"id":scene["id"],"duration_seconds":scene["duration_seconds"],"actual_duration_seconds":round(duration,3),"wav":wav_reference,"bytes":target.stat().st_size,"sha256":hashlib.sha256(target.read_bytes()).hexdigest(),"lines":line_manifest})
    (out/"audition_manifest.json").write_text(json.dumps(manifest,ensure_ascii=False,indent=2),encoding="utf-8")
    review={"status":"NEEDS_REVIEW","selected_speaker":SPEAKER,"reviewer":"","reviewed_at":"","approved_takes":{},"usage_rights":{"commercial_use_cleared":False,"evidence":""},"notes":"Listen to all seven scene files. This is an audition only; do not publish until voice performance and the full provider terms are reviewed and rights are evidenced."}
    (out/"voice_review.json").write_text(json.dumps(review,ensure_ascii=False,indent=2),encoding="utf-8")
    print("Created seven main-episode audition WAVs. Review remains NEEDS_REVIEW; commercial rights are NOT cleared.")

if __name__=="__main__": main()
