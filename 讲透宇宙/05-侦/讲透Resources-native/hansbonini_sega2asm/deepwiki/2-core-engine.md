<!-- source: DeepWiki mcp.deepwiki.com · repo hansbonini/sega2asm · page 2 Core Engine · fetched 2026-11-16 -->

# Core Engine

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [splitter/splitter.go](splitter/splitter.go)
- [types/processor.go](types/processor.go)

</details>



This section provides an overview of the core engine and shared types layer in `sega2asm`. The core engine orchestrates the disassembler pipeline, configures segment iteration, manages shared primitives, and coordinates symbol and charmap resolution across ROM segments.

For detailed technical references, see the child pages:
- Splitter Pipeline: [Splitter Pipeline](#2.1)
- Configuration & Symbols: [Configuration & Symbols](#2.2)
- Shared Primitives (`types` package): [Shared Primitives (types package)](#2.3)

---

## Splitter Orchestration & Pipeline Architecture

The orchestration layer centers around the `Splitter` struct (`splitter/splitter.go`) [splitter/splitter.go:21-27] and its lifecycle execution method `Run()` [splitter/splitter.go:35-220]. It manages the primary execution workflow: loading the ROM binary [splitter/splitter.go:39-49], performing SHA-1 verification against configuration parameters [splitter/splitter.go:51-58], parsing symbol files [splitter/splitter.go:61-66], loading character maps [splitter/splitter.go:74-81], and ensuring output directory structures are initialized [splitter/splitter.go:83-95].

The engine then iterates through each configured segment in sequence, utilizing the processor registry to dispatch handling functions for specific segment types (such as code, header, graphics, or binary blobs) [splitter/splitter.go:116-174].

```mermaid
graph TD
    A["YAML Config"] --> B["splitter.New()"]
    B --> C["Splitter.Run()"]
    C --> D["types.LoadROM()"]
    C --> E["types.LoadSymbols()"]
    C --> F["types.LoadCharmap()"]
    D --> G["Segment Iteration Loop"]
    E --> G
    F --> G
    G --> H["segments.Lookup()"]
    H --> I["ProcessFunc(ctx)"]
    I --> J["Emit Assembly & Assets"]

    sub:Sources ["Sources: splitter/splitter.go:35-220, types/processor.go:10-21"]
    style sub:Sources fill:none,stroke:none
```

---

## Configuration, Symbols, and Charactor Mapping

The configuration system parses project definitions from YAML files, establishing global options, segmented address boundaries, and disassembler hints. Symbol management maps memory addresses to human-readable labels, while character map configurations (`.tbl`) facilitate the conversion of raw byte sequences into readable character strings during text segment decoding.

For details on schema definition, configuration structures, and parsing routines, see [Configuration & Symbols](#2.2).

```mermaid
graph LR
    YAML["YAML Config File"] --> Config["types.Config"]
    Symbols["Symbols File"] --> SymTable["types.SymbolTable"]
    Charmap[".tbl Charmap File"] --> CharMap["types.CharMap"]
    
    Config --> Splitter["splitter.Splitter"]
    SymTable --> Splitter
    CharMap --> Splitter

    sub:Sources ["Sources: splitter/splitter.go:39-82"]
    style sub:Sources fill:none,stroke:none
```

---

## Shared Primitives and Segment Context Layer

The `types` package (`types/processor.go`) provides fundamental data structures and interfaces shared across all segment processors and disassembler backends [types/processor.go:1-11]. This includes the core `Context` struct [types/processor.go:37-54], the `Result` output structure [types/processor.go:30-35], and the segment processor registration mechanism (`Register`, `Lookup`) [types/processor.go:13-20].

```mermaid
graph TD
    Context["types.Context"] --> ROM["types.ROM"]
    Context --> Seg["types.Segment"]
    Context --> Syms["types.SymbolTable"]
    Context --> Charmap["types.CharMap"]
    
    ProcessFunc["types.ProcessFunc"] --> Result["types.Result"]
    Result --> Includes["[]types.Include"]
    Result --> Hints["[]string"]

    sub:Sources ["Sources: types/processor.go:10-54"]
    style sub:Sources fill:none,stroke:none
```

For details on byte utilities, bit-stream readers, Huffman table builders, and decompression interfaces, see [Shared Primitives (types package)](#2.3).

---

