// The whole trip as a timetable: every fixed time slot from her landing to her landing back home,
// shown on the page as a spreadsheet-style table (no download). Times are Eastern unless
// `zone` says otherwise. A day with nothing fixed shows as free time.
import { config } from '../../core/config';
import type { L10n } from '../../core/i18n';

export type SlotKind = 'flight' | 'hotel' | 'aag' | 'free';

export interface Slot {
  ymd: string;
  start?: string;
  end?: string;
  kind: SlotKind;
  what: L10n;
  where?: L10n;
  /** Yifan's part, when he has one. */
  role?: L10n;
  note?: L10n;
  /** Set when the time is outside the Eastern time zone. */
  zone?: L10n;
}

const hilton = (room: string): L10n => ({ zh: `${room}，希尔顿`, en: `${room}, Hilton` });
const free: Omit<Slot, 'ymd'> = { kind: 'free', what: { zh: '自由安排', en: 'Free' } };
const organizer: L10n = { zh: '组织、主持', en: 'Organizer, co-chair' };
const { flight: bostonFlight, hotel: bostonHotel } = config.trip.boston;
const bostonFree: Omit<Slot, 'ymd'> = { kind: 'free', what: { zh: '波士顿自由活动', en: 'Explore Boston' } };

export const SCHEDULE: Slot[] = [
  { ymd: '2027-02-04', start: '12:00', kind: 'flight', what: { zh: 'CX830 香港 → 纽约，静仪落地', en: 'CX830 Hong Kong → New York, Jingyi lands' }, where: { zh: '肯尼迪机场 8 号航站楼', en: 'JFK Terminal 8' } },
  { ymd: bostonHotel.checkIn, start: bostonHotel.checkInTime, kind: 'hotel', what: { zh: '波士顿洲际酒店开放入住', en: 'InterContinental Boston check-in opens' }, where: { zh: bostonHotel.address, en: bostonHotel.address } },
  { ymd: '2027-02-04', start: '15:59', kind: 'flight', what: { zh: 'B6 1382 休斯顿 → 纽约，一帆落地', en: 'B6 1382 Houston → New York, Yifan lands' }, where: { zh: '肯尼迪机场', en: 'JFK' } },
  { ymd: bostonFlight.departs.slice(0, 10), start: bostonFlight.departs.slice(11, 16), end: bostonFlight.arrives.slice(11, 16), kind: 'flight', what: { zh: `${bostonFlight.flight} 纽约 → 波士顿，一起飞`, en: `${bostonFlight.flight} New York → Boston, flying together` }, where: { zh: 'JFK 4 号航站楼 → BOS A 航站楼', en: 'JFK Terminal 4 → BOS Terminal A' } },
  { ymd: '2027-02-05', ...bostonFree },
  { ymd: '2027-02-06', ...bostonFree },
  { ymd: '2027-02-07', kind: 'hotel', what: { zh: '入住纽约希尔顿中城酒店', en: 'Check in, New York Hilton Midtown' }, where: { zh: '第六大道 1335 号', en: '1335 Avenue of the Americas' }, note: { zh: '波士顿 → 纽约交通待定', en: 'Boston → New York travel TBD' } },
  { ymd: bostonHotel.checkOut, start: bostonHotel.checkOutTime, kind: 'hotel', what: { zh: '波士顿洲际酒店退房截止', en: 'InterContinental Boston checkout deadline' } },
  { ymd: '2027-02-08', start: '15:20', end: '16:40', kind: 'aag', what: { zh: 'GeoAI for Disaster Resilience II（一帆第五位讲）', en: 'GeoAI for Disaster Resilience II (Yifan speaks fifth)' }, where: hilton('America’s Hall I – Room 2'), role: { zh: '报告、组织', en: 'Speaker, organizer' } },
  { ymd: '2027-02-09', start: '08:00', end: '09:20', kind: 'aag', what: { zh: 'GISS 学生论文竞赛 I', en: 'GISS Student Paper Competition I' }, where: hilton('Mercury Ballroom, 3F'), role: { zh: '参加', en: 'Attending' } },
  { ymd: '2027-02-09', start: '09:40', end: '11:00', kind: 'aag', what: { zh: 'GISS 学生论文竞赛 II', en: 'GISS Student Paper Competition II' }, where: hilton('Mercury Ballroom, 3F'), role: { zh: '参加', en: 'Attending' } },
  { ymd: '2027-02-09', start: '13:40', end: '15:00', kind: 'aag', what: { zh: 'RSSG 学生荣誉论文竞赛 I', en: 'RSSG Student Honors Paper Competition I' }, where: hilton('Rhinelander Gallery South A, 2F'), role: organizer },
  { ymd: '2027-02-09', start: '15:20', end: '16:40', kind: 'aag', what: { zh: 'RSSG 学生荣誉论文竞赛 II', en: 'RSSG Student Honors Paper Competition II' }, where: hilton('Rhinelander Gallery South A, 2F'), role: organizer },
  { ymd: '2027-02-09', start: '15:20', end: '16:40', kind: 'aag', what: { zh: 'Tobler 与 TGIS 杰出讲座', en: 'Tobler and TGIS Distinguished Lectures' }, role: { zh: '参加', en: 'Attending' }, note: { zh: '与 RSSG 竞赛 II 主持冲突，需协调', en: 'Overlaps RSSG Competition II co-chairing; coordination needed' } },
  { ymd: '2027-02-09', start: '17:00', end: '18:20', kind: 'aag', what: { zh: 'GISS 招待会', en: 'GISS Reception' }, role: { zh: '参加', en: 'Attending' } },
  { ymd: '2027-02-10', start: '11:20', end: '12:40', kind: 'aag', what: { zh: 'Responsible GeoAI 圆桌', en: 'Responsible GeoAI panel' }, where: hilton('Lincoln, 4F'), role: organizer },
  { ymd: '2027-02-10', start: '12:45', end: '13:35', kind: 'aag', what: { zh: 'GISS 工作会议（颁发学生奖项）', en: 'GISS Business Meeting (student awards)' }, role: { zh: '参加', en: 'Attending' } },
  { ymd: '2027-02-11', start: '13:40', end: '15:00', kind: 'aag', what: { zh: 'AI 与灾害韧性圆桌', en: 'Panel on AI and Disaster Resilience' }, where: hilton('America’s Hall I – Room 2'), role: organizer },
  { ymd: '2027-02-12', kind: 'hotel', what: { zh: '从希尔顿退房', en: 'Check out of the Hilton' }, where: { zh: '第六大道 1335 号', en: '1335 Avenue of the Americas' } },
  { ymd: '2027-02-13', ...free },
  { ymd: '2027-02-14', start: '13:20', kind: 'flight', what: { zh: 'B6 281 纽约 → 休斯顿，一帆起飞', en: 'B6 281 New York → Houston, Yifan leaves' }, where: { zh: '肯尼迪机场', en: 'JFK' } },
  { ymd: '2027-02-14', start: '13:40', kind: 'flight', what: { zh: 'CX831 纽约 → 香港，静仪起飞', en: 'CX831 New York → Hong Kong, Jingyi leaves' }, where: { zh: '肯尼迪机场 8 号航站楼', en: 'JFK Terminal 8' } },
  { ymd: '2027-02-15', start: '18:55', kind: 'flight', what: { zh: 'CX831 落地香港', en: 'CX831 lands in Hong Kong' }, where: { zh: '香港国际机场 1 号航站楼', en: 'HKG Terminal 1' }, zone: { zh: '香港时间', en: 'Hong Kong time' } },
];

