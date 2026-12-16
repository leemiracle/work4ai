<!-- source: DeepWiki mcp.deepwiki.com · repo JuliusBrussee/caveman · page 5 Engine Layer — Structural Compression · fetched 2026-11-19 -->

# Engine Layer — Structural Compression

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/technical/context-recovery.md](docs/technical/context-recovery.md)
- [docs/technical/engine.md](docs/technical/engine.md)
- [engine/CLAUDE.md](engine/CLAUDE.md)
- [engine/README.md](engine/README.md)
- [engine/ccr/store_repair.go](engine/ccr/store_repair.go)
- [engine/ccr/store_repair_test.go](engine/ccr/store_repair_test.go)
- [engine/compressors/capabilities_test.go](engine/compressors/capabilities_test.go)
- [engine/compressors/compressor.go](engine/compressors/compressor.go)
- [engine/compressors/testreport.go](engine/compressors/testreport.go)
- [engine/compressors/testreport_test.go](engine/compressors/testreport_test.go)
- [engine/detect.go](engine/detect.go)
- [engine/detect_html_test.go](engine/detect_html_test.go)
- [proxy/cmd/caveman-proxy/recovery_store.go](proxy/cmd/caveman-proxy/recovery_store.go)
- [proxy/cmd/caveman-proxy/recovery_store_test.go](proxy/cmd/caveman-proxy/recovery_store_test.go)

</details>



The **Caveman Engine** is a high-performance Go-based runtime designed to reduce the token footprint of agent context before it reaches LLM providers. While the Skill Layer handles agent output formatting, the Engine Layer executes recoverable structural compression on input payloads such as logs, source code, JSON, test reports, and tool schemas.

### Purpose and Architecture Overview

The engine acts as a local transformation pipeline defined by a stable core API: `Compress`, `Retrieve`, `Detect`, and `Stats` [docs/technical/engine.md:13-21](). Payloads are first unwrapped from agent formatting presentation wrappers like gutters or tags via `unwrapInput` [engine/detect.go:49-51](), routed through content classifiers [engine/detect.go:45-104](), transformed by specialized compressors [docs/technical/engine.md:70-90](), and backed up in a local recovery store when lossy [docs/technical/context-recovery.md:27-38]().

#### Bridge: Natural Language to Code Entity Space

The following diagram maps high-level engine operations to the underlying Go packages and symbols.

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        NL_Input[""Context Payload (Files/Logs/Test Reports)""]
        NL_Recover[""Exact Recovery Request (ccr_...)""]
        NL_Stats[""Local Savings Metrics""]
    end

    subgraph "CodeEntitySpace (engine/)"
        Detect[""engine.Detect() [engine/detect.go:48]""]
        Pipeline[""engine.Compress() [engine/CLAUDE.md:9]""]
        
        subgraph "Compressors (engine/compressors/)"
            TreeSitter[""codeCompressor (tree-sitter)""]
            TestReport[""testReportCompressor [engine/compressors/testreport.go:18]""]
            Terminal[""terminalCompressor [engine/detect.go:111]""]
            Logs[""logCompressor [engine/detect.go:31]""]
        end
        
        CCRStore[""ccr.Store [docs/technical/context-recovery.md:52]""]
        ContextPacker[""contextwindow.Packer [docs/technical/engine.md:15]""]
        FileWrap[""unwrapInput() [engine/detect.go:51]""]
    end

    NL_Input --> FileWrap
    FileWrap --> Detect
    Detect --> Pipeline
    Pipeline --> TreeSitter
    Pipeline --> TestReport
    Pipeline --> Terminal
    Pipeline --> Logs
    Pipeline --> CCRStore
    CCRStore --> NL_Recover
    Pipeline --> ContextPacker
    ContextPacker --> NL_Stats
```
**Sources:** [engine/detect.go:48-51](), [engine/CLAUDE.md:9-15](), [engine/compressors/testreport.go:18-32](), [docs/technical/context-recovery.md:52-52]()

---

### 5.1 Content Detection & Compressors

The engine relies on `engine.Detect()` to classify input content types deterministically before selecting a compressor [engine/detect.go:45-48](). The built-in registry features 16 compressors covering JSON, structured logs, test reports (JUnit, pytest, Jest), source code (via tree-sitter or standard library parsers), diffs, search results, HTML, tabular data, terminal output, tool schemas, and TOON encodings [docs/technical/engine.md:70-100](). 

For full details on classifier rules, the compressor capability matrix, and safety contracts, see [Content Detection & Compressors](#5.1).

**Sources:** [engine/detect.go:45-104](), [docs/technical/engine.md:70-100]()

---

### 5.2 CCR — Content-Addressed Recovery Store

Because many engine compressors are lossy (Class S4), the exact original bytes must be preserved before emitting compact data [docs/technical/engine.md:102-112](). The **Content-Addressed Recovery (CCR)** subsystem commits original payloads to a local SQLite database (`~/.caveman/ccr.db`) mapped by content-addressed handles (`ccr_`) [docs/technical/context-recovery.md:9-14](). CCR provides robust integrity checking, storage capacity reclaims, and byte-exact recovery handles.

For details on database safety, locks, repairs, and capacity behavior, see [CCR — Content-Addressed Recovery Store](#5.2).

**Sources:** [docs/technical/context-recovery.md:9-58](), [proxy/cmd/caveman-proxy/recovery_store.go:20-86]()

---

### 5.3 Pixel Mode, TOON & Context Packing

For multimodal and dense contexts, the engine provides auxiliary rendering paths. Pixel mode (`engine/pixel`) transforms dense logs or text into grayscale PNG images via glyph atlases for vision models [engine/CLAUDE.md:22](). The TOON re-encoder offers strict structural JSON representations, while `contextwindow.Pack()` handles deterministic token-budget packing [engine/CLAUDE.md:15,24]().

For details on provider transforms, re-encodings, and eval fixtures, see [Pixel Mode, TOON & Context Packing](#5.3).

**Sources:** [engine/CLAUDE.md:15-24](), [docs/technical/engine.md:65-68]()

---

### 5.4 MCP Servers & Recovery Tools

The engine capabilities are exposed to agent toolchains through Model Context Protocol (MCP) servers and translation proxies. The `caveman-mcp` server exposes direct retrieval tools (`caveman_retrieve`, stats), while proxy stdio packages like `caveman-shrink` compress upstream tool declarations.

For deployment patterns, tool contracts, and integration topologies, see [MCP Servers & Recovery Tools](#5.4).

**Sources:** [engine/CLAUDE.md:4-5](), [docs/technical/engine.md:114-115]()

---

### Execution Topology

The sequence below illustrates how an external runner or proxy invokes the engine pipeline during a context transmission cycle.

```mermaid
sequenceDiagram
    participant Caller as "Runtime Caller (Proxy/CLI)"
    participant EngineCore as "engine.Engine"
    participant Classifier as "engine.Detect()"
    participant Store as "ccr.Store"

    Caller->>EngineCore: Compress(InputBytes, Options)
    EngineCore->>Classifier: Detect(InputBytes)
    Classifier-->>EngineCore: ContentType (e.g., TypeJSON, TypeLog)
    EngineCore->>EngineCore: Select Compressor & Transform
    EngineCore->>Store: Put(OriginalBytes)
    Store-->>EngineCore: Recovery Handle (ccr_...)
    EngineCore-->>Caller: Compact Output + Recovery Handle
```
**Sources:** [docs/technical/engine.md:13-43](), [docs/technical/context-recovery.md:9-38]()

---

