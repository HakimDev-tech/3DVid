import React, { Suspense } from 'react';
import { ThreeCanvas } from '@remotion/three';
import { useVideoConfig } from 'remotion';
import { Environment } from '@react-three/drei';
import type { ReactNode } from 'react';
import { ACESFilmicToneMapping, PCFSoftShadowMap, SRGBColorSpace } from 'three';
import { PostProcessingStack } from './PostProcessingStack';

type StudioCanvasProps = {
  children: ReactNode;
  environmentFile?: string;
};

export const StudioCanvas: React.FC<StudioCanvasProps> = ({ children, environmentFile }) => {
  const { width, height } = useVideoConfig();

  return (
    <ThreeCanvas
      width={width}
      height={height}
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
        gl.shadowMap.type = PCFSoftShadowMap;
      }}
    >
      <color attach="background" args={['#050507']} />
      <Suspense fallback={null}>
        {environmentFile ? (
          <Environment files={environmentFile} environmentIntensity={0.8} />
        ) : (
          <Environment preset="studio" environmentIntensity={0.8} />
        )}
      </Suspense>
      {children}
      <PostProcessingStack />
    </ThreeCanvas>
  );
};
