<!-- source: DeepWiki mcp.deepwiki.com · repo darbra/awesome-ai-reverse · page 3 Tool Categories · fetched 2026-11-16 -->

# 3. Tool Categories

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



This page serves as a high-level summary of the four core catalog domains featured in the Awesome AI Reverse Engineering repository [README.md:17-35](). By integrating Large Language Models (LLMs) with specialized Model Context Protocol (MCP) servers, agent skills, and workflow plugins [README.md:17-26](), these categories bridge natural language agent queries to specialized reverse engineering execution environments. 

For comprehensive breakdowns of specific tools, architectures, and implementation workflows, refer to the individual child pages linked below.

---

## 3.1 JavaScript Reverse Engineering

The JavaScript Reverse Engineering domain covers tools that assist AI agents in runtime hooking, script deobfuscation, Webpack module identification, and browser protocol analysis [README.md:38-41](). These entries leverage Chrome DevTools Protocol (CDP), custom AST transformers, and environment patching to let LLMs observe, manipulate, and replay complex web applications [README.md:44-54]().

Key projects cataloged in this domain include `jshookmcp`, `JS Reverse MCP`, `reverse-skill`, `ruishu-mcp`, and `MiniApp CDP MCP` [README.md:44-53](). These tools allow agents to execute runtime diagnostics, unpack JavaScript Virtual Machines (JSVMP), and neutralize WAF protections like Ruishu [README.md:49-51]().

For detailed cataloging and deep technical analysis of JavaScript-focused entries, see [JavaScript Reverse Engineering](#3.1).

### Diagram: Natural Language Space to JS RE Code Entities

```mermaid
graph TD
    sub5[""Natural Language Prompt (e.g., "Bypass Ruishu WAF and hook crypto")""] -->|Parsed by LLM| sub6[""MCP Client (Claude / Cursor)""]
    sub6 -->|JSON-RPC via CDP| sub7[""jshookmcp / ruishu-mcp Server""]
    sub7 -->|Executes Hooks| sub8[""Target Browser Runtime (window._sufe / AST Reconstructor)""]

    sub5 -.-> sub8

    classDef default fill:none,stroke:#000,stroke-width:1px;
```
Sources: [README.md:44-55]()

---

## 3.2 Binary and Native Reverse Engineering

The Binary and Native Reverse Engineering domain focuses on AI integrations for professional reverse engineering suites such as IDA Pro, Ghidra, and Binary Ninja [README.md:56-59](). These integrations expose decompiler ASTs, control-flow graphs, and disassembly views directly to LLM clients, enabling autonomous binary analysis, vulnerability hunting, and vibe-reversing workflows [README.md:62-70]().

Cataloged entries include `IDA-NO-MCP`, `IDA Pro MCP`, `GhidraMCP`, `Binary Ninja MCP`, and agentic frameworks like `Rikugan` and `Seep-Reverse-Lab` [README.md:62-70](). These tools bridge natural language interaction models with headless or GUI-attached binary analysis backends.

For detailed architectures, plugin designs, and execution models, see [Binary and Native Reverse Engineering](#3.2).

### Diagram: Natural Language Space to Binary RE Code Entities

```mermaid
graph TD
    sub9[""Natural Language Prompt (e.g., "Analyze function at 0x401000 in Ghidra")""] -->|Agent Reasoning| sub10[""MCP Client""]
    sub10 -->|RPC Bridge| sub11[""GhidraMCP / Binary Ninja MCP""]
    sub11 -->|Java/Python API Call| sub12[""DecompilerInterface / HighFunction API""]

    sub9 -.-> sub12

    classDef default fill:none,stroke:#000,stroke-width:1px;
```
Sources: [README.md:62-71]()

---

## 3.3 Android and iOS Security Analysis

The Android and iOS Security Analysis domain aggregates tools for mobile application decompilation, dynamic instrumentation, device management, and API extraction [README.md:72-75](). These entries enable AI agents to inspect APK/AAR structures, inject Frida hooks, manage physical or emulated devices via ADB, and capture application traffic [README.md:78-86]().

Key projects include `apk-reverse`, `JADX-AI-MCP`, `Frida MCP Server`, `ADB MCP Server`, and `iOS MCP` [README.md:78-84](). Together, they provide a unified pipeline for mobile vulnerability research, reverse engineering orchestration, and CTF analysis.

For deep-dive documentation on mobile instrumentation and device orchestration, see [Android and iOS Security Analysis](#3.3).

---

## 3.4 Browser Automation and Traffic Analysis

The Browser Automation and Traffic Analysis domain centers on anti-detection browsers, custom automation wrappers, and proxy inspection tools [README.md:89-92](). These tools allow LLM agents to operate stealthily in browser environments while recording, replaying, and analyzing network traffic patterns [README.md:95-101]().

Prominent projects cataloged here include `DrissionPage MCP`, `Camoufox MCP Server`, `Charles MCP Server`, `Anything Analyzer`, and `patchright-mcp` [README.md:95-100](). They help bridge the gap between frontend protocol analysis and automated traffic interception.

For a comprehensive evaluation of anti-detection browsers and traffic tooling, see [Browser Automation and Traffic Analysis](#3.4).

---

Sources: [README.md:1-102]()

---

