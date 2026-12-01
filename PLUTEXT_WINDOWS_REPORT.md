# Why Word refuses docx4j's redlines: report of the Linux session

Written 2 December 2026 by the Linux session, following `PLUTEXT_WINDOWS_BRIEF.md` on branch
`plutext/docx4j-mac-findings`. Nothing here has been pushed, uploaded or posted, and no Word was driven.
Per-pair data: `plutext/docx4j/linux_offline_findings.csv`. Work files are in `~/neurotic_bench_docx4j/`
(scripts, outputs, analysis), outside the repository.

## Summary

- **Word for Windows was not used.** The bridge to the Windows VM answers Word's "found unreadable content… recover?"
  prompt with Yes, and in 230 past results it has never shown Part/Line/Column. Jason chose to do the offline work
  first (task 2). Tasks 3 and 4 are not done.
- **All 87 docx4j redlines that Word for Mac refused write deleted text as `w:t`, not `w:delText`. None of the 5
  that scored does.** Source: `docx4j-diffx/src/main/resources/org/docx4j/diff/diffx2wml.xslt`, the catch-all
  `text()` template.
- **The Mac session found the same independently and confirmed it with Word for Mac** (`MAC_REPORT.md`, commit
  `0a780d49`). With only `w:t` → `w:delText` changed under `w:del`:
  - 5 of 5 refused outputs opened;
  - 58 of 62 unexplained outputs opened.
  It traced the last 4 to inserted runs inside a deleted table row (3) and an `mc:Choice` that lost `Requires`
  (1).
- **Correction.** A first version of this report put 2 refusals down to revisions nested in revisions (`w:ins` in
  `w:ins`, `w:del` in `w:del`). My check had skipped `w:t` with a `w:ins` between it and its `w:del`. Both files
  have `w:t` under a `w:del`, which docx4j's diff stretched around the insertions that follow. One of them
  (`0cf73436ac…`) opened on the Mac after the `w:delText` fix alone, so nesting is not a cause there.
- **The paraId group isn't separate.** All 17 with `w14:paraId` ≥ 0x80000000 also have `w:t` under `w:del`, and
  Word opened the same inputs, overflow ids and all, to make its reference compares.

## What ran and what didn't

| Brief task | Done? |
|---|---|
| 1. Regenerate the 100 redlines | Yes, on Linux, at docx4j `97384e3d` (see Setup) |
| 2. Offline: schema validation, compare with `next`, what the 70 share | Yes |
| 3. Word for Windows, by hand or scripted | **No.** See "The bridge" |
| 4. Render to PDF and score | No |

### The bridge

On Linux, Word for Windows is reached through a bridge into a VM, which the `docx4j-portfolio` session runs. That
session described it on 2 December:
- **How jobs run:** fixed verbs (`open`, `save`, `check`) only, with no PowerShell. Jobs go in through the VirtualBox
  shared folder and are staged by that session only.
- **The repair prompt:** the bridge answers "found unreadable content" with **Yes**, recovering in memory with
  nothing saved, then closes "Show Repairs". Declining would need a bridge change, which only Jason can make, in the
  VM session.
- **Word:** 16.0.20326.20318, en-AU, macros off. The Windows build wasn't to hand.
- **No location text so far:** of 230 past bridge results with the prompt, none showed Part/Line/Column. "Show
  Repairs" listed nothing (`or-14-comments-b/dialog-2.png`).
- **When Word may run:** corpus-derived files go to the VM only on Jason's word, in both sessions, and on a day
  he has cleared of golden cuts.

So the reason for trying Windows (Word naming the part, line and column) probably can't be met through the bridge.
Word still answers a yes/no question: an open-only job's `opened: silent | repaired` tells whether a file is
clean. That's the test proposed below.

## Setup

