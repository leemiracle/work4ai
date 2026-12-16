<!-- source: DeepWiki mcp.deepwiki.com · repo sjkim1127/Reversecore_MCP · page 10 YARA Rules and Detection Signatures · fetched 2026-11-16 -->

# YARA Rules and Detection Signatures

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [reports/MAR-20260624-145119.md](reports/MAR-20260624-145119.md)
- [reports/MAR-20260624-145412.md](reports/MAR-20260624-145412.md)
- [reversecore_mcp/core/extension.py](reversecore_mcp/core/extension.py)
- [reversecore_mcp/core/memory.py](reversecore_mcp/core/memory.py)
- [reversecore_mcp/core/sast/python_ast_scanner.py](reversecore_mcp/core/sast/python_ast_scanner.py)
- [reversecore_mcp/core/sast/rule_manager.py](reversecore_mcp/core/sast/rule_manager.py)
- [reversecore_mcp/tools/malware/yara_tools.py](reversecore_mcp/tools/malware/yara_tools.py)
- [reversecore_mcp/tools/report/email.py](reversecore_mcp/tools/report/email.py)
- [scripts/generate-ci-yara-rules.py](scripts/generate-ci-yara-rules.py)
- [scripts/test-all-mcp-tools.py](scripts/test-all-mcp-tools.py)
- [tests/unit/core/sast/test_python_ast_scanner.py](tests/unit/core/sast/test_python_ast_scanner.py)
- [tests/unit/core/sast/test_rule_manager.py](tests/unit/core/sast/test_rule_manager.py)
- [tests/unit/core/test_extension.py](tests/unit/core/test_extension.py)
- [tests/unit/core/test_extension_registry.py](tests/unit/core/test_extension_registry.py)
- [tests/unit/core/test_mitre_mapper.py](tests/unit/core/test_mitre_mapper.py)
- [tests/unit/tools/malware/test_ioc_tools.py](tests/unit/tools/malware/test_ioc_tools.py)
- [tests/unit/tools/malware/test_yara_tools.py](tests/unit/tools/malware/test_yara_tools.py)

</details>



## Purpose and Scope

This page provides a high-level overview of the static detection and signature subsystems within Reversecore MCP. The subsystem comprises two main pillars: a modular library of binary YARA rules located in `rules/` for compiled artifact inspection [reversecore_mcp/tools/malware/yara_tools.py:49-59](), and a Static Application Security Testing (SAST) engine located in `reversecore_mcp/core/sast/` for source-level vulnerability detection [reversecore_mcp/core/sast/python_ast_scanner.py:1-124](). 

As a parent page, this document outlines the high-level architecture and cross-subsystem integration. For deep technical specifications, rule indices, and scanner implementations, refer to the respective child pages.

---

## Detection Subsystems Architecture

The detection framework bridges binary and source-level artifact analysis, feeding matched signatures and AST findings directly into evidence collection and MITRE ATT&CK mapping pipelines [reversecore_mcp/core/mitre_mapper.py:64-74]().

```mermaid
graph TD
    subgraph "Detection Framework"
        A["Binary Artifacts"] -->|Binary Scan| B["run_yara\n(yara_tools.py)"]
        C["Source Code"] -->|AST / Regex Scan| D["PythonASTScanner\n(python_ast_scanner.py)"]
        
        B -->|YARA Match Results| E["Evidence & IOC Extraction"]
        D -->|SAST Findings| E
        
        E -->|Indicators| F["MITREMapper\n(mitre_mapper.py)"]
        F -->|Tactics & Techniques| G["Analysis Report & Case State"]
    end
```
**Sources:** `reversecore_mcp/tools/malware/yara_tools.py`, `reversecore_mcp/core/sast/python_ast_scanner.py`, `reversecore_mcp/core/mitre_mapper.py`

---

## 1. YARA Rule Library

The YARA rule library (`rules/`) provides targeted detection capabilities for compiled binaries, organized into functional domains including cryptographic constants, process injection techniques, exploit heuristics, and malware behavior patterns [reversecore_mcp/tools/malware/yara_tools.py:22-22](). The master import index (`index.yar`) aggregates these modules for unified execution via `run_yara` [reversecore_mcp/tools/malware/yara_tools.py:140-150]().

For comprehensive details on directory layouts, namespace imports, and individual rule semantics across crypto, injection, exploits, and malware categories, see [YARA Rule Categories and Index](#10.1).

**Sources:** `reversecore_mcp/tools/malware/yara_tools.py`

---

## 2. SAST Engine and Rule Management

The static application security testing (SAST) subsystem (`reversecore_mcp/core/sast/`) handles source-level auditing [reversecore_mcp/core/sast/python_ast_scanner.py:1-124](). It features a Python Abstract Syntax Tree (AST) visitor that performs structural checks (such as verifying `shell=True` on subprocess calls or checking loader safety in `yaml.load`) to minimize false positives compared to naive regex scanning [reversecore_mcp/core/sast/python_ast_scanner.py:30-108](). The `SASTRuleManager` handles YAML rule loading, custom configuration overrides, and language normalization [reversecore_mcp/core/sast/rule_manager.py:34-122]().

```mermaid
graph TD
    subgraph "SAST Subsystem"
        H["SASTRuleManager\n(rule_manager.py)"] -->|Loads YAML Rules| I["SASTRule Data Class"]
        I -->|Rules List| J["PythonASTScanner\n(python_ast_scanner.py)"]
        K["Python Source Code"] -->|ast.parse| J
        J -->|SASTFindings| L["Vulnerability Reporting"]
    end
```
**Sources:** `reversecore_mcp/core/sast/python_ast_scanner.py`, `reversecore_mcp/core/sast/rule_manager.py`

For deep technical details on AST parsing visitor patterns, fallback regex matching, default rules configuration, and MITRE mapper integration, see [SAST Engine — Python AST Scanner and Rule Manager](#10.2).

---

## Child Pages

- [YARA Rule Categories and Index](#10.1) — Detailed walkthrough of the `rules/` directory structure, master `index.yar` imports, and specific rule categories (crypto, injection, exploits, malware).
- [SAST Engine — Python AST Scanner and Rule Manager](#10.2) — Detailed breakdown of `core/sast/`, including `PythonASTScanner`, `SASTRuleManager`, default YAML rules, and security auditing workflows.

---

