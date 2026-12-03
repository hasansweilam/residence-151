import json, collections, sys
from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill, Alignment, Border, Side
from openpyxl.utils import get_column_letter as CL
from openpyxl.comments import Comment

D = json.load(open(sys.argv[1]))
OUT = sys.argv[2]
A = D['apt']
wb = Workbook()
F = 'Arial'
H = Font(name=F, bold=True, color='FFFFFF'); HF = PatternFill('solid', fgColor='1F3A5F')
T = Font(name=F, bold=True, size=14); B = Font(name=F, bold=True); N = Font(name=F)
BLUE = Font(name=F, color='0000FF'); GREEN = Font(name=F, color='008000')
YEL = PatternFill('solid', fgColor='FFF2CC'); SUB = PatternFill('solid', fgColor='E8EEF5')
thin = Side(style='thin', color='BFBFBF'); BOX = Border(left=thin, right=thin, top=thin, bottom=thin)
WRAP = Alignment(wrap_text=True, vertical='top')

def sheet(title, widths):
    ws = wb.create_sheet(title)
    for i, w in enumerate(widths, 1): ws.column_dimensions[CL(i)].width = w
    ws.sheet_view.showGridLines = False
    return ws
def head(ws, r, cols):
    for i, c in enumerate(cols, 1):
        x = ws.cell(r, i, c); x.font = H; x.fill = HF; x.alignment = Alignment(wrap_text=True, vertical='center'); x.border = BOX
    ws.row_dimensions[r].height = 30
def put(ws, r, c, v, font=N, fmt=None, fill=None):
    x = ws.cell(r, c, v); x.font = font; x.border = BOX; x.alignment = WRAP
    if fmt: x.number_format = fmt
    if fill: x.fill = fill
    return x

# ---------------- Inputs ----------------
wi = wb.active; wi.title = 'Inputs'
for i, w in enumerate([46, 14, 12, 70], 1): wi.column_dimensions[CL(i)].width = w
wi.sheet_view.showGridLines = False
wi['A1'] = 'Residence 151 – MEP take-off inputs'; wi['A1'].font = T
wi['A2'] = 'Blue cells on a yellow fill are inputs: change them and every sheet recalculates. Black cells are formulas.'; wi['A2'].font = N
head(wi, 4, ['Input', 'Value', 'Unit', 'Basis / note'])
INP = [
    ('apts', 'Number of apartments', 10, 'no.', 'Ground + 4 floors × 2 apartments (from the 3D model)'),
    ('floors', 'Number of floors', 5, 'no.', 'Ground + 4'),
    ('fh', 'Floor-to-floor height', 3.2, 'm', 'From the 3D model'),
    ('v1', 'Single-phase voltage', 230, 'V', 'Egyptian LV network 220–230 V'),
    ('v3', 'Three-phase voltage', 400, 'V', '380–400 V'),
    ('pf', 'Power factor', 0.9, '', 'Design assumption'),
    ('w_wire', 'Waste – wires', 0.10, '', 'Offcuts, loops at boxes and DB'),
    ('w_cond', 'Waste – conduits', 0.10, '', ''),
    ('w_ppr', 'Waste – PPR supply pipes', 0.10, '', ''),
    ('w_upvc', 'Waste – UPVC drainage pipes', 0.10, '', ''),
    ('w_fit', 'Waste – fittings / small items', 0.05, '', ''),
    ('roll_w', 'Wire roll length', 100, 'm', 'El Sewedy rolls are 100 m'),
    ('roll_c16', 'Conduit roll 16 mm', 45, 'm', 'Typical corrugated roll (40–50 m)'),
    ('roll_c20', 'Conduit roll 20 mm', 40, 'm', 'Typical corrugated roll'),
    ('ppr_len', 'PPR pipe length', 4, 'm', 'Standard 4 m bar'),
    ('upvc_len', 'UPVC drainage pipe length', 6, 'm', 'El Sherif / similar 6 m bars (some 3 m)'),
    ('div_bld', 'Diversity – 10 apartments on the main incomer', 0.6, '', 'Typical for 10 dwellings; utility may apply its own figure'),
    ('lift_kw', 'Lift motor', 7.5, 'kW', 'Assumed 6–8 person MRL lift; confirm with lift supplier'),
    ('pump_kw', 'Water pump per apartment (at ground, after its own meter)', 0.37, 'kW', 'User: each apartment has its own meter and pump at ground. Assumed 0.5 HP each'),
    ('stack_conn', 'Ground pipe from each stack base to its inspection chamber (average)', 6, 'm', 'Assumed; measure on site'),
    ('pole_m', 'Service cable length from the street pole to the meter board', 15, 'm', 'User: connection from the pole beside the building. Confirm actual distance'),
    ('ext_drain', 'Pipe from each inspection chamber to the public sewer', 15, 'm', 'User: 2 inspection chambers, one each side of the building. Assumed length each; measure on site'),
]
NAME = {}
for i, (key, lab, val, unit, note) in enumerate(INP):
    r = 5 + i
    put(wi, r, 1, lab); x = put(wi, r, 2, val, BLUE, fill=YEL); put(wi, r, 3, unit); put(wi, r, 4, note)
    if isinstance(val, float) and val < 1 and key not in ('pf',): x.number_format = '0%'
    NAME[key] = f"Inputs!$B${r}"

# ---------------- Electrical – devices per apartment ----------------
we = sheet('Elec Devices (1 apt)', [18, 34, 10, 10, 12, 12, 40])
we['A1'] = 'Electrical devices – one apartment (unit A; unit B is a mirror)'; we['A1'].font = T
we['A2'] = 'Every wall carries at least one back box + frame (user rule). Switch boxes sit beside each room door; the DB is flush in the hallway wall at 1.60 m to centre. Heights (to finished floor): switches 1.30, sockets 0.40, kitchen worktop 1.10, bath/WC 1.40, heaters 1.80, AC 2.30.'
head(we, 4, ['Room', 'Device', 'Qty', 'Height (m)', 'Circuit', 'Modules', 'Note'])
RN = {'liv': 'Reception & dining', 'hall': 'Hallway / foyer', 'kit': 'Kitchen', 'wc': 'Guest WC', 'b1': 'Bedroom 1', 'b2': 'Bedroom 2', 'bath': 'Bathroom', 'b3': 'Master bedroom', 'ft': 'Front terrace', 'rt': 'Rear terrace'}
agg = collections.OrderedDict()
for q in D['points']:
    key = (q['room'], q['label'], q['h'], q['c'] or '—', q['mods'])
    agg[key] = agg.get(key, 0) + 1
r = 5
for (room, lab, h, c, mods), n in agg.items():
    put(we, r, 1, RN.get(room, room)); put(we, r, 2, lab); put(we, r, 3, n); put(we, r, 4, h, fmt='0.00'); put(we, r, 5, c); put(we, r, 6, mods or None); r += 1
we_last = r - 1

# ---------------- Box schedule (every wall box: what goes in its frame) ----------------
wb_ = sheet('Box Schedule (1 apt)', [7, 20, 34, 10, 10, 9, 9, 9, 9, 9, 9, 46])
wb_['A1'] = 'Box schedule – every wall box in one apartment and what goes in its frame'; wb_['A1'].font = T
wb_['A2'] = 'Box numbers match the tags in the 3D model (Electrical layer). Heights are to the centre of the box above finished floor. Blanks (سدادات) fill the unused modules of each frame.'
head(wb_, 4, ['Box', 'Room', 'Use', 'Height (m)', 'Frame (modules)', 'Switch 16 A', 'Socket 16 A', 'Socket 20 A', 'Switch 20/45 A', 'TV/SAT/DATA', 'Blanks', 'Contents'])
PN = {'switch': 'مفتاح', 'socket16': 'بريزة 16A', 'socket20': 'بريزة 20A', 'sw20': 'مفتاح 20A بلمبة', 'sw45': 'مفتاح 45A', 'tv': 'TV', 'sat': 'SAT', 'data': 'DATA', 'ip55': 'بريزة IP55', 'intercom': 'انتركم'}
r = 5
for q in D['points']:
    if not q.get('tag'): continue
    ct = q.get('content') or []
    cn = lambda *ks: sum(1 for x in ct if x in ks) or None
    put(wb_, r, 1, q['tag']); put(wb_, r, 2, RN.get(q['room'], q['room'])); put(wb_, r, 3, q['label']); put(wb_, r, 4, q['h'], fmt='0.00'); put(wb_, r, 5, q.get('cap') or None)
    put(wb_, r, 6, cn('switch')); put(wb_, r, 7, cn('socket16', 'ip55')); put(wb_, r, 8, cn('socket20')); put(wb_, r, 9, cn('sw20', 'sw45')); put(wb_, r, 10, cn('tv', 'sat', 'data')); put(wb_, r, 11, q.get('blanks') or None)
    put(wb_, r, 12, q.get('txt', '')); r += 1