| | |
|---|---|
| OS | Manjaro Linux, kernel 6.6.158-1-MANJARO, 24 cores, 62 GB |
| Java / Maven | OpenJDK 21.0.12.1 (Arch Linux), Maven 3.9.16 |
| docx4j | `97384e3d4f92fb1f7aaa481d205964ad441a80b7` (`docx4j-17.3.7-55-g97384e3d4`, 17.3.8-SNAPSHOT): docx4j-76's committed HEAD on `VERSION_17_3_8`, Jason's choice. Built offline (`mvn -o package -DskipTests`, modules diffx, JAXB-ReferenceImpl, samples-resources and what they need) in a fresh clone in `~/neurotic_bench_docx4j/docx4j-src`, so `~/git/docx4j` was not touched. docx4j-76's uncommitted edits (e.g. `StyleDefinitionsPart.java`) are not in it. The classpath uses the built jars, not the 17.3.8-SNAPSHOT jars in `~/.m2`. |
| Wrapper | `plutext/docx4j/Docx4jCompare.java`, unchanged, `java -Xmx3g -Djava.awt.headless=true`, 3 in parallel |
| Bench | fork at `0493ea58`; Python 3.14.7, `uv sync` with no extras (re-locked `uv.lock`, uncommitted); `BENCH_NO_UPDATE=1`. Ground-rule 1: the four SuperDoc checks and `uv pip list \| grep -i superdoc` found nothing. |
| Fixtures | `bench fixtures get v1 --test redline` (hub `984e64d8`): 9,042 files, every one verified |
| Schemas | ECMA-376 Part 4 (Transitional) 5th edition, the unmodified copies vendored in `~/git/safe-docx/spec-compliance/ecma-376` (copied to `~/neurotic_bench_docx4j/xsd/`), with lxml 6.1.1 |

**The tryout set.** `bench try build-set` drew 0 pairs after `--test redline` alone. Its eligibility rule
(`tryout.eligible_pairs`) also needs each pair's accept-all files and Word PDFs of base and next, which are in the
`accept_all` and `docx_to_pdf` tests. So the brief's step 2 needs `--test redline --test accept_all --test
docx_to_pdf`. To start sooner, I took the 100 pair stems from `mac_step3_outcomes.csv`, located their files through
`corpus_paths`, and checked every file against fixture set v1's sha256. Once all three tests had downloaded
(every file verified), `bench try build-set --root .` (size 100, seed 20260927) wrote
`corpus/tryout/tryout_100.csv`. Its 100 `pair_stem`s are the Mac's 100, in the same order, and its base, next and
Word-redline files and sha256s match the ones used here for every pair.

## Task 1: the 100 redlines, regenerated

| Outcome | Pairs | Same pairs as the Mac? |
|---|---|---|
| Redline written | 92 | yes |
| `InvalidOperationException: Refusing to add another rel with id rId4Rblagh…` (in `handleRels` → `addTargetPart`) | 5 | yes |
| `Error marshalling JaxbXmlPart /word/theme/theme12.xml` (and similar): `part '…' not found` on save | 3 | yes |

No differences from the Mac, pair by pair, and no `*.part.docx` was left over.

## Task 2: offline checks

Each of the 92 outputs was checked, and so were each pair's `next` input and Word's own reference redline as
controls:
- **Well-formedness:** every XML part.
- **Package:** content types (missing, duplicate, or pointing nowhere), relationships (duplicate ids, missing
  targets, unreachable parts), and every `r:*` attribute against its part's rels.
- **Ids:** revision `w:id`s, bookmark pairs, comment and note references, `w14:paraId`/`textId` range and
  duplicates.
- **Revision structure:** `w:t` inside a deletion, `w:delText` outside one, nested `w:ins`/`w:del`, and block
  content inside a run-level revision.
- **Schema:** every WordprocessingML part against ECMA-376 Transitional, after markup compatibility (an
  `mc:AlternateContent` takes its Fallback; `mc:Ignorable` namespaces dropped). The w14/w15/w16 extensions are
  therefore not schema-checked; the checks above cover the w14 ids. Strict wasn't used: none of these files is in
  the Strict namespaces.

**Controls.**
- Word's 100 reference redlines have none of these findings except duplicate `w14:paraId`s, in 3 files.
- 8 of Word's own references fail the schema (mostly `w:ins`/`w:del` where ECMA's schema doesn't expect them), so
  Word itself goes beyond the schema here.
- 18 of the 100 `next` inputs already have schema errors, and Word opened them. So only schema errors that are
  **new** in an output (absent from its `next`) count below.

### What the refused files share

| Word for Mac's outcome (`mac_step3_outcomes.csv`) | Pairs | `w:t` under a `w:del` | Nested revisions | Neither |
|---|---|---|---|---|
| Refused, paraIds valid ("the 70") | 70 | **70** | 5 | 0 |
| Refused, paraId ≥ 0x80000000 ("the 17") | 17 | **17** | 2 | 0 |
| Scored | 5 | **0** | 0 | 5 |

"Under a `w:del`" means any `w:del` ancestor, with or without a `w:ins` between: the rule the Mac session tested
with Word.

Nothing else separates the groups:
- **Dangling `r:id`:** 8 refused files, all of which also have defect 1.
- **Duplicate relationship ids:** 2 refused files.
- **A content-type override for a part that isn't there:** 2 refused files.
- **Duplicate revision ids:** 4 refused files.
- **New schema errors:** 1 or 2 files each.

None of these appears in a file that scored.

### Defect 1: deleted text as `w:t`

docx4j's deleted runs look like this (pair `0a1badc333…`, the one in the Mac's crash report):

```xml
<w:del w:author="someone" w:date="2009-03-11T17:57:00Z" w:id="12">
    <w:r>
        <w:t xml:space="preserve">Document without sectPr</w:t>
    </w:r>
