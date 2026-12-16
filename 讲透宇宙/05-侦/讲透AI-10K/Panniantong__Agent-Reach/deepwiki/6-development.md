<!-- source: DeepWiki mcp.deepwiki.com · repo Panniantong/Agent-Reach · page 6 Development · fetched 2026-11-19 -->

# Development

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/pytest.yml](.github/workflows/pytest.yml)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [SECURITY.md](SECURITY.md)
- [agent_reach/__init__.py](agent_reach/__init__.py)
- [pyproject.toml](pyproject.toml)

</details>



This page serves as a high-level overview for contributors to the `agent-reach` codebase. It outlines the project layout, build and packaging mechanics, development and coding conventions defined in `CONTRIBUTING.md`, testing strategy, continuous integration and release gates, and security policies. 

As a parent page, this overview highlights the core architecture of development workflows. For exhaustive configuration and implementation details, refer to the child pages:
- For build configurations, Python requirements, and dependencies, see [Package and Dependencies](#6.1).
- For test suite architecture and execution flows, see [Testing](#6.2).
- For CI pipelines, release artifact generation, and acceptance gating, see [CI, Release, and Acceptance Gates](#6.3).

---

## Project Layout and Build System

The `agent-reach` project is packaged using modern Python packaging standards via `hatchling` [pyproject.toml:54-56](). Core source code resides in `agent_reach/`, bundled with static assets such as the agent skill documentation and setup scripts. 

**Diagram: Build and Packaging Flow (`pyproject.toml` to `agent_reach.cli:main`)**

```mermaid
flowchart TD
    Config["pyproject.toml"] -->|builds with| Hatchling["hatchling.build"]
    Hatchling --> Source["agent_reach/ (Package Source)"]
    Hatchling --> Skill["agent_reach/skill/SKILL.md"]
    Hatchling --> Scripts["agent_reach/scripts/"]
    Source --> Wheel["dist/agent-reach-*.whl"]
    Wheel --> CLI["agent_reach.cli:main"]
```
Sources: [pyproject.toml:46-57](), [.github/workflows/pytest.yml:76-83]()

For detailed documentation on `pyproject.toml` settings, runtime dependencies (`requests`, `loguru`, `pyyaml`, `yt-dlp`), development extras, and console script bindings, see [Package and Dependencies](#6.1).

Sources: [pyproject.toml:30-57]()

---

## Coding Conventions and Developer Setup

Contributors must follow the standards outlined in `CONTRIBUTING.md`. Development environments are typically bootstrapped with a local virtual environment and an editable install with development dependencies [CONTRIBUTING.md:7-12]().

Key architectural rules from `CONTRIBUTING.md`:
- **Channel Contract**: Channels inherit from the base channel abstraction, defining `can_handle(url)`, ordered backends, and live test parameters [CONTRIBUTING.md:21-27]().
- **Tool Isolation**: External tools and binaries are installed privately under `~/.agent-reach/tools/` through `runtime.tools.TOOLS` rather than globally [CONTRIBUTING.md:28-41]().
- **Read-Only Boundary**: Agent Reach enforces strict read-only guarantees; it never bypasses security boundaries or reads personal browser cookie databases directly without explicit user authorization [CONTRIBUTING.md:37-40]().

Sources: [CONTRIBUTING.md:1-42]()

---

## Testing Strategy

The test suite validates everything from command-line parsing and channel contracts to end-to-end operational readiness. Tests are executed via `pytest` and dedicated integration shell scripts.

For detailed information on `tests/conftest.py` home directory isolation, per-channel offline parsing tests, security assertions, and the integration script `test.sh`, see [Testing](#6.2).

Sources: [CONTRIBUTING.md:63](), [.github/workflows/pytest.yml:32-34]()

---

## CI, Release, and Acceptance Gates

Automated continuous integration and release verification run via GitHub Actions configurations. 

**Diagram: CI and Release Gate Pipeline (`pytest.yml` to Release Verification)**

```mermaid
flowchart TD
    PR["Pull Request / Push"] --> CI["pytest.yml (Matrix: Python 3.10-3.13)"]
    CI --> WheelJob["wheel-gate (Builds & Verifies Wheel)"]
    CI --> UpgradeJob["upgrade-from-1-5 (Migrates v1.5 to v1.6)"]
    Release["Release Tag"] --> ReleaseWorkflow["release.yml"]
    ReleaseWorkflow --> Acceptance["scripts/check_release_acceptance.py"]
```
Sources: [.github/workflows/pytest.yml:1-122]()

For details on `.github/workflows/pytest.yml`, release artifact packaging, `.github/release-acceptance.json` recording via `scripts/record_release_acceptance.py`, and release policies, see [CI, Release, and Acceptance Gates](#6.3).

Sources: [.github/workflows/pytest.yml:1-122](), [CONTRIBUTING.md:76-82]()

---

## Security Policy

Security vulnerabilities are handled responsibly via GitHub's private security advisory workflow [SECURITY.md:9-14](). 

- **Supported Versions**: Only the latest release version receives active security updates [SECURITY.md:5-8]().
- **In-Scope Issues**: Authentication and authorization bypasses, remote code execution, path traversal, Server-Side Request Forgery (SSRF), injection vulnerabilities (SQL, command, prompt), and sensitive data exposure [SECURITY.md:32-41]().
- **Reporting**: Report vulnerabilities privately rather than opening public GitHub issues [SECURITY.md:11-16]().

Sources: [SECURITY.md:1-41]()

---

