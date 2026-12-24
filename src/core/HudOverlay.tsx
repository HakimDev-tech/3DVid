import React from 'react';
import { AbsoluteFill, useCurrentFrame, interpolate } from 'remotion';

export const HudOverlay: React.FC<{ title: string; subtitle: string }> = ({ title, subtitle }) => {
  const frame = useCurrentFrame();
  const opacity = interpolate(frame, [24, 60, 780, 870], [0, 1, 1, 0], { extrapolateLeft: 'clamp', extrapolateRight: 'clamp' });
  return <AbsoluteFill style={{ justifyContent: 'flex-end', padding: 72, opacity, color: '#f2eee7', fontFamily: 'Arial, sans-serif', pointerEvents: 'none' }}>
    <div style={{ fontSize: 16, letterSpacing: 5, opacity: 0.65 }}>3DVID / PROCEDURAL STUDIES</div>
    <div style={{ fontSize: 46, fontWeight: 300, letterSpacing: 2, marginTop: 12 }}>{title}</div>
    <div style={{ fontSize: 15, letterSpacing: 3, opacity: 0.65, marginTop: 8 }}>{subtitle}</div>
  </AbsoluteFill>;
};
