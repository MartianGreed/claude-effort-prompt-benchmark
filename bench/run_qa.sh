#!/bin/bash
# Runs the page checks on runs in runs.json that produced a page and are not yet in qa.json.
cd "$(dirname "$0")"
D=$(cd .. && pwd)
args=$(python3 -c "
import json,os
done=json.load(open('qa.json')) if os.path.exists('qa.json') else {}
for r in json.load(open('runs.json')):
    if r['page'] and r['id'] not in done: print(f\"{r['id']}=$D/{r['folder']}/index.html\")
")
[ -z "$args" ] && { echo nothing to check; exit 0; }
node qa/qa.js qa.new.json qa/shots $args && python3 -c "
import json,os
a=json.load(open('qa.json')) if os.path.exists('qa.json') else {}
a.update(json.load(open('qa.new.json'))); json.dump(a,open('qa.json','w'),indent=1); os.remove('qa.new.json')"
