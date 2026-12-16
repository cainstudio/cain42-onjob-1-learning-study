"""Task worlds. A task is a chain of one-argument operations, given by 4 input/output examples; 8 more are hidden.
STRUCT: each seed draws 5 hidden blocks of 2-3 operations; every task holds one block plus 1-2 other operations.
HIER: 4 small blocks and 4 large ones made of two small ones. FLAT (negative control): same lengths, nothing shared.
Behaviour is compared on 40 probe inputs: no two tasks behave alike, and none behaves like a chain of up to 2 operations."""
import sys, random
sys.path.insert(0, 'ops')
from domains import STR_EDIT_DOMAIN, GRID_2D_DOMAIN, Task, _gen_str_inputs, _gen_grid_inputs
class Seq:
    """Integer sequences. Written for this study; no arm was scored on it before the plan was published."""
    name = 'Seq'
    def q(v): return tuple(max(-999, min(999, x)) for x in v)
    unary_ops = {
        'rev': lambda v: v[::-1], 'sort': lambda v: tuple(sorted(v)), 'neg': lambda v: tuple(-x for x in v), 'abs': lambda v: tuple(abs(x) for x in v),
        'inc': lambda v, q=q: q([x + 1 for x in v]), 'dec': lambda v, q=q: q([x - 1 for x in v]), 'dbl': lambda v, q=q: q([2 * x for x in v]), 'half': lambda v: tuple(x // 2 for x in v),
        'tail': lambda v: v[1:], 'front': lambda v: v[:-1], 'psum': lambda v, q=q: q([sum(v[:i + 1]) for i in range(len(v))]), 'diff': lambda v, q=q: q([b - a for a, b in zip(v, v[1:])]),
        'evens': lambda v: tuple(x for x in v if x % 2 == 0), 'pos': lambda v: tuple(x for x in v if x > 0), 'uniq': lambda v: tuple(dict.fromkeys(v)), 'rotl': lambda v: v[1:] + v[:1],
        'mod5': lambda v: tuple(x % 5 for x in v), 'twice': lambda v: (v + v)[:12], 'step2': lambda v: v[::2], 'sq': lambda v, q=q: q([x * x for x in v])}
DOM = {'str': STR_EDIT_DOMAIN, 'grid': GRID_2D_DOMAIN, 'seq': Seq}
def inputs(d, g, n):
    if d == 'seq': return [tuple(g.randint(-9, 9) for _ in range(g.randint(4, 8))) for _ in range(n)]
    return [e['x'] for e in (_gen_str_inputs(g, n, 'mixed') if d == 'str' else _gen_grid_inputs(g, n, 'mixed'))]
def inverses(d):
    """operations that undo each other on every probe input: found by trying, not given"""
    U = DOM[d].unary_ops; P = inputs(d, random.Random(f'inverse|{d}'), 40); r = {}
    for f in U:
        for g in U:
            if all(U[g](U[f](p)) == p and U[f](U[g](p)) == p for p in P): r[f] = g
    return r, 4 * len(P) * len(U) ** 2
def chain(U, c, v):
    for o in c: v = U[o](v)
    return v
def make(d, world, seed, nl, nt):
    """If a draw of blocks cannot give enough distinct tasks, the blocks are drawn again (attempt 1, 2, ...). Nothing is searched or scored here."""
    for a in range(200):
        r = attempt(d, world, seed, nl, nt, a)
        if r: return r
    raise SystemExit('no world found')
def attempt(d, world, seed, nl, nt, a):
    g = random.Random(f'ONJOB1|{d}|{world}|{seed}' + (f'|{a}' if a else '')); D = DOM[d]; U = D.unary_ops; names = sorted(U); P = inputs(d, random.Random(f'probe|{d}'), 40)
    beh = lambda c: tuple(chain(U, c, p) for p in P)
    easy = {tuple(P)} | {beh((a,)) for a in names} | {beh((a, b)) for a in names for b in names}
    ok = lambda b: b not in easy and len(set(b)) >= 8
    blocks = []
    while len(blocks) < 5:
        c = tuple(g.choice(names) for _ in range(g.choice((2, 3)))); b = beh(c)
        if len(set(b)) >= 8 and b != tuple(P) and b not in {beh((a,)) for a in names}: blocks.append(c)
    if world == 'HIER':
        small = blocks[:4]; blocks = list(small)
        while len(blocks) < 8:
            a, b = g.sample(range(4), 2); c = small[a] + small[b]
            if c not in blocks and len(set(beh(c))) >= 8 and beh(c) not in easy: blocks.append(c)
            stuck = stuck + 1 if 'stuck' in dir() else 1
            if stuck > 300: return None
    seen = set(); out = []; tries = 0
    while len(out) < nl + nt:
        tries += 1
        if tries > 40 * (nl + nt): return None
        k = g.randrange(len(blocks)); b = blocks[k]; e = [g.choice(names) for _ in range(1 if world == 'HIER' and k > 3 else g.choice((1, 2)))]; i = g.randint(0, len(e)); c = tuple(e[:i]) + b + tuple(e[i:])
        if world == 'FLAT': c = tuple(g.choice(names) for _ in c)
        h = beh(c)
        if h in seen or not ok(h): continue
        I = inputs(d, g, 12); Y = [chain(U, c, x) for x in I]
        if len(set(Y[:4])) < 3: continue
        seen.add(h); ex = [({'x': x}, y) for x, y in zip(I, Y)]
        out.append(Task(task_id=f'{d}_{world}_{seed}_{len(out)}', domain=D.name, family=f'block{k}' if world != 'FLAT' else 'flat', train=ex[:4], hidden=ex[4:], source='onjob1', ref_program='>'.join(c)))
    return D, out[:nl], out[nl:], blocks
