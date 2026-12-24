import React from 'react';
import { EffectComposer, Bloom, Vignette, Noise } from '@react-three/postprocessing';

export const PostProcessingStack: React.FC = () => (
  <EffectComposer multisampling={4}>
    <Bloom intensity={0.22} luminanceThreshold={1.05} luminanceSmoothing={0.2} mipmapBlur />
    <Vignette eskil={false} offset={0.28} darkness={0.38} />
    <Noise opacity={0.008} />
  </EffectComposer>
);
