import React, { Suspense } from 'react';
import { useGLTF } from '@react-three/drei';
import type { GroupProps } from '@react-three/fiber';

type AssetModelProps = GroupProps & { src: string };

const LoadedModel: React.FC<AssetModelProps> = ({ src, ...props }) => {
  const { scene } = useGLTF(src);
  return <primitive object={scene} {...props} />;
};

/** Load a PBR glTF/GLB asset stored under public/. */
export const AssetModel: React.FC<AssetModelProps> = ({ src, ...props }) => (
  <Suspense fallback={null}>
    <LoadedModel src={src} {...props} />
  </Suspense>
);
