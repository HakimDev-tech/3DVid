import React from 'react';
import { Audio, staticFile } from 'remotion';

export type NarrationAudioProps = {
  /** Path relative to public/, e.g. audio/generated/chronos-zero.wav */
  src: string;
  /** Keep false until the local Pocket TTS asset has been generated. */
  enabled?: boolean;
  volume?: number;
  startFrom?: number;
  endAt?: number;
};

/**
 * Optional narration layer. Generated WAVs are local build assets and are
 * intentionally not required for the visual-only preview.
 */
export const NarrationAudio: React.FC<NarrationAudioProps> = ({
  src,
  enabled = false,
  volume = 1,
  startFrom,
  endAt,
}) => {
  if (!enabled) return null;

  return (
    <Audio
      src={staticFile(src)}
      volume={volume}
      startFrom={startFrom}
      endAt={endAt}
    />
  );
};
