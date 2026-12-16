<!-- source: DeepWiki mcp.deepwiki.com · repo SpecterOps/skills · page 8 Glossary · fetched 2026-11-16 -->

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.agents/plugins/marketplace.json](.agents/plugins/marketplace.json)
- [.claude-plugin/marketplace.json](.claude-plugin/marketplace.json)
- [README.md](README.md)
- [agents/architect.toml](agents/architect.toml)
- [agents/bloodhound-analyst.toml](agents/bloodhound-analyst.toml)
- [agents/code-reviewer.toml](agents/code-reviewer.toml)
- [agents/domain-ops.toml](agents/domain-ops.toml)
- [agents/internal-network-recon.toml](agents/internal-network-recon.toml)
- [agents/ludus.toml](agents/ludus.toml)
- [agents/mythic-developer.toml](agents/mythic-developer.toml)
- [agents/osint-recon.toml](agents/osint-recon.toml)
- [agents/planner.toml](agents/planner.toml)
- [plugins/bloodhound/skills/openhound-development/SKILL.md](plugins/bloodhound/skills/openhound-development/SKILL.md)
- [plugins/bloodhound/skills/openhound-development/references/architecture.md](plugins/bloodhound/skills/openhound-development/references/architecture.md)
- [plugins/c2-outflankc2/skills/oc2-bof-script-development/SKILL.md](plugins/c2-outflankc2/skills/oc2-bof-script-development/SKILL.md)
- [plugins/c2-outflankc2/skills/oc2-bof-script-development/references/bof-port-v2-to-v3.md](plugins/c2-outflankc2/skills/oc2-bof-script-development/references/bof-port-v2-to-v3.md)
- [plugins/c2-outflankc2/skills/oc2-bof-script-development/references/v2/bof-authoring.md](plugins/c2-outflankc2/skills/oc2-bof-script-development/references/v2/bof-authoring.md)
- [plugins/c2-outflankc2/skills/oc2-bof-script-development/references/v2/bof-examples.md](plugins/c2-outflankc2/skills/oc2-bof-script-development/references/v2/bof-examples.md)
- [plugins/go-review/README.md](plugins/go-review/README.md)
- [plugins/go-review/scripts/finalize_run.py](plugins/go-review/scripts/finalize_run.py)
- [plugins/go-review/scripts/prepare_review.py](plugins/go-review/scripts/prepare_review.py)
- [plugins/go-review/scripts/test_finalize_run.py](plugins/go-review/scripts/test_finalize_run.py)
- [plugins/go-review/scripts/test_prepare_review.py](plugins/go-review/scripts/test_prepare_review.py)
- [plugins/go-review/skills/go-review/SKILL.md](plugins/go-review/skills/go-review/SKILL.md)
- [plugins/tradecraft-linux/.codex-plugin/plugin.json](plugins/tradecraft-linux/.codex-plugin/plugin.json)
- [plugins/tradecraft-linux/README.md](plugins/tradecraft-linux/README.md)
- [plugins/tradecraft-linux/ownership.json](plugins/tradecraft-linux/ownership.json)
- [plugins/tradecraft-linux/skills/README.md](plugins/tradecraft-linux/skills/README.md)
- [plugins/tradecraft-linux/skills/linux-process-injection/SKILL.md](plugins/tradecraft-linux/skills/linux-process-injection/SKILL.md)
- [plugins/tradecraft-linux/skills/linux-process-injection/agents/openai.yaml](plugins/tradecraft-linux/skills/linux-process-injection/agents/openai.yaml)
- [plugins/tradecraft-linux/skills/linux-process-injection/assets/icon.png](plugins/tradecraft-linux/skills/linux-process-injection/assets/icon.png)
- [plugins/tradecraft-linux/skills/linux-process-injection/assets/icon.svg](plugins/tradecraft-linux/skills/linux-process-injection/assets/icon.svg)
- [plugins/tradecraft-linux/skills/linux-process-injection/references/capability-matrix.md](plugins/tradecraft-linux/skills/linux-process-injection/references/capability-matrix.md)
- [plugins/tradecraft-mac/.codex-plugin/plugin.json](plugins/tradecraft-mac/.codex-plugin/plugin.json)
- [plugins/tradecraft-mac/README.md](plugins/tradecraft-mac/README.md)
- [plugins/tradecraft-mac/ownership.json](plugins/tradecraft-mac/ownership.json)
- [plugins/tradecraft-mac/skills/README.md](plugins/tradecraft-mac/skills/README.md)
- [plugins/tradecraft-mac/skills/macos-initial-access/SKILL.md](plugins/tradecraft-mac/skills/macos-initial-access/SKILL.md)
- [plugins/tradecraft-mac/skills/macos-initial-access/agents/openai.yaml](plugins/tradecraft-mac/skills/macos-initial-access/agents/openai.yaml)
- [plugins/tradecraft-mac/skills/macos-initial-access/assets/icon.png](plugins/tradecraft-mac/skills/macos-initial-access/assets/icon.png)
- [plugins/tradecraft-mac/skills/macos-initial-access/assets/icon.svg](plugins/tradecraft-mac/skills/macos-initial-access/assets/icon.svg)
- [plugins/tradecraft-mac/skills/macos-initial-access/references/app-bundles.md](plugins/tradecraft-mac/skills/macos-initial-access/references/app-bundles.md)
- [tools/maintenance/catalog.toml](tools/maintenance/catalog.toml)
- [tools/maintenance/just/bloodhound.just](tools/maintenance/just/bloodhound.just)
- [tools/maintenance/just/core.just](tools/maintenance/just/core.just)
- [tools/maintenance/pyproject.toml](tools/maintenance/pyproject.toml)
- [tools/maintenance/recipes.toml](tools/maintenance/recipes.toml)
- [tools/maintenance/toolchain.toml](tools/maintenance/toolchain.toml)
- [tools/maintenance/uv.lock](tools/maintenance/uv.lock)
- [tools/repo_maintenance/checks/check_policy.py](tools/repo_maintenance/checks/check_policy.py)

