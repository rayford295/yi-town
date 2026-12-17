// See You in New York: her ticket and his, each leg as a boarding pass, the eleven days, and a clock
// that knows where in the trip we are. Not a level and no player needed: it opens from the
// dashboard for whoever is looking.
import './trip.css';
import { t, getLang, pick, type Key } from '../../core/i18n';
import { config, type Hotel, type Leg } from '../../core/config';
import { clockIn, countdownTo, formatDate, ymdInZone } from '../../core/dates';
import { escapeAttr } from '../../core/html';
import { arrivesNextDay, legHours, tripState } from './plan';
import { ITINERARY, type TripDay } from './itinerary';
import { BANDS, SCHEDULE, bandOf, type Slot } from './schedule';

const { out, back, hotel, his, boston } = config.trip;

const hhmm = (iso: string, zone: string): string => clockIn(zone, new Date(iso), 'en').time;
const ymdAt = (iso: string, zone: string): string => ymdInZone(new Date(iso), zone);
const dateOf = (iso: string, zone: string): string => formatDate(ymdAt(iso, zone), getLang());
const duration = (leg: Leg): string => { const h = legHours(leg); return t('trip.duration', { h: Math.floor(h), m: Math.round((h % 1) * 60) }); };
const shortDate = (ymd: string): string => getLang() === 'zh' ? `${Number(ymd.slice(5, 7))} 月 ${Number(ymd.slice(8))} 日` : formatDate(ymd, 'en').replace(/, \d{4}$/, '');

const end = (a: Leg['from']): string => `${pick(a.city)}${a.terminal ? ` · ${a.terminal}` : ''}`;

/** One leg as a boarding pass, with local times at each airport. */
const passHtml = (leg: Leg, kind: 'out' | 'back', who: 'her' | 'him' | 'together'): string => `
  <article class="pass pass-${kind} pass-${who}">
    <header class="pass-head">
      <span class="pass-who">${who === 'together' ? t('trip.pass.together') : pick(config[who].name)}</span>
      <span class="pass-flight">${leg.flight}</span>
      ${leg.airline ? `<span class="pass-airline">${pick(leg.airline)}</span>` : ''}
    </header>
    <div class="pass-route">
      <div class="pass-end">
        <strong>${hhmm(leg.departs, leg.from.zone)}</strong>
        <b>${leg.from.code}</b>
        <span>${end(leg.from)}</span>
      </div>
      <div class="pass-mid"><i class="pass-plane" aria-hidden="true">✈</i><span>${duration(leg)}</span></div>
      <div class="pass-end">
        <strong>${hhmm(leg.arrives, leg.to.zone)}${arrivesNextDay(leg) ? `<sup>${t('trip.nextday')}</sup>` : ''}</strong>
        <b>${leg.to.code}</b>
        <span>${end(leg.to)}</span>
      </div>
    </div>
  </article>`;

/** "3 h 59 min" or "20 min": the gap between our two flights. */
const gap = (ms: number): string => {
  const min = Math.round(Math.abs(ms) / 60_000);
  return min >= 60 ? t('trip.duration', { h: Math.floor(min / 60), m: min % 60 }) : t('trip.minutes', { m: min });
};
/** Both of us on one day: her pass and his, then who lands (or leaves) first and by how much. */
const legsHtml = (kind: 'out' | 'back'): string => {
  const hers = kind === 'out' ? out : back;
  const his_ = kind === 'out' ? his.out : his.back;
  // Outbound we compare landings at JFK; homebound, take-offs from JFK.
  const at = (l: Leg) => Date.parse(kind === 'out' ? l.arrives : l.departs);
  const herFirst = at(hers) <= at(his_);
  const [first, second] = herFirst ? [config.her, config.him] : [config.him, config.her];
  const day = kind === 'out' ? dateOf(hers.arrives, hers.to.zone) : dateOf(hers.departs, hers.from.zone);
  return `
  <section class="card legs legs-${kind}">
    <header class="legs-head">
      <span class="eyebrow">${t(`trip.leg.${kind}` as Key)}</span>
      <span class="legs-date">${day}</span>
    </header>
    ${passHtml(hers, kind, 'her')}
    ${passHtml(his_, kind, 'him')}
    <p class="legs-gap">${t(`trip.gap.${kind}` as Key, { first: pick(first.name), second: pick(second.name), gap: gap(at(hers) - at(his_)) })}</p>
    <p class="pass-fine">${t('trip.local')}</p>
  </section>`;
};

