<!-- source: DeepWiki mcp.deepwiki.com · repo storytold/wordcraft · extra page References, Review and Tools Commands · fetched 2026-11-16 -->

# References, Review and Tools Commands

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/doc/src/collate.rs](crates/doc/src/collate.rs)
- [crates/doc/src/locale_number.rs](crates/doc/src/locale_number.rs)
- [crates/engine/src/cmd/citations.rs](crates/engine/src/cmd/citations.rs)
- [crates/engine/src/cmd/citations/cross_refs.rs](crates/engine/src/cmd/citations/cross_refs.rs)
- [crates/engine/src/cmd/citations/generated.rs](crates/engine/src/cmd/citations/generated.rs)
- [crates/engine/src/cmd/citations/tests.rs](crates/engine/src/cmd/citations/tests.rs)
- [crates/engine/src/cmd/fields.rs](crates/engine/src/cmd/fields.rs)
- [crates/engine/src/cmd/index.rs](crates/engine/src/cmd/index.rs)
- [crates/engine/src/cmd/insert/header_footer.rs](crates/engine/src/cmd/insert/header_footer.rs)
- [crates/engine/src/cmd/insert/items.rs](crates/engine/src/cmd/insert/items.rs)
- [crates/engine/src/cmd/insert/links.rs](crates/engine/src/cmd/insert/links.rs)
- [crates/engine/src/cmd/insert/objects.rs](crates/engine/src/cmd/insert/objects.rs)
- [crates/engine/src/cmd/mailings.rs](crates/engine/src/cmd/mailings.rs)
- [crates/engine/src/cmd/mailings/filter.rs](crates/engine/src/cmd/mailings/filter.rs)
- [crates/engine/src/cmd/mailings/labels.rs](crates/engine/src/cmd/mailings/labels.rs)
- [crates/engine/src/cmd/mailings/merge.rs](crates/engine/src/cmd/mailings/merge.rs)
- [crates/engine/src/cmd/mailings/recipients.rs](crates/engine/src/cmd/mailings/recipients.rs)
- [crates/engine/src/cmd/mailings/tests.rs](crates/engine/src/cmd/mailings/tests.rs)
- [crates/engine/src/cmd/options.rs](crates/engine/src/cmd/options.rs)
- [crates/engine/src/cmd/references.rs](crates/engine/src/cmd/references.rs)
- [crates/engine/src/cmd/references/fields.rs](crates/engine/src/cmd/references/fields.rs)
- [crates/engine/src/cmd/references/notes.rs](crates/engine/src/cmd/references/notes.rs)
- [crates/engine/src/cmd/references/properties.rs](crates/engine/src/cmd/references/properties.rs)
- [crates/engine/src/cmd/references/toc.rs](crates/engine/src/cmd/references/toc.rs)
- [crates/engine/src/cmd/review/changes.rs](crates/engine/src/cmd/review/changes.rs)
- [crates/engine/src/cmd/review/comments.rs](crates/engine/src/cmd/review/comments.rs)
- [crates/engine/src/cmd/review/proofing.rs](crates/engine/src/cmd/review/proofing.rs)
- [crates/engine/src/cmd/review/tests.rs](crates/engine/src/cmd/review/tests.rs)
- [crates/engine/src/cmd/speech.rs](crates/engine/src/cmd/speech.rs)
- [crates/engine/src/cmd/table_formula.rs](crates/engine/src/cmd/table_formula.rs)
- [crates/engine/src/cmd/tools/actions.rs](crates/engine/src/cmd/tools/actions.rs)
- [crates/engine/src/cmd/tools/autocorrect.rs](crates/engine/src/cmd/tools/autocorrect.rs)
- [crates/engine/src/cmd/tools/compare.rs](crates/engine/src/cmd/tools/compare.rs)
- [crates/engine/src/cmd/tools/inspect.rs](crates/engine/src/cmd/tools/inspect.rs)
- [crates/engine/src/cmd/tools/specs.rs](crates/engine/src/cmd/tools/specs.rs)
- [crates/engine/src/cmd/tools/tests.rs](crates/engine/src/cmd/tools/tests.rs)
- [crates/engine/src/cmd/tools/typing.rs](crates/engine/src/cmd/tools/typing.rs)
- [crates/engine/src/cmd/user_templates.rs](crates/engine/src/cmd/user_templates.rs)
- [crates/engine/src/speech.rs](crates/engine/src/speech.rs)
- [crates/engine/src/speech/tests.rs](crates/engine/src/speech/tests.rs)
- [crates/layout/src/fields.rs](crates/layout/src/fields.rs)
- [crates/ui-egui/src/proofing_pane.rs](crates/ui-egui/src/proofing_pane.rs)
- [docs/spelling-review.md](docs/spelling-review.md)

