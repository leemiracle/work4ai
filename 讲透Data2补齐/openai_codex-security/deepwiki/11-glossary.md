<!-- source: DeepWiki mcp.deepwiki.com · repo openai/codex-security · page 11 Glossary · fetched 2026-11-22 -->

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [docs/project-configuration.md](docs/project-configuration.md)
- [plugins/codex-security/.mcp.json](plugins/codex-security/.mcp.json)
- [plugins/codex-security/mcp-app/src/deep-scan/executor.ts](plugins/codex-security/mcp-app/src/deep-scan/executor.ts)
- [plugins/codex-security/mcp-app/src/deep-scan/parent-sandbox.ts](plugins/codex-security/mcp-app/src/deep-scan/parent-sandbox.ts)
- [plugins/codex-security/mcp-app/tests/test_deep_scan_executor.ts](plugins/codex-security/mcp-app/tests/test_deep_scan_executor.ts)
- [plugins/codex-security/mcp-app/tests/test_deep_scan_parent_sandbox.ts](plugins/codex-security/mcp-app/tests/test_deep_scan_parent_sandbox.ts)
- [plugins/codex-security/references/final-report.md](plugins/codex-security/references/final-report.md)
- [plugins/codex-security/scripts/finalize_scan_contract.py](plugins/codex-security/scripts/finalize_scan_contract.py)
- [plugins/codex-security/scripts/report_projection.py](plugins/codex-security/scripts/report_projection.py)
- [plugins/codex-security/scripts/workbench_cli.py](plugins/codex-security/scripts/workbench_cli.py)
- [plugins/codex-security/scripts/workbench_db.py](plugins/codex-security/scripts/workbench_db.py)
- [plugins/codex-security/scripts/workbench_native_indexes.py](plugins/codex-security/scripts/workbench_native_indexes.py)
- [plugins/codex-security/scripts/workbench_scan_history.py](plugins/codex-security/scripts/workbench_scan_history.py)
- [plugins/codex-security/scripts/workbench_target_state.py](plugins/codex-security/scripts/workbench_target_state.py)
- [plugins/codex-security/tests/test_finalize_scan_contract.py](plugins/codex-security/tests/test_finalize_scan_contract.py)
- [plugins/codex-security/tests/test_report_projection.py](plugins/codex-security/tests/test_report_projection.py)
- [plugins/codex-security/tests/test_windows_scan_local_files.py](plugins/codex-security/tests/test_windows_scan_local_files.py)
- [plugins/codex-security/tests/test_workbench_native_index_queries.py](plugins/codex-security/tests/test_workbench_native_index_queries.py)
- [plugins/codex-security/tests/test_workbench_scan_history.py](plugins/codex-security/tests/test_workbench_scan_history.py)
- [plugins/codex-security/tests/test_workbench_scan_history_queries.py](plugins/codex-security/tests/test_workbench_scan_history_queries.py)
- [sdk/typescript/README.md](sdk/typescript/README.md)
- [sdk/typescript/docs/cli.md](sdk/typescript/docs/cli.md)
- [sdk/typescript/schemas/project-config.schema.json](sdk/typescript/schemas/project-config.schema.json)
- [sdk/typescript/scripts/check-package.mjs](sdk/typescript/scripts/check-package.mjs)
- [sdk/typescript/src/api.ts](sdk/typescript/src/api.ts)
- [sdk/typescript/src/cli.ts](sdk/typescript/src/cli.ts)
- [sdk/typescript/src/contract.ts](sdk/typescript/src/contract.ts)
- [sdk/typescript/src/multiscan.ts](sdk/typescript/src/multiscan.ts)
- [sdk/typescript/src/project-config-schema.ts](sdk/typescript/src/project-config-schema.ts)
- [sdk/typescript/src/project-config.ts](sdk/typescript/src/project-config.ts)
- [sdk/typescript/src/runtime.ts](sdk/typescript/src/runtime.ts)
- [sdk/typescript/src/scan-settings.ts](sdk/typescript/src/scan-settings.ts)
- [sdk/typescript/tests-ts/api-runtime-storage.test.ts](sdk/typescript/tests-ts/api-runtime-storage.test.ts)
- [sdk/typescript/tests-ts/api.test.ts](sdk/typescript/tests-ts/api.test.ts)
- [sdk/typescript/tests-ts/cli-authentication.test.ts](sdk/typescript/tests-ts/cli-authentication.test.ts)
- [sdk/typescript/tests-ts/cli-patch.test.ts](sdk/typescript/tests-ts/cli-patch.test.ts)
- [sdk/typescript/tests-ts/cli-project-config.test.ts](sdk/typescript/tests-ts/cli-project-config.test.ts)
- [sdk/typescript/tests-ts/cli-scan-prompts.test.ts](sdk/typescript/tests-ts/cli-scan-prompts.test.ts)
- [sdk/typescript/tests-ts/cli-skills.test.ts](sdk/typescript/tests-ts/cli-skills.test.ts)
- [sdk/typescript/tests-ts/cli-verify-fix.test.ts](sdk/typescript/tests-ts/cli-verify-fix.test.ts)
- [sdk/typescript/tests-ts/cli-workbench.test.ts](sdk/typescript/tests-ts/cli-workbench.test.ts)
- [sdk/typescript/tests-ts/cli.test.ts](sdk/typescript/tests-ts/cli.test.ts)
- [sdk/typescript/tests-ts/contract.test.ts](sdk/typescript/tests-ts/contract.test.ts)
- [sdk/typescript/tests-ts/multiscan-checkout.test.ts](sdk/typescript/tests-ts/multiscan-checkout.test.ts)
- [sdk/typescript/tests-ts/multiscan-recovery.test.ts](sdk/typescript/tests-ts/multiscan-recovery.test.ts)
- [sdk/typescript/tests-ts/multiscan.test.ts](sdk/typescript/tests-ts/multiscan.test.ts)
- [sdk/typescript/tests-ts/package-tar-listing.test.ts](sdk/typescript/tests-ts/package-tar-listing.test.ts)
- [sdk/typescript/tests-ts/project-config.test.ts](sdk/typescript/tests-ts/project-config.test.ts)
- [sdk/typescript/tests-ts/runtime.test.ts](sdk/typescript/tests-ts/runtime.test.ts)
- [sdk/typescript/tests-ts/scan-resume.test.ts](sdk/typescript/tests-ts/scan-resume.test.ts)
- [sdk/typescript/tests-ts/workbench-scan-history.test.ts](sdk/typescript/tests-ts/workbench-scan-history.test.ts)

