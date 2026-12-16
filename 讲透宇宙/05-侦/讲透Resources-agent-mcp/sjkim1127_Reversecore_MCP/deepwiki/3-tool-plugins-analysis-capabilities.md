<!-- source: DeepWiki mcp.deepwiki.com · repo sjkim1127/Reversecore_MCP · page 3 Tool Plugins — Analysis Capabilities · fetched 2026-11-16 -->

# Tool Plugins — Analysis Capabilities

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [artifacts/benchmarks/benchmark_report.md](artifacts/benchmarks/benchmark_report.md)
- [artifacts/benchmarks/benchmark_summary.json](artifacts/benchmarks/benchmark_summary.json)
- [reversecore_mcp/tools/__init__.py](reversecore_mcp/tools/__init__.py)
- [reversecore_mcp/tools/analysis/__init__.py](reversecore_mcp/tools/analysis/__init__.py)
- [reversecore_mcp/tools/malware/__init__.py](reversecore_mcp/tools/malware/__init__.py)
- [reversecore_mcp/web/auth.py](reversecore_mcp/web/auth.py)
- [reversecore_mcp/web/endpoints.py](reversecore_mcp/web/endpoints.py)
- [reversecore_mcp/web/middleware.py](reversecore_mcp/web/middleware.py)
- [tests/unit/core/test_auth_endpoints.py](tests/unit/core/test_auth_endpoints.py)
- [tests/unit/core/test_server_main.py](tests/unit/core/test_server_main.py)

</details>



The Reversecore MCP (Model Context Protocol) server is built upon a modular plugin architecture, allowing for flexible and extensible analysis capabilities. This page provides a high-level overview of the eight primary tool categories, each implemented as a `Plugin` subclass [reversecore_mcp/core/plugin.py](), that register their specialized tools with the FastMCP server. These categories span various domains of binary reverse engineering, malware analysis, vulnerability research, and digital forensics.

Each plugin is designed to encapsulate a set of related tools, ensuring that dependencies are managed efficiently and that the system can gracefully handle cases where optional dependencies are not installed [reversecore_mcp/tools/__init__.py:1-7](). This modularity allows for tailored deployments, where only the necessary toolsets are loaded based on the `REVERSECORE_PROFILE` setting.

## Plugin Architecture Overview

The `reversecore_mcp.tools` package serves as the entry point for all tool modules. It uses a lazy loading mechanism for individual tool modules, meaning that importing the top-level `reversecore_mcp.tools` does not immediately load every optional dependency [reversecore_mcp/tools/__init__.py:98-109](). Instead, modules are loaded on first access or during plugin registration.

Each tool category is represented by a `Plugin` subclass, such as `AnalysisToolsPlugin` [reversecore_mcp/tools/analysis/__init__.py:49-51]() or `MalwareToolsPlugin` [reversecore_mcp/tools/malware/__init__.py:18-20](). These plugins implement a `register` method that takes the `mcp_server` instance and uses `mcp_server.tool()` to register individual tool functions [reversecore_mcp/tools/analysis/__init__.py:128-164]().

```mermaid
graph TD
    subgraph "Reversecore MCP Server"
        A[FastMCP Server] --> B(PluginLoader);
        B --> C1(AnalysisToolsPlugin);
        B --> C2(Radare2ToolsPlugin);
        B --> C3(MalwareToolsPlugin);
        B --> C4(ForensicsToolsPlugin);
        B --> C5(CVEHunterToolsPlugin);
        B --> C6(DeobfuscationToolsPlugin);
        B --> C7(DynamicToolsPlugin);
        B --> C8(CommonToolsPlugin);
    end

    subgraph "AnalysisToolsPlugin"
        C1 --> T1_1(parse_binary_with_lief);
        C1 --> T1_2(run_capa);
        C1 --> T1_3(run_strings);
        C1 --> T1_4(run_binwalk);
        C1 --> T1_5(detect_packer);
        C1 --> T1_6(generate_yara_rule);
        C1 --> T1_7(vt_lookup);
    end

    subgraph "MalwareToolsPlugin"
        C3 --> T3_1(adaptive_vaccine);
        C3 --> T3_2(dormant_detector);
        C3 --> T3_3(vulnerability_hunter);
        C3 --> T3_4(extract_iocs);
        C3 --> T3_5(run_yara);
        C3 --> T3_6(generate_poc_exploit);
    end

    style A fill:#f9f,stroke:#333,stroke-width:2px
    style B fill:#bbf,stroke:#333,stroke-width:2px
    style C1 fill:#ccf,stroke:#333,stroke-width:2px
    style C2 fill:#ccf,stroke:#333,stroke-width:2px
    style C3 fill:#ccf,stroke:#333,stroke-width:2px
    style C4 fill:#ccf,stroke:#333,stroke-width:2px
    style C5 fill:#ccf,stroke:#333,stroke-width:2px
    style C6 fill:#ccf,stroke:#333,stroke-width:2px
    style C7 fill:#ccf,stroke:#333,stroke-width:2px
    style C8 fill:#ccf,stroke:#333,stroke-width:2px
```
Sources:
- [reversecore_mcp/tools/__init__.py:1-7]()
- [reversecore_mcp/tools/__init__.py:98-109]()
- [reversecore_mcp/tools/analysis/__init__.py:49-51]()
- [reversecore_mcp/tools/analysis/__init__.py:128-164]()
- [reversecore_mcp/tools/malware/__init__.py:18-20]()

