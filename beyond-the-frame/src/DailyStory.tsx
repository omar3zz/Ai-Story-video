import React from "react";
import {
  AbsoluteFill,
  Audio,
  interpolate,
  staticFile,
  useCurrentFrame,
  useVideoConfig,
} from "remotion";
import episode from "../episodes/episode-001.json";

type Beat = { time: number[]; narration: string; narration_en: string; purpose: string; shot?: string; camera?: string; sound?: string | string[]; };
const beats = episode.beats as Beat[];
const episodeTitle = String((episode as { title?: string }).title ?? "Untitled Story");
const episodeNumber = Number((episode as { episode?: number }).episode ?? 1);

const clamp = { extrapolateLeft: "clamp" as const, extrapolateRight: "clamp" as const };

export const DailyStory: React.FC = () => {
  const frame = useCurrentFrame();
  const { width, height, fps } = useVideoConfig();
  const seconds = frame / fps;
  const beatIndex = Math.max(0, beats.findIndex((b) => seconds >= b.time[0] && seconds < b.time[1]));
  const beat = beats[beatIndex] ?? beats[beats.length - 1];
  const phase = beatIndex < 3 ? 0 : beatIndex < 5 ? 1 : 2;
  const t = frame / fps;
  const w = width;
  const h = height;
  const unit = Math.min(w, h);
  const cx = w * (w > h ? 0.43 : 0.5);
  const ground = h * 0.77;
  const bob = Math.sin(t * 2.1) * unit * 0.004;
  const portal = interpolate(t, [10.5, 15, 20], [0.05, 1, 0.8], clamp);
  const needle = t * 2.4;
  const eyeGlow = interpolate(t, [23.8, 25.2, 27.8], [0, 1, 0.35], clamp);
  const captionOpacity = interpolate(
    seconds,
    [beat.time[0], beat.time[0] + 0.18, beat.time[1] - 0.15, beat.time[1]],
    [0, 1, 1, 0],
    clamp,
  );
  const fontSize = Math.max(25, Math.min(48, unit * 0.035));

  return (
    <AbsoluteFill style={{ backgroundColor: "#101522", overflow: "hidden" }}>
      <svg width="100%" height="100%" viewBox={`0 0 ${w} ${h}`} preserveAspectRatio="xMidYMid slice">
        <defs>
          <linearGradient id="desertSky" x1="0" y1="0" x2="0" y2="1">
            <stop offset="0%" stopColor={phase === 2 ? "#090e1c" : "#17233c"} />
            <stop offset="62%" stopColor={phase === 2 ? "#171a2a" : "#d58a55"} />
            <stop offset="100%" stopColor={phase === 2 ? "#080b14" : "#6f3c2a"} />
          </linearGradient>
          <radialGradient id="portalGlow">
            <stop offset="0%" stopColor="#5ce7ff" stopOpacity=".55" />
            <stop offset="100%" stopColor="#12b9e7" stopOpacity="0" />
          </radialGradient>
          <linearGradient id="coat" x1="0" y1="0" x2="1" y2="1">
            <stop offset="0%" stopColor="#514238" />
            <stop offset="100%" stopColor="#171d24" />
          </linearGradient>
        </defs>
        <rect width={w} height={h} fill="url(#desertSky)" />
        {phase < 2 ? (
          <>
            <circle cx={w * 0.78} cy={h * 0.2} r={unit * 0.055} fill="#ffdca0" opacity=".9" />
            <path d={`M0 ${h*.59} Q${w*.22} ${h*.47} ${w*.48} ${h*.6} T${w} ${h*.56} L${w} ${h} L0 ${h}Z`} fill="#76503b" />
            <path d={`M0 ${h*.69} Q${w*.26} ${h*.58} ${w*.55} ${h*.7} T${w} ${h*.66} L${w} ${h} L0 ${h}Z`} fill="#a76a43" />
            <path d={`M0 ${h*.82} Q${w*.3} ${h*.74} ${w*.62} ${h*.83} T${w} ${h*.8} L${w} ${h} L0 ${h}Z`} fill="#593a2b" />
          </>
        ) : (
          <>
            {Array.from({ length: 8 }).map((_, i) => (
              <g key={i} opacity={0.4 + (i % 3) * 0.12}>
                <rect x={w * (0.05 + i * 0.13)} y={h * 0.12} width={unit * 0.035} height={h * 0.7} rx={unit * 0.012} fill="#202b3d" />
                <rect x={w * (0.05 + i * 0.13)} y={h * 0.12} width={unit * 0.008} height={h * 0.7} fill="#5b718c" opacity=".45" />
              </g>
            ))}
            <path d={`M0 ${h*.78} L${w*.5} ${h*.52} L${w} ${h*.78} L${w} ${h} L0 ${h}Z`} fill="#101827" />
            {[0.18,0.34,0.66,0.82].map((x,i)=><circle key={i} cx={w*x} cy={h*(.34+(i%2)*.08)} r={unit*.012} fill="#a8eaff" opacity={.45+eyeGlow*.45}/>)}
          </>
        )}
        {phase === 1 && (
          <>
            <circle cx={w*.72} cy={h*.53} r={unit*.28*portal} fill="url(#portalGlow)" />
            <ellipse cx={w*.72} cy={h*.53} rx={unit*.18*portal} ry={unit*.29*portal} fill="none" stroke="#51ddff" strokeWidth={unit*.009} opacity=".9" />
            <ellipse cx={w*.72} cy={h*.53} rx={unit*.15*portal} ry={unit*.25*portal} fill="none" stroke="#b4f5ff" strokeWidth={unit*.002} opacity=".7" />
          </>
        )}
        {phase === 2 && [0.68,0.8,0.91].map((x,i)=>(
          <g key={i} transform={`translate(${w*x} ${ground-unit*.36})`}>
            <ellipse cx="0" cy={unit*.32} rx={unit*.07} ry={unit*.018} fill="#05070b" opacity=".7"/>
            <circle cx="0" cy="0" r={unit*.055} fill="#6c7480"/>
            <path d={`M${-unit*.08} ${unit*.08} Q0 ${unit*.02} ${unit*.08} ${unit*.08} L${unit*.1} ${unit*.29} L${-unit*.1} ${unit*.29}Z`} fill="#343e4b"/>
            <circle cx={unit*.018} cy={-unit*.008} r={unit*.009} fill="#ff586a" opacity={eyeGlow}/>
          </g>
        ))}
        {/* Explorer: a single stylized 2D continuity proxy, not yet the canonical approved asset. */}
        <g transform={`translate(${cx} ${ground+bob})`}>
          <ellipse cx="0" cy={unit*.37} rx={unit*.15} ry={unit*.035} fill="#080a10" opacity=".55"/>
          <path d={`M${-unit*.07} ${unit*.22} L${-unit*.12} ${unit*.36} L${-unit*.045} ${unit*.36} L0 ${unit*.25} L${unit*.045} ${unit*.36} L${unit*.12} ${unit*.36} L${unit*.07} ${unit*.22}Z`} fill="#252d2b"/>
          <path d={`M${-unit*.13} ${unit*.02} Q${-unit*.16} ${unit*.2} ${-unit*.1} ${unit*.27} L${unit*.1} ${unit*.27} Q${unit*.16} ${unit*.2} ${unit*.13} ${unit*.02} Q0 ${-unit*.06} ${-unit*.13} ${unit*.02}Z`} fill="url(#coat)" stroke="#9a7751" strokeWidth={unit*.004}/>
          <path d={`M${-unit*.11} ${unit*.06} L${-unit*.19} ${unit*.2} L${-unit*.15} ${unit*.23} L${-unit*.055} ${unit*.1} M${unit*.1} ${unit*.06} L${unit*.18} ${unit*.18} L${unit*.22} ${unit*.15}`} fill="none" stroke="#40352d" strokeWidth={unit*.045} strokeLinecap="round"/>
          <circle cx="0" cy={-unit*.055} r={unit*.09} fill="#b98261"/>
          <path d={`M${-unit*.085} ${-unit*.07} Q${-unit*.09} ${-unit*.18} 0 ${-unit*.17} Q${unit*.09} ${-unit*.18} ${unit*.085} ${-unit*.06} L${unit*.06} ${-unit*.12} L${-unit*.07} ${-unit*.11}Z`} fill="#101216"/>
          <path d={`M${-unit*.04} ${-unit*.005} Q0 ${unit*.035} ${unit*.045} ${unit*.002}`} fill="none" stroke="#38231d" strokeWidth={unit*.009}/>
          <rect x={unit*.07} y={unit*.08} width={unit*.07} height={unit*.16} rx={unit*.018} fill="#252e31" stroke="#8c6b45" strokeWidth={unit*.004}/>
          <circle cx={unit*.105} cy={unit*.11} r={unit*.008} fill="#54dfff"/>
        </g>
        {/* Brass compass in foreground; the needle turns toward the anomaly. */}
        <g transform={`translate(${w*.7} ${h*.79})`}>
          <circle r={unit*.09} fill="#68421f" stroke="#d6a85d" strokeWidth={unit*.012}/>
          <circle r={unit*.073} fill="#152b35" stroke="#f0cc82" strokeWidth={unit*.004}/>
          <g transform={`rotate(${needle*180/Math.PI})`}>
            <path d={`M0 ${-unit*.06} L${unit*.018} 0 L0 ${unit*.06} L${-unit*.018} 0Z`} fill="#62e7ff"/>
          </g>
          <circle r={unit*.01} fill="#f5d18a"/>
        </g>
      </svg>
      <div style={{ position: "absolute", top: "5%", left: "6%", color: "#f6e6cc", fontFamily: "Arial,sans-serif", fontSize: Math.max(15, unit*.022), fontWeight: 800, letterSpacing: 3, textShadow: "0 2px 12px #000" }}>
        BEYOND THE FRAME
      </div>
      <div style={{ position: "absolute", top: "9%", left: "6%", color: "#d5b88e", fontFamily: "Arial,sans-serif", fontSize: Math.max(12, unit*.014), letterSpacing: 2 }}>
        {`EPISODE ${String(episodeNumber).padStart(2, "0")} · ${episodeTitle.toUpperCase()}`}
      </div>
      <div style={{ position: "absolute", left: "6%", right: "6%", bottom: "8%", opacity: captionOpacity, textAlign: "center", padding: "2.2% 3%", borderRadius: 18, background: "rgba(5,9,16,.78)", border: "1px solid rgba(211,177,118,.5)", boxShadow: "0 12px 42px rgba(0,0,0,.35)" }}>
        <div dir="rtl" style={{ color: "#fff7eb", fontFamily: "Tahoma, Arial, sans-serif", fontSize, fontWeight: 800, lineHeight: 1.45, textShadow: "0 2px 5px #000" }}>
          {beat.narration}
        </div>
      </div>
      <Audio src={staticFile("daily-narration.mp3")} volume={0.96} />
    </AbsoluteFill>
  );
};
