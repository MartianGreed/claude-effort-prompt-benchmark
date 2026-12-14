# Benchmark: Prompt Style × Effort Level on Claude Opus 5.5

[Version française](README.md)

This repository publishes the benchmark built for my YouTube video comparing **Anthropic effort levels** (`low`, `medium`, `high`, `xhigh`, `max`) against **three prompt styles** (old-school, modern, modern + exit criteria) on the same real front-end build task.

Every chart, table, and representative output is embedded below as screenshots so hosting the live app is not required. All **44 generated single-file HTML pages**, the **raw benchmark data** (session logs metrics, automated QA, blind judge scores and rationales), and the **interactive comparison app** are included for local inspection and reproducibility.

![Benchmark overview: 46 sessions across 5 effort levels and 3 prompt styles](screenshots/01-hero.png)

---

## Summary Results

46 clean sessions total (6 manual Series 1 runs + 40 automated Series 2 runs), targeting 3 generated pages per cell across 5 effort levels × 3 prompt styles. Numbers below are **medians** across sessions that produced a page (44 pages produced; 2 old-school sessions stopped by safeguards with no output).

| Effort | Prompt | Pages | Median active time | Median API cost | Median thinking tokens | Blind score (within-effort) | Blind score (cross-effort) |
| --- | --- | :---: | :---: | :---: | :---: | :---: | :---: |
| **low** | Old-school | 3/3 | 1m 57s | $1.16 | 337 | 4.0 / 10 | 3.5 / 10 |
| **low** | Modern | 3/3 | 1m 52s | $1.17 | 83 | **8.5 / 10** | **7.0 / 10** |
| **low** | Modern + criteria | 3/3 | **1m 22s** | **$1.11** | 200 | 6.5 / 10 | 5.0 / 10 |
| **medium** | Old-school | 3/4 *(1 refusal)* | 3m 57s | $1.74 | 1,365 | 6.0 / 10 | 5.0 / 10 |
| **medium** | Modern | 3/3 | **3m 03s** | **$1.57** | 838 | **8.0 / 10** | 7.0 / 10 |
| **medium** | Modern + criteria | 3/3 | 3m 05s | $1.70 | 1,316 | **8.0 / 10** | **7.5 / 10** |
| **high** | Old-school | 3/3 *(1 refusal resumed)* | 6m 15s | $2.65 | 9,260 | 5.0 / 10 | 6.0 / 10 |
| **high** | Modern | 3/3 | 7m 14s | $2.90 | 16,704 | **7.5 / 10** | **7.0 / 10** |
| **high** | Modern + criteria | 3/3 | **5m 16s** | **$2.32** | 8,807 | 7.0 / 10 | 6.5 / 10 |
| **xhigh** | Old-school | 2/3 *(2 refusals, 1 no page)* | 23m 48s | $7.43 | 90,742 | **7.5 / 10** | 6.0 / 10 |
| **xhigh** | Modern | 3/3 | 15m 42s | $5.11 | 65,835 | 7.0 / 10 | 6.5 / 10 |
| **xhigh** | Modern + criteria | 3/3 | **10m 58s** | **$3.96** | 46,528 | 7.0 / 10 | **7.5 / 10** |
| **max** | Old-school | 3/3 *(1 refusal resumed)* | 46m 40s | $19.30 | 218,895 | 6.5 / 10 | 8.0 / 10 |
| **max** | Modern | 3/3 | 41m 36s | $14.13 | 202,751 | **8.5 / 10** | **9.0 / 10** |
| **max** | Modern + criteria | 3/3 | **34m 00s** | **$12.74** | 158,345 | 6.0 / 10 | 6.5 / 10 |

---

## 1. The Task and the 3 Prompts

