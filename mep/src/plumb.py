# ---- plumbing (one apartment): fixtures from the 3D furniture, outlets on the real wall line,
#      pipes in the floor screed + vertical drops in the wall. Everything in plan px (96 px = 1 m), heights in m.
# Executed inside gen.py (uses SC, ROOMS, seg_dist, math, collections).

def _sub(a, b): return [a[0]-b[0], a[1]-b[1]]
def _add(a, b, k=1.0): return [a[0]+b[0]*k, a[1]+b[1]*k]
def _len(a): return math.hypot(a[0], a[1])
def _front(deg): r = math.radians(deg); return [math.sin(r), math.cos(r)]
def _lx(deg): r = math.radians(deg); return [math.cos(r), -math.sin(r)]

def in_poly(pt, poly):
    x, y = pt; c = False
    for i in range(len(poly)):
        a, b = poly[i], poly[(i+1) % len(poly)]
        if (a[1] > y) != (b[1] > y) and x < (b[0]-a[0])*(y-a[1])/(b[1]-a[1]+1e-12)+a[0]: c = not c
    return c
def in_any(pt): return any(in_poly(pt, r['p']) for r in ROOMS.values())

def hit_wall(room, c, d):
    """Ray from c along d (unit) to the room outline -> (point on wall line, inward normal facing c, edge index)."""
    p = ROOMS[room]['p']; best = None
    for i in range(len(p)):
        a, b = p[i], p[(i+1) % len(p)]
        ex, ey = b[0]-a[0], b[1]-a[1]
        den = d[0]*ey - d[1]*ex
        if abs(den) < 1e-9: continue
        t = ((a[0]-c[0])*ey - (a[1]-c[1])*ex) / den
        u = ((a[0]-c[0])*d[1] - (a[1]-c[1])*d[0]) / den
        if t > 1e-6 and -1e-6 <= u <= 1+1e-6 and (best is None or t < best[0]): best = (t, i)
    t, i = best; a, b = p[i], p[(i+1) % len(p)]
    L = math.hypot(b[0]-a[0], b[1]-a[1]); n = [-(b[1]-a[1])/L, (b[0]-a[0])/L]
    if n[0]*d[0] + n[1]*d[1] > 0: n = [-n[0], -n[1]]
    return [c[0]+d[0]*t, c[1]+d[1]*t], n, i

WOFF = 2.0   # px: pipes sit 2 cm proud of the wall line (in the chase / behind the tiles)
def on_wall(room, c, back, lat=None, off_m=0.0):
    """Point on the wall behind c (ray along back), shifted along the wall by off_m, kept on that wall segment."""
    w, n, i = hit_wall(room, c, back)
    if off_m:
        p = ROOMS[room]['p']; a, b = p[i], p[(i+1) % len(p)]
        tv = _sub(b, a); L = _len(tv); tv = [tv[0]/L, tv[1]/L]
        if lat and tv[0]*lat[0]+tv[1]*lat[1] < 0: tv = [-tv[0], -tv[1]]
        q = _add(w, tv, off_m*SC)
        _, t = seg_dist(q, a, b); t = min(max(t, 6/L), 1-6/L)
        w = [a[0]+(b[0]-a[0])*t, a[1]+(b[1]-a[1])*t]
    return _add(w, n, WOFF), n

# fixtures exactly as placed in the 3D model (kind, room, plan xy, facing deg, options)
PIECES = {
    'wc_toilet':  ('wc',   [340, 761],  -172.0),
    'wc_vanity':  ('wc',   [420, 662],   6.2),
    'b_vanity':   ('bath', [545, 1819],  4.8),
    'b_toilet':   ('bath', [640, 1999], -173.4),
    'b_shower':   ('bath', [498, 1968],  6.0),
    'k_run':      ('kit',  [290, 918],   92.8),     # sink run (sink at the centre)
}
BACK = {'b_shower': [0, 1]}   # the shower tray sits against the south wall (mixer wall)
def piece_wall(key, off_m=0.0):
    rm, c, a = PIECES[key]; f = _front(a)
    back = BACK.get(key, [-f[0], -f[1]])
    lat = _lx(a) if key not in BACK else [1, 0]
    return on_wall(rm, c, back, lat, off_m)