</w:del>
```

Word writes deleted text as `w:delText`. Of the 92 outputs, 87 have deleted text in `w:t` (a median of 10 runs a
file, up to 958). Only 2 contain any `w:delText` at all.

In two outputs (`0cf73436ac…`, `e615c89269…`) the `w:t` is under a `w:ins` that is itself inside a `w:del`. The
`next` input's own deletion is well formed (`w:delText`), but docx4j's diff stretched that `w:del` around the
insertions that follow, its own `w:t` included.

The crash-report pair is the cleanest case. Its output's only finding is that one run:
- the body is otherwise ordinary insertions;
- styles, settings, theme, fontTable and webSettings are canonically identical to the `next` input;
- only `[Content_Types].xml` and `docProps` differ, by order and prefix.

**Where it comes from** (`diffx2wml.xslt` at `97384e3d`):
- **The `del` template (around line 673)**, matching `dfx:del|del`, writes the `w:del` wrapper and applies
  templates to its content.
- **The catch-all `text()` template (around line 298)** then turns each text node into
  `<w:r><w:t xml:space="preserve">…</w:t></w:r>`, whatever its ancestor.
- **The two templates that do write `w:delText`** are reached far less often: the `w:t` `splitText` mode (around
  line 236) and `w:t[ancestor::dfx:del]` (around line 289).
- **A second bug, not hit here:** `w:t[ancestor::dfx:del]` writes `<xsl:value-of select="*"/>`, which selects
  child elements, not the text, so it would write an empty `w:delText`. No output in this run contains one.

**docx4j-76 (docx4j's session) confirmed this from the source on 2 December.** `diffx2wml.xslt` is unchanged since
`1cff2cd5c`, and the same at `97384e3d` and at docx4j's later HEAD `bede74de8`. In both the `del` and `ins`
templates the run that would have written the text is commented out, so the catch-all `text()` was evidently meant
to cover it. It also confirmed defect 3 and the `select="*"` bug, and hasn't checked defect 2 in the code.

**What the fix would be** (for docx4j, not made here): in `text()`, write `w:delText` when the text node has a
`dfx:del` or `del` ancestor, and use `select="."` in the `w:t[ancestor::dfx:del]` template. Deleted field codes
(`w:instrText` → `w:delInstrText`) need the same treatment.

### Defect 2: revisions nested in revisions (an oddity, not a cause on the Mac)

When `next` already carries tracked changes (the corpus's `…suggesting_…` and `…tracked_changes…` documents),
docx4j wraps its own revision inside the input's, or the input's inside its own. A first version of this report
called this a cause. It isn't, on Word for Mac: `0cf73436ac…`, which has 11 nested insertions and a nested deletion,
opened there once its `w:t` had been changed to `w:delText`, nesting still in place (`MAC_REPORT.md`). The synthetic
test below checks it on Windows.

```xml
<w:ins w:author="Online User" w:date="2026-05-14T20:30:16.958Z" w:id="1778776725748">
    <w:ins w:author="someone" w:date="2009-03-11T17:57:00Z" w:id="7">
        <w:r><w:t xml:space="preserve">Signed</w:t></w:r>
    </w:ins>
