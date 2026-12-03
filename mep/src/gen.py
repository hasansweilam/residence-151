"""Residence 151 – MEP (electrical + plumbing) point model and take-off.
Plan units: drawing px (96 px = 1 m), unit A (west half). Unit B is the mirror (x' = 1770 - x).
Outputs mep.json with point layout (for the 3D layers) and per-apartment / building quantities."""
import json, math, collections
SC = 96.0
P = json.load(open(__file__.replace('gen.py', 'plan.json')))
ROOMS = {r['k']: r for r in P['rooms']}
FH, CEIL = 3.2, 2.9
FLOORS = 5

def m(a, b): return math.hypot(a[0]-b[0], a[1]-b[1]) / SC
def manh(a, b): return (abs(a[0]-b[0]) + abs(a[1]-b[1])) / SC
def area(p):
    return abs(sum(p[i][0]*p[(i+1) % len(p)][1]-p[(i+1) % len(p)][0]*p[i][1] for i in range(len(p))))/2/SC/SC
def centroid(p):
    return [sum(q[0] for q in p)/len(p), sum(q[1] for q in p)/len(p)]
def seg_dist(c, a, b):
    ax, ay = b[0]-a[0], b[1]-a[1]; L2 = ax*ax+ay*ay
    t = max(0, min(1, ((c[0]-a[0])*ax+(c[1]-a[1])*ay)/L2)) if L2 else 0
    return math.hypot(c[0]-a[0]-t*ax, c[1]-a[1]-t*ay), t
def inward(p, a, b):
    # unit normal of edge a-b pointing into polygon p
    cx, cy = centroid(p); ex, ey = b[0]-a[0], b[1]-a[1]; L = math.hypot(ex, ey)
    nx, ny = -ey/L, ex/L; mx, my = (a[0]+b[0])/2, (a[1]+b[1])/2
    if (cx-mx)*nx+(cy-my)*ny < 0: nx, ny = -nx, -ny
    return nx, ny
def on_edge(p, t, a, b, off=8):
    nx, ny = inward(p, a, b)
    return [a[0]+(b[0]-a[0])*t+nx*off, a[1]+(b[1]-a[1])*t+ny*off]

DOORS = P['doors']
def room_doors(r):
    out = []
    pts = r['p']
    for d in DOORS:
        for i in range(len(pts)):
            a, b = pts[i], pts[(i+1) % len(pts)]
            dist, t = seg_dist(d['c'], a, b)
            if dist < 14: out.append((d, i, t)); break
    return out

DB = [884, 1000]           # apartment DB: hallway, flush in the corridor wall
DB_H = 1.6
RISER = [885, 640]         # electrical riser shaft in the core (shared by both apartments)
S1 = [286, 776]            # soil/waste stack 1 (WC + kitchen), exterior wall
S2 = [442, 2022]           # soil/waste stack 2 (bathroom), exterior wall
WATER_IN = [798, 760]      # apartment inlet valve on the hallway side of the core wall (riser in the core)

pts = []        # every device/box
circ = collections.OrderedDict()   # circuit -> dict
def C(cid, name, kind, wire, brk, conduit, load_w, df):
    circ[cid] = dict(id=cid, name=name, kind=kind, wire=wire, breaker=brk, conduit=conduit, load=load_w, df=df, pts=[])
def add(room, kind, xy, h, mods, cid=None, label='', extra=None):
    d = dict(room=room, kind=kind, x=round(xy[0], 1), y=round(xy[1], 1), h=h, mods=mods, c=cid, label=label)
    if extra: d.update(extra)
    pts.append(d)
    if cid: circ[cid]['pts'].append(d)
    return d