OUT = []      # supply outlets
def outlet(fixture, room, svc, key, off_m, h, item):
    pt, n = piece_wall(key, off_m)
    OUT.append(dict(fixture=fixture, room=room, svc=svc, x=round(pt[0], 1), y=round(pt[1], 1), nx=round(n[0], 3), ny=round(n[1], 3), h=h, item=item))
DRN = []      # drain starts
def drain(fixture, room, xy, h, dia, to, n=None):
    DRN.append(dict(fixture=fixture, room=room, x=round(xy[0], 1), y=round(xy[1], 1), h=h, dia=dia, to=to, n=n))

# ---------- fixtures -> outlets / drains ----------
FXN = collections.OrderedDict()
def fxn(name, room): FXN[name] = dict(name=name, room=room)
fxn('WC (concealed cistern) – guest WC', 'wc')
outlet('WC (concealed cistern) – guest WC', 'wc', 'cold', 'wc_toilet', 0.18, 0.90, 'Concealed cistern supply')
w, n = piece_wall('wc_toilet'); drain('WC (concealed cistern) – guest WC', 'wc', _add(w, n, 0.22*SC), 0.0, 110, 'S1', n)
fxn('Bidet spray (shattaf) – guest WC', 'wc')
outlet('Bidet spray (shattaf) – guest WC', 'wc', 'cold', 'wc_toilet', -0.30, 0.40, 'Bidet spray mixer')
outlet('Bidet spray (shattaf) – guest WC', 'wc', 'hot', 'wc_toilet', -0.38, 0.40, 'Bidet spray mixer')
fxn('Wash basin – guest WC', 'wc')
outlet('Wash basin – guest WC', 'wc', 'cold', 'wc_vanity', 0.07, 0.55, 'Basin mixer')
outlet('Wash basin – guest WC', 'wc', 'hot', 'wc_vanity', -0.07, 0.55, 'Basin mixer')
w, n = piece_wall('wc_vanity'); drain('Wash basin – guest WC', 'wc', w, 0.45, 50, 'trap:wc', n)

fxn('Kitchen sink', 'kit')
outlet('Kitchen sink', 'kit', 'cold', 'k_run', 0.07, 0.55, 'Sink mixer')
outlet('Kitchen sink', 'kit', 'hot', 'k_run', -0.07, 0.55, 'Sink mixer')
w, n = piece_wall('k_run'); drain('Kitchen sink', 'kit', w, 0.45, 50, 'trap:kit', n)
fxn('Dishwasher', 'kit')
outlet('Dishwasher', 'kit', 'cold', 'k_run', 0.62, 0.40, 'Dishwasher valve')
w, n = piece_wall('k_run', 0.62); drain('Dishwasher', 'kit', w, 0.40, 50, 'trap:kit', n)
fxn('Washing machine', 'kit')
outlet('Washing machine', 'kit', 'cold', 'k_run', -0.92, 0.60, 'Washing-machine tap')
w, n = piece_wall('k_run', -0.92); drain('Washing machine', 'kit', w, 0.60, 50, 'trap:kit', n)

fxn('WC (concealed cistern) – bathroom', 'bath')
outlet('WC (concealed cistern) – bathroom', 'bath', 'cold', 'b_toilet', 0.18, 0.90, 'Concealed cistern supply')
w, n = piece_wall('b_toilet'); drain('WC (concealed cistern) – bathroom', 'bath', _add(w, n, 0.22*SC), 0.0, 110, 'S2', n)
fxn('Bidet spray (shattaf) – bathroom', 'bath')
outlet('Bidet spray (shattaf) – bathroom', 'bath', 'cold', 'b_toilet', -0.30, 0.40, 'Bidet spray mixer')
outlet('Bidet spray (shattaf) – bathroom', 'bath', 'hot', 'b_toilet', -0.38, 0.40, 'Bidet spray mixer')
fxn('Wash basin / vanity – bathroom', 'bath')
outlet('Wash basin / vanity – bathroom', 'bath', 'cold', 'b_vanity', 0.08, 0.55, 'Basin mixer')
outlet('Wash basin / vanity – bathroom', 'bath', 'hot', 'b_vanity', -0.08, 0.55, 'Basin mixer')
w, n = piece_wall('b_vanity'); drain('Wash basin / vanity – bathroom', 'bath', w, 0.45, 50, 'trap:bath', n)
fxn('Shower (concealed mixer + rain head)', 'bath')
outlet('Shower (concealed mixer + rain head)', 'bath', 'cold', 'b_shower', 0.08, 1.10, 'Concealed shower mixer')
outlet('Shower (concealed mixer + rain head)', 'bath', 'hot', 'b_shower', -0.08, 1.10, 'Concealed shower mixer')
drain('Shower (concealed mixer + rain head)', 'bath', PIECES['b_shower'][1], 0.0, 50, 'trap:bath')

