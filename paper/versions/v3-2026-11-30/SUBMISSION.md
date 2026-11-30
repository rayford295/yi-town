# Version 3: What Was Given to arXiv

Status: submitted on 30 November 2026 as a replacement of 2610.41776 (submit/8451462), in
processing when this was written. The paper's version 2 was never submitted, so arXiv numbers
this replacement v2.

## Files

- `meridian-v3-arxiv-source.zip`: the upload. It holds `meridian.tex`, `meridian.bbl`,
  `references.bib`, `README.txt` and 45 figures in `figures/`; the processor is pdfLaTeX, and
  BibTeX need not run.
- `meridian-v3.pdf`: the PDF built from the same source, 41 pages. Compare arXiv's own PDF with
  it once the replacement is announced: the Chinese text, the 32 figures, the 21 tables and the
  46 references.

The source is the repository at commit `6d29796`.

## Abstract

We report a research-through-design case of Yi Town, a bilingual browser game that one member of a long-distance couple made for the other, and what its maker could verify about it without using data from the recipient. Nine levels turn shared memories into tasks in a walkable pixel town; within four weeks the site grew an infirmary for the days after a quarrel, a page for a booked flight, and a request box that a pipeline of language models can answer. We reconstruct the design decisions from the project history and test selected interaction rules against the shipped software in twelve machine-run checks. After one online visit, 18 of 21 routes rendered offline in desktop Chromium. The progress decoder refused all 140,840 single-character substitutions and read 207 of 331,530 mutated codes as another state; 186 of those states cannot arise in ordered play, and of 5,664 mutations of the 20 codes that play can produce it accepted 24, all as such states. In a synthetic replay of the triage step, the model used in deployment passed 2 of 80 requests labelled for a person and escalated 21 of 40 in-scope ones. The case shows how such checks expose gaps between the rules a maker states and what a personal artefact does. The recipient's experience remains an open question. The site is at https://jingyifan.love and its source at https://github.com/rayford295/yi-town.

## Comments (suggested)

41 pages, 32 figures, 21 tables. Version 3 of the paper (the second on arXiv; the paper's version 2 of 24 November 2026 was not submitted): adds twelve machine-run checks of the shipped software and a main body of about ten pages; the second version's sections follow as appendices. See the appendix "Changes in Version 3". Design case; no recipient study reported.

## What Changed since Version 2

- New: twelve machine-run checks of the shipped software under three questions (rendering,
  rules, delegation), with their scripts and results in `paper/experiments/`; a main body of
  about ten pages; an illustrated system figure, an overview of the checks and four result
  figures; four references.
- Restructured: the second version's sections follow as appendices, with their diagrams redrawn.
- Corrected against the repository: the letter and the wedding open for one player since 1.18;
  example codes that pass the check character; the explanation of the four accepted swaps;
  line counts, the number of specifications and the time difference.
- Unchanged: no recipient study is reported.

## Open before the Next Version

- The flight numbers and times that the paper describes as masked are readable in the public
  repository's history and configuration.
- Version 1 is on arXiv under CC BY 4.0, while the paper says the photographs may not be
  redistributed.
