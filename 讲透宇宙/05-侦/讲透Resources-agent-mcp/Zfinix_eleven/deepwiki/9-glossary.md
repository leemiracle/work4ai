<!-- source: DeepWiki mcp.deepwiki.com · repo Zfinix/eleven · page 9 Glossary · fetched 2026-11-16 -->

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [README_ar.md](README_ar.md)
- [README_de.md](README_de.md)
- [README_es.md](README_es.md)
- [README_fa.md](README_fa.md)
- [README_fr.md](README_fr.md)
- [README_id.md](README_id.md)
- [README_it.md](README_it.md)
- [README_ja.md](README_ja.md)
- [README_ko.md](README_ko.md)
- [README_pl.md](README_pl.md)
- [app/src/agents/goals.ts](app/src/agents/goals.ts)
- [app/src/agents/session.ts](app/src/agents/session.ts)
- [app/src/chat/useThread.ts](app/src/chat/useThread.ts)
- [app/src/engine/binaryInfo.ts](app/src/engine/binaryInfo.ts)
- [app/src/engine/rea.ts](app/src/engine/rea.ts)
- [app/src/settings/catalog.ts](app/src/settings/catalog.ts)
- [app/src/settings/store.ts](app/src/settings/store.ts)
- [app/src/workbench/arrange.ts](app/src/workbench/arrange.ts)
- [app/src/workbench/export.ts](app/src/workbench/export.ts)
- [app/src/workbench/sidebar/SourceFiles.tsx](app/src/workbench/sidebar/SourceFiles.tsx)
- [app/src/workbench/sidebar/SourceRows.tsx](app/src/workbench/sidebar/SourceRows.tsx)
- [app/src/workbench/sidebar/parts.tsx](app/src/workbench/sidebar/parts.tsx)
- [app/src/workbench/sources.ts](app/src/workbench/sources.ts)
- [app/tests/agent-families.test.ts](app/tests/agent-families.test.ts)
- [app/tests/arrange.live.test.tsx](app/tests/arrange.live.test.tsx)
- [app/tests/arrange.test.ts](app/tests/arrange.test.ts)
- [app/tests/goals.test.ts](app/tests/goals.test.ts)
- [app/tests/rea-analysis-cache.test.ts](app/tests/rea-analysis-cache.test.ts)
- [app/tests/rea-objc.test.ts](app/tests/rea-objc.test.ts)
- [app/tests/rea-open.test.ts](app/tests/rea-open.test.ts)
- [docs/mcp-tools.md](docs/mcp-tools.md)
- [docs/skills.md](docs/skills.md)

</details>



## Purpose and Scope

This page provides technical definitions and implementation details for Eleven-specific subsystems, protocols, engine bridges, and workspace primitives. Each term is mapped to its underlying code implementation, data structures, and architectural role within the codebase.

Sources: `README.md:24-45`(), `app/src/engine/rea.ts:37-61`()

---

## Core Engine & Protocol Terms

### ACP (Agent Client Protocol)
The standardized communication protocol used by Eleven to interface with external AI coding assistants (such as Claude, Codex, Cursor, or custom agents) [README.md:24-30](). Implemented via the SDK adapter layer, ACP handles session lifecycle, streaming token buffers, and user permission hooks.
- **Key Implementation:** `app/src/agents/session.ts` [app/src/agents/session.ts:1-7]()

### MCP (Model Context Protocol)
A protocol utilized by Eleven to expose internal reverse-engineering capabilities, project state, and tools to connected agents [README.md:24-27](). Eleven acts as both an MCP client (connecting to REA and custom tool servers) and an MCP server (`ELEVEN_SERVER`) exposing workspace manipulation tools [app/src/agents/session.ts:36-40]().
- **Key Implementation:** `app/src/agents/session.ts` [app/src/agents/session.ts:36-105]()

### REA (Reverse Engineering Adapter)
The intermediate Node.js/TypeScript bridge process (`rea`) that wraps static analysis suites—principally Ghidra—and exposes them over standard input/output via MCP [README.md:26](), [app/src/engine/rea.ts:1-61](). REA manages binary parsing, multi-timeout limits, memory bounds (`GHIDRA_MAXMEM`), and decompiler worker pools.
- **Key Implementation:** `app/src/engine/rea.ts` [app/src/engine/rea.ts:1-121]()

### GPUIX
The high-performance rendering bridge (`@gpuix/react`) that maps React component trees directly onto Rust's GPU-accelerated GPUI framework, powering Eleven's native desktop UI window management [README.md:26]().
- **Key Implementation:** external dependency referenced across UI and window bootstrap sequences.

### Ghidra
The primary heavy-weight static analysis and decompilation engine used by Eleven [README.md:26](). It is invoked via REA to parse Mach-O, ELF, and PE binaries, perform deep graph analysis, and generate C-like pseudocode.
- **Key Implementation:** `app/src/engine/rea.ts` [app/src/engine/rea.ts:23-52]()

### Rizin
An alternative, lightweight binary analysis backend used when fast target ingestion (opening files in seconds) is prioritized over deep Ghidra pseudocode analysis [README.md:26]().
- **Key Implementation:** `app/src/chat/useThread.ts` [app/src/chat/useThread.ts:123-131]()

