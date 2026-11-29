"""Put a cover edited in Figma back on the site, with its animation.

    python3 assets/covers/import-figma.py <prefix> [export.svg]      e.g.  nrg, ah

The loop:
  1. Import the cover's standalone SVG (for example nrg/home-energy.svg) into Figma.
  2. Edit it, then export it as SVG with "Include 'id' attribute" checked, either over
     that same file or anywhere else (then pass the path).
  3. Run this script. It updates the cover in index.html, then re-runs export.py, which
     rewrites the standalone SVGs from index.html.

Figma keeps the drawing and the layer names, but drops what makes the cover move: the
classes the CSS animates and the SMIL animations. This script puts them back,
finding layers by NAME (Figma writes layer names as IDs on export). The layers it relies
on are listed per cover in COVERS below; keep their names when you edit. A layer name
can keep the cover's prefix (nrg-halo) and Figma's suffix for duplicates (prog_2).

Each run:
  - drops Figma's <style>, any old classes and animations (so a second run is a no-op);
  - prefixes every ID and url(#...) reference with the cover's prefix (no clashes on
    the page; an existing prefix is not doubled);
  - adds the story's classes (HOOKS). A class whose CSS animates `transform` goes on a
    wrapper group when the layer has its own transform, so CSS doesn't replace Figma's
    positioning; the wrapper takes the layer's name;
  - runs the point of light along its routes (LIGHT; a route can be drawn in several
    pieces with the same name) and turns the turbine blades around their hub (BLADES),
    as configured.
It stops with a message when a named layer is missing.
"""
import math
import os
import re
import subprocess
import sys
import xml.etree.ElementTree as ET

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
PAGE = os.path.join(ROOT, 'index.html')
NS = 'http://www.w3.org/2000/svg'
ET.register_namespace('', NS)
ET.register_namespace('xlink', 'http://www.w3.org/1999/xlink')

# Hook spec: class, moves (its CSS animates transform), attrs, each (attrs per layer of
# that name, in document order: there must be exactly that many).
COVERS = {
    'ah': dict(
        file='ah/ah-compact.svg', title='AH Compact',
        HOOKS={
            'todo': dict(cls='todo'),        # "Free delivery from 2 items" + its bar group
            'done': dict(cls='done'),        # "Free delivery unlocked"
            'c0': dict(cls='c0'), 'c1': dict(cls='c1'), 'c2': dict(cls='c2'),  # basket count
            'badge': dict(cls='badge', moves=True),
            'ok': dict(cls='ok', moves=True),
            'bar': dict(cls='bar', moves=True),
            'added': dict(cls='added', moves=True,  # the steppers, with their tap times
                          each=[{'style': '--t:2.6s'}, {'style': '--t:4.75s'}]),
        },
        CHILDREN={'groceries': 'bob'},     # every group directly inside lifts on hover
        LIGHT=dict(node='light', cls='dot', lines=['outbound', 'inbound'], seconds=7),
    ),
    'nrg': dict(
        file='nrg/home-energy.svg', title='Home energy app',
        HOOKS={
            'area': dict(cls='area'),
            'line': dict(cls='line', attrs={'pathLength': '1'}),
            'halo': dict(cls='halo', moves=True),
            'dot': dict(cls='dot', moves=True),
            'tip': dict(cls='tip', moves=True),
            'prog': dict(cls='prog', moves=True),
        },
        LIGHT=dict(node='light', cls='pk', lines=['supply', 'redelivery'], seconds=7,
                   behind=['pill_bg']),  # the light fades out under the frosted pills
        # A `blades` group turns around the centre of the `hub` layer next to it;
        # seconds per turn, in document order.
        BLADES=[8, 10.5],
    ),
}

if len(sys.argv) < 2 or sys.argv[1] not in COVERS:
    sys.exit(f'usage: import-figma.py <{"|".join(COVERS)}> [export.svg]')
P = sys.argv[1]
C = COVERS[P]
STANDALONE = os.path.join(ROOT, 'assets/covers', C['file'])
SRC = os.path.abspath(sys.argv[2]) if len(sys.argv) > 2 else STANDALONE


