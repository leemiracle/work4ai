<!-- source: DeepWiki mcp.deepwiki.com · repo storytold/wordcraft · page 9 Glossary · fetched 2026-11-16 -->

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ROADMAP.md](ROADMAP.md)
- [apps/wordcraft/src/file_dialogs.rs](apps/wordcraft/src/file_dialogs.rs)
- [crates/doc/src/cjk_numbers.rs](crates/doc/src/cjk_numbers.rs)
- [crates/doc/src/table.rs](crates/doc/src/table.rs)
- [crates/docbin/src/drawing.rs](crates/docbin/src/drawing.rs)
- [crates/docbin/src/fmt.rs](crates/docbin/src/fmt.rs)
- [crates/docbin/src/lib.rs](crates/docbin/src/lib.rs)
- [crates/docbin/src/media.rs](crates/docbin/src/media.rs)
- [crates/docbin/src/notes.rs](crates/docbin/src/notes.rs)
- [crates/docbin/src/officeart.rs](crates/docbin/src/officeart.rs)
- [crates/docbin/src/piece.rs](crates/docbin/src/piece.rs)
- [crates/docbin/src/sections.rs](crates/docbin/src/sections.rs)
- [crates/docbin/src/sprm.rs](crates/docbin/src/sprm.rs)
- [crates/docbin/src/stsh.rs](crates/docbin/src/stsh.rs)
- [crates/docbin/src/table.rs](crates/docbin/src/table.rs)
- [crates/docbin/src/tests.rs](crates/docbin/src/tests.rs)
- [crates/docbin/src/tests/drawing.rs](crates/docbin/src/tests/drawing.rs)
- [crates/engine/src/cmd/column.rs](crates/engine/src/cmd/column.rs)
- [crates/engine/src/cmd/edit.rs](crates/engine/src/cmd/edit.rs)
- [crates/engine/src/cmd/file.rs](crates/engine/src/cmd/file.rs)
- [crates/engine/src/cmd/table.rs](crates/engine/src/cmd/table.rs)
- [crates/engine/src/io.rs](crates/engine/src/io.rs)
- [crates/engine/src/io_ext.rs](crates/engine/src/io_ext.rs)
- [crates/engine/src/lib.rs](crates/engine/src/lib.rs)
- [crates/engine/src/session.rs](crates/engine/src/session.rs)
- [crates/engine/src/tests.rs](crates/engine/src/tests.rs)
- [crates/layout/src/lib.rs](crates/layout/src/lib.rs)
- [crates/layout/src/para.rs](crates/layout/src/para.rs)
- [crates/layout/src/table.rs](crates/layout/src/table.rs)
- [crates/layout/src/tests.rs](crates/layout/src/tests.rs)
- [crates/ui-egui/src/backstage.rs](crates/ui-egui/src/backstage.rs)
- [crates/ui-egui/src/canvas.rs](crates/ui-egui/src/canvas.rs)
- [crates/ui-egui/src/dialogs.rs](crates/ui-egui/src/dialogs.rs)
- [crates/ui-egui/src/file_dialogs.rs](crates/ui-egui/src/file_dialogs.rs)
- [crates/ui-egui/src/lib.rs](crates/ui-egui/src/lib.rs)
- [crates/ui-egui/src/ribbon.rs](crates/ui-egui/src/ribbon.rs)
- [docs/file-format-parity.md](docs/file-format-parity.md)
- [docs/gaps.md](docs/gaps.md)
- [docs/layout-parity.md](docs/layout-parity.md)
- [docs/ui-parity.md](docs/ui-parity.md)

</details>



## Purpose and Scope
This page provides technical definitions and codebase pointers for architectural terms, data structures, formatting models, UI components, and automation protocols used throughout the WordCraft codebase.

Sources: [crates/doc/src/lib.rs:1-50](), [crates/ui-egui/src/lib.rs:30-75]()

---

## Document Model and Addressing

### Story
A distinct text container within a document model. WordCraft supports multiple story kinds including the main body, headers, footers, footnotes, endnotes, and comments.
- **Code Entity:** `wordcraft_doc::StoryRef`
- **File Pointer:** [crates/doc/src/lib.rs:35-35]()

