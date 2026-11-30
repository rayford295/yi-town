# Paper and Report

The current manuscript is **version 3** (30 November 2026) of **MERIDIAN: Memory-Encoded Rituals for Intimacy across Distance in an Interactive, Asynchronous Neighbourhood**, by Jingyi Chen and Yifan Yang (corresponding author: yifan@jingyifan.love). It has the form of a submission to an HCI venue such as CHI: a main body of about ten pages, then appendices.

Version 1 (30 October 2026) is on arXiv as [arXiv:2610.41776](https://arxiv.org/abs/2610.41776) (cs.HC and cs.CY; CC BY 4.0). Version 2 (24 November 2026) is fixed in [`versions/`](versions/) and was never submitted. **Version 3 was submitted to arXiv on 30 November 2026 as a replacement of the same identifier and is in processing**; arXiv will number it v2. What was uploaded is in [`arxiv/`](arxiv/) and [`versions/v3-2026-11-30/`](versions/v3-2026-11-30/).

Version 3 asks one question: which properties of a one-person software gift can its maker verify without using data from the recipient? Twelve machine-run checks answer it under three questions: rendering (which routes render, and how fast, under simulated network conditions and screen sizes), rules (does the software implement the rules the design states for hand-carried progress and a secret ending) and delegation (what does the triage step pass and escalate on synthetic requests). The clearest finding is a rule that was stated and only half implemented: levels open in order, but the progress code's decoder accepts states that ordered play cannot produce. The checks use nothing from the recipient, and the paper reports no recipient study and no measured effect on intimacy. Everything in version 2 is kept as appendices. The scripts, the synthetic data, the raw results and the figure code are in [`experiments/`](experiments/).

```bibtex
@misc{chen2026meridian,
  title         = {{MERIDIAN}: Memory-Encoded Rituals for Intimacy across Distance in an Interactive, Asynchronous Neighbourhood},
  author        = {Chen, Jingyi and Yang, Yifan},
  year          = {2026},
  eprint        = {2610.41776},
  archivePrefix = {arXiv},
  primaryClass  = {cs.HC},
  url           = {https://arxiv.org/abs/2610.41776}
}
```

| File | Contents |
|---|---|
| [meridian.pdf](meridian.pdf) | Version 3: about 10 pages of main text, then references and appendices; 41 pages in all. |
| [experiments/](experiments/) | The twelve checks of Section 5: scripts, synthetic requests, raw results, and the code that draws the evaluation figures and table rows. |
| [meridian.tex](meridian.tex), [references.bib](references.bib) | Canonical manuscript and bibliography. Edit these files for subsequent revisions. |
| [review/2026-10-29/](review/2026-10-29/) | The 29 October review report, its evidence and change record, and the figures the manuscript uses. |
| [review/2026-11-24/](review/2026-11-24/) | Version 2: what was re-verified, and the check of every reference against its primary record. |
| [versions/](versions/) | One folder per version: the PDF and the arXiv source archive as fixed, with checksums and the steps to submit. |
| [arxiv/](arxiv/) | Generated standalone source, bibliography, preview PDF, upload archive and metadata, as uploaded for version 3. |
| `report-zh.pdf`, `report-zh.html` | Original Chinese feature report and its source; not updated by the manuscript review. |
| `figures/` | Original figures used by the Chinese report. Reviewed figures are stored separately. |

## Rebuild the Manuscript

With a TeX installation containing `acmart`, `CJKutf8` and the Arphic fonts, run from `paper/`:

```bash
pdflatex meridian
bibtex meridian
pdflatex meridian
pdflatex meridian
```

The existing TinyTeX installation may require adding its `bin/universal-darwin` directory to `PATH`. The evaluation figures (`figures/eval-*.pdf`) are drawn by `experiments/make_figures.py`.

## Rebuild the arXiv Draft

Run this only when a version is ready to be fixed: it replaces the version 2 files in `arxiv/` with the current manuscript.

```bash
python3 arxiv/make_arxiv.py
cd arxiv
pdflatex meridian
bibtex meridian
pdflatex meridian
pdflatex meridian
cp meridian.pdf meridian-preview.pdf
python3 make_arxiv.py --pack
```

The generator copies the canonical text and only referenced reviewed figures. It does not restore the former manuscript through text substitutions. The source archive includes both `.bib` and `.bbl`; arXiv currently supports bibliography processing from `.bib` and accepts a matching pre-generated `.bbl`.

Compilation here uses TeX Live 2026. Read [ARXIV.md](arxiv/ARXIV.md) and inspect the complete generated PDF before uploading.
