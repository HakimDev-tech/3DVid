import React, { Suspense } from 'react';
import { Canvas } from '@react-three/fiber';
import { Environment } from '@react-three/drei';
import type { ReactNode } from 'react';
import { ACESFilmicToneMapping, SRGBColorSpace } from 'three';
import { PostProcessingStack } from './PostProcessingStack';

export const StudioCanvas: React.FC<{ children: ReactNode }> = ({ children }) => (
  <Canvas
    shadows
    dpr={[1, 1.5]}
    gl={{
      antialias: true,
      alpha: false,
      powerPreference: 'high-performance',
      toneMapping: ACESFilmicToneMapping,
      toneMappingExposure: 1,
      outputColorSpace: SRGBColorSpace,
    }}
    camera={{ position: [0, 0, 8], fov: 38, near: 0.1, far: 100 }}
    onCreated={({ gl }) => {
      gl.shadowMap.enabled = true;
      gl.shadowMap.type = 2;
    }}
  >
    <color attach="background" args={['#050507']} />
    <Suspense fallback={null}>
      <Environment preset="studio" environmentIntensity={0.8} />
    </Suspense>
    {children}
    <PostProcessingStack />
  </Canvas>
);
