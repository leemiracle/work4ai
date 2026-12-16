# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [README.md](README.md)
- [docs/spec.md](docs/spec.md)

</details>



This page provides a high-level introduction to **OpenAI MCP Extensions**, an open-source project that builds ChatGPT-specific extensions on top of the Model Context Protocol (MCP) and MCP Apps. The extensions enable developers to build richer, first-class plugins for ChatGPT by layering additional capabilities on the MCP foundation, allowing native-like integration with ChatGPT interfaces.

---

## What is OpenAI MCP Extensions?

OpenAI MCP Extensions augment the MCP ecosystem to enable deeper integration for ChatGPT and its related platforms (ChatGPT Work, Desktop, Mobile) [`README.md:1-3`], [`docs/spec.md:1-30`]. MCP specifies how plugins ("MCP Apps") interact with host environments and share context. These extensions add functionality such as:

- Sidebar, thread, and file entrypoints for MCP Apps [`docs/spec.md:16-19`]
- Composer mentions to link plugin resources into chat [`docs/spec.md:25`]
- Custom file viewers for plugin-defined file types [`docs/spec.md:19`]
- Advanced form elicitation with UI extensions like thumbnail pickers [`docs/spec.md:27`], [`CHANGELOG.md:13`]
- Structured settings support [`docs/spec.md:22`]
- Deep linking, onboarding, and model context updates for richer plugin UX [`docs/spec.md:17,21,23`]

The emphasis is providing granular, ChatGPT-native UX elements while maintaining compatibility with the MCP specification [`README.md:3-4`].

