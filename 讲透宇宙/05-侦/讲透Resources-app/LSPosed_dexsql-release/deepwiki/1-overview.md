<!-- source: DeepWiki mcp.deepwiki.com · repo LSPosed/dexsql-release · page 1 Overview · fetched 2026-11-16 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LICENSE](LICENSE)
- [README.md](README.md)
- [README.zh-CN.md](README.zh-CN.md)

</details>



DexSQL is a high-performance SQL query engine and Model Context Protocol (MCP) server designed for direct inspection and analysis of Android application packages (`.apk`) and Dalvik Executable (`.dext`) files [README.md:7-19](). By exposing classes, methods, strings, and call graph edges as relational tables, DexSQL enables automated agents and developers to execute complex structural queries with minimal latency and memory overhead [README.md:13-17]().

This release repository (`https://github.com/LSPosed/dexsql-release`) aggregates precompiled binaries, distribution metadata, agent skills, benchmark harnesses, performance reports, and release automation scripts.

Diagram: High-level architecture of DexSQL and client interactions.
```mermaid
flowchart LR
    A["AI client"] -->|stdio MCP| D["dexsql"]
    D --> F["APK / DEX"]
    A -->|stdio MCP| P["JADX-MCP"]
    P -->|HTTP| J["JADX GUI"]
    J --> F
```
Sources: [README.md:21-28]()

---

## 1.1. Repository Layout & Licensing

The repository structure isolates compiled binaries, release configurations, agent skills in `skills/`, and evaluation harness code in `benchmarks/` [README.md:11](). Software components are governed by distinct legal frameworks: the core binary is proprietary under the **DexSQL Binary License 1.0**, while auxiliary public materials (documentation, skills, benchmarks) are licensed under the **MIT License** via `LICENSE-AUXILIARY` [LICENSE:1-25](). Third-party notices can be programmatically inspected or exported using `dexsql extract licenses` [LICENSE:92-95]().

For details on directory organization, licensing terms, and license extraction commands, see [Repository Layout & Licensing](#1.1).

Sources: [README.md:11](), [LICENSE:1-141]()

---

## 1.2. Localized Documentation (zh-CN)

To support global users and developers, core documentation is maintained in both English (`README.md`) and Simplified Chinese (`README.zh-CN.md`) [README.md:5](). These localized files maintain structural parity regarding usage instructions, MCP integration guides, architecture overviews, and benchmark performance summaries [README.md:5-111](), [README.zh-CN.md:5-114]().

For details on translation parity, terminology conventions, and localization upkeep, see [Localized Documentation (zh-CN)](#1.2).

Sources: [README.md:1-5](), [README.zh-CN.md:1-5]()

---

