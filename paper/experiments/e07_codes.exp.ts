// E7: what a mistyped progress code does. Every valid code (2 players x 512 level sets) is damaged
// in every way of six kinds, and each damaged string is decoded under three designs: the shipped
// ISO 7064 MOD 37,36 check character, a weighted-sum check, and no check character at all.
// The same is done from the 20 codes that ordered play can produce, under three designs.
// Also: the merge laws, checked over every pair of level sets.
import { writeFileSync } from 'node:fs';
import { expect, it } from 'vitest';
import { LEVELS, PLAYERS, getProgress, mergeProgress, reset, useStore } from '../../src/core/quest';
import { decodeProgress, encodeProgress } from '../../src/core/sync';

const D = '0123456789ABCDEFGHIJKLMNOPQRSTUVWXYZ';
const LETTER = { jingyi: 'J', yifan: 'Y' } as const;
const N = LEVELS.length, STATES = 1 << N;
const iso = (body: string) => { let c = 36; for (const ch of body) c = (((c + D.indexOf(ch)) % 36 || 36) * 2) % 37; return D[(37 - c) % 36]; };
const wsum = (body: string) => D[[...body].reduce((s, ch, i) => s + (i + 1) * D.indexOf(ch), 0) % 36];
type Scheme = { name: string; check: ((b: string) => string) | null };
const SCHEMES: Scheme[] = [{ name: 'iso7064', check: iso }, { name: 'weighted-sum', check: wsum }, { name: 'none', check: null }];

const body = (p: number, mask: number) => (p ? 'Y' : 'J') + mask.toString(36).toUpperCase();
const enc = (s: Scheme, p: number, mask: number) => body(p, mask) + (s.check ? s.check(body(p, mask)) : '');
/** The site's decoder with the check function swapped; null when refused, else player*512+mask. */
function dec(s: Scheme, code: string): number | null {
  if (code.length < (s.check ? 3 : 2)) return null;
  const b = s.check ? code.slice(0, -1) : code;
  if (s.check && s.check(b) !== code.slice(-1)) return null;
  const p = b[0] === 'J' ? 0 : b[0] === 'Y' ? 1 : -1;
  if (!/^[0-9A-Z]+$/.test(b.slice(1))) return null;
  const mask = parseInt(b.slice(1), 36);
  if (p < 0 || Number.isNaN(mask) || mask < 0 || mask >= STATES) return null;
  return p * STATES + mask;
}
const LOOK: Record<string, string> = { O: '0', '0': 'O', I: '1', '1': 'I', S: '5', '5': 'S', B: '8', '8': 'B', Z: '2', '2': 'Z' };
function* damage(c: string): Generator<[string, string]> {
  for (let i = 0; i < c.length; i++) {
    for (const d of D) if (d !== c[i]) yield ['substitution', c.slice(0, i) + d + c.slice(i + 1)];
    if (LOOK[c[i]]) yield ['look-alike', c.slice(0, i) + LOOK[c[i]] + c.slice(i + 1)];
    yield ['deletion', c.slice(0, i) + c.slice(i + 1)];
    if (i + 1 < c.length && c[i] !== c[i + 1]) yield ['transposition', c.slice(0, i) + c[i + 1] + c[i] + c.slice(i + 2)];
    if (i + 1 < c.length && c[i] === c[i + 1]) for (const d of D) if (d !== c[i]) yield ['twin', c.slice(0, i) + d + d + c.slice(i + 2)];
  }
  for (let i = 0; i <= c.length; i++) for (const d of D) yield ['insertion', c.slice(0, i) + d + c.slice(i)];
}
const prefix = (mask: number) => (mask & (mask + 1)) === 0;      // levels 1..k: the only sets play can reach

