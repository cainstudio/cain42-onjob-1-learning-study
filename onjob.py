"""ONJOB-1. A program search that learns, from programs already found while working, which operations to try first. No extra searching.
Candidates are tried in order of learned likelihood; a value already seen is never expanded twice. Cost: one unit per operation per example.
Arms (same tasks, same per-task limit, knowledge rebuilt every 25 tasks):
 FIXED     every operation equally likely; never learns
 LEARN     learns from its own finds: its better search produces the next lesson (the recursive loop)
 NOFEED    same learner, same schedule, but taught by FIXED's finds (no feedback)
 SHUFFLED  LEARN's lessons with the operation names permuted (negative control)
 TEACHER   same learner, taught by the true programs of past tasks (reference, not achievable)
usage: onjob.py domain world seed out.jsonl"""
import sys, json, random, math, heapq, collections, time
from world import *
N, BLOCK, LIMIT = 300, 25, 3000
class Know:
    """cost of part z after part a = -log((count(a,z) + 4 p(z)) / (count(a) + 4)), p(z) = (count(z) + 1) / (total + number of parts)"""
    def __init__(s, names, C=()):
        s.parts = {n: (n,) for n in names}; f = collections.Counter(x for c in C for x in c); n = sum(f.values()); p = {x: (f[x] + 1) / (n + len(names)) for x in names}
        bi = collections.defaultdict(collections.Counter)
        for c in C:
            for a, z in zip(('^',) + tuple(c), c): bi[a][z] += 1
        s.next = {a: sorted((-math.log((bi[a][x] + 4 * p[x]) / (sum(bi[a].values()) + 4)), x) for x in names) for a in ['^', *names]}
def solve(U, inv, K, xs, ys, limit):
    """Returns (chain or None, units spent)."""
    n = len(xs); units = 0; goal = {tuple(ys): ()}
    for f, g in inv.items():
        try: v = tuple(U[g](y) for y in ys)
        except Exception: continue
        units += n
        if tuple(U[f](z) for z in v) == tuple(ys): goal.setdefault(v, (f,))
        units += n
    s0 = tuple(xs); seen = {s0}; nx = K.next['^']; h = [(nx[0][0], 0, 0., s0, (), '^', 0)]; tick = 0
    while h:
        c, _, base, v, prog, prev, j = heapq.heappop(h); nx = K.next[prev]
        if j + 1 < len(nx): tick += 1; heapq.heappush(h, (base + nx[j + 1][0], tick, base, v, prog, prev, j + 1))
        part = nx[j][1]; P = K.parts[part]
        if units + n * len(P) > limit: return None, units
        w = v
        for o in P: f = U[o]; w = tuple(f(z) for z in w)
        units += n * len(P)
        if w in seen: continue
        seen.add(w); q = prog + P
        if w in goal: return q + goal[w], units
        b = base + nx[j][0]; tick += 1; heapq.heappush(h, (b + K.next[part][0][0], tick, b, w, q, part, 0))
    return None, units
if __name__ == '__main__':
    d, w, s, out = sys.argv[1], sys.argv[2], int(sys.argv[3]), open(sys.argv[4], 'a')
    D, _, T, blocks = make(d, w, s, 0, N); U = D.unary_ops; names = sorted(U); random.Random(f'order{s}').shuffle(names); inv, iu = inverses(d)
    perm = dict(zip(names, random.Random(f'perm{s}').sample(names, len(names)))); true = [tuple(t.ref_program.split('>')) for t in T]; finds = {}
    for arm in ('FIXED', 'LEARN', 'NOFEED', 'SHUFFLED', 'TEACHER'):
        K = Know(names); F = []; rows = []; cpu = 0.
        for i, t in enumerate(T):
            if i and i % BLOCK == 0 and arm != 'FIXED':
                t0 = time.process_time(); src = {'LEARN': F, 'NOFEED': finds['FIXED'], 'SHUFFLED': finds.get('LEARN'), 'TEACHER': true}[arm][:i]; C = [c for c in src if c]
                K = Know(names, [tuple(perm[o] for o in c) for c in C] if arm == 'SHUFFLED' else C); cpu += time.process_time() - t0
            p, u = solve(U, inv, K, [e['x'] for e, _ in t.train], [y for _, y in t.train], LIMIT); F.append(p)
            rows.append([0 if p is None else 1 if all(chain(U, p, e['x']) == y for e, y in t.hidden) else -1, u, '>'.join(p) if p else None])
        finds[arm] = F; out.write(json.dumps(dict(d=d, w=w, s=s, arm=arm, rows=rows, learn_cpu=round(cpu, 4), inverse_units=iu, inverses=inv, ref=[t.ref_program for t in T] if arm == 'FIXED' else None), separators=(',', ':')) + '\n'); out.flush()
