# Brief for the Mac session: docx4j through neurotic_docx_bench

Written 1 December 2026 by the docx4j-portfolio session, on Jason's word: "put the guard into our fork
(uncommitted until you say) and write the brief; the brief can go in our fork". Updated 3 December 2026 by the
Linux session, on Jason's word ("update PLUTEXT_MAC_BRIEF.md based on current status and what a mac run could now
usefully run"), after steps 1 to 3 had run and docx4j's redline defects had been fixed.

**This brief governs.** `AGENTS.md` is the upstream author's instructions for his own agents. Read it for how
the bench works, but where it differs from this brief, follow this brief.

## What this is for

docx4j has no public score against Microsoft Word. This bench scores tools against Word's own output, and it
can give docx4j two scores:
- **DOCX to PDF:** docx4j's PDF output against Word's PDF export.
- **Redline:** docx4j's compare (the `docx4j-diffx` module) against Word's Compare.

The reference PDFs were made by Word for Mac 16.115. This Mac runs Word for Mac 16.115.2, so it is the only
machine that can render docx4j's redlines the way the bench's ranked tables need.

## Where things stand (3 December 2026)

Details: `plutext/docx4j/MAC_REPORT.md` (this Mac) and `PLUTEXT_WINDOWS_REPORT.md` (the Linux session).
- **Step 1, DOCX to PDF: done**, at docx4j `580a39da6`.
  - ITT mean 58.23 and median 48.20, on the published 400-document cohort.
  - That puts docx4j 3= by the table's rule.
- **Step 2, calibration: done.**
  - This Word, rendering Word's own compares of the 100 tryout pairs, scored a mean of 87.03 and a median of
    84.97 against the 16.115 references.
  - Most of the gap is the markup colour.
  - That is the ceiling for a redline score on this Mac.
- **Step 3, docx4j's redlines: not yet a measurement.**
  - Only 5 of the 100 pairs gave a PDF: 8 compares failed, and Word for Mac refused 87 outputs as "unreadable
    content".
  - The driver then waited out a timeout on each refusal, because Terminal lacked Accessibility permission.
    Jason granted it on 2 December.
- **The causes were found, and docx4j-76 has fixed them in docx4j:**
  - deleted text written as `w:t` (all 87 refusals);
  - out-of-range `w14:paraId` (17);
  - relationships looked up in the wrong document, and duplicate relationship ids (the 8 compare failures, and 8
    dangling `r:id`s);
  - inserted runs in deleted table rows (3), and an `mc:Choice` that lost `Requires` (1);
  - lost text: deleted paragraphs, equations, and text aligned into new tables;
  - then, on the Strict input `60697d46b7_strict01`: an embedded object's `w:objectEmbed` written outside its
    `mc:AlternateContent` (Word for Windows refused 3 redlines), a VML image id left dangling, and runs nested in
    runs.