</details>



## Purpose and Scope

This page documents the technical implementation of advanced command modules in `wordcraft-engine`: **References** (`crates/engine/src/cmd/references.rs`), **Citations and Bibliography** (`crates/engine/src/cmd/citations.rs`), **Mailings** (`crates/engine/src/cmd/mailings.rs`), **Fields** (`crates/engine/src/cmd/fields.rs`), **Table Formulas** (`crates/engine/src/cmd/table_formula.rs`), **Review and Proofing** (`crates/engine/src/cmd/review/proofing.rs`), **Speech / Read Aloud** (`crates/engine/src/speech.rs`), and **Options/Tools** (`crates/engine/src/cmd/options.rs`). These systems handle structured document elements, automated fields, citations, mail merges, collaborative review workflows, spelling/grammar verification, and auxiliary productivity tools.

---

## 1. References, Citations, and Field Commands

The references subsystem manages structured metadata, automated tables, footnotes, endnotes, cross-references, and bibliographic citations [crates/engine/src/cmd/references.rs:1-99](), [crates/engine/src/cmd/citations.rs:1-95]().

### Table of Contents, Footnotes, and Fields
- **Table of Contents (`references.toc`)**: Scans document paragraphs for heading styles or custom outline levels via `headings()`, inserting an `InlineObject::Field` instruction [crates/engine/src/cmd/references.rs:25-49]().
- **Footnotes & Endnotes (`references.footnote`, `references.endnote`)**: Creates secondary document parts (`PartKind::Footnote` / `PartKind::Endnote`) and positions note markers within the active story [crates/engine/src/cmd/references.rs:50-56]().
- **Field Codes (`fields.rs`)**: Manages field instructions (`FieldCode`), code-to-result toggling (`fields.toggleCode`), locking (`fields.lock`), and unlinking (`fields.unlink`) [crates/engine/src/cmd/fields.rs:1-44]().
- **Table Formulas (`table_formula.rs`)**: Evaluates spreadsheet-like formulas inside table cells (`=SUM(ABOVE)`, `=B2:B4`), supporting arithmetic operations and `F9` update field re-evaluation [crates/engine/src/cmd/table_formula.rs:1-106]().

### Diagram: Natural Language Space to Code Entity Space — References & Fields
```mermaid
graph TD
    User["User Action / UI Ribbon Tab"] -->| "References > Table of Contents" | CmdToc["engine::cmd::references::specs()"]
    User -->| "Insert Citation" | CmdCite["engine::cmd::citations::specs()"]
    User -->| "F9 Update Fields" | CmdFields["engine::cmd::fields::specs()"]

    CmdToc -->| "calls" | FnInsertToc["toc::insert_toc()"]
    CmdCite -->| "calls" | FnCitation["sources::citation()"]
    CmdFields -->| "calls" | FnUpdateFields["fields::update_fields_in()"]

    FnInsertToc -->| "mutates" | DocModel["wordcraft_doc::Document"]
    FnCitation -->| "adds" | BibStruct["wordcraft_doc::Source"]
    FnUpdateFields -->| "evaluates" | LayoutFields["wordcraft_layout::fields::FieldCtx"]

    subsystem1["Natural Language Command Space"]
    subsystem2["Code Entity Space: crates/engine/src/cmd/"]
```
*Sources: [crates/engine/src/cmd/references.rs:29-99](), [crates/engine/src/cmd/citations.rs:33-95](), [crates/engine/src/cmd/fields.rs:20-44]()*

---

## 2. Mailings and Merge Commands

The mailings subsystem (`crates/engine/src/cmd/mailings.rs`) handles mail merge workflows, recipient list filtering, envelope and label creation, and placeholder replacement [crates/engine/src/cmd/mailings.rs:1-126]().

