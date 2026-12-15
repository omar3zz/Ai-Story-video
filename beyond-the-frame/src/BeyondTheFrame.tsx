import React from "react";
import {
  AbsoluteFill,
  interpolate,
  Sequence,
  useCurrentFrame,
} from "remotion";

const gold = "#f4c66a";
const cream = "#f5edda";

const Grain: React.FC = () => (
  <AbsoluteFill
    style={{
      opacity: 0.13,
      backgroundImage:
        "radial-gradient(rgba(255,255,255,.55) .65px, transparent .8px)",
      backgroundSize: "5px 5px",
      mixBlendMode: "screen",
      pointerEvents: "none",
    }}
  />
);

const Stars: React.FC = () => {
  const frame = useCurrentFrame();
  return (
    <AbsoluteFill style={{ overflow: "hidden", pointerEvents: "none" }}>
      {Array.from({ length: 48 }).map((_, i) => {
        const x = (i * 173) % 100;
        const y = (i * 293) % 100;
        const pulse = 0.35 + 0.65 * Math.abs(Math.sin(frame / 22 + i));
        return (
          <div
            key={i}
            style={{
              position: "absolute",
              left: `${x}%`,
              top: `${y}%`,
              width: i % 7 === 0 ? 5 : 2,
              height: i % 7 === 0 ? 5 : 2,
              borderRadius: 99,
              background: "#fff3ce",
              opacity: pulse,
              boxShadow: "0 0 12px #f4c66a",
            }}
          />
        );
      })}
    </AbsoluteFill>
  );
};

const Headline: React.FC<{ children: React.ReactNode; small?: boolean }> = ({
  children,
  small,
}) => (
  <div
    style={{
      fontFamily: "Tahoma, Arial, sans-serif",
      fontWeight: 800,
      fontSize: small ? 42 : 62,
      color: cream,
      textAlign: "center",
      lineHeight: 1.45,
      textShadow: "0 4px 24px #000, 0 0 30px rgba(244,198,106,.35)",
      padding: "0 76px",
      direction: "rtl",
    }}
  >
    {children}
  </div>
);


const Caption: React.FC<{ text: string }> = ({ text }) => (
  <div
    style={{
      position: "absolute",
      left: 56,
      right: 56,
      bottom: 190,
      padding: "24px 30px",
      borderRadius: 22,
      background: "rgba(3, 7, 17, .76)",
      border: "1px solid rgba(244,198,106,.42)",
      color: "#fff8e8",
      fontFamily: "Tahoma, Arial, sans-serif",
      fontSize: 43,
      fontWeight: 800,
      lineHeight: 1.5,
      textAlign: "center",
      direction: "rtl",
      textShadow: "0 2px 12px #000",
    }}
  >
    {text}
  </div>
);

const DesertScene: React.FC = () => {
  const frame = useCurrentFrame();
  const glow = 0.6 + Math.sin(frame / 13) * 0.18;
  const compassScale = interpolate(frame, [0, 100, 220, 300], [0.55, 1, 1.08, 1.35]);
  return (
    <AbsoluteFill
      style={{
        background:
          "radial-gradient(ellipse at 50% 66%, #57402d 0%, #211d2b 42%, #080d1b 100%)",
        justifyContent: "center",
        alignItems: "center",
      }}
    >
      <Stars />
      <div
        style={{
          position: "absolute",
          bottom: -160,
          width: "150%",
          height: "52%",
          borderRadius: "50% 50% 0 0",
          background: "linear-gradient(180deg,#44332c,#17151f)",
          boxShadow: "0 -20px 90px rgba(244,198,106,.14)",
        }}
      />
      <div
        style={{
          position: "absolute",
          bottom: 540,
          width: 470,
          height: 470,
          borderRadius: "50%",
          border: "4px solid rgba(255,220,150,.75)",
          background:
            "radial-gradient(circle,rgba(255,224,156,.9),rgba(245,154,70,.12) 45%,transparent 70%)",
          boxShadow: `0 0 ${55 + glow * 50}px rgba(255,190,95,.75)`,
          transform: `scale(${compassScale})`,
        }}
      />
      <div
        style={{
          position: "absolute",
          bottom: 685,
          width: 160,
          height: 160,
          borderRadius: "50%",
          border: "12px solid #d8b879",
          background: "radial-gradient(circle at 35% 30%,#fff2c7,#8e5c31 65%,#271d1a)",
          boxShadow: "0 0 45px rgba(255,191,95,.95)",
          transform: `rotate(${frame * 1.6}deg) scale(${compassScale})`,
        }}
      >
        <div style={{ position: "absolute", left: 72, top: 23, width: 8, height: 112, background: "#fff0bf", transform: "rotate(45deg)", boxShadow: "0 0 14px white" }} />
      </div>
      <div
        style={{
          position: "absolute",
          bottom: 330,
          width: 180,
          height: 330,
          background: "linear-gradient(90deg,#05070d,#171a22,#05070d)",
          clipPath: "polygon(42% 0,58% 0,66% 22%,84% 32%,100% 100%,0 100%,16% 32%,34% 22%)",
          opacity: 0.9,
        }}
      />
      <div style={{ position: "absolute", top: 200 }}>
        <Headline>في قلب الصحراء… ظهر شيء مستحيل</Headline>
      </div>
    </AbsoluteFill>
  );
};