```

Word never writes this; a run has one insertion. Seven outputs have it, and four have duplicate revision ids from the
same cause. It could be avoided outside docx4j, in our wrapper, by accepting all changes in both inputs before the
diff. Word's own compare does that: it treats existing tracked changes as accepted.

### The Mac session's further findings (`MAC_REPORT.md`, `0a780d49`)

My checks didn't look for these, so they're summarised from the Mac report:
- **Inserted runs inside a deleted table row:** 3 refusals still refused after the `w:delText` fix. Removing those
  `w:ins` made Word for Mac open them.
- **`mc:Choice` without `Requires`:** 1 refusal. A deleted `mc:AlternateContent` loses `del:Requires`, and
  restoring it made Word open the file. My schema check saw this file only indirectly. With `Requires` gone, the
  markup-compatibility step took the `wps` Choice, and the schema rejected `wps:wsp`.
- **The 5 duplicate-rel compare failures:** one image relationship used by two `a:blip`s is registered twice.
- **The 3 save failures:** hyperlink relationships looked up in the other input's rels, and a lazily-loaded part
  renamed into another package.

### Defect 3 (secondary): hyperlink `r:id` invented for internal links

The `w:hyperlink` template (around line 586) always writes `r:id="{$oldid}L…"` (or `R…`). For an internal
hyperlink, which has `w:anchor` and no `r:id`, this gives `r:id="Lblagh"`, a relationship that doesn't exist (8
outputs, up to 133 in one). It also produces duplicate relationship ids such as `rIdHyperlink1Lblagh` (2
outputs).

Every one of these files also has defect 1, so the data can't say whether Word objects to this on its own. It would
fail any consumer that resolves `r:id`. The fix: rewrite `r:id` only when the hyperlink has one.

### The paraIds

The 17 with `w14:paraId`/`textId` ≥ 0x80000000:
- **Where the ids come from:** 16 copy them from `next` and one from `base` (`f1ea4a51fd…`, on deleted
  paragraphs).
- **What Word did with them:** Word opened every one of these inputs to make the reference compares, and wrote fresh
  ids into its references.
- **What else they carry:** each also has defect 1.

So the evidence that Word refuses a file for its paraIds alone is weak. Normalising them would still be right,
since the spec forbids those values, but it's unlikely to be what makes these 17 open.

## Word test (approved by Jason on 2 December, pending)

Jason approved the four synthetic files in this session ("Yes, run it"), staged by `docx4j-portfolio`. The set
`ndb-deltext-s1` is 8 `save` → docx jobs, two of each file, prepared in `~/neurotic_bench_docx4j/staging/` and
handed to `docx4j-portfolio` on 2 December. Results go here when they come back. Each file changes one thing.
Word for Mac has since confirmed defect 1 on real outputs, so this round mainly checks that Word for Windows agrees,
and whether it objects to nesting (s2, s3), which Word for Mac tolerated. Expected: s0 silent; s1 repaired or
refused; s2 and s3 probably silent.

| File (`~/neurotic_bench_docx4j/wordtest/`) | sha256 | What it is |
|---|---|---|
| `synthetic/s0_control.docx` | `d7ffc119…8917` | one paragraph: a run, a `w:ins` run, a `w:del` run as `w:delText` (Word's form) |
| `synthetic/s1_t_in_del.docx` | `c2bef518…238c` | s0 with the deleted run's text as `w:t` |
| `synthetic/s2_ins_in_ins.docx` | `e3605e46…f87b` | s0 with the `w:ins` wrapped in another `w:ins` |
| `synthetic/s3_del_in_del.docx` | `67dea60e…cc21` | s0 with the `w:del` wrapped in another `w:del` |

The four synthetic files are built for the purpose, so the VM may run them under its own rules, given a clear day.
Two corpus-derived files would follow on Jason's word: the crash-report pair's docx4j output
(`119eb9fd…b71`) and the same file with only its one `w:t` renamed `w:delText` (`0a1badc333_patched_deltext.docx`,
`013292d5…7750`; `scripts/patch_deltext.py` changes nothing else).

All six are schema-valid. The Mac session has done the fuller check, patching the unexplained outputs and opening
them with Word for Mac.

## Files

- `plutext/docx4j/linux_offline_findings.csv`: per pair, the Mac's outcome, this run's compare outcome, and the count
  of each finding.
- `~/neurotic_bench_docx4j/scripts/`:
  - `regen.py` (task 1);
  - `analyze.py` (structural checks);
  - `validate.py` (schema validation with markup compatibility);
  - `summarize.py`;
  - `patch_deltext.py`;
  - `make_synthetic.py`;
  - `take_staged.py` (copies a pair's files, sha256-checked).
- `~/neurotic_bench_docx4j/out/` holds the 92 redlines and their logs, and `analysis/` the JSONL results. They're
  derived from the corpus, so they stay outside the repository and are redistributed nowhere.
