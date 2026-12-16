<!-- source: DeepWiki mcp.deepwiki.com · repo can1357/oh-my-pi · page 7 File Editing · fetched 2026-11-22 -->

# File Editing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/tools/edit.md](docs/tools/edit.md)
- [packages/coding-agent/src/edit/index.ts](packages/coding-agent/src/edit/index.ts)
- [packages/coding-agent/src/edit/magic-apply-system.md](packages/coding-agent/src/edit/magic-apply-system.md)
- [packages/coding-agent/src/edit/magic-apply.md](packages/coding-agent/src/edit/magic-apply.md)
- [packages/coding-agent/src/edit/magic-lines.ts](packages/coding-agent/src/edit/magic-lines.ts)
- [packages/coding-agent/src/edit/magic-view.ts](packages/coding-agent/src/edit/magic-view.ts)
- [packages/coding-agent/src/edit/magic.ts](packages/coding-agent/src/edit/magic.ts)
- [packages/coding-agent/src/edit/schemas.ts](packages/coding-agent/src/edit/schemas.ts)
- [packages/coding-agent/src/edit/settings.ts](packages/coding-agent/src/edit/settings.ts)
- [packages/coding-agent/src/prompts/tools/magic-edit.md](packages/coding-agent/src/prompts/tools/magic-edit.md)
- [packages/coding-agent/test/edit-magic.test.ts](packages/coding-agent/test/edit-magic.test.ts)
- [packages/tui/src/tools/edit.ts](packages/tui/src/tools/edit.ts)

</details>



This wiki page provides an overview of the file editing architecture in `oh-my-pi`, focusing on the edit tool’s three primary modes—hashline, patch, and replace—and the `pi-edit` Rust crate that underpins these editing capabilities. It explains when and why to use each mode and outlines the integration with Language Server Protocol (LSP) for formatting and diagnostics.

