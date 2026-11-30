# Versions of the Paper

One folder per version of *MERIDIAN*, each holding the PDF and the source archive that was, or is
to be, uploaded to arXiv. The working copy is `../meridian.tex`; nothing in this folder is edited
after its version is fixed. Each version also has a git tag. A draft that is not yet fixed has a row and no folder.

| Version | Date | Software inspected | Tag | arXiv | Pages |
|---|---|---|---|---|---|
| [v1](v1-2026-10-30/) | 30 October 2026 | 1.17.0, commit `55440ae` | `paper-v1` | [2610.41776v1](https://arxiv.org/abs/2610.41776v1), announced | 13 |
| [v2](v2-2026-11-24/) | 24 November 2026 | 1.24.0, commit `fc11108`; MotionMirror 0.2.0 | `paper-v2` | [2610.41776v2](https://arxiv.org/abs/2610.41776v2), announced 25 November 2026 | 27 |
| [v3](v3-2026-11-30/) | 30 November 2026 | design record as v2; checks on 1.25.0, commit `9193c20` | `paper-v3` | submitted 30 November 2026 as a replacement of 2610.41776 (submit/8451462), in processing; it will be 2610.41776v3 | 41 |

## Files

| File | SHA-256 (first 16) |
|---|---|
| `v1-2026-10-30/meridian-v1.pdf` | `279789df1645688b` |
| `v1-2026-10-30/meridian-v1-arxiv-source.tar.gz` | `b49f474f844cd4e7` |
| `v2-2026-11-24/meridian-v2.pdf` | `403b0cce478295ab` |
| `v2-2026-11-24/meridian-v2-arxiv-source.tar.gz` | `d86d31fbc364acca` |
| `v3-2026-11-30/meridian-v3.pdf` | `494669de94ac4c73` |
| `v3-2026-11-30/meridian-v3-arxiv-source.zip` | `a425261629c22ead` |

The v1 files are the ones in the repository at commit `d007e17`, when the arXiv identifier was
recorded. What changed between the versions is listed in the paper's own section "Changes in
Version 2" and "Changes in Version 3" and in each folder's `SUBMISSION.md`.

## Adding a Version

1. Edit `../meridian.tex` and `../references.bib`; rebuild as `../README.md` describes, including
   the arXiv archive.
2. Make `vN-YYYY-MM-DD/`, copy in `../meridian.pdf` as `meridian-vN.pdf` and
   `../arxiv/meridian-arxiv.tar.gz` as `meridian-vN-arxiv-source.tar.gz`, and write a
   `SUBMISSION.md` with the abstract and the comments line.
3. Add a row and the checksums above, commit, and tag the commit `paper-vN`.
4. After arXiv announces it, record the identifier in the table.
