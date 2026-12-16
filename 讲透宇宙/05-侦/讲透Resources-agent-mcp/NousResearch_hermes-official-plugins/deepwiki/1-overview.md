<!-- source: DeepWiki mcp.deepwiki.com · repo NousResearch/hermes-official-plugins · page 1 Overview · fetched 2026-11-16 -->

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

