# docx4j through neurotic_docx_bench — report

Mac session, 1 December 2026, following `PLUTEXT_MAC_BRIEF.md` in the plutext fork at `2c1c7b35`.
Nothing here has been pushed, uploaded or posted. Work files: `~/neurotic_bench_docx4j/`.

## Setup

| | |
|---|---|
| macOS | 26.4.1 (25E253), Apple A18 Pro, 6 cores, 8 GB |
| Word | Microsoft Word for Mac 16.115.2 (16.115.26112215); the references are 16.115 |
| Java | OpenJDK 21.0.11 (Temurin-21.0.11+10 LTS) |
| docx4j | `580a39da684c05be7d9c32ab35e7088a35061a45`, `docx4j-17.3.7-45-g580a39da6`, version 17.3.8-SNAPSHOT (contains the reference `a471fba28`); built from a clean clone in the session scratchpad, so `~/docx4j` and `~/.m2` were not touched |
| Bench | fork `2c1c7b35`, Python 3.14.10, uv `uv sync` with no extras (no SuperDoc package: checked); PyMuPDF 1.28.0, NumPy 2.5.1 |
| Fixtures | `bench fixtures get v1 --test docx_to_pdf --test redline` (hub commit `984e64d8`), 12,913 files, every one sha256-verified |

Ground rule 1: the four SuperDoc checks found nothing; `uv pip list | grep -i superdoc` prints nothing.
The only change in the fork's working tree is the re-locked `uv.lock` (uncommitted).

**Wrappers** (Java in the scratchpad, one JVM per document, `-Xmx3g`, headless):
- `docx4j-pdf in.docx out.pdf`: as `ConvertOutPDFviaXSLFO` — `ConfiguredPDFDocumentHandler` true,
  `PhysicalFonts.setRegex(null)`, `IdentityPlusMapper`, `Docx4J.toFO(…, FLAG_EXPORT_PREFER_NONXSL)`; the
  sample's classpath (its font jars: croscore, crosextra, symbol; not theme2023).
- `docx4j-compare base.docx next.docx out.docx`: as `CompareDocuments` — `Differencer.diff(newer, older, …,
  "someone", null, …)`, the sample's `handleRels`, the newer package saved with the diffed body.

## Fonts

- `/System/Library/Fonts` 80 files and `Supplemental` 290: macOS's own set (Arial, Times New Roman, Courier
  New, Georgia, Verdana, Tahoma, Trebuchet, Comic Sans, Impact, Microsoft Sans Serif, Wingdings, the Noto
  scripts, …). `/Library/Fonts` and `~/Library/Fonts` are empty.
- Word's own fonts (280 files, among them **Calibri, Cambria, Aptos, Century Gothic**) are only inside
  `Microsoft Word.app/Contents/Resources/DFonts`, which docx4j does not scan. So in these runs docx4j drew
  Calibri in Carlito, Cambria in Caladea and Aptos in Carlito (its logs say so, and suggest Akasia from the
  theme2023 jar for Aptos, which the sample's classpath doesn't carry). Segoe UI and Garamond are not on
  this Mac at all.
- Word made its reference PDFs with those fonts present. Font substitution is therefore part of every
  docx4j score below, as it is for the other converters in the published table (each on its author's
  machine).

## Step 1 — DOCX to PDF

**Document set.** The published table (Jubarte 0.12.0 82.45, docxide-pdf 52.37, LibreOffice 47.87,
office2pdf 44.45) is document set `c28442e9bb5a5deb`: the 400 conversions of
`results/wordcraft_20261014_fresh/conversions.csv`, with Word 16.115 PDFs made fresh for that cohort. It is
not `--track docx_to_pdf`, which pins 428 other documents with older Word PDFs. All 400 DOCX and Word PDFs
of the cohort are in fixture set v1 with matching sha256, so docx4j was scored on exactly the published
documents and references. (`bench docx-to-pdf` refuses `--track` with `--score-only` and refuses an unknown
`--tool` label; scoring by a scratch script that calls the bench's own `score_pdf_pair` the way the cohort's
`score_run.py` did — 144 dpi, renderer id `oracle:microsoft_word-16.115`, failures as 0 — needed no change
to the bench.)