# water heaters (wall hung, body 1.95–2.55 m) – inlet/outlet at the bottom
HEATERS = {}
def heater(name, room, c, back, lat_room):
    pt, n = on_wall(room, c, back)
    HEATERS[room] = dict(name=name, room=room, x=round(pt[0], 1), y=round(pt[1], 1), nx=round(n[0], 3), ny=round(n[1], 3))
    fxn(name, room)
    t = [-n[1], n[0]]
    for svc, k in (('cold', -1), ('hot', 1)):
        q = _add(pt, t, k*0.08*SC)
        OUT.append(dict(fixture=name, room=room, svc=svc if svc == 'cold' else 'hotsrc', x=round(q[0], 1), y=round(q[1], 1), nx=n[0], ny=n[1], h=1.95,
                        item='Heater inlet (cold)' if svc == 'cold' else 'Heater outlet (hot)'))
heater('Kitchen water heater 30 L', 'kit', [330, 820], [0, -1], None)
heater('Bathroom water heater 50 L', 'bath', [460, 1862], [-1, 0], None)
HEAT_OF = {'kit': 'kit', 'wc': 'kit', 'bath': 'bath'}

# floor traps (جاليتراب) and stacks
TRAPS = {'wc': [400, 705], 'kit': [420, 900], 'bath': [560, 1915]}
STACKS = {'S1': S1, 'S2': S2}
for rm in TRAPS: fxn(f'Floor drain (gully trap) – {RNAME0[rm]}', rm)

# manifolds (concealed stop valves at 1.00 m, inside each wet room by its door)
MANI = {}
for rm, c, d in (('wc', [505, 728], [1, 0]), ('kit', [645, 835], [1, 0]), ('bath', [680, 1840], [1, 0])):
    pt, n = on_wall(rm, c, d); MANI[rm] = dict(room=rm, x=round(pt[0], 1), y=round(pt[1], 1), nx=round(n[0], 3), ny=round(n[1], 3), h=1.0)

# apartment inlet on the hallway side of the core wall, riser in the core behind it
INLET = dict(x=798.0, y=760.0, h=0.40, nx=-1, ny=0)
WRISER = [832, 760]

# ---------- routing ----------
YF = {'cold': 0.035, 'hot': 0.035, 'main': 0.035}
def wall_dist(pt):
    return min(seg_dist(pt, r['p'][i], r['p'][(i+1) % len(r['p'])])[0] for r in ROOMS.values() for i in range(len(r['p'])))
def lpath(a, b):
    """Manhattan path a->b; choose the corner that lies inside a room and hugs a wall."""
    if abs(a[0]-b[0]) < 1 or abs(a[1]-b[1]) < 1: return [a, b]
    c1, c2 = [b[0], a[1]], [a[0], b[1]]
    def score(c):
        ok = in_any(c) and in_any([(a[0]+c[0])/2, (a[1]+c[1])/2]) and in_any([(b[0]+c[0])/2, (b[1]+c[1])/2])
        return (0 if ok else 1, wall_dist(c))
    return [a, min((c1, c2), key=score), b]
def plen(ps): return sum(math.hypot(ps[i+1][0]-ps[i][0], ps[i+1][1]-ps[i][1]) for i in range(len(ps)-1)) / SC
def bends(ps): return max(0, len(ps)-2)

ROUTES = []
def route(svc, dia, pts3, fixture, info):
    ROUTES.append(dict(svc=svc, dia=dia, pts=[[round(p[0], 1), round(p[1], 3), round(p[2], 1)] for p in pts3], fixture=fixture, info=info))
