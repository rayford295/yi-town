// The New York and Boston trip, one entry a day from her landing to her landing back home, and
// what we did on each. Written as we go: a day with no title shows "still growing" on the page.
// To add a day's story: fill in `title` and `note` (both languages); to add photos: drop the
// JPEGs into public/media/trip/ and list them under that day. The test fails on a missing file.
import type { L10n } from '../../core/i18n';
import type { Media } from '../moments/memories';

export interface TripDay {
  /** Calendar date in Eastern Time (the last entry: in Hong Kong). */
  ymd: string;
  title?: L10n;
  note?: L10n;
  media: Media[];
}

const day = (ymd: string, title?: L10n, note?: L10n, media: Media[] = []): TripDay => ({ ymd, title, note, media });

export const ITINERARY: TripDay[] = [
  day('2027-02-04', { zh: '纽约碰面 · 一起飞波士顿', en: 'Meet in New York · Fly to Boston together' }, {
    zh: '12:00 静仪的 CX830 落地 JFK 8 号航站楼。15:59 一帆的 B6 1382 也到 JFK。\n20:59 一起坐达美 DL2639 从 JFK 4 号航站楼出发，22:20 到波士顿洛根机场 A 航站楼。落地后入住波士顿洲际酒店，住三晚。',
    en: 'Jingyi’s CX830 lands at JFK Terminal 8 at noon. Yifan’s B6 1382 lands at JFK at 3:59 pm.\nWe fly Delta DL2639 together from JFK Terminal 4 at 8:59 pm and land at Boston Logan Terminal A at 10:20 pm. After landing, we check in at InterContinental Boston for three nights.',
  }),
  day('2027-02-05', { zh: '波士顿自由活动', en: 'Explore Boston' }),
  day('2027-02-06', { zh: '波士顿自由活动', en: 'Explore Boston' }),
  day('2027-02-07', { zh: '波士顿退房 · 回纽约', en: 'Check out in Boston · Back to New York' }, {
    zh: '中午 12:00 前从波士顿洲际酒店退房。回纽约的交通待定。纽约入住希尔顿中城酒店，第六大道 1335 号，住到 12 日。',
    en: 'Check out of InterContinental Boston by noon. Travel to New York is TBD. Stay at New York Hilton Midtown, 1335 Avenue of the Americas, through the 12th.',
  }),
  day('2027-02-08', { zh: 'AAG 年会第一天 · 一帆的报告', en: 'AAG day one · Yifan’s talk' }, { zh: '15:20–16:40　GeoAI for Disaster Resilience II，一帆第五位、也是最后一位讲：「Seeing Hurricane Damage Before It Happens」。America’s Hall I – Room 2（Americas Hall）。\n都在我们住的希尔顿里。白天开会，晚上是我们的。', en: '3:20–4:40 pm  GeoAI for Disaster Resilience II; Yifan speaks fifth and last: “Seeing Hurricane Damage Before It Happens.” America’s Hall I – Room 2, Americas Hall.\nAll in our Hilton. Days for the conference, evenings for us.' }),
  day('2027-02-09', { zh: 'AAG 第二天 · 学生竞赛、杰出讲座与招待会', en: 'AAG day two · student competitions, lectures and reception' }, { zh: '08:00–09:20　GISS-SG 学生论文竞赛 I，三楼 Mercury Ballroom\n09:40–11:00　GISS-SG 学生论文竞赛 II，同一间\n13:40–15:00　RSSG 学生荣誉论文竞赛 I，二楼 Rhinelander Gallery South A，一帆主持\n15:20–16:40　Tobler 与 TGIS 杰出讲座；与一帆主持的 RSSG 学生荣誉论文竞赛 II 完全冲突，需协调\n17:00–18:20　GISS 招待会', en: '8:00–9:20 am  GISS Student Paper Competition I, Mercury Ballroom, third floor\n9:40–11:00 am  GISS Student Paper Competition II, same room\n1:40–3:00 pm  RSSG Student Honors Paper Competition I, Rhinelander Gallery South A, second floor; Yifan co-chairs\n3:20–4:40 pm  Tobler and TGIS Distinguished Lectures fully overlap RSSG Student Honors Paper Competition II, which Yifan co-chairs; coordination needed\n5:00–6:20 pm  GISS Reception' }),
  day('2027-02-10', { zh: 'AAG 第三天 · GeoAI 圆桌与 GISS 工作会议', en: 'AAG day three · GeoAI panel and GISS Business Meeting' }, { zh: '11:20–12:40　Responsible GeoAI 圆桌讨论，四楼 Lincoln，一帆组织并主持\n12:45–13:35　GISS 工作会议，颁发学生奖项。两场活动之间只有五分钟。', en: '11:20 am–12:40 pm  Responsible GeoAI panel, Lincoln, fourth floor; Yifan organizes and co-chairs\n12:45–1:35 pm  GISS Business Meeting and student awards. Only five minutes between sessions.' }),
  day('2027-02-11', { zh: 'AAG 第四天 · AI 与灾害韧性圆桌', en: 'AAG day four · the AI and Disaster Resilience panel' }, { zh: '13:40–15:00　GeoAI Symposium：AI 与灾害韧性圆桌，America’s Hall I – Room 2（Americas Hall）。一帆组织并主持。\n上午是空的。', en: '1:40–3:00 pm  GeoAI Symposium: Panel Session on AI and Disaster Resilience, America’s Hall I – Room 2, Americas Hall. Yifan organizes and co-chairs.\nThe morning is free.' }),
  day('2027-02-12', { zh: 'AAG 年会，最后一天', en: 'AAG Annual Meeting, last day' }, { zh: '早上从希尔顿退房。', en: 'Check out of the Hilton in the morning.' }),
  day('2027-02-13'),
  day('2027-02-14', { zh: '情人节 · 回程', en: 'Valentine’s Day · the flight home' }, { zh: '先过节，再一起去机场。一帆的 B6 281 13:20 起飞，你的 CX831 13:40 起飞。', en: 'The day first, then the airport together. Yifan’s B6 281 leaves at 13:20, your CX831 at 13:40.' }),
  day('2027-02-15', { zh: '到家', en: 'Home' }, { zh: '傍晚 18:55 落地香港。到了给我发条消息。', en: 'Lands in Hong Kong at 18:55. Send me a line when you do.' }),
];
