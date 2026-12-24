import { interpolate, Easing, random } from 'remotion';

export const clamp01 = (value: number): number => Math.min(1, Math.max(0, value));

export const smoothProgress = (frame: number, start: number, end: number): number =>
  interpolate(frame, [start, end], [0, 1], {
    extrapolateLeft: 'clamp',
    extrapolateRight: 'clamp',
    easing: Easing.bezier(0.22, 1, 0.36, 1),
  });

export const seeded = (seed: string): number => random(seed);

export const TAU = Math.PI * 2;