def tag(e):
    return e.tag.rsplit('}', 1)[-1]


def X(name):
    return f'{{{NS}}}{name}'


root = ET.parse(SRC).getroot()


def parents():
    return {c: p for p in root.iter() for c in p}


# 1. Clean: Figma's <style>, and whatever an earlier run added
for p in list(root.iter()):
    for c in list(p):
        if tag(c) in ('style', 'animate', 'animateMotion', 'animateTransform', 'set'):
            p.remove(c)
for e in root.iter():
    e.attrib.pop('class', None)

# 2. IDs: strip an existing prefix, add ours, keep them unique, update references
pre = re.compile(rf'^(?:{P}[-_])+')
old_ids, taken = {}, set()
for e in root.iter():
    i = e.get('id')
    if not i:
        continue
    base = pre.sub('', i) or i
    new, n = f'{P}-{base}', 1
    while new in taken:
        n += 1
        new = f'{P}-{base}_{n}'
    taken.add(new)
    old_ids.setdefault(i, new)
    e.set('id', new)
ref = re.compile(r'url\(#([^)]+)\)|^#(.+)$')
for e in root.iter():
    for k, v in e.attrib.items():
        if k != 'id' and '#' in v:
            e.set(k, ref.sub(lambda m: f'url(#{old_ids.get(m.group(1), m.group(1))})' if m.group(1)
                             else '#' + old_ids.get(m.group(2), m.group(2)), v))


def name(e):
    """The layer name a hook refers to: no prefix, no Figma duplicate suffix."""
    i = e.get('id', '')
    return re.sub(r'_\d+$', '', i[len(P) + 1:]) if i.startswith(P + '-') else None


def named(n, within=None):
    return [e for e in (within if within is not None else root).iter() if name(e) == n]


def one(n, within=None):
    found = named(n, within)
    if len(found) != 1:
        sys.exit(f'{P}: expected one layer named "{n}", found {len(found)}')
    return found[0]


def add_class(e, cls):
    e.set('class', (e.get('class', '') + ' ' + cls).strip())


def wrap(e, cls, attrs, wid):
    """Put e in <g id=wid class=cls>, at e's place."""
    p = parents()[e]
    w = ET.Element(X('g'))
    w.set('id', wid)
    w.set('class', cls)
    for k, v in attrs.items():
        w.set(k, v)
    idx = list(p).index(e)
    w.tail, e.tail = e.tail, None
    p.remove(e)
    w.append(e)
    p.insert(idx, w)
    return w


def unique_id(base):
    new, n = f'{P}-{base}', 1
    while any(e.get('id') == new for e in root.iter()):
        n += 1
        new = f'{P}-{base}_{n}'
    return new


# 3. Classes
for hook, spec in C.get('HOOKS', {}).items():
    found = named(hook)
    each = spec.get('each')
    if not found or (each and len(found) != len(each)):
        want = len(each) if each else "at least 1"
        sys.exit(f'{P}: expected {want} layer(s) named "{hook}", found {len(found)}')
    for k, e in enumerate(found):
        attrs = dict(spec.get('attrs', {}), **(each[k] if each else {}))
        if spec.get('moves') and e.get('transform'):
            wrap(e, spec['cls'], attrs, e.attrib.pop('id'))  # the wrapper takes the name
        else:
            for a in attrs:
                e.attrib.pop(a, None)  # re-added after the class: same order on every run
            add_class(e, spec['cls'])
            for a, v in attrs.items():
                e.set(a, v)

for holder, cls in C.get('CHILDREN', {}).items():
    for e in [c for c in one(holder) if tag(c) == 'g']:
        if e.get('transform'):
            wrap(e, cls, {}, unique_id(cls))
        else:
            add_class(e, cls)


# Geometry: affine matrices (a b c d e f) and absolute paths
def mul(m, n):
    a, b, c, d, e, f = m
    A, B, C_, D, E, F = n
    return (a * A + c * B, b * A + d * B, a * C_ + c * D, b * C_ + d * D, a * E + c * F + e, b * E + d * F + f)