### Core Components
- **`MergeState`**: Session-level data structure tracking headers, filtered/sorted recipient rows (`rows`), raw file source (`source`), rules, and preview pointers [crates/engine/src/cmd/mailings.rs:32-47]().
- **Recipients & Data Sources**: `mailings.recipients` parses CSV, TSV, or spreadsheet workbooks (`.xlsx`, `.ods`) into structured records [crates/engine/src/cmd/mailings.rs:74-76]().
- **Filtering & Sorting**: `mailings.filterRecipients` and `mailings.sortRecipients` apply rule-based criteria (`FilterRule`, `SortKey`) to active merge records [crates/engine/src/cmd/mailings.rs:100-122]().

Sources: [crates/engine/src/cmd/mailings.rs:1-126]()

---

## 3. Review, Proofing, and Speech (Read Aloud) Commands

The review and proofing modules provide spell check, grammar checking, tracked changes, and text-to-speech synchronization [crates/engine/src/cmd/review/proofing.rs:1-148](), [crates/speech.rs:1-147](), [crates/ui-egui/src/proofing_pane.rs:1-155]().

### Spelling and Grammar Task Pane
- **`SpellingForm`**: UI state container in `wordcraft-ui-egui` holding issue metadata, context snippets, and active selections [crates/ui-egui/src/proofing_pane.rs:11-47]().
- **Proofing Engine (`proofing.rs`)**: `next_issue` and `issue_at` scan paragraph text runs against `wordcraft-proof` dictionaries, supporting point lookups and exact-range selection preservation [crates/engine/src/cmd/review/proofing.rs:57-107]().

### Read Aloud (`speech.rs`)
- **`Utterance` Queue**: Splits document stories into a sentence queue (`sentences()`), skipping citation/bibliography range fields (`is_citation_code()`) to ensure consistent speech flow across styles [crates/speech.rs:48-87]().
- **Worker Thread Integration**: Manages text-to-speech subprocesses (`say`, `espeak`, PowerShell synthesis) on a dedicated thread with speed and language adjustments [crates/speech.rs:15-19]().

### Diagram: Natural Language Space to Code Entity Space — Proofing & Speech
```mermaid
graph TD
    User["User Action / F7 Keypress"] -->| "Review > Spelling & Grammar" | CmdReview["engine::cmd::review::proofing::next_issue()"]
    User -->| "Read Aloud Command" | CmdSpeech["engine::speech::sentences()"]

    CmdReview -->| "scans paragraph" | FnParaIssues["proofing::para_issues()"]
    FnParaIssues -->| "queries" | WordcraftProof["wordcraft_proof::paragraph_issues()"]

    CmdSpeech -->| "extracts text" | FnSentences["speech::sentences()"]
    FnSentences -->| "filters citations" | FnIsCite["speech::is_citation_code()"]

    WordcraftProof -->| "returns issues" | UiProofPane["ui_egui::proofing_pane::SpellingForm"]
    FnSentences -->| "pushes utterances" | SpeechWorker["speech worker thread"]

    subsystem1["Natural Language / UI Interaction Space"]
    subsystem2["Code Entity Space: crates/engine/src/ & crates/ui-egui/"]
```
*Sources: [crates/engine/src/cmd/review/proofing.rs:45-107](), [crates/speech.rs:48-87](), [crates/ui-egui/src/proofing_pane.rs:11-47]()*

---

## 4. Options and Productivity Tools

The options module (`crates/engine/src/cmd/options.rs`) exposes programmatic and UI-driven access to application preferences [crates/engine/src/cmd/options.rs:1-125]().

### Preferences Management (`file.options`)
- **Panes**: Organizes settings into categorical panes (`PANES`: general, display, proofing, save, language, accessibility, advanced, agents) [crates/engine/src/cmd/options.rs:9-10]().
- **Author & Units**: Manages author metadata, initials (`MAX_INITIALS_CHARS`), measurement unit scaling (`wordcraft_geom::Unit`), and regional locale tags [crates/engine/src/cmd/options.rs:88-117]().
- **Custom Dictionaries**: Validates and appends custom words (`words_param`) up to `MAX_WORD_CHARS` length limits [crates/engine/src/cmd/options.rs:63-79]().

Sources: [crates/engine/src/cmd/options.rs:1-125]()

---

