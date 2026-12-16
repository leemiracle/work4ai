<!-- source: DeepWiki mcp.deepwiki.com · repo storytold/wordcraft · extra page Text, Paragraph and Format Commands · fetched 2026-11-16 -->

# Text, Paragraph and Format Commands

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/doc/src/lib.rs](crates/doc/src/lib.rs)
- [crates/engine/src/cmd/caret.rs](crates/engine/src/cmd/caret.rs)
- [crates/engine/src/cmd/find_pattern.rs](crates/engine/src/cmd/find_pattern.rs)
- [crates/engine/src/cmd/format.rs](crates/engine/src/cmd/format.rs)
- [crates/engine/src/cmd/outline.rs](crates/engine/src/cmd/outline.rs)
- [crates/engine/src/cmd/page.rs](crates/engine/src/cmd/page.rs)
- [crates/engine/src/cmd/page/tests.rs](crates/engine/src/cmd/page/tests.rs)
- [crates/engine/src/cmd/para.rs](crates/engine/src/cmd/para.rs)
- [crates/engine/src/cmd/paste.rs](crates/engine/src/cmd/paste.rs)
- [crates/engine/src/cmd/review.rs](crates/engine/src/cmd/review.rs)
- [crates/engine/src/cmd/table_draw.rs](crates/engine/src/cmd/table_draw.rs)
- [crates/engine/src/cmd/table_mouse.rs](crates/engine/src/cmd/table_mouse.rs)
- [crates/engine/src/cmd/table_mouse/tests.rs](crates/engine/src/cmd/table_mouse/tests.rs)
- [crates/engine/src/cmd/table_resize.rs](crates/engine/src/cmd/table_resize.rs)
- [crates/engine/src/cmd/table_resize/tests.rs](crates/engine/src/cmd/table_resize/tests.rs)
- [crates/engine/src/cmd/text.rs](crates/engine/src/cmd/text.rs)
- [crates/engine/src/cmd/text/autoformat.rs](crates/engine/src/cmd/text/autoformat.rs)
- [crates/engine/src/cmd/text/delete.rs](crates/engine/src/cmd/text/delete.rs)
- [crates/engine/src/cmd/text/enter_tab.rs](crates/engine/src/cmd/text/enter_tab.rs)
- [crates/engine/src/cmd/text/unicode.rs](crates/engine/src/cmd/text/unicode.rs)
- [crates/engine/src/cmd/tools.rs](crates/engine/src/cmd/tools.rs)
- [crates/engine/src/cmd/view.rs](crates/engine/src/cmd/view.rs)
- [crates/engine/src/tests/typing.rs](crates/engine/src/tests/typing.rs)
- [crates/ui-egui/src/ruler_tabs.rs](crates/ui-egui/src/ruler_tabs.rs)
- [crates/ui-egui/src/table_mouse.rs](crates/ui-egui/src/table_mouse.rs)
- [crates/ui-egui/src/table_mouse/tests.rs](crates/ui-egui/src/table_mouse/tests.rs)
- [crates/ui-egui/src/table_resize.rs](crates/ui-egui/src/table_resize.rs)
- [crates/ui-egui/src/table_resize/tests.rs](crates/ui-egui/src/table_resize/tests.rs)
- [crates/ui-egui/src/table_ruler.rs](crates/ui-egui/src/table_ruler.rs)
- [docs/typing-parity.md](docs/typing-parity.md)

</details>



## Purpose and Scope
This page details the command registry modules under `crates/engine/src/cmd/` that handle core user actions: caret navigation and selection (`caret.rs`), text typing and deletion (`text.rs`), character formatting (`format.rs`), paragraph formatting and lists (`para.rs`), page-level layout setup (`page.rs`), and view settings (`view.rs`). These modules define `CommandSpec` instances mapping keyboard shortcuts, ribbon actions, and control protocol requests to document mutations within the editing engine session.

Sources: `crates/engine/src/cmd/caret.rs:1-73`, `crates/engine/src/cmd/text.rs:23-59`, `crates/engine/src/cmd/format.rs:17-124`, `crates/engine/src/cmd/para.rs:29-30`, `crates/engine/src/cmd/page.rs:13-92`, `crates/engine/src/cmd/view.rs:16-116`

---

## 1. Caret Movement and Navigation (`caret.rs`)
Navigation and selection mechanics reside in `crates/engine/src/cmd/caret.rs`. Commands modify the session's `Selection` state (`s.sel`), support extending selections via the `extend` parameter, and leverage layout information for vertical and bidirectional movement.

Key specifications like `caret.left`, `caret.right`, `caret.wordLeft`, `caret.wordRight`, and line/paragraph jumps are defined in `crates/engine/src/cmd/caret.rs:12-58`. The helper function `mv` [crates/engine/src/cmd/caret.rs:88-95]() handles general movement by clearing horizontal goal caches (`s.goal_x`) and updating the session selection. Vertical movement uses `vert` to query layout line coordinates, while bidirectional paragraphs rely on `visual_lr` [crates/engine/src/cmd/caret.rs:127-143]() to step across visual clusters.

