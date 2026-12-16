<!-- source: DeepWiki mcp.deepwiki.com · repo NVIDIA-NeMo/Gym · page 13 Development and Contribution · fetched 2026-12-07 -->

# Development and Contribution

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.agents/skills/nemo-gym-docs/SKILL.md](.agents/skills/nemo-gym-docs/SKILL.md)
- [.agents/skills/nemo-gym-pr-checks-and-labels/SKILL.md](.agents/skills/nemo-gym-pr-checks-and-labels/SKILL.md)
- [.github/workflows/fern-docs-ci.yml](.github/workflows/fern-docs-ci.yml)
- [.github/workflows/publish-fern-docs.yml](.github/workflows/publish-fern-docs.yml)
- [AGENTS.md](AGENTS.md)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [Makefile](Makefile)
- [fern/README.md](fern/README.md)
- [fern/package.json](fern/package.json)
- [fern/versions/latest/pages/contribute/agent-skills.mdx](fern/versions/latest/pages/contribute/agent-skills.mdx)
- [fern/versions/latest/pages/contribute/development-setup.mdx](fern/versions/latest/pages/contribute/development-setup.mdx)
- [nemo_gym/sandbox/shell.py](nemo_gym/sandbox/shell.py)
- [tests/unit_tests/test_fern_docs_links.py](tests/unit_tests/test_fern_docs_links.py)
- [tests/unit_tests/test_import_linter_coverage.py](tests/unit_tests/test_import_linter_coverage.py)
- [tests/unit_tests/test_orchestration_boundary.py](tests/unit_tests/test_orchestration_boundary.py)

</details>



This wiki page provides a high-level overview for contributors to NeMo Gym (`https://github.com/NVIDIA-NeMo/Gym`), covering environment provisioning, code quality standards, testing suites, CI/CD pipelines, documentation maintenance via Fern, and bundled agent automation skills. NeMo Gym relies on modern Python packaging with `uv`, strict pre-commit hooks, and a modular architecture to support consistent evaluation and training of AI agents.

