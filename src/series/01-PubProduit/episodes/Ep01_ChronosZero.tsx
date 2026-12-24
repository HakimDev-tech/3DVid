import React from 'react';
import { useCurrentFrame } from 'remotion';
import { StudioCanvas } from '../../../core/StudioCanvas';
import { CinematicCamera } from '../../../core/CinematicCamera';
import { AssetModel } from '../../../core/AssetModel';
import { StudioLighting } from '../../../core/StudioLighting';
import { NarrationAudio } from '../../../core/NarrationAudio';
import { HudOverlay } from '../../../core/HudOverlay';

export const ChronosZero: React.FC = () => {
  const frame = useCurrentFrame();
  return (
    <>
      <StudioCanvas environmentFile="/environments/studio_small_03.hdr">
        <CinematicCamera frame={frame} from={[0.35, 0.3, 9]} to={[0.05, 0.15, 7.4]} target={[0, 0, 0]} />
        <StudioLighting preset="studio-luxury" />
        <AssetModel
          src="/models/pocket-watch/pocket_watch.gltf"
          position={[0, 0, 0]}
          rotation={[0, 0, 0]}
          scale={22}
        />
        <mesh position={[0, -2.5, 0]} rotation={[-Math.PI / 2, 0, 0]} receiveShadow>
          <cylinderGeometry args={[3.4, 3.6, 0.35, 96]} />
          <meshPhysicalMaterial color="#111216" metalness={0.35} roughness={0.42} />
        </mesh>
      </StudioCanvas>
      <HudOverlay title="CHRONOS ZERO" subtitle="PRECISION IN MOTION" />
      <NarrationAudio src="audio/generated/chronos-zero.wav" enabled />
    </>
  );
};