const bostonFlightHtml = (): string => `
  <section class="card legs legs-boston">
    <header class="legs-head">
      <span class="eyebrow">${t('trip.leg.boston')}</span>
      <span class="legs-date">${dateOf(boston.flight.departs, boston.flight.from.zone)}</span>
    </header>
    ${passHtml(boston.flight, 'out', 'together')}
    <p class="pass-fine">${t('trip.local')}</p>
  </section>`;

/** The hotel: name, room, the nights, and a way to find it and to call it. */
const nights = (a: string, b: string): number => Math.round((Date.parse(b) - Date.parse(a)) / 86_400_000);
const hotelDate = (date: string, time?: string): string => time ? `${shortDate(date)} ${time}` : shortDate(date);
const hotelHtml = (hotel: Hotel): string => `
  <section class="card trip-hotel">
    <p class="eyebrow">${t('trip.hotel.eyebrow')}</p>
    <h2>${pick(hotel.name)}</h2>
    <p class="hotel-room">${pick(hotel.room)}</p>
    <p class="hotel-dates">${t('trip.hotel.dates', { in: hotelDate(hotel.checkIn, hotel.checkInTime), out: hotelDate(hotel.checkOut, hotel.checkOutTime), n: nights(hotel.checkIn, hotel.checkOut) })}</p>
    <p class="hotel-addr">${hotel.address}</p>
    <p class="hotel-links">
      <a href="${escapeAttr(hotel.map)}" target="_blank" rel="noopener">${t('trip.hotel.map')}</a>
      <a href="tel:${hotel.phone.replace(/[^+\d]/g, '')}">${t('trip.hotel.call')} ${hotel.phone}</a>
    </p>
  </section>`;

/** One day of the trip: the date, what we did (or "still growing"), and its photos if any. */
const dayHtml = (d: TripDay, n: number, today: string): string => {
  const state = d.ymd < today ? 'past' : d.ymd === today ? 'today' : '';
  const photos = d.media.length ? `<div class="day-photos${d.media.length > 1 ? ' multi' : ''}">${d.media.map((m) => m.type === 'video'
    ? `<video src="${import.meta.env.BASE_URL}${m.src}" controls playsinline preload="metadata"></video>`
    : `<img src="${import.meta.env.BASE_URL}${m.src}" alt="${escapeAttr(pick(m.alt))}" loading="lazy" />`).join('')}</div>` : '';
  return `<li class="${state}${d.title ? '' : ' empty'}">
    <time datetime="${d.ymd}">${shortDate(d.ymd)}<small>${t('trip.day.n', { n })}</small></time>
    <div class="day-body">
      <h3>${d.title ? pick(d.title) : t('trip.day.empty')}</h3>
      ${d.note ? `<p>${pick(d.note)}</p>` : ''}
      ${photos}
    </div>
  </li>`;
};

const WEEKDAY = { zh: ['周日', '周一', '周二', '周三', '周四', '周五', '周六'], en: ['Sun', 'Mon', 'Tue', 'Wed', 'Thu', 'Fri', 'Sat'] };
const weekday = (ymd: string): string => WEEKDAY[getLang()][new Date(ymd + 'T12:00:00Z').getUTCDay()];

