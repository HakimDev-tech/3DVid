import React, { useLayoutEffect } from 'react';
import { useThree } from '@react-three/fiber';
import { MathUtils } from 'three';

type Vec3 = [number, number, number];

type CinematicCameraProps = {
  frame: number;
  from: Vec3;
  to: Vec3;
  target?: Vec3;
  durationInFrames?: number;
};

/**
 * Frame-driven camera dolly. It deliberately avoids wall-clock time and
 * requestAnimationFrame so the same Remotion frame always yields the same pose.
 */
export const CinematicCamera: React.FC<CinematicCameraProps> = ({
  frame,
  from,
  to,
  target = [0, 0, 0],
  durationInFrames = 900,
}) => {
  const camera = useThree((state) => state.camera);

  useLayoutEffect(() => {
    const raw = MathUtils.clamp(frame / durationInFrames, 0, 1);
    const eased = raw * raw * (3 - 2 * raw);
    camera.position.set(
      MathUtils.lerp(from[0], to[0], eased),
      MathUtils.lerp(from[1], to[1], eased),
      MathUtils.lerp(from[2], to[2], eased),
    );
    camera.lookAt(target[0], target[1], target[2]);
    camera.updateProjectionMatrix();
  }, [camera, frame, from, to, target, durationInFrames]);

  return null;
};