</details>



## Purpose and Scope

This glossary defines codebase-specific terms, jargon, abbreviations, and domain concepts required by onboarding engineers working within the SpecterOps skills repository (`https://github.com/SpecterOps/skills`). Each term includes precise technical definitions, operational context, and relevant code pointers.

Sources: `README.md:1-133()`, `.claude-plugin/marketplace.json:1-152()`

---

## Core Architecture & Metadata Terms

### Plugin
A modular collection of AI assistant capabilities, containing manifests for Codex (`.codex-plugin/plugin.json`) and Claude Code (`.claude-plugin/plugin.json`), paired with skill instructions, assets, and optional Model Context Protocol (MCP) integrations.
- Code pointers: `README.md:7-12()`, `.claude-plugin/marketplace.json:10-151()`
- Sources: `README.md:1-133()`, `.claude-plugin/marketplace.json:1-152()`

### Skill
A standalone markdown instruction file (`SKILL.md`) defining prompts, routing rules, and tradecraft guidance for specific tasks. Skills can be installed via package managers or embedded inside plugins.
- Code pointers: `README.md:86-93()`, `plugins/bloodhound/skills/openhound-development/SKILL.md:1-41()`
- Sources: `README.md:1-133()`, `plugins/bloodhound/skills/openhound-development/SKILL.md:1-41()`

### Agent
A specialized subagent configuration (`.toml` or `.yaml`) under `agents/` that defines model parameters, sandbox behaviors, and bound skills for AI execution environments.
- Code pointers: `agents/architect.toml`, `agents/planner.toml`
- Sources: `README.md:1-133()`

### MCP (Model Context Protocol)
An open protocol enabling AI assistants to securely connect to external tools, databases, and APIs (e.g., BloodHound, Ghostwriter, Binary Ninja) via stdio or HTTP.
- Code pointers: `README.md:31-64()`, `tools/maintenance/catalog.toml:28-30()`
- Sources: `README.md:1-133()`, `tools/maintenance/catalog.toml:1-105()`

### Catalog TOML
The central manifest file (`tools/maintenance/catalog.toml`) that tracks all plugins, their publication surfaces, and MCP requirements across the repository.
- Code pointers: `tools/maintenance/catalog.toml:1-105()`
- Sources: `tools/maintenance/catalog.toml:1-105()`

### Ownership JSON
Metadata files (`ownership.json`) located within plugin directories that declare component maintainers, security contacts, and operational boundaries.
- Code pointers: `plugins/tradecraft-linux/ownership.json()`, `plugins/tradecraft-mac/ownership.json()`
- Sources: `README.md:1-133()`

### Publication Surface
The supported platform deployment targets for a plugin, denoted in `catalog.toml` as `codex` or `claude`.
- Code pointers: `tools/maintenance/catalog.toml:3-5()`, `tools/maintenance/catalog.toml:28-30()`
- Sources: `tools/maintenance/catalog.toml:1-105()`

```mermaid
graph TD
    A["CatalogTOMLtools/maintenance/catalog.toml:1-105"] --> B["PluginNameplugins/bloodhound"]
    B --> C["CodexManifest.codex-plugin/plugin.json"]
    B --> D["ClaudeManifest.claude-plugin/plugin.json"]
    B --> E["SkillSKILL.md"]
```
Sources: `tools/maintenance/catalog.toml:1-105()`, `README.md:1-133()`

---

## BloodHound & Data Engineering Concepts

