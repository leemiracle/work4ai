<!-- source: DeepWiki mcp.deepwiki.com · repo katana-project/slicer · page 4 Disassemblers & Code Viewing · fetched 2026-11-16 -->

# Disassemblers & Code Viewing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/lib/components/pane/code/code.svelte](src/lib/components/pane/code/code.svelte)
- [src/lib/components/pane/code/index.ts](src/lib/components/pane/code/index.ts)
- [src/lib/disasm/index.ts](src/lib/disasm/index.ts)

</details>



This page provides a high-level overview of how Slicer handles disassemblers and displays code. At its core, Slicer abstracts various disassembler backends, allowing users to view the interpreted contents of entries in a flexible and interactive code pane. This system is responsible for detecting the appropriate interpretation for an entry, selecting a disassembler, and rendering the output in a feature-rich editor.

For detailed information on specific components, please refer to the child pages:
- [Disassembler Registry & Workers](#4.1) — Covers the `Disassembler` interface, its registry, and the built-in backends like JASM, CFR, Procyon, Vineflower, and Slicer's own disassembler, along with their WebAssembly workers.
- [Code Pane & Interpretations](#4.2) — Explains how Slicer detects and handles different interpretations (text, hex, class, binary-xml), language detection, the read pipeline, cancellable tasks, and the code pane's menu.
- [Editor Integration (CodeMirror)](#4.3) — Details the CodeMirror editor component, themes, in-editor search, language parsers (Java, JASM, Kotlin, TOML, Log, Hex), type resolution, tooltips, and usage highlighting.

## Disassembler Abstraction

Slicer employs a `Disassembler` interface [src/lib/disasm/index.ts:11-22]() to provide a unified way to interact with different bytecode analysis tools. This abstraction allows the application to seamlessly switch between various disassembler backends, each potentially offering different levels of detail, output formats, or performance characteristics. The `Disassembler` interface defines methods for disassembling entire classes (`class`) and, optionally, individual methods (`method`). Each disassembler also specifies its `id`, `name`, `version`, and supported `language`.

The system maintains a registry of all available disassemblers, which can be extended or modified. When a user selects an entry, Slicer determines the most suitable disassembler based on the entry's type and user preferences. The output from the chosen disassembler is then presented in the code pane.

For details, see [Disassembler Registry & Workers](#4.1).

Sources:
- [src/lib/disasm/index.ts:11-22]()
- [src/lib/disasm/index.ts:24-31]()

## Code Pane and Interpretation

The code pane (`CodeEditor` [src/lib/components/pane/code/code.svelte:5]()) is the primary component for displaying the interpreted content of an `Entry`. It dynamically adapts its display based on the `Interpretation` type detected for the given `Entry`. Slicer supports several interpretation types, including `TEXT`, `HEX`, `CLASS`, and `BINARY_XML` [src/lib/components/pane/code/index.ts:8-13]().

The process involves:
1.  **Interpretation Detection**: The `detectInterpretation` function [src/lib/components/pane/code/index.ts:34]() determines the best way to display an `Entry` based on its type and extension. For example, `.class` files are interpreted as `CLASS`, while `.jar` files might be interpreted as `HEX`.
2.  **Language Detection**: Once the interpretation is known, `detectLanguage` [src/lib/components/pane/code/index.ts:55]() identifies the appropriate programming language for syntax highlighting and other editor features.
3.  **Content Reading**: The `read` function [src/lib/components/pane/code/index.ts:68]() orchestrates the actual content retrieval. This might involve calling a disassembler for `CLASS` entries, a hex reader for `HEX` entries, or a binary XML parser for `BINARY_XML` entries. All read operations are `Cancellable` [src/lib/utils:4]() tasks, allowing for responsive UI even during long-running operations.

The code pane also provides a context menu (`CodeMenu` [src/lib/components/pane/code/code.svelte:140]()) with various actions relevant to the displayed code, such as changing disassemblers or adjusting display settings.

For details, see [Code Pane & Interpretations](#4.2).

Sources:
- [src/lib/components/pane/code/code.svelte:5]()
- [src/lib/components/pane/code/code.svelte:140]()
- [src/lib/components/pane/code/index.ts:8-13]()
- [src/lib/components/pane/code/index.ts:34]()
- [src/lib/components/pane/code/index.ts:55]()
- [src/lib/components/pane/code/index.ts:68]()
- [src/lib/utils:4]()

### Code Pane Workflow
```mermaid
graph TD
    A[User selects Entry] --> B{Entry Type?};
    B -- CLASS/MEMBER --> C[detectInterpretation(Entry) = CLASS];
    B -- BINARY_XML --> D[detectInterpretation(Entry) = BINARY_XML];
    B -- Other --> E[detectInterpretation(Entry) = TEXT/HEX];

    C --> F[Select Disassembler (e.g., jasm, vf)];
    F --> G[disassemble(Entry, Disassembler)];
    G --> H[detectLanguage(Entry, Disassembler, CLASS) -> Language];

    D --> I[workers.instance().axml(Entry.data.bytes())];
    I --> J[detectLanguage(Entry, Disassembler, BINARY_XML) -> "xml"];

    E --> K[read(Entry.data.bytes()) or workers.instance().hex(Entry.data.bytes())];
    K --> L[detectLanguage(Entry, Disassembler, TEXT/HEX) -> Language];

    H & J & L --> M[CodeEditor displays content];
    M --> N[CodeMirror Editor Integration];

    subgraph "src/lib/components/pane/code/index.ts"
        C; D; E; H; J; L; K;
    end

    subgraph "src/lib/disasm/index.ts"
        G;
    end

    subgraph "src/lib/components/pane/code/code.svelte"
        F; M; N;
    end

    subgraph "src/lib/reader/index.ts"
        I; K;
    end
```
Sources:
- [src/lib/components/pane/code/code.svelte:61-63]()
- [src/lib/components/pane/code/index.ts:34-42]()
- [src/lib/components/pane/code/index.ts:55-66]()
- [src/lib/components/pane/code/index.ts:68-93]()
- [src/lib/disasm/index.ts:129-140]()
- [src/lib/disasm/index.ts:142-160]()

## Editor Integration (CodeMirror)

The actual rendering and interaction with the code are handled by a CodeMirror-based editor component (`CodeEditor` [src/lib/components/editor/editor.svelte]()). This component provides a rich editing experience, even for read-only views. It supports:
-   **Syntax Highlighting**: Based on the detected language, CodeMirror applies appropriate syntax highlighting.
-   **Theming**: The editor respects the application's theming.
-   **In-editor Search**: Users can search within the displayed code.
-   **Language Parsers**: Slicer integrates various language parsers for Java, JASM, Kotlin, TOML, Log, and Hex, enabling advanced features like type resolution.
-   **Type Resolution and Tooltips**: For Java and JASM code, the editor can resolve type references and display tooltips with additional information about classes and members. This is facilitated by `createTypeReferenceResolver` [src/lib/components/pane/code/code.svelte:104]() and `typeResolver` [src/lib/components/pane/code/code.svelte:112]().
-   **Usages**: The editor can highlight usages of selected symbols.

The editor's behavior, such as text size and word wrap, can be configured via application state stores like `editorTextSize` and `editorWrap` [src/lib/state:13-16]().

For details, see [Editor Integration (CodeMirror)](#4.3).

Sources:
- [src/lib/components/editor/editor.svelte]()
- [src/lib/components/pane/code/code.svelte:104]()
- [src/lib/components/pane/code/code.svelte:112]()
- [src/lib/state:13-16]()

### CodeMirror Extension for Type Resolution
```mermaid
graph TD
    A[CodeEditor Component] --> B{CodeMirror View};
    B --> C[Language Parser (e.g., Java)];
    C --> D[Syntax Tree (from @codemirror/language)];
    D --> E[parseUnit(tree, doc) from @katana-project/laser];
    E --> F[Unit (AST representation)];
    F --> G[createTypeReferenceResolver(Unit, classRefs) from @katana-project/laser];
    G --> H[TypeReferenceResolver];
    H --> I[typeResolver(Resolver, handler, classes) from ./resolver];
    I --> J[CodeMirror Extension (Compartment)];
    J --> B;
    B --> K[Tooltip Component (./tooltip.svelte)];
    K --> H;

    subgraph "src/lib/components/pane/code/code.svelte"
        A; B; E; G; I; K;
    end

    subgraph "src/lib/components/editor/editor.svelte"
        A;
    end

    subgraph "CodeMirror Libraries"
        C; D; J;
    end

    subgraph "@katana-project/laser"
        E; G;
    end

    subgraph "src/lib/components/pane/code/resolver.ts"
        I;
    end
```
Sources:
- [src/lib/components/pane/code/code.svelte:86-104]()
- [src/lib/components/pane/code/code.svelte:106-114]()
- [src/lib/components/pane/code/code.svelte:137-138]()
- [src/lib/components/pane/code/code.svelte:149-151]()
- [src/lib/components/pane/code/resolver.ts]()
- [src/lib/components/pane/code/tooltip.svelte]()

---

