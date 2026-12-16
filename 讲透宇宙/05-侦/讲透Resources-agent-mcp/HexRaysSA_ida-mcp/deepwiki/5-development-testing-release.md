<!-- source: DeepWiki mcp.deepwiki.com · repo HexRaysSA/ida-mcp · page 5 Development, Testing & Release · fetched 2026-11-16 -->

# Development, Testing & Release

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/bump_version.py](.github/bump_version.py)
- [.github/workflows/ci.yml](.github/workflows/ci.yml)
- [.github/workflows/release.yml](.github/workflows/release.yml)
- [ida_mcp_plugin.py](ida_mcp_plugin.py)

</details>



## Purpose and Scope

This page provides a high-level overview of the developer workflow, testing infrastructure, Continuous Integration (CI) pipelines, release automation, and contribution guidelines for `ida-mcp`. The developer lifecycle integrates automated pytest suites, static analysis (`ruff`, `ty`), TypeScript validations, calendar-based version synchronization across all manifests, and automated publishing workflows.

For deep technical details, refer to the child pages:
- For test suite execution and fixture design, see [Test Suite & Fixtures](#5.1).
- For CI pipeline jobs and status checks, see [CI Pipeline](#5.2).
- For release automation and version management, see [Version Bumping & Release Workflow](#5.3).
- For contribution policies and repository licensing, see [Contributing & Licensing](#5.4).

```mermaid
graph TD
    CI[.github/workflows/ci.yml] -->|PythonTestsMatrix| PT[pytest]
    CI -->|PythonStaticAnalysis| PC[ruff / ty]
    CI -->|VersionValidation| BV[.github/bump_version.py]
    CI -->|TypeScriptValidation| TS[npm test / typecheck]
```
*Diagram 1: Continuous Integration Pipeline Mapping to Code Entities*

Sources: [.github/workflows/ci.yml:1-92]()

---

## 5.1 Test Suite & Fixtures

The repository maintains an extensive test suite under `tests/` covering MCP tool execution, CLI subcommands, semantic tracing, dashboard metrics, log archives, hook rewrites, path resolution, and package metadata. Manual test harnesses are also provided under `scripts/`. 

For complete documentation on test organization, `conftest.py` fixtures, snapshot validations, and manual runners, see [Test Suite & Fixtures](#5.1).

Sources: [.github/workflows/ci.yml:41-43]()

---

## 5.2 CI Pipeline

The CI pipeline defined in [.github/workflows/ci.yml:1-92]() automates quality gates across pull requests and pushes to `main`. It executes a multi-version Python `pytest` matrix (testing Python 3.11 and 3.14), runs static analysis via `ruff` and `ty`, checks version consistency across manifests via [.github/bump_version.py:1-60](), and executes TypeScript typechecks and unit tests via `npm` [.github/workflows/ci.yml:16-92]().

For detailed configuration parameters, caching strategies, and environment settings, see [CI Pipeline](#5.2).

Sources: [.github/workflows/ci.yml:1-92](), [.github/bump_version.py:1-60]()

---

## Version & Release Automation

```mermaid
graph TD
    Rel[.github/workflows/release.yml] -->|InvokeVersionBump| Script[.github/bump_version.py]
    Script -->|SynchronizeManifests| Files[package.json / pyproject.toml / ida-plugin.json]
    Rel -->|BuildDistributions| Build[uv build]
    Rel -->|BuildPluginArchive| Zip[zipfile -c ida-mcp-plugin.zip]
    Rel -->|PublishArtifacts| Pub[uv publish / gh release create]
```
*Diagram 2: Release Automation Topology and Managed Files*

Sources: [.github/workflows/release.yml:1-126](), [.github/bump_version.py:1-60]()

---

## 5.3 Version Bumping & Release Workflow

Release automation is handled by [.github/workflows/release.yml:1-126]() upon manual `workflow_dispatch` triggers. It invokes [.github/bump_version.py:1-60]() to bump calendar-based versions (`YYYYMMDD.0.rev`), verifies requirement alignment between `pyproject.toml` and `ida-plugin.json` [.github/bump_version.py:82-105](), builds wheel distributions via `uv build`, packages the IDA plugin zip archive, tags the release, and publishes distributions to PyPI and GitHub Releases.

For step-by-step instructions and dispatch options, see [Version Bumping & Release Workflow](#5.3).

Sources: [.github/workflows/release.yml:1-126](), [.github/bump_version.py:1-105]()

---

## 5.4 Contributing & Licensing

Contributions to `ida-mcp` are governed by explicit repository rules and developer environment setups. Development conventions utilize `.python-version` specifications, `.gitignore` rules, and adherence to the MIT License.

For detailed contribution workflows and licensing terms, see [Contributing & Licensing](#5.4).

Sources: [.github/workflows/release.yml:1-126]()

---