/** The whole trip as a grid: dates across, time slots down, each event in its cell. */
const sheetHtml = (today: string): string => {
  const days = [...new Set(SCHEDULE.map((s) => s.ymd))];
  const when = (ymd: string): string => ymd < today ? ' past' : ymd === today ? ' today' : '';
  const cell = (s: Slot): string => `<div class="ev ev-${s.kind}">
    ${s.start ? `<b>${s.start}${s.end ? `–${s.end}` : ''}${s.zone ? ` <i>${pick(s.zone)}</i>` : ''}</b>` : ''}
    <span>${pick(s.what)}</span>
    ${s.where ? `<small>${pick(s.where)}</small>` : ''}
    ${s.role ? `<em class="sheet-role">${pick(s.role)}</em>` : ''}
    ${s.note ? `<small class="ev-note">${pick(s.note)}</small>` : ''}
  </div>`;
  const head = days.map((ymd) => `<th scope="col" class="${when(ymd).trim()}">${shortDate(ymd)}<small>${weekday(ymd)}</small></th>`).join('');
  const rows = BANDS.map((b, bi) => `<tr><th scope="row">${pick(b.label).replace('–', '<br>')}</th>${days.map((ymd) => {
    const evs = SCHEDULE.filter((s) => s.ymd === ymd && bandOf(s) === bi);
    return `<td class="${when(ymd).trim()}">${evs.map(cell).join('')}</td>`;
  }).join('')}</tr>`).join('');
  return `
  <section class="card trip-sheet">
    <p class="eyebrow">${t('trip.sheet.eyebrow')}</p>
    <h2>${t('trip.sheet.title')}</h2>
    <p class="sheet-note">${t('trip.sheet.note')}</p>
    <div class="sheet-scroll">
      <table class="sheet">
        <thead><tr><th scope="col" class="corner">${t('trip.sheet.time')}</th>${head}</tr></thead>
        <tbody>${rows}</tbody>
      </table>
    </div>
  </section>`;
};

export function renderTrip(root: HTMLElement): () => void {
  const today = ymdInZone(new Date(), out.to.zone);
  root.innerHTML = `
    <section class="trip">
      <header class="trip-head sign">
        <p class="eyebrow">${t('trip.eyebrow')}</p>
        <h1>${t('trip.title')}</h1>
        <p class="trip-sub">${t('trip.subtitle')}</p>
      </header>
      <section class="card trip-now" id="trip-now" aria-live="polite"></section>
      ${legsHtml('out')}
      ${bostonFlightHtml()}
      ${hotelHtml(boston.hotel)}
      ${hotelHtml(hotel)}
      ${legsHtml('back')}
      ${sheetHtml(today)}
      <section class="card trip-plan">
        <p class="eyebrow">${t('trip.plan.eyebrow')}</p>
        <h2>${t('trip.plan.title')}</h2>
        <ol class="plan">${ITINERARY.map((d, i) => dayHtml(d, i + 1, today)).join('')}</ol>
      </section>
      <a class="cta" href="/">${t('trip.back')}</a>
    </section>`;

  const now$ = root.querySelector<HTMLElement>('#trip-now')!;
  const grid = (until: Date, now: Date): string => {
    const cd = countdownTo(until, now);
    return `<div class="countdown-grid">${(['days', 'hours', 'minutes'] as const)
      .map((u) => `<div><strong>${cd[u]}</strong><span>${t(`home.countdown.${u}` as Key)}</span></div>`).join('')}</div>`;
  };
  const tick = () => {
    const now = new Date();
    const s = tripState(now);
    now$.dataset.phase = s.phase;
    switch (s.phase) {
      case 'before': now$.innerHTML = `<p class="countdown-title">${t('trip.now.before', { flight: out.flight })}</p>${grid(s.until!, now)}`; break;
      case 'out': now$.innerHTML = `<p class="countdown-title">${t('trip.now.out')}</p>${grid(s.until!, now)}`; break;
      case 'together': now$.innerHTML = `<p class="trip-day">${t('trip.now.together', { n: s.day!, total: s.total })}</p>
        <p class="countdown-title">${t('trip.now.together.left')}</p>${grid(s.until!, now)}`; break;
      case 'back': now$.innerHTML = `<p class="countdown-title">${t('trip.now.back')}</p>${grid(s.until!, now)}`; break;
      default: now$.innerHTML = `<p class="together">${t('trip.now.after')}</p>`;
    }
  };
  tick();
  const timer = setInterval(tick, 1000);
  return () => clearInterval(timer);
}
