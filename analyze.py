"""Planned analysis. The unit is the seed: worlds are drawn fresh for each one. usage: analyze.py runs.jsonl"""
import sys, json, random, math, collections
X = {}
for l in open(sys.argv[1]): r = json.loads(l); X[r['d'], r['w'], r['s'], r['arm']] = r
S = sorted({k[2] for k in X}); DD = ('str', 'grid', 'seq'); SH = ('STRUCT', 'HIER'); A = ('FIXED', 'LEARN', 'NOFEED', 'SHUFFLED', 'TEACHER')
rate = lambda d, w, s, a: sum(x[0] == 1 for x in X[d, w, s, a]['rows']) / len(X[d, w, s, a]['rows']); units = lambda d, w, s, a: sum(x[1] for x in X[d, w, s, a]['rows'])
assert all((d, w, s, a) in X for d in DD for w in SH + ('FLAT',) for s in S for a in A), 'incomplete'
def con(D, W, a, b):
    v = [sum(rate(d, w, s, a) - rate(d, w, s, b) for d in D for w in W) / len(D) / len(W) for s in S]; g = random.Random(7); o = sorted(sum(g.choice(v) for _ in v) / len(v) for _ in range(10000))
    up, dn = sum(x > 1e-12 for x in v), sum(x < -1e-12 for x in v); n = up + dn; p = min(1., 2 * sum(math.comb(n, i) for i in range(min(up, dn) + 1)) / 2 ** n) if n else 1.
    return sum(v) / len(v), o[250], o[9749], up, dn, p, sum(units(d, w, s, a) for d in D for w in W for s in S) / sum(units(d, w, s, b) for d in D for w in W for s in S)
show = lambda c: f'{100*c[0]:+.1f} points [{100*c[1]:+.1f}, {100*c[2]:+.1f}], seeds {c[3]} up {c[4]} down, p {c[5]:.2g}, operations {c[6]:.2f}x'
print('seeds', len(S), 'results', sum(len(r['rows']) for r in X.values()))
for d in DD:
    for w in SH + ('FLAT',): print(f'  {d:4s} {w:6s} ' + '  '.join(f"{a} {sum(rate(d, w, s, a) for s in S)/len(S):.1%}" for a in A) + f"  | wrong answers, LEARN {sum(x[0] == -1 for s in S for x in X[d, w, s, 'LEARN']['rows'])/300/len(S):.1%}")
Z = [('H1 text', con(['str'], SH, 'LEARN', 'FIXED'), .05), ('H2 grids', con(['grid'], SH, 'LEARN', 'FIXED'), .05), ('H3 sequences (new domain)', con(['seq'], SH, 'LEARN', 'FIXED'), .05), ('R1 recursion, all domains', con(DD, SH, 'LEARN', 'NOFEED'), .02)]
o = sorted(range(4), key=lambda i: Z[i][1][5]); hp = {}; mx = 0
for k, i in enumerate(o): mx = max(mx, min(1, Z[i][1][5] * (4 - k))); hp[i] = mx
print('PLANNED')
for i, (n, c, bar) in enumerate(Z): print(f"  {n}: {show(c)}, Holm p {hp[i]:.2g} => {'SUPPORTED' if c[0] >= bar and c[1] > 0 and hp[i] < .05 and (n[0] == 'R' or c[6] <= 1) else 'REVERSED' if c[2] < 0 else 'NOT SUPPORTED'}")
print('SECONDARY, no verdicts')
for d in DD:
    for n, W, a, b in (('recursion', SH, 'LEARN', 'NOFEED'), ('nothing shared', ['FLAT'], 'LEARN', 'FIXED'), ('shuffled lessons', SH, 'SHUFFLED', 'FIXED'), ('room left to teacher', SH, 'TEACHER', 'LEARN')): print(f'  {d:4s} {n}: {a} - {b} {show(con([d], W, a, b))}')
q = lambda a, i: sum(x[0] == 1 for (d, w, s, b), r in X.items() if b == a and w != 'FLAT' for x in r['rows'][i * 75:i * 75 + 75]) / (75 * 6 * len(S))
print('  by quarter of the stream: ' + '; '.join(f"{a} " + ' '.join(f'{q(a, i):.1%}' for i in range(4)) for a in A)); print(f"  learning time, all arms: {sum(r['learn_cpu'] for r in X.values()):.1f} CPU seconds")
