# Brief for the Mac session: docx4j through neurotic_docx_bench

Written 1 December 2026 by the docx4j-portfolio session, on Jason's word: "put the guard into our fork
(uncommitted until you say) and write the brief; the brief can go in our fork".

**This brief governs.** `AGENTS.md` is the upstream author's instructions for his own agents. Read it for how
the bench works, but where it differs from this brief, follow this brief.

## What this is for

docx4j has no public score against Microsoft Word. This bench scores tools against Word's own output, and it
can give docx4j two scores:
- **DOCX to PDF:** docx4j's PDF output against Word's PDF export.
- **Redline:** docx4j's compare (the `docx4j-diffx` module) against Word's Compare.

The reference PDFs were made by Word for Mac 16.115. This Mac runs Word for Mac 16.115.2, so it can render
docx4j's redlines the way the bench's ranked tables need.

## Ground rules

1. **Never install, run or benchmark SuperDoc**, in any form: the npm packages `superdoc` and
   `@superdoc-dev/sdk`, the PyPI package `superdoc-sdk`, the SuperDoc editor and its harness. Its licence binds
   on install and forbids competitive benchmarking.
   - **This fork removes SuperDoc** from `package.json`, `pnpm-workspace.yaml`, the `competitors` extra in
     `pyproject.toml`, and the SuperDoc runs in `bench.yaml` and `bench.smoke1.yaml`.
   - **Check before anything else:** each of these must find nothing:
     - `grep -n -E '"(superdoc|@superdoc-dev/[a-z-]+)"\s*:' package.json`
     - `grep -n 'superdoc-sdk' pyproject.toml`
     - `grep -n -E '^\s*-\s.*utils/superdoc' pnpm-workspace.yaml`
     - `grep -n -E '^\s*- name: .*superdoc' bench.yaml bench.smoke1.yaml | grep -v word_redlines_superdoc`

     Comment lines that only mention SuperDoc are fine, and so is the corpus entry `word_redlines_superdoc`,
     which is data: Word's own compares of documents from that collection. If any of the four checks finds a
     line, stop and tell Jason.
2. **Install the Python side only.** Never run `pnpm install`, `pnpm add`, `npm install` or `npx`. The bench
   itself runs `pnpm add` for any run pinned by an npm `package:`, so:
   - set `export BENCH_NO_UPDATE=1` in every shell;
   - never use `bench run`, `bench run-all` or `bench calibrate` without `--only`/`--config` limiting them to
     what this brief names.
   - Use `uv sync` with no extras. Never `--all-extras` or `--extra competitors`.
3. **Nothing leaves this Mac without Jason's word.** That means:
   - no `git push`;
   - no pull request or issue upstream;
   - no `bench results upload`, `bench fixtures upload`, `bench hub …`, `bench cases snapshot-upload` or
     `bench release-pages`;
   - no posting of scores anywhere.
4. **Word belongs to Jason.**
   - Tell him before Word is driven, since the bench opens Word through AppleScript and he shouldn't be using
     it then.
   - Don't change Word's settings.
   - If a modal dialog blocks a document (a repair prompt, for example), record which document and the dialog's
     text. Don't click through it to get a score.
5. **The corpus** comes from SuperDoc's public `docx-corpus` collection of web documents (ODC-By), and Word's
   outputs of it are the author's. Use them here for scoring only, and redistribute nothing.
6. **Count every failure.** A document docx4j can't convert or compare, or Word can't render, is reported with
   its count, never dropped. The bench scores a missing output as 0, and we keep it that way.

## Setup

1. **The fork:** `git clone https://github.com/plutext/neurotic_docx_bench.git`, at the commit holding this
   brief, then make the ground-rule 1 check.
2. **Python 3.14 with uv:** `export BENCH_NO_UPDATE=1; uv sync`. uv may re-lock, since `pyproject.toml`
   changed; that's expected. Then `uv pip list | grep -i superdoc` must print nothing.
