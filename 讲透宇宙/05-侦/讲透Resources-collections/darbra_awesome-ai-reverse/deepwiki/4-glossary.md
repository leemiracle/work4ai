<!-- source: DeepWiki mcp.deepwiki.com · repo darbra/awesome-ai-reverse · page 4 Glossary · fetched 2026-11-16 -->

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



## Purpose and Scope

This page defines the core technical terms, protocols, frameworks, and reverse-engineering concepts referenced across the `awesome-ai-reverse` catalog. Each entry provides a rigorous technical definition, its implementation role in AI-driven reverse engineering workflows, and specific pointer references to the repository's catalog (`README.md`).

Sources: `README.md:1-106`

---

## Core Protocol & Architecture Terms

### Model Context Protocol (MCP)
An open standard created to connect LLM clients (such as Claude, Cursor, or Codex) to external data sources and tools via a standardized client-server topology. In this catalog, MCP servers expose reverse engineering capabilities (e.g., browser automation, debugger controls, decompilers) directly to AI models.
- **README Pointer**: `[README.md:19-25]()`

### Chrome DevTools Protocol (CDP)
A low-level debugging and inspection protocol used to communicate with Chromium-based browsers, WebViews, and desktop runtimes. It enables runtime inspection, network monitoring, performance profiling, and JavaScript execution.
- **README Pointer**: `[README.md:44-53]()`

### Agent Skill
A modular, task-oriented execution specification or script bundle (often structured for Codex, Claude Code, or custom agent frameworks) that encapsulates domain logic, multi-step workflows, and tool invocations for specialized reverse engineering operations.
- **README Pointer**: `[README.md:19-54]()`

### JSRPC
JavaScript Remote Procedure Call. A bridging technique that injects a WebSocket or HTTP server into a browser context, allowing external scripts or agent tools to remotely invoke cryptographic functions, encryption algorithms, or obfuscated methods exposed inside the target page.
- **README Pointer**: `[README.md:47-47]()`

### Headless
A browser automation execution mode running without a graphical user interface (GUI). Headless browsers run faster and consume fewer resources but require sophisticated stealth patches (e.g., modifying `navigator.webdriver`) to evade automated bot detection.
- **README Pointer**: `[README.md:95-96]()`

Sources: `README.md:19-54`, `README.md:95-96`

---

## Analysis & Deobfuscation Terms

### Abstract Syntax Tree (AST)
A tree representation of the syntactic structure of source code. In JavaScript reverse engineering, AST transformation tools parse, query, and mutate code structure to eliminate dead code, resolve constant folding, and reverse custom packers.
- **README Pointer**: `[README.md:44-50]()`

### Source Map
A mapping file that relates minified or compiled JavaScript/TypeScript code back to its original source files, allowing developers and reverse engineers to read original function names, variable scopes, and module structures.
- **README Pointer**: `[README.md:44-44]()`

### WebAssembly (WASM)
A binary instruction format designed for a stack-based virtual machine, commonly used to execute high-performance cryptographic or logic modules in web browsers. Reverse engineers analyze WASM binaries via decompilation toolchains and runtime instrumentation.
- **README Pointer**: `[README.md:44-49]()`

### Webpack
A popular JavaScript module bundler that wraps application source files into a custom module loading wrapper (`webpackChunk`). Reverse analysis requires parsing the module manifest and extracting modules into discrete files.
- **README Pointer**: `[README.md:49-49]()`

### JavaScript Virtual Machine Protection (JSVMP)
A software protection technique that compiles JavaScript source code into a custom, proprietary bytecode format executed by a custom interpreter loop written in JavaScript, heavily complicating static analysis.
- **README Pointer**: `[README.md:49-49]()`

### Virtual Machine Protection (VMP)
A generalized software protection mechanism (common in native and binary reverse engineering) that virtualizes native instruction sets into a proprietary custom bytecode architecture to thwart disassemblers.
- **README Pointer**: `[README.md:58-70]()`

Sources: `README.md:44-50`, `README.md:58-70`

---

## Security, WAF, & Environment Terms

### Web Application Firewall (WAF) / Ruishu (瑞数)
An enterprise-grade anti-bot and security protection system (notably Ruishu) that injects dynamic hook-based JavaScript anti-debugging traps, cookie generators, and challenge-response validation logic to block automated scrapers.
- **README Pointer**: `[README.md:51-51]()`

### Environment Patching (补环境)
The practice of mocking missing browser DOM/BOM global objects (`window`, `document`, `navigator`, `location`, `canvas`) in a headless Node.js or Python runtime so that complex web browser algorithms and signature functions can execute locally outside a real browser.
- **README Pointer**: `[README.md:50-52]()`

### autoDecoder
An automated pipeline or script collection used to intercept, decode, and extract encrypted payloads, dynamic parameters, or protocol responses discovered during traffic analysis.
- **README Pointer**: `[README.md:47-47]()`

