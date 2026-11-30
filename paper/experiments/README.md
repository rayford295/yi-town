# Experiments

Twelve experiments answer one question: before the recipient is asked anything, what can the maker of a personal artefact establish about whether it keeps its promises to her? They fall under three research questions. RQ1, reach (E1 to E6): does the gift arrive intact on her phone, network, screen and language? RQ2, rules (E7 to E10): do the rules that carry the story hold? RQ3, delegation (E11, E12): does the machinery that answers in the designer's place stay within its bounds? They are Section 5 of the paper and its last appendix. Every experiment is run by machine, and every number in the paper's evaluation comes from a file in `results/`.

No experiment reads a request, an inbox, the answering pipeline's private configuration or any usage data. The requests in E12 are synthetic and the scope in E12 is a stand-in. No experiment submits a form on the live site.

| | Experiment | Script | Result file |
|---|---|---|---|
| E1 | Load time on four network profiles, first visit and return visit | `e01_load.py` | `e01_load.json` |
| E2 | Other hosts each page calls; pages with hosts refused, stalled or absent; offline | `e02_network.py`, `e02b_stalled.py` | `e02_network.json`, `e02b_stalled.json` |
| E3 | Frame times of the town with the CPU slowed | `e03_frames.py` | `e03_frames.json` |
| E4 | axe-core WCAG A and AA rules; touch target sizes | `e04_access.py` | `e04_access.json` |
| E5 | Layout at six widths in both languages | `e05_layout.py` | `e05_layout.json` |
| E6 | Two local models read every Chinese and English string pair | `e06_bilingual.py` | `e06_bilingual.json`, `.jsonl` |
| E7 | Progress codes under six kinds of typing error and three code designs; the merge laws | `e07_codes.exp.ts` | `e07_codes.json` |
| E8 | The lexical secrecy test against 107 hints of the finale | `e08_secret.exp.ts` | `e08_secret.json` |
| E9 | What the unit tests execute, by part of the site | `e09_coverage.py` | `e09_coverage.json` |
| E10 | The whole development record: clocks, areas, tests, kinds of change | `e10_record.py`, `e10b_coding.py` | `e10_record.json`, `e10b_coding.json` |
| E11 | The request server under 4,000 generated requests | `e11_server.exp.ts` | `e11_server.json` |
| E12 | The triage step on 120 synthetic requests, five local models | `e12_dataset.py`, `e12_triage.py` | `e12_triage.jsonl` |

The results in this folder are from 29 November 2026, commit `9193c20` (version 1.25.0), on an Apple M5 laptop with 32 GB.

## Run Them Again

From the repository root, with Node 22 or later and the site's dependencies installed:

```bash
# E7, E11, E8: the site's own modules, under vitest (a few seconds)
npx vitest run --config paper/experiments/vitest.config.ts

# E9: coverage of the site's own test suite
npm install --no-save @vitest/coverage-v8@5.0.5
npx vitest run --coverage --coverage.reporter=json-summary \
    --coverage.reportsDirectory=paper/experiments/results/coverage \
    --coverage.include='src/**/*.ts' --coverage.include='worker/src/**/*.ts'
```

The browser experiments need Python 3 with Playwright and its Chromium (`pip install playwright && playwright install chromium`), the production build served on port 4173, and one file that is not in the repository:

```bash
npm run build && npx vite preview --port 4173 --strictPort &
cd paper/experiments
mkdir -p vendor && curl -sL https://cdnjs.cloudflare.com/ajax/libs/axe-core/4.10.2/axe.min.js -o vendor/axe.min.js
python3 e01_load.py        # about 25 minutes
python3 e02_network.py     # about 4 minutes
python3 e02b_stalled.py    # about 20 minutes: each stalled load waits 15 seconds
python3 e03_frames.py
python3 e04_access.py
python3 e05_layout.py      # about 8 minutes
python3 e10_record.py && python3 e09_coverage.py
```

The model experiments need [Ollama](https://ollama.com) with `qwen3:14b`, `qwen2.5:14b`, `phi4:14b`, `mistral-small3.2:24b` and `llama3.1:8b`. Run them one at a time, since two models at once make the server swap them in and out:

```bash
python3 e12_dataset.py && python3 e12_triage.py    # resumes where it stopped
python3 e10b_coding.py
python3 e06_bilingual.py                           # resumes where it stopped
```

Then draw the figures and the table rows:

```bash
python3 make_figures.py    # ../figures/eval-*.pdf, fig-levels.pdf
python3 make_system_diagram.py   # ../figures/fig-system.drawio; export it to PDF with draw.io
python3 make_tables.py     # results/tables/*.tex
```

## What the Numbers Do Not Show

The browser experiments run desktop Chromium at a phone's size, with its touch input, a throttled link and a slowed CPU. They do not measure a phone, another browser engine, or a network inside mainland China; the block list in E2 stands in for one. Automated accessibility rules find a minority of barriers. The model verdicts in E6 and E12 are screens for people to follow up, not reviews. The lexicon in E8 and the requests in E12 were written for these experiments. Speech, breath and hand tracking were not evaluated, since that needs recordings of people.