def up(pt, y0, y1): return [[pt[0], y0, pt[1]], [pt[0], y1, pt[1]]]

per_fx = collections.defaultdict(lambda: collections.Counter())
FIT = []
def F(where, item, size, qty, rule):
    if qty: FIT.append(dict(where=where, item=item, size=size, qty=round(qty, 1) if isinstance(qty, float) else qty, rule=rule))

# main: inlet -> trunk along the hallway -> three manifolds
y = YF['main']
trunk = [[798, 728], [798, 1840]]
branches = {'wc': [[798, 728], [MANI['wc']['x'], 728], [MANI['wc']['x'], MANI['wc']['y']]],
            'kit': [[798, 835], [MANI['kit']['x'], 835], [MANI['kit']['x'], MANI['kit']['y']]],
            'bath': [[798, 1840], [MANI['bath']['x'], 1840], [MANI['bath']['x'], MANI['bath']['y']]]}
for k in branches: branches[k] = [p for i, p in enumerate(branches[k]) if i == 0 or math.hypot(p[0]-branches[k][i-1][0], p[1]-branches[k][i-1][1]) > 0.5]
main_len = plen(trunk) + sum(plen(b) for b in branches.values()) + 3*1.0 + 0.4 + plen([[WRISER[0], 760], [798, 760]])
route('main', 25, [[WRISER[0], 0.40, 760], [798, 0.40, 760], [798, y, 760]], 'Apartment inlet', 'Riser → inlet valve → down into the floor')
route('main', 25, [[p[0], y, p[1]] for p in trunk], 'Cold main', 'Trunk along the hallway floor')
for k, b in branches.items():
    m_ = MANI[k]
    route('main', 25, [[p[0], y, p[1]] for p in b] + [[m_['x'], m_['h'], m_['y']]], f'{RNAME0[k]} manifold', 'Branch to the room manifold, up the wall to the stop valves')
cold_m = main_len; hot_m = 0.0
F('Apartment cold main', 'PPR pipe cold main', '25 mm PN20', round(main_len, 1), 'Measured on the 3D route: inlet → hallway trunk → three manifolds (+ drops)')
F('Apartment cold main', 'PPR elbow 90°', '25 mm', 2 + sum(bends(b)+1 for b in branches.values()), 'Counted on the route (bends + floor-to-wall at each manifold)')
F('Apartment cold main', 'PPR equal tee', '25 mm', 2, 'Trunk take-offs to the WC and kitchen')
F('Apartment cold main', 'PPR coupling (جلبة)', '25 mm', max(0, math.ceil(main_len/4)-1), 'One every 4 m bar')
F('Apartment inlet', 'Ball valve (محبس رئيسي)', '1"', 1, 'On the hallway wall at the entrance, 0.40 m')
F('Apartment inlet', 'PPR union (رقبة) / threaded adaptor', '25 mm × ¾"', 2, 'Either side of the valve')
F('Apartment inlet', 'Non-return valve (محبس عدم رجوع)', '¾"', 1, 'Protects the riser')

# branches: manifold (cold) or heater (hot) -> each outlet
fx_len = collections.defaultdict(lambda: {'cold': 0.0, 'hot': 0.0})
for o in OUT:
    if o['svc'] == 'hotsrc' or 'heater' in o['fixture'].lower(): continue
    foot = [o['x'], o['y']]
    if o['svc'] == 'cold':
        m_ = MANI[o['room']]; src = [m_['x'], m_['y']]; y0 = m_['h']; dia = 20; pn = 'PN20'
    else:
        H = HEATERS[HEAT_OF[o['room']]]; hs = [q for q in OUT if q['svc'] == 'hotsrc' and q['room'] == H['room']][0]; src = [hs['x'], hs['y']]; y0 = 1.95; dia = 20; pn = 'PN25'
    path = lpath(src, foot)
    pts3 = [[src[0], y0, src[1]]] + [[p[0], 0.035, p[1]] for p in path] + [[foot[0], o['h'], foot[1]]]
    L = plen(path) + y0 + o['h']
    if o['fixture'].startswith('Shower') and o['svc'] == 'cold': L += 0.95   # mixer → rain head
    fx_len[o['fixture']][o['svc']] += L
    if o['svc'] == 'cold': cold_m += L
    else: hot_m += L
    route(o['svc'], dia, pts3, o['fixture'], f"{o['item']} · {'cold' if o['svc']=='cold' else 'hot'} PPR 20 mm {pn} · {L:.1f} m")
    where = o['fixture']
    F(where, f"PPR pipe {o['svc']}", f'20 mm {pn}', round(L, 1), 'Measured on the 3D route (floor run + wall drops)')
    F(where, 'PPR reducing tee' if o['svc'] == 'cold' else 'PPR equal tee', '25×20 mm' if o['svc'] == 'cold' else '20 mm', 1, 'Take-off from the manifold / heater header')
    F(where, 'PPR elbow 90°', '20 mm', bends(path) + 2, 'Counted on the route: bends + down at the source + up at the wall')
    F(where, 'PPR coupling (جلبة)', '20 mm', max(0, math.ceil(L/4)-1), 'One every 4 m bar')
