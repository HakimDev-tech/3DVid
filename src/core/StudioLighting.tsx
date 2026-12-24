import React from 'react';

export type LightingPreset = 'studio-luxury' | 'museum-daylight' | 'cyber-dark' | 'desert-sun';

const PRESETS: Record<LightingPreset, { ambient: number; key: string; fill: string; rim: string; intensity: number }> = {
  'studio-luxury': { ambient: 0.22, key: '#ffe0b2', fill: '#8ca8c8', rim: '#f3bd78', intensity: 4.2 },
  'museum-daylight': { ambient: 0.8, key: '#fff1d8', fill: '#c5d7e8', rim: '#ffffff', intensity: 2.4 },
  'cyber-dark': { ambient: 0.12, key: '#00d9ee', fill: '#173c76', rim: '#ff9d35', intensity: 3.5 },
  'desert-sun': { ambient: 0.55, key: '#ffd08a', fill: '#d8a66d', rim: '#fff0c4', intensity: 3.1 },
};

export const StudioLighting: React.FC<{ preset: LightingPreset }> = ({ preset }) => {
  const p = PRESETS[preset];
  return <>
    <ambientLight intensity={p.ambient} />
    <spotLight position={[4, 7, 5]} color={p.key} intensity={p.intensity * 22} angle={0.42} penumbra={0.8} castShadow />
    <pointLight position={[-5, 1, 3]} color={p.fill} intensity={p.intensity * 8} />
    <pointLight position={[1, 4, -5]} color={p.rim} intensity={p.intensity * 12} />
  </>;
};
