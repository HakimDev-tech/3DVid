import React from 'react';
import { useCurrentFrame, interpolate } from 'remotion';
import { MeshPhysicalMaterial } from 'three';
import { PBR_PRESETS } from '../../../materials/pbrPresets';
import { StudioCanvas } from '../../../core/StudioCanvas';
import { CinematicCamera } from '../../../core/CinematicCamera';
import { AssetModel } from '../../../core/AssetModel';
import { StudioLighting } from '../../../core/StudioLighting';
import { NarrationAudio } from '../../../core/NarrationAudio';
import { HudOverlay } from '../../../core/HudOverlay';

const gold = new MeshPhysicalMaterial(PBR_PRESETS.polishedGold);
const steel = new MeshPhysicalMaterial(PBR_PRESETS.brushedSteel);
const darkSteel = new MeshPhysicalMaterial(PBR_PRESETS.darkAnodizedAluminium);

const WatchMechanism: React.FC<{ frame: number }> = ({ frame }) => {
  const reveal = interpolate(frame, [240, 540], [0, 1], { extrapolateLeft: 'clamp', extrapolateRight: 'clamp' });
  const settle = interpolate(frame, [540, 750], [1, 0], { extrapolateLeft: 'clamp', extrapolateRight: 'clamp' });
  const separation = reveal * settle;
  return (
    <group rotation={[0.25, frame / 900 * 0.35, -0.12]}>
      <mesh material={darkSteel} castShadow receiveShadow>
        <cylinderGeometry args={[2.15, 2.15, 0.22, 96]} />
      </mesh>
      <mesh position={[0, 0.17 + separation * 1.2, 0]} material={gold} castShadow>
        <torusGeometry args={[1.8, 0.12, 16, 96]} />
      </mesh>
      {Array.from({ length: 12 }, (_, i) => {
        const a = (i / 12) * Math.PI * 2;
        return (
          <group key={i} position={[Math.cos(a) * 1.12, separation * (i % 2 ? 0.8 : -0.8), Math.sin(a) * 1.12]} rotation={[0, -a, 0]}>
            <mesh material={gold} castShadow receiveShadow>
              <cylinderGeometry args={[0.34, 0.34, 0.09, 32]} />
            </mesh>
            <mesh position={[0, 0.07, 0]} material={steel} castShadow>
              <torusGeometry args={[0.25, 0.035, 8, 32]} />
            </mesh>
          </group>
        );
      })}
      <mesh position={[0, 0.35 + separation * 0.45, 0]} material={steel} castShadow>
        <torusGeometry args={[0.72, 0.045, 12, 64]} />
      </mesh>
      <mesh position={[0, 0.48 + separation * 0.2, 0]} material={gold} castShadow>
        <sphereGeometry args={[0.24, 32, 24]} />
      </mesh>
    </group>
  );
};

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
