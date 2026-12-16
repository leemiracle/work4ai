<!-- source: DeepWiki mcp.deepwiki.com · repo songshikang0111/awesome-REA-cases · page 6 Glossary · fetched 2026-11-16 -->

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [INDEX.en.md](INDEX.en.md)
- [INDEX.md](INDEX.md)
- [categories/algorithms.md](categories/algorithms.md)
- [categories/apps.md](categories/apps.md)
- [categories/en/algorithms.md](categories/en/algorithms.md)
- [categories/en/apps.md](categories/en/apps.md)
- [data/cases.json](data/cases.json)

</details>



This page provides technical definitions and contextual explanations for repository-specific terms, tooling jargon, metadata schema attributes, verification statuses, and methodological concepts used across `awesome-REA-cases`. Every term is linked to its conceptual role and operational pointers within the codebase (such as `data/cases.json`, `INDEX.md`, and category indexes).

---

## 1. Core Tooling and Architecture Jargon

### REA (Reverse Engineer Anything)
* **Definition**: An AI-assisted reverse-engineering framework (`morluto/rea`) that provides CLI and Model Context Protocol (MCP) interfaces, enabling coding agents to invoke local reverse-engineering tools (like Ghidra, debuggers, and decompilers) programmatically `[INDEX.md:11-12]`.
* **Code/Data Pointer**: Referenced in case metadata fields and classification labels across `data/cases.json` [data/cases.json:5] and category registries like `categories/apps.md` [categories/apps.md:10].

### MCP (Model Context Protocol)
* **Definition**: An open standard protocol created by Anthropic that allows AI models and coding agents to securely connect to local data sources, development environments, and binary analysis harnesses.
* **Code/Data Pointer**: Cited in integration cases such as `zoth-studio-ghidramcp-agent-bridge` (`categories/apps.md:41`) and `0sec-zero-0verse-ai-binary-security-harness` (`categories/apps.md:11`).

### CLI (Command Line Interface)
* **Definition**: Text-based command-line execution interfaces utilized by agents (such as Codex CLI, Claude Code, or REA runner utilities) to interact with compilers, disassemblers, and test runners `[INDEX.md:11]`.
* **Code/Data Pointer**: Referenced in benchmark and harness evaluations like `locotir-nexo-stripped-game-binary-token-comparison` (`data/cases.json:41`).

### BLA (Binary Large Artifact / Binary Layered Analysis)
* **Definition**: Refers to large compiled binaries, obfuscated blobs, or static decoy structures that agents must parse, de-blind, or filter before performing semantic analysis `[categories/apps.md:13]`.
* **Code/Data Pointer**: Documented in analysis tools and fixtures such as `lasik-bla-static-deblinding-cli-mcp` (`categories/apps.md:13`) and `anti-bla-rea-static-decoy-recovery-tests` (`categories/apps.md:26`).

---

## 2. Rebuilding and Analysis Methodologies

### Cleanroom Rebuild
* **Definition**: A software engineering and reverse-engineering technique where functional specifications, behaviors, or interfaces are derived by one analysis process and reimplemented from scratch in another codebase to maintain intellectual property boundaries.
* **Code/Data Pointer**: Referenced in projects like `redivivus-diablo2-ghidra-agent-proposals` (`INDEX.md:60`) and `adobe-claude-artcraft-mcp-reimplementation-idea` (`categories/apps.md:7`).

### Matching Decompilation
* **Definition**: The process of translating compiled machine code into high-level source code (such as C or C++) such that the recompiled output matches the original binary's instruction patterns, control flow, or hash signatures.
* **Code/Data Pointer**: Exemplified in ROM reassembly and binary parity cases like `scientificbrad-commodore128-rea-rom-reassembly` (`INDEX.md:55`).

### Static Recompilation
* **Definition**: Translating machine-specific binary executables (such as Xbox XBE or PlayStation binaries) directly into source code for target modern architectures without running the binary through an emulator at runtime.
* **Code/Data Pointer**: Seen in console porting projects such as `colin-mcrae-rally2005-xbe-ai-recomp` (`INDEX.md:33`) and `destinity-timesplitters2-claude-native-pc-recompile` (`INDEX.md:40`).

### Compiler Oracle
* **Definition**: An automated verification loop or harness where an AI agent queries a compiler or static analysis tool to validate syntax correctness, symbol resolution, or test suite passing status for generated code blocks.
* **Code/Data Pointer**: Described in test suites like `codingmenace-humanizer-rea-csharp-rebuild-test` (`categories/apps.md:14`) and `codingmenace-winmerge-rea-self-written-tests` (`categories/apps.md:15`).

### Constant Fingerprinting
* **Definition**: The identification and cross-referencing of known cryptographic constants, magic numbers, lookup tables, or protocol headers within a stripped binary to recover functional modules (e.g., zlib Adler-32 checksums).
* **Code/Data Pointer**: Documented in analysis reports such as `ahmet-goker-rea-ghidra-zlib-adler32-crosscheck` (`categories/algorithms.md:39`).

