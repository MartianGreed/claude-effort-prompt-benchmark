import json, sys, collections, datetime, re, glob, os


def ts(s):
    return datetime.datetime.fromisoformat(s.replace('Z', '+00:00'))


B = os.path.dirname(os.path.abspath(__file__))
DEMO = os.path.dirname(B)
RUNS = [
    ('old', 'medium', 'oldschool-prompt-demo2', 's1'),
    ('old', 'high', 'oldschool-prompt-demo', 's1'),
    ('old', 'xhigh', 'oldschool-prompt-demo3', 's1'),
    ('new', 'medium', 'properwaytopromptdemo2', 's1'),
    ('new', 'high', 'properwaytopromptdemo', 's1'),
    ('new', 'xhigh', 'properwaytopromptdemo3', 's1'),
]
M = json.load(open(os.path.join(B, 'matrix.json')))
SKIP = {'6bea42be', '80f3b4c4'}

for rid, v in M.items():
    if v.get('excluded'):
        continue
    if glob.glob(os.path.expanduser(f'~/.claude/projects/*DEMO-runs-{rid}/*.jsonl')):
        RUNS.append((v['prompt'], v['effort'], 'runs/' + rid, 's2'))

out = []
DONE_ALL = '--all' in sys.argv
for style, eff, folder, series in RUNS:
    fs = sorted(
        p for p in glob.glob(os.path.expanduser(f"~/.claude/projects/*DEMO-{folder.replace('/', '-')}/*.jsonl"))
        if os.path.basename(p)[:8] not in SKIP
    )
    if not fs:
        continue
    f = fs[0]
    lines = [l for p in fs for l in open(p)]
    rows = [json.loads(l) for l in lines]
    msgs = {}
    order = []
    tools = collections.Counter()
    tu_ts = {}
    waits = []
    recs = []
    prompt = None
    firstwrite = None
    fixmsgs = set()
    fixacts = []
    lastres = None
    lasttext = {}
    for r in rows:
        t = r.get('timestamp')
        if r.get('type') in ('user', 'assistant') and t:
            recs.append((ts(t), r))
    recs.sort(key=lambda x: x[0])
    for i, (t, r) in enumerate(recs):
        m = r['message']
        if r['type'] == 'user':
            if isinstance(m['content'], str) and prompt is None:
                prompt = m['content']
                t0 = t
            elif isinstance(m['content'], list):
                for c in m['content']:
                    if c.get('type') == 'tool_result':
                        lastres = t
                        if c['tool_use_id'] in tu_ts:
                            name, tt = tu_ts[c['tool_use_id']]
                            d = (t - tt).total_seconds()
                            if d > 60 and name in ('Edit', 'Write', 'Bash'):
                                waits.append((tt, t))
            continue
        mid = m['id']
        if mid not in msgs:
            order.append(mid)
        msgs[mid] = m.get('usage', {})
        tend = t
        for c in m.get('content', []):
            if c['type'] == 'tool_use':
                tools[c['name']] += 1
                tu_ts[c['id']] = (c['name'], t)
                if firstwrite is not None:
                    inp = c['input']
                    cmd = inp.get('command', '') if c['name'] == 'Bash' else ''
                    if (c['name'] in ('Edit', 'Write') and inp.get('file_path', '').endswith('index.html')) or (
                        cmd and re.search(r"sed -i|open\(p, ?'w'|\.write\(|open\(p,'w'", cmd) and 'index.html' in cmd
                    ):
                        fixmsgs.add(mid)
                        fixacts.append(c['name'])
                if c['name'] == 'Write' and firstwrite is None and c['input'].get('file_path', '').endswith('index.html'):
                    firstwrite = t
                    k = i - 1
                    tw1 = recs[k][0]
            elif c['type'] == 'text':
                lasttext.setdefault(mid, []).append(c['text'])
    if not order:
        continue
    if lastres is None:
        lastres = tend
    tot = collections.Counter()
    for mid in order:
        u = msgs[mid]
        for k in ('input_tokens', 'cache_creation_input_tokens', 'cache_read_input_tokens', 'output_tokens'):
            tot[k] += u.get(k, 0) or 0
        tot['thinking'] += (u.get('output_tokens_details') or {}).get('thinking_tokens', 0) or 0
    u0 = msgs[order[0]]
    cost = (tot['input_tokens'] * 4 + tot['cache_creation_input_tokens'] * 8 + tot['cache_read_input_tokens'] * .2 + tot['output_tokens'] * 20) / 1e6
    norm = cost + (u0.get('cache_read_input_tokens', 0) or 0) * (8 - .2) / 1e6
    wait = 0
    cur = None
    for a, b in sorted(waits):
        if cur and a <= cur[1]:
            cur = (cur[0], max(cur[1], b))
        else:
            if cur:
                wait += (cur[1] - cur[0]).total_seconds()
            cur = (a, b)
    if cur:
        wait += (cur[1] - cur[0]).total_seconds()
    waits = [(a.isoformat()[11:19], b.isoformat()[11:19]) for a, b in waits]
    wall = (tend - t0).total_seconds()
    final = ' '.join(lasttext.get(order[-1], []))
    pp = os.path.join(DEMO, folder, 'index.html')
    page = open(pp).read() if os.path.exists(pp) else ''
    stops = [r['message'].get('stop_reason') for r in rows if r.get('type') == 'assistant']
    if stops and stops[-1] not in ('end_turn', 'refusal') and not DONE_ALL:
        continue
    if firstwrite is None:
        firstwrite = tend
        tw1 = tend
    d = dict(
        id=folder.split('/')[-1],
        series=series,
        style=style,
        effort=eff,
        folder=folder,
        session=os.path.basename(f)[:8],
        wall=round(wall),
        wait=round(wait),
        active=round(wall - wait),
        think=round((tw1 - t0).total_seconds()),
        write=round((firstwrite - tw1).total_seconds()),
        check=round((lastres - firstwrite).total_seconds() - wait),
        report=round((tend - lastres).total_seconds()),
        calls=len(order),
        out=tot['output_tokens'],
        thinking=tot['thinking'],
        cost=round(cost, 2),
        cost_norm=round(norm, 2),
        tools=sum(tools.values()),
        fixes=len(fixacts),
        fix_rounds=len(fixmsgs),
        final_chars=len(final),
        page_lines=sum(1 for l in page.splitlines() if l.strip()),
        page_kb=round(len(page.encode()) / 1024),
        skills=tools['Skill'],
        refusals=len({r['message']['id'] for r in rows if r.get('type') == 'assistant' and r['message'].get('stop_reason') == 'refusal'}),
        refusal_cats=sorted({(r['message'].get('stop_details') or {}).get('category', '?') for r in rows if r.get('type') == 'assistant' and r['message'].get('stop_reason') == 'refusal'}),
        page=bool(page),
        tags=('<brainstorm' in ' '.join(sum(lasttext.values(), []))) * 1 + ('<verification' in ' '.join(sum(lasttext.values(), []))) * 2,
        notes=sum(1 for c in tools if 'side-session-notes' in c),
        tool_detail=dict(tools),
        waits=waits,
        effort_api=sorted({json.loads(l).get('params', {}).get('output_config', {}).get('effort') for l in lines if '"api-request"' in l[:40]} - {None}),
    )
    out.append(d)

for d in out:
    print({k: v for k, v in d.items() if k not in ('prompt_clean', 'tool_detail')})
json.dump(out, open(os.path.join(B, 'runs.json'), 'w'), ensure_ascii=False, indent=1)