it('E7 progress codes', () => {
  // The replica of the decoder agrees with the shipped one on every string this experiment decodes.
  let compared = 0;
  const shipped = (code: string) => { const r = decodeProgress(code); return r ? PLAYERS.indexOf(r.player) * STATES + r.cleared.reduce((m, id) => m | (1 << LEVELS.findIndex((l) => l.id === id)), 0) : null; };
  const out: Record<string, unknown> = { states: STATES * 2, schemes: {} };
  const lengths: Record<number, number> = {};
  for (const s of SCHEMES) {
    const kinds: Record<string, { n: number; refused: number; same: number; wrong: number; wrongPlayer: number; adds: number; removes: number; unreachable: number }> = {};
    for (let p = 0; p < 2; p++) for (let mask = 0; mask < STATES; mask++) {
      const code = enc(s, p, mask), truth = p * STATES + mask;
      if (s.name === 'iso7064') { expect(code).toBe(encodeProgress(PLAYERS[p], LEVELS.filter((_, i) => mask & (1 << i)).map((l) => l.id))); lengths[code.length] = (lengths[code.length] ?? 0) + 1; }
      expect(dec(s, code)).toBe(truth);
      for (const [kind, bad] of damage(code)) {
        const k = (kinds[kind] ??= { n: 0, refused: 0, same: 0, wrong: 0, wrongPlayer: 0, adds: 0, removes: 0, unreachable: 0 });
        const got = dec(s, bad);
        if (s.name === 'iso7064') { expect(got).toBe(shipped(bad)); compared++; }
        k.n++;
        if (got === null) k.refused++;
        else if (got === truth) k.same++;
        else {
          k.wrong++;
          const gm = got % STATES;
          if (Math.floor(got / STATES) !== p) k.wrongPlayer++;
          if (gm & ~mask) k.adds++;
          if (mask & ~gm) k.removes++;
          if (!prefix(gm)) k.unreachable++;
        }
      }
    }
    (out.schemes as Record<string, unknown>)[s.name] = kinds;
  }
  out.compared = compared; out.lengths = lengths;

  // The codes play can produce: for each player, the ten prefixes (none, level 1, levels 1-2, ...).
  // Damaged in the same ways and decoded under three designs: the shipped decoder; the shipped
  // code with a decoder that refuses a set ordered play cannot reach; and a code that carries the
  // number of levels cleared instead of the set.
  const count = (j: number) => (1 << j) - 1;
  const DESIGNS: { name: string; enc: (p: number, j: number) => string; dec: (c: string) => number | null }[] = [
    { name: 'shipped', enc: (p, j) => enc(SCHEMES[0], p, count(j)), dec: (c) => dec(SCHEMES[0], c) },
    { name: 'shipped+prefix', enc: (p, j) => enc(SCHEMES[0], p, count(j)), dec: (c) => { const r = dec(SCHEMES[0], c); return r !== null && prefix(r % STATES) ? r : null; } },
    { name: 'count', enc: (p, j) => { const b = (p ? 'Y' : 'J') + String(j); return b + iso(b); },
      dec: (c) => { if (c.length !== 3 || iso(c.slice(0, 2)) !== c[2]) return null; const p = c[0] === 'J' ? 0 : c[0] === 'Y' ? 1 : -1; if (p < 0 || !/^[0-9]$/.test(c[1])) return null; return p * STATES + count(Number(c[1])); } },
  ];
  const reach: Record<string, unknown> = {};
  for (const d of DESIGNS) {
    const kinds: Record<string, { n: number; refused: number; wrong: number; wrongPlayer: number; adds: number; removes: number; unreachable: number; extra: number }> = {};
    for (let p = 0; p < 2; p++) for (let j = 0; j <= N; j++) {
      const code = d.enc(p, j), truth = p * STATES + count(j);
      expect(d.dec(code)).toBe(truth);
      for (const [kind, bad] of damage(code)) {
        const k = (kinds[kind] ??= { n: 0, refused: 0, wrong: 0, wrongPlayer: 0, adds: 0, removes: 0, unreachable: 0, extra: 0 });
        const got = d.dec(bad);
        k.n++;
        if (got === null) k.refused++;
        else if (got !== truth) {
          k.wrong++;
          const gm = got % STATES, added = gm & ~count(j);
          if (Math.floor(got / STATES) !== p) k.wrongPlayer++;
          if (added) { k.adds++; for (let b = added; b; b &= b - 1) k.extra++; }
          if (count(j) & ~gm) k.removes++;
          if (!prefix(gm)) k.unreachable++;
        }
      }
    }
    reach[d.name] = kinds;
  }
  out.reachable = { codes: 2 * (N + 1), designs: reach };

  // Forgiving input: lower case, spaces, hyphens and a link around the code leave its meaning alone.
  let forgiving = 0, forgivingOk = 0;
  for (let p = 0; p < 2; p++) for (let mask = 0; mask < STATES; mask++) {
    const c = enc(SCHEMES[0], p, mask), truth = p * STATES + mask;
    for (const v of [c.toLowerCase(), ` ${c} `, c.split('').join('-'), c.split('').join(' '), `${c}\n`]) { forgiving++; if (shipped(v) === truth) forgivingOk++; }
  }
  out.forgiving = { n: forgiving, ok: forgivingOk };

  // Merge laws on the shipped mergeProgress, through a memory store.
  const mem = new Map<string, string>();
  useStore({ getItem: (k) => mem.get(k) ?? null, setItem: (k, v) => { mem.set(k, v); }, removeItem: (k) => { mem.delete(k); } });
  const ids = (m: number) => LEVELS.filter((_, i) => m & (1 << i)).map((l) => l.id);
  const state = () => getProgress('jingyi').cleared.reduce((m, id) => m | (1 << LEVELS.findIndex((l) => l.id === id)), 0);
  const fold = (...ms: number[]) => { reset('jingyi'); for (const m of ms) mergeProgress('jingyi', ids(m)); return state(); };
  let pairs = 0, commutative = 0, union = 0, idempotent = 0, monotone = 0;
  for (let a = 0; a < STATES; a++) for (let b = 0; b < STATES; b++) {
    pairs++;
    const ab = fold(a, b);
    if (ab === fold(b, a)) commutative++;
    if (ab === (a | b)) union++;
    if (fold(a, b, b) === ab) idempotent++;
    if ((ab & a) === a && (ab & b) === b) monotone++;
  }
  let triples = 0, associative = 0, seed = 20261129;
  const rnd = () => { seed = (seed * 1664525 + 1013904223) >>> 0; return seed % STATES; };
  for (let i = 0; i < 50_000; i++) { const [a, b, c] = [rnd(), rnd(), rnd()]; triples++; if (fold(fold(a, b), c) === fold(a, fold(b, c))) associative++; }
  out.merge = { pairs, commutative, union, idempotent, monotone, triples, associative };
  writeFileSync('paper/experiments/results/e07_codes.json', JSON.stringify(out, null, 1));
  expect(pairs).toBe(STATES * STATES);
});
