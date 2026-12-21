#!/usr/bin/env python3
"""Build a Pinterest Pin draft and optionally publish it using Pinterest API v5."""
from __future__ import annotations
import base64, json, os, urllib.error, urllib.parse, urllib.request
from pathlib import Path

ROOT=Path(__file__).resolve().parents[1]
EPISODE=ROOT/"episodes"/"episode-001.json"
OUT=ROOT/"out"/"pinterest"
API="https://api.pinterest.com/v5"

def call(method,path,token,payload=None):
    data=None if payload is None else json.dumps(payload,ensure_ascii=False).encode("utf-8")
    req=urllib.request.Request(API+path,data=data,method=method,headers={
        "Authorization":"Bearer "+token,"Content-Type":"application/json","Accept":"application/json"})
    with urllib.request.urlopen(req,timeout=45) as response:
        raw=response.read()
        return json.loads(raw.decode("utf-8")) if raw else {}

def main():
    OUT.mkdir(parents=True,exist_ok=True)
    ep=json.loads(EPISODE.read_text(encoding="utf-8"))
    title=str(ep.get("title","Beyond the Frame")).strip()
    series=str(ep.get("series_en","Beyond the Frame")).strip()
    beats=ep.get("beats",[])
    hook=beats[0].get("narration","") if beats else ""
    description=(str(ep.get("logline","")).strip() or hook or f"A mystery episode from {series}.")
    pin={"title":f"{title} | {series} — Episode {ep.get('episode',1)}"[:100],
         "description":(description+" Watch the story and discover what happens next. #BeyondTheFrame #Mystery #SciFi #EgyptianStories")[:800],
         "board_name":f"{series} | Official Story World",
         "destination_url":os.getenv("PINTEREST_VIDEO_URL","").strip(),
         "status":"DRAFT_READY_FOR_REVIEW"}
    (OUT/"pin-draft.json").write_text(json.dumps(pin,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
    topics=[("environment","mystic sci-fi desert cinematic environment concept art"),("lighting","cinematic teal amber volumetric lighting mystery film"),("character","stylized 2D male explorer character turnaround travel jacket"),("props","antique brass compass glowing portal prop design"),("composition","cinematic storyboard framing 2D animated mystery scene")]
    lines=["# Pinterest visual research — "+series,"","Inspiration only: do not reuse third-party images in production without a suitable license.",""]
    for label,query in topics:
        lines.append(f"- **{label}:** https://www.pinterest.com/search/pins/?q="+urllib.parse.quote(query))
    (OUT/"research-searches.md").write_text("\\n".join(lines)+"\\n",encoding="utf-8")
    token=os.getenv("PINTEREST_ACCESS_TOKEN","").strip()
    cover=OUT/"episode-cover.jpg"
    if not token or not cover.is_file():
        report={"status":"DRAFT_ONLY","reason":"A Pinterest OAuth token and generated cover are required for publishing."}
        (OUT/"publish-report.json").write_text(json.dumps(report,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
        print(json.dumps(report,ensure_ascii=False)); return 0
    try:
        boards=call("GET","/boards?page_size=100",token)
        board=next((b for b in boards.get("items",[]) if b.get("name")==pin["board_name"]),None)
        if board is None:
            board=call("POST","/boards",token,{"name":pin["board_name"],
                "description":f"Original visual world and official episode artwork for {series}.","privacy":"PUBLIC"})
        media={"source_type":"image_base64","content_type":"image/jpeg",
               "data":base64.b64encode(cover.read_bytes()).decode("ascii"),"is_standard":True}
        body={"board_id":board["id"],"title":pin["title"],"description":pin["description"],
              "alt_text":f"Original AI-assisted episode artwork for {title}","ai_disclosures":{"values":["AI_MODIFIED"]},"media_source":media}
        if pin["destination_url"]:
            if not pin["destination_url"].startswith("https://"):
                raise ValueError("PINTEREST_VIDEO_URL must be an HTTPS URL")
            body["link"]=pin["destination_url"]
        result=call("POST","/pins",token,body)
        report={"status":"PUBLISHED","board_id":board["id"],"pin_id":result.get("id"),
                "pin_url":result.get("url"),"draft":"out/pinterest/pin-draft.json"}
    except urllib.error.HTTPError as exc:
        report={"status":"PUBLISH_FAILED","http_status":exc.code,
                "detail":exc.read().decode("utf-8","replace")[:1000]}
    (OUT/"publish-report.json").write_text(json.dumps(report,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
    print(json.dumps(report,ensure_ascii=False))
    return 0

if __name__=="__main__":
    raise SystemExit(main())
