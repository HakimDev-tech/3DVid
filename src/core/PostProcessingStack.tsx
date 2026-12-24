import React from 'react';
import { EffectComposer, Bloom, Vignette, Noise } from '@react-three/postprocessing';

export const PostProcessingStack: React.FC = () => (
  <EffectComposer multisampling={4}>
    <Bloom intensity={0.55} luminanceThreshold={0.82} luminanceSmoothing={0.18} mipmapBlur />
    <Vignette eskil={false} offset={0.18} darkness={0.72} />
    <Noise opacity={0.018} />
  </EffectComposer>
);