Every session gets the same task: build a **complete, responsive single-file HTML/CSS/JS product page** (in French) for the **Logitech G PRO X 2 LIGHTSPEED** headset (ref. `981-001263`), including a custom SVG headset visual, an interactive 3-mode connectivity selector (`LIGHTSPEED 2.4 GHz`, `Bluetooth`, `3.5 mm Jack`), and the exact same 25 product specs.

![Comparison of the 3 tested prompts](screenshots/02-prompts.png)

1. **Old-school** ([`bench/prompts/old.txt`](bench/prompts/old.txt) — 531 words, 13 all-caps emphasis words): role-play persona ("Awwwards-winning senior front-end developer"), all-caps commands (`IMPORTANT`, `CRITICAL`, `OBLIGATOIRE`, `NE SAUTE AUCUNE ÉTAPE`), mandatory 8-step `<brainstorm>` block, and 6-point `<verification>` ritual.
2. **Modern** ([`bench/prompts/new.txt`](bench/prompts/new.txt) — 128 words, 0 emphasis caps): the task, target visual style, and exact product facts. Nothing else.
3. **Modern + exit criteria** ([`bench/prompts/crit.txt`](bench/prompts/crit.txt) — 211 words, 0 emphasis caps): the modern prompt plus the two additions Anthropic recommends keeping — **purpose** ("convince a demanding PC gamer in seconds: key arguments come before the spec sheet") and **concrete stop conditions** ("verify these points once in the browser, fix what fails, then stop").

---

## 2. Testing Protocol and Methodology

![Full benchmark methodology](screenshots/12-method.png)

### Controlled setup
- **Model & harness**: Claude Opus 5.5 (`claude-opus-5-5`) in the Claude Code desktop app `2.1.334`, `auto` permission mode, one fresh empty directory per run, executed on December 11, 2026.
- **Series 1 (6 runs)**: launched manually (`oldschool-prompt-demo*` and `properwaytopromptdemo*`), `medium` to `xhigh`.
- **Series 2 (40 clean runs)**: launched automatically from a parent session in neutral folders (`runs/r01`–`r24` and `runs/r43`–`r58`), with an identical one-line neutral context preamble across all three prompts.
- **Effort verification**: `bench/metrics.py` reads `output_config.effort` directly from session API request logs (`effort_api` in [`bench/runs.json`](bench/runs.json)). Because `start_session` silently caps child effort at the parent session's effort level, the parent session was raised to `max` before launching `xhigh` and `max` batches.

### Shared-memory contamination incident (17 excluded runs)
Midway through the benchmark, preliminary findings were written to a shared agent memory store. Session hooks (`SessionStart` / `UserPromptSubmit`) exposed those entries to the next batch (`r25`–`r41`), and one session (`r35`) even read the refusal note mid-run.
- All 17 runs (`r25`–`r41`, plus unlaunched `r42`) were **excluded** and explicitly documented in [`bench/matrix.json`](bench/matrix.json).
- The memory store was purged, and all 16 `xhigh`/`max` runs were **relaunched in parallel** (`r43`–`r58`) so no session could see another's output. Runs `r01`–`r24` had already completed before those notes existed.

### Timing, cost, QA, and blind judging
- **Active duration**: first message to final response, excluding human approval waits (Series 1 `xhigh` had ~10 min of human approval wait removed from the timer).
- **Normalized API cost (`cost_norm`)**: Opus 5.5 API rates ($4/M input, $20/M output, $8/M cache write, $0.20/M cache read). Any already-cached system prompt on turn 1 is normalized as a cache write so run order does not skew cost.
- **Automated Playwright QA** ([`bench/qa/qa.js`](bench/qa/qa.js), [`bench/qa.json`](bench/qa.json)): checks all 25 product specs, flags any non-prompt figures with units, clicks all 3 connectivity modes to verify DOM state changes (`r51` native radio inputs verified manually), checks horizontal overflow at `375 px` and `1440 px`, and checks JS console/page errors.
- **Double-blind quality judging** ([`bench/judge.json`](bench/judge.json), [`bench/judge_cross.json`](bench/judge_cross.json)): screenshots (`hero`, slow-scrolled `full`, `mobile`) were renamed to random 3-letter codes (`bench/judge_key.json`) and scored 1–10 on `design`, `illustration`, `persuasion`, `mobile`, and `overall` by two independent AI judges (`A` and `B`) in opposite orders, with no access to prompt or folder names.
  - **Within-effort panels** (44 pages): judges agreed within 1 point on **40 / 44 pages**.
  - **Cross-effort panel** (15 pages — the median-scored page from each cell, [`bench/judge/cross/cross-{A,B}.json`](bench/judge/cross/cross-A.json)): directly compares pages across all 5 effort levels on one scale.

