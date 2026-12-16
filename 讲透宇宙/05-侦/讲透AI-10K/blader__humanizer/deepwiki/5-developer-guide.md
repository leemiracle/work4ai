<!-- source: DeepWiki mcp.deepwiki.com · repo blader/humanizer · page 5 Developer Guide · fetched 2026-11-19 -->

# Developer Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [AGENTS.md](AGENTS.md)

</details>



## Purpose and Scope

This guide is for maintainers and contributors who need to update patterns, keep package files in synchronized states, run validation scripts, or publish releases for the Humanizer skill. The repository has no build step; instead, it relies on `SKILL.md` as the primary behavior specification and portable agent skill [AGENTS.md:7](). 

As a parent page, this section provides a high-level overview of the maintenance ecosystem. For deep dives into specific workflows, refer to the child pages:
- **[Maintenance Guidelines](#5.1)** — Rules from `AGENTS.md` regarding `SKILL.md` as the source of truth, pattern addition, README parity, and forbidden YAML fields.
- **[Package Validation](#5.2)** — Technical details on `scripts/validate-package.py`, validation pipeline stages, and local execution commands.
- **[CI and Contribution Workflow](#5.3)** — Automation via GitHub Actions (`.github/workflows/validate.yml`), test setup, and contribution issue templates.
- **[Version History and Releases](#5.4)** — CHANGELOG tracking (from 3.0.0 through 4.0.0) and the version-parity release checklist.

Sources: [AGENTS.md:1-22]()

---

## Architecture to Code Mapping

To bridge natural language editing intent with the underlying codebase, maintainers modify specific text sections in `SKILL.md` and synchronize configuration across plugin manifests and validation tools.

### Diagram: Natural Language Space to Code Entity Space (Maintenance Mapping)

```mermaid
graph TB
    subgraph NaturalLanguageSpace["Natural Language Space"]
    Intent["Edit pattern rules or add new AI tells"]
    SyncIntent["Keep documentation and prompt in sync"]
    VersionIntent["Bump semantic version for release"]
    end

    subgraph CodeEntitySpace["Code Entity Space"]
    SkillFile["SKILL.md"]
    ReadmeFile["README.md"]
    ValidatorScript["scripts/validate-package.py"]
    ManifestFiles[".claude-plugin/plugin.json<br/>.cursor-plugin/plugin.json<br/>package.json"]
    ChangelogFile["CHANGELOG.md"]
    end

    Intent -->|"Updates sections 1-26"| SkillFile
    SyncIntent -->|"Ensures pattern names match"| ReadmeFile
    VersionIntent -->|"Checked by"| ValidatorScript
    VersionIntent -->|"Updated in"| ManifestFiles
    VersionIntent -->|"Recorded in"| ChangelogFile

    style SkillFile fill:none
    style ReadmeFile fill:none
    style ValidatorScript fill:none
    style ManifestFiles fill:none
    style ChangelogFile fill:none
```

Sources: [AGENTS.md:11-21]()

---

## Overview of Maintenance Sub-Topics

Maintainers must operate under strict guidelines to ensure that portable agent execution remains functional across Claude Code, Cursor, Pi, OpenAI-compatible endpoints, and other runtime hosts [AGENTS.md:9]().

### 1. Maintenance Guidelines
`SKILL.md` serves as the repo's only skill file and single source of truth [AGENTS.md:13](). When adding or modifying patterns (§1–§26), maintainers must avoid duplicating existing behavioral tropes, maintain naming parity with `README.md`, and adhere to word budget limits [AGENTS.md:27-31](). For detailed rules, see [Maintenance Guidelines](#5.1).

### 2. Package Validation
Package integrity is automatically and manually verified using Python scripts. The validation pipeline parses YAML metadata, enforces version uniformity across manifests, verifies word counts, and checks cross-references [AGENTS.md:21,33](). For script breakdown and local commands, see [Package Validation](#5.2).

### 3. CI and Contribution Workflow
GitHub Actions automatically runs validation checks on every pull request using isolated Node and Python environments [AGENTS.md:33](). Contributors follow standardized issue templates for reporting pattern issues or suggesting rewrites. For CI pipeline details, see [CI and Contribution Workflow](#5.3).

### 4. Version History and Releases
Releases track semantic versioning updates across major milestones (such as the 3.0.0 pattern consolidation and 4.0.0 expansion). A strict checklist ensures version parity across `SKILL.md`, plugin manifests, and `CHANGELOG.md` [AGENTS.md:28,32](). For release workflows, see [Version History and Releases](#5.4).

---

## Validation and Release Pipeline

The following diagram maps the transition from local editing to continuous integration verification.

### Diagram: Natural Language Space to Code Entity Space (Validation Pipeline)

```mermaid
graph LR
    subgraph NaturalLanguageSpace["Natural Language Space"]
    LocalChanges["Maintainer edits SKILL.md"]
    CIExecution["Automated workflow execution"]
    end

    subgraph CodeEntitySpace["Code Entity Space"]
    PyValidator["scripts/validate-package.py"]
    GHWorkflow[".github/workflows/validate.yml"]
    PackageJson["package.json"]
    end

    LocalChanges -->|"Tested via python3"| PyValidator
    CIExecution -->|"Triggered by PR/push"| GHWorkflow
    GHWorkflow -->|"Runs checks on"| PyValidator
    GHWorkflow -->|"Validates package metadata"| PackageJson

    style PyValidator fill:none
    style GHWorkflow fill:none
    style PackageJson fill:none
```

Sources: [AGENTS.md:21-34]()

---

## Summary of Child Pages

| Child Page | Title | Scope Summary |
|------------|-------|---------------|
| **5.1** | [Maintenance Guidelines](#5.1) | AGENTS.md rules, SKILL.md rules, pattern numbering, README parity, forbidden YAML fields. |
| **5.2** | [Package Validation](#5.2) | Deep dive on `scripts/validate-package.py`, validation stages, word budget, and local command-line tests. |
| **5.3** | [CI and Contribution Workflow](#5.3) | GitHub Actions `.github/workflows/validate.yml`, Node/Python setup, validation steps, and issue templates. |
| **5.4** | [Version History and Releases](#5.4) | CHANGELOG trace (3.0.0 to 4.0.0), schema updates, and the version-parity release checklist. |

Sources: [AGENTS.md:1-55]()

---