# outlet-end fittings per fixture
for name, f in FXN.items():
    low = name.lower(); outs = [o for o in OUT if o['fixture'] == name and o['svc'] in ('cold', 'hot')]
    if 'heater' in low:
        F(name, 'PPR female threaded elbow (كوع سن داخلي)', '20 mm × ½"', 2, 'Heater cold-in + hot-out')
        F(name, 'Ball valve (محبس) on heater inlet', '½"', 1, 'Isolates the heater')
        F(name, 'Safety / pressure-relief valve (صمام أمان)', '½"', 1, 'Usually supplied with the heater – confirm')
        F(name, 'Flexible hose (وصلة مرنة)', '½" × 40 cm', 2, 'Heater connections')
        continue
    if not outs: continue
    F(name, 'PPR female threaded elbow (كوع سن داخلي)', '20 mm × ½"', len(outs), 'One per wall outlet')
    if 'shower' in low:
        F(name, 'Concealed shower mixer body (خلاط دفن)', '½"', 1, 'Fixed during the rough-in at 1.10 m')
    elif 'washing' in low:
        F(name, 'Washing-machine tap (محبس غسالة)', '½" × ¾"', 1, 'At 0.60 m behind the machine')
    elif 'bidet' in low:
        F(name, 'Angle valve (محبس زاوية)', '½"', len(outs), 'One per supply outlet')
    else:
        F(name, 'Angle valve (محبس زاوية)', '½"', len(outs), 'One per supply outlet')
        F(name, 'Flexible hose (وصلة مرنة)', '½" × 40 cm', len(outs), 'Valve to fixture')
for rm in MANI:
    w_ = f'{RNAME0[rm]} manifold'
    F(w_, 'Concealed stop valve cold (محبس دفن)', '25 mm', 1, 'Isolates the room (1.00 m, behind an access cover)')
    if any(o['svc'] == 'hot' and o['room'] == rm for o in OUT): F(w_, 'Concealed stop valve hot (محبس دفن)', '20 mm', 1, 'Isolates the room (hot)')
    F(w_, 'PPR end cap / plug', '25 mm', 1, 'Closes the manifold header')
# heater supply: cold from its room manifold, hot header
for rm, H in HEATERS.items():
    hi = [o for o in OUT if o['fixture'] == H['name'] and o['svc'] == 'cold'][0]
    m_ = MANI[rm]; path = lpath([m_['x'], m_['y']], [hi['x'], hi['y']])
    L = plen(path) + 1.0 + 1.95; cold_m += L; fx_len[H['name']]['cold'] += L
    route('cold', 20, [[m_['x'], 1.0, m_['y']]] + [[p[0], 0.035, p[1]] for p in path] + [[hi['x'], 1.95, hi['y']]], H['name'], f'Heater inlet · cold PPR 20 mm PN20 · {L:.1f} m')
    F(H['name'], 'PPR pipe cold', '20 mm PN20', round(L, 1), 'Measured on the 3D route')
    F(H['name'], 'PPR reducing tee', '25×20 mm', 1, 'Take-off from the manifold')
    F(H['name'], 'PPR elbow 90°', '20 mm', bends(path)+2, 'Counted on the route')