3. **LibreOffice:** not needed. This brief uses only the `passthrough` and `word` renderers.
4. **docx4j:**
   - Use the docx4j checkout on this Mac, at the commit Jason names. The portfolio's reference is
     `VERSION_17_3_8` at a471fba28 or later.
   - Record `git rev-parse HEAD` and the version.
   - Build two small command-line wrappers in a scratch folder **outside** both repositories:
     - `docx4j-pdf <in.docx> <out.pdf>`: `Docx4J.toPDF` as in `docx4j-samples-docx-export-fo`'s
       `ConvertOutPDFviaXSLFO`, using the `IdentityPlusMapper` font mapper.
     - `docx4j-compare <base.docx> <next.docx> <out.docx>`: docx4j's compare as in
       `docx4j-samples-docx-diffx`'s `CompareDocuments`, writing a redline of tracked changes.
   - Note which fonts this Mac has. docx4j draws with the installed fonts, and fonts will move the PDF score.

## The runs, in order

Report after each step before starting the next.

**1. DOCX to PDF, the 400 documents of `--track docx_to_pdf`.** That's the published table: Jubarte 0.12.0
82.45, docxide-pdf 52.37, LibreOffice 47.87 and office2pdf 44.45.
- **The inputs:** find them from the track's definition (`src/neurotic_docx_bench/docx_to_pdf.py`, and
  `uv run bench docx-to-pdf --help`).
- **Convert:** each with `docx4j-pdf`, into one folder of `<stem>.pdf`. Log each failure and timeout; 120 s a
  document is a fair limit.
- **Score:** `uv run bench docx-to-pdf --track docx_to_pdf --score-only --tool docx4j --tool-version "docx4j
  <version>@<hash>" --location-to-score <pdf-folder> --json <out>/docx4j_docx_to_pdf.json`. If `--tool docx4j`
  is refused as an unknown label, read how `--score-only` labels a tool, and use the least change that works.
- **No Word is involved,** so this score is directly comparable with the published table.

**2. Calibration of this Word against the reference build, on the redline tryout set** (`uv run bench try
list`, 100 pairs).
- **What to do:** render Word's own compare of each pair with this Word (16.115.2), and score it against the
  reference PDF made by 16.115. The bench's "oracle-identity" (`word-identity`) is that row, and it scores 100
  on one build.
- **How:** use `src/neurotic_docx_bench/calibration.py`'s candidates, or a `bench try run --tool` that copies
  the pair's Word compare to `{out}`. Use `bench calibrate` only after reading `calibration_config` and
  confirming its runs are the calibration rows alone.
- **Report:** the mean, the median, and the spread.

**3. Redline, the same 100 pairs, with docx4j's compare:** for each fixture,
`uv run bench try run --fixture <stem> --task redline --tool "<docx4j-compare> {base} {next} {out}"
--renderer word --json <out>/try/<stem>.json`.
- **Report:** the same figures as the published table: scored out of 100, ITT mean and median, = 100, >= 90
  and < 50.
- **Read it beside step 2's calibration:** if calibration is near 100, the score can sit beside the published
  `redlines vs Word's compare` table (Jubarte 0.17.0 84.56 median, Docxodus 12.6.5 62.87, Apryse 43.17),
  quoted with the calibration figure. If calibration is well below 100, say so. The bench can then re-render
  the references with this Word, so docx4j is compared like with like.

**4. Only on Jason's word:** the full 3,502-pair redline set, and the accept-all and reject-all tests.

## The report

Write it as a short Markdown file outside the repository, and hand it to Jason. It covers:
- **The setup:** macOS version, Word 16.115.2, Java version, and docx4j's commit and version.
- **Fonts:** a list of the installed fonts, or a summary.
- **Each step:** the counts (input, scored, failed, timed out), the figures as the published tables give
  them, and the slowest and the failed documents with their errors.
- **Caveats:** the reference is Word for Mac; fonts; and the benchmark's author also writes Jubarte, the tool
  ranked first. Its adapters for other tools are his, though ours is ours.

Don't commit results to this fork. The fork's `results/` is the upstream author's history.
