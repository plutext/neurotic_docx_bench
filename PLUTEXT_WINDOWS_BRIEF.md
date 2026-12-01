# Brief for a Windows session: why Word refuses docx4j's redlines

Written 2 December 2026 by the Mac session, on Jason's word ("let's try some/all of this on Windows. there the
failure modes may be different"). Read `plutext/docx4j/MAC_REPORT.md` first: it holds the Mac results this
brief follows on from.

**`PLUTEXT_MAC_BRIEF.md`'s ground rules apply here unchanged**, with "this Mac" read as "this Windows machine":
- never install, run or benchmark SuperDoc;
- Python side only (`uv sync`, no extras), no `pnpm`/`npm`/`npx`, and `BENCH_NO_UPDATE=1` in every shell;
- nothing leaves the machine without Jason's word (no push, PR, issue, upload or posted score);
- Word belongs to Jason: tell him before Word is driven, don't change its settings, and never click through a
  repair or recover prompt to get a result;
- the corpus is for scoring only.

## What the Mac found

Of 100 redline pairs, docx4j's compare failed on 8, and Word for Mac 16.115.2 refused or choked on 87 of the
other 92. Only 5 scored. Per pair: `plutext/docx4j/mac_step3_outcomes.csv`.
- **8 compare failures,** in docx4j or in our wrapper (`plutext/docx4j/Docx4jCompare.java`, which follows the
  `CompareDocuments` sample):
  - 5 × `InvalidOperationException: Refusing to add another rel with id rId4Rblagh` (and similar), in
    `handleRels` → `addTargetPart`;
  - 3 × `Error marshalling JaxbXmlPart /word/theme/theme12.xml` (or `/word/webSettings2.xml`): `part '…' not
    found` on save.
- **87 Word failures.** Word stopped on its "unreadable content… recover?" prompt while opening docx4j's file.
  A crash report confirms this for one case.
  - **17** of these files carry `w14:paraId`/`textId` ≥ 0x80000000, copied from the inputs.
  - **70** have valid paraIds, and their defect is unknown. **Finding it is the main job here.**

Word for Mac only says "unreadable content". Word for Windows can say more: its error's details can name the
part, line and column. That is why we're trying Windows.

## Limits

- **The bench's Word renderer is macOS-only** (`src/neurotic_docx_bench/render/word.py`, `scripts/word_pdf.py`
  drive Word through AppleScript). On Windows, `bench try run --renderer word` will not work. Don't port it.
- **The references are Word for Mac 16.115.** A Windows rendering scored against them mixes in Mac/Windows
  layout differences. So any score made here is indicative only, and never to be set beside the published
  tables.

## Setup

1. Clone the fork at this branch. Run `uv sync` with no extras, and set `BENCH_NO_UPDATE=1` in every shell.
2. Fetch the fixtures: `uv run bench fixtures get v1 --test redline`. Verify the sha256s.
3. Build the tryout set: `uv run bench try build-set --root <root>` (size 100, seed 20260927, the defaults).
   Check that its `pair_stem`s are the 100 in `mac_step3_outcomes.csv`.
4. Build docx4j at the commit Jason names. The Mac used `580a39da684c05be7d9c32ab35e7088a35061a45`
   (17.3.8-SNAPSHOT). Use a clean clone if the usual checkout shouldn't be touched.
5. Compile `plutext/docx4j/Docx4jCompare.java` (and `Docx4jPdf.java` if step 1 is redone) against that build.
   The Mac's classpath is in `docx4j-compare.sh`.

## Tasks, in order

1. **Regenerate the 100 redlines.** Run `java -Xmx3g -Djava.awt.headless=true -cp <cp> Docx4jCompare
   <base> <next> <out>` for each pair. Expect the same 8 failures, and record any difference. Delete any leftover
   `*.part.docx`; it is a half-written file, not an output.
2. **Offline, no Word.**
   - Validate every output's XML parts against the OOXML schemas (strict and transitional, with the `w14`/`w15`
     extensions).
   - Compare each output with its `next` input: new parts, rels, content types, and duplicate ids (`w:id` on
     `w:ins`/`w:del`/bookmarks/comments, `w14:paraId`).
   - Look for what the 70 share and the 5 that scored lack.
3. **Word for Windows: tell Jason first.** For a handful of files: `0a1badc333…` (the crash-report pair), two or
   three more of the 70, one of the 17, and one that scored on the Mac as a control:
   - Open each by hand. When the "unreadable content" error appears, open its **Details** and copy the text
     exactly. Then choose No / Cancel. Never recover.
   - Optionally, script the rest with PowerShell, which needs nothing installed:
     ```powershell
     $w = New-Object -ComObject Word.Application
     $w.Visible = $false
     $w.DisplayAlerts = 0                      # wdAlertsNone
     try { $d = $w.Documents.Open($path, $false, $true, $false); "opened"; $d.Close(0) }
     catch { "FAILED: " + $_.Exception.Message }
     $w.Quit()
     ```
     `Documents.Open`'s `OpenAndRepair` defaults to False. Record the message for every file.
   - **Control:** open Word's own reference redlines for the same pairs, including
     `8441c4ae21_sd_2517_localized_heading_styles…`, which crashed Word for Mac twice.
4. **Only on Jason's word:** render docx4j's outputs that open cleanly to PDF with Windows Word, and score them
   against the Mac references, labelled as indicative only.

## Report

Write `PLUTEXT_WINDOWS_REPORT.md` and hand it to Jason. Cover:
- Windows and Word versions;
- per file, whether it opened, plus Word's exact error and details text;
- what the 70 have in common, and the fix this points to (in docx4j or in our wrapper). Don't change docx4j
  yourself.

Commit it only on Jason's word, and don't push.