</details>



## Purpose and Scope
This page provides a comprehensive glossary of codebase-specific terms, jargon, abbreviations, and domain concepts used across the Codex Security TypeScript SDK, CLI, Python plugin scripts, Model Context Protocol (MCP) server, and persistent workbench layer. It maps high-level security concepts to their exact code implementations and data structures.

---

## 1. Scan Contracts and Findings

### Scan Contract
The canonical specification and structural requirements governing scan output artifacts, including `scan-manifest.json`, finding schemas, and coverage validation.
* **Code Pointer:** `[sdk/typescript/src/contract.ts:1-50]()`
* **Sources:** `[sdk/typescript/src/contract.ts:1-50]()`

### Sealed Scan
A finalized, immutable scan state where the manifest is cryptographically hashed, verified, and sealed against further modification.
* **Code Pointer:** `[plugins/codex-security/scripts/finalize_scan_contract.py:40-60]()`
* **Sources:** `[plugins/codex-security/scripts/finalize_scan_contract.py:40-60]()`

### Occurrence ID
A unique, persistent identifier generated per vulnerability instance found during scan execution, enabling stable tracking across triage and remediation cycles.
* **Code Pointer:** `[plugins/codex-security/scripts/workbench_db.py:165-170]()`
* **Sources:** `[plugins/codex-security/scripts/workbench_db.py:165-170]()`

### Fingerprint
A derived hash combining the Target ID, Rule ID, Anchor, and instance characteristics to maintain stable finding tracking across code refactoring and subsequent scans.
* **Code Pointer:** `[sdk/typescript/_bundled_plugin/references/scan-contract.md:53-57]()`
* **Sources:** `[sdk/typescript/_bundled_plugin/references/scan-contract.md:53-57]()`

### Coverage Document
An artifact detailing the exact files, directories, paths, and scope limitations successfully analyzed versus excluded during a scan run.
* **Code Pointer:** `[sdk/typescript/src/cli.ts:78-78]()`
* **Sources:** `[sdk/typescript/src/cli.ts:78-78]()`

---

## 2. Persistence and Workspaces

### Workbench
The persistent SQLite state layer holding workspaces, scan history, finding triage states, remediation records, and feedback metrics.
* **Code Pointer:** `[plugins/codex-security/scripts/workbench_db.py:1-25]()`
* **Sources:** `[plugins/codex-security/scripts/workbench_db.py:1-25]()`