For in-depth technical details, consult the child pages:
- [Hashline Mode](#7.1)
- [Patch and Replace Modes](#7.2)
- [LSP Integration](#7.3)

---

## Overview

The file editing subsystem offers a robust mechanism for modifying files within a codebase. The edit tool selectively routes requests through core modes based on configuration or model preferences (`[packages/coding-agent/src/edit/index.ts:183-191]()`):

- **Hashline Mode**: Uses stable line addressing combined with cryptographic hashes to precisely localize edits for large files or multiple concurrent modifications (`[docs/tools/edit.md:3-3]()`).
- **Patch Mode**: Applies standard unified diffs, suitable for batch operations and familiar diff workflows (`[docs/tools/edit.md:13-13]`).
- **Replace Mode**: Performs fuzzy text matching to find and replace content based on similarity thresholds (`[docs/coding-agent/src/edit/settings.ts:86-96]()`).

These modes leverage native Rust bindings exposed via TypeScript wrappers (`[packages/coding-agent/src/edit/index.ts:14-26]()`), with shared semantics and prompt-driven edit operations backed by the `pi-edit` crate.

Title: Request Routing Architecture
```mermaid
graph TB
    subgraph "NaturalLanguageSpace"
        AgentEditRequest["Agent File Edit Request"] --> ModeSelection
    end

    subgraph "CodeEntitySpace"
        ModeSelection["resolveEditMode()<br/>packages/coding-agent/src/utils/edit-mode.ts"] --> EditExec["EditTool<br/>packages/coding-agent/src/edit/index.ts"]
        EditExec --> EditSession["EditSession (pi-edit)<br/>packages/coding-agent/src/edit/index.ts"]
        EditExec --> Writethrough["createEditWritethrough()<br/>packages/coding-agent/src/edit/index.ts"]
        Writethrough --> LspBridge["createLspWritethrough()<br/>packages/coding-agent/src/lsp/index.ts"]
    end
```
Sources: [packages/coding-agent/src/edit/index.ts:14-42](), [docs/tools/edit.md:17-27]()

The agent determines the editing mode, dispatches to the corresponding execution path, and applies writethrough hooks for formatting and diagnostics integration.

Sources: [packages/coding-agent/src/edit/index.ts:173-199]()

---

## Mode Comparison

The edit tool offers multiple modes, each suited to different scenarios:

| Feature                   | Hashline Mode                            | Patch Mode                           | Replace Mode                          |
|---------------------------|----------------------------------------|------------------------------------|-------------------------------------|
| **Addressing**             | Stable line numbers + 4-hex file hash  | Unified diff-format hunks           | Literal fuzzy text matching          |
| **Staleness Protection**  | Strict hash validation prevents drift  | Context lines anchor edits          | Fuzzy similarity with threshold     |
| **Use Case**              | Default for precise, compact, large edits | Classic patch application          | Simple substring search & replace    |

- Hashline mode excels in concurrency scenarios and parallel editing because of its stable, hash-anchored line addressing (`[docs/tools/edit.md:3-3]()`).
- Patch mode is ideal when standard diffs or batch mutations are preferred (`[docs/tools/edit.md:13-13]()`).
- Replace mode provides flexibility in loosely structured or simpler edits where exact line hashes or diffs aren't practical (`[packages/coding-agent/src/edit/settings.ts:86-96]()`).

Sources: [docs/tools/edit.md:17-29](), [packages/coding-agent/src/edit/settings.ts:86-122]()

---

## Hashline Mode

Hashline is the default and most advanced editing mode, implemented as a compact domain-specific language (DSL). It uniquely combines line numbers with cryptographic file segment hashes (`[docs/tools/edit.md:12-12]()`). Operations specify fine-grained edits referencing these lines, enforcing strong staleness protection to prevent out-of-date changes from overwriting concurrent edits.

For the grammar rules, validation logic, and operational details, see the dedicated [Hashline Mode](#7.1) child page.

Sources: [docs/tools/edit.md:11-14]()

---

## Patch and Replace Modes

To accommodate various workflows, `oh-my-pi` supports:

- **Patch Mode**: Edits as unified diffs conforming to standard patch formats (`[docs/tools/edit.md:8-13]()`). This mode parses raw diffs, applies them sequentially, and supports multi-file patches.
- **Replace Mode**: Applies simpler text substitution edits found by fuzzy substring matching (`[packages/coding-agent/src/edit/settings.ts:86-96]()`), guided by a configurable similarity threshold (`[packages/coding-agent/src/edit/settings.ts:99-122]()`).

Both modes support streaming diff rendering to preview intermediate patches and facilitate interactive review.

Refer to [Patch and Replace Modes](#7.2) for detailed documentation on parser implementations, diff rendering, and fuzzy matching parameters.

Sources: [docs/tools/edit.md:7-15](), [packages/coding-agent/src/edit/settings.ts:86-122]()

---

## LSP Integration

File edits integrate tightly with the Language Server Protocol (LSP) to:
- Automatically format documents on write (`[packages/coding-agent/src/edit/index.ts:197-197]()`).
- Collect diagnostics during and after edit application (`[packages/coding-agent/src/edit/index.ts:196-196]()`).
- Batch multiple write and diagnostic requests efficiently (`[packages/coding-agent/src/edit/index.ts:63-63]()`).

The writethrough callback system (`[packages/coding-agent/src/edit/index.ts:194-199]()`) links native editing operations with LSP clients, enabling synchronous formatting and deferred diagnostics.

Title: LSP Writethrough and Diagnostics Pipeline
```mermaid
graph LR
    subgraph "NaturalLanguageSpace"
        FileModified["File Modified by Agent"] --> TriggerWritethrough
    end

    subgraph "CodeEntitySpace"
        TriggerWritethrough["createEditWritethrough()<br/>packages/coding-agent/src/edit/index.ts"] --> FormatOnWrite["Format Document<br/>via enableFormat"]
        FormatOnWrite --> CollectDiagnostics["Collect Diagnostics<br/>via enableDiagnostics"]
        CollectDiagnostics --> Ledger["DiagnosticsLedger<br/>packages/coding-agent/src/lsp/diagnostics-ledger.ts"]
    end
```
Sources: [packages/coding-agent/src/edit/index.ts:37-42](), [packages/coding-agent/src/edit/index.ts:194-199]()

For in-depth details on client lifecycle management, server configuration, batch optimizations, and write-through behavior, see the child page [LSP Integration](#7.3).

Sources: [packages/coding-agent/src/edit/index.ts:37-42](), [packages/coding-agent/src/edit/index.ts:194-199]()

---

## pi-edit Rust Crate

At the heart of the file editing system is the `pi-edit` Rust crate, which implements core parsing, applying, and validating of edit primitives across all modes, especially hashline (`[packages/coding-agent/src/edit/index.ts:14-26]()`).

- Provides a stateful line tokenizer and parser for hashline patches.
- Supports parsing multi-file patch sections with lazy memoized parsing and file operations like moves and deletes.
- Implements detailed error management and mismatch reporting for robust validation and recovery.

The crate exposes these functionalities as native libraries consumed by the TypeScript agent, enabling high-performance and correctness guarantees.

Sources: [packages/coding-agent/src/edit/index.ts:14-26](), [docs/tools/edit.md:10-13]()

---

# Links to Child Pages

- **[Hashline Mode](#7.1)** — Detailed DSL, hash validation, edit operations, and safe concurrency management.
- **[Patch and Replace Modes](#7.2)** — Unified diff parsing, fuzzy text matching, and diff rendering.
- **[LSP Integration](#7.3)** — Client lifecycle, config defaults, format-on-write, diagnostics freshness, and batch request optimization.

---

Sources:
- [packages/coding-agent/src/edit/index.ts:14-199]()
- [docs/tools/edit.md:1-29]()
- [packages/coding-agent/src/edit/settings.ts:86-122]()

---