const PortalScene: React.FC = () => {
  const frame = useCurrentFrame();
  const rotate = frame * 0.35;
  return (
    <AbsoluteFill
      style={{
        background:
          "radial-gradient(ellipse at 50% 58%,#17465b 0%,#101b36 45%,#050713 100%)",
        justifyContent: "center",
        alignItems: "center",
      }}
    >
      <Stars />
      <div
        style={{
          position: "absolute",
          width: 660,
          height: 900,
          borderRadius: "50%",
          border: "14px solid rgba(109,232,255,.72)",
          boxShadow: "0 0 45px #39c9ef, inset 0 0 70px #1da9db",
          transform: `perspective(800px) rotateY(${Math.sin(frame / 20) * 8}deg)`,
        }}
      />
      {Array.from({ length: 9 }).map((_, i) => (
        <div
          key={i}
          style={{
            position: "absolute",
            width: 28 + (i % 3) * 12,
            height: 28 + (i % 3) * 12,
            borderRadius: "50%",
            background: i % 2 ? "#7ceaff" : gold,
            left: `${18 + ((i * 17) % 64)}%`,
            top: `${25 + ((i * 23) % 52)}%`,
            boxShadow: "0 0 32px currentColor",
            transform: `translateY(${Math.sin(frame / 12 + i) * 45}px) rotate(${rotate + i * 30}deg)`,
          }}
        />
      ))}
      <div style={{ position: "absolute", top: 170 }}>
        <Headline>الزمن نفسه بدأ يتغيّر…</Headline>
      </div>
    </AbsoluteFill>
  );
};

const DoorScene: React.FC = () => {
  const frame = useCurrentFrame();
  const light = 0.55 + Math.sin(frame / 11) * 0.25;
  return (
    <AbsoluteFill
      style={{
        background:
          "radial-gradient(ellipse at 50% 52%,#2c3150 0%,#111525 48%,#03050c 100%)",
        justifyContent: "center",
        alignItems: "center",
      }}
    >
      <Stars />
      <div
        style={{
          position: "absolute",
          width: 650,
          height: 1120,
          border: "18px solid #a58c61",
          background:
            "linear-gradient(90deg,#10121e,#272a3a 50%,#10121e)",
          boxShadow: `0 0 ${80 + light * 90}px rgba(111,216,255,.4), inset 0 0 65px #05070d`,
          borderRadius: "320px 320px 18px 18px",
        }}
      >
        <div
          style={{
            position: "absolute",
            inset: 36,
            border: "3px solid rgba(244,198,106,.8)",
            borderRadius: "280px 280px 8px 8px",
          }}
        />
        {Array.from({ length: 7 }).map((_, i) => (
          <div
            key={i}
            style={{
              position: "absolute",
              left: 65 + i * 75,
              top: 250 + (i % 2) * 150,
              width: 14,
              height: 14,
              borderRadius: "50%",
              background: gold,
              boxShadow: "0 0 24px 8px rgba(244,198,106,.8)",
              opacity: light,
            }}
          />
        ))}
      </div>
      <div style={{ position: "absolute", top: 160 }}>
        <Headline>لكن الباب… كان ينتظر مفتاحًا آخر</Headline>
      </div>
    </AbsoluteFill>
  );
};

const Outro: React.FC = () => {
  const frame = useCurrentFrame();
  const opacity = interpolate(frame, [0, 12, 85], [0, 1, 1], { extrapolateRight: "clamp" });
  return (
    <AbsoluteFill
      style={{
        background: "radial-gradient(circle at center,#27304b,#050711 72%)",
        justifyContent: "center",
        alignItems: "center",
      }}
    >
      <Stars />
      <div style={{ opacity, transform: `scale(${interpolate(frame, [0, 90], [0.9, 1.04])})` }}>
        <Headline>الباب ده ليه مفتاح…</Headline>
        <div style={{ height: 36 }} />
        <Headline small>هنشوفه في الحلقة الجاية</Headline>
      </div>
      <div style={{ position: "absolute", bottom: 260, color: gold, fontSize: 34, letterSpacing: 5, fontWeight: 800 }}>
        BEYOND THE FRAME
      </div>
    </AbsoluteFill>
  );
};

export const BeyondTheFrame: React.FC = () => {
  const frame = useCurrentFrame();
  const fadeIn = interpolate(frame, [0, 20], [0, 1], { extrapolateRight: "clamp" });
  return (
    <AbsoluteFill style={{ backgroundColor: "#050711", opacity: fadeIn }}>
      <Sequence from={0} durationInFrames={300}>
        <DesertScene />
      </Sequence>
      <Sequence from={300} durationInFrames={300}>
        <PortalScene />
      </Sequence>
      <Sequence from={600} durationInFrames={210}>
        <DoorScene />
      </Sequence>
      <Sequence from={810} durationInFrames={90}>
        <Outro />
      </Sequence>
      <Sequence from={0} durationInFrames={90}>
        <Caption text="لقى بوصلة بتفتح بوابة.. واللي حصل بعدها محدش توقعه" />
      </Sequence>
      <Sequence from={300} durationInFrames={300}>
        <Caption text="الخطوة الأولى بدأت.. والرحلة قلبت الموازين" />
      </Sequence>
      <Sequence from={810} durationInFrames={90}>
        <Caption text="الباب ده ليه مفتاح.. هنشوفه في الحلقة الجاية" />
      </Sequence>
      <Grain />
      {/* Voiceover and subtitles will be added after the storyboard timing is approved. */}
    </AbsoluteFill>
  );
};