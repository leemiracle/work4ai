<!-- source: DeepWiki mcp.deepwiki.com · repo github/spec-kit · page 6 AI Agent Integration · fetched 2026-11-19 -->

# AI Agent Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/ISSUE_TEMPLATE/agent_request.yml](.github/ISSUE_TEMPLATE/agent_request.yml)
- [.github/ISSUE_TEMPLATE/bug_report.yml](.github/ISSUE_TEMPLATE/bug_report.yml)
- [.github/ISSUE_TEMPLATE/feature_request.yml](.github/ISSUE_TEMPLATE/feature_request.yml)
- [AGENTS.md](AGENTS.md)
- [CHANGELOG.md](CHANGELOG.md)
- [README.md](README.md)
- [docs/reference/integrations.md](docs/reference/integrations.md)
- [extensions/agent-context/agent-context-defaults.json](extensions/agent-context/agent-context-defaults.json)
- [integrations/catalog.json](integrations/catalog.json)
- [pyproject.toml](pyproject.toml)
- [src/specify_cli/__init__.py](src/specify_cli/__init__.py)
- [src/specify_cli/integrations/__init__.py](src/specify_cli/integrations/__init__.py)
- [tests/integrations/test_registry.py](tests/integrations/test_registry.py)
- [tests/test_agent_config_consistency.py](tests/test_agent_config_consistency.py)

</details>



Spec Kit integrates with 30+ different AI coding assistants by managing agent-specific directory structures, command file formats, and synchronization scripts. This integration is driven by a centralized registry and a modular class hierarchy that defines how the `specify` CLI should initialize projects for each supported assistant.

---

## Integration Registry and Supported Agents

The system uses a dynamic `INTEGRATION_REGISTRY` managed in the `src/specify_cli/integrations/` package. Every supported agent (e.g., Claude, Copilot, Gemini, Hermes, Zed, Shai, Command Code) is implemented as a self-contained subpackage that registers an instance of `IntegrationBase`.

**Diagram: Integration Registration Architecture**

```mermaid
graph TD
    subgraph "Registry_Core [src/specify_cli/integrations/__init__.py]"
        REG["INTEGRATION_REGISTRY"]
        REG_FUNC["_register(integration)"]
    end

    subgraph "Built_in_Integrations [src/specify_cli/integrations/]"
        CL["ClaudeIntegration"]
        CO["CopilotIntegration"]
        GE["GeminiIntegration"]
        ZE["ZedIntegration"]
        HE["HermesIntegration"]
        SH["ShaiIntegration"]
        CC["CommandCodeIntegration"]
    end

    CL -- "Registers" --> REG_FUNC
    CO -- "Registers" --> REG_FUNC
    GE -- "Registers" --> REG_FUNC
    ZE -- "Registers" --> REG_FUNC
    HE -- "Registers" --> REG_FUNC
    SH -- "Registers" --> REG_FUNC
    CC -- "Registers" --> REG_FUNC
    REG_FUNC -- "Populates" --> REG
```

The registry maps a unique integration key (matching the CLI tool name) to its implementation instance [src/specify_cli/integrations/__init__.py:16-29](). This registry is populated by `_register_builtins()` which imports and initializes standard integrations, including `Command Code` added in v0.16.2 [src/specify_cli/integrations/__init__.py:59](), `Hermes Agent` added in v0.8.17 [src/specify_cli/integrations/__init__.py:70](), `Zed` [src/specify_cli/integrations/__init__.py:87](), and `Shai` [src/specify_cli/integrations/__init__.py:82]().