def inv(m):
    a, b, c, d, e, f = m
    det = a * d - b * c
    return (d / det, -b / det, -c / det, a / det, (c * f - d * e) / det, (b * e - a * f) / det)


def apply(m, x, y):
    a, b, c, d, e, f = m
    return a * x + c * y + e, b * x + d * y + f


ID = (1.0, 0.0, 0.0, 1.0, 0.0, 0.0)


def matrix(t):
    m = ID
    for fn, args in re.findall(r'(\w+)\s*\(([^)]*)\)', t or ''):
        v = [float(q) for q in re.split(r'[\s,]+', args.strip())]
        if fn == 'translate':
            n = (1.0, 0.0, 0.0, 1.0, v[0], v[1] if len(v) > 1 else 0.0)
        elif fn == 'scale':
            n = (v[0], 0.0, 0.0, v[1] if len(v) > 1 else v[0], 0.0, 0.0)
        elif fn == 'rotate':
            r = math.radians(v[0])
            n = (math.cos(r), math.sin(r), -math.sin(r), math.cos(r), 0.0, 0.0)
            if len(v) == 3:
                n = mul(mul((1.0, 0.0, 0.0, 1.0, v[1], v[2]), n), (1.0, 0.0, 0.0, 1.0, -v[1], -v[2]))
        elif fn == 'matrix':
            n = tuple(v)
        else:
            sys.exit(f'{P}: unsupported transform {fn}()')
        m = mul(m, n)
    return m


def ctm(e):
    """From e's own space to the root's."""
    pm, chain = parents(), []
    while e is not root:
        chain.append(e)
        e = pm[e]
    m = ID
    for el in reversed(chain):
        m = mul(m, matrix(el.get('transform')))
    return m


def segments(d):
    """Absolute segments of a path: ('L', p0, p1) or ('C', p0, c1, c2, p1)."""
    toks = re.findall(r'[A-Za-z]|-?(?:\d+\.?\d*|\.\d+)(?:e-?\d+)?', d)
    out, i, cmd, x, y, sx, sy = [], 0, None, 0.0, 0.0, 0.0, 0.0
    while i < len(toks):
        if toks[i].isalpha():
            cmd = toks[i]
            i += 1
        rel, up = cmd.islower(), cmd.upper()
        if up == 'Z':
            out.append(('L', (x, y), (sx, sy)))
            x, y = sx, sy
            continue
        n = {'M': 2, 'L': 2, 'H': 1, 'V': 1, 'C': 6}.get(up)
        if n is None:
            sys.exit(f'{P}: unsupported path command {cmd}')
        v = [float(q) for q in toks[i:i + n]]
        i += n
        if up == 'H':
            v = [v[0] + (x if rel else 0), y]
        elif up == 'V':
            v = [x, v[0] + (y if rel else 0)]
        elif rel:
            v = [q + (x if k % 2 == 0 else y) for k, q in enumerate(v)]
        if up == 'M':
            x, y = sx, sy = v
            cmd = 'l' if rel else 'L'
            continue
        if up == 'C':
            out.append(('C', (x, y), (v[0], v[1]), (v[2], v[3]), (v[4], v[5])))
        else:
            out.append(('L', (x, y), (v[0], v[1])))
        x, y = v[-2], v[-1]
    return out


def bezier(s, t):
    w = ((1 - t) ** 3, 3 * (1 - t) ** 2 * t, 3 * (1 - t) * t * t, t ** 3)
    return tuple(sum(c * p[j] for c, p in zip(w, s[1:])) for j in (0, 1))


def fmt(v):
    return f'{v:g}'