### CWE-602 (Client-Side Enforcement of Server-Side Security)
A vulnerability class where critical security decisions (such as authorization checks, validation logic, or permission gating) are executed solely on the client side, making them vulnerable to tampering, bypass, and automated auditing.
- **README Pointer**: `[README.md:70-70]()`

Sources: `README.md:47-70`

---

## Tools & Instrumentation Terms

### Frida
A dynamic instrumentation toolkit for native apps, allowing developers and reverse engineers to inject JavaScript or Python snippets into native processes (Android, iOS, Windows, macOS) to hook functions, inspect memory, and trace execution flow.
- **README Pointer**: `[README.md:24-81]()`

### JADX
A popular open-source command-line and GUI tool for reverse engineering Android applications, converting DEX bytecode into readable Java source code.
- **README Pointer**: `[README.md:80-80]()`

### ADB (Android Debug Bridge)
A versatile command-line tool and protocol daemon that lets you communicate with, manage, and debug connected Android devices or emulators.
- **README Pointer**: `[README.md:83-83]()`

### Camoufox
A privacy-first Firefox fork engineered with advanced anti-fingerprinting and stealth capabilities designed to defeat modern browser fingerprinting defenses.
- **README Pointer**: `[README.md:46-96]()`

### Patchright
A specialized fork of Playwright/Chromium automation libraries featuring protocol-level observable side-effect fixes and anti-bot mitigation patches.
- **README Pointer**: `[README.md:100-100]()`

### Decompiler / Disassembler
Core static analysis tools (such as IDA Pro, Ghidra, and Binary Ninja) that translate machine code binaries into assembly language (disassembler) or high-level pseudo-C control flow graphs (decompiler).
- **README Pointer**: `[README.md:58-70]()`

### Hook / Dynamic Instrumentation
The technique of intercepting function calls, modifying parameters, or altering execution paths at runtime without modifying the underlying binary or source file on disk.
- **README Pointer**: `[README.md:44-81]()`

Sources: `README.md:24-84`, `README.md:100-100`

---

## Architecture Mapping

### Diagram 1: Natural Language Space to Code Entity Space: Protocol & JS Tooling
This diagram maps abstract natural-language security concepts and protocol terms to specific repository tools and implementation frameworks defined in the catalog.

```mermaid
graph TD
    NLP_MCP[""ModelContextProtocol""] --> Tool_JSHook[""jshookmcp_vmoranv""]
    NLP_MCP --> Tool_JSRev[""js-reverse-mcp_zhizhuodemao""]
    NLP_CDP[""ChromeDevToolsProtocol""] --> Tool_MiniApp[""miniapp-cdp-mcp""]
    NLP_AST[""ASTDeobfuscation""] --> Tool_ReverseSkill[""reverse-skill_715494637""]
    NLP_WAF[""RuishuWAFBypass""] --> Tool_Ruishu[""ruishu-mcp_xuange520""]
    NLP_Env[""EnvironmentPatching""] --> Tool_XBS[""xbsReverseSkill_lwjjike""]

    subgraph "Natural Language Space"
        NLP_MCP
        NLP_CDP
        NLP_AST
        NLP_WAF
        NLP_Env
    end

    subgraph "Code Entity Space"
        Tool_JSHook
        Tool_JSRev
        Tool_MiniApp
        Tool_ReverseSkill
        Tool_Ruishu
        Tool_XBS
    end
```

Sources: `README.md:19-53`

### Diagram 2: Natural Language Space to Code Entity Space: Binary & Mobile Reverse Engineering Frameworks
This diagram maps abstract vulnerability classes and binary analysis concepts to specific code repositories, disassemblers, and MCP server implementations.

```mermaid
graph TD
    NLP_Binary[""BinaryVirtualization""] --> Tool_IDA[""ida-mcp-rs_blacktop""]
    NLP_Binary --> Tool_Ghidra[""GhidraMCP_LaurieWired""]
    NLP_Binary --> Tool_BinNin[""binary_ninja_mcp_fosdickio""]
    NLP_Mobile[""AndroidInstrumentation""] --> Tool_Frida[""frida-mcp_zhizhuodemao""]
    NLP_Mobile --> Tool_JADX[""jadx-ai-mcp_zinja-coder""]
    NLP_Audit[""CWE602ClientAuthAudit""] --> Tool_Seep[""Seep-Reverse-Lab_angusdevgo""]

    subgraph "Natural Language Space"
        NLP_Binary
        NLP_Mobile
        NLP_Audit
    end

    subgraph "Code Entity Space"
        Tool_IDA
        Tool_Ghidra
        Tool_BinNin
        Tool_Frida
        Tool_JADX
        Tool_Seep
    end
```

Sources: `README.md:64-80`