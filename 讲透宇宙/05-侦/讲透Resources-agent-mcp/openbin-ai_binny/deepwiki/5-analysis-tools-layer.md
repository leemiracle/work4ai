<!-- source: DeepWiki mcp.deepwiki.com · repo openbin-ai/binny · page 5 Analysis Tools Layer · fetched 2026-11-16 -->

# Analysis Tools Layer

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [internal/tools/read.go](internal/tools/read.go)
- [internal/tools/tools.go](internal/tools/tools.go)

</details>



The Analysis Tools Layer bridges the agent loop and the binary or source analysis assets (either local stores or OpenBIN backend endpoints) [internal/tools/tools.go:1-10](). It exposes deterministic read and search functions that the LLM model can invoke via tool calls [internal/tools/tools.go:21-29](). The layer handles input parsing, sample switching, caching, and output restriction to prevent context window saturation [internal/tools/read.go:16-24]().

---

## Toolbox and State Management

The central orchestrator for read operations is the `Toolbox` struct, defined in `internal/tools/read.go` [internal/tools/read.go:34-56](). The `Toolbox` maintains references to the active backend client (`api.Client`) and project (`api.Project`), alongside lazily loaded binary analysis blobs and file trees [internal/tools/read.go:34-56](). 

Output size is strictly controlled via package-level constants to ensure tool outputs remain concise summaries rather than massive data dumps [internal/tools/read.go:16-24]():
- `maxListItems = 200` [internal/tools/read.go:20]()
- `maxSearchHits = 60` [internal/tools/read.go:21]()
- `maxDecompChars = 12000` [internal/tools/read.go:22]()
- `maxFileChars = 20000` [internal/tools/read.go:23]()

`Toolbox` manages sample selection via `SwitchSample` and `ResolveSample`, allowing the agent to analyze extra samples attached to a project [internal/tools/read.go:72-190]().

```mermaid
graph TD
    A["LLM Tool Request"] --> B["Registry.Run internal/tools/tools.go:75-85"]
    B --> C["Tool.Handler internal/tools/read.go"]
    C --> D["Toolbox.analysisBlob internal/tools/read.go:113-158"]
    D --> E{"Project Kind"}
    E -->|KindBIN| F["store.Blob / store.RemoteBlob"]
    E -->|Other| G["File / Source Tree Access"]

    classDef default font-family:monospace;
```
*Diagram 1: Natural Language Space to Code Entity Space mapping tool requests to `Toolbox` and `Registry` execution paths.*

Sources: `internal/tools/read.go:16-158`, `internal/tools/tools.go:75-85`

---

## Tool Registry and Execution Flow

Tools are registered in an ordered, name-addressed `Registry` structure implemented in `internal/tools/tools.go` [internal/tools/tools.go:31-35](). Each `Tool` pairs an LLM-facing definition (`llm.Tool`) containing its JSON schema with a Go execution `Handler` [internal/tools/tools.go:25-29](). 

The `Registry.Run` method executes tool handlers safely, catching execution errors and formatting them as tool result strings rather than crashing the session [internal/tools/tools.go:75-85](). Helper functions such as `Obj`, `StrProp`, and `ArrProp` simplify schema construction for agent-facing parameters [internal/tools/tools.go:90-114]().

```mermaid
graph TD
    A["json.RawMessage input"] --> B["Registry.Run internal/tools/tools.go:75-85"]
    B --> C["Lookup in byName map"]
    C --> D["Handler execution"]
    D --> E{"Error Occurred?"}
    E -->|Yes| F["Return formatted error string isError=true"]
    E -->|No| G["Return output string isError=false"]

    classDef default font-family:monospace;
```
*Diagram 2: Tool execution flow and error recovery within `Registry`.*

Sources: `internal/tools/tools.go:31-85`, `internal/tools/tools.go:90-114`

---

## Child Pages & Detailed Topics

For deeper technical details on specific tool subsets and performance mechanisms, refer to the following child pages:

- [Binary Read & Reachability Tools](#5.1) — Explores functions, decompiled code fetching, string searches, imports/exports, symbol tables, sample switching, and reachability validation.
- [Android & Source Tools](#5.2) — Covers manifest parsing, exported component enumeration, code searching, source tree fetching, and local source access.
- [Tool Result Caching](#5.3) — Details cache key structures, read-through caching layers, and the reuse of expensive analysis outputs across agent steps.

Sources: `internal/tools/read.go:34-110`, `internal/tools/tools.go:25-85`

---