---

## 3. Detailed Findings

### Per-session spread (active time & API cost)

Each dot is one session; vertical ticks show medians; hollow red circles mark safeguard refusals that produced no page.

![Per-session duration and cost strip plots](screenshots/03-match.png)

### Effort level dominates prompt style

Going from `low` to `max` multiplies active time by **22.3×–24.9×** and API cost by **11.5×–16.6×**. At fixed effort, the prompt gap starts small and widens at higher effort:
- At `low`, modern + criteria costs **4% less** than old-school ($1.11 vs $1.16).
- At `xhigh`, it costs **47% less** ($3.96 vs $7.43) and finishes **54% faster** (10m 58s vs 23m 48s).
- At `max`, modern + criteria costs **34% less** ($12.74 vs $19.30) and plain modern costs **27% less** ($14.13 vs $19.30).

![Effort scaling bar charts for time and API cost](screenshots/04-effort.png)

### Under the hood: safeguard refusals and copied rituals

![Under the hood: safeguard refusals, copied rituals, response length, tool calls](screenshots/05-behaviour.png)

- **5 of 16 old-school sessions** hit Opus 5.5 safeguards (`stop_reason: "refusal"`, `category: "reasoning_extraction"`) because `<brainstorm>` asks the model to write out its reasoning:
  - `r03` (`medium`): stopped at 17 s ($0.80), **no page produced** (replaced by `r24`).
  - `r44` (`xhigh`): stopped after **11m 21s and $2.55** (72,202 thinking tokens), **no page produced**.
  - `r06` (`high`), `r50` (`xhigh`), `r57` (`max`): stopped then automatically resumed.
- **0 of 30 modern sessions** (`new` + `crit`) were stopped.
- **12 of 14 completed old-school sessions** printed `<brainstorm>`/`<verification>` blocks in their final response (median **4,035 chars** vs **2,351** for modern and **1,962** for modern + criteria), even though real browser testing happened regardless of the ritual.

### Quality: automated checks vs blind scoring

![Automated QA checks and blind judge scores](screenshots/06-quality.png)

- **Automated QA**: **44 / 44 pages** pass all 25 facts, working 3-mode selector, 0 overflow at 375 px, and 0 JS errors. Prompt style makes zero difference on baseline correctness.
- **Within-effort blind judging**: plain modern wins or ties on **4 of 5 effort levels** (7.5–8.5 / 10). Old-school places last at `low` (4.0), `medium` (6.0), and `high` (5.0).
- **Cross-effort blind judging**: old-school places last from `low` through `xhigh` (3.5–6.0). It only beats a **`low`-effort modern page (1m 52s, $1.17, scored 7.0/10)** when given **`max` effort (49m 15s, $19.30, scored 8.0/10)** — 16× the cost.
- **Exit-criteria trade-off at `max`**: telling the model to check once and stop saves significant time and cost, but caps polish at `max` effort (6.0 within-effort / 6.5 cross-effort vs 8.5 / 9.0 for plain modern).

### Where the time goes

![Phase timeline breakdown across efforts and prompts](screenshots/07-timeline.png)

