<!-- source: DeepWiki mcp.deepwiki.com · repo ev-flow/quark-engine · page 6 Development · fetched 2026-11-16 -->

# Development

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/build/doctrees/addRules.doctree](docs/build/doctrees/addRules.doctree)
- [docs/build/doctrees/coding_style.doctree](docs/build/doctrees/coding_style.doctree)
- [docs/build/doctrees/contribution.doctree](docs/build/doctrees/contribution.doctree)
- [docs/build/doctrees/dev.doctree](docs/build/doctrees/dev.doctree)
- [docs/build/doctrees/dev_index.doctree](docs/build/doctrees/dev_index.doctree)
- [docs/build/doctrees/index.doctree](docs/build/doctrees/index.doctree)
- [docs/build/doctrees/install.doctree](docs/build/doctrees/install.doctree)
- [docs/build/html/_sources/coding_style.rst.txt](docs/build/html/_sources/coding_style.rst.txt)
- [docs/build/html/_sources/dev.rst.txt](docs/build/html/_sources/dev.rst.txt)
- [docs/source/malware_report.rst](docs/source/malware_report.rst)

</details>



This section covers everything needed to contribute to quark-engine: the repository layout, coding standards, CI/CD pipelines, packaging, and testing infrastructure.

- For details on coding standards, see [Coding Style](#6.2)
- For the test suite layout and how to run tests, see [Testing](#6.5)
- For the CI/CD pipelines, see [CI/CD and Release Workflows](#6.3)
- For packaging details, see [Packaging and Distribution](#6.4)
- For repository layout, see [Project Structure](#6.1)

---

## Git Branching Model

The repository at `https://github.com/quark-engine/quark-engine` uses a structured six-branch model.

**Branch overview**

| Branch | Purpose | Merges into |
|--------|---------|-------------|
| `master` | Stable, production releases | — |
| `dev` | Beta integration; features go here before release | `master` |
| `feature` | New feature development | `dev` |
| `testing` | Unit tests and fixture development | `dev` |
| `hotfix` | Bug fixes | `dev` and `master` |
| `doc` | Documentation updates | `dev` and `master` |

**Branching flow diagram**

```mermaid
gitGraph
   commit id: "release"
   branch dev
   checkout dev
   commit id: "beta"
   branch feature
   checkout feature
   commit id: "new feature"
   checkout dev
   merge feature id: "merge feature"
   branch testing
   checkout testing
   commit id: "add tests"
   checkout dev
   merge testing id: "merge tests"
   branch hotfix
   checkout hotfix
   commit id: "fix bug"
   checkout dev
   merge hotfix id: "merge hotfix to dev"
   checkout master
   merge hotfix id: "merge hotfix to master"
   checkout master
   merge dev id: "stable release"
```

Sources: [docs/build/html/_sources/dev.rst.txt:1-63]()

---

## Release Versioning

Quark-engine uses a calendar-based version scheme: `vYY.MM`, where `YY` is the two-digit year and `MM` is the two-digit month of release. For example, `v19.10` was released in October 2019.

Sources: [docs/build/html/_sources/dev.rst.txt:44-48]()

---

## Contributing

### Submitting Patches

Patches are submitted as GitHub Pull Requests from a fork of the repository. All new code should include unit tests placed in the `tests/` directory. Fixing a bug should include a test that reproduces the bug.

### Ticketing

Bug reports and feature requests are tracked via GitHub Issues at `https://github.com/quark-engine/quark-engine/issues`.

### Contributor Stages

| Stage | Description |
|-------|-------------|
| **Contributor** | Anyone who comments, fixes a typo, asks a question, or reports a bug |
| **Contributor with mentor** | Active contributors identified by core members and assigned a mentor |
| **Core member** | Promoted by private vote among existing core members |

Sources: [docs/build/doctrees/contribution.doctree:1-56](), [docs/build/html/_sources/dev.rst.txt:57-63]()

---

## Codebase Layout and Development Touchpoints

The diagram below maps the major development concerns to their locations in the repository.

```mermaid
graph TD
    subgraph "Source Code"
        core["quark/core/\n(analysis engine, backends)"]
        evaluator["quark/evaluator/pyeval.py\n(bytecode evaluator)"]
        script["quark/script/__init__.py\n(scripting API)"]
        utils["quark/utils/\n(weight, output, exceptions)"]
        webreport["quark/webreport/\n(report generation)"]
        exceptions["quark/utils/exceptions.py\n(QuarkXxxError types)"]
    end
    subgraph "Tests"
        tests["tests/\n(pytest fixtures and unit tests)"]
        conftest["tests/conftest.py\n(APK sample fixtures)"]
    end
    subgraph "CI/CD"
        workflows[".github/workflows/\n(pytest, release, pypi, docker, codeql)"]
        travis[".travis.yml\n(legacy CI)"]
    end
    subgraph "Packaging"
        setup["setup.py\n(PyPI entry points, extras)"]
        debian["debian/\n(Kali/Debian dh-virtualenv package)"]
        docker["Dockerfile\n(Docker image)"]
    end
    subgraph "Docs"
        docs["docs/source/\n(.rst source files)"]
        docsbuild["docs/build/\n(generated HTML)"]
    end

    core --> tests
    evaluator --> tests
    script --> tests
    utils --> tests
    conftest --> tests
    tests --> workflows
    core --> setup
    setup --> docker
```

Sources: [docs/build/doctrees/dev_index.doctree:1-9](), [docs/build/html/_sources/coding_style.rst.txt:1-166]()

---

## Key Coding Conventions at a Glance

The full coding style reference is in [Coding Style](#6.2). The table below is a quick-reference summary of the hard rules.

| Concern | Rule |
|---------|------|
| **File/folder names** | All lowercase |
| **Indentation** | 4 spaces (no tabs) |
| **Max line length** | 79 characters |
| **String delimiters** | Double quotes `"` |
| **Logging** | Use `logging.getLogger(__name__)`, not `print()` |
| **Exceptions file** | `quark/utils/exceptions.py` |
| **Exception naming** | Must start with `Quark` and end with `Error` |
| **Exception catching** | `except Exception as e:` — not the comma syntax |
| **Copyright header** | Every source file starts with the two-line GPL header |
| **Docstrings** | Required on all classes and methods (PEP 257) |
| **Wildcard imports** | Forbidden — always name objects explicitly |

The copyright header that must appear at the top of every source file is:

```
# This file is part of Quark Engine - https://quark-engine.rtfd.io
# See GPLv3 for copying permission.
```

Sources: [docs/build/html/_sources/coding_style.rst.txt:1-166]()

---

## Development Workflow Overview

The diagram below traces a typical contribution from writing code to landing on `master`, identifying the relevant file and tooling touchpoints at each step.

```mermaid
flowchart TD
    A["Fork repository\ngithub.com/quark-engine/quark-engine"]
    B["Create branch\nfeature/* or hotfix/*"]
    C["Write code\nquark/core/, quark/utils/, etc."]
    D["Add / update tests\ntests/ directory"]
    E["Verify style\nPEP 8 + PEP 257\nquark/utils/exceptions.py for new exceptions"]
    F["Open Pull Request\nto dev branch"]
    G["CI runs\n.github/workflows/ (pytest, smoke tests, codeql)"]
    H["Review + merge to dev"]
    I["Merge dev to master\nTag release vYY.MM"]
    J["Automated publish\n.github/workflows/ PyPI + Docker"]

    A --> B --> C --> D --> E --> F --> G --> H --> I --> J
```

Sources: [docs/build/html/_sources/dev.rst.txt:1-63](), [docs/build/doctrees/dev_index.doctree:1-9]()

---

## Sub-section Guide

| Section | What it covers |
|---------|---------------|
| [6.1 Project Structure](#6.1) | Directory layout of all packages, tests, CI config, and docs |
| [6.2 Coding Style](#6.2) | PEP 8/257 rules, naming conventions, logging, docstrings, copyright header |
| [6.3 CI/CD and Release Workflows](#6.3) | GitHub Actions pipelines, PyPI publish, Docker build, CodeQL, Travis CI |
| [6.4 Packaging and Distribution](#6.4) | `setup.py` entry points, Debian/Kali package, Docker image build |
| [6.5 Testing](#6.5) | Test suite layout under `tests/`, fixtures in `conftest.py`, coverage |

---

