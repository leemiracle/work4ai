<!-- source: DeepWiki mcp.deepwiki.com · repo storytold/pdfcraft · page 8 Glossary · fetched 2026-11-16 -->

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [AGENTS.md](AGENTS.md)
- [CLAUDE.md](CLAUDE.md)
- [README.md](README.md)
- [crates/automation/src/lib.rs](crates/automation/src/lib.rs)
- [crates/automation/src/tools.rs](crates/automation/src/tools.rs)
- [crates/automation/tests/automation.rs](crates/automation/tests/automation.rs)
- [crates/engine/src/lib.rs](crates/engine/src/lib.rs)
- [crates/engine/src/tests.rs](crates/engine/src/tests.rs)
- [crates/fonts/README.md](crates/fonts/README.md)
- [crates/ui-egui/src/canvas.rs](crates/ui-egui/src/canvas.rs)
- [crates/ui-egui/src/lib.rs](crates/ui-egui/src/lib.rs)
- [parity/acrobat-features.toml](parity/acrobat-features.toml)

</details>



This page defines technical, architectural, and PDF-specific terms used throughout the PdfCraft codebase, linking each term to its implementation code pointers, data structures, and functional roles across the workspace crates.

---

## 1. Core PDF and Object Model Terms

### COS (Carousel Object System / Container Object Structure)
The foundational PDF object model implemented in `pdfcraft-cos`. It models the raw syntax trees and object graph of a PDF document (booleans, numbers, strings, names, arrays, dictionaries, streams, and indirect objects).
- Code pointers: `crates/cos/src/document.rs:1-50` [crates/cos/src/document.rs:1-50]()

### xref (Cross-Reference Table / Stream)
The indexing mechanism in a PDF file that maps indirect object numbers to their exact byte offsets within the file or within compressed object streams. PdfCraft includes tolerant parsers to reconstruct damaged xref tables and handle hybrid xref entries (`/XRefStm`).
- Code pointers: `parity/acrobat-features.toml:65-87` [parity/acrobat-features.toml:65-87](), `crates/cos/src/document.rs:51-100` [crates/cos/src/document.rs:51-100]()

### Incremental Save
A modification strategy where changes to a PDF document are appended to the end of the existing file as a new revision, accompanied by a new cross-reference section and trailer pointing to the `/Prev` revision. This preserves the original file bytes and keeps cryptographic signatures valid.
- Code pointers: `crates/engine/src/tests.rs:105-126` [crates/engine/src/tests.rs:105-126](), `crates/cos/tests/writer.rs:1-30` [crates/cos/tests/writer.rs:1-30]()

### Sources: Core PDF & COS
- `parity/acrobat-features.toml:65-87` [parity/acrobat-features.toml:65-87]()
- `crates/cos/src/document.rs:1-100` [crates/cos/src/document.rs:1-100]()
- `crates/engine/src/tests.rs:105-126` [crates/engine/src/tests.rs:105-126]()

---

## 2. Engine and Architecture Terms

### Scope
An internal enumeration in the engine façade that dictates how aggressively view data and caches must be invalidated and rebuilt following an edit operation (`Scope::Full`, `Scope::Comments`, `Scope::Form`).
- Code pointers: `crates/engine/src/lib.rs:125-133` [crates/engine/src/lib.rs:125-133]()

### DocView
The UI canvas state holder in `pdfcraft-ui-egui` responsible for managing page layouts, zoom levels, pan offsets, selection ranges, find bars, render scheduling, and tool interactions for a specific open document.
- Code pointers: `crates/ui-egui/src/canvas.rs:85-162` [crates/ui-egui/src/canvas.rs:85-162]()

### QuickTool
The enumeration representing tools available on the vertical floating quick-action bar within the application shell (e.g., select, hand, comment, crop, fill, redact, stamp, link, sign area).
- Code pointers: `crates/ui-egui/src/lib.rs:133-164` [crates/ui-egui/src/lib.rs:133-164]()

### MarkKind
An engine-level classification enum representing page mark operations such as headers, footers, watermarks, and backgrounds.
- Code pointers: `crates/ui-egui/src/lib.rs:178-179` [crates/ui-egui/src/lib.rs:178-179](), `crates/engine/src/lib.rs:32-33` [crates/engine/src/lib.rs:32-33]()

