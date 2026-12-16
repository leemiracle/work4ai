<!-- source: DeepWiki mcp.deepwiki.com · repo google-research/harness2 · page 7 Developer Workflow & Project Infrastructure · fetched 2026-11-13 -->

# Developer Workflow & Project Infrastructure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [scripts/run_jobbench.sh](scripts/run_jobbench.sh)
- [scripts/run_lab.sh](scripts/run_lab.sh)
- [scripts/run_workbuddy.sh](scripts/run_workbuddy.sh)
- [tests/test_runner_seed.py](tests/test_runner_seed.py)

</details>



This page covers the development workflow, contribution guidelines, packaging structure, utility scripts, and project infrastructure for `harness2`. It serves as the parent page for detailed child pages regarding utility scripts, dependency pinning, testing suites, and experiment documentation assets.

Sources: `pyproject.toml:1-45` [pyproject.toml:1-44](), `.gitignore:1-20` [.gitignore:1-19]()

---

## 7.1. Scripts & Dependency Pinning

Utility scripts such as `scripts/run_jobbench.sh`, `scripts/run_lab.sh`, and `scripts/run_workbuddy.sh` provide end-to-end execution pathways for benchmark suites, orchestrating checks, adaptation, judging, and reporting [scripts/run_jobbench.sh:16-52](), [scripts/run_lab.sh:16-52](), [scripts/run_workbuddy.sh:16-53](). Dependency pinning, asset manifests, and environment directories are structured under `dependencies/` and managed alongside build metadata in `pyproject.toml`. Local artifacts and virtual environments are excluded via `.gitignore` [.gitignore:1-19]().

For details, see [Scripts & Dependency Pinning](#7.1).

### Packaging and Entrypoint Architecture
The following diagram illustrates how project metadata, execution shell scripts, and console scripts map to Python entrypoints in the codebase.

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        A["ShellRunnerScripts"] --> B["ConsoleScripts"]
    end
    subgraph "CodeEntitySpace"
        A -->|invokes| C["run_jobbench.sh"]
        A -->|invokes| D["run_lab.sh"]
        B --> E["pyproject.toml"]
        E -->|registers| F["harness2.cli.run_sweep:main"]
    end
```
Sources: `scripts/run_jobbench.sh:16-52` [scripts/run_jobbench.sh:16-52](), `pyproject.toml:26-34` [pyproject.toml:26-34]()

---

## 7.2. Testing

End-to-end testing, seed propagation validation, and score-cache protocol fixtures are anchored by test modules such as `tests/test_runner_seed.py` and `tests/test_workflow.py` [tests/test_runner_seed.py:16-149](). These tests validate execution pathways across substrates, runner adapters, and harness states, ensuring regression-free iterative development.

For details, see [Testing](#7.2).

### Testing and Seed Protocol Workflow
The following diagram maps test infrastructure entities to their validation scope.

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        G["SeedValidation"] --> H["WorkflowCoverage"]
    end
    subgraph "CodeEntitySpace"
        G -->|tested by| I["test_runner_seed.py"]
        H -->|tested by| J["test_workflow.py"]
        I -->|invokes| K["RunnerSeedTests"]
    end
```
Sources: `tests/test_runner_seed.py:62-150` [tests/test_runner_seed.py:62-149]()

---

## 7.3. Experiments & Documentation Assets

Reproduction protocols and experiment guides are maintained in `docs/EXPERIMENTS.md`, paired with branding and media assets necessary for reporting, benchmarking evaluation, and documentation generation.

For details, see [Experiments & Documentation Assets](#7.3).

Sources: `dependencies/README.md:1-1` [dependencies/README.md:1-1]()

---

## 7.4. Contributing & Packaging Governance

The project uses standard Python setuptools packaging via `pyproject.toml`, defining optional dependencies and console script entrypoints [pyproject.toml:5-34](). Contributions to the codebase follow the pull request review process and contributor license agreements outlined in `CONTRIBUTING.md`, governed under the terms of the Apache 2.0 `LICENSE` [CONTRIBUTING.md:1-33](), [LICENSE:1-126]().

### Contribution and Governance Pipeline
The following diagram maps the contribution process to the repository governance and validation files.

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        L["ContributionGuidelines"] --> M["LicenseCompliance"]
    end
    subgraph "CodeEntitySpace"
        L -->|governed by| N["CONTRIBUTING.md"]
        M -->|defines terms| O["LICENSE"]
        N -->|linted by| P["tool.ruff"]
    end
```
Sources: `CONTRIBUTING.md:1-34` [CONTRIBUTING.md:1-33](), `LICENSE:1-126` [LICENSE:1-126](), `pyproject.toml:38-45` [pyproject.toml:38-44]()

---

