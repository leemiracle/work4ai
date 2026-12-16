<!-- source: DeepWiki mcp.deepwiki.com · repo mattpocock/sandcastle · page 7 Environment and Configuration · fetched 2026-11-16 -->

# Environment and Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.sandcastle/.env.example](.sandcastle/.env.example)
- [.sandcastle/.gitignore](.sandcastle/.gitignore)
- [.sandcastle/Dockerfile](.sandcastle/Dockerfile)
- [docs/adr/0014-docker-uid-alignment-via-build-arg.md](docs/adr/0014-docker-uid-alignment-via-build-arg.md)
- [src/EnvResolver.ts](src/EnvResolver.ts)
- [src/testGlobalSetup.ts](src/testGlobalSetup.ts)

</details>



Sandcastle relies on a specific configuration directory and a structured environment variable resolution strategy to manage sandbox execution. All configuration, including the Dockerfile, prompt templates, and environment secrets, is localized within a `.sandcastle/` directory at the root of the host repository [src/EnvResolver.ts:68-85]().

For deep technical details, see the child pages:
- [Environment Resolution](#7.1)
- [Config Directory (.sandcastle/)](#7.2)

## Overview

Configuration in Sandcastle is designed to be repo-local. When initialized, Sandcastle scaffolds a `.sandcastle/` directory that contains everything needed to define the agent's environment. This directory acts as the source of truth for the Orchestration Engine, driving how the Sandbox Infrastructure is built and how the Agent Providers are configured.

### System Configuration Mapping

The following diagram maps the logical configuration concepts to their respective code entities and file locations, bridging natural language space to code entity space.

**Configuration Entity Mapping**

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        Env["EnvironmentVariables"]
        ConfigDir["ConfigDirectory"]
        Auth["AuthTokens"]
        PromptSource["PromptSource"]
    end

    subgraph "CodeEntitySpace"
        RE["resolveEnv"]
        PEF["parseEnvFile"]
        SD[".sandcastle/"]
        SC_ENV[".sandcastle/.env"]
        PROC["process.env"]
        SC_PROMPT[pages/prompt.md]
    end

    Env --> RE
    RE --> PEF
    PEF --> SC_ENV
    RE --> PROC
    ConfigDir --> SD
    Auth --> SC_ENV
    PromptSource --> SC_PROMPT
```
Sources: [src/EnvResolver.ts:43-59](), [src/EnvResolver.ts:68-85]()

---

## Environment Resolution

Sandcastle uses a strict environment resolution strategy to ensure that secrets (such as API keys or tokens) are available to the agent without polluting the host environment or accidentally leaking repo-root secrets into the sandbox.

The core logic resides in `resolveEnv` [src/EnvResolver.ts:68-85](), which implements a precedence chain where `.sandcastle/.env` overrides `process.env`. Repo-root `.env` files are explicitly excluded from this resolution chain to isolate workspace configuration.

For details on the precedence chain, credential handling, and environment merging, see [Environment Resolution](#7.1).

### Resolution Logic Flow

```mermaid
flowchart TD
    Start["resolveEnv"] --> ReadSC[".sandcastle/.env exists"]
    ReadSC -- "No" --> Empty["Return empty object"]
    ReadSC -- "Yes" --> Parse["parseEnvFile"]
    Parse --> Loop["Iterate keys in .sandcastle/.env"]
    Loop --> ValCheck{"Value in file?"}
    ValCheck -- "Yes" --> Set["Use file value"]
    ValCheck -- "No" --> ProcCheck{"Exists in process.env?"}
    ProcCheck -- "Yes" --> SetProc["Use process.env value"]
    ProcCheck -- "No" --> Skip["Skip key"]
    Set --> Next["Next key"]
    SetProc --> Next
    Skip --> Next
    Next --> Loop
    Loop -- "Done" --> End["Return result object"]
```
Sources: [src/EnvResolver.ts:43-85]()

---

## Config Directory (.sandcastle/)

The `.sandcastle/` directory is the focal point of a Sandcastle-enabled repository. It contains the operational parameters for the sandbox, issue trackers, agent options, and package settings [.sandcastle/.gitignore:1-3]().

Key components of the directory include:
*   **Dockerfile / Containerfile**: Defines the agent's runtime environment, including UID/GID alignment [.sandcastle/Dockerfile:1-39]().
*   **prompt.md**: The default template used by the prompt pipeline.
*   **.env / .env.example**: Local environment definitions and dynamically generated example templates [.sandcastle/.env.example:1-2]().
*   **.gitignore**: Automatically configured to exclude `.env`, `logs/`, and `worktrees/` [.sandcastle/.gitignore:1-3]().
*   **worktrees/** and **logs/**: Managed subdirectories for execution workspaces and logs.

For a detailed breakdown of scaffolding behavior and directory layout, see [Config Directory (.sandcastle/)](#7.2).

| File/Folder | Purpose |
| :--- | :--- |
| `Dockerfile` | Customizes the Agent Provider's image with UID/GID alignment [.sandcastle/Dockerfile:18-26](). |
| `.env` | Stores local secrets; ignored by git [.sandcastle/.gitignore:1-1](). |
| `logs/` | Contains execution logs for display and stream events [.sandcastle/.gitignore:2-2](). |
| `worktrees/` | Working directories for active Sandbox sessions [.sandcastle/.gitignore:3-3](). |
| `prompt.md` | The base prompt for agent instructions. |

Sources: [.sandcastle/.gitignore:1-3](), [.sandcastle/Dockerfile:1-39](), [.sandcastle/.env.example:1-2](), [src/EnvResolver.ts:68-85]()

---