### JADX
The external analysis backend utilized for parsing Android applications (APK, DEX, and split bundles) to extract Java source trees, smali instructions, manifest configurations, and resource strings [README.md:25](), [app/src/chat/useThread.ts:19]().
- **Key Implementation:** `app/src/engine/jadx.ts`

Sources: `README.md:24-27`(), `app/src/engine/rea.ts:1-121`(), `app/src/agents/session.ts:36-105`()

---

### Protocol & Engine Stack

```mermaid
graph TD
    UI["GPUIX React Layer"] --> Thread["useThread.ts"]
    Thread --> ACP["ACP Agent Session"]
    Thread --> MCPServer["Eleven MCP Server"]
    ACP --> REA["REA Process Bridge"]
    REA --> Ghidra["Ghidra Engine"]
    REA --> Rizin["Rizin Engine"]
    REA --> Jadx["JADX Engine"]
    
    subg["Code Entity Space"]
    Ghidra --> Opened["Opened Target Model"]
    Rizin --> Opened
    Jadx --> Opened
    end
```
Sources: `README.md:24-27`(), `app/src/agents/session.ts:36-105`(), `app/src/engine/rea.ts:53-61`()

---

## Workspace & Analysis Entities

### Dossier
The local compilation and analysis cache directory structured around a binary's cryptographic hash (`sha256`) where REA, Ghidra analysis files, and decompress logs are stored [app/src/engine/rea.ts:107-115]().

### Target
The data model representing an open file input entity. Targets can be native binaries, multi-architecture slices, GPU compute kernels, or machine learning model files [README.md:24-39]().
- **Key Implementation:** `app/src/engine/target.ts` [app/src/engine/target.ts:1-25]()

### Workbench
The core multi-pane analytical workspace housing the function listings, source reconstruction views, control-flow graphs, and interactive debuggers [README.md:28-43]().
- **Key Implementation:** `app/src/workbench/` directory composition.

### Arrangement / Placement
The automated layout pipeline that maps reverse-engineered binary functions back to their original source files (`ArrangedFile`) using embedded debug paths, type hierarchies, and LLM-assisted semantic grouping [README.md:36](), [app/src/workbench/arrange.ts:13-40]().
- **Key Implementation:** `app/src/workbench/arrange.ts` [app/src/workbench/arrange.ts:13-146]()

### .eleven Project
The serialized project container file format holding chat histories, agent definitions, renames, bookmarks, notes, and user patches [README.md:40](). Nothing is written to disk until explicitly saved.
- **Key Implementation:** `app/src/engine/project.ts`

### Slice
A specific architecture-targeted binary extracted from a universal/fat binary file (such as Mach-O universal binaries or split APK bundles) [app/src/chat/useThread.ts:73]().
- **Key Implementation:** `app/src/engine/binaryInfo.ts`

### Walk / CFG Walk
The control-flow graph traversal subsystem used to trace basic blocks, branch conditions, and instruction execution sequences within functions [README.md:34]().
- **Key Implementation:** `app/src/workbench/` graph modules.

### Kernel
A specialized GPU compute program (CUDA PTX, HIP metadata, or Metal shader) loaded for instruction inspection, register analysis, and cross-language rewriting [README.md:38]().
- **Key Implementation:** `app/src/gpu/trace.ts`

Sources: `README.md:24-40`(), `app/src/engine/rea.ts:107-115`(), `app/src/workbench/arrange.ts:13-146`()

---

### Workbench Arrangement Pipeline

```mermaid
graph TD
    LoadProg["loadProgram.ts"] --> ParseStrings["Parse Binary Strings"]
    ParseStrings --> SrcFiles["sourceFiles.ts"]
    SrcFiles --> ArrangeEv["arrangeFromEvidence()"]
    ArrangeEv --> PlacementEval{"Placement Type"}
    PlacementEval -->|Exact Path| Exact["exact (Placement)"]
    PlacementEval -->|Type Match| Neighbour["neighbour (Placement)"]
    PlacementEval -->|Agent Inference| Guess["guess (Placement)"]
    Exact --> Arranged["Arrangement Result"]
    Neighbour --> Arranged
    Guess --> Arranged
```
Sources: `app/src/workbench/arrange.ts:13-146`(), `app/src/workbench/sources.ts:1-35`()

---

## Agent Coordination & UI State Terms

### Playbook (Skills)
Pre-packaged markdown documentation and skill definitions (`SKILL.md`) located in `app/skills` that guide agents through standard reverse-engineering tasks such as `"first-look"`, `"explain-function"`, and `"name-functions"` [README.md:44](), [app/src/settings/catalog.ts:130-136]().
- **Key Implementation:** `app/src/skills/load.ts` [app/src/skills/load.ts:1-20]()

### Keymap
The configuration subsystem allowing users to map IDE shortcut profiles (such as Hopper keys, VS Code, or custom overrides) over Eleven's command registry [app/src/settings/store.ts:67-68]().
- **Key Implementation:** `app/src/keys/keymaps.ts`

### Permission Preset
Pre-defined security matrices (`careful`, `balanced`, `free`) controlling what actions connected agents can perform autonomously (e.g., `read`, `view`, `rename`, `notes`, `patch`, `gpu`, `debug`, `shell`) [app/src/settings/store.ts:21-36]().
- **Key Implementation:** `app/src/settings/store.ts` [app/src/settings/store.ts:21-36]()

Sources: `app/src/settings/catalog.ts:130-136`(), `app/src/settings/store.ts:21-36`()