```mermaid
graph TD
    "NaturalLanguage" -->|"Mod+Left / Alt+Left"| caretWordLeft["caret.wordLeft"]
    "NaturalLanguage" -->|"Up / Down"| caretVert["caret.up / caret.down"]
    caretWordLeft -->|Calls| wordLeftFunc["caret::word_left()"]
    caretVert -->|Calls| vertFunc["caret::vert()"]
    wordLeftFunc -->|Updates| SessionSelection["Session.sel"]
    vertFunc -->|Updates| SessionSelection
```
*Figure 1: Natural Language Navigation Mapping to Code Entities*
Sources: `crates/engine/src/cmd/caret.rs:12-58`, `crates/engine/src/cmd/caret.rs:88-95`, `crates/engine/src/cmd/caret.rs:127-143`

Sources: `crates/engine/src/cmd/caret.rs:1-496`

---

## 2. Text Input, Typing Parity, and AutoFormat (`text.rs`)
Text-entry commands, breaks, symbols, and deletion primitives are managed by `crates/engine/src/cmd/text.rs`. The module registers specifications such as `text.insert`, `text.newParagraph`, `text.lineBreak`, `text.pageBreak`, `text.tab`, `text.backspace`, and unicode/symbol insertion commands [crates/engine/src/cmd/text.rs:23-59]().

Typing behaviour is rigorously tested against Microsoft Word parity standards in `crates/engine/src/tests/typing.rs:1-175` and documented in `docs/typing-parity.md:1-37`. For instance, typing `=rand()` or `=lorem()` at the end of a paragraph expands into sample text blocks upon pressing Enter [crates/engine/src/tests/typing.rs:57-89](). AutoFormat rules automatically format quotes, dashes, and lists as characters are streamed through `text.insert`.

```mermaid
graph TD
    "NaturalLanguage" -->|"Keypress / text.insert"| textInsert["text::insert()"]
    textInsert -->|Checks AutoFormat| autoformatSub["autoformat::insert"]
    autoformatSub -->|Mutates Story| DocMut["Document::insert_text()"]
    DocMut -->|Updates| SessionState["Session"]
```
*Figure 2: Text Insertion and AutoFormat Pipeline*
Sources: `crates/engine/src/cmd/text.rs:23-30`, `crates/engine/src/tests/typing.rs:57-89`

Sources: `crates/engine/src/cmd/text.rs:1-60`, `crates/engine/src/tests/typing.rs:1-3713`, `docs/typing-parity.md:1-37`

---

## 3. Character Formatting Commands (`format.rs`)
Character-level font styling, sizing, weight, color, and text effects are governed by `crates/engine/src/cmd/format.rs`. 

Commands such as `format.bold`, `format.italic`, and `format.strikethrough` invoke toggle utilities [crates/engine/src/cmd/format.rs:19-32]() to mutate `CharProps` layers. Specialized shortcuts like `format.highlight` handle highlighter toggles, checking complete target scopes even across mixed selections (`#4085`) as outlined in `docs/typing-parity.md:11-26`.

```mermaid
graph TD
    "NaturalLanguage" -->|"Mod+B (Bold)"| formatBold["format.bold"]
    formatBold -->|Invokes| toggleHelper["toggle()"]
    toggleHelper -->|Resolves Range| charProps["CharProps"]
    charProps -->|Updates| DocumentState["Session.doc"]
```
*Figure 3: Character Formatting Execution Flow*
Sources: `crates/engine/src/cmd/format.rs:17-45`, `docs/typing-parity.md:11-26`

Sources: `crates/engine/src/cmd/format.rs:1-1025`, `docs/typing-parity.md:1-37`

---

## 4. Paragraph Formatting, Lists, and Styles (`para.rs`)
Paragraph layout settings, indentation, alignment, line spacing, outline levels, and numbering lists are implemented in `crates/engine/src/cmd/para.rs`.

Key command specifications include:
- Alignment commands (`para.alignLeft`, `para.alignCenter`, `para.alignRight`, `para.justify`, `para.distribute`) mapping directly to `Align` variants [crates/engine/src/cmd/para.rs:31-35]().
- Indentation adjustments (`para.indent`, `para.outdent`, `para.hangingIndent`) [crates/engine/src/cmd/para.rs:56-74]().
- Line and paragraph spacing configuration (`para.lineSpacing`, `para.spacing`) [crates/engine/src/cmd/para.rs:91-118]().
- Style management and list hierarchy controls in submodules `styles.rs`, `lists.rs`, and `outline.rs`.

Sources: `crates/engine/src/cmd/para.rs:1-266`

---

## 5. Page Setup, Layout, and View Commands (`page.rs`, `view.rs`)
Page geometry and display options are managed by `crates/engine/src/cmd/page.rs` and `crates/engine/src/cmd/view.rs`.

- `page.rs` handles margins, page size, orientation, multi-column sections, breaks, line numbering, and document grids via `SectionProps` mutations [crates/engine/src/cmd/page.rs:13-92]().
- `view.rs` configures viewport representations such as `view.printLayout`, `view.draft`, `view.outline`, zoom controls, rulers, gridlines, and navigation panes [crates/engine/src/cmd/view.rs:16-116]().

Sources: `crates/engine/src/cmd/page.rs:1-770`, `crates/engine/src/cmd/view.rs:1-319`

---