bs0, bs1 = 5, r - 1
put(wb_, r, 3, 'Totals (one apartment)', B)
for col in 'FGHIJK': put(wb_, r, ord(col) - 64, f'=SUM({col}{bs0}:{col}{bs1})', B)
wb_.freeze_panes = 'A5'

# ---------------- Circuits & load ----------------
wc = sheet('Circuits & Load (1 apt)', [8, 42, 10, 10, 11, 13, 12, 12, 12, 12, 13, 11, 13])
wc['A1'] = 'Apartment circuits, cable lengths and load'; wc['A1'].font = T
wc['A2'] = 'Conduit and wire lengths: right-angle routing DB → points +15 % plus vertical drops (conservative – the 3D model draws the slab runs straight, as laid on site, so real lengths come out a little shorter). Phase = red, neutral = black, earth = yellow/green.'
head(wc, 4, ['Circuit', 'Description', 'Wire mm²', 'MCB (A)', 'Conduit mm', 'Conduit (m)', 'Phase (m)', 'Neutral (m)', 'Earth (m)', 'Switch legs (m)', 'Connected (W)', 'Demand factor', 'Demand (W)'])
r = 5
for c in A['circuits']:
    put(wc, r, 1, c['id']); put(wc, r, 2, c['name']); put(wc, r, 3, c['wire']); put(wc, r, 4, c['breaker']); put(wc, r, 5, c['conduit'])
    put(wc, r, 6, c['conduit_m'], fmt='0.0'); put(wc, r, 7, f'=F{r}', fmt='0.0'); put(wc, r, 8, f'=F{r}', fmt='0.0'); put(wc, r, 9, f'=F{r}', fmt='0.0')
    put(wc, r, 10, c['wires']['SW'], fmt='0.0'); put(wc, r, 11, c['load'], BLUE, fmt='#,##0', fill=YEL); put(wc, r, 12, c['df'], BLUE, fmt='0.00', fill=YEL)
    put(wc, r, 13, f'=K{r}*L{r}', fmt='#,##0'); r += 1
c0, c1 = 5, r - 1
put(wc, r, 2, 'Totals', B); put(wc, r, 6, f'=SUM(F{c0}:F{c1})', B, '0.0'); put(wc, r, 11, f'=SUM(K{c0}:K{c1})', B, '#,##0'); put(wc, r, 13, f'=SUM(M{c0}:M{c1})', B, '#,##0')
tot = r
r += 2
put(wc, r, 2, 'Apartment demand current (A)', B); put(wc, r, 13, f'=M{tot}/({NAME["v1"]}*{NAME["pf"]})', B, '0.0'); I_APT = f"'Circuits & Load (1 apt)'!$M${r}"; r += 1
put(wc, r, 2, 'Apartment main breaker (2-pole, A)', B); put(wc, r, 13, f'=IF(M{r-1}<=40,40,IF(M{r-1}<=50,50,IF(M{r-1}<=63,63,80)))', B); MAIN_APT = f"'Circuits & Load (1 apt)'!$M${r}"; r += 1
put(wc, r, 2, 'Apartment feeder (Cu PVC, L + N + E, mm² each)', B); put(wc, r, 13, f'=IF(M{r-2}<=40,10,IF(M{r-2}<=63,16,25))', B); FEED_MM = f"'Circuits & Load (1 apt)'!$M${r}"; r += 1
put(wc, r, 2, 'DB size: circuits + 25% spare → ways', B); put(wc, r, 13, f'=IF(ROUNDUP(COUNTA(A{c0}:A{c1})*1.25,0)+2<=16,16,24)', B); DBW = f"'Circuits & Load (1 apt)'!$M${r}"; r += 1
put(wc, r, 2, 'RCD 30 mA (2-pole) on bathroom, kitchen and terrace circuits', B); put(wc, r, 13, 2, BLUE, fill=YEL); RCD = f"'Circuits & Load (1 apt)'!$M${r}"
CIRC_RANGE = (c0, c1)

# wire sums by size (per apartment) for the order list
def wsum(mm, col):
    return f"SUMIF('Circuits & Load (1 apt)'!$C${c0}:$C${c1},{mm},'Circuits & Load (1 apt)'!${col}${c0}:${col}${c1})"
def csum(mm):
    return f"SUMIF('Circuits & Load (1 apt)'!$E${c0}:$E${c1},{mm},'Circuits & Load (1 apt)'!$F${c0}:$F${c1})"

# ---------------- Building electrical ----------------

# ---------------- Common areas: entrance, stairs, roof, lift, pumps (services meter) ----------------
CS = 'Common Areas'
wq = sheet(CS, [24, 44, 10, 10, 11, 10, 9, 44])
wq['A1'] = 'Common areas – entrance lobby, staircase, roof, lift and pumps (fed from the services meter at the entrance)'; wq['A1'].font = T
wq['A2'] = 'Levels follow Inputs (floors). Heights to box centre above finished floor. Blue cells on yellow are assumptions you can change.'
head(wq, 4, ['Location', 'Device', 'Qty per level', 'Levels', 'Total', 'Height (m)', 'Circuit', 'Note'])
FL = NAME['floors']
dev = [
    ('Entrance lobby', 'Ceiling downlight point (LED 15 W)', 4, 1, 'CEIL', 'C2', 'On the stair timer with the landings'),
    ('Entrance lobby', 'Illuminated push button (stair timer)', 1, 1, 1.30, 'C1', 'Inside the entrance door, lock side'),
    ('Entrance lobby', 'Socket 16 A (cleaning)', 1, 1, 0.40, 'C4', ''),
    ('Entrance lobby', 'Emergency light 3 h self-contained', 1, 1, 2.40, 'C5', 'Above the entrance door, unswitched supply'),
    ('Entrance façade', 'Wall / canopy light IP65 (LED 20 W)', 3, 1, 2.60, 'C3', 'Photocell controlled'),
    ('Entrance façade', 'Photocell sensor', 1, 1, 2.80, 'C3', ''),
    ('Entrance façade', 'Intercom door station (10 buttons) + electric lock', 1, 1, 1.50, 'C8', 'Beside the building door'),
    ('Meter room', 'Ceiling light point + switch', 1, 1, 1.30, 'C10', ''),
    ('Meter room', 'Socket 16 A', 1, 1, 0.40, 'C10', ''),
    ('Staircase (each floor)', 'Ceiling light point – floor landing', 1, '=' + FL, 'CEIL', 'C1', ''),
    ('Staircase (each floor)', 'Ceiling / wall light point – mid landing', 1, '=' + FL, 2.40, 'C1', 'Wall bracket on the half landing'),
    ('Staircase (each floor)', 'Illuminated push button (stair timer)', 1, '=' + FL, 1.30, 'C1', 'Between the two apartment doors'),
    ('Staircase (each floor)', 'Socket 16 A (cleaning)', 1, '=' + FL, 0.40, 'C4', ''),
    ('Staircase (each floor)', 'Emergency light 3 h self-contained', 1, '=' + FL, 2.40, 'C5', ''),
    ('Staircase (each floor)', 'Floor number sign light', 1, '=' + FL, 2.20, 'C5', 'Optional'),
    ('Roof', 'Stair-head light point + push button', 1, 1, 'CEIL', 'C9', ''),
    ('Roof', 'Bulkhead light IP65', 2, 1, 2.40, 'C9', 'Tanks / dish area'),
    ('Roof', 'Socket IP55 16 A', 1, 1, 0.40, 'C9', ''),
    ('Lift', 'Lift isolator 3P 32 A (in the services room / top floor)', 1, 1, 1.50, 'C6', 'Supplier confirms rating'),
    ('Lift', 'Pit light + socket set', 1, 1, 1.00, 'C6', 'Required by lift code'),
    ('Pump room', 'Light point + switch + socket', 1, 1, 1.30, 'C7', 'Pumps: see the Elec Building sheet (one per apartment)'),
]
r = 5; DEVROW = {}
for loc, item, q, lv, h, c, note in dev:
    put(wq, r, 1, loc); put(wq, r, 2, item); put(wq, r, 3, q, BLUE, fill=YEL); put(wq, r, 4, lv); put(wq, r, 5, f'=C{r}*D{r}')
    put(wq, r, 6, 'ceiling' if h == 'CEIL' else h, fmt='0.00'); put(wq, r, 7, c); put(wq, r, 8, note)
    DEVROW.setdefault(item, []).append(r); r += 1
