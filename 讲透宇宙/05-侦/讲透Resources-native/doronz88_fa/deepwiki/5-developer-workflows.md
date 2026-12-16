<!-- source: DeepWiki mcp.deepwiki.com · repo doronz88/fa · page 5 Developer Workflows · fetched 2026-11-16 -->

# Developer Workflows

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ide-completions/sublime/sig.sublime-completions](ide-completions/sublime/sig.sublime-completions)
- [pytest.ini](pytest.ini)
- [scripts/git/pre-commit](scripts/git/pre-commit)

</details>



This page provides an overview of the contributing infrastructure for the Firmware Analysis (FA) framework, covering testing frameworks, automated documentation generation, IDE tooling, and continuous integration pipelines. As a parent page, it summarizes high-level architectural concepts; for detailed implementation guides, consult the respective child pages.

Sources: [`scripts/git/pre-commit:1-104`]()

---

## 5.1 Testing

The test suite relies on `pytest` [pytest.ini:1-3]() equipped with custom fixtures and command-line options to validate interpreter execution, signature parsing, and database mutation logic. Tests support both isolated execution via mock utilities (`tests/utils/mock_fa.py`) and live integration runs against IDA Pro using `--ida` and `--idb` flags. ELF test suites utilize helper builders (such as `sample_elf` leveraging `simpleelf` and `keystone`) to generate binary test fixtures on the fly.

For comprehensive details on conftest fixtures, mock environments, and execution suites, see [Testing](#5.1).

Sources: [`pytest.ini:1-3`]()

### Testing Infrastructure Mapping

```mermaid
graph TD
    A["TestRunnerEngine"] --> B["PytestConfiguration [pytest.ini:1-3]"]
    A --> C["MockInterpreter [tests/utils/mock_fa.py]"]
    A --> D["ELFTestSuites"]

    subnames1["Code Entities"]
    style subnames1 fill:none,stroke:none
```
Sources: [`pytest.ini:1-3`]()

---

## 5.2 Docs Generation & IDE Completions

FA maintains strict synchronization between command definitions and user-facing documentation through automated git hooks. The pre-commit utility [scripts/git/pre-commit:1-103]() inspects command modules within `fa/commands`, extracts argument parsers [scripts/git/pre-commit:45-50](), and automatically updates both `commands.md` and IDE completion definitions at `ide-completions/sublime/sig.sublime-completions` [scripts/git/pre-commit:15-21](). If modifications cause divergence between code and generated artifacts, the commit is aborted with a review prompt [scripts/git/pre-commit:97-99]().

For installation scripts (`scripts/git/install.py`) and editor integration instructions, see [Docs Generation & IDE Completions](#5.2).

Sources: [`scripts/git/pre-commit:1-104](), [`ide-completions/sublime/sig.sublime-completions:1-222`]()

### Documentation & Completion Pipeline Mapping

```mermaid
graph TD
    A["PreCommitUtility [scripts/git/pre-commit:1-104]"] --> B["ParserIntrospection [scripts/git/pre-commit:43-50]"]
    B --> C["CommandDocumentation [commands.md]"]
    B --> D["SublimeCompletions [ide-completions/sublime/sig.sublime-completions:1-222]"]

    subnames2["Code Entities"]
    style subnames2 fill:none,stroke:none
```
Sources: [`scripts/git/pre-commit:1-104](), [`ide-completions/sublime/sig.sublime-completions:1-222`]()

---

## 5.3 CI/CD and Packaging

Continuous Integration and packaging infrastructure automate code validation and distribution. GitHub Actions workflows execute a comprehensive linting and testing matrix across multiple operating systems and Python versions. Distribution metadata, dependencies, and package data inclusions are managed centrally via `pyproject.toml`.

For details on GitHub Actions matrix configurations and PyPI publishing workflows, see [CI/CD and Packaging](#5.3).

Sources: [`pytest.ini:1-3`]()

---

