# Merges judge/<effort>/scores-*.json into judge.json keyed by run id.
import glob, json, os

B = os.path.dirname(os.path.abspath(__file__))
key = json.load(open(os.path.join(B, 'judge_key.json')))
out = {}
for f in sorted(glob.glob(os.path.join(B, 'judge', '*', 'scores-*.json'))):
    who = os.path.basename(f)[7:-5]
    for code, s in json.load(open(f)).items():
        rid = key[code]
        out.setdefault(rid, {'code': code, 'by': {}})['by'][who] = s
for rid, d in out.items():
    ov = [s['overall'] for s in d['by'].values()]
    d['mean'] = round(sum(ov) / len(ov), 2)
    for k in ('design', 'illustration', 'persuasion', 'mobile'):
        d[k] = round(sum(s[k] for s in d['by'].values()) / len(ov), 2)
json.dump(out, open(os.path.join(B, 'judge.json'), 'w'), indent=1, ensure_ascii=False)
runs = {r['id']: r for r in json.load(open(os.path.join(B, 'runs.json')))}
for rid, d in sorted(out.items(), key=lambda x: (runs[x[0]]['effort'], runs[x[0]]['style'])):
    r = runs[rid]
    print(f"{r['effort']:7} {r['style']:5} {rid:24} {d['code']} overall={d['mean']:<5} " + ' '.join(f"{w}:{s['overall']}" for w, s in d['by'].items()))
