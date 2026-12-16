<!-- source: DeepWiki mcp.deepwiki.com · repo SpecterOps/skills · page 7 Contributing Guide · fetched 2026-11-16 -->

# Contributing Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.devcontainer/devcontainer.json](.devcontainer/devcontainer.json)
- [.github/ISSUE_TEMPLATE/bug_report.yml](.github/ISSUE_TEMPLATE/bug_report.yml)
- [.github/ISSUE_TEMPLATE/config.yml](.github/ISSUE_TEMPLATE/config.yml)
- [.github/pull_request_template.md](.github/pull_request_template.md)
- [CONTRIBUTING.md](CONTRIBUTING.md)

</details>



This page provides a high-level overview of the contribution workflow for the SpecterOps Skills repository (`https://github.com/SpecterOps/skills`). Contributions to documentation, plugin metadata, compatibility fixes, tests, and maintenance automation are welcome [CONTRIBUTING.md:1-5](). 

This is a parent page. Detailed instructions for setting up the environment are available in [Development Environment Setup](#7.1), and comprehensive instructions for creating new plugins are covered in [Plugin Authoring and Scaffolding](#7.2).

Sources: [CONTRIBUTING.md:1-5]()

---

## 1. Development Environment Overview

The repository maintenance framework relies on strict version pins for **Python 3.13**, **Go 1.22 or newer**, `just`, and `uv` [CONTRIBUTING.md:16](). These runtime requirements and version pins are maintained in `tools/maintenance/toolchain.toml` [CONTRIBUTING.md:16-17]().

Contributors can choose between a pre-configured **Dev Container** or a **local command-line setup** [CONTRIBUTING.md:14-24](). The Dev Container automatically provisions the required environment via `.devcontainer/devcontainer.json` [.devcontainer/devcontainer.json:1-12](). For local development, dependency bootstrapping and health checks are handled via `just` recipes [CONTRIBUTING.md:24-30]().

For detailed instructions, troubleshooting, and toolchain configurations, see [Development Environment Setup](#7.1).

```mermaid
graph TD
    A["DeveloperWorkstation"] -->|Opens| B["DevContainerConfig"]
    A -->|Executes| C["LocalSetupRecipes"]
    B -->|Invokes| D["devcontainer.json"]
    C -->|Runs| E["bootstrap-uv"]
    C -->|Runs| F["setup"]
    C -->|Runs| G["doctor"]
    D -->|Pins| H["toolchain.toml"]
    E -->|Verifies| H
    F -->|Synchronizes| H
    G -->|Validates| H

    subgraph "Code Entity Space"
        B
        D
        H
        E
        F
        G
    end
```
*Figure 7.1: Relationship between developer initialization paths and toolchain enforcement.*

Sources: [CONTRIBUTING.md:14-35](), [.devcontainer/devcontainer.json:1-12]()

---

## 2. Validation Gates and Task Runner

Before submitting a pull request, contributors must execute the local validation gate to ensure policy adherence, metadata correctness, and test stability [CONTRIBUTING.md:36-42](). The validation suite is read-only and offline-capable [CONTRIBUTING.md:32-34]().

The primary validation command runs all check suites:
```bash
just check
```
[CONTRIBUTING.md:40-42]()

Finer-grained targets can be run independently during development:
- `just fmt-check` — Verifies formatting of maintenance Python code [CONTRIBUTING.md:47]()
- `just validate` — Executes schema and manifest validation [CONTRIBUTING.md:48]()
- `just test` — Runs unit and integration test suites [CONTRIBUTING.md:49]()
- `just go-review-test` — Executes Go-specific security pipeline tests [CONTRIBUTING.md:50]()
- `just check-catalog` — Validates catalog publication surfaces [CONTRIBUTING.md:51]()
- `just check-inventory` — Validates repository file inventories [CONTRIBUTING.md:52]()

```mermaid
graph TD
    I["just check"] --> J["fmt-check"]
    I --> K["validate"]
    I --> L["test"]
    I --> M["go-review-test"]
    I --> N["check-catalog"]
    I --> O["check-inventory"]
    
    subgraph "Validation Gates"
        I
        J
        K
        L
        M
        N
        O
    end
```
*Figure 7.2: Local validation gate hierarchy invoked by the `just check` recipe.*

Sources: [CONTRIBUTING.md:36-54]()

---

## 3. Plugin Authoring and Scaffolding

When contributing new capabilities, plugins must follow established structural conventions, manifest schemas, and ownership tracking [CONTRIBUTING.md:66-89](). To simplify creation, the repository includes a metadata scaffolding command [CONTRIBUTING.md:66-73]().

Plan a new metadata-only plugin before generating files [CONTRIBUTING.md:68-73]():
```bash
just scaffold-plugin-metadata example-plugin "Example workflows for a focused use case."
```

Once the dry-run plan is verified, apply it explicitly [CONTRIBUTING.md:79-84]():
```bash
just scaffold-plugin-metadata example-plugin "Example workflows for a focused use case." mode=apply
```

For detailed specifications on required directory layouts, manifest parity between Codex and Claude, `ownership.json` updates, and `catalog.toml` registration, see [Plugin Authoring and Scaffolding](#7.2).

Sources: [CONTRIBUTING.md:66-89]()

---

## 4. Pull Request Process and Contribution Checklist

Contributions are submitted via GitHub pull requests following the project checklist and template guidelines [CONTRIBUTING.md:103-108]().

### Plugin Contribution Checklist
- [ ] The plugin name uses lowercase hyphen-separated words [CONTRIBUTING.md:93]().
- [ ] `ownership.json` matches packaged skills and agents [CONTRIBUTING.md:94]().
- [ ] Manifests agree on name, version, and description [CONTRIBUTING.md:95]().
- [ ] The plugin README documents status, prerequisites, supported clients, example prompts, support, and release info [CONTRIBUTING.md:96-97]().
- [ ] External tools, credentials, network access, and platform requirements are declared [CONTRIBUTING.md:98-99]().
- [ ] Generated marketplaces and root inventory are updated (`just generate-catalog`, `just generate-inventory`) [CONTRIBUTING.md:60-64](), [CONTRIBUTING.md:100]().
- [ ] `just check` passes cleanly without modifying the working tree [CONTRIBUTING.md:101]().

Pull requests must complete the PR template (`.github/pull_request_template.md`), explaining the user-visible outcome, affected clients, and verification commands used [.github/pull_request_template.md:1-8]().

Sources: [CONTRIBUTING.md:60-64](), [CONTRIBUTING.md:91-108](), [.github/pull_request_template.md:1-8]()

---

## 5. Getting Help and Issue Reporting

For reproducible bugs or proposals, use GitHub issues with the provided templates [.github/ISSUE_TEMPLATE/bug_report.yml:1-44](). 

> **Security Note:** Never include credentials, customer data, operational evidence, or vulnerability details in a public issue [CONTRIBUTING.md:11-12](), [CONTRIBUTING.md:111-113](). Coordinate security disclosures privately with maintainers.

Sources: [CONTRIBUTING.md:11-12](), [CONTRIBUTING.md:109-113](), [.github/ISSUE_TEMPLATE/bug_report.yml:1-44]()

---