### Workspace
A project-scoped logical grouping within the workbench database that segregates distinct codebases, repositories, or checkouts.
* **Code Pointer:** `[plugins/codex-security/scripts/workbench_db.py:60-65]()`
* **Sources:** `[plugins/codex-security/scripts/workbench_db.py:60-65]()`

### Repository Generation
A version-controlled iteration or snapshot identifier tracking changes in target repository structure and worktree identity over time.
* **Code Pointer:** `[plugins/codex-security/scripts/workbench_target_state.py:151-157]()`
* **Sources:** `[plugins/codex-security/scripts/workbench_target_state.py:151-157]()`

---

## 3. Execution Modes and Campaigns

### Deep Scan
An exhaustive, multi-pass analysis mode providing higher recall via iterative sub-agent prompting, verification, and artifact validation.
* **Code Pointer:** `[sdk/typescript/src/api.ts:121-126]()`
* **Sources:** `[sdk/typescript/src/api.ts:121-126]()`

### Component Scan
Scans targeted at distinct subdirectories, packages, or architectural boundaries within a larger monolithic repository.
* **Code Pointer:** `[README.md:21-22]()`
* **Sources:** `[README.md:21-22]()`

### Multiscan Campaign
An engine coordinating bulk, parallel scans across multiple disparate repositories using inventory lists and worker pools.
* **Code Pointer:** `[sdk/typescript/tests-ts/cli.test.ts:169-202]()`
* **Sources:** `[sdk/typescript/tests-ts/cli.test.ts:169-202]()`

### Ledger
The `results.jsonl` persistence log recording progress, token usage, and results during multiscan campaigns and session polling.
* **Code Pointer:** `[sdk/typescript/tests-ts/support/json.js:1-5]()`
* **Sources:** `[sdk/typescript/tests-ts/support/json.js:1-5]()`

### Supervisor Lock
File-based synchronization locks preventing race conditions in parallel multi-process scans and campaign execution.
* **Code Pointer:** `[plugins/codex-security/scripts/workbench_db.py:192-213]()`
* **Sources:** `[plugins/codex-security/scripts/workbench_db.py:192-213]()`

---

## 4. Security Infrastructure and Sandboxing

### Credential Home
An isolated configuration directory (`.codex-home`) storing authentication tokens, keys, and provider state securely away from user repositories.
* **Code Pointer:** `[sdk/typescript/docs/cli.md:130-135]()`
* **Sources:** `[sdk/typescript/docs/cli.md:130-135]()`

### Protected Root
Security boundaries preventing the scanner from writing output files or modifying assets within sensitive parent paths.
* **Code Pointer:** `[sdk/typescript/tests-ts/api.test.ts:58-58]()`
* **Sources:** `[sdk/typescript/tests-ts/api.test.ts:58-58]()`

### Parent Sandbox
The controlled execution environment and privilege containment configuration managed by the deep scan coordinator.
* **Code Pointer:** `[plugins/codex-security/mcp-app/tests/support/fake-codex-fixture.ts:30-32]()`
* **Sources:** `[plugins/codex-security/mcp-app/tests/support/fake-codex-fixture.ts:30-32]()`

### Permission Profile
Security profiles (such as read-only or restricted subagent profiles) enforced during deep scan worker execution.
* **Code Pointer:** `[plugins/codex-security/mcp-app/tests/test_deep_scan_executor.ts:28-32]()`
* **Sources:** `[plugins/codex-security/mcp-app/tests/test_deep_scan_executor.ts:28-32]()`

---

## 5. Workflow and Integration Concepts

### Handoff
Serialization mechanisms transferring state or context between MCP servers and workbench processes.
* **Code Pointer:** `[plugins/codex-security/scripts/workbench_db.py:58-58]()`
* **Sources:** `[plugins/codex-security/scripts/workbench_db.py:58-58]()`

### Source Key
Identifiers tracking external scanner origins (such as Semgrep or Snyk) during findings import and normalization.
* **Code Pointer:** `[sdk/typescript/src/cli.ts:131-158]()`
* **Sources:** `[sdk/typescript/src/cli.ts:131-158]()`

### Private Inbox
Secure, permission-restricted directories used to stage and ingest asynchronous scan submissions and local imports.
* **Code Pointer:** `[sdk/typescript/src/runtime.ts:140-150]()`
* **Sources:** `[sdk/typescript/src/runtime.ts:140-150]()`

### Saved Submission
Recorded payloads of external imports or cloud publications kept for resumption and audit.
* **Code Pointer:** `[sdk/typescript/src/api.ts:134-138]()`
* **Sources:** `[sdk/typescript/src/api.ts:134-138]()`

