#!/usr/bin/env python3
"""Prepare Pinterest pin metadata and optionally publish an image pin via Pinterest API v5.

Required for publishing:
  PINTEREST_ACCESS_TOKEN: OAuth token with boards:read, boards:write, pins:write
  PINTEREST_PUBLIC_IMAGE_URL: publicly reachable HTTPS image URL for the episode cover
  PINTEREST_VIDEO_URL: optional canonical YouTube/video URL used as the pin destination
Without credentials/image URL this script only exports a reviewable draft pack.
"""
from __future__ import annotations
import json, os, re, urllib.error, urllib.request
from pathlib import Path

ROOT=Path(__file__).resolve().parents[1]
EPISODE=ROOT/"episodes"/"episode-001.json"
OUT=ROOT/"out"/"pinterest"
API="https://api.pinterest.com/v5"

def slug(s):
    return re.sub(r"[^a-z0-9-]+","-",s.lower()).strip("-") or "episode"

def api(method,path,token,payload=None):
    data=None if payload is None else json.dumps(payload,ensure_ascii=False).encode()
    req=urllib.request.Request(API+path,data=data,method=method,headers={
        "Authorization":"Bearer "+token,"Content-Type":"application/json","Accept":"application/json"
    })
    with urllib.request.urlopen(req,timeout=45) as r:
        raw=r.read()
        return json.loads(raw.decode()) if raw else {}

def main():
    OUT.mkdir(parents=True,exist_ok=True)
    ep=json.loads(EPISODE.read_text(encoding="utf-8"))
    title=str(ep.get("title","Beyond the Frame")).strip()
    series=str(ep.get("series_en","Beyond the Frame")).strip()
    episode_no=ep.get("episode",1)
    beats=ep.get("beats",[])
    hook=(beats[0].get("narration","") if beats else "")
    desc=(str(ep.get("logline","")).strip() or hook or f"A mystery episode from {series}.")
    tags=["#BeyondTheFrame","#Mystery","#SciFi","#EgyptianStories","#ShortFilm"]
    pin={
      "series":series,"episode":episode_no,"title":f"{title} | {series} — Episode {episode_no}",
      "description":(desc+" Watch the story and discover what happens next. "+" ".join(tags))[:800],
      "destination_url":os.getenv("PINTEREST_VIDEO_URL","").strip(),
      "image_url":os.getenv("PINTEREST_PUBLIC_IMAGE_URL","").strip(),
      "board_name":f"{series} | Official Story World",
      "board_description":f"Visual world, episode artwork and story updates for {series}. Original production references and official episode pins.",
      "status":"DRAFT_READY_FOR_REVIEW"
    }
    (OUT/"pin-draft.json").write_text(json.dumps(pin,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
    token=os.getenv("PINTEREST_ACCESS_TOKEN","").strip()
    if not token or not pin["image_url"]:
        print(json.dumps({"status":"DRAFT_ONLY","reason":"Pinterest OAuth token and publicly reachable cover image URL are both required for API publishing.","draft":"out/pinterest/pin-draft.json"},ensure_ascii=False))
        return 0
    if not pin["image_url"].startswith("https://"):
        raise ValueError("PINTEREST_PUBLIC_IMAGE_URL must be HTTPS")
    if pin["destination_url"] and not pin["destination_url"].startswith("https://"):
        raise ValueError("PINTEREST_VIDEO_URL must be HTTPS")
    try:
        boards=api("GET","/boards?page_size=100",token)
        board=next((b for b in boards.get("items",[]) if b.get("name")==pin["board_name"]),None)
        if board is None:
            board=api("POST","/boards",token,{"name":pin["board_name"],"description":pin["board_description"],"privacy":"PUBLIC"})
        board_id=board["id"]
        body={"board_id":board_id,"title":pin["title"],"description":pin["description"],
              "media_source":{"source_type":"image_url","url":pin["image_url"]}}
        if pin["destination_url"]:
            body["link"]=pin["destination_url"]
        result=api("POST","/pins",token,body)
        report={"status":"PUBLISHED","board_id":board_id,"pin_id":result.get("id"),"pin_url":result.get("url"),"draft":"out/pinterest/pin-draft.json"}
    except urllib.error.HTTPError as e:
        detail=e.read().decode("utf-8","replace")[:1000]
        report={"status":"PUBLISH_FAILED","http_status":e.code,"detail":detail,"draft":"out/pinterest/pin-draft.json"}
        (OUT/"publish-report.json").write_text(json.dumps(report,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
        print(json.dumps(report,ensure_ascii=False))
        return 0
    (OUT/"publish-report.json").write_text(json.dumps(report,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
    print(json.dumps(report,ensure_ascii=False))
    return 0

if __name__=="__main__":
    raise SystemExit(main())