For deep-dive instructions, refer to the child pages:
- [Development Setup and Code Quality](#13.1)
- [Testing Infrastructure](#13.2)
- [CI/CD and Release](#13.3)
- [Documentation System (Fern)](#13.4)
- [Agent Skills and Automation](#13.5)

Sources: [CONTRIBUTING.md:1-29](), [AGENTS.md:1-23]()

---

## 13.1 Development Setup and Code Quality

Setting up a local NeMo Gym development environment requires Python 3.13.14+ [CONTRIBUTING.md:111-111]() and `uv` (version 0.13.4 or newer) to manage managed lockfiles across independent component directories [CONTRIBUTING.md:100-102](), [fern/versions/latest/pages/contribute/development-setup.mdx:28-36](). Each component (`resources_servers/`, `responses_api_agents/`, `responses_api_models/`) maintains its own `pyproject.toml` and `uv.lock` [fern/versions/latest/pages/contribute/development-setup.mdx:30-31](). Code quality is governed by `pre-commit` hooks enforcing `ruff`, `mypy`, import-linter boundaries, and NVIDIA SPDX copyright headers [CONTRIBUTING.md:71-76](), [fern/versions/latest/pages/contribute/development-setup.mdx:20-22](). All commits must include Developer Certificate of Origin (DCO) sign-off (`git commit -s`) [CONTRIBUTING.md:146-146]().

```mermaid
graph TB
    subgraph "NaturalLanguageSpace"
        N1["CloneAndSyncWorkspace"]
        N2["InstallPreCommitHooks"]
        N3["EnforceImportBoundaries"]
    end
    subgraph "CodeEntitySpace"
        C1["uv venv --python 3.13.14<br/>(CONTRIBUTING.md:111)"]
        C2["pre-commit install<br/>(CONTRIBUTING.md:113)"]
        C3["test_only_cli_entrypoint_imports_orchestration<br/>(tests/unit_tests/test_orchestration_boundary.py:109)"]
    end
    N1 --> C1
    N2 --> C2
    N3 --> C3
```

For complete details on cloning, component lock synchronization, optional extras, and architectural boundaries, see [Development Setup and Code Quality](#13.1).

Sources: [CONTRIBUTING.md:100-146](), [fern/versions/latest/pages/contribute/development-setup.mdx:28-77](), [tests/unit_tests/test_orchestration_boundary.py:109-115]()

---

## 13.2 Testing Infrastructure

NeMo Gym organizes testing under the root `tests/` directory, categorized into unit tests, functional tests, end-to-end (e2e) tests, and shared test harnesses [fern/versions/latest/pages/contribute/development-setup.mdx:80-85](). Tests utilize `pytest` markers and sharding to parallelize server validation across multiple target environments [fern/versions/latest/pages/contribute/development-setup.mdx:82-84](). Conformance suites validate that agent harnesses, model servers, and resources servers adhere strictly to API contracts and session protocols.

For detailed test sharding, marker configuration, and GPU e2e execution instructions, see [Testing Infrastructure](#13.2).

Sources: [CONTRIBUTING.md:124-140](), [fern/versions/latest/pages/contribute/development-setup.mdx:80-86]()

---

## 13.3 CI/CD and Release

Continuous integration runs via GitHub Actions workflows (including `cicd-main`, `unit-tests.yml`, and container builds) to check code correctness, guardwords, secrets, and component lock integrity [fern/versions/latest/pages/contribute/development-setup.mdx:74-76](). External contributors require PR verification and maintainer sign-off (`/ok to test <full-sha>`) before workflows execute [CONTRIBUTING.md:70-72](), [fern/versions/latest/pages/contribute/development-setup.mdx:115-118](). The release and freeze pipelines manage version pinning invariants and artifact publishing.

```mermaid
graph TB
    subgraph "NaturalLanguageSpace"
        I1["PullRequestAuthorization"]
        I2["WorkflowValidation"]
        I3["ReleasePublishing"]
    end
    subgraph "CodeEntitySpace"
        W1["github.event.workflow_run<br/>(.github/workflows/publish-fern-docs.yml:35)"]
        W2["unit-tests.yml<br/>(.github/workflows/unit-tests.yml:1)"]
        W3["fern-docs-ci.yml<br/>(.github/workflows/fern-docs-ci.yml:19)"]
    end
    I1 --> W2
    I2 --> W3
    I3 --> W1
```

For complete workflows, review pools, lock policies, and version pinning rules, see [CI/CD and Release](#13.3).

Sources: [CONTRIBUTING.md:69-75](), [.github/workflows/publish-fern-docs.yml:24-39](), [.github/workflows/fern-docs-ci.yml:19-33]()

---

## 13.4 Documentation System (Fern)

Documentation is authored in MDX format under the `fern/versions/latest/pages/` directory and rendered via Fern [fern/README.md:5-7](), [fern/versions/latest/pages/contribute/development-setup.mdx:138-138](). The `fern/docs.yml` file governs site navigation, versioning, and redirects [fern/versions/latest/pages/contribute/agent-skills.mdx:24-26](). Contributors can preview documentation locally using Node.js 22+ and `make docs` after provisioning dashboard authentication via `make docs-login` [fern/versions/latest/pages/contribute/development-setup.mdx:123-128](), [fern/README.md:14-25](), [Makefile:51-102](). Automated link tests (`tests/unit_tests/test_fern_docs_links.py`) ensure structural integrity across documentation pages [tests/unit_tests/test_fern_docs_links.py:17-101](), [.github/workflows/fern-docs-ci.yml:53-53]().

For guidance on page layout, local preview steps, link checking, and contribution conventions, see [Documentation System (Fern)](#13.4).

Sources: [fern/README.md:1-39](), [Makefile:1-137](), [tests/unit_tests/test_fern_docs_links.py:17-101](), [fern/versions/latest/pages/contribute/development-setup.mdx:123-142]()

---

## 13.5 Agent Skills and Automation

NeMo Gym bundles curated AI coding assistant skills under `.agents/skills/`, `.claude/skills/`, `.codex/skills/`, and `skills/` [fern/versions/latest/pages/contribute/agent-skills.mdx:11-19](). These skills encode endorsed workflows for adding benchmarks (`add-benchmark`), integrating agent harnesses (`add-harness`), debugging rollouts (`nemo-gym-debugging`), profiling rewards (`nemo-gym-reward-profiling`), and managing documentation (`nemo-gym-docs`) [fern/versions/latest/pages/contribute/agent-skills.mdx:26-45](). Compatible agents discover these playbooks natively upon opening a local repository checkout [fern/versions/latest/pages/contribute/agent-skills.mdx:20-24]().

For the complete catalog of authored skills, evaluation instructions, and automation workflows, see [Agent Skills and Automation](#13.5).

Sources: [fern/versions/latest/pages/contribute/agent-skills.mdx:1-69]()

---

