"""Standard library only. usage: verify.py [--full]
Checks file hashes, recomputes the whole analysis and the README numbers, and replays seed 1001 with separately written operations.
--full replays all 270,000 results instead (about half an hour or more)."""
import gzip, hashlib, os, re, shutil, subprocess, sys, tempfile
os.chdir(os.path.dirname(os.path.abspath(__file__))); bad = 0
def say(ok, m):
    global bad; bad += not ok; print('PASS' if ok else 'FAIL', m, flush=True)
for f in ('MANIFEST.sha256', 'FROZEN.sha256'): L = [l.rstrip('\n').split('  ', 1) for l in open(f)]; say(all(os.path.exists(p) and hashlib.sha256(open(p, 'rb').read()).hexdigest() == h for h, p in L), f'{f}: {len(L)} files match')
run = lambda *a: subprocess.run([sys.executable, '-B', *a], capture_output=True, text=True)
with tempfile.TemporaryDirectory() as t:
    with gzip.open('all.jsonl.gz', 'rb') as a, open(t + '/all', 'wb') as b: shutil.copyfileobj(a, b)
    L = open(t + '/all').read().splitlines(True); early = {}
    import json
    for l in L: r = json.loads(l); early.setdefault(f"runs/{r['d']}_{r['w']}_{r['s']}.jsonl", []).append(l)
    H = [l.rstrip('\n').split('  ', 1) for l in open('progress/RUNS.sha256')]; say(all(hashlib.sha256(''.join(early[p]).encode()).hexdigest() == h for h, p in H), f'{len(H)} runs published while the study was running are unchanged')
    o = run('analyze.py', t + '/all').stdout; say(bool(o) and o == open('analysis.txt').read(), 'analysis reproduces exactly')
    if '--full' not in sys.argv: open(t + '/all', 'w').write(''.join(l for l in L if json.loads(l)['s'] == 1001))
    c = run('check.py', t + '/all'); say(c.returncode == 0 and ' 0 verdict mismatches, 0 label mismatches' in c.stdout, 'replay: ' + c.stdout.strip())
R = open('README.md').read().replace('*', '')
for n, d, lo, hi, u, v, x in re.findall(r'^  (H\d|R1)[^:]*: (\S+) points \[(\S+), (\S+)\], seeds (\d+) up (\d+) down, p \S+, operations (\S+)x, Holm', o, re.M): say(f'{d} [{lo}, {hi}] | {u} / {v} | {x}x' in R, 'README ' + n)
for d, w, *p in re.findall(r'^  (\w+)\s+(STRUCT|HIER|FLAT)\s+FIXED (\S+)  LEARN (\S+)  NOFEED (\S+)  SHUFFLED (\S+)  TEACHER (\S+)', o, re.M): say(f'| {d} | {w} | ' + ' | '.join(p) + ' |' in R, f'README {d} {w}')
if '--full' not in sys.argv: print('NOTE: only seed 1001 was replayed. A changed verdict in another seed can go unnoticed if the manifest was changed too; use --full to check every result.')
print('OVERALL', 'FAIL' if bad else 'PASS'); sys.exit(bool(bad))