### OpenGraph
The generalized graph schema and query specification language used across BloodHound and its extended collectors for attack-path analytics.
- Code pointers: `plugins/bloodhound/README.md()`, `plugins/bloodhound/skills/openhound-development/SKILL.md:25-25()`
- Sources: `plugins/bloodhound/skills/openhound-development/SKILL.md:1-41()`

### OpenHound
The modular collector development framework under the BloodHound plugin used to ingest external data sources into OpenGraph structures.
- Code pointers: `plugins/bloodhound/skills/openhound-development/SKILL.md:8-19()`
- Sources: `plugins/bloodhound/skills/openhound-development/SKILL.md:1-41()`

### DLT (Data Load Tool)
A pythonic data loading framework utilized by OpenHound collectors for schema definition, extraction pipelines, normalization, and sink transport.
- Code pointers: `plugins/bloodhound/skills/openhound-development/SKILL.md:27-28()`
- Sources: `plugins/bloodhound/skills/openhound-development/SKILL.md:1-41()`

### BloodHound
An enterprise security graph platform illustrating active directory and Azure attack paths.
- Code pointers: `README.md:34-44()`, `README.md:119-119()`
- Sources: `README.md:1-133()`

### AzureHound
A data collector designed to enumerate Azure and Entra ID object graphs for analysis within BloodHound.
- Code pointers: `README.md:119-119()`
- Sources: `README.md:1-133()`

### LookupManager
A core architectural component in OpenHound and preprocessing pipelines that resolves entity mappings, identifiers, and cross-references during data transformation.
- Code pointers: `plugins/bloodhound/skills/openhound-development/SKILL.md:30-30()`
- Sources: `plugins/bloodhound/skills/openhound-development/SKILL.md:1-41()`

---

## Command & Control & Operating System Tradecraft

### BOF (Beacon Object File)
Compiled position-independent C object files executed in-memory by C2 agents (such as Cobalt Strike or Outflank C2) without spawning external processes.
- Code pointers: `README.md:121-121()`, `plugins/c2-outflankc2/skills/oc2-bof-script-development/SKILL.md()`
- Sources: `README.md:1-133()`

### Malleable C2
A configuration language and specification used to alter the network indicators and payload structure of C2 beacons to mimic legitimate protocols.
- Code pointers: `.claude-plugin/marketplace.json:131-136()`, `README.md:119-121()`
- Sources: `.claude-plugin/marketplace.json:1-152()`, `README.md:1-133()`

### Aggressor Script
A scripting language built on Sleep used within Cobalt Strike to automate operations, modify user interfaces, and handle event responses.
- Code pointers: `.claude-plugin/marketplace.json:131-136()`
- Sources: `.claude-plugin/marketplace.json:1-152()`

### BaseBOFTask
The version 2 (V2) base class and execution structure for authoring Outflank C2 BOF automation scripts.
- Code pointers: `plugins/c2-outflankc2/skills/oc2-bof-script-development/SKILL.md()`
- Sources: `README.md:1-133()`

### oc2_sdk_python
The Python software development kit for Outflank C2 enabling programmatic interaction, event handling, and bot automation.
- Code pointers: `plugins/c2-outflankc2/skills/oc2-bof-script-development/SKILL.md()`
- Sources: `README.md:1-133()`

### Yama
A Linux kernel security module that restricts `ptrace`-based process inspection scope to enhance process isolation.
- Code pointers: `plugins/tradecraft-linux/skills/linux-process-injection/SKILL.md:3-3()`, `plugins/tradecraft-linux/skills/linux-process-injection/SKILL.md:14-14()`
- Sources: `plugins/tradecraft-linux/skills/linux-process-injection/SKILL.md:1-43()`

### ptrace
A Linux system call facilitating process tracing, debugging, and live memory/register manipulation used in tradecraft injection models.
- Code pointers: `plugins/tradecraft-linux/skills/linux-process-injection/SKILL.md:16-16()`
- Sources: `plugins/tradecraft-linux/skills/linux-process-injection/SKILL.md:1-43()`

### Gatekeeper
macOS subsystem responsible for verifying downloaded software provenance, signatures, and notarization tickets before execution.
- Code pointers: `plugins/tradecraft-mac/skills/macos-initial-access/SKILL.md:24-24()`
- Sources: `plugins/tradecraft-mac/skills/macos-initial-access/SKILL.md:1-33()`

### Hardened Runtime
macOS security feature that restricts untrusted dynamic library loading, memory writing, and debugging capabilities on signed binaries.
- Code pointers: `plugins/tradecraft-mac/skills/macos-initial-access/SKILL.md:21-21()`
- Sources: `plugins/tradecraft-mac/skills/macos-initial-access/SKILL.md:1-33()`