### Path
A hierarchical addressing vector (`Vec<usize>`) identifying the exact location of a block, table cell, or paragraph within a `Story`.
- **Code Entity:** `wordcraft_doc::Path`
- **File Pointer:** [crates/doc/src/lib.rs:35-35]()

### Placed
An enum representing a visual layout primitive positioned on a rendered page (such as lines of text, background fills, border rules, images, shapes, or table cell hit-test areas).
- **Code Entity:** `wordcraft_layout::Placed`
- **File Pointer:** [crates/layout/src/lib.rs:77-77]()

### NoteKind
An enumeration distinguishing footnote notes from endnote notes during document parsing and serialization.
- **Code Entity:** `wordcraft_doc::para::NoteKind`
- **File Pointer:** [crates/layout/src/para.rs:9-9]()

### SDT
Structured Document Tag (content control), used in WordprocessingML to encapsulate special regions such as Tables of Contents or drop-down metadata fields.
- **Code Entity:** `wordcraft_ui_egui::content_controls`
- **File Pointer:** [crates/ui-egui/src/lib.rs:34-34]()

### SEQ
Sequence field instruction (`PAGE`, `NUMPAGES`, `SEQ`) evaluated during pagination to inject dynamic numbering into headers, footers, or captions.
- **Code Entity:** `wordcraft_layout::fields`
- **File Pointer:** [crates/layout/src/lib.rs:38-38]()

### Flow
A general term for the process of text and content layout, particularly in the context of pagination and how content flows across pages and columns.
- **Code Entity:** `wordcraft_layout::flow`
- **File Pointer:** [crates/layout/src/lib.rs:47-47]()

### Diagram: Document Model Entity Mapping
```mermaid
graph TD
    "Document" [Document] -->|Contains| "StoryRef" [StoryRef]
    "StoryRef" -->|Addresses| "Path" [Path]
    "Path" -->|ResolvesTo| "Block" [Block]
    "Block" -->|Pagination| "Placed" [Placed]
```
Sources: [crates/doc/src/lib.rs:1-50](), [crates/layout/src/lib.rs:55-100]()

---

## Layout and Typography Engine

### PageBuilder
The pagination engine responsible for breaking document blocks into physical pages, calculating column distributions, and managing headers, footers, and page breaks. This is implicitly handled by the `layout` function and its sub-modules like `page`, `flow`, and `pass`.
- **Code Entity:** `wordcraft_layout::layout` function and related modules
- **File Pointer:** [crates/layout/src/lib.rs:47-51]()

### LayoutCache
A memoization cache storing paragraph layout results (`ParaLayout`) indexed by paragraph revision IDs, widths, and styling parameters to avoid redundant text shaping and line breaking.
- **Code Entity:** `wordcraft_layout::LayoutCache`
- **File Pointer:** [crates/layout/src/lib.rs:58-58]()

### Cluster
A typographic text cluster or ligature grouping unit utilized during font shaping and text line breaking calculations. It represents a sequence of glyphs that form a single logical unit.
- **Code Entity:** `wordcraft_layout::para::Cluster`
- **File Pointer:** [crates/layout/src/para.rs:40-40]()

### Exclusion
A bounding rectangle on a page that text flow must wrap around or avoid, such as floating images or sidebars.
- **Code Entity:** `wordcraft_layout::para::Exclusion`
- **File Pointer:** [crates/layout/src/para.rs:37-37]()

Sources: [crates/layout/src/lib.rs:165-228](), [crates/layout/src/para.rs:1-50]()

---

## Editing Engine, Commands and State

### Session
The central editing coordinator holding the active `Document`, `Selection`, undo/redo histories, view states, clipboard fragments, and macro recording state.
- **Code Entity:** `wordcraft_engine::Session`
- **File Pointer:** [crates/engine/src/lib.rs:88-88]()

### Checkpoint
An internal undo snapshot (`Undo`) recording document state and selection bounds for rollback operations. This is part of the `Session`'s undo/redo mechanism.
- **Code Entity:** `wordcraft_engine::session::Undo` (conceptual, part of session state)
- **File Pointer:** [crates/engine/src/session.rs:105-157]()

