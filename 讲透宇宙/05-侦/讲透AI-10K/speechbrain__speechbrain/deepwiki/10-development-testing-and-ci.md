<!-- source: DeepWiki mcp.deepwiki.com · repo speechbrain/speechbrain · page 10 Development, Testing and CI · fetched 2026-11-19 -->

# Development, Testing and CI

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/pre-commit.yml](.github/workflows/pre-commit.yml)
- [.github/workflows/pythonapp.yml](.github/workflows/pythonapp.yml)
- [.github/workflows/verify-docs-gen.yml](.github/workflows/verify-docs-gen.yml)
- [.pre-commit-config.yaml](.pre-commit-config.yaml)
- [.yamllint.yaml](.yamllint.yaml)
- [lint-requirements.txt](lint-requirements.txt)
- [requirements.txt](requirements.txt)
- [speechbrain/augment/codec.py](speechbrain/augment/codec.py)
- [tests/PRE-RELEASE-TESTS.md](tests/PRE-RELEASE-TESTS.md)
- [tests/consistency/README.md](tests/consistency/README.md)
- [tests/recipes/README.md](tests/recipes/README.md)

</details>



## Purpose and Scope
This page provides a high-level overview of the SpeechBrain developer workflow, encompassing test suites, consistency checks, continuous integration (CI) pipelines, linting enforcement, and the release process. 

As a PARENT page, this document outlines the macro structure of the developer tooling. Detailed technical instructions, individual test implementations, and script references are documented in the respective child pages:
- For unit, integration, doctest, and CSV-driven recipe tests, see [Test Suite and Recipe Tests](#10.1).
- For GitHub Actions workflows, pre-commit integration, linting utilities, and release checklists, see [CI, Linting and Release Process](#10.2).
- For starter project templates and auxiliary developer scripts, see [Templates and Tooling](#10.3).

Sources:
- [tests/recipes/README.md:1-113]()
- [.github/workflows/pythonapp.yml:1-58]()

---

## 10.1 Test Suite and Recipe Tests
SpeechBrain implements a multi-layered testing strategy designed to catch regressions early across models, recipes, and core modules. The test suite is divided into unit tests (`tests/unittests`), integration tests (`tests/integration`), consistency checks (`tests/consistency`), and Python doctests run via `pytest` [.github/workflows/pythonapp.yml:47-58]().

Recipe-level tests are driven by CSV configurations located in `tests/recipes/` [tests/recipes/README.md:79-102](). These tests execute end-to-end training loops on minimal audio samples (`tests/samples/`) to verify that data pipelines, hyperparameter YAML parsing via `hyperpyyaml`, and loss computations execute without throwing errors [tests/recipes/README.md:31-53].

```mermaid
graph TD
    A["DeveloperPush"] --> B["pytest"]
    B --> C["tests/consistency"]
    B --> D["tests/unittests"]
    B --> E["tests/integration"]
    B --> F["doctests/speechbrain"]
    
    subgraph "RecipeTesting"
        G["tests/recipes/DATASET.csv"] --> H["tests.utils.recipe_tests.run_recipe_tests"]
        H --> I["tests/samples/ASR"]
    end

    Sources: [.github/workflows/pythonapp.yml:47-58](), [tests/recipes/README.md:79-102]()
```

For detailed documentation on writing unit tests, configuring `conftest`, and running CSV-driven recipe tests with `tests.utils.recipe_tests`, see [Test Suite and Recipe Tests](#10.1).

Sources:
- [.github/workflows/pythonapp.yml:47-58]()
- [tests/recipes/README.md:79-102]()

---

## 10.2 CI, Linting and Release Process
Continuous Integration in SpeechBrain is handled through GitHub Actions workflows that automatically validate code health on every pull request and push to main branches [.github/workflows/pythonapp.yml:5-10]. The CI harness installs pinned dependencies from `requirements.txt` using `uv`, executes test matrices across multiple Python versions, and verifies that Sphinx documentation builds correctly [.github/workflows/pythonapp.yml:16-34, .github/workflows/verify-docs-gen.yml:10-33].

Code formatting and style consistency are strictly enforced using `pre-commit` hooks `.github/workflows/pre-commit.yml:1-18` executing tools such as `ruff`, `yamllint`, and `codespell` [.pre-commit-config.yaml:16-35]. Prior to version releases, maintainers follow a rigid pre-release testing protocol [tests/PRE-RELEASE-TESTS.md:1-98] to confirm that all HuggingFace hubs, external URLs, and integration layers function as expected.

```mermaid
graph TD
    A["GitHubPullRequest"] --> B[".github/workflows/pythonapp.yml"]
    A --> C[".github/workflows/verify-docs-gen.yml"]
    A --> D[".github/workflows/pre-commit.yml"]

    subgraph "LintingAndHooks"
        D --> E["ruff"]
        D --> F["yamllint"]
        D --> G["codespell"]
    end

    subgraph "CIExecution"
        B --> H["pytestConsistency"]
        B --> I["pytestUnittests"]
        B --> J["pytestDoctests"]
        C --> K["SphinxDocsMakeHtml"]
    end

    Sources: [.github/workflows/pythonapp.yml:1-58](), [.github/workflows/verify-docs-gen.yml:1-33](), [.pre-commit-config.yaml:1-35]()
```

For detailed instructions on local linter configurations, workflow triggers, release tagging, and HuggingFace API compatibility checks, see [CI, Linting and Release Process](#10.2).

Sources:
- [.github/workflows/pythonapp.yml:1-58]()
- [.github/workflows/verify-docs-gen.yml:1-33]()
- [.pre-commit-config.yaml:1-35]()
- [tests/PRE-RELEASE-TESTS.md:1-97]()

---

## 10.3 Templates and Tooling
To streamline the creation of new models and recipes, SpeechBrain provides standardized project templates and helper utilities. These starter projects (located under `templates/` or referenced in recipes) offer boilerplate structures for tasks like automatic speech recognition, speaker identification, and signal enhancement.

Additionally, the codebase includes administrative and diagnostic tools such as `tools/readme_builder.py` for automatically updating performance tables [tests/PRE-RELEASE-TESTS.md:29-32], word error rate evaluation scripts (`compute_wer`), grapheme-to-phoneme conversion (`g2p`), and diarization error rate scoring (`der_eval`).

```mermaid
graph TD
    A["DeveloperWorkspace"] --> B["templates/StarterProjects"]
    A --> C["tools/readme_builder.py"]
    A --> D["tests/PRE-RELEASE-TESTS.md"]
    
    subgraph "EvaluationTools"
        C --> E["PERFORMANCE.md"]
        D --> F["tests/.run-recipe-tests.sh"]
        D --> G["tests/.run-HF-checks.sh"]
    end

    Sources: [tests/PRE-RELEASE-TESTS.md:29-54]()
```

For detailed guides on utilizing starter templates, running hyperparameter optimization with `hpopt`, and executing evaluation or profiling tools, see [Templates and Tooling](#10.3).

Sources:
- [tests/PRE-RELEASE-TESTS.md:29-54]()

---

