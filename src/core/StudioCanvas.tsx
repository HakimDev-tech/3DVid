import React from 'react';
import { Canvas } from '@react-three/fiber';
import type { ReactNode } from 'react';

export const StudioCanvas: React.FC<{ children: ReactNode }> = ({ children }) => (
  <Canvas
    shadows
    dpr={[1, 1.5]}
    gl={{ antialias: true, alpha: false, powerPreference: 'high-performance' }}
    camera={{ position: [0, 0, 8], fov: 38, near: 0.1, far: 100 }}
    onCreated={({ gl }) => {
      gl.toneMapping = 4;
      gl.toneMappingExposure = 1;
    }}
  >
    <color attach="background" args={['#050507']} />
    {children}
  </Canvas>
);