### Knowledge Base
Curated architecture, design, and security guidance files loaded to inform model prompts and policy generation.
* **Code Pointer:** `[sdk/typescript/src/knowledge-base.ts:189-194]()`
* **Sources:** `[sdk/typescript/src/knowledge-base.ts:189-194]()`

---

## 6. Ecosystem and Delivery Artifacts

### Daybreak
Opt-in feature flag and entitlement for advanced Trusted Access for Cyber capabilities.
* **Code Pointer:** `[sdk/typescript/src/cli.ts:7-7]()`
* **Sources:** `[sdk/typescript/src/cli.ts:7-7]()`

### SASTbench
Calibration and evaluation dataset suites used in eval harnesses to test triage and detection accuracy.
* **Code Pointer:** `[README.md:99-102]()`
* **Sources:** `[README.md:99-102]()`

### Native Artifact
Platform-specific compiled binaries or assets (such as Rust native modules) bundled with the extension or plugin.
* **Code Pointer:** `[sdk/typescript/scripts/check-package.mjs:1-29]()`
* **Sources:** `[sdk/typescript/scripts/check-package.mjs:1-29]()`

### plugin-files.json
The manifest enumerating all file paths required to bundle and distribute the Codex Security plugin.
* **Code Pointer:** `[sdk/typescript/scripts/check-package.mjs:37-41]()`
* **Sources:** `[sdk/typescript/scripts/check-package.mjs:37-41]()`

### MCP App
The Model Context Protocol server integration providing artifact tools, resources, and workbench bridging.
* **Code Pointer:** `[plugins/codex-security/mcp-app/tests/test_deep_scan_executor.ts:1-69]()`
* **Sources:** `[plugins/codex-security/mcp-app/tests/test_deep_scan_executor.ts:1-69]()`

### cs_artifacts
Dedicated local HTTP or IPC endpoints/servers exposed to serve artifacts securely to workers.
* **Code Pointer:** `[plugins/codex-security/mcp-app/tests/test_deep_scan_executor.ts:149-149]()`
* **Sources:** `[plugins/codex-security/mcp-app/tests/test_deep_scan_executor.ts:149-149]()`

---

## Implementation Diagrams

### Diagram 1: Natural Language Space to Code Entity Space - Scan Execution
```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        NLScan[""Run a Deep Scan with Policy""]
    end

    subgraph "CodeEntitySpace"
        ClassCodexSec[""Class: CodexSecurity in sdk/typescript/src/api.ts""]
        RunMethod[""Method: run()""]
        Preflight[""Method: preflight()""]
        Target[""Function: normalizeTarget()""]

        ClassCodexSec --> RunMethod
        RunMethod --> Preflight
        RunMethod --> Target
    end

    NLScan -.-> RunMethod
```
**Sources:** `[sdk/typescript/src/api.ts:210-242]`, `[sdk/typescript/src/targets.ts:73-73]`

### Diagram 2: Natural Language Space to Code Entity Space - Persistence & Triage
```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        NLTriage[""Triage Finding and Inspect History""]
    end

    subgraph "CodeEntitySpace"
        WorkbenchDB[""Script: workbench_db.py""]
        NativeIndexes[""Script: workbench_native_indexes.py""]
        TableOccurrences[""Table: finding_occurrences""]
        TableTriage[""Table: finding_triage""]

        WorkbenchDB --> TableOccurrences
        WorkbenchDB --> TableTriage
        NativeIndexes --> TableOccurrences
    end

    NLTriage -.-> WorkbenchDB
```
**Sources:** `[plugins/codex-security/scripts/workbench_db.py:2-23]`, `[plugins/codex-security/scripts/workbench_native_indexes.py:75-80]`

---

## Summary of Core Code Jargon

| Term | Domain | Code Reference |
| :--- | :--- | :--- |
| **Scan Contract** | Artifacts | `[sdk/typescript/src/contract.ts:1-50]()` |
| **Workbench** | Persistence | `[plugins/codex-security/scripts/workbench_db.py:1-25]()` |
| **Credential Home** | Security | `[sdk/typescript/docs/cli.md:130-135]()` |
| **Multiscan Campaign** | Execution | `[sdk/typescript/tests-ts/cli.test.ts:169-202]()` |
| **plugin-files.json** | Packaging | `[sdk/typescript/scripts/check-package.mjs:37-41]()` |

**Sources:** `[sdk/typescript/src/contract.ts:1-50]`, `[plugins/codex-security/scripts/workbench_db.py:1-25]`, `[sdk/typescript/scripts/check-package.mjs:37-41]`