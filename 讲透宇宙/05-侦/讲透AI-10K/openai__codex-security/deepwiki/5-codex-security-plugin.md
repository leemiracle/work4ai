<!-- source: DeepWiki mcp.deepwiki.com · repo openai/codex-security · page 5 Codex Security Plugin · fetched 2026-11-19 -->

# Codex Security Plugin

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [plugins/codex-security/.app.json](plugins/codex-security/.app.json)
- [plugins/codex-security/mcp-app/helpers-main.ts](plugins/codex-security/mcp-app/helpers-main.ts)
- [plugins/codex-security/mcp-app/scripts/build_mcp_app.mjs](plugins/codex-security/mcp-app/scripts/build_mcp_app.mjs)
- [plugins/codex-security/plugin-files.json](plugins/codex-security/plugin-files.json)
- [plugins/codex-security/pyproject.toml](plugins/codex-security/pyproject.toml)
- [plugins/codex-security/requirements-test.txt](plugins/codex-security/requirements-test.txt)
- [plugins/codex-security/scripts/workbench_constants.py](plugins/codex-security/scripts/workbench_constants.py)
- [plugins/codex-security/scripts/workbench_source_scopes.py](plugins/codex-security/scripts/workbench_source_scopes.py)
- [plugins/codex-security/skills/cloud-findings/SKILL.md](plugins/codex-security/skills/cloud-findings/SKILL.md)
- [plugins/codex-security/skills/cloud-findings/agents/openai.yaml](plugins/codex-security/skills/cloud-findings/agents/openai.yaml)
- [plugins/codex-security/tests/test_git_inventory_regressions.py](plugins/codex-security/tests/test_git_inventory_regressions.py)
- [plugins/codex-security/tests/test_plugin_contract.py](plugins/codex-security/tests/test_plugin_contract.py)
- [plugins/codex-security/tests/test_scan_contract_examples.py](plugins/codex-security/tests/test_scan_contract_examples.py)
- [sdk/typescript/.gitignore](sdk/typescript/.gitignore)
- [sdk/typescript/scripts/build-plugin.mjs](sdk/typescript/scripts/build-plugin.mjs)
- [sdk/typescript/tests-ts/build-plugin.test.ts](sdk/typescript/tests-ts/build-plugin.test.ts)
- [sdk/typescript/tests-ts/fixtures/loaded-bundle-build.mjs](sdk/typescript/tests-ts/fixtures/loaded-bundle-build.mjs)
- [sdk/typescript/tests-ts/fixtures/locked-bundle-build.mjs](sdk/typescript/tests-ts/fixtures/locked-bundle-build.mjs)
- [sdk/typescript/tests-ts/plugin-apps.test.ts](sdk/typescript/tests-ts/plugin-apps.test.ts)

</details>



This page provides an overview of the `plugins/codex-security` package, which serves as the core Python- and TypeScript-based execution engine for Codex Security. It houses the domain logic for security scanning, vulnerability analysis, finding triage, and remediation, packaging them alongside agent skills, Python helper scripts, reference documents, an MCP application, and native Rust modules.

As a PARENT page, this section offers a high-level architectural summary of the plugin components. For in-depth technical details, refer to the child pages linked throughout.

Sources: [plugins/codex-security/plugin-files.json:1-161](), [plugins/codex-security/tests/test_plugin_contract.py:1-62]()

---

## Plugin Manifest and App Definition

The Codex Security plugin is defined by a declarative manifest at `.codex-plugin/plugin.json`, which configures its identity, version, available skills directory, and MCP server bindings [plugins/codex-security/tests/test_plugin_contract.py:23-39](). Connection definitions and optional integrations (such as the Cloud connection) are registered via `.app.json` and `.mcp.json` [plugins/codex-security/tests/test_plugin_contract.py:63-83]().

```mermaid
graph TD
    subgraph "Plugin Definition"
        Manifest[".codex-plugin/plugin.json"]
        AppJson[".app.json"]
        McpJson[".mcp.json"]
    end

    subgraph "Execution Assets"
        Skills["skills/"]
        Scripts["scripts/"]
        References["references/"]
        Native["native/"]
    end

    Manifest --> Skills
    Manifest --> McpJson
    AppJson --> CloudConn["codex-security-cloud"]
    McpJson --> McpServer["codex-security MCP"]
    McpServer --> Scripts
    Skills --> References
```
Sources: [plugins/codex-security/plugin-files.json:1-35](), [plugins/codex-security/tests/test_plugin_contract.py:23-83]()

---

