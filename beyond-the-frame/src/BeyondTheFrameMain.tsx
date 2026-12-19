import React from "react";
import {
  AbsoluteFill,
  Audio,
  OffthreadVideo,
  Sequence,
  interpolate,
  staticFile,
  useCurrentFrame,
} from "remotion";
import episode from "../episodes/episode-001-main.json";
import subtitleData from "../episodes/episode-001-main-subtitles.json";

type Scene = {
  id: string;
  title: string;
  duration_seconds: number;
  file: string;
  arabic_caption: string;
  english_caption: string;
};

const scenes = episode.scenes as Scene[];

type SubtitleCue = {
  start_seconds: number;
  end_seconds: number;
  arabic_text: string;
  english_text: string;
  scene_id: string;
  role: string;
};

const subtitleCues = subtitleData.cues as SubtitleCue[];

const SubtitleLayer: React.FC = () => {
  const frame = useCurrentFrame();
  const cue = subtitleCues.find((item) => {
    const start = Math.round(item.start_seconds * episode.fps);
    const end = Math.round(item.end_seconds * episode.fps);
    return frame >= start && frame < end;
  });

  if (!cue) return null;

  const start = Math.round(cue.start_seconds * episode.fps);
  const end = Math.round(cue.end_seconds * episode.fps);
  const fadeFrames = Math.min(10, Math.floor((end - start) / 4));
  const opacity = interpolate(
    frame,
    [start, start + fadeFrames, end - fadeFrames, end],
    [0, 1, 1, 0],
    { extrapolateLeft: "clamp", extrapolateRight: "clamp" },
  );

  return (
    <div
      style={{
        position: "absolute",
        left: 150,
        right: 150,
        bottom: 92,
        opacity,
        padding: "22px 34px 20px",
        borderRadius: 16,
        background: "rgba(3, 7, 13, .76)",
        border: "1px solid rgba(210, 177, 119, .42)",
        textAlign: "center",
      }}
    >
      <div
        style={{
          color: "#fff8eb",
          fontFamily: "Tahoma, Arial, sans-serif",
          fontWeight: 800,
          fontSize: 38,
          lineHeight: 1.42,
          direction: "rtl",
          textShadow: "0 2px 8px #000",
        }}
      >
        {cue.arabic_text}
      </div>
      <div
        style={{
          marginTop: 8,
          color: "#e9d9bd",
          fontFamily: "Arial, sans-serif",
          fontWeight: 600,
          fontSize: 23,
          lineHeight: 1.3,
          textShadow: "0 2px 8px #000",
        }}
      >
        {cue.english_text}
      </div>
    </div>
  );
};

const MainSceneLayer: React.FC<{ scene: Scene }> = ({ scene }) => {
  const frame = useCurrentFrame();
  const durationFrames = scene.duration_seconds * episode.fps;
  const fade = interpolate(
    frame,
    [0, 14, durationFrames - 14, durationFrames],
    [0, 1, 1, 0],
    { extrapolateLeft: "clamp", extrapolateRight: "clamp" },
  );

  return (
    <AbsoluteFill style={{ backgroundColor: "#05070b", opacity: fade }}>
      <OffthreadVideo
        src={staticFile(`episode-001-main/${scene.file}`)}
        muted
        style={{ width: "100%", height: "100%", objectFit: "cover" }}
      />
      <AbsoluteFill
        style={{
          background:
            "linear-gradient(180deg, rgba(0,0,0,.24) 0%, transparent 28%, transparent 62%, rgba(0,0,0,.5) 100%)",
          pointerEvents: "none",
        }}
      />
      <div
        style={{
          position: "absolute",
          top: 46,
          left: 76,
          color: "rgba(255,244,222,.82)",
          fontFamily: "Arial, sans-serif",
          fontSize: 20,
          fontWeight: 700,
          letterSpacing: 5,
          textShadow: "0 2px 8px #000",
        }}
      >
        BEYOND THE FRAME
      </div>
      <div
        style={{
          position: "absolute",
          top: 82,
          left: 76,
          color: "rgba(233,217,189,.72)",
          fontFamily: "Arial, sans-serif",
          fontSize: 16,
          letterSpacing: 2,
        }}
      >
        EPISODE 01 · {scene.id.toUpperCase()}
      </div>
    </AbsoluteFill>
  );
};

export const BeyondTheFrameMain: React.FC = () => {
  let from = 0;
  const sequences = scenes.map((scene) => {
    const durationInFrames = scene.duration_seconds * episode.fps;
    const sequence = (
      <Sequence
        key={scene.id}
        from={from}
        durationInFrames={durationInFrames}
      >
        <MainSceneLayer scene={scene} />
      </Sequence>
    );
    from += durationInFrames;
    return sequence;
  });

  return (
    <AbsoluteFill style={{ backgroundColor: "#05070b" }}>
      {sequences}
      <SubtitleLayer />
      <Audio src={staticFile(episode.audio_file)} />
    </AbsoluteFill>
  );
};

export const MAIN_EPISODE_DURATION_FRAMES = scenes.reduce(
  (total, scene) => total + scene.duration_seconds * episode.fps,
  0,
);