d0, d1 = 5, r - 1
def DQ(*keys):
    rows = [x for k in keys for x in DEVROW[k]]
    return '+'.join(f"'{CS}'!$E${x}" for x in rows)
r += 1
put(wq, r, 1, 'Services DB circuits', B); r += 1
head(wq, r, ['Circuit', 'Description', 'Wire mm²', 'MCB (A)', 'Cores', 'Route (m)', 'Wire (m)', 'Load (W) / note']); r += 1
FH = NAME['fh']
circ = [
    ('C1', 'Stair landings lighting via staircase timer relay', 1.5, 10, 4, f'={FL}*{FH}+{FL}*6+6', f"=({DQ('Ceiling light point – floor landing','Ceiling / wall light point – mid landing')})*15", 'L, N, E + push-button control core'),
    ('C2', 'Entrance lobby lighting', 1.5, 10, 3, 20, f"=({DQ('Ceiling downlight point (LED 15 W)')})*15", ''),
    ('C3', 'Façade / canopy lighting (photocell + contactor)', 1.5, 10, 3, 25, f"=({DQ('Wall / canopy light IP65 (LED 20 W)')})*20", ''),
    ('C4', 'Lobby + landing cleaning sockets (RCD 30 mA)', 2.5, 16, 3, f'={FL}*{FH}+{FL}*4+8', 1000, 'Diversity applied in Building sheet'),
    ('C5', 'Emergency lights + floor signs (unswitched)', 1.5, 10, 3, f'={FL}*{FH}+{FL}*5+8', f"=({DQ('Emergency light 3 h self-contained','Floor number sign light')})*8", ''),
    ('C6', 'Lift (3-phase) – 5-core cable in 32 mm conduit', 6, 32, 5, f'={FL}*{FH}+10', f'={NAME["lift_kw"]}*1000', 'Lift supplier confirms cable and breaker'),
    ('C7', 'Pump room light + socket (the pumps run on each apartment meter)', 2.5, 16, 3, 10, 300, ''),
    ('C8', 'Intercom PSU, door lock, TV/SAT amplifier', 2.5, 16, 3, f'={FL}*{FH}+10', 300, ''),
    ('C9', 'Roof lighting and socket', 2.5, 16, 3, f'={FL}*{FH}+20', 600, ''),
    ('C10', 'Meter room light and socket', 2.5, 16, 3, 8, 300, ''),
]
q0 = r
for cid, desc, mm, mcb, cores, route, load, note in circ:
    put(wq, r, 1, cid); put(wq, r, 2, desc); put(wq, r, 3, mm); put(wq, r, 4, mcb); put(wq, r, 5, cores)
    put(wq, r, 6, route, BLUE if isinstance(route, int) else N, '0.0', YEL if isinstance(route, int) else None); put(wq, r, 7, f'=F{r}*E{r}', fmt='0.0')
    x = put(wq, r, 8, load, fmt='#,##0'); r += 1
q1 = r - 1
put(wq, r, 2, 'Totals', B); put(wq, r, 6, f'=SUM(F{q0}:F{q1})', B, '0.0'); put(wq, r, 8, f'=SUM(H{q0}:H{q1})', B, '#,##0'); CTOT = r; r += 1
COMMON_LIGHT_KW = f"=SUM('{CS}'!$H${q0}:$H${q0+2},'{CS}'!$H${q0+4})/1000"
COMMON_OTHER_KW = f"=SUM('{CS}'!$H${q0+3},'{CS}'!$H${q0+7}:$H${q0+9})/1000"
def CW(mm): return f"SUMIF('{CS}'!$C${q0}:$C${q1},{mm},'{CS}'!$G${q0}:$G${q1})"
COND_COMMON = f"'{CS}'!$F${CTOT}"
r += 1
put(wq, r, 1, 'Services DB', B); r += 1
for t in ['Services DB 3-phase 12-way (10 circuits + 2 spare), beside the meter board in the entrance.',
          'Incomer: 3-phase services meter → MCCB/MCB 4P 40 A → services DB. RCD 30 mA on C4, C9, C10.',
          'Staircase timer relay (3 min) for C1 + C2 with illuminated push buttons on every landing; contactor + photocell for C3.']:
    put(wq, r, 1, t); wq.merge_cells(start_row=r, start_column=1, end_row=r, end_column=8); r += 1
r += 1
put(wq, r, 1, 'Main supply at the entrance (feeds every apartment)', B); r += 1
for t in ['1. Street pole → underground 4-core Cu/XLPE service cable (size on the Elec Building sheet) in a sleeve under the pavement → cut-out / main MCCB 4P in the meter room at the entrance.',
          '2. Main MCCB → copper busbar of the meter board → 10 single-phase pre-paid apartment meters (phases shared L1/L2/L3 as 4/3/3) + 1 three-phase services meter.',
          '3. After each apartment meter: 2P breaker (rating per Circuits sheet) → feeder L + N + E in its own 32 mm conduit up the riser shaft in the stair core → apartment DB in the hallway.',
          '4. After the services meter: 4P breaker → services DB above (entrance, stairs, roof, lift, pumps).',
          '5. Main earth bar in the meter room: 2 copper earth rods + 25 mm² bare copper; every feeder carries its earth core.',
          '6. Ground-floor apartments take the shortest feeders; the riser lengths per floor are on the Elec Building sheet.']:
    put(wq, r, 1, t); wq.merge_cells(start_row=r, start_column=1, end_row=r, end_column=8); wq.row_dimensions[r].height = 30; r += 1

wbld = sheet('Elec Building', [44, 12, 12, 14, 16, 46])
wbld['A1'] = 'Building electrical – service, meters, risers and common services'; wbld['A1'].font = T
head(wbld, 3, ['Item', 'Qty', 'kW each', 'Total kW', 'Factor', 'Note'])
r = 4
loads = [('Apartments (demand each × number × diversity)', f'={NAME["apts"]}', f"='Circuits & Load (1 apt)'!$M${tot}/1000", '='+NAME['div_bld'], 'Diversity from Inputs'),
         ('Lift', 1, f'={NAME["lift_kw"]}', 1, 'Assumed MRL lift'),
         ('Water pumps – one per apartment (on each apartment meter)', f'={NAME["apts"]}', f'={NAME["pump_kw"]}', 0.5, 'Not all run together'),
         ('Common lighting: stairs, lobby, façade, emergency (Common Areas sheet)', 1, COMMON_LIGHT_KW, 1, 'From the Common Areas sheet'),
         ('Common sockets, intercom, roof, meter room (Common Areas sheet)', 1, COMMON_OTHER_KW, 0.5, 'From the Common Areas sheet')]
l0 = r
for lab, q, kw, fct, note in loads:
    put(wbld, r, 1, lab); put(wbld, r, 2, q); put(wbld, r, 3, kw, fmt='0.00'); put(wbld, r, 4, f'=B{r}*C{r}', fmt='0.00'); put(wbld, r, 5, fct, fmt='0.00'); put(wbld, r, 6, note)
    wbld.cell(r, 7, f'=D{r}*E{r}').number_format = '0.00'; r += 1
