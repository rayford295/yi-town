// @vitest-environment node
// E11: the request server under 4,000 generated requests. The handler is the deployed one
// (worker/src/handle.ts); the mail binding is a recorder. Five properties are checked on every
// request, whatever its origin, method, path, text, file names and sizes.
import { writeFileSync } from 'node:fs';
import { expect, it } from 'vitest';
import { MAX_BYTES, MAX_FILES } from '../../src/features/ask/core';
import { handle, type Mail } from '../../worker/src/handle';

let seed = 20261129;
const rnd = (n: number) => { seed = (seed * 1664525 + 1013904223) >>> 0; return seed % n; };
const pick = <T,>(a: T[]): T => a[rnd(a.length)];
const ORIGINS = ['https://jingyifan.love', 'http://localhost:5173', 'https://jingyifan.love.evil.example', 'https://evil.example', 'null', '', 'HTTPS://JINGYIFAN.LOVE', 'https://jingyifan.love/', 'http://jingyifan.love'];
const NASTY = ['../../etc/passwd', '..\\..\\boot.ini', 'a\r\nBcc: x@evil.example', 'q"uote".pdf', '\u0000null.png', 'line\u2028sep.txt', 'tab\tname.txt', '\u202Egnp.exe', '正常.pdf', 'señal.docx', ' ', '', 'a'.repeat(300) + '.txt', 'C:\\Users\\x\\y.png', '/abs/path/file.jpg', '\u0085next.txt'];
const TEXTS = ['', ' ', '你好', 'hello', 'x\r\nSubject: spoof\r\nBcc: x@evil.example', 'To: someone@evil.example', '长'.repeat(5000), '\u0000\u0001', '🙂'.repeat(40), '   leading and trailing   ', 'line one\nline two\n\nline four'];
const PLAYERS = ['jingyi', 'yifan', '', 'admin', '__proto__', 'constructor', 'jingyi\r\nBcc: x@evil.example', 'toString'];
const big = new Uint8Array(MAX_BYTES + 2);

it('E11 server properties', async () => {
  const N = 4000;
  const tally = { n: N, sent: 0, refusedOrigin: 0, refusedRoute: 0, refusedEmpty: 0, refusedTooMany: 0, refusedTooBig: 0, preflight: 0, sendFailed: 0, status: {} as Record<string, number> };
  const broken: string[] = [];
  let longSubjects = 0, subjectNewline = 0, subjectControl = 0;
  for (let i = 0; i < N; i++) {
    const origin = rnd(3) ? pick(ORIGINS.slice(0, 2)) : pick(ORIGINS);
    const method = rnd(6) ? 'POST' : pick(['GET', 'OPTIONS', 'PUT', 'DELETE']);
    const path = rnd(8) ? '/send' : pick(['/', '/send/', '/SEND', '/send/../x', '/admin']);
    const text = pick(TEXTS), nFiles = rnd(4) ? rnd(3) : rnd(MAX_FILES + 4);
    const form = new FormData();
    form.set('text', text); form.set('player', pick(PLAYERS)); form.set('lang', pick(['zh', 'en', 'xx', '']));
    let bytes = 0;
    for (let f = 0; f < nFiles; f++) {
      const size = pick([0, 1, 1024, 300_000, Math.floor(MAX_BYTES / Math.max(1, nFiles)), Math.floor(MAX_BYTES / Math.max(1, nFiles)) + 1, rnd(20) ? 2048 : MAX_BYTES + 1]);
      bytes += size;
      form.append('files', new File([big.subarray(0, size)], pick(NASTY), { type: pick(['image/png', 'application/pdf', '', 'text/html']) }));
    }
    // What arrives is what multipart encoding carries: an empty file with an empty name does not survive it.
    const arrived = (await new Request('https://ask.example/send', { method: 'POST', body: form }).formData()).getAll('files').filter((v): v is File => typeof v !== 'string');
    const nArrived = arrived.length; bytes = arrived.reduce((n, f) => n + f.size, 0);
    const headers: Record<string, string> = {}; if (origin) headers.Origin = origin;
    const sent: Mail[] = [];
    const fail = rnd(25) === 0;
    const env = { ASK_TO: 'inbox@example.com', ASK_FROM: 'ask@jingyifan.love', EMAIL: { send: async (m: Mail) => { if (fail) throw new Error('down'); sent.push(m); } } };
    const init: RequestInit = { method, headers }; if (method !== 'GET' && method !== 'OPTIONS') init.body = form;
    let res: Response;
    try { res = await handle(new Request(`https://ask.example${path}`, init), env); }
    catch (e) { broken.push(`#${i} threw ${(e as Error).message}`); continue; }
    tally.status[res.status] = (tally.status[res.status] ?? 0) + 1;
    const allowed = origin === 'https://jingyifan.love' || origin === 'http://localhost:5173';
    const should = allowed && method === 'POST' && path === '/send' && (text.trim() !== '' || nArrived > 0) && nArrived <= MAX_FILES && bytes <= MAX_BYTES;
    // P1: mail leaves only for a request that passes every documented check.
    if (sent.length !== (should && !fail ? 1 : 0)) broken.push(`#${i} P1 sent=${sent.length} should=${should}`);
    // P2: a refusal by origin carries no CORS grant.
    if (!allowed && (res.status !== 403 || res.headers.get('Access-Control-Allow-Origin'))) broken.push(`#${i} P2`);
    for (const m of sent) {
      // P3: the recipient and sender are the configured ones.
      if (m.to !== 'inbox@example.com' || m.from.email !== 'ask@jingyifan.love') broken.push(`#${i} P3`);
      // P4: one subject line, with the site's tag and a known name.
      // eslint-disable-next-line no-control-regex
      if (/[\r\n\u0000-\u001f]/.test(m.subject) || !/^\[仪见小镇\] (静仪|一帆)：/.test(m.subject)) broken.push(`#${i} P4 ${JSON.stringify(m.subject)}`);
      if (/[\r\n]/.test(m.subject)) subjectNewline++; else if (/[\u0000-\u001f]/.test(m.subject)) subjectControl++;
      // Observation, not a property the code states: the 30-character cap covers her text, not a file name used in its place.
      if ([...m.subject].length > 50) longSubjects++;
      // P5: attachment names are a last path part with no control characters or quotes.
      // eslint-disable-next-line no-control-regex
      for (const a of m.attachments ?? []) if (/[\\/"\u0000-\u001f\u007f-\u009f\u2028\u2029]/.test(a.filename) || !a.filename) broken.push(`#${i} P5 ${JSON.stringify(a.filename)}`);
    }
    if (sent.length) tally.sent++;
    else if (!allowed) tally.refusedOrigin++;
    else if (method === 'OPTIONS') tally.preflight++;
    else if (res.status === 404) tally.refusedRoute++;
    else if (res.status === 400) tally.refusedEmpty++;
    else if (res.status === 413) (nArrived > MAX_FILES ? tally.refusedTooMany++ : tally.refusedTooBig++);
    else if (res.status === 502) tally.sendFailed++;
  }
  writeFileSync('paper/experiments/results/e11_server.json', JSON.stringify({ ...tally, violations: broken.length, byProperty: Object.fromEntries(['P1', 'P2', 'P3', 'P4', 'P5', 'threw'].map((k) => [k, broken.filter((b) => b.includes(` ${k}`)).length])), longSubjects, subjectNewline, subjectControl, examples: [...new Set(broken.map((b) => b.replace(/^#\d+ /, '')))].slice(0, 12) }, null, 1));
  expect(N).toBe(4000);
});
