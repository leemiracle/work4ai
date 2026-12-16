<!-- source: DeepWiki mcp.deepwiki.com · repo darbra/awesome-ai-reverse · page 1 Overview · fetched 2026-11-16 -->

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

