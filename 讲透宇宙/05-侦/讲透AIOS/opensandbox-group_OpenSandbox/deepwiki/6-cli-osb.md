<!-- source: DeepWiki mcp.deepwiki.com · repo opensandbox-group/OpenSandbox · page 6 CLI (osb) · fetched 2026-11-16 -->

# CLI (osb)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cli/README.md](cli/README.md)
- [cli/pyproject.toml](cli/pyproject.toml)
- [cli/src/opensandbox_cli/client.py](cli/src/opensandbox_cli/client.py)
- [cli/src/opensandbox_cli/commands/command.py](cli/src/opensandbox_cli/commands/command.py)
- [cli/src/opensandbox_cli/commands/config_cmd.py](cli/src/opensandbox_cli/commands/config_cmd.py)
- [cli/src/opensandbox_cli/commands/devops.py](cli/src/opensandbox_cli/commands/devops.py)
- [cli/src/opensandbox_cli/commands/diagnostics.py](cli/src/opensandbox_cli/commands/diagnostics.py)
- [cli/src/opensandbox_cli/commands/file.py](cli/src/opensandbox_cli/commands/file.py)
- [cli/src/opensandbox_cli/commands/sandbox.py](cli/src/opensandbox_cli/commands/sandbox.py)
- [cli/src/opensandbox_cli/commands/skills.py](cli/src/opensandbox_cli/commands/skills.py)
- [cli/src/opensandbox_cli/commands/snapshot.py](cli/src/opensandbox_cli/commands/snapshot.py)
- [cli/src/opensandbox_cli/commands/template.py](cli/src/opensandbox_cli/commands/template.py)
- [cli/src/opensandbox_cli/commands/terminal.py](cli/src/opensandbox_cli/commands/terminal.py)
- [cli/src/opensandbox_cli/config.py](cli/src/opensandbox_cli/config.py)
- [cli/src/opensandbox_cli/main.py](cli/src/opensandbox_cli/main.py)
- [cli/src/opensandbox_cli/output.py](cli/src/opensandbox_cli/output.py)
- [cli/src/opensandbox_cli/skill_registry.py](cli/src/opensandbox_cli/skill_registry.py)
- [cli/src/opensandbox_cli/skills/opensandbox-command-execution.md](cli/src/opensandbox_cli/skills/opensandbox-command-execution.md)
- [cli/src/opensandbox_cli/skills/opensandbox-file-operations.md](cli/src/opensandbox_cli/skills/opensandbox-file-operations.md)
- [cli/src/opensandbox_cli/skills/opensandbox-sandbox-lifecycle.md](cli/src/opensandbox_cli/skills/opensandbox-sandbox-lifecycle.md)
- [cli/src/opensandbox_cli/utils.py](cli/src/opensandbox_cli/utils.py)
- [cli/tests/test_cli_help.py](cli/tests/test_cli_help.py)
- [cli/tests/test_commands.py](cli/tests/test_commands.py)
- [cli/tests/test_config.py](cli/tests/test_config.py)
- [cli/tests/test_duration_overflow.py](cli/tests/test_duration_overflow.py)
- [cli/tests/test_output.py](cli/tests/test_output.py)
- [cli/tests/test_output_encoding.py](cli/tests/test_output_encoding.py)
- [cli/tests/test_skills.py](cli/tests/test_skills.py)
- [cli/tests/test_utils.py](cli/tests/test_utils.py)
- [docs/cli/index.md](docs/cli/index.md)

</details>



The purpose of this page is to provide a high-level overview of the `osb` command-line interface, its configuration model, command groups, agent skill installation workflows, and development setup [cli/README.md:1-13](), [cli/src/opensandbox_cli/commands/skills.py:15-17]().

`osb` is the command-line interface for OpenSandbox. It supports common daily workflows such as creating and managing sandboxes, building golden-image templates, running commands inside sandboxes, reading and modifying sandbox files, inspecting network egress policies, managing the Credential Vault, collecting diagnostics, and installing AI agent skills [cli/README.md:1-13](). It is built on top of the OpenSandbox Python SDK using the `click` framework [cli/pyproject.toml:44-56](), providing a streamlined path from the terminal to working sandbox environments [cli/README.md:1-13]().