## Analysis Tools

The `AnalysisToolsPlugin` provides a comprehensive suite of static analysis capabilities. This includes parsing various binary formats (PE, ELF, Mach-O) using LIEF, detecting capabilities with CAPA, extracting strings, analyzing firmware with Binwalk, identifying packers/compilers with Detect It Easy (DIE), and generating signatures. It also offers diffing tools for binary variant analysis and integration with VirusTotal for reputation lookups.

For details on specific tools like `parse_binary_with_lief`, `run_capa`, `run_strings`, `run_binwalk`, `detect_packer`, `generate_yara_rule`, and `vt_lookup`, see [Static Analysis Tools — LIEF, CAPA, Strings, Binwalk, DIE, and Signatures](#3.2).
Sources:
- [reversecore_mcp/tools/analysis/__init__.py:56-59]()
- [reversecore_mcp/tools/analysis/__init__.py:128-164]()

## Radare2 Integration

The `Radare2ToolsPlugin` integrates the powerful Radare2 reverse engineering framework. This plugin manages `R2Session` lifecycles, handles `r2pipe` process management, and exposes a variety of Radare2 functionalities. These include opening and closing files, performing analysis, running arbitrary commands, disassembling functions, and decompiling code using `r2ghidra`. It also supports the R2 ESIL simulator and uses `r2_db` for annotation storage.

For a deep dive into Radare2 sessions, analysis, and Ghidra decompilation, see [Radare2 Integration — Sessions, Analysis, and Ghidra Decompilation](#3.1).
Sources:
- [reversecore_mcp/tools/__init__.py:51]()

## Malware Analysis Tools

The `MalwareToolsPlugin` focuses on tools for threat detection, indicator of compromise (IOC) extraction, YARA scanning, and exploit generation. It includes advanced capabilities such as adaptive vaccine generation (YARA rule generation and binary patching), dormant detector for hidden logic bombs, a vulnerability hunter, and an autonomous hunter pipeline. Other tools cover packer fingerprinting, proof-of-concept (PoC) exploit generation, ROP chain building, heap exploit analysis, and anti-analysis detection.

For more information on these tools, including `adaptive_vaccine`, `dormant_detector`, `vulnerability_hunter`, `extract_iocs`, `run_yara`, `packer_fingerprint`, `generate_poc_exploit`, `build_rop_chain`, `analyze_heap_exploit`, and `detect_anti_analysis`, see [Malware Analysis Tools — Threat Detection, IOCs, YARA, and Exploit Generation](#3.3).
Sources:
- [reversecore_mcp/tools/malware/__init__.py:26-28]()
- [reversecore_mcp/tools/malware/__init__.py:45-55]()

## CVE Hunter

The CVE Hunter subsystem is dedicated to automated vulnerability discovery. It orchestrates a pipeline that includes harness synthesis, hybrid fuzzing (combining AFL++ and angr concolic execution), ASAN crash triaging with CVSS scoring, and PoC minimization using delta-debugging. The `hunt_cve_pipeline` unifies these steps, and the system integrates with a benchmark runner for evaluation.

The benchmark report [artifacts/benchmarks/benchmark_report.md]() and summary [artifacts/benchmarks/benchmark_summary.json]() provide insights into the effectiveness of the CVE discovery process, tracking metrics like True Positive Rate (TPR), Mean Time-to-Crash (MTTC), and PoC minimization.

For a detailed explanation of the automated vulnerability discovery pipeline, see [CVE Hunter — Automated Vulnerability Discovery Pipeline](#3.4).
Sources:
- [reversecore_mcp/tools/__init__.py:34]()
- [artifacts/benchmarks/benchmark_report.md]()
- [artifacts/benchmarks/benchmark_summary.json]()

## Forensics Tools

The `ForensicsToolsPlugin` provides capabilities for memory, network, disk, and artifact analysis. It leverages Volatility3 for memory forensics (e.g., process listing, injection detection, string extraction, module dumping), Scapy for PCAP analysis (connection tracking, stream reconstruction), and Sleuth Kit for disk forensics. The plugin also supports artifact correlation, IoC enrichment, and timeline generation for incident response.

For an in-depth look at memory, network, disk, and artifact analysis tools, see [Forensics Tools — Memory, Network, Disk, and Artifact Analysis](#3.5).
Sources:
- [reversecore_mcp/tools/__init__.py:40-43]()

## Deobfuscation, Dynamic Analysis, and Source Auditing

This category encompasses tools for deobfuscation, dynamic analysis, and source code auditing. The `DeobfuscationToolsPlugin` includes a string decryptor, dead code eliminator, API hash resolver, and a comprehensive deobfuscation pipeline. The `DynamicToolsPlugin` offers a sandbox tracer, memory dumper, network capture, seccomp profile generation, and API hooking capabilities. Additionally, the system provides a source auditor, patch explainer, emulation tools, and fuzzing campaign management.

For more details on these advanced analysis techniques, see [Deobfuscation, Dynamic Analysis, and Source Auditing](#3.6).
Sources:
- [reversecore_mcp/tools/__init__.py:36-37]()

## Common Tools

The `CommonToolsPlugin` provides essential utilities that support various analysis workflows. These include file operations (e.g., `run_file`, `copy_to_workspace`, `scan_workspace`), batch operations, transaction management, and case state tracking. It also facilitates analyst handoffs through bundles, manages an evidence-driven priority queue, and offers planning tools. Meta-tools like `analyze_binary`, `triage_incident`, and `investigate_vulnerability` streamline complex tasks. The plugin also includes an assembler and server monitoring capabilities.

For a comprehensive overview of workspace management, case state, handoffs, and planning tools, see [Common Tools — Workspace, Case State, Handoffs, and Planning](#3.7).
Sources:
- [reversecore_mcp/tools/__init__.py:28-32]()

```mermaid
graph TD
    subgraph "Reversecore MCP Tool Categories"
        A[Analysis Tools] --> A1(Static Analysis);
        A --> A2(Diffing);
        A --> A3(Signature Generation);
        A --> A4(VT Lookup);

        R[Radare2 Integration] --> R1(R2Session Management);
        R --> R2(Binary Analysis);
        R --> R3(Ghidra Decompilation);
        R --> R4(ESIL Simulation);

        M[Malware Analysis] --> M1(Threat Detection);
        M --> M2(IOC Extraction);
        M --> M3(YARA Scanning);
        M --> M4(Exploit Generation);

        C[CVE Hunter] --> C1(Harness Synthesis);
        C --> C2(Hybrid Fuzzing);
        C --> C3(Crash Triaging);
        C --> C4(PoC Minimization);

        F[Forensics Tools] --> F1(Memory Analysis);
        F --> F2(Network Analysis);
        F --> F3(Disk Forensics);
        F --> F4(Artifact Correlation);

        D[Deobfuscation & Dynamic Analysis] --> D1(String Decryption);
        D --> D2(Dead Code Elimination);
        D --> D3(Sandbox Tracing);
        D --> D4(API Hooking);

        O[Common Tools] --> O1(File Operations);
        O --> O2(Case State Tracking);
        O --> O3(Analyst Handoffs);
        O --> O4(Meta-Tools);
    end

    style A fill:#f9f,stroke:#333,stroke-width:2px
    style R fill:#f9f,stroke:#333,stroke-width:2px
    style M fill:#f9f,stroke:#333,stroke-width:2px
    style C fill:#f9f,stroke:#333,stroke-width:2px
    style F fill:#f9f,stroke:#333,stroke-width:2px
    style D fill:#f9f,stroke:#333,stroke-width:2px
    style O fill:#f9f,stroke:#333,stroke-width:2px
```

---

