<!-- source: DeepWiki mcp.deepwiki.com · repo anthropics/claude-plugins-official · page 9 Repository Management · fetched 2026-11-22 -->

# Repository Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/policy/prompt.md](.github/policy/prompt.md)
- [.github/policy/schema.json](.github/policy/schema.json)
- [.github/scripts/discover_bumps.py](.github/scripts/discover_bumps.py)
- [.github/workflows/bump-plugin-shas.yml](.github/workflows/bump-plugin-shas.yml)
- [.github/workflows/revert-failed-bumps.yml](.github/workflows/revert-failed-bumps.yml)
- [.github/workflows/scan-plugins.yml](.github/workflows/scan-plugins.yml)
- [.github/workflows/validate-plugins.yml](.github/workflows/validate-plugins.yml)

</details>



## Purpose and Scope

This page summarizes the repository’s automated validation and maintenance workflows and points to the detailed child pages. The workflows include checks for plugin folders and frontmatter, marketplace validation when relevant files change, policy scanning, and automated SHA-bump maintenance. [`.github/workflows/validate-plugins.yml:3-7`]() [`.github/workflows/scan-plugins.yml:3-9`]() [`.github/workflows/bump-plugin-shas.yml:3-7`]()

For details, see:
- [CI/CD and Validation Systems](#9.1) — GitHub Actions workflows for validation, scanning, and SHA-bump maintenance.
- [External PR Workflow](#9.2) — Contribution intake and repository trust policies.

Sources: `.github/workflows/validate-plugins.yml`, `.github/workflows/scan-plugins.yml`, `.github/workflows/bump-plugin-shas.yml`

## Repository Management Architecture

GitHub Actions coordinate validation and maintenance. The validation workflow checks plugin folders and frontmatter, and conditionally validates the marketplace file. The scan workflow reviews changed external marketplace entries against repository policy. Nightly SHA-bump automation opens per-plugin pull requests; a separate workflow can revert policy-failing entries from the bump branch. [`.github/workflows/validate-plugins.yml:48-60`]() [`.github/workflows/validate-plugins.yml:62-91`]() [`.github/workflows/scan-plugins.yml:3-22`]() [`.github/workflows/bump-plugin-shas.yml:3-17`]() [`.github/workflows/revert-failed-bumps.yml:3-21`]()

**Validation and Maintenance Flow**

```mermaid
graph TB
    subgraph "Validation"
        VALIDATE["validate-plugins.yml"]
        FOLDERS["validate-plugin-folders.ts"]
        FRONTMATTER["validate-frontmatter.ts"]
        MARKETPLACE["marketplace.json validation"]
    end

    subgraph "PolicyReview"
        SCAN["scan-plugins.yml"]
        PROMPT[".github/policy/prompt.md"]
        SCHEMA[".github/policy/schema.json"]
    end

    subgraph "SHAmaintenance"
        BUMP["bump-plugin-shas.yml"]
        REVERT["revert-failed-bumps.yml"]
    end

    VALIDATE --> FOLDERS
    VALIDATE --> FRONTMATTER
    VALIDATE --> MARKETPLACE
    SCAN --> PROMPT
    SCAN --> SCHEMA
    BUMP --> SCAN
    SCAN -->|"policy failure on bump branch"| REVERT
```

Sources: `.github/workflows/validate-plugins.yml`, `.github/workflows/scan-plugins.yml`, `.github/workflows/bump-plugin-shas.yml`, `.github/workflows/revert-failed-bumps.yml`, `.github/policy/prompt.md`, `.github/policy/schema.json`

The SHA-bump workflow runs on a schedule or by manual dispatch. It uses a shared bump action to create per-entry pull requests and explicitly dispatches the required `scan-plugins`, `check-mcp-urls`, and `validate-plugins` workflows against each bump branch, because pull requests created with `GITHUB_TOKEN` do not trigger the usual `pull_request` workflows. [`.github/workflows/bump-plugin-shas.yml:28-47`]() [`.github/workflows/bump-plugin-shas.yml:62-76`]() [`.github/workflows/bump-plugin-shas.yml:78-109`]()

**Workflow Names and Code Entities**

```mermaid
flowchart LR
    SCHEDULE["schedule or workflow_dispatch"]
    BUMP["bump-plugin-shas.yml"]
    ACTION["bump-plugin-shas composite action"]
    PR["bump/<slug> pull request"]
    DISPATCH["gh workflow run"]
    SCAN["scan-plugins.yml"]
    CHECK["check-mcp-urls.yml"]
    VALIDATE["validate-plugins.yml"]

    SCHEDULE --> BUMP
    BUMP --> ACTION
    ACTION --> PR
    BUMP --> DISPATCH
    DISPATCH --> SCAN
    DISPATCH --> CHECK
    DISPATCH --> VALIDATE
```

Sources: `.github/workflows/bump-plugin-shas.yml`

## Validation Pipeline Components

The workflows divide repository management into plugin validation, policy scanning, and upstream SHA maintenance. The validation workflow runs for pull requests, pushes to `main`, and manual dispatch; the scan workflow runs for pull requests and manual dispatch; the bump workflow runs on a daily schedule or manual dispatch. [`.github/workflows/validate-plugins.yml:9-16`()] [`.github/workflows/scan-plugins.yml:24-31`()] [`.github/workflows/bump-plugin-shas.yml:28-42`]()

| Component | Workflow or policy file | High-level role |
|---|---|---|
| Plugin validation | `.github/workflows/validate-plugins.yml` | Validates plugin folders and frontmatter; conditionally invokes marketplace validation. [`.github/workflows/validate-plugins.yml:48-60`]() [`.github/workflows/validate-plugins.yml:62-91`]() |
| Policy scanner | `.github/workflows/scan-plugins.yml` | Scans changed external marketplace entries; skips scan setup when a pull request changes neither the marketplace file nor policy files. [`.github/workflows/scan-plugins.yml:3-9`]() [`.github/workflows/scan-plugins.yml:58-78`]() |
| Policy definition | `.github/policy/prompt.md`, `.github/policy/schema.json` | Defines review criteria and the required shape of scan verdicts. [`.github/policy/prompt.md:1-15`]() [`.github/policy/schema.json:1-20`]() |
| SHA maintenance | `.github/workflows/bump-plugin-shas.yml` | Checks for upstream changes and creates per-entry bump pull requests. [`.github/workflows/bump-plugin-shas.yml:3-7`]() [`.github/workflows/bump-plugin-shas.yml:62-76`]() |
| Bump failure handling | `.github/workflows/revert-failed-bumps.yml` | Can revert policy-failing entries from the designated bump branch after a failed dispatched scan. [`.github/workflows/revert-failed-bumps.yml:3-8`]() [`.github/workflows/revert-failed-bumps.yml:37-46`]() |

**Marketplace Entry Maintenance and Policy Review**

```mermaid
flowchart TB
    MARKETPLACE[".claude-plugin/marketplace.json"]
    BUMP["bump-plugin-shas.yml"]
    ENTRY["external plugin entry"]
    SCAN["scan-plugins.yml"]
    CACHE[".scan-cache/verdicts.json"]
    PROMPT[".github/policy/prompt.md"]
    SCHEMA[".github/policy/schema.json"]
    REVERT["revert-failed-bumps.yml"]

    MARKETPLACE --> BUMP
    BUMP --> ENTRY
    ENTRY --> SCAN
    SCAN --> CACHE
    SCAN --> PROMPT
    SCAN --> SCHEMA
    SCAN -->|"failed dispatched scan"| REVERT
```

Sources: `.github/workflows/bump-plugin-shas.yml`, `.github/workflows/scan-plugins.yml`, `.github/workflows/revert-failed-bumps.yml`, `.github/policy/prompt.md`, `.github/policy/schema.json`

The repository also contains `.github/scripts/discover_bumps.py`, which reads `.claude-plugin/marketplace.json`, finds eligible SHA-pinned GitHub sources, and can update selected entries. The scheduled workflow uses a shared composite action for its bump process; the script is a separate repository utility. [`.github/scripts/discover_bumps.py:21-22`]() [`.github/scripts/discover_bumps.py:87-123`]() [`.github/scripts/discover_bumps.py:163-174`]() [`.github/workflows/bump-plugin-shas.yml:62-76`]()

Sources: `.github/scripts/discover_bumps.py`, `.github/workflows/bump-plugin-shas.yml`

## Policy and Security Enforcement

The policy scan is part of the repository’s review of external marketplace plugin changes. Its prompt instructs reviewers to inspect shipped plugin files and assess security, privacy, hook scope, telemetry disclosure, network behavior, and software installation behavior. The schema requires a verdict with fields for policy pass status, violations, hook details, and related flags. [`.github/policy/prompt.md:1-24`]() [`.github/policy/prompt.md:26-69`]() [`.github/policy/prompt.md:73-116`]() [`.github/policy/schema.json:1-50`]()

The workflow identifies marketplace or policy changes as scan-relevant, and supports a manual full scan. It caches verdicts and treats a cached failing verdict as a failure; the revert workflow is narrowly gated to failed `workflow_dispatch` scans on `bump/plugin-shas`. [`.github/workflows/scan-plugins.yml:58-78`]() [`.github/workflows/scan-plugins.yml:86-105`]() [`.github/workflows/scan-plugins.yml:11-22`]() [`.github/workflows/revert-failed-bumps.yml:37-46`]() The detailed checks and recovery behavior are covered in [CI/CD and Validation Systems](#9.1).

Sources: `.github/policy/prompt.md`, `.github/policy/schema.json`, `.github/workflows/scan-plugins.yml`, `.github/workflows/revert-failed-bumps.yml`

## GitHub Actions Workflow Integration

The workflows have distinct roles: validation checks plugin content and marketplace changes; policy scanning reviews external entries; and SHA maintenance updates pinned sources while dispatching required checks for its pull requests. [`.github/workflows/validate-plugins.yml:48-91`]() [`.github/workflows/scan-plugins.yml:58-78`]() [`.github/workflows/bump-plugin-shas.yml:78-109`]()

For the workflow-level implementation, see [CI/CD and Validation Systems](#9.1). For contribution intake and trust policies, see [External PR Workflow](#9.2).

Sources: `.github/workflows/validate-plugins.yml`, `.github/workflows/scan-plugins.yml`, `.github/workflows/bump-plugin-shas.yml`

## Related Documentation

- **[CI/CD and Validation Systems](#9.1)** — Details the GitHub Actions validation, scanning, and SHA-bump pipelines.
- **[External PR Workflow](#9.2)** — Details the external contribution workflow and repository trust model.

Sources: `.github/workflows/validate-plugins.yml`, `.github/workflows/scan-plugins.yml`, `.github/workflows/bump-plugin-shas.yml`

---

