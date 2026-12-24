import React, { Suspense, useMemo } from 'react';
import { staticFile } from 'remotion';
import { useGLTF } from '@react-three/drei';
import type { ThreeElements } from '@react-three/fiber';
import { Mesh, type Object3D } from 'three';

type AssetModelProps = ThreeElements['group'] & { src: string };

const LoadedModel: React.FC<AssetModelProps> = ({ src, ...props }) => {
  // Remotion serves files from public/ through staticFile(). Accept both
  // "models/file.glb" and legacy "/models/file.glb" input paths.
  const assetUrl = staticFile(src.replace(/^\/+/, ''));
  const { scene } = useGLTF(assetUrl);

  // Each mounted instance needs its own Object3D hierarchy; geometries and
  // materials remain shared through the GLTF cache to avoid needless copies.
  const instance = useMemo(() => {
    const clone = scene.clone(true);
    clone.traverse((object: Object3D) => {
      if (object instanceof Mesh) {
        object.castShadow = true;
        object.receiveShadow = true;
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
