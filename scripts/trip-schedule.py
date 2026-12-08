"""Build public/media/trip/aag-2027-schedule.xlsx: the New York trip, time slot by time slot.

Run: python3 scripts/trip-schedule.py
Times are New York local (Eastern) unless the row says Hong Kong. Edit ROWS and rerun.
"""
from pathlib import Path

from openpyxl import Workbook
from openpyxl.styles import Alignment, Border, Font, PatternFill, Side

OUT = Path(__file__).resolve().parent.parent / 'public/media/trip/aag-2027-schedule.xlsx'

# date, weekday, start, end, kind, what, Yifan's part, where
ROWS = [
    ('2027-02-04', '周四 Thu', '12:00', '', '航班 Flight', 'CX830 香港 → 纽约 JFK 落地（静仪）', '接机', 'JFK 8 号航站楼'),
    ('2027-02-04', '周四 Thu', '15:59', '', '航班 Flight', 'B6 1382 休斯顿 → 纽约 JFK 落地（一帆）', '', 'JFK'),
    ('2027-02-07', '周日 Sun', '', '', '住宿 Hotel', '入住纽约希尔顿中城酒店', '', '1335 Avenue of the Americas'),
    ('2027-02-08', '周一 Mon', '15:20', '16:40', 'AAG 报告 Paper', 'GeoAI Symposium: GeoAI for Disaster Resilience II\n“Seeing Hurricane Damage Before It Happens”（第五位讲者）', '报告人、组织者', "America's Hall I – Room 2, Americas Hall, Hilton"),
    ('2027-02-09', '周二 Tue', '08:00', '09:20', 'AAG 论文 Paper', 'AAG 2027 GISS-SG Student Honors Paper Competition I', '参加', 'Mercury Ballroom, 3F, Hilton'),
    ('2027-02-09', '周二 Tue', '09:40', '11:00', 'AAG 论文 Paper', 'AAG 2027 GISS-SG Student Honors Paper Competition II', '参加', 'Mercury Ballroom, 3F, Hilton'),
    ('2027-02-09', '周二 Tue', '13:40', '15:00', 'AAG 论文 Paper', '2027 RSSG Student Honors Paper Competition I', '组织者、主持', 'Rhinelander Gallery South A, 2F, Hilton'),
    ('2027-02-09', '周二 Tue', '15:20', '16:40', 'AAG 论文 Paper', '2027 RSSG Student Honors Paper Competition II', '组织者、主持', 'Rhinelander Gallery South A, 2F, Hilton'),
    ('2027-02-10', '周三 Wed', '11:20', '12:40', 'AAG 圆桌 Panel', 'Responsible GeoAI: Challenges and Opportunities of Integrating Geography and AI in the Real World', '组织者、主持', 'Lincoln, 4F, Hilton'),
    ('2027-02-11', '周四 Thu', '13:40', '15:00', 'AAG 圆桌 Panel', 'GeoAI Symposium: Panel Session on AI and Disaster Resilience', '组织者、主持', "America's Hall I – Room 2, Americas Hall, Hilton"),
    ('2027-02-12', '周五 Fri', '', '', '住宿 Hotel', '从希尔顿退房', '', '1335 Avenue of the Americas'),
    ('2027-02-14', '周日 Sun', '13:20', '', '航班 Flight', 'B6 281 纽约 JFK → 休斯顿 起飞（一帆）', '', 'JFK'),
    ('2027-02-14', '周日 Sun', '13:40', '', '航班 Flight', 'CX831 纽约 JFK → 香港 起飞（静仪）', '送机', 'JFK 8 号航站楼'),
    ('2027-02-15', '周一 Mon', '18:55', '', '航班 Flight', 'CX831 落地香港（香港时间）', '', '香港国际机场 T1'),
]
HEAD = ['日期 Date', '星期 Day', '开始 Start', '结束 End', '类型 Type', '内容 What', '一帆 Yifan', '地点 Where']
WIDTHS = [13, 10, 10, 10, 15, 62, 16, 42]
FILL = {'AAG': 'FDE7EC', '航班': 'E3EDF7', '住宿': 'F3EFE2'}

wb = Workbook()
ws = wb.active
ws.title = 'NYC Feb 2027'
font = 'Arial'
ws['A1'] = '纽约见 · AAG 2027 日程（纽约时间，美东 UTC−5）'
ws['A1'].font = Font(name=font, size=14, bold=True, color='102E49')
ws.merge_cells('A1:H1')
ws.append([])
ws.append(HEAD)
thin = Side(style='thin', color='B8B2A6')
for c in ws[3]:
    c.font = Font(name=font, bold=True, color='FFFFFF')
    c.fill = PatternFill('solid', start_color='102E49')
    c.alignment = Alignment(vertical='center', wrap_text=True)
for r in ROWS:
    ws.append(list(r))
    row = ws[ws.max_row]
    fill = next((v for k, v in FILL.items() if r[4].startswith(k)), None)
    for c in row:
        c.font = Font(name=font, bold=r[4].startswith('AAG') and c.column == 6)
        c.alignment = Alignment(vertical='top', wrap_text=True)
        c.border = Border(top=thin, bottom=thin, left=thin, right=thin)
        if fill:
            c.fill = PatternFill('solid', start_color=fill)
for i, w in enumerate(WIDTHS, 1):
    ws.column_dimensions[chr(64 + i)].width = w
ws.row_dimensions[3].height = 22
ws.freeze_panes = 'A4'
ws.auto_filter.ref = f'A3:H{ws.max_row}'
ws.append([])
ws.append(['所有 AAG 会场都在纽约希尔顿中城酒店里。CX831 落地时间为香港时间。'])
ws.cell(ws.max_row, 1).font = Font(name=font, italic=True, color='6B6B6B')
OUT.parent.mkdir(parents=True, exist_ok=True)
wb.save(OUT)
print(OUT)
