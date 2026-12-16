#!/bin/bash
# resumable: finished worlds are skipped, half-finished ones are redone
cd "$(dirname "$0")"; sha256sum -c FROZEN.sha256 --quiet || exit 1
for s in $(seq ${1:-1001} ${2:-1020}); do for w in STRUCT HIER FLAT; do for d in str grid seq; do f=runs/${d}_${w}_$s.jsonl
[ -e $f ] || { rm -f $f.tmp; nice -n 12 python3 -B onjob.py $d $w $s $f.tmp && mv $f.tmp $f || echo "failed $d $w $s"; }; done; done; done
cat runs/*_*_1*.jsonl > all.jsonl; python3 -B check.py all.jsonl > check.txt; python3 -B analyze.py all.jsonl > analysis.txt; date -u +%FT%TZ > FINISHED_AT_UTC