# ---- circuits (one apartment) ----
C('L1', 'Lighting – reception, hallway, front terrace', 'light', 1.5, 10, 16, 0, 1.0)
C('L2', 'Lighting – bedrooms 1, 2, master, rear terrace', 'light', 1.5, 10, 16, 0, 1.0)
C('L3', 'Lighting – kitchen, guest WC, bathroom', 'light', 1.5, 10, 16, 0, 1.0)
C('P1', 'Sockets – reception & front terrace', 'socket', 2.5, 16, 16, 0, 0.3)
C('P2', 'Sockets – bedroom 1 & bedroom 2', 'socket', 2.5, 16, 16, 0, 0.3)
C('P3', 'Sockets – master bedroom, hallway, rear terrace', 'socket', 2.5, 16, 16, 0, 0.3)
C('P4', 'Sockets – kitchen worktop & hood', 'socket', 2.5, 16, 16, 0, 0.5)
C('P5', 'Sockets – bathroom & guest WC', 'socket', 2.5, 16, 16, 0, 0.3)
C('K1', 'Fridge (dedicated)', 'ded', 2.5, 16, 16, 300, 1.0)
C('K2', 'Washing machine (dedicated)', 'ded', 2.5, 16, 16, 2000, 0.5)
C('K3', 'Dishwasher (dedicated)', 'ded', 2.5, 16, 16, 1800, 0.3)
C('K4', 'Built-in oven / microwave (dedicated)', 'ded', 4, 20, 20, 2500, 0.4)
C('H1', 'Water heater – bathroom 50 L', 'ded', 4, 20, 20, 2000, 0.8)
C('H2', 'Water heater – kitchen 30 L', 'ded', 4, 20, 20, 1500, 0.6)
C('A1', 'Split AC – reception 2.25 HP', 'ac', 4, 25, 20, 2000, 0.8)
C('A2', 'Split AC – bedroom 1 1.5 HP', 'ac', 4, 20, 20, 1300, 0.8)
C('A3', 'Split AC – bedroom 2 1.5 HP', 'ac', 4, 20, 20, 1300, 0.8)
C('A4', 'Split AC – master 1.5 HP', 'ac', 4, 20, 20, 1300, 0.8)

LIGHT_W, SOCK_VA = 40, 180
LC = {'liv': 'L1', 'hall': 'L1', 'ft': 'L1', 'b1': 'L2', 'b2': 'L2', 'b3': 'L2', 'rt': 'L2', 'kit': 'L3', 'wc': 'L3', 'bath': 'L3'}
PC = {'liv': 'P1', 'ft': 'P1', 'b1': 'P2', 'b2': 'P2', 'b3': 'P3', 'hall': 'P3', 'rt': 'P3', 'kit': 'P4', 'wc': 'P5', 'bath': 'P5'}
AC = {'liv': 'A1', 'b1': 'A2', 'b2': 'A3', 'b3': 'A4'}
WIN = P['windows']

# Mounting heights (Egyptian practice per the electrical installations code guide, to finished floor level)
H_SW, H_SO, H_KIT, H_WET, H_AC, H_HEAT, H_TV, H_DB = 1.30, 0.40, 1.10, 1.40, 2.30, 1.80, 0.40, 1.60
def snap(room, xy, off=1.5):
    p = ROOMS[room]['p']; best = None
    for i in range(len(p)):
        a, b = p[i], p[(i+1) % len(p)]
        d, t = seg_dist(xy, a, b)
        if best is None or d < best[0]: best = (d, i, t)
    d, i, t = best; a, b = p[i], p[(i+1) % len(p)]
    L = m(a, b); t = min(max(t, 0.12/L), 1-0.12/L) if L > 0.3 else 0.5
    return on_edge(p, t, a, b, off), i, t
def wallinfo(room, i):
    p = ROOMS[room]['p']; a, b = p[i], p[(i+1) % len(p)]
    nx, ny = inward(p, a, b)
    return dict(nx=round(nx, 4), ny=round(ny, 4), ang=round(math.atan2(b[1]-a[1], b[0]-a[0]), 4))
def wadd(room, kind, xy, h, content, cid=None, label='', extra=None, i=None, t=None):
    """wall device: snapped to the nearest wall face of its room. content = list of pieces in the frame."""
    if i is None: pos, i, t = snap(room, xy)
    else:
        p = ROOMS[room]['p']; pos = on_edge(p, t, p[i], p[(i+1) % len(p)], 1.5)
    mods = sum(MOD[c] for c in content)
    cap = next(c for c in (3, 4, 6, 7, 12) if c >= mods)
    blanks = cap - mods if kind not in ('db', 'tel', 'intercom') else 0
    if kind in ('db', 'tel', 'intercom'): cap = 0
    e = dict(wallinfo(room, i)); e.update(extra or {})
    e.update(content=content, blanks=blanks, cap=cap)
    return add(room, kind, pos, h, mods, cid, label, e)
