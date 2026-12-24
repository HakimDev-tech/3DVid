import React from 'react';
import { useCurrentFrame } from 'remotion';
import { StudioCanvas } from '../../../core/StudioCanvas';
import { CinematicCamera } from '../../../core/CinematicCamera';
import { StudioLighting } from '../../../core/StudioLighting';
import { NarrationAudio } from '../../../core/NarrationAudio';
import { HudOverlay } from '../../../core/HudOverlay';
import { PBR_PRESETS } from '../../../materials/pbrPresets';

const Observatory: React.FC<{ frame: number }> = ({ frame }) => <group rotation={[0, frame * 0.0007, 0]}>
  <mesh position={[0, -1.35, 0]}><cylinderGeometry args={[3.4, 3.8, 0.5, 96]} /><meshPhysicalMaterial {...PBR_PRESETS.warmLimestone} /></mesh>
  <mesh position={[0, -0.95, 0]}><cylinderGeometry args={[2.8, 2.8, 0.18, 96]} /><meshPhysicalMaterial {...PBR_PRESETS.paleLimestone} /></mesh>
  {Array.from({ length: 16 }, (_, i) => {
    const a = (i / 16) * Math.PI * 2;
    return <group key={i} position={[Math.cos(a) * 2.45, -0.1, Math.sin(a) * 2.45]}>
      <mesh position={[0, 0.7, 0]}><boxGeometry args={[0.22, 1.6, 0.22]} /><meshPhysicalMaterial {...PBR_PRESETS.warmLimestone} /></mesh>
      <mesh position={[0, 1.55, 0]}><boxGeometry args={[0.38, 0.16, 0.38]} /><meshStandardMaterial color="#c49d5d" metalness={0.72} roughness={0.32} /></mesh>
    </group>;
  })}
  <mesh position={[0, 0.25, 0]} rotation={[Math.PI / 2, 0, 0]}><torusGeometry args={[1.05, 0.075, 12, 96]} /><meshPhysicalMaterial color="#c79a50" metalness={0.9} roughness={0.24} /></mesh>
  <mesh position={[0, 0.25, 0]}><sphereGeometry args={[0.25, 32, 24]} /><meshPhysicalMaterial color="#d7e9ed" roughness={0.08} transmission={0.55} thickness={0.8} /></mesh>
</group>;

export const SolsticePierre: React.FC = () => {
  const frame = useCurrentFrame();
  return <>
    <StudioCanvas><CinematicCamera frame={frame} from={[7.5, 3.5, 9]} to={[6.3, 2.8, 7.8]} target={[0, 0, 0]} /><color attach="background" args={['#c5a477']} /><fog attach="fog" args={['#c5a477', 8, 22]} /><StudioLighting preset="desert-sun" /><Observatory frame={frame} /><mesh position={[0, -1.72, 0]} rotation={[-Math.PI / 2, 0, 0]}><planeGeometry args={[200, 200]} /><meshStandardMaterial color="#8e7655" roughness={0.9} /></mesh></StudioCanvas>
    <HudOverlay title="STONE SOLSTICE" subtitle="LIGHT AS A MATERIAL" />
    <NarrationAudio src="audio/generated/solstice-pierre.wav" enabled />
  </>;
};