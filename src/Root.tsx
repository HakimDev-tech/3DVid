import React from 'react';
import { Composition, Folder } from 'remotion';
import { ChronosZero } from './series/01-PubProduit/episodes/Ep01_ChronosZero';
import { HarmoniePendules } from './series/02-PhysiqueASMR/episodes/Ep01_HarmoniePendules';
import { AnatomieChiffrement } from './series/03-TechCyber/episodes/Ep01_AnatomieChiffrement';
import { SolsticePierre } from './series/04-NatureArchi/episodes/Ep01_SolsticePierre';

const fps = 60;
const durationInFrames = 900;

export const RemotionRoot: React.FC = () => (
  <>
    <Folder name="01-PubProduit">
      <Composition id="Ep01ChronosZeroLandscape" component={ChronosZero} durationInFrames={durationInFrames} fps={fps} width={1920} height={1080} />
      <Composition id="Ep01ChronosZeroPortrait" component={ChronosZero} durationInFrames={durationInFrames} fps={fps} width={1080} height={1920} />
    </Folder>
    <Folder name="02-PhysiqueASMR">
      <Composition id="Ep01HarmoniePendulesLandscape" component={HarmoniePendules} durationInFrames={durationInFrames} fps={fps} width={1920} height={1080} />
      <Composition id="Ep01HarmoniePendulesPortrait" component={HarmoniePendules} durationInFrames={durationInFrames} fps={fps} width={1080} height={1920} />
    </Folder>
    <Folder name="03-TechCyber">
      <Composition id="Ep01AnatomieChiffrementLandscape" component={AnatomieChiffrement} durationInFrames={durationInFrames} fps={fps} width={1920} height={1080} />
      <Composition id="Ep01AnatomieChiffrementPortrait" component={AnatomieChiffrement} durationInFrames={durationInFrames} fps={fps} width={1080} height={1920} />
    </Folder>
    <Folder name="04-NatureArchi">
      <Composition id="Ep01SolsticePierreLandscape" component={SolsticePierre} durationInFrames={durationInFrames} fps={fps} width={1920} height={1080} />
      <Composition id="Ep01SolsticePierrePortrait" component={SolsticePierre} durationInFrames={durationInFrames} fps={fps} width={1080} height={1920} />
    </Folder>
  </>
);
