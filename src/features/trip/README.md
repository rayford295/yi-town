# See You in New York (纽约见)

Route `/trip`; the third card on the dashboard. Not a level and no player is needed: it opens
for whoever is looking, straight from the front page.

Jingyi's ticket, booked 2026-11-08: Cathay Pacific CX830, Hong Kong T1 → New York JFK T8 on
2027-02-04 (09:30 → 12:00 local, 15 h 30), and CX831 back on 2027-02-14, Valentine's Day
(13:40 → 18:55 the next day, 16 h 15). Both legs live in `src/core/config.ts` (`config.trip`),
with the AAG Annual Meeting dates; `config.nextMeeting` is the outbound leg as the home page's
countdown and the Love Map's gold line read it.

Yifan's ticket, booked 2026-12-01: JetBlue B6 1382, Houston IAH → New York JFK on 2027-02-04
(11:32 → 15:59 local, 3 h 27, four hours after her), and B6 281 back on 2027-02-14 (13:20 → 16:38,
4 h 18, twenty minutes before her CX831). It is `config.trip.his`. The passes are grouped by direction:
one card for the 4th and one for the 14th, each with her ticket and his (a name tag and a stripe in
her rose or his navy) and a line saying who lands, or leaves, first and by how much. No terminal is listed for his ends; the booking does not name one. The clock still
follows her legs only.

The hotel, booked 2026-11-30 through the AAG housing block: New York Hilton Midtown, 1335 Avenue of
the Americas, City Room One Bed, check in 2027-02-07, check out 2027-02-12 (five nights). It is
`config.trip.hotel` and shows as a card under the boarding passes. The confirmation number and the
rate stay out of the repo: this site is public.

| File | Role |
|---|---|
| `plan.ts` | `tripState(now)`: which phase we are in (`before`, `out`, `together`, `back`, `after`), what to count down to, and which day of the stay it is by New York's calendar; `legHours`, `arrivesNextDay`; `tripStatus` for the dashboard card |
| `trip.ts` | `renderTrip(root) => cleanup`; the live clock, the passes by direction (hers and his), the hotel, the plan; ticks once a second |
| `schedule.ts` | `SCHEDULE`: every fixed time slot of the trip (flights, hotel, the six AAG sessions with rooms and Yifan's part) and `BANDS`, the rows of the timetable; the page shows it as a grid, dates across and time slots down, the time column frozen while the days scroll sideways |
| `itinerary.ts` | `ITINERARY`: one entry a day from her landing to her landing back home, each with an optional title and note (zh + en) and its photos from `public/media/trip/` |
| `trip.css` | styles for this page only |

- The clock counts down to boarding, then to landing, then (during the stay) says "day N of 11"
  and counts down to the flight home, then to her landing in Hong Kong. After that it rests.
- Times on the passes are local to each airport; the flight home shows "+1 day".
- The plan is the itinerary, one row a day: the days gone by are dimmed, today wears a heart (New
  York's date), and a day not yet written says "still growing" in a dashed box. Photos under a
  day scroll sideways. The test fails if a listed photo is missing, a day is skipped, or a title
  or note is in one language only.
- The hand-drawn ticket from our first Zoom (CYF925) stays where it was: in the Moments, in the
  level 1 quiz, and in one of the infirmary's notes.

**To write a day:** fill in its `title` and `note` in `itinerary.ts`, in both languages. **To add
photos:** put the JPEGs in `public/media/trip/` (`<date>-<n>.jpg`, at most 1600 px) and list
them under that day. The resting line after the trip (`trip.now.after` in `src/core/i18n.ts`) is
a draft for Yifan to rewrite.
