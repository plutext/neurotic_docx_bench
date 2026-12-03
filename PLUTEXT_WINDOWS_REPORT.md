# Why Word refuses docx4j's redlines: report of the Linux session

Written 2 December 2026 by the Linux session, following `PLUTEXT_WINDOWS_BRIEF.md` on branch
`plutext/docx4j-mac-findings`. Nothing here has been pushed, uploaded or posted. This session sent Word for Windows four synthetic files only, on
Jason's word. docx4j-76's rounds of docx4j's later outputs (`ndb-17-w1` to `w3`, also on Jason's word) are summarized
under "Rerun".
Per-pair data: `plutext/docx4j/linux_offline_findings.csv`. Work files are in `~/neurotic_bench_docx4j/`
(scripts, outputs, analysis), outside the repository.

## Summary

- **Word for Windows confirms the cause.** Word 16.0.20326.20318, through the VM bridge, opened a one-paragraph
  file whose only defect is deleted text as `w:t` as "unreadable content", in both runs. It recovered the file by
  turning the deletion back into live text. The same file with `w:delText` opened silently, and so did nested
  revisions.
- **No Part/Line/Column.** Word for Windows gave only the Yes/No prompt, like Word for Mac. docx4j's own outputs
  weren't sent to Windows Word (tasks 3 and 4), since the Mac session's Word tests already cover them.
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
- **With docx4j-76's fixes, Word for Windows opens all 99 redlines tested silently** (round `ndb-17-w5`; pair 078
  left out for an add-in task pane). Before the last fixes it opened 96 (`ndb-17-w1`). The 3 it
  refused all come from one Strict source. docx4j's load of that source writes an embedded object's `w:objectEmbed`
  outside its `mc:AlternateContent`, which Word refuses although the Transitional schema allows it (`ndb-17-w2`,
  `ndb-17-w3`). With that fixed, the three opened repaired instead (`ndb-17-w4`), with a dangling VML image id
  and runs nested in runs. With both of those fixed too, they open silently (`ndb-17-w5`).
- **The paraId group isn't separate.** All 17 with `w14:paraId` ≥ 0x80000000 also have `w:t` under `w:del`, and
  Word opened the same inputs, overflow ids and all, to make its reference compares.

## What ran and what didn't

| Brief task | Done? |
|---|---|
| 1. Regenerate the 100 redlines | Yes, on Linux, at docx4j `97384e3d` (see Setup) |
| 2. Offline: schema validation, compare with `next`, what the 70 share | Yes |
| 3. Word for Windows, by hand or scripted | Partly: four synthetic one-variable files through the bridge, not docx4j's outputs. See "Word for Windows test" |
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

## Rerun at docx4j `c198d82a2` (docx4j-76's fixes)

docx4j-76 fixed the diffx defects in `c198d82a2`, on `VERSION_17_3_8`, local and unpushed. That commit covers:
- `w:delText`, including the empty-`w:delText` template;
- paragraph matching by content, not token count;
- the swapped fallback for large changed ranges;
- accepting the inputs' tracked changes first;
- no `r:id` on bookmark links;
- each composed rel registered once;
- composed parts loaded before they move;
- `Requires` kept on deleted `mc:Choice`;
- deleted rows that hold insertions;
- out-of-range paraIds dropped.

I fetched it into the work clone and built it the same way. Its `diffx2wml.xslt` in the jar is byte-identical to
the commit. I then reran the 100 pairs with the unchanged wrapper (outputs in
`~/neurotic_bench_docx4j/out_c198d82a2/`).

- **Compares: 99 of 100.** The one failure is `accec0538a…` vs `d72fd74138…`: that input's `_rels/.rels` names a
  missing `docProps/thumbnail.jpeg`, and docx4j can't save the package even on its own.
- **None of the refusal causes remains.** No `w:t` under `w:del`, no `r:*` attribute without a relationship, no
  duplicate relationship or revision ids, no directly nested `w:ins`/`w:del`, and no paraId or textId ≥ 0x80000000.
