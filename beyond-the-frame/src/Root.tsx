import React from "react";
import { Composition } from "remotion";
import { BeyondTheFrame } from "./BeyondTheFrame";
import {
  BeyondTheFrameMain,
  MAIN_EPISODE_DURATION_FRAMES,
} from "./BeyondTheFrameMain";

export const RemotionRoot: React.FC = () => {
  return (
    <>
      <Composition
        id="BeyondTheFrame"
        component={BeyondTheFrame}
        durationInFrames={900}
        fps={30}
        width={1080}
        height={1920}
      />
      <Composition
        id="BeyondTheFrameMain"
        component={BeyondTheFrameMain}
        durationInFrames={MAIN_EPISODE_DURATION_FRAMES}
        fps={30}
        width={1920}
        height={1080}
      />
    </>
  );
};