```mermaid
graph TD
    A["Session"] --> B["DocId"]
    B --> C["Scope"]
    C -->|"Scope::Full"| D["Reinspect Whole Document"]
    C -->|"Scope::Comments"| E["Reread Comment List"]
    C -->|"Scope::Form"| F["Reread Form Fields"]
    G["DocView"] --> H["PageLayout"]
    G --> I["QuickTool"]
    
    subclass A,B,C,D,E,F EngineSpace;
    subclass G,H,I UiSpace;
```
*Figure 1: Bridge from Engine Session state (`Session`, `DocId`, `Scope`) to UI Canvas (`DocView`, `QuickTool`).*

### Sources: Engine & Architecture
- `crates/engine/src/lib.rs:30-133` [crates/engine/src/lib.rs:30-133]()
- `crates/ui-egui/src/lib.rs:133-179` [crates/ui-egui/src/lib.rs:133-179]()
- `crates/ui-egui/src/canvas.rs:85-162` [crates/ui-egui/src/canvas.rs:85-162]()

---

## 3. Interchange, Standards, and Security Terms

### XFDF (XML Forms Data Format)
An XML-based representation of PDF form data and annotations used for data interchange, import/export, and spreadsheet merging.
- Code pointers: `crates/engine/src/lib.rs:91-98` [crates/engine/src/lib.rs:91-98]()

### PAdES (PDF Advanced Electronic Signatures)
A standard set of extensions to digital signatures in PDF documents (ETSI TS 102 778) supported by `pdfcraft-sign` for long-term validation and cryptographic signing compliance.
- Code pointers: `crates/engine/src/lib.rs:89-90` [crates/engine/src/lib.rs:89-90]()

### Preflight (pdfa)
Document validation and compliance checking against archival standards (such as PDF/A) and structural constraints handled by `pdfcraft-preflight` and exposed via engine services.
- Code pointers: `crates/engine/src/lib.rs:84-85` [crates/engine/src/lib.rs:84-85]()

### Sources: Interchange, Standards & Security
- `crates/engine/src/lib.rs:84-98` [crates/engine/src/lib.rs:84-98]()

---

## 4. Automation, Testing, and Dependency Terms

### AccessKit Control Channel
The UI automation and control plugin system (`pdfcraft_ui_egui::control`) that exposes a JSON-RPC loopback server and AccessKit widget tree interface for headless testing, script execution (`pdfcraft-cli run`), and programmatic UI integration via `egui_kittest`.
- Code pointers: `CLAUDE.md:43-43` [CLAUDE.md:43-43](), `crates/ui-egui/src/lib.rs:20-20` [crates/ui-egui/src/lib.rs:20-20]()

### hayro
A vendored PDF syntax interpretation and rendering library dependency used within the rendering pipeline before full native display list device cutover.
- Code pointers: `CLAUDE.md:46-47` [CLAUDE.md:46-47]()

### craft-fonts
An external, optional build input repository (`storytold/craft-fonts`) supplying font binaries (such as Shippori Mincho and BIZ UDPGothic) via the `CRAFT_FONTS_DIR` environment variable for UI fallbacks and Type 3 font generation.
- Code pointers: `CLAUDE.md:16-16` [CLAUDE.md:16-16](), `crates/fonts/README.md:14-23` [crates/fonts/README.md:14-23]()

### Parity Tiers
Classification markers (`P0`, `P1`, `P2`, `P3`) defined in `parity/acrobat-features.toml` to prioritize feature implementation tracking against Adobe Acrobat Pro capability sets.
- Code pointers: `parity/acrobat-features.toml:6-10` [parity/acrobat-features.toml:6-10]()

```mermaid
graph TD
    A["parity/acrobat-features.toml"] -->|"Defines Tiers"| B["TierP0"]
    A -->|"Defines Tiers"| C["TierP1"]
    D["AutomationRunner"] -->|"Executes"| E["crates/automation/src/tools.rs"]
    E -->|"Drives"| F["pdfcraft_engine::Session"]
    F -->|"Renders via"| G["hayro"]
    H["crates/fonts/README.md"] -->|"Injects"| I["CRAFT_FONTS_DIR"]

    subclass A,B,C ParityConfig;
    subclass D,E,F AutomationEngineSpace;
    subclass G,H,I BuildAndVendorSpace;
```
*Figure 2: Mapping from Parity and Automation Configurations to Engine and Vendored Subsystems.*

### Sources: Automation, Testing & Dependencies
- `CLAUDE.md:16-47` [CLAUDE.md:16-47]()
- `parity/acrobat-features.toml:6-10` [parity/acrobat-features.toml:6-10]()
- `crates/ui-egui/src/lib.rs:20-20` [crates/ui-egui/src/lib.rs:20-20]()
- `crates/fonts/README.md:1-29` [crates/fonts/README.md:1-28]()