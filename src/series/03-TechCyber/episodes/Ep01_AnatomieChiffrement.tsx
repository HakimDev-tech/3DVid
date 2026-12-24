import React from 'react';
import { useCurrentFrame } from 'remotion';
import { Instances, Instance } from '@react-three/drei';
import { StudioCanvas } from '../../../core/StudioCanvas';
import { CinematicCamera } from '../../../core/CinematicCamera';
import { StudioLighting } from '../../../core/StudioLighting';
import { NarrationAudio } from '../../../core/NarrationAudio';
import { HudOverlay } from '../../../core/HudOverlay';
import { AssetModel } from '../../../core/AssetModel';

export const AnatomieChiffrement: React.FC = () => {
  const frame = useCurrentFrame();
  return <>
    <StudioCanvas environmentFile="/environments/studio_small_03.hdr">
      <CinematicCamera frame={frame} from={[0.25, 0.1, 8.8]} to={[-0.15, 0.1, 6.9]} target={[0, 0, 0]} />
      <color attach="background" args={['#03080d']} />
      <fog attach="fog" args={['#03080d', 7, 18]} />
      <StudioLighting preset="cyber-dark" />
      <AssetModel src="/models/encryption_quantum_engine.glb" scale={0.68} rotation={[0.2, frame * 0.003, 0.1]} />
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