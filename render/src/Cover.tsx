import React from 'react';
import { AbsoluteFill, Freeze, Img, OffthreadVideo, staticFile } from 'remotion';
import type { Props } from './types';
import { trUpper } from './types';
import { HEAD } from './fonts';

const bare = (s: string) => trUpper(s).replace(/[^\p{L}\p{N}%]/gu, '');

/** First second of a Short (owner, 2027-01-02): its own 1080x1920 thumbnail - topic photo on top, huge Turkish headline below it.
 *  The headline stays clear of the Shorts buttons and of Instagram's 3:4 grid crop. */
export const Cover: React.FC<{ p: Props }> = ({ p }) => {
  const words = trUpper(p.thumbText).split(/\s+/).filter(Boolean);
  const hl = p.thumbHighlight.split(/\s+/).map(bare).filter(Boolean);
  const longest = Math.max(...words.map((w) => w.length));
  const size = Math.min(words.length > 3 ? 190 : 230, Math.floor(900 / (longest * 0.5)));       // Anton capitals are about 0.5 em wide
  const fill: React.CSSProperties = { position: 'absolute', left: 0, top: 0, width: '100%', height: 1080, objectFit: 'cover' };
  return (
    <AbsoluteFill style={{ background: p.style.bg, overflow: 'hidden' }}>
      {p.thumbImg ? (
        <Img src={staticFile(p.thumbImg)} style={{ ...fill, filter: 'saturate(1.15) contrast(1.06)' }} />
      ) : p.thumbClip ? (
        <Freeze frame={15}><OffthreadVideo src={staticFile(p.thumbClip)} muted style={fill} /></Freeze>
      ) : (
        <AbsoluteFill style={{ background: `radial-gradient(circle at 50% 35%, ${p.style.accent} 0%, ${p.style.bg} 75%)` }} />
      )}
      <AbsoluteFill style={{ background: `linear-gradient(180deg, ${p.style.bg}44 0%, #0000 15%, #0000 34%, ${p.style.bg}aa 46%, ${p.style.bg} 56%)` }} />
      <div style={{ position: 'absolute', left: 70, width: 940, bottom: 340, fontFamily: HEAD, fontSize: size, lineHeight: 1.16,
        textShadow: '0 10px 30px #000, 0 0 6px #000' }}>
        <div style={{ width: 180, height: 16, borderRadius: 8, background: p.style.accent, marginBottom: 24 }} />
        {words.map((w, i) => (
          <span key={i} style={{ color: hl.includes(bare(w)) ? p.style.accent2 : p.style.text }}>{w} </span>
        ))}
      </div>
      <div style={{ position: 'absolute', inset: 0, border: `14px solid ${p.style.accent}` }} />
    </AbsoluteFill>
  );
};
