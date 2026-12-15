import { describe, expect, it } from 'vitest';
import { ITINERARY } from './itinerary';
import { SCHEDULE } from './schedule';

describe('the timetable', () => {
  it('covers every day of the itinerary, in order, and nothing outside it', () => {
    const days = [...new Set(SCHEDULE.map((s) => s.ymd))];
    expect(days).toEqual(ITINERARY.map((d) => d.ymd));
  });
  it('runs in time order within a day, each slot ending after it starts', () => {
    for (let i = 1; i < SCHEDULE.length; i++) {
      const [a, b] = [SCHEDULE[i - 1], SCHEDULE[i]];
      if (a.ymd === b.ymd && a.start && b.start) expect(b.start >= a.start, `${b.ymd} ${b.start}`).toBe(true);
    }
    for (const s of SCHEDULE) if (s.start && s.end) expect(s.end > s.start, `${s.ymd} ${s.start}`).toBe(true);
  });
  it('says everything in both languages', () => {
    for (const s of SCHEDULE) for (const v of [s.what, s.where, s.role, s.note, s.zone]) if (v) {
      expect(v.zh.trim()).not.toBe('');
      expect(v.en.trim()).not.toBe('');
    }
  });
});

describe('the grid', () => {
  it('puts every slot in a band', async () => {
    const { bandOf } = await import('./schedule');
    for (const s of SCHEDULE) expect(bandOf(s), `${s.ymd} ${s.start}`).toBeGreaterThanOrEqual(0);
  });
});