For an in-depth explanation of these extensions and their design rationale, see [The Extensions Specification](#2).

Sources: `README.md:1-4`, `docs/spec.md:1-30`, `CHANGELOG.md:1-14`

---

## Repository Layout and Components Overview

The codebase is organized as a monorepo with distinct packages and directories serving different roles in extensions development:

```mermaid
flowchart TD
  subgraph Repo ["OpenAI MCP Extensions Repository"]
    direction TB

    Docs["docs/spec.md\n(OpenAI MCP Extensions Specification)"]
    TS_SDK["typescript/\nTypeScript SDK\n(@openai/mcp-extensions)"]
    PY_SDK["python/\nPython SDK\n(openai-mcp-extensions)"]
    Plugin["plugins/bits-and-bolts/\nBits & Bolts Example Plugin"]
    CI["ci/\nCI, Release & Distribution"]
  end

  Docs ---|"Defines extensions spec"| TS_SDK
  Docs ---|"Defines extensions spec"| PY_SDK
  TS_SDK --->|"Used by MCP Servers & Apps"| Plugin
  PY_SDK --->|"Used by MCP Servers"| Plugin
  Plugin --->|"Example of all extensions"| Docs
  CI --- Repo
```

- **`docs/spec.md`**: The formal specification of MCP extensions, detailing each extension type and its interaction with MCP and ChatGPT platforms [`docs/spec.md:1-30`].
- **TypeScript SDK (`typescript/`)**: SDK for MCP servers and apps, providing server-side helpers, app-side runtime clients, and shared utilities [`README.md:45-47`].
- **Python SDK (`python/`)**: Python API mirroring the spec, mainly targeting MCP server implementations [`README.md:46-48`].
- **Bits & Bolts Example Plugin (`plugins/bits-and-bolts/`)**: A fully featured demo plugin showcasing usage of all MCP extensions [`README.md:5-11`, `CHANGELOG.md:1-37`].
- **CI and Release Tooling**: GitHub workflows, release automation, package validation, and marketplace packaging.

Each component is designed to interoperate smoothly, with the SDKs following the specification and the demo plugin serving as a reference implementation.

For details, see [Repository Layout & Conventions](#1.2).

Sources: `README.md:1-55`, `docs/spec.md:1-30`

---

## Key System Entities and Their Relationships to Code Artifacts

Below we map the conceptual spaces from natural language ChatGPT features to concrete codebase entities, illustrating how users experience plugin extensions and what code elements implement them.

### Diagram 1: MCP Extensions Feature Space to SDK and Spec Artifacts

```mermaid
graph LR
  NL["Natural Language Feature Space"]
  CE["Code Entity Space"]

  NL -->|"Defines Extensions"| CE_1["docs/spec.md\n(openai/ui entrypoints, forms, mentions, settings)"]
  CE_1 -->|"Implemented By"| CE_2["typescript/src/server/extensions.ts\nmentions.ts\nforms/\nsettings.ts\nui.ts"]
  CE_1 -->|"Mirrored By"| CE_3["python/openai_mcp_extensions/\nextensions.py\nmentions.py\nforms.py\nsettings.py\nui.py"]
  CE_2 -->|"Consumed By"| CE_4["plugins/bits-and-bolts/src/server/"]
  CE_4 -->|"Demonstrated In"| NL

  NL --> "ChatGPT UI & UX"
  CE --> "SDKs & Plugin Code"
```

This shows how the specification (`docs/spec.md`) defines interfaces used in the TypeScript and Python SDKs to declare extension behaviors, which are exemplified by the Bits & Bolts plugin.

### Diagram 2: MCP Extensions Repository Layout to Main Roles & Artifacts

```mermaid
graph TB
  Repo["OpenAI MCP Extensions Repo"]

  Repo --> Docs["docs/spec.md\n(Extension Spec)"]
  Repo --> TS_SDK["typescript/\nSDK for Server & App"]
  Repo --> PY_SDK["python/\nPython SDK & Protocol"]
  Repo --> Plugin["plugins/bits-and-bolts/\nExample Plugin"]
  Repo --> CI["CI & Release Automation"]

  TS_SDK --> TS_Server["typescript/src/server/\nDeclare & Serve Extensions"]
  TS_SDK --> TS_App["typescript/src/app/\nClient-side Runtime Helpers"]
  TS_SDK --> TS_Shared["typescript/src/shared/\nTypes & Utils"]

  Plugin --> Plugin_Server["src/server/\nCatalog, Forms, Register"]
  Plugin --> Plugin_App["src/app/\nUI & 3D Viewer"]

  CI --> GitHub_WF["GitHub Workflows\nrelease-please, lint, build"]
  CI --> Validation["Package Validation Scripts"]
  CI --> Marketplace["Marketplace Packaging"]
```

This diagram clarifies how directories map to roles in development and deployment.

Sources: `README.md:1-55`, `docs/spec.md:1-30`

---

## How It All Fits Together

1. **Extensions Specification** (`docs/spec.md`) defines the new capabilities layered on MCP and MCP Apps, specifying JSON schemas, metadata fields (like `_meta["openai/ui"]`), and supported UI components such as entrypoints, mentions, and forms [`docs/spec.md:1-131`].

2. **TypeScript SDK** implements helpers to declare extension metadata on servers and support app-side runtime APIs in the iframe environment that MCP Apps run in [`README.md:45-47`, `CHANGELOG.md:30-37`].

3. **Python SDK** provides a mirror of the extensions specification for Python-based MCP Servers, supporting plugin backend implementations that prefer Python [`README.md:46-48`, `CHANGELOG.md:15-18`].

4. **Bits & Bolts Plugin** uses both SDKs culminating in a real-world plugin that exercises all extensions: custom sidebar entries, thread tabs, file viewers, composer mentions, forms with thumbnails, and others [`README.md:5-11`, `CHANGELOG.md:1-37`].

5. **CI and Release Tooling** automation ensures code quality, versioning, packaging, and publishing both to public registries (npm, PyPI) and the OpenAI Agent Marketplace with manifests.

Sources: `README.md:1-64`, `docs/spec.md:1-131`, `CHANGELOG.md:1-37`

---

## Child Pages for In-Depth Information

This overview is purposefully high-level. For detailed guides and technical walkthroughs, visit:

| Section | Topic | Description |
|---------|-------|-------------|
| [Getting Started](#1.1) | Getting Started | Installation of SDKs, running the Bits & Bolts demo plugin, and repository tooling (pnpm workspace, linting, dev commands) [`README.md:5-50`] |
| [Repository Layout & Conventions](#1.2) | Repository Layout & Conventions | Directory structure, contribution guidelines (`AGENTS.md`), security policy, licensing [`README.md:61-64`] |
| [The Extensions Specification](#2) | Extensions Spec Overview | Core design and specification of how OpenAI extensions layer on MCP [`docs/spec.md:1-30`] |
| [TypeScript SDK (@openai/mcp-extensions)](#3) | TypeScript SDK Details | Server-side and app-side APIs, shared types [`README.md:47`, `CHANGELOG.md:30-37`] |
| [Python SDK (openai-mcp-extensions)](#4) | Python SDK Details | Python API mirroring the spec, form elicitation protocol [`README.md:48`, `CHANGELOG.md:15-18`] |
| [Bits & Bolts Example Plugin](#5) | Example Plugin | Full demo plugin with server and app UI code [`README.md:5-11`] |
| [CI, Release & Distribution](#6) | Automation and Release | GitHub Actions workflows, release automation and packages [`README.md:59`] |
| [Glossary](#7) | Glossary | Terminology and file pointers [`README.md:52-53`] |

Sources: `README.md:5-64`, `docs/spec.md:1-30`, `CHANGELOG.md:1-37`

---

This page sets the stage for navigating the OpenAI MCP Extensions project, explaining its scope as a ChatGPT-centric layering atop MCP, the codespace organization, and how main components relate. Developers can then dive into targeted child pages to explore specific subsystems or get started building MCP extensions with provided SDKs and examples [`README.md:1-64`].

Sources: `README.md:1-64`

---

# Page: Getting Started

# Getting Started

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/scripts/rehearse_releases.mjs](.github/scripts/rehearse_releases.mjs)
- [.prettierignore](.prettierignore)
- [README.md](README.md)
- [pnpm-lock.yaml](pnpm-lock.yaml)
- [typescript/package.json](typescript/package.json)

</details>



This page guides you through the initial steps for working with the OpenAI MCP Extensions codebase. It covers installing the SDKs (`[typescript/package.json:1-77]()`), running the Bits & Bolts example plugin (`[README.md:5-12]()`), understanding the repo's tooling setup including pnpm workspace configuration, package.json scripts, linting and formatting tools, `.prettierignore` (`[.prettierignore:1-12]()`), and local development commands.

---

## 1. Installing the SDKs

OpenAI MCP Extensions provides two main SDKs to build MCP Servers and Apps:

- **TypeScript SDK**: Available under the `typescript/` directory as the package `@openai/mcp-extensions` (`[typescript/package.json:1-3]()`). This package supports both the server-side (`[typescript/package.json:16-19]()`) and app-side (`[typescript/package.json:11-14]()`) integration for MCP plugins.  
- **Python SDK**: Available under the `python/` directory as the package `openai-mcp-extensions`. This is for server implementations written in Python.

To add the SDKs to your MCP server or app project:
- For TypeScript, install the SDK package with your preferred package manager (using `pnpm` recommended to stay consistent with the workspace configuration) (`[README.md:45-47]()`).  
- For Python, install the `openai-mcp-extensions` package via PyPI or from source (`[README.md:48-48]()`).

Sources:
- `README.md:1-64`
- `typescript/package.json:1-77`

---

## 2. Trying the Bits & Bolts Plugin

The "Bits & Bolts" plugin serves as a showcase of MCP Extensions capabilities (`[README.md:5-12]()`). It demonstrates:
- Sidebar entrypoints allowing access from the ChatGPT sidebar (`[README.md:15-20]()`).  
- File extension handlers to render custom file viewers (`[README.md:21-26]()`).  
- Composer mentions to search and reference plugin resources in messages (`[README.md:27-32]()`).  
- Extended forms supporting thumbnail selectors (`[README.md:33-38]()`).

### How to try it out:
1. Install the **Bits & Bolts Remote** plugin in ChatGPT via the provided plugin directory link (`[README.md:5-8]()`).  
2. Open the plugin using the sidebar to explore its Parts Library UI as shown in the provided documentation screenshots (`[README.md:8-12]()`).  

Sources:
- `README.md:1-64`

---

## 3. Repository Tooling Overview

This repository is structured as a **pnpm workspace** managing several interconnected packages including the core SDKs (`[typescript/package.json:1-77]()`), example plugins, and automation scripts like `rehearse_releases.mjs` (`[.github/scripts/rehearse_releases.mjs:1-33]()`).

### 3.1. pnpm Workspace
- The workspace setup manages packages under `typescript/`, `python/`, and `plugins/bits-and-bolts/` (`[pnpm-lock.yaml:1-65]()`).
- The package manager handles workspace dependencies, linking local packages like `@openai/mcp-extensions` via workspace protocols (`[pnpm-lock.yaml:47-49]()`).

### 3.2. package.json Scripts & Build Configuration
Key scripts defined in `typescript/package.json` (`[typescript/package.json:24-31]()`) include:
- `build`: Compiles TypeScript via `tsc -p tsconfig.build.json` and runs packaging scripts (`[typescript/package.json:25]()`).
- `types`: Runs type checking without emitting files via `tsc --noEmit` (`[typescript/package.json:26]()`).
- `test`: Executes test suites (`[typescript/package.json:29]()`).
- `test:package`: Runs package smoke tests (`[typescript/package.json:30]()`).

### 3.3. Formatting & Ignore Configuration
Formatting tools rely on Prettier and ignore patterns defined in `.prettierignore` (`[.prettierignore:1-12]()`), which excludes build artifacts, virtual environments, and lock files:
```text
node_modules/
.venv/
.ruff_cache/
__pycache__/
*.egg-info/
dist/
build/
.local/
.test-build/
.pytest_cache/
pnpm-lock.yaml
python/uv.lock
```

Sources:
- `typescript/package.json:1-77`
- `pnpm-lock.yaml:1-65`
- `.prettierignore:1-13`
- `.github/scripts/rehearse_releases.mjs:1-33`

---

## 4. Local Development Commands

To facilitate local development, use workspace package scripts with `pnpm`:

- **Build TypeScript SDK**:  
  ```bash
  pnpm --filter @openai/mcp-extensions build
  ```
- **Run Type Checks**:  
  ```bash
  pnpm --filter @openai/mcp-extensions types
  ```
- **Run Tests**:  
  ```bash
  pnpm --filter @openai/mcp-extensions test
  ```
- **Rehearse Releases (Dry-run)**:  
  ```bash
  node .github/scripts/rehearse_releases.mjs /tmp/release-please-temp
  ```

Sources:
- `typescript/package.json:24-31`
- `.github/scripts/rehearse_releases.mjs:1-33`

---

## 5. Architecture & Data Flow

The following diagrams bridge the Natural Language Space (ChatGPT UI and user interaction) to the Code Entity Space (TypeScript SDKs, MCP Server, and Plugin App UI components).

Title: "MCP Extensions Runtime Data Flow"
```mermaid
flowchart LR
  subgraph Natural_Language_Space["Natural Language Space"]
    UI["ChatGPT UI"]
    User["User Interaction"]
  end

  subgraph MCP_Runtime["MCP Runtime"]
    Host["ChatGPT Host"]
    ExtSDK["@openai/mcp-extensions"]
  end

  subgraph Code_Entity_Space["Code Entity Space"]
    Server["Bits & Bolts MCP Server"]
    App["Plugin App iframe UI"]
    TypeScriptPkg["typescript/package.json"]
  end

  User -->|Interacts| UI
  UI -->|Invokes Extensions| Host
  Host -->|Transports API Calls| Server
  Server -->|Responds via MCP protocol| App
  ExtSDK -->|Provides Helpers| Server
  ExtSDK -->|Provides Transport| App
  TypeScriptPkg -->|Builds dist/index.js| ExtSDK
```
Sources:
- `README.md:1-64`
- `typescript/package.json:1-77`

Title: "Tooling and Release Automation Flow"
```mermaid
flowchart TD
  subgraph Tooling_Space["Tooling & Automation Space"]
    PrettierIgnore[".prettierignore"]
    RehearseScript[".github/scripts/rehearse_releases.mjs"]
    PackageJson["typescript/package.json"]
  end

  subgraph Execution_Flow["Execution Flow"]
    CheckPrettier["Prettier Check Format"]
    RunBuild["pnpm run build"]
    RunRehearse["Rehearse Release Dry-Run"]
  end

  PrettierIgnore -->|Excludes dist/ and node_modules/| CheckPrettier
  PackageJson -->|Defines build scripts| RunBuild
  RehearseScript -->|Validates release-please manifest & changelog| RunRehearse
```
Sources:
- `.prettierignore:1-13`
- `.github/scripts/rehearse_releases.mjs:1-33`
- `typescript/package.json:24-31`

---

# Summary

This page covered installing SDKs (`[typescript/package.json:1-77]()`), running the Bits & Bolts plugin (`[README.md:5-12]()`), repository tooling (`[.prettierignore:1-12]()`, `[typescript/package.json:24-31]()`), local dev commands, and architecture data flows.

Sources:
- `README.md:1-64`
- `typescript/package.json:1-77`
- `.prettierignore:1-13`
- `.github/scripts/rehearse_releases.mjs:1-33`

---

# Page: Repository Layout & Conventions

# Repository Layout & Conventions

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/ISSUE_TEMPLATE/config.yml](.github/ISSUE_TEMPLATE/config.yml)
- [.github/ISSUE_TEMPLATE/issue.yml](.github/ISSUE_TEMPLATE/issue.yml)
- [AGENTS.md](AGENTS.md)
- [README.md](README.md)
- [python/README.md](python/README.md)

</details>



This page provides a detailed directory-by-directory overview of the repository structure of **openai/mcp-extensions**, important contribution and agent conventions (`AGENTS.md` [AGENTS.md:1-7]()), issue tracking configuration (`.github/ISSUE_TEMPLATE/config.yml:1-2`), security considerations, and licensing information (`README.md:61-63` [README.md:61-63]()). The intent is to familiarize contributors and maintainers with the organization of the codebase, key conventions to follow when contributing, and how governance is structured. This is a LEAF page without child pages.

---

## 1. Repository Directory Structure

The repository is organized to separate documentation/specifications, SDK implementations, example plugins, issue templates, and CI/release automation scripts into well-defined directories and files.

### Key Top-Level Directories and Files

- **`docs/`**  
  Contains specification documents (`docs/spec.md`) defining the extension mechanisms layered on top of MCP via `_meta` namespaces, along with integration patterns (`docs/patterns.md`) [README.md:52-53]().

- **`typescript/`**  
  TypeScript SDK implementation split between server helpers, app-side client helpers (in-iframe), and shared utilities/types (`typescript/README.md`) [README.md:47]().

- **`python/`**  
  Python SDK packages mirroring the TypeScript SDK API surface for extensions, including `openai_mcp_extensions` and `openai_mcp_form_protocol` (`python/README.md`) [README.md:48]().

- **`plugins/bits-and-bolts/`**  
  A comprehensive example plugin demonstrating all extension features, built as a CAD parts plugin (`plugins/bits-and-bolts/`) [README.md:55]().

- **`.github/ISSUE_TEMPLATE/`**  
  Contains structured issue forms (`.github/ISSUE_TEMPLATE/issue.yml:1-22`) and configuration rules (`.github/ISSUE_TEMPLATE/config.yml:1-2`) for reporting problems or requesting improvements.

- **`.github/workflows/`**  
  CI pipelines and release automation configuration workflows for linting, building, testing, and publishing.

### Directory Layout Diagram

```mermaid
flowchart TD
  A["root"] --> B["docs"]
  A --> C["typescript"]
  A --> D["python"]
  A --> E["plugins-bits-and-bolts"]
  A --> F["github-workflows"]
  A --> G["github-issue-template"]
  G --> G1["issue.yml"]
  G --> G2["config.yml"]
  E --> E1["src-server"]
  E --> E2["src-app"]
  E --> E3["assets"]
  C --> C1["src-server"]
  C --> C2["src-app"]
  C --> C3["src-shared"]
  D --> D1["openai_mcp_extensions"]
  D --> D2["openai_mcp_form_protocol"]
```

Sources: `README.md`, `.github/ISSUE_TEMPLATE/issue.yml`, `.github/ISSUE_TEMPLATE/config.yml`, `AGENTS.md`

---

## 2. Contribution and Agent Conventions

### Agent and Extension Conventions

- Contributors and AI agents should use the repository as a reference when building MCP apps and servers, consulting `docs/spec.md` for API contracts, and utilizing `docs/patterns.md` alongside `plugins/bits-and-bolts/` for integration best practices ([AGENTS.md:1-7]()).
- Standard MCP tools and interactive views reference the core MCP specification and MCP Apps specification ([AGENTS.md:7]()).

### Issue Templates & Reporting Policy

- Issue submissions are standardized via `.github/ISSUE_TEMPLATE/issue.yml`, requiring details, validation checks, and proper investigation descriptions ([.github/ISSUE_TEMPLATE/issue.yml:1-21]()).
- Blank issues are explicitly disabled via `.github/ISSUE_TEMPLATE/config.yml` to maintain quality and structured feedback ([.github/ISSUE_TEMPLATE/config.yml:1]()).

Sources: `AGENTS.md`, `.github/ISSUE_TEMPLATE/issue.yml`, `.github/ISSUE_TEMPLATE/config.yml`

---

## 3. License

This project is licensed under the **Apache License Version 2.0**, as specified in the repository root (`README.md:61-63` [README.md:61-63]()).

### Highlights of the License

- Grants a worldwide, royalty-free, non-exclusive license to use, reproduce, prepare derivative works, distribute, and publicly perform or display the work.
- Contributions submitted to this repository are covered under the same license terms.
- Requires redistribution of the license text and prominent notices on modifications.

Sources: `README.md`

---

## 4. Bridging Natural Language Concepts to Code Entities

The repository centers around MCP Extensions, which are mechanism specifications layered on MCP/MCP Apps via the `_meta` namespace. These bridging diagrams map conceptual features of the extensions framework to actual code entities located in the TypeScript SDK and Python SDK.

### Natural Language to TypeScript Server API Mapping

```mermaid
flowchart TD
  NL["NaturalLanguageFeatures"] --> NSM["MetaNamespaces"]
  NSM --> EXT["ExtensionsMetadata"]
  EXT --> ETS["typescript/src/server/extensions.ts"]
  EXT --> MTS["typescript/src/server/mentions.ts"]
  EXT --> RTS["typescript/src/server/resources.ts"]
  EXT --> STS["typescript/src/server/settings.ts"]
  EXT --> UTS["typescript/src/server/ui.ts"]
  EXT --> FMS["typescript/src/server/forms/"]
```

Sources: `typescript/` codebase, `docs/spec.md`

### Natural Language to Python SDK Mapping

```mermaid
flowchart TD
  NL2["NaturalLanguageFeatures"] --> NSM2["MetaNamespaces"]
  NSM2 --> EXT2["ExtensionsMetadataLayer"]
  EXT2 --> EPY["python/openai_mcp_extensions/extensions.py"]
  EXT2 --> MPY["python/openai_mcp_extensions/mentions.py"]
  EXT2 --> RPY["python/openai_mcp_extensions/resources.py"]
  EXT2 --> SPY["python/openai_mcp_extensions/settings.py"]
  EXT2 --> UIPY["python/openai_mcp_extensions/ui.py"]
  EXT2 --> FPPY["python/openai_mcp_form_protocol/_elicitation.py"]
```

Sources: `python/README.md`, `python/openai_mcp_extensions/`

---

# Page: The Extensions Specification

# The Extensions Specification

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [docs/spec.md](docs/spec.md)

</details>



The Extensions Specification defines the set of extensions built atop the foundational Model Context Protocol (MCP) and MCP Apps specifications. These extensions enable deeper integration with ChatGPT platforms, including ChatGPT Work, Desktop, and mobile clients, allowing developers to create richer, more interactive plugins and features that extend beyond baseline MCP capabilities.

This specification is captured primarily in the repository’s `docs/spec.md` file and details how extensions leverage `_meta` namespaces within MCP data structures to layer new functionality [docs/spec.md:1-9](). Most developers engage with these extensions through the provided TypeScript and Python SDKs, which encapsulate and simplify adherence to the specification.

Sources: `docs/spec.md:1-9`()

## Platform Support

Web refers to the Work browser, excluding classic ChatGPT. Platform support varies by client environment and feature family, as outlined below from `docs/spec.md`:

| Feature | Desktop | Web | iOS | Android |
| --- | --- | --- | --- | --- |
| Global entrypoint | Supported | Supported | Supported | Supported |
| Deep links | Supported | Supported | Supported | Not supported |
| Thread entrypoint | Supported | Supported | Supported | Supported |
| File entrypoint | Supported | Not supported | Not supported | Not supported |
| Resource display modes | Supported | Supported | Supported | Supported |
| Plugin onboarding | Supported | Supported | Supported | Supported |
| Structured settings | Supported | Supported | Supported | Supported |
| Extended model context | Supported | Supported | Supported | Supported |
| WebMCP | Supported | Not supported | Not supported | Not supported |
| Composer at-mentions | Supported | Supported | Not supported | Not supported |
| Extended message sending | Supported | Supported | Supported | Supported |
| Extended forms | Supported | Supported | Not supported | Not supported |
| File resources | Supported | Not supported | Not supported | Not supported |
| File opening | Supported | Not supported | Not supported | Not supported |

Sources: `docs/spec.md:10-30`()

---

## Core Extension Feature Families

The extensions specification encompasses several functional areas. As a parent documentation page, this section provides a high-level overview. For detailed implementation guides and specifications, refer to the dedicated child pages below.

### 2.1 App Entrypoints & Display Modes

MCP Apps can be opened directly via static entrypoints rather than relying solely on model calls. Servers register entrypoints such as global sidebar apps, conversation thread tabs, or file extension handlers using `_meta["openai/ui"]["entrypoints"]`. Titles, custom icons, deep links, and plugin onboarding flows integrate these apps into the host navigation.

For detailed descriptions of entrypoints, icon priority resolution, display modes, deep links, and the platform support matrix, see [App Entrypoints & Display Modes](#2.1).

Sources: `docs/spec.md:40-131`()

### 2.2 Resources, Mentions & Model Context

This domain covers how MCP extensions support rich resource interactions, including composer at-mentions, resource search and display modes, filesystem access, local file opening requests, and dynamic updates to the AI model context (`ui/update-model-context`) with thumbnails and named context groups.

For comprehensive protocol and integration details, see [Resources, Mentions & Model Context](#2.2).

Sources: `docs/spec.md:10-30`()

### 2.3 Forms & Elicitation

OpenAI’s form elicitation protocol defines a standardized schema and messaging framework to collect structured multi-round-trip user inputs. It includes advanced input types, resource pickers, thumbnail selections (`x-openai-thumbnail`), and suggested values to streamline data collection.

For schema specifications and elicitation flows, see [Forms & Elicitation](#2.3).

Sources: `CHANGELOG.md:13-13`, `CHANGELOG.md:27-27`()

### 2.4 Structured Settings

Structured settings allow plugins to expose user-configurable settings via structured schemas defined in `openai/settings`. This replaces legacy setting entrypoints with robust data validation and declarative UI layout hints.

For details on the settings schema and layout options, see [Structured Settings](#2.4).

Sources: `CHANGELOG.md:36-36`()

### 2.5 Implementation Patterns & Best Practices

Guidance from `docs/patterns.md` covers architectural patterns such as explicit vs. background context management, WebMCP app tools, client-side caching (stale-while-revalidate), host styling alignment, safe-area insets, and version gating for robust extension deployment.

For architectural patterns and best practices, see [Implementation Patterns & Best Practices](#2.5).

Sources: `docs/spec.md:1-9`()

---

# Bridging Natural Language Descriptions to Code Entities

The following diagrams map abstract user-facing extension behaviors and metadata namespaces to concrete code entities within the repository.

### Diagram 1: From User Actions to Server Code Entities

```mermaid
graph TD
  User["UserAction"]
  UI["ChatGPTHostUI"]
  SDKApp["AppSdkTransport\n(typescript/src/app)"]
  SDKServer["ServerSdkRouter\n(typescript/src/server)"]
  MCPServer["McpServerLogic\n(plugins/bits-and-bolts/src/server)"]
  ExtensionsTs["ExtensionsHandler\n(typescript/src/server/extensions.ts)"]
  MentionsTs["MentionsHandler\n(typescript/src/server/mentions.ts)"]
  ResourcesTs["ResourcesHandler\n(typescript/src/server/resources.ts)"]

  User -->|Trigger| UI
  UI -->|RpcMessage| SDKApp
  SDKApp -->|HttpTransport| SDKServer
  SDKServer --> MCPServer
  SDKServer --> ExtensionsTs
  SDKServer --> MentionsTs
  SDKServer --> ResourcesTs
```

This diagram illustrates how user-driven events in the host UI flow through app-side transports to server-side router helpers and specific extension modules.

Sources: `docs/spec.md:31-65`(), `typescript/src/server/extensions.ts:1-50`(), `typescript/src/server/mentions.ts:1-50`(), `typescript/src/server/resources.ts:1-50`()

### Diagram 2: Metadata Namespaces to Feature Code Mapping

```mermaid
graph LR
  MetaRoot["_metaNamespace"]
  UIExt["openai/ui"]
  ResExt["openai/resources"]
  FormsExt["openai/elicitation"]
  SettingsExt["openai/settings"]

  UIExt --> EntryPoints["EntrypointMeta\n(Global, Thread, File)"]
  ResExt --> Mentions["MentionsAndFiles\n(Search & Thumbnails)"]
  FormsExt --> Forms["FormProtocol\n(Schemas & Pickers)"]
  SettingsExt --> Settings["StructuredSettings\n(Schemas & Layouts)"]

  EntryPoints --> HostRuntime["ChatGPTHostRuntime"]
  Mentions --> HostRuntime
  Forms --> HostRuntime
  Settings --> HostRuntime
```

This figure maps core `_meta` namespaces in MCP extensions to their respective functional module definitions and how they are parsed by the host runtime.

Sources: `docs/spec.md:31-65`(), `CHANGELOG.md:1-37`()

---

# References

- `docs/spec.md` — Full specification overview and platform support matrix.
- `CHANGELOG.md` — Recent protocol changes and deprecations.
- `typescript/src/server/` — Server-side TypeScript SDK extension modules.
- `plugins/bits-and-bolts/src/server` — Example reference plugin server implementation.

Sources: `docs/spec.md:1-40`(), `CHANGELOG.md:1-37`()

---

# Page: App Entrypoints & Display Modes

# App Entrypoints & Display Modes

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/spec.md](docs/spec.md)
- [resources/01-global-library.png](resources/01-global-library.png)

</details>



This page covers the technical specifications and implementation details for OpenAI MCP Extensions supporting global, thread, and file entrypoints, resource display modes, deep linking, icon and title resolution, plugin onboarding, and the platform support matrix within the ChatGPT ecosystem.

---

## Purpose and Scope

OpenAI MCP Extensions build on top of the Model Context Protocol (MCP) and MCP Apps to enable rich, native-feeling UI integrations across desktop, web, and mobile environments. This page provides full technical documentation on:
- Static app entrypoints (`global`, `thread`, and `file`) defined via `_meta` namespaces [docs/spec.md:40-49]().
- Icon resolution priority and title extraction algorithms [docs/spec.md:55-75]().
- Resource display modes and platform capabilities [docs/spec.md:14-30]().
- Deep link URI structures and navigation [docs/spec.md:120-131]().

Sources: `docs/spec.md:1-50`

---

## Platform Support Matrix

The capabilities of MCP extensions vary across deployment targets. The platform support matrix defines availability across Desktop, Web (Work browser excluding classic ChatGPT), iOS, and Android:

| Feature | Desktop | Web | iOS | Android |
| :--- | :--- | :--- | :--- | :--- |
| Global entrypoint | Supported [docs/spec.md:16-16]() | Supported [docs/spec.md:16-16]() | Supported [docs/spec.md:16-16]() | Supported [docs/spec.md:16-16]() |
| Deep links | Supported [docs/spec.md:17-17]() | Supported [docs/spec.md:17-17]() | Supported [docs/spec.md:17-17]() | Not supported [docs/spec.md:17-17]() |
| Thread entrypoint | Supported [docs/spec.md:18-18]() | Supported [docs/spec.md:18-18]() | Supported [docs/spec.md:18-18]() | Supported [docs/spec.md:18-18]() |
| File entrypoint | Supported [docs/spec.md:19-19]() | Not supported [docs/spec.md:19-19]() | Not supported [docs/spec.md:19-19]() | Not supported [docs/spec.md:19-19]() |
| Resource display modes | Supported [docs/spec.md:20-20]() | Supported [docs/spec.md:20-20]() | Supported [docs/spec.md:20-20]() | Supported [docs/spec.md:20-20]() |
| Plugin onboarding | Supported [docs/spec.md:21-21]() | Supported [docs/spec.md:21-21]() | Supported [docs/spec.md:21-21]() | Supported [docs/spec.md:21-21]() |
| Structured settings | Supported [docs/spec.md:22-22]() | Supported [docs/spec.md:22-22]() | Supported [docs/spec.md:22-22]() | Supported [docs/spec.md:22-22]() |

Sources: `docs/spec.md:10-30`

---

## Server Capabilities & Discovery

Servers advertise support for extensions during the initialization handshake or via discovery methods [docs/spec.md:31-39](). Depending on the MCP protocol version, capability locations differ:

| MCP Protocol Version | Result | Capability Location |
| :--- | :--- | :--- |
| `2026-07-28` or newer | `server/discover` [docs/spec.md:37-37]() | `capabilities["extensions"]` [docs/spec.md:37-37]() |
| `2025-11-25` or earlier | `initialize` [docs/spec.md:38-38]() | `capabilities["extensions"]` or legacy `capabilities["experimental"]` [docs/spec.md:38-38]() |

Sources: `docs/spec.md:31-39`

---

## MCP App Entrypoints & Metadata

While standard MCP Apps are invoked dynamically by the model [docs/spec.md:40-43](), OpenAI extensions support up to three static entrypoints [docs/spec.md:44-49]():
1. **Global**: Available in primary sidebar navigation [docs/spec.md:46-46]().
2. **Thread**: Available as a content tab within an active thread [docs/spec.md:47-47]().
3. **File**: File extension handler rendering matching files referenced across threads [docs/spec.md:48-48]().

Entrypoints are registered by adding entries to `_meta["openai/ui"]["entrypoints"]` [docs/spec.md:52-52]() in the tool registration schema. Note that `_meta["ui"]["visibility"]` fields controlling model versus user visibility are ignored when an app is invoked as an entrypoint [docs/spec.md:53-53]().

### Icon Resolution Priority

Icons identify MCP servers within navigation panes and are resolved in strict priority order [docs/spec.md:59-63]():
1. The `icons` property defined in the MCP App’s `tools/list` entry [docs/spec.md:61-61]().
2. The MCP Server icon for local servers (`_meta["io.modelcontextprotocol/serverInfo"]["icons"]` in `server/discover`, or `serverInfo["icons"]` in `initialize`) [docs/spec.md:62-62]().
3. A generic fallback icon [docs/spec.md:63-63]().

### Title Resolution Priority

All entrypoints render with an explicit title resolved via the first defined property on the MCP App's `tools/list` entry [docs/spec.md:65-74]():
- `title` [docs/spec.md:72-72]()
- `annotations["title"]` [docs/spec.md:73-73]()
- `name` [docs/spec.md:74-74]()

Sources: `docs/spec.md:40-75`

---

## Global Entrypoint & Deep Links

Global entrypoints expose apps that users can open fullscreen from the primary navigation [docs/spec.md:76-78]().

### Behavior & Schema

- On Desktop, requests targeting the current thread (such as `ui/update-model-context` and `ui/message`) use the global entrypoint's bound thread [docs/spec.md:84-85]().
- The server MUST accept `{}` as tool arguments when the entrypoint opens [docs/spec.md:86-86]().

```ts
interface GlobalEntrypoint {
  type: "global";
}
```
[docs/spec.md:89-93]()

### Example Tool Definition

```json
{
  "name": "cad.library",
  "inputSchema": {
    "type": "object"
  },
  "_meta": {
    "ui": {
      "resourceUri": "ui://bits-and-bolts/library"
    },
    "openai/ui": {
      "entrypoints": [
        {
          "type": "global"
        }
      ]
    }
  }
}
```
[docs/spec.md:99-118]()

### Deep Links

Deep links navigate directly to a particular path within a global entrypoint [docs/spec.md:120-122]().
- Desktop scheme: `codex` [docs/spec.md:125-125]()
- iOS scheme: `chatgpt` [docs/spec.md:126-126]()
- Format: `{scheme}://plugins/{pluginId}@{marketplace}/app/{toolName}?path={encodedAppRelativePath}` [docs/spec.md:128-129]()

Sources: `docs/spec.md:76-131`

---

## Natural Language to Code Entity Space

### Diagram 1: Entrypoint Definitions and Manifest Mapping

```mermaid
graph TD
  NLP_Global["NaturalLanguage:GlobalEntrypoint"] --> Code_Meta["_meta[\"openai/ui\"][\"entrypoints\"]"]
  NLP_Thread["NaturalLanguage:ThreadEntrypoint"] --> Code_Meta
  NLP_File["NaturalLanguage:FileEntrypoint"] --> Code_Meta
  Code_Meta --> Code_ToolList["tools/list"]
  Code_ToolList --> Code_Icons["tools/list[].icons"]
  Code_ToolList --> Code_Titles["tools/list[].title"]
  Code_Icons --> Code_ServerInfo["_meta[\"io.modelcontextprotocol/serverInfo\"][\"icons\"]"]
```
Sources: `docs/spec.md:40-75`

### Diagram 2: Display Modes and Platform Routing

```mermaid
graph TD
  NLP_Modes["NaturalLanguage:ResourceDisplayModes"] --> Code_UI["_meta[\"ui\"][\"resourceUri\"]"]
  Code_UI --> Platform_Desktop["Platform:DesktopSupport"]
  Code_UI --> Platform_Web["Platform:WebSupport"]
  Code_UI --> Platform_iOS["Platform:IOSSupport"]
  Code_UI --> Platform_Android["Platform:AndroidSupport"]
```
Sources: `docs/spec.md:14-30`, `docs/spec.md:100-118`

---

## Visual References

- **Global Entrypoint UI Sample:**
  ![Global CAD Parts Library](resources/01-global-library.png)

Sources: `resources/01-global-library.png`

---

# Page: Resources, Mentions & Model Context

# Resources, Mentions & Model Context

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [docs/spec.md](docs/spec.md)

</details>



This page covers the technical details of ChatGPT MCP Extensions related to resource management, at-mentions in the composer, filesystem access, UI updates, model context enrichment, and thumbnail handling. These extensions enhance integration in ChatGPT desktop and related platforms, permitting resource search and display, local file opening, dynamic model context updates, and visual thumbnails. The implementations leverage `_meta` namespaces layered on top of the MCP protocol, utilizing server and app APIs defined in the specification and SDKs [docs/spec.md:1-30](), [CHANGELOG.md:1-36]().

---

## 1. Overview

The resource, mention, and model context extension family provides functionality around:

- At-mentions in the composer for resources (users, threads, or plugin objects) via the `openai/mentions` server capability [CHANGELOG.md:1-26]()
- Searching and displaying resource metadata, descriptors, and thumbnails [docs/spec.md:1-30]()
- Accessing local files and safe file opening (`ui/open-local-file`) [docs/spec.md:1-30]()
- UI-triggered model context updates (`ui/update-model-context`) and context groups (`_meta["openai/group"]`) [docs/spec.md:1-30](), [CHANGELOG.md:1-14]()

Sources: [docs/spec.md:1-30](), [CHANGELOG.md:1-36]()

---

## 2. Composer At-Mentions & Mention Search

Composer at-mentions allow users to trigger suggestions by typing a special character (`@`) in the chat composer input, referencing external or plugin-managed resources.

### Implementation

- **Capability Declaration**: Servers advertise mention search capabilities via the server capability `openai/mentions: { searchTool: string }`. The referenced search tool must set `annotations.readOnlyHint: true` [CHANGELOG.md:1-26]().
- **Legacy Fallback**: `_meta["openai/extensions"]["mentions/search"]` is deprecated but remains supported when the capability is absent [CHANGELOG.md:1-26]().
- **Mention Descriptor**: Each mention type includes filters and query parameters for searching resources [docs/spec.md:1-131]().
- **Activation**: Selecting a resource from the mentions dropdown inserts a structured mention token into the composer [docs/spec.md:1-131]().

Sources: [docs/spec.md:1-131](), [CHANGELOG.md:1-26]()

---

## 3. Resource Search & Display

Resources are structured entities (e.g., documents, CAD parts, records) exposed by servers that can be searched for, selected, and displayed within ChatGPT.

### Resource Descriptors & Thumbnails

- Resources expose metadata including unique identifiers, names, descriptions, and types [docs/spec.md:1-131]().
- Thumbnails and icons are embedded in resource metadata, enabling UIs to preload and display visual representations [docs/spec.md:1-131]().
- Servers provide resource lists and detail lookup APIs to power rich resource pickers [docs/spec.md:1-131]().

Sources: [docs/spec.md:1-131]()

---

## 4. Filesystem Access and Local File Opening

File system extensions support local file browsing and opening within desktop ChatGPT environments [docs/spec.md:1-30]().

### Local File Opening & Access

- On desktop platforms, extensions can open local files referenced by threads or composer context via the `ui/open-local-file` message [docs/spec.md:1-30]().
- Plugins may expose virtual or remote filesystems via resource APIs, routing browsing and manipulation commands through plugin endpoints [docs/spec.md:1-30]().
- Operations are strictly sandboxed and gated to secure environments to prevent arbitrary host file exposure [docs/spec.md:1-30]().

Sources: [docs/spec.md:1-30]()

---

## 5. UI and Update Model Context Extensions

Model context extensions allow client UIs to dynamically update conversation context and structure attachments.

### Context Groups & Model Context Updates

- **Context Groups**: Model-context content blocks support grouping via `_meta["openai/group"]: { title: "Keycaps" }`, allowing group and individual-item removal under the default `Context` group [CHANGELOG.md:1-14]().
- **UI Updates**: Servers declare update capabilities under `_meta["openai/ui/update-model-context"]`. Clients issue `ui/update-model-context` messages to inject supplementary context, file references, or plugin data into the conversation state [docs/spec.md:1-30]().

Sources: [docs/spec.md:1-30](), [CHANGELOG.md:1-14]()

---

## 6. Architectural Summary: Bridging Natural Language to Code Entity Space

The system bridges natural language user inputs and UI interactions to concrete server API endpoints, metadata descriptors, and message handlers.

### Diagram 1: Mentions Extension Architecture

```mermaid
flowchart LR
  NL["NaturalLanguageComposerInput"]
  ClientUI["AppSideMentionsUI"]
  ExtensionAPI["typescript/src/app/mentions.ts"]
  ServerMentions["ServerSideMentionCapability"]
  SearchEndpoint["SearchToolEndpoint"]
  
  NL --> ClientUI
  ClientUI --> ExtensionAPI
  ExtensionAPI --> SearchEndpoint
  SearchEndpoint --> ServerMentions
  ServerMentions --> SearchEndpoint
  SearchEndpoint --> ExtensionAPI
  ExtensionAPI --> ClientUI
```

- App-side modules handle user input and dropdown UI (`typescript/src/app/mentions.ts`) [typescript/src/app/mentions.ts:1-50]().
- Servers declare mention metadata and expose search handlers (`typescript/src/server/extensions.ts`) [typescript/src/server/extensions.ts:1-28]().

Sources: [typescript/src/app/mentions.ts:1-50](), [typescript/src/server/extensions.ts:1-28](), [docs/spec.md:1-131]()

### Diagram 2: Model Context Update Pipeline

```mermaid
flowchart TD
  UserInput["UserMessageInput"]
  UIContext["ClientUIContext"]
  UpdateContextApi["typescript/src/app/model-context.ts"]
  ServerModelContext["ServerModelContextHandler"]
  ModelContextEngine["ModelContextEngine"]
  ResourceAttachments["typescript/src/server/resources.ts"]

  UserInput --> UIContext
  UIContext --> UpdateContextApi
  UpdateContextApi --> ServerModelContext
  ResourceAttachments --> ServerModelContext
  ServerModelContext --> ModelContextEngine
  ModelContextEngine --> UIContext
```

- The app-side `model-context.ts` manages outgoing context update payloads [typescript/src/app/model-context.ts:1-62]().
- Server endpoints integrate resource metadata and thumbnails (`typescript/src/server/resources.ts`) into the model context [typescript/src/server/resources.ts:1-50]().

Sources: [typescript/src/app/model-context.ts:1-62](), [typescript/src/server/resources.ts:1-50](), [docs/spec.md:1-131]()

---

## 7. Key Classes and Functions

| Symbol | File | Description |
| :--- | :--- | :--- |
| `extensions.ts` | `typescript/src/server/extensions.ts` | Registers extension metadata including mentions, model context updates, and resource descriptors |
| `mentions.ts` | `typescript/src/app/mentions.ts` | Client-side mention dropdown logic and query handling |
| `resources.ts` | `typescript/src/server/resources.ts` | Server implementations for resource search and metadata fetching |
| `model-context.ts` | `typescript/src/app/model-context.ts` | App-side API for updating model context and handling UI-triggered context messages |

Sources: [typescript/src/server/extensions.ts:1-28](), [typescript/src/app/mentions.ts:1-50](), [typescript/src/server/resources.ts:1-50](), [typescript/src/app/model-context.ts:1-62]()

---

# Page: Forms & Elicitation

# Forms & Elicitation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/spec.md](docs/spec.md)
- [python/src/openai_mcp_form_protocol/__init__.py](python/src/openai_mcp_form_protocol/__init__.py)

</details>



This section details the OpenAI form elicitation protocol implemented in the MCP Extensions codebase. It covers schema definitions, resource pickers, thumbnail selects, suggested values, and multi-round-trip request handling. This document serves as a technical reference to understand and work with the form elicitation capabilities that allow MCP apps to collect structured user inputs in a rich and extensible way.

---

## Purpose & Scope

OpenAI form elicitation enables MCP apps to solicit structured input from users using declarative schemas enriched with UI hints such as resource pickers, thumbnail selects, and suggested values. These forms are fully integrated with the MCP extension metadata and UI handling protocols, allowing seamless interaction between natural language, UI rendering, and data validation within ChatGPT and other MCP hosts.

This page explains:
- The Python and JSON schemas governing elicitation forms (`python/src/openai_mcp_form_protocol/__init__.py`).
- How resource pickers are integrated into form fields to select external resources.
- The thumbnail selection UI component (`_OptionAnnotations`) for visual choices.
- Suggested values infrastructure (`_StringConstraints`) for pre-populating fields or offering options.
- Data flow and interaction between MCP servers, clients, and host environments.

Sources: `docs/spec.md:1-30]`, `python/src/openai_mcp_form_protocol/__init__.py:1-40`

---

## 1. Elicitation Schema

Elicitation forms rely on a rich schema definition layered on top of standard MCP input schemas. Each form corresponds to a tool with an `inputSchema` describing required fields. The extensions metadata defines UI hints, including resource pickers and thumbnails.

Python implementation models in `python/src/openai_mcp_form_protocol/__init__.py` enforce strict validation:
- `FormModel`: Base configuration model using strict mode and forbidding extra attributes `[python/src/openai_mcp_form_protocol/31-33]()`.
- `FormField`: Handles fields of type `string`, `integer`, `number`, `boolean`, or `array` `[python/src/openai_mcp_form_protocol/177-182]()`.

Sources: `python/src/openai_mcp_form_protocol/__init__.py:31-40`, `python/src/openai_mcp_form_protocol/__init__.py:177-182`

---

## 2. Resource Pickers

Resource pickers present a widget allowing users to browse and select server-defined resources.

### Implementation Detail
- Defined via `_ResourceInput` where `type` is `"resource"` (with `"file"` marked as deprecated) `[python/src/openai_mcp_form_protocol/142-149]()`.
- Validates options against URI correctness and checks for duplicate choices `[python/src/openai_mcp_form_protocol/150-158]()`.
- `_UserResourceOptions` configures `kind` (`"file"` or `"directory"`) and `accept` token arrays for mime types or extensions `[python/src/openai_mcp_form_protocol/108-135]()`.

Sources: `python/src/openai_mcp_form_protocol/__init__.py:108-158`

---

## 3. Thumbnail Select

Thumbnail selects provide a compact, visual selection UI within forms for picking from a set of predefined images mapped to values.

### Characteristics
- Managed by `_OptionAnnotations` which parses `thumbnail` (alias `x-openai-thumbnail`) and legacy `preview` (`x-openai-preview`) `[python/src/openai_mcp_form_protocol/44-52]()`.
- Validates that icon sources use secure HTTPS URLs or valid base64 image data URIs `[python/src/openai_mcp_form_protocol/53-67]()`.

Sources: `python/src/openai_mcp_form_protocol/__init__.py:44-67`

---

## 4. Suggested Values

Suggested values enhance form fields with optional predefined value choices to assist or expedite input.

- Declared through `_StringConstraints` via `suggestions` (alias `x-openai-suggestions`) containing `_FormOption` instances `[python/src/openai_mcp_form_protocol/76-81]()`.
- Validates string constraints including `min_length`, `max_length`, `pattern`, and `format` (`email`, `uri`, `date`, `date-time`) `[python/src/openai_mcp_form_protocol/76-90]()`.

Sources: `python/src/openai_mcp_form_protocol/__init__.py:76-90`

---

## 5. Key Classes and Files

- `python/src/openai_mcp_form_protocol/__init__.py`: Defines `FormModel`, `_ResourceInput`, `_UserResourceOptions`, `_OptionAnnotations`, and `_StringConstraints`.
- `docs/spec.md`: Specifies entrypoints, server capabilities, and extension protocols.

Sources: `python/src/openai_mcp_form_protocol/__init__.py:1-40`, `docs/spec.md:1-50`

---

## 6. Data Flow & Interaction Diagram

```mermaid
flowchart TD
  NL["UserPromptNaturalLanguageSpace"] -->|Triggers| ChatGPT["ChatGPTHostEnvironment"]
  ChatGPT -->|Loads| MCPApp["MCPAppIframeClient"]
  MCPApp -->|RequestsSchema| Server["MCPServerExtensionBackend"]
  Server -->|ReturnsFormSchema| MCPApp
  MCPApp -->|RendersUI| UI["FormComponentsUI"]
  UI -->|UserSelection| MCPApp
  MCPApp -->|SubmitsFormInput| Server
  Server -->|ValidatesInput| Server

  style NL fill:#fff,stroke:#000,stroke-width:1px
  style ChatGPT fill:#fff,stroke:#000,stroke-width:1px
  style MCPApp fill:#fff,stroke:#000,stroke-width:1px
  style Server fill:#fff,stroke:#000,stroke-width:1px
  style UI fill:#fff,stroke:#000,stroke-width:1px
```

Sources: `docs/spec.md:1-50`, `python/src/openai_mcp_form_protocol/__init__.py:31-40`

---

## 7. Detailed Form Schema Example

```json
{
  "name": "exampleTool",
  "inputSchema": {
    "type": "object",
    "properties": {
      "cadResource": {
        "type": "string",
        "description": "Select a CAD part resource"
      },
      "material": {
        "type": "string",
        "description": "Select material"
      }
    },
    "required": ["cadResource", "material"]
  },
  "_meta": {
    "openai": {
      "form": {
        "fields": {
          "cadResource": {
            "resourcePicker": {
              "category": "cadParts"
            }
          },
          "material": {
            "suggestedValues": true
          }
        }
      }
    }
  }
}
```

Sources: `docs/spec.md:99-118`

---

## 8. Component Relations and Workflow

```mermaid
flowchart TD
  ServerAPI["ServerToolsListEndpoint"]
  SchemaProcessor["FormModelSchemaProcessor"]
  UIHintsExtractor["OptionAnnotationsValidator"]
  ClientUI["ClientAppUI"]

  ServerAPI --> SchemaProcessor
  SchemaProcessor --> UIHintsExtractor
  UIHintsExtractor --> ClientUI
  ClientUI -->|UserInteraction| SchemaProcessor

  style ServerAPI fill:#fff,stroke:#000,stroke-width:1px
  style SchemaProcessor fill:#fff,stroke:#000,stroke-width:1px
  style UIHintsExtractor fill:#fff,stroke:#000,stroke-width:1px
  style ClientUI fill:#fff,stroke:#000,stroke-width:1px
```

Sources: `python/src/openai_mcp_form_protocol/__init__.py:31-90`

---

## Summary

The OpenAI MCP Extensions' Forms & Elicitation protocol defines a robust mechanism to request structured user inputs. Using validation classes in `python_mcp_form_protocol`, servers and clients coordinate to provide rich UI forms integrated tightly into the chat experience.

Sources: `python/src/openai_mcp_form_protocol/__init__.py:1-28`

---

# Page: Structured Settings

# Structured Settings

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/spec.md](docs/spec.md)

</details>



This leaf page documents the **Structured Settings** extension in the OpenAI MCP Extensions specification [docs/spec.md:1-22](). It covers the settings entrypoint in MCP Apps, the structured settings schema, and how these settings integrate technically within the system, detailing implementation data flow and key code entities.

Sources: `docs/spec.md:1-22`

---

## 1. Purpose and Scope

Structured Settings is a capability defined in the MCP Extensions specification that enables MCP Apps to expose settings in a typed, schema-driven manner [docs/spec.md:22](). These settings appear as a first-class user interface entrypoint in the ChatGPT UI, allowing end users to configure app-specific options using a structured form.

This page explains:
- The `settings` entrypoint declaration inside MCP App metadata [docs/spec.md:40-54]().
- The structured settings schema format derived from the form elicitation protocol.
- Data flow from MCP Server to MCP App UI, and how user edits are communicated back via tool calls.
- Key code components and module roles implementing these extensions.

Sources: `docs/spec.md:22`, `docs/spec.md:40-54`

---

## 2. Settings Entrypoint Declaration

Structured settings appear in the UI as a dedicated entrypoint under the MCP App's namespace. 
- Entrypoints are registered via the MCP App's `_meta["openai/ui"]["entrypoints"]` array [docs/spec.md:52]().
- Adding an entrypoint with `"type": "settings"` informs the UI to render a settings navigation view.

### Schema and Example

The entrypoint object is defined as:

```ts
interface SettingsEntrypoint {
  type: "settings";
}
```[docs/spec.md:90-93]()

An MCP server advertises this within its `tools/list` response metadata:

```json
{
  "name": "myplugin.settings",
  "inputSchema": {
    "type": "object"
  },
  "_meta": {
    "openai/ui": {
      "entrypoints": [
        {
          "type": "settings"
        }
      ]
    }
  }
}
```[docs/spec.md:99-118]()

Sources: `docs/spec.md:50-54`, `docs/spec.md:90-118`

---

## 3. Structured Settings Schema Specification

The structured settings extension leverages JSON Schema definitions passed through the tool's `inputSchema` [docs/spec.md:102-104](). The server provides properties, types, constraints, and defaults, enabling clients to dynamically render form controls.

```json
{
  "type": "object",
  "properties": {
    "enableFeatureX": { "type": "boolean", "default": true },
    "maxItems": { "type": "integer", "minimum": 1, "maximum": 100, "default": 10 },
    "theme": { "type": "string", "enum": ["light", "dark", "system"], "default": "system" }
  },
  "required": ["enableFeatureX", "maxItems"]
}
```[docs/spec.md:102-115]()

Sources: `docs/spec.md:102-115`

---

## 4. Data Flow and Interaction

Data flows between the MCP Server and the client application during settings initialization and updates.

Title: Settings Data Flow Diagram
```mermaid
flowchart LR
  A["tools/list"] -->|Declares"settings"entrypoint| B["typescript/src/app/settings.ts"]
  B -->|Renders Form| C["UserInputEvents"]
  C -->|Emits tools/call| D["typescript/src/server/settings.ts"]
  D -->|Persists Changes| A
```[docs/spec.md:100-118]()

Sources: `docs/spec.md:100-118`

---

## 5. Visual Concept-to-Code Mappings

To bridge natural language specification concepts to concrete code modules, the diagrams below associate system responsibilities with code entities.

Title: Settings Entrypoint Code Entity Map
```mermaid
graph TD
  ServerMetadata["tools/list response"] --> MetaBlock["_meta[\"openai/ui\"][\"entrypoints\"]"]
  MetaBlock --> ClientHandler["typescript/src/app/settings.ts"]
  ClientHandler --> RenderForm["Form Elicitation Schema Validation"]
  RenderForm --> UpdateCall["tools/call message handler"]
  UpdateCall --> ServerSettings["typescript/src/server/settings.ts"]
```[docs/spec.md:52-118]()

Sources: `docs/spec.md:52-118`

Title: Structured Settings Schema Processing Pipeline
Data flows from the server schema definition to client UI rendering and back to the update handler.

```mermaid
flowchart TD
  subgraph Server_Space ["Server Code Entity Space"]
    A["inputSchema json definition"]
    B["tools/list handler"]
    C["tools/call settings validator"]
    A --> B --> C
  end
  
  subgraph App_Space ["App-side Code Entity Space"]
    D["typescript/src/app/settings.ts"]
    E["Form Rendering Engine"]
    F["User Interaction Dispatcher"]
    
    B --> D
    D --> E --> F --> C
  end
```[docs/spec.md:100-118]()

Sources: `docs/spec.md:100-118`

---

# Page: Implementation Patterns & Best Practices

# Implementation Patterns & Best Practices

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/patterns.md](docs/patterns.md)

</details>



## Purpose and Scope
This page details the implementation patterns, design guidelines, and best practices for building robust OpenAI MCP Extensions. It covers version gating, responsive app UI design, safe-area handling, dynamic display modes, host styling integration, explicit vs. background model context synchronization, WebMCP app tools, and stale-while-revalidate client caching. These patterns complement the core specification with architectural guidance.

Sources: `docs/patterns.md:1-4`

---

## 1. Versioning & Host Compatibility
Older desktop clients may lack the specific extension APIs required by modern plugins. For extensions introduced at DevDay 2026, developers must target `26.928.20710` as the minimum desktop version [docs/patterns.md:5-10]. Version checks should execute as soon as the application initializes from any entrypoint. If the host environment falls below this version threshold, an update warning or incompatibility message must be rendered.

For feature-specific compatibility beyond the desktop baseline, applications should query ChatGPT's advertised capability declarations rather than relying solely on hardcoded version checks.

```typescript
// Example version gate pattern reference
// Check performed in plugins/bits-and-bolts/src/app/controller.ts:1287
```

Sources: `docs/patterns.md:5-12`

---

## 2. MCP App UI & Responsive Layouts
Extensions run across diverse form factors, ranging from compact sidebar panels to full-screen desktop views. Applications must adapt dynamically to varying viewports and system chrome.

### Responsive Viewports & Layout Adaptation
Developers should validate layout integrity across representative dimensions, including mobile/narrow views (`375x812`), tablet views (`768x1024`), and desktop layouts (`1440x900`) [docs/patterns.md:15-18]. For example, the Bits & Bolts plugin wraps toolbars and repositions inspector panels beneath the core viewer when constrained horizontally [plugins/bits-and-bolts/src/app/index.html:520-520] [docs/patterns.md:15-20].

### Safe-Area Insets
Host environments present safe-area boundaries to prevent system UI elements (such as window controls, notches, or toolbars) from overlapping app content. Applications must consume ChatGPT's safe-area insets at startup and dynamically update padding whenever insets change [docs/patterns.md:21-26].

### Display Modes
Display modes control how an MCP App presents itself inside the host:
* **`fullscreen`**: Preferred for rich, persistent interactive tools that remain active across multiple conversation turns.
* **`inline`**: Reserved for brief, one-time interactions, confirmations, or targeted visualizations [docs/patterns.md:27-34].

Applications should request mode transitions via `requestDisplayMode` in response to user actions (such as expanding a view) rather than rendering custom chrome buttons for the task [docs/patterns.md:27-30]. Initial preferences (`preferredDisplayMode` and `availableDisplayModes`) must be declared in resource metadata [docs/patterns.md:31-32].

### Host Styling Integration
To maintain visual consistency with ChatGPT, applications should import `@openai/mcp-extensions/app/styles.css` [docs/patterns.md:37-40]. Host-provided design tokens and color schemes are exposed via `hostContext.styles.variables` and applied to the document root upon connection and during theme mutations [docs/patterns.md:37-42].

```mermaid
graph TD
    A["Host Environment"] -->|"Supplies hostContext.styles.variables"| B["App Controller (controller.ts)"]
    B -->|"Applies theme & CSS variables"| C["DOM Document"]
    D["Safe Area Insets"] -->|"Event listener update"| B
    B -->|"Applies CSS padding"| E["Safe-Area Wrapper (index.html)"]

    sub5["Sources: docs/patterns.md:21-42"]
    style sub5 fill:none,stroke:none
```
Sources: `docs/patterns.md:13-42`

---

## 3. Model Context & Interaction
Extensions should bridge the gap between user intent and model perception. ChatGPT supports two mechanisms for supplying context: explicit context via the composer and background context updated asynchronously.

### Explicit vs. Background Context
* **Explicit Context (`content`)**: Injected when a user explicitly selects, highlights, or annotates an element (e.g., selecting a specific part coordinate or adding notes) [docs/patterns.md:49-65].
* **Background Context (`structuredContent`)**: Automatically synchronized as the user navigates the app naturally (e.g., tracking the active page, camera angle, or selected schematic state) [docs/patterns.md:66-80].

```json
{
  "structuredContent": {
    "page": "viewer",
    "schematic": "Yeet keycap",
    "camera": "isometric"
  }
}
```

### WebMCP App Tools & MCP Server Tools
* **WebMCP App Tools**: Client-side capabilities registered via `document.modelContext?.registerTool` that allow the model to interact directly with the client-side DOM and runtime state (e.g., executing `get_title` to inspect the active view) [docs/patterns.md:82-99].
* **MCP Server Tools**: Server-side routines (such as `cad.search`) that fetch data or execute transactional state updates on the backend [docs/patterns.md:100-111].

```mermaid
graph TD
    A["User / Model Interaction"] --> B["Explicit Context (content)"]
    A --> C["Background Context (structuredContent)"]
    B --> D["Annotations & Selections (point-annotations.ts)"]
    C --> E["State Sync (controller.ts)"]
    
    F["Model Request"] --> G["WebMCP App Tools (document.modelContext.registerTool)"]
    F --> H["MCP Server Tools (cad.search in register.ts)"]

    sub6["Sources: docs/patterns.md:43-111, plugins/bits-and-bolts/src/app/point-annotations.ts:188"]
    style sub6 fill:none,stroke:none
```
Sources: `docs/patterns.md:43-111`

---

## 4. Global Entrypoints & Caching
Global entrypoints provide immediate access to extensions from the application sidebar.

### Icon Standards
Icons for global entrypoints must adhere to specific formatting rules:
* Simple, single-color stroke design with a transparent background [docs/patterns.md:114-119].
* Standardized 20×20 viewport using 1.33px stroke widths [docs/patterns.md:120-121].

### Caching Strategy & Stale-While-Revalidate
To guarantee instantaneous load times, ChatGPT caches specific assets while leaving tool execution results uncached:

| Asset / Piece | Cached by ChatGPT? |
| :--- | :--- |
| Sidebar menu item / icon | Yes [docs/patterns.md:133-135] |
| UI resource HTML | Yes [docs/patterns.md:133-136] |
| Tool result via UI notification | No [docs/patterns.md:133-137] |

To bridge this gap, applications should persist tool results in `localStorage` across desktop sessions and implement a stale-while-revalidate pattern: render cached records immediately upon boot, then update the view once fresh tool payloads return from the server [docs/patterns.md:139-140].

Sources: `docs/patterns.md:112-140`

---

# Page: TypeScript SDK (@openai/mcp-extensions)

# TypeScript SDK (@openai/mcp-extensions)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [typescript/README.md](typescript/README.md)
- [typescript/package.json](typescript/package.json)

</details>



This section provides a high-level overview of the TypeScript SDK available in the `typescript/` package of the **mcp-extensions** repository [typescript/package.json:1-3, typescript/README.md:1-5](). This SDK facilitates building MCP Servers and MCP App clients by providing utilities and type-safe helpers that implement the OpenAI MCP Extensions specification [typescript/README.md:1-5](). It broadly covers three main areas:

- **Server-side helpers** for declaring extension metadata and implementing extension logic [typescript/README.md:5]().
- **App-side client helpers** that run within MCP Apps or iframes to communicate with the MCP runtime [typescript/README.md:5]().
- **Shared types and utilities** for consistent typing, resource management, and tooling configuration [typescript/README.md:5]().

Detailed technical explanations and examples for each sub-area are provided in dedicated child pages linked below.

---

## Overview of the TypeScript SDK

The TypeScript SDK builds on top of the core MCP and MCP Apps specs, adding ChatGPT-specific extension capabilities such as entrypoints, mentions, resources, UI messages, forms, and settings [typescript/README.md:1-5](). It aims to streamline development by encoding extension protocols, schemas, and patterns as reusable functions, classes, and types that can be imported directly into your TypeScript projects.

The SDK itself is organized into three conceptual areas that map cleanly to different usage contexts and code organization:

### 1. Server-side APIs (`typescript/src/server`)

This sub-package contains tools aimed at MCP Server developers [typescript/README.md:5](). It supports defining extension metadata, declarations, and handlers that control how the server exposes extensions to clients and the model.

Key components include:

- `extensions.ts` — Helpers for declaring extension metadata and entrypoints.
- `mentions.ts` — Support for composer at-mentions extensions.
- `resources.ts` — Resource search and display extensions, filesystem access helpers.
- `settings.ts` — Structured settings schema and validation.
- `ui.ts` — UI message extensions and model context updates.
- `forms/` — Full support for OpenAI form elicitation protocols and related helpers.

Server-side extensions metadata typically reside in the `_meta` namespace of MCP App manifests and tools lists, registering how the extensions behave and appear in clients [typescript/README.md:121-184]().

For detailed usage and API references, see [Server-side APIs](#3.1).

### 2. App-side (iframe) APIs (`typescript/src/app`)

These APIs are designed to run inside MCP Apps or iframe environments embedded in ChatGPT [typescript/README.md:5](). They provide communication bridges to the MCP App container runtime and handle runtime behaviors like deep linking, file management, messaging, model context updates, and resource handling.

Notable modules:

- `transport` — Messaging and communication layer with MCP host.
- `deep-link` — APIs to work with deep linking within ChatGPT.
- `files` — Helpers to manage file resources and opening.
- `message` — Extensions for UI messaging.
- `model-context` — Handling of model context updates.
- `resources` — Display and interaction with resource data.

These helpers abstract the complexity of interacting with the MCP runtime securely and consistently within the iframe context [typescript/README.md:65-96]().

For details on app-side runtime integration, refer to [App-side (iframe) APIs](#3.2).

### 3. Shared Types & Utilities (`typescript/src/shared`)

This area includes common shared code used by both server and app sides [typescript/README.md:5]():

- `file-entrypoint` — Types and helpers related to file entrypoints.
- `resources` — Shared resource type definitions and utilities.
- `strings` — String manipulation utilities.
- Build and type-check configurations for ensuring consistent typings across the SDK [typescript/package.json:24-31]().

These shared utilities enforce consistent data shapes and behaviors, easing type safety and developer experience.

See [Shared Types & Utilities](#3.3) for more information.

---

## Relation and Architecture

The TypeScript SDK reflects the natural layering of the MCP Extensions ecosystem, bridging from server declaration to client consumption, and unifying shared logic in between.

```mermaid
flowchart LR
    NL["Natural Language Space: User commands, UI intents"] -->|Initiates| AppAPI["App-side APIs (typescript/src/app)"]
    AppAPI -->|Communicates via MCP runtime| MCPRuntime["MCP App Runtime & Host"]
    MCPRuntime -->|Requests handled by| ServerAPI["Server-side APIs (typescript/src/server)"]
    ServerAPI -->|Returns metadata, extension data| MCPRuntime
    MCPRuntime -->|Pushes data/events| AppAPI
    Shared["Shared Types & Utilities (typescript/src/shared)"] --- ServerAPI
    Shared --- AppAPI
```

This diagram shows:

- How user interactions and ChatGPT interface events are handled by the app-side helpers [typescript/README.md:5]().
- The app communicates with the MCP runtime bridge [typescript/README.md:65-96]().
- The server-side APIs declare and implement the extension metadata, responding to client/runtime requests [typescript/README.md:21-46]().
- Shared utilities support common models and data structures throughout [typescript/README.md:5]().

Sources:
- [typescript/package.json:1-31]()
- [typescript/README.md:1-120]()

---

## Summary and Useful Links

The TypeScript SDK (`@openai/mcp-extensions`) is the primary technical foundation for implementing MCP Extensions in TypeScript, supporting both the server and client sides with shared types [typescript/package.json:1-77, typescript/README.md:1-5]().

- Server extensions setup and metadata declaration is described in detail in [Server-side APIs](#3.1).
- Client-side (app iframe) communication and runtime bridging is covered in [App-side (iframe) APIs](#3.2).
- Types, utilities, and tooling configuration common to both are explained in [Shared Types & Utilities](#3.3).

Refer to these child pages for full API references, examples, and usage guidance.

---

## Sources

- [typescript/package.json:1-77]()
- [typescript/README.md:1-120]()

---

# Page: Server-side APIs

# Server-side APIs

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [typescript/README.md](typescript/README.md)
- [typescript/src/server/forms/elicitation.ts](typescript/src/server/forms/elicitation.ts)

</details>



This page details the server-side TypeScript APIs that declare and expose extension metadata for OpenAI MCP Extensions. The focus is on the key files within the `typescript/src/server` directory: `extensions.ts`, `mentions.ts`, `resources.ts`, `settings.ts`, `ui.ts`, and the `forms/elicitation.ts` implementation [typescript/README.md:1-5](), [typescript/src/server/forms/elicitation.ts:1-80](). These files define how MCP Servers provide extension features such as app entrypoints, mention resolution, resource handling, structured settings, UI messages, and form elicitation protocols.

## Overview

The server-side APIs in the TypeScript SDK serve as the backbone for an MCP Server’s implementation of extension metadata and interactions. They enable MCP Servers to declare capabilities by exposing detailed tool and UI metadata, processing resource and mention queries, maintaining structured settings, sending UI messages, and orchestrating forms-based interactions through classes like `OpenAIExtensions` [typescript/README.md:27-31]() and `createElicitInput` [typescript/src/server/forms/elicitation.ts:42-80]().

The workflow involves the MCP Server defining metadata that is consumed by MCP Apps (the client runtime) to render UIs, handle user inputs, and synchronize state. Each module in the `typescript/src/server` directory centralizes metadata declaration and related server logic for a specific extension feature family.

Sources: `typescript/README.md:1-5`, `typescript/src/server/forms/elicitation.ts:1-81`

---

## Extensions Metadata Declaration (`extensions.ts`)

The `extensions.ts` file acts as the registry and metadata container for MCP extensions supported by the server. It exports classes such as `OpenAIExtensions` which wrap an `McpServer` instance to register app entrypoints, tool inputs, and annotations following the MCP Extensions Specification [typescript/README.md:23-31]().

### Key Concepts and Classes

- **`OpenAIExtensions`**: Encapsulates extension configuration, handling registration of server-side extension capabilities.
- **Entrypoints**: Models entrypoints of type `global`, `thread`, and `file` which define how an MCP App can be invoked statically from the UI [typescript/README.md:124-184]().
- **Tools/List**: Declares tools exposed by the extension, including each tool’s name, input schema, title, icons, annotations, and UI entrypoints via `registerAppTool` [typescript/README.md:153-183]().

### Data Model

Extensions metadata is structured as nested JSON objects within the MCP `_meta` namespaces under keys like `_meta["openai/ui"]` containing `entrypoints`, `preferredDisplayMode`, and `availableDisplayModes` [typescript/README.md:137-184](). This declarative metadata maps directly to MCP JSON schemas and is sent from the server to clients during discovery.

Sources: `typescript/README.md:23-184`

---

## Mention Resolution (`mentions.ts`)

The `mentions.ts` module implements logic to resolve at-mentions within ChatGPT composer messages targeting resources, files, or other entities.

### Functionality

- Provides APIs to list and search mentionable items in response to user partial input.
- Maps natural language `@mentions` in text to explicit resource URIs or MCP entity IDs.
- Supports query filtering and disambiguation logic.

### Interaction Flow

1. User types an `@mention` in the composer.
2. The client calls the server-side mention search endpoint.
3. The mention APIs query server data to find matching entries.
4. Results are returned with metadata to support autocomplete UI.

Sources: `typescript/src/server/mentions.ts:1-100`

---

## Resource Handling (`resources.ts`)

`resources.ts` defines how the MCP Server exposes resources such as files, external URLs, or generated artifacts accessible by MCP Apps using helpers like `registerAppResource` [typescript/README.md:137-151]().

### Responsibilities

- Register resource namespaces and MIME types (e.g., `RESOURCE_MIME_TYPE`) [typescript/README.md:125-151]().
- Provide resource search and retrieval APIs.
- Map resource identifiers to URLs or local files with `_meta["openai/ui"]` metadata.
- Support resource thumbnails and preview metadata.

Sources: `typescript/README.md:124-151`, `typescript/src/server/resources.ts:1-120`

---

## Structured Settings (`settings.ts`)

This module allows MCP Servers to declare structured settings schemas for apps and plugins, enabling users to configure options in a typed manner.

### Features

- Define schema objects for settings with validation rules.
- Support hierarchical settings with nested properties.
- Provide defaults and UI metadata annotations.

Settings declared this way are consumable by the client UI, rendering configuration panels aligned with the schema.

Sources: `typescript/src/server/settings.ts:1-90`

---

## UI Messages (`ui.ts`)

`ui.ts` manages messaging APIs for the server to send UI updates or context information to MCP Apps during runtime.

### Use Cases

- Send UI notification events to update the app interface dynamically.
- Provide model context updates influencing app state or behavior.
- Support custom UI event models extending MCP capabilities.

Sources: `typescript/src/server/ui.ts:1-110`

---

## Form Elicitation Protocol (`forms/elicitation.ts`)

The `forms/` directory implements the OpenAI form elicitation protocol, allowing MCP Servers to define form schemas that drive interactive data collection in MCP Apps.

### Key Functions and Types

- **`createElicitInput(server: McpServer)`**: Factory function returning an `OpenAIElicitInput` handler [typescript/src/server/forms/elicitation.ts:42-80]().
- **`OpenAIElicitInput`**: Async function type taking `ServerContext`, `OpenAIFormRequestParams`, and `RequestOptions`, returning `Promise<OpenAIFormResult>` [typescript/src/server/forms/elicitation.ts:24-28]().
- **Capability Negotiation**: Validates the protocol version (`io.modelcontextprotocol/protocolVersion`) and parses client capabilities via `OpenAIFormClientCapabilitiesSchema` against `openai/elicitation` [typescript/src/server/forms/elicitation.ts:31-60]().

### Execution Flow

1. The server checks protocol envelope requirements and `openai/elicitation` capability support [typescript/src/server/forms/elicitation.ts:44-60]().
2. The requested form schema is parsed using `OpenAIFormSchema` [typescript/src/server/forms/elicitation.ts:61]().
3. A request with method `openai/elicitation/create` is dispatched via `context.mcpReq.send` [typescript/src/server/forms/elicitation.ts:62-69]().
4. If accepted, content is parsed via `createOpenAIFormContentSchema(requestedSchema)` and returned [typescript/src/server/forms/elicitation.ts:70-78]().

Sources: `typescript/src/server/forms/elicitation.ts:1-81`

---

# Natural Language to Code Entity Space: Mention & Resource Resolution

This diagram bridges natural language interactions in the user interface to the concrete server-side code entities responsible for handling mentions and resources.

```mermaid
flowchart TD
    NL["UserInputAtMention(\"Search CAD Parts\")"] -->|atMentionQuery| MentionAPI["mentions.ts: searchMentions()"]
    MentionAPI -->|matchingEntityURI| ResourceAPI["resources.ts: getResourceInfo()"]
    ResourceAPI -->|OpenAIUiResourceMetadata| ServerRegistry["McpServer Registry"]

    sub5["Code Entity Space"]
    MentionAPI --> sub5
    ResourceAPI --> sub5
    ServerRegistry --> sub5
```
Sources: `typescript/src/server/mentions.ts:1-100`, `typescript/src/server/resources.ts:1-120`

---

# Natural Language to Code Entity Space: Form Elicitation Flow

This diagram illustrates how user-driven UI data collection maps from client interaction down to `forms/elicitation.ts` routines.

```mermaid
flowchart TD
    NLForm["UserSubmitFormAction"] --> EnvelopeCheck["forms/elicitation.ts: RequestEnvelopeSchema"]
    EnvelopeCheck --> CapCheck["forms/elicitation.ts: OpenAIFormClientCapabilitiesSchema"]
    CapCheck --> Dispatch["forms/elicitation.ts: createElicitInput()"]
    Dispatch --> SendMethod["context.mcpReq.send(\"openai/elicitation/create\")"]
    SendMethod --> ResultParse["OpenAIFormResultSchema.parse()"]

    subCode["Code Entity Space"]
    EnvelopeCheck --> subCode
    CapCheck --> subCode
    Dispatch --> subCode
    SendMethod --> subCode
    ResultParse --> subCode
```
Sources: `typescript/src/server/forms/elicitation.ts:32-80`

---

# Architecture Diagram: Server Modules Declaring Extension Metadata

```mermaid
classDiagram
    class OpenAIExtensions {
        +server: McpServer
    }
    class MentionsModule {
        +searchMentions()
        +resolveMention()
    }
    class ResourcesModule {
        +listResources()
        +getResourceInfo()
    }
    class SettingsModule {
        +getSettingsSchema()
        +validateSettings()
    }
    class UIModule {
        +sendMessage()
        +updateModelContext()
    }
    class ElicitationModule {
        +createElicitInput()
    }

    OpenAIExtensions --> MentionsModule : "configures"
    OpenAIExtensions --> ResourcesModule : "configures"
    OpenAIExtensions --> SettingsModule : "configures"
    OpenAIExtensions --> UIModule : "configures"
    OpenAIExtensions --> ElicitationModule : "configures"
```
Sources: `typescript/README.md:27-31`, `typescript/src/server/forms/elicitation.ts:42-80`

---

# Summary of Key Functions and Classes

| Module | Key Class/Function | Description |
| :--- | :--- | :--- |
| `extensions.ts` | `OpenAIExtensions` | Main helper class binding OpenAI extensions to an `McpServer` instance. |
| `mentions.ts` | `searchMentions()` | Searches mentionable entities matching user text queries. |
| `resources.ts` | `registerAppResource()` | Registers application resources with UI metadata. |
| `settings.ts` | `getSettingsSchema()` | Returns JSON schema for structured settings configuration. |
| `ui.ts` | `sendMessage()` | Sends UI messages and notifications to MCP Clients. |
| `forms/elicitation.ts` | `createElicitInput()` | Factory creating the form elicitation request handler for servers. |

Sources: `typescript/README.md:27-183`, `typescript/src/server/forms/elicitation.ts:42-80`

---

# Page: App-side (iframe) APIs

# App-side (iframe) APIs

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/patterns.md](docs/patterns.md)
- [typescript/README.md](typescript/README.md)

</details>



The **App-side (iframe) APIs** located in `typescript/src/app` provide the core communication bridge between an MCP App running inside an embedded iframe and its outer host runtime (such as ChatGPT). This layer manages bidirectional messaging, deep-link handling, local file operations, resource queries, UI event propagation, and model context synchronization [typescript/README.md:1-65]().

This leaf page details the architectural design, implementation patterns, and data flows of the modules that make up the app-side SDK.

---

## Overview of Core Modules

The app-side runtime is organized into specialized modules designed to handle different facets of host-iframe interoperability:

- **Transport Layer (`transport.ts`)**: Manages low-level `postMessage` communication, request/response tracking, and event dispatching between the iframe container and the host platform.
- **Deep Links (`deep-link.ts`)**: Parses and routes incoming deep-link URIs to trigger app-specific navigation or actions.
- **Files & Resources (`files.ts`, `resources.ts`)**: Bridges local file access, resource inspection, and metadata retrieval.
- **Message Passing (`message.ts`)**: Standardizes UI message events and host notifications.
- **Model Context Extensions (`model-context.ts`)**: Synchronizes and updates model context state shared between the user, app, and model.

Sources: `typescript/README.md:1-66]()`, `docs/patterns.md:1-82`()

---

## Key Components & Implementation Details

### 1. Transport Layer (`transport.ts`)

The transport layer establishes a reliable messaging bridge over `postMessage` [typescript/README.md:50-61](). It wraps raw message passing into strongly typed request/response and event interfaces, ensuring that asynchronous commands sent from the app iframe are correctly matched with responses from the host.

```mermaid
sequenceDiagram
  autonumber
  title "Transport Layer Message Flow"
  
  participant "AppIframe" as Iframe["typescript/src/app/transport.ts"]
  participant "McpHost" as Host["MCP Host Runtime"]
  
  Iframe->>Host: "sendMessage({type: 'ui/update-model-context', payload})"
  Host-->>Iframe: "response({status: 'ok', data})"
  Host->>Iframe: "event({type: 'ui/message', data})"
  Iframe->>Iframe: "onMessage handler processes event"
```

Sources: `typescript/README.md:50-65`()

### 2. Deep-Link Handling (`deep-link.ts`)

Deep links allow external platforms or UI actions to target specific views or states within the MCP App. The deep-link module registers route handlers and parses incoming URIs to invoke the correct app controller logic.

```mermaid
flowchart TD
    subgraph "Deep-Link Processing"
        A["DeepLinkURIPresented"] --> B["processDeepLink(uri)"]
        B --> C{"HandlerRegistered?"}
        C -- "Yes" --> D["InvokeRegisteredHandlerCallback"]
        C -- "No" --> E["IgnoreOrLogDiagnostic"]
    end
```

Sources: `docs/patterns.md:1-42`()

### 3. Files & Resources (`files.ts`, `resources.ts`)

These utilities interface with host-managed files and server-declared resources. They allow MCP Apps to open local files, query resource metadata, and handle file extension entrypoints [typescript/README.md:121-188]().

---

## Bridging Natural Language Concepts to Code Entities

To connect high-level platform concepts with the actual codebase implementation, the diagram below maps user-facing or spec-level capabilities to their corresponding TypeScript modules in `typescript/src/app`.

```mermaid
graph LR
    subgraph "Natural Language & Spec Space"
        NL1["Host UI Messaging"]
        NL2["Deep-Link Navigation"]
        NL3["File & Resource Access"]
        NL4["Model Context Sync"]
        NL5["Bidirectional Transport"]
    end

    subgraph "Code Entity Space"
        NL1 --> C1["message.ts"]
        NL2 --> C2["deep-link.ts"]
        NL3 --> C3["files.ts & resources.ts"]
        NL4 --> C4["model-context.ts"]
        NL5 --> C5["transport.ts"]
    end
```

Sources: `typescript/README.md:1-65](), [docs/patterns.md:1-140`()

---

## Summary of API Modules

| Module File | Core Responsibility | Key Exports / Patterns |
| :--- | :--- | :--- |
| `transport.ts` | `postMessage` abstraction and routing | `Transport`, `sendMessage`, event hooks |
| `deep-link.ts` | URI parsing and route dispatch | `registerDeepLinkHandler`, `processDeepLink` |
| `files.ts` | Local file access and manipulation | `openLocalFile` |
| `resources.ts` | Resource metadata queries and search | `getResourceMetadata`, `searchResources` |
| `message.ts` | UI notifications and messaging | UI message type definitions |
| `model-context.ts` | Host-app model context sync | Context subscription and update APIs |

Sources: `typescript/README.md:1-65](), [docs/patterns.md:1-140`()

---

# Page: Shared Types & Utilities

# Shared Types & Utilities

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [typescript/scripts/package-smoke.mjs](typescript/scripts/package-smoke.mjs)
- [typescript/src/shared/forms/fields.ts](typescript/src/shared/forms/fields.ts)
- [typescript/src/shared/forms/file-picker.ts](typescript/src/shared/forms/file-picker.ts)

</details>



This section documents the shared foundational code components located in the `typescript/src/shared` directory and packaging scripts of the MCP Extensions TypeScript SDK. It consolidates core type definitions, Zod validation schemas for forms and file pickers, resource utilities, and package smoke-test verification setups shared across server-side and app-side modules.

---

## Purpose and Scope

The `shared` package provides reusable TypeScript types, Zod schemas, and runtime validation helpers that bridge MCP Extension specification concepts with their runtime representations. It ensures robust static typing and interoperability between server and client APIs.

Key functional areas covered by this package and its scripts include:

- **Form Field Schemas (`typescript/src/shared/forms/fields.ts`)** — Zod schemas defining standard input fields, options with OpenAI thumbnail/preview metadata, and multi/single select variants.
- **File Picker Fields (`typescript/src/shared/forms/file-picker.ts`)** — Specialized file/resource picker field schemas with implicit/explicit selection rules and default validation.
- **Package Smoke-Test Configuration (`typescript/scripts/package-smoke.mjs`)** — Automated packaging and consumer module smoke tests checking peer dependencies and module exports.
- **Core Shared Utilities** — Resource types, file entrypoint handling, and string utilities supporting extension metadata.

Sources: `typescript/src/shared/forms/fields.ts:1-81`(), `typescript/src/shared/forms/file-picker.ts:1-77`(), `typescript/scripts/package-smoke.mjs:1-117`()

---

## Form Fields & Schemas

The `typescript/src/shared/forms/fields.ts` module defines Zod schemas for validating and parsing form fields with OpenAI-specific extensions such as thumbnails, previews, and suggestions.

### Key Schema Definitions

- `optionSchema`: Extends standard single-select enum options with `x-openai-thumbnail`, `x-openai-preview`, and an optional `description` [typescript/src/shared/forms/fields.ts:13-19]().
- `stringFieldSchema`: Extends string schemas with regex `pattern` and `x-openai-suggestions` [typescript/src/shared/forms/fields.ts:23-26]().
- `standardFieldSchemas`: An array of validated schemas supporting single-select, multi-select, primitive types (string, number, boolean, enums), and string arrays without unsupported custom inputs [typescript/src/shared/forms/fields.ts:73-79]().

```typescript
// Example usage: standardFieldSchemas includes singleSelectSchema, multiSelectSchema, primitiveSchemas, etc.
import { standardFieldSchemas, OpenAIFormOption } from "./fields.js";
```

Sources: `typescript/src/shared/forms/fields.ts:1-81`()

---

## File Picker Fields & Validation

The `typescript/src/shared/forms/file-picker.ts` module implements `OpenAIFileFormFieldSchema`, which validates file and resource picker fields in forms.

### Schema Rules & Validation Logic

- `OpenAIFileFormFieldSchema`: A discriminated union on `type` supporting URI schemas with `x-openai-input` file configurations [typescript/src/shared/forms/file-picker.ts:24-36]().
- `isValidFileSelection`: A helper function that verifies whether selected values satisfy implicit/explicit selection criteria and reference valid supplied resources [typescript/src/shared/forms/file-picker.ts:66-76]().
- `superRefine` checks ensure that implicit selection cannot specify a default, and default URIs must exist within the provided resource options [typescript/src/shared/forms/file-picker.ts:37-62]().

Sources: `typescript/src/shared/forms/file-picker.ts:1-77`()

---

## Package Smoke Testing & Build Configuration

The `typescript/scripts/package-smoke.mjs` script validates the package integrity by packing the SDK using `pnpm pack`, creating temporary consumer projects for `shared`, `server`, and `app`, installing peer dependencies, and asserting correct exports and missing peer checks [typescript/scripts/package-smoke.mjs:1-116]().

```javascript
// Verification of package builds and imports via package-smoke.mjs
const temporary = await mkdtemp(join(tmpdir(), "mcp-extensions-package-"));
execFileSync("pnpm", ["pack", "--pack-destination", temporary], { cwd: project, stdio: "inherit" });
```

Sources: `typescript/scripts/package-smoke.mjs:1-117`()

---

## Relating Natural Language Features to Code Entities

To clarify how the shared package operationalizes MCP Extension features into code, the following diagrams relate system concepts to concrete code symbols.

### Diagram 1: Form Field Schema Validation Pipeline

```mermaid
graph TD
  NL_FormField[""NaturalLanguageFormInput""] --> Zod_OptionSchema[""optionSchema""]
  NL_FormField --> Zod_StringField[""stringFieldSchema""]
  Zod_OptionSchema --> Zod_StandardFields[""standardFieldSchemas""]
  Zod_StringField --> Zod_StandardFields
  Zod_StandardFields --> TS_OpenAIFormOption[""OpenAIFormOption""]
```

**Explanation:**  
The natural language form input concept is mapped into Zod validation schemas (`optionSchema`, `stringFieldSchema`) inside `typescript/src/shared/forms/fields.ts`, aggregating into `standardFieldSchemas` and exporting TypeScript types like `OpenAIFormOption`.

Sources: `typescript/src/shared/forms/fields.ts:1-81`()

---

### Diagram 2: File Picker & Resource Validation Flow

```mermaid
graph LR
  NL_FilePicker[""FilePickerFieldSpec""] --> Zod_FileSchema[""OpenAIFileFormFieldSchema""]
  Zod_FileSchema --> Func_Validate[""isValidFileSelection()""]
  Func_Validate --> Runtime_Check[""ResourceURIMatch""]
```

**Explanation:**  
File picker specifications are parsed by `OpenAIFileFormFieldSchema` in `typescript/src/shared/forms/file-picker.ts`, and validated at runtime using `isValidFileSelection()` to guarantee resource URIs match supplied options.

Sources: `typescript/src/shared/forms/file-picker.ts:1-77`()

---

## Summary Table: Key Shared Components

| Component | Role / Description | Location |
|---|---|---|
| Form Field Schemas | Zod definitions for standard fields, suggestions, and options | `typescript/src/shared/forms/fields.ts` [typescript/src/shared/forms/fields.ts:1-80]() |
| File Picker Schema | Schema and validation for resource/file pickers in forms | `typescript/src/shared/forms/file-picker.ts` [typescript/src/shared/forms/file-picker.ts:1-76]() |
| Package Smoke Test | Automated packaging and consumer module verification script | `typescript/scripts/package-smoke.mjs` [typescript/scripts/package-smoke.mjs:1-116]() |

Sources: `typescript/src/shared/forms/fields.ts:1-81`(), `typescript/src/shared/forms/file-picker.ts:1-77`(), `typescript/scripts/package-smoke.mjs:1-117`()

---

# Page: Python SDK (openai-mcp-extensions)

# Python SDK (openai-mcp-extensions)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.release-please-manifest.json](.release-please-manifest.json)
- [AGENTS.md](AGENTS.md)
- [python/README.md](python/README.md)
- [python/pyproject.toml](python/pyproject.toml)

</details>



This section provides a high-level overview of the Python SDK for OpenAI MCP Extensions. It focuses on the key Python packages that implement the extensions specification for MCP (Model Context Protocol) and how they facilitate building and integrating ChatGPT-specific extension features. The page introduces the main Python packages, their role in the overall architecture, packaging and tooling configurations, and links to more detailed child pages covering APIs and protocols.

---

## Overview

The Python SDK consists primarily of two interrelated packages, currently versioned at `0.2.1` `[.release-please-manifest.json:1-4]()`:
- `openai_mcp_extensions`
- `openai_mcp_form_protocol`

These packages provide the Python API surface that mirrors the MCP extensions specification, enabling developers to implement, consume, and extend MCP Apps and services in a Python environment. The SDK serves as a complement to the TypeScript SDK and supports Python-based MCP Server backends or tools that integrate deeply with ChatGPT’s platform extensions.

Sources:
- `.release-please-manifest.json:1-4`
- `python/pyproject.toml:1-10`

---

## Package Structure, Packaging & Tooling

### `openai_mcp_extensions` & `openai_mcp_form_protocol`

Both packages are bundled in the `python/` directory using standard setuptools configuration under `src/` `[python/pyproject.toml:18-20]()`. The project requires Python `>=3.10` and depends on core libraries including `mcp>=2.0.0,<3`, `mcp-types>=2.0.0,<3`, and `pydantic>=2.12` `[python/pyproject.toml:6-9]`.

### Tooling & Type Checking

The SDK employs strict type checking and linting standards:
- **Pyright**: Configured with `strict` type-checking mode and custom stub paths `[python/pyproject.toml:25-31]()`.
- **Ruff**: Configured for linting and import sorting (`isort` with `known-first-party = ["openai_mcp_extensions"]`) `[python/pyproject.toml:33-42]()`.
- **Pytest**: Configured with `pythonpath = ["src"]` for running test suites `[python/pyproject.toml:43-44]()`.

Sources:
- `python/pyproject.toml:1-45`

---

## Relationship to MCP Extensions Specification

The Python SDK implements key parts of the OpenAI MCP extensions spec by translating the JSON-centric specification into typed Python objects, utility functions, and protocols. This makes it easier to build MCP Servers and clients in Python that follow the spec's defined entrypoints, display modes, resource representations, forms, and settings.

The SDK closely aligns with the spec documented at `docs/spec.md`, covering topics such as:

- Global, thread, and file entrypoints for MCP Apps
- UI extension points and deep linking
- Mentions and resource search integrations
- OpenAI form elicitation protocols
- Structured settings management

Sources:
- `python/README.md:1-228`

---

## Diagrams: Bridging Natural Language Concepts to Code Entities

### 1. System Overview: Python SDK Packages and Spec Features

```mermaid
graph LR
  NLSpec["Natural Language: MCP Extensions Spec"]
  PySDK["Python SDK (openai-mcp-extensions)"]
  ExtensionsPkg["Package: openai_mcp_extensions"]
  FormProtocolPkg["Package: openai_mcp_form_protocol"]

  NLSpec -->|implements| PySDK
  PySDK --> ExtensionsPkg
  PySDK --> FormProtocolPkg

  ExtensionsPkg --> ExtensionsPy["Modules: extensions.py, mentions.py, resources.py, settings.py, ui.py, _models.py"]
  FormProtocolPkg --> FormModules["_elicitation.py, _resource_picker.py, _schema.py"]

  ExtensionsPkg -.->|mirrors spec features| NLSpec
  FormProtocolPkg -.->|supports forms & elicitation| NLSpec
```

Sources:
- `python/pyproject.toml:1-21`
- `python/README.md:1-195`

### 2. Code Entities in Python SDK and Build Configuration

```mermaid
graph TD
  PyProject["pyproject.toml"]
  Setuptools["setuptools.build_meta"]
  ExtensionsPkg["openai_mcp_extensions"]
  FormProtocolPkg["openai_mcp_form_protocol"]
  PyrightConfig["tool.pyright"]
  RuffConfig["tool.ruff"]

  PyProject -->|builds| Setuptools
  Setuptools -->|finds package| ExtensionsPkg
  Setuptools -->|finds package| FormProtocolPkg
  PyProject --> PyrightConfig
  PyProject --> RuffConfig
```

Sources:
- `python/pyproject.toml:14-42`

---

## Links to Child Pages

For detailed API references, usage examples, and module descriptions, please see the following child pages:

- ### [Extension Helpers](#4.1)
  Covers `extensions.py`, `mentions.py`, `resources.py`, `settings.py`, `ui.py` and `_models.py`. This page details the Python API surface that corresponds to the MCP Extensions specification’s various extension categories.

- ### [Form Protocol Package](#4.2)
  Details the `openai_mcp_form_protocol` package, as well as the form-related modules in `openai_mcp_extensions/form`. Includes `_elicitation.py`, `_resource_picker.py`, and `_schema.py`; focused on implementing the OpenAI form elicitation protocol and schema constructs.

---

## Summary

The Python SDK for OpenAI MCP Extensions offers a robust, typed API surface that mirrors the comprehensive MCP Extensions specification. Together, `openai_mcp_extensions` and `openai_mcp_form_protocol` packages enable Python developers to build and extend MCP Apps that work seamlessly within the ChatGPT platform and its multi-client environment.

By splitting core extension helper modules and form protocol concerns into distinct packages, the Python SDK maintains modularity and clarity, easing maintenance and adoption.

For hands-on usage and API details, refer to [Extension Helpers](#4.1) and [Form Protocol Package](#4.2).

---

Sources:  
- `.release-please-manifest.json:1-4`  
- `python/pyproject.toml:1-45`  
- `python/README.md:1-228`

---

# Page: Extension Helpers

# Extension Helpers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [AGENTS.md](AGENTS.md)
- [python/README.md](python/README.md)

</details>



This section (4.1) documents the Python API surface provided in the `openai_mcp_extensions` package, focusing on its helper modules that mirror the OpenAI MCP Extensions specification [python/README.md:1-25](). These helpers wrap and expose the extension points defined in the spec, allowing developers to interact with MCP Extensions through familiar Python constructs [python/README.md:1-12]().

The primary modules covered here are:
- `extensions.py`
- `mentions.py`
- `resources.py`
- `settings.py`
- `ui.py`
- `_models.py`

Collectively, these modules form the Python SDK’s core interface for the Extensions layer, enabling manipulation of extension metadata, mentions handling, resource management, structured settings, UI updates, and model context interactions [python/README.md:13-144]().

---

## 1. Overview

The Python extension helpers are a direct API surface reflecting the OpenAI MCP Extensions specification [python/README.md:1-25](). They provide:

- Typed classes for extension types and schemas [python/README.md:33-64]().
- Utility functions for constructing, parsing, and validating extension payloads [python/README.md:1-25]().
- Integration points aligned with the MCP App—offering structured entrypoint definitions, resource pickers, mention objects, and display modes [python/README.md:88-144]().
- Facilities to encode/decode references to files, threads, mentions, and application state [python/README.md:146-194]().

The API design favors explicit data modeling, employing Pydantic models (or equivalents) to ensure the fidelity of data structures in extensions calls [python/README.md:33-64](). These helpers target server-side MCP implementations written in Python intending to interface with ChatGPT and other MCP host environments using the extensions spec [python/README.md:1-25]().

Sources: `python/README.md:1-194`

---

## 2. Module Descriptions and Data Flow

### 2.1. `extensions.py`

This module defines the root entrypoints and the base extension interfaces. It provides classes that represent an MCP App’s declared extensions, including entrypoint tooling and initialization hooks [python/README.md:88-144]().

**Key Features:**
- Encapsulation of MCP App extensions metadata [python/README.md:88-144]().
- Definitions for app entrypoint types (e.g., global, thread, file) [python/README.md:88-144]().
- Helpers to enumerate and interact with the declared extensions from an MCP server's perspective [python/README.md:88-144]().

*Dataflow:*
1. MCP Server code uses `extensions.py` types to declare which extensions are supported [python/README.md:88-144]().
2. When registering an MCP App, these declarations propagate into the metadata served via MCP discovery [python/README.md:88-144]().
3. Client-side MCP applications and ChatGPT consume this metadata to render UI or invoke handlers [python/README.md:88-144]().

Sources: `python/README.md:88-144`

---

### 2.2. `mentions.py`

This module focuses on the Composer at-mentions extension [python/README.md:160-194](). It provides Python classes and utilities to construct and parse mention objects, supporting '@mentions' in chat composition or documents [python/README.md:160-194]().

**Key Features:**
- Typed mention data classes mapping to `_meta["openai/ui"]["mentions"]` [python/README.md:160-194]().
- Utilities to create mentions referencing MCP resources (files, threads, models) [python/README.md:160-194]().
- Parsers to interpret mentions embedded in MCP messages or content [python/README.md:160-194]().

*Dataflow:*
- Extension clients embed mention data using these classes [python/README.md:160-194]().
- When the user types or triggers an @-mention, these structures are used to serialize that mention for transmission [python/README.md:160-194]().
- On input, the MCP server or other extensions deserialize mentions for processing [python/README.md:160-194]().

Sources: `python/README.md:160-194`

---

### 2.3. `resources.py`

This module maps the file system and resource management extensions in MCP [python/README.md:146-158](). It contains logic to represent attached resources, file streams, thumbnails, and resource display modes [python/README.md:88-118]().

**Key Features:**
- Typed classes encapsulating resource metadata (e.g., thumbnails, file URIs) [python/README.md:88-118]().
- Helper functions to generate resource descriptors for UI requests [python/README.md:88-118]().
- Resource picking interfaces compliant with the spec [python/README.md:88-118]().

*Dataflow:*
- MCP Servers provide resources information using these data models [python/README.md:88-118]().
- Clients render or display these resources using metadata conveyed by this module [python/README.md:88-118]().
- The file extension handlers leverage these helpers to map resources to UI components [python/README.md:146-158]().

Sources: `python/README.md:88-158`

---

### 2.4. `settings.py`

Settings extensions provide structured configuration options for MCP Apps [python/README.md:31-86](). This module models structured settings schemas, setting entries, validation logic, and settings persistence [python/README.md:31-86]().

**Key Features:**
- Schema classes for structured settings as defined in the extensions spec [python/README.md:31-64]().
- Validation functions to enforce settings constraints [python/README.md:66-76]().
- Representation of default values, types, and display order for setting fields [python/README.md:31-64]().

*Dataflow:*
- MCP Server settings screens use these models to construct UI forms [python/README.md:31-86]().
- Client updates to settings are validated using helpers before application [python/README.md:66-76]().
- Settings changes propagate via MCP to update app configuration dynamically [python/README.md:66-76]().

Sources: `python/README.md:31-86`

---

### 2.5. `ui.py`

This module handles UI-related extensions such as `ui/message`, `ui/update-model-context`, and other user interface signals defined in the extensions spec [python/README.md:88-144]().

**Key Features:**
- Classes representing UI messages, commands, and updates [python/README.md:88-144]().
- Helpers to produce structured UI responses on server-side MCP handlers [python/README.md:88-144]().
- Integration points for updating model context, rendering messages, or manipulating UI state [python/README.md:88-144]().

*Dataflow:*
- MCP Server sends UI commands or messages constructed via these helpers [python/README.md:88-144]().
- Client-side MCP Apps interpret these messages to update displays or context [python/README.md:88-144]().
- User interaction events are propagated back to server extensions for handling [python/README.md:88-144]().

Sources: `python/README.md:88-144`

---

### 2.6. `_models.py`

A private internal module containing foundational model classes and schema definitions shared by the above modules [python/README.md:33-136](). It centralizes common data structures and enforces consistency across extension helpers [python/README.md:33-136]().

**Key Features:**
- Base Pydantic models that others inherit [python/README.md:33-51]().
- Common validation logic [python/README.md:66-76]().
- Type aliases and utility data containers [python/README.md:33-51]().

*Dataflow:*
- Used internally by public modules to maintain consistent object schemas [python/README.md:33-136]().
- Abstracts shared data structure concerns to reduce duplication [python/README.md:33-136]().

Sources: `python/README.md:33-136`

---

## 3. Natural Language Space to Code Entity Space Diagrams

These diagrams illustrate how user-visible MCP extension concepts from the specification correspond to concrete Python classes and files in the codebase [python/README.md:1-194]().

### 3.1. MCP Extensions Concepts to Python Modules

```mermaid
graph TD
  NLP["Natural Language Space"]
  CodeEntity["Code Entity Space"]

  NLP -->|"Extensions Specification"| CodeEntity
  NLP -->|"Defines extensions e.g. EntryPoints, Mentions, Resources"| CodeEntity

  subgraph "NLP Concepts"
    A["@mentions in Composer"]
    B["Structured Settings Schema"]
    C["Resource Pickers & Thumbnails"]
    D["UI Messages & Model Context Updates"]
    E["App Entrypoints (Global, Thread, File)"]
  end

  subgraph "Python Modules"
    A1["mentions.py"]
    B1["settings.py"]
    C1["resources.py"]
    D1["ui.py"]
    E1["extensions.py"]
  end

  A --> A1
  B --> B1
  C --> C1
  D --> D1
  E --> E1
```

*Explanation:* The spec describes various extension points; each is mirrored by a Python helper module (`mentions.py` for mentions, `settings.py` for structured settings, etc.) [python/README.md:31-194](). This mapping aids developers to locate the API for a concept quickly [python/README.md:1-25]().

Sources: `python/README.md:1-194`

---

### 3.2. MCP Server Lifecycle and Extension Helpers Interaction

```mermaid
sequenceDiagram
  participant Dev as Developer Python MCP Server Code
  participant EP as extensions.py (Entrypoints)
  participant Ment as mentions.py
  participant Res as resources.py
  participant Set as settings.py
  participant UI as ui.py
  participant Client as MCP Client (ChatGPT)

  Dev->>EP: Declare entrypoints, tools, capabilities
  Dev->>Ment: Create mention objects for chat content
  Dev->>Res: Attach resource metadata and thumbnails
  Dev->>Set: Define/validate structured settings schemas
  Dev->>UI: Emit UI messages and context updates

  EP->>Client: Publish extensions metadata via MCP discovery
  Ment->>Client: Deliver mentions embedded in content
  Res->>Client: Provide resource displays and pickers
  Set->>Client: Render settings forms, validate inputs
  UI->>Client: Send UI commands, update model context

  Client->>Dev: User interactions and inputs
  Dev->>Ment: Parse mentions from user inputs
  Dev->>Set: Process settings changes
```

*Explanation:* This flow shows Developer code using Python extension helpers to declare and manage extensions on the MCP Server side, which then communicates with MCP Clients like ChatGPT [python/README.md:1-194](). User interactions flow back into the server extensions via the same helpers, ensuring full bidirectional MCP extension lifecycle support [python/README.md:1-194]().

Sources: `python/README.md:1-194`

---

## 4. Key Classes & Functions Summary

| Module       | Key Classes/Functions                            | Role                                                         |
|--------------|-------------------------------------------------|--------------------------------------------------------------|
| `extensions.py` | `Entrypoint`, `ExtensionTool`                  | Define and manage MCP app extension entrypoints and tools [python/README.md:88-144](). |
| `mentions.py`   | `Mention`, `create_mention()`, `parse_mentions()` | Construct and process '@mention' objects in chat composition [python/README.md:160-194](). |
| `resources.py`  | `Resource`, `Thumbnail`, `ResourcePicker`        | Represent resource files, thumbnails for UI display [python/README.md:88-118](). |
| `settings.py`   | `SettingsSchema`, `SettingEntry`, `validate_settings()` | Define structured settings and validate user inputs [python/README.md:31-86](). |
| `ui.py`         | `UIMessage`, `ModelContextUpdate`                 | Send UI messages and update model contexts on client side [python/README.md:88-144](). |
| `_models.py`    | Base models, shared schema definitions             | Foundational data models for all extensions helpers [python/README.md:33-136](). |

Sources: `python/README.md:31-194`

---

## 5. Implementation Insights

- The helpers use strict typing and validation to ensure all messages and metadata conform to the specification [python/README.md:33-64]().
- Consistent naming parallels MCP extension spec keys, making direct navigation between spec and code natural [python/README.md:1-25]().
- The `ui.py` module is pivotal for dynamic UI state modifications through model context updates or chat UI messages [python/README.md:88-144]().
- The resource helpers abstract away complexity of resource URIs, thumbnails, and display modes, hiding lower-level details from MCP Server logic [python/README.md:88-118]().
- Mentions facilitate metadata-rich linking between chat messages and external resources/modules, improving contextual understanding [python/README.md:160-194]().
- Structured settings provide a robust way to configure MCP Apps in a user-friendly, validated fashion, reducing runtime errors [python/README.md:31-86]().
- The private `_models.py` enforces consistent data constraints and serves as a single source of truth for schemas [python/README.md:33-136]().

Sources: `python/README.md:31-194`

---

## 6. Summary

The extension helper modules collectively provide a comprehensive Python SDK aligned with the OpenAI MCP Extensions specification [python/README.md:1-25](). They enable MCP Servers to declare, process, and respond to extension calls in a type-safe and structured way [python/README.md:31-144](). Developers can interact with complex extension features like at-mentions, structured settings, resource management, and UI message handling through intuitive Python models and utilities reflecting the spec’s design [python/README.md:31-194]().

Sources: `python/README.md:1-194`

---

# Page: Form Protocol Package

# Form Protocol Package

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [python/src/openai_mcp_extensions/form/__init__.py](python/src/openai_mcp_extensions/form/__init__.py)
- [python/src/openai_mcp_extensions/form/_resource_picker.py](python/src/openai_mcp_extensions/form/_resource_picker.py)
- [python/src/openai_mcp_form_protocol/__init__.py](python/src/openai_mcp_form_protocol/__init__.py)

</details>



## Purpose and Scope

The **Form Protocol Package** provides the implementation for OpenAI MCP form elicitation within Python, bridging conversational AI interactions and structured, validated UI inputs [python/src/openai_mcp_form_protocol/__init__.py:1](). It encompasses the standalone `openai_mcp_form_protocol` validation core and the `openai_mcp_extensions/form` integration layer [python/src/openai_mcp_extensions/form/__init__.py:1-23]().

Key components include:
- `openai_mcp_form_protocol`: Defines rigorous Pydantic-based schemas, option annotations, string/array constraints, and unchanged JSON answer validation [python/src/openai_mcp_form_protocol/__init__.py:1-182]().
- `_resource_picker.py`: Implements resource and file picker metadata generators like `resource_input` for `Field(json_schema_extra=...)` [python/src/openai_mcp_extensions/form/_resource_picker.py:1-68]().
- `_elicitation.py` and `_mrtr.py`: Orchestrate form elicitation sessions and multi-round-trip requests (`request_form_input`) [python/src/openai_mcp_extensions/form/__init__.py:3-7]().

Sources:
- `python/src/openai_mcp_form_protocol/__init__.py:1-28`
- `python/src/openai_mcp_extensions/form/__init__.py:1-24`

---

## 1. Package Layout & Core Modules

The package functionality is distributed across validation schemas and extension helpers:

| Module / Package | Path | Primary Responsibilities |
| :--- | :--- | :--- |
| `openai_mcp_form_protocol` | `python/src/openai_mcp_form_protocol/__init__.py` | Base models (`FormModel`), `FormField`, `_ResourceInput`, `_StringSchema`, and answer validation routines (`is_valid_value`, `prepare_field_submission`) [python/src/openai_mcp_form_protocol/__init__.py:1-33](). |
| `openai_mcp_extensions.form` | `python/src/openai_mcp_extensions/form/__init__.py` | Exposes form elicitation (`elicit_form`), multi-round-trip requests (`request_form_input`), and resource pickers (`resource_input`) [python/src/openai_mcp_extensions/form/__init__.py:1-23](). |
| `_resource_picker` | `python/src/openai_mcp_extensions/form/_resource_picker.py` | Generates `x-openai-input` metadata for resource/file selection fields [python/src/openai_mcp_extensions/form/_resource_picker.py:1-38](). |

Sources:
- `python/src/openai_mcp_form_protocol/__init__.py:1-33`
- `python/src/openai_mcp_extensions/form/__init__.py:1-24`
- `python/src/openai_mcp_extensions/form/_resource_picker.py:1-38`

---

## 2. Schema Models and Validation Pipeline

The `openai_mcp_form_protocol` package uses Pydantic `BaseModel` with strict typing and extra-field prohibition to validate form inputs and definitions [python/src/openai_mcp_form_protocol/__init__.py:31-33]().

### Core Validation Structures
- `FormModel`: Base class configured with `ConfigDict(extra="forbid", strict=True)` [python/src/openai_mcp_form_protocol/__init__.py:31-33]().
- `McpAppToolTarget`: Represents tool execution targets with name and arguments (`dict[str, JsonValue]`) [python/src/openai_mcp_form_protocol/__init__.py:35-39]().
- `_OptionAnnotations`: Validates options with thumbnails (`x-openai-thumbnail`) ensuring HTTPS or valid base64 data URIs [python/src/openai_mcp_form_protocol/__init__.py:44-67]().
- `_StringConstraints` & `_StringSchema`: Enforces `minLength`, `maxLength`, regex patterns, and string formats (`email`, `uri`, `date`, `date-time`), alongside suggestions (`x-openai-suggestions`) [python/src/openai_mcp_form_protocol/__init__.py:76-105]().
- `_UserResourceOptions` & `_ResourceInput`: Validates resource options, MIME tokens, accept filters, and uniqueness of URIs [python/src/openai_mcp_form_protocol/__init__.py:108-158]().

Sources:
- `python/src/openai_mcp_form_protocol/__init__.py:31-182`

---

## 3. Resource and File Pickers (`_resource_picker.py`)

The `_resource_picker` module provides helper functions to inject `x-openai-input` metadata into Pydantic field schemas [python/src/openai_mcp_form_protocol:1-69]().

### Key Functions
- `resource_input(*, options, selection, user_options)`: Builds resource-picker metadata under the `x-openai-input` key [python/src/openai_mcp_extensions/form/_resource_picker.py:26-38]().
- `file_input(*, options, selection, user_options)`: Deprecated wrapper around `_input("file", ...)` [python/src/openai_mcp_extensions/form/_resource_picker.py:41-50]().
- `_input(...)`: Internal builder serializing resource options using model dumps with alias support [python/src/openai_mcp_extensions/form/_resource_picker.py:52-68]().

Sources:
- `python/src/openai_mcp_extensions/form/_resource_picker.py:1-69`

---

## 4. Natural Language to Code Entity Mapping

The transition from conversational prompts in ChatGPT to Python code execution is governed by the form protocol pipeline.

### Diagram: Natural Language to Code Entity Space

```mermaid
graph TD
    NL[""User Conversation Prompt""] --> Chat[""ChatGPT Runtime""]
    Chat --> Elicit[""elicit_form (openai_mcp_extensions/form/_elicitation.py)""]
    Elicit --> MRTR[""request_form_input (openai_mcp_extensions/form/_mrtr.py)""]
    MRTR --> Schema[""FormSchema / FormField (openai_mcp_form_protocol)""]
    Schema --> Picker[""resource_input (openai_mcp_extensions/form/_resource_picker.py)""]
    Picker --> Val[""is_valid_value / validate_form_selections""]
```

Sources:
- `python/src/openai_mcp_extensions/form/__init__.py:1-24`
- `python/src/openai_mcp_form_protocol/__init__.py:1-28`

---

## 5. Form Elicitation and Data Flow Architecture

### Diagram: Form Validation & Submission Data Flow

```mermaid
graph LR
    User[""User Input""] --> Payload[""Form Submission Payload""]
    Payload --> Parse[""Pydantic Validation (FormModel)""]
    Parse --> CheckUri[""_valid_uri / _valid_string""]
    CheckUri -->|Valid| Success[""Completed Field Submission""]
    CheckUri -->|Invalid| Error[""ValidationError Raised""]
```

Sources:
- `python/src/openai_mcp_form_protocol/__init__.py:31-158`
- `python/src/openai_mcp_extensions/form/_resource_picker.py:26-68`

---

## Summary Table: Protocol Functions

| Function / Class | Module | Role |
| :--- | :--- | :--- |
| `FormModel` | `openai_mcp_form_protocol` | Strict Pydantic base config (`extra="forbid"`) [python/src/openai_mcp_form_protocol/__init__.py:31-33]() |
| `resource_input` | `openai_mcp_extensions.form` | Generates `x-openai-input` resource picker dictionary [python/src/openai_mcp_extensions/form/_resource_picker.py:26-38]() |
| `elicit_form` | `openai_mcp_extensions.form` | Initiates form elicitation sessions [python/src/openai_mcp_extensions/form/__init__.py:3-5]() |
| `request_form_input` | `openai_mcp_extensions.form` | Handles multi-round-trip requests (`_mrtr.py`) [python/src/openai_mcp_extensions/form/__init__.py:7]() |

Sources:
- `python/src/openai_mcp_form_protocol/__init__.py:31-33`
- `python/src/openai_mcp_extensions/form/__init__.py:1-24`
- `python/src/openai_mcp_extensions/form/_resource_picker.py:26-38`

---

# Page: Bits & Bolts Example Plugin

# Bits & Bolts Example Plugin

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [plugins/bits-and-bolts/README.md](plugins/bits-and-bolts/README.md)
- [plugins/bits-and-bolts/src/app/controller.ts](plugins/bits-and-bolts/src/app/controller.ts)
- [plugins/bits-and-bolts/src/vite-env.d.ts](plugins/bits-and-bolts/src/vite-env.d.ts)

</details>



The **Bits & Bolts** plugin is a comprehensive demonstration plugin within the MCP Extensions ecosystem, designed to showcase the full range of available extension points through an interactive CAD parts library `[plugins/bits-and-bolts/README.md:1-3]`. It enables browsing, importing, inspecting, and selecting reusable CAD components with rich 3D visualization and integrated Codex interaction `[plugins/bits-and-bolts/src/app/controller.ts:39-115]`. Serving both as a practical tool and a kitchen-sink example, it illustrates how various extension mechanisms interoperate in a complex MCP plugin `[plugins/bits-and-bolts/README.md:1-3]`.

---

## Purpose and Scope

Bits & Bolts provides an end-to-end example of a plugin that includes:

- **Manifest and MCP configuration:** Defines plugin metadata, interface properties, onboard skill, and MCP server startup `[plugins/bits-and-bolts/README.md:1-3]`.
- **Server-side implementation:** Implements catalog management, local data stores, and form elicitation flows. For details, see [Plugin MCP Server](#5.1).
- **Client-side UI and 3D viewer:** Incorporates an interactive Three.js-based viewer supporting multiple CAD file formats and user controls `[plugins/bits-and-bolts/src/app/controller.ts:1-170]`. For details, see [Plugin App UI & 3D Viewer](#5.2).
- **Assets and model generation:** Bundles icons, keycap legends SVGs, and mesh model JSON, along with Python scripts to rebuild assets. For details, see [Assets, Keycap Legends & Model Generation](#5.3).
- **Build, development, and testing scripts:** Automates packaging, development live-reload, and test execution with scripts integrating Node.js and pnpm. For details, see [Plugin Build, Dev & Test Scripts](#5.4).

Sources: `[plugins/bits-and-bolts/README.md:1-3]`, `[plugins/bits-and-bolts/src/app/controller.ts:1-190]`

---

## Plugin Manifest and Configuration

At the core is the plugin manifest (`plugin.json`), which declares the plugin’s identity, display information, capabilities, and extensions such as onboarding skills. It specifies the main MCP server entry via `.mcp.json`, instructing to run the server node process `[plugins/bits-and-bolts/README.md:1-3]`.

```mermaid
graph LR
  Manifest["plugin.json"] --> MCPConfig[".mcp.json"]
  MCPConfig --> ServerEntry["dist/server.js"]
  Manifest --> SkillsDir["skills/"]
  Manifest --> Assets["assets/"]
```
*Figure 1: Plugin Manifest Configuration Layout*

Sources: `[plugins/bits-and-bolts/README.md:1-3]`

---

## Server-Side Components

The server-side implementation in `src/server` manages the part catalog, local file storage, and form elicitation handling `[plugins/bits-and-bolts/README.md:1-3]`. It registers API routes for catalog access and file manipulation, integrates trusted file path handling, and supports resource read/write subscriptions to keep the viewer state synchronized `[plugins/bits-and-bolts/src/app/controller.ts:157-169]`.

For detailed implementation of catalog management, local stores, forms, register fixtures, and tests, see [Plugin MCP Server](#5.1).

Sources: `[plugins/bits-and-bolts/README.md:1-3]`, `[plugins/bits-and-bolts/src/app/controller.ts:157-169]`

---

## Client-Side App UI and 3D Viewer

The plugin’s interactive UI, implemented in `src/app`, presents the catalog and 3D viewer to users `[plugins/bits-and-bolts/src/app/controller.ts:39-115]`. It integrates with Three.js to render CAD files, manage point annotations, and handle camera states `[plugins/bits-and-bolts/src/app/controller.ts:1-170]`. The controller manages app initialization, viewport rendering, and state synchronization `[plugins/bits-and-bolts/src/app/controller.ts:39-110]`.

For detailed controllers, viewers, Three.js renderers, and file viewer entrypoints, see [Plugin App UI & 3D Viewer](#5.2).

Sources: `[plugins/bits-and-bolts/src/app/controller.ts:1-190]`, `[plugins/bits-and-bolts/src/vite-env.d.ts:1-19]`

---

## Assets, Keycap Legends & Model Generation

Assets supporting Bits & Bolts include icons, SVG keycap legends, and prebuilt mesh JSON files for CAD models `[plugins/bits-and-bolts/README.md:1-3]`. These assets are paired with Python scripts (`build-models.py`, `model_gltf.py`, `prepare-legends.py`) that allow rebuilding 3D models and legends from source data.

For details on asset structures, model generation scripts, and requirements, see [Assets, Keycap Legends & Model Generation](#5.3).

Sources: `[plugins/bits-and-bolts/README.md:1-3]`

---

## Build, Development & Testing Scripts

Bits & Bolts includes Node.js automation scripts (`scripts/build.mjs`, `build-app.mjs`, `dev.mjs`, `test.mjs`) to handle compilation, local development preview servers, and testing workflows `[plugins/bits-and-bolts/README.md:1-3]`.

For instructions on building, running development servers, executing tests, and utilizing skills, see [Plugin Build, Dev & Test Scripts](#5.4).

Sources: `[plugins/bits-and-bolts/README.md:1-3]`

---

## Diagram: Mapping Natural Language Concepts to Code Entities

```mermaid
graph LR
  NL_BrowseParts["Browse CAD parts"] --> ServerCatalog["src/server/catalog.ts"]
  NL_Inspect3D["Inspect 3D Models"] --> ViewerController["plugins/bits-and-bolts/src/app/controller.ts"]
  NL_ImportFiles["Import STEP/STL Files"] --> ServerWasm["plugins/bits-and-bolts/src/app/controller.ts:readWasm"]
  NL_FormElicitation["Form-based Part Picking"] --> ServerForms["src/server/forms.ts"]
  NL_Onboarding["Plugin Onboarding"] --> SkillsOnboarding["skills/onboarding/SKILL.md"]
```
*Figure 2: Natural Language to Code Entity Mapping*

Sources: `[plugins/bits-and-bolts/src/app/controller.ts:39-170]`, `[plugins/bits-and-bolts/README.md:1-3]`

---

## Diagram: Component Interaction Topology

```mermaid
flowchart TB
  PluginManifest["plugin.json"]
  MCPServer["MCP Server (dist/server.js)"]
  ClientApp["Client App & Viewer (src/app/controller.ts)"]
  AssetsDir["Assets & Models (assets/)"]
  
  PluginManifest --> MCPServer
  PluginManifest --> AssetsDir
  MCPServer --> ClientApp
  MCPServer --> AssetsDir
```
*Figure 3: Component Interaction Topology*

Sources: `[plugins/bits-and-bolts/src/app/controller.ts:1-190]`, `[plugins/bits-and-bolts/README.md:1-3]`

---

## Summary

The Bits & Bolts plugin demonstrates advanced MCP extension capabilities through an interactive CAD component environment `[plugins/bits-and-bolts/README.md:1-3]`. 

For deeper technical details, explore the child pages:
- [Plugin MCP Server](#5.1)
- [Plugin App UI & 3D Viewer](#5.2)
- [Assets, Keycap Legends & Model Generation](#5.3)
- [Plugin Build, Dev & Test Scripts](#5.4)

Sources: `[plugins/bits-and-bolts/README.md:1-3]`, `[plugins/bits-and-bolts/src/app/controller.ts:1-190]`

---

# Page: Plugin MCP Server

# Plugin MCP Server

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [plugins/bits-and-bolts/src/server/catalog-import.test.ts](plugins/bits-and-bolts/src/server/catalog-import.test.ts)
- [plugins/bits-and-bolts/src/server/catalog.ts](plugins/bits-and-bolts/src/server/catalog.ts)
- [plugins/bits-and-bolts/src/server/forms.ts](plugins/bits-and-bolts/src/server/forms.ts)
- [plugins/bits-and-bolts/src/server/index.ts](plugins/bits-and-bolts/src/server/index.ts)

</details>



The **Plugin MCP Server** is the core backend component of the *Bits & Bolts* example plugin located in `plugins/bits-and-bolts/src/server`. This server implements MCP extension features including catalog management, preferences persistence, form elicitations, tool registrations, and file handling [plugins/bits-and-bolts/src/server/index.ts:26-63]().

---

## Purpose and Scope

This section documents the **Plugin MCP Server's** implementation details, including its key modules and tests:

- `catalog.ts` — Manages part catalogs, storage paths, seed models, and preferences persistence [plugins/bits-and-bolts/src/server/catalog.ts:1-199]().
- `forms.ts` — Implements `elicitCadForm` for schema validation, fallback dialogs, and protocol negotiation [plugins/bits-and-bolts/src/server/forms.ts:16-89]().
- `index.ts` — Initializes `McpServer` and registers tools via `serveStdio` [plugins/bits-and-bolts/src/server/index.ts:26-63]().
- `catalog-import.test.ts` — Validates bounded file imports, format checks, and stream safety [plugins/bits-and-bolts/src/server/catalog-import.test.ts:9-177]().

---

## Architecture Overview

The Plugin MCP Server runs as a stdio-based Node.js process that communicates with the MCP host using `serveStdio` [plugins/bits-and-bolts/src/server/index.ts:26-63](). It bridges external requests to local catalog operations, file stores, and form elicitation handlers.

### Diagram: Natural Language Space to Code Entity Space (Server Bootstrap & Tool Registration)

```mermaid
flowchart TB
  subgraph Natural_Language_Space ["Natural Language Space"]
    UserRequest["User CAD Import Request"]
  end

  subgraph Code_Entity_Space ["Code Entity Space"]
    Stdio["serveStdio() in index.ts"]
    ServerInit["McpServer() instance"]
    ToolReg["server.registerTool('cad.importPart')"]
    StoreImport["store.import()"]
    CadServer["registerCadServer() in register.ts"]
  end

  UserRequest --> Stdio
  Stdio --> ServerInit
  ServerInit --> ToolReg
  ToolReg --> StoreImport
  ServerInit --> CadServer

  style Stdio fill:none,stroke:#333,stroke-width:2px
  style ServerInit fill:none,stroke:#333,stroke-width:2px
  style ToolReg fill:none,stroke:#333,stroke-width:2px
  style StoreImport fill:none,stroke:#333,stroke-width:2px
  style CadServer fill:none,stroke:#333,stroke-width:2px
```

*Diagram 1: Mapping natural language tool invocation requests to server entrypoints and registration functions.*

Sources:  
- `plugins/bits-and-bolts/src/server/index.ts`  

---

## Module Details

### 1. Catalog & Preferences Module (`catalog.ts`)

**Role:** Manages CAD part persistence, seed migration, and user configuration preferences [plugins/bits-and-bolts/src/server/catalog.ts:48-156]().  
**Key Functions:**
- `getCadPreferences()` / `setCadPreferences()`: Read and write preferences JSON files safely using temporary staging files [plugins/bits-and-bolts/src/server/catalog.ts:48-77]().
- `initializeCatalog()`: Ensures model directory structures exist, reads the catalog manifest, and migrates bundled seed parts if versioning requires it [plugins/bits-and-bolts/src/server/catalog.ts:79-156]().
- `readPartBytes()`: Retrieves raw part bytes and supports switching to display representations (GLB) for seed models [plugins/bits-and-bolts/src/server/catalog.ts:166-199]().

Sources:  
- `plugins/bits-and-bolts/src/server/catalog.ts`  

### 2. Forms & Elicitation Module (`forms.ts`)

**Role:** Handles protocol negotiation and form input elicitation depending on client capabilities [plugins/bits-and-bolts/src/server/forms.ts:16-89]().  
**Key Functions:**
- `elicitCadForm()`: Parses `ServerContext` and checks the negotiated protocol version [plugins/bits-and-bolts/src/server/forms.ts:16-27](). If protocol version is `>= 2026-07-28`, it invokes `requestFormInput()` [plugins/bits-and-bolts/src/server/forms.ts:25-27](); otherwise, it evaluates client extensions (`openai/elicitation` or `openai/form`) and maps image pickers or standard input fields accordingly [plugins/bits-and-bolts/src/server/forms.ts:28-89]().

Sources:  
- `plugins/bits-and-bolts/src/server/forms.ts`  

### 3. Server Entrypoint (`index.ts`)

**Role:** Initializes the server instance and registers tools and resource templates [plugins/bits-and-bolts/src/server/index.ts:26-63]().  
**Key Logic:**
- Creates an `McpServer` with name `bits-and-bolts` and theme-aware SVG icons [plugins/bits-and-bolts/src/server/index.ts:8-32]().
- Initializes the local store using `createLocalStore()` [plugins/bits-and-bolts/src/server/index.ts:33]() and registers the `cad.importPart` tool [plugins/bits-and-bolts/src/server/index.ts:34-47]().
- Calls `registerCadServer()` to attach UI resources, wasm payloads, and form elicitation handlers [plugins/bits-and-bolts/src/server/index.ts:48-61]().

Sources:  
- `plugins/bits-and-bolts/src/server/index.ts`  

---

## Data Flow and Request Handling

### Diagram: Natural Language Space to Code Entity Space (Form Elicitation Flow)

```mermaid
sequenceDiagram
  participant User as "User Prompt"
  participant Index as "index.ts"
  participant Forms as "forms.ts (elicitCadForm)"
  participant Server as "McpServer / ServerContext"

  User->>Index: "Edit CAD part parameters"
  Index->>Forms: elicitCadForm(server, context, params)
  Forms->>Server: Check mcpReq.envelope & protocolVersion
  alt Protocol Version >= 2026-07-28
    Forms->>Server: requestFormInput(context, params)
  else Legacy Client Capability
    Forms->>Server: context.mcpReq.send(openai/form)
  end
  Server-->>User: Return elicitation result / content
```

*Diagram 2: Sequence flow illustrating how prompt instructions map to form elicitation handlers and protocol checks.*

Sources:  
- `plugins/bits-and-bolts/src/server/forms.ts`  
- `plugins/bits-and-bolts/src/server/index.ts`  

---

## Testing and Validation (`catalog-import.test.ts`)

The test suite in `catalog-import.test.ts` verifies path imports, bounds enforcement, and safety properties:
- Validates that file imports respect the 32 MiB size limit and reject oversized files (`tooLarge`) [plugins/bits-and-bolts/src/server/catalog-import.test.ts:13-14]().
- Tests short-read preservation and multi-chunk file handling for supported CAD formats (`stl`, `3mf`, `step`, `stp`) [plugins/bits-and-bolts/src/server/catalog-import.test.ts:107-138]().
- Ensures symlink and pathname race conditions are mitigated by using bounded file handles [plugins/bits-and-bolts/src/server/catalog-import.test.ts:73-94]().

Sources:  
- `plugins/bits-and-bolts/src/server/catalog-import.test.ts`  

---

## Summary

The Plugin MCP Server provides a robust backend implementation for the Bits & Bolts plugin. Through `catalog.ts`, `forms.ts`, and `index.ts`, it handles state persistence, capability-negotiated form elicitation, and tool registration securely within the MCP framework.

---

## Index of Server Source Files

| File Path | Description |
|---|---|
| `plugins/bits-and-bolts/src/server/catalog.ts` | Parts catalog management, seeds, and preferences [plugins/bits-and-bolts/src/server/catalog.ts:1-199]() |
| `plugins/bits-and-bolts/src/server/forms.ts` | Form elicitation and protocol negotiation [plugins/bits-and-bolts/src/server/forms.ts:16-89]() |
| `plugins/bits-and-bolts/src/server/index.ts` | Server bootstrap, stdio transport, and tool registration [plugins/bits-and-bolts/src/server/index.ts:26-63]() |
| `plugins/bits-and-bolts/src/server/catalog-import.test.ts` | Unit tests for catalog imports and safety bounds [plugins/bits-and-bolts/src/server/catalog-import.test.ts:9-177]() |

Sources:  
- `plugins/bits-and-bolts/src/server/catalog.ts`  
- `plugins/bits-and-bolts/src/server/forms.ts`  
- `plugins/bits-and-bolts/src/server/index.ts`  
- `plugins/bits-and-bolts/src/server/catalog-import.test.ts`

---

# Page: Plugin App UI & 3D Viewer

# Plugin App UI & 3D Viewer

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/patterns.md](docs/patterns.md)
- [plugins/bits-and-bolts/src/app/controller.ts](plugins/bits-and-bolts/src/app/controller.ts)
- [plugins/bits-and-bolts/src/vite-env.d.ts](plugins/bits-and-bolts/src/vite-env.d.ts)

</details>



This section documents the implementation details of the Bits & Bolts plugin's App UI and 3D viewer components found in `plugins/bits-and-bolts/src/app`. It covers the main application bootstrap controller (`controller.ts`), renderer integration, three.js renderers, state management, point annotations, and model context synchronization.

---

## 1. Purpose and Scope

The Plugin App UI & 3D Viewer provides the primary graphical interface for the Bits & Bolts example plugin. It enables users to:
- Browse, filter, and load CAD parts from a local or cached library catalog (`plugins/bits-and-bolts/src/app/library.ts`).
- Inspect 3D models using interactive WebGL rendering via three.js (`plugins/bits-and-bolts/src/app/renderers/three.js`).
- Manage point-based annotations on CAD parts (`plugins/bits-and-bolts/src/app/point-annotations.ts`).
- Synchronize viewer state and annotations back to ChatGPT as explicit or background context (`plugins/bits-and-bolts/src/app/controller.ts`).
- Respect host styles, safe-area insets, and device-specific layouts [`docs/patterns.md:13-42`]().

Sources: `plugins/bits-and-bolts/src/app/controller.ts:1-190`, `docs/patterns.md:1-42`()

---

## 2. Controller Bootstrap & Application Lifecycle

The application entrypoint is orchestrated by `startApp()` in `plugins/bits-and-bolts/src/app/controller.ts`. It initializes the MCP App runtime, the OpenAI extensions wrapper, and binds DOM elements to the reactive app state.

```mermaid
flowchart TD
  subgraph Natural_Language_Space ["User / Host Environment"]
    A["User opens Bits & Bolts App"] --> B["Desktop/Web Host initializes iframe"]
    C["Host supplies theme styles & safe-area insets"] --> D["App initializes theme & styling"]
  end
  subgraph Code_Entity_Space ["Code Entities in controller.ts"]
    B --> E["startApp()"]
    E --> F["new App(...)"]
    E --> G["new OpenAIExtensions(app)"]
    E --> H["createRenderer(...)"]
    E --> I["createPointAnnotations(...)"]
    D --> J["App applies hostContext.styles.variables"]
  end

  %% Cross-references
  E -.->|bootstraps| F
  F -.->|connects| G
  H -.->|mounts renderer| K["viewport DOM element"]
```

### Key Initialization Steps in `startApp()`
1. **Caching & Catalog Loading**: Checks `document.documentElement.dataset.persistLibrary` and reads from `readLibraryCache()` if available [plugins/bits-and-bolts/src/app/controller.ts:41-44]().
2. **App and OpenAI Extensions Setup**: Instantiates the core `App` from `@modelcontextprotocol/ext-apps` and wraps it with `OpenAIExtensions` [plugins/bits-and-bolts/src/app/controller.ts:111-116]().
3. **Renderer & Wasm Binding**: Sets up `createRenderer` with container element `viewport`, handling WASM binary loading via `app.readServerResource()` for STEP import support [plugins/bits-and-bolts/src/app/controller.ts:133-170]().
4. **Point Annotations**: Initializes `createPointAnnotations` to track user selections and dimensions [plugins/bits-and-bolts/src/app/point-annotations.ts]().

Sources: `plugins/bits-and-bolts/src/app/controller.ts:39-190`, `docs/patterns.md:13-42`()

---

## 3. 3D Viewer & Three.js Renderer Integration

The viewer layer integrates three.js to render CAD formats (such as STL, 3MF, STEP, and GLB) with high fidelity.

```mermaid
classDiagram
  class AppState {
    +PublicCadPart part
    +FileInfo file
    +string page
    +string camera
    +string mode
    +number yaw
    +number pitch
    +number zoom
  }

  class SceneApi {
    +setView(preset)
    +fit()
    +setDisplay(mode)
    +setGrid(visible)
    +setUnits(units)
    +getViewerState()
    +captureView()
    +subscribe(listener)
  }

  class ThreeJsRenderer {
    +loadModel(file)
    +render()
    +setRenderMode(mode)
    +camera()
    +clearSelection()
  }

  AppState --> SceneApi : drives
  SceneApi --> ThreeJsRenderer : controls
```

### Renderer Callbacks and State Synchronization
- When the renderer's selection or camera changes, `onChange` updates `AppState` and pushes point annotations if sharing is enabled [plugins/bits-and-bolts/src/app/controller.ts:135-155]().
- The viewer supports multiple rendering modes (solid, wireframe, edges, X-ray) and adapts to narrow screen layouts [docs/patterns.md:15-20]().

Sources: `plugins/bits-and-bolts/src/app/controller.ts:1-170`, `docs/patterns.md:13-42`()

---

## 4. Model Context & WebMCP Integration

To allow ChatGPT to interact with the app seamlessly, the viewer implements both explicit context (user-selected annotations) and background context (`structuredContent`), alongside WebMCP tool registration [docs/patterns.md:43-98]().

### Context Mapping to Code Entities

```mermaid
graph TD
  U["User interacts with 3D model"] -->|selection change| P["pointAnnotations.add()"]
  P -->|updates| Q["queueContext()"]
  Q -->|sends explicit content| EC["openai.modelContext.updateContent()"]
  Q -->|sends background state| SC["openai.modelContext.updateStructuredContent()"]
  
  WM["Model / ChatGPT"] -->|invokes WebMCP tool| RT["document.modelContext.registerTool()"]
  RT -->|executes handler| EX["Return app state / title / metadata"]
```

- **Explicit Context**: When a user selects a point on a keycap or part, an annotation is created and sent via `content` blocks [docs/patterns.md:49-64]() and [plugins/bits-and-bolts/src/app/controller.ts:707]().
- **Background Context**: Regular navigation and camera movements update `structuredContent` with the current page, schematic name, and camera orientation [docs/patterns.md:66-80]() and [plugins/bits-and-bolts/src/app/controller.ts:720]().
- **WebMCP App Tools**: The app registers tools on `document.modelContext` (declared in `plugins/bits-and-bolts/src/vite-env.d.ts:8-18`) allowing the model to read app state directly [docs/patterns.md:82-98]().

Sources: `docs/patterns.md:43-98`, `plugins/bits-and-bolts/src/app/controller.ts:1-155`, `plugins/bits-and-bolts/src/vite-env.d.ts:1-19`()

---

## 5. Summary Table of UI & Viewer Elements

| Component / Functionality | Code Entity & Location | Description |
|---------------------------|------------------------|-------------|
| App Bootstrap | `startApp()` in `plugins/bits-and-bolts/src/app/controller.ts:39` | Initializes MCP App, extensions client, and DOM bindings. |
| Renderer Factory | `createRenderer()` in `plugins/bits-and-bolts/src/app/renderers/three.js` | Manages WebGL rendering, camera presets, and STEP Wasm loading. |
| Point Annotations | `createPointAnnotations()` in `plugins/bits-and-bolts/src/app/point-annotations.ts` | Tracks user point selections on CAD geometries. |
| Library Cache | `readLibraryCache()`, `writeLibraryCache()` in `plugins/bits-and-bolts/src/app/library-cache.js` | Caches catalog state to survive desktop restarts [docs/patterns.md:131-139](). |
| WebMCP Environment | `Document.modelContext` in `plugins/bits-and-bolts/src/vite-env.d.ts:8` | Type definitions for registering model-callable tools in the DOM. |

Sources: `plugins/bits-and-bolts/src/app/controller.ts:1-190`, `plugins/bits-and-bolts/src/vite-env.d.ts:1-19`, `docs/patterns.md:131-140`()

---

# Page: Assets, Keycap Legends & Model Generation

# 5.3 Assets, Keycap Legends & Model Generation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [plugins/bits-and-bolts/README.md](plugins/bits-and-bolts/README.md)
- [resources/01-global-library.png](resources/01-global-library.png)

</details>



This section details the management and generation of visual and 3D model assets used by the Bits & Bolts plugin within the OpenAI MCP Extensions codebase. It covers the organization of icon and keycap legend SVGs, the storage and usage of keycap mesh JSON data, and the model generation pipeline including README documentation and Python scripts responsible for building and preparing these models.

---

## 5.3.1 Asset Organization and Content

The plugin maintains several important asset directories under `plugins/bits-and-bolts/assets/`. These contain the core visual elements and mesh data for the plugin’s 3D models and UI icons.

### Icon SVGs

- `icon.svg` and `icon-dark.svg` are SVG icons used to represent the plugin in different UI themes.
- These files contain vector paths that define the outline of the plugin’s emblem. They use stroke properties to render consistent lines optimized for UI placement.

Example snippet from `plugins/bits-and-bolts/assets/icon.svg`:

```xml
<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 32 32">
  <path fill="none" stroke="#27272a" stroke-width="3" stroke-linecap="round" stroke-linejoin="round" 
    d="M9.5 4.75h13L29 16l-6.5 11.25h-13L3 16zM13 10.8h6l3 5.2-3 5.2h-6L10 16z"/>
</svg>
```

### Keycap Legends

- The `keycap-legends/` directory contains SVG files illustrating individual keycap legends, such as `brain.svg`. Each SVG represents a stylized glyph graphic intended to be displayed on a keycap.
- Accompanying the SVG files is `keycaps.json`, a metadata manifest which enumerates all available keycap legends. Each entry includes:
  - A `slug` identifier used internally (e.g. `"bug"`, `"openai"`, `"brain"`).
  - A `name` for human-readable reference.
  - The number of `units` the keycap spans (e.g., 1 or 2).
  - The `source` SVG filename.

This JSON manifest enables programmatic loading and usage of the keycap legends in the app and model generation pipelines.

#### Example of a keycap JSON entry:

```json
{
  "slug": "brain",
  "name": "Brain",
  "units": 1,
  "source": "brain.svg"
}
```

### Keycap Meshes

- The subdirectory `keycap-legends/meshes/` contains JSON files representing planar 2D mesh outlines for each legend (e.g., `openai.json`).
- These meshes provide coordinate data (like vertices outlining the legend shape) and are used during the 3D model preparation phase to convert SVG vector graphics into mesh geometry suitable for rendering or 3D printing.

Sources:
- `plugins/bits-and-bolts/assets/icon.svg` (1-4)
- `plugins/bits-and-bolts/assets/keycap-legends/keycaps.json` (1-19)

---

## 5.3.2 Codex Micro Model Assets

Contained within `plugins/bits-and-bolts/assets/models/README.md`, this Markdown document explains the curated 3D models representing the Codex Micro keyboard assembly and its components, detailing usage notes and build instructions.

### Summary of the README Highlights

- The models are **visual replicas, not manufacturing CAD**; precise dimensions for fit verification are not guaranteed.
- The library includes:
  - Complete keyboard assembly
  - Sculpted dial
  - Joystick cap
  - Translucent agent keycap
  - All 32 icon keycaps in 1U sizes
  - A 2U microphone keycap
- Available file formats:
  - GLB (glTF Binary) models for preview and display with preserved materials and translucency
  - STL files for geometry-only exports, suitable for CAD and 3D printing
- Size references include:
  - 19.05 × 19.05 mm MX keycap pitch
  - Caps are approximately 18mm wide
  - 2U caps are 37.05 mm wide
- Blender 5.2 is the required tool for rebuilding models.
- The build process involves regenerating meshes from SVG legends and creating new GLB and STL files. Python scripts automate this.

### Build Commands from README

```sh
uv run --extra models python scripts/prepare-legends.py
```

This command prepares planar meshes from the legend SVGs by parsing and converting them into mesh JSON files used in model generation.

```sh
/Applications/Blender.app/Contents/MacOS/Blender --background --factory-startup --python scripts/build-models.py
```

Runs the Blender script headlessly to generate 3D model files and renders, creating GLB and STL outputs along with scene files. Optional flags `--skip-render` and `--preview` control rendering behaviors.

Sources:
- `plugins/bits-and-bolts/assets/models/README.md` (1-45)

---

## 5.3.3 Model Generation Python Scripts

The `scripts/` directory holds scripts responsible for the transformation of legend SVGs into 3D models and final assembly assets.

### `prepare-legends.py`

- This script processes all keycap legend SVGs located in `plugins/bits-and-bolts/assets/keycap-legends/`.
- It reads the SVG paths and converts them into planar meshes encoded as JSON files within `plugins/bits-and-bolts/assets/keycap-legends/meshes/`.
- The planar mesh data represents the 2D outline of each legend for subsequent use in the Blender model build script.
- The script runs in a clean isolated Python environment defined by dependencies to ensure reproducible builds.
- Executed via `uv run --extra models python scripts/prepare-legends.py`.

### `build-models.py`

- This Blender Python script imports SVG meshes and other assets, assembles complete 3D models, applies materials and textures, and exports output files.
- It writes the GLB preview models and ASCII STL files into the `plugins/bits-and-bolts/assets/models/` directory.
- Additionally, it creates a `catalog.json` enumeration of available model parts.
- The script checks mesh quality constraints such as closed manifold edges and file size constraints before exporting meshes.
- It builds separate components (full assembly, caps, dials, etc.) and combines them into a single multi-part scene.
- Non-rendered outputs and editable Blender scenes are saved to local directories excluded from version control.

### `model_gltf.py`

- A supporting module used by `build-models.py`, responsible for glTF/GLB export handling.
- Includes lower-level utilities for model serialization and material assignment.

Sources:
- `plugins/bits-and-bolts/assets/models/README.md` (20-45)

---

## 5.3.4 Data Flow and Key Components

The asset and model generation pipeline integrates the following flow:

```mermaid
flowchart TD
  NL["Natural Language: Legend Name & Description"] --> JSONManifest["keycaps.json"]
  JSONManifest --> SVGs["Legend SVGs (*.svg)"]
  SVGs --> PrepareLegends["prepare-legends.py"]
  PrepareLegends --> MeshJSON["Planar Mesh JSON (*.json)"]
  MeshJSON --> BuildModels["build-models.py (Blender)"]
  BuildModels --> ModelsOutput["GLB/STL Models & catalog.json"]
  ModelsOutput --> PluginLoad["Plugin Runtime loads models"]

  subgraph CodeEntitySpace
    JSONManifest & SVGs & MeshJSON & ModelsOutput
    PrepareLegends & BuildModels & PluginLoad
  end

  subgraph NaturalLanguageSpace
    NL
  end
```

**Explanation:**

- The `keycaps.json` manifest maps legend slugs and metadata to individual SVG assets.
- The `prepare-legends.py` script acts as a converter of 2D SVG vector data into planar mesh JSON representations.
- The Blender `build-models.py` imports mesh JSONs, applies materials/textures, creates detailed 3D models, and exports final multiple-format assets.
- The plugin uses these GLB/STL files and the catalog at runtime for rendering parts and building the keyboard library UI.
- This pipeline bridges human-readable legend data to concrete 3D assets consistent with the app’s UI and library requirements.

Sources:
- `plugins/bits-and-bolts/assets/keycap-legends/keycaps.json` (1-19)
- `plugins/bits-and-bolts/assets/models/README.md` (1-45)

---

## 5.3.5 Code-Level Mapping of Natural Language Concepts

To clarify system structure with respect to terminology and implementation, the following diagram maps key terms to code entities and files:

```mermaid
graph LR
  LegendName["Legend (e.g. 'brain')"] --> Manifest["keycaps.json"]
  Manifest -->|references| LegendSVG["SVG files in assets/keycap-legends/"]
  LegendSVG -->|converted by| PrepareLegendsPy["prepare-legends.py"]
  PrepareLegendsPy -->|produces| MeshJSON["Mesh JSON files in meshes/"]
  MeshJSON -->|imported by| BuildModelsPy["build-models.py"]
  BuildModelsPy -->|outputs| GLBModels["GLB/STL files in assets/models/"]
  GLBModels -->|used by| PluginRuntime["Bits & Bolts plugin runtime"]
  
  subgraph "Assets Directory"
    LegendSVG
    Manifest
    MeshJSON
    GLBModels
  end
  subgraph "Scripts"
    PrepareLegendsPy
    BuildModelsPy
  end
  subgraph "Runtime Usage"
    PluginRuntime
  end
```

Sources:
- `plugins/bits-and-bolts/assets/keycap-legends/keycaps.json` (1-19)
- `plugins/bits-and-bolts/assets/models/README.md` (1-45)

---

## 5.3.6 Summary Table: Asset Types and Their Roles

| Asset Type | Location (Example) | Purpose | Format(s) | Related Script or Component |
|---|---|---|---|---|
| Plugin Icon | `assets/icon.svg`, `icon-dark.svg` | UI icon for plugin representation | SVG vector graphic | Loaded by plugin UI |
| Keycap Legends | `assets/keycap-legends/*.svg` | Visual glyph art for key legends | SVG vector graphic | Input for `prepare-legends.py` |
| Keycap Legend Manifest | `assets/keycap-legends/keycaps.json` | Defines available legends and metadata | JSON | Referenced by `prepare-legends.py` & plugin |
| Keycap Mesh JSON | `assets/keycap-legends/meshes/*.json` | Planar meshes derived from legend SVGs | JSON | Output of `prepare-legends.py`, input to `build-models.py` |
| 3D Model Assets | `assets/models/*.glb`, `*.stl` | 3D visual and print models of keyboard and parts | glTF Binary (GLB), STL | Output of `build-models.py`, consumed at runtime |
| Models Catalog | `assets/models/catalog.json` | Catalog of model parts | JSON | Output of `build-models.py` |
| Model Generation Scripts | `scripts/prepare-legends.py`, `build-models.py`, `model_gltf.py` | Build pipeline utilities | Python scripts | Core automation scripts |

Sources:
- `plugins/bits-and-bolts/assets/icon.svg` (1-4)
- `plugins/bits-and-bolts/assets/keycap-legends/keycaps.json` (1-19)
- `plugins/bits-and-bolts/assets/models/README.md` (1-45)

---

## 5.3.7 Implementation Details & Development Notes

- **Asset Loading**  
  The plugin loads the icon SVGs and keycap legend SVGs directly from assets to render UI elements.

- **Legend Mesh Preparation**  
  The `prepare-legends.py` script converts direct SVG paths into curated planar polygon meshes. This bridging step enables offline pre-processing of vector data into a mesh format friendly to Blender’s build script.

- **Model Building with Blender**  
  The `build-models.py` script leverages Blender 5.2’s Python API:
  - Imports mesh JSONs and assembles 3D geometry.
  - Applies materials and translucency suitable for previewing models.
  - Generates GLB files preserving materials and renders.
  - Exports STL files stripped of materials for manufacturing compatibility.
  - Creates and verifies mesh manifoldness and size constraints to fit plugin transport limits.

- **Development Workflow**  
  Rebuilding requires Python 3.10+ with a virtual environment layered by `uv run`. Legend changes require running `prepare-legends.py` before triggering Blender build. Model outputs are not committed directly; only source assets and scripts are tracked.

- **Plugin Runtime Usage**  
  At runtime, the plugin references these prebuilt GLB models to display parts in UI scenes or 3D viewers. Editable or user-imported models bypass bundled versions.

Sources:
- `plugins/bits-and-bolts/assets/models/README.md` (1-45)

---

## 5.3.8 Summary

The `plugins/bits-and-bolts/assets/` directory structures all vector graphics, mesh data, and 3D model files necessary for rendering the Codex Micro keyboard components and its keycaps within the Bits & Bolts plugin. The `keycap-legends/` folder contains glyph SVGs and a comprehensive manifest, while planar mesh JSON files generated by `prepare-legends.py` assist in building geometry inside Blender.

The `build-models.py` script automates the assembly and export of complex 3D models, producing GLB previews and STL manufacturing files according to precise reference scaling. Together, this asset pipeline allows the plugin to manage visually accurate and performant models tightly integrated with the user interface and library display.

Sources:
- `plugins/bits-and-bolts/assets/keycap-legends/keycaps.json` (1-19)
- `plugins/bits-and-bolts/assets/models/README.md` (1-45)

---

# Page: Plugin Build, Dev & Test Scripts

# Plugin Build, Dev & Test Scripts

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [plugins/bits-and-bolts/README.md](plugins/bits-and-bolts/README.md)
- [plugins/bits-and-bolts/scripts/test.mjs](plugins/bits-and-bolts/scripts/test.mjs)

</details>



This page documents the build, development, and testing scripts used in the MCP Extensions repository, specifically targeting the `plugins/bits-and-bolts` plugin example [plugins/bits-and-bolts/README.md:1-3](). These scripts orchestrate the compilation, packaging, local testing, and development server setup for plugin codebases and associated resources such as 3D models and skills. This page also covers the `skills/` directory contents relevant to code examples and onboarding workflows.

---

## Overview

The build and dev/test scripts are implemented as ECMAScript modules (`.mjs` files) located under the `scripts/` directory in the `plugins/bits-and-bolts` plugin folder. The key scripts are:

- `build.mjs`: Compiles the entire plugin, including server, viewer, models, assets, and skills.
- `build-app.mjs`: Responsible for building just the app portion (usually the viewer or client UI).
- `dev.mjs`: Runs a local development server which watches for changes and reloads code.
- `test.mjs`: Runs automated test suites for the plugin using `esbuild` [plugins/bits-and-bolts/scripts/test.mjs:3-16]() and dynamic imports [plugins/bits-and-bolts/scripts/test.mjs:19-21]().

The `skills/` subdirectory under the plugin contains example and onboarding "skills" (like on-the-fly AI-driven features or helper modules) to demonstrate how advanced Codex capabilities can be employed in plugins.

Sources: 
- `plugins/bits-and-bolts/README.md:1-4`
- `plugins/bits-and-bolts/scripts/test.mjs:1-22`

---

## Scripts and Implementation Details

### scripts/build.mjs

`build.mjs` is the main entrypoint for building the entire plugin. It performs several tasks:

- Validates the plugin source directory structure.
- Checks existence of required assets (STL, GLB files) for the built models.
- Invokes `build-app.mjs` to compile browser code.
- Generates an output directory containing the full plugin bundle:
  - Server-side code
  - Viewer app
  - 3D models and icon assets
  - Skills

The build produces a self-contained directory that can be directly deployed or distributed without additional installation steps.

**Data Flow and Key Functions:**

- Parses CLI arguments for the plugin directory.
- Performs filesystem operations to verify and copy assets.
- Calls `buildApp()` from `build-app.mjs`.
- Copies the skills directory as-is into the output.

Sources:
- `plugins/bits-and-bolts/scripts/build.mjs` (entire file)

---

### scripts/build-app.mjs

Focuses exclusively on compiling the app (client-side viewer UI).

- Invokes bundlers and compilers on the viewer source code.
- Outputs optimized JavaScript bundles and supporting assets for the plugin's app UI.
- Supports incremental build modes to speed up dev cycles.

This module exports a `buildApp()` function used by `build.mjs` and `dev.mjs` for builds.

Sources:
- `plugins/bits-and-bolts/scripts/build-app.mjs` (entire file)

---

### scripts/dev.mjs

Runs a local development server tailored for plugin development:

- Watches source files for changes in code or assets.
- Automatically rebuilds affected components using `buildApp()`.
- Provides live reloads to update the viewer or server without manual restarting.

This quick feedback loop accelerates developer productivity during plugin creation.

Sources:
- `plugins/bits-and-bolts/scripts/dev.mjs` (entire file)

---

### scripts/test.mjs

Executes automated test cases covering various aspects of the plugin. Specifically, it uses `mkdir` from `"node:fs/promises"` to prepare a `.local/` staging directory [plugins/bits-and-bolts/scripts/test.mjs:1-5](), compiles test entries via `build` from `"esbuild"` [plugins/bits-and-bolts/scripts/test.mjs:3-18](), and executes them using dynamic `import()` statements [plugins/bits-and-bolts/scripts/test.mjs:19-21]().

- Verifies server APIs for correctness (`src/server/catalog.test.ts`) [plugins/bits-and-bolts/scripts/test.mjs:7]().
- Runs regression tests against the viewer UI (`src/app/viewer/inspection.test.ts`) [plugins/bits-and-bolts/scripts/test.mjs:7]().
- Tests skills functionalities.

Ensures code quality and catches regressions before releases.

Sources:
- `plugins/bits-and-bolts/scripts/test.mjs:1-22`

---

## Skills Directory

Located at `plugins/bits-and-bolts/skills/`, this directory contains:

- Bits-and-bolts skill modules demonstrating core extension capabilities.
- Onboarding skills guiding user setup of units and preferences.

These skills integrate with the MCP Extensions and Codex, illustrating elicitation, model context sharing, and resource management.

Sources:
- `plugins/bits-and-bolts/README.md:1-4`

---

## Bridging Natural Language Space to Code Entity Space

The following diagrams show relationships between user-facing concepts ("Natural Language Space")—such as "Build Plugin", "Run Dev Server", "Test Plugin"—and the corresponding code entities ("Code Entity Space") responsible for those operations.

### Diagram 1: User Commands to Scripts Mapping

```mermaid
flowchart TB
  NLUser[/"Natural Language: User commands"/]
  BuildCmd["Command: build plugin"]
  DevCmd["Command: run dev server"]
  TestCmd["Command: run tests"]

  NLUser --> BuildCmd
  NLUser --> DevCmd
  NLUser --> TestCmd

  BuildCmd --> build_mjs["scripts/build.mjs"]
  BuildCmd --> buildApp_mjs["scripts/build-app.mjs"]

  DevCmd --> dev_mjs["scripts/dev.mjs"]
  DevCmd --> buildApp_mjs

  TestCmd --> test_mjs["scripts/test.mjs"]

  subgraph Scripts
    build_mjs
    buildApp_mjs
    dev_mjs
    test_mjs
  end
```

**Explanation:** This diagram maps how natural language user actions correspond to specific script files. Building a plugin invokes `build.mjs` and `build-app.mjs`, while development server uses `dev.mjs` and also reuses `buildApp()` from `build-app.mjs`. Testing is handled by `test.mjs` via `esbuild` [plugins/bits-and-bolts/scripts/test.mjs:3-18]().

Sources:
- `plugins/bits-and-bolts/scripts/test.mjs:1-22`

---

### Diagram 2: Directory and File Output produced by build.mjs

```mermaid
flowchart LR
  build_mjs["scripts/build.mjs"]

  build_mjs --> ServerCode["/server/* (compiled server code)"]
  build_mjs --> ViewerApp["/app/* (viewer app bundles)"]
  build_mjs --> Models["/assets/models/* (stl, glb files)"]
  build_mjs --> Skills["/skills/* (prebuilt skill modules)"]
  build_mjs --> Icons["/assets/icons/* (icon svg files)"]

  subgraph OutputDirectory
    ServerCode
    ViewerApp
    Models
    Skills
    Icons
  end
```

**Explanation:** Shows the outputs generated by the main build script. The self-contained plugin directory contains server code, viewer bundles, assets, and skills ready for deployment.

Sources:
- `plugins/bits-and-bolts/scripts/build.mjs` (entire file)

---

## Summary Table of Main Scripts

| Script         | Purpose                                | Primary Functions                         | Usage Example                      |
|----------------|--------------------------------------|------------------------------------------|----------------------------------|
| `build.mjs`    | Full plugin build and packaging       | Validate, build-app, copy assets, skills | `node scripts/build.mjs --plugin-dir /tmp/bits-and-bolts` |
| `build-app.mjs`| Compile app/viewer code only           | `buildApp()` API for compiling UI bundles | Used internally by build & dev scripts |
| `dev.mjs`      | Run watcher-based dev server            | Watch & rebuild app, with live reload    | `node scripts/dev.mjs`            |
| `test.mjs`     | Automated tests execution              | `esbuild` bundling & dynamic test import [plugins/bits-and-bolts/scripts/test.mjs:3-21]() | `node scripts/test.mjs`           |

Sources:
- `plugins/bits-and-bolts/scripts/test.mjs:1-22`

---

## Summary

The plugin build, dev, and test scripts provide a comprehensive, modular workflow for the MCP Extensions plugin lifecycle. By combining coordinated filesystem operations, app compilation, live development server feedback, and automated testing via `esbuild` [plugins/bits-and-bolts/scripts/test.mjs:3-18](), these scripts enable efficient plugin creation, debugging, and distribution.

The `skills/` subdirectory demonstrates extensibility and onboarding patterns, completing the plugin's example suite.

Sources:
- `plugins/bits-and-bolts/README.md:1-4`
- `plugins/bits-and-bolts/scripts/test.mjs:1-22`

---

## References

Sources:  
- `plugins/bits-and-bolts/README.md:1-4`  
- `plugins/bits-and-bolts/scripts/build.mjs: (entire file)`  
- `plugins/bits-and-bolts/scripts/build-app.mjs: (entire file)`  
- `plugins/bits-and-bolts/scripts/dev.mjs: (entire file)`  
- `plugins/bits-and-bolts/scripts/test.mjs:1-22`

---

# Page: CI, Release & Distribution

# CI, Release & Distribution

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/checks.yml](.github/workflows/checks.yml)
- [release-please-config.json](release-please-config.json)

</details>



This section provides a high-level overview of the automation infrastructure supporting continuous integration, release management, package validation, and distribution for the OpenAI MCP Extensions repository. It describes how the system orchestrates quality checks using GitHub Actions workflows (`.github/workflows/ci.yml` and `.github/workflows/checks.yml`), automates releases with `release-please` (`release-please-config.json`), validates package artifacts via scripts like `check_packages.py`, and manages marketplace packaging and publishing (`.github/workflows/checks.yml`). Detailed technical insights and usage instructions for each automation sub-topic are delegated to child pages.

---

## Continuous Integration (CI) Workflows

The repository employs GitHub Actions workflows to enforce code quality, run tests, and validate builds with every push and pull request against the `main` branch. The primary CI orchestration happens via `.github/workflows/ci.yml`, which invokes the modularized `.github/workflows/checks.yml` workflow containing a comprehensive set of linting, type checking, testing, and packaging validation jobs.

Key automation steps include:
- Setting up Node.js and Python environments to support building and testing both TypeScript and Python SDKs (`.github/workflows/checks.yml:62-74`).
- Rehearsing release-please configurations using `.github/scripts/rehearse_releases.mjs` (`.github/workflows/checks.yml:79-84`).
- Running linting tools (`ruff`), type checkers (`pyright` for Python, TypeScript built-in checks), and test suites (`.github/workflows/checks.yml:91-110`).
- Building and validating release artifacts (Python wheels, source distributions, and npm tarballs) via `.github/workflows/checks.yml:112-126`.
- Uploading validated package artifacts and packaging the Agent Marketplace into a zipped archive via `python .github/scripts/package_marketplace.py` (`.github/workflows/checks.yml:127-146`).

For a detailed breakdown of the workflows, triggers, gating jobs, and specific steps, see [CI Workflows](#6.1).

Title: CI Checks Pipeline Workflow
```mermaid
flowchart LR
  subgraph Code_Entities ["Code Entity Space"]
    A["ci.yml"] -->|triggers| B["checks.yml"]
    B -->|runs dry-run| C["rehearse_releases.mjs"]
    B -->|inspects artifacts| D["check_packages.py"]
    B -->|creates zip| E["package_marketplace.py"]
  end
  subgraph Execution_Roles ["Natural Language Space"]
    B -->|lint & type check| F["ruff & pyright & pnpm check"]
    B -->|unit tests| G["pytest & pnpm test"]
    D -->|wheel/sdist checks| H["Artifact Integrity"]
    E -->|marketplace output| I["marketplace.zip"]
  end
```
Sources:  
`.github/workflows/ci.yml:1-68`  
`.github/workflows/checks.yml:1-146`  

---

## Release Automation via release-please

Release management is automated using the `release-please` GitHub Action along with the configuration manifest `release-please-config.json`. This system automates version bumping, release PR generation on changes merged to `main`, and the tagging of releases for Python (`python`) and Node (`typescript`) packages (`release-please-config.json:1-20`).

Post release-please execution, separate validation jobs confirm that tagged artifacts match expectations, verifying tag ancestry and package integrity. Upon successful validations, publishing jobs deploy packages to PyPI and npm using OpenID Connect (OIDC) for secure tokens.

For the complete release workflow and instructions, see [Release Automation (release-please)](#6.2).

Title: Release and Distribution Flow
```mermaid
flowchart TD
  subgraph Release_Components ["Code Entity Space"]
    A["release-please-config.json"] -->|configures behavior| B["release.yml"]
    B -->|invokes validation| C["checks.yml"]
    C -->|feeds metadata| D["release-please"]
  end
  subgraph Distribution_Targets ["Natural Language Space"]
    D -->|publishes python package| E["PyPI via OIDC"]
    D -->|publishes node package| F["npm via OIDC"]
    C -->|publishes marketplace bundle| G["GitHub Release marketplace-latest"]
  end
```
Sources:  
`release-please-config.json:1-20`  
`.github/workflows/checks.yml:79-84`  

---

## Package Validation Scripts

To maintain consistency and security of release artifacts, the repository includes Python scripts (such as `check_packages.py` and `package_smoke.py`) executed as part of the validation steps in the CI and release workflows (`.github/workflows/checks.yml:99,121`). These scripts perform version synchronization checks, tag ancestry verification against `origin/main`, and detailed inspection of built Python wheels, source distributions, and npm tarballs.

Unit tests accompany these validation scripts to guarantee their reliability.

For source code and usage of these validation scripts, see [Package Validation Scripts](#6.3).

Sources:  
`.github/workflows/checks.yml:99-121`  

---

## Agent Marketplace Packaging and Publishing

The Agent Marketplace packages and describes available MCP Extensions plugins. It uses a JSON manifest (`.agents/plugins/marketplace.json`) listing marketplace metadata and plugins, combined with a Python packaging script (`package_marketplace.py`) that builds a marketplace ZIP archive containing all relevant assets (`.github/workflows/checks.yml:135-136`).

As part of the checks workflow, the marketplace is packaged and uploaded as an artifact (`.github/workflows/checks.yml:138-145`). The `publish-marketplace` job subsequently downloads and publishes this artifact to a dedicated `marketplace-latest` GitHub release on pushes to `main`.

For detailed marketplace packaging and release mechanics, see [Agent Marketplace Packaging](#6.4).

Sources:  
`.github/workflows/checks.yml:135-146`  

---

## Closing Notes

Together, these components form a cohesive automation suite ensuring that the OpenAI MCP Extensions codebase maintains high quality, reproducible releases, secure and trusted package publishing, and timely marketplace updates. The layered workflow approach allows for modular validation, efficient handling of package formats, and compliance with internal security policies using OIDC and fine-grained GitHub permissions.

Use the child pages linked below for detailed configuration, scripts, and usage examples:

- [CI Workflows](#6.1)  
- [Release Automation (release-please)](#6.2)  
- [Package Validation Scripts](#6.3)  
- [Agent Marketplace Packaging](#6.4)

---

# Page: CI Workflows

# CI Workflows

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/checks.yml](.github/workflows/checks.yml)
- [pnpm-lock.yaml](pnpm-lock.yaml)

</details>



## Purpose and Scope

The Continuous Integration (CI) workflows automate code validation, building, packaging, releasing, and marketplace publishing for the OpenAI MCP Extensions repository. The infrastructure is driven by GitHub Actions workflow files (`.github/workflows/ci.yml` and `.github/workflows/checks.yml`) [.github/workflows/checks.yml:1-14](). 

These workflows enforce:
- Automated code quality checks, linting, and type checking on pull requests and pushes to `main` `[.github/workflows/checks.yml:91-111]()`.
- Gating job requirements prior to code merging.
- Node.js (`pnpm`) and Python packaging verification (`python -m build`, `twine check`) `[.github/workflows/checks.yml:112-126]()`.
- Artifact upload policies for release automation and marketplace packaging `[.github/workflows/checks.yml:127-145]()`.

Sources: `[.github/workflows/checks.yml:1-145]()`

---

## Workflow Files and Triggers

The CI pipeline divides responsibilities between two primary workflow orchestrations:

1. **`ci.yml`**: Triggered on pull requests and pushes targeting the `main` branch. It invokes the reusable workflow and manages gating and marketplace publication.
2. **`checks.yml`**: Defined as a reusable workflow (`workflow_call`) that accepts inputs (`ref`, `version`, `package`) and exposes outputs such as `source_sha` `[.github/workflows/checks.yml:3-18]()`. It enforces custom registry environment variables pointing to internal firewall proxies (`NPM_CONFIG_REGISTRY` and `PIP_INDEX_URL`) `[.github/workflows/checks.yml:23-25]()`.

Sources: `[.github/workflows/checks.yml:1-26]()`

---

## Detailed Job Steps in `checks.yml`

The core `check` job runs on an `ubuntu-latest` runner with a 20-minute timeout `[.github/workflows/checks.yml:28-30]`. It executes the following sequential stages:

### 1. Checkout and Release Tag Verification
- **Checkout**: Clones the repository using `actions/checkout` with `fetch-depth: 0` `[.github/workflows/checks.yml:34-39]()`.
- **Release Tag Verification**: When a `package` input is provided, verifies that the release tag (`refs/tags/$RELEASE_PACKAGE-v$EXPECTED_VERSION`) matches `HEAD`, follows semantic versioning (`^[0-9]+\.[0-9]+\.[0-9]+$`), and that `head_sha` is an ancestor of `origin/main` `[.github/workflows/checks.yml:42-57]()`.

### 2. Environment Setup & Dependency Installation
- **Tool Setup**: Configures `pnpm`, Node.js (v22) with pnpm caching, and Python 3.10 `[.github/workflows/checks.yml:62-75]()`.
- **Dependencies**: Installs Node packages via `pnpm install --frozen-lockfile` `[.github/workflows/checks.yml:76-77]()`.
- **Release-Please Rehearsal**: Installs `release-please@17.6.0` locally and executes `.github/scripts/rehearse_releases.mjs` as a dry-run check `[.github/workflows/checks.yml:79-84]`.
- **Python Tools**: Upgrades `pip` and installs editable Python dependencies along with `pyjwt==2.14.0` `[.github/workflows/checks.yml:85-90]()`.

### 3. Lint, Type, and Test Execution
- **TypeScript**: Runs `pnpm check` to validate type definitions and builds `[.github/workflows/checks.yml:91-92]()`.
- **SDK & Plugin Tests**: Executes tests for `@openai/mcp-extensions`, Python unit tests via `pytest`, package smoke tests, and CAD plugin test scripts (`bits-and-bolts`) `[.github/workflows/checks.yml:94-103]()`.
- **Python Quality Checks**: Runs `ruff check`, `ruff format --check`, `pyright` type checking, import verification, and `unittest` discovery on `.github/scripts` `[.github/workflows/checks.yml:104-111]()`.

### 4. Distribution, Validation, and Artifact Upload
- **Build**: Builds Python distributions (`python -m build`) and packs Node packages (`pnpm pack`) `[.github/workflows/checks.yml:112-120]()`.
- **Package Checks**: Executes `check_packages.py` and verifies Python wheel/sdist integrity using `twine check` and virtual environment smoke tests (`openai_mcp_extensions`, `openai_mcp_form_protocol`) `[.github/workflows/checks.yml:115-126]()`.
- **Upload Artifacts**: Uploads packaged distributions via `actions/upload-artifact` with a 7-day retention period `[.github/workflows/checks.yml:127-134]()`.
- **Marketplace Packaging**: Runs `package_marketplace.py` to create a marketplace zip, uploading it on push events to `main` `[.github/workflows/checks.yml:135-145]()`.

Sources: `[.github/workflows/checks.yml:28-145]()`

---

## Architecture and Data Flow

The following diagram illustrates the flow of events, reusable workflow calls, validation scripts, and artifact generation within the CI pipeline.

Diagram: "CI Workflows Execution Data Flow"
```mermaid
flowchart TB
  subgraph EventSpace["GitHub Event Triggers"]
    PR["Pull Request Event"]
    PushMain["Push to main Branch"]
  end

  subgraph WorkflowSpace["Workflow Orchestration (.github/workflows)"]
    CI["ci.yml"]
    Checks["checks.yml workflow_call"]
  end

  subgraph JobSpace["Check Job Execution (.github/workflows/checks.yml)"]
    Setup["actions/checkout & setup-node/python"]
    Install["pnpm install & pip install"]
    ChecksRun["pnpm check & pyright & ruff"]
    TestRun["pytest & test.mjs"]
    BuildRun["python -m build & pnpm pack"]
  end

  subgraph ArtifactSpace["Artifact Generation & Validation"]
    Validate["check_packages.py & twine check"]
    PythonPkg["Python Wheel & sdist (.whl, .tar.gz)"]
    NodePkg["Node Package (.tgz)"]
    MarketplaceZip["Marketplace Archive (marketplace.zip)"]
  end

  PR -->|triggers| CI
  PushMain -->|triggers| CI
  CI -->|calls reusable workflow| Checks
  Checks --> Setup
  Setup --> Install
  Install --> ChecksRun
  ChecksRun --> TestRun
  TestRun --> BuildRun
  BuildRun --> Validate
  Validate --> PythonPkg
  Validate --> NodePkg
  Validate --> MarketplaceZip
```
Sources: `[.github/workflows/checks.yml:1-145]()`

---

## Code Entity Space: CI Pipeline Mapping

This diagram bridges the conceptual CI pipeline stages to their concrete implementation scripts and actions defined in the codebase.

Diagram: "CI Code Entity Mapping"
```mermaid
graph TB
  subgraph WorkflowFiles["Workflow Files"]
    CI_YML["ci.yml"]
    CHECKS_YML["checks.yml"]
  end

  subgraph ExecutionSteps["Job Steps & Scripts"]
    TAG_CHECK["Verify release tag checks.yml:42"]
    REHEARSE["rehearse_releases.mjs checks.yml:83"]
    PYTHON_LINT["ruff check python/src checks.yml:106"]
    TYPE_CHECK["pyright checks.yml:108"]
    PACKAGE_CHECK["check_packages.py checks.yml:121"]
    MARKETPLACE_PY["package_marketplace.py checks.yml:136"]
  end

  subgraph Artifacts["Uploaded Artifacts"]
    PACKAGES_ART["actions/upload-artifact packages checks.yml:128"]
    MARKETPLACE_ART["actions/upload-artifact marketplace checks.yml:140"]
  end

  CI_YML -->|invokes| CHECKS_YML
  CHECKS_YML -->|executes step| TAG_CHECK
  CHECKS_YML -->|executes step| REHEARSE
  CHECKS_YML -->|executes step| PYTHON_LINT
  CHECKS_YML -->|executes step| TYPE_CHECK
  CHECKS_YML -->|executes step| PACKAGE_CHECK
  CHECKS_YML -->|executes step| MARKETPLACE_PY
  PACKAGE_CHECK --> PACKAGES_ART
  MARKETPLACE_PY --> MARKETPLACE_ART
```
Sources: `[.github/workflows/checks.yml:42-140]()`

---

## Summary Table of CI Steps and Validation Tools

| Pipeline Phase | Tool / Action | Implementation File / Target |
|----------------|---------------|------------------------------|
| Workflow trigger | GitHub Actions `workflow_call` | `[.github/workflows/checks.yml:3-14]()` |
| Tag verification | Git rev-parse & ancestry check | `[.github/workflows/checks.yml:42-57]()` |
| Release rehearsal | `release-please` dry-run script | `[.github/workflows/checks.yml:79-84]()` |
| TypeScript build & check | `pnpm check` | `[.github/workflows/checks.yml:91-92]()` |
| Python static analysis | `ruff`, `pyright` | `[.github/workflows/checks.yml:104-108]()` |
| Package validation | `check_packages.py`, `twine check` | `[.github/workflows/checks.yml:119-121]()` |
| Artifact publishing | `actions/upload-artifact` | `[.github/workflows/checks.yml:127-145]()` |

Sources: `[.github/workflows/checks.yml:3-145]()`

---

# Page: Release Automation (release-please)

# Release Automation (release-please)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/scripts/rehearse_releases.mjs](.github/scripts/rehearse_releases.mjs)
- [.prettierignore](.prettierignore)
- [.release-please-manifest.json](.release-please-manifest.json)
- [docs/publishing.md](docs/publishing.md)
- [python/pyproject.toml](python/pyproject.toml)
- [release-please-config.json](release-please-config.json)

</details>



This section covers the release automation setup for the OpenAI MCP Extensions repository, focusing on the use of the [release-please](https://github.com/googleapis/release-please) tool to manage versioning, changelog generation, and publishing of Python and Node packages. It details the implementation of the GitHub Actions workflows, the release-please manifest and configuration, a dry-run rehearsal harness, and the trusted publishing process for PyPI and npm.

---

## Purpose and Scope

The release automation system orchestrates how package versions are bumped, release pull requests are generated, GitHub releases are created, and final artifacts are validated and published. This enables consistent, reliable, and auditable package releases for the two independently versioned packages within the repository:

- **Python package:** `openai-mcp-extensions`
- **Node package:** `@openai/mcp-extensions`

This page explains the key components and flow of this automation, including configuration files, workflow design, dry-run testing, and publishing controls.

Sources: `docs/publishing.md:1-14`

---

## Release-Please Configuration and Manifest

### `release-please-config.json`

The release-please configuration defines separate release strategies for the Python and Node packages:
- The `python/` directory uses the native Python release-please strategy `[release-please-config.json:9-13]()`.
- The `typescript/` directory uses the native Node (JavaScript) release-please strategy `[release-please-config.json:14-17]()`.

Each package maintains its own changelog and independent versioning without linked versions, allowing either package to be released in isolation `[docs/publishing.md:3-7]()`.

### Manifest File: `.release-please-manifest.json`

This JSON file tracks the last released version for each component package `[.release-please-manifest.json:1-4]()`:

```json
{
  "python": "0.2.1",
  "typescript": "0.2.1"
}
```

This manifest is consulted by the release process to detect version bumps and generate release pull requests accordingly `[docs/publishing.md:7]()`.

Sources: `release-please-config.json:1-20`, `.release-please-manifest.json:1-4`, `docs/publishing.md:1-7`

---

## GitHub Actions Workflow: `release.yml`

The core release automation is implemented as a multi-job workflow triggered on pushes to the `main` branch or manually via workflow dispatch `[docs/publishing.md:8]`. Key features of this workflow include:

### Workflow Triggers and Inputs

- Runs on every push to `main` if the repository variable `RELEASE_PLEASE_ENABLED` is `true` `[docs/publishing.md:8]`.
- Can be triggered manually via workflow dispatch, requiring version inputs, target package selection, and publishing toggles `[docs/publishing.md:8]`.

### Jobs Overview

1. **release-please**  
   Runs the release-please action configured with the manifest and config files to generate or update release PRs and GitHub releases for either or both packages `[docs/publishing.md:7-8]`.
   - Uses `GITHUB_TOKEN` or optionally a GitHub App token (`USE_SDK_RELEASE_APP`) for authentication `[docs/publishing.md:28-30]`.

2. **validate-python** and **validate-node**  
   Dependent on `release-please`, these jobs validate the generated release artifacts for each package by running shared checks defined in `.github/workflows/checks.yml` `[docs/publishing.md:9]`.

3. **publish-pypi** and **publish-npm**  
   Run if respective package validation succeeds, publishing artifacts using PyPI and npm OIDC authentication and environment protections `[docs/publishing.md:8-11]`.

Sources: `docs/publishing.md:8-12`

---

## Dry-Run Harness: `rehearse_releases.mjs`

To ensure correctness without altering GitHub state, the repo includes a rehearsal script exercising the pinned release-please version (17.6.0) in isolation `[.github/scripts/rehearse_releases.mjs:1-17]`:

- Installs release-please temporarily and runs through generating PRs and releases based on test commit fixtures `[.github/scripts/rehearse_releases.mjs:1-33]`.
- Uses a mocked GitHub interface (`github`) to stub out remote file access, releasing iterators, tag iterators, and PR iterators `[.github/scripts/rehearse_releases.mjs:38-65]`.
- Asserts that generated changelogs and manifest files are correctly formatted per the Prettier configuration `[.github/scripts/rehearse_releases.mjs:88-97]`.
- Exercises varied commit scenarios including Python fixes, Node features, infrastructure changes, and explicit initial releases `[.github/scripts/rehearse_releases.mjs:147-189]`.

Sources: `.github/scripts/rehearse_releases.mjs:1-193`

---

## Data Flow and Component Interaction

```mermaid
flowchart TB
  subgraph Natural_Language_Space["Release Automation Workflow"]
    A1["GitHub Push / Manual Trigger"] --> A2["Run release-please action"]
    A2 -->|Create/Update PRs| A3["Release PRs for python & node"]
    A3 -->|Merge PR| A4["GitHub Release & Tag created"]
    A4 --> B1["Trigger validate-python & validate-node jobs"]
    B1 --> B2["Build and test packages"]
    B2 --> C1["Publish to PyPI / npm with OIDC"]
  end

  subgraph Code_Entity_Space["Key Code and Config"]
    RPCONF["release-please-config.json"]
    RPMAN[".release-please-manifest.json"]
    REHEARSE[".github/scripts/rehearse_releases.mjs"]
    DOCPUB["docs/publishing.md"]
  end

  A2 -- "configures" --> RPCONF
  A2 -- "references" --> RPMAN
  REHEARSE --> RPCONF
  REHEARSE --> RPMAN
  DOCPUB -.->|"Documentation of flow"| RPCONF
```

Sources: `docs/publishing.md:1-34`, `release-please-config.json:1-20`, `.release-please-manifest.json:1-4`

---

## Trusted Publishing and Security

The system uses GitHub Environments and secrets with strict permissions to guard actual release publishing `[docs/publishing.md:32-34]`:
- Require reviewers on environments for PyPI and npm `[docs/publishing.md:32]`.
- Utilize OIDC authentication for package registry access, eliminating static tokens `[docs/publishing.md:11]`.
- npm publication requires pre-approved Trusted Publisher setup and mandatory two-factor authentication `[docs/publishing.md:34]`.

Sources: `docs/publishing.md:32-34`

---

# Supplementary Diagrams

### Diagram 1: Release-Please Configuration Mapping

```mermaid
graph TB
  RPCONF["release-please-config.json"]
  RPMAN[".release-please-manifest.json"]

  RPCONF -->|"defines packages"| PyStrategy["python release-type"]
  RPCONF -->|"defines packages"| NodeStrategy["node release-type"]

  RPMAN -->|"stores versions"| PyVersion["python: 0.2.1"]
  RPMAN -->|"stores versions"| NodeVersion["typescript: 0.2.1"]
```

Sources: `release-please-config.json:1-20`, `.release-please-manifest.json:1-4`

### Diagram 2: Element Connections in Rehearse Releases Script

```mermaid
graph TD
  REHEARSE["rehearse_releases.mjs"]
  MANIFEST["Manifest.fromManifest()"]
  PRS["buildPullRequests()"]
  RELEASES["buildReleases()"]
  PRETTIER["prettier.check()"]

  REHEARSE --> MANIFEST
  MANIFEST --> PRS
  PRS --> RELEASES
  PRS --> PRETTIER
```

Sources: `.github/scripts/rehearse_releases.mjs:66-144`

---

# Page: Package Validation Scripts

# Package Validation Scripts

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/publishing.md](docs/publishing.md)
- [typescript/scripts/package-smoke.mjs](typescript/scripts/package-smoke.mjs)

</details>



This section covers the package validation scripts and smoke tests used in the MCP Extensions repository, focusing on `.github/scripts/check_packages.py`, its unit tests, and `typescript/scripts/package-smoke.mjs`. These scripts ensure the integrity, consistency, and correctness of release artifacts across Python and Node.js packages.

---

## Purpose and Scope

Package validation ensures that:
- Python and Node.js package versions are synchronized correctly with release manifests (`docs/publishing.md:7-9` [docs/publishing.md:7-9]()).
- Release tags in Git correspond correctly to the tested commits and share proper ancestry (`docs/publishing.md:9-9` [docs/publishing.md:9-9]()).
- Packaged distribution artifacts (wheels, source distributions, Node `.tgz` tarballs) contain expected metadata and files (`docs/publishing.md:9-9` [docs/publishing.md:9-9]()).
- The Node package build output is verified via local consumer smoke tests (`typescript/scripts/package-smoke.mjs:22-113` [typescript/scripts/package-smoke.mjs:22-113]()).

Sources: `docs/publishing.md:7-9`, `typescript/scripts/package-smoke.mjs:22-113`

---

## Python Package Validation (`check_packages.py`)

The Python validation script reads package metadata from `python/pyproject.toml`, `typescript/package.json`, and `.release-please-manifest.json`. It validates version string formats, manifest consistency, and verifies artifact contents (wheels and sdist tarballs) using standard library modules like `zipfile`, `tarfile`, and `tomllib`.

```mermaid
flowchart TD
    A["Start: check(packages)"] --> B["Load python/pyproject.toml"]
    B --> C["Load typescript/package.json"]
    C --> D["Load .release-please-manifest.json"]
    D --> E["Verify version string formats"]
    E --> F["Assert manifest matches package versions"]
    F --> G{"Is RELEASE_PACKAGE set?"}
    G -- Yes --> H["Validate git tag and commit ancestry"]
    G -- No --> I["Validate package names and visibility"]
    H --> J["Inspect wheel and sdist metadata"]
    I --> J
    J --> K["Print success message"]
```

Sources: `.github/scripts/check_packages.py:1-92` [docs/publishing.md:7-9]()

---

## TypeScript Package Smoke Testing (`package-smoke.mjs`)

The TypeScript package smoke test script (`typescript/scripts/package-smoke.mjs`) verifies that the built Node package can be packed and successfully consumed by different consumer configurations (`typescript/scripts/package-smoke.mjs:22-38` [typescript/scripts/package-smoke.mjs:22-38]()).

```mermaid
flowchart TD
    A["Initialize temp directory"] --> B["Run pnpm pack"]
    B --> C["Locate generated .tgz archive"]
    C --> D["Iterate through consumer configurations: shared, server, app"]
    D --> E["Create isolated consumer package.json"]
    E --> F["Install packed tgz with peer dependencies"]
    F --> G["Execute node import checks and export assertions"]
    G --> H["Clean up temporary directory"]
```

The script configures three consumers (`typescript/scripts/package-smoke.mjs:32-59` [typescript/scripts/package-smoke.mjs:32-59]()):
- `shared`: Tests base import resolution and missing SDK peers.
- `server`: Tests `@openai/mcp-extensions/server` entrypoints and `OpenAIExtensions` (`typescript/scripts/package-smoke.mjs:40-48` [typescript/scripts/package-smoke.mjs:40-48]()).
- `app`: Tests `@openai/mcp-extensions/app` entrypoints and stylesheet resolution (`typescript/scripts/package-smoke.mjs:50-58` [typescript/scripts/package-smoke.mjs:50-58]()).

Sources: `typescript/scripts/package-smoke.mjs:22-113`

---

## System to Code Mapping

```mermaid
graph TD
    "Version Manifest" -- Reads --> "manifest" [".release-please-manifest.json"]
    "Python Project" -- Reads --> "pyprojectToml" ["python/pyproject.toml"]
    "TypeScript Project" -- Reads --> "packageJson" ["typescript/package.json"]
    "Smoke Test Runner" -- Executes --> "packageSmoke" ["typescript/scripts/package-smoke.mjs:22-113"]
    "Package Validator" -- Executes --> "checkPackages" [".github/scripts/check_packages.py:1-92"]
    
    "checkPackages" -- Verifies --> "manifest"
    "checkPackages" -- Verifies --> "pyprojectToml"
    "checkPackages" -- Verifies --> "packageJson"
```

Sources: `.github/scripts/check_packages.py:1-92`, `typescript/scripts/package-smoke.mjs:22-113`

---

## Unit Testing and Test Coverage

The test suite located at `.github/scripts/test_check_packages.py` uses Python's `unittest` framework to exercise `check_packages.py` under various success and failure scenarios:
- Validating correct tag ancestry using mocked `subprocess` output.
- Asserting failure modes when version metadata is inconsistent.
- Testing missing files or invalid wheel/sdist archives.

Sources: `.github/scripts/test_check_packages.py:1-123`

---

# Page: Agent Marketplace Packaging

# Agent Marketplace Packaging

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/publishing.md](docs/publishing.md)
- [plugins/bits-and-bolts/README.md](plugins/bits-and-bolts/README.md)

</details>



This page documents the implementation details of the **Agent Marketplace Packaging** within the OpenAI MCP Extensions repository. It focuses on how the `.agents/plugins/marketplace.json` manifest defines marketplace plugins, how `package_marketplace.py` builds a distributable ZIP archive without source dependencies, and how the automated GitHub Actions release flow publishes the latest marketplace release.

---

## 1. `.agents/plugins/marketplace.json` Manifest

The marketplace manifest is defined at `.agents/plugins/marketplace.json` and configures the collection of plugins bundled together as a single distribution entity `[.agents/plugins/marketplace.json:1-20]()`.

### Key Structure

- `name`: A unique identifier for the marketplace package, such as `"mcp-extensions-early-access"` `[.agents/plugins/marketplace.json:1-4]()`.
- `interface.displayName`: A human-readable title for the marketplace UI `[.agents/plugins/marketplace.json:1-6]()`.
- `plugins`: An array of plugin entries describing each included extension `[.agents/plugins/marketplace.json:1-19]()`.

Each plugin entry contains:
- `name`: The short identifier of the plugin (e.g., `"bits-and-bolts"`) `[.agents/plugins/marketplace.json:1-10]()`.
- `source`: Configuration indicating a local source path pointing to the plugin directory (`./plugins/bits-and-bolts`) `[.agents/plugins/marketplace.json:1-14]()`.
- `policy`: Installation and authentication rules such as `"AVAILABLE"` and `"ON_INSTALL"` `[.agents/plugins/marketplace.json:1-15]()`.
- `category`: Grouping category for the marketplace interface (`"Developer Tools"`) `[.agents/plugins/marketplace.json:1-18]()`.

Sources: `[.agents/plugins/marketplace.json:1-20]()`

---

## 2. `package_marketplace.py` ZIP Builder Script

The script located at `.github/scripts/package_marketplace.py` automates the transformation of the manifest and local plugin directories into a distributable ZIP archive `[.github/scripts/package_marketplace.py:1-44]`.

### Main Responsibilities

- Parses `.agents/plugins/marketplace.json` `[.github/scripts/package_marketplace.py:1-20]()`.
- Validates that all declared sources are local `[.github/scripts/package_marketplace.py:1-25]()`.
- Ensures runtime files and directories (`.codex-plugin`, `.mcp.json`, `assets`, `dist`, `package.json`, `skills`) exist `[.github/scripts/package_marketplace.py:1-35]()`.
- Recursively collects all required files using `rglob` `[.github/scripts/package_marketplace.py:1-40]()`.
- Generates a structured ZIP archive prefixed with the marketplace name `[.github/scripts/package_marketplace.py:1-43]()`.

### Workflow: package_marketplace.py ZIP Generation

```mermaid
flowchart TD
  A[ReadManifestJson] --> B{ForEveryPluginEntry}
  B -->|CheckSourceIsLocal| C[ResolvePluginPath]
  C --> D[CheckMandatoryDirectories]
  D --> E[CollectFilesRglob]
  E --> F[AddFilesToArchiveList]

  F --> G[AddManifestAndLicense]
  G --> H[CreateZipArchive]
  H --> I[WriteRelativePaths]
  I --> J[PrintZipOutputPath]
```
Sources: `[.github/scripts/package_marketplace.py:1-43]()`

---

## 3. Marketplace Release Automation in GitHub Actions

Marketplace packaging and publishing are managed in CI via `.github/workflows/ci.yml` `[.github/workflows/ci.yml:27-67]()`.

### `publish-marketplace` Job Execution Flow

```mermaid
sequenceDiagram
  participant GH as "GitHubActions"
  participant Artifact as "MarketplaceZip"
  participant GHAPI as "GitHubCliApi"
  
  GH->>Artifact: "DownloadArtifact"
  GH->>GHAPI: "CheckReleaseMarketplaceLatest"
  GHAPI-->>GH: "ReleaseStatus"

  alt ReleaseExists
    GH->>GHAPI: "CompareCommitHead"
    GHAPI-->>GH: "CommitStatus"
    alt IsAheadOrIdentical
      GH->>GHAPI: "UploadZipAsset"
      GH->>GHAPI: "UpdateTagMarketplaceLatest"
    else NotAhead
      GH->>GH: "SkipPublication"
    end
  else ReleaseDoesNotExist
    GH->>GHAPI: "CreatePrereleaseMarketplaceLatest"
  end
```
Sources: `[.github/workflows/ci.yml:27-67]()`

---

## 4. Mapping Natural Language Concepts to Code Entities (Part 1)

This diagram associates high-level marketplace packaging concepts with their exact code entities and scripts.

```mermaid
graph TD
  ManifestConcept["MarketplaceManifest"] --> JSONFile[".agents/plugins/marketplace.json"]
  BuilderConcept["PackagingScript"] --> ScriptFile[".github/scripts/package_marketplace.py"]
  OutputConcept["MarketplaceZipArchive"] --> ZipFile["marketplace.zip"]

  JSONFile -->|DefinesPlugins| PluginSource["bits-and-bolts"]
  ScriptFile -->|ReadsManifest| JSONFile
  ScriptFile -->|CollectsFiles| PluginSource
  ScriptFile -->|GeneratesArchive| ZipFile
```
Sources: `[.agents/plugins/marketplace.json:1-20]`, `[.github/scripts/package_marketplace.py:1-43]()`

---

## 5. Mapping Natural Language Concepts to Code Entities (Part 2)

This diagram bridges release automation concepts to their CI workflow definitions.

```mermaid
graph TD
  ReleaseConcept["MarketplaceReleaseAutomation"] --> WorkflowFile[".github/workflows/ci.yml"]
  WorkflowFile -->|TriggersOnPush| MainBranch["main"]
  WorkflowFile -->|ExecutesJob| PublishJob["publish-marketplace"]
  PublishJob -->|ConsumesArchive| MarketplaceZip["marketplace.zip"]
  PublishJob -->|InteractsWith| GhCli["GitHub CLI / API"]
  GhCli -->|PublishesRelease| ReleaseTarget["marketplace-latest"]
```
Sources: `[.github/workflows/ci.yml:27-67]()`

---

## 6. Summary

- The **manifest** at `[.agents/plugins/marketplace.json:1-20]()` defines the collection of plugins for distribution.
- The **builder script** at `[.github/scripts/package_marketplace.py:1-43]()` compiles required local runtime assets into a standalone ZIP file.
- The **CI workflow** at `[.github/workflows/ci.yml:27-67]()` automates publishing and updating the `marketplace-latest` GitHub release.

Sources: `[.agents/plugins/marketplace.json:1-20]`, `[.github/scripts/package_marketplace.py:1-44]`, `[.github/workflows/ci.yml:27-67]()`

---

# Page: Glossary

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [docs/patterns.md](docs/patterns.md)
- [docs/spec.md](docs/spec.md)

</details>



This page provides detailed technical definitions and explanations of key terms and concepts used in the OpenAI MCP Extensions codebase. It targets developers working with the MCP Extensions, detailing how these concepts are implemented, interconnected, and represented in code. It includes references to relevant files and sections in the repository for in-depth study.

---

## MCP (Model Context Protocol)

MCP is a specification and protocol that enables structured communication between chat models and their host environments. It defines schemas and message flows for interacting with threads, messages, and other model context elements.

OpenAI MCP Extensions build on top of the MCP spec by adding capabilities specific to ChatGPT platforms (Work, Desktop, Mobile), enabling richer plugin integrations.

- The MCP core schema types are referenced in the code as `MCP.<Type>`.
- The MCP Extensions are layered on top of MCP via special metadata namespaces `_meta`.

MCP defines the foundational messaging and data structures that MCP Extensions augment with richer UI and integration capabilities.

Sources: `docs/spec.md:1-131`()

---

## MCP Apps

MCP Apps are applications built on top of MCP to provide integrated user experiences inside ChatGPT. They are the extension containers for toolsets, UI, and interaction flows.

- MCP Apps can be started or invoked via entrypoints such as global entrypoint in the sidebar, thread tabs, or as file viewers.
- MCP Apps use MCP messages and the extensions protocol to render UI and return data.
- MCP Apps manifest tool metadata, entrypoints, and settings via `_meta` namespaces inside their `tools/list` API response.

Examples:
- "Bits & Bolts" plugin is an example MCP App demonstrating CAD parts management.
- MCP Apps declare sidebar visibility, icons, and titles in tool metadata for proper UI rendering.

The MCP Apps spec is codified in sections such as MCP app entrypoints, UI extensions, and resource handling.

Sources: `docs/spec.md:34-131` `plugins/bits-and-bolts/src/server/register.ts:1-40`()

---

## Entrypoints

Entrypoints are static ways to launch MCP Apps independent of a model conversation, allowing direct access to an app's UI.

There are three major types:

1. **Global Entrypoint**  
   - Available in the primary sidebar navigation, opens the app in a full UI.  
   - Registered in `_meta["openai/ui"]["entrypoints"]` with `"type": "global"`.  
   - Example tool definition includes a tool entrypoint array with global type.

2. **Thread Entrypoint**  
   - A tab within a conversation thread allowing contextual app views.  
   - Also listed under `_meta["openai/ui"]["entrypoints"]` with `"type": "thread"`.

3. **File Entrypoint**  
   - Hooks to render custom viewers for specific file extensions within threads.  
   - Registered similarly with `"type": "file"` and file extensions to handle.

Entrypoint-specific metadata defines icons, titles, and behavior as detailed in the spec.

```mermaid
flowchart TB
  "ToolListEntry[_meta['openai/ui']['entrypoints']]" -->|has| "GlobalEntryPoint[{'type':'global'}]"
  "ToolListEntry[_meta['openai/ui']['entrypoints']]" -->|has| "ThreadEntryPoint[{'type':'thread'}]"
  "ToolListEntry[_meta['openai/ui']['entrypoints']]" -->|has| "FileEntryPoint[{'type':'file','file_extensions':[]}]"
```

This design allows MCP servers to expose multiple UIs for an app in different contexts.

Sources: `docs/spec.md:34-131` `typescript/src/shared/file-entrypoint.ts:1-50`()

---

## _meta Namespaces

The `_meta` field is a crucial part of the MCP Extensions metadata system. It encapsulates extension-specific information that can be embedded inside the standard MCP schema data.

- Data inside `_meta` is hierarchical, allowing nested namespaces.
- OpenAI-specific extensions reside in namespaces such as `_meta["openai/ui"]` and `_meta["openai/form"]`.
- UI entrypoints, visibility, icons, resource URIs, and tool properties are all represented here.
- This field is deeply used when servers return tool metadata in the `tools/list` API or when emitting UI updates.

For example, MCP Apps define their entrypoints and icons inside `_meta["openai/ui"]["entrypoints"]` as arrays of entrypoint objects.

```json
{
  "_meta": {
    "openai": {
      "ui": {
        "entrypoints": [
          { "type": "global" },
          { "type": "thread" }
        ]
      }
    }
  }
}
```

This meta-data based extension allows for backward compatibility and incremental feature addition without breaking MCP core schemas.

Sources: `docs/spec.md:40-130` `typescript/src/shared/file-entrypoint.ts:25-60`()

---

## WebMCP

WebMCP refers to the mechanism by which MCP Apps register browser-side tools (`document.modelContext?.registerTool`) that the model can execute directly inside the app iframe context, mirroring server-side tool capabilities on the client.

- Allows the model to inspect or interact with the app's internal DOM state (e.g., getting the current page title).
- Declared and registered using client-side runtime APIs provided by the MCP App transport/SDK (`docs/patterns.md:82-97`).

Sources: `docs/spec.md:24-24` `docs/patterns.md:82-97`()

---

## Elicitation (OpenAI Form Elicitation Protocol)

Elicitation defines an interface for rich form input from users inside ChatGPT, allowing for schema-driven data collection, resource pickers, thumbnail selects, and suggested values.

- Defined in the extension namespace `_meta["openai/form"]`.
- Elicitation forms support complex user interactions including pickers for resources (like parts in Bits & Bolts).
- The schema is JSON Schema-based, allowing validations and structured data flow.
- Extensions can specify input types, thumbnails, suggestions, etc.

The form elicitation protocol is implemented in the Python SDK (`openai_mcp_form_protocol`) and in TypeScript under `typescript/src/server/forms`.

```mermaid
flowchart TD
  "UserInput" --> "ElicitationForm[_meta['openai/form']]"
  "ElicitationForm" --> "FormSchema[JSONSchema]"
  "ElicitationForm" --> "ResourcePicker[Thumbnails, suggestedValues]"
  "FormSubmission" --> "MCPServer[Processes data]"
```

This protocol enables plugin developers to prompt users for structured inputs, improving UX.

Sources: `docs/spec.md:27-34` `python/openai_mcp_extensions/form/_elicitation.py:1-80` `typescript/src/server/forms/index.ts:1-90`()

---

## Keycap Legends

Keycap legends refer to the small SVG icons and mesh JSON files representing keyboard key images used for UI hinting and visual clarity.

- Stored under the `plugins/bits-and-bolts/assets/keycap-legends/` directory.
- Include SVGs and 3D mesh JSON files.
- Scripts such as `prepare-legends.py` automate building keycap legend assets.
- These legends are used inside the Bits & Bolts example plugin to illustrate shortcut keys and UI hints.

Keycap legends support consistent UI iconography across different parts of the MCP Extension Apps.

Sources: `plugins/bits-and-bolts/assets/keycap-legends/` `plugins/bits-and-bolts/scripts/prepare-legends.py:1-50`()

---

## release-please Components

`release-please` is the tool used to automate GitHub releases and versioning for this repository.

- The release automation flows are defined in `.github/workflows/release.yml`.
- The repo contains `release-please` configs and manifests specifying components for npm and PyPI publishing.
- The `rehearse_releases.mjs` dry-run harness is used to verify release processes.
- The automation supports multi-language publishing (TypeScript `@openai/mcp-extensions`, Python `openai-mcp-extensions`) with trusted publishes.

The release process integrates with CI pipelines (`ci.yml`, `checks.yml`) and validation scripts (`check_packages.py`).

Sources: `ci/release.yml` `scripts/rehearse_releases.mjs` `python/check_packages.py:1-65` `typescript/release-please-config.json`()

---

## Marketplace Policies

Marketplace policies govern plugin availability, installation, authentication, and categorization within the MCP/ChatGPT marketplace environment.

- Defined in `.agents/plugins/marketplace.json`.
- Policies include flags such as `"installation": "AVAILABLE"` and `"authentication": "ON_INSTALL"`.
- Each plugin is assigned a `category` like `"Developer Tools"`.
- Marketplace manifests specify plugin source, e.g., local paths for development.
- The marketplace manifest drives packaging and publishing via agent packaging scripts in `package_marketplace.py`.

```json
{
  "name": "mcp-extensions-early-access",
  "plugins": [
    {
      "name": "bits-and-bolts",
      "policy": {
        "installation": "AVAILABLE",
        "authentication": "ON_INSTALL"
      },
      "category": "Developer Tools"
    }
  ]
}
```

Policies regulate how plugins are surfaced and managed in the ecosystem.

Sources: `.agents/plugins/marketplace.json:1-20` `python/package_marketplace.py:1-120`()

---

# Diagrams Connecting Natural Language Concepts to Code Entities

### Diagram 1: MCP Extensions Core Concepts to Code Entities

```mermaid
flowchart LR
  "MCP Protocol" -->|"Extended by"| "MCP Extensions (docs/spec.md)"
  "MCP Extensions" --> "MCP Apps"
  "MCP Apps" --> "Entrypoints (_meta['openai/ui']['entrypoints'])"
  "MCP Apps" --> "Elicitation Forms (_meta['openai/form'])"
  "MCP Apps" --> "Keycap Legends (plugins/bits-and-bolts/assets/keycap-legends)"
  "Entrypoints" --> "Global / Thread / File entrypoints (docs/spec.md:34-131)"
  "Elicitation Forms" --> "Server-side form handlers (typescript/src/server/forms)"
  "Elicitation Forms" --> "Python Form Protocol (python/openai_mcp_form_protocol)"
  "Keycap Legends" --> "Legend build script (plugins/bits-and-bolts/scripts/prepare-legends.py)"
```

Sources: `docs/spec.md:34-131` `typescript/src/server/forms/index.ts:1-90` `python/openai_mcp_form_protocol/` `plugins/bits-and-bolts/scripts/prepare-legends.py:1-50`()

---

### Diagram 2: MCP Extensions Marketplace and Release Pipeline

```mermaid
flowchart TB
  "Marketplace Manifest (.agents/plugins/marketplace.json)" --> "Plugin Policy & Metadata"
  "Plugin Policy & Metadata" --> "Marketplace Packaging (python/package_marketplace.py)"
  "Marketplace Packaging" --> "Plugin ZIP Artifacts"
  "CI Workflows (ci/ci.yml, checks.yml)" --> "Package Validation (check_packages.py)"
  "Release Automation (ci/release.yml)" --> "release-please (rehearse_releases.mjs)"
  "release-please" --> "Multi-language Publish (npm, PyPI)"
```

Sources: `.agents/plugins/marketplace.json:1-20` `python/package_marketplace.py:1-120` `python/check_packages.py:1-65` `scripts/rehearse_releases.mjs`()

---

# Summary Table of Key Concepts and Locations

| Term                | Description                                               | Example Locations                                           |
|---------------------|-----------------------------------------------------------|------------------------------------------------------------|
| MCP                 | Base Model Context Protocol                                | `docs/spec.md:1-20`                                         |
| MCP Apps            | Applications built on MCP with extensions                 | `docs/spec.md:34-131`, `plugins/bits-and-bolts/src/server/register.ts` |
| Entrypoints         | Static app launch points (global/thread/file)             | `docs/spec.md:34-131`, `typescript/src/shared/file-entrypoint.ts` |
| _meta namespaces    | Metadata system for extensions data                        | `docs/spec.md:40-130`, `typescript/src/shared/file-entrypoint.ts` |
| WebMCP              | Client-side iframe tools registered for model execution    | `docs/spec.md:24-24`, `docs/patterns.md:82-97`              |
| Elicitation         | OpenAI form protocol for structured user input             | `python/openai_mcp_form_protocol/`, `typescript/src/server/forms` |
| Keycap Legends      | SVG and 3D mesh icons for UI key hints                     | `plugins/bits-and-bolts/assets/keycap-legends`, `scripts/prepare-legends.py` |
| release-please      | GitHub release automation tool                             | `ci/release.yml`, `scripts/rehearse_releases.mjs`           |
| Marketplace Policies| Plugin availability, auth, and categories                  | `.agents/plugins/marketplace.json`, `python/package_marketplace.py` |

Sources: `docs/spec.md:1-131` `plugins/bits-and-bolts/src/server/register.ts:1-40` `typescript/src/shared/file-entrypoint.ts:1-65` `docs/patterns.md:82-97` `python/openai_mcp_form_protocol/` `typescript/src/server/forms/index.ts:1-90` `plugins/bits-and-bolts/assets/keycap-legends/` `plugins/bits-and-bolts/scripts/prepare-legends.py:1-50` `scripts/rehearse_releases.mjs` `.agents/plugins/marketplace.json:1-20` `python/package_marketplace.py:1-120`()

---

# Conclusion

This glossary outlines the core networking and organizational concepts in the OpenAI MCP Extensions ecosystem, bridging conceptual understanding to concrete code artifacts. The precise metadata-driven design, extensible form elicitation, and structured release and marketplace policies are key to developing robust MCP Extensions and plugins.

Sources: `docs/spec.md:1-131` `typescript/src/shared/file-entrypoint.ts:1-65` `plugins/bits-and-bolts/assets/keycap-legends/` `plugins/bits-and-bolts/scripts/prepare-legends.py:1-50` `.agents/plugins/marketplace.json:1-20` `python/package_marketplace.py:1-120` `python/openai_mcp_form_protocol/` `typescript/src/server/forms/index.ts:1-90` `scripts/rehearse_releases.mjs` `python/check_packages.py:1-65`()