Initial HTML writing barely scales (~1 min in `low` to ~4 min in `max`). Almost all extra time at `xhigh`/`max` goes into:
1. **Pre-write thinking**: ~3–5 s (83–337 thinking tokens) in `low` → **18–27 min** (~158k–219k thinking tokens) in `max`.
2. **Browser checks + edit loops**: ~7–16 s (0–1 edits) in `low` → **10–17 min** (6–41 edits) in `max`.

---

## 4. Visual Comparison of Generated Pages

### Side-by-side dashboard galleries

#### `low` effort (~1.5 min, ~$1.15)
![Side-by-side low effort gallery](screenshots/08-gallery-low.png)

#### `high` effort (~6 min, ~$2.60)
![Side-by-side high effort gallery](screenshots/09-gallery-high.png)

#### `max` effort (~34–47 min, ~$13–20)
![Side-by-side max effort gallery](screenshots/10-gallery-max.png)

### Representative full-viewport captures (1440×900)

| Old-school at `low` ([`runs/r07`](runs/r07/index.html)) — **3.5/10** cross-effort (1m 49s · $1.15) | Modern at `low` ([`runs/r01`](runs/r01/index.html)) — **7.0/10** cross-effort (1m 52s · $1.17) |
| :---: | :---: |
| ![r07 old-school low](screenshots/pages/low-old-r07.png) | ![r01 modern low](screenshots/pages/low-new-r01.png) |
| Flat schematic headset, templated layout. | Same time and cost: annotated headset, punchy headline, stat strip. |

| Modern at `high` ([`runs/r11`](runs/r11/index.html)) — **9.0/10** within-effort (9m 13s · $3.28) | Modern at `xhigh` ([`runs/r51`](runs/r51/index.html)) — **9.0/10** within-effort (14m 16s · $5.11) |
| :---: | :---: |
| ![r11 modern high](screenshots/pages/high-new-r11.png) | ![r51 modern xhigh](screenshots/pages/xhigh-new-r51.png) |
| Detailed metallic headset with interactive mic and ear-pad toggles. | Three-quarter headset render with USB dongle and hero connection selector. |

| Old-school at `max` ([`runs/r57`](runs/r57/index.html)) — **8.0/10** cross-effort (49m 15s · $19.30) | Modern at `max` ([`runs/r58`](runs/r58/index.html)) — **9.0/10** cross-effort (41m 36s · $12.64) |
| :---: | :---: |
| ![r57 old-school max](screenshots/pages/max-old-r57.png) | ![r58 modern max](screenshots/pages/max-new-r58.png) |
| First effort level where old-school beats `low` modern — at 16× the cost and after 1 refusal. | Top overall score in the cross-effort panel (unanimous 9/10). |

| Modern + criteria at `max` ([`runs/r52`](runs/r52/index.html)) — **6.5/10** cross-effort (36m 17s · $13.08) |
| :---: |
| ![r52 modern criteria max](screenshots/pages/max-crit-r52.png) |
| Refined visuals and hero mode selector, but the primary CTA is "Copier la référence" instead of "Add to cart", lowering conversion scores. |

---

## 5. Verdict

![Benchmark verdict](screenshots/11-verdict.png)

Write the task and the exact facts plainly, without all-caps emphasis or mandatory `<brainstorm>` rituals. Then pick the **effort level** — effort controls time and cost by an order of magnitude.

---

## 6. Run the Interactive Comparison Locally

```bash
git clone https://github.com/MartianGreed/claude-effort-prompt-benchmark.git
cd claude-effort-prompt-benchmark
python3 -m http.server 8765
```

Open [`http://127.0.0.1:8765/comparison/`](http://127.0.0.1:8765/comparison/) to browse all 44 live HTML pages side by side (`←` / `→` switches effort levels, `1`–`3` switches sessions).

```bash
# Rebuild comparison/index.html from bench/ JSON files
python3 bench/build.py

# Regenerate README screenshots (requires Chrome)
npm --prefix bench/qa install
node bench/qa/capture_readme_shots.js
```