### CmdSpec
A metadata descriptor for executable commands (containing command ID, human-readable label, UI location, keyboard shortcut, and enablement predicate).
- **Code Entity:** `wordcraft_engine::cmd::CmdSpec`
- **File Pointer:** [crates/engine/src/cmd/mod.rs:1-50]()

### parity
A feature tracking and test verification system measuring command catalog coverage against standard word processor specifications. This is often referenced in documentation like `docs/gaps.md`, `docs/layout-parity.md`, `docs/file-format-parity.md`, and `docs/ui-parity.md`.
- **Code Entity:** Not a direct code entity, but a concept documented in `docs/`
- **File Pointer:** [docs/gaps.md:1-4](), [docs/layout-parity.md:1-2](), [docs/file-format-parity.md:1-2](), [docs/ui-parity.md:1-4]()

### Diagram: Editing Session & Command Execution
```mermaid
graph TD
    "WordApp" [WordApp] -->|Delegates| "Session" [Session]
    "Session" -->|Mutates| "Document" [Document]
    "Session" -->|Records| "UndoHistory" [Undo History]
    "CmdSpec" [CmdSpec] -->|DispatchedBy| "CommandRegistry" [Command Registry]
    "CommandRegistry" --> "Session.run()"
```
Sources: [crates/engine/src/session.rs:105-157](), [crates/engine/src/cmd/mod.rs:1-50](), [crates/ui-egui/src/lib.rs:4-5]()

---

## File Formats and Interoperability

### PartRels
Relationship mapping structure managing links between OPC package parts (e.g., connecting the main document part to header parts, footer parts, or embedded media via `rId` identifiers).
- **Code Entity:** `wordcraft_docx::package::PartRels`
- **File Pointer:** `crates/docx/src/package/mod.rs` (internal to docx crate)

### OPC
Open Packaging Conventions, the underlying ZIP-based container architecture utilized by `.docx` and OpenXML document formats.
- **Code Entity:** `wordcraft_docx::package`
- **File Pointer:** `crates/docx/src/package/mod.rs`

### WML
WordprocessingML, the primary XML grammar namespace utilized inside DOCX documents for paragraphs, runs, and properties.
- **Code Entity:** `wordcraft_docx::xml` (internal XML utilities)
- **File Pointer:** `crates/docx/src/xml.rs`

### DrawingML
The XML drawing and shape specification vocabulary used within Office Open XML for vector graphics, shapes, and inline/floating pictures.
- **Code Entity:** `wordcraft_doc::para::ShapeKind` (represents drawing objects)
- **File Pointer:** `crates/doc/src/para.rs`

### AltChunk
An element in WordprocessingML (`w:altChunk`) that allows embedding content from external files (like HTML or other DOCX files) into a document.
- **Code Entity:** Handled during DOCX reading.
- **File Pointer:** `crates/docx/src/read/story.rs` (parsing logic)

### docbin/FIB
File Information Block (FIB) is a core data structure in the legacy Microsoft Word `.doc` binary file format, containing essential metadata and pointers to other parts of the document.
- **Code Entity:** `wordcraft_docbin::fib`
- **File Pointer:** [crates/docbin/src/lib.rs:1-50]()

### SPRM
Storage Property Modifier (SPRM) is a compact instruction used in `.doc` files to apply formatting properties to text, paragraphs, or tables.
- **Code Entity:** `wordcraft_docbin::sprm`
- **File Pointer:** [crates/docbin/src/sprm.rs:1-50]()

### metafile
A generic term for vector image formats like Windows Metafile (WMF) and Enhanced Metafile (EMF), often embedded in legacy `.doc` files. `wordcraft-metafile` crate handles their parsing and rendering.
- **Code Entity:** `wordcraft_metafile` crate
- **File Pointer:** `crates/metafile/src/lib.rs`

Sources: `crates/docx/src/package/mod.rs`, `crates/docx/src/xml.rs`, `crates/doc/src/para.rs`, [crates/docbin/src/lib.rs:1-50](), [crates/docbin/src/sprm.rs:1-50]()

---

## User Interface and App State

