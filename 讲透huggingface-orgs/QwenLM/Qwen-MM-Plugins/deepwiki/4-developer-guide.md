<!-- source: DeepWiki mcp.deepwiki.com · repo QwenLM/Qwen-MM-Plugins · page 4 Developer Guide · fetched 2026-11-18 -->

# Developer Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [AGENTS.md](AGENTS.md)
- [CLAUDE.md](CLAUDE.md)
- [CONTRIBUTING.md](CONTRIBUTING.md)

</details>



This guide provides a high-level overview of the development workflow for the Qwen-MM-Plugins repository. It covers the lifecycle of a contribution, from adding new capabilities to testing and continuous integration.

The repository follows a modular "Capability" architecture where each feature is isolated within its own directory under `src/capabilities/` [CLAUDE.md:48-49](). Developers interact with a shared framework and a set of automation scripts to ensure cross-harness compatibility (Claude Code, Codex, etc.).

### Development Workflow Overview

The development process typically follows these stages:
1.  **Environment Setup**: Using `scripts/dev-install.sh` to set up editable installs and dependency profiles [CONTRIBUTING.md:12-16]().
2.  **Implementation**: Adding or modifying code within `src/capabilities/<name>/` or `src/shared/` [CONTRIBUTING.md:24-25]().
3.  **Local Debugging**: Running MCP servers directly from source via `python3 src/capabilities/<cap>/<pkg>` [CLAUDE.md:30-31]().
4.  **Verification**: Running the `pytest` suite and `ruff` for linting [CLAUDE.md:40-42]().

### Development Entity Mapping

The following diagram maps the logical development tasks to the specific code entities and scripts responsible for them.

**Diagram: Task-to-Entity Mapping**
```mermaid
graph TD
    subgraph "Natural Language Space"
        Task_Add["Add New Feature"]
        Task_Debug["Debug Tool Execution"]
        Task_Verify["Verify Code Quality"]
    end

    subgraph "Code Entity Space"
        Script_Install["scripts/dev-install.sh"]
        Script_DevPlugin["scripts/dev-plugin.sh"]
        Framework["src/mcp_framework.py"]
        CapabilityDir["src/capabilities/&lt;name&gt;/"]
        SharedLib["src/shared/"]
        Pytest["tests/conftest.py"]
        Ruff["ruff.toml"]
    end

    Task_Add --> CapabilityDir
    Task_Add --> Framework
    Task_Debug --> Script_DevPlugin
    Task_Debug --> Script_Install
    Task_Verify --> Pytest
    Task_Verify --> Ruff
    
    CapabilityDir -.-> SharedLib
    Framework -.-> CapabilityDir
```
Sources: [CLAUDE.md:48-81](), [CONTRIBUTING.md:12-42]()

---

### Adding a New Capability
Adding a capability involves creating a structured directory that may include an **Agent Skill** (`skill/` directory with `SKILL.md`) and an **MCP Server** package [CLAUDE.md:7-15](). The MCP server must follow the `TOOL` dictionary and `handle` function pattern for auto-discovery by the framework [CLAUDE.md:53, 67]().

For a step-by-step walkthrough of directory layouts, manifest files (`plugin.json`), and registration in `pyproject.toml`, see **[Adding a New Capability](#4.1)**.

### Local Development & Debugging
Developers can test MCP servers using standard I/O by piping JSON-RPC calls directly into the server package [CLAUDE.md:38](). The repository provides `scripts/dev-install.sh` to manage environment profiles (e.g., `core`, `all`) and `scripts/dev-plugin.sh` to exercise the full plugin chain within a harness [CONTRIBUTING.md:12-16]().

For details on the four debugging modes and using `--check-system` diagnostics, see **[Local Development & Debugging](#4.2)**.

### Testing
The test suite, located in `tests/`, uses `pytest` and features auto-discovery via `conftest.py`. It includes layers for smoke/schema testing, asset rendering, and protocol verification [CLAUDE.md:41](). Some tests are marked for "reachability" to distinguish between local unit tests and those requiring external API access [CONTRIBUTING.md:44-45]().

For information on adding tests for new plugins and managing test markers, see **[Testing](#4.3)**.

### CI/CD & Scripts
Continuous Integration is handled via GitHub Actions (`ci.yml`), covering multi-platform testing (Ubuntu, macOS, Windows) and manifest validation via `check_manifests.py`. The repository also includes utility scripts for generating documentation and visualizing session traces [CLAUDE.md:80-84]().

**Diagram: CI Pipeline Logic**
```mermaid
graph LR
    subgraph "CI Workflow (ci.yml)"
        Trigger["git push"] --> Lint["ruff check"]
        Lint --> Manifest["check_manifests.py"]
        Manifest --> TestMatrix["Pytest Matrix"]
    end

    subgraph "Environment Profiles"
        Base["dev-install.sh (base)"]
        Core["dev-install.sh (core)"]
        All["dev-install.sh (all)"]
    end

    TestMatrix --> Base
    TestMatrix --> Core
    TestMatrix --> All
```
Sources: [CONTRIBUTING.md:12-16](), [CLAUDE.md:40-42]()

For details on the CI matrix, dependency management with `uv`, and trace visualization tools, see **[CI/CD & Scripts](#4.4)**.

---

### Key Contribution Rules
*   **Isolation**: Keep capability-specific code in `src/capabilities/<name>/` [CONTRIBUTING.md:24]().
*   **Lazy Imports**: Dependencies should be imported lazily to keep the base footprint small [CONTRIBUTING.md:29]().
*   **Compatibility**: Preserve existing MCP tool signatures (names, inputs, outputs) to avoid breaking harnesses [CONTRIBUTING.md:26-27]().
*   **Shared Code**: Only move code to `src/shared/` if it is utilized by multiple capabilities [CONTRIBUTING.md:25]().

Sources: [CONTRIBUTING.md:24-32]()

---

