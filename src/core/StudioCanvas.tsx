import React, { Suspense } from 'react';
import { ThreeCanvas } from '@remotion/three';
import { staticFile, useVideoConfig } from 'remotion';
import { Environment, Lightformer } from '@react-three/drei';
import type { ReactNode } from 'react';
import { ACESFilmicToneMapping, PCFSoftShadowMap, SRGBColorSpace } from 'three';
import { PostProcessingStack } from './PostProcessingStack';

type StudioCanvasProps = {
  children: ReactNode;
  environmentFile?: string;
};

const StudioReflectionRig: React.FC = () => (
  <Environment resolution={256} background={false}>
    <Lightformer form="rect" intensity={4.5} color="#fff1d8" position={[-4, 3, 2]} scale={[5, 3, 1]} />
    <Lightformer form="rect" intensity={3.2} color="#d9e8ff" position={[4, 1, 1]} scale={[3, 5, 1]} />
    <Lightformer form="rect" intensity={5} color="#ffffff" position={[0, 5, -3]} scale={[7, 2, 1]} />
    <Lightformer form="rect" intensity={2.4} color="#f0b875" position={[0, -2, 4]} scale={[5, 1, 1]} />
    <Lightformer form="ring" intensity={2.2} color="#ffffff" position={[0, 1, -5]} scale={3} />
  </Environment>
);

export const StudioCanvas: React.FC<StudioCanvasProps> = ({ children, environmentFile }) => {
  const { width, height } = useVideoConfig();
  // Resolve HDRIs from public/ using Remotion's static asset URL. Strip a
  // leading slash to support the existing episode-level path convention.
  const environmentUrl = environmentFile
    ? staticFile(environmentFile.replace(/^\/+/, ''))
    : undefined;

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
        {environmentUrl ? (
          <Environment files={environmentUrl} environmentIntensity={0.8} />
        ) : (
          <StudioReflectionRig />
        )}
      </Suspense>
      {children}
      <PostProcessingStack />
    </ThreeCanvas>
  );
};
