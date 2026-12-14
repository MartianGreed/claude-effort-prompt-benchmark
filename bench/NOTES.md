# Benchmark pipeline (prompt styles x effort), 2026-12-11

Runs: `matrix.json` (run id -> prompt style, effort). Series 1 = the 6 original folders in the repo root; series 2 = `runs/rNN`.
Prompts: `prompts/{old,new,crit}.txt`. New runs were started from the parent session with `start_session` (`cwd = runs/rNN`,
`effort` = cell effort, permission `auto`, model `claude-opus-5-5`, background `"Le dossier de travail est vide et a été créé
pour cette demande. Il n'y a pas d'autre contexte."`, prompt = the prompt text inside a ```text fence).
Parent effort must be >= child effort (`start_session` caps it silently).

1. `python3 status.py` — done/running per run.
2. `python3 metrics.py` — `runs.json` from session logs (skips unfinished runs).
3. `./run_qa.sh` — page checks + screenshots (`qa/shots`) for runs not yet in `qa.json`.
4. `python3 judge_prep.py <effort>` — blinded images in `judge/<effort>/<CODE>/`; key in `judge_key.json`.
   Two blind judge subagents per effort group write `judge/<effort>/scores-A.json` and `scores-B.json` (codes reviewed in opposite orders). `python3 judge_merge.py` -> `judge.json`.
   Cross-effort panel: `judge/cross` (`cross-A/B.json`), key `judge_key_cross.json`, merged into `judge_cross.json`.
5. `python3 build.py` — `comparison/index.html` from `page/template.html` + `page/text.json` (verdict and method copy).
6. `node qa/sections.js http://127.0.0.1:8765/comparison/index.html <dir>` — screenshot each section to review.

Refusals: `r03` (old, medium) stopped by Opus 5.5 safeguards, no page; `r24` replaces it. `r06` hit a refusal then resumed.
Capture pitfall: scroll-reveal sections need the slow scroll in `qa.js` (fixed); `BXO` was re-judged after the fix.

## Shared-memory contamination (15:00) and the rules since
- `r25`–`r42` are EXCLUDED (`matrix.json` `"excluded"`): the shared-memory hooks (`SessionStart` recent events, `UserPromptSubmit` recall)
  showed them benchmark findings the parent saved at 14:33, and run sessions shared testing tips the same way.
  `r35` even read the refusal note mid-run.
- Fix: the 9 memories written since 14:30 were backed up and purged (purge events carry no title or scope, so the hook shows nothing). `r01`–`r24` ran before any of them existed.
- Reruns `r43`–`r58` were launched together at 15:05 so none could see another's memory writes (runs only write at the end).
- Every refusal so far has `stop_details.category = "reasoning_extraction"` (old-school prompt, `<brainstorm>` demand).

## Final state (end of 2026-12-11)
- 46 clean sessions in the page: series 1 (6) + `r01`–`r24` + `r43`–`r58`. Excluded: `r25`–`r41` (memory leak), `r42` never launched.
- Old-school: 16 sessions, 5 stopped by safeguards (`reasoning_extraction`), 2 without a page (`r03`, `r44`).
- Judging: within-effort panels (`judge/<effort>/scores-A|B.json`, 44 pages, 40 within 1 point) and a 15-page
  cross-effort panel (`judge/cross`, `judge_cross.json`).
- Manual fixes: `r51` selector verified by hand (native radios); `r45` headline really overflows once its web font loads.