- **Word for Windows now opens every redline it was given.**
  - In round `ndb-17-w5` (2 December, Word 16.0.20326.20318, through the Linux session's bridge to a Windows VM),
    all 99 tested opened silently.
  - Pair 078 was left out because its document holds a sideloaded add-in's task pane.
  - The Linux session's offline checks of the same files found no structural defect. Accepting all changes gives
    `next`'s text exactly in 100 of 100 pairs, and rejecting all gives `base`'s exactly in 100 of 100.
- **What hasn't happened yet:**
  - Word for Mac hasn't opened the fixed redlines.
  - None of them has been scored.
  - Word for Windows can't give the score, because the references are Word for Mac's.

That score is what this run is for.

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
   - Don't change Word's settings. The Track Changes settings he made for step 2 (insertions and deletions
     inline, formatting not shown, markup colour Red) must still be in place; ask him to confirm, don't check
     by changing them.
   - If a modal dialog blocks a document (a repair prompt, an add-in prompt), record which document and the
     dialog's text. Don't click through it to get a score. A redline Word repairs or refuses scores 0.
5. **The corpus** comes from SuperDoc's public `docx-corpus` collection of web documents (ODC-By), and Word's
   outputs of it are the author's. Use them here for scoring only, and redistribute nothing.
6. **Count every failure.** A document docx4j can't convert or compare, or Word can't render, is reported with
   its count, never dropped. The bench scores a missing output as 0, and we keep it that way.

## Setup

1. **The fork:** pull to the commit holding this brief, then make the ground-rule 1 check again.
2. **Python:** `export BENCH_NO_UPDATE=1; uv sync`, then `uv pip list | grep -i superdoc` must print nothing.
3. **Your work folder:** keep `~/neurotic_bench_docx4j/` from steps 1 to 3 (`bin/`, `tryout_root/`, `step2/`,
   the step 3 folder). Leave the old step 3 folder as it is, and write each new run into a new folder.
4. **docx4j, two configurations.** Build each from a clean clone in the session scratchpad, as before, so
   `~/docx4j` isn't touched. Record `git rev-parse HEAD`, `git describe` and the version.
   - **A, as published:** `https://github.com/plutext/docx4j`, branch `VERSION_17_3_8`.
     - Use the newest commit on GitHub when you start: `0057c2a8c` on 3 December, or later. It must contain
       `ec9c088f8`, the last of the Word fixes (check with `git merge-base --is-ancestor ec9c088f8 HEAD`).
     - diffx is the released `pso-diffx` 1.3.4 that docx4j's pom names.
     - Anyone can build this today. Neither Word has opened its redlines yet. docx4j-76 expected A to differ
       from B where strict nesting matters: a deleted run or row written inside an inserted element, so that
       accepting or rejecting doesn't give back either document.
     - **The Linux session's offline pass of A, at `0057c2a8c` on 3 December, found no such case.** It ran the
       same checks as on B's outputs:
       - all 100 pairs compare;
       - no structural defect except a thumbnail relationship that one `next` input names but doesn't hold;
       - the same 11 files with schema errors as B;
       - accepting all changes gives `next`'s text exactly, and rejecting all gives `base`'s exactly, in all 100;
       - no revision inside another anywhere.
     - **A's redlines still differ from B's in 32 pairs**, with 3,716 insertions and 6,867 deletions against
       B's 3,620 and 6,782. Some of that comes from docx4j-core commits after B's `0b1a91a0c`, not from strict
       nesting.
     - These checks once missed defects Word refused (an unwrapped `w:objectEmbed`, runs inside runs), so
       they are no promise of what Word for Mac will do.
     - `2532f5de2` stops the compare treating Word's save bookkeeping as changes: `w:rsid*`, `w14:paraId`,
       `w14:textId`, `w:proofErr` and `w:lastRenderedPageBreak`. On 3 December it was local, not pushed. If
       Jason pushes it before you start, A includes it. It changes redlines a lot where a pair's two sides were
       saved separately, so say in the report whether A has it.
   - **B, as Word for Windows tested in `ndb-17-w5`:** A's commit plus strict nesting in diffx. At `0057c2a8c`,
     B's compare code is what Word for Windows opened silently in all 99 pairs. docx4j-core has changed since
     then, but those changes aren't expected to change a redline.
     - **The driver patch:** `plutext/docx4j/docx4j-driver-strict-0057c2a8c.patch`. It adds two lines to
       `org.docx4j.diff.Docx4jDriver`, `setStrictNesting(true)` on the processor and on the matrix algorithm.
       Apply it with `git apply` to your build clone, never to `~/docx4j`. It can't be committed to docx4j until
       pageseeder releases a pso-diffx that has the method.
     - **The diffx jar:** `https://github.com/plutext/diffx`, branch `strict-nesting`, commit `52dd0ce`
       (pageseeder/diffx#13, unreleased).
       - Build it with `./gradlew jar`, which gives `build/libs/pso-diffx-1.3.4.jar`. The version wasn't bumped,
         so keep it out of `~/.m2`.
       - The build asks for a Java 11 toolchain. Without one, compile with 17 at source level 11.
       - Build docx4j with the patch against this jar, and put the jar ahead of 1.3.4 on the wrapper's
         classpath.
       - `ndb-17-w5`'s jar (sha256 `f751e87f…`) came from the working tree just before `52dd0ce`. It differs
         only in one javadoc comment.
5. **Wrappers:** the same two as before, `docx4j-compare` (`plutext/docx4j/Docx4jCompare.java`, as
   `CompareDocuments`) and `docx4j-pdf`. Write a new classpath for each configuration: the old one pointed into
   a scratchpad that may be gone. Leave `bin/docx4j-compare` for A, and add a second name for B.

## The runs, in order

Report after each run before starting the next.

**0. Preflight: a few minutes with Word.** Tell Jason first.
- **Control:** use the old step 3 output of `0a1badc333_super_editor__missing_sectpr…` (docx4j `580a39da6`).
  - Render it through `bin/word-identity`, as step 2 rendered Word's compares.
  - Both Words refused it, so it should come back as a repair prompt, declined within seconds, with the
    prompt's text in the driver's log.
  - If it waits out a timeout instead, stop and tell Jason: the driver isn't seeing Word's alerts.
- **Smoke:** 3 tryout pairs through `try_loop.py` with configuration A. Each should compare, open silently and
  score.

**1. Redline, configuration A, the 100 tryout pairs.**
- **How:** as step 3, with `plutext/docx4j/try_loop.py <new step folder> docx4j`, `bench try run --renderer word`,
  against the 16.115 references.
- **Report:** the published table's figures:
  - scored, out of 100;
  - ITT mean and median;
  - = 100, >= 90 and < 50;
  - beside step 2's calibration (87.03 / 84.97), and per pair as docx4j's score minus step 2's identity score.
- **Count each failure by kind:** compare failed (with its exception), Word refused or repaired (with the
  prompt's text), Word crashed, timed out.
- **Pairs to expect trouble from:**
  - **`8441c4ae21_sd_2517_localized_heading_styles__vs__7e685cbab1…`:** Word for Mac crashed on Word's own
    redline of this pair in step 2, so it may crash on docx4j's too.
  - **`ced58cbf54…__vs__2c0c942234_super_editor__sd_2766_pirates_tracked_changes_32…`:** pair 078, the one with
    the add-in task pane that Word for Windows wasn't given. If Word shows an add-in or trust prompt, record it
    and don't answer it.

**2. Like for like, scoring only (no Word).** Score run 1's PDFs against step 2's PDFs, which are this Word's
renders of Word's own compares, instead of the 16.115 references.
- **Why:** the colour gap that caps run 1 at about 87 drops out, so the ceiling is 100.
- **How:** call `pipeline.score_pdf_pair` at 144 dpi, as `plutext/docx4j/score_400.py` does, with this Word's
  renderer id.
- **If step 2's PDFs weren't kept:** making them again means driving Word, so ask Jason first.
- **Report it beside run 1, labelled clearly:** it is not the published method and can't sit in the published
  table.

**3. Configuration B:** runs 1 and 2 again, reported with the paired difference from A. B is what Word for Windows
opened silently, so a pair Word for Mac refuses or repairs under B is new information. Report it with the prompt's
text.

**4. DOCX to PDF again, at A's commit (no Word).** `VERSION_17_3_8` has 59 commits since `580a39da6`. The ones
that touch the PDF export:
- PDF via FO, issue 705: a floating picture in a vertically aligned cell, a text box too low for its text, and an
  anchor's position;
- a reference to a note inside a note's body, now drawn as Word draws it;
- a PNG with both an alpha channel and a `tRNS` chunk, and a default style without a name, which each lost the
  whole PDF;
- a rebuilt FOP fork (CR-068);
- `w:basedOn` chains followed as Word follows them.

Run `convert_400.py` and `score_400.py` as in step 1. Report beside step 1, with the paired difference.

**5. Only on Jason's word:**
- the full 3,502-pair redline set;
- the accept-all and reject-all tests;
- a DOCX-to-PDF run with Word's own fonts available to docx4j. They sit in `Microsoft Word.app/Contents/Resources/DFonts`,
  which docx4j doesn't scan. Whether Word's font licence allows this is Jason's question.

## The report

Add a section to `plutext/docx4j/MAC_REPORT.md` for each run, and put per-pair outcomes in a CSV beside it, as
`mac_step3_outcomes.csv` was done. It covers:
- **Changes to the setup since 1 December:** docx4j's commit and version for A (and B), Word's build, and macOS
  if updated.
- **Each run:** the counts (input, scored, failed, timed out), the figures as the published tables give them, and
  the slowest and the failed documents with their errors and Word's prompts.
- **Caveats:**
  - the reference is Word for Mac;
  - fonts;
  - run 2 is not the published method;
  - the benchmark's author also writes Jubarte, the tool ranked first. Its adapters for other tools are his,
    though ours is ours.

Commit the report only on Jason's word, and never push. Don't put results in the fork's `results/`, which is the
upstream author's history.