### Notarization
Apple's automated cloud-based validation service that checks Developer ID-signed binaries for malware before ticket issuance.
- Code pointers: `plugins/tradecraft-mac/skills/macos-initial-access/SKILL.md:22-22()`
- Sources: `plugins/tradecraft-mac/skills/macos-initial-access/SKILL.md:1-33()`

```mermaid
graph TD
    A["LinuxProcessInjectionplugins/tradecraft-linux/skills/linux-process-injection/SKILL.md"] --> B["YamaKernelPolicy"]
    A --> C["PtraceSyscall"]
    D["MacOSInitialAccessplugins/tradecraft-mac/skills/macos-initial-access/SKILL.md"] --> E["GatekeeperCheck"]
    D --> F["HardenedRuntime"]
    D --> G["NotarizationTicket"]
```
Sources: `plugins/tradecraft-linux/skills/linux-process-injection/SKILL.md:1-43()`, `plugins/tradecraft-mac/skills/macos-initial-access/SKILL.md:1-33()`

---

## Code Review, Reporting & Quality Gates

### Ghostwriter
An operational management and reporting platform used by security teams to track assessments and compile findings.
- Code pointers: `README.md:45-56()`, `README.md:122-122()`
- Sources: `README.md:1-133()`

### SARIF (Static Analysis Results Interchange Format)
A standard JSON-based format for outputting static analysis findings, utilized across code review pipelines.
- Code pointers: `plugins/go-review/README.md()`
- Sources: `README.md:1-133()`

### CheckSpec
The structural model definition representing an individual repository validation check in the maintenance test runner.
- Code pointers: `tools/repo_maintenance/checks/check_policy.py:6-6()`, `tools/repo_maintenance/checks/check_policy.py:139-139()`
- Sources: `tools/repo_maintenance/checks/check_policy.py:1-140()`

### CheckContext
The runtime execution context passed to validation check functions, containing repository root paths and configuration state.
- Code pointers: `tools/repo_maintenance/checks/check_policy.py:6-6()`, `tools/repo_maintenance/checks/check_policy.py:29-29()`
- Sources: `tools/repo_maintenance/checks/check_policy.py:1-140()`

### Diagnostic
The result object returned by validation checks containing failure details, file paths, and diagnostic messages.
- Code pointers: `tools/repo_maintenance/checks/check_policy.py:14-16()`, `tools/repo_maintenance/checks/check_policy.py:29-30()`
- Sources: `tools/repo_maintenance/checks/check_policy.py:1-140()`

### Sandbox Mode
An operational constraint configuration applied to agents to limit file system access, network connectivity, or command execution permissions.
- Code pointers: `agents/architect.toml`, `agents/planner.toml`
- Sources: `README.md:1-133()`

### Review Cluster
Logical grouping of related files or functions evaluated together during automated multi-phase code reviews.
- Code pointers: `plugins/go-review/README.md()`
- Sources: `README.md:1-133()`

### Capability Flag
Boolean markers or metadata attributes assigned to modules or code entities denoting specific execution permissions or security risks.
- Code pointers: `plugins/go-review/README.md()`
- Sources: `README.md:1-133()`

### Finding Shard
Isolated data units representing individual vulnerabilities or issues discovered during parallelized code review and QA worker runs.
- Code pointers: `plugins/go-review/README.md()`
- Sources: `README.md:1-133()`

---

## Build, Tooling, & Maintenance Infrastructure

### just
A command runner used across the repository to execute maintenance recipes defined in `.just` files and `recipes.toml`.
- Code pointers: `tools/maintenance/just/core.just:1-12()`, `tools/maintenance/recipes.toml:1-117()`
- Sources: `tools/maintenance/just/core.just:1-61()`, `tools/maintenance/recipes.toml:1-117()`

### uv
An extremely fast Python package installer and resolver used to manage virtual environments and dependencies for repository maintenance tools.
- Code pointers: `tools/maintenance/just/core.just:5-7()`, `tools/maintenance/just/core.just:24-30()`
- Sources: `tools/maintenance/just/core.just:1-61()`

### recipes.toml
The manifest file that classifies every maintenance recipe by its network access requirements and mutation behavior.
- Code pointers: `tools/maintenance/recipes.toml:1-117()`, `tools/repo_maintenance/checks/check_policy.py:35-36()`
- Sources: `tools/maintenance/recipes.toml:1-117()`, `tools/repo_maintenance/checks/check_policy.py:1-140()`

### toolchain.toml
The version pin manifest specifying exact Python runtimes, tool versions, and dependency locks for repository maintenance infrastructure.
- Code pointers: `tools/maintenance/toolchain.toml()`, `tools/repo_maintenance/checks/check_policy.py:31-34()`
- Sources: `tools/repo_maintenance/checks/check_policy.py:1-140()`