### Backstage
The full-screen file menu management interface providing access to open, save, print, export, and preferences views (File tab).
- **Code Entity:** `wordcraft_ui_egui::backstage`
- **File Pointer:** [crates/ui-egui/src/lib.rs:29-29]()

### Ribbon
The tabbed command bar interface housing home, insert, layout, references, review, and view controls.
- **Code Entity:** `wordcraft_ui_egui::ribbon`
- **File Pointer:** [crates/ui-egui/src/lib.rs:67-67]()

### KeyTips
Keyboard shortcuts (e.g., pressing `Alt` then `H` for the Home tab) that appear as small labels over ribbon elements, allowing keyboard navigation of the UI.
- **Code Entity:** `wordcraft_ui_egui::keytips`
- **File Pointer:** [crates/ui-egui/src/lib.rs:54-54]()

### Services
Platform abstraction callbacks injected by the host environment for handling native file pickers, open/save dialogues, and web file downloads.
- **Code Entity:** `wordcraft_ui_egui::Services`
- **File Pointer:** [crates/ui-egui/src/lib.rs:115-115]()

### UiState
Persistent user interface preferences (such as window geometry, ribbon collapse state, dark mode, recent files list, and interface language) serialized to disk.
- **Code Entity:** `wordcraft_ui_egui::UiState`
- **File Pointer:** [crates/ui-egui/src/lib.rs:143-183]()

### Inbox
An asynchronous thread-safe queue (`Arc<Mutex<Vec<(String, Vec<u8>)>>>`) used on the web platform to deliver files dropped or picked asynchronously into the application.
- **Code Entity:** `wordcraft_ui_egui::Inbox`
- **File Pointer:** [crates/ui-egui/src/lib.rs:115-115]()

### language pack
A collection of linguistic resources (dictionaries, hyphenation patterns, UI translations) for a specific language, managed by the `wordcraft-proof` crate and integrated into the UI.
- **Code Entity:** `wordcraft_ui_egui::language_packs`
- **File Pointer:** [crates/ui-egui/src/lib.rs:55-55]()

### Diagram: UI State and Services Flow
```mermaid
graph TD
    "HostEnvironment" --> "Services"
    "Services" --> "WordApp"
    "WordApp" --> "UiState"
    "UiState" -- "Persists To" --> "ui.json"
    "WordApp" --> "Inbox"
    "Inbox" -- "Receives Files" --> "WebPlatform"
    "WordApp" --> "Ribbon"
    "WordApp" --> "Backstage"
    "Ribbon" -- "Uses" --> "KeyTips"
```
Sources: [crates/ui-egui/src/lib.rs:29-67](), [crates/ui-egui/src/lib.rs:115-115](), [crates/ui-egui/src/lib.rs:143-183]()

---

## Automation, Tooling and Build Pipelines

### MCP
Model Context Protocol server interface providing agent-accessible tools and document inspection resources for AI integration.
- **Code Entity:** `wordcraft_mcp` crate
- **File Pointer:** `apps/wordcraft-mcp/src/main.rs`

### control protocol
A loopback JSON-lines TCP control protocol enabling headless automation, programmatic command execution, synthetic UI event injection, and automated screenshot generation.
- **Code Entity:** `wordcraft_ui_egui::control`
- **File Pointer:** [crates/ui-egui/src/lib.rs:35-35]()

### xtask
A Cargo-based workspace automation tool managing CI workflows, asset verification, layer enforcement checks, statistics generation, and version bumping.
- **Code Entity:** `xtask` workspace member
- **File Pointer:** `xtask/src/main.rs`

### nfpm
Native packaging configuration tool used in release pipelines to build Linux `.deb` and `.rpm` distribution packages.
- **Code Entity:** Packaging scripts under `xtask`
- **File Pointer:** `xtask/src/main.rs` (packaging related tasks)

### Trunk
The web application bundler and build tool used for compiling and packaging the WASM web frontend (`apps/wordcraft-web`).
- **Code Entity:** Web build pipeline configuration
- **File Pointer:** `apps/wordcraft-web/Cargo.toml`

Sources: [crates/ui-egui/src/lib.rs:35-35](), `xtask/src/main.rs`, `apps/wordcraft-mcp/src/main.rs`, `apps/wordcraft-web/Cargo.toml`