# 4. Point of light: one dot runs along each line in turn, `seconds` per line
if 'LIGHT' in C:
    L = C['LIGHT']
    light = one(L['node'])
    to_light = inv(ctm(parents()[light]))
    def piece(e):
        """A line's segments in the light's space: ('L', p0, p1) or ('C', p0, c1, c2, p1)."""
        m = mul(to_light, ctm(e))
        return [(s[0], *[apply(m, *p) for p in s[1:]]) for s in segments(e.get('d'))]

    def flip(segs):
        return [(s[0], *s[:0:-1]) for s in reversed(segs)]

    def first(segs):
        return segs[0][1]

    def last(segs):
        return segs[-1][-1]

    # A route can be drawn in several pieces (a line broken around the pills): they are
    # chained from the free end of the first piece, nearest piece next, and any gap is
    # crossed in a straight line. A one-piece route keeps its drawn direction, or is
    # turned to start where the previous route ended.
    paths, lengths, starts, ends, routes = [], [], [], [], []
    for ln in L['lines']:
        pieces = [piece(e) for e in named(ln)]
        if not pieces:
            sys.exit(f'{P}: expected a layer named "{ln}", found 0')
        route = pieces.pop(0)
        others = [p for pc in pieces for p in (first(pc), last(pc))]
        if others:
            if min(math.dist(first(route), q) for q in others) < min(math.dist(last(route), q) for q in others):
                route = flip(route)
        elif ends and math.dist(last(route), ends[-1]) < math.dist(first(route), ends[-1]):
            route = flip(route)
        while pieces:
            end = last(route)
            k, rev = min(((i, r) for i in range(len(pieces)) for r in (False, True)),
                         key=lambda t: math.dist(end, last(pieces[t[0]]) if t[1] else first(pieces[t[0]])))
            pc = pieces.pop(k)
            pc = flip(pc) if rev else pc
            if math.dist(end, first(pc)) > 0.01:
                route.append(('L', end, first(pc)))
            route += pc
        d, length = [f'M{fmt(first(route)[0])} {fmt(first(route)[1])}'], 0.0
        for s in route:
            pts = s[1:]
            if s[0] == 'L':
                d.append(f'L{fmt(pts[1][0])} {fmt(pts[1][1])}')
                length += math.dist(pts[0], pts[1])
            else:
                d.append('C' + ' '.join(f'{fmt(a)} {fmt(b)}' for a, b in pts[1:]))
                prev = pts[0]
                for k in range(1, 41):
                    q = bezier(('C', *pts), k / 40)
                    length += math.dist(prev, q)
                    prev = q
        paths.append(''.join(d))
        lengths.append(length)
        starts.append(first(route))
        ends.append(last(route))
        routes.append(route)
    total = sum(lengths) + sum(math.dist(ends[k], starts[k + 1]) for k in range(len(paths) - 1))
    n = len(paths)
    pos, kp, kt, ks, ov, ot = 0.0, [], [], [], [], []
    for k in range(n):
        a, b = k / n, (k + 1) / n
        if k:
            pos += math.dist(ends[k - 1], starts[k])
            ks.append('0 0 1 1')
        kp += [pos / total, (pos + lengths[k]) / total]
        kt += [a, b]
        ks.append('0.45 0 0.55 1')
        pos += lengths[k]
        ov += ['0', '1', '1', '0']
        ot += [a, a + 0.15 * (b - a), b - 0.15 * (b - a), b]
    kp[0], kp[-1] = 0, 1
    add_class(light, L['cls'])
    light.set('opacity', '0')
    # Centre the light on its route: the motion moves its own (0, 0), so its contents are
    # shifted to sit around that point (Figma exports the dot from its corner).
    pts, stack = [], [(c, matrix(c.get('transform'))) for c in light]
    while stack:
        e, m = stack.pop()
        if e.get('d'):
            for s in segments(e.get('d')):
                pts += [apply(m, *p) for p in s[1:]]
        stack += [(c, mul(m, matrix(c.get('transform')))) for c in e]
    if not pts:
        sys.exit(f'{P}: the layer "{L["node"]}" has no shape to move')
    cx = (min(p[0] for p in pts) + max(p[0] for p in pts)) / 2
    cy = (min(p[1] for p in pts) + max(p[1] for p in pts)) / 2
    light.set('transform', f'translate({fmt(round(-cx, 3))} {fmt(round(-cy, 3))})')

    # Layers the light passes behind (`behind`): translucent shapes would let it show
    # through, so it fades out while it is under one (half faded when its centre is on
    # the edge, gone once it is fully under). Done in the opacity animation, so Figma
    # never sees it.
    behind = [e for n in L.get('behind', []) for e in named(n)]
    if behind:
        radius = (max(p[0] for p in pts) - min(p[0] for p in pts)) / 2
        boxes = []
        for e in behind:
            m = mul(to_light, ctm(e))
            if e.get('d'):
                q = [apply(m, *p) for s in segments(e.get('d')) for p in s[1:]]
            else:
                x, y = float(e.get('x', 0)), float(e.get('y', 0))
                w, h = float(e.get('width', 0)), float(e.get('height', 0))
                q = [apply(m, x, y), apply(m, x + w, y + h), apply(m, x + w, y), apply(m, x, y + h)]
            boxes.append((min(p[0] for p in q), min(p[1] for p in q), max(p[0] for p in q), max(p[1] for p in q)))
        # Shapes closer than the light's width count as one (no flicker between two pills)
        merged = True
        while merged:
            merged = False
            for i in range(len(boxes)):
                for j in range(i + 1, len(boxes)):
                    a, b = boxes[i], boxes[j]
                    if (a[0] - 2 * radius <= b[2] and b[0] - 2 * radius <= a[2]
                            and a[1] - 2 * radius <= b[3] and b[1] - 2 * radius <= a[3]):
                        boxes[i] = (min(a[0], b[0]), min(a[1], b[1]), max(a[2], b[2]), max(a[3], b[3]))
                        del boxes[j]
                        merged = True
                        break
                if merged:
                    break

        poly = []  # the whole motion path as points, with its running length
        for route in routes:
            for s in route:
                for p in ([s[1], s[2]] if s[0] == 'L' else [bezier(s, i / 40) for i in range(41)]):
                    if not poly or math.dist(poly[-1], p) > 1e-9:
                        poly.append(p)
        run = [0.0]
        for a, b in zip(poly, poly[1:]):
            run.append(run[-1] + math.dist(a, b))

        def point_at(f):
            target = f * run[-1]
            i = max(1, min(len(run) - 1, next((k for k, v in enumerate(run) if v >= target), len(run) - 1)))
            seg = run[i] - run[i - 1] or 1
            u = (target - run[i - 1]) / seg
            return (poly[i - 1][0] + u * (poly[i][0] - poly[i - 1][0]),
                    poly[i - 1][1] + u * (poly[i][1] - poly[i - 1][1]))

        def ease(spline, x):
            x1, y1, x2, y2 = (float(v) for v in spline.split())
            lo, hi = 0.0, 1.0
            for _ in range(40):
                s = (lo + hi) / 2
                bx = 3 * (1 - s) ** 2 * s * x1 + 3 * (1 - s) * s * s * x2 + s ** 3
                lo, hi = (s, hi) if bx < x else (lo, s)
            return 3 * (1 - s) ** 2 * s * y1 + 3 * (1 - s) * s * s * y2 + s ** 3

        def where(t):
            for j in range(len(kt) - 1):
                if kt[j] <= t <= kt[j + 1] and kt[j + 1] > kt[j]:
                    y = ease(ks[j], (t - kt[j]) / (kt[j + 1] - kt[j]))
                    return point_at(kp[j] + y * (kp[j + 1] - kp[j]))
            return point_at(1)

        def base(t):
            for j in range(len(ot) - 1):
                if ot[j] <= t <= ot[j + 1] and ot[j + 1] > ot[j]:
                    return float(ov[j]) + (t - ot[j]) / (ot[j + 1] - ot[j]) * (float(ov[j + 1]) - float(ov[j]))
            return float(ov[-1])

        def seen(p):
            vis = 1.0
            for x0, y0, x1, y1 in boxes:
                dx, dy = max(x0 - p[0], 0, p[0] - x1), max(y0 - p[1], 0, p[1] - y1)
                sd = math.hypot(dx, dy) if dx or dy else -min(p[0] - x0, x1 - p[0], p[1] - y0, y1 - p[1])
                vis = min(vis, max(0.0, min(1.0, 0.5 + sd / (2 * radius))))
            return vis

        samples = [(i / 1000, base(i / 1000) * seen(where(i / 1000))) for i in range(1001)]

        def simplify(p, tol=0.01):  # Ramer-Douglas-Peucker on (time, opacity)
            if len(p) < 3:
                return p
            (t0, v0), (t1, v1) = p[0], p[-1]
            k, worst = 0, -1.0
            for i in range(1, len(p) - 1):
                err = abs(p[i][1] - (v0 + (p[i][0] - t0) / (t1 - t0) * (v1 - v0)))
                if err > worst:
                    k, worst = i, err
            if worst <= tol:
                return [p[0], p[-1]]
            return simplify(p[:k + 1], tol)[:-1] + simplify(p[k:], tol)

        keep = simplify(samples)
        ot = [t for t, _ in keep]
        ov = [fmt(round(v, 3)) for _, v in keep]
    dur = fmt(L['seconds'] * n) + 's'
    ET.SubElement(light, X('animateMotion'), {
        'dur': dur, 'repeatCount': 'indefinite', 'calcMode': 'spline',
        'keyPoints': ';'.join('0' if v == 0 else '1' if v == 1 else f'{v:.4f}' for v in kp),
        'keyTimes': ';'.join(fmt(v) for v in kt), 'keySplines': ';'.join(ks),
        'path': paths[0] + ''.join('L' + p[1:] for p in paths[1:])})
    ET.SubElement(light, X('animate'), {
        'attributeName': 'opacity', 'values': ';'.join(ov),
        'keyTimes': ';'.join(fmt(v) for v in ot), 'dur': dur, 'repeatCount': 'indefinite'})

