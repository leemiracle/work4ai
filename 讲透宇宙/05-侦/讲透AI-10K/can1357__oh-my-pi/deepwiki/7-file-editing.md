<!-- source: DeepWiki mcp.deepwiki.com · repo can1357/oh-my-pi · page 7 File Editing · fetched 2026-11-19 -->

# File Editing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/coding-agent/src/edit/index.ts](packages/coding-agent/src/edit/index.ts)
- [packages/coding-agent/src/tools/output-meta.ts](packages/coding-agent/src/tools/output-meta.ts)
- [packages/coding-agent/src/tools/write.ts](packages/coding-agent/src/tools/write.ts)
- [packages/coding-agent/src/tools/xdev.ts](packages/coding-agent/src/tools/xdev.ts)
- [packages/coding-agent/test/read-display-budget.test.ts](packages/coding-agent/test/read-display-budget.test.ts)
- [packages/coding-agent/test/streaming-output.test.ts](packages/coding-agent/test/streaming-output.test.ts)
- [packages/coding-agent/test/tools/strip-output-notice.test.ts](packages/coding-agent/test/tools/strip-output-notice.test.ts)
- [packages/coding-agent/test/write-acp-fs.test.ts](packages/coding-agent/test/write-acp-fs.test.ts)
- [packages/coding-agent/test/write-line-endings.test.ts](packages/coding-agent/test/write-line-endings.test.ts)
- [packages/coding-agent/test/write-read-projection.test.ts](packages/coding-agent/test/write-read-projection.test.ts)
- [packages/coding-agent/test/write-streaming-preview-expand.test.ts](packages/coding-agent/test/write-streaming-preview-expand.test.ts)
- [packages/coding-agent/test/write-xdev-dispatch.test.ts](packages/coding-agent/test/write-xdev-dispatch.test.ts)
- [packages/tui/src/tools/output-meta.ts](packages/tui/src/tools/output-meta.ts)
- [packages/tui/src/tools/streaming-output.ts](packages/tui/src/tools/streaming-output.ts)
- [packages/tui/src/tools/xdev.ts](packages/tui/src/tools/xdev.ts)
- [packages/tui/test/tool-execution-xdev-render.test.ts](packages/tui/test/tool-execution-xdev-render.test.ts)

</details>



This wiki page provides an overview of the file editing architecture in `oh-my-pi`, focusing on the edit tool’s three primary modes—hashline, patch, and replace—and the `pi-edit` Rust crate that underpins these editing capabilities. It explains when and why to use each mode and outlines the integration with Language Server Protocol (LSP) for formatting and diagnostics.

