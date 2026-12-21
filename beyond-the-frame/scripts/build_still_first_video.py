#!/usr/bin/env python3
import os,json,base64,shutil,subprocess
from pathlib import Path
import requests
ROOT=Path.cwd(); OUT=Path(os.getenv("OUTPUT_DIR","dist/still-first")); OUT.mkdir(parents=True,exist_ok=True)
AS=OUT/"scene-assets"; AS.mkdir(exist_ok=True)
cfg=json.loads(Path(os.getenv("PROMPTS_FILE","beyond-the-frame/production/prompts.json")).read_text())
dur=int(os.getenv("DURATION_SECONDS","8")); assert dur in (5,6,7,8,30)
api=os.getenv("STILL_IMAGE_API_URL","").strip(); key=os.getenv("STILL_IMAGE_API_KEY","").strip()
def run(c): subprocess.run(c,check=True)
def get_image(scene,dest):
 if api:
  try:
   h={"Accept":"image/*, application/json"}
   if key: h["Authorization"]="Bearer "+key
   r=requests.post(api,json={"prompt":scene["prompt"],"negative_prompt":cfg.get("negative_prompt",""),"width":1280,"height":720},headers=h,timeout=150); r.raise_for_status()
   if r.headers.get("content-type","").startswith("image/"): dest.write_bytes(r.content); return "external API bytes"
   j=r.json(); item=(j.get("images") or [{}])[0]; url=j.get("image_url") or item.get("url"); b64=j.get("image_base64") or item.get("b64_json")
   if url:
    q=requests.get(url,timeout=120); q.raise_for_status(); dest.write_bytes(q.content); return "external API URL"
   if b64: dest.write_bytes(base64.b64decode(b64)); return "external API base64"
  except Exception as e: print("API fallback:",repr(e))
 f=ROOT/scene.get("fallback_image","")
 if not f.is_file():
  pool=[x for x in ROOT.rglob("*") if x.suffix.lower() in (".jpg",".jpeg",".png",".webp") and OUT not in x.parents and ".git" not in x.parts]
  if not pool: raise RuntimeError("API unavailable and no repository fallback images found; add scene fallback files.")
  f=pool[0]
 shutil.copy2(f,dest); return "repository fallback: "+str(f.relative_to(ROOT))
scenes=cfg["scenes"][:2] if dur<30 else cfg["scenes"]
weights=[int(x.get("duration_seconds",8)) for x in scenes]; secs=[max(1,round(dur*w/sum(weights))) for w in weights]; secs[-1]+=dur-sum(secs)
clips=[]; report={"duration_seconds":dur,"images":[],"publish":"DISABLED — ARTIFACT REVIEW ONLY"}
for i,(sc,n) in enumerate(zip(scenes,secs)):
 img=AS/(sc["id"]+".jpg"); src=get_image(sc,img); report["images"].append({"scene":sc["id"],"source":src,"prompt":sc["prompt"]})
 frames=n*24; zoom="min(1.045,1+0.00022*on)" if i%2==0 else "max(1,1.045-0.00022*on)"
 vf=f"scale=2560:1440:force_original_aspect_ratio=increase,crop=2560:1440,zoompan=z='{zoom}':x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)':d={frames}:s=1280x720:fps=24,eq=contrast=1.035:saturation=1.04,noise=alls=4:allf=t+u,vignette=PI/5,format=yuv420p"
 clip=OUT/f"clip-{i}.mp4"; run(["ffmpeg","-y","-loop","1","-i",str(img),"-vf",vf,"-frames:v",str(frames),"-an","-c:v","libx264","-preset","veryfast","-crf","19",str(clip)]); clips.append(clip)
if len(clips)==1: video=clips[0]
else:
 args=[]; 
 for c in clips: args+=["-i",str(c)]
 chain=[]; prev="0:v"; elapsed=secs[0]; fade=.25
 for i in range(1,len(clips)):
  nxt=f"v{i}"; chain.append(f"[{prev}][{i}:v]xfade=transition=fade:duration={fade}:offset={elapsed-fade:.3f}[{nxt}]"); prev=nxt; elapsed+=secs[i]-fade
 video=OUT/"video-only.mp4"; run(["ffmpeg","-y",*args,"-filter_complex",";".join(chain),"-map",f"[{prev}]","-an","-c:v","libx264","-pix_fmt","yuv420p",str(video)])
audio=Path(os.getenv("AUDIO_FILE","")); final=OUT/"review-draft.mp4"; cmd=["ffmpeg","-y","-i",str(video)]
if audio.is_file(): cmd+=["-i",str(audio),"-map","0:v:0","-map","1:a:0","-c:a","aac","-b:a","192k","-shortest"]
else: cmd+=["-map","0:v:0","-an"]
cmd+=["-c:v","copy","-movflags","+faststart",str(final)]; run(cmd)
dest=OUT/"captions.srt"; srt=Path(os.getenv("SRT_FILE",""))
if srt.is_file():
 shutil.copy2(srt,dest)
else:
 subjson=Path(os.getenv("SUBTITLE_JSON","beyond-the-frame/episodes/episode-001-main-subtitles.json"))
 if subjson.is_file():
  cues=json.loads(subjson.read_text(encoding="utf-8")).get("cues",[])
  def stamp(t):
   ms=round(float(t)*1000); h,ms=divmod(ms,3600000); m,ms=divmod(ms,60000); sec,ms=divmod(ms,1000)
   return f"{h:02}:{m:02}:{sec:02},{ms:03}"
  lines=[]
  for idx,c in enumerate(cues,1):
   ar=c.get("arabic_text","").strip(); en=c.get("english_text","").strip()
   lines += [str(idx),f"{stamp(c.get('start_seconds',0))} --> {stamp(c.get('end_seconds',0))}",ar+"\\n"+en,""]
  dest.write_text("\\n".join(lines),encoding="utf-8")
 else: dest.write_text("",encoding="utf-8")
report["audio_attached"]=audio.is_file(); report["srt_separate"]=True; report["note"]="SRT is not burned into video; attach in CapCut or apply a verified Arabic font later."
(OUT/"production-report.json").write_text(json.dumps(report,ensure_ascii=False,indent=2))
print("ASSEMBLY_OK",final)
