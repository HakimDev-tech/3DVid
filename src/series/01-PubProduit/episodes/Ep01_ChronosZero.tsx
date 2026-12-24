import React from 'react';
import { useCurrentFrame, interpolate } from 'remotion';
import { MeshPhysicalMaterial } from 'three';
import { StudioCanvas } from '../../../core/StudioCanvas';
import { NarrationAudio } from '../../../core/NarrationAudio';

const gold = new MeshPhysicalMaterial({
  color: '#b98248',
  metalness: 0.92,
  roughness: 0.27,
  clearcoat: 0.8,
  clearcoatRoughness: 0.22,
});
const steel = new MeshPhysicalMaterial({
  color: '#9da7b2',
  metalness: 0.95,
  roughness: 0.24,
  clearcoat: 0.65,
  clearcoatRoughness: 0.2,
});
const darkSteel = new MeshPhysicalMaterial({ color: '#30343a', metalness: 0.88, roughness: 0.32 });

const WatchMechanism: React.FC<{ frame: number }> = ({ frame }) => {
  const reveal = interpolate(frame, [240, 540], [0, 1], { extrapolateLeft: 'clamp', extrapolateRight: 'clamp' });
  const settle = interpolate(frame, [540, 750], [1, 0], { extrapolateLeft: 'clamp', extrapolateRight: 'clamp' });
  const separation = reveal * settle;
  return (
    <group rotation={[0.25, frame / 900 * 0.35, -0.12]}>
      <mesh material={darkSteel} castShadow receiveShadow>
        <cylinderGeometry args={[2.15, 2.15, 0.22, 96]} />
      </mesh>
      <mesh position={[0, 0.17 + separation * 1.2, 0]} material={gold} castShadow>
        <torusGeometry args={[1.8, 0.12, 16, 96]} />
      </mesh>
      {Array.from({ length: 12 }, (_, i) => {
        const a = (i / 12) * Math.PI * 2;
        return (
          <group key={i} position={[Math.cos(a) * 1.12, separation * (i % 2 ? 0.8 : -0.8), Math.sin(a) * 1.12]} rotation={[0, -a, 0]}>
            <mesh material={gold} castShadow receiveShadow>
              <cylinderGeometry args={[0.34, 0.34, 0.09, 32]} />
            </mesh>
            <mesh position={[0, 0.07, 0]} material={steel} castShadow>
              <torusGeometry args={[0.25, 0.035, 8, 32]} />
            </mesh>
          </group>
        );
      })}
      <mesh position={[0, 0.35 + separation * 0.45, 0]} material={steel} castShadow>
        <torusGeometry args={[0.72, 0.045, 12, 64]} />
      </mesh>
      <mesh position={[0, 0.48 + separation * 0.2, 0]} material={gold} castShadow>
        <sphereGeometry args={[0.24, 32, 24]} />
      </mesh>
    </group>
  );
};

export const ChronosZero: React.FC = () => {
  const frame = useCurrentFrame();
  return (
    <>
      <StudioCanvas>
        <ambientLight intensity={0.22} />
        <spotLight position={[4, 7, 5]} intensity={125} angle={0.35} penumbra={0.82} castShadow shadow-mapSize-width={2048} shadow-mapSize-height={2048} />
        <pointLight position={[-4, 1, -3]} intensity={24} color="#8fc7ff" distance={16} decay={2} />
        <pointLight position={[2, 3, -5]} intensity={32} color="#ffd4a0" distance={18} decay={2} />
        <WatchMechanism frame={frame} />
        <mesh position={[0, -2.5, 0]} rotation={[-Math.PI / 2, 0, 0]} receiveShadow>
          <cylinderGeometry args={[3.4, 3.6, 0.35, 96]} />
          <meshPhysicalMaterial color="#111216" metalness={0.35} roughness={0.42} />
        </mesh>
      </StudioCanvas>
      <NarrationAudio src="audio/generated/chronos-zero.wav" enabled />
    </>
  );
};