**Counts.** Input 400; converted 400; failed 0; timed out 0 (limit 120 s). Scored 400. Conversion median
5.0 s a document including JVM start (3 in parallel), slowest 12.6 s
(`clean__e33a1cf779_6086d90a…`, 12.1 s `clean__3cf442621c_…`, 11.5 s `with_comments_tracking__468d82c575_…`).

**Scores** (raw v1, the figure the published table gives; pagefair beside it):

| Tool | Docs | Failed | ITT Mean | ITT Median | 95% CI (median) | = 100 | >= 90 | < 50 | Page mismatches |
|---|---|---|---|---|---|---|---|---|---|
| docx4j 17.3.8-SNAPSHOT@580a39da6 | 400 | 0 | 58.23 | 48.20 | [47.79, 49.81] | 1 | 31 | 221 | 40 |
| (pagefair) | | | 58.01 | 48.19 | [47.78, 49.65] | 1 | 31 | 222 | |

Beside the published rows (sorted by ITT median as the table is):

| Tool | ITT Mean | ITT Median | docx4j − tool, paired median difference [95% CI] | docx4j higher on |
|---|---|---|---|---|
| jubarte 0.12.0 † | 79.93 | 82.45 | −22.89 [−26.29, −19.72] | 30 / 400 |
| jubarte 0.11.0 † | 76.24 | 79.75 | −16.41 [−18.70, −13.29] | 35 |
| Wordcraft CLI 0.7.0 | 56.59 | 53.82 | −0.62 [−2.87, +0.03] | 182 |
| Wordcraft CLI 0.6.1 | 55.46 | 52.82 | −0.35 [−2.17, +0.81] | 193 |
| docxide-pdf 0.18.4 | 55.90 | 52.37 | +0.53 [−0.02, +1.71] | 217 |
| **docx4j** | **58.23** | **48.20** | | |
| LibreOffice 26.8.1.1 / libreoffice_convert_rust | 54.82 | 47.87 | +0.52 [+0.33, +1.22] | 267 |
| rdocx 0.16.0 | 50.69 | 45.90 | +1.38 [+0.87, +3.47] | 270 |
| office2pdf 0.8.1 | 48.66 | 44.45 | +2.63 [+1.31, +4.79] | 288 |
| pdfitdown 4.2.0 | 43.48 | 41.95 | +8.20 [+4.64, +11.88] | 349 |

The paired bootstrap is the table's own (2,000 resamples, seed 42), over the published per-document scores
in the cohort's `converters.jsonl`; recomputing each tool's ITT median from those scores gives the
published figure exactly. By the table's rule (sort by ITT median; "=" when the paired interval to the row
above includes 0) docx4j would sit at **3=**, with Wordcraft and docxide-pdf, sixth by median; its ITT mean
(58.23) is the highest of every non-Jubarte tool. It is significantly above LibreOffice, rdocx, office2pdf
and pdfitdown.

By corpus state (ITT mean / ITT median, 100 each):

| | clean | tracking_without_comments | with_comments_tracking | with_comments_clean |
|---|---|---|---|---|
| docx4j | 74.89 / 79.97 | 66.02 / 68.53 | 43.21 / 42.38 | 48.80 / 46.84 |
| jubarte 0.12.0 † | 85.22 / 90.78 | 77.09 / 82.16 | 77.70 / 80.11 | 79.71 / 80.63 |
| docxide-pdf 0.18.4 | 66.14 / 66.93 | 53.18 / 50.25 | 48.18 / 46.71 | 56.09 / 56.18 |
| LibreOffice | 67.11 / 69.33 | 62.00 / 65.47 | 42.98 / 42.12 | 47.19 / 45.33 |

docx4j leads every non-Jubarte tool on the two states without comments, and falls back on the two with
comments, where Word's PDF draws the comments in the margin.

Lowest documents (v1): 31.07 `clean__92f6ee8aac_…` (9 pages each), 33.66 `clean__daadabf34a_…`, 34.29
`with_comments_tracking__468d82c575_…` (Word 11 pages, docx4j 10).