# 5. Turbine blades turn around the centre of their hub
if 'BLADES' in C:
    found = named('blades')
    if len(found) != len(C['BLADES']):
        sys.exit(f'{P}: expected {len(C["BLADES"])} layers named "blades", found {len(found)}')
    pm = parents()
    for e, seconds in zip(found, C['BLADES']):
        hub = one('hub', pm[e])
        m = matrix(hub.get('transform'))
        pts = []
        for s in segments(hub.get('d')):
            pts += [apply(m, *p) for p in s[1:]]
        hx = (min(p[0] for p in pts) + max(p[0] for p in pts)) / 2
        hy = (min(p[1] for p in pts) + max(p[1] for p in pts)) / 2
        hx, hy = apply(inv(matrix(e.get('transform'))), hx, hy)
        add_class(e, 'blades')
        anim = ET.Element(X('animateTransform'), {
            'attributeName': 'transform', 'type': 'rotate',
            'from': f'0 {hx:.2f} {hy:.2f}', 'to': f'360 {hx:.2f} {hy:.2f}',
            'dur': f'{fmt(seconds)}s', 'repeatCount': 'indefinite'})
        if e.get('transform'):
            anim.set('additive', 'sum')
        e.insert(0, anim)

# 6. Into index.html (CRLF kept), then refresh the standalone exports
inner = ET.tostring(root, encoding='unicode')
inner = inner[inner.index('>') + 1:inner.rindex('</')]
svg = (f'<svg class="{P}" viewBox="{root.get("viewBox", "0 0 800 500")}" fill="none" role="img" '
       f'aria-label="{C["title"]}">' + inner.rstrip() + '\n</svg>')
svg = '\n'.join('                ' + ln.strip() for ln in svg.split('\n') if ln.strip()).lstrip()
page = open(PAGE, newline='').read().replace('\r\n', '\n')
page, n = re.subn(rf'<svg class="{P}".*?</svg>', lambda m: svg, page, count=1, flags=re.S)
if n != 1:
    sys.exit(f'{P}: <svg class="{P}"> not found in index.html')
open(PAGE, 'w', newline='').write(page.replace('\n', '\r\n'))
print(f'{P}: cover updated in index.html ({len(svg) // 1024} KB)', flush=True)

if SRC == STANDALONE:
    os.remove(SRC)  # now in index.html (and in git); export.py writes it again
subprocess.run([sys.executable, os.path.join(ROOT, 'assets/covers/export.py')], check=True)