l1 = r - 1
put(wbld, r, 1, 'Building maximum demand (kW)', B); put(wbld, r, 4, f'=SUM(G{l0}:G{l1})', B, '0.0'); md = r; r += 1
put(wbld, r, 1, 'Main incomer current, 3-phase (A)', B); put(wbld, r, 4, f'=D{md}*1000/(SQRT(3)*{NAME["v3"]}*{NAME["pf"]})', B, '0.0'); ib = r; r += 1
put(wbld, r, 1, 'Main incomer breaker MCCB 4P (A)', B); put(wbld, r, 4, f'=IF(D{ib}<=100,100,IF(D{ib}<=125,125,IF(D{ib}<=160,160,200)))', B); r += 1
put(wbld, r, 1, 'Service cable Cu/XLPE 4-core (mm²), pole → meter board', B); put(wbld, r, 4, f'=IF(D{ib}<=100,35,IF(D{ib}<=125,50,IF(D{ib}<=160,70,95)))', B)
put(wbld, r, 6, 'Final size and protection are set by the electricity distribution company on the connection approval'); SVC = f"'Elec Building'!$D${r}"; r += 1
put(wbld, r, 1, 'Services meter (3-phase) + services DB', B); put(wbld, r, 6, 'Lift, common lighting, intercom, pump room light'); r += 2
wbld.cell(3, 7, 'Demand kW').font = B
# risers
put(wbld, r, 1, 'Risers – apartment feeders (meter board at ground → riser shaft in core → apartment DB)', B); r += 1
head(wbld, r, ['Floor', 'Apartments', 'Feeder length each (m)', 'Feeder mm²', 'Total cable (m, 3 cores)', 'Route']); r += 1
f0 = r
for f, L in enumerate(D['feeders']):
    put(wbld, r, 1, ['Ground', 'First', 'Second', 'Third', 'Fourth'][f]); put(wbld, r, 2, 2); put(wbld, r, 3, L, fmt='0.0'); put(wbld, r, 4, f'={FEED_MM}')
    put(wbld, r, 5, f'=B{r}*C{r}*3', fmt='0.0'); put(wbld, r, 6, 'Meter board → 32 mm heavy PVC conduit in the core shaft → hallway DB'); r += 1
f1 = r - 1
put(wbld, r, 1, 'Feeder total (m of single-core)', B); put(wbld, r, 5, f'=SUM(E{f0}:E{f1})', B, '0.0'); FEED_TOT = f"'Elec Building'!$E${r}"; r += 1
put(wbld, r, 1, 'Riser conduit 32 mm (m)', B); put(wbld, r, 5, f'=SUM(C{f0}:C{f1})*2', B, '0.0'); FEED_COND = f"'Elec Building'!$E${r}"; r += 2
put(wbld, r, 1, 'Connection arrangement', B); r += 1
for t in ['Street pole → underground service cable (sleeved under the pavement) → main meter room at the ground-floor entrance.',
          'Meter board: 10 single-phase pre-paid apartment meters + 1 three-phase services meter, each with its own outgoing breaker.',
          'One vertical riser shaft in the stair core next to the lobby; each apartment feeder rises in its own 32 mm conduit and enters the apartment DB in the hallway.',
          'Separate low-voltage riser (32 mm × 2) for intercom, TV/SAT and data cables.',
          'Earthing: 2 copper earth rods + 25 mm² bare copper to the main earth bar in the meter room; earth core runs with every feeder.']:
    put(wbld, r, 1, t); wbld.merge_cells(start_row=r, start_column=1, end_row=r, end_column=6); r += 1

# ---------------- Plumbing apartment ----------------
wp = sheet('Plumbing (1 apt)', [40, 14, 11, 11, 12, 11, 26])
wp['A1'] = 'Plumbing – one apartment (lengths measured on the routed pipes in the 3D model)'; wp['A1'].font = T
wp['A2'] = 'Supply PPR: 25 mm PN20 main, 20 mm PN20 cold / PN25 hot branches – in the floor screed, rising in the wall to each outlet. Drainage UPVC: 50 mm fixtures → floor trap, 75 mm floor trap → stack, 110 mm WCs → stack.'
head(wp, 4, ['Fixture', 'Room', 'Cold (m)', 'Hot (m)', 'Drain Ø (mm)', 'Drain (m)', 'Discharges to'])
RNX = dict(RN); RNX.update({'wc': 'Guest WC', 'kit': 'Kitchen', 'bath': 'Bathroom'})
def dest(t):
    if not t: return None
    return 'Floor trap – ' + RNX[t[5:]] if t.startswith('trap:') else 'Stack ' + t
r = 5
put(wp, r, 1, 'Cold main: inlet valve → hallway trunk → 3 room manifolds'); put(wp, r, 2, 'Hallway'); put(wp, r, 3, A['plumbing']['geo']['main_m']); r += 1
for fx in A['plumbing']['fixtures']:
    put(wp, r, 1, fx['name']); put(wp, r, 2, RNX.get(fx['room'], fx['room'])); put(wp, r, 3, fx.get('cold_m')); put(wp, r, 4, fx.get('hot_m'))
    put(wp, r, 5, fx.get('drain')); put(wp, r, 6, fx.get('drain_m')); put(wp, r, 7, dest(fx.get('to'))); r += 1
p0, p1 = 5, r - 1
put(wp, r, 1, 'Totals (m)', B); put(wp, r, 3, f'=SUM(C{p0}:C{p1})', B, '0.0'); put(wp, r, 4, f'=SUM(D{p0}:D{p1})', B, '0.0'); pt = r; r += 1
for dd in (50, 75, 110):
    put(wp, r, 5, dd, B); put(wp, r, 6, f'=SUMIF(E{p0}:E{p1},{dd},F{p0}:F{p1})', B, '0.0'); put(wp, r, 7, f'Total UPVC {dd} mm (m)'); r += 1
COLD = f"'Plumbing (1 apt)'!$C${pt}"; HOT = f"'Plumbing (1 apt)'!$D${pt}"


# ---------------- Plumbing fittings schedule ----------------
wf = sheet('Plumbing Fittings (1 apt)', [36, 46, 16, 9, 54])
wf['A1'] = 'Plumbing fittings, valves and sizes – one apartment (every piece the plumber needs for the rough-in)'; wf['A1'].font = T
wf['A2'] = 'Supply PPR: cold PN20, hot PN25 – 25 mm main, 20 mm branches. Drainage UPVC: 110 mm WCs and stacks, 50 mm everything else. Quantities are rule-based (see Rule) – adjust the blue cells if the site route differs.'
head(wf, 4, ['Where', 'Item', 'Size', 'Qty', 'Rule'])
r = 5
for x in A['plumbing']['fittings']:
    put(wf, r, 1, x['where']); put(wf, r, 2, x['item']); put(wf, r, 3, x['size']); put(wf, r, 4, x['qty'], BLUE, '0.0' if isinstance(x['qty'], float) and x['qty'] % 1 else '0', YEL); put(wf, r, 5, x['rule']); r += 1
f0, f1 = 5, r - 1
r += 1; put(wf, r, 1, 'Summary – totals per item and size (one apartment)', B); r += 1
head(wf, r, ['Item', '', 'Size', 'Qty', 'Unit']); r += 1
seen = []
for x in A['plumbing']['fittings']:
    k = (x['item'], x['size'])
    if k not in seen: seen.append(k)
FITROW = {}
for it, sz in seen:
    put(wf, r, 1, it); put(wf, r, 3, sz)
    put(wf, r, 4, f'=SUMIFS($D${f0}:$D${f1},$B${f0}:$B${f1},A{r},$C${f0}:$C${f1},C{r})', fmt='0.0'); put(wf, r, 5, 'm' if it.startswith(('PPR pipe', 'UPVC drain pipe')) else 'pcs')
    FITROW[(it, sz)] = f"'Plumbing Fittings (1 apt)'!$D${r}"; r += 1
wf.freeze_panes = 'A5'
def FR(*keys): return '=' + '+'.join(FITROW[k] for k in keys if k in FITROW) if any(k in FITROW for k in keys) else 0

