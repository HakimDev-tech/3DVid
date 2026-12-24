import React from 'react';
import { useCurrentFrame } from 'remotion';
import { StudioCanvas } from '../../../core/StudioCanvas';
import { CinematicCamera } from '../../../core/CinematicCamera';
import { StudioLighting } from '../../../core/StudioLighting';
import { NarrationAudio } from '../../../core/NarrationAudio';
import { HudOverlay } from '../../../core/HudOverlay';
import { AssetModel } from '../../../core/AssetModel';

const PendulumArray: React.FC<{ frame: number }> = ({ frame }) => <group>
  {Array.from({ length: 24 }, (_, i) => {
    const length = 1.2 + i * 0.025;
    const phase = (frame / 60) * (1.1 + i * 0.035);
    const angle = Math.sin(phase) * 0.62;
    return <group key={i} position={[(i - 11.5) * 0.32, 2.1, 0]} rotation={[0, 0, angle]}>
      <mesh position={[0, -length / 2, 0]}><cylinderGeometry args={[0.025, 0.025, length, 16]} /><meshStandardMaterial color="#b88750" metalness={0.88} roughness={0.34} /></mesh>
      <mesh position={[0, -length, 0]}><sphereGeometry args={[0.14, 32, 24]} /><meshPhysicalMaterial color="#d5e5ed" metalness={0.05} roughness={0.16} transmission={0.35} thickness={0.6} /></mesh>
      <mesh position={[0, -length, 0]}><sphereGeometry args={[0.065, 24, 16]} /><meshPhysicalMaterial color="#c8954d" metalness={0.9} roughness={0.3} /></mesh>
    </group>;
  })}
</group>;

export const HarmoniePendules: React.FC = () => {
  const frame = useCurrentFrame();
  return <>
    <StudioCanvas environmentFile="/environments/studio_small_03.hdr"><color attach="background" args={['#101216']} /><CinematicCamera frame={frame} from={[0, 0.35, 11]} to={[0, 0.2, 9.2]} target={[0, 0.4, 0]} /><StudioLighting preset="museum-daylight" /><AssetModel src="/models/pendulum_precision_rack.glb" /><PendulumArray frame={frame} /><mesh position={[0, -0.35, -0.5]} rotation={[-Math.PI / 2, 0, 0]}><planeGeometry args={[10, 5]} /><meshStandardMaterial color="#27231e" roughness={0.62} /></mesh></StudioCanvas>
    <HudOverlay title="PENDULUM HARMONY" subtitle="THE RHYTHM OF CHAOS" />
    <NarrationAudio src="audio/generated/harmonie-pendules.wav" enabled />
  </>;
};