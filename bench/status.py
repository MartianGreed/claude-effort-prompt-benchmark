# prints "rid done|running|absent" per run in matrix.json
# done = last assistant record ends the turn (end_turn), or is the app's error message after a safeguard refusal.
import json, glob, os, time

B = os.path.dirname(os.path.abspath(__file__))
M = json.load(open(f'{B}/matrix.json'))
for rid in M:
    if M[rid].get('excluded'):
        continue
    fs = glob.glob(os.path.expanduser(f'~/.claude/projects/*DEMO-runs-{rid}/*.jsonl'))
    if not fs:
        print(rid, 'absent')
        continue
    recs = []
    for f in fs:
        for l in open(f):
            try:
                d = json.loads(l)
            except Exception:
                continue
            if d.get('type') == 'assistant':
                recs.append(d)
    recs.sort(key=lambda d: d.get('timestamp', ''))
    last = recs[-1] if recs else None
    age = time.time() - max(os.path.getmtime(f) for f in fs)
    stop = last['message'].get('stop_reason') if last else None
    done = (stop == 'end_turn' and age > 15) or (stop == 'refusal' and last.get('isApiErrorMessage') and age > 15)
    print(rid, 'done' if done else 'running', M[rid]['prompt'], M[rid]['effort'])