This is a parent page. For in-depth details, see the child pages:
- [CLI Commands Reference](#6.1) — Complete reference for all command groups, options, and usage examples.
- [CLI Agent Skills](#6.2) — Bundled agent skills system, supported targets, and the install/uninstall workflow.

Sources: [cli/README.md:1-13](), [cli/src/opensandbox_cli/commands/skills.py:15-17](), [cli/pyproject.toml:44-56]()

---

## CLI Architecture & Context

The CLI is implemented with the `click` framework (`BannerGroup` and `cli`) and maintains a `ClientContext` instance (`ctx.obj`) to carry shared state, including connection configuration and resolved SDK client wrappers [cli/src/opensandbox_cli/main.py:85-167](). This context manages connection parameters resolved dynamically from CLI flags, environment variables, and configuration files [cli/src/opensandbox_cli/main.py:99-166]().

### Natural Language Space to Code Entity Space Mapping

The diagram below maps top-level natural language `osb` commands and groups to the Python command modules, configuration resolution functions, and SDK client entities [cli/src/opensandbox_cli/main.py:27-39]().

Title: CLI Command Groups to Code Entities
```mermaid
graph TD
  subgraph CLI_Root["cli/src/opensandbox_cli/main.py"]
    OSB["osb"]
    OSB --> CCTX["ClientContext"]
  end

  subgraph Command_Groups["cli/src/opensandbox_cli/commands/"]
    CCTX --> SG["sandbox_group cli/src/opensandbox_cli/commands/sandbox.py"]
    CCTX --> CG["command_group cli/src/opensandbox_cli/commands/command.py"]
    CCTX --> FG["file_group cli/src/opensandbox_cli/commands/file.py"]
    CCTX --> SKG["skills_group cli/src/opensandbox_cli/commands/skills.py"]
    CCTX --> CVG["credential_vault_group cli/src/opensandbox_cli/commands/credential_vault.py"]
    CCTX --> DG["diagnostics_group cli/src/opensandbox_cli/commands/diagnostics.py"]
    CCTX --> DVG["devops_group cli/src/opensandbox_cli/commands/devops.py"]
    CCTX --> CFG["config_group cli/src/opensandbox_cli/commands/config_cmd.py"]
    CCTX --> EGG["egress_group cli/src/opensandbox_cli/commands/egress.py"]
  end

  subgraph SDK_Layer["OpenSandbox Python SDK"]
    SG --> SBOX["SandboxSync opensandbox.sync.sandbox"]
    CG --> CMD["CommandsAdapter opensandbox.adapters.commands"]
    FG --> FS["FilesystemAdapter opensandbox.adapters.filesystem"]
    CVG --> CVA["CredentialVaultAdapter opensandbox.adapters.vault"]
    DG --> DIA["DiagnosticsAdapter opensandbox.adapters.diagnostics"]
    EGG --> EGRESSA["EgressAdapter opensandbox.adapters.egress"]
  end

  subgraph Config_Layer["Configuration Logic"]
    CFG --> RESOLVE["resolve_config opensandbox_cli.config"]
  end
```

Sources: [cli/src/opensandbox_cli/main.py:27-179](), [cli/src/opensandbox_cli/commands/sandbox.py:53-59]()

---

## Configuration Model

The CLI configuration uses a layered resolution strategy: command-line options take highest precedence, followed by environment variables (`OPEN_SANDBOX_API_KEY`, `OPEN_SANDBOX_DOMAIN`), configuration files (such as `~/.opensandbox/config.toml`), and hardcoded defaults [cli/src/opensandbox_cli/main.py:99-158](). Resolution is performed by `resolve_config()` and stored in `ClientContext` [cli/src/opensandbox_cli/main.py:151-166]().

Users manage configuration files through the `osb config` command group, which supports initialization (`osb config init`), inspecting settings (`osb config show`), and updating individual parameters (`osb config set section.field value`) [cli/tests/test_commands.py:124-187]().

For detailed configuration parameters, file schemas, and management commands, see [CLI Commands Reference](#6.1).

Sources: [cli/src/opensandbox_cli/main.py:99-166](), [cli/tests/test_commands.py:124-187]()

---

## Command Groups

The CLI organizes its capabilities into dedicated command groups implemented across modules in `cli/src/opensandbox_cli/commands/` [cli/src/opensandbox_cli/main.py:27-38]():

| Command Group          | Purpose                                                                                   | Example Commands                                          |
|-----------------------|-------------------------------------------------------------------------------------------|-----------------------------------------------------------|
| **sandbox**            | Manage sandbox lifecycle: create, list, inspect, pause, resume, kill, renew, endpoints    | `osb sandbox create`, `osb sandbox kill` [cli/tests/test_cli_help.py:63-64]() |
| **template**           | Manage golden-image templates: create, get, list, delete                                 | `osb template create`, `osb template list` [cli/tests/test_cli_help.py:72-73]() |
| **snapshot**           | Manage sandbox snapshots: create, get, list, delete                                     | `osb snapshot create`, `osb snapshot list` [cli/tests/test_cli_help.py:72-73]() |
| **command**            | Run commands inside sandboxes with foreground or background execution                     | `osb command run`, `osb command status` [cli/tests/test_cli_help.py:80-81]() |
| **file**               | Filesystem operations inside sandboxes: cat, write, upload, download, rm, mv, mkdir etc. | `osb file cat`, `osb file write` [cli/tests/test_cli_help.py:94-95]() |
| **egress**             | Inspect and patch sandbox network egress policies                                        | `osb egress get`, `osb egress patch` [cli/tests/test_cli_help.py:110-111]() |
| **credential-vault**   | Manage Credential Vault: secrets, bindings, and proxy setup                              | `osb credential-vault create`, `osb credential-vault get` [cli/tests/test_cli_help.py:118-126]() |
| **diagnostics**        | Low-level sandbox diagnostics such as logs and events                                   | `osb diagnostics logs`, `osb diagnostics events` [cli/tests/test_cli_help.py:147-164]() |
| **devops**             | Experimental diagnostics and troubleshooting commands                                   | `osb devops logs`, `osb devops inspect` [cli/tests/test_cli_help.py:141-142]() |
| **skills**             | Install, list, show, and uninstall AI agent skills                                      | `osb skills install`, `osb skills list` [cli/tests/test_cli_help.py:171-172]() |
| **config**             | CLI configuration management                                                            | `osb config init`, `osb config show` [cli/tests/test_cli_help.py:133-134]() |

For complete usage documentation and options, see [CLI Commands Reference](#6.1).

Sources: [cli/src/opensandbox_cli/main.py:27-38](), [cli/tests/test_cli_help.py:30-172]()

---

## Agent Skills

OpenSandbox bundles an agent skills system that exposes OpenSandbox development rules and APIs to AI coding assistants [cli/src/opensandbox_cli/commands/skills.py:15-17](). The CLI's `osb skills` command group interacts with the built-in registry to install, inspect, list, and remove these skills [cli/src/opensandbox_cli/commands/skills.py:15-180]().

Skills are maintained as Markdown files under `cli/src/opensandbox_cli/skills/` and are rendered for target developer tools (such as Claude Code, Cursor, Codex, GitHub Copilot, Windsurf, Cline, and OpenCode) across `project` or `global` scopes [cli/src/opensandbox_cli/commands/skills.py:65-180](), [cli/src/opensandbox_cli/skill_registry.py:1-42]().

### Agent Skills Natural Language to Code Entity Space Mapping

The diagram below correlates the natural language skill concepts with their backing code entities in the skill registry module.

Title: Agent Skills Architecture to Code Entities
```mermaid
graph TD
  subgraph CLI_Skills["cli/src/opensandbox_cli/commands/skills.py"]
    SKG["skills_group"] --> INST["install/uninstall commands"]
  end

  subgraph Skill_Registry["cli/src/opensandbox_cli/skill_registry.py"]
    INST --> REG["skill_registry.py"]
    REG --> BUILTIN["BUILTIN_SKILLS dict"]
    BUILTIN --> SPEC["SkillSpec dataclass"]
  end

  subgraph Skill_Sources["cli/src/opensandbox_cli/skills/"]
    SPEC --> MD1["opensandbox-sandbox-lifecycle.md"]
    SPEC --> MD2["opensandbox-command-execution.md"]
    SPEC --> MD3["opensandbox-file-operations.md"]
  end

  subgraph Target_Config["Target Scopes"]
    INST --> TARGETS["_TARGETS dict"]
    TARGETS --> SCOPES["project / global scope copy/append"]
  end
```

For detailed information on available skills, supported targets, and workflows, see [CLI Agent Skills](#6.2).

Sources: [cli/src/opensandbox_cli/commands/skills.py:15-180](), [cli/src/opensandbox_cli/skill_registry.py:1-42]()

---

## Development Setup

The `osb` CLI is a Python package configured via `pyproject.toml`, targeting Python 3.10+ and relying on `hatchling` as its build backend [cli/pyproject.toml:1-43](). It depends on `opensandbox`, `click`, `rich`, `pyyaml`, `tomlkit`, and `websockets` [cli/pyproject.toml:44-56]().

### Installation & Testing

To install the CLI package globally or in a tool environment:

```bash
pip install opensandbox-cli
```

or via `uv`:

```bash
uv tool install opensandbox-cli
```

For local development, install dependencies and execute the test suite using `pytest`:

```bash
uv sync --frozen
uv run pytest
```

The CLI unit test suite (`cli/tests/test_commands.py`) patches `ClientContext` and `resolve_config()` to intercept SDK calls with `MagicMock`, enabling full validation of command parsing, options, and output formatting without requiring a live server [cli/tests/test_commands.py:15-94]().

Sources: [cli/README.md:16-45](), [cli/pyproject.toml:1-56](), [cli/tests/test_commands.py:15-94]()

---

