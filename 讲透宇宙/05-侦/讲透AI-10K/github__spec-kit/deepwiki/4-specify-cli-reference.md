<!-- source: DeepWiki mcp.deepwiki.com · repo github/spec-kit · page 4 specify CLI Reference · fetched 2026-11-19 -->

# specify CLI Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [AGENTS.md](AGENTS.md)
- [CHANGELOG.md](CHANGELOG.md)
- [README.md](README.md)
- [docs/reference/core.md](docs/reference/core.md)
- [pyproject.toml](pyproject.toml)
- [src/specify_cli/__init__.py](src/specify_cli/__init__.py)
- [src/specify_cli/_utils.py](src/specify_cli/_utils.py)
- [tests/test_check_tool.py](tests/test_check_tool.py)
- [tests/test_cli_version.py](tests/test_cli_version.py)
- [tests/test_merge.py](tests/test_merge.py)
- [tests/test_utils.py](tests/test_utils.py)

</details>



The `specify` CLI manages the full lifecycle of Spec-Driven Development — from project initialization to workflow automation. This page documents the architecture and shared internals of the CLI: the command structure, the `BannerGroup` display, the integration registry, and the `StepTracker` progress renderer.

For command-specific details, see the child pages:
- [specify init](#4.1) — Detailed documentation of `specify init` command, covering all options like `--integration` (replacing deprecated `--ai`), `--script`, `--here`, `--force`, `--no-git`, `--branch-numbering`, `--preset`, etc.
- [specify check and specify version](#4.2) — Document the `check` command for verifying tool installation and `version` command for displaying release information.
- [specify preset](#4.3) — Document preset management commands: `preset list`, `add`, `remove`, `search`, `resolve`, `info`, and `catalog` subcommands.
- [specify extension](#4.4) — Document extension management commands: `extension list`, `add`, `remove`, `search`, `info`, `update`, `enable`, `disable`, and `catalog` subcommands.
- [specify integration](#4.5) — Document the specify integration command group: `integration list`, `install`, `uninstall`, `switch`, `upgrade`, and `catalog` subcommands. Explain the integration lifecycle management system and how it differs from the `--ai` flag.
- [specify workflow](#4.6) — Document the specify workflow command group: `workflow run`, `resume`, `status`, `list`, `add`, `remove`, `search`, `info`, and `catalog` subcommands. Explain workflow inputs, state management, and the catalog system.
- [specify bundle](#4.7) — Document the specify bundle command group: `bundle search`, `info`, `install`, `update`, `remove`, `validate`, `build`, and `catalog` subcommands. Explain the bundle lifecycle, `bundle.yml` manifest format, component resolution, conflict detection, and the catalog stack.
- [Authentication Configuration](#4.8) — Document the opt-in authentication system for HTTP requests to catalog sources, extension downloads, and release checks. Cover `~/.specify/auth.json` configuration, supported providers (GitHub, Azure DevOps), auth schemes (bearer, basic-pat, azure-cli, azure-ad), and the `AUTH_REGISTRY` architecture.

---

## Entry Point and Dependencies

The CLI is distributed as the `specify-cli` Python package. The entry point is defined in `pyproject.toml` and points to the `main` function in the `specify_cli` package:

```toml
[project.scripts]
specify = "specify_cli:main"
```
Sources: [pyproject.toml:19-20]()

The CLI logic is implemented across several modules, with `src/specify_cli/__init__.py` serving as the primary command definition site. Key runtime dependencies include:

| Package | Role |
|---|---|
| `typer` | CLI framework and argument parsing [pyproject.toml:8]() |
| `rich` | Styled terminal output, panels, and tree rendering [pyproject.toml:10]() |
| `readchar` | Cross-platform single-keypress input for interactive menus [pyproject.toml:12]() |
| `pyyaml` | Parsing extension/preset/workflow manifests and command frontmatter [pyproject.toml:13]() |
| `platformdirs` | Managing platform-specific configuration and data paths [pyproject.toml:11]() |
| `json5` | Parsing and merging configuration files with comments [pyproject.toml:16]() |
| `packaging` | Version comparison for CLI and integration updates [pyproject.toml:14]() |

Sources: [pyproject.toml:7-17](), [src/specify_cli/__init__.py:4-12]()

---

## CLI Architecture

The `specify` CLI uses a hierarchical command structure powered by `typer`. The main `app` uses a custom `BannerGroup` to handle the visual identity of the tool, ensuring the `BANNER` and `TAGLINE` are displayed when no subcommand is provided.

**CLI architecture of `specify`**

```mermaid
graph TD
    entrypoint["specify_cli:main"]
    app["app\n(typer.Typer, cls=BannerGroup)"]
    BannerGroup["BannerGroup\n(TyperGroup)"]
    init_cmd["@app.command: init"]
    check_cmd["@app.command: check"]
    version_cmd["@app.command: version"]
    extension_app["extension_app\n(specify_cli.commands.extension)"]
    preset_app["preset_app\n(specify_cli.commands.preset)"]
    integration_app["integration_app\n(specify_cli.commands.integration)"]
    workflow_app["workflow_app\n(specify_cli.commands.workflow)"]
    bundle_app["bundle_app\n(specify_cli.commands.bundle)"]

    entrypoint --> app
    app --> BannerGroup
    app --> init_cmd
    app --> check_cmd
    app --> version_cmd
    app --> extension_app
    app --> preset_app
    app --> integration_app
    app --> workflow_app
    app --> bundle_app
    BannerGroup --> show_banner["show_banner()"]
```
Sources: [src/specify_cli/__init__.py:91-97](), [src/specify_cli/__init__.py:104-114](), [CHANGELOG.md:30-30]()

---

## Integration Registry

The CLI maintains a registry of supported AI agents. The `INTEGRATION_REGISTRY` is the single source of truth for agent metadata, mapping unique keys to `IntegrationBase` instances.

**Agent-to-Code Mapping**

```mermaid
graph LR
    subgraph "Natural Language Space"
        User["User selects --integration commandcode"]
    end

    subgraph "Code Entity Space"
        Registry["INTEGRATION_REGISTRY\n(src/specify_cli/integrations/__init__.py)"]
        Base["CommandCodeIntegration\n(src/specify_cli/integrations/commandcode/__init__.py)"]
        Config["IntegrationBase.config\n(src/specify_cli/integrations/base.py)"]
    end

    User --> Registry
    Registry --> Base
    Base --> Config
```
Sources: [AGENTS.md:13-33](), [CHANGELOG.md:135-135]()

### Supported Agents and Formats

Each agent is a self-contained subpackage under `src/specify_cli/integrations/`. The registry determines the command format and directory structure. For example, `MarkdownIntegration` provides standard `.md` commands, while `SkillsIntegration` creates directory-based skills.

| Agent Key | Name | Folder | Format | CLI Required |
|---|---|---|---|---|
| `claude` | Claude Code | `.claude/` | Skills | Yes |
| `copilot` | GitHub Copilot | `.github/` | Markdown | No |
| `gemini` | Gemini CLI | `.gemini/` | TOML | Yes |
| `commandcode`| Command Code | `.commandcode/`| Skills | Yes |
| `zed` | Zed | `.zed/` | Markdown | No |
| `hermes` | Hermes Agent | `.hermes/` | Skills | Yes |
| `mistral-vibe`| Mistral Vibe | `.mistral/` | Markdown | No |

Sources: [AGENTS.md:32-47](), [AGENTS.md:77-147](), [CHANGELOG.md:102-102](), [CHANGELOG.md:135-135]()

---

## StepTracker and UI Components

To provide a high-quality terminal experience, the CLI uses a `StepTracker` class to render a live, hierarchical status tree during initialization and workflow execution.

**StepTracker Integration**

```mermaid
sequenceDiagram
    participant CLI as "specify CLI Command"
    participant ST as "StepTracker Instance"
    participant Live as "rich.live.Live"
    
    CLI->>ST: add("constitution", "Constitution setup")
    ST->>Live: render() Tree
    Note right of Live: ○ Constitution setup (pending)
    CLI->>ST: complete("constitution", "available")
    ST->>Live: render() Tree
    Note right of Live: ● Constitution setup (available)
```
Sources: [src/specify_cli/_console.py:47-47](), [src/specify_cli/__init__.py:135-144]()

---

## Asset Management (Core Pack)

Core templates, scripts, and workflows are bundled directly into the Python wheel to support air-gapped environments. This is configured via `force-include` in the build system.

**Asset Bundling Configuration**
```toml
[tool.hatch.build.targets.wheel.force-include]
"templates/spec-template.md" = "specify_cli/core_pack/templates/spec-template.md"
"scripts/bash" = "specify_cli/core_pack/scripts/bash"
"workflows/speckit" = "specify_cli/core_pack/workflows/speckit"
"presets/lean" = "specify_cli/core_pack/presets/lean"
"extensions/git" = "specify_cli/core_pack/extensions/git"
```
Sources: [pyproject.toml:29-54]()

---

## Command Summary

| Command | Description | Child Page |
|---|---|---|
| `specify init` | Initialize a new SDD project with integrations and presets. | [specify init](#4.1) |
| `specify check` | Verify system prerequisites (Agent CLIs). | [specify check and specify version](#4.2) |
| `specify version` | Display version and release information. | [specify check and specify version](#4.2) |
| `specify integration` | Manage AI agent integration lifecycles (install, switch). | [specify integration](#4.5) |
| `specify workflow` | Run and manage automated SDD pipelines. | [specify workflow](#4.6) |
| `specify extension` | Manage modular workflow extensions and catalogs. | [specify extension](#4.4) |
| `specify preset` | Manage template and script customization layers. | [specify preset](#4.3) |
| `specify bundle` | Manage versioned component bundles. | [specify bundle](#4.7) |

Sources: [src/specify_cli/__init__.py:91-97](), [docs/reference/core.md:1-97](), [CHANGELOG.md:30-31]()

---

