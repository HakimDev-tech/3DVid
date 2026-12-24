import React from 'react';
import { useCurrentFrame } from 'remotion';
import { Instances, Instance } from '@react-three/drei';
import { StudioCanvas } from '../../../core/StudioCanvas';
import { CinematicCamera } from '../../../core/CinematicCamera';
import { StudioLighting } from '../../../core/StudioLighting';
import { NarrationAudio } from '../../../core/NarrationAudio';
import { HudOverlay } from '../../../core/HudOverlay';

const CipherCore: React.FC<{ frame: number }> = ({ frame }) => <group rotation={[0.2, frame * 0.003, 0.1]}>
  {Array.from({ length: 10 }, (_, i) => <mesh key={i} rotation={[0, (i / 10) * Math.PI, 0]} position={[0, 0, 0]}>
    <torusGeometry args={[0.72 + i * 0.105, 0.018, 8, 96]} />
    <meshPhysicalMaterial color={i % 2 ? '#00d9ee' : '#e5a34b'} metalness={0.65} roughness={0.18} emissive={i % 2 ? '#003b45' : '#422309'} emissiveIntensity={1.4} />
  </mesh>)}
  <mesh><icosahedronGeometry args={[0.55, 3]} /><meshPhysicalMaterial color="#55d9ed" metalness={0.65} roughness={0.12} transmission={0.15} thickness={1} emissive="#00566a" emissiveIntensity={0.8} /></mesh>
</group>;

export const AnatomieChiffrement: React.FC = () => {
  const frame = useCurrentFrame();
  return <>
    <StudioCanvas>
      <CinematicCamera frame={frame} from={[0.25, 0.1, 8.8]} to={[-0.15, 0.1, 6.9]} target={[0, 0, 0]} />
      <color attach="background" args={['#03080d']} />
      <fog attach="fog" args={['#03080d', 7, 18]} />
      <StudioLighting preset="cyber-dark" />
      <CipherCore frame={frame} />
      <Instances limit={18} range={18}>
        <sphereGeometry args={[0.045, 12, 12]} />
        <meshBasicMaterial color="#20d8e8" />
        {Array.from({ length: 18 }, (_, i) => (
          <Instance
            key={i}
            position={[Math.sin(i * 12.3) * 3.5, Math.cos(i * 8.1) * 2.5, -2 - (i % 4)]}
            scale={0.7 + (i % 3) * 0.25}
          />
        ))}
      </Instances>

    </StudioCanvas>
    <HudOverlay title="THE ANATOMY OF ENCRYPTION" subtitle="LAYERS OF THE INVISIBLE" />
    <NarrationAudio src="audio/generated/anatomie-chiffrement.wav" enabled />
  </>;
};