# ---------------- Catalogue & prices ----------------
wk = sheet('Catalogue & Prices', [34, 22, 16, 14, 16, 26, 60])
wk['A1'] = 'Brands, catalogue codes and prices'; wk['A1'].font = T
wk['A2'] = 'Official price = manufacturer website list price (VAT incl.), checked 3 Dec 2026. Left blank where no official list was found. Market reference = dealer list, for comparison only.'
head(wk, 4, ['Item', 'Brand', 'Code', 'Official price (EGP)', 'Market ref. (EGP)', 'Market source / date', 'Catalogue / source link'])
CAT = [
    ('Wire 1.5 mm² Cu PVC, 100 m roll', 'El Sewedy Electric', 'H07V-U/R 1.5', None, 1263.85, 'prices2day dealer list, 16 Jan 2026', 'https://www.elsewedyelectric.com/en/products/cables-and-wires/'),
    ('Wire 2.5 mm² Cu PVC, 100 m roll', 'El Sewedy Electric', 'H07V-U/R 2.5', None, 2047.21, 'prices2day dealer list, 16 Jan 2026', 'https://www.elsewedyelectric.com/en/products/cables-and-wires/'),
    ('Wire 4 mm² Cu PVC, 100 m roll', 'El Sewedy Electric', 'H07V-R 4', None, 3180.19, 'prices2day dealer list, 16 Jan 2026', 'https://www.elsewedyelectric.com/en/products/cables-and-wires/'),
    ('Wire 6 mm² Cu PVC, 100 m roll', 'El Sewedy Electric', 'H07V-R 6', None, 4788.05, 'prices2day dealer list, 16 Jan 2026', 'https://www.elsewedyelectric.com/en/products/cables-and-wires/'),
    ('Wire 10 mm² Cu PVC, 100 m roll', 'El Sewedy Electric', 'H07V-R 10', None, 7866.34, 'prices2day dealer list, 16 Jan 2026', 'https://www.elsewedyelectric.com/en/products/cables-and-wires/'),
    ('Wire 16 mm² Cu PVC, 100 m roll', 'El Sewedy Electric', 'H07V-R 16', None, 12590.82, 'prices2day dealer list, 16 Jan 2026', 'https://www.elsewedyelectric.com/en/products/cables-and-wires/'),
    ('Service cable 4-core Cu/XLPE/PVC (per m)', 'El Sewedy Electric', '0.6/1 kV', None, None, '', 'https://www.elsewedyelectric.com/en/products/cables-and-wires/'),
    ('Switch 1-way 16 A (J series)', 'Venus Electric', 'J97.1B', 127, None, '', 'https://www.venus-electric.net/Category.aspx?id=nIeLgcfwkHs%3D'),
    ('Socket schuko 16 A with shutters (J)', 'Venus Electric', 'J16', 131, None, '', 'https://www.venus-electric.net/Category.aspx?id=B3jp1yo%2bdQ4%3d'),
    ('Socket schuko 20 A with cover (AC / dedicated)', 'Venus Electric', 'J20', 175, None, '', 'https://www.venus-electric.net/Category.aspx?id=B3jp1yo%2bdQ4%3d'),
    ('Switch 20 A with lamp (water heater)', 'Venus Electric', 'J97.20A', 151, None, '', 'https://www.venus-electric.net/Category.aspx?id=nIeLgcfwkHs%3D'),
    ('Switch 45 A with lamp (AC isolator)', 'Venus Electric', 'J97.45A', 445, None, '', 'https://www.venus-electric.net/Category.aspx?id=nIeLgcfwkHs%3D'),
    ('Satellite socket', 'Venus Electric', 'JB71', 50, None, '', 'https://www.venus-electric.net/Category.aspx?id=B3jp1yo%2bdQ4%3d'),
    ('Data socket CAT6', 'Venus Electric', 'RG6 (CAT6)', 197, None, '', 'https://www.venus-electric.net/Category.aspx?id=B3jp1yo%2bdQ4%3d'),
    ('Doorbell push', 'Venus Electric', 'JB97.3', 56, None, '', 'https://www.venus-electric.net/Category.aspx?id=nIeLgcfwkHs%3D'),
    ('Frame / chassis J (3 modules)', 'Venus Electric', 'SJ2', 18, None, '', 'https://www.venus-electric.net/Category.aspx?id=%2fj8Cn1o5URE%3d'),
    ('Frame / chassis J quad (4 modules)', 'Venus Electric', 'J quad', 57, None, '', 'https://www.venus-electric.net/Category.aspx?id=%2fj8Cn1o5URE%3d'),
    ('Blank module (سدادة)', 'Venus Electric', '', None, None, '', 'https://www.venus-electric.net/Category.aspx?id=KuDwvvj3vgA%3d'),
    ('Cover plate (وش) for frame', 'Venus Electric', '', None, None, '', 'https://www.venus-electric.net/Category.aspx?id=KuDwvvj3vgA%3d'),
    ('Apartment DB 16-way flush', 'Venus Electric', 'V10 16-way', 933, None, '', 'https://www.venus-electric.net/Category.aspx?id=CL0HrA5TmAg%3d'),
    ('Apartment DB 24-way with MCB', 'Venus Electric', 'V11-SNN 24-way', 4164, None, '', 'https://www.venus-electric.net/Category.aspx?id=CL0HrA5TmAg%3d'),
    ('Earth-leakage breaker 30 mA 2P 40 A', 'Venus Electric', 'V08LN 40A', 2358, None, '', 'https://www.venus-electric.net/Category.aspx?id=I3mBd3a7qhk%3d'),
    ('MCB 1P 10/16/20/25 A', 'Schneider / ABB / Venus', '', None, None, '', ''),
    ('Back box single (علبة مفرد)', 'local (e.g. Magic)', '', None, None, '', ''),
    ('Corrugated conduit 16/20 mm', 'local (e.g. Aladdin / Mostafa Mahmoud)', '', None, None, '', ''),
    ('Heavy PVC conduit 32 mm', 'El Sherif', '', None, None, '', ''),
    ('PPR pipe PN20 / PN25 + fittings', 'BR Banninger', 'G8200', None, None, '', 'https://www.banninger.com.eg/'),
    ('UPVC drainage pipe 50/110/160 mm + fittings', 'El Sherif Plastic', 'white 4 mm', None, None, '', 'https://elsherif.com/'),
    ('Floor trap / gully (جاليتراب)', 'El Sherif / Banninger', '', None, None, '', ''),
]
r = 5; PRICE = {}
for it in CAT:
    put(wk, r, 1, it[0]); put(wk, r, 2, it[1]); put(wk, r, 3, it[2]); put(wk, r, 4, it[3], BLUE, '#,##0.00', YEL); put(wk, r, 5, it[4], fmt='#,##0.00'); put(wk, r, 6, it[5])
    c = put(wk, r, 7, it[6])
    if it[6]: c.hyperlink = it[6]; c.font = Font(name=F, color='0563C1', underline='single')
    PRICE[it[0]] = f"'Catalogue & Prices'!$D${r}"; r += 1

# ---------------- Order list ----------------
wo = sheet('Order List', [10, 44, 8, 12, 9, 12, 9, 12, 12, 13, 14, 26])
wo['A1'] = 'Order list – whole building (apartments × count + building items + waste)'; wo['A1'].font = T
wo['A2'] = 'Accuracy target about 90 %. Quantities in purchase units (rolls / bars / pieces). Amount fills only where an official price exists.'
head(wo, 4, ['Section', 'Item', 'Unit', 'Per apt', 'Apts', 'Building', 'Waste', 'Net total', 'Order qty', 'Unit price (EGP)', 'Amount (EGP)', 'Brand'])
CNT = A['counts']
rows = []
def R(sec, item, unit, per_apt, bld, waste, order, price=None, brand=''):
    rows.append((sec, item, unit, per_apt, bld, waste, order, price, brand))
