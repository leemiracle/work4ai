<!-- source: DeepWiki mcp.deepwiki.com · repo ShadowSwaps/REA-Reconstruction-Companion · page 1 Overview · fetched 2026-11-16 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [manifest.json](manifest.json)
- [package.json](package.json)

</details>



## Purpose and Scope

`REA-Reconstruction-Companion` is an open-source, model-independent Agent Skill engineered to work alongside REA to specify, plan, and rebuild software from reverse-engineering evidence [README.md:1-5]. It translates discovery artifacts into structured specifications, architecture definitions, implementation plans, and validation routines across scopes ranging from individual functions to entire applications [README.md:7].

This page provides a high-level summary of the repository's design constraints, architectural boundaries, and links to detailed child pages.

Sources: `README.md:1-7`, `manifest.json:1-3`

---

## Design Constraints and Core Principles

The codebase enforces strict operational constraints to maintain portability, security, and predictability:
- **Zero External Dependencies**: The repository requires no external npm packages at runtime or build time, targeting Node.js `>=20` core modules exclusively [package.json:5-7].
- **No-Additional-Charges Rule**: The agent instructions and installation scripts forbid initiating paid services, metered APIs, billable cloud resources, subscriptions, or automatic paid usage [README.md:34-37, README.md:93-98].
- **Model Independence**: Written as plain Markdown conforming to the Agent Skills format, it relies on standard capabilities rather than proprietary model SDKs [README.md:93].

Sources: `README.md:34-37`, `README.md:93-98`, `package.json:5-7`

---

## Natural Language to Code Entity Mapping

The system bridges high-level natural language intent with concrete code entry points and execution pipelines.

### Installation and CLI Path
```mermaid
flowchart TD
    NLInstall["User natural language instruction prompt"] --> CLIEntry["CLI installation script: install.mjs"]
    CLIEntry --> PlanPhase["Manifest and validation check: planInstall()"]
    CLIEntry --> ApplyPhase["Disk writing and backups: applyInstall()"]
    CLIEntry --> PatchPhase["REA integration patcher: patchRea()"]
```
Sources: `manifest.json:10`, `README.md:16-38`, `install.mjs:1-1`

### Evaluation and Skill Execution Path
```mermaid
flowchart TD
    NLQuery["Natural language reconstruction request"] --> SkillDef["Core skill definition: skills/rea-reconstruction-companion/SKILL.md"]
    NLQuery --> HarnessEntry["Evaluation runner: evals/check.mjs"]
    HarnessEntry --> WorkerProc["Isolated worker process: evals/worker.mjs"]
    HarnessEntry --> OracleEval["Oracle verification: evals/oracles.mjs"]
```
Sources: `skills/rea-reconstruction-companion/SKILL.md:1-1`, `evals/check.mjs:1-1`, `evals/worker.mjs:1-1`, `evals/oracles.mjs:1-1`

---

## Child Pages

For detailed deep-dives into specific sub-systems, refer to the following parent-child sections:
- **[Getting Started & Installation Usage](#1.1)** — Covers CLI flags (`--client`, `--integration`, `--dry-run`, `--check`, `--replace`), supported clients, and invocation procedures via `install.mjs`.
- **[Repository Layout & Package Configuration](#1.2)** — Covers directory layouts (`skills/`, `evals/`, `adapters/`, `integration/`, `scripts/`, `tests/`), `package.json` configurations, engine requirements, and repository metadata files.

Sources: `manifest.json:1-43`, `package.json:1-14`

---