- **Four smaller issues remain.** They give new schema errors in 11 outputs; Word hasn't been asked about them:
  1. **In the compare: `wp:align` is lost from the `wp:positionH`/`wp:positionV` of deleted anchored drawings**
     (4 pairs, Transitional inputs, e.g. `accec0538a…` vs `6d773ca294…`): `<wp:positionH relativeFrom="page">
     <wp:align>center</wp:align></wp:positionH>` becomes `<wp:positionH relativeFrom="page"/>`, while
     `wp:posOffset` survives. A plain docx4j load and save of the same input keeps them, so it's the diff.
     `af4645ebd0…` had it at `97384e3d` too.
  2. **Not the compare: Strict → Transitional on load.** A plain load and save of `60697d46b7_strict01.docx`
     gives exactly the errors of its compare output: `w:tab` without `w:val`, and drawing elements out of order or
     empty. 3 outputs have this; their `next` is Strict.
  3. **Content-type overrides kept for parts docx4j drops** (`/word/styles.xml` that the input's rels never
     named; `/word/media/image4.bin`): 4 outputs.
  4. **`mc:Fallback` holding a `w:p` inside a `w:p`** (`a21c45464c…`), as the Mac report noted.

I've sent all four to docx4j-76.
- **Issue 1:** it confirmed the cause and fixed it, uncommitted pending Jason. diffx marks a deleted drawing's values
  deleted too (`<wp:align dfx:delete="true"><del>left</del></wp:align>`), and the ordinary `del` template then wrote
  a whole `w:del` revision inside `wp:align`. That revision was lost on unmarshalling, which emptied the element.
  docx4j-76 reports that every empty position in these pairs now keeps its `wp:align`, and that revision counts are
  unchanged.
- **Issues 2 to 4:** these go to Jason as separate docx4j defects, outside the compare.

**Text preservation** (`scripts/textcheck.py`, added later the same day). The checks above find markup defects, not
lost content, so I added one more:
- **The check:** accepting all changes in a redline should give `next`'s text, and rejecting them `base`'s.
- **What it reads:** body text only (`w:t`, `w:delText`, `m:t`). Markup compatibility is read as Word reads it (the
  first `mc:Choice`), and inserted or deleted rows count.
- **How it compares:** as word-token multisets, with each input read with its own changes accepted.

| Redlines | Accept = `next` exactly | Tokens missing on accept | Reject = `base` exactly | Tokens missing on reject |
|---|---|---|---|---|
| Word's references (control) | 93 / 100 | 40 | 93 / 100 | 25 |
| docx4j `97384e3d` | 67 / 92 | 9,777 | 38 / 92 | 20,780 |
| docx4j `c198d82a2` | 94 / 99 | 56 | 77 / 99 | 603 |
| docx4j `5575860e3` | **100 / 100** | **0** | 79 / 100 | 590 |

The figures for Word's references and `c198d82a2` were rerun after a fix: a first version of the check read Strict
documents as empty, and docx4j-76 caught it. The `97384e3d` row is from that first version.
`analyze.py` and `validate.py` have the same blind spot: they skip a part whose root isn't in the transitional
namespace, so the 3 Strict pairs are checked there only as docx4j saves them, in transitional.

- **Before the fixes, much of the text was lost.** The token-count paragraph matching and the swapped fallback lost
  most of the text in a quarter to half of the redlines. Those were also the Mac's 5 scored files' conditions.
- **At `c198d82a2`, two losses remain:**
  1. **Deleted paragraphs are dropped**, neither shown nor marked deleted. 13 pairs lose over 30 % of `base`'s text
     on reject, 11 of them where `next` has a body-level table and `base` only paragraphs. In
     `053db61e03…`/`bf1e40dbc1…`, rejecting everything gives an empty document.
  2. **Equation text is lost.** Deleted equations disappear (`4edcbf241a…`), and kept ones have empty `m:t`
     (`301e302820…`). docx4j-76 found this independently and is fixing it.

Word would not refuse these files, but they misreport the change. Both are with docx4j-76.

**Rerun at docx4j `5575860e3`.** docx4j-76 then committed these fixes, all local and unpushed:
- the deleted-drawing values;
- the Strict load;
- content-type overrides only for written parts;
- text boxes, VML Fallbacks and object drawings in diffx;
- a binary part missing from the zip no longer failing the save;
- equations marked as Word marks them (`m:t` in `w:del`/`w:ins` inside `m:r`).

Rebuilt and rerun here the same way:
- **Compares:** 100 of 100.
- **Structural checks:** no finding except the thumbnail relationship that `d72fd74138`'s own input names and
  lacks.