apts = NAME['apts']
# electrical
R('Elec', 'Wire 1.5 mm² – phase red', 'm', f"={wsum(1.5,'G')}+{wsum(1.5,'J')}", 0, 'w_wire', 'roll', 'Wire 1.5 mm² Cu PVC, 100 m roll', 'El Sewedy')
R('Elec', 'Wire 1.5 mm² – neutral black', 'm', f"={wsum(1.5,'H')}", 0, 'w_wire', 'roll', 'Wire 1.5 mm² Cu PVC, 100 m roll', 'El Sewedy')
R('Elec', 'Wire 1.5 mm² – earth yellow/green', 'm', f"={wsum(1.5,'I')}", 0, 'w_wire', 'roll', 'Wire 1.5 mm² Cu PVC, 100 m roll', 'El Sewedy')
R('Elec', 'Wire 2.5 mm² – phase red', 'm', f"={wsum(2.5,'G')}", 0, 'w_wire', 'roll', 'Wire 2.5 mm² Cu PVC, 100 m roll', 'El Sewedy')
R('Elec', 'Wire 2.5 mm² – neutral black', 'm', f"={wsum(2.5,'H')}", 0, 'w_wire', 'roll', 'Wire 2.5 mm² Cu PVC, 100 m roll', 'El Sewedy')
R('Elec', 'Wire 2.5 mm² – earth yellow/green', 'm', f"={wsum(2.5,'I')}", 0, 'w_wire', 'roll', 'Wire 2.5 mm² Cu PVC, 100 m roll', 'El Sewedy')
R('Elec', 'Wire 4 mm² – phase red', 'm', f"={wsum(4,'G')}", 0, 'w_wire', 'roll', 'Wire 4 mm² Cu PVC, 100 m roll', 'El Sewedy')
R('Elec', 'Wire 4 mm² – neutral black', 'm', f"={wsum(4,'H')}", 0, 'w_wire', 'roll', 'Wire 4 mm² Cu PVC, 100 m roll', 'El Sewedy')
R('Elec', 'Wire 4 mm² – earth yellow/green', 'm', f"={wsum(4,'I')}", 0, 'w_wire', 'roll', 'Wire 4 mm² Cu PVC, 100 m roll', 'El Sewedy')
R('Elec', 'Feeder wire (size per Circuits sheet) – L + N + E, all apartments', 'm', 0, f'={FEED_TOT}', 'w_wire', 'roll', None, 'El Sewedy')
R('Elec', 'Corrugated conduit 16 mm (lighting & sockets)', 'm', f"={csum(16)}", 0, 'w_cond', 'roll16', 'Corrugated conduit 16/20 mm')
R('Elec', 'Corrugated conduit 20 mm (AC, heaters, oven)', 'm', f"={csum(20)}", 0, 'w_cond', 'roll20', 'Corrugated conduit 16/20 mm')
R('Elec', 'Heavy PVC conduit 32 mm (risers)', 'm', 0, f'={FEED_COND}+40', 'w_cond', 'm', 'Heavy PVC conduit 32 mm')
R('Elec', 'Back box single (علبة مفرد) – 3 modules', 'pcs', A['boxes'].get('single', 0), 40, 'w_fit', 'pcs', 'Back box single (علبة مفرد)')
R('Elec', 'Back box large (quad) – 4 modules', 'pcs', A['boxes'].get('quad', 0), 0, 'w_fit', 'pcs', None)
R('Elec', 'Back box large – 6 modules (hallway 6-gang)', 'pcs', A['boxes'].get('six', 0), 0, 'w_fit', 'pcs', None)
R('Elec', 'Frame / chassis 6 modules', 'pcs', A['boxes'].get('six', 0), 0, 'w_fit', 'pcs', None, 'Venus')
R('Elec', 'Frame / chassis 3 modules (شاسيه)', 'pcs', A['boxes'].get('single', 0), 40, 'w_fit', 'pcs', 'Frame / chassis J (3 modules)', 'Venus')
R('Elec', 'Frame / chassis quad', 'pcs', A['boxes'].get('quad', 0), 0, 'w_fit', 'pcs', 'Frame / chassis J quad (4 modules)', 'Venus')
R('Elec', 'Blank module (سدادة)', 'pcs', CNT.get('Blank module (سدادة)', 0), 20, 'w_fit', 'pcs', 'Blank module (سدادة)', 'Venus')
R('Elec', 'Cover plate (وش)', 'pcs', sum(A['boxes'].values()), 40, 'w_fit', 'pcs', 'Cover plate (وش) for frame', 'Venus')
R('Elec', 'Ceiling light box (octagonal)', 'pcs', A['ceiling_boxes'], 32, 'w_fit', 'pcs', None)
R('Elec', 'Junction box (علبة تقسيم)', 'pcs', A['junction_boxes'], 10, 'w_fit', 'pcs', None)
R('Elec', 'Switch 1-way 16 A', 'pcs', CNT.get('1-way switch piece 16 A', 0), 0, 'w_fit', 'pcs', 'Switch 1-way 16 A (J series)', 'Venus')
R('Elec', 'Socket schuko 16 A', 'pcs', CNT.get('Schuko socket 16 A with shutters', 0), 4, 'w_fit', 'pcs', 'Socket schuko 16 A with shutters (J)', 'Venus')
R('Elec', 'Socket weatherproof IP55 (terraces)', 'pcs', CNT.get('Weatherproof socket IP55 16 A', 0), 2, 'w_fit', 'pcs', None)
R('Elec', 'AC outlet 20 A (with cover)', 'pcs', CNT.get('AC outlet 20 A + 25 A isolator', 0), 0, 'w_fit', 'pcs', 'Socket schuko 20 A with cover (AC / dedicated)', 'Venus')
R('Elec', 'AC isolator switch 45 A', 'pcs', CNT.get('AC outlet 20 A + 25 A isolator', 0), 0, 'w_fit', 'pcs', 'Switch 45 A with lamp (AC isolator)', 'Venus')
R('Elec', 'Dedicated outlet 20 A (fridge, washer, dishwasher, oven, heaters)', 'pcs', CNT.get('Dedicated outlet 16/20 A (with DP switch for heaters)', 0), 0, 'w_fit', 'pcs', 'Socket schuko 20 A with cover (AC / dedicated)', 'Venus')
R('Elec', 'Heater switch 20 A with lamp', 'pcs', 2, 0, 'w_fit', 'pcs', 'Switch 20 A with lamp (water heater)', 'Venus')
R('Elec', 'TV socket', 'pcs', CNT.get('TV coax socket', 0), 0, 'w_fit', 'pcs', None, 'Venus')
R('Elec', 'Satellite socket', 'pcs', CNT.get('SAT socket', 0), 0, 'w_fit', 'pcs', 'Satellite socket', 'Venus')
R('Elec', 'Data socket CAT6', 'pcs', CNT.get('DATA socket CAT6', 0), 0, 'w_fit', 'pcs', 'Data socket CAT6', 'Venus')
R('Elec', 'Coax RG6 + CAT6 cable (each)', 'm', A['lv_m'], 60, 'w_wire', 'm', None)
R('Elec', 'Doorbell push + bell', 'set', 1, 0, 'w_fit', 'pcs', 'Doorbell push', 'Venus')
R('Elec', 'Intercom handset (apartment)', 'pcs', 1, 0, 'w_fit', 'pcs', None)
R('Elec', 'Intercom door station (10 buttons) + PSU + electric lock', 'set', 0, 1, 'w_fit', 'pcs', None)
R('Elec', 'Apartment DB 24-way flush enclosure (size per Circuits sheet)', 'pcs', 1, 0, 'w_fit', 'pcs', None, 'Venus')
R('Elec', 'MCB 1P (10/16/20/25 A) – one per circuit', 'pcs', f"=COUNTA('Circuits & Load (1 apt)'!$A${c0}:$A${c1})", 12, 'w_fit', 'pcs', 'MCB 1P 10/16/20/25 A')
R('Elec', 'Main MCB 2P apartment (rating per Circuits sheet)', 'pcs', 1, 0, 'w_fit', 'pcs', None)
R('Elec', 'RCD 30 mA 2P 40 A', 'pcs', f'={RCD}', 1, 'w_fit', 'pcs', 'Earth-leakage breaker 30 mA 2P 40 A', 'Venus')
R('Elec', 'Meter board: 10 × 1-ph + 1 × 3-ph meter positions', 'set', 0, 1, 'w_fit', 'pcs', None)
R('Elec', 'Main MCCB 4P (rating per Building sheet)', 'pcs', 0, 1, 'w_fit', 'pcs', None)
R('Elec', 'Service cable 4-core Cu/XLPE (size per Building sheet)', 'm', 0, f'={NAME["pole_m"]}+5', 'w_wire', 'm', 'Service cable 4-core Cu/XLPE/PVC (per m)', 'El Sewedy')
R('Elec', 'Services DB 3-phase 12-way + 4P 40 A incomer', 'set', 0, 1, 'w_fit', 'pcs', None)
R('Elec', 'Staircase timer relay + contactor + photocell', 'set', 0, 1, 'w_fit', 'pcs', None)
R('Elec', 'Common: illuminated push buttons (stairs, lobby, roof)', 'pcs', 0, '=' + DQ('Illuminated push button (stair timer)', 'Stair-head light point + push button'), 'w_fit', 'pcs', None, 'Venus')
R('Elec', 'Common: ceiling / wall light points', 'pcs', 0, '=' + DQ('Ceiling downlight point (LED 15 W)', 'Ceiling light point – floor landing', 'Ceiling / wall light point – mid landing', 'Stair-head light point + push button', 'Ceiling light point + switch'), 'w_fit', 'pcs', None)
R('Elec', 'Common: façade / bulkhead lights IP65', 'pcs', 0, '=' + DQ('Wall / canopy light IP65 (LED 20 W)', 'Bulkhead light IP65'), 'w_fit', 'pcs', None)
R('Elec', 'Common: sockets 16 A (lobby, landings, meter room)', 'pcs', 0, '=' + DQ('Socket 16 A (cleaning)', 'Socket 16 A'), 'w_fit', 'pcs', 'Socket schuko 16 A with shutters (J)', 'Venus')
R('Elec', 'Common: socket IP55 (roof)', 'pcs', 0, '=' + DQ('Socket IP55 16 A'), 'w_fit', 'pcs', None)
R('Elec', 'Common: emergency lights 3 h', 'pcs', 0, '=' + DQ('Emergency light 3 h self-contained'), 'w_fit', 'pcs', None)
R('Elec', 'Common: floor number sign lights', 'pcs', 0, '=' + DQ('Floor number sign light'), 'w_fit', 'pcs', None)
R('Elec', 'Common: back boxes + frames + covers', 'pcs', 0, '=' + DQ('Illuminated push button (stair timer)', 'Socket 16 A (cleaning)', 'Socket 16 A'), 'w_fit', 'pcs', None)
R('Elec', 'Common wiring 1.5 mm² (L/N/E/control, all colours)', 'm', 0, '=' + CW(1.5), 'w_wire', 'roll', 'Wire 1.5 mm² Cu PVC, 100 m roll', 'El Sewedy')
R('Elec', 'Common wiring 2.5 mm² (all colours)', 'm', 0, '=' + CW(2.5), 'w_wire', 'roll', 'Wire 2.5 mm² Cu PVC, 100 m roll', 'El Sewedy')
R('Elec', 'Lift cable 5 × 6 mm² (or per lift supplier)', 'm', 0, '=' + CW(6) + '/5', 'w_wire', 'm', None, 'El Sewedy')
R('Elec', 'Common conduit 20 mm (stairs, lobby, roof)', 'm', 0, '=' + COND_COMMON, 'w_cond', 'roll20', 'Corrugated conduit 16/20 mm')
R('Elec', 'Pump outlet 20 A + isolator in the pump room (one per apartment)', 'pcs', 0, f'={NAME["apts"]}', 'w_fit', 'pcs', None)
R('Elec', 'MCB 2P 16 A for each pump at the meter board (after its apartment meter)', 'pcs', 0, f'={NAME["apts"]}', 'w_fit', 'pcs', None)
R('Elec', 'Pump wiring 2.5 mm² (L+N+E) meter board → pump room', 'm', 0, f'={NAME["apts"]}*3*10', 'w_wire', 'roll', 'Wire 2.5 mm² Cu PVC, 100 m roll', 'El Sewedy')
R('Elec', 'Lift isolator 3P 32 A + pit light/socket set', 'set', 0, 1, 'w_fit', 'pcs', None)
R('Elec', 'Earth rod copper 2.4 m + 25 mm² bare Cu 20 m + earth bar', 'set', 0, 1, 'w_fit', 'pcs', None)
# plumbing
PIPES = [(('PPR pipe cold main', '25 mm PN20'), 'PPR pipe 25 mm PN20 – cold main', 'w_ppr', 'PPR pipe PN20 / PN25 + fittings', 'BR Banninger'),
         (('PPR pipe cold', '20 mm PN20'), 'PPR pipe 20 mm PN20 – cold branches', 'w_ppr', 'PPR pipe PN20 / PN25 + fittings', 'BR Banninger'),
         (('PPR pipe hot', '20 mm PN25'), 'PPR pipe 20 mm PN25 – hot', 'w_ppr', 'PPR pipe PN20 / PN25 + fittings', 'BR Banninger'),
         (('UPVC drain pipe', '50 mm'), 'UPVC pipe 50 mm – basins, sinks, shower, machines', 'w_upvc', 'UPVC drainage pipe 50/110/160 mm + fittings', 'El Sherif'),
         (('UPVC drain pipe', '75 mm'), 'UPVC pipe 75 mm – floor traps to stack', 'w_upvc', 'UPVC drainage pipe 50/110/160 mm + fittings', 'El Sherif'),
         (('UPVC drain pipe', '110 mm'), 'UPVC pipe 110 mm – WCs to stack', 'w_upvc', 'UPVC drainage pipe 50/110/160 mm + fittings', 'El Sherif')]