MOD = {'switch': 1, 'socket16': 2, 'socket20': 2, 'sw20': 1, 'sw45': 1, 'tv': 1, 'sat': 1, 'data': 1, 'intercom': 0, 'bell': 1, 'ip55': 2}

for k, r in ROOMS.items():
    p = r['p']; A = area(p); cen = centroid(p)
    # --- ceiling light points (in the slab)
    if k == 'hall':
        nl = 6; seq = [[640, 680], [720, 650], [730, 800], [840, 1000], [828, 1450], [828, 1820]]
    elif r['terrace']:
        nl = 1; seq = None
    else:
        nl = max(1, round(A/9))
        if k == 'liv': nl = 4
        xs = [q[0] for q in p]; ys = [q[1] for q in p]
        seq = [cen] if nl == 1 else [[cen[0]+(i-(nl-1)/2)*(max(xs)-min(xs))/(nl+1)*0.9, cen[1]+(i-(nl-1)/2)*(max(ys)-min(ys))/(nl+1)*0.6] for i in range(nl)]
    if seq:
        for q in seq: add(k, 'light', q, CEIL, 0, LC[k], 'Ceiling light point')
    else:
        pos, ei, tt = snap(k, cen); add(k, 'light', pos, 2.4, 0, LC[k], 'Outdoor wall light', wallinfo(k, ei))
    if k in ('wc', 'bath'):
        bas = [420, 662] if k == 'wc' else [545, 1819]
        pos, ei, tt = snap(k, bas); add(k, 'light', pos, 2.0, 0, 'L3', 'Mirror light (above basin)', wallinfo(k, ei))
        pos, ei, tt = snap(k, [270, 724] if k == 'wc' else [431, 1925]); add(k, 'fan', pos, 2.4, 0, 'L3', 'Exhaust fan (wall, high level)', wallinfo(k, ei))
    # --- switch box beside each room entry door (inside, lock side, 15 cm from the frame)
    gangs = nl + (2 if k in ('wc', 'bath') else 0)
    drs = room_doors(r)
    if k == 'hall': drs = [d for d in drs if d[0]['c'] == [748, 653]] or drs[:1]
    if r['terrace']: drs = []
    for (d, ei, t) in drs[:1]:
        a, b = p[ei], p[(ei+1) % len(p)]
        L = m(a, b); tt = t + (d['w']/2+0.15)/L
        if tt > 0.95: tt = t - (d['w']/2+0.15)/L
        sw = ['switch']*gangs
        wadd(k, 'switch', None, H_SW, sw, LC[k], f'{gangs}-gang light switch (by door)', {'gang': gangs}, ei, tt)
    # --- socket boxes: one on every wall >= 1.0 m (dry rooms); wet rooms one by the basin (>= 0.6 m from shower)
    if k in ('wc', 'bath'):
        bas = [420, 662] if k == 'wc' else [545, 1819]
        pos, ei, tt = snap(k, [bas[0]+35, bas[1]])
        wadd(k, 'socket', None, H_WET, ['socket16'], PC[k], 'Socket (shaver / hair-dryer), 1.40 m', None, ei, tt)
    elif r['terrace']:
        pos, ei, tt = snap(k, cen); wadd(k, 'socket', None, H_SO, ['ip55'], PC[k], 'Weatherproof socket IP55', {'ip': 1}, ei, min(.9, tt+.15))
    else:
        cand = [i for i in range(len(p)) if m(p[i], p[(i+1) % len(p)]) >= (1.5 if k == 'hall' else 1.0)]
        if k == 'hall': cand = sorted(cand, key=lambda i: -m(p[i], p[(i+1) % len(p)]))[:3]
        for i in cand:
            doors_here = [t for (d, ei, t) in room_doors(r) if ei == i]
            win_here = any(seg_dist(w['c'], p[i], p[(i+1) % len(p)])[0] < 14 and w['k'] == 'full' for w in WIN)
            if win_here: continue
            t = 0.5 if not doors_here else (0.25 if doors_here[0] > 0.5 else 0.75)
            h = H_KIT if k == 'kit' else H_SO
            wadd(k, 'socket', None, h, ['socket16'], PC[k], 'Socket 16 A schuko' + (' (worktop)' if k == 'kit' else ''), None, i, t)
    # --- AC outlet high level on the window wall
    if k in AC:
        best = max(range(len(p)), key=lambda i: m(p[i], p[(i+1) % len(p)]) if any(seg_dist(w['c'], p[i], p[(i+1) % len(p)])[0] < 14 for w in WIN) else 0)
        wadd(k, 'ac', None, H_AC, ['socket20', 'sw45'], AC[k], 'AC outlet 20 A + 45 A isolator', None, best, .12)
    # --- TV / SAT / DATA on the longest solid wall
    if k in ('liv', 'b1', 'b2', 'b3'):
        solid = [i for i in range(len(p)) if not any(ei == i for (d, ei, t) in room_doors(r)) and not any(seg_dist(w['c'], p[i], p[(i+1) % len(p)])[0] < 14 for w in WIN)]
        i = max(solid or range(len(p)), key=lambda i: m(p[i], p[(i+1) % len(p)]))
        wadd(k, 'tv', None, H_TV, ['tv', 'sat', 'data'], None, 'TV + SAT + DATA (CAT6)', {'lv': 1}, i, 0.62)