- **Text check:** accept = `next` exactly in all 100, no token missing. Reject = `base` exactly in 79, with 590
  tokens still missing in the 11 table pairs.
- **Schema errors:** 197 in 22 outputs. The new ones are the math runs' `w:ins`/`w:del`, which Word's own redlines
  of those pairs also carry.

Still open: in 11 pairs diffx aligns `base`'s paragraphs into the cells of a table that is only in `next`. That text
is there as `w:delText`, but in rows marked inserted, so rejecting all changes loses it. docx4j-76 has the fix next,
approved by Jason.

**Word round.** Jason asked for Word to open the fixed outputs through the bridge. A first set of the
`c198d82a2` outputs (`ndb-c198-w1`) was held before it ran and replaced by `ndb-5575-w1`: 100 open-only jobs on the
`5575860e3` outputs, plus the `97384e3d` output of `0a1badc333…` as a known-bad control. It was handed to
`docx4j-portfolio` on 2 December, then held before it ran. Jason asked docx4j-76 to run the next round instead, as
`ndb-17-w1`, built from docx4j's later commits (`173ecd33b`, `fa8a7268d`, `731ac94db`, `46869028b`, and uncommitted
work on formatting changes and diffx nesting), in the same shape with the same `x01` control. `ndb-5575-w1` was released unrun; neither it nor `ndb-c198-w1` was ever
staged on the bridge. Jason confirmed `ndb-17-w1` in `docx4j-portfolio`'s session "without 078": job 078's
document holds a sideloaded add-in's task pane, left out on the portfolio's recommendation. That round is
docx4j-76's to report. In brief, measured on 2 December 2026 with Word 16.0.20326.20318 on Windows, 11:16 to
12:08, open-only:
- **The `x01` control:** repaired, as expected.
- **96 of the 99 redlines:** silent.
- **3 refused:** 004, 042 and 070, with "Word experienced an error trying to open the file" and no repair offered.
  All three come from one Strict source document (`60697d46b7_strict01`: a chart with its workbook, SmartArt, an
  embedded Excel object, WMF previews named `.bin`).
  - **Cause:** docx4j's load of strict01, not its compare. strict01's embedded Excel object is an
    `mc:AlternateContent`: its `mc:Choice Requires="v"` holds the VML form (`v:shape` + `o:OLEObject`), its
    `mc:Fallback` the DrawingML form (`w:drawing` + `w:objectEmbed`). docx4j keeps the Fallback and writes it,
    unwrapped, into a Transitional document. Word for Windows refuses a `w:objectEmbed` there, although the
    Transitional schema's `CT_Object` allows it (`w:drawing`, then a choice that includes `w:objectEmbed`), so
    schema validation passes. Two rounds docx4j-76 ran on 2 December with Word 16.0.20326.20318, open-only, both
    `mu-00-control` checks silent:
    - `ndb-17-w2` (12:40 to 12:41):
      - strict01 itself (`60697d46b7…`, sha256-checked): silent.
      - A plain docx4j load and save of strict01: **refused**.
      - 042 and 004 with every run inside a run unwrapped: both still **refused**.
    - `ndb-17-w3` (12:53 to 12:54), each changing only `word/document.xml` of that load and save:
      - The object removed: silent.
      - Only `w:objectEmbed` removed: silent.
      - The object rewritten in VML form: silent.
    - **Offline check:** `analyze.py`'s new `object_embed_unwrapped` rule flags exactly 004, 042 and 070 among the
      `5575860e3` outputs (one each), and none of the 96 that opened. The `97384e3d` and `c198d82a2` outputs have
      no `w:objectEmbed` (`97384e3d` failed to compare two of the three pairs); it first appears at `5575860e3`.
    - **The commit:** docx4j-76 traced it to its `b176bea61` (between `c198d82a2` and `5575860e3`, checked here). Its
      `mc-preprocessor.xslt` now converts a chosen Strict `mc:Fallback` (`apply-templates`) instead of copying it
      unchanged (`copy-of`). Before that, the Fallback stayed in Strict namespaces and was dropped when docx4j
      unmarshalled the part. The `c198d82a2` outputs of all three pairs have no `w:object` at all: the embedded
      object was lost without a trace. No check of mine flagged that loss, since the text check counts text only.
    - **The older cause, per docx4j-76:** the preprocessor keeps an `mc:AlternateContent` whole only under
      Transitional `w:*` parents. Every Strict one is resolved, and the resolution prefers a Choice only for
      `wps`/`wpg`/`wpc`, so `Requires="v"` loses to the Fallback. Its uncommitted prototype adds the Strict parents,
      so the object keeps its VML Choice and its `w:objectEmbed` stays inside `mc:Fallback`, which
      `object_embed_unwrapped` doesn't flag.
    - **`ndb-17-w4`** (14:03 to 14:05, on Jason's word, both controls silent), with that prototype:
      - The load and save of strict01: silent, with the Fallback and without it.
      - 042, 004 and 070 compared again: **repaired** ("Word found unreadable content"), no longer refused.
    - **What's left, checked here on the w4 files:** two candidates. Both are defects whichever one Word objects
      to, so docx4j-76 proposes fixing both in `diffx2wml.xslt` and checking the outputs in one round, not a
      one-variable round. Which of the two Word repairs may therefore stay unknown:
      - **A dangling relationship id**, in all three. The object's VML `mc:Choice` has a `v:imagedata r:id`
        (`rId18` in 042, `rId19` in 004 and 070) that `document.xml.rels` doesn't define. The compare's id
        rewrite (`handleRels`) renamed the Fallback's `a:blip` (`rId20Lblagh`) but not the VML, and Word reads
        the Choice. The prototype's load and save has the relationship, and no `ndb-17-w1` file has a dangling id.
      - **Nested runs** (12 in 042, 14 in 004 and 070). The portfolio named them as the probable cause. But 004's
        and 070's shape, `mc:Choice/w:ins/w:r/w:drawing`, is the one 027 and 029 have (4 each), and Word opened
        those silently. 042's `mc:Choice/w:r/w:drawing`, and the object nested as `w:ins/w:r/w:object` in 004 and
        070, occur in no file Word opened.
    - **The fixes, checked offline here (not yet by Word):** docx4j-76's outputs of all 100 pairs from
      `0b1a91a0c` (the Strict alternatives fix), `diffx2wml.xslt` changes (one run per run-level
      `mc:AlternateContent`, VML `r:id`s renamed as `a:blip`'s are) and an unreleased diffx jar
      (pageseeder/diffx#13). The stylesheet changes were committed afterwards as `ec9c088f8` (17:04, on
      `VERSION_17_3_8`, unpushed; checked here that it exists and touches `diffx2wml.xslt`). I haven't rebuilt
      from that commit:
      - `object_embed_unwrapped`: 3 files at `5575860e3`, 0 now. `run_inside_run`: 5, now 0. No dangling `r:id`,
        `mc:Choice` branches included.
      - The one structural finding left is inherited from the inputs. In `accec0538a…` the `next` document's
        `_rels/.rels` names a thumbnail the package doesn't hold, and docx4j keeps that relationship on purpose
        (`6e937442f`). Word opened that pair silently in `ndb-17-w1`.
      - Schema: 11 files with errors their `next` lacks, 10 at `5575860e3`, and none became clean. The new one,
        `ba54c6632c…`, has `w:rFonts w:hint="cs"`, which my ECMA schema's `ST_Hint` lacks (later editions have it).
        Its base document has it, and so does Word's own redline: `5575860e3` dropped it, and the new output
        keeps it.
      - Text: accept and reject views exact in 100 of 100.
    - **`ndb-17-w5`** (16:16 to 17:03, Word 16.0.20326.20318, open-only, both controls silent): Word opened **all
      99** redlines silently, 004, 042 and 070 included. The `x01` control was repaired, as expected. Each of the 99
      files Word opened is byte-identical (sha256) to the output checked offline above.
      - **What Word has not tested:** docx4j at `ec9c088f8` alone. The diffx change (pageseeder/diffx#13) is
        unreleased and was called through a scratch driver patch. Without it, docx4j uses diffx 1.3.4's matching,
        and its outputs differ from these.
      - **That configuration, checked offline here on 3 December:**
        - docx4j at `0057c2a8c` (pushed to GitHub, containing `ec9c088f8`), with the released diffx 1.3.4 and no
          driver patch;
        - built and run here the same way as before;
        - all 100 pairs compare;
        - the same structural, schema and text results as the outputs Word tested in `ndb-17-w5`: one inherited
          thumbnail relationship, 11 files with schema errors, accept and reject exact in 100 of 100;
        - no revision inside another;
        - `document.xml` differs from `ndb-17-w5`'s in 32 pairs (3,716 insertions and 6,867 deletions, against
          3,620 and 6,782), partly from docx4j-core commits after `0b1a91a0c`;
        - Word hasn't opened these. `PLUTEXT_MAC_BRIEF.md` makes this configuration A of the Mac's rerun.
  - **Retracted: a run inside a run.** docx4j-76 first named it as the probable cause, and I confirmed the count
    here: strict01's 12 run-level `mc:AlternateContent` drawings come out as `w:r/…/mc:Choice/w:r/w:drawing`
    (`diffx2wml.xslt`'s `w:drawing` template), 12 in each refused file. `ndb-17-w2` shows Word refuses those files
    with the nested runs removed, and two pairs with 4 nested runs each opened silently (`3539cf2404…`,
    `36c5050fba…`, jobs 027 and 029). Nested runs don't cause the refusal; whether some shapes of them cause the
    repair left after `ndb-17-w4` is open (above). `analyze.py` keeps the rule (`run_inside_run`).
  - **Correction:** I first reported that 004's and 070's `chart1.xml` was still in Strict namespaces. It isn't. Its
    elements are all Transitional, and the Strict URIs are only unused namespace declarations on three
    `c16:uniqueId` extension elements. I had counted text occurrences, not element namespaces.
- **Gaps in my checks:**
  - Schema validation can't catch this: the Transitional schema allows the markup Word refuses.
  - My validator reads `mc:Fallback`, never `mc:Choice`.
  - Chart parts aren't schema-checked at all.

## Word for Windows test (2 December 2026)

**Measured with Word 16.0.20326.20318 on Windows (en-AU), through the VM bridge (`958f35f`), 07:41:25 to 07:45:40.**

Jason approved the four synthetic files in this session ("Yes, run it"), and cleared the day of golden cuts in the
VM session. `docx4j-portfolio` staged set `ndb-deltext-s1`:
- 8 `save` → docx jobs, two of each file;
- between two runs of its own control file (`mu-00`).

All 10 jobs completed and none stopped the round. Both controls were silent. The inputs Word opened match the
sha256s below. I read every `result.json` and the saved bodies myself, read-only.

| File | Both runs | Dialog | What Word's save shows |
|---|---|---|---|
| s0 control (`w:delText`) | silent | none | the `w:ins` and `w:del` as written |
| s1 `w:t` in `w:del` | **repaired** | "Word found unreadable content in s1_t_in_del.docx. Do you want to recover the contents of this document? If you trust the source of this document, click Yes." [Yes, No]; no Show Repairs, no COM error | **the deletion is gone**: " deleted text" is ordinary live text, merged into the next run; the insertion is kept |
| s2 `w:ins` in `w:ins` | silent | none | collapsed to one `w:ins`; the body equals s0's |
| s3 `w:del` in `w:del` | silent | none | collapsed to one `w:del`; the body equals s0's |

So on Word for Windows:
- **Defect 1 on its own** raises "unreadable content", with no more detail than on the Mac (no Part/Line/Column).
- **Recovering such a file is worse than a refusal.** It silently turns docx4j's deletions back into document text,
  so a recovered redline shows deleted text as if it were still there.
- **Nesting (defect 2)** is accepted silently and normalised, as on the Mac.

Word for Windows and Word for Mac therefore agree on both. The outputs (`result.json`, Word's saved docx and
`dialog-1.png`) stay on the bridge share and in no repository.

| File (`~/neurotic_bench_docx4j/wordtest/`) | sha256 | What it is |
|---|---|---|
| `synthetic/s0_control.docx` | `d7ffc119…8917` | one paragraph: a run, a `w:ins` run, a `w:del` run as `w:delText` (Word's form) |
| `synthetic/s1_t_in_del.docx` | `c2bef518…238c` | s0 with the deleted run's text as `w:t` |
| `synthetic/s2_ins_in_ins.docx` | `e3605e46…f87b` | s0 with the `w:ins` wrapped in another `w:ins` |
| `synthetic/s3_del_in_del.docx` | `67dea60e…cc21` | s0 with the `w:del` wrapped in another `w:del` |

The four synthetic files were built for the purpose, so they ran under the VM's own rule 10. Two corpus-derived
files were prepared but not sent, since the Mac's tests cover them: the crash-report pair's docx4j output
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