For in-depth technical details, consult the child pages:
- [Hashline Mode](#7.1)
- [Patch and Replace Modes](#7.2)
- [LSP Integration](#7.3)

---

## Overview

The file editing subsystem offers a robust mechanism for modifying files within a codebase. The edit tool selectively routes requests through three core modes based on configuration or model preferences (`[packages/coding-agent/src/edit/index.ts:46-48]()`):

- **Hashline Mode**: Uses stable line addressing combined with cryptographic hashes to precisely localize edits for large files or multiple concurrent modifications (`[packages/coding-agent/src/edit/index.ts:53-66]()`).
- **Patch Mode**: Applies standard unified diffs, suitable for batch operations and familiar diff workflows (`[packages/coding-agent/src/edit/index.ts:53-66]()`).
- **Replace Mode**: Performs fuzzy text matching to find and replace content based on similarity thresholds, useful for simpler or less strictly-anchored edits (`[packages/coding-agent/src/edit/index.ts:53-66]()`).

These modes leverage native Rust bindings exposed via TypeScript wrappers (`[packages/coding-agent/src/edit/index.ts:14-26]()`), with shared semantics and prompt-driven edit operations backed by the `pi-edit` crate.

Title: Request Routing Architecture
```mermaid
graph TB
    subgraph "Natural Language Space"
        AgentEditRequest["Agent File Edit Request"] --> ModeSelection
    end

    subgraph "Code Entity Space"
        ModeSelection["resolveEditMode()<br/>packages/coding-agent/src/utils/edit-mode.ts"] --> EditExec["EditTool<br/>packages/coding-agent/src/edit/index.ts"]
        EditExec --> WriteTool["WriteTool<br/>packages/coding-agent/src/tools/write.ts"]
        EditExec --> EditSession["EditSession (pi-edit)<br/>packages/coding-agent/src/edit/index.ts"]
        EditExec --> Writethrough["createEditWritethrough()<br/>packages/coding-agent/src/edit/index.ts"]
        Writethrough --> LspBridge["createLspWritethrough()<br/>packages/coding-agent/src/lsp/index.ts"]
    end
```
Sources: [packages/coding-agent/src/edit/index.ts:14-48](), [packages/coding-agent/src/tools/write.ts:37-45]()

The agent determines the editing mode, dispatches to the corresponding execution path, and applies writethrough hooks for formatting and diagnostics integration.

Sources: [packages/coding-agent/src/edit/index.ts:173-188](), [packages/coding-agent/src/tools/write.ts:37-45]()

---

## Mode Comparison

The edit tool offers multiple modes, each suited to different scenarios:

| Feature                   | Hashline Mode                            | Patch Mode                           | Replace Mode                          |
|---------------------------|----------------------------------------|------------------------------------|-------------------------------------|
| **Addressing**             | Stable line numbers + 4-hex file hash  | Unified diff-format hunks           | Literal fuzzy text matching          |
| **Staleness Protection**  | Strict hash validation prevents drift  | Context lines anchor edits          | Fuzzy similarity with threshold     |
| **Use Case**              | Default for precise, compact, large edits | Classic patch application          | Simple substring search & replace    |

- Hashline mode excels in concurrency scenarios and parallel editing because of its stable, hash-anchored line addressing (`[packages/coding-agent/src/edit/index.ts:148-150]()`).
- Patch mode is ideal when standard diffs or batch mutations are available or preferred (`[packages/coding-agent/src/edit/index.ts:103-139]()`).
- Replace mode provides flexibility in loosely structured or simpler edits where exact line hashes or diffs aren't practical (`[packages/coding-agent/src/edit/index.ts:61-65]()`).

Sources: [packages/coding-agent/src/edit/index.ts:53-139]()

---

## Hashline Mode

Hashline is the default and most advanced editing mode, implemented as a compact domain-specific language (DSL). It uniquely combines line numbers with cryptographic file segment hashes (`[packages/coding-agent/src/edit/index.ts:148-150]()`). Operations specify fine-grained edits referencing these lines, enforcing strong staleness protection to prevent out-of-date changes from overwriting concurrent edits.

For the grammar rules, validation logic, and operational details, see the dedicated [Hashline Mode](#7.1) child page.

Sources: [packages/coding-agent/src/edit/index.ts:146-153]()

---

## Patch and Replace Modes

To accommodate various workflows, `oh-my-pi` supports:

- **Patch Mode**: Edits as unified diffs conforming to standard patch formats (`[packages/coding-agent/src/edit/index.ts:103-139]()`). This mode parses raw diffs, applies them sequentially, and supports multi-file patches.
- **Replace Mode**: Applies simpler text substitution edits found by fuzzy substring matching (`[packages/coding-agent/src/edit/index.ts:61-65]()`), guided by a configurable similarity threshold (`[packages/coding-agent/src/edit/index.ts:70-74]()`).

Both modes support streaming diff rendering to preview intermediate patches and facilitate interactive review.

Refer to [Patch and Replace Modes](#7.2) for detailed documentation on parser implementations, diff rendering, and fuzzy matching parameters.

Sources: [packages/coding-agent/src/edit/index.ts:53-139]()

---

## LSP Integration

File edits integrate tightly with the Language Server Protocol (LSP) to:
- Automatically format documents on write (`[packages/coding-agent/src/edit/index.ts:176]()`).
- Collect diagnostics during and after edit application (`[packages/coding-agent/src/edit/index.ts:175]()`).
- Batch multiple write and diagnostic requests efficiently (`[packages/coding-agent/src/tools/write.ts:48]()`).

The writethrough callback system (`[packages/coding-agent/src/edit/index.ts:173-188]`) links native editing operations with LSP clients, enabling synchronous formatting and deferred diagnostics.

Title: LSP Writethrough & Diagnostics Pipeline
```mermaid
graph LR
    subgraph "Natural Language Space"
        FileModified["File Modified by Agent"] --> TriggerWritethrough
    end

    subgraph "Code Entity Space"
        TriggerWritethrough["createEditWritethrough()<br/>packages/coding-agent/src/edit/index.ts"] --> FormatOnWrite["Format Document<br/>via enableFormat"]
        FormatOnWrite --> CollectDiagnostics["Collect Diagnostics<br/>via enableDiagnostics"]
        CollectDiagnostics --> Ledger["DiagnosticsLedger<br/>packages/coding-agent/src/lsp/diagnostics-ledger.ts"]
    end
```
Sources: [packages/coding-agent/src/edit/index.ts:173-188](), [packages/coding-agent/src/tools/write.ts:47-49]()

For in-depth details on client lifecycle management, server configuration, batch optimizations, and write-through behavior, see the child page [LSP Integration](#7.3).

Sources: [packages/coding-agent/src/edit/index.ts:173-188]()

---

## pi-edit Rust Crate

At the heart of the file editing system is the `pi-edit` Rust crate, which implements core parsing, applying, and validating of edit primitives across all modes, especially hashline (`[packages/coding-agent/src/edit/index.ts:14-26]()`).

- Provides a stateful line tokenizer and parser for hashline patches.
- Supports parsing multi-file patch sections with lazy memoized parsing and file operations like moves and deletes.
- Implements detailed error management and mismatch reporting for robust validation and recovery.

The crate exposes these functionalities as native libraries consumed by the TypeScript agent, enabling high-performance and correctness guarantees.

Sources: [packages/coding-agent/src/edit/index.ts:14-26]()

---

# Links to Child Pages

- **[Hashline Mode](#7.1)** — Detailed DSL, hash validation, edit operations, and safe concurrency management.
- **[Patch and Replace Modes](#7.2)** — Unified diff parsing, fuzzy text matching, and diff rendering.
- **[LSP Integration](#7.3)** — Client lifecycle, config defaults, format-on-write, diagnostics freshness, and batch request optimization.

---

Sources:
- [packages/coding-agent/src/edit/index.ts:14-188]()
- [packages/coding-agent/src/tools/write.ts:37-49]()
- [packages/coding-agent/src/utils/edit-mode.ts:1-30]()

---

