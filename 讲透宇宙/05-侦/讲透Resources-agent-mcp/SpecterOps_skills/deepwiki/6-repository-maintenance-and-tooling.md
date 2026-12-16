<!-- source: DeepWiki mcp.deepwiki.com · repo SpecterOps/skills · page 6 Repository Maintenance and Tooling · fetched 2026-11-16 -->

# Repository Maintenance and Tooling

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [tools/maintenance/just/bloodhound.just](tools/maintenance/just/bloodhound.just)
- [tools/maintenance/just/core.just](tools/maintenance/just/core.just)
- [tools/maintenance/pyproject.toml](tools/maintenance/pyproject.toml)
- [tools/maintenance/recipes.toml](tools/maintenance/recipes.toml)
- [tools/maintenance/toolchain.toml](tools/maintenance/toolchain.toml)
- [tools/maintenance/uv.lock](tools/maintenance/uv.lock)
- [tools/repo_maintenance/checks/check_policy.py](tools/repo_maintenance/checks/check_policy.py)

</details>



## Purpose and Scope

The repository maintenance and tooling framework provides the automation, validation, and build infrastructure for the SpecterOps skills repository. It ensures repository health, policy compliance, and deterministic execution of local tasks through a structured task runner setup (`just`), pinned Python toolchains (`uv`), and a modular check system (`tools/repo_maintenance/`) [tools/maintenance/recipes.toml:1-116](), [tools/maintenance/just/core.just:1-61](), [tools/repo_maintenance/checks/check_policy.py:1-139]().

As a parent page, this document outlines the core components of the maintenance system. For deep technical details, refer to the following child pages:
- [Task Runner and Recipes](#6.1)
- [Validation Checks and Policy Enforcement](#6.2)
- [Generators, Schemas, and CI/CD](#6.3)

---

## Task Runner and Recipes

Task execution across the codebase is managed by `just` backed by a declarative recipe configuration (`tools/maintenance/recipes.toml`) [tools/maintenance/recipes.toml:1-116]() and modular `.just` script fragments located in `tools/maintenance/just/` [tools/maintenance/just/core.just:1-61](), [tools/maintenance/just/bloodhound.just:1-4](). 

The maintenance framework classifies every task by its network access (`network = true/false`) and mutation profile (`mutation = "none" | "local-cache" | "declared-output" | "maintenance-source"`) [tools/maintenance/recipes.toml:1-116](), ensuring that core quality gates like `just check` remain strictly offline and read-only [tools/maintenance/just/core.just:60-61]().

```mermaid
graph TD
    A["UserCommand"] --> B["just check"]
    B --> C["_require-uv"]
    C --> D["tools.repo_maintenance.bootstrap_uv"]
    B --> E["core.just:fmt-check"]
    B --> F["core.just:validate"]
    B --> G["core.just:test"]
    B --> H["core.just:go-review-test"]
```
Sources: [tools/maintenance/just/core.just:1-61](), [tools/maintenance/recipes.toml:1-116]()

For detailed documentation on recipe declarations, manifest structures, and available commands (`doctor`, `setup`, `fmt`, `test`, `validate`, `check`), see [Task Runner and Recipes](#6.1).

---

## Validation Checks and Policy Enforcement

Repository integrity and policy compliance are enforced by a discovery-based check system residing in `tools/repo_maintenance/` [tools/repo_maintenance/checks/check_policy.py:1-139](). The check engine loads specifications via `CheckSpec`, inspects repository state using `CheckContext`, and produces structured `Diagnostic` records [tools/repo_maintenance/checks/check_policy.py:6-8]().

Policies such as dependency pinning, toolchain alignment between `toolchain.toml` and GitHub Actions workflows, and recipe classifications are validated automatically during local test runs and continuous integration pipelines [tools/repo_maintenance/checks/check_policy.py:30-136]().

```mermaid
graph TD
    A["CheckContext"] --> B["tools.repo_maintenance.checks.check_policy.run"]
    B --> C["tools/maintenance/toolchain.toml"]
    B --> D["tools/maintenance/recipes.toml"]
    B --> E[".github/workflows/quality.yml"]
    B --> F["Diagnostic"]
```
Sources: [tools/repo_maintenance/checks/check_policy.py:1-139](), [tools/maintenance/toolchain.toml:1-21]()

For detailed documentation on check discovery, the `CheckSpec` and `Diagnostic` models, and individual check implementations (such as `check_policy`, `check_catalog`, `check_provenance`, and `check_secrets`), see [Validation Checks and Policy Enforcement](#6.2).

---

## Generators, Schemas, and CI/CD

The maintenance package utilizes centralized schemas (`tools/maintenance/pyproject.toml`) [tools/maintenance/pyproject.toml:1-34]() and strict dependency locks (`tools/maintenance/uv.lock`) [tools/maintenance/uv.lock:1-103]() to govern metadata generation, catalog compilation, and inventory tracking. Toolchain versions, Python requirements, and external action hashes are pinned in `toolchain.toml` [tools/maintenance/toolchain.toml:1-21]() to guarantee reproducibility across local development environments, Dev Containers, and GitHub Actions pipelines (`quality.yml`, `scheduled-maintenance.yml`).

For detailed coverage of catalog and inventory generators, metadata scaffolding, JSON schemas, CI workflow definitions, and the development container setup, see [Generators, Schemas, and CI/CD](#6.3).

Sources: [tools/maintenance/pyproject.toml:1-34](), [tools/maintenance/toolchain.toml:1-21](), [tools/maintenance/uv.lock:1-103]()

---