# drains: fixture -> floor trap or stack; trap -> stack (75 mm); WCs -> stack (110 mm)
d50 = d75 = d110 = 0.0
fx_drain = {}
def droute(name, a, h, b, dia, info):
    path = lpath(a, b); L = plen(path) + h + 0.3
    yy = {50: 0.047, 75: 0.059, 110: 0.077}[dia]
    pts3 = ([[a[0], h, a[1]]] if h > 0 else []) + [[p[0], yy, p[1]] for p in path]
    route('drain', dia, pts3, name, info + f' · {L:.1f} m')
    return L, path
for d in DRN:
    if d['to'].startswith('trap:'):
        rm = d['to'][5:]; tgt = TRAPS[rm]; tname = f'floor trap ({RNAME0[rm]})'
    else:
        tgt = STACKS[d['to']]; tname = f"stack {d['to']}"
    L, path = droute(d['fixture'], [d['x'], d['y']], d['h'], tgt, d['dia'], f"UPVC {d['dia']} mm → {tname}")
    fx_drain[d['fixture']] = (d['dia'], round(L, 1), d['to'])
    if d['dia'] == 110: d110 += L
    else: d50 += L
    w_ = d['fixture']
    F(w_, 'UPVC drain pipe', f"{d['dia']} mm", round(L, 1), f'Measured on the 3D route to the {tname}')
    F(w_, 'UPVC elbow 87°', f"{d['dia']} mm", bends(path) + (1 if d['h'] > 0 else 0), 'Counted on the route (+ drop from the wall outlet)')
    low = w_.lower()
    if d['dia'] == 110:
        F(w_, 'WC pan connector (وصلة مرحاض)', '110 mm', 1, 'Floor-mounted WC')
        F(w_, 'UPVC Y-junction on stack', '110 mm', 1, 'Joins the stack')
    if 'basin' in low or 'sink' in low: F(w_, 'Bottle trap (سيفون) + waste', '1¼"', 1, 'Often supplied with the basin/sink – confirm')
    if 'washing' in low: F(w_, 'Standpipe trap (سيفون غسالة)', '50 mm', 1, 'Washing-machine drain')
    if 'dishwasher' in low: F(w_, 'Dishwasher spigot on sink trap', '50 mm', 1, 'Or a separate standpipe')
    if 'shower' in low: F(w_, 'Shower floor drain + trap', '50 mm', 1, 'Under the shower tray')
for rm, tp in TRAPS.items():
    st = 'S2' if rm == 'bath' else 'S1'
    name = f'Floor drain (gully trap) – {RNAME0[rm]}'
    L, path = droute(name, tp, 0.0, STACKS[st], 75, f'UPVC 75 mm floor trap → stack {st}')
    d75 += L; fx_drain[name] = (75, round(L, 1), st)
    F(name, 'Floor trap / gully (جاليتراب) 4 inlets + grating', '75 mm outlet', 1, 'One per wet room')
    F(name, 'UPVC drain pipe', '75 mm', round(L, 1), f'Measured on the 3D route to stack {st}')
    F(name, 'UPVC elbow 87°', '75 mm', bends(path), 'Counted on the route')
    F(name, 'UPVC Y-junction on stack', '110 × 75 mm', 1, 'Joins the stack')
for s in ('S1', 'S2'):
    F(f'Stack {s} (this floor)', 'Stack pipe clamp (قفيز)', '110 mm', 2, 'Two per floor height')
F('Pressure test', 'Test pump hire + gauge', '–', 1, '10 bar for 2 h before closing the chases')

plumb = []
for name, f in FXN.items():
    it = dict(name=name, room=f['room'])
    if fx_len[name]['cold']: it['cold_m'] = round(fx_len[name]['cold'], 1)
    if fx_len[name]['hot']: it['hot_m'] = round(fx_len[name]['hot'], 1)
    if name in fx_drain: it['drain'], it['drain_m'], it['to'] = fx_drain[name]
    plumb.append(it)
apt_fit = FIT
PLUMB_GEO = dict(routes=ROUTES, outlets=[o for o in OUT], manifolds=MANI, heaters=HEATERS, traps=TRAPS, stacks=STACKS,
                 inlet=INLET, wriser=WRISER, main_m=round(main_len, 1))