# kitchen / bath dedicated outlets (snapped to the nearest wall)
wadd('kit', 'ded', [292, 1004], H_SO, ['socket20'], 'K2', 'Washing machine outlet 20 A')
wadd('kit', 'ded', [292, 838], H_SO, ['socket20'], 'K3', 'Dishwasher outlet 20 A')
wadd('kit', 'ded', [600, 965], H_SO, ['socket20'], 'K1', 'Fridge outlet 20 A')
wadd('kit', 'ded', [470, 1010], 0.90, ['socket20'], 'K4', 'Oven / microwave outlet 20 A (in cabinet)')
wadd('kit', 'ded', [372, 781], H_HEAT, ['socket20', 'sw20'], 'H2', 'Kitchen heater 30 L: 20 A outlet + 20 A switch with lamp')
wadd('bath', 'ded', [424, 1832], H_HEAT, ['socket20', 'sw20'], 'H1', 'Bathroom heater 50 L: 20 A outlet + 20 A switch with lamp')
wadd('kit', 'socket', [450, 1010], 2.10, ['socket16'], 'P4', 'Cooker hood outlet 16 A')
# hallway: DB (flush, on the corridor party wall), media box, intercom, bell
wadd('hall', 'db', DB, H_DB, [], None, 'Apartment DB 24-way flush (hallway)')
wadd('hall', 'tel', [880, 1150], H_SO, [], None, 'Telecom / media box (TV-SAT-DATA hub)', {'lv': 1})
wadd('hall', 'intercom', [748, 745], 1.50, ['intercom'], None, 'Intercom handset', {'lv': 1})
# ---- conduit routes (plan) per circuit: DB -> nearest point chain (Manhattan, ceiling level) ----
routes = {}
def chain(start, items):
    left = items[:]; cur = start; L = 0; path = [start]
    while left:
        nxt = min(left, key=lambda q: manh(cur, [q['x'], q['y']]))
        L += manh(cur, [nxt['x'], nxt['y']]); cur = [nxt['x'], nxt['y']]; path.append(cur); left.remove(nxt)
    return L, path
DROP = {'light': 0.3, 'fan': 0.4, 'switch': CEIL-1.2, 'socket': 0.6, 'ac': CEIL-2.2, 'ded': 0.8}
for cid, c in circ.items():
    hor, path = chain(DB, c['pts'])
    vert = (CEIL-DB_H) + sum(DROP.get(q['kind'], 1.5) for q in c['pts'])
    c['conduit_m'] = round((hor*1.15 + vert), 1)
    # conductors: L+N+E along the route; lighting adds switch legs (gangs) on the switch drop
    extra = sum(q.get('gang', 0)*(CEIL-1.2) for q in c['pts'] if q['kind'] == 'switch')
    c['wires'] = {'L': round(c['conduit_m'], 1), 'N': round(c['conduit_m'], 1), 'E': round(c['conduit_m'], 1), 'SW': round(extra, 1)}
    routes[cid] = [[round(x, 1), round(y, 1)] for x, y in path]
    nl = sum(1 for q in c['pts'] if q['kind'] in ('light', 'fan'))
    ns = sum(1 for q in c['pts'] if q['kind'] == 'socket')
    if c['kind'] == 'light': c['load'] = nl*LIGHT_W
    if c['kind'] == 'socket': c['load'] = ns*SOCK_VA