for key, lab, wst, cat, brand in PIPES:
    R('Plumb', lab, 'm', FR(key), 0, wst, 'bar', cat, brand)
R('Plumb', 'PPR riser 25 mm PN20 – one per apartment from its meter + pump at ground', 'm', 0, f'=SUMPRODUCT((ROW(INDIRECT("1:"&{NAME["floors"]}))-1)*{NAME["fh"]}+4)*2', 'w_ppr', 'bar', 'PPR pipe PN20 / PN25 + fittings', 'BR Banninger')
R('Plumb', 'PPR riser elbows / tees 25 mm', 'pcs', 0, 30, 'w_fit', 'pcs', None, 'BR Banninger')
for (it, sz), ref in FITROW.items():
    if it.startswith(('PPR pipe', 'UPVC drain pipe', 'Test pump')): continue
    brand = 'BR Banninger' if it.startswith('PPR') or 'valve' in it.lower() or 'mixer' in it.lower() or 'tap' in it.lower() else 'El Sherif'
    if 'Flexible hose' in it or 'Angle valve' in it or 'Safety' in it: brand = ''
    R('Plumb', f'{it} {sz}', 'pcs', '=' + ref, 0, 'w_fit', 'pcs', None, brand)
R('Plumb', 'Pressure test pump hire + gauge (one visit per floor)', 'set', 0, f'={NAME["floors"]}', 0, 'pcs', None)
R('Plumb', 'UPVC 110 mm apartment stacks – 2 per apartment, own floor down to ground', 'm', 0, f'=4*SUMPRODUCT((ROW(INDIRECT("1:"&{NAME["floors"]}))-1)*{NAME["fh"]}+1.5)', 'w_upvc', 'bar', 'UPVC drainage pipe 50/110/160 mm + fittings', 'El Sherif')
R('Plumb', 'UPVC 75 mm vent – each stack up through the roof + 1 m', 'm', 0, f'=4*SUMPRODUCT({NAME["floors"]}-(ROW(INDIRECT("1:"&{NAME["floors"]}))-1))*{NAME["fh"]}+{NAME["apts"]}*2*1', 'w_upvc', 'bar', 'UPVC drainage pipe 50/110/160 mm + fittings', 'El Sherif')
R('Plumb', 'UPVC reducer 110 × 75 mm (stack to vent)', 'pcs', 0, f'=2*{NAME["apts"]}', 'w_fit', 'pcs', None, 'El Sherif')
R('Plumb', 'Vent cowl 75 mm (هواية) on the roof', 'pcs', 0, f'=2*{NAME["apts"]}', 'w_fit', 'pcs', None, 'El Sherif')
R('Plumb', 'Cleanout tee 110 mm at the base of each stack', 'pcs', 0, f'=2*{NAME["apts"]}', 'w_fit', 'pcs', None, 'El Sherif')
R('Plumb', 'Long-radius bend 87° 110 mm at each stack base', 'pcs', 0, f'=2*{NAME["apts"]}', 'w_fit', 'pcs', None, 'El Sherif')
R('Plumb', 'Stack clamps along drops and vents (2 per floor height per stack)', 'pcs', 0, f'=2*{NAME["apts"]}*2*({NAME["floors"]}-1)', 'w_fit', 'pcs', None, 'El Sherif')
R('Plumb', 'UPVC 110 mm ground pipes – each stack to its inspection chamber', 'm', 0, f'=2*{NAME["apts"]}*{NAME["stack_conn"]}', 'w_upvc', 'bar', 'UPVC drainage pipe 50/110/160 mm + fittings', 'El Sherif')
R('Plumb', 'Inspection chamber (غرفة تفتيش) 80 × 80 cm + cast-iron cover – one each side', 'pcs', 0, 2, 'w_fit', 'pcs', None)
R('Plumb', 'UPVC 160 mm – each inspection chamber to the public sewer', 'm', 0, f'=2*{NAME["ext_drain"]}', 'w_upvc', 'bar', 'UPVC drainage pipe 50/110/160 mm + fittings', 'El Sherif')
R('Plumb', 'Water meter per apartment + meter box (ground floor)', 'pcs', 0, f'={NAME["apts"]}', 'w_fit', 'pcs', None)
R('Plumb', 'Meter manifold + main 1¼" connection from the city main', 'set', 0, 1, 'w_fit', 'pcs', None)
R('Plumb', 'Water pump 0.5 HP with automatic pressure control – one per apartment', 'pcs', 0, f'={NAME["apts"]}', 0, 'pcs', None)
R('Plumb', 'Pump set fittings: 2 ball valves 1", non-return valve, 2 unions, flexible connectors', 'set', 0, f'={NAME["apts"]}', 'w_fit', 'pcs', None)
R('Plumb', 'WC + concealed cistern frame + flush plate', 'set', 2, 0, 'w_fit', 'pcs', None)
R('Plumb', 'Bidet spray (شطاف) mixer + hand spray', 'set', 2, 0, 'w_fit', 'pcs', None)
R('Plumb', 'Wash basin + mixer', 'pcs', 2, 0, 'w_fit', 'pcs', None)
R('Plumb', 'Kitchen sink + mixer', 'pcs', 1, 0, 'w_fit', 'pcs', None)
R('Plumb', 'Concealed shower mixer + rain head', 'set', 1, 0, 'w_fit', 'pcs', None)
R('Plumb', 'Electric water heater 50 L (bath) / 30 L (kitchen)', 'pcs', 2, 0, 0, 'pcs', None)
r = 5
UNITS = {'roll': NAME['roll_w'], 'roll16': NAME['roll_c16'], 'roll20': NAME['roll_c20'], 'bar': None}
for sec, item, unit, per, bld, waste, order, price, brand in rows:
    put(wo, r, 1, sec); put(wo, r, 2, item); put(wo, r, 3, unit)
    put(wo, r, 4, per, fmt='#,##0.0'); put(wo, r, 5, f'={apts}', GREEN); put(wo, r, 6, bld, fmt='#,##0.0')
    if per == 0 and order == 'pcs' and waste == 'w_fit': waste = 0
    if unit != 'm' and any(x in item for x in ('DB flush', 'DB 24-way', 'Main MCB', 'handset', 'Doorbell', 'RCD', 'WC +', 'Bidet spray (شطاف) mixer', 'basin', 'sink', 'shower mixer', 'heater 50', 'Ball valve', 'stop valve', 'Floor trap')): waste = 0
    put(wo, r, 7, f'={NAME[waste]}' if waste else 0, GREEN, '0%')
    put(wo, r, 8, f'=(D{r}*E{r}+F{r})*(1+G{r})', fmt='#,##0.0')
    if order == 'roll': oq = f'=ROUNDUP(H{r}/{NAME["roll_w"]},0)'; ou = 'rolls'
    elif order == 'roll16': oq = f'=ROUNDUP(H{r}/{NAME["roll_c16"]},0)'; ou = 'rolls'
    elif order == 'roll20': oq = f'=ROUNDUP(H{r}/{NAME["roll_c20"]},0)'; ou = 'rolls'
    elif order == 'bar':
        L = NAME['upvc_len'] if 'UPVC' in item or 'stack' in item.lower() or 'drain' in item.lower() else NAME['ppr_len']
        oq = f'=ROUNDUP(H{r}/{L},0)'; ou = 'bars'
    else: oq = f'=ROUNDUP(H{r},0)'; ou = unit
    put(wo, r, 9, oq, B, '#,##0'); wo.cell(r, 9).comment = None
    put(wo, r, 10, f'=IF({PRICE[price]}="","",{PRICE[price]})' if price else None, GREEN, '#,##0.00')
    put(wo, r, 11, f'=IF(J{r}="","",I{r}*J{r})', fmt='#,##0')
    put(wo, r, 12, brand)
    wo.cell(r, 3).value = ou if order in ('roll', 'roll16', 'roll20', 'bar') else unit
    if sec == 'Plumb':
        for cc in range(1, 13): wo.cell(r, cc).fill = SUB
    r += 1