/** The rows of the grid: the AAG session slots, with all-day on top and the evening below. A slot
 *  sits in the band its start time falls in (`from` inclusive, `to` exclusive); one with no start
 *  sits in the all-day band. */
export interface Band { label: L10n; from?: string; to?: string }
export const BANDS: Band[] = [
  { label: { zh: '全天', en: 'All day' } },
  { label: { zh: '08:00–09:20', en: '8:00–9:20' }, from: '00:00', to: '09:30' },
  { label: { zh: '09:40–11:00', en: '9:40–11:00' }, from: '09:30', to: '11:10' },
  { label: { zh: '11:20–12:40', en: '11:20–12:40' }, from: '11:10', to: '12:45' },
  { label: { zh: '12:45–13:35', en: '12:45–1:35' }, from: '12:45', to: '13:40' },
  { label: { zh: '13:40–15:00', en: '1:40–3:00' }, from: '13:40', to: '15:10' },
  { label: { zh: '15:20–16:40', en: '3:20–4:40' }, from: '15:10', to: '17:00' },
  { label: { zh: '晚上', en: 'Evening' }, from: '17:00', to: '24:00' },
];

export const bandOf = (s: Slot): number => s.start ? BANDS.findIndex((b) => b.from && s.start! >= b.from && s.start! < b.to!) : 0;
