import React from 'react';

export type LightingPreset = 'studio-luxury' | 'museum-daylight' | 'cyber-dark' | 'desert-sun';

type Preset = {
  ambient: number;
  key: string;
  fill: string;
  rim: string;
  intensity: number;
};

const PRESETS: Record<LightingPreset, Preset> = {
  'studio-luxury': { ambient: 0.16, key: '#ffe0b2', fill: '#8ca8c8', rim: '#f3bd78', intensity: 2.2 },
  'museum-daylight': { ambient: 0.28, key: '#fff1d8', fill: '#c5d7e8', rim: '#ffffff', intensity: 1.8 },
  'cyber-dark': { ambient: 0.08, key: '#00d9ee', fill: '#173c76', rim: '#ff9d35', intensity: 1.7 },
  'desert-sun': { ambient: 0.22, key: '#ffd08a', fill: '#d8a66d', rim: '#fff0c4', intensity: 2.0 },
};

export const StudioLighting: React.FC<{ preset: LightingPreset }> = ({ preset }) => {
  const p = PRESETS[preset];
  return (
    <>
      <ambientLight intensity={p.ambient} />
      <spotLight
        position={[4, 7, 5]}
        color={p.key}
        intensity={p.intensity * 7}
        angle={0.42}
        penumbra={0.85}
        distance={30}
        decay={2}
        castShadow
        shadow-mapSize-width={2048}
        shadow-mapSize-height={2048}
        shadow-bias={-0.00015}
        shadow-normalBias={0.02}
      />
      <pointLight position={[-5, 1, 3]} color={p.fill} intensity={p.intensity * 2} distance={18} decay={2} />
      <pointLight position={[1, 4, -5]} color={p.rim} intensity={p.intensity * 3} distance={20} decay={2} />
    </>
  );
};
