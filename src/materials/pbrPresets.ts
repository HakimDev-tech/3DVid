import type { MeshPhysicalMaterialParameters } from 'three';

export const PBR_PRESETS = {
  polishedGold: {
    color: '#b98248',
    metalness: 0.92,
    roughness: 0.27,
    clearcoat: 0.8,
    clearcoatRoughness: 0.22,
    envMapIntensity: 1.25,
  },
  brushedSteel: {
    color: '#9da7b2',
    metalness: 0.95,
    roughness: 0.32,
    clearcoat: 0.55,
    clearcoatRoughness: 0.28,
    envMapIntensity: 1.1,
  },
  darkAnodizedAluminium: {
    color: '#30343a',
    metalness: 0.86,
    roughness: 0.36,
    clearcoat: 0.35,
    clearcoatRoughness: 0.3,
    envMapIntensity: 0.9,
  },
  warmLimestone: {
    color: '#a58a63',
    metalness: 0,
    roughness: 0.84,
    clearcoat: 0,
    envMapIntensity: 0.65,
  },
  paleLimestone: {
    color: '#c1a77b',
    metalness: 0,
    roughness: 0.72,
    clearcoat: 0,
    envMapIntensity: 0.7,
  },
  smokedGlass: {
    color: '#d5e5ed',
    metalness: 0.05,
    roughness: 0.16,
    transmission: 0.35,
    thickness: 0.6,
    ior: 1.45,
    envMapIntensity: 1,
  },
} satisfies Record<string, MeshPhysicalMaterialParameters>;

export type PbrPresetName = keyof typeof PBR_PRESETS;