put(wo, r, 2, 'Total of priced items (EGP)', B); put(wo, r, 11, f'=SUM(K5:K{r-1})', B, '#,##0')
wo.freeze_panes = 'C5'
wo.auto_filter.ref = f'A4:L{r-1}'

# ---------------- Read me ----------------
wr = wb.create_sheet('Read me', 0)
wr.column_dimensions['A'].width = 120; wr.sheet_view.showGridLines = False
lines = [('Residence 151 – Electrical & Plumbing take-off (concept, about 90 % accuracy)', T),
 ('Prepared from the Residence 151 3D model (ground + 4 floors, 2 apartments per floor, 3 bedrooms, kitchen, guest WC, bathroom, 2 terraces).', N),
 ('', N),
 ('How to use', B),
 ('1. Change inputs on the Inputs sheet (blue on yellow). Loads and demand factors are editable on the Circuits sheet; prices on the Catalogue sheet.', N),
 ('2. The Order List gives purchase quantities for the whole building (apartments × 10 + building items + waste), rounded to rolls / bars / pieces.', N),
 ('3. Device positions and routes match the Electrical and Plumbing layers in the 3D model.', N),
 ('', N),
 ('Design rules applied', B),
 ('• At least one back box + frame on every wall of every room (provision for future choices).', N),
 ('• Heights to box centre: switches 1.30 m beside each room door (lock side); sockets 0.40 m; kitchen worktop 1.10 m; bath/WC 1.40 m; heaters 1.80 m; AC 2.30 m; DB flush in the hallway 1.60 m. Box Schedule lists what goes in every frame (switches, sockets, blanks).', N),
 ('• Common Areas sheet: entrance lobby, staircase landings, roof, lift and pumps on a services DB fed from the services meter; plus the main supply arrangement at the entrance.', N),
 ('• Circuits: 3 lighting (1.5 mm², 10 A), 5 socket (2.5 mm², 16 A), fridge / washer / dishwasher (2.5 mm²), oven and 2 heaters (4 mm², 20 A), 4 AC (4 mm², 20–25 A).', N),
 ('• RCD 30 mA on wet-area and terrace circuits. Earth core with every circuit and feeder.', N),
 ('• Plumbing: PPR (BR Banninger) supply in the floor screed rising in the wall to each outlet; UPVC (El Sherif) drainage – fixtures 50 mm → floor trap → 75 mm → stack, WCs 110 mm → stack. Each apartment has its own 2 stacks (WC + kitchen side, bathroom side). Lengths are measured on the routed pipes in the 3D Plumbing layer.', N),
 ('', N),
 ('Assumptions to confirm (they change quantities)', B),
 ('• Cooking on natural gas (no electric hob). Two electric water heaters (bathroom 50 L, kitchen 30 L). Split AC in reception and 3 bedrooms.', N),
 ('• One lift (≈7.5 kW) – the model has a lift shaft. Water: city main → one meter + one pump per apartment at ground → its own riser. Drainage: each apartment has its own 2 stacks down to 2 inspection chambers (one each side), then to the public sewer.', N),
 ('• Socket = 2 modules, switch = 1 module, frame = 3 modules (Venus J). Empty modules get a blank (سدادة).', N),
 ('• Service cable, meters and the main breaker are finally sized by the distribution company on the connection approval.', N),
 ('• Prices: official manufacturer list prices only (Venus website, 3 Dec 2026). El Sewedy wire prices are a dealer reference list (Jan 2026), shown separately and not used in the total.', N),
]
for i, (t, f) in enumerate(lines, 1):
    c = wr.cell(i, 1, t); c.font = f; c.alignment = Alignment(wrap_text=True)
wb.move_sheet(CS, offset=wb.sheetnames.index('Elec Building') - wb.sheetnames.index(CS))
wb.move_sheet('Order List', offset=-(len(wb.sheetnames)-2))
wb.save(OUT)
print('saved', OUT)
