# Builds blinded image sets per effort group for the judges.
# usage: python3 judge_prep.py <effort> [<effort> ...]
# Writes judge/<effort>/<code>/{hero,full,mobile}.png and judge_key.json (code -> run id), outside the judge folder.
import json, os, random, shutil, subprocess, sys, string

B = os.path.dirname(os.path.abspath(__file__))
runs = json.load(open(os.path.join(B, 'runs.json')))
keyp = os.path.join(B, 'judge_key.json')
key = json.load(open(keyp)) if os.path.exists(keyp) else {}
shots = os.path.join(B, 'qa', 'shots')
rng = random.Random(42)
used = set(key)
for eff in sys.argv[1:]:
    out = os.path.join(B, 'judge', eff)
    shutil.rmtree(out, ignore_errors=True)
    rs = [r for r in runs if r['effort'] == eff and r['page']]
    for r in rs:
        code = next((c for c, v in key.items() if v == r['id']), None)
        while code is None or (code in used and key.get(code) != r['id']):
            code = ''.join(rng.choice(string.ascii_uppercase) for _ in range(3))
        used.add(code)
        key[code] = r['id']
        d = os.path.join(out, code)
        os.makedirs(d)
        shutil.copy(os.path.join(shots, r['id'] + '-desktop.png'), os.path.join(d, 'hero.png'))
        subprocess.run(['sips', '--resampleWidth', '720', os.path.join(shots, r['id'] + '-full.png'), '--out', os.path.join(d, 'full.png')], capture_output=True)
        subprocess.run(['sips', '--resampleWidth', '375', os.path.join(shots, r['id'] + '-mobile.png'), '--out', os.path.join(d, 'mobile.png')], capture_output=True)
    print(eff, sorted(c for c, v in key.items() if any(x['id'] == v and x['effort'] == eff for x in rs)))
json.dump(key, open(keyp, 'w'), indent=1)
