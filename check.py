"""Replays every program with separately written operations. usage: check.py runs.jsonl. Only the task inputs come from the study's generator."""
import sys, json, re
from world import make
def tk(s): return [t for t in re.split(r'[\s,;:_\-/|@]+', s) if t]
def ws(s, r): return re.sub(r'\s+', r, s.strip())
def keep(f): return lambda s: ''.join(filter(f, s))
def nth(i): return lambda s: (tk(s) or [''])[i]
J = lambda m: lambda a, b: (a + m + b)[:80] if len(a) + len(b) > 80 else a + m + b
S = dict(trim=str.strip, lower=str.lower, upper=str.upper, rev=lambda s: ''.join(reversed(s)), swapcase=str.swapcase, cap=str.capitalize,
  collapse_ws=lambda s: ws(s, ' '), digits=keep(str.isdigit), alpha=keep(str.isalpha), alnum=keep(str.isalnum),
  strip_punct=lambda s: re.sub(r'[^A-Za-z0-9\s]', ' ', s), first_tok=nth(0), last_tok=nth(-1), drop_first_tok=lambda s: ' '.join(tk(s)[1:]),
  to_dash=lambda s: ws(s, '-'), to_under=lambda s: ws(s, '_'), init_char=lambda s: s.strip()[:1], tail_char=lambda s: s[1:],
  join_u=J('_'), join_d=J('-'), join_s=J(' '), cat=J(''))
T = lambda g: tuple(zip(*g)); H = lambda g: tuple(r[::-1] for r in g); V = lambda g: g[::-1]
def cells(g): return [(r, c) for r, R in enumerate(g) for c, v in enumerate(R) if v]
def box(g): p = cells(g); R = [r for r, _ in p]; C = [c for _, c in p]; return min(R), max(R), min(C), max(C)
def mode(g): v = [x for R in g for x in R if x]; return max(set(v), key=v.count) if v else 1
def mp(g, f): return tuple(tuple(f(r, c, v) for c, v in enumerate(R)) for r, R in enumerate(g))
def crop(g):
    if not cells(g): return g
    a, b, c, d = box(g); return tuple(R[c:d + 1] for R in g[a:b + 1])
def left(g): return tuple(tuple([v for v in R if v] + [0] * R.count(0)) for R in g)
def fill(g):
    if not cells(g): return g
    a, b, c, d = box(g); m = mode(g); return mp(g, lambda r, k, v: v or (m if a <= r <= b and c <= k <= d else 0))
def outline(g):
    P = set(cells(g)); return mp(g, lambda r, c, v: 0 if {(r-1, c), (r+1, c), (r, c-1), (r, c+1)} <= P else v)
def big(g):
    todo, best = cells(g), set(); seen = set()
    for p in todo:
        if p in seen: continue
        comp, fr = {p}, [p]
        while fr:
            r, c = fr.pop()
            for q in ((r-1, c), (r+1, c), (r, c-1), (r, c+1)):
                if q in set(todo) and q not in comp: comp.add(q); fr.append(q)
        seen |= comp
        if len(comp) > len(best): best = comp
    return mp(g, lambda r, c, v: v if (r, c) in best else 0)
def two(f): return lambda a, b: a if (len(a), len(a[0])) != (len(b), len(b[0])) else tuple(tuple(map(f, x, y)) for x, y in zip(a, b))
G = dict(rot90=lambda g: T(V(g)), rot180=lambda g: H(V(g)), rot270=lambda g: V(T(g)), flip_h=H, flip_v=V, transpose=T, anti_tr=lambda g: T(H(V(g))),
  crop_nz=crop, invert_nz=lambda g: (lambda m: mp(g, lambda r, c, v: 0 if v else m))(mode(g)), grav_left=left,
  grav_down=lambda g: T(tuple(tuple([0] * R.count(0) + [v for v in R if v]) for R in T(g))),
  fill_bbox=fill, outline_nz=outline, recolor1=lambda g: mp(g, lambda r, c, v: int(v != 0)), largest_cc=big, shift_r=lambda g: tuple(R[-1:] + R[:-1] for R in g),
  overlay=two(lambda x, y: x or y), xor_nz=two(lambda x, y: 0 if x and y else x or y), mask_nz=two(lambda x, y: x if y else 0))
lim = lambda v: tuple(min(999, max(-999, int(x))) for x in v)
def running(v):
    o, t = [], 0
    for x in v: t += x; o.append(t)
    return lim(o)
def first_seen(v):
    o = []
    for x in v:
        if x not in o: o.append(x)
    return tuple(o)
Q = dict(rev=lambda v: tuple(reversed(v)), sort=lambda v: tuple(sorted(v)), neg=lambda v: tuple(0 - x for x in v), abs=lambda v: tuple(x if x >= 0 else -x for x in v),
  inc=lambda v: lim(x + 1 for x in v), dec=lambda v: lim(x - 1 for x in v), dbl=lambda v: lim(x + x for x in v), half=lambda v: tuple((x - x % 2) // 2 for x in v),
  tail=lambda v: tuple(v[i] for i in range(1, len(v))), front=lambda v: tuple(v[i] for i in range(len(v) - 1)), psum=running, diff=lambda v: lim(v[i + 1] - v[i] for i in range(len(v) - 1)),
  evens=lambda v: tuple(x for x in v if not x & 1), pos=lambda v: tuple(filter(lambda x: x > 0, v)), uniq=first_seen, rotl=lambda v: tuple(v[(i + 1) % len(v)] for i in range(len(v))),
  mod5=lambda v: tuple(x - 5 * (x // 5) for x in v), twice=lambda v: tuple(list(v) * 2)[:12], step2=lambda v: tuple(x for i, x in enumerate(v) if i % 2 == 0), sq=lambda v: lim(x ** 2 for x in v))
F = {'str': S, 'grid': G, 'seq': Q}
def go(f, c, x):
    for o in c: x = f[o](x)
    return x
if __name__ == '__main__':
    W = {}; n = bad = lab = 0
    for l in open(sys.argv[1]):
        r = json.loads(l); k = r['d'], r['w'], r['s']; f = F[k[0]]
        if k not in W:
            W = {k: []}
            for t in make(*k, 0, len(r['rows']))[2]:
                ref = t.ref_program.split('>'); E = [(e['x'], go(f, ref, e['x'])) for e, _ in t.train + t.hidden]; lab += sum(a[1] != b[1] for a, b in zip(E, t.train + t.hidden)); W[k].append((E, t.ref_program))
        if r['ref']: lab += r['ref'] != [x[1] for x in W[k]]
        for (st, u, p), (E, _) in zip(r['rows'], W[k]):
            n += 1; y = [go(f, p.split('>'), a) == b for a, b in E] if p else []
            bad += st != (0 if not p else 1 if all(y) else -1) or not all(y[:4]) or u > 3000
    print(f'{n} results replayed: {bad} verdict mismatches, {lab} label mismatches'); sys.exit(bool(bad or lab))
