// E8: how much does the lexical secrecy test (src/features/guide/secret.test.ts) catch?
// A lexicon of finale hints, written for this experiment, is run through the test's three patterns.
// The lexicon is the authors' judgement of what would give the ending away; it is not a standard.
// The same lexicon is then run over the strings the game shows before the last level.
import { writeFileSync } from 'node:fs';
import { expect, it } from 'vitest';
import { dict, type Key } from '../../src/core/i18n';

const AFTER_THE_RING = /^(ring\.|letter\.|guide\.wed|world\.wedding|world\.partner\.wed|world\.portal)/;
const ALLOWED = new Set<string>(['sz.story.bay']);
const caught = (s: string) => s.includes('戒') || /\brings?\b/i.test(s) || /婚|嫁|娶|求婚|wedding|marr|propos|bride|groom/i.test(s);

const HINTS: Record<string, { zh: string[]; en: string[] }> = {
  // the words the test names, in a sentence
  named: { zh: ['一枚戒指', '我们的婚礼', '嫁给我', '娶你', '求婚'], en: ['a ring', 'two rings', 'our wedding', 'marry me', 'a proposal', 'the bride', 'the groom'] },
  // other forms of the same words
  variant: { zh: ['钻戒', '对戒', '婚纱', '订婚', '结婚', '新婚', '婚戒', '出嫁', '迎娶', '婚约'], en: ['Ring', 'RINGS', 'married', 'marriage', 'proposing', 'proposed', 'bridal', 'bridegroom', 'weddings', 'wed', 'newlywed', 'ringed', 'earring-free ring finger'] },
  // different words for the same things
  synonym: { zh: ['新娘', '新郎', '誓言', '誓词', '喜糖', '喜酒', '花童', '伴娘', '伴郎', '捧花', '指环', '钻石', '礼成', '拜堂', '洞房', '蜜月', '老公', '老婆', '妻子', '丈夫', '太太', '先生和太太'],
    en: ['engagement', 'engaged', 'fiancée', 'fiancé', 'vows', 'I do', 'altar', 'aisle', 'bouquet', 'bridesmaid', 'best man', 'honeymoon', 'husband', 'wife', 'spouse', 'nuptials', 'betrothed', 'diamond', 'band on your finger', 'officiant', 'ceremony', 'veil', 'tie the knot', 'Mrs.'] },
  // phrases that point at the ending without a wedding word
  oblique: { zh: ['无名指', '单膝跪地', '一辈子', '余生', '白头偕老', '执子之手', '愿意吗', '我愿意', '成为一家人', '终身大事', '最后有个惊喜', '留到最后一关', '手伸出来'],
    en: ['ring finger', 'fourth finger', 'on one knee', 'forever and ever', 'the rest of our lives', 'till death', 'will you', 'say yes', 'a question at the end', 'a surprise at the end', 'hold out your hand', 'something for your finger', 'grow old together'] },
};
// harmless strings that the patterns nevertheless refuse
const BENIGN = { zh: ['戒烟', '戒备', '戒掉熬夜', '斋戒'], en: ['marrow', 'a proposition', 'I propose we eat', 'bridegroom-free', 'Marrakesh', 'spring', 'bring', 'during', 'string'] };

it('E8 secrecy lexicon', () => {
  const recall: Record<string, Record<string, { n: number; caught: number; missed: string[] }>> = {};
  for (const [tier, langs] of Object.entries(HINTS)) for (const lang of ['zh', 'en'] as const) {
    const terms = langs[lang];
    ((recall[tier] ??= {})[lang]) = { n: terms.length, caught: terms.filter(caught).length, missed: terms.filter((t) => !caught(t)) };
  }
  const benign = Object.fromEntries((['zh', 'en'] as const).map((l) => [l, { n: BENIGN[l].length, refused: BENIGN[l].filter(caught) }]));
  // The shipped strings: which eligible keys hold a hint the patterns let through?
  const keys = (Object.keys(dict.zh) as Key[]).filter((k) => !AFTER_THE_RING.test(k) && !ALLOWED.has(k));
  const missedTerms = Object.values(HINTS).flatMap((l) => [...l.zh, ...l.en]).filter((t) => !caught(t));
  const hits: Record<string, string[]> = {};
  for (const k of keys) for (const t of missedTerms) {
    const zhHit = dict.zh[k].includes(t), enHit = new RegExp(`(^|[^a-z])${t.replace(/[.*+?^${}()|[\]\\]/g, '\\$&')}([^a-z]|$)`, 'i').test(dict.en[k]);
    if (zhHit || enHit) (hits[t] ??= []).push(k);
  }
  writeFileSync('paper/experiments/results/e08_secret.json', JSON.stringify({ keys: Object.keys(dict.zh).length, eligible: keys.length, recall, benign, shipped: hits }, null, 1));
  expect(keys.filter((k) => caught(dict.zh[k]) || caught(dict.en[k]))).toEqual([]);
});
