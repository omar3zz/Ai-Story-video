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

type Shot = {
  file: string;
  duration: number;
  ar: string;
  en: string;
};

const shots: Shot[] = [
  {
    file: "shot-01.mp4",
    duration: 3,
    ar: "البوصلة دي كانت مدفونة من سنين… بس أول ما لمسها، الإبرة ما دارتش للشمال.",
    en: "The compass had been buried for years… but its needle didn't point north.",
  },
  {
    file: "shot-02.mp4",
    duration: 4,
    ar: "دارت ناحيته هو… وبعدها الأرض تحت رجله بدأت تنوّر.",
    en: "It pointed straight at him. Then the ground beneath his feet began to glow.",
  },
  {
    file: "shot-03.mp4",
    duration: 4,
    ar: "كان المفروض يجري… لكنه قرّب إيده أكتر.",
    en: "He should have run… instead, he reached closer.",
  },
  {
    file: "shot-04.mp4",
    duration: 4,
    ar: "في ثانية، الرمل اتشقّ… والصحراء اختفت من حواليه.",
    en: "In a second, the sand split open… and the desert vanished.",
  },
  {
    file: "shot-05.mp4",
    duration: 5,
    ar: "لقى نفسه في ممر أسود… وكل كرة نور فيه كانت بتتحرك كأنها بتراقبه.",
    en: "He found himself in a dark corridor, its lights turning to watch him.",
  },
  {
    file: "shot-06.mp4",
    duration: 4,
    ar: "بس اللي جمّده مكانه… إن التماثيل على الجانبين كانت شبهه.",
    en: "But the statues lining the walls looked exactly like him.",
  },
  {
    file: "shot-07.mp4",
    duration: 4,
    ar: "آخر تمثال فتح عينه… وقال له: اتأخرت.",
    en: "The last statue opened its eye… and whispered: You're late.",
  },
  {
    file: "shot-08.mp4",
    duration: 2,
    ar: "مين اللي وصل قبله؟",
    en: "Who got here before him?",
  },
];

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
