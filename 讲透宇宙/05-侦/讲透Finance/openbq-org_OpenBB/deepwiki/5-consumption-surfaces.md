<!-- source: DeepWiki mcp.deepwiki.com · repo openbq-org/OpenBB · page 5 Consumption Surfaces · fetched 2026-11-12 -->

# Consumption Surfaces

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cli/openbb_cli/argparse_translator/obbject_registry.py](cli/openbb_cli/argparse_translator/obbject_registry.py)
- [cli/openbb_cli/config/completer.py](cli/openbb_cli/config/completer.py)
- [cli/openbb_cli/config/constants.py](cli/openbb_cli/config/constants.py)
- [cli/openbb_cli/config/menu_text.py](cli/openbb_cli/config/menu_text.py)
- [cli/openbb_cli/config/setup.py](cli/openbb_cli/config/setup.py)
- [cli/openbb_cli/controllers/base_controller.py](cli/openbb_cli/controllers/base_controller.py)
- [cli/openbb_cli/controllers/base_platform_controller.py](cli/openbb_cli/controllers/base_platform_controller.py)
- [cli/openbb_cli/controllers/choices.py](cli/openbb_cli/controllers/choices.py)
- [cli/openbb_cli/controllers/cli_controller.py](cli/openbb_cli/controllers/cli_controller.py)
- [cli/openbb_cli/controllers/utils.py](cli/openbb_cli/controllers/utils.py)
- [cli/openbb_cli/session.py](cli/openbb_cli/session.py)
- [cli/pyproject.toml](cli/pyproject.toml)
- [cli/tests/test_controllers_base_controller.py](cli/tests/test_controllers_base_controller.py)
- [openbb_platform/extensions/platform_api/README.md](openbb_platform/extensions/platform_api/README.md)
- [openbb_platform/extensions/platform_api/openbb_platform_api/assets/landing_page.html](openbb_platform/extensions/platform_api/openbb_platform_api/assets/landing_page.html)
- [openbb_platform/extensions/platform_api/openbb_platform_api/main.py](openbb_platform/extensions/platform_api/openbb_platform_api/main.py)
- [openbb_platform/extensions/platform_api/openbb_platform_api/query_models.py](openbb_platform/extensions/platform_api/openbb_platform_api/query_models.py)
- [openbb_platform/extensions/platform_api/openbb_platform_api/response_models.py](openbb_platform/extensions/platform_api/openbb_platform_api/response_models.py)
- [openbb_platform/extensions/platform_api/openbb_platform_api/utils/api.py](openbb_platform/extensions/platform_api/openbb_platform_api/utils/api.py)
- [openbb_platform/extensions/platform_api/openbb_platform_api/utils/openapi.py](openbb_platform/extensions/platform_api/openbb_platform_api/utils/openapi.py)
- [openbb_platform/extensions/platform_api/openbb_platform_api/utils/widgets.py](openbb_platform/extensions/platform_api/openbb_platform_api/utils/widgets.py)
- [openbb_platform/extensions/platform_api/pyproject.toml](openbb_platform/extensions/platform_api/pyproject.toml)

</details>



This section provides a high-level overview of the primary ways in which the Open Data Platform (ODP) data is consumed within the OpenBB ecosystem. Designed to follow the "connect once, consume everywhere" architecture, these consumption surfaces expose ODP data seamlessly across multiple applications and user interfaces. Each consumption surface caters to different user roles and integration scenarios, ranging from developers consuming data programmatically, to analysts leveraging visual workspaces, to AI agents accessing structured tools.

The main consumption surfaces include:

- Platform API & Workspace Widgets
- MCP Server (AI multi-agent platform)
- Command-Line Interface (CLI)
- Charting Extension
- Desktop Application (Tauri)

Each of these topics is covered in detail on their respective child wiki pages, which are linked throughout this overview.

---

## 5.1 Platform API & Workspace Widgets

The OpenBB Platform API is the centralized backend gateway that exposes ODP data over a RESTful interface implemented on FastAPI. It is launched via the `openbb-api` console command, which typically starts a server bound to `127.0.0.1:6900`. The API dynamically generates an OpenAPI specification covering all registered routers and commands.