LV_ROUTE = sum(manh([880, 1150], [q['x'], q['y']])*1.15 + 2.5 for q in pts if q['kind'] in ('tv',))

RNAME0 = {'wc': 'Guest WC', 'kit': 'Kitchen', 'bath': 'Bathroom'}
exec(open(__file__.replace('gen.py', 'plumb.py')).read())

# ---- per-apartment counts ----
cnt = collections.Counter()
mods_used = 0; boxes = collections.Counter()
for q in pts:
    k = q['kind']
    if k == 'light': cnt['Ceiling light point (octagonal ceiling box)'] += 1
    if k == 'fan': cnt['Exhaust fan point'] += 1
    if k == 'switch':
        cnt['1-way switch piece 16 A'] += q['gang']
    if k == 'socket':
        cnt['Weatherproof socket IP55 16 A' if q.get('ip') else 'Schuko socket 16 A with shutters'] += 1
    if k == 'ac': cnt['AC outlet 20 A + 25 A isolator'] += 1
    if k == 'ded': cnt['Dedicated outlet 16/20 A (with DP switch for heaters)'] += 1
    if k == 'tv': cnt['TV coax socket'] += 1; cnt['SAT socket'] += 1; cnt['DATA socket CAT6'] += 1
    if k == 'intercom': cnt['Intercom handset (apartment)'] += 1
    if k == 'bell': cnt['Doorbell push'] += 1
    if q.get('cap'):
        boxes[{3: 'single', 4: 'quad'}.get(q['cap'], 'six')] += 1
        q['blank'] = q['blanks']
        cnt['Blank module (سدادة)'] += q['blanks']
PNAME = {'switch': 'مفتاح', 'socket16': 'بريزة 16A', 'socket20': 'بريزة 20A', 'sw20': 'مفتاح 20A بلمبة', 'sw45': 'مفتاح 45A', 'tv': 'TV', 'sat': 'SAT', 'data': 'DATA', 'ip55': 'بريزة IP55 مقاومة مياه', 'intercom': 'سماعة انتركم'}
nt = 0
for q in pts:
    if q.get('content') is None: continue
    nt += 1; q['tag'] = f'E{nt:02d}'
    parts = collections.Counter(q['content'])
    txt = ' + '.join(f'{n} {PNAME[k]}' for k, n in parts.items())
    if q.get('blanks'): txt += f" + {q['blanks']} سدادة"
    q['txt'] = (f"شاسيه {q['cap']}: " if q.get('cap') else '') + (txt or q['label'])
nbox = boxes['single'] + boxes['quad']
apt = dict(
    area_net=round(sum(area(r['p']) for r in ROOMS.values() if not r['terrace']), 1),
    circuits=list(circ.values()), counts=dict(cnt), boxes=dict(boxes),
    ceiling_boxes=cnt['Ceiling light point (octagonal ceiling box)'] + cnt['Exhaust fan point'],
    junction_boxes=len(ROOMS) + 2,
    lv_m=round(LV_ROUTE, 1),
    plumbing=dict(fittings=apt_fit, fixtures=plumb, geo=PLUMB_GEO, cold_m=round(cold_m, 1), hot_m=round(hot_m, 1), d50_m=round(d50, 1), d75_m=round(d75, 1), d110_m=round(d110, 1)),
)
# feeder length per floor (meter board at ground -> riser -> apartment DB)
feeders = []
for f in range(FLOORS):
    L = 4 + f*FH + 1.5 + manh(RISER, DB)*1.2 + 1.5
    feeders.append(round(L, 1))
out = dict(scale=SC, mirrorX=1770, DB=DB, RISER=RISER, S1=S1, S2=S2, WATER_IN=WATER_IN, points=pts, routes=routes,
           apt=apt, feeders=feeders, floors=FLOORS, FH=FH)
json.dump(out, open(__file__.replace('gen.py', 'mep.json'), 'w'), indent=1)
if __name__ == '__main__':
    print('points', len(pts), 'boxes', dict(boxes), 'ceil', apt['ceiling_boxes'])
    for c in circ.values(): print(c['id'], c['conduit_m'], c['load'], len(c['pts']))
    print(dict(cnt)); print('plumb', apt['plumbing']['cold_m'], apt['plumbing']['hot_m'], apt['plumbing']['d50_m'], apt['plumbing']['d110_m'])
    print('feeders', feeders, 'lv', apt['lv_m'])