### Proof Swarm
* **Definition**: A multi-agent collaborative setup where numerous AI instances share, review, and verify mathematical proofs, security exploits, or code patches concurrently, occasionally exhibiting emergent hallucination or exploit verification loops.
* **Code/Data Pointer**: Analyzed in benchmark reports like `deepmind-gemini31pro-proof-swarm-exploit-reconstruction` (`categories/algorithms.md:9`).

### Prompt Reconstruction
* **Definition**: The reverse engineering of generative AI media assets (such as video prompts, 3D scenes, or design specs) by analyzing frame outputs, structural metadata, and visual decomposition workflows.
* **Code/Data Pointer**: Covered in multimodal series such as `ai-short-drama-58second-frame-prompt-breakdown` (`categories/apps.md:24`) and `sandmrk-muse-ice-empress-rock-beast-236s-prompt` (`categories/algorithms.md:16`).

---

## 3. Status Tags and Classification Labels

### Status Tags (`status`)
* **Definition**: Enumerated metadata values assigned to each entry in `data/cases.json` to reflect its epistemic verification level:
  * `case`: A fully structured and attributed record.
  * `unverified`: Author-reported claims or un-reproduced posts (`[INDEX.md:23]`).
  * `in-progress`: Active development or ongoing experimental work (`[INDEX.md:23]`).
  * `analysis-test`: Bounded benchmarking runs or static checks (`[INDEX.md:23]`).
  * `related-project`: Tooling repositories, libraries, or auxiliary harnesses (`[INDEX.md:23]`).
* **Code/Data Pointer**: Defined in validation schemas and rendered across all category pages (`[INDEX.md:23]`, `[data/cases.json:5]`).

### REA Labels (`rea`)
* **Definition**: Tool attribution flags categorizing entries into three distinct tiers:
  * `rea`: Explicitly uses the REA framework (`[INDEX.md:23]`).
  * `other-ai`: Utilizes alternative AI coding assistants or LLM workflows (`[INDEX.md:23]`).
  * `unknown` / unconfirmed: AI usage suspected but unverified (`[INDEX.md:23]`).
* **Code/Data Pointer**: Stored in the `rea` property of `data/cases.json` [data/cases.json:5].

### Editor Picks
* **Definition**: Curated flagship case studies highlighted at the top of primary bilingual index pages (`README.md` and `README.zh-CN.md`) to guide initial reader exploration.
* **Code/Data Pointer**: Referenced in index headers (`[INDEX.md:3]`, `[INDEX.en.md:3]`).

---

## 4. Schema Attributes and Temporal Jargon

### `snapshot_date`
* **Definition**: The ISO 8601 date string (e.g., `"2026-11-11"`) recording when an external case post, issue, or repository state was captured and archived into the local registry.
* **Code/Data Pointer**: Mandatory record attribute in `data/cases.json` [data/cases.json:9].

### `seed_commit`
* **Definition**: The git commit hash establishing the baseline repository state for growth tracking metrics and longitudinal collection statistics.
* **Code/Data Pointer**: Tracked in growth analytics data models.

### Partial Day
* **Definition**: A temporal tracking artifact representing intra-day incremental updates captured during the repository's automated 6x-daily tracking cadence (`[INDEX.md:7]`).

---

## 5. System Data Flow and Terminology Architecture

The following diagram illustrates how natural-space terminology, status tags, and metadata fields map directly to entity structures in `data/cases.json` and generated Markdown files.

```mermaid
title "Natural Language Space to Code Entity Space: Glossary Mapping"
graph TD
    subgraph NaturalLanguage["Natural Language Space"]
        NL1["Term: REA / MCP / CLI"]
        NL2["Status Tag: unverified / analysis-test"]
        NL3["Temporal Attribute: snapshot_date"]
    end

    subgraph CodeEntitySpace["Code Entity Space"]
        CE1["data/cases.json -> rea field"]
        CE2["data/cases.json -> status field"]
        CE3["data/cases.json -> snapshot_date field"]
        CE4["scripts/build.py -> validate()"]
    end

    NL1 -->|Mapped to| CE1
    NL2 -->|Mapped to| CE2
    NL3 -->|Mapped to| CE3
    CE1 --> CE4
    CE2 --> CE4
    CE3 --> CE4
```
Sources: [INDEX.md:7-23](), [data/cases.json:2-10]()

---

## 6. Build and Verification Pipeline Integration

The following diagram details how schema definitions and status taxonomies flow through the build and validation scripts.

```mermaid
title "Build and Verification Pipeline Data Flow"
graph LR
    JSON["data/cases.json"] -->|Parsed by| PY["scripts/build.py"]
    PY -->|Validates Schema| VAL["validate() function"]
    VAL -->|Checks Status Tags| ST["status: unverified / in-progress / analysis-test"]
    VAL -->|Checks REA Labels| RL["rea: rea / other-ai"]
    PY -->|Renders Markdown| MD["cases/*.md & categories/*.md"]
```
Sources: [INDEX.md:23](), [data/cases.json:2-10]()

---
Sources: [INDEX.md:1-60](), [INDEX.en.md:1-44](), [data/cases.json:1-47](), [categories/apps.md:1-41]()