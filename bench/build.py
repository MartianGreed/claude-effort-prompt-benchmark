# Builds comparison/index.html from runs.json, qa.json, judge.json and page/text.json.
import json, os, re

B = os.path.dirname(os.path.abspath(__file__))
DEMO = os.path.dirname(B)


def load(p, default):
    p = os.path.join(B, p)
    return json.load(open(p)) if os.path.exists(p) else default


runs = load('runs.json', [])
qa = load('qa.json', {})
judge = load('judge.json', {})
text = load('page/text.json', {})
matrix = load('matrix.json', {})

keep = ['id', 'series', 'style', 'effort', 'folder', 'active', 'wait', 'cost_norm', 'out', 'thinking', 'calls', 'tools',
        'fixes', 'final_chars', 'page_lines', 'skills', 'tags', 'refusals', 'refusal_cats', 'page', 'think', 'write', 'check', 'report']
out = []
for r in runs:
    d = {k: r[k] for k in keep}
    q = qa.get(r['id'])
    d['qa'] = {k: q[k] for k in ('facts', 'factsTotal', 'overflow375', 'overflow1440', 'selectorWorks', 'errors', 'extraFigures')} if q and 'facts' in q else None
    j = judge.get(r['id'])
    d['judge'] = j['mean'] if j else None
    out.append(d)

prompts = {}
for k in ('old', 'new', 'crit'):
    t = open(os.path.join(B, 'prompts', k + '.txt')).read().strip()
    prompts[k] = {'text': t, 'words': len(t.split()),
                  'caps': len([w for w in re.findall(r"\b[A-ZÀ-Ý]{4,}\b", t) if w not in
                               {'LIGHTSPEED', 'HTML', 'JAVASCRIPT', 'DONNÉES', 'PRODUIT', 'OBJECTIF', 'PROCESSUS', 'STRICT', 'SUIVRE',
                                'DANS', 'ORDRE', 'RITUEL', 'VÉRIFICATION', 'SAUTE', 'ÉTAPE'}])}
new = prompts['new']['text']
prompts['crit']['added'] = [line for line in prompts['crit']['text'].split('\n') if line.strip() and line not in new and not line.startswith('Crée')]
prompts['crit']['added'].append(" La page doit convaincre un joueur PC exigeant en quelques secondes : les arguments clés passent avant la fiche technique.".strip())

planned = sorted({v['effort'] for v in matrix.values()} | set(text.get('planned', [])))
data = {'cross': load('judge_cross.json', {}), 'runs': out, 'prompts': prompts, 'text': text, 'planned': planned}
tpl = open(os.path.join(B, 'page', 'template.html')).read()
html = tpl.replace('/*DATA*/null', json.dumps(data, ensure_ascii=False))
os.makedirs(os.path.join(DEMO, 'comparison'), exist_ok=True)
open(os.path.join(DEMO, 'comparison', 'index.html'), 'w').write(html)
print('runs', len(out), 'with qa', sum(1 for d in out if d['qa']), 'with judge', sum(1 for d in out if d['judge'] is not None))
