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
import episode from "../episodes/episode-001.json";

type Shot = {
  file: string;
  duration: number;
  ar: string;
  en: string;
};

const shots: Shot[] = episode.beats.map((beat) => ({
  file: `shot-${String(beat.id).slice(1).padStart(2, "0")}.mp4`,
  duration: beat.time[1] - beat.time[0],
  ar: beat.narration,
  en: beat.narration_en,
}));

const Caption: React.FC<{ ar: string; en: string; durationFrames: number }> = ({ ar, en, durationFrames }) => {
  const frame = useCurrentFrame();
  const opacity = interpolate(frame, [0, 6, durationFrames - 12, durationFrames], [0, 1, 1, 0], {
    extrapolateLeft: "clamp",
    extrapolateRight: "clamp",
  });
  return (
    <div
      style={{
        position: "absolute",
        left: 54,
        right: 54,
        bottom: 178,
        opacity,
        padding: "22px 28px 18px",
        borderRadius: 18,
        background: "rgba(3, 7, 13, .78)",
        border: "1px solid rgba(210, 177, 119, .48)",
        boxShadow: "0 10px 45px rgba(0,0,0,.3)",
        textAlign: "center",
      }}
    >
      <div
        style={{
          color: "#fff8eb",
          fontFamily: "Tahoma, Arial, sans-serif",
          fontWeight: 800,
          fontSize: 39,
          lineHeight: 1.48,
          direction: "rtl",
          textShadow: "0 2px 8px #000",
        }}
      >
        {ar}
      </div>
      <div
        style={{
          marginTop: 7,
          color: "#e9d9bd",
          fontFamily: "Arial, sans-serif",
          fontWeight: 600,
          fontSize: 22,
          lineHeight: 1.25,
          textShadow: "0 2px 8px #000",
        }}
      >
        {en}
      </div>
    </div>
  );
};

const ShotLayer: React.FC<{ shot: Shot }> = ({ shot }) => {
  const frame = useCurrentFrame();
  const fade = interpolate(frame, [0, 8, shot.duration * 30 - 8, shot.duration * 30], [0, 1, 1, 0], {
    extrapolateLeft: "clamp",
    extrapolateRight: "clamp",
  });
  return (
    <AbsoluteFill style={{ backgroundColor: "#05070b", opacity: fade }}>
      <OffthreadVideo
        src={staticFile(`episode-001/${shot.file}`)}
        muted
        style={{ width: "100%", height: "100%", objectFit: "cover" }}
      />
      <AbsoluteFill
        style={{
          background:
            "linear-gradient(180deg, rgba(0,0,0,.28) 0%, transparent 24%, transparent 65%, rgba(0,0,0,.42) 100%)",
          pointerEvents: "none",
        }}
      />
      <div
        style={{
          position: "absolute",
          top: 74,
          left: 58,
          color: "rgba(255,244,222,.82)",
          fontFamily: "Arial, sans-serif",
          fontSize: 22,
          fontWeight: 700,
          letterSpacing: 4,
          textShadow: "0 2px 8px #000",
        }}
      >
        BEYOND THE FRAME
      </div>
      <Caption ar={shot.ar} en={shot.en} durationFrames={shot.duration * 30} />
    </AbsoluteFill>
  );
};

export const BeyondTheFrame: React.FC = () => {
  let from = 0;
  const sequences = shots.map((shot, index) => {
    const sequence = (
      <Sequence
        key={shot.file}
        from={from}
        durationInFrames={shot.duration * 30}
      >
        <ShotLayer shot={shot} />
      </Sequence>
    );
    from += shot.duration * 30;
    return sequence;
  });

  return (
    <AbsoluteFill style={{ backgroundColor: "#05070b" }}>
      {sequences}
      <Audio src={staticFile("episode-001/narration-mix.mp3")} />
    </AbsoluteFill>
  );
};
