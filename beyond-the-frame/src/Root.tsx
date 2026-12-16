import React from "react";
import { Composition } from "remotion";
import { BeyondTheFrame } from "./BeyondTheFrame";

export const RemotionRoot: React.FC = () => {
  return (
    <Composition
      id="BeyondTheFrame"
      component={BeyondTheFrame}
      durationInFrames={3600}
      fps={120}
      width={1080}
      height={1920}
    />
  );
};