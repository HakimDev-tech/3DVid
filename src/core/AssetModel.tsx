import React, { Suspense, useMemo } from 'react';
import { useGLTF } from '@react-three/drei';
import type { GroupProps } from '@react-three/fiber';
import type { Mesh } from 'three';

type AssetModelProps = GroupProps & { src: string };

const LoadedModel: React.FC<AssetModelProps> = ({ src, ...props }) => {
  const { scene } = useGLTF(src);
  // Each mounted instance needs its own Object3D hierarchy; geometries and
  // materials remain shared through the GLTF cache to avoid needless copies.
  const instance = useMemo(() => {
    const clone = scene.clone(true);
    clone.traverse((object) => {
      const mesh = object as Mesh;
      if (mesh.isMesh) {
        mesh.castShadow = true;
        mesh.receiveShadow = true;
      }
    });
    return clone;
  }, [scene]);

  return <primitive object={instance} {...props} />;
};

/** Load an optimized PBR glTF/GLB asset stored under public/. */
export const AssetModel: React.FC<AssetModelProps> = ({ src, ...props }) => (
  <Suspense fallback={null}>
    <LoadedModel src={src} {...props} />
  </Suspense>
);
