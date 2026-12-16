# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



The **Awesome AI Reverse Engineering** repository (`darbra/awesome-ai-reverse`) provides a curated catalog of AI-driven reverse engineering tools, Model Context Protocol (MCP) servers, agent skills, and IDE plugins [README.md:1-20]. The core purpose is to bridge large language models (LLMs) with professional reverse engineering toolchains—such as `IDA Pro`, `Ghidra`, `Frida`, and browser debugging protocols—enabling automated and semi-automated workflows for JavaScript analysis, binary reversing, mobile security, and traffic interception [README.md:21-27].

LLM integration via MCP fundamentally transforms reverse engineering by shifting workflows from manual, high-friction interactive debugging to agent-driven analysis. Instead of manually writing scripts or navigating complex disassembler interfaces, analysts can leverage LLM clients (`Claude`, `Cursor`, `Codex`) to directly query runtime state, execute dynamic instrumentation, reconstruct abstract syntax trees (AST), and audit codebases [README.md:21-26].

Diagram: Workflow Integration Architecture
```mermaid
graph TD
    NL["NaturalLanguageSpace"] -->|PromptQuery| LLM["LLMClient"]
    LLM -->|ModelContextProtocol| MCP["MCPServerLayer"]
    
    subgraph CodeEntitySpace["Code Entity Space"]
        JS["jshookmcp"]
        Binary["GhidraMCP"]
        Mobile["frida-mcp"]
    end
    
    MCP --> JS
    MCP --> Binary
    MCP --> Mobile
```
Sources: `[README.md:17-26](), [README.md:44-83]()`

The repository is organized into four primary technical domains, structured as categorized markdown tables within the root `README.md`: JavaScript Reverse Engineering, Binary and Native Reverse Engineering, Android/iOS Security Analysis, and Browser Automation/Traffic Analysis [README.md:29-105]. Each entry links directly to its upstream codebase and provides a concise functional summary [README.md:42-101].

Diagram: Catalog Domain Taxonomy
```mermaid
graph LR
    Root["AwesomeAIReverse"] --> JS["JSReverseEngineering"]
    Root --> Native["BinaryNativeReverse"]
    Root --> Android["AndroidIOSSecurity"]
    Root --> Browser["BrowserAutomationTraffic"]
    
    subgraph CodeEntitySpace["Catalog Entities"]
        JS --> E1["jshookmcp"]
        JS --> E2["ruishu-mcp"]
        Native --> E3["GhidraMCP"]
        Native --> E4["ida-pro-mcp"]
        Android --> E5["JADX-AI-MCP"]
        Android --> E6["frida-mcp"]
        Browser --> E7["camoufox-mcp"]
        Browser --> E8["Charles-mcp"]
    end
```
Sources: `[README.md:29-105]()`

---

## 1.1 How to Use the Catalog

The repository layout uses standard Markdown badges, header metadata, and structured category tables to help engineers quickly locate specialized tooling [README.md:1-105]. The README begins with repository badges indicating project health and licensing (`MIT`), followed by a high-level table of contents that links directly to domain-specific sections [README.md:1-36].

