import type { L10n } from './i18n';

export interface Person { name: L10n; zone: string; birthday: string }
export interface Airport { code: string; city: L10n; terminal?: string; zone: string; lat: number; lng: number }
/** One flight: when it leaves and lands, each in that airport's local time (ISO with offset). */
export interface Leg { flight: string; airline?: L10n; from: Airport; to: Airport; departs: string; arrives: string }
/** Where we stay: dates and any check-in or check-out times are local to the hotel. */
export interface Hotel {
  name: L10n;
  address: string;
  phone: string;
  room: L10n;
  checkIn: string;
  checkOut: string;
  checkInTime?: string;
  checkOutTime?: string;
  map: string;
}

const AIRPORTS = {
  hkg: { code: 'HKG', city: { zh: '香港', en: 'Hong Kong' }, terminal: 'T1', zone: 'Asia/Hong_Kong', lat: 22.3080, lng: 113.9185 },
  jfk: { code: 'JFK', city: { zh: '纽约', en: 'New York' }, terminal: 'T8', zone: 'America/New_York', lat: 40.6413, lng: -73.7781 },
  // Yifan's ends. No terminal: the booking does not name one, and JetBlue's JFK terminal is moving.
  iah: { code: 'IAH', city: { zh: '休斯顿', en: 'Houston' }, zone: 'America/Chicago', lat: 29.9902, lng: -95.3368 },
  jfkB6: { code: 'JFK', city: { zh: '纽约', en: 'New York' }, zone: 'America/New_York', lat: 40.6413, lng: -73.7781 },
  bos: { code: 'BOS', city: { zh: '波士顿', en: 'Boston' }, terminal: 'A', zone: 'America/New_York', lat: 42.3656, lng: -71.0096 },
} satisfies Record<string, Airport>;

export const config = {
  metOn: '2026-09-20',
  her: { name: { zh: '静仪', en: 'Jingyi' }, zone: 'Asia/Shanghai', birthday: '10-31' } satisfies Person,
  him: { name: { zh: '一帆', en: 'Yifan' }, zone: 'America/Chicago', birthday: '09-25' } satisfies Person,
  // Her ticket, booked 2026-11-08: Cathay Pacific, Hong Kong ⇄ New York. Times are local to each
  // airport. The hand-drawn CYF925 from our first Zoom stays in the Moments and the quiz as a memory.
  trip: {
    out: { flight: 'CX830', airline: { zh: '国泰航空', en: 'Cathay Pacific' }, from: AIRPORTS.hkg, to: AIRPORTS.jfk, departs: '2027-02-04T09:30:00+08:00', arrives: '2027-02-04T12:00:00-05:00' } satisfies Leg,
    back: { flight: 'CX831', airline: { zh: '国泰航空', en: 'Cathay Pacific' }, from: AIRPORTS.jfk, to: AIRPORTS.hkg, departs: '2027-02-14T13:40:00-05:00', arrives: '2027-02-15T18:55:00+08:00' } satisfies Leg,
    // His ticket, booked 2026-12-01: JetBlue, Houston IAH ⇄ New York JFK, Main Base, the same
    // days as hers. He lands four hours after her and leaves twenty minutes before her.
    his: {
      out: { flight: 'B6 1382', airline: { zh: '捷蓝航空', en: 'JetBlue' }, from: AIRPORTS.iah, to: AIRPORTS.jfkB6, departs: '2027-02-04T11:32:00-06:00', arrives: '2027-02-04T15:59:00-05:00' } satisfies Leg,
      back: { flight: 'B6 281', airline: { zh: '捷蓝航空', en: 'JetBlue' }, from: AIRPORTS.jfkB6, to: AIRPORTS.iah, departs: '2027-02-14T13:20:00-05:00', arrives: '2027-02-14T16:38:00-06:00' } satisfies Leg,
    },
    boston: {
      flight: {
        flight: 'DL2639',
        airline: { zh: '达美航空', en: 'Delta Air Lines' },
        from: { ...AIRPORTS.jfk, terminal: 'T4' },
        to: AIRPORTS.bos,
        departs: '2027-02-04T20:59:00-05:00',
        arrives: '2027-02-04T22:20:00-05:00',
      } satisfies Leg,
      hotel: {
        name: { zh: '波士顿洲际酒店', en: 'InterContinental Boston' },
        address: '510 Atlantic Avenue, Boston, MA 02210',
        phone: '+1 617-747-1000',
        room: { zh: '经典特大床房 · 无障碍浴缸 · 2 位住客', en: 'Classic King, mobility-accessible tub · 2 guests' },
        checkIn: '2027-02-04',
        checkOut: '2027-02-07',
        checkInTime: '15:00',
        checkOutTime: '12:00',
        map: 'https://maps.apple.com/?q=InterContinental+Boston&address=510+Atlantic+Avenue,+Boston,+MA+02210',
      } satisfies Hotel,
    },
    /** The AAG 2027 Annual Meeting, New York: the days Yifan is in sessions. */
    aag: { from: '2027-02-08', to: '2027-02-12' },
    // Booked 2026-11-30 through the AAG housing block. The confirmation number and the rate stay
    // in Yifan's email, not on this public page.
    hotel: {
      name: { zh: '纽约希尔顿中城酒店', en: 'New York Hilton Midtown' },
      address: '1335 Avenue of the Americas, New York, NY 10019',
      phone: '+1 212-586-7000',
      room: { zh: '城景房 · 一张床', en: 'City Room, One Bed' },
      checkIn: '2027-02-07',
      checkOut: '2027-02-12',
      map: 'https://maps.apple.com/?q=New+York+Hilton+Midtown&address=1335+Avenue+of+the+Americas,+New+York,+NY+10019',
    } satisfies Hotel,
  },
  // Ask Yifan (/ask): the Worker in worker/ that turns a request into an email. VITE_ASK_URL
  // points a dev server at a local stub.
  ask: { url: (import.meta.env?.VITE_ASK_URL as string | undefined) ?? 'https://ask.jingyifan.love/send' },
  // The next time we meet: the outbound leg above, as the countdown and the map read it.
  // We meet in New York around the AAG 2027 Annual Meeting (8–12 Feb 2027).
  nextMeeting: {
    flight: 'CX830',
    at: '2027-02-04T09:30:00+08:00',
    date: '2027-02-04',
    from: { zh: '香港', en: 'Hong Kong' } satisfies L10n,
    place: { zh: '纽约', en: 'New York' } satisfies L10n,
    lat: 40.6413,
    lng: -73.7781,
  },
};
