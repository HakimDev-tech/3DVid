import React from 'react';
import { AbsoluteFill, useCurrentFrame, useVideoConfig, interpolate } from 'remotion';

export const HudOverlay: React.FC<{ title: string; subtitle: string }> = ({ title, subtitle }) => {
  const frame = useCurrentFrame();
  const { width, height } = useVideoConfig();
  const opacity = interpolate(frame, [24, 60, 780, 870], [0, 1, 1, 0], {
    extrapolateLeft: 'clamp',
    extrapolateRight: 'clamp',
  });
  const lift = interpolate(frame, [24, 72], [22, 0], {
    extrapolateLeft: 'clamp',
    extrapolateRight: 'clamp',
  });
  const scale = Math.min(width, height) / 1080;
  const horizontalPadding = Math.round(Math.min(width * 0.075, 112 * scale));
  const titleSize = Math.round(Math.min(54 * scale, width * 0.052));
  const eyebrowSize = Math.round(13 * scale);
  const subtitleSize = Math.round(14 * scale);

  return (
    <AbsoluteFill
      style={{
        justifyContent: 'flex-end',
        padding: horizontalPadding,
        paddingBottom: Math.round(height * 0.075),
        opacity,
        color: '#f2eee7',
        fontFamily: 'Arial, sans-serif',
        pointerEvents: 'none',
        background: 'linear-gradient(180deg, transparent 48%, rgba(0,0,0,0.12) 68%, rgba(0,0,0,0.64) 100%)',
      }}
    >
      <div
        style={{
          fontSize: eyebrowSize,
          letterSpacing: 4 * scale,
          opacity: 0.72,
          color: '#d9b783',
          transform: `translateY(${lift}px)`,
        }}
      >
        3DVID / PROCEDURAL STUDIES
      </div>
      <div
        style={{
          maxWidth: '100%',
          fontSize: titleSize,
          lineHeight: 1.08,
          fontWeight: 300,
          letterSpacing: 1.2 * scale,
          marginTop: 12 * scale,
          textShadow: '0 2px 24px rgba(0,0,0,0.45)',
          transform: `translateY(${lift}px)`,
        }}
      >
        {title}
      </div>
      <div
        style={{
          fontSize: subtitleSize,
          letterSpacing: 2.8 * scale,
          opacity: 0.78,
          marginTop: 10 * scale,
          transform: `translateY(${lift}px)`,
        }}
      >
        {subtitle}
      </div>
    </AbsoluteFill>
  );
};