## 5.1 Skills and Agent Workflows

The `skills/` directory contains modular agent definitions and Markdown contracts (`SKILL.md`) paired with YAML configurations (`agents/openai.yaml`) [plugins/codex-security/tests/test_plugin_contract.py:91-116](). These skills govern security workflows ranging from broad repository audits (`security-scan`, `deep-security-scan`, `security-diff-scan`) to focused triage, validation, attack path analysis, and patching (`fix-finding`, `verify-fix`, `triage-finding`, `define-security-policy`).

For details on skill contracts, frontmatter validation, and agent dispatch, see [Skills and Agent Workflows](#5.1).

Sources: [plugins/codex-security/plugin-files.json:122-161](), [plugins/codex-security/tests/test_plugin_contract.py:91-116]()

---

## 5.2 Python Plugin Scripts

The `scripts/` directory houses a comprehensive library of Python helpers that perform artifact finalization, report projections, candidate normalization, inventory generation, and SQLite database snapshots [plugins/codex-security/plugin-files.json:66-121](). These scripts bridge the gap between unstructured LLM outputs and deterministic code entity models.

For details on script APIs, helper execution, and the pytest test suite layout, see [Python Plugin Scripts](#5.2).

Sources: [plugins/codex-security/plugin-files.json:66-121](), [plugins/codex-security/pyproject.toml:1-8]()

---

## 5.3 Scan Artifacts and Reference Documents

Codex Security relies on strict schemas and canonical reference documents stored under `references/` and `schemas/` [plugins/codex-security/plugin-files.json:36-65](). These documents define finding schemas, scan manifest structures, artifact storage conventions, and core guidance rules (such as `core-scan.md`, `scan-prologue.md`, and `final-report.md`) that guide agent behavior during multi-pass investigations.

For details on artifact layouts, storage conventions, and report/SARIF projections, see [Scan Artifacts and Reference Documents](#5.3).

Sources: [plugins/codex-security/plugin-files.json:36-65]()

---

## 5.4 Native Rust Module

The `native/` directory contains a high-performance Rust crate (`lib.rs`, `windows.rs`, `unix.rs`) compiled into native node bindings (`.node`) across multiple platforms [sdk/typescript/tests-ts/build-plugin.test.ts:1-30](). These native modules support fast file system scanning, path validation, and platform-specific POSIX/Windows permission hardening.

For details on the Rust build scripts, binding `.mts` wrappers, prebuilt artifact caching, and CI workflows, see [Native Rust Module](#5.4).

Sources: [plugins/codex-security/plugin-files.json:17-30](), [sdk/typescript/tests-ts/build-plugin.test.ts:128-185]()

---

## Natural Language to Code Entity Mapping

The following diagrams bridge natural language workflow intent to concrete code entities within the Codex Security plugin.

### Diagram 1: Finding Discovery & Normalization
```mermaid
graph LR
    subgraph "Natural Language Space"
        NL_Disc["'Discover vulnerabilities and candidates'"]
        NL_Norm["'Normalize finding metadata and CWEs'"]
    end

    subgraph "Code Entity Space"
        Skill_Disc["finding-discovery/SKILL.md"]
        Script_Norm["finalize_scan_contract.py"]
        Schema_Finding["schemas/findings.schema.json"]
    end

    NL_Disc -- "Invokes agent" --> Skill_Disc
    NL_Norm -- "Executed by" --> Script_Norm
    Script_Norm -- "Validates against" --> Schema_Finding
```
Sources: [plugins/codex-security/plugin-files.json:58-74](), [plugins/codex-security/tests/test_plugin_contract.py:91-116]()

### Diagram 2: Policy & Remediation Execution
```mermaid
graph LR
    subgraph "Natural Language Space"
        NL_Policy["'Define security policy and threat model'"]
        NL_Fix["'Fix vulnerability and verify patch'"]
    end

    subgraph "Code Entity Space"
        Skill_Policy["define-security-policy/SKILL.md"]
        Skill_Fix["fix-finding/SKILL.md"]
        Ref_Guidance["references/security-guidance.md"]
        Script_Workbench["workbench_remediation.py"]
    end

    NL_Policy -- "Guided by" --> Skill_Policy
    NL_Policy -- "Uses ref" --> Ref_Guidance
    NL_Fix -- "Triggered by" --> Skill_Fix
    Skill_Fix -- "Managed by" --> Script_Workbench
```
Sources: [plugins/codex-security/plugin-files.json:50-108](), [plugins/codex-security/tests/test_plugin_contract.py:91-116]()

---

