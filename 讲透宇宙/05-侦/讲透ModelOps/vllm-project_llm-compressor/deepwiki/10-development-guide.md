<!-- source: DeepWiki mcp.deepwiki.com · repo vllm-project/llm-compressor · page 10 Development Guide · fetched 2026-11-28 -->

# Development Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.coderabbit.yaml](.coderabbit.yaml)
- [.github/mergify.yml](.github/mergify.yml)
- [.gitignore](.gitignore)
- [.readthedocs.yaml](.readthedocs.yaml)
- [Makefile](Makefile)
- [docs/DEVELOPMENT.md](docs/DEVELOPMENT.md)
- [docs/Makefile](docs/Makefile)
- [docs/developer/governance.md](docs/developer/governance.md)
- [docs/developer/index.md](docs/developer/index.md)
- [pyproject.toml](pyproject.toml)
- [tests/examples/__init__.py](tests/examples/__init__.py)

</details>



This page provides a high-level overview of the development environment, build processes, code quality standards, contribution workflows, and documentation generation for contributors working on the `llm-compressor` codebase. 

As a parent guide, this page outlines the overall developer ecosystem and links to dedicated child pages for deep technical details.

For detailed information on specific developer topics, see:
- [Build System & Versioning](#10.1) — setup.py, setuptools_scm versioning, BUILD_TYPE, Makefile targets, MANIFEST.in, and dependency management.
- [Code Quality & Style](#10.2) — ruff configuration, make quality/style, CUDA lint tool, pre-commit hooks, CodeRabbit and mergify automation, CODEOWNERS and governance.
- [Contributing & Developer Tutorials](#10.3) — Contribution process, issue templates, and developer tutorials for adding a modifier, observer, or MoE support; the .agents skills (create-tiny-model, style, test) used for assisted contributions.
- [Documentation Site](#10.4) — docs/ structure, .nav.yml, Zensical build pipeline, zensical_gen_files.py, readthedocs config, and link checking.

---

## 1. Development Ecosystem & Architecture

The `llm-compressor` development lifecycle integrates package building, automated code styling, rigorous testing, and documentation generation. The following diagrams bridge natural language concepts to the underlying code entities.

**Diagram: Mapping System Concepts to Code Entities**
```mermaid
graph LR
    subgraph "Natural_Language_Space"
        "Build_Configuration"
        "Code_Quality_Checks"
        "Documentation_Pipeline"
        "Governance_Management"
    end

    subgraph "Code_Entity_Space"
        ["setup.py"]
        ["Makefile"]
        ["docs/scripts/zensical_gen_files.py"]
        ["docs/developer/governance.md"]
    end

    "Build_Configuration" -- "managed_by" --> ["setup.py"]
    "Code_Quality_Checks" -- "executed_via" --> ["Makefile"]
    "Documentation_Pipeline" -- "generated_by" --> ["docs/scripts/zensical_gen_files.py"]
    "Governance_Management" -- "defined_in" --> ["docs/developer/governance.md"]
```
Sources: [Makefile:1-58](), [docs/developer/governance.md:1-25](), [pyproject.toml:1-27]()

**Diagram: Development Workflow Pipeline**
```mermaid
graph TD
    subgraph "Build_System"
        ["setup.py"] --> ["setuptools_scm"]
        ["Makefile"] --> ["build"]
    end
    
    subgraph "Validation"
        ["Makefile"] --> ["quality"]
        ["Makefile"] --> ["style"]
        ["Makefile"] --> ["test"]
    end

    subgraph "Automation"
        [".github/mergify.yml"] --> ["quality-failed"]
        [".coderabbit.yaml"] --> ["path_instructions"]
    end

    subgraph "Documentation"
        ["docs/Makefile"] --> ["gen"]
        ["docs/Makefile"] --> ["serve"]
    end
```
Sources: [Makefile:1-58](), [.github/mergify.yml:1-97](), [.coderabbit.yaml:1-35](), [docs/Makefile:1-32]()

---

## 2. Build System & Versioning

The build system relies on standard Python packaging conventions augmented by `setuptools_scm` to derive semantic versions dynamically from Git tags [pyproject.toml:1-3](). The environment variable `BUILD_TYPE` controls whether packaging targets release, nightly, or development builds [Makefile:8-9](). 

Common build and test actions are standardized via the root `Makefile`, including targets for creating distribution wheels and executing suite tests [Makefile:1-58]().

For detailed information on packaging configurations, versioning functions, and dependency definitions, see [Build System & Versioning](#10.1).
Sources: [Makefile:1-58](), [pyproject.toml:1-3]()

---

## 3. Code Quality & Style

Code correctness and consistency are strictly enforced across all modules (`src`, `tests`, `examples`, `setup.py`) [Makefile:2](). The project utilizes `ruff` for linting and formatting, alongside custom CUDA lint tools (`tools/lint_cuda.py`) [Makefile:24-26](). 

Code style and quality checks can be executed directly via Makefile commands:
```bash
make quality
make style
```
Additionally, automated PR reviews are augmented by configuration rules in `.coderabbit.yaml` and merge protections managed by Mergify [ .coderabbit.yaml:1-35](), [.github/mergify.yml:1-97]().

For detailed information on style rules, pre-commit integration, governance, and area ownership, see [Code Quality & Style](#10.2).
Sources: [Makefile:22-37](), [.coderabbit.yaml:1-35](), [.github/mergify.yml:1-97](), [pyproject.toml:5-16]()

---

## 4. Contributing & Developer Tutorials

Contributions to `llm-compressor` follow a structured process involving issue triage, feature proposals (RFCs), code implementation, and peer review. Contributors collaborate under the governance model defined by project committers and area owners [docs/developer/governance.md:1-25]().

Developer workflows include helper skills under `.agents/` for tasks such as model creation, styling, and testing, as well as guidelines for implementing new quantization modifiers, observers, and Mixture of Experts (MoE) support.

For detailed information on the contribution process, issue templates, and developer tutorials, see [Contributing & Developer Tutorials](#10.3).
Sources: [docs/developer/index.md:1-35](), [docs/developer/governance.md:1-25]()

---

## 5. Documentation Site

The documentation site is built using Zensical and structured via `.nav.yml` files [docs/Makefile:1-32](). Pre-build scripts such as `docs/scripts/zensical_gen_files.py` dynamically generate API documentation and navigation links before compiling static HTML sites [docs/Makefile:19-27]().

Developers can build and preview documentation locally by navigating to the `docs/` directory and executing Makefile targets:
```bash
cd docs
make install
make serve
```
Continuous integration via ReadTheDocs handles automated publishing and link checking [ [.readthedocs.yaml:1-16]()].

For detailed information on the documentation structure, build pipeline, and generation scripts, see [Documentation Site](#10.4).
Sources: [docs/Makefile:1-32](), [.readthedocs.yaml:1-16](), [docs/DEVELOPMENT.md:1-43]()

---