To select a tool for a given reverse engineering task, navigate to the relevant domain table (`JavaScript`, `Binary`, `Mobile`, or `Browser`) and evaluate the listed MCP servers, agent skills, or plugins based on their architectural integration model and target runtime environment [README.md:38-101]. For detailed guidance on navigating metadata columns, evaluating tool capabilities, and matching tools to analysis workflows, see [How to Use the Catalog](#1.1).

Sources: `[README.md:1-105]()`

---

## 1.2 Contributing and Maintenance

Maintaining a high-quality awesome list requires adherence to standardized conventions for formatting table rows, documenting project links, and preserving category taxonomies [README.md:38-101]. Contributions must follow the repository's open-source licensing model (`MIT`) and ensure that all added tools provide clear descriptions of their AI, MCP, or skill integration mechanisms [README.md:8-9], [README.md:42-101].

For complete instructions on submitting new entries, formatting markdown tables, validating links, and adhering to awesome-list maintenance standards, see [Contributing and Maintenance](#1.2).

Sources: `[README.md:8-9](), [README.md:38-101]()`

---

# Page: How to Use the Catalog

# How to Use the Catalog

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



This document provides a technical walkthrough of `README.md`, explaining its structural layout, metadata elements, category taxonomy, and operational guidelines for navigating and selecting reverse engineering tools powered by Large Language Models (LLMs) and Model Context Protocol (MCP) servers.

---

## 1. README Layout and Structural Architecture

The primary catalog file (`README.md`) is organized into four main structural layers: metadata badges, overview and rationale, a quick navigation table of contents, and four domain-specific category tables `[README.md:1-105]`. 

### Metadata and Header Architecture
The header section establishes the project identity and build status using standard markdown alignment and status badges `[README.md:1-13]`:
- **Awesome Badge**: Points to the canonical awesome community specifications `[README.md:7-7]()`.
- **License Badge**: Denotes the project's `MIT` licensing status `[README.md:8-8]()`.
- **Last Updated Badge**: Tracks currency, set to `2026-04` `[README.md:9-9]()`.

### Structural Hierarchy Diagram

```mermaid
graph TD
    Root["README.md"] --> Header["MetadataAndBadges"]
    Root --> Overview["OverviewSection"]
    Root --> TOC["TableOfContents"]
    Root --> Domains["CategoryTables"]
    
    Header --> B1["AwesomeBadge"]
    Header --> B2["LicenseBadge"]
    Header --> B3["LastUpdatedBadge"]
    
    Overview --> R1["LLMWorkflowReshaping"]
    Overview --> R2["MCPServerIntegration"]
    
    TOC --> T1["JSReverseEngineering"]
    TOC --> T2["BinaryNativeReverse"]
    TOC --> T3["AndroidIOSSecurity"]
    TOC --> T4["BrowserAutomationTraffic"]
    
    Domains --> JSD["JSReverseDomain"]
    Domains --> BIN["BinaryNativeDomain"]
    Domains --> MOB["AndroidIOSDomain"]
    Domains --> NET["BrowserTrafficDomain"]
    
    JSD --> CodeJS["vmoranv_jshookmcp"]
    BIN --> CodeBin["LaurieWired_GhidraMCP"]
    MOB --> CodeMob["zhizhuodemao_frida_mcp"]
    NET --> CodeNet["whit3rabbit_camoufox-mcp"]
```
*Sources: [README.md:1-105]()*

---

## 2. Navigating Category Tables and Entry Formats

Each domain-specific section in the catalog is represented as a structured Markdown table mapping the project name (with a direct hyperlink to its upstream repository) to a concise architectural summary `[README.md:38-100]`.

### Domain Taxonomy
The catalog is partitioned into four technical domains:
1. **JavaScript Reverse Engineering**: Covers browser automation, CDP debugging, network monitoring, JS Hooking, WASM, Source Map reconstruction, AST manipulation, and environment patching (`补环境`) `[README.md:38-55]`.
2. **Binary / Native Reverse**: Integrates AI agents with disassemblers and decompilers like IDA Pro, Ghidra, and Binary Ninja (`[README.md:56-71]`).
3. **Android and iOS Security Analysis**: Addresses APK decompilation, dynamic instrumentation via Frida, device administration via ADB, iOS MCP servers, and traffic proxying (`[README.md:72-87]`).
4. **Browser Automation and Traffic Analysis**: Focuses on anti-detection headless browsers (Camoufox, Patchright, DrissionPage) and traffic capture tools (Charles Proxy) (`[README.md:89-101]`).

---

## 3. Decision Framework: Picking a Tool for a Given Task

When confronting a specific analysis target, selecting the appropriate tool requires mapping natural language operational goals to the underlying execution interfaces (MCP servers, agent skills, or IDE plugins).

### Task-to-Tool Mapping Architecture

```mermaid
graph TD
    TaskSpace["NaturalLanguageTaskSpace"] --> T1["TaskJSDeobfuscation"]
    TaskSpace --> T2["TaskBinaryVibeReversing"]
    TaskSpace --> T3["TaskAndroidInstrumentation"]
    TaskSpace --> T4["TaskTrafficCaptureAndBypass"]
    
    T1 --> E1["vmoranv_jshookmcp"]
    T1 --> E2["zhizhuodemao_js_reverse_mcp"]
    T1 --> E3["715494637_reverse_skill"]
    
    T2 --> E4["LaurieWired_GhidraMCP"]
    T2 --> E5["mrexodia_ida_pro_mcp"]
    T2 --> E6["blacktop_ida_mcp_rs"]
    
    T3 --> E7["zhizhuodemao_frida_mcp"]
    T3 --> E8["zinja-coder_jadx-ai-mcp"]
    T3 --> E9["zhizhuodemao_adb_mcp"]
    
    T4 --> E10["heizaheiza_Charles_mcp"]
    T4 --> E11["whit3rabbit_camoufox-mcp"]
    T4 --> E12["zhizhuodemao_patchright-mcp"]
```
*Sources: [README.md:38-101]()*

### Selection Criteria Guidelines
- **For Web / JavaScript Targets**: Choose MCP servers like `vmoranv_jshookmcp` (`[README.md:44-44]()`) or `zhizhuodemao_js_reverse_mcp` (`[README.md:45-45]()`) when direct runtime intervention, CDP inspection, or AST transformations are required. If utilizing agent frameworks, choose skill packages such as `715494637/reverse-skill` (`[README.md:49-49]()`) or `lwjjike/xbsReverseSkill` (`[README.md:50-50]()`).
- **For Compiled Binaries**: Select `LaurieWired/GhidraMCP` (`[README.md:65-65]()`) or `mrexodia/ida-pro-mcp` (`[README.md:63-63]()`) for host-integrated chat assistants. For high-performance or headless environments, `blacktop/ida-mcp-rs` (`[README.md:64-64]()`) provides a Rust-based implementation.
- **For Mobile Applications**: Combine `zinja-coder/jadx-ai-mcp` (`[README.md:80-80]()`) for static analysis with `zhizhuodemao/frida-mcp` (`[README.md:81-81]()`) for dynamic hooking and runtime memory analysis.
- **For Anti-Bot and WAF Bypasses (e.g., Ruishu)**: Leverage specialized tools like `xuange520/ruishu-mcp` (`[README.md:51-51]()`) or anti-detection browsers like `whit3rabbit/camoufox-mcp` (`[README.md:96-96]()`).

---

# Page: Contributing and Maintenance

# Contributing and Maintenance

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



## Purpose and Scope

This page defines the contribution guidelines, maintenance standards, table formatting conventions, licensing requirements, and badge management policies for the `awesome-ai-reverse` repository. Ensuring strict adherence to these standards keeps the catalog structured, discoverable, and aligned with standard awesome-list specifications. 

The maintenance rules govern how MCP servers, agent skills, and reverse-engineering tools are structured within the main catalog (`README.md`), how metadata badges are updated, and how community contributions are integrated.

Sources: [`README.md:1-105`]()

---

## Catalog Entry Conventions and Table Row Format

All entries added to the repository must follow a strict markdown table row layout. Every table across the four core categories (`JS 逆向工程`, `二进制 / 原生逆向`, `Android / IOS 安全分析`, `浏览器自动化 / 流量分析`) utilizes a two-column schema: `| 项目 | 简介 |`.

### Table Row Standards

1. **Project Column (`项目`)**: Must contain a direct Markdown link using the canonical repository URL, formatted as `[ProjectName](https://github.com/owner/repo)`. Names should match the upstream repository's official naming convention (e.g., `[jshookmcp](https://github.com/vmoranv/jshookmcp)` or `[GhidraMCP](https://github.com/LaurieWired/GhidraMCP)`).
2. **Description Column (`简介`)**: A concise, technical summary (typically in Chinese or bilingual format matching the existing entries) describing the tool's core capabilities, such as MCP integration, CDP support, AST deobfuscation, or dynamic instrumentation.

### Example Entry Format
```markdown
| [jshookmcp](https://github.com/vmoranv/jshookmcp) | 面向 AI 辅助 JS 安全分析的 MCP 服务器，集成浏览器自动化、CDP 调试、网络监控、JS Hook、WASM 工具链、Source Map 重建、AST 变换等能力于一体。 |
```

Sources: [`README.md:42-101`]()

---

## Awesome-List Standards and Badge Management

The repository complies with standard awesome-list guidelines and embeds status badges at the top of the main entry point to reflect governance, licensing, and freshness metrics.

### Badge Specifications

- **Awesome Badge**: Indicates compliance with awesome list guidelines.
  `[![Awesome](https://awesome.re/badge.svg)](https://awesome.re)` [`README.md:7-7`]()
- **License Badge**: Specifies that the project is distributed under the MIT license.
  `![License](https://img.shields.io/badge/license-MIT-blue.svg)` [`README.md:8-8`]()
- **Last Updated Badge**: Reflects the current version iteration or maintenance freshness timestamp (e.g., `2026-04`).
  `![Last Updated](https://img.shields.io/badge/last%20updated-2026--04-orange.svg)` [`README.md:9-9`]()

Sources: [`README.md:1-13`]()

---

## Contribution Workflow and Data Flow

Community submissions pass through a validation and categorization pipeline before being committed to the catalog structure.

```mermaid
graph TD
    PR["PullRequestEvent"] --> ValidateFormat["ValidateMarkdownTableRows"]
    ValidateFormat --> CheckLinks["VerifyGitHubURLs"]
    CheckLinks --> AssignCategory["ClassifyIntoCoreDomain"]
    AssignCategory --> UpdateREADME["AppendToREADME_md"]
    UpdateREADME --> RenderBadges["RefreshLastUpdatedBadge"]

    subgraph "Code Entity Space"
        PR
        ValidateFormat
        CheckLinks
        AssignCategory
        UpdateREADME
        RenderBadges
    end
```
*Figure 1: Contribution data flow mapping pull requests to README modifications.*

Sources: [`README.md:1-105`]()

---

## Maintenance and Metadata Validation Architecture

Maintaining the integrity of tool references requires systematic verification of category placement and link availability.

```mermaid
graph TD
    Maintainer["MaintainerAgent"] --> ParseREADME["ParseREADME_md"]
    ParseREADME --> ExtractRows["ExtractMarkdownTableRows"]
    ExtractRows --> ValidateSchema["CheckColumnSchema_Project_简介"]
    ValidateSchema --> VerifyDomain["VerifyDomainCategories_JS_Binary_Android_Browser"]
    VerifyDomain --> CommitChanges["CommitToMainBranch"]

    subgraph "Catalog Maintenance Entities"
        Maintainer
        ParseREADME
        ExtractRows
        ValidateSchema
        VerifyDomain
        CommitChanges
    end
```
*Figure 2: Catalog maintenance schema validation pipeline.*

Sources: [`README.md:29-101`]()

---

# Page: MCP and Agent Skill Concepts

# MCP and Agent Skill Concepts

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



This page provides an architectural overview of the integration models that power the reverse engineering tools cataloged in the repository. It outlines how Large Language Models (LLMs) connect with native reverse engineering binaries, debuggers, browsers, and mobile environments through the Model Context Protocol (MCP) and agentic skill frameworks. 

For deep technical specifications, client/server topologies, and target tool integrations, see [Model Context Protocol (MCP) Servers](#2.1). For details on instruction-based toolkits and routing logic, see [Agent Skills and Skill Routers](#2.2).

---

## 2.1 Model Context Protocol (MCP) Servers

Model Context Protocol (MCP) servers establish a standardized communication bridge between LLM clients (such as Claude Desktop, Cursor, Codex, and Antigravity) and host-level reverse engineering environments [README.md:19-24](). Instead of relying purely on static prompt generation, MCP servers expose tools, resources, and prompt templates over standard input/output (`stdio`) or Server-Sent Events (SSE), allowing AI models to programmatically interact with debuggers, decompilers, and runtimes [README.md:80-84]().

Listed MCP implementations span multiple target domains:
- **Binary Analysis:** Exposing IDA Pro, Ghidra, and Binary Ninja internals via server abstractions [README.md:62-66]().
- **Web/JS Analysis:** Interacting with Chrome DevTools Protocol (CDP) for runtime inspection, hook injection, and AST transformations [README.md:44-53]().
- **Mobile Security:** Controlling ADB devices, executing Frida scripts, and inspecting Android/iOS packages [README.md:80-84]().

For detailed client/server topologies, protocol specifications, and implementation breakdowns, see [Model Context Protocol (MCP) Servers](#2.1).

### Diagram: MCP Server Bridge (Natural Language to Code Entity Space)

```mermaid
graph TD
    NL["Natural Language Space: 'Analyze binary structure and find references'"] --> Client["MCP Client: Claude / Cursor / Antigravity"]
    Client --> Protocol["JSON-RPC Protocol over stdio / SSE"]
    Protocol --> Server["Code Entity Space: ida_pro_mcp / mcp_server_main()"]
    Server --> NativeAPI["Host API: idaapi.get_inf_structure() / Ghidra FlatProgramAPI"]
    NativeAPI --> Target["Binary Target / Process Memory"]
```
*Sources: [README.md:19-27](), [README.md:62-66]()*

---

## 2.2 Agent Skills and Skill Routers

Agent skills represent a complementary integration paradigm where domain-specific knowledge, prompt workflows, and execution scripts are bundled into modular skill packages (e.g., `hello_js_reverse_skill`, `xbsReverseSkill`, `r0crawl_skills`) [README.md:46-54](). Unlike MCP servers—which function as persistent RPC daemons—skills often operate as structured file-based prompts or plug-and-play modules that instruct an agent on *how* to sequence tool invocations for complex, multi-step reverse engineering tasks like Webpack unpacking, JSVMP analysis, or environment patching (`补环境`) [README.md:49-50]().

Skill routers (such as `reverse-skill-private`) orchestrate these capabilities by inspecting incoming requests and dispatching them to the appropriate specialized subsystem [README.md:69-70]().

For comprehensive documentation on individual skill repositories and routing mechanisms, see [Agent Skills and Skill Routers](#2.2).

### Diagram: Agent Skill Routing Pipeline

```mermaid
graph TD
    Prompt["Natural Language Space: 'Deobfuscate Ruishu WAF token generation'"] --> Router["Code Entity Space: reverse_skill_router.py"]
    Router --> Matcher["Skill Selector: match_skill_domain()"]
    Matcher --> SkillMod["Module: xbsReverseSkill / ast_deobfuscate()"]
    SkillMod --> Sandbox["Execution Sandbox: Node.js / Camoufox CDP / Frida"]
```
*Sources: [README.md:49-51](), [README.md:69-70]()*

---

# Page: Model Context Protocol (MCP) Servers

# Model Context Protocol (MCP) Servers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



## Purpose and Scope
This section covers the Model Context Protocol (MCP) integration layer within the AI reverse engineering ecosystem. MCP standardizes how large language models (LLMs) connect to external data sources and local tools. In the context of reverse engineering, MCP servers act as standard middleware, allowing AI clients to programmatically control browser automation frameworks, decompilers, dynamic instrumentation engines, and device debugging utilities [README.md:19-25]().

Sources: [README.md:19-25]()

---

## MCP Client/Server Topology
The MCP architecture separates the LLM interface (the host/client) from the execution environment (the server). The MCP Client—embedded within an AI-powered IDE or chat application—initiates communication using JSON-RPC messages over standard input/output (`stdio`) or HTTP transports. The MCP Server runs locally or within a sandbox, translating these generic tool-call requests into native API calls against target software like Chrome DevTools Protocol (CDP), Ghidra, IDA Pro, or ADB.

```mermaid
graph TD
    Client["LLMClientClaudeCursor"] -->|JSON-RPC| Protocol["ModelContextProtocol"]
    Protocol -->|StdioHTTP| Server["MCPServerHost"]
    Server -->|CDPAPI| Browser["BrowserAutomationTools"]
    Server -->|IDAHeadlessAPI| IDABin["IDALowLevelAnalysis"]
    Server -->|FridaRPC| MobileDevice["AndroidIOSRuntime"]

    style Client fill:none,stroke:#000,stroke-width:1px
    style Protocol fill:none,stroke:#000,stroke-width:1px
    style Server fill:none,stroke:#000,stroke-width:1px
    style Browser fill:none,stroke:#000,stroke-width:1px
    style IDABin fill:none,stroke:#000,stroke-width:1px
    style MobileDevice fill:none,stroke:#000,stroke-width:1px
```

Sources: [README.md:19-25]()

---

## Targeted LLM Clients
Listed MCP servers in this ecosystem are engineered to integrate seamlessly with several major LLM clients and coding assistants:
- **Claude (Desktop / Code)**: Fully supports local MCP configuration files, enabling dynamic tool execution for complex reverse engineering queries [README.md:45, 53, 84]().
- **Cursor**: Leverages MCP servers to extend IDE capabilities directly into workspace analysis, memory inspection, and script generation [README.md:45, 53, 84]().
- **Codex / GitHub Copilot**: Utilizes tool-calling interfaces for inline code generation and test harness setup [README.md:45, 54]().
- **Antigravity**: Integrates with specialized domain MCP servers for cross-platform app debugging and runtime tracking [README.md:53, 84]().

Sources: [README.md:45-84]()

---

## Bridging Natural Language to Code Execution Environments

### JavaScript and Browser Tooling Bridge
In the JavaScript reverse engineering domain, MCP servers bridge natural language intents (e.g., "find where the request signature is generated") to low-level runtime actions via CDP and instrumentation hooks.

```mermaid
graph TD
    Prompt["NaturalLanguagePromptJS"] -->|InterpretsIntent| ClientLayer["AIClientClaudeCursor"]
    ClientLayer -->|ToolCallRequest| MCPLayer["jshookmcpAndminiappcdpmcp"]
    MCPLayer -->|CDPCommands| RuntimeEnv["BrowserVMOrMiniApp"]
    RuntimeEnv -->|ASTAndHooks| CodeArtifacts["SourceMapAndASTOutput"]

    style Prompt fill:none,stroke:#000,stroke-width:1px
    style ClientLayer fill:none,stroke:#000,stroke-width:1px
    style MCPLayer fill:none,stroke:#000,stroke-width:1px
    style RuntimeEnv fill:none,stroke:#000,stroke-width:1px
    style CodeArtifacts fill:none,stroke:#000,stroke-width:1px
```

Sources: [README.md:44-53]()

### Binary and Native Tooling Bridge
For native and binary analysis, MCP servers bridge text-based analytical reasoning directly into disassemblers and decompilers, exposing core functions from binaries to the LLM context window.

```mermaid
graph TD
    Query["NaturalLanguagePromptBinary"] -->|GeneratesGraph| Assistant["AIModelVibeReversing"]
    Assistant -->|RPCInvocation| BinaryMCP["GhidraMCPAndida-pro-mcp"]
    BinaryMCP -->|NativeAPICalls| Disassembler["IDAProOrGhidraEngine"]
    Disassembler -->|DecompiledC| CodeResults["CFunctionASTAndDecompilation"]

    style Query fill:none,stroke:#000,stroke-width:1px
    style Assistant fill:none,stroke:#000,stroke-width:1px
    style BinaryMCP fill:none,stroke:#000,stroke-width:1px
    style Disassembler fill:none,stroke:#000,stroke-width:1px
    style CodeResults fill:none,stroke:#000,stroke-width:1px
```

Sources: [README.md:63-66]()

---

# Page: Agent Skills and Skill Routers

# Agent Skills and Skill Routers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



## Purpose and Scope
This page details the agent skill ecosystem within the Awesome AI Reverse Engineering repository [README.md:19-20](). While Model Context Protocol (MCP) servers act as dynamic remote procedure call (RPC) backends [README.md:24](), **Agent Skills** and **Skill Routers** function as procedural knowledge packs, specialized instruction prompt sets, and modular capability routers designed for LLM agents (such as Claude, Cursor, and Codex-style architectures) [README.md:46-54, 69](). This document explores the technical distinctions between tool-calling via MCP and skill-based orchestration, analyzes specific skill implementations (`hello_js_reverse_skill`, `reverse-skill`, `xbsReverseSkill`, `r0crawl_skills`, `reverse-skill-private`), and maps out execution data flows.

Sources: [README.md:19-54](), [README.md:69-69]()

---

## 1. Architectural Differences: MCP Servers vs. Agent Skills

Understanding how agent skills differ from MCP servers is critical for designing robust reverse-engineering workflows. 

* **MCP Servers**: Expose a set of discrete, schema-validated tools over a JSON-RPC or stdio transport layer. The LLM acts as an orchestrator that inspects tool schemas and issues direct tool calls (e.g., executing a CDP command or reading a memory address). State and execution happen remotely or in a sidecar process.
* **Agent Skills**: Package domain-specific heuristics, methodological instructions, script templates, and procedural workflows directly into the agent's context or filesystem workspace. Instead of relying purely on dynamic tool signatures, skills provide *how-to* knowledge for multi-step tasks (e.g., AST deobfuscation algorithms, environment patching recipes, or hook placement heuristics).

The following diagram illustrates the structural bridge from Natural Language Space to Code Entity Space, contrasting MCP dynamic tool dispatch with Agent Skill procedural routing:

```mermaid
graph TD
    subgraph NaturalLanguageSpace["Natural Language Space"]
        NL1["User Query: 'Bypass Ruishu WAF and parse AST'"]
    end

    subgraph MCPArchitecture["MCP Server Architecture"]
        NL1 -->|JSON-RPC| MCPClient["MCP Client Handler"]
        MCPClient -->|Tool Schema| MCPServer["ruishu-mcp Server"]
        MCPServer -->|CDP/HTTP| CodeEntity1["cdp_debug_hook()"]
    end

    subgraph SkillArchitecture["Agent Skill Architecture"]
        NL1 -->|Prompt Loading| SkillRouter["reverse-skill-private Router"]
        SkillRouter -->|Context Injection| SkillModule["xbsReverseSkill Module"]
        SkillModule -->|Script Execution| CodeEntity2["ast_deobfuscate_transform()"]
    end

    Sources: [README.md:44-54](), [README.md:69-69]()
```
Sources: [README.md:44-54](), [README.md:69-69]()

---

## 2. Catalog of Reverse Engineering Skills

The catalog hosts several prominent skill-based repositories tailored for web reverse engineering, crawler anti-countermeasures, and security analysis.

| Skill Project | Target Domain | Key Technical Capabilities | Source Reference |
| :--- | :--- | :--- | :--- |
| `hello_js_reverse_skill` | Web JS / Camoufox | Camoufox browser integration, network capture, source code mapping, hook debugging, algorithm reconstruction. | [README.md:46-46]() |
| `reverse-skill` | Web JavaScript | Request-chain localization, runtime diagnostics, AST obfuscation recovery, JSVMP, WebWorker, WASM, Webpack analysis. | [README.md:49-49]() |
| `xbsReverseSkill` | Web / JS Reverse | AST deobfuscation, pure math/protocol reverse engineering, browser environment patching (`补环境`). | [README.md:50-50]() |
| `r0crawl_skills` | Codex / Full-stack | Codex-oriented full-stack reverse engineering skill collection for crawl and scraping automation. | [README.md:54-54]() |
| `reverse-skill-private` | Security & Routing | Cybersecurity skills router and reverse-engineering skill routing pack for multi-agent workflows. | [README.md:69-69]() |

Sources: [README.md:46-54](), [README.md:69-69]()

---

## 3. Skill Routing and Execution Flow

Skill routers (such as `reverse-skill-private`) act as dispatchers that ingest complex cybersecurity tasks, analyze the intent, and dynamically load the appropriate skill context into the LLM workspace.

The diagram below maps the transition from natural language inputs to specific code entity execution functions within a skill routing pipeline:

```mermaid
graph LR
    subgraph NaturalLanguageSpace["Natural Language Space"]
        Q["User Request: 'Analyze Webpack module and patch environment'"]
    end

    subgraph RouterSpace["Skill Router Space"]
        Q --> R["reverse-skill-private: route_skill_request()"]
        R -->|Classify Intent| S1["xbsReverseSkill: load_environment_patch()"]
        R -->|Classify Intent| S2["reverse-skill: parse_webpack_chunk()"]
    end

    subgraph CodeEntitySpace["Code Entity Space"]
        S1 --> E1["patch_browser_globals(window, navigator)"]
        S2 --> E2["extract_webpack_jsonp_modules()"]
    end

    Sources: [README.md:49-50](), [README.md:69-69]()
```
Sources: [README.md:49-50](), [README.md:69-69]()

---

## 4. Implementation Details: AST, Hooking, and Environment Patching

Skill-based repositories organize their capabilities around established reverse engineering phases. Unlike compiled binaries or strict JSON-RPC schemas, skills rely on specialized code templates and script snippets.

### Key Functional Components across Skill Modules:
* **AST Transformation Scripts (`xbsReverseSkill`, `reverse-skill`)**: Python or JavaScript scripts utilizing parsers like `Babel` or `esprima` to strip dead code, resolve constant folding, and rename mangled variable identifiers [README.md:49-50]().
* **Environment Patching (`补环境`)**: Automated script generation frameworks that mock browser APIs (`window`, `document`, `navigator`, `localStorage`) inside Node.js execution environments to successfully execute encrypted signature algorithms offline [README.md:50-50]().
* **Camoufox / CDP Integration (`hello_js_reverse_skill`)**: Instructions guiding the agent on how to launch anti-detection browsers, intercept websocket traffic, and place runtime hooks on sensitive cryptographic primitives [README.md:46-46]().

Sources: [README.md:46-50]()

---

# Page: Tool Categories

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

# Page: JavaScript Reverse Engineering

# JavaScript Reverse Engineering

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



## Purpose and Scope

This section catalogs JavaScript-focused AI reverse engineering tools, Model Context Protocol (MCP) servers, and agent skills. These tools target web-based security analysis, runtime hooking, Abstract Syntax Tree (AST) deobfuscation, WebAssembly (WASM) inspection, JavaScript Virtual Machine Protection (JSVMP), Webpack bundle reconstruction, and environment patching (`补环境`) for automated anti-bot (e.g., Ruishu WAF) circumvention.

Sources: [README.md:38-41]()

---

## Catalog of JavaScript Reverse Engineering Projects

The ecosystem bridges LLM clients (such as Claude, Cursor, and Copilot) with runtime environments using the Model Context Protocol (MCP) and specialized agent skills.

| Project | Category / Interface | Core Capabilities |
| --- | --- | --- |
| `jshookmcp` | MCP Server | CDP debugging, network monitoring, JS Hook, WASM toolchain, Source Map reconstruction, AST transformation `[README.md:44]()` |
| `JS Reverse MCP` | MCP Server | Direct debugging and analysis of web JavaScript code via AI coding assistants `[README.md:45]()` |
| `JSReverser-MCP` | MCP Server | Standardized frontend JS reverse pipeline: observation, runtime sampling, local replication, environment patching, and evidence preservation `[README.md:52]()` |
| `ruishu-mcp` | MCP Server | Stealthy bypass and purification of Ruishu WAF traffic for AI agents `[README.md:51]()` |
| `MiniApp CDP MCP` | MCP Server | CDP-based debugging and analysis for WeChat MiniApps via developer tools or PC WeChat `[README.md:53]()` |
| `hello_js_reverse_skill` | Agent Skill | Camoufox anti-detection browser integration for network capture, source locating, hook debugging, and algorithm restoration `[README.md:46]()` |
| `js-reverse-automation--skill` | Agent Skill | Integration of `chrome-devtools-mcp` with JSRPC, Flask, and `autoDecoder` for frontend JS reverse automation `[README.md:47]()` |
| `JSHook Reverse Tool` | Agent Skill | AI-driven JavaScript reverse-engineering utility `[README.md:48]()` |
| `reverse-skill` | Agent Skill | Web JS reverse repository covering request chains, runtime diagnostics, AST deobfuscation, JSVMP, Workers, WASM, Webpack, and protocol semantics `[README.md:49]()` |
| `xbsReverseSkill` | Agent Skill | Web/JS reverse analysis skill pack focusing on AST deobfuscation, pure-math/protocol reversal, and environment patching `[README.md:50]()` |
| `r0crawl_skills` | Agent Skill | Full-stack reverse-engineering skill collection tailored for Codex-style agents `[README.md:54]()` |

Sources: [README.md:38-54]()

---

## Technical Architecture & Workflows

### CDP Debugging and Browser Instrumentation

Tools like `jshookmcp`, `JS Reverse MCP`, and `MiniApp CDP MCP` leverage the Chrome DevTools Protocol (CDP) to bridge LLM prompts to live browser runtimes or mini-program containers. 

```mermaid
graph TD
    LLMClient["LLMCursorClaudeClient"] -->|MCPProtocol| MCPManager["jshookmcpOrMiniAppCDPMCP"]
    MCPManager -->|CDPSessionCommands| BrowserRuntime["ChromiumOrMiniAppRuntime"]
    BrowserRuntime -->|EventsAndHooks| RuntimeCollector["RuntimeSampleCollector"]
    RuntimeCollector -->|ASTAndSourceMaps| Deobfuscator["ASTDeobfuscator"]
    Deobfuscator -->|StructuredEvidence| LLMClient

    subgraph NaturalLanguageSpace
        LLMClient
    end

    subgraph CodeEntitySpace
        MCPManager
        BrowserRuntime
        RuntimeCollector
        Deobfuscator
    end
```
Sources: [README.md:44-53]()

### WAF Traffic Purification and Environment Patching (`补环境`)

For complex anti-bot systems such as Ruishu WAF, tools like `ruishu-mcp` and `JSReverser-MCP` implement standardized pipelines to sample browser globals, construct mock execution environments, and purify intercepted traffic.

```mermaid
graph TD
    Agent["AIAgentOrCoder"] -->|PromptRequest| RuishuMCP["ruishu_mcp_Server"]
    RuishuMCP -->|CaptureWAFPayload| WAFEngine["RuishuWAFEngine"]
    WAFEngine -->|EnvironmentGap| EnvPatcher["EnvironmentPatcherModule"]
    EnvPatcher -->|MockWindowAndNavigator| LocalSandbox["LocalNodeJSSandbox"]
    LocalSandbox -->|PurifiedTraffic| Agent

    subgraph NaturalLanguageSpace
        Agent
    end

    subgraph CodeEntitySpace
        RuishuMCP
        WAFEngine
        EnvPatcher
        LocalSandbox
    end
```
Sources: [README.md:51-52]()

---

## Key Technical Domains in JS Reverse Engineering

1. **AST Deobfuscation & Transformation**: Repositories such as `reverse-skill` and `jshookmcp` parse obfuscated JavaScript scripts into Abstract Syntax Trees, applying structural transformations to eliminate dead code, resolve control flow flattening, and simplify string arrays `[README.md:44-49]()`.
2. **Runtime Hooks & Instrumentation**: Dynamic hooking injects proxy wrappers into native browser APIs (`Function`, `Object`, `XMLHttpRequest`, `fetch`) to intercept cryptographic parameters, tokens, and signature generation routines `[README.md:44-46]()`.
3. **JSVMP & Advanced Bundles**: Specialized modules analyze custom Virtual Machine Protections (JSVMP), Webpack module loaders, Web Workers, and WebAssembly binaries, converting proprietary bytecode or modular scopes back into readable semantic logic `[README.md:49-50]()`.

Sources: [README.md:44-54]()

---

# Page: Binary and Native Reverse Engineering

# Binary and Native Reverse Engineering

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



## Purpose and Scope

This page covers the integration architectures, data flows, and design patterns of AI-driven binary and native reverse engineering tools listed in the repository catalog. These tools bridge Large Language Models (LLMs) with professional disassemblers and decompilers—specifically **IDA Pro**, **Ghidra**, and **Binary Ninja**—via the Model Context Protocol (MCP), headless servers, agentic plugins, and multi-platform workbench frameworks. 

By exposing disassembler APIs, decompilation engines, and symbol resolution routines through structured tool calls, these integrations enable AI assistants to autonomously perform tasks such as control-flow analysis, function renaming, cross-reference extraction, vulnerability hunting, and client-side authorization auditing (`CWE-602`).

Sources: [README.md:56-71]()

---

## Catalog of Binary and Native RE Tools

The ecosystem of native reverse engineering tools bridges conversational AI clients with native binary analysis software through various integration styles: direct UI plugins, headless RPC servers, and multi-provider agent frameworks.

| Project | Target Tool / Architecture | Description |
|---|---|---|
| [IDA-NO-MCP](https://github.com/P4nda0s/IDA-NO-MCP) | IDA Pro | Zero-configuration alternative bypassing complex, sluggish standard IDA MCP interaction paradigms [README.md:62] |
| [IDA Pro MCP](https://github.com/mrexodia/ida-pro-mcp) | IDA Pro | Lightweight MCP server enabling AI "vibe reversing" directly inside IDA Pro [README.md:63] |
| [ida-mcp-rs](https://github.com/blacktop/ida-mcp-rs) | IDA Pro (Headless) | Rust-implemented headless IDA Pro MCP server designed for automated AI reverse engineering workflows [README.md:64] |
| [GhidraMCP](https://github.com/LaurieWired/GhidraMCP) | Ghidra | Exposes Ghidra core analysis functionality to MCP clients, enabling autonomous binary navigation [README.md:65] |
| [Binary Ninja MCP](https://github.com/fosdickio/binary_ninja_mcp) | Binary Ninja | Plugin, MCP server, and bridge architecture integrating Binary Ninja features into LLM clients [README.md:66] |
| [revula](https://github.com/president-xd/revula) | General / Multi-Tool | Production-grade MCP server built for general-purpose reverse engineering automation [README.md:67] |
| [Rikugan](https://github.com/buzzer-re/Rikugan) | IDA Pro & Binary Ninja | Multi-provider LLM reverse-engineering agent embedded directly into analysis UIs (built with Claude Code) [README.md:68] |
| [reverse-skill-private](https://github.com/zhaoxuya520/reverse-skill-private) | Skill Router | Cybersecurity Skills Router and Reverse-Engineering Skill Routing Pack [README.md:69] |
| [Seep-Reverse-Lab](https://github.com/angusdevgo/Seep-Reverse-Lab) | Multi-Platform / Workbench | Agent-native multi-platform reverse engineering and CWE-602 client-side authorization audit workbench [README.md:70] |

Sources: [README.md:56-71]()

---

## Architectural Patterns

Native reverse engineering integrations generally follow one of three architectural models depending on how they interface with the underlying analysis engine:

1. **In-Process Plugin Models** (`IDA Pro MCP`, `Binary Ninja MCP`, `GhidraMCP`): Run as a script or plugin loaded directly inside the disassembler's runtime environment (Python or Java), exposing local database hooks via an internal HTTP/stdio MCP bridge.
2. **Headless RPC Servers** (`ida-mcp-rs`): Run independently of the heavy UI frontend, leveraging Rust or native bindings to drive headless analysis sessions for high-throughput or containerized agent deployments.
3. **Agentic UI Overlays** (`Rikugan`, `Seep-Reverse-Lab`): Integrate multi-provider LLM runtimes directly into the analyst's workspace UI, managing context windows and code symbol state locally.

### Diagram: Natural Language Space to Code Entity Space (Disassembler MCP Bridge)

This diagram maps natural language requests from LLM clients to internal code symbols and tool functions across IDA Pro, Ghidra, and Binary Ninja integrations.

```mermaid
graph TD
    subgraph "Natural Language Space"
        A["LLM Client Prompt: 'Find cross-references to check_auth()'"]
    end

    subgraph "MCP Transport Layer"
        B["MCP Server Router (ida-pro-mcp / GhidraMCP / binary_ninja_mcp)"]
    end

    subgraph "Code Entity Space"
        C["IDA Pro API: idautils.XrefsTo()"]
        D["Ghidra API: getCurrentProgram().getReferenceManager()"]
        E["Binary Ninja API: BinaryView.get_code_refs()"]
    end

    A --> B
    B --> C
    B --> D
    B --> E
```
Sources: [README.md:62-66]()

### Diagram: Headless and Interactive Data Flow Architecture

The following diagram illustrates how user prompts flow through MCP protocol handlers down to headless or GUI-backed disassembler instances.

```mermaid
graph TD
    subgraph "Client Tier"
        Client["Claude / Cursor MCP Client"]
    end

    subgraph "Protocol Bridge"
        Stdio["Stdio / JSON-RPC Transport"]
    end

    subgraph "Server Tier"
        Server["revula / ida-mcp-rs / Seep-Reverse-Lab"]
    end

    subgraph "Analysis Engine"
        Engine["Headless IDA / Ghidra / BinNinja Core"]
    end

    Client -->|"MCP Tool Call Request"| Stdio
    Stdio -->|"Dispatch"| Server
    Server -->|"API Execution"| Engine
    Engine -->|"Decompilation / Xrefs"| Server
    Server -->|"Structured JSON Result"| Stdio
    Stdio -->|"Context Update"| Client
```
Sources: [README.md:64-70]()

---

## Advanced Analysis and Audit Workbenches

### Production Automation (`revula`)
`revula` provides a production-grade MCP framework targeted at automating general reverse engineering pipelines [README.md:67]. Rather than relying solely on single-function decompilation queries, production MCP servers abstract complex multi-step workflows—such as symbol propagation, type reconstruction, and structural comparison—into dependable tool primitives.

### Authorization Auditing (`Seep-Reverse-Lab`)
`Seep-Reverse-Lab` focuses specifically on agent-native multi-platform reverse engineering coupled with **CWE-602** (Client-Side Enforcement of Server-Side Security) auditing [README.md:70]. By combining native binary decompilation with rule-based taint analysis, it assists AI agents in pinpointing where critical security checks are improperly delegated to client-side binaries.

### Skill Routers (`reverse-skill-private`)
Rather than maintaining a single monolithic MCP configuration, skill-routing packages like `reverse-skill-private` dynamically route specialized sub-tasks (such as ARM assembly parsing, PE header inspection, or syscall extraction) to the appropriate modular reverse-engineering skill handler [README.md:69].

Sources: [README.md:67-70]()

---

# Page: Android and iOS Security Analysis

# Android and iOS Security Analysis

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



## Purpose and Scope

This section covers AI-driven mobile security analysis tools, Model Context Protocol (MCP) servers, and agent skills designed for Android and iOS reverse engineering. The toolchain encompasses APK decompilation, static analysis, automated endpoint extraction, dynamic instrumentation via Frida, local device orchestration through ADB and jailbroken iOS bridges, traffic interception, and vulnerability research repositories. These tools bridge LLM clients (such as Claude, Cursor, and Codex) with native mobile execution environments.

Sources: [README.md:72-87]()

---

## 1. Decompilation, Static Analysis, and API Extraction

Static analysis of mobile applications relies on parsing compiled bytecode (`.dex`, `.apk`, `.ipa`) into readable representations. The catalog includes specialized skills and MCP servers that automate JADX, de-bloating, patching, and endpoint extraction.

### Static Analysis Tool Index

| Tool | Repository | Core Capability |
| :--- | :--- | :--- |
| `apk-reverse` | [newliver666/apk-reverse](https://github.com/newliver666/apk-reverse) | APK de-bloating, surgical `dex` patching, repackaging, and runtime/server-side analysis agent skill [README.md:78-78]() |
| `Android RE Skill` | [SimoneAvogadro/android-reverse-engineering-skill](https://github.com/SimoneAvogadro/android-reverse-engineering-skill) | Decompiles APK/XAPK/JAR/AAR, extracts Retrofit endpoints, OkHttp calls, and hardcoded URLs [README.md:79-79]() |
| `JADX-AI-MCP` | [zinja-coder/jadx-ai-mcp](https://github.com/zinja-coder/jadx-ai-mcp) | Automated MCP server and JADX plugin for LLM-driven vulnerability discovery [README.md:80-80]() |

### Workflow and Data Flow

```mermaid
graph TD
    A["LLMClient"] -->| "MCP Protocol" | B["JADX-AI-MCP Server"]
    B -->| "JADX Plugin API" | C["JADX Decompiler Engine"]
    C -->| "Parse Bytecode" | D["APK/XAPK Target"]
    A -->| "Agent Skill Execution" | E["Android RE Skill"]
    E -->| "Extract Endpoints" | F["Retrofit/OkHttp Parser"]
    
    sub: "Code Entity Space"
    B:::code
    C:::code
    
    classDef code font-family:monospace;
```
*Figure 1: Static Analysis and API Extraction Data Flow.*

Sources: [README.md:72-80]()

---

## 2. Dynamic Instrumentation, Device Control, and Orchestration

Dynamic analysis bridges the gap between static code structures and runtime behavior. Tools in this category leverage Frida for method hooking, ADB for device control, and iOS bridge protocols for jailbroken device manipulation.

### Dynamic Tooling Architecture

- **`Frida MCP Server`**: Exposes Frida dynamic binary instrumentation capabilities as an MCP server, allowing LLMs to inject scripts, intercept method calls, and inspect memory at runtime [README.md:81-81]().
- **`ADB MCP Server`**: Provides comprehensive Android device management over ADB (Android Debug Bridge), enabling command execution, package installation, and logcat monitoring [README.md:83-83]().
- **`iOS MCP`**: Deployed on jailbroken iOS devices, exposing a direct control plane for LLM agents to execute system tasks on Apple platforms [README.md:84-84]().
- **`r0re`**: Local orchestration service designed to coordinate complex Android reverse engineering and CTF analysis pipelines [README.md:86-86]().

### Natural Language to Code Entity Space Mapping

```mermaid
graph LR
    sub: "Natural Language Space"
    NL1["Inspect Runtime Encryption Key"] --> NL2["Execute Frida Script via Agent"]
    NL3["Manage Connected Devices"] --> NL4["Invoke ADB Daemon Interface"]

    sub: "Code Entity Space"
    NL2 ==> FE["FridaMCP ServerHandlers"]
    FE --> FF["frida.Session.create_script()"]
    NL4 ==> AE["ADBMCP CommandRouter"]
    AE --> AF["subprocess.run(['adb', 'shell'])"]

    classDef code font-family:monospace;
    FE:::code
    FF:::code
    AE:::code
    AF:::code
```
*Figure 2: Mapping Natural Language Commands to Mobile Code Entities.*

Sources: [README.md:81-87]()

---

## 3. Traffic Capture and Vulnerability Research

Network analysis and curated vulnerability patterns form the final pillar of mobile security assessment within the ecosystem.

### Traffic and Research Components

- **`Android Proxy MCP`**: Integrates traffic capture into the MCP workflow, empowering AI assistants to inspect HTTP/HTTPS payloads originating from Android applications [README.md:82-82]().
- **`android-h1`**: A knowledge base grounded in HackerOne reports, supplying vulnerability hunting methodologies, exploitation patterns, and code analysis techniques for both Android and iOS [README.md:85-85]().

### Integration Summary Table

| Category | Primary Artifact | Integration Target |
| :--- | :--- | :--- |
| Traffic Interception | `Android Proxy MCP` | Claude / Cursor via MCP |
| Vulnerability Research | `android-h1` | Offline Knowledge Base / Agent RAG |
| Local Orchestration | `r0re` | CTF & RE Pipeline Manager |

Sources: [README.md:82-86]()

---

# Page: Browser Automation and Traffic Analysis

# Browser Automation and Traffic Analysis

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



This leaf page covers the ecosystem of anti-detection browsers, traffic interception proxies, and browser automation frameworks integrated with Large Language Models (LLMs) via the Model Context Protocol (MCP). These tools allow AI agents to navigate heavily defended web applications, bypass anti-bot systems, capture and inspect live network flows, and perform automated protocol reverse engineering.

---

## 1. Anti-Detection Browsers and Automation Frameworks

Modern web applications deploy robust anti-bot defenses (such as Cloudflare, Akamai, and custom WAFs) that inspect browser fingerprints, canvas properties, WebGL signatures, and CDP (Chrome DevTools Protocol) artifacts. To bypass these checks, specialized automation layers and modified browser runtimes expose control interfaces through MCP servers.

* **DrissionPage MCP**: Built on top of DrissionPage and FastMCP, this component exposes a comprehensive set of browser control and page inspection APIs to MCP-compatible clients `[README.md:95-95]()`.
* **Camoufox MCP Server**: Integrates Camoufox—a privacy-first Firefox fork designed specifically to evade bot detection—with an MCP server architecture `[README.md:96-96]()`.
* **patchright-mcp**: A specialized fork of Patchright designed for `js-reverse-mcp`, featuring protocol-level fixes for observable side effects that standard automation frameworks leak `[README.md:100-100]()`.

The following diagram illustrates how an MCP client interacts with these anti-detection browser automation servers to execute safe, stealthy navigation and element inspection commands.

```mermaid
graph TD
    A["MCPClient"] -->|"JSON-RPC / ToolCall"| B["FastMCP_Server"]
    B -->|"DrissionPage_API"| C["DrissionPageMCP"]
    B -->|"Camoufox_Control"| D["Camoufox_MCP_Server"]
    B -->|"Patchright_Protocol"| E["patchright_mcp"]
    C --> F["Chromium_Under_CDP"]
    D --> G["Camoufox_Firefox_Fork"]
    E --> H["Patched_Playwright_Runtime"]

    subgraph "Natural Language & Agent Space"
        A
    end

    subgraph "MCP Server Layer"
        B
        C
        D
        E
    end

    subgraph "Browser Runtime Space"
        F
        G
        H
    end
```

**Sources:** `[README.md:89-101]()`

---

## 2. Traffic Interception and Proxy Tooling

Capturing and analyzing runtime traffic is a core requirement when reverse engineering encrypted web APIs and single-page applications. Proxy-backed MCP integrations bridge traditional debugging proxies with AI reasoning agents.

* **Charles MCP Server**: Integrates Charles Proxy directly into the MCP client ecosystem, empowering AI agents to read live network traffic, inspect TLS handshakes, and query historical recording sessions `[README.md:97-97]()`.
* **Anything Analyzer**: A recording-driven analysis system where a user interacts with a target web application or mobile client once, and the underlying AI pipeline automatically correlates actions with captured traffic to execute protocol reverse engineering, cryptographic analysis, and security auditing `[README.md:98-98]()`.

The data flow between user interaction, proxy capture, and AI protocol analysis is structured as follows:

```mermaid
graph LR
    A["UserAction"] --> B["TargetWebApplication"]
    B -->|"HTTP_HTTPS_Traffic"| C["CharlesProxy"]
    C -->|"SessionExport_or_LiveStream"| D["Charles_MCP_Server"]
    D --> E["AI_Reasoning_Agent"]
    A --> F["Anything_Analyzer_Capture"]
    F --> E
    E --> G["Protocol_Reverse_Engineering"]
    E --> H["Crypto_Analysis"]

    subgraph "Traffic Capture Space"
        C
        D
        F
    end

    subgraph "Analysis Space"
        E
        G
        H
    end
```

**Sources:** `[README.md:89-101]()`

---

## 3. AI-Embedded Browsers and Reverse-Engineering Workbenches

Embedding AI capabilities directly into browser environments unifies the debugging interface with the analysis engine, eliminating the latency and context-switching overhead of external API calls.

* **firefox-reverse**: A specialized distribution of Firefox with a built-in AI reverse engineer agent embedded directly within the browser runtime environment `[README.md:99-99]()`.

By combining custom browser patching (`patchright-mcp`), proxy ingestion (`Charles MCP Server`), and embedded agent runtimes (`firefox-reverse`), security researchers can construct end-to-end automated reverse engineering pipelines.

**Sources:** `[README.md:89-101]()`

---

# Page: Glossary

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