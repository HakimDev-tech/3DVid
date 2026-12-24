import React from 'react';
import { useCurrentFrame, interpolate } from 'remotion';
import { MeshPhysicalMaterial } from 'three';
import { StudioCanvas } from '../../../core/StudioCanvas';
import { NarrationAudio } from '../../../core/NarrationAudio';

const gold = new MeshPhysicalMaterial({ color: '#b98248', metalness: 0.92, roughness: 0.24, clearcoat: 1 });
const steel = new MeshPhysicalMaterial({ color: '#9da7b2', metalness: 0.95, roughness: 0.2, clearcoat: 0.8 });

const WatchMechanism: React.FC<{ frame: number }> = ({ frame }) => {
  const reveal = interpolate(frame, [240, 540], [0, 1], { extrapolateLeft: 'clamp', extrapolateRight: 'clamp' });
  const settle = interpolate(frame, [540, 750], [1, 0], { extrapolateLeft: 'clamp', extrapolateRight: 'clamp' });
  const separation = reveal * settle;
  return (
    <group rotation={[0.25, frame / 900 * 0.35, -0.12]}>
      <mesh material={steel}><cylinderGeometry args={[2.15, 2.15, 0.22, 96]} /><meshStandardMaterial color="#30343a" metalness={0.9} roughness={0.28} /></mesh>
      <mesh position={[0, 0.17 + separation * 1.2, 0]} material={gold}><torusGeometry args={[1.8, 0.12, 16, 96]} /></mesh>
      {Array.from({ length: 12 }, (_, i) => {
        const a = (i / 12) * Math.PI * 2;
        return <group key={i} position={[Math.cos(a) * 1.12, separation * (i % 2 ? 0.8 : -0.8), Math.sin(a) * 1.12]} rotation={[0, -a, 0]}>
          <mesh material={gold}><cylinderGeometry args={[0.34, 0.34, 0.09, 32]} /></mesh>
          <mesh position={[0, 0.07, 0]} material={steel}><torusGeometry args={[0.25, 0.035, 8, 32]} /></mesh>
        </group>;
      })}
      <mesh position={[0, 0.35 + separation * 0.45, 0]} material={steel}><torusGeometry args={[0.72, 0.045, 12, 64]} /></mesh>
      <mesh position={[0, 0.48 + separation * 0.2, 0]} material={gold}><sphereGeometry args={[0.24, 32, 24]} /></mesh>
    </group>
  );
};

export const ChronosZero: React.FC = () => {
  const frame = useCurrentFrame();
  return <>
    <StudioCanvas><ambientLight intensity={0.35} /><spotLight position={[4, 7, 5]} intensity={180} angle={0.35} penumbra={0.7} castShadow /><pointLight position={[-4, 1, -3]} intensity={35} color="#8fc7ff" /><WatchMechanism frame={frame} /><mesh position={[0, -2.5, 0]} rotation={[-Math.PI / 2, 0, 0]}><cylinderGeometry args={[3.4, 3.6, 0.35, 96]} /><meshPhysicalMaterial color="#111216" metalness={0.35} roughness={0.3} /></mesh></StudioCanvas>
    <NarrationAudio src="audio/generated/chronos-zero.wav" enabled />
  </>;
};