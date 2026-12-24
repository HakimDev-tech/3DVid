import React from 'react';
import { useCurrentFrame } from 'remotion';
import { StudioCanvas } from '../../../core/StudioCanvas';
import { CinematicCamera } from '../../../core/CinematicCamera';
import { StudioLighting } from '../../../core/StudioLighting';
import { NarrationAudio } from '../../../core/NarrationAudio';
import { HudOverlay } from '../../../core/HudOverlay';
import { AssetModel } from '../../../core/AssetModel';

export const SolsticePierre: React.FC = () => {
  const frame = useCurrentFrame();
  return <>
    <StudioCanvas environmentFile="/environments/studio_small_03.hdr"><CinematicCamera frame={frame} from={[7.5, 3.5, 9]} to={[6.3, 2.8, 7.8]} target={[0, 0, 0]} /><color attach="background" args={['#c5a477']} /><fog attach="fog" args={['#c5a477', 8, 22]} /><StudioLighting preset="desert-sun" /><AssetModel src="/models/stone_solstice_observatory.glb" scale={0.82} position={[0, -0.31, 0]} rotation={[0, frame * 0.0007, 0]} /><mesh position={[0, -1.72, 0]} rotation={[-Math.PI / 2, 0, 0]}><planeGeometry args={[200, 200]} /><meshStandardMaterial color="#8e7655" roughness={0.9} /></mesh></StudioCanvas>
    <HudOverlay title="STONE SOLSTICE" subtitle="LIGHT AS A MATERIAL" />
    <NarrationAudio src="audio/generated/solstice-pierre.wav" enabled />
  </>;
};