**Scorer.** The run's scorer fingerprint (`5e481477e2196f6b`) differs from the cohort's
(`c0507bbb4029b849`); the scorer sources gained metrics after 14 October. Re-scoring 40 random docx4j PDFs
with the scorer code of that day (`25886b27`) gave identical v1 and pagefair scores (largest difference
0.0), so the comparison stands. Scoring ran on NumPy (torch, the `gpu` extra, isn't installed); the cohort
ran mostly on torch/MPS, which the bench's tests hold within 1e-3 of NumPy.

No Word was involved in step 1.

## Step 2 — calibrating this Word against the 16.115 references

**Method.** Oracle-identity: for each of the 100 tryout pairs (`bench try build-set`, seed 20260927; 83
tracked-changes-only, 17 with comments), the "tool" returns Word's own reference redline DOCX unchanged
(`bin/word-identity`), and `bench try run --renderer word` renders it with this Mac's Word 16.115.2 and scores
it against the reference PDF. A perfect match scores 100; anything less is the gap between this Word, as set up
here, and the Word that made the references. Word was driven by the bench's own `scripts/word_pdf.py` (with
Jason's approval).

**Word settings (set by Jason, not by the run).** Track Changes > Balloons: insertions and deletions inline;
formatting changes not shown; markup colour fixed to Red (renders `#b5082e`). Before these settings the mean was
about 43 (deletions and formatting in balloons). The references use colour "by author", which takes its colour
slot from the order of the Word session and can't be reproduced (upstream PR #193 says the same).

**Result** (`step2/loop.jsonl`, 1 December 2026):

| Pairs | Failed | ITT mean | ITT median | Min (scored) | Max | >= 90 | >= 95 | < 70 |
|---|---|---|---|---|---|---|---|---|
| 100 | 1 | 87.03 | 84.97 | 61.46 | 98.46 | 36 | 8 | 2 |

Split by the reference's main markup colour (counted from the text colours in the reference PDF):

| Reference colour | Pairs | Mean | Median | >= 90 |
|---|---|---|---|---|
| red `#d13438` | 38 | 89.58 | 93.22 | 33 |
| teal `#038387` | 28 | 84.99 | 84.76 | 0 |
| violet `#7160e8` | 11 | 83.22 | 83.97 | 0 |
| blue `#0078d4` | 8 | 84.73 | 84.77 | 0 |
| other / none | 15 | 88.40 | 87.13 | 3 |

Most of the remaining gap is colour: when the reference is red, this Word reaches a median of 93; for any
other colour the median stays near 85. No pair scored 100. The hue difference (`#b5082e` against `#d13438`)
probably explains some of the rest; layout differences probably explain the remainder.

**Failure.** `8441c4ae21_sd_2517_localized_heading_styles__vs__7e685cbab1_super_editor__ooxml_underline_rstyle_linked_combos`:
Word crashed opening it in both passes (EXC_BAD_INSTRUCTION, 11:12:23 UTC; "Microsoft Word got an error:
Connection is invalid"). Scored 0. Word's own document crashes Word, so this is a Word fault, not a tool
fault. The other 99 documents rendered and scored.

**What this means for step 3.** A tool's redline score through this Word is capped at around 87 mean / 85
median on these pairs. That is the ceiling to compare docx4j against, not 100.

## Step 3 — docx4j's redlines, rendered by this Word

**Method.** The same 100 pairs. The "tool" is `docx4j-compare base.docx next.docx out.docx` (above), and
`bench try run --renderer word` renders its output with this Word, set up as in step 2, and scores it against the
reference PDF. Run 1 December 2026, about 11:35–17:25 UTC, mostly unattended. Per-pair outcomes:
`mac_step3_outcomes.csv`.

**Result: not a measurement of docx4j's redline quality.** Only 5 of the 100 pairs produced a PDF.

| Outcome | Pairs | What happened |
|---|---|---|
| Scored | 5 | 50.36, 54.37, 47.52, 34.00, 41.32 (mean 45.51; the same five scored 85.64 in step 2) |
| docx4j compare failed: duplicate rel id | 5 | `InvalidOperationException: Refusing to add another rel with id rId4Rblagh. Target is media/image12.png` (and `rId11Lblagh`, `rId12Lblagh`, `rId38Rblagh`), in the wrapper's `handleRels` → `addTargetPart` |
| docx4j compare failed: save | 3 | `Error marshalling JaxbXmlPart /word/theme/theme12.xml` (2) and `/word/webSettings2.xml` (1), caused by `IOException: part '…' not found` in `ZipPartStore.saveJaxbXmlPart` |
| Word blocked on opening, ~245–273 s, then killed | 76 | the driver's timeout; no PDF |
| Word gave no PDF in under 40 s | 7 | after Word crashed late in the run (pairs 91–99) |
| Word crashed | 3 | "Connection is invalid" |
| Word opened nothing | 1 | "open produced 0 new documents" |

With failures as 0: ITT mean 2.28, median 0.

**Why Word blocked.** Word's crash report for one of the kills (`SIG_FORCE_QUIT`, 11:45:47 UTC, Word up 4 min
29 s, pair `0a1badc333_super_editor__missing_sectpr…`) shows the main thread in `NSAlert runModal` inside
`NSDocument initWithContentsOfURL`, with Word's "Recover Text Converter" loaded. Word had stopped on its
"unreadable content… do you want to recover the contents of this document?" prompt while opening docx4j's
file. Jason saw the same prompt on pair 1. The bench's driver is meant to answer that prompt with No (a refusal,
scored 0, because a repaired file measures Word's repair rather than the tool). Here it didn't answer, so each one
ran to the timeout. Either way such a pair scores 0, and clicking Yes would mean scoring Word's repair.

**What in docx4j's output Word objects to: partly known.**
- 17 of the 87 Word failures carry `w14:paraId`/`w14:textId` values ≥ 0x80000000, which the spec forbids and
  which Word reports as unreadable. They come from the inputs (`…_id_paraid_overflow` documents); docx4j copies
  them through.
- The other 70 have valid paraIds (pair `0a1badc333…`, the one in the crash report, among them). Their defect is
  not yet found.

**Why the driver didn't answer the prompt.** `scripts/word_pdf.py` reads and answers Word's alerts through
System Events UI scripting. Terminal.app, which ran the session, did not have Accessibility permission
(`osascript is not allowed assistive access (-25211)`), so the driver never saw the prompt. Each refused file
therefore waited out the AppleEvent timeout. Jason granted the permission on 2 December. A refused pair still
scores 0, but now in seconds, and the prompt's text is logged.

**Causes found offline (2 December), in docx4j 580a39da6 and the sample-derived wrapper.**
- **Duplicate relationship id (the 5 "Refusing to add another rel" failures).** In every case, one image
  relationship is used by two `a:blip`s in the same document.
  - `Differencer.registerRelationship` runs once per reference. Each time, it adds a fresh copy of the
    relationship with the same new id (`rId4Rblagh`) to `composedRels`.
  - `composedRels` is a `HashMap<Relationship, Part>` keyed by object, so both copies survive. `handleRels` then
    adds both, and docx4j refuses the second.
  - Fix: register each new id once.
- **Hyperlink relationships resolved against the wrong document (the 3 save failures, and more).**
  - A hyperlink only in `next` has its `r:id` looked up in `base`'s relationships, and vice versa.
  - When the id is absent there, the log says "Couldn't find rel rId13", and the output keeps a `w:hyperlink`
    whose `r:id` has no relationship.
  - When the id exists there, the wrong part is copied in. In `68526de79b…`, `rId7` is `base`'s theme.
  - That part is renamed on adding (`theme12.xml`, `webSettings2.xml`). On save, docx4j then looks for it in its
    source zip under the new name: `IOException: part '/word/theme/theme12.xml' not found`.
  - So there are two defects: the side chosen in `diffx2wml.xslt`'s `w:hyperlink` handling, and saving a
    lazily-loaded part renamed into another package.
  - Text insertions and deletions are the right way round: `w:ins` text comes from `next`, `w:del` from
    `base`.
- **Effect on Word's refusals.**
  - 8 of the 87 outputs (7 of the 70, 1 of the 17) have `r:id`/`r:embed` values with no relationship (163
    hyperlinks and 3 images among the 7), which is enough for "unreadable content".
  - One output (`dcf7dd476f…`) has no `word/_rels/document.xml.rels` at all.
  - No output points a hyperlink, image, header or footer at a part of the wrong type.
  - 63 have no relationship defect and valid paraIds.

**The main cause: deleted text written as `w:t`, not `w:delText` (2 December, tested with this Word).**
- **Every one of the 87 refused outputs** has `w:t` inside `w:del`. None of the 5 that scored do.
- **The bug.** In `diffx2wml.xslt`, the `dfx:del` template (around line 673) emits `w:del` and applies
  templates to its children. A text node there falls to the generic `text()` template (around line 298),
  which always writes `w:r/w:t`. Example from `0a1badc333…`: `<w:del …><w:r><w:t xml:space="preserve">Document
  without sectPr</w:t></w:r></w:del>`.
- **The test.** The package and body were narrowed down first. Word opens docx4j's package with `next`'s
  `document.xml`, and refuses `next`'s package with docx4j's `document.xml`. Then:
  - 5 outputs were tried as they were and with only `w:t`→`w:delText` changed inside `w:del`. All 5 were
    refused as they were, and all 5 opened when fixed.
  - With the same change, **58 of the 62 distinct unexplained outputs** opened. (Two of the 63 names were cut
    to the same 60 characters, so 62 files were tested.)
  - These fixed copies are diagnostics only: not docx4j's output, and not scored.
- **Still refused after the fix (4):** `2d9166078a_file_24…`, `a04e2d2749_ooxml_style_link…`,
  `a21c45464c_super_editor__shape_group…` and `e663016796_behavior__sd_2672_multipara_cell…`. Each has some
  further defect.

**The last 4, narrowed down with this Word (each step a Word open test).** Halving the body, then single
elements:
- **Inserted runs inside a deleted table row** (`2d9166078a…`, `a04e2d2749…`, `e663016796…`).
  - In each one, the failing element is a table whose rows are marked deleted (`w:trPr/w:del`), but whose
    cells still contain `w:ins` runs (4, 8 and 16 of them).
  - With those `w:ins` removed from the deleted rows, all three opened.
  - Rows marked inserted that contain `w:del` runs open fine.
  - One other output (`dcf7dd476f…`) has 2 `w:ins` in a deleted row and still opened, so this is the trigger
    in these three but not a rule.
- **`mc:Choice` without `Requires`** (`a21c45464c…`).
  - Each failing paragraph holds a deleted `mc:AlternateContent` (shapes and groups from `base`), and all 4 of
    its `mc:Choice` elements have lost the mandatory `Requires` attribute. `base` had `wps`, `wpg`, `wps`,
    `wps`.
  - Restoring them made Word open the file.
  - Likely cause: diffx moves a deleted element's attributes into the `del:` namespace. The CR-051 template
    for a deleted `mc:AlternateContent`/`mc:Choice`/`mc:Fallback` (commit `1cff2cd5c`) copies only the
    non-diffx attributes, and the general `@del:*` template drops the rest. So `del:Requires` is lost.
  - The same element also has an `mc:Fallback` holding a `w:p` inside a paragraph.

**So the 87 refusals come from:**
- `w:t` in `w:del`: all 87;
- `w14:paraId` ≥ 0x80000000 carried over from the input: 17;
- `r:id`/`r:embed` left without a relationship by the hyperlink lookup bug: 8;
- inserted runs inside a deleted table row: 3;
- `mc:Choice` that lost `Requires`: 1.

The driver now declines most repair prompts within seconds. It still timed out once (`a04e2d2749…`), and once
saw a prompt it could not press.

**Next.**
- Fix these in docx4j: `text()` under `dfx:del`; the hyperlink rel side; registering each rel once; saving
  renamed lazy parts; `del:` attributes on deleted `mc:` elements; `w:ins` in deleted rows; renumbering or
  dropping paraIds that are out of range.
- Then re-run step 3.
- See what Word for Windows says about the same files (`PLUTEXT_WINDOWS_BRIEF.md`).

## Caveats

- The reference is Word for Mac (16.115). Word for Windows lays out some documents differently.
- Fonts: Calibri, Cambria and Aptos were substituted by docx4j's metric clones (above).
- The benchmark's author also writes Jubarte, ranked first. The bench's adapters for the other tools are
  his; the docx4j wrappers here are ours.
- The corpus is SuperDoc's public docx-corpus (ODC-By) and Word's outputs of it are the author's: used here
  for scoring only, nothing redistributed.
