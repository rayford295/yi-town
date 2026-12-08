// The eleven days in New York, one entry a day from her landing to her landing back home, and
// what we did on each. Written as we go: a day with no title shows "still growing" on the page.
// To add a day's story: fill in `title` and `note` (both languages); to add photos: drop the
// JPEGs into public/media/trip/ and list them under that day. The test fails on a missing file.
import type { L10n } from '../../core/i18n';
import type { Media } from '../moments/memories';

export interface TripDay {
  /** Calendar date in New York (the last entry: in Hong Kong). */
  ymd: string;
  title?: L10n;
  note?: L10n;
  media: Media[];
}

const day = (ymd: string, title?: L10n, note?: L10n, media: Media[] = []): TripDay => ({ ymd, title, note, media });

export const ITINERARY: TripDay[] = [
  day('2027-02-04', { zh: '落地', en: 'Landing' }, { zh: 'CX830，中午 12:00 落地肯尼迪机场 8 号航站楼；一帆的 B6 1382 下午 3:59 也到肯尼迪。', en: 'CX830 lands at JFK, Terminal 8, at noon; Yifan’s B6 1382 lands at JFK at 3:59 pm.' }),
  day('2027-02-05'),
  day('2027-02-06'),
  day('2027-02-07', { zh: '入住希尔顿', en: 'Checking in at the Hilton' }, { zh: '纽约希尔顿中城酒店，第六大道 1335 号，住到 12 日。', en: 'New York Hilton Midtown, 1335 Avenue of the Americas, through the 12th.' }),
  day('2027-02-08', { zh: 'AAG 年会第一天 · 一帆的报告', en: 'AAG day one · Yifan’s talk' }, { zh: '下午 3:20–4:40，GeoAI for Disaster Resilience II 分会场，就在我们住的希尔顿：Americas Hall 的 America’s Hall I – Room 2。一帆是第五位、也是最后一位讲者，题目是「Seeing Hurricane Damage Before It Happens」。白天开会，晚上是我们的。', en: '3:20–4:40 pm, the GeoAI for Disaster Resilience II session, right in our Hilton: America’s Hall I – Room 2, Americas Hall. Yifan speaks fifth and last: “Seeing Hurricane Damage Before It Happens.” Days for the conference, evenings for us.' }),
  day('2027-02-09'),
  day('2027-02-10'),
  day('2027-02-11'),
  day('2027-02-12', { zh: 'AAG 年会，最后一天', en: 'AAG Annual Meeting, last day' }, { zh: '早上从希尔顿退房。', en: 'Check out of the Hilton in the morning.' }),
  day('2027-02-13'),
  day('2027-02-14', { zh: '情人节 · 回程', en: 'Valentine’s Day · the flight home' }, { zh: '先过节，再一起去机场。一帆的 B6 281 13:20 起飞，你的 CX831 13:40 起飞。', en: 'The day first, then the airport together. Yifan’s B6 281 leaves at 13:20, your CX831 at 13:40.' }),
  day('2027-02-15', { zh: '到家', en: 'Home' }, { zh: '傍晚 18:55 落地香港。到了给我发条消息。', en: 'Lands in Hong Kong at 18:55. Send me a line when you do.' }),
];
