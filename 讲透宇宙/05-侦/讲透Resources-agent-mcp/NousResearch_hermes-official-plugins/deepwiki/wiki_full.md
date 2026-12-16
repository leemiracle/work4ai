# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/CODEOWNERS](.github/CODEOWNERS)
- [.github/ISSUE_TEMPLATE/bug.yml](.github/ISSUE_TEMPLATE/bug.yml)
- [.github/ISSUE_TEMPLATE/config.yml](.github/ISSUE_TEMPLATE/config.yml)
- [.gitignore](.gitignore)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [LICENSE](LICENSE)
- [README.md](README.md)
- [assets/camofox.jpg](assets/camofox.jpg)
- [assets/claude-subscription-directsdk.jpg](assets/claude-subscription-directsdk.jpg)
- [assets/homeassistant.jpg](assets/homeassistant.jpg)
- [assets/spotify.jpg](assets/spotify.jpg)

</details>



## Purpose and Scope

`hermes-official-plugins` is the official monorepo housing first-party plugins for [Hermes Agent](https://github.com/NousResearch/hermes-agent), maintained directly by Nous Research [README.md:5-10](). It separates specialized capabilities—such as smart home integrations, media controls, sandboxing backends, 3D modeling interfaces, and custom model providers—from the lean Hermes core [README.md:30-32](). Each plugin occupies its own self-contained directory with dedicated tests, configurations, and manifests [CONTRIBUTING.md:3]().

This is a parent page providing a high-level architectural view of the monorepo, its organizational categories, and its publishing model. For granular technical specifications, consult the child pages:
- For file layouts, manifests, and runtime context settings, see [Plugin Anatomy and Conventions](#1.1).
- For contributor workflows, testing environments, and catalog release pins, see [Development, Testing and Release](#1.2).

Sources: [README.md:5-10](), [README.md:30-32](), [CONTRIBUTING.md:3]()

---

## Monorepo Architecture and Catalog Pinning

The repository enforces strict isolation between plugins: cross-directory imports are prohibited, and each plugin maintains its own `pyproject.toml`, test suite, and documentation [CONTRIBUTING.md:16](). Rather than bundling all integrations into a monolithic installation, Hermes distributes plugins dynamically via the reviewed [Hermes plugin catalog](https://hermes-agent.nousresearch.com/docs/plugins) [README.md:40-42](). 

Installation and updates do not track floating branches; instead, they lock onto explicitly reviewed commit hashes stored in the central catalog [CONTRIBUTING.md:18-20]().

```mermaid
graph TD
    A["HermesPluginCatalog"] -->|"references commit sha"| B["plugin-catalog/<name>.yaml"]
    B -->|"maps subdirectory"| C["hermes-official-plugins Monorepo"]
    C -->|"contains module"| D["spotify/plugin.yaml"]
    C -->|"contains module"| E["homeassistant/plugin.yaml"]
    D -->|"exposes entrypoint"| F["spotify/__init__.py:register(ctx)"]
    E -->|"exposes entrypoint"| G["homeassistant/__init__.py:register(ctx)"]
```
*Figure 1: Monorepo directory layout mapped to the central plugin catalog pinning mechanism.*

Sources: [README.md:40-42](), [CONTRIBUTING.md:16-20]()

---

## Plugin Categories

The repository organizes official plugins into distinct functional domains, allowing users to extend Hermes selectively based on their runtime requirements [README.md:30-34]().

### 1. Model Providers
Plugins that adapt specialized client runtimes into Hermes-compatible model providers [README.md:80-86](). The primary example is `claude-subscription-directsdk`, which routes Hermes agent loops through the authenticated local `claude` CLI without requiring per-token billing [README.md:82-85]().

### 2. Creative and 3D Graphics
Integrations connecting Hermes to real-time graphics pipelines and 3D generation tools [README.md:97-100](). This category includes the `blender` lab MCP server, `meshy` 3D automation workflows, and `touchdesigner` media control scripts.

### 3. Sandboxing and Execution Backends
Terminal isolation layers that determine where and how Hermes executes shell instructions, leveraging secure providers like Bubblewrap (`bwrap`) and Singularity/Apptainer for shared or high-performance computing environments.

### 4. Tool and Automation Plugins
Productivity and automation modules that equip the agent with domain-specific tools [README.md:68-76](). Examples include the `homeassistant` event-bus gateway and device tools [README.md:68-69](), `spotify` playback and queue controls [README.md:75-76](), and `camofox` headless browser automation.

### 5. Gateway, Interop and Desktop Plugins
Extensions that broaden Hermes' messaging surfaces, support multi-agent synchronization, or inject custom UI components into Hermes Desktop, such as the X Chat Gateway and the Memory Wiki dashboard tab.

### 6. Observability
Tracing and analytics integrations such as the `langfuse` plugin, which hooks directly into the agent execution loop to capture spans, reasoning-token accounting, and cost metrics [CONTRIBUTING.md:20]().

Sources: [README.md:30-34](), [README.md:68-86](), [README.md:97-100](), [CONTRIBUTING.md:20]()

---

## Development and Runtime Integration Flow

Developing or modifying an official plugin requires running its local test suite against a side-by-side checkout of the Hermes core repository using explicit environment overrides [CONTRIBUTING.md:7-12]().

```mermaid
graph LR
    A["DeveloperWorkspace"] -->|"sets env variables"| B["HERMES_AGENT_REPO / PYTHONPATH"]
    B -->|"invokes test runner"| C["pytest -q"]
    C -->|"executes unit tests"| D["spotify/tests/test_spotify.py"]
    A -->|"runs validator"| E["hermes plugins validate ./spotify"]
    E -->|"parses schema"| F["spotify/plugin.yaml"]
    A -->|"opens PR"| G["GitHub Actions CI Matrix"]
```
*Figure 2: Contributor workflow bridging local testing configurations and CI manifest validations.*

For details on authoring manifests, registering execution hooks via `register(ctx)`, and managing settings under `plugins.entries.<name>.settings`, see [Plugin Anatomy and Conventions](#1.1). For information regarding test execution matrices and the catalog release cycle, see [Development, Testing and Release](#1.2).

Sources: [CONTRIBUTING.md:7-15]()

---

# Page: Plugin Anatomy and Conventions

# Plugin Anatomy and Conventions

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [agent-importers/__init__.py](agent-importers/__init__.py)
- [agent-importers/plugin.yaml](agent-importers/plugin.yaml)
- [agent-importers/pyproject.toml](agent-importers/pyproject.toml)
- [agent-importers/tests/conftest.py](agent-importers/tests/conftest.py)
- [agent-importers/tests/test_registration.py](agent-importers/tests/test_registration.py)
- [assets/langfuse.jpg](assets/langfuse.jpg)
- [camofox/README.md](camofox/README.md)
- [camofox/__init__.py](camofox/__init__.py)
- [camofox/camofox_schemas.py](camofox/camofox_schemas.py)
- [camofox/plugin.yaml](camofox/plugin.yaml)
- [camofox/tests/test_plugin_registration.py](camofox/tests/test_plugin_registration.py)
- [langfuse/LICENSE](langfuse/LICENSE)
- [langfuse/plugin.yaml](langfuse/plugin.yaml)
- [langfuse/pyproject.toml](langfuse/pyproject.toml)
- [langfuse/pytest.ini](langfuse/pytest.ini)
- [langfuse/tests/conftest.py](langfuse/tests/conftest.py)
- [langfuse/tests/test_langfuse_max_depth.py](langfuse/tests/test_langfuse_max_depth.py)
- [meshy/README.md](meshy/README.md)
- [meshy/plugin.json](meshy/plugin.json)
- [meshy/skills/meshy-3d/SKILL.md](meshy/skills/meshy-3d/SKILL.md)

</details>



## Purpose and Scope
This document specifies the structural anatomy, lifecycle conventions, configuration schemas, and registration mechanics for first-party plugins within the `hermes-official-plugins` monorepo. Every plugin is an independent package adhering to the [Agent Plugins v1](https://agent-plugins.org) specification [meshy/README.md:12-12] and integrates with the Hermes core runtime via explicit manifest definitions and a standardized Python entrypoint function (`register(ctx)`).

---

## 1. Plugin Directory Layout and Manifests
A Hermes official plugin resides in its own isolated directory under the monorepo root (e.g., `meshy/`, `camofox/`, `langfuse/`, `agent-importers/`). Every plugin package requires a manifest file named either `plugin.json` or `plugin.yaml` at its root. 

The manifest defines core metadata, compatible Hermes version constraints, environment requirements, provided tools, and configuration schemas.

```mermaid
graph TD
    Root["Plugin Directory (e.g. meshy/)"] --> Manifest["plugin.json / plugin.yaml"]
    Root --> Entry["__init__.py register(ctx)"]
    Root --> MCP["mcp.json"]
    Root --> Skills["skills/<skill-name>/SKILL.md"]
    Root --> UI["desktop/ and dashboard/"]
    Root --> Py["pyproject.toml & pytest.ini"]
    Root --> Assets["assets/card.jpg"]

    subclass Manifest ManifestSpace
    subclass Entry CodeSpace
    subclass Skills SkillSpace
    subclass UI UISpace
```
*Figure 1.1: Structural decomposition of a Hermes official plugin directory mapping physical files to runtime extension points.*

Sources: `meshy/plugin.json:1-150` [meshy/plugin.json:1-150](), `camofox/plugin.yaml:1-39` [camofox/plugin.yaml:1-38](), `langfuse/plugin.yaml:1-41` [langfuse/plugin.yaml:1-41]()

---

## 2. Entrypoint and Context Registration
The Python entrypoint for any plugin is the `__init__.py` file [camofox/__init__.py:33-88] [agent-importers/__init__.py:43-56], which must expose a `register(ctx)` function. The Hermes core plugin loader invokes `register(ctx)` passing a context object (`ctx`) that exposes explicit registration APIs [camofox/__init__.py:33-38].

The `ctx` object provides methods to register tools, hooks, auxiliary tasks, CLI commands, and workflow skills:
* `ctx.register_tool(...)`: Binds executable tool schemas to handler functions and optional pre-execution check functions (`check_fn`) [camofox/__init__.py:64-69].
* `ctx.register_hook(...)`: Subscribes callbacks to agent lifecycle hooks (e.g., `on_session_end`, `on_session_finalize`) [camofox/__init__.py:74-83].
* `ctx.register_cli_command(...)`: Adds custom subcommand parsers to the `hermes` CLI utility [camofox/__init__.py:84-87].
* `ctx.register_skill(...)`: Installs prompt-based workflow skill files (`SKILL.md`) into the active profile [agent-importers/__init__.py:51-54].
* `ctx.register_auxiliary_task(...)`: Registers background or helper tasks such as vision processing pipelines [camofox/__init__.py:47-50].

```mermaid
sequenceDiagram
    participant Loader as PluginManager
    participant Init as __init__.py:register(ctx)
    participant Core as HermesCore Context (ctx)

    Loader->>Init: "register(ctx)"
    Init->>Core: "ctx.register_tool(name, toolset, schema, handler, check_fn)"
    Init->>Core: "ctx.register_hook(name, callback)"
    Init->>Core: "ctx.register_cli_command(name, setup_fn, handler_fn)"
    Init->>Core: "ctx.register_skill(name, path)"
    Core-->>Loader: "Plugin Loaded and Active"
```
*Figure 1.2: Control flow during plugin initialization via `register(ctx)` interaction with the core `PluginManager` context.*

Sources: `camofox/__init__.py:33-88` [camofox/__init__.py:33-88](), `agent-importers/__init__.py:43-56` [agent-importers/__init__.py:43-56](), `agent-importers/tests/test_registration.py:14-24` [agent-importers/tests/test_registration.py:14-24]()

---

## 3. Component Folders and MCP Integration
Depending on its functional category, a plugin directory may contain specific subfolders:
* `mcp.json` or `extensions.com.nousresearch.hermes.servers`: Declares Model Context Protocol (MCP) servers spawned over `stdio` [meshy/README.md:14-17], specifying environment pass-through variables, execution timeouts, server trust levels (`trust: untrusted`), and tool cost metadata [meshy/plugin.json:27-86].
* `skills/`: Contains markdown-formatted workflow skills (e.g., `skills/meshy-3d/SKILL.md` [meshy/skills/meshy-3d/SKILL.md:1-10], `skills/openclaw-migration/SKILL.md` [agent-importers/__init__.py:20-20]). Because MCP servers do not pass prompt instructions directly to LLMs, skills supply procedural routing rules, credit/cost warnings, and scenario playbooks [meshy/README.md:18-22].
* `desktop/` and `dashboard/`: Houses frontend code (React, Three.js components) and FastAPI router extensions (`plugin_api.py`) for Hermes Desktop integrations and web dashboards [meshy/plugin.json:100-105].

Sources: `meshy/README.md:12-22` [meshy/README.md:12-22](), `meshy/plugin.json:24-86` [meshy/plugin.json:24-86](), `meshy/skills/meshy-3d/SKILL.md:1-10` [meshy/skills/meshy-3d/SKILL.md:1-10]()

---

## 4. Python Packaging and Testing Conventions
Plugins maintain code quality and test isolation through standard Python packaging fixtures located at their root:
* `pyproject.toml`: Defines build system dependencies, linting rules, and project metadata.
* `pytest.ini`: Configures test discovery and execution flags for running test suites against Hermes core integrations [camofox/tests/test_plugin_registration.py:1-140] [agent-importers/tests/test_registration.py:1-118].
* `assets/`: Stores graphical preview cards (e.g., `assets/meshy.jpg` [meshy/README.md:1-1], `assets/camofox.jpg` [camofox/README.md:1-1], `assets/langfuse.jpg`) rendered in the Hermes plugin catalog UI.

Sources: `camofox/tests/test_plugin_registration.py:1-140` [camofox/tests/test_plugin_registration.py:1-137](), `agent-importers/tests/test_registration.py:1-118` [agent-importers/tests/test_registration.py:1-117]()

---

## 5. Plugin Settings and Configuration Schemas
Plugin-specific settings are declared under `config_schema` in `plugin.json` or `plugin.yaml` [meshy/plugin.json:87-147] [langfuse/plugin.yaml:41-50]. At runtime, these settings are exposed through the user configuration hierarchy under `plugins.entries.<name>.settings`.

Configuration fields support types such as `str`, `bool`, `int`, `secret`, and enumerated `choices` [meshy/plugin.json:89-146]. Secrets are mapped to environment variables (e.g., `MESHY_API_KEY`) and stored within profile-scoped `.env` files (`~/.hermes/.env`) [meshy/README.md:30-37].

```mermaid
graph TD
    YAML["Config YAML ~/.hermes/config.yaml"] --> Entries["plugins.entries.<name>.settings"]
    Manifest["plugin.json / config_schema"] --> Validation["Hermes Schema Validator"]
    Entries --> Validation
    Validation --> Runtime["Plugin Execution Context"]
    Env[".env / Profile Secrets"] --> Runtime

    subclass YAML ConfigSpace
    subclass Manifest ManifestSpace
    subclass Runtime CodeSpace
```
*Figure 1.3: Data flow from user configuration settings and profile environment variables into the plugin runtime environment.*

Sources: `meshy/plugin.json:87-147` [meshy/plugin.json:87-147](), `langfuse/plugin.yaml:41-50` [langfuse/plugin.yaml:41-49](), `meshy/README.md:30-37` [meshy/README.md:30-37]()

---

# Page: Development, Testing and Release

# Development, Testing and Release

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/tests.yml](.github/workflows/tests.yml)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [assets/accent-picker.jpg](assets/accent-picker.jpg)
- [assets/blender.jpg](assets/blender.jpg)
- [assets/bubblewrap.jpg](assets/bubblewrap.jpg)
- [assets/claude-subscription-directsdk.jpg](assets/claude-subscription-directsdk.jpg)
- [assets/memory-wiki.jpg](assets/memory-wiki.jpg)
- [assets/snyk.jpg](assets/snyk.jpg)
- [assets/touchdesigner.jpg](assets/touchdesigner.jpg)
- [bubblewrap/LICENSE](bubblewrap/LICENSE)
- [bubblewrap/pytest.ini](bubblewrap/pytest.ini)
- [bubblewrap/tests/conftest.py](bubblewrap/tests/conftest.py)
- [camofox/tests/conftest.py](camofox/tests/conftest.py)
- [claude-subscription-directsdk/evals/ci.sh](claude-subscription-directsdk/evals/ci.sh)

</details>



## Purpose and Scope
This page details the standard contributor workflow for developing, testing, and releasing Hermes official plugins. It covers executing plugin test suites against the `hermes-agent` core using `HERMES_AGENT_REPO` and `PYTHONPATH` overrides [`CONTRIBUTING.md:7-12`](), manifest schema validation [`.github/workflows/tests.yml:68-70`](), test bootstrapping via `conftest.py` [ople/tests/conftest.py:1-42](), the multi-platform GitHub Actions CI matrix [`.github/workflows/tests.yml:31-40`](), and the catalog-pin release process [CONTRIBUTING.md:18-20]().

---

## Contributor Local Workflow

Developing a plugin requires cloning the plugin monorepo and the `hermes-agent` core side by side [CONTRIBUTING.md:7-7](). Because plugins import Hermes core modules (such as gateway, agent, and tools) dynamically, tests must be executed with a valid `hermes-agent` checkout configured on `PYTHONPATH` alongside `HERMES_AGENT_REPO` [CONTRIBUTING.md:8-12]().

```mermaid
graph TD
    A[""DeveloperWorkspace""] --> B[""CloneRepos""]
    B --> C[""hermes-official-plugins/""]
    B --> D[""hermes-agent/""]
    C --> E[""CdPluginDirectory""]
    E --> F[""RunTestSuit""]
    F --> G[""PYTHONPATH=../../hermes-agent HERMES_AGENT_REPO=../../hermes-agent python -m pytest -q""]

    classDef default stroke:#333,fill:#fff;
```
*Figure 1: Local test execution routing through environment variables pointing to core.*

**Sources:** `[CONTRIBUTING.md:7-12]()`

---

## Manifest Validation and Schema Compliance

Before a plugin can be registered or shipped, its manifest (`plugin.yaml` or `plugin.json`) must be validated against Hermes core expectations [`.github/workflows/tests.yml:24-28`]. Validation is executed via the Hermes CLI utility [`.github/workflows/tests.yml:68-70`]():

```bash
python -m hermes_cli.main plugins validate ./<plugin-name>
```

This step ensures that all declared metadata, entrypoints, tool bindings, and permission scopes conform to the active core schema.

**Sources:** `[.github/workflows/tests.yml:24-70](), [CONTRIBUTING.md:13-13]()`

---

## Test Bootstrap and Package Injection (`conftest.py`)

Hermes plugins are structured as self-contained directories. During test execution, `conftest.py` bootstraps the environment by dynamically importing the plugin directory as a package under a stable alias (e.g., `bubblewrap_plugin` or `camofox_plugin`) so relative imports within `__init__.py` resolve properly [bubblewrap/tests/conftest.py:1-42](), [camofox/tests/conftest.py:1-43]().

```mermaid
graph TD
    A[""conftest.py""] -->|"_load_plugin_package()"| B[""importlib.util.spec_from_file_location""]
    B --> C[""sys.modules[PACKAGE]""]
    C --> D[""exec_module()""]
    D --> E[""_isolated_hermes_home()""]
    E --> F[""monkeypatch.setenv(HERMES_HOME)""]

    classDef default stroke:#333,fill:#fff;
```
*Figure 2: Test bootstrap sequence mapping directory structure into `sys.modules`.*

Fixtures like `_isolated_hermes_home` point `HERMES_HOME` to a temporary directory per test to prevent pollution of the real user environment [bubblewrap/tests/conftest.py:46-55](). For terminal backends, fixtures register and unregister providers in `agent.terminal_env_registry` [bubblewrap/tests/conftest.py:57-76]().

**Sources:** `[bubblewrap/tests/conftest.py:1-76](), [camofox/tests/conftest.py:1-63]()`

---

## GitHub Actions CI Matrix

The repository utilizes a centralized GitHub Actions workflow [`.github/workflows/tests.yml:1-90`] that automatically discovers top-level plugin directories containing a `plugin.yaml` or `plugin.json` manifest [`.github/workflows/tests.yml:24-28`].

The CI pipeline evaluates plugins across multiple operating systems (`ubuntu-latest`, `macos-latest`, and `windows-latest`) [`.github/workflows/tests.yml:31-38`]. Dependencies are installed using `uv` [`.github/workflows/tests.yml:62-67`] while respecting core override dependencies extracted from `hermes-agent/pyproject.toml` [`.github/workflows/tests.yml:58-65`].

```mermaid
graph TD
    A[""discover""] -->|"jq json stream"| B[""pytest matrix""]
    B --> C[""ubuntu-latest""]
    B --> D[""macos-latest""]
    B --> E[""windows-latest""]
    C --> F[""InstallHermesAndDeps""]
    D --> F
    E --> F
    F --> G[""hermes_cli.main plugins validate""]
    G --> H[""pytest -q""]
    H --> I[""evals/ci.sh""]

    classDef default stroke:#333,fill:#fff;
```
*Section Sources: `[.github/workflows/tests.yml:16-89](), [claude-subscription-directsdk/evals/ci.sh:1-15]()`*

For plugins requiring specialized binaries (e.g., Claude Code), offline integration evals are executed via `evals/ci.sh` [claude-subscription-directsdk/evals/ci.sh:1-15]().

**Sources:** `[.github/workflows/tests.yml:16-89](), [claude-subscription-directsdk/evals/ci.sh:1-15]()`

---

## The Catalog-Pin Release Process

Merging pull requests to the `main` branch updates the repository source code but does not automatically distribute changes to end users [CONTRIBUTING.md:18-19](). Releasing a plugin update involves the following workflow:

1. Open a pull request on the [hermes-agent](https://github.com/NousResearch/hermes-agent) repository [CONTRIBUTING.md:19-20]().
2. Update the plugin's git commit hash (`sha:`) in `plugin-catalog/<name>.yaml` to point to the new commit [CONTRIBUTING.md:19-20]().
3. End-user installations receive updates upon running `hermes plugins update <name>` [CONTRIBUTING.md:20-21]().

> **Consent Warning:** If a pin introduces new tools, hooks, or dependency modifications, Hermes core will prompt users for explicit consent before activation [CONTRIBUTING.md:20-21](). Significant capability additions should be shipped as distinct catalog pins [CONTRIBUTING.md:20-21]().

**Sources:** `[CONTRIBUTING.md:18-21]()`

---

# Page: Model Provider Plugins

# Model Provider Plugins

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [claude-subscription-directsdk/CHANGELOG.md](claude-subscription-directsdk/CHANGELOG.md)
- [claude-subscription-directsdk/README.md](claude-subscription-directsdk/README.md)
- [claude-subscription-directsdk/admission.py](claude-subscription-directsdk/admission.py)
- [claude-subscription-directsdk/directsdk.py](claude-subscription-directsdk/directsdk.py)
- [claude-subscription-directsdk/tests/test_admission_breakpoint.py](claude-subscription-directsdk/tests/test_admission_breakpoint.py)
- [claude-subscription-directsdk/tests/test_admission_gzip.py](claude-subscription-directsdk/tests/test_admission_gzip.py)
- [claude-subscription-directsdk/tests/test_admission_proxy.py](claude-subscription-directsdk/tests/test_admission_proxy.py)
- [claude-subscription-directsdk/tests/test_admission_restoration.py](claude-subscription-directsdk/tests/test_admission_restoration.py)
- [claude-subscription-directsdk/tests/test_admission_stable_context.py](claude-subscription-directsdk/tests/test_admission_stable_context.py)
- [claude-subscription-directsdk/tests/test_admission_tool_streaming.py](claude-subscription-directsdk/tests/test_admission_tool_streaming.py)
- [claude-subscription-directsdk/tests/test_admission_turn_start.py](claude-subscription-directsdk/tests/test_admission_turn_start.py)
- [claude-subscription-directsdk/tests/test_admission_two_marks.py](claude-subscription-directsdk/tests/test_admission_two_marks.py)
- [claude-subscription-directsdk/tests/test_directsdk_fast_return.py](claude-subscription-directsdk/tests/test_directsdk_fast_return.py)
- [claude-subscription-directsdk/tests/test_directsdk_replay_ack.py](claude-subscription-directsdk/tests/test_directsdk_replay_ack.py)
- [claude-subscription-directsdk/tests/test_directsdk_structured_output.py](claude-subscription-directsdk/tests/test_directsdk_structured_output.py)
- [claude-subscription-directsdk/tests/test_directsdk_workspace.py](claude-subscription-directsdk/tests/test_directsdk_workspace.py)

</details>



This page provides an architectural overview of plugins that supply models and routing logic to Hermes Agent, anchored by the `claude-subscription-directsdk` integration. Model provider plugins bridge external inference runtimes, subscription clients, and custom routing policies into the core agent execution loop.

For deep technical specifications, refer to the child pages:
- [Claude Subscription DirectSDK: Transport](#2.1)
- [Advanced Delegation](#2.2)

---

## 2.1 Claude Subscription DirectSDK

The `claude-subscription-directsdk` plugin (`claude-subscription-directsdk-experimental`) drives the official Claude Code CLI executable as a request-scoped model provider using Hermes' native stream-json protocol [claude-subscription-directsdk/README.md:7-13](). It manages process execution pools, handles prompt caching via stable shared workdirs, and runs a request-scoped loopback HTTP admission relay to intercept and secure API calls [claude-subscription-directsdk/directsdk.py:1-38](), [claude-subscription-directsdk/admission.py:1-21]().

The transport layer defines specific exception types to map missing binaries, authentication states, and upstream errors into Hermes' retry and fallback ladders:

```python
class ClaudeCodeMissing(RuntimeError):
    status_code = 503

class ClaudeCodeLoggedOut(RuntimeError):
    status_code = 401

class ClaudeAPIError(RuntimeError):
    def __init__(self, message, status_code=None):
        ...
```
*[claude-subscription-directsdk/directsdk.py:40-56]()

For complete details on the transport architecture, spawning mechanics, stream-json protocol parsing, admission relay, cache breakpoint pinning, model catalog mappings, and test harnesses, see [Claude Subscription DirectSDK: Transport](#2.1).

```mermaid
graph TD
    subgraph NaturalLanguageSpace["Natural Language Space"]
        A["Hermes Agent Loop"] --> B["Model Request Selection"]
        B --> C["Claude Subscription Provider"]
    end

    subgraph CodeEntitySpace["Code Entity Space"]
        C --> D["Client directsdk.py:Client"]
        D --> E["Request directsdk.py:Request"]
        E --> F["Admission Relay admission.py:Admission"]
        F --> G["Model Catalog model_catalog.py"]
    end

    style NaturalLanguageSpace fill:none,stroke:#333,stroke-width:2px
    style CodeEntitySpace fill:none,stroke:#333,stroke-width:2px
```
*Sources: [claude-subscription-directsdk/directsdk.py:1-68](), [claude-subscription-directsdk/admission.py:1-30]()*

---

## 2.2 Advanced Delegation

Advanced delegation mechanisms allow Hermes to intelligently route tasks across multiple model providers and internal profile targets using `delegate_task`. The routing layer coordinates model mappings, profile-specific configurations, and persistent state stores to manage sub-agent dispatch and specialized execution paths.

```mermaid
graph TD
    subgraph NaturalLanguageSpace["Natural Language Space"]
        H["Task Delegation Request"] --> I["Profile Routing Selector"]
        I --> J["Model Mapping Resolution"]
    end

    subgraph CodeEntitySpace["Code Entity Space"]
        J --> K["Store Store.py"]
        K --> L["Model Map model_map.py"]
        L --> M["Profile Routes profile_routes.py"]
    end

    style NaturalLanguageSpace fill:none,stroke:#333,stroke-width:2px
    style CodeEntitySpace fill:none,stroke:#333,stroke-width:2px
```
*Sources: [README.md:40-42]() (Scoping definitions)*

For details on configuration stores, model maps, profile route definitions, and command-line interfaces, see [Advanced Delegation](#2.2).

---

# Page: Claude Subscription DirectSDK: Transport

# Claude Subscription DirectSDK: Transport

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [claude-subscription-directsdk/CHANGELOG.md](claude-subscription-directsdk/CHANGELOG.md)
- [claude-subscription-directsdk/directsdk.py](claude-subscription-directsdk/directsdk.py)
- [claude-subscription-directsdk/tests/fixtures/lifecycle_cli.py](claude-subscription-directsdk/tests/fixtures/lifecycle_cli.py)
- [claude-subscription-directsdk/tests/test_admission_tool_streaming.py](claude-subscription-directsdk/tests/test_admission_tool_streaming.py)
- [claude-subscription-directsdk/tests/test_admission_two_marks.py](claude-subscription-directsdk/tests/test_admission_two_marks.py)
- [claude-subscription-directsdk/tests/test_directsdk_fast_return.py](claude-subscription-directsdk/tests/test_directsdk_fast_return.py)
- [claude-subscription-directsdk/tests/test_directsdk_replay_ack.py](claude-subscription-directsdk/tests/test_directsdk_replay_ack.py)
- [claude-subscription-directsdk/tests/test_directsdk_session_id.py](claude-subscription-directsdk/tests/test_directsdk_session_id.py)
- [claude-subscription-directsdk/tests/test_directsdk_structured_output.py](claude-subscription-directsdk/tests/test_directsdk_structured_output.py)
- [claude-subscription-directsdk/tests/test_directsdk_workspace.py](claude-subscription-directsdk/tests/test_directsdk_workspace.py)
- [claude-subscription-directsdk/tests/test_lifecycle_regressions.py](claude-subscription-directsdk/tests/test_lifecycle_regressions.py)

</details>



## Purpose and Scope

The `claude-subscription-directsdk` plugin provides a high-performance, subscription-backed model transport for Hermes Agent by driving the official Claude Code CLI (`claude`). Instead of hitting public Anthropic API endpoints directly with API keys, it spawns the local CLI, streams inputs and outputs via the underlying `stream-json` protocol, and intercepts outbound traffic through a local loopback relay (`admission.py`). 

This parent page outlines the core `directsdk.py` architecture—including subprocess management, session handling, error types, and the fast-return execution path. For deep technical details, refer to the child pages:
- Admission Loopback Relay: See [Admission Loopback Relay](#2.1.1) (`admission.py`).
- Model Catalog and Reasoning Policy: See [Model Catalog and Reasoning Policy](#2.1.2) (`model_catalog.py`).
- Setup, Discovery, and Evals: See [Setup, Discovery and Evals](#2.1.3) (`directsdk_setup.py` and evaluation suites).

Sources: `claude-subscription-directsdk/directsdk.py:1-38`, `claude-subscription-directsdk/CHANGELOG.md:1-26`

---

## Core Architecture and Transport Flow

The transport bridges standard Hermes chat request structures into JSON message streams consumed by the Claude CLI subprocess. 

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        A["HermesAgentLoop"] --> B["ChatCompletionRequest"]
    end
    subgraph "CodeEntitySpace"
        B --> C["directsdk.Client.create()"]
        C --> D["directsdk.Request.spawn()"]
        D --> E["ClaudeCLIProcess"]
        E --> F["AdmissionLoopbackRelay"]
        F --> G["AnthropicAPI"]
    end
    style A fill:none,stroke:#000,stroke-width:2px
    style C fill:none,stroke:#000,stroke-width:2px
    style D fill:none,stroke:#000,stroke-width:2px
    style E fill:none,stroke:#000,stroke-width:2px
    style F fill:none,stroke:#000,stroke-width:2px
```
*Figure 1: Bridge from agent loop request handling to subprocess execution via `directsdk.py`.*

Sources: `claude-subscription-directsdk/directsdk.py:1-166`

---

## Client, Spawning, and Session Management

The `Client` class orchestrates subprocess lifecycles, injecting environment configurations, traffic policies, and working directories (`claude-subscription-directsdk/directsdk.py`).

- **Shared Workspaces**: To protect server-side prompt caching across turns, requests from the same user reuse a persistent workspace directory (`claude-directsdk-cwd-<uid>`) rather than generating random temporary folders per request (`claude-subscription-directsdk/tests/test_directsdk_workspace.py:1-10`).
- **Session Identification**: `conversation_session_id()` derives a stable native session UUID from the system prompt and initial conversation frames (`claude-subscription-directsdk/directsdk.py:131-137`). This ensures that multi-turn tool loops maintain a consistent scratchpad state without invalidating prompt caches.

Sources: `claude-subscription-directsdk/directsdk.py:131-137`, `claude-subscription-directsdk/tests/test_directsdk_workspace.py:1-10`, `claude-subscription-directsdk/tests/test_directsdk_session_id.py:1-12`

---

## Error Types and Fast-Return Path

The transport defines explicit exception classes mapped to standard HTTP status codes, enabling Hermes to handle retries or fallbacks gracefully:

| Exception Class | Status Code | Role / Meaning |
| :--- | :--- | :--- |
| `ClaudeCodeMissing` | `503` | The underlying `claude` CLI binary is missing or absent from `PATH` (`claude-subscription-directsdk/directsdk.py:40-43`). |
| `ClaudeCodeLoggedOut` | `401` | The CLI lacks valid login credentials or configuration (`claude-subscription-directsdk/directsdk.py:45-48`). |
| `ClaudeAPIError` | Dynamic | Upstream or native-answered failures with explicit error context (`claude-subscription-directsdk/directsdk.py:50-56`). |

- **Fast-Return Path**: Completed per-call answers are returned immediately upon receiving native's `result` event, while process cleanup and shutdown drain asynchronously in the background (`claude-subscription-directsdk/CHANGELOG.md:20`).

Sources: `claude-subscription-directsdk/directsdk.py:40-66`, `claude-subscription-directsdk/CHANGELOG.md:1-26`

---

## Sub-Topic Overview and Child Page Links

### Admission Loopback Relay
The admission relay (`admission.py`) intercepts outbound HTTP traffic from the Claude CLI to `api.anthropic.com`. It manages cache breakpoint pinning, stable request contexts, gzip negotiation, and tool-result restoration.
* For details, see [Admission Loopback Relay](#2.1.1).

### Model Catalog and Reasoning Policy
`model_catalog.py` maintains model aliases, context window boundaries, and thinking strategies (including mandatory thinking families and adaptive reasoning controls).
* For details, see [Model Catalog and Reasoning Policy](#2.1.2).

### Setup, Discovery and Evals
`directsdk_setup.py` handles CLI discovery, login detection, telemetry setup, config directories, and vision support. It works alongside the evaluation harness and inert MCP shim.
* For details, see [Setup, Discovery and Evals](#2.1.3).

---

# Page: Admission Loopback Relay

# Admission Loopback Relay

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [claude-subscription-directsdk/AGENTS.md](claude-subscription-directsdk/AGENTS.md)
- [claude-subscription-directsdk/README.md](claude-subscription-directsdk/README.md)
- [claude-subscription-directsdk/admission.py](claude-subscription-directsdk/admission.py)
- [claude-subscription-directsdk/evals/directsdk_admission.py](claude-subscription-directsdk/evals/directsdk_admission.py)
- [claude-subscription-directsdk/plugin.yaml](claude-subscription-directsdk/plugin.yaml)
- [claude-subscription-directsdk/pyproject.toml](claude-subscription-directsdk/pyproject.toml)
- [claude-subscription-directsdk/tests/test_admission_breakpoint.py](claude-subscription-directsdk/tests/test_admission_breakpoint.py)
- [claude-subscription-directsdk/tests/test_admission_broken_pipe.py](claude-subscription-directsdk/tests/test_admission_broken_pipe.py)
- [claude-subscription-directsdk/tests/test_admission_first_turn.py](claude-subscription-directsdk/tests/test_admission_first_turn.py)
- [claude-subscription-directsdk/tests/test_admission_gzip.py](claude-subscription-directsdk/tests/test_admission_gzip.py)
- [claude-subscription-directsdk/tests/test_admission_proxy.py](claude-subscription-directsdk/tests/test_admission_proxy.py)
- [claude-subscription-directsdk/tests/test_admission_restoration.py](claude-subscription-directsdk/tests/test_admission_restoration.py)
- [claude-subscription-directsdk/tests/test_admission_stable_context.py](claude-subscription-directsdk/tests/test_admission_stable_context.py)
- [claude-subscription-directsdk/tests/test_admission_turn_start.py](claude-subscription-directsdk/tests/test_admission_turn_start.py)
- [claude-subscription-directsdk/tests/test_directsdk_admission.py](claude-subscription-directsdk/tests/test_directsdk_admission.py)
- [claude-subscription-directsdk/tests/test_directsdk_errors.py](claude-subscription-directsdk/tests/test_directsdk_errors.py)
- [claude-subscription-directsdk/tests/test_directsdk_replay.py](claude-subscription-directsdk/tests/test_directsdk_replay.py)

</details>



The **Admission Loopback Relay** (`admission.py`) is a request-scoped HTTP relay embedded within the `claude-subscription-directsdk` plugin. It intercepts outgoing HTTP POST calls generated by the unmodified Anthropic Claude Code CLI (`api.anthropic.com`), enforces single-turn execution bounds, manages ephemeral prompt caching breakpoints, restores clean tool results by stripping native system injections, and handles gzip negotiation alongside proxy tunneling [claude-subscription-directsdk/admission.py:1-20]().

---

## Architecture and Relay Lifecycle

When the Claude Code executable runs as a model client, it attempts to execute multi-turn loops or automatic retries. The relay constrains execution by intercepting requests at a local loopback address, forwarding the first valid request upstream, and rejecting subsequent generation attempts within the same session [claude-subscription-directsdk/README.md:41-43]().

```mermaid
title "Admission Relay Request Lifecycle"
graph TD
    subg1["Natural Language Space: CLI Interception"]
      CLIExec["Claude Code CLI Execution"] -->|HTTP POST /v1/messages| LoopbackRelay["Loopback Relay Server"]
    subg2["Code Entity Space: admission.py Request Handler"]
      LoopbackRelay -->|BaseHTTPRequestHandler| AdmissionHandler["admission.Admission"]
      AdmissionHandler -->|Check One-Shot State| GateCheck["admission._gzip_eligible"]
      GateCheck -->|Forward Request| UpstreamPeer["http.client.HTTPConnection"]
```

Sources: `[claude-subscription-directsdk/admission.py:1-50]`, `[claude-subscription-directsdk/evals/directsdk_admission.py:63-88]()`

---

## Cache Breakpoint Pinning and Lookback Mechanics

Anthropic's prompt caching relies on explicit `cache_control` ephemeral markers. The relay dynamically relocates or establishes cache breakpoints to ensure cache stability across turns without violating Anthropic's constraints: maximum 4 breakpoints and a 20-position lookback window [claude-subscription-directsdk/admission.py:22-26]().

Functions like `_breakpoints()` and `pin_message_breakpoint()` inspect message structures, count nested `cache_control` blocks, and ensure the breakpoint anchors correctly on content that subsequent requests replay byte-identically [claude-subscription-directsdk/admission.py:114-146]().

```mermaid
title "Breakpoint Pinning Engine"
graph TD
    subg3["Natural Language Space: Ephemeral Caching"]
      UserContent["User Turn / Tool Results"] -->|Cache Breakpoint Selection| EphemeralMarker["Ephemeral Marker Placement"]
    subg4["Code Entity Space: Breakpoint Logic"]
      EphemeralMarker -->|Scan Message Payload| PinBreakpoint["admission.pin_message_breakpoint"]
      PinBreakpoint -->|Count Breakpoints| BreakpointCount["admission._breakpoints"]
      BreakpointCount -->|Validate Constraints| LookbackLimit["LOOKBACK = 20 Constraint"]
```

Sources: `[claude-subscription-directsdk/admission.py:110-146]`, `[claude-subscription-directsdk/tests/test_admission_breakpoint.py:1-80]()`

---

## Tool-Result Restoration and Context Stability

Native executions frequently inject per-request telemetry, date strings, or user email reminders (`<system-reminder>`) directly into existing tool results or user prompt blocks [claude-subscription-directsdk/tests/test_admission_breakpoint.py:112-127](). If left unaltered, these dynamic injections invalidate downstream cache hits and break Hermes' message history replay [claude-subscription-directsdk/tests/test_admission_breakpoint.py:1-7]().

`restore_queried_turn()` strips these extraneous native annotations from tool results, matching message blocks back to Hermes' canonical invocation state [claude-subscription-directsdk/tests/test_admission_breakpoint.py:112-140]().

| Function / Component | Target File | Role & Behavior |
| :--- | :--- | :--- |
| `restore_queried_turn` | `admission.py` | Reconciles native tool outputs against Hermes tool states, removing injected system reminders. |
| `_frame_first` | `admission.py` | Rearranges opening user turns to match expected prefix ordering for cache re-use [#77](). |
| `QueriedTurnMismatch` | `admission.py` | Exception raised when native tool results diverge unrecoverably from host history. |

Sources: `[claude-subscription-directsdk/admission.py:100-146]`, `[claude-subscription-directsdk/tests/test_admission_breakpoint.py:112-143]()`

---

## Gzip Negotiation and Origin Error Fallback

To optimize payload transfer over `api.anthropic.com`, the relay negotiates gzip compression under strict eligibility checks (`_gzip_eligible`) [claude-subscription-directsdk/admission.py:43-49](). Payloads under 4,000 bytes, requests routed through proxies, or environments with custom CA bundle overrides bypass compression to prevent origin decryption mismatch errors [claude-subscription-directsdk/admission.py:43-49]().

When the upstream server rejects an encoded or malformed body, `_rejection_kind()` inspects HTTP status codes (`400`, `403`, `415`), Cloudflare ray IDs, and Go/JavaScript runtime parse exceptions (`_GO_BAD_JSON`, `_JS_TRIM`) to categorize errors accurately [claude-subscription-directsdk/admission.py:51-80]().

Sources: `[claude-subscription-directsdk/admission.py:35-81]`, `[claude-subscription-directsdk/tests/test_admission_gzip.py:1-122]()`

---

## Proxy Tunneling and Robust Socket Management

The relay maintains robust network links to prevent hanging threads and broken pipes during long-running generation streams:
- **Idle Watchdogs**: `UPSTREAM_IDLE_SECONDS` (180 seconds) tracks byte silence after headers arrive, triggering an `UpstreamIdle` exception if the socket stalls [claude-subscription-directsdk/admission.py:27-31]().
- **TCP Keepalive**: `keepalive()` configures socket options (`TCP_KEEPIDLE`, `TCP_KEEPALIVE`, `TCP_KEEPINTVL`, `TCP_KEEPCNT`) to fail dead paths in ~30 seconds [claude-subscription-directsdk/admission.py:87-98]().
- **WinSocket Teardown**: `_CANCEL_BY_CLOSE` handles Windows socket quirks where `shutdown()` does not wake threads blocked in `recv()`, forcing explicit socket closure [claude-subscription-directsdk/admission.py:104-108]().
- **Broken Pipe Suppression**: Ignores benign pre-flight disconnects from the CLI's warm-up probes (`/api/hello`) to prevent spurious tracebacks from flooding `stderr` [claude-subscription-directsdk/tests/test_admission_broken_pipe.py:1-11]().

Sources: `[claude-subscription-directsdk/admission.py:27-108]`, `[claude-subscription-directsdk/tests/test_admission_broken_pipe.py:1-62]()`

---

# Page: Model Catalog and Reasoning Policy

# Model Catalog and Reasoning Policy

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [claude-subscription-directsdk/model_catalog.py](claude-subscription-directsdk/model_catalog.py)
- [claude-subscription-directsdk/tests/test_directsdk.py](claude-subscription-directsdk/tests/test_directsdk.py)
- [claude-subscription-directsdk/tests/test_directsdk_headers.py](claude-subscription-directsdk/tests/test_directsdk_headers.py)
- [claude-subscription-directsdk/tests/test_directsdk_models.py](claude-subscription-directsdk/tests/test_directsdk_models.py)
- [claude-subscription-directsdk/tests/test_directsdk_reasoning_off.py](claude-subscription-directsdk/tests/test_directsdk_reasoning_off.py)
- [claude-subscription-directsdk/tests/test_directsdk_tool_names.py](claude-subscription-directsdk/tests/test_directsdk_tool_names.py)

</details>



The purpose and scope of `claude-subscription-directsdk/model_catalog.py` is to manage the translation between Hermes model aliases (such as `sonnet`, `haiku`, `opus`) and native Anthropic Claude CLI model identifiers. It defines context window boundaries, handles `[1m]` 1-million-token routing, enforces mandatory-thinking constraints for models that reject disabled thinking states, configures adaptive thinking parameters, and coordinates metadata and capabilities with Hermes core.

---

## 1. Model Catalog, Aliases, and Context Windows

The module maintains static definitions for supported model families, their mapping through short-name aliases, and their maximum supported context windows (`[claude-subscription-directsdk/model_catalog.py:2-31]()`).

### Context Windows and Aliases
The `CONTEXT_WINDOWS` dictionary maps canonical model identifiers to integer token counts, predominantly `1_000_000` or `200_000` `[claude-subscription-directsdk/model_catalog.py:2-11]()`. The `ALIASES` dictionary maps shorthand handles (`sonnet`, `haiku`, `opus`, `fable`) to their corresponding pinned canonical versions `[claude-subscription-directsdk/model_catalog.py:22-28]()`.

### Route Normalization (`_route_base`)
The function `_route_base(base)` resolves user-supplied or shorthand strings to catalogued identifiers `[claude-subscription-directsdk/model_catalog.py:34-50]()`. It normalizes dots to dashes, strips vendor prefixes like `claude-`, and validates against both `CONTEXT_WINDOWS` and `ALIASES`. If no match is found, it returns the string unchanged so that downstream CLI validation can handle unknown routes cleanly.

```python
def _route_base(base):
    if base in ALIASES or base in CONTEXT_WINDOWS:
        return base
    dotted = base.replace('.', '-')
    if dotted != base:
        return _route_base(dotted)
    without_vendor = base.removeprefix('claude-')
    if 'claude-' + without_vendor in CONTEXT_WINDOWS or 'claude-' + without_vendor in ALIASES:
        return 'claude-' + without_vendor
    return base
```
*(Reference: `claude-subscription-directsdk/model_catalog.py:34-50`)*

### Native Model Selection (`native_model`)
The function `native_model(model)` extracts the base model string by removing any `[1m]` suffix, resolves its base via `_route_base()`, matches it against canonical targets, and appends `[1m]` if the context window is 1,000,000 tokens `[claude-subscription-directsdk/model_catalog.py:53-67]()`. For Haiku 4.5 (200K window), requesting `[1m]` raises a `ValueError` `[claude-subscription-directsdk/model_catalog.py:63-65]()`.

```mermaid
title "Natural Language Route Translation"

graph TD
    A["UserRequest(model='sonnet-5.5')"] --> B["_route_base('sonnet-5.5')"]
    B --> C["ALIASES.get('sonnet-5-5') -> 'claude-sonnet-5-5'"]
    C --> D["native_model()"]
    D --> E{{"Window == 1_000_000?"}}
    E -->|Yes| F["Return 'claude-sonnet-5-5[1m]'"]
    E -->|No| G["Return canonical model"]
```
*Sources: `claude-subscription-directsdk/model_catalog.py:34-67`*, `[claude-subscription-directsdk/tests/test_directsdk_models.py:35-55]()`

---

## 2. Reasoning Policy and Thinking Configuration

Certain modern Claude models reject requests that explicitly set `thinking: {"type": "disabled"}` with an upstream `400` error code `[claude-subscription-directsdk/model_catalog.py:12-21]()`. `model_catalog.py` implements specialized policy checks to handle these families safely.

### Mandatory Thinking Families
The tuple `MANDATORY_THINKING` lists model prefixes (`claude-fable`, `claude-opus-5-5`, `claude-sonnet-5-5`, `claude-haiku-5-5`) where thinking cannot be disabled `[claude-subscription-directsdk/model_catalog.py:21]()`. 

- **`accepts_thinking_disable(model)`**: Evaluates whether a given model route permits a disabled thinking block `[claude-subscription-directsdk/model_catalog.py:70-73]()`. If the model belongs to a mandatory-thinking family, this returns `False`, causing the request builder to omit the disable parameter and instead apply `output_config.effort: low` `[claude-subscription-directsdk/tests/test_directsdk_reasoning_off.py:14-22]()`.
- **`supports_adaptive_thinking(model)`**: Determines if adaptive thinking is supported `[claude-subscription-directsdk/model_catalog.py:76-80]`. Models like `claude-haiku-4-5-20251001` belong to `NO_ADAPTIVE_THINKING` and reject adaptive mode `[claude-subscription-directsdk/model_catalog.py:29-31]()`.

```mermaid
title "Reasoning Policy Evaluation Flow"

graph TD
    A["Request(model, reasoning_config)"] --> B["accepts_thinking_disable(model)"]
    B --> C{{"Is model in MANDATORY_THINKING?"}}
    C -->|Yes| D["Omit disable / Set output_config.effort = low"]
    C -->|No| E["Apply thinking: {'type': 'disabled'}"]
    
    F["supports_adaptive_thinking(model)"] --> G{{"Model in NO_ADAPTIVE_THINKING?"}}
    G -->|Yes| H["Exclude adaptive thinking type"]
    G -->|No| I["Apply thinking: {'type': 'adaptive', 'display': 'summarized'}"]
```
*Sources: `claude-subscription-directsdk/model_catalog.py:70-80`*, `[claude-subscription-directsdk/tests/test_directsdk_reasoning_off.py:1-43]()`

---

## 3. Capabilities and Session Metadata Integration

To ensure Hermes core correctly recognizes capabilities, window lengths, and vision support, `model_catalog.py` exposes structured dictionaries derived from the catalog tables `[claude-subscription-directsdk/model_catalog.py:83-104]()`.

### Metadata and Session Identification
- **`MODEL_METADATA`**: Maps native model identifiers back to their canonical names and context window lengths `[claude-subscription-directsdk/model_catalog.py:83-86]()`.
- **`_session_ids(canonical)`**: Aggregates all valid string variants (canonical name, native model string, and all associated aliases) that a session might reference for a given route `[claude-subscription-directsdk/model_catalog.py:89-95]()`.
- **`MODEL_CAPABILITIES`**: Exports capability dicts declaring `supports_vision: True` and the appropriate `context_window` for every known session variant `[claude-subscription-directsdk/model_catalog.py:100-104]()`.

| Constant / Function | Target Scope | Return Type | Purpose |
| :--- | :--- | :--- | :--- |
| `CONTEXT_WINDOWS` | Catalog keys | `dict[str, int]` | Defines token limits per model route. |
| `ALIASES` | Shorthand mappings | `dict[str, str]` | Maps names like `sonnet` to pinned identifiers. |
| `native_model()` | Request payload | `str` | Prepares model strings and injects `[1m]` tags. |
| `MODEL_CAPABILITIES` | Hermes core sync | `dict[str, dict]` | Informs core of vision and context window limits. |

*Sources: `claude-subscription-directsdk/model_catalog.py:2-11`, `83-104`*

---

## 4. Tool and Schema Normalization

While `model_catalog.py` handles model-level routing and policy, tool and schema normalization guarantees that MCP tool definitions adhere to Anthropic CLI constraints (such as 64-character name limits and structured argument formatting) [claude-subscription-directsdk/tests/test_directsdk_tool_names.py:1-143](). Long tool names (>50 characters) are mapped deterministically using SHA-256 truncation to prevent collisions while preserving round-trip history state [claude-subscription-directsdk/tests/test_directsdk_tool_names.py:23-37]().

```mermaid
title "Tool Name Normalization and Manifest Mapping"

graph TD
    A["ToolDefinition(name='mcp__server__long_name_...')"] --> B["Check length > 50"]
    B -->|Exceeds| C["Generate 50-char alias + SHA-256 digest"]
    B -->|Valid| D["Preserve literal name"]
    C --> E["Build wire payload with `directsdk.PREFIX`"]
    D --> E
    E --> F["Maintain name mapping dict for history replay"]
```
*Sources: `claude-subscription-directsdk/tests/test_directsdk_tool_names.py:15-64`*

---

# Page: Setup, Discovery and Evals

# Setup, Discovery and Evals

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [claude-subscription-directsdk/.gitignore](claude-subscription-directsdk/.gitignore)
- [claude-subscription-directsdk/LICENSE](claude-subscription-directsdk/LICENSE)
- [claude-subscription-directsdk/__init__.py](claude-subscription-directsdk/__init__.py)
- [claude-subscription-directsdk/conftest.py](claude-subscription-directsdk/conftest.py)
- [claude-subscription-directsdk/directsdk_setup.py](claude-subscription-directsdk/directsdk_setup.py)
- [claude-subscription-directsdk/evals/directsdk_cache_wire.py](claude-subscription-directsdk/evals/directsdk_cache_wire.py)
- [claude-subscription-directsdk/inert_mcp.py](claude-subscription-directsdk/inert_mcp.py)
- [claude-subscription-directsdk/tests/test_admission_one_shot.py](claude-subscription-directsdk/tests/test_admission_one_shot.py)
- [claude-subscription-directsdk/tests/test_directsdk_account_usage.py](claude-subscription-directsdk/tests/test_directsdk_account_usage.py)
- [claude-subscription-directsdk/tests/test_directsdk_config_dir.py](claude-subscription-directsdk/tests/test_directsdk_config_dir.py)
- [claude-subscription-directsdk/tests/test_directsdk_discovery.py](claude-subscription-directsdk/tests/test_directsdk_discovery.py)
- [claude-subscription-directsdk/tests/test_directsdk_identity.py](claude-subscription-directsdk/tests/test_directsdk_identity.py)
- [claude-subscription-directsdk/tests/test_directsdk_setup.py](claude-subscription-directsdk/tests/test_directsdk_setup.py)
- [claude-subscription-directsdk/tests/test_directsdk_telemetry.py](claude-subscription-directsdk/tests/test_directsdk_telemetry.py)
- [claude-subscription-directsdk/tests/test_directsdk_vision.py](claude-subscription-directsdk/tests/test_directsdk_vision.py)
- [claude-subscription-directsdk/tests/test_host_streaming.py](claude-subscription-directsdk/tests/test_host_streaming.py)

</details>



## Purpose and Scope
This page documents the initialization, setup probes, CLI discovery, configuration directory handling, telemetry policies, vision routing declarations, and account usage calculations for the `claude-subscription-directsdk` plugin. It also covers the offline evaluation harnesses (`evals/`) and the inert Model Context Protocol (MCP) shim.

---

## 1. CLI Resolution and Setup-Time Probes
The setup layer relies on probing the local `claude` executable without initiating a live Messages inference request. Authentication status checks (`auth status`) inspect the local credential store, and the initialization handshake (`initialize`) enumerates available models [claude-subscription-directsdk/directsdk_setup.py:1-8].

### Binary Resolution Architecture
When determining the path to the `claude` executable, `_resolve` evaluates explicit user settings, the active environment's `PATH`, and well-known installation prefixes for GUI or service-launched environments (where standard shell profiles are omitted) [claude-subscription-directsdk/directsdk_setup.py:32-52].

```mermaid
graph TD
    Start["_resolve(command, env)"] --> CheckExplicit["Check explicit command or CLAUDE_SUBSCRIPTION_DIRECTSDK_COMMAND"]
    CheckExplicit --> FoundExplicit{Found & Executable?}
    FoundExplicit -- Yes --> ReturnPath["Return absolute command list"]
    FoundExplicit -- No --> CheckPath["Check shutil.which('claude') with env PATH"]
    CheckPath --> FoundPath{Found?}
    FoundPath -- Yes --> ReturnPath
    FoundPath -- No --> CheckDefault{Head == 'claude'?}
    CheckDefault -- No --> ReturnNone["Return None"]
    CheckDefault -- Yes --> ScanPrefixes["Scan _HOME_PREFIXES and _SYSTEM_PREFIXES via _install_prefixes(env)"]
    ScanPrefixes --> FoundPrefix{Found in Prefixes?}
    FoundPrefix -- Yes --> ReturnPath
    FoundPrefix -- No --> ReturnNone

    sub5["Sources: claude-subscription-directsdk/directsdk_setup.py:38-52"]
    style Start fill:#fff,stroke:#000,stroke-width:1px
```
Sources: [claude-subscription-directsdk/directsdk_setup.py:38-52]()

---

## 2. Profile Registration and Model Capabilities
The provider is registered via `ClaudeOAuthDirectSDKProfile`, which extends `ProviderProfile` to provide custom context length calculations, cost estimations using native list-price structures, and tool discovery [claude-subscription-directsdk/__init__.py:81-124].

```mermaid
graph TD
    Init["__init__.py register_provider"] --> Profile["ClaudeOAuthDirectSDKProfile"]
    Profile --> GetContext["get_model_context_length(model)"]
    Profile --> GetCost["get_usage_cost(model, usage)"]
    Profile --> CreateClient["create_client(**kwargs) -> Client"]
    Profile --> FetchModels["fetch_models() -> discover_models()"]
    Profile --> SetupStat["setup_status() -> directsdk_setup.setup_status()"]

    sub6["Sources: claude-subscription-directsdk/__init__.py:81-138"]
    style Init fill:#fff,stroke:#000,stroke-width:1px
```
Sources: [claude-subscription-directsdk/__init__.py:81-138]()

### Vision Declarations
Vision capabilities are declared on a per-model basis rather than provider-wide [claude-subscription-directsdk/tests/test_directsdk_vision.py:8-27]. This ensures that native route execution handles multi-modal inputs appropriately without prematurely routing arbitrary unpinned model screen captures.

Sources: [claude-subscription-directsdk/tests/test_directsdk_vision.py:8-27]()

---

## 3. Configuration Directories, Telemetry, and Traffic Policy
The plugin manages child process environments to enforce active profile configurations, suppress non-essential traffic if requested, and prevent unwanted self-updates or terminal title polling [claude-subscription-directsdk/directsdk_setup.py:54-125].

```mermaid
graph TD
    EnvIn["_child_env(env)"] --> ApplyConfig["apply_config_dir(child)"]
    ApplyConfig --> CheckConfigSetting["Read claude_config_dir setting or CLAUDE_SUBSCRIPTION_DIRECTSDK_CONFIG_DIR"]
    CheckConfigSetting --> SetNativeDir["Set CLAUDE_CONFIG_DIR in env"]
    SetNativeDir --> ApplyTraffic["apply_traffic_policy(child)"]
    ApplyTraffic --> AddAlwaysQuiet["Inject ALWAYS_QUIET flags (DISABLE_AUTOUPDATER, DISABLE_FEEDBACK_COMMAND, CLAUDE_CODE_DISABLE_TERMINAL_TITLE)"]
    AddAlwaysQuiet --> CheckTelemetry{"telemetry_enabled()?"}
    CheckTelemetry -- Yes --> ReturnEnv["Return modified env"]
    CheckTelemetry -- No --> AddQuietTraffic["Inject QUIET_TRAFFIC flags (DISABLE_TELEMETRY, etc.)"]
    AddQuietTraffic --> ReturnEnv

    sub7["Sources: claude-subscription-directsdk/directsdk_setup.py:99-125"]
    style EnvIn fill:#fff,stroke:#000,stroke-width:1px
```
Sources: [claude-subscription-directsdk/directsdk_setup.py:99-125]()

---

## 4. Account Usage and Plan Limits
Plan limits and rate usage are parsed from Claude Code's internal control responses (`get_usage`) via `usage_windows()` [claude-subscription-directsdk/__init__.py:51-78]. 

### Usage Parsing Logic
- Iterates through `limits` entries in the payload, mapping keys (such as `session` or `weekly_all`) to user-facing labels (`LIMIT_LABELS`) [claude-subscription-directsdk/__init__.py:29-66].
- Falls back to `LEGACY_WINDOWS` if top-level window structures are present [claude-subscription-directsdk/init.py:30-32, 68-73].
- Parses ISO 8601 timestamps into UTC-aware `datetime` objects via `_reset_at()` [claude-subscription-directsdk/__init__.py:41-48].
- Gracefully degrades on malformed structures without raising exceptions [claude-subscription-directsdk/__init__.py:52].

Sources: [claude-subscription-directsdk/__init__.py:29-78]()

---

## 5. Evals and Inert MCP Shim
The plugin maintains an offline evaluation harness and a minimal MCP shim to support testing without live Anthropic API keys or credentials.

- **Cache Wire Regressions**: The `evals/directsdk_cache_wire.py` script executes offline native cache-prefix regression tests using a synthetic loopback HTTP server [claude-subscription-directsdk/evals/directsdk_cache_wire.py:1-125]. It validates exact cached-prefix reuse across multi-turn tool loops without retaining raw traces or fixtures [claude-subscription-directsdk/evals/directsdk_cache_wire.py:5-9].
- **Inert MCP Shim**: Provides a fallback zero-operation server stub (`inert_mcp.py`) for environments requiring MCP protocol compliance without backing daemon execution.

Sources: [claude-subscription-directsdk/evals/directsdk_cache_wire.py:1-125]()

---

# Page: Advanced Delegation

# Advanced Delegation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [advanced-delegation/.gitignore](advanced-delegation/.gitignore)
- [advanced-delegation/LICENSE](advanced-delegation/LICENSE)
- [advanced-delegation/README.md](advanced-delegation/README.md)
- [advanced-delegation/__init__.py](advanced-delegation/__init__.py)
- [advanced-delegation/cli.py](advanced-delegation/cli.py)
- [advanced-delegation/model_map.py](advanced-delegation/model_map.py)
- [advanced-delegation/plugin.yaml](advanced-delegation/plugin.yaml)
- [advanced-delegation/profile_routes.py](advanced-delegation/profile_routes.py)
- [advanced-delegation/pytest.ini](advanced-delegation/pytest.ini)
- [advanced-delegation/slash.py](advanced-delegation/slash.py)
- [advanced-delegation/store.py](advanced-delegation/store.py)
- [advanced-delegation/tests/test_cli.py](advanced-delegation/tests/test_cli.py)
- [advanced-delegation/tests/test_profile_routes.py](advanced-delegation/tests/test_profile_routes.py)
- [advanced-delegation/tests/test_real_discovery_profile_routes.py](advanced-delegation/tests/test_real_discovery_profile_routes.py)
- [advanced-delegation/tests/test_register.py](advanced-delegation/tests/test_register.py)
- [advanced-delegation/tests/test_slash.py](advanced-delegation/tests/test_slash.py)
- [advanced-delegation/tests/test_slash_core.py](advanced-delegation/tests/test_slash_core.py)
- [advanced-delegation/tests/test_slash_host.py](advanced-delegation/tests/test_slash_host.py)
- [assets/advanced-delegation.jpg](assets/advanced-delegation.jpg)

</details>



## Purpose and Scope

The `advanced-delegation` plugin extends Hermes Agent's `delegate_task` tool by introducing two pluggable delegation backends alongside the built-in default provider: **Model routes** (`model_map`) and **Profile routes** (`profile_routes`). This wiki page details the architecture, configuration stores, backend providers, interactive CLI flows, runtime slash command surfaces, and end-to-end data flows.

Sources: [`advanced-delegation/README.md:1-26](), [`advanced-delegation/__init__.py:1-13]()

---

## 1. Plugin Anatomy and Registration

The plugin initializes through `register(ctx)` in `__init__.py`, which checks for core support of pluggable delegation providers (`agent.delegation_provider`). If the Hermes core version is older than `0.22.5`, registration is skipped with a warning. Otherwise, it registers two delegation provider instances, the `/delegation` slash command handler, and the `hermes delegation` CLI command.

### Registration and Entrypoints

```mermaid
graph TD
    A["register(ctx)"] --> B{"Check Module agent.delegation_provider"}
    B -- "Missing (<0.22.5)" --> C["Log Warning & Return"]
    B -- "Available" --> D["Register ModelMapDelegationProvider"]
    B -- "Available" --> E["Register ProfilesDelegationProvider"]
    D --> F["Register /delegation Command slash.py"]
    E --> F
    F --> G["Register hermes delegation CLI cli.py"]
```
*Figure 1: Delegation plugin registration flow bridging system calls to code entities.*

Sources: [`advanced-delegation/__init__.py:22-44](), [`advanced-delegation/plugin.yaml:1-18]()

---

## 2. Delegation Provider Backends

Hermes core maintains the complete subagent lifecycle (spawning, isolation, depth/concurrency limits, background runs, and result collation), while the plugin's delegation providers answer a single question: *which route or profile does this task take?*

### Model Routes (`model_map.py`)
Model routes map named choices (e.g., `fast`, `deep`, `local`) to specific provider, model, reasoning effort, and speed tier configurations. When an agent invokes `delegate_task`, the schema presents an `option` enum containing the configured route names and their descriptions.

### Profile Routes (`profile_routes.py`)
Profile routes allow subagents to execute as isolated Hermes profiles (`hermes -p <profile>`). Each task selects a target profile via the `profile` property in the task item, inheriting that profile's independent configuration, credentials, skills, and `SOUL.md`.

Sources: [`advanced-delegation/README.md:28-50](), [`advanced-delegation/__init__.py:1-13]()

---

## 3. Configuration and Storage Layer (`store.py`)

Configuration management for delegation modes and routes is handled via `store.py` (backed by Hermes's atomic configuration writer). It reads and writes to the profile's `config.yaml` under the `delegation` namespace, preserving unrelated settings and comments.

- **Modes**: Managed via `delegation.backend` (`default`, `model_map`, `profile_routes`).
- **Data Isolation**: Model route settings and profile route configurations are stored in separate sub-dictionaries (`delegation.backends.model_map` and `delegation.backends.profile_routes`), ensuring switching modes retains each mode's individual parameters.

Sources: [`advanced-delegation/README.md:14-17](), [`advanced-delegation/cli.py:1-13]()

---

## 4. Interactive Surfaces: CLI and Slash Command

The plugin exposes two primary user interaction surfaces:
1. **CLI (`cli.py`)**: Driven via `hermes delegation config`, utilizing core curses-based UI components (`_radio`, `prompt`) to interactively select modes and configure model route pickers or profile checklists.
2. **Slash Command (`slash.py`)**: Triggered via `/delegation` within an active chat session to inspect or switch modes, supporting the `--now` flag to dynamically rebuild session tool schemas.

### Delegation Command Dispatch

```mermaid
graph TD
    A["User Input /delegation"] --> B["slash.make_handler(ctx)"]
    B --> C["slash.handle(raw_args, session_key, ask_choice, api)"]
    C --> D{"Arguments Provided?"}
    D -- "No Arguments" --> E["List Modes & Saved State via slash._listing"]
    D -- "Mode + --now" --> F["ctx.delegation_backends.set_global_backend(name, session_key, apply_now=True)"]
    D -- "Mode Only" --> G["ctx.delegation_backends.set_global_backend(name, session_key, apply_now=False)"]
    F --> H["Rebuild Chat Tools at Next Turn"]
    G --> I["Persist for Next Session /new"]
```
*Figure 2: Runtime dispatch flow of the /delegation command.*

Sources: [`advanced-delegation/cli.py:33-59](), [`advanced-delegation/slash.py:50-56](), [`advanced-delegation/slash.py:104-117]()

---

## 5. End-to-End Data Flow

When an agent executes `delegate_task`, the selection flows through the active delegation provider registered by the plugin.

| Step | Component | Action |
|---|---|---|
| 1 | `tools/delegate_tool.py` | Validates task items against the active delegation schema (`option` or `profile`). |
| 2 | `ModelMapDelegationProvider` / `ProfilesDelegationProvider` | Resolves the chosen route label or profile to specific execution parameters. |
| 3 | Hermes Core Agent Engine | Spawns the subagent with the resolved model, environment, and profile home constraints. |
| 4 | Result Collation | Appends runtime telemetry (`route` label, actual model, provider, speed tier) to the task result dictionary. |

Sources: [`advanced-delegation/README.md:34-46](), [`advanced-delegation/tests/test_real_discovery_profile_routes.py:111-130]()

---

# Page: Creative and 3D Plugins

# Creative and 3D Plugins

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [blender/.gitignore](blender/.gitignore)
- [blender/LICENSE](blender/LICENSE)
- [blender/README.md](blender/README.md)
- [blender/VERIFICATION.md](blender/VERIFICATION.md)
- [blender/mcp.json](blender/mcp.json)
- [blender/plugin.json](blender/plugin.json)
- [blender/skills/blender/SKILL.md](blender/skills/blender/SKILL.md)
- [blender/skills/blender/references/setup.md](blender/skills/blender/references/setup.md)
- [meshy/README.md](meshy/README.md)
- [meshy/plugin.json](meshy/plugin.json)
- [meshy/skills/meshy-3d/SKILL.md](meshy/skills/meshy-3d/SKILL.md)
- [touchdesigner/README.md](touchdesigner/README.md)
- [touchdesigner/plugin.json](touchdesigner/plugin.json)

</details>



The Creative and 3D plugins suite in `hermes-official-plugins` bridges natural language agent workflows with professional 3D generation, scene manipulation, and real-time graphics software. This category includes integrations for cloud-based AI 3D asset generation ([Meshy Plugin](#3.1)), local desktop scene scripting ([Blender Plugin](#3.2)), and generative interactive visuals ([TouchDesigner Plugin](#3.3)). Each integration pairs an MCP server configuration with specialized workflow skills and UI extensions.

Sources: `meshy/README.md:1-22` [meshy/README.md:1-22](), `blender/README.md:1-42` [blender/README.md:1-42](), `touchdesigner/README.md:1-19` [touchdesigner/README.md:1-19]()

---

## 3.1. Meshy Plugin

The Meshy plugin integrates Meshy AI's cloud-based 3D generation pipeline into Hermes. It enables text-to-3d, image-to-3d, texturing, rigging, animation, and 3D-print preparation using a first-party Node.js MCP server executed via `npx` [meshy/README.md:7-17](). 

The plugin defines credit-spending safeguards (`spend_limit: 200`), cost declarations per tool in `plugin.json`, and desktop surfaces featuring inline `::meshy-model` three.js previews and gallery widgets [meshy/plugin.json:24-86]().

```mermaid
graph TD
    A["Natural Language Prompt"] --> B["meshy-3d Skill (SKILL.md)"]
    B --> C["Meshy MCP Server (plugin.json)"]
    C --> D["npx @meshy-ai/meshy-mcp-server@0.6.5"]
    D --> E["Meshy Cloud API"]
    
    classDef default stroke:#000,fill:#fff;
```
Sources: `meshy/plugin.json:1-150` [meshy/plugin.json:1-150](), `meshy/README.md:1-120` [meshy/README.md:1-120](), `meshy/skills/meshy-3d/SKILL.md:1-59` [meshy/skills/meshy-3d/SKILL.md:1-59]()

For details, see [Meshy Plugin](#3.1).

---

## 3.2. Blender Plugin

The Blender plugin connects Hermes to the official Blender Lab MCP server (`blender-mcp`) using an isolated `uv` tool environment pinned to a specific Git revision (`2cea8d566dde07fbac28a61d698909d69724e853`) [blender/mcp.json:3-14](), [blender/README.md:7-34](). 

The MCP server communicates over a loopback TCP bridge (`127.0.0.1:9876`) with an add-on running inside Blender [blender/skills/blender/references/setup.md:7-12](). The bundled `blender` skill handles automatic detection, headless or graphical launching (`--online-mode`), and extension bootstrap [blender/skills/blender/SKILL.md:1-38]().

```mermaid
graph TD
    A["User Request: Scene Query"] --> B["blender Skill (SKILL.md)"]
    B --> C["stdio MCP Server (mcp.json)"]
    C --> D["uv Tool Environment (blender-mcp)"]
    D --> E["TCP Bridge (127.0.0.1:9876)"]
    E --> F["Blender Add-on Instance"]
    
    classDef default stroke:#000,fill:#fff;
```
Sources: `blender/mcp.json:1-15` [blender/mcp.json:1-15](), `blender/README.md:1-42` [blender/README.md:1-42](), `blender/skills/blender/SKILL.md:1-38](), `blender/skills/blender/references/setup.md:1-22` [blender/skills/blender/references/setup.md:1-22]()

For details, see [Blender Plugin](#3.2).

---

## 3.3. TouchDesigner Plugin

The TouchDesigner plugin (registered under the short manifest name `td` to comply with wire-format function-name length limits) drives live TouchDesigner instances via 404.zero's **twozero** plugin [touchdesigner/README.md:7-46](). 

The integration exposes Streamable HTTP endpoints on `127.0.0.1:40404` and bundles the `touchdesigner-mcp` workflow skill containing over 20 reference files covering GLSL, audio-reactive nodes, 3D scene construction, and DAT scripting [touchdesigner/README.md:7-19]().

Sources: `touchdesigner/README.md:1-72` [touchdesigner/README.md:1-71](), `touchdesigner/plugin.json:1-22` [touchdesigner/plugin.json:1-22]()

For details, see [TouchDesigner Plugin](#3.3).

---

# Page: Meshy Plugin

# Meshy Plugin

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [meshy/LICENSE](meshy/LICENSE)
- [meshy/README.md](meshy/README.md)
- [meshy/mcp.json](meshy/mcp.json)
- [meshy/plugin.json](meshy/plugin.json)
- [meshy/skills/meshy-3d/SKILL.md](meshy/skills/meshy-3d/SKILL.md)
- [meshy/skills/meshy-3d/references/tools.md](meshy/skills/meshy-3d/references/tools.md)

</details>



The Meshy plugin integrates Meshy AI's cloud-based 3D generation and manipulation pipelines into Hermes Agent. It enables text-to-3D, image-to-3D, texturing, rigging, animation, and 3D print preparation directly within agent chats and the Hermes Desktop environment. 

For full technical specifications, backend implementation details, frontend UI components, and local asset pipelines, refer to the child pages:
- [Meshy Backend API](#3.1.1)
- [Meshy Desktop Frontend](#3.1.2)
- [Meshy Skill and Local Asset Pipelines](#3.1.3)

Sources: `meshy/README.md:1-22`, `meshy/plugin.json:1-10`

---

## 1. Architecture Overview and Core Components

The Meshy plugin is packaged as a portable Agent Plugin v1 bundle. It consists of a declarative manifest (`plugin.json`), an MCP server configuration (`mcp.json`), a workflow skill (`skills/meshy-3d/`), and dashboard/desktop surface definitions.

```mermaid
graph TD
    subgraph "Natural Language Space"
      A["User 3D Request"] --> B["Agent Workflow Resolution"]
    end

    subgraph "Code Entity Space"
      B --> C["SKILL.md Workflow Rules"]
      C --> D["mcp.json Server Definition"]
      D --> E["npx @meshy-ai/meshy-mcp-server@0.6.5"]
      E --> F["Meshy Cloud API"]
    end

    style A fill:#fff,stroke:#333,stroke-width:2px
    style F fill:#fff,stroke:#333,stroke-width:2px
```
*Figure 1: Bridging natural language 3D requests to the `mcp.json` server execution layer.*

Sources: `meshy/README.md:12-22`, `meshy/mcp.json:1-17`

---

## 2. Manifest and Configuration Settings

The plugin configuration is structured around credit-spending safeguards, API key management, and display options defined in `plugin.json`. 

```mermaid
graph TD
    subgraph "Natural Language Space"
      G["User Settings UI / .env File"] --> H["API Key & Cost Limit Configuration"]
    end

    subgraph "Code Entity Space"
      H --> I["plugin.json config_schema"]
      I --> J["MESHY_API_KEY Environment Variable"]
      I --> K["spend_limit (Default: 200 credits)"]
      I --> L["com.nousresearch.hermes.servers"]
    end

    style G fill:#fff,stroke:#333,stroke-width:2px
    style L fill:#fff,stroke:#333,stroke-width:2px
```
*Figure 2: Mapping configuration schemas in `plugin.json` to agent runtime parameters.*

The plugin declares specific credit costs for tools ranging from simple conversions (`meshy_convert`) to complex generative jobs (`meshy_text_to_3d`, `meshy_creative_lab`), enforcing safety checks and spend caps per chat session.

Sources: `meshy/plugin.json:24-150`, `meshy/README.md:46-111`

---

## 3. Child Pages Reference

For deeper implementation details, consult the respective child pages:

- **3.1.1 [Meshy Backend API](#3.1.1)**: Covers `meshy/dashboard/plugin_api.py`, path and size safety invariants, asset indexing, task probing, and provenance recording.
- **3.1.2 [Meshy Desktop Frontend](#3.1.2)**: Covers React/three.js integration, `plugin.tsx` registration, `::meshy-model` rendering directives, the WebGL lifecycle in `stage.ts`, and model galleries.
- **3.1.3 [Meshy Skill and Local Asset Pipelines](#3.1.3)**: Covers `meshy-3d SKILL.md` execution rules, cost gating, headless video rendering (`render_preview.mjs`), and Blender handoff scripts (`blender_handoff.py`).

Sources: `meshy/skills/meshy-3d/SKILL.md:1-104`, `meshy/plugin.json:1-150`

---

# Page: Meshy Backend API

# Meshy Backend API

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [meshy/dashboard/plugin_api.py](meshy/dashboard/plugin_api.py)
- [meshy/desktop/plugin.js](meshy/desktop/plugin.js)
- [meshy/package.json](meshy/package.json)
- [meshy/sdk.d.ts](meshy/sdk.d.ts)
- [meshy/src/active.ts](meshy/src/active.ts)
- [meshy/src/chat.ts](meshy/src/chat.ts)
- [meshy/src/formats.ts](meshy/src/formats.ts)
- [meshy/src/gallery.ts](meshy/src/gallery.ts)
- [meshy/src/parse-model.ts](meshy/src/parse-model.ts)
- [meshy/src/plugin.tsx](meshy/src/plugin.tsx)
- [meshy/src/progress.tsx](meshy/src/progress.tsx)
- [meshy/src/provenance.ts](meshy/src/provenance.ts)
- [meshy/src/scope.ts](meshy/src/scope.ts)
- [meshy/src/stage.ts](meshy/src/stage.ts)
- [meshy/src/task-card.tsx](meshy/src/task-card.tsx)
- [meshy/src/task-poll.ts](meshy/src/task-poll.ts)
- [meshy/src/upload.ts](meshy/src/upload.ts)
- [meshy/src/views.tsx](meshy/src/views.tsx)
- [meshy/tests/active.test.mjs](meshy/tests/active.test.mjs)
- [meshy/tests/desktop.test.mjs](meshy/tests/desktop.test.mjs)
- [meshy/tests/gallery.test.mjs](meshy/tests/gallery.test.mjs)
- [meshy/tests/test_plugin_api.py](meshy/tests/test_plugin_api.py)
- [meshy/tests/test_plugin_api_desktop.py](meshy/tests/test_plugin_api_desktop.py)
- [meshy/tests/test_plugin_api_hardening.py](meshy/tests/test_plugin_api_hardening.py)
- [meshy/tests/test_plugin_api_tasks.py](meshy/tests/test_plugin_api_tasks.py)

</details>



## Purpose and Scope

The `meshy/dashboard/plugin_api.py` module defines a FastAPI router mounted at `/api/plugins/meshy/` that acts as the backend bridge for the Meshy 3D plugin [meshy/dashboard/plugin_api.py:1-5](). Because the Hermes Desktop renderer and browser sandbox cannot directly read local filesystem assets or execute authenticated calls against the external Meshy API (`api.meshy.ai`), this router handles local file resolution, asset caching, credit balance inquiries, secure network tunneling, and task graph provenance tracking.

Sources: `meshy/dashboard/plugin_api.py:1-32`

---

## FastAPI Router Endpoints and Route Surface Area

The `router` instance exports multiple HTTP endpoints designed to support the desktop UI widgets, workspace gallery, and transcript cards [meshy/dashboard/plugin_api.py:7-32]():

*   `GET /status`: Evaluates whether `MESHY_API_KEY` is configured and queries account credit balance alongside user preferences from `plugins.entries.meshy.settings` [meshy/dashboard/plugin_api.py:8-9](), [meshy/dashboard/plugin_api.py:103-109]().
*   `GET /models`: Returns recent finished Meshy generations, including task IDs, types, prompts, thumbnails, and credit consumption [meshy/dashboard/plugin_api.py:10]() [meshy/tests/test_plugin_api.py:135-145]().
*   `GET /local`: Indexes saved local 3D models (`.glb`, `.gltf`, `.fbx`, `.obj`, `.stl`, `.usdz`, `.3mf`, `.blend`) within `meshy_output/` and project directories [meshy/dashboard/plugin_api.py:11-13]().
*   `GET /file`: Streams byte payloads for validated 3D models, material library files (`.mtl`), or texture images while enforcing strict root sandboxing [meshy/dashboard/plugin_api.py:14-16]().
*   `POST /upload`: Accepts multipart or base64-encoded model payloads from the desktop client and stores them under the plugin upload directory [meshy/dashboard/plugin_api.py:17-19]().
*   `GET /formats`: Enumerates exportable file formats available for a given completed Meshy task [meshy/dashboard/plugin_api.py:20]() [meshy/tests/test_plugin_api_tasks.py:91]()`.
*   `POST /save`: Triggers zero-credit downloads of specific task formats adjacent to target reference paths [meshy/dashboard/plugin_api.py:21]() [meshy/tests/test_plugin_api.py:88-94]().
*   `GET /task`: Probes individual task status, progress percentages, and thumbnails for real-time task cards [meshy/dashboard/plugin_api.py:22-23]() [meshy/src/task-card.tsx:40-41]().
*   `GET /active`: Evaluates progress for an in-flight batch of task IDs (`kind:id,...`) to support status-bar chip updates [meshy/dashboard/plugin_api.py:24-25]() [meshy/src/active.ts:8-11]().
*   `GET /actions`: Retrieves valid follow-up actions (such as texturing, remeshing, or rigging) and associated credit costs [meshy/dashboard/plugin_api.py:26-27]().
*   `POST /provenance`: Records metadata linking a task ID to its generating tool invocation, prompts, source images, and session parameters [meshy/dashboard/plugin_api.py:28-29]().
*   `GET /details`: Aggregates the lineage graph ("Made from") including ancestor task chains, settings, and originating chat transcripts [meshy/dashboard/plugin_api.py:30-32]().

```mermaid
graph TD
    Client["MeshyDesktopFrontend"] -->|"/api/plugins/meshy/status"| Router["FastAPIRouter_router"]
    Client -->|"/api/plugins/meshy/models"| Router
    Client -->|"/api/plugins/meshy/local"| Router
    Client -->|"/api/plugins/meshy/file"| Router
    Client -->|"/api/plugins/meshy/save"| Router
    Client -->|"/api/plugins/meshy/task"| Router
    Client -->|"/api/plugins/meshy/active"| Router
    Router -->|Query Balance & Config| Settings["_settings()"]
    Router -->|Read/Write Files| LocalStore["PluginDataDirectory"]
    Router -->|Proxy & Proxy Guard| MeshyAPI["ExternalMeshyAPI_api.meshy.ai"]

    sub5["Natural Language Space to Code Entity Space"]
    classDef default font-family:monospace;
```

Sources: `meshy/dashboard/plugin_api.py:7-32`, `meshy/dashboard/plugin_api.py:103-110`

---

## Security Invariants and Path Safety

To prevent arbitrary file read vulnerabilities and SSRF exploits, `plugin_api.py` enforces strict structural and cryptographic checks:

*   **File Size Bounds**: `_MAX_FILE_BYTES` restricts asset processing to 128 MB (accommodating high-resolution 4K/8K texture maps while bounding memory consumption) [meshy/dashboard/plugin_api.py:62-63]().
*   **MIME Whitelisting**: `_MODEL_MIME` and `_MIME` dictionaries explicitly map extensions (`.glb`, `.gltf`, `.fbx`, `.obj`, `.stl`, `.usdz`, `.3mf`, `.mtl`, `.png`, `.jpg`, `.jpeg`, `.webp`) to safe MIME types [meshy/dashboard/plugin_api.py:65-69]().
*   **Path Traversal Prevention**: Internal helper functions resolve paths relative to authorized plugin data directories, rejecting relative paths, absolute escapes, and non-whitelisted extensions with `400`, `403`, or `415` HTTP exceptions [meshy/tests/test_plugin_api.py:58-81]().
*   **Redirect and Asset Host Guarding**: External asset downloads via `_open()` restrict HTTP/HTTPS targets to strictly whitelisted CDN domains (`_ASSET_HOSTS = frozenset({"assets.meshy.ai"})`) and schemes (`_ASSET_SCHEMES = frozenset({"https"})`) [meshy/dashboard/plugin_api.py:70-72](), [meshy/tests/test_plugin_api.py:98-104]().

```mermaid
graph TD
    IncomingRequest["HTTP_GET_file_or_remote"] --> CheckPath["_resolve_readable"]
    CheckPath -->|Relative or Traversal| Raise400["HTTPException_400"]
    CheckPath -->|Disallowed Extension| Raise415["HTTPException_415"]
    CheckPath -->|Symlink Target Outside Root| Raise403["HTTPException_403"]
    CheckPath -->|Valid Model/Image Inside Root| StreamBytes["Stream_File_Bytes"]
    
    IncomingRemote["HTTP_GET_remote"] --> CheckHost["Validate_Asset_Host"]
    CheckHost -->|Non-HTTPS or Evil Host| Raise400_Remote["HTTPException_400"]
    CheckHost -->|assets.meshy.ai over HTTPS| SafeDownload["Execute_Guarded_Urlopen"]

    sub5["Asset Security & Redirection Guard"]
    classDef default font-family:monospace;
```

Sources: `meshy/dashboard/plugin_api.py:62-72`, `meshy/tests/test_plugin_api.py:58-104`

---

## Task Probing, Concurrency, and Asset Indexing

Meshy tasks span diverse generation pipelines including text-to-3d, image-to-3d, multi-image pipelines, remeshing, retexturing, rigging, animation, and Creative Lab product stages [meshy/dashboard/plugin_api.py:73-88]().

*   **Endpoint Mapping**: `_TASK_ROUTES` maps high-level task categories to their respective Meshy OpenAPI endpoints [meshy/dashboard/plugin_api.py:76-88]().
*   **Type Normalization**: `_TYPE_ENDPOINT` and `_MODEL_TYPES` reconcile internal record states with canonical Meshy API terminology [meshy/dashboard/plugin_api.py:89-96]().
*   **Rate-Limit Management**: Because Meshy enforces strict rate limits (20 requests/second per API key), probing and list operations use thread pools and controlled concurrency slots (`_FANOUT = 4`) to prevent request starvation [meshy/dashboard/plugin_api.py:98-100]().

Sources: `meshy/dashboard/plugin_api.py:73-100`, `meshy/tests/test_plugin_api_tasks.py:27-38`

---

## Provenance Recording and Lineage Tracking

The `/provenance` and `/details` routes enable the Meshy plugin to maintain a complete contextual history of generative assets:

*   **Lineage Nodes**: Every task record tracks parent task relationships, style parameters, source image identifiers, and credit expenditure [meshy/dashboard/plugin_api.py:28-31]().
*   **Chat Context**: Recorded metadata allows the gallery and transcript viewer to trace an asset back to the exact conversational turn and tool arguments that initiated its creation [meshy/dashboard/plugin_api.py:30-32]() [meshy/src/gallery.ts:28-31]().

Sources: `meshy/dashboard/plugin_api.py:28-32`, `meshy/src/gallery.ts:28-31`

---

# Page: Meshy Desktop Frontend

# Meshy Desktop Frontend

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [meshy/.gitignore](meshy/.gitignore)
- [meshy/dashboard/dist/index.js](meshy/dashboard/dist/index.js)
- [meshy/dashboard/manifest.json](meshy/dashboard/manifest.json)
- [meshy/package-lock.json](meshy/package-lock.json)
- [meshy/package.json](meshy/package.json)
- [meshy/sdk.d.ts](meshy/sdk.d.ts)
- [meshy/src/chat.ts](meshy/src/chat.ts)
- [meshy/src/formats.ts](meshy/src/formats.ts)
- [meshy/src/gallery.ts](meshy/src/gallery.ts)
- [meshy/src/parse-model.ts](meshy/src/parse-model.ts)
- [meshy/src/progress.tsx](meshy/src/progress.tsx)
- [meshy/src/provenance.ts](meshy/src/provenance.ts)
- [meshy/src/stage.ts](meshy/src/stage.ts)
- [meshy/src/status.ts](meshy/src/status.ts)
- [meshy/src/task-card.tsx](meshy/src/task-card.tsx)
- [meshy/src/task-poll.ts](meshy/src/task-poll.ts)
- [meshy/src/upload.ts](meshy/src/upload.ts)
- [meshy/tests/gallery.test.mjs](meshy/tests/gallery.test.mjs)
- [meshy/tests/test_docs.py](meshy/tests/test_docs.py)
- [meshy/tests/test_plugin_api.py](meshy/tests/test_plugin_api.py)
- [meshy/tests/test_plugin_api_desktop.py](meshy/tests/test_plugin_api_desktop.py)
- [meshy/tests/test_plugin_api_hardening.py](meshy/tests/test_plugin_api_hardening.py)
- [meshy/tsconfig.json](meshy/tsconfig.json)

</details>



The Meshy Desktop Frontend plugin implements the interactive 3D viewer, transcript widgets, gallery management, and WebGL rendering pipeline for Meshy integration within Hermes Desktop. Built using React, TypeScript, and `three.js`, the frontend registers dashboard tabs, transcript directives, and status bar chips, interfacing with the local Meshy plugin backend via REST API calls.

Sources: [meshy/package.json:1-22](), [meshy/sdk.d.ts:1-113]()

---

## 1. Plugin Registration and Build Configuration

The frontend package defines its build lifecycle via `package.json`, leveraging `esbuild` to bundle `src/plugin.tsx` into the compiled output `desktop/plugin.js` [meshy/package.json:8-12](). The build configuration treats React, JSX runtime, and the Hermes plugin SDK as external dependencies to share runtime contexts with the host application [meshy/package.json:10-10]().

```mermaid
graph TD
  A["src/plugin.tsx"] -->|esbuild| B["desktop/plugin.js"]
  B --> C["Hermes Desktop Host"]
  D["@hermes/plugin-sdk"] -.->|Externalized| C
  E["react"] -.->|Externalized| C

  style A fill:#fff,stroke:#000,stroke-width:2px
  style B fill:#fff,stroke:#000,stroke-width:2px
  style C fill:#fff,stroke:#000,stroke-width:2px
  style D fill:#fff,stroke:#000,stroke-width:2px
  style E fill:#fff,stroke:#000,stroke-width:2px
```
*Figure 1: Esbuild bundling flow for `desktop/plugin.js`.*

Sources: [meshy/package.json:1-22](), [meshy/src/stage.ts:1-67]()

---

## 2. Transcript Directives and Task Cards

When an agent invokes a Meshy tool, the assistant transcript can embed a `::meshy-model{task="..."}` directive. The `TaskCard` component handles rendering of ongoing tasks, progress meters, thumbnails, and interactive 3D previews [meshy/src/task-card.tsx:71-88]().

Polling behavior is managed by `useTask`, which queries the backend endpoint `task?task=` under a dedicated poller policy [meshy/src/task-card.tsx:35-53](). Once a task reaches the `SUCCEEDED` status, clicking the viewer poster downloads the model file lazily via a `save` request, caching the resulting `Source` object [meshy/src/task-card.tsx:99-122]().

```mermaid
sequenceDiagram
  participant U as User
  participant TC as TaskCard (task-card.tsx)
  participant TP as createTaskPoller (task-poll.ts)
  participant API as Meshy Backend API (plugin_api.py)

  U->>TC: Mount directive ::meshy-model{task="id"}
  TC->>TP: Initialize useTask poller
  loop Every Poll Interval
    TP->>API: GET task?task=id
    API-->>TP: TaskInfo (status, progress, thumbnail)
    TP-->>TC: Update poll state
  end
  alt Task Succeeded
    U->>TC: Click "View in 3D"
    TC->>API: POST save {task, format}
    API-->>TC: { path }
    TC->>TC: Mount ModelViewer (stage.ts)
  end
```
*Figure 2: Lifecycle of a `::meshy-model` directive and task polling flow.*

Sources: [meshy/src/task-card.tsx:1-175](), [meshy/src/gallery.ts:1-55]()

---

## 3. WebGL Rendering Engine & Lifecycle

The three.js graphics pipeline is encapsulated in `stage.ts` via the `createStage` function [meshy/src/stage.ts:89-193](). To prevent memory leaks and protect against Chromium's hard limit of ~16 live WebGL contexts, the React container mounts an empty `<div>`, hands it over to `createStage`, and triggers `dispose()` upon unmount [meshy/src/stage.ts:1-67]().

```mermaid
graph TD
  subgraph Natural Language Space
    A["User Opens 3D Model Transcript"]
    B["Transcript Card Unmounts"]
  end

  subgraph Code Entity Space
    A --> C["createStage(host, background) in stage.ts"]
    C --> D["new WebGLRenderer() & Scene Setup"]
    D --> E["IntersectionObserver & ResizeObserver"]
    E --> F["requestAnimationFrame(tick) Loop"]
    B --> G["Stage.dispose()"]
    G --> H["renderer.dispose() & uncacheRoot()"]
  end

  style A fill:#fff,stroke:#000,stroke-width:2px
  style B fill:#fff,stroke:#000,stroke-width:2px
  style C fill:#fff,stroke:#000,stroke-width:2px
  style D fill:#fff,stroke:#000,stroke-width:2px
  style E fill:#fff,stroke:#000,stroke-width:2px
  style F fill:#fff,stroke:#000,stroke-width:2px
  style G fill:#fff,stroke:#000,stroke-width:2px
  style H fill:#fff,stroke:#000,stroke-width:2px
```
*Figure 3: Bridging natural language card visibility states to `stage.ts` WebGL context allocation and disposal.*

The renderer employs an on-demand rendering strategy: frames are drawn only when camera controls update (`OrbitControls` change events) or model animation states change, and skip rendering entirely when the viewport is off-screen or the browser tab is hidden [meshy/src/stage.ts:145-179]().

Sources: [meshy/src/stage.ts:1-193]()

---

## 4. Gallery and Format Handling

The gallery view manages collections of local saved files and remote assets fetched from Meshy APIs [meshy/src/gallery.ts:5-34](). 

`formats.ts` defines the ranking order and compatibility checks for renderable formats (`glb`, `gltf`, `fbx`, `obj`, `stl`, `usdz`, `3mf`) and non-viewable export formats like `blend` [meshy/src/formats.ts:8-16](). When multiple formats exist for a single task, `bestForTask` selects the richest asset (preferring `glb` over `fbx`, `usdz`, `obj`, etc.) to maximize visual fidelity and feature support [meshy/src/formats.ts:75-91]().

Sources: [meshy/src/gallery.ts:1-178](), [meshy/src/formats.ts:1-91]()

---

## 5. Scope, Profile Management, and Status Store

The status store (`status.ts`) maintains the user's Meshy credit balance and preferences (`MeshySettings`), updating dynamically when profile scopes or connections change [meshy/src/status.ts:1-58]().

```mermaid
graph TD
  subgraph Natural Language Space
    A["User Switches Desktop Profile"]
  end

  subgraph Code Entity Space
    A --> B["watchScope() in scope.ts"]
    B --> C["StatusStore.rescope() in status.ts"]
    C --> D["Increment scope counter & reset balance to null"]
    C --> E["Emit empty balance/default settings"]
    C --> F["Execute rest('status') for new profile"]
    F --> G["Filter stale replies via mine === scope"]
  end

  style A fill:#fff,stroke:#000,stroke-width:2px
  style B fill:#fff,stroke:#000,stroke-width:2px
  style C fill:#fff,stroke:#000,stroke-width:2px
  style D fill:#fff,stroke:#000,stroke-width:2px
  style E fill:#fff,stroke:#000,stroke-width:2px
  style F fill:#fff,stroke:#000,stroke-width:2px
  style G fill:#fff,stroke:#000,stroke-width:2px
```
*Figure 4: Rescoping flow when switching profiles or backend connection contexts.*

Sources: [meshy/src/status.ts:1-130]()

---

## 6. Provenance Tracking

`provenance.ts` tracks associations between agent tool calls and generated Meshy tasks [meshy/src/provenance.ts:5-15](). Because Meshy task records store prompts but omit input reference images or ancestor links for derived tasks (such as remeshing, rigging, or retexturing), the frontend captures tool completion events via `creationsFrom` [meshy/src/provenance.ts:27-61]().

The `createProvenanceWriter` utility ensures multi-profile safety by validating origin ownership (`isForeignOrigin`), sending lightweight ID-only records before transmitting full prompt payloads, and queuing failed or mismatched records for retry upon subsequent profile or connection switches [meshy/src/provenance.ts:70-170]().

Sources: [meshy/src/provenance.ts:1-170]()

---

# Page: Meshy Skill and Local Asset Pipelines

# Meshy Skill and Local Asset Pipelines

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [meshy/skills/meshy-3d/references/blender-animation-handoff.md](meshy/skills/meshy-3d/references/blender-animation-handoff.md)
- [meshy/skills/meshy-3d/references/blender.md](meshy/skills/meshy-3d/references/blender.md)
- [meshy/skills/meshy-3d/references/cinematic-preflight.md](meshy/skills/meshy-3d/references/cinematic-preflight.md)
- [meshy/skills/meshy-3d/references/messaging.md](meshy/skills/meshy-3d/references/messaging.md)
- [meshy/skills/meshy-3d/references/preview-video.md](meshy/skills/meshy-3d/references/preview-video.md)
- [meshy/skills/meshy-3d/references/workflows.md](meshy/skills/meshy-3d/references/workflows.md)
- [meshy/skills/meshy-3d/scripts/blender_handoff.py](meshy/skills/meshy-3d/scripts/blender_handoff.py)
- [meshy/skills/meshy-3d/scripts/glb_stats.py](meshy/skills/meshy-3d/scripts/glb_stats.py)
- [meshy/skills/meshy-3d/scripts/render_preview.mjs](meshy/skills/meshy-3d/scripts/render_preview.mjs)
- [meshy/tests/test_blender_handoff.py](meshy/tests/test_blender_handoff.py)
- [meshy/tests/test_contract.py](meshy/tests/test_contract.py)
- [meshy/tests/test_render_preview.py](meshy/tests/test_render_preview.py)
- [meshy/tests/test_scripts.py](meshy/tests/test_scripts.py)

</details>



## Purpose and Scope
This page covers the technical implementation, workflow rules, cost gating mechanisms, and local utility scripts for the `meshy-3d` skill package inside the Meshy plugin (`meshy/skills/meshy-3d/`) [meshy/tests/test_contract.py:42](). While Meshy's backend API provides raw asset generation, local pipelines bridge platform delivery limitations (such as rendering 3D models into MP4 previews for messaging applications), automate geometry optimization via headless Blender execution, and perform lightweight binary glTF inspection without external dependencies.

---

## 1. Skill Workflow Rules and Cost Gating

The `meshy-3d` skill encodes operational guidelines adapted from the official server instructions (`meshy/skills/meshy-3d/references/workflows.md`) [meshy/skills/meshy-3d/references/workflows.md:1-2]. Because Hermes handles MCP server trust gates locally, the skill strictly governs credit expenditure, task failure retries, and format selection prior to execution.

### Rule Enforcement and Cost Mapping
Before executing any state-changing or credit-consuming tool (such as `meshy_text_to_3d`, `meshy_image_to_3d`, or `meshy_text_to_3d_refine`), the agent must confirm the model selection and associated credit cost with the user [meshy/skills/meshy-3d/references/workflows.md:8-10]. 

| Operation / Tool | Credit Cost | Notes |
| :--- | :--- | :--- |
| `meshy_text_to_3d` (Preview) | 5 to 20 credits | Varies by AI model variant (`meshy-7.1`, `meshy-6-lite`, etc.) [meshy/skills/meshy-3d/references/workflows.md:11-13] |
| `meshy_text_to_3d_refine` / `meshy_retexture` | 10 to 15 credits | Surcharge applies for 8K texture resolution [meshy/skills/meshy-3d/references/workflows.md:15] |
| `meshy_remesh` / `meshy_rig` / `meshy_uv_unwrap` | 5 credits | Fixed per processing action [meshy/skills/meshy-3d/references/workflows.md:16] |
| `meshy_animate` | 3 credits per action | Generates motion sequences [meshy/skills/meshy-3d/references/workflows.md:17] |

*Sources: [meshy/skills/meshy-3d/references/workflows.md:1-32](), [meshy/tests/test_contract.py:38-56]()*

### Workflow Routing & Code Entity Mapping
The following diagram connects user intents (Natural Language Space) to the execution rules and tool functions in the codebase (Code Entity Space).

```mermaid
graph TD
    UserIntent[""User Requests 3D Asset or Render""] --> SkillMatch[""meshy-3d SKILL.md Workflow Rules""]
    SkillMatch --> CheckCost[""Rule 1: Cost Gating & Confirmation""]
    CheckCost --> ToolCall{""Select MCP Tool Handler""}
    ToolCall -->|"Text Generation"| Text3D[""meshy_text_to_3d() [workflows.md:13]""]
    ToolCall -->|"Refinement"| Refine[""meshy_text_to_3d_refine() [workflows.md:15]""]
    ToolCall -->|"Rigging/Animation"| Rig[""meshy_rig() / meshy_animate() [workflows.md:16]""]
    
    Text3D --> ErrorHandling[""Rule 2: Check meshy_list_tasks() on 5xx/Timeout""]
    Refine --> ErrorHandling
    Rig --> ErrorHandling
    
    ErrorHandling --> LocalPipeline{""Post-Download Pipeline""}
    LocalPipeline -->|"Messaging App Preview"| PreviewScript[""render_preview.mjs [render_preview.mjs:1]""]
    LocalPipeline -->|"Game Engine Optimization"| BlenderScript[""blender_handoff.py [blender_handoff.py:3]""]
    LocalPipeline -->|"Topology Inspection"| StatsScript[""glb_stats.py [glb_stats.py:4]""]
```

*Sources: [meshy/skills/meshy-3d/references/workflows.md:1-50](), [meshy/skills/meshy-3d/scripts/render_preview.mjs:1-12](), [meshy/skills/meshy-3d/scripts/blender_handoff.py:1-7](), [meshy/skills/meshy-3d/scripts/glb_stats.py:1-5]()`

---

## 2. Local Video Preview Pipeline (`render_preview.mjs`)

Because messaging platforms (Discord, Telegram, Slack) cannot render native 3D assets, `render_preview.mjs` generates an MP4 turntable or animation preview locally using headless Chromium, three.js, and ffmpeg [meshy/skills/meshy-3d/scripts/render_preview.mjs:1-11] [meshy/skills/meshy-3d/references/preview-video.md:1-8].

### Implementation and Execution Flow
The script runs deterministically, stepping frames via software WebGL (SwiftShader) without requiring a physical GPU [meshy/skills/meshy-3d/scripts/render_preview.mjs:1-5].

1. **Argument Parsing (`parseArgs`)**: Validates input `.glb` paths, video size constraints (`a.size`), framerate (`a.fps`), and duration settings [meshy/skills/meshy-3d/scripts/render_preview.mjs:31-58].
2. **Tool and Dependency Discovery**:
   - Locates Hermes tool stores via `toolStores()` scanning `HERMES_RUNTIME_DIR` or `<HERMES_HOME>/tools` [meshy/skills/meshy-3d/scripts/render_preview.mjs:60-73].
   - Resolves binary dependencies (`ffmpeg` via `findFfmpeg()`, Chromium/Chrome via `findChrome()`) [meshy/skills/meshy-3d/scripts/render_preview.mjs:90-116].
   - Dynamically acquires or loads `three@0.180.0` from local `node_modules` or a cached npm tarball under `<HERMES_HOME>/cache/meshy-preview/` [meshy/skills/meshy-3d/scripts/render_preview.mjs:118-128].

```mermaid
graph TD
    Start[""node render_preview.mjs model.glb""] --> Parse[""parseArgs() [render_preview.mjs:31]""]
    Parse --> CheckEnv[""toolStores() & hermesHome() [render_preview.mjs:60]""]
    CheckEnv --> FindDeps[""Locate Dependencies""]
    FindDeps --> Chrome[""findChrome() [render_preview.mjs:97]""]
    FindDeps --> Ffmpeg[""findFfmpeg() [render_preview.mjs:90]""]
    FindDeps --> ThreeJS[""findThree() [render_preview.mjs:120]""]
    
    Chrome --> HeadlessRun[""Spawn Headless Chromium (SwiftShader)""]
    ThreeJS --> HeadlessRun
    HeadlessRun --> StepFrames[""Deterministic Frame Stepping (t = i/fps)""]
    StepFrames --> Encode[""FFmpeg H.264 MP4 Encoding""]
    Encode --> Output[""Emit JSON Result Line [render_preview.mjs:27]""]
```

*Sources: [meshy/skills/meshy-3d/scripts/render_preview.mjs:1-128](), [meshy/skills/meshy-3d/references/preview-video.md:1-51]()*

---

## 3. Blender Optimization and Export Handoff (`blender_handoff.py`)

For game testing and production workflows, `blender_handoff.py` interfaces with Blender 4.2+ in background mode to optimize downloaded Meshy assets without altering the original source file [meshy/skills/meshy-3d/scripts/blender_handoff.py:1-18].

### Key Functions and Lifecycle
- **Scene Isolation (`reset_scene`)**: Starts exclusively from Blender's factory-startup empty scene (`bpy.ops.wm.read_factory_settings(use_empty=True)`) to protect user configurations [meshy/skills/meshy-3d/scripts/blender_handoff.py:78-79].
- **Model Import (`import_any`)**: Dispatches format importers for `.glb`, `.gltf`, `.fbx`, or `.blend` files [meshy/skills/meshy-3d/scripts/blender_handoff.py:82-92].
- **Mesh Filtering and Decimation**: 
  - Filters non-exportable display helpers via `display_helpers()` and `mesh_objects()` [meshy/skills/meshy-3d/scripts/blender_handoff.py:94-108].
  - Computes exact triangle counts via `tri_count()` using evaluated dependency graphs (`bpy.context.evaluated_depsgraph_get()`) [meshy/skills/meshy-3d/scripts/blender_handoff.py:118-129].
- **Fresh Process Verification**: Re-opens the saved `.blend` export in a separate subprocess session to verify that polygon counts and image packed buffers successfully persist [meshy/skills/meshy-3d/scripts/blender_handoff.py:12-16, 114-115].

```mermaid
graph TD
    CLI[""blender --background --factory-startup --python blender_handoff.py""] --> Parse[""parse_args() [blender_handoff.py:49]""]
    Parse --> Reset[""reset_scene() [blender_handoff.py:78]""]
    Reset --> Import[""import_any(path) [blender_handoff.py:82]""]
    Import --> Filter[""mesh_objects() & display_helpers() [blender_handoff.py:94]""]
    Filter --> Eval[""tri_count() via depsgraph [blender_handoff.py:118]""]
    Eval --> Decimate[""Proportional Decimation (Collapse) [blender_handoff.py:55]""]
    Decimate --> Export[""Export .blend, .glb, and/or .fbx [blender_handoff.py:56]""]
    Export --> Verify[""Fresh-Process Verification Pass [blender_handoff.py:114]""]
    Verify --> EmitResult[""Print HANDOFF_RESULT JSON Line [blender_handoff.py:39]""]
```

*Sources: [meshy/skills/meshy-3d/scripts/blender_handoff.py:1-150](), [meshy/skills/meshy-3d/references/blender.md:1-122]()*

---

## 4. Lightweight GLB Inspection (`glb_stats.py`)

When full DCC suites like Blender are unavailable or unnecessary, `glb_stats.py` provides a Python stdlib-only parser for binary glTF (`.glb`) files [meshy/skills/meshy-3d/scripts/glb_stats.py:1-11].

### Implementation Details
- **Header Parsing**: Reads the 20-byte binary glTF header, unpacking the chunk length and reading the JSON payload chunk [meshy/skills/meshy-3d/scripts/glb_stats.py:20-26].
- **Primitive Triangle Counting**: Iterates through all mesh primitives, evaluating accessor counts for positions, indices, and primitive draw modes (`mode == 4` for triangles, strips, and fans) [meshy/skills/meshy-3d/scripts/glb_stats.py:29-39].
- **Skeletal Binding Verification**: Traverses active scene node hierarchies to distinguish between unused skin definitions and active skeletal bindings (verifying nodes possessing both `mesh` references, `skin` indices, and primitive attributes `JOINTS_0` / `WEIGHTS_0`) [meshy/skills/meshy-3d/scripts/glb_stats.py:40-61].

```mermaid
graph TD
    ReadGLB[""Open .glb file binary stream""] --> ParseHeader[""Unpack 20-byte glTF Header [glb_stats.py:21]""]
    ParseHeader --> ParseJSON[""Load JSON Chunk & Accessors [glb_stats.py:26]""]
    ParseJSON --> CountPrims[""Iterate Primitives & Mode [glb_stats.py:29]""]
    CountPrims --> CalcTris[""Compute Triangles (indices // 3) [glb_stats.py:37]""]
    ParseJSON --> TraverseNodes[""Traverse Scene Graph Nodes [glb_stats.py:42]""]
    TraverseNodes --> CheckSkin[""Verify JOINTS_0 & WEIGHTS_0 Attributes [glb_stats.py:52]""]
    CalcTris --> OutputJSON[""Print File Stats JSON [glb_stats.py:71]""]
    CheckSkin --> OutputJSON
```

*Sources: [meshy/skills/meshy-3d/scripts/glb_stats.py:1-79](), [meshy/tests/test_scripts.py:40-50]()*

---

# Page: Blender Plugin

# Blender Plugin

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [blender/.gitignore](blender/.gitignore)
- [blender/LICENSE](blender/LICENSE)
- [blender/README.md](blender/README.md)
- [blender/VERIFICATION.md](blender/VERIFICATION.md)
- [blender/mcp.json](blender/mcp.json)
- [blender/plugin.json](blender/plugin.json)
- [blender/skills/blender/SKILL.md](blender/skills/blender/SKILL.md)
- [blender/skills/blender/references/setup.md](blender/skills/blender/references/setup.md)

</details>



## Purpose and Scope

The Blender plugin integrates Hermes Agent with the official Blender Lab MCP server (`blender-mcp`), providing natural language capabilities to inspect, modify, and render 3D scenes inside Blender. The plugin comprises an MCP client configuration (`mcp.json`), package metadata (`plugin.json`), an execution workflow skill (`SKILL.md`), and reference setup documentation. It relies on an isolated `uv` tool environment to run the pinned upstream server, communicating with a local TCP bridge running on `127.0.0.1:9876`.

Sources: `blender/plugin.json:1-17`(), `blender/mcp.json:1-15`(), `blender/skills/blender/SKILL.md:1-10`()

---

## 1. Blender Lab MCP Server and `mcp.json` Configuration

Hermes launches the upstream Blender Lab MCP server using `uv` in stdio transport mode. The configuration is declared in `blender/mcp.json`. It pins an immutable Git revision (`2cea8d566dde07fbac28a61d698909d69724e853`, corresponding to v1.0.3) of the Blender Lab repository to ensure protocol stability and dependency consistency.

The server passes environment variables `BLENDER_MCP_HOST` and `BLENDER_MCP_PORT` to configure the loopback connection to the Blender add-on.

```json
{
  "mcpServers": {
    "blender": {
      "type": "stdio",
      "command": "uv",
      "args": [
        "tool", "run", "--from",
        "git+https://projects.blender.org/lab/blender_mcp.git@2cea8d566dde07fbac28a61d698909d69724e853#subdirectory=mcp",
        "blender-mcp", "--transport", "stdio"
      ],
      "env": {"BLENDER_MCP_HOST": "127.0.0.1", "BLENDER_MCP_PORT": "9876"}
    }
  }
}
```

```mermaid
graph TD
    subgraph "Natural Language Space"
        A["AgentToolCall"] --> B["HermesCoreLoop"]
    end

    subgraph "Code Entity Space"
        B --> C["mcp.json"]
        C --> D["uvToolRun"]
        D --> E["blender_mcp_stdio_server"]
        E --> F["TCPBridge_127_0_0_1_9876"]
        F --> G["BlenderAddonInsideBlender"]
    end

    style A fill:none,stroke:#000,stroke-width:1px
    style B fill:none,stroke:#000,stroke-width:1px
    style C fill:none,stroke:#000,stroke-width:1px
    style D fill:none,stroke:#000,stroke-width:1px
    style E fill:none,stroke:#000,stroke-width:1px
    style F fill:none,stroke:#000,stroke-width:1px
    style G fill:none,stroke:#000,stroke-width:1px
```

Sources: `blender/mcp.json:1-15`(), `blender/README.md:38-42`()

---

## 2. Add-on Bootstrap and Process Lifecycle

The interaction between Hermes and Blender requires a running instance of Blender with the official Blender Lab add-on enabled, listening on the TCP bridge. 

Because installing the plugin does not launch Blender automatically, the workflow skill manages the process lifecycle. If Blender is closed or running without online access, the agent locates the executable across platforms (Linux, macOS, Windows) and spawns it with the `--online-mode` flag. This flag grants necessary network permissions for the session without mutating global user preferences.

```mermaid
sequenceDiagram
    participant HermesAgent as "HermesAgent"
    participant MCPBridge as "blender-mcp (stdio)"
    participant TCPBridge as "TCPBridge (127.0.0.1:9876)"
    participant BlenderAddon as "BlenderAddon"

    HermesAgent->>MCPBridge: "initialize / get_objects_summary"
    alt "Bridge Active"
        MCPBridge->>TCPBridge: "HTTP / JSON-RPC over TCP"
        TCPBridge->>BlenderAddon: "Execute Python in Blender"
        BlenderAddon-->>TCPBridge: "Scene Data / Summary"
        TCPBridge-->>MCPBridge: "Response"
        MCPBridge-->>HermesAgent: "Tool Output"
    else "Bridge Inaccessible"
        MCPBridge-->>HermesAgent: "Connection Refused (Port 9876)"
        Note over HermesAgent: "Agent detects missing bridge, checks path, spawns Blender with --online-mode"
    end
```

Sources: `blender/skills/blender/SKILL.md:10-38`(), `blender/skills/blender/references/setup.md:9-21`()

---

## 3. Blender Workflow Skill (`SKILL.md`) and Setup Reference

The workflow skill (`blender/skills/blender/SKILL.md`) governs how the language model interacts with 3D scenes. It enforces strict initialization rules before executing any scene-editing tools:

1. **Prerequisite Validation**: Verifies that Blender >=5.1, `uv`, and `Git` are accessible. If Blender is missing, the agent requests user consent to download the official release from `download.blender.org` into user-space directories without administrator privileges [blender/skills/blender/SKILL.md:14-41]().
2. **Connection Verification**: Calls `get_objects_summary` to confirm communication over `127.0.0.1:9876` [blender/skills/blender/SKILL.md:24-25]().
3. **Process Management**: Automatically starts Blender with `--online-mode` if no bridge is detected, handling headless environments (`--background`) or graphical window sessions [blender/skills/blender/SKILL.md:28-34]().

The setup reference (`blender/skills/blender/references/setup.md`) outlines failure modes, including port collisions on port `9876`, missing `blender` binaries on `PATH`, and remote host constraints where localhost refers to the backend machine rather than the client UI [blender/skills/blender/references/setup.md:25-33]().

Sources: `blender/skills/blender/SKILL.md:1-43`(), `blender/skills/blender/references/setup.md:1-34`()

---

## 4. Security, Licensing, and Verification

### Security Considerations
The Blender Lab MCP server executes arbitrary Python code inside Blender without sandboxing file deletions or data exfiltration [blender/README.md:44-46](). The documentation strongly advises restricting the bridge to loopback interfaces (`127.0.0.1`), using trusted workflows, and isolating experiments to disposable scenes.

### Licensing Boundaries
The wrapper configuration and documentation inside the `blender` plugin directory are licensed under the MIT License [blender/LICENSE:1-23](). The upstream Blender Lab server and extension code remain under the GPL-3.0-or-later license [blender/LICENSE:24](). No upstream Blender Lab code is vendored directly within this repository [blender/README.md:50]().

### Verification Scope
Verification logs across Windows (ARM64 and x64) and Linux validate headless scene creation, object transformations, readbacks, and deletions using Blender LTS builds (>=5.2) [blender/VERIFICATION.md:5-36]().

Sources: `blender/README.md:44-51`(), `blender/LICENSE:1-25`(), `blender/VERIFICATION.md:1-55`()

---

# Page: TouchDesigner Plugin

# TouchDesigner Plugin

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [touchdesigner/LICENSE](touchdesigner/LICENSE)
- [touchdesigner/README.md](touchdesigner/README.md)
- [touchdesigner/mcp.json](touchdesigner/mcp.json)
- [touchdesigner/plugin.json](touchdesigner/plugin.json)
- [touchdesigner/skills/touchdesigner-mcp/SKILL.md](touchdesigner/skills/touchdesigner-mcp/SKILL.md)
- [touchdesigner/skills/touchdesigner-mcp/references/3d-scene.md](touchdesigner/skills/touchdesigner-mcp/references/3d-scene.md)
- [touchdesigner/skills/touchdesigner-mcp/references/animation.md](touchdesigner/skills/touchdesigner-mcp/references/animation.md)
- [touchdesigner/skills/touchdesigner-mcp/references/audio-reactive.md](touchdesigner/skills/touchdesigner-mcp/references/audio-reactive.md)
- [touchdesigner/skills/touchdesigner-mcp/references/dat-scripting.md](touchdesigner/skills/touchdesigner-mcp/references/dat-scripting.md)
- [touchdesigner/skills/touchdesigner-mcp/references/external-data.md](touchdesigner/skills/touchdesigner-mcp/references/external-data.md)
- [touchdesigner/skills/touchdesigner-mcp/references/geometry-comp.md](touchdesigner/skills/touchdesigner-mcp/references/geometry-comp.md)
- [touchdesigner/skills/touchdesigner-mcp/references/glsl.md](touchdesigner/skills/touchdesigner-mcp/references/glsl.md)

</details>



## Purpose and Scope

The TouchDesigner plugin (`td`) integrates Hermes Agent with a running [TouchDesigner](https://derivative.ca) instance via 404.zero's **twozero** MCP server plugin [touchdesigner/README.md:7-10](). This document covers the plugin's manifest configuration, MCP transport layer, the `touchdesigner-mcp` skill execution lifecycle, and its reference subsystems covering GLSL shaders, audio-reactive node chains, 3D rendering scenes, DAT event scripting, and animation drivers.

---

## 1. Plugin Manifest and MCP Server Binding

The plugin is packaged as a portable Agent Plugins v1 bundle containing a metadata manifest (`plugin.json`), an MCP endpoint configuration (`mcp.json`), and a workflow skill bundle [touchdesigner/README.md:11-19]().

### Manifest Configuration (`plugin.json`)
The plugin defines its manifest name as `td` rather than `touchdesigner` [touchdesigner/README.md:24](). This short identifier ensures that generated tool names (such as `mcp__agent_plugin_td_<hash>__td__td_screen_point_to_global`) remain under the 64-character function-name limit imposed by OpenAI-compatible and Bedrock wire formats [touchdesigner/README.md:42-46]().

```json
{
  "name": "td",
  "version": "1.0.0",
  "description": "Drive a live TouchDesigner session through the twozero MCP server...",
  "keywords": ["touchdesigner", "twozero", "mcp", "creative-coding", "audio-reactive", "glsl"]
}
```
*Sources: [touchdesigner/plugin.json:1-22](), [touchdesigner/README.md:24-46]()*

### Streamable HTTP MCP Configuration (`mcp.json`)
Rather than requiring manual edits to `config.yaml`, the plugin registers its MCP server natively via `mcp.json` [touchdesigner/README.md:14-15]() using the `streamable-http` protocol pointing to the local twozero endpoint [touchdesigner/mcp.json:3-8]():

```json
{
  "mcpServers": {
    "td": {
      "type": "streamable-http",
      "url": "http://127.0.0.1:40404/mcp"
    }
  }
}
```
*Sources: [touchdesigner/mcp.json:1-9](), [touchdesigner/README.md:14-15]()*

---

## 2. The twozero MCP Transport and Runtime Architecture

The twozero plugin embeds an MCP server directly inside the running TouchDesigner process on `127.0.0.1:40404` [touchdesigner/README.md:7-9](). Because TouchDesigner runs exclusively on Windows and macOS, the standard localhost workflow requires a local graphical environment, though remote control is possible if the host forwards port `40404` [touchdesigner/skills/touchdesigner-mcp/SKILL.md:28-32]().

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        A["AgentGoal: 'BuildAudioReactiveVisual'"] --> B["HermesCore"]
    end
    subgraph "CodeEntitySpace"
        B --> C["mcp__agent_plugin_td__td__td_create_operator"]
        B --> D["mcp__agent_plugin_td__td__td_set_operator_pars"]
        B --> E["mcp__agent_plugin_td__td__td_execute_python"]
        C --> F["StreamableHTTPClient:127.0.0.1:40404/mcp"]
        D --> F
        E --> F
        F --> G["twozero.toxServer"]
        G --> H["TD_PythonRuntime"]
    end
    
    style A fill:none,stroke:#000,stroke-width:1px
    style B fill:none,stroke:#000,stroke-width:1px
    style C fill:none,stroke:#000,stroke-width:1px
    style D fill:none,stroke:#000,stroke-width:1px
    style E fill:none,stroke:#000,stroke-width:1px
    style F fill:none,stroke:#000,stroke-width:1px
    style G fill:none,stroke:#000,stroke-width:1px
    style H fill:none,stroke:#000,stroke-width:1px
```
*Sources: [touchdesigner/README.md:7-15](), [touchdesigner/skills/touchdesigner-mcp/SKILL.md:24-26]*

### Tool Safety Classification
The 36 tools exposed by twozero are divided into standard operational tools and sensitive opt-in categories [touchdesigner/README.md:52-57](). The agent is instructed to use sensitive tools only upon explicit user request:
- **Core Tools**: `td_create_operator`, `td_set_operator_pars`, `td_get_errors`, `td_get_par_info`, `td_get_hints` [touchdesigner/skills/touchdesigner-mcp/SKILL.md:14-21]()
- **Desktop Automation**: `td_input_execute`, `td_input_status`, `td_click_screen_point`, `td_get_screen_screenshot` (synthesize host OS mouse/keyboard events and capture whole screens) [touchdesigner/README.md:53-55]()
- **Admin & Dev Mode**: `td_project_quit`, `td_test_session` (exports transcripts to vendor hub), `td_dev_log` [touchdesigner/README.md:55-57]()

*Sources: [touchdesigner/README.md:50-59](), [touchdesigner/skills/touchdesigner-mcp/SKILL.md:52-61]()*

---

## 3. The `touchdesigner-mcp` Workflow Skill

The bundled skill `touchdesigner-mcp` provides rigid guardrails and procedural workflows for constructing procedural graphics, audio-reactive patches, and GLSL pipelines [touchdesigner/skills/touchdesigner-mcp/SKILL.md:1-21]().

### Critical Operational Rules
1. **Never guess parameter names**: Always call `td_get_par_info` for the operator type first, as parameters change across TouchDesigner versions [touchdesigner/skills/touchdesigner-mcp/SKILL.md:14-16]().
2. **Handle `tdAttributeError`**: If an attribute error fires, call `td_get_operator_info` on the failing node before proceeding [touchdesigner/skills/touchdesigner-mcp/SKILL.md:17-18]().
3. **Relative Pathing**: Never hardcode absolute paths in script callbacks; use `me.parent()` or `scriptOp.parent()` [touchdesigner/skills/touchdesigner-mcp/SKILL.md:18-19]().
4. **Separate Cleanup and Creation**: Destroying and recreating same-named nodes inside a single `td_execute_python` block causes invalid operator references. Split destruction and creation into distinct MCP calls [touchdesigner/skills/touchdesigner-mcp/SKILL.md:105-108]().

*Sources: [touchdesigner/skills/touchdesigner-mcp/SKILL.md:14-21](), [touchdesigner/skills/touchdesigner-mcp/SKILL.md:105-108]()*

---

## 4. Reference Subsystems

The skill includes over 20 reference guides. The primary technical domains are structured below.

### Audio-Reactive Pipelines
Audio band separation must utilize `audiofilterCHOP` combined with `analyzeCHOP` configured for RMS power rather than raw RMS [touchdesigner/skills/touchdesigner-mcp/references/audio-reactive.md:22-64]().

```mermaid
graph TD
    subgraph "AudioSignalProcessing"
        A["audiofileinCHOP:audio_in"] --> B["audiofilterCHOP:flt_low"]
        A --> C["audiofilterCHOP:flt_mid_hp"]
        C --> D["audiofilterCHOP:flt_mid_lp"]
        A --> E["audiofilterCHOP:flt_high"]
        B --> F["analyzeCHOP:rms_low"]
        D --> G["analyzeCHOP:rms_mid"]
        E --> H["analyzeCHOP:rms_high"]
        F --> I["lagCHOP:lag_low"]
        G --> J["lagCHOP:lag_mid"]
        H --> K["lagCHOP:lag_high"]
        I --> L["mathCHOP:scale_low"]
        J --> M["mathCHOP:scale_mid"]
        K --> N["mathCHOP:scale_high"]
        L --> O["limitCHOP:clamp_low"]
        M --> P["limitCHOP:clamp_mid"]
        N --> Q["limitCHOP:clamp_high"]
    end
    
    style A fill:none,stroke:#000,stroke-width:1px
    style B fill:none,stroke:#000,stroke-width:1px
    style C fill:none,stroke:#000,stroke-width:1px
    style D fill:none,stroke:#000,stroke-width:1px
    style E fill:none,stroke:#000,stroke-width:1px
    style F fill:none,stroke:#000,stroke-width:1px
    style G fill:none,stroke:#000,stroke-width:1px
    style H fill:none,stroke:#000,stroke-width:1px
    style I fill:none,stroke:#000,stroke-width:1px
    style J fill:none,stroke:#000,stroke-width:1px
    style K fill:none,stroke:#000,stroke-width:1px
    style L fill:none,stroke:#000,stroke-width:1px
    style M fill:none,stroke:#000,stroke-width:1px
    style N fill:none,stroke:#000,stroke-width:1px
    style O fill:none,stroke:#000,stroke-width:1px
    style P fill:none,stroke:#000,stroke-width:1px
    style Q fill:none,stroke:#000,stroke-width:1px
```
*Sources: [touchdesigner/skills/touchdesigner-mcp/references/audio-reactive.md:22-86]*

**Pitfall Warning**: Never use `lagCHOP` directly on spectrum output in timeslice mode; it expands sample counts and averages bins to near-zero (`1e-06`) [touchdesigner/skills/touchdesigner-mcp/references/audio-reactive.md:169-175]().

### 3D Scene Composition
A standard 3D scene requires geometry containers, PBR materials, lights, and a `renderTOP` [touchdesigner/skills/touchdesigner-mcp/references/3d-scene.md:7-25]().

| Operator Type | Role in Scene | Key Parameters |
|---|---|---|
| `geometryCOMP` | Holds 3D geometry (SOPs/POPs) | `material`, `instancing`, `instanceop` [touchdesigner/skills/touchdesigner-mcp/references/3d-scene.md:10](), [touchdesigner/skills/touchdesigner-mcp/references/geometry-comp.md:39-40]() |
| `pbrMAT` | Physically based shading | `basecolorr`, `metallic`, `roughness`, `normalmap` [touchdesigner/skills/touchdesigner-mcp/references/3d-scene.md:38-41](), [touchdesigner/skills/touchdesigner-mcp/references/3d-scene.md:172-176]() |
| `lightCOMP` | Illumination (Point, Spot, Area, Directional) | `lighttype`, `dimmer`, `shadowtype`, `shadowsize` [touchdesigner/skills/touchdesigner-mcp/references/3d-scene.md:52-55](), [touchdesigner/skills/touchdesigner-mcp/references/3d-scene.md:120-121]() |
| `renderTOP` | Rasterizes 3D scene into 2D texture | `camera`, `geometry`, `lights`, `resolutionw` [touchdesigner/skills/touchdesigner-mcp/references/3d-scene.md:58-64]() |

*Sources: [touchdesigner/skills/touchdesigner-mcp/references/3d-scene.md:7-124](), [touchdesigner/skills/touchdesigner-mcp/references/geometry-comp.md:39-44]*

### DAT Event Scripting
Event-driven callback scripts in TouchDesigner are managed via the Execute DAT family [touchdesigner/skills/touchdesigner-mcp/references/dat-scripting.md:9-21]().

| DAT Type | Event Trigger Source | Common Use Case |
|---|---|---|
| `chopExecuteDAT` | CHOP channel value changes / pulses | Audio beat triggers, threshold state machines [touchdesigner/skills/touchdesigner-mcp/references/dat-scripting.md:15]() |
| `datExecuteDAT` | DAT table cells or text modifications | Parsing web API responses from `webDAT` [touchdesigner/skills/touchdesigner-mcp/references/dat-scripting.md:16]() |
| `parameterExecuteDAT` | Operator parameter value changes or pulses | Custom UI button actions, parameter synchronization [touchdesigner/skills/touchdesigner-mcp/references/dat-scripting.md:17]() |
| `panelExecuteDAT` | Panel COMP user interface interactions | Button clicks, slider dragging [touchdesigner/skills/touchdesigner-mcp/references/dat-scripting.md:18]() |
| `opExecuteDAT` | Operator lifecycle (create, destroy, rename) | Scaffolding downstream `nullTOP` nodes automatically [touchdesigner/skills/touchdesigner-mcp/references/dat-scripting.md:19]() |

*Sources: [touchdesigner/skills/touchdesigner-mcp/references/dat-scripting.md:9-21]()*

### GLSL Shaders and Uniform Mapping
GLSL operators bind parameters to uniform variables through designated prefix properties (`vec0name`, `vec0valuex`) [touchdesigner/skills/touchdesigner-mcp/references/glsl.md:3-10]().

```python
glsl_op.par.vec0name = 'uTime'
glsl_op.par.vec0valuex.mode = ParMode.EXPRESSION
glsl_op.par.vec0valuex.expr = 'absTime.seconds'
```
*Sources: [touchdesigner/skills/touchdesigner-mcp/references/glsl.md:14-18]*

Within fragment shaders, output color must be passed through `TDOutputSwizzle` to maintain proper color space handling [touchdesigner/skills/touchdesigner-mcp/references/glsl.md:66-67]():
```glsl
out vec4 fragColor;
void main() {
    vec4 color = texture(sTD2DInputs[0], vUV.st);
    fragColor = TDOutputSwizzle(color);
}
```
*Sources: [touchdesigner/skills/touchdesigner-mcp/references/glsl.md:83-88]()*

---
Sources:
- `touchdesigner/README.md`
- `touchdesigner/plugin.json`
- `touchdesigner/mcp.json`
- `touchdesigner/skills/touchdesigner-mcp/SKILL.md`
- `touchdesigner/skills/touchdesigner-mcp/references/external-data.md`
- `touchdesigner/skills/touchdesigner-mcp/references/3d-scene.md`
- `touchdesigner/skills/touchdesigner-mcp/references/audio-reactive.md`
- `touchdesigner/skills/touchdesigner-mcp/references/geometry-comp.md`
- `touchdesigner/skills/touchdesigner-mcp/references/dat-scripting.md`
- `touchdesigner/skills/touchdesigner-mcp/references/animation.md`
- `touchdesigner/skills/touchdesigner-mcp/references/glsl.md`

---

# Page: Sandboxing and Execution Backends

# Sandboxing and Execution Backends

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [assets/singularity.jpg](assets/singularity.jpg)
- [bubblewrap/README.md](bubblewrap/README.md)
- [bubblewrap/home.py](bubblewrap/home.py)
- [bubblewrap/tests/test_bubblewrap_home.py](bubblewrap/tests/test_bubblewrap_home.py)
- [bubblewrap/tests/test_bubblewrap_home_sandbox.py](bubblewrap/tests/test_bubblewrap_home_sandbox.py)
- [bubblewrap/tests/test_bubblewrap_secrets.py](bubblewrap/tests/test_bubblewrap_secrets.py)
- [singularity/.gitignore](singularity/.gitignore)
- [singularity/LICENSE](singularity/LICENSE)
- [singularity/README.md](singularity/README.md)
- [singularity/__init__.py](singularity/__init__.py)
- [singularity/plugin.yaml](singularity/plugin.yaml)
- [singularity/provider.py](singularity/provider.py)
- [singularity/pyproject.toml](singularity/pyproject.toml)
- [singularity/pytest.ini](singularity/pytest.ini)
- [singularity/singularity_env.py](singularity/singularity_env.py)

</details>



## Purpose and Scope

This page provides a high-level overview of the terminal execution backends in Hermes Agent: `bubblewrap` and `singularity`. These backends alter where and how Hermes runs terminal and code execution commands, balancing local performance with security isolation [bubblewrap/README.md:7-12](), [singularity/README.md:7-10](). 

For deep technical details, implementation specifics, and test suites, refer to the child pages:
- [Bubblewrap Backend](#4.1)
- [Singularity/Apptainer Backend](#4.2)

```mermaid
graph TD
    A["User Command Request"] --> B{"Selected Backend"}
    B -->|"terminal.backend: bubblewrap"| C["BubblewrapEnvironment\n bubblewrap/README.md:7"]
    B -->|"terminal.backend: singularity"| D["SingularityEnvironment\n singularity/singularity_env.py:1"]
    
    C --> E["Host Filesystem (Read-Only)\n + Private Namespaces\n bubblewrap/README.md:55-63"]
    D --> F["Apptainer/Singularity Container\n + Writable Overlays\n singularity/README.md:11-17"]

    sub-title["Backend Architecture Bridge"]
```
Sources: `bubblewrap/README.md:7-12`, `bubblewrap/README.md:55-63`, `singularity/README.md:7-17`, `singularity/singularity_env.py:1-9`

---

## 4.1 Bubblewrap Backend

The `bubblewrap` backend leverages the lightweight [bubblewrap](https://github.com/containers/bubblewrap) (`bwrap`) utility to execute commands inside unprivileged user namespaces on Linux systems [bubblewrap/README.md:7-16](). It provides strong isolation without requiring a container image or daemon, mounting the host filesystem read-only while masking sensitive home directory dot entries and credential stores [bubblewrap/README.md:9-12](), [bubblewrap/README.md:55-76]().

The backend uses pure configuration and argument builders located in `bubblewrap/home.py` and `bubblewrap/sandbox.py` to construct strict policies regarding allowed mounts, hidden token stores (`DENIED_HOME_PATHS`), and resource constraints (`prlimit`) [bubblewrap/home.py:1-43](), [bubblewrap/README.md:72-74](). If `bwrap` is missing or fails its runtime probe, the terminal tool gracefully enters a degraded mode [bubblewrap/README.md:30-36]().

For detailed coverage of sandbox argument construction, host bind policies (`binds.py`), home directory masking, secret hiding, profiles, and resource limits, see [Bubblewrap Backend](#4.1).

```mermaid
graph TD
    sub-title["Bubblewrap Policy Flow"]
    subgraph NaturalLanguage["Natural Language Space"]
        N1["Hide Sensitive Credentials"]
        N2["Allow Toolchains (.cargo, .nvm)"]
    end
    subgraph CodeSpace["Code Entity Space"]
        C1["DENIED_HOME_PATHS\nbubblewrap/home.py:24"]
        C2["ALLOWED_HOME_ENTRIES\nbubblewrap/home.py:147"]
        C3["resolve_allowlist()\nbubblewrap/home.py:92"]
        C1 --> C3
        C2 --> C3
    end
    N1 -.-> C1
    N2 -.-> C2
```
Sources: `bubblewrap/home.py:24-81`, `bubblewrap/home.py:91-116`, `bubblewrap/home.py:147-200`, `bubblewrap/README.md:82-118`

Sources: `bubblewrap/README.md:1-124`, `bubblewrap/home.py:1-208`

---

## 4.2 Singularity/Apptainer Backend

The `singularity` backend runs Hermes terminal, file, and code execution tools inside a [Singularity/Apptainer](https://apptainer.org) container [singularity/README.md:7-10](). Designed primarily for High-Performance Computing (HPC) clusters and shared multi-tenant environments where Docker daemons are unavailable, it operates entirely rootlessly using binaries like `apptainer` or `singularity` [singularity/README.md:9-13](), [singularity/provider.py:62-68]().

Managed via `SingularityProvider` and `SingularityEnvironment`, the backend applies hardening flags such as `--containall` and `--no-home`, manages SIF image caches, and supports persistent writable overlays per session (`terminal.container_persistent`) [singularity/provider.py:62-136](), [singularity/singularity_env.py:1-10](), [singularity/README.md:11-17]().

For comprehensive documentation on rootless execution, environment preflight checks, disk usage warnings, and HPC overlays, see [Singularity/Apptainer Backend](#4.2).

Sources: `singularity/provider.py:1-137`, `singularity/singularity_env.py:1-100`, `singularity/README.md:1-70`

---

# Page: Bubblewrap Backend

# Bubblewrap Backend

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [bubblewrap/README.md](bubblewrap/README.md)
- [bubblewrap/__init__.py](bubblewrap/__init__.py)
- [bubblewrap/binds.py](bubblewrap/binds.py)
- [bubblewrap/home.py](bubblewrap/home.py)
- [bubblewrap/plugin.yaml](bubblewrap/plugin.yaml)
- [bubblewrap/pyproject.toml](bubblewrap/pyproject.toml)
- [bubblewrap/sandbox.py](bubblewrap/sandbox.py)
- [bubblewrap/tests/test_bubblewrap_args.py](bubblewrap/tests/test_bubblewrap_args.py)
- [bubblewrap/tests/test_bubblewrap_classification.py](bubblewrap/tests/test_bubblewrap_classification.py)
- [bubblewrap/tests/test_bubblewrap_environment.py](bubblewrap/tests/test_bubblewrap_environment.py)
- [bubblewrap/tests/test_bubblewrap_home.py](bubblewrap/tests/test_bubblewrap_home.py)
- [bubblewrap/tests/test_bubblewrap_home_sandbox.py](bubblewrap/tests/test_bubblewrap_home_sandbox.py)
- [bubblewrap/tests/test_bubblewrap_host_binds.py](bubblewrap/tests/test_bubblewrap_host_binds.py)
- [bubblewrap/tests/test_bubblewrap_integration.py](bubblewrap/tests/test_bubblewrap_integration.py)
- [bubblewrap/tests/test_bubblewrap_limits.py](bubblewrap/tests/test_bubblewrap_limits.py)
- [bubblewrap/tests/test_bubblewrap_probe.py](bubblewrap/tests/test_bubblewrap_probe.py)
- [bubblewrap/tests/test_bubblewrap_scratch.py](bubblewrap/tests/test_bubblewrap_scratch.py)
- [bubblewrap/tests/test_bubblewrap_secrets.py](bubblewrap/tests/test_bubblewrap_secrets.py)
- [bubblewrap/tests/test_bubblewrap_spawn.py](bubblewrap/tests/test_bubblewrap_spawn.py)
- [bubblewrap/tests/test_provider.py](bubblewrap/tests/test_provider.py)

</details>



The Bubblewrap backend (`bubblewrap`) runs every `terminal` and `execute_code` command inside an isolated [bubblewrap](https://github.com/containers/bubblewrap) (`bwrap`) sandbox on the host machine [bubblewrap/README.md:1-8](). It provides lightweight container-like isolation—mounting the host root read-only, masking sensitive home directory entries and credentials, unsharing process/network namespaces, and enforcing hard resource limits via `prlimit`—without requiring a daemon, image registry, or network round trip [bubblewrap/README.md:7-16]().

Sources: [bubblewrap/README.md:1-36](), [bubblewrap/__init__.py:1-12]()

---

## 1. Argument Construction and Execution Lifecycle (`sandbox.py`)

The sandbox environment is managed by `BubblewrapEnvironment` (subclassing `LocalEnvironment`) [bubblewrap/tests/test_bubblewrap_environment.py:81-83](), while argument construction is handled purely by `build_bwrap_args()` in `sandbox.py` [bubblewrap/sandbox.py:1-9](). The builder relies strictly on configuration settings and construction-time inputs, ensuring that command outputs or shell state snapshots never pollute mount declarations [bubblewrap/sandbox.py:1-9]().

The construction order of the `bwrap` argument vector follows a precise layering strategy where later mounts safely override earlier ones [bubblewrap/sandbox.py:10-60]():
1. **Namespace and Process Flags**: Unshares namespaces (`--unshare-all`, `--die-with-parent`, `--new-session`, `--unshare-cgroup-try`) [bubblewrap/tests/test_bubblewrap_args.py:33-36]().
2. **Base Mounts**: Mounts the host root read-only (`--ro-bind / /`), populates a fresh `/dev`, `/proc`, and a temporary `/tmp` [bubblewrap/tests/test_bubblewrap_args.py:34-40](). Masking applies to `/run/user/<uid>` and docker sockets [bubblewrap/sandbox.py:13-16]().
3. **Working Directory (`cwd`)**: Binds the initial working directory according to the active profile (read-write for workspace/network, read-only for restricted), using `--bind-try` or `--ro-bind-try` to gracefully handle host-deleted directories [bubblewrap/sandbox.py:16-19](), [bubblewrap/tests/test_bubblewrap_args.py:126-136]().
4. **Operator Binds**: Injects user-specified extra binds from settings, filtering out unsafe or hidden sources [bubblewrap/sandbox.py:20-21]().
5. **Ancestor Pins**: Protects parent directories of sensitive paths that reside within writable volumes by mounting them over themselves [bubblewrap/sandbox.py:21-25]().
6. **HOME Layout**: Enforces default-deny access for dot entries under `HOME` via `bubblewrap_home.home_layout_args()` [bubblewrap/sandbox.py:26-34]().
7. **Sensitive Overlays**: Masks credential stores and relocates `HERMES_HOME` [bubblewrap/sandbox.py:35-40]().
8. **Scratch and Trust Anchors**: Mounts the shared Hermes scratch directory and root CA bundles [bubblewrap/sandbox.py:41-46]().
9. **Profile Home**: Mounts `HERMES_HOME/home` read-write when `terminal.home_mode` is set to `profile` [bubblewrap/sandbox.py:47-54]().
10. **State Directory**: Mounts the environment-specific state directory read-write [bubblewrap/sandbox.py:55-58]().
11. **Execution Terminator**: Appends `--chdir` and `--` for the shell command payload [bubblewrap/sandbox.py:59-60]().

```mermaid
title "Natural Language to Code Entity Space: Argv Construction Flow"
graph TD
    Config["BubblewrapConfigSettings"] --> Builder["sandbox.build_bwrap_args"]
    HomeConfig["home.pyDENIED_HOME_PATHS"] --> Builder
    BindConfig["binds.pyBindRefusal"] --> Builder
    
    Builder --> Namespace["sandbox.NamespaceFlagsUnshare"]
    Builder --> BaseMounts["sandbox.BaseMountsRoBind"]
    Builder --> CwdBind["sandbox.CwdBindTryPolicy"]
    Builder --> HomeLayout["bubblewrap_home.home_layout_args"]
    
    Namespace --> FinalArgv["BubblewrapEnvironment._wrap_popen_args"]
    BaseMounts --> FinalArgv
    CwdBind --> FinalArgv
    HomeLayout --> FinalArgv
```

Sources: [bubblewrap/sandbox.py:1-90](), [bubblewrap/tests/test_bubblewrap_args.py:30-168]()

---

## 2. Host Bind Policy (`binds.py`)

Extra host binds specified under `plugins.entries.bubblewrap.settings.binds` are evaluated against a security policy to prevent arbitrary host escalation [bubblewrap/README.md:48-48](), [bubblewrap/plugin.yaml:29-33](). 

The module `binds.py` validates bind configurations through functions like `bind_refusal()`, checking whether source paths conflict with hidden paths or sensitive system files [bubblewrap/sandbox.py:50-54](). 
- Sources that fall under a denied or sensitive path are dropped with a warning [bubblewrap/sandbox.py:50-54](), [bubblewrap/tests/test_bubblewrap_args.py:177-181]().
- Validated binds default to `readonly: true` unless explicitly overridden [bubblewrap/plugin.yaml:33-33]().
- Destination paths are resolved against real host paths at construction time to prevent path traversal issues caused by absolute symlinks [bubblewrap/sandbox.py:61-65]().

Sources: [bubblewrap/sandbox.py:50-65](), [bubblewrap/plugin.yaml:29-33](), [bubblewrap/tests/test_bubblewrap_args.py:169-181]()

---

## 3. Home-Directory Masking and Secret Hiding (`home.py`)

The home directory contains various tool configurations and credential stores whose exact file paths cannot be exhaustively enumerated [bubblewrap/README.md:82-86](). To counter this, `home.py` implements a default-deny policy for all dot entries under `HOME` [bubblewrap/home.py:1-12]().

### Denylist and Shipped Allowlist
- **`DENIED_HOME_PATHS`**: Explicitly targets credential stores such as `.ssh`, `.aws`, `.gnupg`, `.kube`, `.docker`, `.netrc`, `.npmrc`, `.config/gh`, and token files for Cargo, npm, UV, and Hugging Face [bubblewrap/home.py:24-81](). Dynamic paths from Hermes core's `agent.file_safety` module are appended at runtime [bubblewrap/home.py:88-102]().
- **`DEFAULT_DENY_DIRS`**: Restricts `.config`, `.local`, and `.local/share` so that only explicitly permitted child paths are visible [bubblewrap/home.py:138-142]().
- **`ALLOWED_HOME_ENTRIES`**: Shipped allowlist containing essential shell startup scripts (`.bashrc`, `.zshrc`), tool configuration files (`.gitconfig`), and common toolchain directories (`.cargo`, `.rustup`, `.nvm`, `.pyenv`) [bubblewrap/home.py:143-200]().

```mermaid
title "Home Directory Isolation and Allowlist Resolution"
graph TD
    UserHome["Host Home Directory"] --> TmpfsCover["bwrap --tmpfs over HOME"]
    
    TmpfsCover --> NonDot["Non-dot Entries Visible (~/projects, ~/bin)"]
    TmpfsCover --> AllowedDots["Allowed Dot Entries Read-Only (.gitconfig, .cargo)"]
    TmpfsCover --> DeniedCheck{"Path in DENIED_HOME_PATHS or file_safety?"}
    
    DeniedCheck -- Yes --> MaskSecret["Empty File or Tmpfs Overlay (Hidden)"]
    DeniedCheck -- No --> CheckAllowlist{"Matches ALLOWED_HOME_ENTRIES or home_allow?"}
    
    CheckAllowlist -- Yes --> MountRo["Read-Only Bindback"]
    CheckAllowlist -- No --> DropEntry["Hidden by Default-Deny Tmpfs"]
```

Sources: [bubblewrap/home.py:1-208](), [bubblewrap/tests/test_bubblewrap_home.py:33-115]()

---

## 4. Profiles and Isolation Models

The backend supports three distinct operational profiles configured via `plugins.entries.bubblewrap.settings.profile` [bubblewrap/README.md:44-44](), [bubblewrap/plugin.yaml:23-28]():

1. **`restricted`**: 
   - Working directory bound **read-only** (`--ro-bind-try`) [bubblewrap/tests/test_bubblewrap_args.py:126-136]().
   - Network namespace unshared (no network access) [bubblewrap/README.md:44-44](), [bubblewrap/tests/test_bubblewrap_args.py:112-119]().
2. **`workspace`**: 
   - Working directory bound **read-write** (`--bind-try`) [bubblewrap/tests/test_bubblewrap_args.py:126-136]().
   - Network namespace unshared (no network access) [bubblewrap/README.md:44-44](), [bubblewrap/tests/test_bubblewrap_args.py:112-119]().
3. **`network`** (Default): 
   - Working directory bound **read-write** (`--bind-try`) [bubblewrap/tests/test_bubblewrap_args.py:126-136]().
   - Host network shared (`--share-net`) [bubblewrap/tests/test_bubblewrap_args.py:112-119]().

Across all profiles, private `pid`, `ipc`, `uts`, `cgroup`, and `user` namespaces are unshared [bubblewrap/README.md:55-63](). Host agent sockets (`SSH_AUTH_SOCK`, `GPG_AGENT_INFO`, `DBUS_SESSION_BUS_ADDRESS`) are stripped from the environment [bubblewrap/README.md:67-70](), [bubblewrap/tests/test_bubblewrap_environment.py:135-146]().

Sources: [bubblewrap/README.md:44-77](), [bubblewrap/plugin.yaml:23-28](), [bubblewrap/tests/test_bubblewrap_args.py:108-147]()

---

## 5. Resource Limits and `prlimit`

Resource limits are applied prior to spawning `bwrap` using the `prlimit` utility from `util-linux` [bubblewrap/README.md:14-15](), [bubblewrap/sandbox.py:81-88](). This prevents unsafe Python pre-exec callbacks in threaded gateway processes [sandbox.py] [bubblewrap/sandbox.py:81-88]().

Configurable limit settings:
- **`memory_mb`**: Address space limit (`RLIMIT_AS`), configured via `plugins.entries.bubblewrap.settings.memory_mb` (defaults to `256` MB; `0` disables) [bubblewrap/README.md:45-45](), [bubblewrap/plugin.yaml:34-38]().
- **`cpu_seconds`**: CPU time limit (`RLIMIT_CPU`), configured via `plugins.entries.bubblewrap.settings.cpu_seconds` (defaults to `30` seconds; `0` disables) [bubblewrap/README.md:46-46](), [bubblewrap/plugin.yaml:39-43]().
- **`max_procs`**: Process/thread limit (`RLIMIT_NPROC`), configured via `plugins.entries.bubblewrap.settings.max_procs` (defaults to `256`; `0` disables) [bubblewrap/README.md:47-47](), [bubblewrap/plugin.yaml:44-48]().

Values exceeding inherited hard limits are automatically clamped in the parent process [bubblewrap/sandbox.py:86-88]().

Sources: [bubblewrap/README.md:45-47](), [bubblewrap/plugin.yaml:34-48](), [bubblewrap/sandbox.py:81-88]()

---

## 6. Probe, Requirements, and Degraded Mode

`BubblewrapProvider` implements preflight checks to guarantee system compatibility before executing sandboxed commands [bubblewrap/__init__.py:104-145]().

- **`is_available()`**: Verifies that the platform is Linux (`sys.platform.startswith("linux")`) and that both `bwrap` and `prlimit binaries` exist on `PATH` [bubblewrap/__init__.py:104-105]().
- **`check_requirements()` / `probe()`**: Executes a test namespace probe (`bwrap --unshare-user ...`) to ensure unprivileged user namespaces are permitted by the kernel [bubblewrap/__init__.py:107-126](), [bubblewrap/tests/test_bubblewrap_secrets.py:52-62](). On Ubuntu 24.04+, restricted apparmor profiles (`kernel.apparmor_restrict_unprivileged_userns`) may cause this probe to fail [bubblewrap/README.md:30-33]().
- **`doctor_checks()`**: Reports `bwrap` version status and runtime probe diagnostic results for `hermes doctor` [bubblewrap/__init__.py:127-144]().
- **Degraded Mode**: If `bwrap` is missing or the namespace probe fails, the terminal tool enters a degraded state or fails explicitly depending on configuration, ensuring commands never execute un-sandboxed [bubblewrap/README.md:35-37]().

Sources: [bubblewrap/README.md:30-37](), [bubblewrap/__init__.py:104-145](), [bubblewrap/tests/test_bubblewrap_secrets.py:52-67]()

---

# Page: Singularity/Apptainer Backend

# Singularity/Apptainer Backend

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [assets/singularity.jpg](assets/singularity.jpg)
- [singularity/.gitignore](singularity/.gitignore)
- [singularity/LICENSE](singularity/LICENSE)
- [singularity/README.md](singularity/README.md)
- [singularity/__init__.py](singularity/__init__.py)
- [singularity/plugin.yaml](singularity/plugin.yaml)
- [singularity/provider.py](singularity/provider.py)
- [singularity/pyproject.toml](singularity/pyproject.toml)
- [singularity/pytest.ini](singularity/pytest.ini)
- [singularity/singularity_env.py](singularity/singularity_env.py)
- [singularity/tests/test_provider.py](singularity/tests/test_provider.py)
- [singularity/tests/test_registry.py](singularity/tests/test_registry.py)
- [singularity/tests/test_singularity_environment.py](singularity/tests/test_singularity_environment.py)
- [singularity/tests/test_singularity_preflight.py](singularity/tests/test_singularity_preflight.py)

</details>



## Purpose and Scope

The Singularity/Apptainer backend plugin provides a containerized terminal execution environment for [Hermes Agent](https://github.com/NousResearch/hermes-agent) designed specifically for HPC clusters and shared multi-tenant machines where Docker daemon access is restricted or unavailable. Implemented across `singularity/provider.py` and `singularity/singularity_env.py`, this backend ensures rootless container execution, rigorous security hardening (`--containall`, `--no-home`), resource throttling (CPU/memory limits via Apptainer flags), and optional session persistence using writable scratch overlay directories.

---

## 1. Plugin Registration and Core Compatibility

The plugin entry point is defined in `singularity/__init__.py`. Because older versions of Hermes core bundled the Singularity backend directly under `tools/environments/singularity.py`, the plugin dynamically inspects the host Hermes core to avoid duplicate registrations.

* `_core_ships_singularity()`: Verifies whether core's `BaseEnvironment` base class package contains a built-in `singularity.py` file [singularity/__init__.py:20-28]().
* `register(ctx)`: If core ships the built-in implementation, the plugin remains dormant; otherwise, it registers `SingularityProvider` with the core terminal environment registry [singularity/__init__.py:30-35]().

```mermaid
graph TD
    A["register(ctx)"] --> B{"_core_ships_singularity()"}
    B -->|True| C["Log Info & Stay Inactive"]
    B -->|False| D["ctx.register_terminal_environment_provider(SingularityProvider)"]

    classDef default font-family:monospace;
```
*Sources: [singularity/__init__.py:20-36]*

---

## 2. Provider Architecture and Image Resolution

The `SingularityProvider` class inherits from `TerminalEnvironmentProvider` and acts as the factory and health-checker for the backend [singularity/provider.py:62-136](). It classifies itself as a remote, containerized environment supporting command streams while bypassing interactive container permission prompts (`skip_container_guards`).

### Key Functions and Image Handling

* `find_singularity_executable()`: Scans the host `PATH` for `apptainer` (preferred) or `singularity` [singularity/provider.py:18-20]().
* `configured_image()`: Resolves the target image from `terminal.singularity_image` in `config.yaml`, falling back to the `TERMINAL_SINGULARITY_IMAGE` environment variable or Hermes' default sandbox image [singularity/provider.py:35-44]().
* `as_apptainer_ref(image)`: Normalizes bare image references (e.g., `python:3.11`) into Apptainer registry URIs (`docker://python:3.11`), while preserving existing schemes, `.sif` file paths, and host sandbox directories [singularity/provider.py:47-54]().
* `resolve_image(image)`: Combines per-task execution overrides with `configured_image()` [singularity/provider.py:56-60]().

```mermaid
graph TD
    A["resolve_image(image)"] --> B{"image provided?"}
    B -->|Yes| C["as_apptainer_ref(image)"]
    B -->|No| D["configured_image()"]
    D --> E{"terminal.singularity_image set?"}
    E -->|Yes| F["Return config value"]
    E -->|No| G{"TERMINAL_SINGULARITY_IMAGE env?"}
    G -->|Yes| H["Return env value"]
    G -->|No| I["_default_image() (docker://...)"]

    classDef default font-family:monospace;
```
*Sources: [singularity/provider.py:18-60]*

---

## 3. Environment Preflight, Scratch Storage, and Limits

When `SingularityProvider.create_environment()` is invoked, it delegates container initialization to `SingularityEnvironment` [singularity/provider.py:126-136](). Before launching, it runs `check_disk_usage_warning()` to monitor scratch space consumption [singularity/provider.py:131]().

### Preflight and Storage Helpers

* `_ensure_singularity_available()`: Executes `[exe, "version"]` with a timeout to guarantee the binary is healthy [singularity/singularity_env.py:59-71]().
* `_get_scratch_dir()`: Resolves scratch storage. It honors `TERMINAL_SCRATCH_DIR`, falls back to a shared writable `/scratch/$USER/hermes-agent` HPC directory if available, or defaults to `{HERMES_HOME}/sandboxes/singularity` [singularity/singularity_env.py:82-95]().
* `check_disk_usage_warning()`: Recursively evaluates scratch disk utilization against `TERMINAL_DISK_WARNING_GB` (default 500GB) with a 5-minute cache TTL [singularity/singularity_env.py:116-148]().
* Scratch Sweep: Registers a process `atexit` hook (`_register_exit_sweep()`, `_sweep_scratch_dirs()`) to purge orphaned container scratch directories upon process termination [singularity/singularity_env.py:151-170]().

```mermaid
graph TD
    A["SingularityProvider.create_environment"] --> B["check_disk_usage_warning()"]
    B --> C["SingularityEnvironment(...)"]
    C --> D["_ensure_singularity_available()"]
    D --> E["_get_scratch_dir() / Scratch Setup"]
    E --> F["Spawn Container Process with Overlays & Limits"]

    classDef default font-family:monospace;
```
*Sources: [singularity/provider.py:126-136](), [singularity/singularity_env.py:59-170]*

---

## 4. Configuration and Settings Reference

Users configure the behavior of the Singularity backend via `config.yaml` or environment variables.

| Setting | Environment Variable | Default | Description |
| :--- | :--- | :--- | :--- |
| `terminal.singularity_image` | `TERMINAL_SINGULARITY_IMAGE` | `docker://nousresearch/hermes-sandbox:desktop` | Container image reference (`docker://`, `library://`, `.sif` path, or bare tag). |
| *None* | `TERMINAL_SCRATCH_DIR` | `/scratch/$USER/hermes-agent` (if `/scratch` writable) else `~/.hermes/sandboxes/singularity` | Directory for SIF image caches and session overlays. |
| *None* | `APPTAINER_CACHEDIR` | `<scratch>/.apptainer` | Apptainer build and pull cache directory. |
| *None* | `TERMINAL_DISK_WARNING_GB` | `500` | Advisory threshold in GB triggering warning logs during scratch scans. |
| `terminal.container_cpu` | *None* | `1` | CPU core allocation limit passed to Apptainer (`0` = unlimited). |
| `terminal.container_memory` | *None* | `5120` | Memory limit in MB passed to Apptainer (`0` = unlimited). |
| `terminal.container_persistent` | *None* | `true` | When `true`, maintains a writable overlay directory per session that survives until Hermes exits. |

*Sources: [singularity/README.md:38-60](), [singularity/plugin.yaml:1-16]*

---

# Page: Tool and Automation Plugins

# Tool and Automation Plugins

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [camofox/camofox_client.py](camofox/camofox_client.py)
- [camofox/camofox_policy.py](camofox/camofox_policy.py)
- [camofox/camofox_tools.py](camofox/camofox_tools.py)
- [camofox/tests/test_camofox_cookies.py](camofox/tests/test_camofox_cookies.py)
- [camofox/tests/test_camofox_sessions.py](camofox/tests/test_camofox_sessions.py)
- [camofox/tests/test_camofox_tools.py](camofox/tests/test_camofox_tools.py)
- [homeassistant/README.md](homeassistant/README.md)
- [homeassistant/plugin.yaml](homeassistant/plugin.yaml)
- [homeassistant/tests/test_homeassistant_tools.py](homeassistant/tests/test_homeassistant_tools.py)
- [homeassistant/tools.py](homeassistant/tools.py)
- [spotify/spotify_tools.py](spotify/spotify_tools.py)
- [spotify/tests/test_spotify_play.py](spotify/tests/test_spotify_play.py)
- [spotify/tests/test_spotify_playlists.py](spotify/tests/test_spotify_playlists.py)

</details>



This page provides a high-level overview of plugins that equip Hermes Agent with operational toolsets and automation integrations: browser automation (Camofox), smart home control (Home Assistant), media playback (Spotify), and advanced security scanning/reverse engineering (REA and Snyk).

As a parent page, this section summarizes the architectural role of each automation plugin. For in-depth technical details, schema definitions, and implementation specifics, refer to the individual child pages.

```mermaid
graph TD
    subgraph "Natural Language Space"
        A["User Agent Request"] --> B["Browse a web page"]
        A --> C["Turn on living room lights"]
        A --> D["Play a Spotify track"]
    end

    subgraph "Code Entity Space"
        B -->|Invokes| E["camofox_tools.py:browser_navigate()"]
        C -->|Invokes| F["homeassistant/tools.py:_handle_call_service()"]
        D -->|Invokes| G["spotify_spotify_tools.py:_handle_spotify_playback()"]
    end

    style A fill:none
    style B fill:none
    style C fill:none
    style D fill:none
    style E fill:none
    style F fill:none
    style G fill:none

    Sources: [camofox/camofox_tools.py:151-157](), [homeassistant/tools.py:3-5](), [spotify/spotify_tools.py:1-6]()
```

---

## 5.1 Camofox Browser Automation

The Camofox plugin integrates browser-based automation tools into Hermes using a self-hosted Node.js server wrapping Camoufox (a Firefox fork with fingerprint spoofing). It exposes standard browsing primitives (`browser_*`) mapped through a REST interface [camofox/camofox_tools.py:1-5, camofox/camofox_client.py:1-6].

For details, see [Camofox Browser Automation](#5.1).

Sources: [camofox/camofox_tools.py:1-5](), [camofox/camofox_client.py:1-6]()

---

## 5.2 Home Assistant

The Home Assistant plugin provides smart home control through both a gateway platform adapter and a REST API toolset (`ha_list_entities`, `ha_get_state`, `ha_list_services`, `ha_call_service`) [homeassistant/tools.py:1-19, homeassistant/plugin.yaml:1-21]. It supports event-bus subscription, WebSocket area registry integration, and robust operator allow/deny list filters [homeassistant/tools.py:70-111, homeassistant/plugin.yaml:1-15].

For details, see [Home Assistant](#5.2).

Sources: [homeassistant/tools.py:1-19](), [homeassistant/plugin.yaml:1-21]()

---

## 5.3 Spotify

The Spotify plugin equips Hermes with media control tools via a Web API wrapper (`spotify_client.py`) and a set of seven `spotify_*` tools managed in `spotify_tools.py` [spotify/spotify_tools.py:1-6]. It features Loopback PKCE authentication (`spotify_auth.py`) and command-line support through the Hermes CLI [spotify/spotify_tools.py:1-17].

For details, see [Spotify](#5.3).

Sources: [spotify/spotify_tools.py:1-6]()

---

## 5.4 REA and Snyk Security Skills

This category groups Model Context Protocol (MCP) server packages combined with operational skill sets designed for security scanning and reverse engineering tasks. This includes plugins like `reverse-engineer-anything`, `crash-triage`, and Snyk-based vulnerability auditing.

For details, see [REA and Snyk Security Skills](#5.4).

---

```mermaid
graph TD
    subgraph "Automation Plugins Ecosystem"
        P1["camofox"] -->|Provides| T1["browser_* tools"]
        P2["homeassistant"] -->|Provides| T2["ha_* tools & gateway"]
        P3["spotify"] -->|Provides| T3["spotify_* tools"]
        P4["security-skills"] -->|Provides| T4["MCP Server & Skills"]
    end

    style P1 fill:none
    style P2 fill:none
    style P3 fill:none
    style P4 fill:none
    style T1 fill:none
    style T2 fill:none
    style T3 fill:none
    style T4 fill:none

    Sources: [camofox/camofox_tools.py:1-5](), [homeassistant/plugin.yaml:1-22](), [spotify/spotify_tools.py:1-6]()
```

---

# Page: Camofox Browser Automation

# Camofox Browser Automation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [camofox/LICENSE](camofox/LICENSE)
- [camofox/README.md](camofox/README.md)
- [camofox/__init__.py](camofox/__init__.py)
- [camofox/camofox_cli.py](camofox/camofox_cli.py)
- [camofox/camofox_client.py](camofox/camofox_client.py)
- [camofox/camofox_policy.py](camofox/camofox_policy.py)
- [camofox/camofox_schemas.py](camofox/camofox_schemas.py)
- [camofox/camofox_tools.py](camofox/camofox_tools.py)
- [camofox/plugin.yaml](camofox/plugin.yaml)
- [camofox/pyproject.toml](camofox/pyproject.toml)
- [camofox/pytest.ini](camofox/pytest.ini)
- [camofox/tests/test_camofox_cli.py](camofox/tests/test_camofox_cli.py)
- [camofox/tests/test_camofox_client.py](camofox/tests/test_camofox_client.py)
- [camofox/tests/test_camofox_cookies.py](camofox/tests/test_camofox_cookies.py)
- [camofox/tests/test_camofox_sessions.py](camofox/tests/test_camofox_sessions.py)
- [camofox/tests/test_camofox_tools.py](camofox/tests/test_camofox_tools.py)
- [camofox/tests/test_plugin_registration.py](camofox/tests/test_plugin_registration.py)

</details>



## Purpose and Scope

The **Camofox Browser Automation** plugin (`camofox`) integrates Hermes Agent with a self-hosted `camofox-browser` Node.js server [camofox/README.md:7-9](). Camofox wraps Camoufox—a specialized Firefox fork featuring C++-level fingerprint spoofing [camofox/README.md:7-8]()—allowing Hermes to browse the web using a localized, anti-detection browser instance without cloud dependencies [camofox/README.md:8-9](). 

This documentation covers the internal implementation of the plugin, including the REST/session management layer (`camofox_client.py`), browser tool definitions and executors (`camofox_tools.py`), security policies, snapshot truncation (`camofox_policy.py`), tool schemas (`camofox_schemas.py`), and lifecycle registration (`__init__.py`, `camofox_cli.py`).

---

## 1. Client and Session Management (`camofox_client.py`)

The client module handles configuration reading, environment/secret retrieval, identity scoping, and HTTP interaction with the remote Camofox Node.js server [camofox/camofox_client.py:1-12]().

### Configuration and Secret Scope
Configurations are read per-call via active profile scopes. `CAMOFOX_*` variables are retrieved using `agent.secret_scope.get_secret` (falling back to process environment variables), while `browser.camofox.*` parameters are parsed from the profile's `config.yaml` [camofox/camofox_client.py:7-10]().

*   `CAMOFOX_URL`: Target URL of the Camofox control server (`get_camofox_url()`) [camofox/camofox_client.py:44-46]().
*   `CAMOFOX_API_KEY`: Bearer token used for authenticated administrative routes like cookie imports (`_auth_headers()`) [camofox/camofox_client.py:49-53]().
*   `browser.command_timeout`: Execution timeout flooring at 5 seconds, defaulting to 30 seconds (`get_command_timeout()`) [camofox/camofox_client.py:65-74]().

### Session and Identity Scoping
Tab sessions are isolated per profile and task to prevent cross-profile data leakage in multiplexed server environments. Sessions are keyed by `(hermes_home_key(), task_id)` [camofox/camofox_client.py:10-11]().

```
+------------------------------------------------------------+
| Natural Language Space: Agent Prompt / Task                |
+------------------------------------------------------------+
                           |
                           v
+------------------------------------------------------------+
| Code Entity Space: camofox_tools.py                        |
| - browser_navigate(url, task_id)                           |
| - _with_task_session(task_id)                              |
+------------------------------------------------------------+
                           |
                           v
+------------------------------------------------------------+
| Code Entity Space: camofox_client.py                       |
| - get_camofox_identity(task_id)                            |
| - get_session(task_id)                                     |
+------------------------------------------------------------+
                           |
                           v
+------------------------------------------------------------+
| Remote REST API: camofox-browser server (/tabs, /navigate) |
+------------------------------------------------------------+
```

*Diagram 1: Natural Language Execution Flow to Code Entities.*

Sources: `camofox/camofox_client.py:1-12](), [camofox/camofox_tools.py:1-63]()`.

*   **Ephemeral Identities**: Created with random `userId` values (`hermes_<uuid>`) when managed persistence is disabled [camofox/camofox_sessions.py:13-18]().
*   **Managed Persistence**: When `browser.camofox.managed_persistence` is enabled, a deterministic profile-scoped `userId` is derived from the profile path using `uuid.NAMESPACE_URL`, ensuring login states survive restarts [camofox/camofox_client.py:105-112](), [camofox/tests/test_camofox_sessions.py:20-29]().

### Loopback URL Rewriting for Docker
When running Camofox inside Docker while Hermes runs on the host (or vice versa), loopback addresses (`127.0.0.1`, `localhost`, `::1`) targeted inside page navigation must be rewritten to point at the host alias (e.g., `host.docker.internal`) [camofox/camofox_client.py:139-159](), [camofox/README.md:75-90]().

Sources: `camofox/camofox_client.py:1-377](), [camofox/README.md:1-205]()`.

---

## 2. Browser Tool Suite and Handlers (`camofox_tools.py`)

The `camofox_tools` module implements the complete `browser_*` toolset expected by agent skills [camofox/camofox_tools.py:1-5](), mapping them directly onto Camofox REST primitives.

| Tool Name | Description / Role | Corresponding Schema |
| :--- | :--- | :--- |
| `browser_navigate` | Opens a URL, initializes tab sessions, returns compact accessibility snapshot and page title. | `s.BROWSER_NAVIGATE` [camofox/camofox_schemas.py:10-23]() |
| `browser_snapshot` | Fetches the current page accessibility tree with interactive element refs (`@e1`, `@e2`). | `s.BROWSER_SNAPSHOT` [camofox/camofox_schemas.py:25-29]() |
| `browser_click` | Clicks an element via its reference ID. | `s.BROWSER_CLICK` [camofox/camofox_schemas.py:31-44]() |
| `browser_type` | Clears and inputs text into an element identified by its ref ID. | `s.BROWSER_TYPE` [camofox/camofox_schemas.py:46-62]() |
| `browser_scroll` | Scrolls the viewport up or down. | `s.BROWSER_SCROLL` [camofox/camofox_schemas.py:64-76]() |
| `browser_back` | Navigates backward in browser history. | `s.BROWSER_BACK` [camofox/camofox_schemas.py:78-82]() |
| `browser_press` | Triggers keyboard key presses (e.g., `Enter`, `Tab`). | `s.BROWSER_PRESS` [camofox/camofox_schemas.py:84-97]() |
| `browser_get_images` | Returns image URLs and alt text from the active page. | `s.BROWSER_GET_IMAGES` [camofox/camofox_schemas.py:99-103]() |
| `browser_vision` | Takes a screenshot and queries an auxiliary vision model (`VISION_TASK`). | `s.BROWSER_VISION` [camofox/camofox_schemas.py:105-118]() |
| `browser_console` | Evaluates JavaScript expressions in the active page context. | `s.BROWSER_CONSOLE` [camofox/camofox_schemas.py:120-133]() |
| `browser_import_cookies` | Imports Netscape-formatted `cookies.txt` data into the session profile. | `s.BROWSER_IMPORT_COOKIES` [camofox/camofox_schemas.py:135-157]() |

### Tab Resilience and Re-syncing
If the Camofox server reaps idle tabs or restarts (returning HTTP `404` or `410`), wrapper functions like `_run_on_tab()` automatically catch the exception, re-initialize the session, and notify the agent [camofox/camofox_tools.py:88-105]() via descriptive errors (`_TAB_GONE_ERROR`, `_TAB_CHANGED_ERROR`) [camofox/camofox_tools.py:78-81]().

Sources: `camofox/camofox_tools.py:1-512](), [camofox/camofox_schemas.py:1-157]()`.

---

## 3. Safety Policy, Redaction, and Truncation (`camofox_policy.py`)

To prevent prompt injection leaks and context overflow, `camofox_policy` enforces security gates and output transformations [camofox/camofox_policy.py:1-17]().

```
+------------------------------------------------------------+
| Natural Language Space: Security Rules & Policy Enforcement|
+------------------------------------------------------------+
                           |
                           v
+------------------------------------------------------------+
| Code Entity Space: camofox_policy.py                       |
| - navigation_policy_error(url)                             |
| - redact_text(text) / redact_output(value)                 |
| - truncate_snapshot(snapshot, max_chars)                   |
+------------------------------------------------------------+
                           |
                           v
+------------------------------------------------------------+
| Underlying Core Validators:                                |
| - tools.url_safety.is_always_blocked_url                   |
| - tools.website_policy.check_website_access                |
| - agent.redact.redact_sensitive_text                       |
+------------------------------------------------------------+
```

*Diagram 2: Policy Validation and Redaction Architecture.*

Sources: `camofox/camofox_policy.py:1-263]()`.

### Navigation Guardrails
Before any URL is sent to the browser backend, `navigation_policy_error(url)` performs strict validation:
1. **Secret URL Detection**: Refuses URLs embedding keys, tokens, or matching internal prefix patterns (`_secret_url_error`) [camofox/camofox_policy.py:91-97]().
2. **Cloud Metadata Protection**: Blocks requests targeting cloud instance metadata endpoints via `is_always_blocked_url(url)` [camofox/camofox_policy.py:112-113]().
3. **Website Blocklist**: Consults `check_website_access(url)` against user-configured blocklists (`security.website_blocklist`) [camofox/camofox_policy.py:114-117]().

### Snapshot Truncation and Redaction
*   **Redaction**: Accessibility trees and page inputs containing sensitive values pass through `redact_text()` and `redact_output()`, invoking core's `redact_sensitive_text(..., force=True)` [camofox/camofox_policy.py:53-70]().
*   **Snapshot Threshold**: Snapshots exceeding `DEFAULT_SNAPSHOT_THRESHOLD` (15,000 characters) are truncated at line boundaries using `truncate_snapshot()`, storing the complete raw tree in the local agent cache for retrieval via `read_file` [camofox/camofox_tools.py:47-56](), [camofox/camofox_policy.py:32]().

Sources: `camofox/camofox_policy.py:1-263](), [camofox/camofox_tools.py:43-56]().

---

## 4. Registration and CLI Commands (`__init__.py`, `camofox_cli.py`)

### Plugin Registration (`register`)
The entrypoint `register(ctx)` verifies whether the running Hermes core bundles its own native Camofox backend (`core_bundles_camofox()`). If built-in support exists, the plugin remains dormant to prevent tool collisions; otherwise, it registers all tools, hooks, and CLI interfaces [camofox/__init__.py:24-41]().

```python
# camofox/__init__.py structure summary
def register(ctx) -> None:
    if core_bundles_camofox():
        logger.info("camofox plugin inactive...")
        return
    # Registers auxiliary vision task, tools, session hooks, and CLI
```

Sources: `camofox/__init__.py:33-88](), [camofox/tests/test_plugin_registration.py:36-129]().

### Lifecycle Hooks
*   `on_session_end`: Automatically cleans up task resources upon turn completion unless headed mode (`browser.headed: true`) is active [camofox/__init__.py:74-76]().
*   `on_session_finalize`: Guarantees terminal session cleanup when a conversation concludes or resets [camofox/__init__.py:78-83]().

### CLI Command (`hermes camofox`)
Registered via `ctx.register_cli_command`, the `camofox` command-line utility provides two primary workflows:
*   `hermes camofox setup`: Prompts for and writes `CAMOFOX_URL` (and optional `CAMOFOX_API_KEY`) to the active profile's `.env` file [camofox/tests/test_camofox_cli.py:26-32]().
*   `hermes camofox status`: Verifies connectivity to the configured server, identity modes, health status, and VNC endpoints [camofox/tests/test_camofox_cli.py:13-18]().

Sources: `camofox/__init__.py:1-90](), [camofox/camofox_cli.py:1-50](), [camofox/tests/test_plugin_registration.py:1-137]().

---

# Page: Home Assistant

# Home Assistant

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [homeassistant/README.md](homeassistant/README.md)
- [homeassistant/__init__.py](homeassistant/__init__.py)
- [homeassistant/plugin.yaml](homeassistant/plugin.yaml)
- [homeassistant/pyproject.toml](homeassistant/pyproject.toml)
- [homeassistant/tests/test_homeassistant_tools.py](homeassistant/tests/test_homeassistant_tools.py)
- [homeassistant/tests/test_plugin_registration.py](homeassistant/tests/test_plugin_registration.py)
- [homeassistant/tools.py](homeassistant/tools.py)

</details>



## Purpose and Scope

The `homeassistant` plugin integrates Home Assistant into Hermes Agent as both a gateway platform adapter and a standalone toolset [homeassistant/plugin.yaml:8-15](), [homeassistant/README.md:7-16](). Formerly part of the Hermes Agent core [homeassistant/README.md:18](), it has been extracted into an official plugin [homeassistant/tools.py:7-9](). 

This page details the implementation of the `homeassistant` plugin, covering plugin registration and legacy core compatibility checks (`[homeassistant/__init__.py]()`), smart-home tool execution and operator filtering logic (`[homeassistant/tools.py]()`), the event-bus gateway platform (`[homeassistant/adapter.py]()`), and environmental configuration parameters (`[homeassistant/plugin.yaml]()`).

Sources: [homeassistant/plugin.yaml:1-15](), [homeassistant/README.md:1-22](), [homeassistant/__init__.py:1-10](), [homeassistant/tools.py:1-19]()

---

## Plugin Registration and Manifest Architecture

The plugin initializes via the entry point function `register(ctx)` defined in `[homeassistant/__init__.py:106-115]()`. Before registering any components, it executes `_core_ships_home_assistant()` to determine whether the running Hermes Agent core still bundles the legacy Home Assistant code [homeassistant/__init__.py:90-103]()`. If the core contains `tools.homeassistant_tool`, the plugin remains inert to prevent tool shadowing and adapter collisions [homeassistant/__init__.py:108-112](), [homeassistant/tests/test_plugin_registration.py:131-145]()`.

If core bundling is absent, `register(ctx)` registers the gateway platform via `ctx.register_platform()` and the toolset via `register_tools(ctx)` [homeassistant/__init__.py:113-114]()`.

```mermaid
graph TD
    A["Plugin Loader"] --> B["register(ctx)"[homeassistant/__init__.py:106]]
    B --> C["_core_ships_home_assistant()"[homeassistant/__init__.py:90]]
    C -- "Core Bundles HA" --> D["Log Info & Remain Inert"[homeassistant/__init__.py:110]]
    C -- "Core Extracted HA" --> E["_platform_kwargs()"[homeassistant/__init__.py:64]]
    E --> F["ctx.register_platform()"[homeassistant/__init__.py:113]]
    B --> G["register_tools(ctx)"[homeassistant/__init__.py:114]]
    G --> H["ctx.register_tool()"[homeassistant/tools.py:9]]
```
*Figure 1: Natural Language to Code Entity Mapping for Plugin Registration Workflow.*

Sources: [homeassistant/__init__.py:64-115](), [homeassistant/tests/test_plugin_registration.py:131-165]()

The platform entry configuration leverages `_platform_kwargs()` to supply connection checks, configuration validators, out-of-process standalone senders for cron delivery (`_standalone_send`), and optional fields depending on core capability [homeassistant/__init__.py:64-87]()`.

Sources: [homeassistant/__init__.py:34-88]()

---

## Smart Home Tools and Entity Filtering

The `homeassistant` toolset provides four core tools for interacting with Home Assistant's REST API: `ha_list_entities`, `ha_get_state`, `ha_list_services`, and `ha_call_service` [homeassistant/tools.py:1-9](). 

### Configuration and Invariant Enforcement

Authentication requires a Long-Lived Access Token (`HASS_TOKEN`), while the instance endpoint is configured via `HASS_URL` (defaulting to `http://homeassistant.local:8123`) [homeassistant/tools.py:4-5](), [homeassistant/tools.py:64-67]()`. `url_scheme_problem(url)` validates that the base URL includes an explicit `http://` or `https://` scheme to prevent opaque `aiohttp` errors [homeassistant/tools.py:40-52]()`.

```mermaid
graph TD
    A["Tool Invocation Request"] --> B["_get_config()"[homeassistant/tools.py:62]]
    B --> C["url_scheme_problem(hass_url)"[homeassistant/tools.py:40]]
    C -- "Missing Scheme" --> D["Raise ValueError"[homeassistant/tools.py:65]]
    C -- "Valid Scheme" --> E["_get_entity_filter_config()"[homeassistant/tools.py:70]]
    E --> F["_entity_matches(entity_id)"[homeassistant/tools.py:120]]
    F -- "Denied by Denylist / Outside Allowlist" --> G["Refuse Tool Execution"[homeassistant/tools.py:13-14]]
    F -- "Passed Filters" --> H["Execute REST API Request"[homeassistant/tools.py:3]]
```
*Figure 2: Natural Language to Code Entity Mapping for Tool Guardrails and Filtering.*

Sources: [homeassistant/tools.py:1-112]()

### Operator Allowlist and Denylist Filtering

Operators can constrain tool exposure without code modifications using `HASS_ENTITY_DENYLIST`, `HASS_ENTITY_ALLOWLIST`, and `HASS_MAX_ENTITIES` [homeassistant/tools.py:11-19](), [homeassistant/tools.py:70-111]()`. 

- **Denylist (`HASS_ENTITY_DENYLIST`)**: Comma-separated entity ID prefixes or shell-style globs that are unconditionally hidden from `ha_list_entities` and rejected by `ha_get_state` and `ha_call_service` [homeassistant/tools.py:73-80](). The denylist acts as a final veto [homeassistant/tools.py:80]().
- **Allowlist (`HASS_ENTITY_ALLOWLIST`)**: When non-specified, restricts listing, reading, and control operations strictly to matching entities [homeassistant/tools.py:81-82]().
- **Entity Matching (`_entity_matches`)**: Evaluates exact string matches, family-prefix matches (where `.` and `_` are treated interchangeably at boundaries, such as `office_thermostat_*` matching `office_thermostat.0_valve_position`), and shell-style globs via `fnmatch.fnmatch` [homeassistant/tools.py:120-151]()`.

Sources: [homeassistant/tools.py:70-156]()

---

## Gateway Platform and Event-Bus Integration

The `HomeAssistantAdapter` bridges Hermes Agent with Home Assistant by maintaining an active WebSocket connection to the instance's event bus [homeassistant/plugin.yaml:8-11](), [homeassistant/README.md:10-14]()`.

### Event Subscription and Cooldowns

- **Watch Parameters**: To prevent flooding the agent, the gateway requires operators to explicitly configure `watch_domains`, `watch_entities`, or `watch_all` under `platforms.homeassistant.extra` in `~/.hermes/config.yaml` [homeassistant/README.md:112-126]()`. Unconfigured adapters log a startup warning and drop all state changes [homeassistant/README.md:116-117]()`.
- **Trusted Inbound**: Inbound state-change events generated by the authenticated Home Assistant instance are marked with `trusted_inbound: True`, bypassing user permission prompts [homeassistant/__init__.py:38-41]()`.
- **Persistent Notifications**: Agent replies are dispatched back to Home Assistant as persistent notifications titled "Hermes Agent" [homeassistant/README.md:11-12]()`.
- **Cron Delivery**: Out-of-process cron jobs targeting `deliver=homeassistant` invoke `_standalone_send` to deliver messages directly through the target's Home Assistant notify service (`notify.<target>`) [homeassistant/__init__.py:74](), [homeassistant/README.md:13-14]()`.

Sources: [homeassistant/README.md:10-14](), [homeassistant/__init__.py:38-47](), [homeassistant/__init__.py:74]()

---

## Package Metadata and Dependencies

The plugin packages metadata, runtime constraints, and dependencies via `pyproject.toml` and `plugin.yaml`:

- **Python Version**: Requires Python `>=3.11` [homeassistant/pyproject.toml:8]() and Hermes Agent `>=0.21.5` [homeassistant/plugin.yaml:16]()`.
- **Dependencies**: Pinned to `aiohttp>=3.9,<4` [homeassistant/pyproject.toml:9-11]()`.
- **Environment Variables**: Declares mandatory secret `HASS_TOKEN` and optional variables `HASS_URL`, `HASS_HOME_CHANNEL`, `HASS_ENTITY_DENYLIST`, `HASS_ENTITY_ALLOWLIST`, and `HASS_MAX_ENTITIES` [homeassistant/plugin.yaml:23-48]()`.

Sources: [homeassistant/pyproject.toml:1-11](), [homeassistant/plugin.yaml:16-48]()

---

# Page: Spotify

# Spotify

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [spotify/.gitignore](spotify/.gitignore)
- [spotify/LICENSE](spotify/LICENSE)
- [spotify/README.md](spotify/README.md)
- [spotify/__init__.py](spotify/__init__.py)
- [spotify/plugin.yaml](spotify/plugin.yaml)
- [spotify/pyproject.toml](spotify/pyproject.toml)
- [spotify/pytest.ini](spotify/pytest.ini)
- [spotify/spotify_auth.py](spotify/spotify_auth.py)
- [spotify/spotify_cli.py](spotify/spotify_cli.py)
- [spotify/spotify_client.py](spotify/spotify_client.py)
- [spotify/spotify_tools.py](spotify/spotify_tools.py)
- [spotify/tests/test_loopback_https.py](spotify/tests/test_loopback_https.py)
- [spotify/tests/test_plugin_registration.py](spotify/tests/test_plugin_registration.py)
- [spotify/tests/test_spotify_auth.py](spotify/tests/test_spotify_auth.py)
- [spotify/tests/test_spotify_client.py](spotify/tests/test_spotify_client.py)
- [spotify/tests/test_spotify_play.py](spotify/tests/test_spotify_play.py)
- [spotify/tests/test_spotify_playlists.py](spotify/tests/test_spotify_playlists.py)

</details>



## Purpose and Scope

This page documents the official Spotify integration plugin for Hermes Agent. The plugin provides seven tools interacting with the Spotify Web API, an authenticated command-line interface (`hermes spotify`), a loopback PKCE authentication flow supporting both HTTP and HTTPS listeners, and a resilient HTTP client wrapper with automatic token refresh on expired sessions.

---

## 1. Loopback PKCE Authentication and TLS Relay (`spotify_auth.py`)

The authentication module implements a Proof Key for Code Exchange (PKCE) OAuth flow using a local loopback listener. Per Spotify specifications, plain HTTP is permitted on a loopback IP literal (`127.0.0.1`) [spotify/spotify_auth.py:28-34] (`DEFAULT_REDIRECT_URI = "http://127.0.0.1:43827/spotify/callback"`). However, if a user profile or registry enforces strict security policies rejecting HTTP endpoints, an optional HTTPS URI is supported [spotify/tests/test_loopback_https.py:1-7].

When configured with an HTTPS redirect URI, the loopback listener terminates TLS locally using a self-signed certificate generated for `127.0.0.1` [spotify/tests/test_loopback_https.py:4-6]. To prevent conflicts with global TLS certificate verification shims injected by libraries like `truststore`, `spotify_auth.py` isolates its server context by retrieving the underlying standard library `ssl.SSLContext` class [spotify/spotify_auth.py:126-141].

```mermaid
graph TD
    subgraph "Natural Language Space: CLI Login"
        A["User Login Command"] --> B["Build PKCE Challenge"]
        B --> C["Open System Browser"]
    end

    subgraph "Code Entity Space: Auth Module"
        C --> D["spotify_auth.py:login()"]
        D --> E["spotify_auth.py:_wait_for_callback()"]
        E --> F["spotify_auth.py:_loopback_tls_context()"]
        F --> G["auth_constants.py:StoreTokens"]
    end

    Sources: [spotify/spotify_auth.py:1-150](), [spotify/spotify_cli.py:1-34]()
```

### Sources
- [spotify/spotify_auth.py:1-150]()
- [spotify/spotify_cli.py:1-34]()
- [spotify/tests/test_loopback_https.py:1-142]()

---

## 2. Spotify Web API Wrapper (`spotify_client.py`)

The `SpotifyClient` class [spotify/spotify_client.py:32-35] handles HTTP communication with the Spotify Web API base URL (`https://api.spotify.com/v1`) [spotify/spotify_auth.py:27]. It provides request parameter cleanup, 401 retry interception, and structured error propagation.

### 401 Retry Mechanism
When an API request returns an HTTP `401 Unauthorized` status code, `SpotifyClient.request()` catches the response, invokes a forced credential refresh via `_resolve_runtime(force_refresh=True)`, and retries the exact HTTP call once [spotify/spotify_client.py:56-59]. If a second `401` occurs, it raises a `SpotifyAuthRequiredError` [spotify/spotify_client.py:114-138].

### Error Mapping and Normalization
Non-success responses (status codes $\ge 400$) are parsed to extract human-friendly error details from Spotify's standard payload format (`{"error": {"message": ...}}`) [spotify/spotify_client.py:88-99] and wrapped into `SpotifyAPIError` instances [spotify/spotify_client.py:21-28]. Helper functions such as `normalize_spotify_id()` and `normalize_spotify_uri()` ensure that raw IDs, `spotify:` URIs, and localized web player URLs (`https://open.spotify.com/...`) are safely normalized before query construction [spotify/spotify_client.py:128-168].

### Sources
- [spotify/spotify_client.py:1-167]()
- [spotify/spotify_auth.py:25-42]()

---

## 3. Toolset and Action Dispatch (`spotify_tools.py`)

The plugin registers seven tools defined in `plugin.yaml` [spotify/plugin.yaml:14-21]:
- `spotify_playback`: Play, pause, skip, seek, shuffle, repeat, volume, current state, recently played.
- `spotify_devices`: List Spotify Connect devices, transfer playback.
- `spotify_queue`: Read the queue, add to it.
- `spotify_search`: Search tracks, albums, artists, playlists, shows, episodes.
- `spotify_playlists`: List, read, create, edit playlists; add and remove items.
- `spotify_albums`: Album metadata and track lists.
- `spotify_library`: Saved tracks and albums: list, save, remove.

### Action Dispatcher Pattern
Each tool delegates incoming execution payloads to a dictionary dispatch table via the `_dispatcher()` higher-order function [spotify/spotify_tools.py:83-103]. Validation and parameter coercions run inside a protected boundary, returning structured `tool_error()` or `tool_result()` JSON strings [spotify/spotify_tools.py:12-16].

```mermaid
graph TD
    subgraph "Natural Language Space: Agent Tool Invocation"
        T1["Agent Calls Tool"] --> T2["spotify_tools.py:_dispatcher()"]
    end

    subgraph "Code Entity Space: Dispatch & Client"
        T2 --> T3["spotify_tools.py:_handle_spotify_playback()"]
        T3 --> T4["spotify_client.py:SpotifyClient.request()"]
        T4 --> T5["httpx.request()"]
        T5 --> T6["Spotify Web API Endpoints"]
    end

    Sources: [spotify/spotify_tools.py:83-104](), [spotify/spotify_client.py:47-55]()
```

### Playback Track-List Transformation
The playback tool implements a specialized handler `_pb_play_tracks()` for bare track listings. Because Spotify desktop clients may drop uncontexted track lists, the handler fetches the first track's album metadata via `/tracks/{id}`, initiates context playback starting at that track, and queues the remaining elements sequentially [spotify/spotify_tools.py:126-141].

### Sources
- [spotify/spotify_tools.py:1-160]()
- [spotify/plugin.yaml:14-21]()

---

## 4. CLI Surface (`spotify_cli.py`)

The command-line interface exposes authentication management commands under the `hermes spotify` namespace [spotify/spotify_cli.py:1-35].

| Command | Function | Description |
|---|---|---|
| `hermes spotify login` | `spotify_auth.login()` | Initiates PKCE browser login or headless authorization loopback. |
| `hermes spotify status` | `_status()` | Prints current authentication state, token expiration, scopes, and client ID. |
| `hermes spotify logout` | `_logout()` | Clears stored tokens from profile auth storage. |

### Sources
- [spotify/spotify_cli.py:1-34]()
- [spotify/spotify_auth.py:1-42]()

---

# Page: REA and Snyk Security Skills

# REA and Snyk Security Skills

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [accent-picker/README.md](accent-picker/README.md)
- [accent-picker/desktop/plugin.js](accent-picker/desktop/plugin.js)
- [accent-picker/package.json](accent-picker/package.json)
- [accent-picker/plugin.yaml](accent-picker/plugin.yaml)
- [assets/rea.jpg](assets/rea.jpg)
- [rea/LICENSE](rea/LICENSE)
- [rea/README.md](rea/README.md)
- [rea/mcp.json](rea/mcp.json)
- [rea/plugin.json](rea/plugin.json)
- [rea/skills/crash-triage/SKILL.md](rea/skills/crash-triage/SKILL.md)
- [rea/skills/crash-triage/scripts/core_mappings.py](rea/skills/crash-triage/scripts/core_mappings.py)
- [rea/skills/reverse-engineer-anything/SKILL.md](rea/skills/reverse-engineer-anything/SKILL.md)
- [rea/skills/reverse-engineer-anything/references/android-applications.md](rea/skills/reverse-engineer-anything/references/android-applications.md)
- [rea/skills/reverse-engineer-anything/references/connection-and-recovery.md](rea/skills/reverse-engineer-anything/references/connection-and-recovery.md)
- [rea/skills/reverse-engineer-anything/references/evidence-workflows.md](rea/skills/reverse-engineer-anything/references/evidence-workflows.md)
- [rea/skills/reverse-engineer-anything/references/javascript-applications.md](rea/skills/reverse-engineer-anything/references/javascript-applications.md)
- [rea/skills/reverse-engineer-anything/references/native-and-artifacts.md](rea/skills/reverse-engineer-anything/references/native-and-artifacts.md)
- [rea/skills/reverse-engineer-anything/references/runtime-observation.md](rea/skills/reverse-engineer-anything/references/runtime-observation.md)
- [snyk/.gitignore](snyk/.gitignore)
- [snyk/LICENSE](snyk/LICENSE)
- [snyk/README.md](snyk/README.md)
- [snyk/mcp.json](snyk/mcp.json)
- [snyk/plugin.json](snyk/plugin.json)
- [snyk/skills/snyk-security-scan/SKILL.md](snyk/skills/snyk-security-scan/SKILL.md)
- [snyk/skills/snyk-security-scan/references/tools.md](snyk/skills/snyk-security-scan/references/tools.md)

</details>



This page details the implementation, configuration, and workflows for two specialized tool-and-automation plugins in Hermes: the **REA (Reverse Engineer Anything)** plugin and the **Snyk Security** plugin. Both integrate complex external CLI engines and vendor-supplied Model Context Protocol (MCP) servers into Hermes via portable plugin manifests (`mcp.json`), accompanied by dedicated workflow skills that guide agentic tool usage, artifact routing, and recovery behaviors.

---

## 1. REA Plugin Architecture and MCP Integration

The REA plugin integrates [morluto/rea](https://github.com/morluto/rea) into Hermes, granting the agent over 200 reverse engineering tools (`mcp__rea__*`) covering native ELF/PE binaries, .NET assemblies, Electron/JavaScript bundles, Android packages, firmware images, and network/browser captures [rea/README.md:15-118]().

Because REA's input schemas and descriptions total approximately 800 KB, Hermes routes them through an on-demand tool search mechanism rather than exposing all 200+ tools in the model's active system prompt [rea/README.md:121-124]().

### Server Spawn and Environment Constraints
The MCP server configuration is defined statically in `rea/mcp.json`, spawning the pinned `rea-agents` package directly over stdio [rea/mcp.json:1-18](). Hermes explicitly passes required host environment variables, such as python environments for memory-mapped core analysis and ghidra startup timeouts [rea/mcp.json:12-16]().

```json
{
  "$schema": "https://agent-plugins.org/schemas/1.0.0/mcp.schema.json",
  "mcpServers": {
    "rea": {
      "type": "stdio",
      "command": "npx",
      "args": ["-y", "rea-agents@6.7.0", "mcp"],
      "env": {
        "REA_GHIDRA_STARTUP_TIMEOUT_MS": "900000",
        "REA_PWNTOOLS_PYTHON": "${REA_PWNTOOLS_PYTHON}"
      }
    }
  }
}
```
*[rea/mcp.json:1-18]*

Because Hermes filters arbitrary inherited environment variables for security, shell-exported variables like `GHIDRA_INSTALL_DIR` do not automatically reach the REA server unless explicitly mapped in the configuration or an explicit `mcp_servers.rea` override block [rea/README.md:59-81]().

Title: REA Natural Language to Code Execution Flow
```mermaid
graph TD
    UserQuery["User Prompt: 'Explain core crash in ./core'"] --> SkillResolution["Skill: crash-triage SKILL.md"]
    SkillResolution --> ToolBridge["Hermes Tool Search & Describe"]
    ToolBridge --> MCPClient["REA MCP Server Client (stdio)"]
    MCPClient --> NPXRunner["npx -y rea-agents@6.7.0 mcp"]
    NPXRunner --> CoreInspect["inspect_recorded_crash (REA Tool)"]
    NPXRunner --> CoreMappings["core_mappings.py (Python Script)"]
    
    subgraph CodeEntitySpace
        CoreMappings --> ReadElf64["read_elf64() in core_mappings.py"]
        CoreMappings --> NotesParser["notes() ELF Note Iterator"]
        CoreMappings --> EhFrame["function_ranges() .eh_frame_hdr Table"]
    end
```
Sources: [rea/README.md:15-36](), [rea/mcp.json:1-18](), [rea/skills/crash-triage/scripts/core_mappings.py:36-163]()

---

## 2. REA Workflow Skills: Reverse Engineering and Crash Triage

The plugin ships with two primary skills: `reverse-engineer-anything` and `crash-triage` [rea/README.md:21-36]().

### Target Routing and Evidence Workflows
The `reverse-engineer-anything` skill instructs the agent on selecting tools based on file types and keeping artifact evidence clean [rea/skills/reverse-engineer-anything/SKILL.md:38-107](). When handling large static structures or JSON logs, the agent relies on summary views and pagination rather than loading raw payloads into context [rea/skills/reverse-engineer-anything/SKILL.md:70-76]() [rea/skills/reverse-engineer-anything/references/evidence-workflows.md:1-13]().

### Crash Triage and Core Mappings (`core_mappings.py`)
The `crash-triage` skill processes Linux core dumps and stripped binaries to identify root causes without executing untrusted binaries [rea/skills/crash-triage/SKILL.md:3-16](). Since REA's `inspect_recorded_crash` returns raw ELF `NT_FILE` notes without decoding runtime addresses to module offsets, the bundled helper script `core_mappings.py` performs memory-mapped ELF64 parsing [rea/skills/crash-triage/scripts/core_mappings.py:2-38]().

Key functions within `core_mappings.py` include:
- `read_elf64(path)`: Memory-maps an ELF file using `mmap.mmap`, validates magic bytes (`\x7fELF`), and parses program headers (`PT_LOAD`) without duplicating large core payloads into RAM [rea/skills/crash-triage/scripts/core_mappings.py:36-51]().
- `notes(buf, pos, end)`: Iterates through raw ELF note headers, yielding note types, names, and description segments [rea/skills/crash-triage/scripts/core_mappings.py:54-63]().
- `function_ranges(data, phdrs)`: Extracts link-time function ranges directly from `.eh_frame_hdr` tables, which survive binary stripping to allow fallback symbol naming (`sub_<start>`) [rea/skills/crash-triage/scripts/core_mappings.py:128-163]().

Sources: [rea/skills/crash-triage/SKILL.md:3-89](), [rea/skills/crash-triage/scripts/core_mappings.py:36-163]()

---

## 3. Snyk Security Plugin Architecture

The Snyk plugin embeds Snyk's first-party MCP server (shipped natively inside the Snyk CLI) to scan code, dependencies, containers, Infrastructure as Code (IaC), and SBOMs [snyk/README.md:7-11]().

### Configuration and Naming Optimizations
Like REA, Snyk is bundled as a portable MCP package launched via `npx` [snyk/README.md:13-17](). The server key is explicitly designated as `sn` rather than `snyk` to prevent tool name overflow [snyk/README.md:56-62](). OpenAI-compatible wire formats cap function names at 64 characters; abbreviating the server namespace keeps long tool names like `mcp__agent_plugin_snyk_<hash>__sn__snyk_package_health_check` under the 64-character limit [snyk/README.md:56-62]().

Title: Snyk MCP Registration and Tool Routing
```mermaid
graph TD
    HermesCore["Hermes Agent Core"] --> PluginRegistry["Plugin Registry: snyk"]
    PluginRegistry --> MCPJson["mcp.json Server Config"]
    MCPJson --> SnykCLI["npx -y snyk@1.1306.0 mcp -t stdio"]
    
    subgraph CodeEntitySpace
        SnykCLI --> SnykCodeScan["snyk_code_scan (SAST)"]
        SnykCLI --> SnykScaScan["snyk_sca_scan (Dependencies)"]
        SnykCLI --> SnykContainerScan["snyk_container_scan (Containers)"]
        SnykCLI --> SnykiacScan["snyk_iac_scan (IaC)"]
    end

    SnykCodeScan --> NameMapping["Namespace Prefix: __sn__"]
    SnykScaScan --> NameMapping
    NameMapping --> WireFormat["64-Char Limit Enforcement"]
```
Sources: [snyk/README.md:8-62]()

---

## 4. Snyk Security Scan Skill and Operational Flows

The `snyk-security-scan` skill orchestrates authentication, folder trusts, targeted scanning, and remediation loops [snyk/skills/snyk-security-scan/SKILL.md:12-27]().

### Operational Workflows
1. **Authentication (`snyk_auth`)**: Opens an out-of-band browser login; tokens are stored inside the Snyk CLI's local configuration directory rather than Hermes configuration files [snyk/README.md:35-38]() [snyk/skills/snyk-security-scan/SKILL.md:49-50]().
2. **Path Resolution**: Requires absolute paths resolved via `pwd` prior to invocation, as relative paths fail scanner resolution [snyk/skills/snyk-security-scan/SKILL.md:51-52]().
3. **Folder Trust (`snyk_trust`)**: Grants explicit permission for Snyk to inspect target directories on user demand [snyk/README.md:72-73]() [snyk/skills/snyk-security-scan/SKILL.md:53-54]().
4. **Targeted Scanners**: 
   - Source code analysis (`snyk_code_scan`) requires directory scope to preserve data-flow context [snyk/skills/snyk-security-scan/SKILL.md:79-82]().
   - Python dependency analysis (`snyk_sca_scan`) mandates explicit `command: "python3"` parameters to correctly traverse virtual environments [snyk/skills/snyk-security-scan/SKILL.md:90-93]().

Sources: [snyk/README.md:35-74](), [snyk/skills/snyk-security-scan/SKILL.md:12-113]()

---

# Page: Gateway, Interop and Desktop Plugins

# Gateway, Interop and Desktop Plugins

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [assets/mcp-serve.jpg](assets/mcp-serve.jpg)
- [mcp-serve/.gitignore](mcp-serve/.gitignore)
- [mcp-serve/LICENSE](mcp-serve/LICENSE)
- [mcp-serve/README.md](mcp-serve/README.md)
- [mcp-serve/__init__.py](mcp-serve/__init__.py)
- [mcp-serve/bridge.py](mcp-serve/bridge.py)
- [mcp-serve/cli.py](mcp-serve/cli.py)
- [mcp-serve/hermes_tools.py](mcp-serve/hermes_tools.py)
- [mcp-serve/plugin.yaml](mcp-serve/plugin.yaml)
- [mcp-serve/pyproject.toml](mcp-serve/pyproject.toml)
- [memory-wiki/README.md](memory-wiki/README.md)
- [memory-wiki/desktop/plugin.js](memory-wiki/desktop/plugin.js)
- [memory-wiki/package-lock.json](memory-wiki/package-lock.json)
- [memory-wiki/package.json](memory-wiki/package.json)
- [memory-wiki/plugin.yaml](memory-wiki/plugin.yaml)
- [memory-wiki/tests/desktop-entry.mjs](memory-wiki/tests/desktop-entry.mjs)
- [memory-wiki/tests/desktop-sdk-shim.mjs](memory-wiki/tests/desktop-sdk-shim.mjs)
- [memory-wiki/tests/desktop.test.mjs](memory-wiki/tests/desktop.test.mjs)
- [xchat/README.md](xchat/README.md)
- [xchat/__init__.py](xchat/__init__.py)
- [xchat/adapter.py](xchat/adapter.py)
- [xchat/api.py](xchat/api.py)
- [xchat/cli.py](xchat/cli.py)
- [xchat/crypto.py](xchat/crypto.py)
- [xchat/plugin.yaml](xchat/plugin.yaml)
- [xchat/tests/test_xchat_adapter.py](xchat/tests/test_xchat_adapter.py)
- [xchat/tests/test_xchat_api.py](xchat/tests/test_xchat_api.py)
- [xchat/tests/test_xchat_cli.py](xchat/tests/test_xchat_cli.py)

</details>



This parent page provides an overview of plugins that extend Hermes' messaging surfaces, interoperability protocols, agent configuration importers, and Desktop/Dashboard user interfaces. These components bridge external platforms, foreign agent ecosystems, and user-facing controls directly into the Hermes execution and distribution architecture.

---

## 6.1 X Chat Gateway

The X Chat Gateway plugin connects the Hermes messaging gateway to X's end-to-end encrypted direct-message system. Cryptographic operations execute locally utilizing the official Chat XDK binding (`chatxdk`), ensuring that plaintext messages and conversation keys never cross the wire unencrypted. The adapter handles bounded event polling, per-conversation persistence cursors, mention gating in group chats, and cron-triggered notification delivery.

For deep technical details on the adapter loop, API client, local cryptography lifecycle, CLI setup wizard, and delivery settings, see [X Chat Gateway](#6.1).

```mermaid
graph TD
    subgraph "Natural Language Space"
        A["X Platform DMs"] --> B["Encrypted Event Stream"]
        B --> C["Local Adapter Loop"]
        C --> D["Chat XDK Decryption"]
    end

    subgraph "Code Entity Space"
        B --> E["XChatApi [xchat/api.py:64-359]"]
        C --> F["XChatAdapter [xchat/adapter.py:1-193]"]
        D --> G["XChatCrypto [xchat/crypto.py:93-369]"]
        F --> H["cli.py Setup Command [xchat/cli.py:93-134]"]
    end
```

**Sources:** `xchat/adapter.py:1-193]`, `xchat/api.py:64-359]`, `xchat/crypto.py:93-369]`, `xchat/cli.py:93-134]`, `xchat/plugin.yaml:1-94]`

---

## 6.2 MCP Serve

The MCP Serve plugin enables Hermes to run itself as a Model Context Protocol (MCP) server communicating over standard input/output (`stdio`). By wrapping the agent core, it exposes Hermes conversation tools and execution loops to external agent hosts and IDE extensions. The bridge architecture maps external MCP tool calls directly into internal Hermes tool handlers.

For details on the stdio bridge implementation, tool exposure configuration, and conversation management primitives, see [MCP Serve](#6.2).

```mermaid
graph TD
    subgraph "Natural Language Space"
        A["External MCP Host"] --> B["Stdio JSON-RPC"]
        B --> C["Hermes MCP Bridge"]
    end

    subgraph "Code Entity Space"
        B --> D["bridge.py [mcp-serve/bridge.py]"]
        C --> E["hermes_tools.py [mcp-serve/hermes_tools.py]"]
        D --> F["cli.py Entrypoint [mcp-serve/cli.py]"]
    end
```

**Sources:** `mcp-serve/bridge.py]`, `mcp-serve/hermes_tools.py]`, `mcp-serve/cli.py]`, `mcp-serve/plugin.yaml]`

---

## 6.3 Agent Importers

The Agent Importers package provides migration and synchronization tooling via the `hermes import-agent` command. It supports parsing configurations, prompts, and memory structures from alternative agent runtimes (such as OpenClaw, Claude Code, Codex, and Cursor). The import pipeline enforces strict secret-handling policies to prevent accidental credential leakage during state migration.

For implementation specifics regarding manifest ingestion, synchronization workflows, migration skills, and CLI flags, see [Agent Importers](#6.3).

**Sources:** `memory-wiki/plugin.yaml:1-13]` (structural reference for plugin manifests)

---

## 6.4 Desktop Plugins: Memory Wiki and Accent Picker

The Desktop and Dashboard UI plugin collection extends the Hermes administrative interface and native client application. The **Memory Wiki** plugin mounts a backend FastAPI router that reads session history deterministically from local SQLite databases (`state.db`) via `SessionDB` without executing LLM calls or writing records [memory-wiki/README.md:1-15](). It powers both the web dashboard tab and the native ESM Desktop plugin (`desktop/plugin.js`) [memory-wiki/README.md:100-111](). Additionally, the **Accent Picker** provides a live OKLCH status-bar color customizer.

For architecture, REST endpoint schemas, ESM client integration, and test harness details, see [Desktop Plugins: Memory Wiki and Accent Picker](#6.4).

```mermaid
graph TD
    subgraph "Natural Language Space"
        A["User Dashboard / Desktop UI"] --> B["REST API Request"]
        B --> C["Memory Wiki Core Aggregation"]
    end

    subgraph "Code Entity Space"
        B --> D["FastAPI Router [memory-wiki/dashboard/plugin_api.py]"]
        C --> E["SessionDB Aggregator [memory-wiki/dashboard/memory_wiki_core.py]"]
        A --> F["ESM Desktop Plugin [memory-wiki/desktop/plugin.js]"]
    end
```

**Sources:** `memory-wiki/plugin.yaml:1-13]`, `memory-wiki/README.md:1-136]`, `memory-wiki/dashboard/plugin_api.py]`, `memory-wiki/dashboard/memory_wiki_core.py]`, `memory-wiki/desktop/plugin.js]`

---

# Page: X Chat Gateway

# X Chat Gateway

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [assets/xchat.jpg](assets/xchat.jpg)
- [xchat/.gitignore](xchat/.gitignore)
- [xchat/LICENSE](xchat/LICENSE)
- [xchat/README.md](xchat/README.md)
- [xchat/__init__.py](xchat/__init__.py)
- [xchat/adapter.py](xchat/adapter.py)
- [xchat/api.py](xchat/api.py)
- [xchat/cli.py](xchat/cli.py)
- [xchat/crypto.py](xchat/crypto.py)
- [xchat/plugin.yaml](xchat/plugin.yaml)
- [xchat/pyproject.toml](xchat/pyproject.toml)
- [xchat/pytest.ini](xchat/pytest.ini)
- [xchat/tests/conftest.py](xchat/tests/conftest.py)
- [xchat/tests/test_xchat_adapter.py](xchat/tests/test_xchat_adapter.py)
- [xchat/tests/test_xchat_api.py](xchat/tests/test_xchat_api.py)
- [xchat/tests/test_xchat_cli.py](xchat/tests/test_xchat_cli.py)

</details>



The X Chat Gateway plugin connects the Hermes Agent gateway to X's end-to-end encrypted direct-message system. All plaintext message handling, signature verification, and decryption occur locally utilizing the official Chat XDK (`chatxdk`), ensuring that the X platform only ever routes ciphertext.

Sources: `xchat/adapter.py:1-30`, `xchat/plugin.yaml:1-20`, `xchat/README.md:1-12`

## Platform Adapter and Polling Transport (`adapter.py`)

The platform adapter manages inbound polling and outbound message delivery. Inbound processing relies on a periodic loop querying `GET /2/chat/conversations/{id}/events`. Conversations are automatically discovered through `GET /2/chat/conversations` or pinned explicitly via environment configurations. Outbound messages are encrypted and dispatched via `POST /2/chat/conversations/{id}/messages`.

```mermaid
graph TD
    subgraph NaturalLanguageSpace ["Natural Language Space"]
        A["Inbound Poll Request"] --> B["Event Decryption"]
        B --> C["Hermes Agent Core"]
        C --> D["Outbound Reply Generation"]
    end

    subgraph CodeEntitySpace ["Code Entity Space"]
        E["XChatAdapter.poll_loop()"] --> F["XChatCrypto.decrypt_batch()"]
        F --> G["MessageEvent Dispatch"]
        G --> H["XChatAdapter.send_message()"]
    end

    A -.-> E
    B -.-> F
    C -.-> G
    D -.-> H
```
Sources: `xchat/adapter.py:8-30`, `xchat/tests/test_xchat_adapter.py:1-30`

Persistent state tracking utilizes per-conversation cursors stored in `~/.hermes/xchat/cursors.json`. These cursors record the last handled event ID to survive service restarts without duplicating delivery or swallowing missed events. Self-chat messages are identified and filtered using `_is_self_chat()`, preventing the agent from infinitely replying to its own output.

Sources: `xchat/adapter.py:82-120`, `xchat/README.md:88-91`

## Async API Client and Token Lifecycle (`api.py`)

The `XChatApi` class provides an asynchronous client built on top of `httpx` to handle X API v2 requests. Because X user access tokens expire roughly every two hours, the client implements proactive token refreshing via `ensure_token()` and reactive token refreshing upon catching `401 Unauthorized` responses. 

```mermaid
sequenceDiagram
    participant Code as "XChatApi._request()"
    participant XAPI as "X API /2/oauth2/token"
    
    Code->>XAPI: "HTTP Request with Bearer Token"
    XAPI-->>Code: "HTTP 401 Unauthorized"
    Code->>XAPI: "POST /2/oauth2/token (refresh_token grant)"
    XAPI-->>Code: "New Access & Refresh Tokens"
    Code->>XAPI: "Retry Original Request"
    XAPI-->>Code: "HTTP 200 OK (Data)"
```
Sources: `xchat/api.py:64-177`, `xchat/tests/test_xchat_api.py:47-90`

Rate-limiting exceptions (`XChatRateLimited`) capture HTTP `429` responses and extract the `x-rate-limit-reset` epoch header to coordinate exponential backoff strategies across polling cycles.

Sources: `xchat/api.py:56-63`, `xchat/tests/test_xchat_api.py:152-168`

## Local E2E Encryption with Chat XDK (`crypto.py`)

The `XChatCrypto` class wraps a single unlocked instance of `chat_xdk.Chat` to isolate native E2EE operations from network layers. It handles cryptographic initialization, session identity assignments, signature roster synchronization, and media stream ciphers.

```mermaid
graph TD
    subgraph NaturalLanguageSpace ["Natural Language Space"]
        A["Raw Ciphertext Blob"] --> B["Batch Event Decryption"]
        C["Agent Plaintext Reply"] --> D["Message Encryption and Signing"]
    end

    subgraph CodeEntitySpace ["Code Entity Space"]
        E["XChatCrypto.decrypt_batch()"] --> F["chat_xdk.Chat.decrypt_events()"]
        G["XChatCrypto.encrypt_text()"] --> H["chat_xdk.Chat.encrypt_message()"]
    end

    A -.-> E
    C -.-> G
```
Sources: `xchat/crypto.py:1-35`, `xchat/crypto.py:93-150`

Identity private keys are imported via `load_keys()` using base64-encoded blobs. For new setups, `generate_and_register_payload()` mints the cryptographic keypair and builds the required public key registration structure for the X API.

Sources: `xchat/crypto.py:104-150`, `xchat/README.md:52-59`

## CLI Setup, Registration, and Security Flow (`cli.py`)

The `hermes xchat` CLI toolset manages onboarding and identity verification through subcommands (`setup`, `register`, `status`). 

```mermaid
graph TD
    A["hermes xchat setup"] --> B["_write_private_blob()"]
    B --> C["Write ~/.hermes/xchat/private_keys.b64 (mode 0o600)"]
    C --> D["cmd_register()"]
    D --> E["POST /2/users/{id}/public_keys"]
    E --> F["Write registration.json Marker"]
```
Sources: `xchat/cli.py:1-87`, `xchat/cli.py:93-128`

To preserve forward security and prevent accidental destruction of existing communication histories, the CLI enforces strict overwrite protections. If an orphan key blob exists without a corresponding registration marker, re-registration commands refuse to proceed unless `--force` is supplied, which automatically backs up the old blob to `private_keys.b64.*.bak`.

Sources: `xchat/tests/test_xchat_cli.py:35-101`, `xchat/cli.py:69-87`

## Group Gating, Mention Patterns, and Cron Delivery

In group chats, the adapter can be configured to suppress unprompted agent participation using `XCHAT_REQUIRE_MENTION`. When enabled, incoming messages are filtered against `_DEFAULT_MENTION_PATTERNS` or custom regexes defined in `XCHAT_MENTION_PATTERNS`. Cron and background system notifications leverage `XCHAT_HOME_CHANNEL` as the default destination conversation identifier for proactive outbound agent dispatches.

Sources: `xchat/adapter.py:74-80`, `xchat/plugin.yaml:78-93`, `xchat/README.md:82-87`

---

# Page: MCP Serve

# MCP Serve

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [assets/mcp-serve.jpg](assets/mcp-serve.jpg)
- [mcp-serve/.gitignore](mcp-serve/.gitignore)
- [mcp-serve/LICENSE](mcp-serve/LICENSE)
- [mcp-serve/README.md](mcp-serve/README.md)
- [mcp-serve/__init__.py](mcp-serve/__init__.py)
- [mcp-serve/bridge.py](mcp-serve/bridge.py)
- [mcp-serve/cli.py](mcp-serve/cli.py)
- [mcp-serve/hermes_tools.py](mcp-serve/hermes_tools.py)
- [mcp-serve/plugin.yaml](mcp-serve/plugin.yaml)
- [mcp-serve/pyproject.toml](mcp-serve/pyproject.toml)
- [mcp-serve/tests/test_bridge.py](mcp-serve/tests/test_bridge.py)
- [mcp-serve/tests/test_hermes_tools.py](mcp-serve/tests/test_hermes_tools.py)
- [mcp-serve/tests/test_plugin_registration.py](mcp-serve/tests/test_plugin_registration.py)

</details>



## Purpose and Scope

The `mcp-serve` plugin exposes Hermes Agent messaging conversations and an optional curated slice of Hermes' own tools as a standard Model Context Protocol (MCP) server communicating over `stdio` [mcp-serve/README.md:9](). Formerly built into Hermes core as `hermes mcp serve`, this plugin wraps the MCP Python SDK (`mcp>=2.0`) to bridge external MCP clients (such as Claude Code, Claude Desktop, Cursor, or Codex) directly into Hermes messaging states and execution capabilities [mcp-serve/README.md:9](), [mcp-serve/pyproject.toml:9]().

Sources: [mcp-serve/README.md:1-10](), [mcp-serve/__init__.py:1-11](), [mcp-serve/pyproject.toml:1-12]()

---

## 1. Plugin Registration and CLI Wiring

The entry point for the plugin is defined in `mcp-serve/__init__.py`, which registers the `mcp-serve` CLI command via the Hermes plugin loader context `ctx.register_cli_command` [mcp-serve/__init__.py:18-25](). Arguments are parsed in `mcp-serve/cli.py` using `setup_cli()` and dispatched via `handle_cli()` which triggers `run_mcp_server` [mcp-serve/cli.py:6-22]().

```mermaid
graph TD
    A["Natural Language: Register Plugin"] --> B["register(ctx) [mcp-serve/__init__.py:18-26]"]
    B --> C["setup_cli(parser) [mcp-serve/cli.py:6-16]"]
    C --> D["handle_cli(args) [mcp-serve/cli.py:18-22]"]
    D --> E["run_mcp_server() [mcp-serve/bridge.py]"]

    style A fill:none,stroke:#000,stroke-width:2px
    style B fill:none,stroke:#000,stroke-width:2px
    style C fill:none,stroke:#000,stroke-width:2px
    style D fill:none,stroke:#000,stroke-width:2px
    style E fill:none,stroke:#000,stroke-width:2px
```

Sources: [mcp-serve/__init__.py:18-26](), [mcp-serve/cli.py:6-22]()

---

## 2. Conversation Bridge (`bridge.py`)

The core messaging bridge is implemented in `mcp-serve/bridge.py`. It leverages `mcp.server.MCPServer` to expose conversation history, metadata, and message routing across platforms like Telegram, Discord, Slack, and WhatsApp [mcp-serve/bridge.py:31-36]().

### State Tracking and Database Versioning
State tracking uses `_StateDbVersion`, which executes `PRAGMA data_version` checks on a read-only connection to `state.db` [mcp-serve/bridge.py:57-88](). This detects commits (including WAL updates) without incurring the performance penalty of a full directory scan or mtime tick miss [mcp-serve/bridge.py:57-64]().

```mermaid
graph TD
    A["Client Poll Request"] --> B["_StateDbVersion.read() [mcp-serve/bridge.py:70-88]"]
    B --> C["SQLite Connection (mode=ro) [mcp-serve/bridge.py:80-81]"]
    C --> D["PRAGMA data_version [mcp-serve/bridge.py:84]"]
    D --> E{"Version Changed?"}
    E -- Yes --> F["Refresh Session Index [mcp-serve/bridge.py:142-152]"]
    E -- No --> G["Return Cached Index"]

    style A fill:none,stroke:#000,stroke-width:2px
    style B fill:none,stroke:#000,stroke-width:2px
    style C fill:none,stroke:#000,stroke-width:2px
    style D fill:none,stroke:#000,stroke-width:2px
    style E fill:none,stroke:#000,stroke-width:2px
    style F fill:none,stroke:#000,stroke-width:2px
    style G fill:none,stroke:#000,stroke-width:2px
```

Sources: [mcp-serve/bridge.py:57-88](), [mcp-serve/bridge.py:142-152]()

---

## 3. Optional Tool Surface (`hermes_tools.py`)

When the `--tools` flag is provided, `mcp-serve/hermes_tools.py` exposes a curated set of Hermes native tools alongside the messaging bridge [mcp-serve/hermes_tools.py:1-5]().

### Security Invariants and Allelists
To prevent unauthorized code execution or local system compromise, dangerous tool categories (terminal execution, file modification, process spawning, process delegation, kanban dispatch) are strictly blacklisted [mcp-serve/hermes_tools.py:7-14](). `EXPOSED_TOOLS` restricts exposure strictly to web search, browsing utilities, vision, image generation, skill inspection, and text-to-speech [mcp-serve/hermes_tools.py:36-41]().

URL parameters and argument paths are sanitized via `_refusal()` to prevent local path traversal (`file:`, `javascript:`, or absolute paths) [mcp-serve/hermes_tools.py:80-92]().

```mermaid
graph TD
    A["MCP Client Tool Request"] --> B["_dispatch() [mcp-serve/hermes_tools.py:99-110]"]
    B --> C["_refusal(tool_name, args) [mcp-serve/hermes_tools.py:80-92]"]
    C --> D{"Valid Web URL / Allowed Args?"}
    D -- No --> E["Return JSON Error Refusal [mcp-serve/hermes_tools.py:102-103]"]
    D -- Yes --> F["handle_function_call(tool_name, args) [mcp-serve/hermes_tools.py:106]"]
    F --> G["Return Tool Output"]

    style A fill:none,stroke:#000,stroke-width:2px
    style B fill:none,stroke:#000,stroke-width:2px
    style C fill:none,stroke:#000,stroke-width:2px
    style D fill:none,stroke:#000,stroke-width:2px
    style E fill:none,stroke:#000,stroke-width:2px
    style F fill:none,stroke:#000,stroke-width:2px
    style G fill:none,stroke:#000,stroke-width:2px
```

Sources: [mcp-serve/hermes_tools.py:1-143]()

---

## 4. Testing and Verification

The test suites located in `mcp-serve/tests/test_bridge.py` and `mcp-serve/tests/test_hermes_tools.py` validate unit helpers, SQLite session handling, event bridge queues, and tool security constraints [mcp-serve/tests/test_bridge.py:1-9](), [mcp-serve/tests/test_hermes_tools.py:1-3](). Tests verify that blacklisted tools like `terminal` or `kanban_create` are absent from the exposed MCP tool schema [mcp-serve/tests/test_hermes_tools.py:44-53]().

Sources: [mcp-serve/tests/test_bridge.py:1-9](), [mcp-serve/tests/test_hermes_tools.py:1-105]()

---

# Page: Agent Importers

# Agent Importers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [agent-importers/.gitignore](agent-importers/.gitignore)
- [agent-importers/LICENSE](agent-importers/LICENSE)
- [agent-importers/README.md](agent-importers/README.md)
- [agent-importers/__init__.py](agent-importers/__init__.py)
- [agent-importers/cli.py](agent-importers/cli.py)
- [agent-importers/importer.py](agent-importers/importer.py)
- [agent-importers/openclaw.py](agent-importers/openclaw.py)
- [agent-importers/plugin.yaml](agent-importers/plugin.yaml)
- [agent-importers/pyproject.toml](agent-importers/pyproject.toml)
- [agent-importers/pytest.ini](agent-importers/pytest.ini)
- [agent-importers/skills/openclaw-migration/SKILL.md](agent-importers/skills/openclaw-migration/SKILL.md)
- [agent-importers/skills/openclaw-migration/scripts/openclaw_to_hermes.py](agent-importers/skills/openclaw-migration/scripts/openclaw_to_hermes.py)
- [agent-importers/sync.py](agent-importers/sync.py)
- [agent-importers/tests/conftest.py](agent-importers/tests/conftest.py)
- [agent-importers/tests/test_agent_import.py](agent-importers/tests/test_agent_import.py)
- [agent-importers/tests/test_openclaw_cli.py](agent-importers/tests/test_openclaw_cli.py)
- [agent-importers/tests/test_openclaw_import_agent.py](agent-importers/tests/test_openclaw_import_agent.py)
- [agent-importers/tests/test_openclaw_script.py](agent-importers/tests/test_openclaw_script.py)
- [agent-importers/tests/test_openclaw_script_hardening.py](agent-importers/tests/test_openclaw_script_hardening.py)
- [agent-importers/tests/test_openclaw_served_profile.py](agent-importers/tests/test_openclaw_served_profile.py)
- [agent-importers/tests/test_registration.py](agent-importers/tests/test_registration.py)

</details>



The `agent-importers` plugin provides `hermes import-agent`, enabling users to seamlessly import an existing agent configuration—**OpenClaw** (`~/.openclaw`), **Claude Code** (`~/.claude`), **OpenAI Codex CLI** (`~/.codex`), or **Cursor** (`~/.cursor`)—into Hermes Agent with a single command [agent-importers/README.md:5-8](). Every import operation enforces a preview-first security policy, ensuring changes are verified before execution, while strictly isolating sensitive credentials and API keys [agent-importers/README.md:7-8]().

---

## 1. Plugin Registration and Architecture

The plugin registers itself via the Hermes plugin entrypoint `register(ctx)`, which binds CLI commands and skills to the Hermes runtime context [agent-importers/__init__.py:43-55](). To prevent CLI subparser collisions with older Hermes core versions that shipped with built-in agent importers, `_core_ships_import_agent()` and `_core_ships_claw()` inspect the core module paths [agent-importers/__init__.py:23-41]().

```mermaid
graph TD
    sub-reg["Plugin Entrypoint Space"]
    A["register(ctx)"] --> B{"_core_ships_import_agent()?"}
    B -- No --> C["ctx.register_cli_command(import-agent)"]
    B -- Yes --> D["Skip registration (handled by core)"]
    A --> E{"_core_ships_claw()?"}
    E -- No --> F["ctx.register_cli_command(claw)"]
    F --> G["ctx.register_skill(openclaw-migration)"]
    E -- Yes --> H["Skip claw/skill registration"]

    classDef default stroke:#000,fill:none;
```
*Figure 1: Registration guard flow bridging plugin initialization to Hermes runtime registration.*

**Sources:** `agent-importers/__init__.py:23-55()`, `agent-importers/plugin.yaml:1-20()`

---

## 2. CLI Surface and Importer Routing

Command-line argument parsing is coordinated by `agent-importers/cli.py`, which defines the `import-agent` subparser along with legacy `claw migrate` and `claw cleanup` paths [agent-importers/cli.py:46-120](). 

The `setup_cli` function exposes core flags such as `--source`, `--dry-run`, `--overwrite`, `-y` (`--yes`), and `--sync` [agent-importers/cli.py:70-91](). OpenClaw-specific migration flags (such as `--preset`, `--migrate-secrets`, `--no-backup`, and `--skill-conflict`) are injected via `add_openclaw_migrate_flags` [agent-importers/cli.py:46-68](). If a user attempts to pass OpenClaw-only flags alongside another target agent (e.g., Claude Code), execution aborts to prevent misapplied state configurations [agent-importers/tests/test_openclaw_import_agent.py:54-64]().

```mermaid
graph TD
    sub-cli["CLI Entity Space"]
    CLI["handle_cli(args)"] --> RES["_resolve_agent(args)"]
    RES --> DET{"Agent Type?"}
    DET -- openclaw --> OC["openclaw.py:claw_command()"]
    DET -- claude-code / codex / cursor --> IMP["AgentImporter.import_agent()"]
    CLI_SYNC["hermes import-agent --sync"] --> SYN["sync.py:run_sync()"]

    classDef default stroke:#000,fill:none;
```
*Figure 2: Routing architecture mapping command line inputs to specific importer implementations.*

**Sources:** `agent-importers/cli.py:46-125()`, `agent-importers/tests/test_openclaw_import_agent.py:54-64()`

---

## 3. Supported Importers and Data Mapping

The `AgentImporter` engine processes non-OpenClaw targets by mapping native configuration layouts into standard Hermes data stores:

| Source Agent | Source Path | Target Hermes Component | Mapping Rules |
| :--- | :--- | :--- | :--- |
| **Claude Code** | `~/.claude` | `memories/MEMORY.md`, `config.yaml` | `CLAUDE.md` parsed to memory entries; `permissions.allow` (`Bash(...)`) mapped to `command_allowlist`; `mcpServers` mapped to `mcp_servers` [agent-importers/README.md:85-92]() |
| **Codex CLI** | `~/.codex` | `memories/MEMORY.md`, `config.yaml` | `AGENTS.md` and memories imported; config properties and `mcp_servers` translated [agent-importers/README.md:95-102]() |
| **Cursor** | `~/.cursor` | `memories/MEMORY.md`, `config.yaml` | `AGENTS.md` and `.mdc` rule files converted to memories; `mcp.json` mapped to `config.yaml` MCP settings [agent-importers/README.md:105-112]() |

Security rules dictate that raw API keys, credentials files (`.credentials.json`, `auth.json`, `cli-config.json`), and tokens are unconditionally dropped during non-OpenClaw imports [agent-importers/tests/test_agent_import.py:111-113, 146-147, 195-196]().

**Sources:** `agent-importers/README.md:83-115()`, `agent-importers/tests/test_agent_import.py:1-199()`

---

## 4. OpenClaw Migration Engine and Secret Policy

OpenClaw migrations are handled by `agent-importers/openclaw.py` in tandem with the stdlib-only script `agent-importers/skills/openclaw-migration/scripts/openclaw_to_hermes.py` [agent-importers/openclaw.py:1-28](). 

### Safety and Backup Policies
Before executing any write operations, the engine checks for active OpenClaw processes or gateway services using `_detect_openclaw_processes()` to prevent race conditions [agent-importers/openclaw.py:106-141](). Unless `--no-backup` is specified, a pre-migration Hermes home snapshot zip archive (`pre-migration-<timestamp>.zip`) is written to the profile's `backups/` directory [agent-importers/README.md:75]().

### Secret Handling Policy
Secrets are never imported implicitly [agent-importers/README.md:73](). Even when `--preset full` is active, passing `--migrate-secrets` is explicitly required to import allowlisted tokens such as `TELEGRAM_BOT_TOKEN` and approved provider keys (`SUPPORTED_SECRET_TARGETS`) [agent-importers/skills/openclaw-migration/scripts/openclaw_to_hermes.py:38-45](). All audit reports and persisted JSON logs pass through `redact_migration_value()` to guarantee that sensitive strings are scrubbed on disk [agent-importers/tests/test_openclaw_script_hardening.py:38-110]().

### Configuration Integrity Guards
When mutating `config.yaml`, the migrator loads existing configurations with robust syntax checks. If `config.yaml` is malformed, mutations are aborted (`_config_apply_blocked = True`), preventing partial writes or data loss [agent-importers/tests/test_openclaw_script.py:151-190]().

```mermaid
graph TD
    sub-mig["OpenClaw Migration Entity Space"]
    M["Migrator.migrate()"] --> CK["Load config.yaml"]
    CK --> CHk{"Valid YAML?"}
    CHk -- No --> ERR["Mark config-mutating steps as ERROR / Block apply"]
    CHk -- Yes --> MERGE["Merge allowlists & settings"]
    MERGE --> WRT["Atomic write to config.yaml"]
    WRT --> RED["redact_migration_value() on report"]
    RED --> PERS["write_report(output_dir, report)"]

    classDef default stroke:#000,fill:none;
```
*Figure 3: Data flow illustrating configuration integrity checks and secret redaction during OpenClaw migration.*

**Sources:** `agent-importers/openclaw.py:1-141()`, `agent-importers/skills/openclaw-migration/scripts/openclaw_to_hermes.py:38-110()`, `agent-importers/tests/test_openclaw_script.py:151-209()`

---

## 5. OpenClaw Migration Skill and Interactive Workflow

The plugin packages the `openclaw-migration` skill (`agent-importers:openclaw-migration`), allowing users to interactively orchestrate migrations via Hermes [agent-importers/__init__.py:51-54](). 

The skill relies on `scripts/openclaw_to_hermes.py` to parse workspaces, transform personas (`SOUL.md`), merge long-term memory entries, and migrate command approval patterns [agent-importers/skills/openclaw-migration/SKILL.md:34-47](). 

### Interactive Decision Protocol
When executed via the agent, the skill follows a strict conversational protocol using the `clarify` tool to resolve ambiguities (such as skill directory conflicts, `SOUL.md` overrides, and workspace instructions targets) prior to execution [agent-importers/skills/openclaw-migration/SKILL.md:80-141]().

**Sources:** `agent-importers/skills/openclaw-migration/SKILL.md:1-141()`, `agent-importers/skills/openclaw-migration/scripts/openclaw_to_hermes.py:1-180()`

---

# Page: Desktop Plugins: Memory Wiki and Accent Picker

# Desktop Plugins: Memory Wiki and Accent Picker

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [accent-picker/.gitignore](accent-picker/.gitignore)
- [accent-picker/LICENSE](accent-picker/LICENSE)
- [accent-picker/README.md](accent-picker/README.md)
- [accent-picker/desktop/plugin.js](accent-picker/desktop/plugin.js)
- [accent-picker/package.json](accent-picker/package.json)
- [accent-picker/plugin.yaml](accent-picker/plugin.yaml)
- [accent-picker/src/picker.tsx](accent-picker/src/picker.tsx)
- [accent-picker/src/plugin.tsx](accent-picker/src/plugin.tsx)
- [memory-wiki/.gitignore](memory-wiki/.gitignore)
- [memory-wiki/LICENSE](memory-wiki/LICENSE)
- [memory-wiki/README.md](memory-wiki/README.md)
- [memory-wiki/__init__.py](memory-wiki/__init__.py)
- [memory-wiki/conftest.py](memory-wiki/conftest.py)
- [memory-wiki/dashboard/dist/index.js](memory-wiki/dashboard/dist/index.js)
- [memory-wiki/dashboard/manifest.json](memory-wiki/dashboard/manifest.json)
- [memory-wiki/dashboard/memory_wiki_core.py](memory-wiki/dashboard/memory_wiki_core.py)
- [memory-wiki/dashboard/plugin_api.py](memory-wiki/dashboard/plugin_api.py)
- [memory-wiki/dashboard/src/index.jsx](memory-wiki/dashboard/src/index.jsx)
- [memory-wiki/desktop/plugin.js](memory-wiki/desktop/plugin.js)
- [memory-wiki/package-lock.json](memory-wiki/package-lock.json)
- [memory-wiki/package.json](memory-wiki/package.json)
- [memory-wiki/plugin.yaml](memory-wiki/plugin.yaml)
- [memory-wiki/tests/desktop-entry.mjs](memory-wiki/tests/desktop-entry.mjs)
- [memory-wiki/tests/desktop-sdk-shim.mjs](memory-wiki/tests/desktop-sdk-shim.mjs)
- [memory-wiki/tests/desktop.test.mjs](memory-wiki/tests/desktop.test.mjs)
- [memory-wiki/tests/test_memory_wiki_core.py](memory-wiki/tests/test_memory_wiki_core.py)
- [memory-wiki/tests/test_plugin_api.py](memory-wiki/tests/test_plugin_api.py)
- [snyk/README.md](snyk/README.md)
- [snyk/plugin.json](snyk/plugin.json)

</details>



This page covers the technical implementation of two desktop and dashboard enhancement plugins in the `hermes-official-plugins` monorepo: **Memory Wiki** (`memory-wiki`), which provides browsable session-history wikis and persistent memory auditing through a FastAPI backend and a native Desktop/dashboard UI, and **Accent Picker** (`accent-picker`), an OKLCH color-authoring widget for the Hermes Desktop status bar.

Sources: `memory-wiki/plugin.yaml:1-13()`, `accent-picker/README.md:1-53()`

---

## 6.4.1 Memory Wiki Architecture & Backend Core

The Memory Wiki plugin extracts structured information deterministically from local Hermes SQLite session databases (`state.db`) without invoking large language models. The aggregation logic resides in `dashboard/memory_wiki_core.py`, which interacts with the host's `SessionDB` interface to gather subjects, daily activity logs, recent sessions, and persistent memory files (`MEMORY.md` and `USER.md`).

The core engine maps session titles, file paths, tool invocations, slash commands, quoted phrases, and CamelCase identifiers into categorized subjects. It calculates session and message counts, extracts contextual snippets, and parses persistent memory notes exactly as the agent's memory tool interprets them.

```mermaid
graph TD
    Client["ClientUI desktop/plugin.js"] -->|HTTP GET| Router["plugin_api.py"]
    Router -->|Query SessionDB| Core["memory_wiki_core.py"]
    Core -->|Read state.db| DB["SessionDB"]
    Core -->|Read MEMORY.md / USER.md| FS["FileSystem"]
    
    subCode1["memory_wiki_core.py"]
    subCode2["plugin_api.py"]
    subCode3["desktop/plugin.js"]
```
Sources: `memory-wiki/README.md:1-136()`, `memory-wiki/package.json:1-17()`

---

## 6.4.2 Memory Wiki REST API

The backend REST API is defined in `dashboard/plugin_api.py` as a FastAPI router mounted under `/api/plugins/memory-wiki/`. Profile scoping is handled dynamically by the host application through query parameters like `?profile=<name>`, resolving the correct `HERMES_HOME` directory per request.

The registered routes provide the following endpoints:

| Endpoint | Method | Description |
| :--- | :--- | :--- |
| `/overview` | GET | Returns recent sessions, aggregate stats, and notes. |
| `/subjects` | GET | Lists extracted subjects with optional filtering (`?q=`, `?limit=`). |
| `/subjects/{slug}` | GET | Returns details, snippets, and sessions for a specific subject (404 if absent). |
| `/days` | GET | Returns chronological daily activity logs. |
| `/days/{date}` | GET | Returns activity items and sessions for a specific `YYYY-MM-DD` date. |

```mermaid
graph TD
    Req["HTTPClientRequest"] -->|GET /api/plugins/memory-wiki/overview| OverviewRoute["plugin_api.py:/overview"]
    Req -->|GET /api/plugins/memory-wiki/subjects| SubjectRoute["plugin_api.py:/subjects"]
    Req -->|GET /api/plugins/memory-wiki/subjects/{slug}| SubjectDetail["plugin_api.py:/subjects/{slug}"]
    Req -->|GET /api/plugins/memory-wiki/days| DaysRoute["plugin_api.py:/days"]
    Req -->|GET /api/plugins/memory-wiki/days/{date}| DayDetail["plugin_api.py:/days/{date}"]

    OverviewRoute --> CoreFn["memory_wiki_core.get_overview()"]
    SubjectRoute --> CoreSub["memory_wiki_core.list_subjects()"]
    SubjectDetail --> CoreGetSub["memory_wiki_core.get_subject()"]
    DaysRoute --> CoreDays["memory_wiki_core.list_days()"]
    DayDetail --> CoreGetDay["memory_wiki_core.get_day()"]
```
Sources: `memory-wiki/dashboard/manifest.json:1-13()`, `memory-wiki/README.md:27-38()`

---

## 6.4.3 Memory Wiki Native Desktop Plugin

The native Desktop plugin artifact (`desktop/plugin.js`) runs inside the Hermes Desktop application as a standalone page using the unified-package disk-plugin architecture. It leverages React components supplied by the host runtime, communicating via `@hermes/plugin-sdk` primitives (`useQuery`, `host.openSession`, `host.notify`).

Key features of the native interface include:
- **Tabbed Views**: Switching between *Subjects*, *Daily logs*, *Recent sessions*, and *Persistent Memory*.
- **Search & Filtering**: Substring matching over subject names and keywords with debounced state management.
- **Error Boundaries & Retry Handling**: Detects missing or disabled backend installations and presents clear corrective commands (`hermes plugins install hermes-memory-wiki --enable`).
- **Isolation & Disposal**: Automatically clears stale query caches and inflight requests when connection IDs or profiles change.

```mermaid
graph TD
    SDK["@hermes/plugin-sdk"] -->|Provides Hooks| Page["desktop/plugin.js:Page"]
    Page -->|Renders Tabs| SubView["Subjects View"]
    Page -->|Renders Tabs| DayView["Daily Logs View"]
    Page -->|Renders Tabs| RecView["Recent Sessions View"]
    Page -->|Renders Tabs| MemView["Persistent Memory View"]
    
    Page -->|Fetch Data| UseQuery["useQuery()"]
    UseQuery -->|REST API| FastAPI["dashboard/plugin_api.py"]
```
Sources: `memory-wiki/desktop/plugin.js:1-107()`, `memory-wiki/tests/desktop.test.mjs:1-111()`

---

## 6.4.4 Accent Picker OKLCH Widget

The Accent Picker plugin (`accent-picker`) provides an interactive OKLCH color-authoring tool embedded directly in the Hermes Desktop status bar. It allows theme authors to select a single color coordinate, triggering an immediate live retinting of the entire desktop client application without persisting scratch state.

The widget interacts with the Hermes Desktop SDK to read and update global theme properties:
- `$accentOverride` and `setAccentOverride` manage runtime color injection.
- Color conversion utilities (`hexToOklch`, `oklchToHex`, `oklchToSrgb255`, `maxChroma`, `contrastRatio`) compute accessible palettes dynamically.
- Built-in commands (*Accent: reset to the theme default* and *Accent: copy the current color*) integrate with the command palette.

```mermaid
graph TD
    Widget["accent-picker/desktop/plugin.js"] -->|Reads/Writes| SDK["@hermes/plugin-sdk"]
    SDK -->|Getter| GetAccent["$accentOverride"]
    SDK -->|Setter| SetAccent["setAccentOverride"]
    SDK -->|Helpers| Helpers["hexToOklch / oklchToHex / contrastRatio"]
    Widget -->|Renders| PickerUI["src/picker.tsx"]
```
Sources: `accent-picker/package.json:1-14()`, `accent-picker/README.md:1-53()`

---

# Page: Observability: Langfuse

# Observability: Langfuse

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [langfuse/README.md](langfuse/README.md)
- [langfuse/__init__.py](langfuse/__init__.py)
- [langfuse/tests/test_langfuse_attribution.py](langfuse/tests/test_langfuse_attribution.py)
- [langfuse/tests/test_langfuse_plugin.py](langfuse/tests/test_langfuse_plugin.py)
- [langfuse/tests/test_langfuse_reasoning_usage.py](langfuse/tests/test_langfuse_reasoning_usage.py)

</details>



## Purpose and Scope

The `langfuse` plugin is an official first-party Hermes Agent integration that exports telemetry—including agent turns, LLM calls, tool invocations, and subagent executions—to [Langfuse](https://langfuse.com) [langfuse/__init__.py:1-10](), [langfuse/README.md:7-14](). It operates on a fail-open design: missing SDKs, unconfigured credentials, or transient network failures degrade gracefully to a safe no-op without interrupting the underlying agent loop [langfuse/README.md:15-17]().

This page serves as a high-level overview of the Langfuse plugin architecture. Detailed technical mechanics are documented in the child pages:
- For hook lifecycles and state management, see [Tracing Hooks and Trace State](#7.1).
- For payload sanitization, token cost mapping, and configuration parameters, see [Capture Modes, Usage and Cost](#7.2).

```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Agent Turn"] --> B["LLM Generation"]
        B --> C["Tool Execution"]
        B --> D["Subagent Delegation"]
    end

    subgraph "Code Entity Space"
        E["langfuse/__init__.py:register()"] --> F["TraceState dataclass"]
        F --> G["langfuse.Langfuse Client"]
        G --> H["Langfuse Cloud API"]
    end

    A -.-> E
    B -.-> F
    C -.-> F
    D -.-> F
    F -.-> G
    G -.-> H

    classDef default stroke:#333,fill:none;
```
*Diagram 1: Mapping high-level observability concepts to core code entities in the Langfuse plugin.*

Sources: `langfuse/__init__.py:1-55`, `langfuse/README.md:7-17`

---

## Plugin Architecture Overview

The plugin initializes via the standard `register(ctx)` entry point, subscribing to agent lifecycle events [langfuse/__init__.py:1-10](), [langfuse/tests/test_langfuse_plugin.py:46-63](). Credentials are securely fetched through the profile secret scope (`agent.secret_scope.get_secret`) to prevent token leakage across multi-tenant profiles [langfuse/__init__.py:128-135]().

```mermaid
graph TD
    Start["Plugin Activation"] --> CheckCreds{"Credentials Valid?"}
    CheckCreds -->|Yes| InitClient["Initialize Langfuse SDK Client"]
    CheckCreds -->|No| FailOpen["Log Warning & Fail Open (No-op)"]
    InitClient --> RegisterHooks["Register Hooks via ctx.register_hook()"]
    RegisterHooks --> AgentLoop["Hermes Agent Loop Execution"]

    classDef default stroke:#333,fill:none;
```
*Diagram 2: Initialization flow and fail-open validation logic in `langfuse/__init__.py`.*

Sources: `langfuse/__init__.py:30-135`, `langfuse/tests/test_langfuse_plugin.py:46-115`

---

## 7.1 Tracing Hooks and Trace State

The Langfuse plugin hooks into various stages of execution—such as `pre_api_request`, `post_api_request`, `pre_tool_call`, and `subagent_start`—to construct a hierarchical observability tree [langfuse/README.md:83-92](). 

State is tracked per turn using the `TraceState` dataclass, which maintains references to root spans, active generations, tool mappings, and subagent sessions [langfuse/__init__.py:38-55](). Bounded cleanup and eviction queues prevent memory leaks over long-running sessions [langfuse/__init__.py:57-62]().

For detailed information on hook registrations, TraceState lifecycle management, cross-thread handling, and state eviction, see [Tracing Hooks and Trace State](#7.1).

Sources: `langfuse/__init__.py:38-62`, `langfuse/README.md:83-104`

---

## 7.2 Capture Modes, Usage and Cost

Token counts and cost estimations are aligned with Hermes' internal accounting [langfuse/README.md:10-14](). Reasoning tokens are explicitly parsed and separated into `output_reasoning_tokens` to ensure accurate bucket accumulation and cost calculation [langfuse/__init__.py:101-122](), [langfuse/tests/test_langfuse_reasoning_usage.py:1-70]().

Payload contents are managed through configurable capture modes (`metadata`, `sanitized`, and `full`), ensuring sensitive parameters or large data URIs undergo strict redaction and truncation before export [langfuse/__init__.py:1-10](), [langfuse/README.md:105-122]().

For detailed documentation on capture modes, secret validation, canonical usage mapping, and cost settings, see [Capture Modes, Usage and Cost](#7.2).

Sources: `langfuse/__init__.py:1-122`, `langfuse/README.md:105-122`, `langfuse/tests/test_langfuse_reasoning_usage.py:1-84`

---

# Page: Tracing Hooks and Trace State

# Tracing Hooks and Trace State

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [langfuse/README.md](langfuse/README.md)
- [langfuse/__init__.py](langfuse/__init__.py)
- [langfuse/tests/test_langfuse_attribution.py](langfuse/tests/test_langfuse_attribution.py)
- [langfuse/tests/test_langfuse_plugin.py](langfuse/tests/test_langfuse_plugin.py)
- [langfuse/tests/test_langfuse_reasoning_usage.py](langfuse/tests/test_langfuse_reasoning_usage.py)

</details>



This page details the technical implementation of tracing hooks, state lifecycle management, subagent/tool observations, and concurrency controls within the Hermes Langfuse observation plugin (`langfuse/__init__.py`).

---

## 1. Hook Registration and the Agent Loop

The Langfuse plugin integrates into the Hermes agent lifecycle via the standard plugin entrypoint function `register(ctx)` defined in `langfuse/__init__.py`. When enabled and configured with valid credentials, the plugin registers multiple hooks covering API requests, LLM execution, tool calls, session boundaries, and subagent delegation.

The core hook mapping and their mapping to agent execution phases are structured as follows:

| Agent Event / Lifecycle Phase | Hook Name | Handler / Role |
| :--- | :--- | :--- |
| API Request Initiation | `pre_api_request` / `pre_llm_call` | `langfuse/__init__.py` [langfuse/__init__.py]() — Initializes or reuses the per-turn root trace ("Hermes turn") and starts a `generation` child observation with serialized input messages. |
| API Response Completion | `post_api_request` / `post_llm_call` | `langfuse/__init__.py` [langfuse/__init__.py]() — Closes the active generation observation, attaches token usage (`_usage_buckets`), cost calculation, finish reasons, and output payloads. |
| API Failure / Error | `api_request_error` | `langfuse/__init__.py` [langfuse/__init__.py]() — Records generation failure with `level=ERROR`, status codes, retry metadata, and scrubbed error content. |
| Tool Execution | `pre_tool_call` / `post_tool_call` | `langfuse/__init__.py` [langfuse/__init__.py]() — Opens and closes `tool` child observations with sanitized arguments and truncated results (e.g., file read summaries). |
| Subagent Delegation | `subagent_start` / `subagent_stop` | `langfuse/__init__.py` [langfuse/__init__.py]() — Establishes isolated or nested tracking for spawned subagent workflows. |
| Session Rotation / End | `on_session_end` / `on_session_finalize` | `langfuse/__init__.py` [langfuse/__init__.py]() — Cleans up and flushes dangling trace states upon session termination. |

### Diagram: Natural Language Space to Code Entity Space — Agent Loop Hook Integration

```mermaid
graph TD
    subgraph Natural_Language_Space["Natural Language Space: Agent Execution Flow"]
        A["Agent Turn Begins"] --> B["LLM API Request Sent"]
        B --> C["Tool Execution Requested"]
        C --> D["Subagent Delegated"]
        D --> E["Turn Finishes / Session Ends"]
    end

    subgraph Code_Entity_Space["Code Entity Space: langfuse/__init__.py Hooks"]
        A --> F["register(ctx)<br/>langfuse/__init__.py"]
        F --> G["on_pre_llm_call / on_pre_api_request<br/>langfuse/__init__.py"]
        B --> H["on_post_llm_call / on_post_api_request<br/>langfuse/__init__.py"]
        C --> I["on_pre_tool_call & on_post_tool_call<br/>langfuse/__init__.py"]
        D --> J["on_subagent_start & on_subagent_stop<br/>langfuse/__init__.py"]
        E --> K["on_session_end / on_session_finalize<br/>langfuse/__init__.py"]
    end
```
*Sources: `langfuse/__init__.py`, `langfuse/tests/test_langfuse_plugin.py`*

---

## 2. TraceState Lifecycle and State Management

Active tracing sessions are governed by the `TraceState` dataclass defined in `langfuse/__init__.py` [langfuse/__init__.py](). It maintains references to active spans, generations, active tool mappings, subagent contexts, and propagation attributes.

### TraceState Data Structure

```python
@dataclass
class TraceState:
    trace_id: str
    root_span: Any
    generations: dict[str, Any] = field(default_factory=dict)
    generation_models: dict[str, str] = field(default_factory=dict)
    tools: dict[str, Any] = field(default_factory=dict)
    pending_tools_by_name: dict[str, list] = field(default_factory=dict)
    turn_tool_calls: list[dict[str, Any]] = field(default_factory=list)
    subagents: dict[str, Any] = field(default_factory=dict)
    moa_emitted: set = field(default_factory=set)
    last_updated_at: float = field(default_factory=time.time)
    propagated: dict[str, Any] = field(default_factory=dict)
```
*Sources: `langfuse/__init__.py`*

### Concurrency Guards and Bounded Eviction

Because turns or asynchronous tasks can terminate abruptly or leak state if `_finish_trace` is bypassed, the plugin enforces strict memory and thread safety limits:
* **`_STATE_LOCK`**: A `threading.Lock()` instance guarding `_TRACE_STATE`, `_SENDER_BY_TURN`, and `_USER_BY_CHILD_SESSION` [langfuse/__init__.py]().
* **`_MAX_TRACE_STATE = 256`**: A ceiling on live trace states. When active trace states exceed 256 entries, the least-recently-updated entries are automatically evicted to prevent memory leaks [langfuse/__init__.py]().
* **`_LANGFUSE_CLIENT_LOCK`**: A separate lock used exclusively during client initialization to prevent race conditions when multiple threads construct the Langfuse client singleton per Hermes home directory (`_LANGFUSE_CLIENT_BY_HOME`) [langfuse/__init__.py]().

### Diagram: Natural Language Space to Code Entity Space — State Management & Eviction

```mermaid
graph TD
    subgraph Natural_Language_Space["Natural Language Space: Concurrency & State Lifecycle"]
        A["Multiple Concurrent Agent Turns"] --> B["State Insertion & Update"]
        B --> C["Exceeding 256 Active Traces"]
        C --> D["Evicting Oldest Traces"]
    end

    subgraph Code_Entity_Space["Code Entity Space: Thread Locks & Bounded Dictionaries"]
        A --> E["_STATE_LOCK<br/>langfuse/__init__.py"]
        B --> F["_TRACE_STATE: dict[str, TraceState]<br/>langfuse/__init__.py"]
        C --> G["_MAX_TRACE_STATE = 256<br/>langfuse/__init__.py"]
        D --> H["OrderedDict Eviction Policy<br/>langfuse/__init__.py"]
    end
```
*Sources: `langfuse/__init__.py`*

---

## 3. Subagent and Tool Observations

Tool executions and subagent invocations are captured as hierarchical child observations underneath the parent turn's root span.

### Tool Observations
* **`pre_tool_call`**: Invokes `start_observation` with type `tool`, recording sanitized argument payloads [langfuse/__init__.py]().
* **`post_tool_call`**: Finalizes the tool observation with execution results. Special tools such as `read_file` undergo payload summarization (head lines, tail lines, and omitted-line counts defined via `_READ_FILE_HEAD_LINES` and `_READ_FILE_TAIL_LINES`) to keep payloads beneath `HERMES_LANGFUSE_MAX_CHARS` [langfuse/__init__.py]().

### Subagent Observations
* **`subagent_start` / `subagent_stop`**: Keyed by `child_session_id`, subagent tracking captures delegated workloads under the parent turn. Subagents inherit user attribution (`_USER_BY_CHILD_SESSION`) from the parent turn that spawned them [langfuse/__init__.py]().

*Sources: `langfuse/__init__.py`, `langfuse/README.md`*

---

## 4. Fail-Open Architecture and Client Resolution

The Langfuse plugin implements a strict **fail-open** policy. If the `langfuse` SDK is uninstalled, credentials are missing or malformed, or network failures occur during trace exports, the hooks catch exceptions and return immediately without impacting the agent execution loop [langfuse/__init__.py]().

### Client Resolution Mechanics
1. Profile secrets are retrieved securely using `_secret(name)` via `agent.secret_scope.get_secret` [langfuse/__init__.py]().
2. Key prefixes (`pk-lf-` and `sk-lf-`) and placeholder patterns (`_PLACEHOLDER_REMAINDERS`, `_PLACEHOLDER_FRAGMENTS`) are validated to prevent invalid dashboard tokens from crashing tracing [langfuse/__init__.py]().
3. Resolved clients are cached per Hermes home directory in `_LANGFUSE_CLIENT_BY_HOME` under protection of `_LANGFUSE_CLIENT_LOCK` [langfuse/__init__.py]().

*Sources: `langfuse/__init__.py`, `langfuse/tests/test_langfuse_plugin.py`*

---

# Page: Capture Modes, Usage and Cost

# Capture Modes, Usage and Cost

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [assets/langfuse.jpg](assets/langfuse.jpg)
- [langfuse/LICENSE](langfuse/LICENSE)
- [langfuse/README.md](langfuse/README.md)
- [langfuse/__init__.py](langfuse/__init__.py)
- [langfuse/plugin.yaml](langfuse/plugin.yaml)
- [langfuse/pyproject.toml](langfuse/pyproject.toml)
- [langfuse/pytest.ini](langfuse/pytest.ini)
- [langfuse/tests/conftest.py](langfuse/tests/conftest.py)
- [langfuse/tests/test_langfuse_attribution.py](langfuse/tests/test_langfuse_attribution.py)
- [langfuse/tests/test_langfuse_max_depth.py](langfuse/tests/test_langfuse_max_depth.py)
- [langfuse/tests/test_langfuse_plugin.py](langfuse/tests/test_langfuse_plugin.py)
- [langfuse/tests/test_langfuse_reasoning_usage.py](langfuse/tests/test_langfuse_reasoning_usage.py)
- [langfuse/tests/test_scoped_secret_reader.py](langfuse/tests/test_scoped_secret_reader.py)

</details>



This page covers the technical implementation of capture policies, content redaction, scoped secret retrieval, canonical usage buckets, reasoning-token accounting, cost mapping, and credential validation within the Langfuse tracing plugin for Hermes Agent.

---

## 1. Capture Modes and Content Redaction

The Langfuse plugin supports three distinct capture modes controlled via `HERMES_LANGFUSE_CAPTURE` or profile settings: `metadata`, `sanitized` (the default), and `full` [langfuse/__init__.py:5-8](). 

- **`metadata`**: Omits raw prompt and response text entirely, recording only structural sizes, IDs, and usage statistics.
- **`sanitized`**: Applies automated redaction to sensitive strings, handles base64 data URIs (e.g., converting image payloads into metadata summaries), truncates long outputs at `HERMES_LANGFUSE_MAX_CHARS` (default: 12,000), and restricts nesting depth according to `HERMES_LANGFUSE_MAX_DEPTH` (default: 4) [langfuse/__init__.py:5-8](), [langfuse/README.md:105-123]().
- **`full`**: Captures raw content up to the configured character and depth limits, skipping PII/secret scrubbing while preserving safety boundaries.

Nested payload structures are constrained recursively. Each dictionary value or list element increases the traversal depth by one; values exceeding `HERMES_LANGFUSE_MAX_DEPTH` are replaced with the sentinel string `<max-depth>` [langfuse/README.md:120-123]().

```mermaid
graph TD
    subgraph "Natural Language Space"
      A["RawPromptOrToolPayload"] --> B["ContentCapturePolicy"]
    end
    subgraph "Code Entity Space"
      B --> C["_capture_content()"]
      C --> D{"Mode Check"}
      D -->|"metadata"| E["OmitContent()"]
      D -->|"sanitized"| F["_safe_value()"]
      D -->|"full"| G["TruncateAndDepthLimit()"]
      F --> H["DataUriRedaction()"]
      G --> I["_resolve_max_depth()"]
    end
```

Sources: `[langfuse/__init__.py:5-8]`, `[langfuse/README.md:105-123]`, `[langfuse/tests/test_langfuse_max_depth.py:21-50]()`

---

## 2. Scoped Secret Reading and Credential Validation

To prevent leaking credentials across multiplexed profiles, the plugin disallows direct reads from global environment variables for sensitive authentication keys. Instead, secrets are fetched dynamically via the profile-scoped secret manager [langfuse/__init__.py:128-135]().

```python
def _secret(name: str) -> str:
    """Credential read through the profile secret scope. A scope-less multiplex caller raises
    (``UnscopedSecretError``): that is a spawn-site bug, and reading ``os.environ`` instead would
    ship this profile's traces with the DEFAULT profile's keys."""
    from agent.secret_scope import get_secret

    return (get_secret(name) or "").strip()
```
*Cited from `[langfuse/__init__.py:128-135]()`*

### Credential Validation Rules

Before initializing the Langfuse client, public and secret keys are validated against known structural prefixes and placeholder heuristics [langfuse/__init__.py:86-99](). Keys copied directly from documentation templates (e.g., `pk-lf-...`, `your-key`, `changeme`) are rejected to prevent silent trace drops at flush time [langfuse/__init__.py:89-99](), [langfuse/README.md:31-43]().

| Validation Check | Target Constants | Behavior |
| :--- | :--- | :--- |
| **Prefix Enforcement** | `_LANGFUSE_KEY_PREFIXES` (`pk-lf-`, `sk-lf-`) | Enforced for Langfuse Cloud (`*.langfuse.com`). Custom self-hosted endpoints log a one-time warning instead of hard-failing. |
| **Placeholder Blocklist** | `_PLACEHOLDER_REMAINDERS`, `_PLACEHOLDER_FRAGMENTS` | Rejects values containing strings like `placeholder`, `changeme`, `...`, or `test-key`. |

```mermaid
graph TD
    subgraph "Natural Language Space"
      A["UserSuppliedApiKey"] --> B["CredentialValidator"]
    end
    subgraph "Code Entity Space"
      B --> C["_secret()"]
      C --> D["get_secret()"]
      D --> E{"Check _LANGFUSE_KEY_PREFIXES"}
      E -->|Invalid/Placeholder| F["LogWarningAndDropTrace()"]
      E -->|Valid Prefix/Custom Host| G["InitializeLangfuseClient()"]
    end
```

Sources: `[langfuse/__init__.py:86-135]`, `[langfuse/README.md:31-43]()`

---

## 3. Canonical Usage Buckets and Reasoning-Token Accounting

Langfuse aggregates metrics by summing every key present in `usage_details`. However, Hermes internal metrics bundle reasoning tokens inside total `output_tokens`. To prevent double-counting token counts and costs, the plugin splits reasoning tokens into a separate `output_reasoning_tokens` bucket [langfuse/__init__.py:101-121]().

```python
_USAGE_FIELDS = (
    ("input", "input_tokens", "input_cost_per_million"),
    ("output", "output_tokens", "output_cost_per_million"),
    ("cache_read_input_tokens", "cache_read_tokens", "cache_read_cost_per_million"),
    ("cache_creation_input_tokens", "cache_write_tokens", "cache_write_cost_per_million"),
    ("output_reasoning_tokens", "reasoning_tokens", "output_cost_per_million"),
)

def _usage_buckets(read: Callable[[str], Any]) -> dict[str, int]:
    tokens = {key: max(int(read(attr) or 0), 0) for key, attr, _ in _USAGE_FIELDS}
    reasoning = min(tokens["output_reasoning_tokens"], tokens["output"])
    tokens["output_reasoning_tokens"], tokens["output"] = reasoning, tokens["output"] - reasoning
    return tokens
```
*Cited from `[langfuse/__init__.py:101-121]()`*

This transformation ensures that:
1. `output` tokens are decremented by the exact quantity of reasoning tokens.
2. `output_reasoning_tokens` is billed independently at the standard output cost rate [langfuse/tests/test_langfuse_reasoning_usage.py:61-70]().
3. The sum of all exported usage buckets equals the canonical `total_tokens` invariant [langfuse/tests/test_langfuse_reasoning_usage.py:32-41]().

```mermaid
graph TD
    subgraph "Natural Language Space"
      A["RawModelResponseUsage"] --> B["CanonicalUsageNormalizer"]
    end
    subgraph "Code Entity Space"
      B --> C["_usage_buckets()"]
      C --> D["_USAGE_FIELDS lookup"]
      D --> E["Extract output_tokens & reasoning_tokens"]
      E --> F["Clamp reasoning <= output"]
      F --> G["Compute net output = output - reasoning"]
      G --> H["Emit normalized usage_details dictionary"]
    end
```

Sources: `[langfuse/__init__.py:101-121]`, `[langfuse/tests/test_langfuse_reasoning_usage.py:1-83]()`

---

## 4. Cost Maps and Settings Integration

Cost calculations mirror Hermes' core pricing models, mapping usage attributes to configured cost per million parameters [langfuse/__init__.py:101-108](). The resulting `cost_details` payload includes individual breakdown components alongside a computed `total` cost [langfuse/tests/test_langfuse_reasoning_usage.py:61-70]().

### Configuration Settings
Settings are managed via configuration paths under `plugins.entries.langfuse.settings` and corresponding environment overrides:

- **`end_user_attribution`**: When enabled via config schema (`config_schema.end_user_attribution`), attaches the messaging platform's sender ID as the Langfuse `userId` [langfuse/README.md:65-79](), [langfuse/plugin.yaml:41-49]().
- **Sampling & Limits**: Controlled via `HERMES_LANGFUSE_SAMPLE_RATE`, `HERMES_LANGFUSE_MAX_CHARS`, and `HERMES_LANGFUSE_MAX_DEPTH` [langfuse/README.md:105-123]().

Sources: `[langfuse/__init__.py:1-143]`, `[langfuse/README.md:65-123]`, `[langfuse/plugin.yaml:1-49]()`

---

# Page: Glossary

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [assets/camofox.jpg](assets/camofox.jpg)
- [bubblewrap/README.md](bubblewrap/README.md)
- [bubblewrap/home.py](bubblewrap/home.py)
- [bubblewrap/tests/test_bubblewrap_home.py](bubblewrap/tests/test_bubblewrap_home.py)
- [bubblewrap/tests/test_bubblewrap_home_sandbox.py](bubblewrap/tests/test_bubblewrap_home_sandbox.py)
- [bubblewrap/tests/test_bubblewrap_secrets.py](bubblewrap/tests/test_bubblewrap_secrets.py)
- [camofox/camofox_client.py](camofox/camofox_client.py)
- [camofox/camofox_policy.py](camofox/camofox_policy.py)
- [camofox/camofox_tools.py](camofox/camofox_tools.py)
- [camofox/tests/test_camofox_cookies.py](camofox/tests/test_camofox_cookies.py)
- [camofox/tests/test_camofox_sessions.py](camofox/tests/test_camofox_sessions.py)
- [camofox/tests/test_camofox_tools.py](camofox/tests/test_camofox_tools.py)
- [claude-subscription-directsdk/README.md](claude-subscription-directsdk/README.md)
- [claude-subscription-directsdk/admission.py](claude-subscription-directsdk/admission.py)
- [claude-subscription-directsdk/tests/test_admission_breakpoint.py](claude-subscription-directsdk/tests/test_admission_breakpoint.py)
- [claude-subscription-directsdk/tests/test_admission_gzip.py](claude-subscription-directsdk/tests/test_admission_gzip.py)
- [claude-subscription-directsdk/tests/test_admission_proxy.py](claude-subscription-directsdk/tests/test_admission_proxy.py)
- [claude-subscription-directsdk/tests/test_admission_restoration.py](claude-subscription-directsdk/tests/test_admission_restoration.py)
- [claude-subscription-directsdk/tests/test_admission_stable_context.py](claude-subscription-directsdk/tests/test_admission_stable_context.py)
- [claude-subscription-directsdk/tests/test_admission_turn_start.py](claude-subscription-directsdk/tests/test_admission_turn_start.py)
- [langfuse/README.md](langfuse/README.md)
- [langfuse/__init__.py](langfuse/__init__.py)
- [langfuse/tests/test_langfuse_attribution.py](langfuse/tests/test_langfuse_attribution.py)
- [langfuse/tests/test_langfuse_plugin.py](langfuse/tests/test_langfuse_plugin.py)
- [langfuse/tests/test_langfuse_reasoning_usage.py](langfuse/tests/test_langfuse_reasoning_usage.py)
- [meshy/dashboard/plugin_api.py](meshy/dashboard/plugin_api.py)
- [meshy/desktop/plugin.js](meshy/desktop/plugin.js)
- [meshy/src/active.ts](meshy/src/active.ts)
- [meshy/src/plugin.tsx](meshy/src/plugin.tsx)
- [meshy/src/scope.ts](meshy/src/scope.ts)
- [meshy/src/views.tsx](meshy/src/views.tsx)
- [meshy/tests/active.test.mjs](meshy/tests/active.test.mjs)
- [meshy/tests/desktop.test.mjs](meshy/tests/desktop.test.mjs)
- [meshy/tests/test_plugin_api_tasks.py](meshy/tests/test_plugin_api_tasks.py)

</details>



This page provides full technical definitions for repo-specific terms, architectural concepts, and internal configuration keys used across the `hermes-official-plugins` monorepo. Each entry includes implementation details, data flow mechanisms, and code pointers.

---

## Terminology Reference

### Plugin Catalog Pin
* **Definition**: A specific, reviewed git commit hash in the Hermes plugin catalog index pointing to a tested version of an official or community plugin. 
* **Implementation & Usage**: Hermes avoids floating branches for plugins. When a user runs `hermes plugins install <name>`, the package manager fetches the commit referenced by the catalog entry. Updates occur explicitly via `hermes plugins update` which evaluates the next reviewed pin [README.md:40-50]().
* **Sources**: `README.md`

### `plugin.yaml` / `plugin.json`
* **Definition**: The structural manifest files that define a plugin's identity, entry points, config schemas, and external dependencies.
* **Implementation & Usage**: Located at the root of every plugin directory. `plugin.json` typically specifies JSON schemas for settings under `extensions.com.nousresearch.hermes.config_schema` [meshy/dashboard/plugin_api.py:103-106](), while `plugin.yaml` enumerates runtime metadata, plugin category (e.g., `model-provider`), and external requirements like CLI binaries [claude-subscription-directsdk/README.md:24-37]().
* **Sources**: `meshy/dashboard/plugin_api.py`, `claude-subscription-directsdk/README.md`

### Skill
* **Definition**: A markdown-based capability definition (`SKILL.md`) paired with local execution assets that guides Hermes Agent on how and when to invoke specialized tool routines or workflows.
* **Implementation & Usage**: Placed under a plugin's `skills/` directory (e.g., `meshy-3d SKILL.md`) [README.md](), instructing the model on parameter formatting, cost gating, and post-processing expectations.
* **Sources**: `README.md`, `meshy/dashboard/plugin_api.py`

### MCP Server
* **Definition**: Model Context Protocol server implementation exposing standardized tools and resources over stdio or HTTP.
* **Implementation & Usage**: Many plugins (such as Meshy, Blender, and TouchDesigner) bundle an MCP server process that translates high-level agent tool declarations into low-level API calls or TCP socket bridges (e.g., Blender TCP bridge on `127.0.0.1:9876`) [README.md]().
* **Sources**: `README.md`, `meshy/dashboard/plugin_api.py`

### Admission Relay
* **Definition**: A request-scoped, local HTTP loopback relay intercepting outbound API calls from a managed subprocess (such as the official `claude` CLI) to upstream endpoints (`api.anthropic.com`) [claude-subscription-directsdk/README.md:41-43]().
* **Implementation & Usage**: Implemented in `claude-subscription-directsdk/admission.py`, it inspects payloads, enforces single-request turns, handles response scrubbing, and manages stream chunk serialization.
* **Sources**: `claude-subscription-directsdk/README.md`, `claude-subscription-directsdk/admission.py`

### Cache Breakpoint
* **Definition**: An explicit cache control marker (`cache_control`) embedded within prompt structural blocks (system prompt, tool definitions, or message turns) to maximize prompt caching efficiency.
* **Implementation & Usage**: Managed by `admission.py`, which validates the constraint of a maximum of 4 breakpoints (`MAX_BREAKPOINTS`) and a lookback window (`LOOKBACK`) to prevent upstream caching rejection [claude-subscription-directsdk/admission.py:22-26]().
* **Sources**: `claude-subscription-directsdk/admission.py`

### Carrier
* **Definition**: An external-process or transport abstraction layer inside Hermes core that facilitates wrapper execution around native subprocess providers.
* **Implementation & Usage**: Connects Hermes agent execution loops with process-isolated model CLIs while handling transport streams (`stream-json`) [claude-subscription-directsdk/README.md:7, 47]().
* **Sources**: `claude-subscription-directsdk/README.md`

### Shared Workdir
* **Definition**: A scoped temporary or persistent working directory configured per request or session to support large file staging, prompt caching persistence, and asset handoffs.
* **Implementation & Usage**: Used extensively by the Claude DirectSDK to anchor subprocess executions and by Meshy/Blender plugins for asset generation staging.
* **Sources**: `claude-subscription-directsdk/README.md`, `meshy/dashboard/plugin_api.py`

### Mandatory Thinking
* **Definition**: Architectural policy enforcement ensuring that specific model families or route profiles engage internal chain-of-thought generation before returning tool selections or text responses.
* **Implementation & Usage**: Configured within model catalogs to handle reasoning tokens (`output_reasoning_tokens`) cleanly separated from standard output tokens [langfuse/__init__.py:102-121]().
* **Sources**: `langfuse/__init__.py`

### Asset Index
* **Definition**: A local database or manifest tracking generated artifacts (such as GLB, FBX, or OBJ files) associated with user projects.
* **Implementation & Usage**: Maintained by `meshy/dashboard/plugin_api.py`, recording file paths, sizes, SHA-256 hashes, and upstream task IDs for quick retrieval in Desktop galleries [meshy/dashboard/plugin_api.py:10-16]().
* **Sources**: `meshy/dashboard/plugin_api.py`

### Provenance
* **Definition**: The complete generation history and metadata tracking tree linking a finalized creative asset (e.g., a 3D model) back to its original prompt, source image, settings chain, and tool session ID.
* **Implementation & Usage**: Recorded via `POST /provenance` endpoints in `meshy/dashboard/plugin_api.py` and visualized in Hermes Desktop UI components [meshy/dashboard/plugin_api.py:28-31]().
* **Sources**: `meshy/dashboard/plugin_api.py`

### Locality Tracking
* **Definition**: Runtime awareness mechanisms determining whether a plugin backend and its files reside on the local host machine or a remote compute node.
* **Implementation & Usage**: Implemented in `meshy/src/scope.ts` via `createLocalityTracker` to control whether actions like "Show in folder" execute locally or display remote path warnings [meshy/src/plugin.tsx:46-49]().
* **Sources**: `meshy/src/plugin.tsx`, `meshy/src/scope.ts`

### Element Ref
* **Definition**: Transient identifier tags generated during browser DOM snapshots (e.g., via Camofox) pointing to interactive elements.
* **Implementation & Usage**: Used in `camofox/camofox_tools.py` to interact with page components; element refs become invalid upon navigation or page reloads, triggering refresh assertions (`_TAB_CHANGED_ERROR`) [camofox/camofox_tools.py:78-81]().
* **Sources**: `camofox/camofox_tools.py`

### Snapshot Threshold
* **Definition**: A configured character limit (`browser.snapshot_threshold`) applied to browser accessibility trees before agent consumption.
* **Implementation & Usage**: Enforced in `camofox/camofox_tools.py` via `policy.truncate_snapshot()` to prevent unbounded DOM trees from saturating the model context window [camofox/camofox_tools.py:53-56]().
* **Sources**: `camofox/camofox_tools.py`

### Managed Persistence
* **Definition**: Profile-isolated storage policies ensuring plugin data, state logs, and credentials remain bound to designated directory structures (`~/.hermes/profiles/<profile>/plugins/`) [claude-subscription-directsdk/README.md:37]().
* **Sources**: `claude-subscription-directsdk/README.md`

### Bwrap Profile
* **Definition**: Bubblewrap containerization argument profiles (`sandbox.py`, `binds.py`, `home.py`) defining restricted host namespace binds, home directory masking, and secret redaction.
* **Sources**: `README.md`

### Overlay
* **Definition**: Writable filesystem overlay layers used in containerized or HPC environments (such as Singularity/Apptainer backends) to isolate temporary write operations from read-only base images.
* **Sources**: `README.md`

### Gateway Platform
* **Definition**: Unified messaging abstraction layer (e.g., Home Assistant adapter, X Chat gateway) allowing Hermes to listen to event buses, dispatch notifications, and manage cross-channel user interactions [README.md]().
* **Sources**: `README.md`

### Capture Mode
* **Definition**: Tracing detail level configured in observability plugins (`HERMES_LANGFUSE_CAPTURE` set to `metadata`, `sanitized`, or `full`) controlling PII redaction and payload truncation [langfuse/__init__.py:1-10, langfuse/README.md:113]().
* **Sources**: `langfuse/__init__.py`, `langfuse/README.md`

### `TraceState`
* **Definition**: A thread-safe data class tracking active trace hierarchies, generations, tool calls, and subagent relationships within the Langfuse tracing plugin.
* **Implementation & Usage**: Defined in `langfuse/__init__.py` as `@dataclass class TraceState`, bounded by `_MAX_TRACE_STATE` with LRU-style eviction to prevent memory leaks [langfuse/__init__.py:37-62]().
* **Sources**: `langfuse/__init__.py`

### Model Route vs Profile Route
* **Definition**: Distinction between direct model endpoint mappings (`model route`) and specialized agent behavior/credential execution profiles (`profile route`) utilized by task delegation commands (`delegate_task`) [README.md]().
* **Sources**: `README.md`

### Directive (`::meshy-model`)
* **Definition**: A custom inline UI rendering directive embedded within agent transcript text streams.
* **Implementation & Usage**: Parsed by Hermes Desktop extensions (`meshy/src/plugin.tsx`) to render interactive three.js 3D model viewer cards directly inside chat transcripts [meshy/src/plugin.tsx:1-5]().
* **Sources**: `meshy/src/plugin.tsx`

### Smart Topology
* **Definition**: Automated mesh optimization and conversion routines executed during asset handoffs.
* **Sources**: `README.md`

### Blender Handoff
* **Definition**: Pipeline scripts (`blender_handoff.py`) handling export normalization, format optimization, and geometry inspection between Meshy/Blender integration workflows [README.md]().
* **Sources**: `README.md`

### Tripwire
* **Definition**: Defensive assertion hooks implemented in test harnesses to catch unmocked network calls or unsafe filesystem escapes [meshy/tests/test_plugin_api_tasks.py:153-155]().
* **Sources**: `meshy/tests/test_plugin_api_tasks.py`

---

## Architectural Mapping: Natural Language Space to Code Entity Space

The following diagram maps high-level conceptual subsystems to their concrete implementation classes and modules across the codebase.

```mermaid
graph TD
    subgraph NaturalLanguage["Natural Language Space"]
        A["Admission Relay"]
        B["Tracing State"]
        C["Asset Index"]
        D["Browser Policy"]
    end

    subgraph CodeSpace["Code Entity Space"]
        A --> E["claude-subscription-directsdk/admission.py"]
        B --> F["langfuse/__init__.py::_STATE_LOCK / TraceState"]
        C --> G["meshy/dashboard/plugin_api.py"]
        D --> H["camofox/camofox_policy.py"]
    end

    style NaturalLanguage fill:none,stroke:#000,stroke-width:1px
    style CodeSpace fill:none,stroke:#000,stroke-width:1px
```
*Sources: `claude-subscription-directsdk/admission.py`, `langfuse/__init__.py`, `meshy/dashboard/plugin_api.py`, `camofox/camofox_policy.py`*

---

## Plugin Subsystem Execution Flow

The sequence below outlines how requests flow from natural language tool invocation through backend proxies and plugin APIs.

```mermaid
sequenceDiagram
    participant Agent as "HermesAgent"
    participant Tool as "camofox_tools.py"
    participant Client as "camofox_client.py"
    participant Policy as "camofox_policy.py"

    Agent->>Tool: "browser_navigate(url)"
    Tool->>Policy: "navigation_policy_error(url)"
    Policy-->>Tool: "Validated URL or Policy Error"
    Tool->>Client: "ensure_tab(task_id, url)"
    Client-->>Tool: "Session & Tab Data"
    Tool-->>Agent: "JSON Response / Truncated Snapshot"
```
*Sources: `camofox/camofox_tools.py`, `camofox/camofox_client.py`, `camofox/camofox_policy.py`*