For details on the registry structure and the distinction between CLI, IDE, and Skills-based agents, see [Integration Registry and Supported Agents](#6.1).

Sources: [src/specify_cli/integrations/__init__.py:1-130](), [docs/reference/integrations.md:7-40](), [AGENTS.md:27-49]()

---

## Agent Directory Structures

Spec Kit supports a diverse set of directory conventions required by different agents. When `specify init --integration <agent>` is run, the CLI creates the appropriate hierarchy based on the integration's `config`.

**Diagram: Mapping Project Space to Agent Command Space**

```mermaid
graph TD
    subgraph "Project_Root"
        DOT_SPEC[".specify/"]
        DOT_SPEC --> SCRIPTS["scripts/update-agent-context.sh"]
        DOT_SPEC --> TEMPLATES["templates/commands/"]
    end

    subgraph "Agent_Spaces"
        CLAUDE[".claude/skills/"]
        WINDSURF[".windsurf/rules/"]
        KIMI[".kimi-code/skills/"]
        ZED[".zed/rules/"]
        COPILOT[".github/agents/"]
        HERMES["~/.hermes/skills/"]
        CC[".commandcode/skills/"]
    end

    SCRIPTS -- "Updates Context" --> CLAUDE_MD["CLAUDE.md"]
    SCRIPTS -- "Updates Context" --> GEMINI_MD["GEMINI.md"]
    
    TEMPLATES -- "Scaffolds Logic" --> CLAUDE
    TEMPLATES -- "Scaffolds Logic" --> WINDSURF
    TEMPLATES -- "Scaffolds Logic" --> KIMI
    TEMPLATES -- "Scaffolds Logic" --> ZED
    TEMPLATES -- "Scaffolds Logic" --> COPILOT
    TEMPLATES -- "Scaffolds Logic" --> HERMES
    TEMPLATES -- "Scaffolds Logic" --> CC
```

The `IntegrationBase` and its subclasses define where commands are stored via the `config["folder"]` and `registrar_config["dir"]` attributes [AGENTS.md:103-116](). While most agents use project-local directories, `HermesIntegration` installs skills globally into `~/.hermes/skills/` [docs/reference/integrations.md:27](). `Command Code` installs into `.commandcode/skills/` [docs/reference/integrations.md:17]().

For a full list of directory mappings and format types (Markdown, TOML, YAML, Skills), see [Agent Directory Structures](#6.2).

Sources: [AGENTS.md:77-150](), [docs/reference/integrations.md:7-40](), [tests/integrations/test_registry.py:77-85]()

---

## Agent Context Management

Spec Kit uses specialized scripts to keep the AI agent informed about the project state. The `update-agent-context` scripts parse project metadata and update agent-specific "memory" files like `CLAUDE.md` or `GEMINI.md`.

Project metadata is synchronized by these scripts to ensure the agent understands the active feature branch and technology stack. The toolkit provides a bundled `agent-context` extension to manage these files [AGENTS.md:23](). Context updates often include managed sections bounded by `SPECKIT START` and `SPECKIT END` markers to allow Spec Kit to safely update files without overwriting user notes.

For details on the synchronization logic and the managed context markers, see [Agent Context Management](#6.3).

Sources: [AGENTS.md:23-25](), [pyproject.toml:45](), [docs/reference/integrations.md:32]()

---

## Runtime Events System

Introduced in v0.14, the runtime events layer allows integrations to handle lifecycle hooks natively. The system maps canonical Spec Kit events (e.g., `session_start`, `pre_tool_use`, `post_tool_use`, `session_end`, `user_prompt_submit`, `stop`) to agent-specific native events.

Integrations register these hooks to trigger specific behaviors, such as cleaning up temporary files or updating context immediately after a tool execution. The `events.py` dispatcher handles the routing of these signals to the registered integration handlers.

For details on `CANONICAL_EVENTS` and the `events.py` dispatcher, see [Runtime Events System](#6.4).

Sources: [CHANGELOG.md:68](), [README.md:71-77]()

---

## Integration Lifecycle and Formats

Spec Kit uses a class-based approach to handle different command formats. The system supports four primary integration strategies:

*   **MarkdownIntegration**: Standard format using Markdown files for agents like `kilocode` or `auggie` [AGENTS.md:81]().
*   **TomlIntegration**: Used by agents like `gemini` and `tabnine` to store commands in TOML format [AGENTS.md:82]().
*   **YamlIntegration**: Used for agents like `goose` that consume YAML recipe files [AGENTS.md:83]().
*   **SkillsIntegration**: Used for agents where commands are installed as `SKILL.md` files within unique subdirectories, such as `Claude`, `Codex`, `Kimi`, or `Command Code` [AGENTS.md:84]().

The `IntegrationManifest` class records every file an integration installs, ensuring that `specify integration uninstall` is reliable and does not clobber user-modified files [AGENTS.md:51-68]().

For details, see [Integration Registry and Supported Agents](#6.1).

Sources: [AGENTS.md:51-85](), [src/specify_cli/integrations/__init__.py:1-130](), [docs/reference/integrations.md:7-40]()

---

## Adding a New Agent

The integration system is designed for extensibility. Adding a new agent involves creating a subpackage that inherits from the appropriate base class and updating the registration logic.

1.  **Choose a Base Class**: Select `MarkdownIntegration`, `TomlIntegration`, `YamlIntegration`, or `SkillsIntegration` [AGENTS.md:77-86]().
2.  **Subpackage Creation**: Create `src/specify_cli/integrations/<package_dir>/__init__.py`. Use Python-safe identifiers for the directory name [AGENTS.md:89-92]().
3.  **Define Configuration**: Set `key`, `config`, and `registrar_config` class attributes [AGENTS.md:101-117]().
4.  **Registration**: Import the new class and call `_register()` in `src/specify_cli/integrations/__init__.py` [src/specify_cli/integrations/__init__.py:19-29]().

For a step-by-step guide, see [Adding a New Agent](#6.5).

Sources: [AGENTS.md:13-25](), [AGENTS.md:75-150](), [src/specify_cli/integrations/__init__.py:37-128]()

---

