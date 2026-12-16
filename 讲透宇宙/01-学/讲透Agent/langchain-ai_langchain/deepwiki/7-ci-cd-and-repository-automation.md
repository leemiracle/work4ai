<!-- source: DeepWiki mcp.deepwiki.com · repo langchain-ai/langchain · page 7 CI/CD and Repository Automation · fetched 2026-11-13 -->

# CI/CD and Repository Automation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/scripts/check_diff.py](.github/scripts/check_diff.py)
- [.github/workflows/_compile_integration_test.yml](.github/workflows/_compile_integration_test.yml)
- [.github/workflows/_lint.yml](.github/workflows/_lint.yml)
- [.github/workflows/_release.yml](.github/workflows/_release.yml)
- [.github/workflows/_test.yml](.github/workflows/_test.yml)
- [.github/workflows/_test_pydantic.yml](.github/workflows/_test_pydantic.yml)
- [.github/workflows/check_diffs.yml](.github/workflows/check_diffs.yml)
- [.github/workflows/codspeed.yml](.github/workflows/codspeed.yml)
- [.github/workflows/integration_tests.yml](.github/workflows/integration_tests.yml)

</details>



## Purpose and scope

This page maps the repository’s CI, release, and maintenance automation to its main workflow and script entry points. It is a high-level guide; detailed behavior belongs on the child pages below. The primary CI workflow selects work based on changed files, while reusable workflows handle checks and a separate workflow manages package releases. [.github/workflows/check_diffs.yml:1-12](), [.github/workflows/_release.yml:1-5]()

- [CI Pipelines and Diff-Based Test Selection](#7.1)
- [Release Process](#7.2)
- [Issue/PR Automation and Templates](#7.3)

Sources: [.github/workflows/check_diffs.yml:1-12](), [.github/workflows/_release.yml:1-5]()

## CI workflow map

The main CI workflow, `check_diffs.yml`, runs for pushes to `master`, pull requests, and merge groups. It gathers changed files, invokes `check_diff.py`, and uses the resulting matrices to conditionally call reusable lint, unit-test, Pydantic compatibility, integration-test compilation, and VCR-test workflows. [.github/workflows/check_diffs.yml:1-20](), [.github/workflows/check_diffs.yml:40-74](), [.github/workflows/check_diffs.yml:75-145]()

The diff script maps changes to package directories and accounts for dependent packages. Separate workflows cover performance benchmarking and scheduled or manually triggered integration tests. For implementation details, see [CI Pipelines and Diff-Based Test Selection](#7.1). [.github/scripts/check_diff.py:1-13](), [.github/scripts/check_diff.py:64-127](), [.github/workflows/codspeed.yml:1-14](), [.github/workflows/integration_tests.yml:1-10]()

Sources: [.github/workflows/check_diffs.yml:1-20](), [.github/workflows/check_diffs.yml:40-145](), [.github/scripts/check_diff.py:1-13](), [.github/scripts/check_diff.py:64-127](), [.github/workflows/codspeed.yml:1-14](), [.github/workflows/integration_tests.yml:1-10]()

### CI workflow and code entities

```mermaid
graph TD
    PR["Pull request, push, or merge group"] --> Check[".github/workflows/check_diffs.yml"]
    Check --> Changed["Changed-file detection"]
    Changed --> Script[".github/scripts/check_diff.py"]
    Script --> Matrix["Dynamic job matrices"]
    Matrix --> Lint[".github/workflows/_lint.yml"]
    Matrix --> Tests[".github/workflows/_test.yml"]
    Matrix --> Pydantic[".github/workflows/_test_pydantic.yml"]
    Matrix --> Compile[".github/workflows/_compile_integration_test.yml"]
    Matrix --> VCR[".github/workflows/_test_vcr.yml"]
```

Sources: [.github/workflows/check_diffs.yml:40-74](), [.github/workflows/check_diffs.yml:75-145](), [.github/scripts/check_diff.py:1-13]()

## Release workflow

The reusable workflow `.github/workflows/_release.yml` is described as building and publishing LangChain packages to PyPI. It supports manual dispatch and workflow calls, accepts a package working directory and release-version input, and includes options for prereleases and non-master releases. For its stages and safeguards, see [Release Process](#7.2). [.github/workflows/_release.yml:1-5](), [.github/workflows/_release.yml:22-52](), [.github/workflows/_release.yml:53-109]()

### Release entry point and code entities

```mermaid
graph TD
    Dispatch["workflow_dispatch"] --> Release[".github/workflows/_release.yml"]
    Call["workflow_call"] --> Release
    Release --> Directory["EFFECTIVE_WORKING_DIR"]
    Release --> Build["build job"]
    Build --> Version["check-version outputs"]
    Build --> Distribution["Distribution build and publish workflow"]
```

Sources: [.github/workflows/_release.yml:1-5](), [.github/workflows/_release.yml:22-52](), [.github/workflows/_release.yml:53-55](), [.github/workflows/_release.yml:121-154]()

## Issue/PR automation and templates

The repository-automation child page covers issue and pull-request templates, labelers, Dependabot, issue-link requirements, and scheduled profile refreshes. See [Issue/PR Automation and Templates](#7.3) for the detailed inventory and behavior.

Sources: No supporting file contents for these topics were provided.

---