From this OpenAPI spec, the system parses detailed metadata (including parameter types, defaults, constraints, and providers) to build a `widgets.json` file. This JSON descriptor defines how OpenBB Workspace UI renders interactive widgets representing each API endpoint. Widgets can be simple input forms, omni widgets supporting free query input, or complex SSRM (Structured Server Response Model) tables tailored for structured tabular responses.

Provider-specific parameters are integrated into the widget schema, enabling Workspace to present relevant options dynamically depending on the data source selected by the user. This declarative approach to UI definition minimizes manual wiring between the backend API and frontend controls.

Users can run the Platform API server locally and connect it in the OpenBB Workspace's "Apps" tab to consume the full range of ODP data interactively in a no-code environment.

For details, see [Platform API & Workspace Widgets](#5.1).

---

## 5.2 MCP Server

The MCP Server represents an AI-centric consumption surface that leverages ODP capabilities for multi-agent coordination and autonomous skill execution. This server discovers, registers, and exposes ODP data and analytic commands as tools and skills that AI agents can invoke programmatically.

The MCP app builds an abstraction layer where settings, discovery mechanisms, and skill invocation workflows are encapsulated, enabling agents to access structured data and analysis endpoints seamlessly. The dynamic `app_import` facility allows new capabilities to be surfaced automatically for AI consumption without manual registration.

This architecture supports advanced AI workflows, enabling conversational agents and multi-agent orchestrators to leverage ODP data and analytics as part of automated decision-making or advisory tasks.

For details, see [MCP Server](#5.2).

---

## 5.3 Command-Line Interface (CLI)

The `openbb-cli` offers a comprehensive command-line environment built on top of the ODP platform. It allows users to issue ODP commands textually and receive structured outputs directly in the terminal. The CLI serves power users, script authors, and automation workflows.

Key aspects of the CLI include:

- **Controllers**: Hierarchical command handlers mapping CLI commands to ODP routers and endpoints.
- **Argparse Translator**: Converts command-line input into structured parameter objects compatible with backend commands.
- **OBBject Registry**: Manages stateful results and cached data objects returned by commands for reuse.
- **Session and Settings Management**: Maintains user session state, preferences, and environment controls.
- **Routines and Output Adapters**: Supports scripting, output formatting, and exporting results in multiple formats (tables, charts, raw data).

The CLI has three main operation modes:
- One-shot commands for quick queries.
- Batch mode processing NDJSON input for automation.
- Interactive REPL mode enabling persistent sessions with command completion and history.

For details, see [Command-Line Interface](#5.3).

---

## 5.4 Charting OBBject Extension

The `openbb_charting` extension provides a unified visual data representation layer for ODP command results. It encapsulates all plotting and charting functionality used throughout the OpenBB ecosystem.

Central components include:

- `charting.py`: Dispatches plot commands to various backends, primarily Plotly.
- `OpenBBFigure`: A core figure class encapsulating charts with consistent styling and interactivity.
- Technical Analysis (`TA`) classes supplying domain-specific overlays and indicators.
- Per-extension view modules that generate charts tailored to specific data domains like equities or economics.

This charting layer integrates tightly with OBBject command results, rendering insightful visualizations seamlessly within the CLI, Workspace, and other consumption surfaces.

For details, see [Charting OBBject Extension](#5.4).

---

## 5.5 Desktop Application (Tauri)

The OpenBB Desktop Application is a cross-platform native client built with a React frontend and a Rust/Tauri backend shell. It bundles the ODP ecosystem into a cohesive GUI for end-users preferring a dedicated desktop experience.

Features include:

- Environment installation and management workflows to streamline setup.
- An extension selector allowing users to manage activated ODP extensions dynamically.
- Tauri handlers providing secure bridges from the frontend UI to backend commands and services.
- Embedded Jupyter Notebook and backend log pages for enhanced developer inspection and history.
- Comprehensive user configuration and preference management within the app.

The Desktop App enhances accessibility by combining analysis, data access, and visualization into a single native interface outside the browser or terminal.

For details, see [Desktop Application (Tauri)](#5.5).

---

## Big Picture: Relation of Consumption Surfaces

```mermaid
flowchart TB
    NL["Natural Language Space"]
    User["User/Agent"]
    CLI["CLI\n(openbb-cli)"]
    API["Platform API\n(openbb-api)"]
    MCP["MCP Server"]
    Charting["Charting Extension\n(openbb_charting)"]
    Desktop["Desktop App\n(React + Rust/Tauri)"]
    Workspace["OpenBB Workspace UI"]
    
    NL -->|Issues commands| CLI
    NL -->|AI Agents use| MCP
    NL -->|Analysts use| Workspace
    CLI --> API
    Workspace --> API
    MCP --> API
    API --> Charting
    Desktop <--> API
    Desktop <--> Charting
    
    classDef codeEntity fill:none,stroke:#000,stroke-width:1px;
    class CLI,API,MCP,Charting,Desktop codeEntity;
```

This diagram illustrates how different consumption surfaces relate to the core ODP backend API. Users or AI agents issue commands via CLI, MCP, or the Workspace UI, all communicating with the same backend API. The charting extension is utilized by these surfaces to render visualizations, while the Desktop App incorporates all these aspects into a unified native experience.

---

## Code Entity Space: Mapping System Names to Code Components

```mermaid
classDiagram
    class openbb_api {
        +uvicorn.run(openbb_platform_api.main:75-79)
        +FastAPI app (openbb_platform_api.app.rest_api:56-120)
        +OpenAPI spec parsing (openbb_platform_api.utils.openapi:69-138)
        +widgets.json generation (openbb_platform_api.utils.widgets:1-195)
    }
    class MCP_server {
        +MCP app construction (server/app.py)
        +tool discovery/settings
        +skills (server/skills.py:24-72)
        +app_import feature (server/app_import.py:10-50)
    }
    class CLI {
        +controllers (cli/openbb_cli/controllers/*.py)
        +argparse translator (cli/openbb_cli/argparse_translator/*.py)
        +OBBject registry (cli/openbb_cli/argparse_translator/obbject_registry.py:40-110)
        +session/settings (cli/openbb_cli/session.py:10-75)
        +output adapters (cli/openbb_cli/controllers/utils.py:20-140)
    }
    class Charting_extension {
        +charting.py dispatch (openbb_charting/charting.py:10-160)
        +OpenBBFigure (openbb_charting/figure.py:5-85)
        +TA classes (openbb_charting/ta.py:10-90)
        +view modules (openbb_charting/views/equity_view.py:15-70)
    }
    class Desktop_app {
        +React frontend (desktop/src/)
        +Rust/Tauri backend (desktop/src-tauri/)
        +Tauri handlers (desktop/src-tauri/handlers.rs:20-100)
        +Jupyter and log pages (desktop/src/components/)
    }
```

This diagram links system names used in documentation and UI (e.g., "CLI", "MCP Server") to specific code modules and file ranges, aiding developers in navigating the codebase for each consumption surface.

---

## Summary

The Open Data Platform supports multiple consumption surfaces optimized for different users and integration needs:

- The **Platform API & Workspace Widgets** form the core backend and UI integration layer providing REST endpoints and dynamic UI controls.
- The **MCP Server** powers AI agent consumption and multi-agent orchestration using ODP capabilities.
- The **CLI** enables text-based command-line access to ODP commands with configurable output and scripting.
- The **Charting Extension** standardizes visualization across CLI, API, and apps with a powerful plotting layer.
- The **Desktop Application (Tauri)** offers a native cross-platform client that combines all capabilities into a user-friendly GUI.

Together, these surfaces implement the "connect once, consume everywhere" philosophy, enabling consistent, extensible, and multi-modal access to financial and economic data from OpenBB.

---

For in-depth technical details and developer guidance on each surface, please refer to their dedicated child pages:

- [Platform API & Workspace Widgets](#5.1)
- [MCP Server](#5.2)
- [Command-Line Interface](#5.3)
- [Charting OBBject Extension](#5.4)
- [Desktop Application (Tauri)](#5.5)

---

### Sources

- `openbb_platform/extensions/platform_api/openbb_platform_api/main.py:1-96`
- `openbb_platform/extensions/platform_api/openbb_platform_api/utils/openapi.py:1-138`
- `openbb_platform/extensions/platform_api/openbb_platform_api/utils/widgets.py:1-195`
- `cli/openbb_cli/controllers/base_platform_controller.py:1-204`
- `cli/openbb_cli/controllers/cli_controller.py:1-193`
- `cli/openbb_cli/controllers/utils.py:1-160`
- `openbb_platform/extensions/platform_api/README.md:1-141`
- Known directory structure and typical file roles (e.g., charting, desktop src)

---

