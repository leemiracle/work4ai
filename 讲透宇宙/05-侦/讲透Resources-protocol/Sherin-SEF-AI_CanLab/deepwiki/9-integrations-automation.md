<!-- source: DeepWiki mcp.deepwiki.com · repo Sherin-SEF-AI/CanLab · page 9 Integrations & Automation · fetched 2026-11-16 -->

# Integrations & Automation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [canlab/core/project.py](canlab/core/project.py)
- [canlab/core/rest_api.py](canlab/core/rest_api.py)
- [canlab/ui/compute_worker.py](canlab/ui/compute_worker.py)
- [docs/guide.html](docs/guide.html)
- [docs/index.html](docs/index.html)
- [docs/integrations.html](docs/integrations.html)
- [docs/site_src/build_site.py](docs/site_src/build_site.py)
- [docs/tabs.html](docs/tabs.html)
- [tests/test_persistence.py](tests/test_persistence.py)
- [tests/test_progress_worker.py](tests/test_progress_worker.py)
- [tests/test_rest_api.py](tests/test_rest_api.py)
- [tests/test_ui_contract.py](tests/test_ui_contract.py)

</details>



## Purpose and Scope

CanLab provides several non-GUI surfaces to enable headless workflows, automation, remote data logging, external AI assistant integration, and third-party extensions. While the PyQt6 desktop workstation `MainWindow` serves as the primary interactive environment, operations such as capture logging, scripting, protocol interrogation, and workspace automation can be driven entirely via command-line utilities, a background REST API, a Model Context Protocol (MCP) server, and a local plugin architecture.

This page provides a high-level overview of these integration interfaces. For detailed implementation mechanics, refer to the child pages:
- [Command-Line Interface](#9.1)
- [REST API & Project Persistence](#9.2)
- [MCP Server & Tools](#9.3)
- [Plugin SDK](#9.4)

Sources: [docs/integrations.html:1-182]()

---

## 9.1 Command-Line Interface

The command-line interface (`canlab-cli`) offers standalone utility subcommands designed for automated scripts, CI pipelines, and headless data processing without launching a graphical user interface. Supported workflows include inspecting arbitration IDs, running offline counter and checksum detectors, decoding captured frames against DBC specifications, converting between log formats, and executing background capture logging.

For details on subcommand arguments, headless configurations, and output formats, see [Command-Line Interface](#9.1).

Sources: [docs/integrations.html:94-99]()

---

## 9.2 REST API & Project Persistence

CanLab embeds a lightweight FastAPI server implemented in `canlab/core/rest_api.py` that runs within a background thread to expose live bus status, recent frames, DBC signals, and AI memory. All sensitive data endpoints require an `X-API-Token` HTTP header containing the per-session token printed upon server startup [canlab/core/rest_api.py:1-18], [canlab/core/rest_api.py:128-132]. 

To protect vehicle buses against unauthorized script control, active transmission via `POST /inject` is strictly dual-gated: it requires both a valid API token and global transmit authorization (`ARM TX`) [canlab/core/rest_api.py:6-7], [tests/test_rest_api.py:71-82]. Additionally, project state, signal definitions, and annotations are persisted via `canlab/core/project.py` into self-contained `.canlab` ZIP archives [canlab/core/project.py:1-70].

Title: REST API Authentication and Injection Gate Flow
```mermaid
graph TD
    Client[ClientBrowserOrScript] -->|GET/POST with X-API-Token| FastAPI[canlab.core.rest_api._build_app]
    FastAPI --> CheckToken{TokenValid?}
    CheckToken -->|No| Reject[HTTP 401 Unauthorized]
    CheckToken -->|Yes| Endpoint{EndpointType}
    Endpoint -->|GET /frames| ReadState[Retrieve frames_df from AppState]
    Endpoint -->|POST /inject| CheckArm{Is ARM TX Enabled?}
    CheckArm -->|No| BlockInject[HTTP 409 Conflict]
    CheckArm -->|Yes| SendBus[Transmit via can_bus]
    
    sub:Sources:[canlab/core/rest_api.py:128-132, tests/test_rest_api.py:71-82]
```
Sources: [canlab/core/rest_api.py:1-160](), [canlab/core/project.py:1-70](), [tests/test_rest_api.py:1-83]()

For details on endpoint specifications, live web dashboards, and project save/load structures, see [REST API & Project Persistence](#9.2).

---

## 9.3 MCP Server & Tools

CanLab operates as a Model Context Protocol (MCP) server, bridging external AI assistants (such as Claude, ChatGPT, and Codex) directly to bus analysis workflows. The Qt-free tool surface defined in `canlab/core/mcp_tools.py` exposes 29 distinct tools allowing assistants to load captures, query byte statistics, execute detectors, draft DBC definitions, and rank bytes against timeline annotations [docs/integrations.html:54-63].

Crucially, **no MCP tool possesses transmission capabilities**; putting frames on a physical wire remains strictly isolated behind the manual `ARM TX` gate inside the desktop window [docs/integrations.html:61-63]. The tools can be served via standard I/O (`stdio`) or streamable HTTP transports (`canlab-mcp`) [docs/integrations.html:64-75].

For details on transport protocols, the 29 tool definitions, and client configuration files, see [MCP Server & Tools](#9.3).

Sources: [docs/integrations.html:54-90]()

---

## 9.4 Plugin SDK

CanLab supports third-party extensions via a local plugin loader (`canlab.core.plugin_loader`) that scans the `~/.canlab/plugins/` directory [tests/test_persistence.py:118-125]. Discovered plugins must expose a static metadata contract (`PLUGIN_NAME`, `PLUGIN_VERSION`) and a lifecycle entry point `register(app)` which receives the `MainWindow` instance upon activation [docs/integrations.html:100-108].

To safeguard user environments against arbitrary code execution, plugins remain strictly disabled by default until explicitly enabled via settings or trust-on-first-use protocols [tests/test_persistence.py:128-132].

Title: Plugin Discovery and Activation Lifecycle
```mermaid
graph TD
    Start[StartupScan] --> Discover[canlab.core.plugin_loader.discover_plugins]
    Discover --> ReadMeta[Statically read PLUGIN_NAME & PLUGIN_VERSION]
    ReadMeta --> CheckEnabled{Is Plugin Enabled in Settings?}
    CheckEnabled -->|No| Skip[Keep Inactive and Do Not Execute]
    CheckEnabled -->|Yes| Activate[canlab.core.plugin_loader.activate_plugins]
    Activate --> CallRegister[Execute register app with MainWindow]
    
    sub:Sources:[tests/test_persistence.py:118-158]
```
Sources: [tests/test_persistence.py:118-158](), [docs/integrations.html:100-115]()

For details on the full plugin API, event bindings, and tutorial examples, see [Plugin SDK](#9.4).

---

