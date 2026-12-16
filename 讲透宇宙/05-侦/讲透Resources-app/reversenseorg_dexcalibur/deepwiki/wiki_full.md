# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [connectors/inmemory/InMemoryMerlinBackend.ts](connectors/inmemory/InMemoryMerlinBackend.ts)
- [dexcalibur.ts](dexcalibur.ts)
- [package-lock.json](package-lock.json)
- [package.json](package.json)
- [src/DexcaliburEngine.ts](src/DexcaliburEngine.ts)
- [src/DexcaliburProject.ts](src/DexcaliburProject.ts)
- [src/DexcaliburWorkspace.ts](src/DexcaliburWorkspace.ts)
- [src/Logger.ts](src/Logger.ts)
- [src/Utils.ts](src/Utils.ts)
- [src/WebServer.ts](src/WebServer.ts)
- [src/WebsocketServer.ts](src/WebsocketServer.ts)
- [src/audit/common/ScanScheduler.ts](src/audit/common/ScanScheduler.ts)
- [src/core/EngineNode.ts](src/core/EngineNode.ts)
- [src/core/EngineNodeManager.ts](src/core/EngineNodeManager.ts)
- [src/database/EngineDatabase.ts](src/database/EngineDatabase.ts)
- [src/project/ProjectManager.ts](src/project/ProjectManager.ts)
- [src/webapi/app.web.api.ts](src/webapi/app.web.api.ts)
- [src/webapi/node.web.api.ts](src/webapi/node.web.api.ts)
- [src/webapi/proj-mgt.web.api.ts](src/webapi/proj-mgt.web.api.ts)
- [src/webserver/www/README.md](src/webserver/www/README.md)
- [tsconfig.test.json](tsconfig.test.json)

</details>



Dexcalibur is an automated reverse engineering and analysis platform focused on security, privacy, quality, accessibility, and safety assessment of software, including mobile applications and firmware [package.json:2-4](). It provides a unified environment combining static analysis, dynamic Frida-based instrumentation, automated auditing, and distributed task execution via a modular architecture centered around `DexcaliburEngine` [src/DexcaliburEngine.ts:1-70]() and `DexcaliburProject` [src/DexcaliburProject.ts:1-50]().

---

## High-Level Architecture

The platform is designed around a core engine that coordinates database persistence, workspace management, device communication, and web services. Projects encapsulate individual target binaries (such as APKs or native binaries), parsing them into a structured code model and executing customized inspection workflows.

```mermaid
graph TD
    subgraph "Core Architecture"
        CLI["dexcalibur.ts / CLI"] --> Engine["DexcaliburEngine [src/DexcaliburEngine.ts:126-135]"]
        Engine --> ProjectManager["ProjectManager [src/project/ProjectManager.ts:117-127]"]
        ProjectManager --> Project["DexcaliburProject [src/DexcaliburProject.ts:230-240]"]
        Engine --> DB["EngineDatabase [src/database/EngineDatabase.ts:126-135]"]
        Engine --> WebServer["WebServer [src/WebServer.ts:176-185]"]
        Engine --> NodeMgr["EngineNodeManager [src/core/EngineNodeManager.ts:136-145]"]
    end
    subgraph "Subsystems"
        Project --> Analyzers["Package / Code Analyzers"]
        Project --> Hooks["HookManager & Frida"]
        Project --> Inspectors["InspectorManager"]
    end
    WebServer --> REST["REST & MCP APIs"]
    WebServer --> WS["WebsocketServer [src/WebsocketServer.ts:60-65]"]

    style Engine fill:#none,stroke:#333,stroke-width:2px
    style Project fill:#none,stroke:#333,stroke-width:2px
```
*Sources: [package.json:2-4](), [src/DexcaliburEngine.ts:126-135](), [src/DexcaliburProject.ts:230-240](), [src/WebServer.ts:176-185](), [src/core/EngineNodeManager.ts:136-145](), [src/database/EngineDatabase.ts:126-135](), [src/project/ProjectManager.ts:117-127](), [src/WebsocketServer.ts:60-65]() *

---

## Core Subsystems Overview

Dexcalibur splits its capabilities into several modular subsystems:
- **Engine & Project Management**: Manages instance lifecycles, workspaces, database persistence via MongoDB, and multi-node distribution.
- **Static Analysis**: Parsers for Dalvik/Smali, Android manifests, resources, ELF/Mach-O binaries, and the Merlin search engine.
- **Dynamic Instrumentation**: Frida-based hooking, script generation, session control, and automated fuzzing.
- **Devices & Platforms**: ADB bridges, device emulation, virtual devices, and platform input monitoring.
- **Audit & Assurance**: Compliance scanning, threat modeling, and KPI generation.
- **Inspectors & Web Layer**: Extensible plugin catalogs exposed through a unified REST/WebSocket web interface.

---

## 1.1. Getting Started & CLI

The entry points for running Dexcalibur include the command-line interface scripts (`dexcalibur.ts` and `dexcalibur-adm`) which manage environment initialization, daemon spawning, and workspace provisioning under `~/.dexcalibur`. The engine can run in standalone, master, or slave modes depending on distributed operational requirements.

For detailed installation flows, CLI flags, workspace layouts, and engine modes, see [Getting Started & CLI](#1.1).

*Sources: [package.json:68-70](), [src/DexcaliburEngine.ts:107-110]() *

---

## 1.2. Configuration & Settings

Dexcalibur utilizes a centralized configuration hierarchy comprising `Configuration.ts`, `Settings.ts`, and project-specific `dxc.json` files. These structures govern external tool paths (such as Frida and Radare2), security zones, network bindings, and data sanitization rules.

For details on the `GlobalSettings` tree, environment variable bindings, and external tool integration, see [Configuration & Settings](#1.2).

*Sources: [src/DexcaliburEngine.ts:38](), [src/Settings.ts:1-30]() *

---

# Page: Getting Started & CLI

# Getting Started & CLI

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [connectors/inmemory/InMemoryMerlinBackend.ts](connectors/inmemory/InMemoryMerlinBackend.ts)
- [dexcalibur](dexcalibur)
- [dexcalibur-adm.mts](dexcalibur-adm.mts)
- [dexcalibur.ts](dexcalibur.ts)
- [src/DexcaliburServerChildProcess.ts](src/DexcaliburServerChildProcess.ts)
- [src/DexcaliburWorkspace.ts](src/DexcaliburWorkspace.ts)
- [src/INode.ts](src/INode.ts)
- [src/Logger.ts](src/Logger.ts)
- [src/Settings.ts](src/Settings.ts)
- [src/Utils.ts](src/Utils.ts)
- [src/WebsocketServer.ts](src/WebsocketServer.ts)
- [src/core/db/DbmsConnSettings.ts](src/core/db/DbmsConnSettings.ts)
- [src/core/settings/SignatureServerSettings.ts](src/core/settings/SignatureServerSettings.ts)
- [src/install/CliFrontend.ts](src/install/CliFrontend.ts)
- [src/install/Installer.ts](src/install/Installer.ts)
- [src/install/lib/CommandResponse.ts](src/install/lib/CommandResponse.ts)
- [src/install/lib/Executor.ts](src/install/lib/Executor.ts)
- [src/install/lib/Installer.ts](src/install/lib/Installer.ts)
- [src/install/lib/PackageInstaller.ts](src/install/lib/PackageInstaller.ts)
- [src/settings/AbstractSettings.ts](src/settings/AbstractSettings.ts)
- [src/user/Person.ts](src/user/Person.ts)
- [src/user/auth/AuthenticationPolicy.ts](src/user/auth/AuthenticationPolicy.ts)
- [src/user/auth/AuthenticationSettings.ts](src/user/auth/AuthenticationSettings.ts)
- [src/webserver/www/README.md](src/webserver/www/README.md)
- [tsconfig.test.json](tsconfig.test.json)

</details>



## Purpose and Scope
This document covers the technical design, initialization flows, workspace topology, command-line interfaces (`dexcalibur.ts` and `dexcalibur-adm.mts`), and execution modes of the Dexcalibur automated reverse engineering platform. It details how the engine initializes its workspace under `~/.dexcalibur`, parses runtime options via custom argument parsers, manages Master/Slave/Controller topologies, and handles IPC-driven child process lifecycles.

Sources: [dexcalibur.ts:1-157](), [src/DexcaliburWorkspace.ts:35-175]()

---

## 1. Workspace Layout & Initialization Flows

Dexcalibur structures its state around a central workspace directory, defaulting to `~/.dexcalibur` as defined by `DEXCALIBUR_HOME_DIRNAME` [src/Settings.ts:47]. The `DexcaliburWorkspace` class is responsible for instantiating the workspace schema, provisioning internal directories (`.dxc/`), and managing configuration persistence (`dxc.json`) [src/DexcaliburWorkspace.ts:71-175].

### Workspace Directory Topology

```mermaid
graph TD
    Root["DexcaliburWorkspace (~/.dexcalibur)"] --> DxcFolder[".dxc"]
    Root --> ProjectWorkspaces["<Project_Workspace>"]
    
    DxcFolder --> Bin["bin/ (apktool, adb, tools)"]
    DxcFolder --> Api["api/ (android_api, custom)"]
    DxcFolder --> Cfg["cfg/ (config.json, dxc.json)"]
    DxcFolder --> Dev["dev/ (device runtime state)"]
    DxcFolder --> Tmp["tmp/ (temporary buffers)"]
    
    ProjectWorkspaces --> ProjDex["dex/"]
    ProjectWorkspaces --> ProjSave["save/"]
    ProjectWorkspaces --> ProjRuntime["runtime/"]
    ProjectWorkspaces --> ProjAppdata["appdata/"]

    subgraph "Code Entity Space"
    Root --- WorkspaceClass["DexcaliburWorkspace"]
    Cfg --- ServerSettingsClass["Settings.ServerSettings"]
    end
```
Sources: [src/DexcaliburWorkspace.ts:46-70](), [src/DexcaliburWorkspace.ts:147-175]()

The `DexcaliburWorkspace.init()` function ensures that all internal directories (`bin`, `api`, `cfg`, `dev`, `tmp`) are provisioned on disk before configuration parsing and database connections take place [src/DexcaliburWorkspace.ts:149-175]. Global settings are managed by `ServerSettings` within `Settings`, supporting environment variable overrides such as `DXC_WS_PATH`, `DXC_WSI_PATH`, and `DXC_HTTP_PORT` [src/Settings.ts:106-214].

Sources: [src/DexcaliburWorkspace.ts:149-175](), [src/Settings.ts:106-214]()

---

## 2. CLI Entry Points & Execution Architecture

Dexcalibur exposes two primary command-line interfaces: `dexcalibur.ts` for standard engine execution and web server hosting [dexcalibur.ts:1-157](), and `dexcalibur-adm.mts` for advanced administrative tasks, user management, and inspection submenus [dexcalibur-adm.mts:1-180]().

### CLI Parsing & Server Boot Flow

```mermaid
sequenceDiagram
    participant User as "User CLI"
    participant Script as "dexcalibur.ts"
    participant Parser as "ArgParser"
    participant Engine as "DexcaliburEngine"
    participant IPC as "DexcaliburServerChildProcess"

    User->>Script: "node dexcalibur.js --port=8000 --master-node"
    Script->>Parser: "parse(Process.argv)"
    Parser--->Script: "projectArgs (Parsed Options)"
    
    alt IPC Mode Enabled
        Script->>IPC: "new DexcaliburServerChildProcess(process)"
        IPC->>Engine: "getInstance()"
        IPC->>Engine: "loadConfiguration(cfg)"
        IPC->>Engine: "boot()"
        Engine--->IPC: "Ready"
        IPC->>Script: "send({cmd: 'started'})"
    else Standard CLI Execution
        Script->>Engine: "getInstance()"
        Script->>Engine: "boot()"
        Engine->>Engine: "start(port)"
    end
```
Sources: [dexcalibur.ts:33-160](), [src/DexcaliburServerChildProcess.ts:90-227]()

### Argument Parsing and IPC Handlers
The command-line arguments are parsed using a custom `ArgParser` instance defined in `dexcalibur.ts` [dexcalibur.ts:33-157]. Supported parameters include:
* `--port`: Sets the HTTP server port [dexcalibur.ts:34-37]().
* `--port-ws`: Sets the WebSocket server port [dexcalibur.ts:38-41]().
* `--ws` / `--wsi`: Configures external workspace and internal `.dxc` path [dexcalibur.ts:42-49]().
* `--master-node` / `--slave-node` / `--controller`: Configures distributed engine modes [dexcalibur.ts:87-101]().
* `--headless`: Restricts service exposure to REST APIs without GUIs [dexcalibur.ts:83-85]().

When spawned as a child process with IPC enabled (`--ipc`), `DexcaliburServerChildProcess` listens for JSON-serialized control messages (`start`, `project-ready`) and dispatches them to the underlying engine instance [src/DexcaliburServerChildProcess.ts:96-148].

Sources: [dexcalibur.ts:33-157](), [src/DexcaliburServerChildProcess.ts:90-148]()

---

## 3. Engine Modes & Runtime Configuration

The Dexcalibur engine supports multiple operational topologies dictated by command-line flags and global settings (`Settings.ServerSettings`) [src/Settings.ts:129-204].

### Engine Mode Configuration Table

| Mode Flag | Architectural Role | Key Options / Variables | Target Code Entity |
| :--- | :--- | :--- | :--- |
| `--master-node` | Orchestrates master database, project registry, and slave nodes | `DXC_NODE_REG`, `--self-registration` | `DexcaliburEngine` [dexcalibur.ts:87-89]() |
| `--slave-node` | Executes analysis tasks remotely and reports back to master | `--node-uid`, `--master-uri`, `--master-ssl` | `EngineNode` [dexcalibur.ts:98-117]() |
| `--controller` | Manages node pool synchronization and scheduling | `--ctrl-delay` | `EngineNodeManager` [dexcalibur.ts:90-97]() |
| `--headless` | Exposes REST/MCP APIs without rendering local web GUIs | `--gui=""` | `WebServer` [dexcalibur.ts:83-85]() |
| `--offline` | Disables remote synchronization and package registry lookups | `--offline` | `ServerSettings` [dexcalibur.ts:130-133]() |
| `--dry` | Skips persistent project database writes | `--dry` | `DexcaliburProject` [dexcalibur.ts:134-137]() |

Sources: [dexcalibur.ts:83-137](), [src/Settings.ts:129-204]()

Authentication policies and authorized network zones are initialized alongside server settings via `AuthenticationSettings`, restricting access based on trusted IPs and auth strategies (`AuthType.PASSWORD`, OIDC) [src/user/auth/AuthenticationSettings.ts:69-120].

Sources: [src/user/auth/AuthenticationSettings.ts:69-120]()

---

# Page: Configuration & Settings

# Configuration & Settings

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [dexcalibur-adm.mts](dexcalibur-adm.mts)
- [scripts/files/config.json](scripts/files/config.json)
- [scripts/patch_esm_got.js](scripts/patch_esm_got.js)
- [scripts/postinstall.js](scripts/postinstall.js)
- [src/AnalyzerConfiguration.ts](src/AnalyzerConfiguration.ts)
- [src/DexcaliburServerChildProcess.ts](src/DexcaliburServerChildProcess.ts)
- [src/INode.ts](src/INode.ts)
- [src/Settings.ts](src/Settings.ts)
- [src/android/analyzer/AndroidPackageAnalyzerConfig.ts](src/android/analyzer/AndroidPackageAnalyzerConfig.ts)
- [src/android/profiles/AndroidBuildProfile.ts](src/android/profiles/AndroidBuildProfile.ts)
- [src/android/profiles/AndroidDeviceProfile.ts](src/android/profiles/AndroidDeviceProfile.ts)
- [src/android/profiles/AndroidMountedFsProfile.ts](src/android/profiles/AndroidMountedFsProfile.ts)
- [src/android/profiles/AndroidNetworkProfile.ts](src/android/profiles/AndroidNetworkProfile.ts)
- [src/android/profiles/AndroidPermissionProfile.ts](src/android/profiles/AndroidPermissionProfile.ts)
- [src/android/profiles/AndroidTrustProfile.ts](src/android/profiles/AndroidTrustProfile.ts)
- [src/android/profiles/AndroidUsbProfile.ts](src/android/profiles/AndroidUsbProfile.ts)
- [src/core/db/DbmsConnSettings.ts](src/core/db/DbmsConnSettings.ts)
- [src/core/settings/SignatureServerSettings.ts](src/core/settings/SignatureServerSettings.ts)
- [src/settings/AbstractSettings.ts](src/settings/AbstractSettings.ts)
- [src/user/Person.ts](src/user/Person.ts)
- [src/user/auth/AuthenticationPolicy.ts](src/user/auth/AuthenticationPolicy.ts)
- [src/user/auth/AuthenticationSettings.ts](src/user/auth/AuthenticationSettings.ts)

</details>



## Purpose and Scope
This page details the configuration and settings infrastructure of Dexcalibur. It covers the hierarchical options tree rooted in `GlobalSettings`, the persistent configuration file (`dxc.json`), environment variable overrides, administrative management via the CLI (`dexcalibur-adm`), security zones, value sanitization, and authentication policies.

---

## 1. GlobalSettings Tree & Configuration Structure

Dexcalibur configuration is managed through an object tree extending from `AbstractSettings` [src/settings/AbstractSettings.ts]() and orchestrated by `ServerSettings` [src/Settings.ts:129-204](). The global configuration file is conventionally named `dxc.json` [src/Settings.ts:95]() (or initialized via `dexcalibur-adm`).

The configuration tree is structured into several core subsystems:
* **Server & Web Options**: HTTP ports, WebSocket ports, heap sizes, and workspace paths.
* **Database Options**: Connection strings, database hosts, and ports for both engine and user storage.
* **Authentication Settings**: Policies, supported authentication types (`AuthType`), OpenID Connect (OIDC) options, and authorized IP lists [src/user/auth/AuthenticationSettings.ts:40-49]().
* **Signature Server Settings**: Client parameters connecting Dexcalibur to remote signature verification servers [src/core/settings/SignatureServerSettings.ts:43-76]().

### Configuration Tree Architecture

```mermaid
graph TD
    subgraph "Code Entity Space"
        GS["Settings.GlobalSettings"] --> SS["Settings.ServerSettings"]
        SS --> AS["AuthenticationSettings"]
        SS --> DS["DatabaseSettings"]
        SS --> SSS["SignatureServerSettings"]
        SS --> WS["DexcaliburWorkspace"]
        AS --> AP["AuthenticationPolicy"]
    end

    classDef default stroke:#000,fill:#fff;
```
*Sources: [src/Settings.ts:93-204](), [src/user/auth/AuthenticationSettings.ts:69-120](), [src/core/settings/SignatureServerSettings.ts:43-76]()*

---

## 2. Environment Variables & Overrides

Dexcalibur permits overriding file-based settings (`dxc.json`) using standard environment variables. These are evaluated during settings instantiation and server bootstrap [src/Settings.ts:106-214]().

| Environment Variable | Target Setting | Default Value | Description |
| :--- | :--- | :--- | :--- |
| `DXC_HTTP_PORT` | `ServerSettings` | `8000` | HTTP port for REST APIs and Web GUIs [src/Settings.ts:106]() |
| `DXC_WS_PORT` | `ServerSettings` | `8001` | WebSocket port for real-time telemetry and terminals |
| `DXC_WS_PATH` | `ServerSettings` | Null | Primary path for the Dexcalibur workspace |
| `DXC_WSI_PATH` | `ServerSettings` | Null | Internal workspace path (`.dexcalibur` internal store) |
| `DXC_LOG_PATH` | Log System | Null | File path for low-level internal server logging [src/Settings.ts:41]() |
| `DXC_SS_HOST` | `SignatureServerSettings` | `127.0.0.1` | Signature server hostname [src/core/settings/SignatureServerSettings.ts:91]() |
| `DXC_SS_PORT` | `SignatureServerSettings` | `8085` | Signature server port |
| `DXC_OIDC_EXT` | `AuthenticationSettings` | Null | External JSON path for OpenID Connect configurations [src/user/auth/AuthenticationSettings.ts:137]() |
| `DXC_AUTHORIZED_IPS` | `AuthenticationSettings` | `127.0.0.1` | Comma-separated list of globally whitelisted IP addresses [src/user/auth/AuthenticationSettings.ts:205]() |

*Sources: [src/Settings.ts:41-118](), [src/user/auth/AuthenticationSettings.ts:135-210](), [src/core/settings/SignatureServerSettings.ts:88-96]()*

---

## 3. Administrative Management via `dexcalibur-adm`

The `dexcalibur-adm` CLI utility provides command-line flags to inspect, generate, and modify global settings without manually editing `dxc.json` [dexcalibur-adm.mts:104-180](). 

Key administrative options supported by the CLI parser include:
* `--server`: Enters the global server settings subcommand [dexcalibur-adm.mts:105-108]().
* `--set-ws=<PATH>`: Sets the target workspace path [dexcalibur-adm.mts:114-119]().
* `--set-wsi=<PATH>`: Sets the internal workspace path [dexcalibur-adm.mts:120-125]().
* `--http-port=<PORT>`: Configures the HTTP exposure port [dexcalibur-adm.mts:161-164]().
* `--ws-port=<PORT>`: Configures the WebSocket port [dexcalibur-adm.mts:166-169]().
* `--db-host=<HOST>` & `--db-port=<PORT>`: Configures database connectivity parameters [dexcalibur-adm.mts:171-179]().

*Sources: [dexcalibur-adm.mts:104-180]()*

---

## 4. Security Zones & Sanitization

Settings classes implement security boundaries through `SecurityZone` evaluation and explicit sanitization routines (`sanitize`, `update`, `toObject`) [src/core/settings/SignatureServerSettings.ts:121-195](). This ensures that sensitive credentials (such as SSL keys or authentication secrets) are redacted when serialized for public or unauthenticated consumption.

### Sanitization and Security Zone Flow

```mermaid
graph TD
    subgraph "Code Entity Space"
        IN["IncomingValue"] -->|Passed to| SAN["SignatureServerSettings.sanitize()"]
        SAN -->|Valid| SV["SanitizedValue"]
        SAN -->|Invalid| UV["UnsafeValue"]
        SV -->|Applied via| UPD["SignatureServerSettings.update()"]
        UPD -->|Serialized via| TO["SignatureServerSettings.toObject(SecurityZone)"]
        TO -->|SecurityZone.PUBLIC| RED["Redacted Output"]
        TO -->|SecurityZone.PRIVATE| RAW["Full Configuration"]
    end

    classDef default stroke:#000,fill:#fff;
```
*Sources: [src/core/settings/SignatureServerSettings.ts:121-195]()*

---

## 5. Authentication & Policy Settings

Authentication rules are managed via `AuthenticationSettings` [src/user/auth/AuthenticationSettings.ts:69-120]() and `AuthenticationPolicy` [src/user/auth/AuthenticationPolicy.ts:42-65](). They dictate how incoming requests are scrutinized.

### Policy Parameter Reference

| Property | Type | Default | Description |
| :--- | :--- | :--- | :--- |
| `enforced` | `boolean` | `true` | Whether authentication is mandatory across API routes [src/user/auth/AuthenticationPolicy.ts:44]() |
| `delayOnFail` | `boolean` | `false` | Introduce synthetic sleep delay on failed authentication attempts [src/user/auth/AuthenticationPolicy.ts:45]() |
| `delay` | `number` | `30` | Delay duration in seconds on failure [src/user/auth/AuthenticationPolicy.ts:46]() |
| `resetAfter` | `number` | `3600` | Counter reset interval in seconds [src/user/auth/AuthenticationPolicy.ts:47]() |
| `maxAttempts` | `number` | `-1` | Maximum retry attempts before lockout (`-1` for unlimited) [src/user/auth/AuthenticationPolicy.ts:48]() |
| `defaultType` | `AuthType` | `AuthType.NONE` | Default authentication mechanism fallback [src/user/auth/AuthenticationPolicy.ts:50]() |

*Sources: [src/user/auth/AuthenticationSettings.ts:69-120](), [src/user/auth/AuthenticationPolicy.ts:42-65]()*

---

# Page: Core Engine Architecture

# Core Engine Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/DexcaliburEngine.ts](src/DexcaliburEngine.ts)
- [src/DexcaliburProject.ts](src/DexcaliburProject.ts)
- [src/IDexcaliburEngine.ts](src/IDexcaliburEngine.ts)
- [src/WebServer.ts](src/WebServer.ts)
- [src/database/EngineDatabase.ts](src/database/EngineDatabase.ts)
- [src/remote/DexcaliburRemoteInstance.ts](src/remote/DexcaliburRemoteInstance.ts)

</details>



## Purpose and Scope
This page provides a high-level architectural overview of the core engine underlying Dexcalibur. The core engine coordinates project lifecycles, state management, device bridges, workflow orchestration, event propagation, and distributed node communication. 

The primary entry point for the engine is `DexcaliburEngine` (`[src/DexcaliburEngine.ts:1-167]()`), which implements the `IDexcaliburEngine` interface (`[src/IDexcaliburEngine.ts:42-74]()`). Distributed capabilities, remote instances (`[src/remote/DexcaliburRemoteInstance.ts:43-161]()`), database integration via `EngineDatabase` (`[src/database/EngineDatabase.ts:126-180]()`), and auxiliary subsystems are orchestrated around this central hub.

As this is a parent page, detailed mechanics are delegated to its child pages:
- [Engine & Project Lifecycle](#2.1)
- [Distributed Engine Nodes & Project Management](#2.2)
- [Event Bus, Logging & Error Handling](#2.3)

```mermaid
graph TD
    sub:Engine["Core Engine Space"]
        DE["DexcaliburEngine\n[src/DexcaliburEngine.ts]"] --> DP["DexcaliburProject\n[src/DexcaliburProject.ts]"]
        DE --> ID["IDexcaliburEngine\n[src/IDexcaliburEngine.ts]"]
        DE --> ED["EngineDatabase\n[src/database/EngineDatabase.ts]"]
        DE --> DRI["DexcaliburRemoteInstance\n[src/remote/DexcaliburRemoteInstance.ts]"]
    end
```
*Sources: [src/DexcaliburEngine.ts:1-167](), [src/DexcaliburProject.ts:1-100](), [src/IDexcaliburEngine.ts:42-74](), [src/database/EngineDatabase.ts:126-180](), [src/remote/DexcaliburRemoteInstance.ts:43-161]()*

---

## Engine & Project Lifecycle

The engine lifecycle encompasses initialization, workspace configuration, registry booting, and server startup. Concurrently, `DexcaliburProject` instances manage individual target applications, handling deep static parsing, analyzer pipelines, and runtime attachments. 

For full technical details on boot sequences, project states, and workspace management, see [Engine & Project Lifecycle](#2.1).

```mermaid
graph LR
    sub:Lifecycle["Lifecycle Flow"]
        Boot["DexcaliburEngine.constructor"] --> LoadWorkspace["DexcaliburWorkspace.load"]
        LoadWorkspace --> InitDB["EngineDatabase.init"]
        InitDB --> OpenProj["DexcaliburProject.load"]
    end
```
*Sources: [src/DexcaliburEngine.ts:1-167](), [src/DexcaliburProject.ts:1-100](), [src/database/EngineDatabase.ts:126-180]()*

---

## Distributed Engine Nodes & Project Management

Dexcalibur supports a distributed architecture where multiple engine nodes operate in master, slave, or controller configurations. The `EngineNodeManager` coordinates node states and communication channels, while project schedulers distribute workload and remote scan tasks.

For full technical details on node enrollment, remote instances, and scan scheduling, see [Distributed Engine Nodes & Project Management](#2.2).

*Sources: [src/DexcaliburEngine.ts:60-95](), [src/remote/DexcaliburRemoteInstance.ts:43-161]()*

---

## Event Bus, Logging & Error Handling

To decouple subsystems, Dexcalibur relies on a centralized publication-subscription event bus (`Bus` and `BusEvent`), structured loggers (`Logger`), and a robust exception hierarchy anchored around `MonitoredError` and specific domain exceptions (`EngineNodeException`, `UserServiceException`, etc.).

For full technical details on event pub-sub patterns, log writers, and error handling strategies, see [Event Bus, Logging & Error Handling](#2.3).

*Sources: [src/DexcaliburEngine.ts:32-78](), [src/DexcaliburProject.ts:31-36]()*(

---

# Page: Engine & Project Lifecycle

# Engine & Project Lifecycle

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/DexcaliburEngine.ts](src/DexcaliburEngine.ts)
- [src/DexcaliburProject.ts](src/DexcaliburProject.ts)
- [src/WebServer.ts](src/WebServer.ts)
- [src/Workflow.ts](src/Workflow.ts)
- [src/database/EngineDatabase.ts](src/database/EngineDatabase.ts)
- [src/errors/AuthenticationException.ts](src/errors/AuthenticationException.ts)
- [src/errors/ConnectionManagerException.ts](src/errors/ConnectionManagerException.ts)
- [src/errors/ConnectionSettingsException.ts](src/errors/ConnectionSettingsException.ts)
- [src/errors/ConnectionTokenException.ts](src/errors/ConnectionTokenException.ts)
- [src/errors/DexcaliburConnectionException.ts](src/errors/DexcaliburConnectionException.ts)
- [src/errors/DexcaliburProjectException.ts](src/errors/DexcaliburProjectException.ts)
- [src/project/ProjectOrder.ts](src/project/ProjectOrder.ts)
- [src/project/ProjectScheduler.ts](src/project/ProjectScheduler.ts)

</details>



## Purpose & Scope
This page details the core lifecycle management systems of Dexcalibur, specifically focusing on the initialization and boot sequence of the `DexcaliburEngine` [src/DexcaliburEngine.ts:126](), the project ingestion, loading, and analysis flow orchestrated by `DexcaliburProject` [src/DexcaliburProject.ts:41](), workspace organization, asynchronous progress tracking via `Workflow` [src/Workflow.ts:89](), and scan order scheduling handled by `ProjectScheduler` [src/project/ProjectScheduler.ts:43]().

---

## 1. DexcaliburEngine Boot & Initialization Sequence

The `DexcaliburEngine` class acts as the central orchestrator for the platform. Upon startup, it resolves its home configuration path from the `DXC_HOME` environment variable or defaults to the `~/.dexcalibur` directory in the user's home path [src/DexcaliburEngine.ts:154-159](). 

The engine boot sequence performs the following foundational steps:
1. **Environment & Path Resolution**: Validates OS-specific paths and loads global settings (`Settings`), including binary helper paths (`FridaHelper`, `RadareHelper`, `ApkHelper`).
2. **Database Initialization**: Instantiates the `EngineDatabase` [src/database/EngineDatabase.ts:126]() adapter, connecting to the underlying persistence layer (MongoDB/ORM) to manage global collections such as projects, devices, and sessions.
3. **Manager Spawning**: Initializes core subsystems including `DeviceManager`, `InspectorManager`, `PlatformManager`, `ProjectManager`, and `EngineNodeManager`.
4. **Web Server & IPC Launch**: Boots the `WebServer` [src/DexcaliburEngine.ts:35]() to expose REST, GraphQL, and MCP endpoints, along with WebSocket and terminal services (`WebsocketServer` [src/DexcaliburEngine.ts:40](), `TerminalServer` [src/DexcaliburEngine.ts:41]()).

```mermaid
graph TD
    A["CLI / Entrypoint"] -->|"new DexcaliburEngine()"| B["DexcaliburEngine"]
    B -->|"resolve DXC_HOME"| C["Config & Settings"]
    B -->|"connect()"| D["EngineDatabase"]
    B -->|"init()"| E["DeviceManager"]
    B -->|"init()"| F["InspectorManager"]
    B -->|"start()"| G["WebServer"]
    
    subgraph "Engine Boot Flow"
        C
        D
        E
        F
        G
    end
```
*Sources: [src/DexcaliburEngine.ts:126-160](), [src/database/EngineDatabase.ts:126-146]()*

---

## 2. Project Lifecycle & State Machine

Projects in Dexcalibur encapsulate an application target, its disassembly, static analysis models, runtime hook configurations, and auditing results. A project is represented by the `DexcaliburProject` class [src/DexcaliburProject.ts:41]() and its creation is driven by a `ProjectOrder` [src/project/ProjectOrder.ts:108]().

### Project Ingestion & Loading States
When a target application (such as an APK or binary package) is submitted, the engine processes it through the following lifecycle stages:
1. **Order Creation (`ProjectOrder`)**: Encapsulates target metadata, organization units, owner accounts, and configuration flags [src/project/ProjectOrder.ts:58-79]().
2. **Quota & Balance Verification**: The `ProjectScheduler` validates account credits and organization constraints [src/project/ProjectScheduler.ts:86-92]().
3. **Database Initialization (`ProjectDatabase`)**: Allocates a dedicated project database instance via `ProjectDatabase` to store node properties, Smali instructions, method models, and runtime events [src/database/EngineDatabase.ts:160]().
4. **Full Scan & Analysis Pipeline**: Dispatches package analyzers (`AndroidPackageAnalyzer`, `GenericPackageAnalyzer`) to extract metadata, classes, methods, fields, and disassemble bytecode into Dexcalibur's intermediate representation (DDVM).

```mermaid
graph TD
    A["ProjectOrder"] -->|"verifyBalance()"| B["ProjectScheduler"]
    B -->|"newProject()"| C["EngineNode / Slave"]
    C -->|"initProjectDatabase()"| D["ProjectDatabase"]
    D -->|"loadInputs()"| E["AndroidPackageAnalyzer"]
    E -->|"fullscan()"| F["DexcaliburProject Ready"]

    subgraph "Project Lifecycle"
        A
        B
        C
        D
        E
        F
    end
```
*Sources: [src/DexcaliburProject.ts:41](), [src/project/ProjectOrder.ts:108-140](), [src/project/ProjectScheduler.ts:86-140](), [src/database/EngineDatabase.ts:160]()*

---

## 3. Workspaces & Persistence Architecture

Dexcalibur splits its persistence model between engine-wide metadata and per-project isolated data stores:

* **Global Workspace (`~/.dexcalibur`)**: Stores global configuration files (`config.json`), user accounts, master/slave node registry, global assurance models, and logs. Managed via `EngineDatabase` [src/database/EngineDatabase.ts:126]().
* **Project Workspace**: Located within the workspace tree, each project maintains its own isolated database scope (`ProjectDatabase`) using prefixed database namespaces (`dxc_*`) [src/database/EngineDatabase.ts:105]() or file-backed storage for app resources (`app_files`) [src/database/EngineDatabase.ts:158]().

| Scope | Database Adapter | Key Collections / Entities | Purpose |
| :--- | :--- | :--- | :--- |
| **Engine Scope** | `EngineDatabase` [src/database/EngineDatabase.ts:126]() | `projects`, `devices`, `sessions`, `accounts`, `scans`, `reports` [src/database/EngineDatabase.ts:84-97]() | Manages global server state, user authentication, and multi-tenant nodes. |
| **Project Scope** | `ProjectDatabase` [src/database/EngineDatabase.ts:160]() | `hooks`, `app_files`, `runtime_events` [src/database/EngineDatabase.ts:156-158](), Code Models | Stores static analysis artifacts, smali representations, and active instrumentation sessions. |

*Sources: [src/database/EngineDatabase.ts:84-160]()*

---

## 4. Workflow Tracking & Progress Monitoring

As long-running operations—such as static code parsing, full scans, and automated security audits—execute, Dexcalibur tracks their progress using the `Workflow` class [src/Workflow.ts:89]().

### Workflow Implementation & Observables
* **INode & Auditable Base**: `Workflow` extends `Auditable` and implements `INode` [src/Workflow.ts:89](), allowing workflow states to be persisted directly into the engine database.
* **Reactive Streams**: Uses RxJS `Subject` instances (`msg$` for status messages and `update$` for property changes) to stream real-time telemetry to clients over WebSockets [src/Workflow.ts:164-166]().
* **Step Tracking**: Maintains an active step index (`activeStep`) [src/Workflow.ts:186](), progress bounds (`_b`), delta bounds (`_d`), and structured status messages (`StatusMessage[]`) [src/Workflow.ts:181]().

```mermaid
graph TD
    A["WorkflowExecution"] -->|"emit status"| B["Workflow.msg$"]
    A -->|"emit update"| C["Workflow.update$"]
    B -->|WebSocket| D["WebClient Terminal / UI"]
    C -->|WebSocket| E["Project Progress Bar"]

    subgraph "Workflow Event Flow"
        A
        B
        C
        D
        E
    end
```
*Sources: [src/Workflow.ts:89-186]()*, [src/WebServer.ts:35-89]*

---

## 5. Project Scheduling & Execution

Project creation and batch scans are regulated by the `ProjectScheduler` [src/project/ProjectScheduler.ts:43](), which acts as an intermediary between incoming `ProjectOrder` instructions and execution nodes (`EngineNode`).

### Scheduling Flow
1. **Order Ingestion**: `ProjectScheduler.newOrder()` receives a `ProjectOrder` and pushes it into the `_new$` reactive stream [src/project/ProjectScheduler.ts:105-107]().
2. **Quota Verification**: `verifyBalance()` evaluates organization limits and credit balances before advancing the order to the `_queued$` stream [src/project/ProjectScheduler.ts:86-92]().
3. **Slave Allocation**: `ProjectScheduler.newProject()` queries `EngineNodeManager` for a ready slave node matching the project UUID and organization unit [src/project/ProjectScheduler.ts:114-121](). If no node is available and quotas permit, a new worker node is spawned [src/project/ProjectScheduler.ts:126-131]().
4. **Execution / Queueing**: If the target node is idle, `node.startProject()` is invoked immediately; otherwise, the order is appended to the node's operation queue [src/project/ProjectScheduler.ts:133-139]().

```mermaid
graph TD
    A["ProjectOrder"] -->|"newOrder()"| B["ProjectScheduler._new$"]
    B -->|"verifyBalance()"| C["ProjectScheduler._queued$"]
    C -->|"newProject()"| D["EngineNodeManager.getReadySlave()"]
    D -->|Node Available| E["node.startProject()"]
    D -->|Node Busy| F["node.appendToQueue()"]

    subgraph "Scheduler Mechanics"
        A
        B
        C
        D
        E
        F
    end
```
*Sources: [src/project/ProjectScheduler.ts:43-140]()*

---

# Page: Distributed Engine Nodes & Project Management

# Distributed Engine Nodes & Project Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [package-lock.json](package-lock.json)
- [package.json](package.json)
- [src/IDexcaliburEngine.ts](src/IDexcaliburEngine.ts)
- [src/Workflow.ts](src/Workflow.ts)
- [src/audit/common/ScanScheduler.ts](src/audit/common/ScanScheduler.ts)
- [src/core/EngineNode.ts](src/core/EngineNode.ts)
- [src/core/EngineNodeManager.ts](src/core/EngineNodeManager.ts)
- [src/project/ProjectManager.ts](src/project/ProjectManager.ts)
- [src/project/ProjectOrder.ts](src/project/ProjectOrder.ts)
- [src/project/ProjectScheduler.ts](src/project/ProjectScheduler.ts)
- [src/remote/DexcaliburRemoteInstance.ts](src/remote/DexcaliburRemoteInstance.ts)
- [src/webapi/app.web.api.ts](src/webapi/app.web.api.ts)
- [src/webapi/node.web.api.ts](src/webapi/node.web.api.ts)
- [src/webapi/proj-mgt.web.api.ts](src/webapi/proj-mgt.web.api.ts)

</details>



## Purpose and Scope
This document details the distributed architecture, node lifecycle management, project orchestration, and scan scheduling mechanisms in Dexcalibur. It covers the interaction between master, slave, and controller modes via `EngineNode` [src/core/EngineNode.ts:229-235]() and `EngineNodeManager` [src/core/EngineNodeManager.ts:136](), project creation and lifecycle handling through `ProjectManager` [src/project/ProjectManager.ts:117-127](), and distributed scan execution managed by `ScanScheduler` [src/audit/common/ScanScheduler.ts:53-84]() and `ProjectOrder` [src/project/ProjectOrder.ts:108-108]().

---

## 1. Master, Slave & Controller Architectural Modes
Dexcalibur operates under multiple operational modes to scale analysis tasks across local processes or distributed remote infrastructure. The core coordination is handled by `EngineNodeManager`, which maintains routing tables, manages worker processes, and processes node heartbeats.

Master nodes coordinate incoming tasks, delegate jobs to slave nodes, and expose administrative HTTP webhooks for slave state registration. Slave nodes register back to the master using authentication keys and periodically report health checks through public web APIs defined in `NODE_MGR_WEB_API` [src/webapi/node.web.api.ts:30-30]().

### Master-Slave Registration and Webhook Data Flow
```mermaid
graph TD
    subgraph "Master Engine"
        ENM[EngineNodeManager] -->|Registers| A1[NODE_MGR_WEB_API]
        SS[ScanScheduler] -->|Dispatches Orders| ENM
    end
    subgraph "Slave Node / Worker"
        EN[EngineNode] -->|POST /webhook/register| A1
        EN -->|GET /webhook/state/:state| A1
        EN -->|POST /webhook/waiting_orders| A1
    end
    A1 -->|Updates State & Queue| ENM
```
*Sources: [src/core/EngineNodeManager.ts:136-222](), [src/webapi/node.web.api.ts:80-155]()*

---

## 2. EngineNode & EngineNodeManager Implementation
The execution of individual analysis nodes and remote instances is modeled via the `EngineNode` class and controlled globally by `EngineNodeManager`.

### Class Roles and Responsibilities
* **`EngineNode`** [src/core/EngineNode.ts:229-235](): Represents a running instance of `DexcaliburEngine`. It holds metadata regarding remote instances, process identifiers (`_pid`), ports (`httpPort`, `httpsPort`), node states (`NodeState`), active scan sessions (`activeScanSession`), and operation waiting queues (`waitingQueue`).
* **`EngineNodeManager`** [src/core/EngineNodeManager.ts:136](): Responsible for spawning slave nodes in separate processes, establishing secure communications, maintaining project-to-node routing tables, and processing worker states (`NodeState.IDLE`, `NodeState.BUSY`, `NodeState.STOPPED`, `NodeState.REGISTERED`) [src/core/EngineNodeManager.ts:106-122]().

Nodes register themselves using headers such as `EngineNodeManager.HEADER_NODE_UUID` and `EngineNodeManager.HEADER_NODE_HOST` [src/core/EngineNodeManager.ts:139-140](), allowing the master node to track capabilities and distribute loads.

Sources: [src/core/EngineNode.ts:176-210](), [src/core/EngineNodeManager.ts:136-222](), [src/webapi/node.web.api.ts:80-107]()

---

## 3. Project Management & Lifecycle (`ProjectManager`)
Project orchestration is centralized in the `ProjectManager` class [src/project/ProjectManager.ts:117-127](), which acts as an interface between user requests (`PROJECT_MGT_WEB_API`) [src/webapi/proj-mgt.web.api.ts:53-53]() and the underlying engine database (`EngineDatabase`).

### Project Creation and Workflows
Projects are initialized via different workflow types (`NewProjectWorkflowOptions`), categorized by `NewProjectFlowType` [src/project/ProjectManager.ts:64-69]():
* `SELECT`: Uses existing files on a remote path [src/project/ProjectManager.ts:81-84]().
* `UPLOAD`: Handles uploaded multi-part resources using `InputTemplate` configurations [src/project/ProjectManager.ts:91-95]().
* `DOWNLOAD`: Fetches packages from external URLs [src/project/ProjectManager.ts:97-100]().
* `FROMFS`: Loads local files directly from the filesystem [src/project/ProjectManager.ts:102-105]().

`ProjectManager` also provides automated maintenance routines, such as `_fix_projectInput_less_1_2()` [src/project/ProjectManager.ts:150-150](), which repairs legacy project input paths located in temporary folders rather than standard project workspaces.

### Project Lifecycle and Order Processing Flow
```mermaid
graph TD
    subgraph "API Layer"
        PMAPI[PROJECT_MGT_WEB_API] -->|POST /new or /list| PM[ProjectManager]
    end
    subgraph "Project Management"
        PM -->|Creates Workflow| WF[Workflow]
        PM -->|Loads Project| PRJ[DexcaliburProject]
        PRJ -->|Attaches Workspace| WS[DexcaliburWorkspace]
    end
    subgraph "Persistence"
        PRJ -->|Persists Data| EDB[EngineDatabase]
    end
```
*Sources: [src/project/ProjectManager.ts:117-140](), [src/webapi/proj-mgt.web.api.ts:55-90]()*

Sources: [src/project/ProjectManager.ts:64-127](), [src/webapi/proj-mgt.web.api.ts:53-121]()

---

## 4. Scan Scheduling & Project Orders
Automated binary audits and security scans are coordinated by `ScanScheduler` [src/audit/common/ScanScheduler.ts:53-84](), working in tandem with `ProjectOrder` [src/project/ProjectOrder.ts:108-108]() and `EngineNodeManager`.

### Balance Verification & Scan Execution
When a new scan order (`ScanOrder`) is submitted:
1. `ScanScheduler.verifyBalance()` [src/audit/common/ScanScheduler.ts:91-134]() checks if the organization unit (`OrganizationUnit`) has sufficient subscription credits or active plans (`BusinessPlanType.SUBSCRIPTION`) [src/audit/common/ScanScheduler.ts:110-116]() with the associated assurance model (`AssuranceModel`).
2. If validated, the order is queued via `_queued$` observables [src/audit/common/ScanScheduler.ts:81-84]().
3. `newStandaloneScan()` [src/audit/common/ScanScheduler.ts:153-156]() ensures the target `DexcaliburProject` is initialized, attaches its workspace, and dispatches the execution order to an available engine node or spawns a slave instance.

Sources: [src/audit/common/ScanScheduler.ts:53-193](), [src/project/ProjectOrder.ts:108-168]()

---

## 5. Remote Instances & Distributed Coordination
Remote scaling relies on decoupled engine processes communicating through HTTP and WebSocket channels. The master instance distributes incoming `Operation` objects (such as `OperationType.SCAN_ORDER` or `OperationType.NEW_PROJ`) [src/core/EngineNode.ts:106-113]() to waiting worker nodes. 

Through `EngineNodeClient` and custom WebSocket sessions, terminal services and hook managers proxy live data streams across distributed nodes, ensuring transparent execution regardless of whether the target project resides on the master engine or a dedicated slave node.

Sources: [src/core/EngineNode.ts:55-128](), [src/core/EngineNodeManager.ts:82-101]()

---

# Page: Event Bus, Logging & Error Handling

# Event Bus, Logging & Error Handling

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [connectors/inmemory/InMemoryMerlinBackend.ts](connectors/inmemory/InMemoryMerlinBackend.ts)
- [dexcalibur.ts](dexcalibur.ts)
- [src/Bus.ts](src/Bus.ts)
- [src/DexcaliburWorkspace.ts](src/DexcaliburWorkspace.ts)
- [src/Logger.ts](src/Logger.ts)
- [src/Utils.ts](src/Utils.ts)
- [src/WebsocketServer.ts](src/WebsocketServer.ts)
- [src/errors/AnalyzerException.ts](src/errors/AnalyzerException.ts)
- [src/errors/DataSourceException.ts](src/errors/DataSourceException.ts)
- [src/errors/FuzzerException.ts](src/errors/FuzzerException.ts)
- [src/errors/HookManagerException.ts](src/errors/HookManagerException.ts)
- [src/errors/MonitoredError.ts](src/errors/MonitoredError.ts)
- [src/errors/NativeHookBuilderException.ts](src/errors/NativeHookBuilderException.ts)
- [src/errors/PlatformManagerException.ts](src/errors/PlatformManagerException.ts)
- [src/platform/PlatformManager.ts](src/platform/PlatformManager.ts)
- [src/webserver/www/README.md](src/webserver/www/README.md)
- [tsconfig.test.json](tsconfig.test.json)

</details>



## Purpose and Scope
This section details the core architectural mechanisms powering asynchronous event distribution, structured multi-target logging, and the centralized error handling hierarchy in Dexcalibur. The event bus (`Bus`) provides a pub-sub model integrated with RxJS for component decoupling; the logging infrastructure (`Logger`) supports production console/file outputs and testing assertions; and the exception hierarchy centers around `MonitoredError` to categorize component failures with structured error codes and security zones.

---

## 1. Event Bus Subsystem (`Bus` & `BusEvent`)

The event bus architecture revolves around `Bus`, `BusSubscriber`, and `BusBroadcaster` classes defined in `src/Bus.ts`. It allows Dexcalibur components (such as projects, analyzers, and hook managers) to emit, filter, and react to runtime events asynchronously.

### Core Components
- **`Bus`**: Manages event subscribers, broadcast handlers, and per-event prevention lists for a given project context (`src/Bus.ts:154-183`).
- **`BusSubscriber`**: Wraps a target handler function (`BusEventHandler`), providing automatic try-catch error boundary wrapping (`src/Bus.ts:53-67`), prevention toggles (`src/Bus.ts:87-108`), and RxJS mapping utilities (`src/Bus.ts:127-131`).
- **`BusBroadcaster`**: Interface implemented by components that broadcast events across the bus (`src/Bus.ts:42-45`).
- **RxJS Integration (`BusState`)**: Underlying subjects (`Subject<BusEvent<T>>`) manage reactive streams per event category (`src/Bus.ts:140-144`).

```mermaid
graph TD
    subgraph "Code Entity Space"
        BB["BusBroadcaster"] -->|calls broadcastEvent| B["Bus"]
        B -->|notifies| BS["BusSubscriber"]
        BS -->|executes| BE["BusEventHandler"]
        B -->|uses RxJS Subject| Sub["Subject<BusEvent<T>>"]
    end
    subgraph "Natural Language Space"
        E["Project Event Publisher"] -->|Emits| BusSys["Event Bus"]
        BusSys -->|Dispatches| SubList["Subscriber List"]
    end
    
    style BB stroke:#000,stroke-width:1px
    style B stroke:#000,stroke-width:1px
    style BS stroke:#000,stroke-width:1px
    style Sub stroke:#000,stroke-width:1px
```
*Sources: [src/Bus.ts:42-144]()*

### Event Flow & Prevention Logic
Events can be globally or selectively prevented on the bus using `prevent(eventName)` and `unprevent(eventName)` (`src/Bus.ts:199-220`). When a `BusSubscriber` executes, it guards execution against disabled states (`isPrevented()`) and traps execution exceptions to prevent unhandled rejections from crashing the engine worker thread (`src/Bus.ts:58-66`, `117-121`).

---

## 2. Logging Infrastructure (`Logger` Implementations)

Dexcalibur features an environment-aware logging subsystem that avoids circular dependencies by isolating logging definitions in `src/Logger.ts`. 

### Logger Interface & Implementations
The `Logger` interface defines standard logging operations supporting prefixed outputs and log levels (`src/Logger.ts:88-105`):
- **`ProdLogger`**: Production implementation that outputs formatted, colored strings via `chalk` to standard output or appends to a log file specified by `process.env.DXC_LOG_PATH` (`src/Logger.ts:40-48`, `209-250`).
- **`TestLogger`**: Test-oriented implementation that caches log entries (`TestMessage[]`) to allow automated assertions via `.expect()` during unit testing (`src/Logger.ts:108-203`).

```mermaid
graph TD
    subgraph "Code Entity Space"
        I["Logger"] -->|implemented by| PL["ProdLogger"]
        I -->|implemented by| TL["TestLogger"]
        PL -->|prints via chalk & file| Print["PRINT()"]
        TL -->|caches messages| Cache["TestMessage[]"]
    end
    subgraph "Natural Language Space"
        App["Dexcalibur Runtime"] -->|Logs Messages| LogInterface["Logger Interface"]
        LogInterface -->|Console/File| ProdMode["Production Output"]
        LogInterface -->|Assertions| TestMode["Test Verification"]
    end

    style I stroke:#000,stroke-width:1px
    style PL stroke:#000,stroke-width:1px
    style TL stroke:#000,stroke-width:1px
```
*Sources: [src/Logger.ts:40-250]()*

### Message Types and Action Control
Logging functions return `LoggerAction` entities (such as process exit commands) to facilitate chained execution flows (`src/Logger.ts:52-66`). The `MessageType` enum categorizes messages into errors, info, debug, warnings, and raw outputs (`src/Logger.ts:58-66`).

---

## 3. Exception Hierarchy (`MonitoredError` & Subclasses)

All domain-specific errors inherit from `MonitoredError`, which extends the native JavaScript `Error` class (`src/errors/MonitoredError.ts:79-97`). This hierarchy ensures errors carry structured telemetry, error codes, component identifiers (`cmp`), and security classification zones (`_zone`).

### `MonitoredError` Class Structure
| Property | Type | Description |
| :--- | :--- | :--- |
| `cmp` | `string` | The subsystem or component throwing the error (`src/errors/MonitoredError.ts:87`). |
| `code` | `number` | Numeric error code referencing the `ErrorCode` catalog (`src/errors/MonitoredError.ts:88`). |
| `extra` | `any` | Optional contextual payload or diagnostic object (`src/errors/MonitoredError.ts:89`). |
| `_zone` | `SecurityZone` | Security boundary classification (defaults to `SecurityZone.PUBLIC`) (`src/errors/MonitoredError.ts:90`). |

*Sources: [src/errors/MonitoredError.ts:79-129]*

### Error Code Catalog
The `ErrorCode` enumeration segments error numbering spaces across all major engine subsystems (`src/errors/MonitoredError.ts:24-76`):
- `GENERIC`: `1000`
- `DEVICE_MANAGER`: `10000`
- `BRIDGE`: `11000`
- `AUDIT_MANAGER`: `12000`
- `PARSER`: `40000`
- `PROJECT`: `50000`
- `ANALYZER`: `60000`
- `HOOK`: `70000`
- `INSPECTOR`: `81000`
- `SECURITY`: `90000`
- `SETTINGS`: `95000`

### Specialized Subclasses
Specific modules extend `MonitoredError` with static factory methods for consistent error instantiation:
- **`AnalyzerException`**: Handles static analysis, Dalvik/Smali parsing, and APK/native extraction failures (`src/errors/AnalyzerException.ts:38-77`).
- **`HookManagerException`**: Manages Frida script compilation errors, missing hook sessions, and syntax failures (`src/errors/HookManagerException.ts:32-87`).
- **`PlatformManagerException`**: Captures missing OS kernels, unsupported device platforms, and stub initialization failures (`src/errors/PlatformManagerException.ts:24-43`).

```mermaid
graph TD
    subgraph "Code Entity Space"
        Err["Error (Native)"] --> ME["MonitoredError"]
        ME --> AE["AnalyzerException"]
        ME --> HE["HookManagerException"]
        ME --> PE["PlatformManagerException"]
        ME --> Other["Other Subclass Exceptions"]
        ME --> EC["ErrorCode Enum"]
    end
    subgraph "Natural Language Space"
        CoreErr["Base Exception"] -->|Extended by| SubExceptions["Subsystem Exceptions"]
        SubExceptions -->|Categorized by| Codes["Error Code Catalog"]
    end

    style ME stroke:#000,stroke-width:1px
    style AE stroke:#000,stroke-width:1px
    style HE stroke:#000,stroke-width:1px
    style PE stroke:#000,stroke-width:1px
```
*Sources: [src/errors/MonitoredError.ts:24-129](), [src/errors/AnalyzerException.ts:38-77](), [src/errors/HookManagerException.ts:32-87](), [src/errors/PlatformManagerException.ts:24-43]()*

---

# Page: Static Analysis Subsystem

# Static Analysis Subsystem

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [inspectors/AndroidPermissions/main.ts](inspectors/AndroidPermissions/main.ts)
- [inspectors/PermissionAnalyzer/main.ts](inspectors/PermissionAnalyzer/main.ts)
- [inspectors/SecurityRating/main.ts](inspectors/SecurityRating/main.ts)
- [src/Analyzer.ts](src/Analyzer.ts)
- [src/AnalyzerDatabase.ts](src/AnalyzerDatabase.ts)
- [src/ApkPackagePatcher.ts](src/ApkPackagePatcher.ts)
- [src/BusEvent.ts](src/BusEvent.ts)
- [src/DataAnalyzer.ts](src/DataAnalyzer.ts)
- [src/DataLocation.ts](src/DataLocation.ts)
- [src/MagicHelper.ts](src/MagicHelper.ts)
- [src/ModelResource.ts](src/ModelResource.ts)
- [src/SearchAPI.ts](src/SearchAPI.ts)
- [src/analyzer/ProjectInput.ts](src/analyzer/ProjectInput.ts)
- [src/analyzer/StringAnalyzer.ts](src/analyzer/StringAnalyzer.ts)
- [src/android/AndroidAppAnalyzer.ts](src/android/AndroidAppAnalyzer.ts)
- [src/android/analyzer/AndroidDataAnalyzer.ts](src/android/analyzer/AndroidDataAnalyzer.ts)
- [src/android/analyzer/AndroidPackageAnalyzer.ts](src/android/analyzer/AndroidPackageAnalyzer.ts)
- [src/database/ProjectDatabase.ts](src/database/ProjectDatabase.ts)
- [src/formats/identifier/FileFormatDetector.ts](src/formats/identifier/FileFormatDetector.ts)
- [src/tags/TagManager.ts](src/tags/TagManager.ts)
- [src/tags/common/TagPresets.ts](src/tags/common/TagPresets.ts)

</details>



## Purpose and Scope

The Static Analysis Subsystem serves as the core static processing pipeline for Dexcalibur. It handles raw inputs, detects file formats, parses bytecode and binary structures, constructs an in-memory object model, and executes platform-specific analyzers for Android, iOS, and native binaries. Finally, it indexes all artifacts into a searchable database using the Merlin query engine and `SearchAPI`. 

This is a parent page providing a high-level overview of the static analysis architecture. For deep technical details, consult the linked child sections.

---

## Analysis Pipeline Overview

The static analysis pipeline begins when project inputs are ingested, categorized, and passed through format detectors (`FileFormatDetector`) and dedicated analysis units (`DataAnalyzer`, `AndroidAppAnalyzer`, `NativeAnalyzer`).

Title: Static Analysis Pipeline Flow
```mermaid
graph TD
  PI["ProjectInput (src/analyzer/ProjectInput.ts)"] --> DA["DataAnalyzer (src/DataAnalyzer.ts)"]
  DA --> FFD["FileFormatDetector (src/formats/identifier/FileFormatDetector.ts)"]
  DA --> AAA["AndroidAppAnalyzer (src/android/AndroidAppAnalyzer.ts)"]
  DA --> NA["NativeAnalyzer (src/NativeAnalyzer.ts)"]
  AAA --> ADB["AnalyzerDatabase (src/AnalyzerDatabase.ts)"]
  NA --> ADB
  ADB --> SRV["ResolverV2 (src/Analyzer.ts)"]
```
Sources: `[src/analyzer/ProjectInput.ts:33-207](), [src/DataAnalyzer.ts:69-120](), [src/android/AndroidAppAnalyzer.ts:85-117](), [src/AnalyzerDatabase.ts:45-144](), [src/Analyzer.ts:98-189]()`

---

## 3.1 Code Model & Smali/Dalvik Representation

Dexcalibur maintains a comprehensive object model for Dalvik bytecode, Java structures, and generic code constructs. Classes, methods, fields, and instructions are represented by core model classes such as `ModelClass`, `ModelMethod`, `ModelField`, and `ModelInstruction`. Smali parsing utilities construct these nodes directly from disassembled text, while type systems manage basic and object types.

For details, see [Code Model & Smali/Dalvik Representation](#3.1).

Sources: `[src/Analyzer.ts:31-56](), [src/AnalyzerDatabase.ts:35-43]()`

---

## 3.2 Analyzers & Resolver

Symbol resolution and artifact linkage are handled by analyzers like `ResolverV2`, `DataAnalyzer`, and `StringAnalyzer`. `ResolverV2` resolves inherited fields and methods, manages missing or missing-implementation classes, and ties references together across packages. `DataAnalyzer` orchestrates file-level scanning, data scopes (`DataScope`), and security zones.

For details, see [Analyzers & Resolver](#3.2).

Sources: `[src/Analyzer.ts:98-189](), [src/DataAnalyzer.ts:69-194]()`

---

## 3.3 Android Application Analysis

Android-specific application analysis covers APK ingestion, manifest parsing (`AndroidManifest`), resource extraction (`ModelResource`), and analysis of Android components (Activities, Services, Broadcast Receivers, Content Providers). It integrates with package analyzers (`AndroidPackageAnalyzer`) and helper tools to inspect app metadata, permissions (`ModelPermission`), and icons.

For details, see [Android Application Analysis](#3.3).

Sources: `[src/android/AndroidAppAnalyzer.ts:85-117](), [src/android/analyzer/AndroidPackageAnalyzer.ts:72-122](), [src/ModelResource.ts:58-134]()`

---

## 3.4 Native, iOS & Binary Format Analysis

Beyond Dalvik bytecode, Dexcalibur handles native ELF, Mach-O binaries, raw blobs, and platform-specific assets through `NativeAnalyzer` and format parsers. It models functions, sections, and memory layouts, supporting cross-platform binaries and iOS app structures.

For details, see [Native, iOS & Binary Format Analysis](#3.4).

Sources: `[src/Analyzer.ts:47-49]()`

---

## 3.5 Search: Merlin Engine

Querying the rich object database is facilitated by the `SearchAPI` and the Merlin search engine. `SearchAPISelector` provides indexed access to packages, classes, methods, fields, and syscalls, while the Merlin domain-specific language (DSL) allows complex rule-based matching across project data.

Title: Search API and Finder Architecture
```mermaid
graph TD
  SAI["SearchAPI (src/SearchAPI.ts)"] --> SAS["SearchAPISelector (src/SearchAPI.ts)"]
  SAI --> FIN["Finder (src/search/Finder.ts)"]
  SAS --> ADB["AnalyzerDatabase (src/AnalyzerDatabase.ts)"]
  FIN --> ADB
  ADB --> MC["ModelClass (src/ModelClass.ts)"]
  ADB --> MM["ModelMethod (src/ModelMethod.ts)"]
```
Sources: `[src/SearchAPI.ts:76-222](), [src/AnalyzerDatabase.ts:45-144]()`

For details, see [Search: Merlin Engine](#3.5).

---

# Page: Code Model & Smali/Dalvik Representation

# Code Model & Smali/Dalvik Representation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/AccessFlags.ts](src/AccessFlags.ts)
- [src/AnalysisHelper.ts](src/AnalysisHelper.ts)
- [src/Configuration.ts](src/Configuration.ts)
- [src/DalvikInstructionFormat.ts](src/DalvikInstructionFormat.ts)
- [src/DexcaliburVM.ts](src/DexcaliburVM.ts)
- [src/JavaScriptHelper.ts](src/JavaScriptHelper.ts)
- [src/LineLocalized.ts](src/LineLocalized.ts)
- [src/ModelBasicBlock.ts](src/ModelBasicBlock.ts)
- [src/ModelClass.ts](src/ModelClass.ts)
- [src/ModelField.ts](src/ModelField.ts)
- [src/ModelInstruction.ts](src/ModelInstruction.ts)
- [src/ModelMethod.ts](src/ModelMethod.ts)
- [src/ModelPackage.ts](src/ModelPackage.ts)
- [src/ModelReference.ts](src/ModelReference.ts)
- [src/ModelSavable.ts](src/ModelSavable.ts)
- [src/ModelType.ts](src/ModelType.ts)
- [src/Opcode.ts](src/Opcode.ts)
- [src/OpcodeSmaliParser.ts](src/OpcodeSmaliParser.ts)
- [src/Simplifier.ts](src/Simplifier.ts)
- [src/SmaliParser.ts](src/SmaliParser.ts)
- [src/android/AndroidTypes.ts](src/android/AndroidTypes.ts)
- [src/android/DDVM_MethodArea.ts](src/android/DDVM_MethodArea.ts)
- [src/android/DDVM_PseudoCodeMaker.ts](src/android/DDVM_PseudoCodeMaker.ts)
- [src/android/DDVM_Symbol.ts](src/android/DDVM_Symbol.ts)
- [src/android/DDVM_SymbolTable.ts](src/android/DDVM_SymbolTable.ts)
- [src/android/DDVM_TypeHelper.ts](src/android/DDVM_TypeHelper.ts)
- [src/android/DDVM_Types.ts](src/android/DDVM_Types.ts)
- [src/android/DexcaliburDVM.ts](src/android/DexcaliburDVM.ts)
- [src/core/Endianness.ts](src/core/Endianness.ts)
- [src/errors/NativeAnalyzerException.ts](src/errors/NativeAnalyzerException.ts)
- [src/errors/SearchEngineException.ts](src/errors/SearchEngineException.ts)
- [src/formats/DataFormatManager.ts](src/formats/DataFormatManager.ts)
- [src/formats/FormatSignature.ts](src/formats/FormatSignature.ts)
- [src/processors/core/Register.ts](src/processors/core/Register.ts)
- [src/types/DataType.ts](src/types/DataType.ts)
- [src/types/TypeManager.ts](src/types/TypeManager.ts)

</details>



This page details the static code model, Smali parsing subsystem, opcode definitions, instruction formats, and the lightweight Dexcalibur Dalvik Virtual Machine (`DexcaliburDVM`) pseudo-code generation pipeline. Dexcalibur abstracts Android bytecode into an object-oriented universal AST representation to facilitate static analysis, cross-referencing, and runtime instrumentation.

---

## 1. Universal Code Model

Dexcalibur models target applications using a hierarchical graph of entities. Classes, methods, fields, and instructions extend the core savable and persistent ORM node types.

### Classes, Methods, Fields, and Instructions

*   **`ModelClass`**: Represents a Java/Dalvik class or interface. It tracks fields (`ModelClass:139-142`()), methods (`ModelClass:132-136`()), modifiers (`ModelClass:116`), inheritance supers (`ModelClass:123`), and enclosing relationships (`ModelClass:154`). Defined in `[src/ModelClass.ts:89-186]()`.
*   **`ModelMethod`**: Represents an individual method definition containing basic blocks (`ModelMethod:113`), argument lists (`ModelMethod:111`), return type (`ModelMethod:112`), local variable counts (`ModelMethod:127`), and runtime signatures (`ModelMethod:143-146`). Defined in `[src/ModelMethod.ts:96-170]().`
*   **`ModelField`**: Represents a class field with data types, modifiers, and cross-references for getters and setters (`ModelField:75-77`). Defined in `[src/ModelField.ts:52-84]()`.
*   **`ModelInstruction`**: Represents a single bytecode instruction carrying an opcode definition (`ModelInstruction:72`), operands (`ModelInstruction:87`), line numbers (`ModelInstruction:93`), and byte offsets (`ModelInstruction:90`). Defined in `[src/ModelInstruction.ts:60-94]()`.

```mermaid
graph TD
    sub5["Natural Language Space"]
    sub5_class["Java Class Entity"] -->|"maps to"| code_class["ModelClass<br>[src/ModelClass.ts:89-186]()"]
    sub5_meth["Method Definition"] -->|"maps to"| code_meth["ModelMethod<br>[src/ModelMethod.ts:96-170]()"]
    sub5_field["Class Field"] -->|"maps to"| code_field["ModelField<br>[src/ModelField.ts:52-84]()"]
    sub5_instr["Bytecode Instruction"] -->|"maps to"| code_instr["ModelInstruction<br>[src/ModelInstruction.ts:60-94]()"]

    code_class -->|"contains"| code_meth
    code_class -->|"contains"| code_field
    code_meth -->|"executes"| code_instr
```
**Sources:** `[src/ModelClass.ts:89-186]()`, `[src/ModelMethod.ts:96-170]()`, `[src/ModelField.ts:52-84]()`, `[src/ModelInstruction.ts:60-94]()`

---

## 2. Opcodes & Dalvik Instruction Formats

Bytecode opcodes are cataloged in a global dictionary where each entry implements `ElixirOpcodeDefinition` [src/Opcode.ts:47-73](). Instruction formats dictate how raw Smali/Dalvik strings are parsed into structured operands.

### Instruction Parsing Functions

The `DalvikInstructionFormat` class provides static parsers for different instruction layouts:
*   `DalvikInstructionFormat.move()`: Parses move instructions with register pairs `[src/DalvikInstructionFormat.ts:36-44]()`.
*   `DalvikInstructionFormat.format21c()`: Parses 21c format instructions containing single registers and type/string references `[src/DalvikInstructionFormat.ts:96-121]()`.
*   `DalvikInstructionFormat.invoke()`: Parses method invocation opcodes (`invoke-virtual`, `invoke-static`, etc.) extracting multi-register arguments and method signatures `[src/DalvikInstructionFormat.ts:165-186]()`.

```mermaid
graph TD
    sub6["Natural Language Space"]
    sub6_raw["Raw Smali Bytecode Line"] -->|"parsed by"| code_fmt["DalvikInstructionFormat<br>[src/DalvikInstructionFormat.ts:34-38]()"]
    code_fmt -->|"extracts opcode"| code_op["OPCODE Dictionary<br>[src/Opcode.ts:77-88]()"]
    code_fmt -->|"populates operands"| code_instr["ModelInstruction<br>[src/ModelInstruction.ts:60-94]()"]
```
**Sources:** `[src/Opcode.ts:47-88]()`, `[src/DalvikInstructionFormat.ts:34-186]()`

---

## 3. Smali Parsing Subsystem

The static analysis pipeline utilizes `SmaliParser` to ingest disassembled Smali source files. 

### Parsing Workflow

`SmaliParser` (`[src/SmaliParser.ts:87-123]()`) reads input files line by line, identifies class declarations, annotations, fields, and method scopes. It delegates opcode parsing to `OpcodeSmaliParser` (`[src/OpcodeSmaliParser.ts:44-68]()`), which maps tokenized strings to internal type representations (`ModelObjectType`, `ModelBasicType`) and extracts method signatures (`[src/OpcodeSmaliParser.ts:129-150]()`).

```mermaid
graph TD
    sub7["Natural Language Space"]
    sub7_file["Smali Source File"] -->|"streamed into"| parser_smali["SmaliParser<br>[src/SmaliParser.ts:87-123]()"]
    parser_smali -->|"delegates tokens"| parser_opcode["OpcodeSmaliParser<br>[src/OpcodeSmaliParser.ts:44-68]()"]
    parser_opcode -->|"resolves types"| model_type["ModelObjectType / ModelBasicType<br>[src/OpcodeSmaliParser.ts:96-126]()"]
```
**Sources:** `[src/SmaliParser.ts:87-123]()`, `[src/OpcodeSmaliParser.ts:44-126]()`

---

## 4. DexcaliburDVM Pseudo-Code & Emulation Engine

Dexcalibur includes a lightweight execution engine (`DexcaliburDVM`) capable of performing partial evaluation, constant propagation, and pseudo-code generation.

### Execution & Pseudo-Code Components

*   **`DexcaliburDVM`**: Manages the virtual machine state, including the call stack (`DDVM_StackMemory`), heap area (`DDVM_HeapArea`), method area (`DDVM_MethodArea`), and symbol tables (`[src/android/DexcaliburDVM.ts:106-154]()`).
*   **`DDVM_PseudoCodeMaker`**: Translates executed instructions and register states into readable Java-like pseudo-code statements via methods such as `writeInvoke` (`[src/android/DDVM_PseudoCodeMaker.ts:101-163]()`).
*   **`Simplifier`**: Orchestrates VM runs to propagate concrete values, eliminate dead control-flow branches, and generate optimized representations (`[src/Simplifier.ts:49-86]()`).

```mermaid
graph TD
    sub8["Natural Language Space"]
    sub8_req["Method Simplification Request"] -->|"invokes"| code_simp["Simplifier<br>[src/Simplifier.ts:49-86]()"]
    code_simp -->|"drives vm"| code_dvm["DexcaliburDVM<br>[src/android/DexcaliburDVM.ts:106-154]()"]
    code_dvm -->|"generates code via"| code_pcmaker["DDVM_PseudoCodeMaker<br>[src/android/DDVM_PseudoCodeMaker.ts:38-58]()"]
    code_pcmaker -->|"produces output"| code_output["Optimized Pseudo-Code"]
```
**Sources:** `[src/android/DexcaliburDVM.ts:106-154]()`, `[src/android/DDVM_PseudoCodeMaker.ts:38-163]()`, `[src/Simplifier.ts:49-86]()`

---

# Page: Analyzers & Resolver

# Analyzers & Resolver

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [inspectors/AndroidPermissions/main.ts](inspectors/AndroidPermissions/main.ts)
- [inspectors/PermissionAnalyzer/main.ts](inspectors/PermissionAnalyzer/main.ts)
- [inspectors/SecurityRating/main.ts](inspectors/SecurityRating/main.ts)
- [src/Analyzer.ts](src/Analyzer.ts)
- [src/AnalyzerDatabase.ts](src/AnalyzerDatabase.ts)
- [src/ApkPackagePatcher.ts](src/ApkPackagePatcher.ts)
- [src/BusEvent.ts](src/BusEvent.ts)
- [src/DataAnalyzer.ts](src/DataAnalyzer.ts)
- [src/DataLocation.ts](src/DataLocation.ts)
- [src/DataScope.ts](src/DataScope.ts)
- [src/MagicHelper.ts](src/MagicHelper.ts)
- [src/ModelResource.ts](src/ModelResource.ts)
- [src/SearchAPI.ts](src/SearchAPI.ts)
- [src/analyzer/ProjectInput.ts](src/analyzer/ProjectInput.ts)
- [src/analyzer/StringAnalyzer.ts](src/analyzer/StringAnalyzer.ts)
- [src/android/AndroidAppAnalyzer.ts](src/android/AndroidAppAnalyzer.ts)
- [src/android/analyzer/AndroidDataAnalyzer.ts](src/android/analyzer/AndroidDataAnalyzer.ts)
- [src/android/analyzer/AndroidPackageAnalyzer.ts](src/android/analyzer/AndroidPackageAnalyzer.ts)
- [src/database/ProjectDatabase.ts](src/database/ProjectDatabase.ts)
- [src/formats/identifier/FileFormatDetector.ts](src/formats/identifier/FileFormatDetector.ts)
- [src/tags/TagManager.ts](src/tags/TagManager.ts)
- [src/tags/common/TagPresets.ts](src/tags/common/TagPresets.ts)
- [src/webapi/tag.web.api.ts](src/webapi/tag.web.api.ts)

</details>



## Purpose and Scope
This page covers the core static analysis resolution and data handling mechanics within Dexcalibur. Specifically, it details symbol resolution via `ResolverV2`, raw input tracking through `ProjectInput` and `DataAnalyzer`, workspace boundary modeling via `DataScope`, string inspection (`StringAnalyzer`), and metadata classification using `TagManager` and preset tag catalogs. These subsystems work together to ingest, normalize, and resolve code entities and assets during project initialization and scanning.

Sources: [src/Analyzer.ts:98-189](), [src/DataAnalyzer.ts:69-194](), [src/analyzer/ProjectInput.ts:33-207](), [src/DataScope.ts:43-143](), [src/tags/TagManager.ts:53-105]()

---

## 1. Symbol Resolution and `ResolverV2`

Dexcalibur uses `ResolverV2` inside `src/Analyzer.ts` to link symbol references (`ModelMethodReference`, `ModelFieldReference`) to actual definitions within the project database or to generate stubbed representations when symbols are missing or obfuscated.

### Core Resolution Routines
- `resolveInheritedField(pFieldRef, pParentClass)`: Recursively traverses class inheritance hierarchies to locate field declarations, handling `PRIVATE` modifiers and missing tags [src/Analyzer.ts:114-133]().
- `resolveInheritedMethod(pMethodRef, pParentClass)`: Recursively resolves inherited method definitions across superclasses and interfaces [src/Analyzer.ts:137-156]().
- `createMissingClass(pFqcn, pAnalyzerDB, pAlwaysTag)`: Instantiates a stubbed `ModelClass` for unresolved fully-qualified class names (FQCN), tags it with `global.missing`, registers it in the analyzer database, and broadcasts a `model.class.new.missing` event [src/Analyzer.ts:164-189]().

```mermaid
graph TD
    subgraph NaturalLanguageSpace["Resolution Logic (Natural Language)"]
        A["Field or Method Reference Lookup"] --> B["Check Parent Class Chain"]
        B --> C{"Found in Class?"}
        C -- "Yes" --> D["Return Resolved Entity"]
        C -- "No" --> E["Create Stubbed Missing Class"]
    end

    subgraph CodeEntitySpace["Code Implementation Space"]
        RC["ResolverV2"] --> IF["resolveInheritedField"]
        RC --> IM["resolveInheritedMethod"]
        RC --> CM["createMissingClass"]
        CM --> SP["SmaliParser.class"]
        CM --> DB["AnalyzerDatabase.classes"]
    end

    A --- RC
    B --- IF
    D --- IM
    E --- CM

    classDef default fill:none,stroke:#000,stroke-width:1px;
```
*Diagram 1: Symbol resolution bridging natural concepts to `ResolverV2`.*

Sources: [src/Analyzer.ts:98-189]()

---

## 2. Data Analyzer & Scopes (`DataAnalyzer`)

The `DataAnalyzer` class (`src/DataAnalyzer.ts`) manages raw data files, directory scopes, and file format detection during a project's scan workflow.

### Key Components & Data Flow
- **Format Detection**: Integrates `FileFormatDetector` and `BinwalkHelper` to analyze file magic bytes and structure [src/DataAnalyzer.ts:80-84]().
- **Data Scopes**: Manages directories and storage scopes (`DataScope`) via `updatePresetsDataScopes()` [src/DataAnalyzer.ts:151-194](). Preset scopes include:
  - `bin`: Package or APK binaries directory [src/DataAnalyzer.ts:173-177]().
  - `app`: Application working directory (`appdataDir`) [src/DataAnalyzer.ts:178-181]().
  - `dev`: Device storage location [src/DataAnalyzer.ts:182-185]().
  - `dbf`: Dynamic buffer runtime files [src/DataAnalyzer.ts:186-189]().
  - `bcf`: Dynamic bytecode runtime directory [src/DataAnalyzer.ts:190-193]().

```mermaid
graph TD
    subgraph NaturalLanguageSpace["Data Analysis Pipeline"]
        DA["Project Raw Data Initialization"] --> DS["Register Default Data Scopes"]
        DS --> DT["Detect File Formats / Magic Bytes"]
    end

    subgraph CodeEntitySpace["Code Implementation Space"]
        DAD["DataAnalyzer"] --> UDS["updatePresetsDataScopes"]
        DAD --> FFD["FileFormatDetector"]
        UDS --> DSC["DataScope"]
        DSC --> PDB["ProjectDatabase"]
    end

    DA --- DAD
    DS --- UDS
    DT --- FFD

    classDef default fill:none,stroke:#000,stroke-width:1px;
```
*Diagram 2: Data Analyzer initialization and scope mapping.*

Sources: [src/DataAnalyzer.ts:69-194](), [src/DataScope.ts:43-143]()

---

## 3. Project Inputs (`ProjectInput`)

Project inputs represent entry files, folders, or buffers supplied to an analysis run. Defined in `src/analyzer/ProjectInput.ts`, `ProjectInput` tracks where assets originate and how they are parsed.

### Properties & Enumerations
- **`ProjectInputType`**: `REGULAR_FILE`, `BUFFER`, `FOLDER` [src/analyzer/ProjectInput.ts:33-37]().
- **`ProjectInputLocation`**: `DEVICE`, `REMOTE`, `LOCAL`, `DB_UPL`, `DB_PRJ` [src/analyzer/ProjectInput.ts:39-45]().
- **`ProjectInputPurpose`**: `MAIN`, `EXTRA` [src/analyzer/ProjectInput.ts:47-50]().
- **Serialization**: Supports conversion to and from JSON objects via `toJsonObject(pZone)` and `fromJsonObject(pJson)` with security zone filtering [src/analyzer/ProjectInput.ts:178-206]().

Sources: [src/analyzer/ProjectInput.ts:33-207]()

---

## 4. String Analysis (`StringAnalyzer`)

The `StringAnalyzer` scans code blocks and data resources for embedded strings, URIs, cryptographic keys, and encoded payload signatures. It collaborates with tag categories such as `encoded`, `network.uri`, and `crypto.hash` to categorize discovered string constants.

Sources: [src/analyzer/StringAnalyzer.ts](), [src/tags/common/TagPresets.ts:25-95]()

---

## 5. Tagging Subsystem (`TagManager`)

Dexcalibur uses an in-memory and database-backed tagging framework managed by `TagManager` (`src/tags/TagManager.ts`) and structured by preset categories (`src/tags/common/TagPresets.ts`).

### Preset Tag Categories
- `global`: General purpose states (`global.missing`) [src/tags/common/TagPresets.ts:26]()
- `data.type`, `data.hash`, `crypto.hash`: Data payload classification [src/tags/common/TagPresets.ts:27-30]()
- `code.native`, `code.dalvik`, `code.call`: Bytecode and native execution markers [src/tags/common/TagPresets.ts:35-39]()
- `ui.cmp`, `ui.role`: User interface components and accessibility roles [src/tags/common/TagPresets.ts:63-64]()

### Tag Web API
The tag subsystem exposes REST endpoints via `TAG_MGT_WEB_API` (`src/webapi/tag.web.api.ts`) to query categories (`GET /categories`), create category definitions (`POST /categories`), search cached tags (`GET /tags?filter=...`), and update individual tag properties [src/webapi/tag.web.api.ts:36-189]().

Sources: [src/tags/TagManager.ts:53-105](), [src/tags/common/TagPresets.ts:25-95](), [src/webapi/tag.web.api.ts:34-123]()

---

# Page: Android Application Analysis

# Android Application Analysis

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/CryptoUtils.ts](src/CryptoUtils.ts)
- [src/NativeAnalyzerProfile.ts](src/NativeAnalyzerProfile.ts)
- [src/Uploader.ts](src/Uploader.ts)
- [src/analyzer/NativeAnalyzerCommands.ts](src/analyzer/NativeAnalyzerCommands.ts)
- [src/android/AndroidActivity.ts](src/android/AndroidActivity.ts)
- [src/android/AndroidApplication.ts](src/android/AndroidApplication.ts)
- [src/android/AndroidAttribute.ts](src/android/AndroidAttribute.ts)
- [src/android/AndroidComponent.ts](src/android/AndroidComponent.ts)
- [src/android/AndroidManifest.ts](src/android/AndroidManifest.ts)
- [src/android/AndroidProvider.ts](src/android/AndroidProvider.ts)
- [src/android/AndroidReceiver.ts](src/android/AndroidReceiver.ts)
- [src/android/AndroidResource.ts](src/android/AndroidResource.ts)
- [src/android/AndroidService.ts](src/android/AndroidService.ts)
- [src/android/ApkeepHelper.ts](src/android/ApkeepHelper.ts)
- [src/android/DexStructures.ts](src/android/DexStructures.ts)
- [src/android/analyzer/AndroidNativeAnalyzerProfile.ts](src/android/analyzer/AndroidNativeAnalyzerProfile.ts)
- [src/common/UploadedResource.ts](src/common/UploadedResource.ts)
- [src/core/FileManager.ts](src/core/FileManager.ts)
- [src/database/ProjectFileDatabase.ts](src/database/ProjectFileDatabase.ts)
- [src/hook/HookFragment.ts](src/hook/HookFragment.ts)
- [src/hook/HookGroup.ts](src/hook/HookGroup.ts)
- [src/ios/analyzer/IosNativeAnalyzerProfile.ts](src/ios/analyzer/IosNativeAnalyzerProfile.ts)
- [src/organization/conn/GooglePlaystoreConnection.ts](src/organization/conn/GooglePlaystoreConnection.ts)
- [src/webapi/android.web.api.ts](src/webapi/android.web.api.ts)
- [src/webapi/fs.web.api.ts](src/webapi/fs.web.api.ts)
- [src/webapi/native.web.api.ts](src/webapi/native.web.api.ts)
- [test/DexWideLiteral.test.ts](test/DexWideLiteral.test.ts)

</details>



## Purpose and Scope

The Android Application Analysis subsystem handles the ingestion, static parsing, structure extraction, and REST exposure of Android application packages (`.apk`). It covers APK acquisition via `apkeep` integrations (`[src/android/ApkeepHelper.ts:50-115]()`), XML manifest parsing (`[src/android/AndroidManifest.ts:56-114]()`), Android component modeling (`[src/android/AndroidComponent.ts:41-65]()`), Android resource management (`[src/android/AndroidResource.ts:143-164]()`), and REST API exposure via dedicated web controllers (`[src/webapi/android.web.api.ts:43-78]()`).

---

## 1. APK Handling, Ingestion & `Apkeep` Integration

Applications are ingested into Dexcalibur either via direct user file uploads (`[src/Uploader.ts:117-182]()`) or via automated downloading from third-party app stores using `apkeep` (`[src/android/ApkeepHelper.ts:50-67]()`).

The `ApkeepHelper` class extends `External.ExternalHelper` and wraps the `apkeep` binary to fetch packages from stores like Google Play, APKPure, F-Droid, or Huawei AppGallery (`[src/android/ApkeepHelper.ts:106-112]`). 

```mermaid
graph TD
    A["UserAccount"] -->|Calls downloadWith| B["ApkeepHelper"]
    B -->|Translates connection| C["GooglePlaystoreConnection"]
    B -->|Executes spawnSync| D["apkeep binary"]
    D -->|Writes APK/Split APKs| E["DownloadedProjectInput[]"]
    F["Express Request"] -->|Multipart Stream| G["Uploader"]
    G -->|Saves Stream| H["GridFS / Local Temp"]

    subclass A,B,C,D,E,F,G,H node;
```
*Sources: [`src/android/ApkeepHelper.ts:50-115]()`, [`src/Uploader.ts:117-182](), [`src/organization/conn/GooglePlaystoreConnection.ts:26-38]()*

The `ApkeepHelper.downloadWith()` method extracts authentication tokens, device identifiers, and split APK preferences from a `Connection` entity before invoking `ApkeepHelper.download()` (`[src/android/ApkeepHelper.ts:77-115]()`). Uploaded binaries are handled by `Uploader.newUpload()`, which parses multipart streams via `busboy` and stores payloads into the engine's file manager (`[src/Uploader.ts:117-182]()`).

---

## 2. Manifest Parsing and Structure

Once an APK or manifest source is available, `AndroidManifest` and `AndroidApplication` parse the structural metadata.

`AndroidManifest` implements the `INode` interface and maps directly to the project database schema (`[src/android/AndroidManifest.ts:56-68]()`). It maintains lists of permissions (`usesPermissions`, `permissions`), SDK configurations (`usesSdk`), hardware configurations, and contains a reference to an `AndroidApplication` instance (`[src/android/AndroidManifest.ts:75-91]()`).

```mermaid
graph TD
    XML["Raw XML Config"] -->|Parsed by| AM["AndroidManifest.fromXml"]
    AM -->|Populates| App["AndroidApplication"]
    App -->|Contains| Act["AndroidActivity[]"]
    App -->|Contains| Srv["AndroidService[]"]
    App -->|Contains| Rcv["AndroidReceiver[]"]
    App -->|Contains| Prv["AndroidProvider[]"]

    subclass XML,AM,App,Act,Srv,Rcv,Prv node;
```
*Sources: [`src/android/AndroidManifest.ts:114-173](), [`src/android/AndroidApplication.ts:108-158]()*

`AndroidManifest.fromXml()` processes the root XML nodes, delegating sub-elements to helper models like `ModelPermission` and `AndroidFeature` (`[src/android/AndroidManifest.ts:114-173]()`). Similarly, `AndroidApplication.fromXml()` constructs the application entry point and populates component lists (`[src/android/AndroidApplication.ts:108-158]()`).

---

## 3. Android Components

Android components (Activities, Services, Broadcast Receivers, and Content Providers) inherit from `AndroidComponent` (`[src/android/AndroidComponent.ts:41-65]()`), which extends `AndroidIntentable`.

```mermaid
classDiagram
    class AndroidIntentable {
        +intentFilters: IntentFilter[]
    }
    class AndroidComponent {
        +__: NodeInternalType
        +attr: AndroidAttributeSet
        +label: string
        +name: string
        +generateUID()
        +getUID() string
    }
    class AndroidActivity {
        +type: string
        +fromXml(xmlobj) AndroidActivity
    }
    class AndroidProvider {
        +type: string
        +fromXml(xmlobj) AndroidProvider
    }
    class AndroidService {
    }
    class AndroidReceiver {
    }

    AndroidIntentable <|-- AndroidComponent
    AndroidComponent <|-- AndroidActivity
    AndroidComponent <|-- AndroidProvider
    AndroidComponent <|-- AndroidService
    AndroidComponent <|-- AndroidReceiver
```
*Sources: [`src/android/AndroidComponent.ts:41-65](), [`src/android/AndroidActivity.ts:92-124](), [`src/android/AndroidProvider.ts:48-78]()*

Key component classes:
- `AndroidActivity`: Manages activity attributes, launch modes, and UI configurations (`[src/android/AndroidActivity.ts:92-124]()`).
- `AndroidProvider`: Handles content provider authorities, read/write permissions, and export flags (`[src/android/AndroidProvider.ts:48-78]()`).
- `AndroidService` and `AndroidReceiver`: Handle background services and broadcast receiver triggers.

Each component generates a unique identifier (`__id`) using an MD5 hash of its fully qualified class name via `AndroidComponent.generateUID()` (`[src/android/AndroidComponent.ts:66-70]()`).

---

## 4. Android Resources

Application resources (strings, layouts, drawables, colors) are modeled using `AndroidResource` and `AndroidResourceType` (`[src/android/AndroidResource.ts:90-114]()`, `[src/android/AndroidResource.ts:143-164]()`).

`AndroidResource` extracts attributes and values from resource XML files, supporting references like `@string/app_name` through `AndroidResource.parseReferenceIfPresent()` (`[src/android/AndroidResource.ts:185-222]()`). The `ResourceReference` interface defines structured resource components (namespace, type, and name) (`[src/android/AndroidResource.ts:63-79]()`).

*Sources: [`src/android/AndroidResource.ts:90-114](), [`src/android/AndroidResource.ts:143-164](), [`src/android/AndroidResource.ts:185-222]()*

---

## 5. Android Web APIs

The `ANDROID_WEB_API` exposes endpoints for querying and modifying Android metadata, manifests, and component relationships via HTTP (`[src/webapi/android.web.api.ts:43-78]()`).

| Route | Method | Description | Cited Implementation |
|---|---|---|---|
| `/content` | `GET` / `PUT` | Retrieve or update the application manifest text | [`src/webapi/android.web.api.ts:47-78]()` |
| `/activities` | `GET` | Query project activities matching regex filters | [`src/webapi/android.web.api.ts:81-109]()` |
| `/component/:uid` | `POST` | Inspect cross-references (XREF) from a component to API sinks | [`src/webapi/android.web.api.ts:114-160]()` |

*Sources: [`src/webapi/android.web.api.ts:43-160]()*

---

## 6. Profiles and Native Analyzer Profiles

To support native library analysis embedded within APKs (such as `.so` files in `lib/` architectures), `AndroidNativeAnalyzerProfile` implements `NativeAnalyzerProfile` (`[src/android/analyzer/AndroidNativeAnalyzerProfile.ts:26-47]()`).

It maps architecture folders (e.g., `arm64-v8a`, `armeabi-v7a`, `x86`) to standardized `AbiType` enums and configures binary formats (ELF) for the native analysis subsystem (`[src/android/analyzer/AndroidNativeAnalyzerProfile.ts:26-47]()`).

*Sources: [`src/android/analyzer/AndroidNativeAnalyzerProfile.ts:26-47]()*

---

# Page: Native, iOS & Binary Format Analysis

# Native, iOS & Binary Format Analysis

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/Architecture.ts](src/Architecture.ts)
- [src/Hook.ts](src/Hook.ts)
- [src/HookPrimitive.ts](src/HookPrimitive.ts)
- [src/ModelCpuInstruction.ts](src/ModelCpuInstruction.ts)
- [src/ModelExecutableSection.ts](src/ModelExecutableSection.ts)
- [src/ModelFile.ts](src/ModelFile.ts)
- [src/ModelFunction.ts](src/ModelFunction.ts)
- [src/ModelVariable.ts](src/ModelVariable.ts)
- [src/NativeAnalyzer.ts](src/NativeAnalyzer.ts)
- [src/analyzer/IAppAnalyzer.ts](src/analyzer/IAppAnalyzer.ts)
- [src/binary/ABI.ts](src/binary/ABI.ts)
- [src/formats/common/Certificate.ts](src/formats/common/Certificate.ts)
- [src/formats/helpers/CertificateHelper.ts](src/formats/helpers/CertificateHelper.ts)
- [src/ios/IosAppAnalyzer.ts](src/ios/IosAppAnalyzer.ts)
- [src/ios/PlistDocument.ts](src/ios/PlistDocument.ts)
- [src/memory/MemoryAddress.ts](src/memory/MemoryAddress.ts)
- [src/memory/MemoryBlock.ts](src/memory/MemoryBlock.ts)
- [src/memory/MemoryLayout.ts](src/memory/MemoryLayout.ts)
- [src/parser/CgbiParser.ts](src/parser/CgbiParser.ts)
- [src/parser/IParser.ts](src/parser/IParser.ts)
- [src/parser/JsonParser.ts](src/parser/JsonParser.ts)
- [src/parser/NibParser.ts](src/parser/NibParser.ts)
- [src/parser/PlistParser.ts](src/parser/PlistParser.ts)
- [src/parser/PropertiesParser.ts](src/parser/PropertiesParser.ts)
- [src/parser/SmaliParser.ts](src/parser/SmaliParser.ts)
- [src/parser/XmlParser.ts](src/parser/XmlParser.ts)
- [src/parser/ZipParser.ts](src/parser/ZipParser.ts)
- [src/persist/PersistenceCache.ts](src/persist/PersistenceCache.ts)
- [src/persist/orm/DbAbstraction.ts](src/persist/orm/DbAbstraction.ts)
- [src/persist/orm/NodeProperty.ts](src/persist/orm/NodeProperty.ts)
- [test/DataFormatManager.test.ts](test/DataFormatManager.test.ts)
- [test/MemoryAddress.test.ts](test/MemoryAddress.test.ts)
- [test/MemoryBlock.test.ts](test/MemoryBlock.test.ts)
- [test/MemoryLayout.test.ts](test/MemoryLayout.test.ts)
- [test/parser/CgbiParser.test.ts](test/parser/CgbiParser.test.ts)
- [test/parser/PlistParser.test.ts](test/parser/PlistParser.test.ts)

</details>



## Purpose and Scope
This page details Dexcalibur's native analysis subsystem, binary format parsing engine, memory layout modeling, and iOS-specific application analysis components. It explains how binary files, executable sections, native functions, iOS bundles, memory blocks, and cryptographic certificates are parsed, modeled, and persisted within the platform.

Sources: `[src/NativeAnalyzer.ts:1-1118]()`, `[src/ModelFile.ts:1-195]()`, `[src/ModelFunction.ts:1-178]`, `[src/ModelExecutableSection.ts:1-82]`, `[src/ios/IosAppAnalyzer.ts:1-195]()`

---

## 3.4.1 Native Analyzer & Model Architecture

The native analysis pipeline revolves around `NativeAnalyzer` [src/NativeAnalyzer.ts:75] which coordinates binary file inspection, symbol resolution, and integration with disassemblers/decompilers via `RadareFactory` [src/NativeAnalyzer.ts:141]. 

- **`NativeAnalyzer`**: Manages target files grouped by scope (`targets`, `targetable`), maintains execution state (`AnalyzerState`), and interfaces with project databases (`AnalyzerDatabase`, `ProjectDatabase`) [src/NativeAnalyzer.ts:75-153].
- **`ModelFile`**: Represents files or folders existing within application data at rest or runtime [src/ModelFile.ts:143]. Implements `INode` and `IPersistent` [src/ModelFile.ts:143] with properties for entropy, size, path, scope (`DataScope`), and embedded sections (`ModelExecutableSection`) [src/ModelFile.ts:183-195].
- **`ModelFunction`**: Models native functions found in binaries [src/ModelFunction.ts:103], storing metadata such as address (`addr`), size (`sz`), stack usage (`stack`), basic block count (`nbbs`), disassembly instructions (`instr`), decompiled source (`dec`), and local register variables (`regvars`) [src/ModelFunction.ts:117-178].
- **`ModelExecutableSection`**: Represents physical or virtual segments/sections within an ELF or Mach-O binary (or memory map) [src/ModelExecutableSection.ts:52]. It tracks physical address (`paddr`), virtual address (`vaddr`), sizes (`sz`, `memsz`), and permission flags (`perm`), and can map directly into a `MemoryBlock` [src/ModelExecutableSection.ts:109-118].

```mermaid
graph TD
    NativeAnalyzer["NativeAnalyzer"] --> RadareFactory["RadareFactory"]
    NativeAnalyzer --> AnalyzerDatabase["AnalyzerDatabase"]
    NativeAnalyzer --> ProjectDatabase["ProjectDatabase"]
    NativeAnalyzer --> ModelFile["ModelFile"]
    ModelFile --> ModelExecutableSection["ModelExecutableSection"]
    ModelFile --> ModelFunction["ModelFunction"]
    ModelFunction --> ModelVariable["ModelVariable"]
    ModelFunction --> ModelCpuInstruction["ModelCpuInstruction"]
    ModelExecutableSection --> MemoryBlock["MemoryBlock"]
```
*Figure 1: Native Analyzer and Code Entity Relationship Bridge*

Sources: `[src/NativeAnalyzer.ts:75-153]`, `[src/ModelFile.ts:143-195]`, `[src/ModelFunction.ts:103-178]`, `[src/ModelExecutableSection.ts:52-118]()`

---

## 3.4.2 Binary Parsers & Formats

Dexcalibur features specialized parsers for various binary and resource formats encountered during mobile and firmware assessments:

- **ELF & Mach-O**: Parsed via native helper abstractions and external wrapper pipelines (`RadareHelper`, `R2Pipe`) to extract symbols, exports, imports, headers, and section layouts.
- **Property Lists (Plist)**: Managed via `PlistParser` and `PlistDocument` [src/ios/IosAppAnalyzer.ts:41] to ingest XML/binary plist configuration files (such as `Info.plist` and `PrivacyInfo.xcprivacy`) into structured `ModelResource` instances.
- **CGBI Formats**: Handled by `CgbiParser` to decode Apple's proprietary PNG color-space transformations.
- **Certificates**: Managed via `Certificate` and `CertificateHelper` to parse and validate X.509 certificates embedded within application signature blocks (`codesign`).

Sources: `[src/ios/IosAppAnalyzer.ts:135-195]`, `[src/parser/PlistParser.ts:1]`, `[src/parser/CgbiParser.ts:1]`, `[src/formats/common/Certificate.ts:1]`

---

## 3.4.3 Memory Layout & Addressing

Memory representation is crucial for tracking runtime executable states, shared libraries, and memory protections:

- **`MemoryAddress`**: Encapsulates absolute and relative memory offsets within target architectures.
- **`MemoryBlock`**: Represents contiguous memory regions with specific permissions (`rwx`) [src/ModelExecutableSection.ts:109-118].
- **`MemoryLayout`**: Coordinates memory mapping across processes and loaded binaries.
- **Section-to-Memory Translation**: `ModelExecutableSection.toMemoryBlock()` calculates virtual boundaries and converts Unix permission strings (`-rwx`) into numeric octal permission masks [src/ModelExecutableSection.ts:109-118].

```mermaid
graph TD
    ModelExecutableSection["ModelExecutableSection"] -->|toMemoryBlock| MemoryBlock["MemoryBlock"]
    MemoryBlock --> MemoryAddress["MemoryAddress"]
    MemoryLayout["MemoryLayout"] --> MemoryBlock
    NativeAnalyzer["NativeAnalyzer"] --> MemoryLayout
```
*Figure 2: Memory Subsystem and Binary Mapping Bridge*

Sources: `[src/ModelExecutableSection.ts:109-118]`, `[src/memory/MemoryAddress.ts:1]`, `[src/memory/MemoryBlock.ts:1]`, `[src/memory/MemoryLayout.ts:1]`

---

## 3.4.4 iOS Application Analysis

iOS application binaries and bundle directory structures are analyzed using `IosAppAnalyzer` [src/ios/IosAppAnalyzer.ts:61]. 

- **Full Scan Preparation**: `prepareFullScan()` initializes iOS-specific tags (`objc.bundle`, `swift.bundle`, `ia.coreml`, `data.type.codesign`, `data.type.xcprivacy`) and triggers bundle and framework imports [src/ios/IosAppAnalyzer.ts:93-111].
- **Bundle Import (`_importBundle`)**: Recursively scans application payload directories for `.bundle` targets [src/ios/IosAppAnalyzer.ts:135-195]. It parses embedded metadata such as `Info.plist` and `PrivacyInfo.xcprivacy` using `PlistHelper.parseFile()` [src/ios/IosAppAnalyzer.ts:165] and packages them into `ModelPackage` hierarchies [src/ios/IosAppAnalyzer.ts:176-184].

Sources: `[src/ios/IosAppAnalyzer.ts:61-195]`

---

# Page: Search: Merlin Engine

# Search: Merlin Engine

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/AdbWrapperFactory.ts](src/AdbWrapperFactory.ts)
- [src/ModelCall.ts](src/ModelCall.ts)
- [src/ModelStringValue.ts](src/ModelStringValue.ts)
- [src/database/MongoDbMerlinBackend.ts](src/database/MongoDbMerlinBackend.ts)
- [src/device/DeviceFactory.ts](src/device/DeviceFactory.ts)
- [src/search/Finder.ts](src/search/Finder.ts)
- [src/search/FinderResult.ts](src/search/FinderResult.ts)
- [src/search/Merlin.ts](src/search/Merlin.ts)
- [src/search/MerlinAndroidRule.ts](src/search/MerlinAndroidRule.ts)
- [src/search/MerlinFlutterRule.ts](src/search/MerlinFlutterRule.ts)
- [src/search/MerlinIosRule.ts](src/search/MerlinIosRule.ts)
- [src/search/MerlinRule.ts](src/search/MerlinRule.ts)
- [src/search/MerlinSearchAPI.ts](src/search/MerlinSearchAPI.ts)
- [src/search/MerlinSearchRequest.ts](src/search/MerlinSearchRequest.ts)
- [src/search/MerlinTizenRule.ts](src/search/MerlinTizenRule.ts)
- [src/search/MerlinUnserializer.ts](src/search/MerlinUnserializer.ts)
- [src/search/SearchAPISelector.ts](src/search/SearchAPISelector.ts)
- [src/search/SearchPattern.ts](src/search/SearchPattern.ts)
- [src/search/SearchRequestCondition.ts](src/search/SearchRequestCondition.ts)
- [src/search/SearchResult.ts](src/search/SearchResult.ts)
- [src/webapi/code.web.api.ts](src/webapi/code.web.api.ts)

</details>



The Merlin Engine is Dexcalibur's powerful search, rule-definition, and pattern-matching subsystem. It provides a Domain Specific Language (DSL) and query architecture that abstracts database interactions across static analysis objects (classes, methods, fields, strings, files, calls) and supports static/dynamic security rules, taint analysis, and complex filtering.

---

## 1. Merlin Architecture & Core Primitives

The Merlin subsystem centers around decontextualized and contextualized search APIs (`MerlinSearchAPI`) [src/search/MerlinSearchAPI.ts:79-120](), rule descriptors (`MerlinRule`) [src/search/MerlinRule.ts:82-83](), and primitive type interfaces (`MerlinPrimitive`) [src/search/MerlinPrimitive.ts](). 

The core abstractions include:
- **`MerlinSearchAPI<T>`**: Base class providing search methods, query caching, case sensitivity toggling, and builder selectors [src/search/MerlinSearchAPI.ts:79-120]().
- **`MerlinRule`**: Extends `MerlinSearchAPI` to represent detection rules combining search requests, sinks, sources, and taint steps [src/search/MerlinRule.ts:82-133]().
- **`MerlinSearchRequest`**: Represents a sequenced chain of operations (`SEARCH`, `FILTER`, `AGGR`, `UNION`, `TAINT_SRC`, etc.) executed against storage backends or in-memory collections [src/search/MerlinSearchRequest.ts:49-64,153-186]().

```mermaid
graph TD
    subgraph "Natural Language & DSL Space"
        A["Merlin.android()"] --> B["MerlinAndroidRule"]
        B --> C["javaClass() / method()"]
    end

    subgraph "Code Entity Space"
        C --> D["MerlinSearchRequest"]
        D --> E["MongoDbMerlinBackend"]
        D --> F["Finder (In-Memory)"]
        E --> G["ModelClass"]
        E --> H["ModelMethod"]
        E --> I["ModelCall"]
        E --> J["ModelStringValue"]
    end

    style A fill:#fff,stroke:#333,stroke-width:2px
    style D fill:#fff,stroke:#333,stroke-width:2px
    style G fill:#fff,stroke:#333,stroke-width:2px
    style H fill:#fff,stroke:#333,stroke-width:2px
    style I fill:#fff,stroke:#333,stroke-width:2px
    style J fill:#fff,stroke:#333,stroke-width:2px
```

*Sources: `[src/search/MerlinSearchAPI.ts:79-120]()`, `[src/search/MerlinRule.ts:82-133]`, `[src/search/MerlinSearchRequest.ts:49-186]()`, `[src/search/Merlin.ts:34-50]()`*

---

## 2. MerlinSearchRequest & Rule DSL

`MerlinSearchRequest` builds execution pipelines containing typed operations (`OperationType`) [src/search/MerlinSearchRequest.ts:49-64](). Each operation configures arguments such as pattern matchers (`SearchOperationArgs`), time bounds (`TimeOperationArgs`), windowing (`WindowingOperationArgs`), or inner joins (`InnerjoinOperationArgs`) [src/search/MerlinSearchRequest.ts:76-120]().

### Operation Types

| Operation Type | Description |
| :--- | :--- |
| `OperationType.SEARCH` | Initial node collection retrieval based on criteria [src/search/MerlinSearchRequest.ts:49-64](). |
| `OperationType.FILTER` | Sub-filtering of existing result sets [src/search/MerlinSearchRequest.ts:49-64](). |
| `OperationType.AGGR` | Aggregates nodes by specific property fields [src/search/MerlinSearchRequest.ts:49-64](). |
| `OperationType.UNION` / `INTERSECT` | Set operations between search requests [src/search/MerlinSearchRequest.ts:49-64](). |
| `OperationType.TAINT_SRC` / `TAINT_SINK` | Source and sink definitions for taint flow analysis [src/search/MerlinSearchRequest.ts:49-64](). |

### Search Conditions (`SearchRequestCondition`)
Conditions parse pattern strings, regular expressions, tags, and field selectors [src/search/SearchRequestCondition.ts:45-106](). A condition handles deep property traversal and negation options (`opts.not`) [src/search/SearchRequestCondition.ts:59,165-167]().

```mermaid
graph TD
    Req["MerlinSearchRequest"] --> Op["Operation[]"]
    Op -->|OperationType.SEARCH| SOA["SearchOperationArgs"]
    SOA --> SRC["SearchRequestCondition"]
    SRC -->|Field Path| FP["field: 'process.name'"]
    SRC -->|Pattern| PT["pattern: '/^explorer$/'"]
    SRC -->|Tag Filter| TF["tagKey: '@hash.*'"]

    style Req fill:#fff,stroke:#333,stroke-width:2px
    style Op fill:#fff,stroke:#333,stroke-width:2px
    style SRC fill:#fff,stroke:#333,stroke-width:2px
```

*Sources: `[src/search/MerlinSearchRequest.ts:49-120]()`, `[src/search/SearchRequestCondition.ts:45-106]()`*

---

## 3. Selectors, Finder, and FinderResult

### Selectors and Finder APIs
The `MerlinSearchAPI` binds a `Finder` instance (`_finder`) for memory-bound indexes and a `SearchAPISelector` (`get`) for traversal queries [src/search/MerlinSearchAPI.ts:79-120]().

```typescript
// Example search invocation via SearchAPI shortcuts
project.find.package('name:/^[^\\.]*$/');
```
*(See usage in `[src/webapi/code.web.api.ts:93-97]()`)*

The `Finder` class manages temporary in-memory databases and compiles test predicates for object properties, modifiers, and tags (`_getTestFn`) [src/search/Finder.ts:66-220]().

### FinderResult
Results of search operations are wrapped in `FinderResult` objects [src/webapi/code.web.api.ts:34](), supporting chaining operations such as `.filter()`, `.unionWithList()`, and `.toJsonObject()` [src/webapi/code.web.api.ts:102-120]().

*Sources: `[src/search/MerlinSearchAPI.ts:79-120]()`, `[src/search/Finder.ts:66-220]()`, `[src/webapi/code.web.api.ts:61-125]()`*

---

## 4. Platform-Specific Rules & Extensions

Merlin supports specialized rules mapped to target operating systems and platforms via derived classes:
- **`MerlinAndroidRule`**: Adds Android-specific shortcuts like `javaClass()`, `javaCallToMethod()`, and `uiInputText()` [src/search/MerlinAndroidRule.ts:28-64]().
- **`MerlinIosRule`**: iOS-specific binary and Objective-C/Swift rule extensions [src/search/MerlinIosRule.ts]().
- **`MerlinFlutterRule`**: Flutter bytecode and widget analysis rules [src/search/MerlinFlutterRule.ts]().
- **`Merlin` Factory**: Decontextualized helper methods to construct OS-targeted rules (`Merlin.android()`, `Merlin.ios()`, `Merlin.flutter()`) [src/search/Merlin.ts:34-80]().

```mermaid
graph TD
    M["Merlin (Factory)"] -->|OperatingSystem.ANDROID| MAR["MerlinAndroidRule"]
    M -->|OperatingSystem.IOS| MIR["MerlinIosRule"]
    M -->|OperatingSystem.FLUTTER| MFR["MerlinFlutterRule"]
    M -->|Default| MR["MerlinRule"]

    MAR -->|javaClass| MC["ModelClass"]
    MAR -->|javaCallToMethod| MM["ModelMethod"]
    MAR -->|uiInputText| MS["ModelCall (EditText)"]

    style M fill:#fff,stroke:#333,stroke-width:2px
    style MAR fill:#fff,stroke:#333,stroke-width:2px
    style MC fill:#fff,stroke:#333,stroke-width:2px
    style MM fill:#fff,stroke:#333,stroke-width:2px
    style MS fill:#fff,stroke:#333,stroke-width:2px
```

*Sources: `[src/search/Merlin.ts:34-80]()`, `[src/search/MerlinAndroidRule.ts:28-64]()`*

---

## 5. Backends & Query Execution (`MongoDbMerlinBackend`)

Persistence and query processing are decoupled from the DSL via backend implementations. `MongoDbMerlinBackend` translates `MerlinSearchRequest` operations into MongoDB collections, queries, and aggregation pipelines [src/database/MongoDbMerlinBackend.ts:57-176]().

### Backend Execution Flow
1. Receives operational phases (`OperationType.SEARCH`, `FILTER`, `INNERJOIN`) [src/database/MongoDbMerlinBackend.ts:108-115]().
2. Resolves target node types (e.g., `ModelStringValue.TYPE` or custom `NodeType`) [src/database/MongoDbMerlinBackend.ts:81-94]().
3. Inspects property paths and constructs internal MongoDB `$lookup` joins if navigating across relational references (`currPpt.isNode()`) [src/database/MongoDbMerlinBackend.ts:133-161]().
4. Applies tag filters and regular expression matchers to query criteria [src/database/MongoDbMerlinBackend.ts:169-176]().

*Sources: `[src/database/MongoDbMerlinBackend.ts:57-176]()`*

---

# Page: Dynamic Instrumentation & Hooking

# Dynamic Instrumentation & Hooking

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/HookSession.ts](src/HookSession.ts)
- [src/hook/HookManager.ts](src/hook/HookManager.ts)
- [src/hook/HookMessageV2.ts](src/hook/HookMessageV2.ts)
- [src/hook/HookScriptBuilder.ts](src/hook/HookScriptBuilder.ts)
- [src/hook/HookWorkspace.ts](src/hook/HookWorkspace.ts)
- [src/hook/RuntimeEvent.ts](src/hook/RuntimeEvent.ts)
- [src/webapi/hook.web.api.ts](src/webapi/hook.web.api.ts)

</details>



This page provides an overview of Dexcalibur's dynamic instrumentation and hooking subsystem, which leverages the Frida framework to instrument target applications at runtime, capture runtime events, manage hooking sessions, and execute automated fuzzing campaigns. 

Dexcalibur abstracts Frida's low-level APIs into structured Java and native hooks, compiling modular TypeScript/JavaScript agents that communicate bidirectionally with the central engine.

Sources: `src/hook/HookManager.ts:1-70`

---

## Architecture Overview

The dynamic instrumentation layer bridges static analysis data models with live execution environments. The core orchestration is handled by `HookManager` [src/hook/HookManager.ts:136-177], which coordinates hook definitions, script generation via `HookScriptBuilder` [src/hook/HookScriptBuilder.ts:44-56], execution workspaces (`HookWorkspace`) [src/hook/HookWorkspace.ts:109-130], and active tracing sessions (`HookSession`) [src/HookSession.ts:107-115]. Runtime events are captured and normalized into `RuntimeEvent` [src/hook/RuntimeEvent.ts:69-126] nodes for persistent storage or real-time inspection via the `HOOK_WEB_API` REST endpoints [src/webapi/hook.web.api.ts:51-84].

Title: Hooking Subsystem Architecture

```mermaid
graph TD
    HM["HookManager (src/hook/HookManager.ts)"] --> HS["HookSession (src/HookSession.ts)"]
    HM --> HSB["HookScriptBuilder (src/hook/HookScriptBuilder.ts)"]
    HM --> HWS["HookWorkspace (src/hook/HookWorkspace.ts)"]
    HSB --> RE["RuntimeEvent (src/hook/RuntimeEvent.ts)"]
    API["HOOK_WEB_API (src/webapi/hook.web.api.ts)"] --> HM
    API --> HS
```
Sources: `src/hook/HookManager.ts:136-177`, `src/HookSession.ts:107-115`, `src/hook/HookScriptBuilder.ts:44-56`, `src/hook/HookWorkspace.ts:109-130`, `src/hook/RuntimeEvent.ts:69-126`, `src/webapi/hook.web.api.ts:51-84`

---

## 4.1 Hook Manager & Sessions

The `HookManager` class is responsible for managing Java method hooks (`JavaMethodHook`), native function hooks (`NativeFunctionHook`), and system call hooks (`SystemCallHook`), maintaining collections of hook sets and lifecycle callbacks [src/hook/HookManager.ts:136-185]. Sessions are represented by `HookSession` [src/HookSession.ts:107-115], which tracks Frida bindings (`FridaBindings`), message logs, and cache policies (`HOOKSESSION_CACHE_POLICY`) [src/hook/HookManager.ts:95-99].

HTTP routing and web control interfaces for hooks and process management (such as `/app/detach`, `/app/kill`, and `/frida/exec`) are exposed through `HOOK_WEB_API` [src/webapi/hook.web.api.ts:51-168]. 

For details, see [Hook Manager & Sessions](#4.1).

Sources: `src/hook/HookManager.ts:136-185`, `src/HookSession.ts:107-115`, `src/webapi/hook.web.api.ts:51-168`

---

## 4.2 Hook Model, Builders & Script Generation

Dexcalibur abstracts code instrumentation targets using classes extending `AbstractHook`. The script generation pipeline relies on `HookScriptBuilder` [src/hook/HookScriptBuilder.ts:44-56] to assemble target-language specific scripts (TypeScript/JavaScript), incorporating native library resolution (`_writeNativeHook`) [src/hook/HookScriptBuilder.ts:115-136] and template fragments.

The compilation workspace (`HookWorkspace`) [src/hook/HookWorkspace.ts:109-130] manages output bundling and interacts with `frida-compile` to produce minified instrumentation agents loaded onto target devices during a `HookSession`.

For details, see [Hook Model, Builders & Script Generation](#4.2).

Title: Runtime Event and Hook Lifecycle Flow

```mermaid
sequenceDiagram
    participant API as "HOOK_WEB_API (src/webapi/hook.web.api.ts)"
    participant HM as "HookManager (src/hook/HookManager.ts)"
    participant HSB as "HookScriptBuilder (src/hook/HookScriptBuilder.ts)"
    participant HS as "HookSession (src/HookSession.ts)"
    participant RE as "RuntimeEvent (src/hook/RuntimeEvent.ts)"

    API->>HM: "buildAgentScript()"
    HM->>HSB: "generate script bundle"
    HSB-->>HM: "ScriptCompilerOutput"
    HM->>HS: "spawn/attach & load script"
    HS->>RE: "emit RuntimeEvent (HookMessageV2)"
```
Sources: `src/hook/HookScriptBuilder.ts:44-56`, `src/hook/HookWorkspace.ts:109-130`, `src/HookSession.ts:107-115`, `src/hook/RuntimeEvent.ts:69-126`, `src/webapi/hook.web.api.ts:125-149`

Sources: `src/hook/HookScriptBuilder.ts:44-136`, `src/hook/HookWorkspace.ts:109-130`, `src/webapi/hook.web.api.ts:125-149`

---

## 4.3 Fuzzing

Automated fuzzing capabilities in Dexcalibur are managed through dedicated managers and sessions that integrate with the hooking pipeline. Fuzzing test cases, dictionary generators, and parameter mutations leverage active `HookSession` instances to exercise Java and native entry points systematically.

For details, see [Fuzzing](#4.3).

Sources: `src/hook/HookManager.ts:136-177`, `src/HookSession.ts:107-115`

---

# Page: Hook Manager & Sessions

# Hook Manager & Sessions

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [inspectors/AndroidStringObserver/main.ts](inspectors/AndroidStringObserver/main.ts)
- [inspectors/NativeLibrary/main.ts](inspectors/NativeLibrary/main.ts)
- [src/HookSession.ts](src/HookSession.ts)
- [src/ModelAPI.ts](src/ModelAPI.ts)
- [src/core/NodeUtils.ts](src/core/NodeUtils.ts)
- [src/errors/RuntimeManagerException.ts](src/errors/RuntimeManagerException.ts)
- [src/hook/HookManager.ts](src/hook/HookManager.ts)
- [src/hook/HookMessageV2.ts](src/hook/HookMessageV2.ts)
- [src/hook/HookScriptBuilder.ts](src/hook/HookScriptBuilder.ts)
- [src/hook/HookWorkspace.ts](src/hook/HookWorkspace.ts)
- [src/hook/RuntimeEvent.ts](src/hook/RuntimeEvent.ts)
- [src/runtime/RuntimeManager.ts](src/runtime/RuntimeManager.ts)
- [src/runtime/RuntimeSession.ts](src/runtime/RuntimeSession.ts)
- [src/webapi/hook.web.api.ts](src/webapi/hook.web.api.ts)
- [src/webapi/runtime.web.api.ts](src/webapi/runtime.web.api.ts)

</details>



## Purpose and Scope
This page documents the dynamic instrumentation subsystem in Dexcalibur, focusing on `HookManager` orchestration, hook script building, session lifecycles (`HookSession` and `RuntimeSession`), runtime event capturing (`RuntimeEvent` and `HookMessageV2`), cache policies, and the associated web APIs (`HOOK_WEB_API` and `RUNTIME_WEB_API`).

---

## 1. HookManager Architecture & Orchestration

The `HookManager` class serves as the central orchestrator for dynamic instrumentation, managing Java, native, and system call hooks within a target project context `[src/hook/HookManager.ts:136-152]()`. 

### Key Components & Collaborators
* **`KeyPointManager`**: Manages entry/exit and instrumentation insertion points (`kp_mgr`) `[src/hook/HookManager.ts:174]()`.
* **`HookBuilder`**: Constructs abstract hook structures (`hk_builder`) `[src/hook/HookManager.ts:175]()`.
* **`HookScriptBuilder`**: Compiles and serializes hook logic into Frida-compatible JavaScript/TypeScript bundles (`builder`) `[src/hook/HookManager.ts:176]()`.
* **`HookDbApi`**: Handles persistence and database interactions for hooks (`db`) `[src/hook/HookManager.ts:141]()`.
* **`HookFragmentPreset`**: Provides reusable hook templates and fragments (`presets`) `[src/hook/HookManager.ts:143]()`.

```mermaid
graph TD
    Proj["DexcaliburProject"] --> HM["HookManager (src/hook/HookManager.ts)"]
    HM --> KPM["KeyPointManager (src/hook/KeyPointManager.ts)"]
    HM --> HB["HookBuilder (src/hook/builders/HookBuider.ts)"]
    HM --> HSB["HookScriptBuilder (src/hook/HookScriptBuilder.ts)"]
    HM --> HDB["HookDbApi (src/hook/HookDbApi.ts)"]
    HM --> HS["HookSession (src/HookSession.ts)"]
    HM --> RT["RuntimeManager (src/runtime/RuntimeManager.ts)"]
```
*Sources: `src/hook/HookManager.ts:136-213`, `src/HookSession.ts:107-178`*

---

## 2. Hook Sessions, Runtime Sessions & Cache Policies

Dexcalibur separates low-level Frida hook sessions (`HookSession`) from high-level user analysis sessions (`RuntimeSession`), coordinated by `RuntimeManager`.

### Hook Sessions (`HookSession`)
`HookSession` extends `WebsocketSession` and implements the `INode` ORM interface to track active Frida sessions, state bindings, and message stacks `[src/HookSession.ts:107-156]`. It stores references to Frida runtime bindings (`frida: FridaBindings`) including the active script and process ID `[src/HookSession.ts:171-196]`.

### Runtime Sessions (`RuntimeSession`)
`RuntimeSession` manages persistent user-driven inspection contexts mapped to specific devices and projects `[src/runtime/RuntimeSession.ts:52-82]`. The `RuntimeManager` handles session creation, pausing, and termination workflows `[src/runtime/RuntimeManager.ts:57-155]`.

### Cache Policies
`HookManager` defines `HOOKSESSION_CACHE_POLICY` to manage session data retention in memory and database storage `[src/hook/HookManager.ts:95-99]`:
* `NONE`: Disables session caching.
* `FLUSH_SESSIONS`: Clears cached sessions periodically.
* `STORE_SESSIONS`: Persists runtime sessions to the project database (default) `[src/hook/HookManager.ts:170]`.

```mermaid
graph TD
    RM["RuntimeManager (src/runtime/RuntimeManager.ts)"] -->|Starts| RTS["RuntimeSession (src/runtime/RuntimeSession.ts)"]
    RTS -->|Spawns| HS["HookSession (src/HookSession.ts)"]
    HS -->|Stores| RE["RuntimeEvent (src/hook/RuntimeEvent.ts)"]
    HS -->|Caches per Policy| CP["HOOKSESSION_CACHE_POLICY (src/hook/HookManager.ts)"]
```
*Sources: `src/hook/HookManager.ts:95-171`, `src/HookSession.ts:107-196`, `src/runtime/RuntimeManager.ts:57-133`, `src/runtime/RuntimeSession.ts:52-82`*

---

## 3. Runtime Events & Hook Messaging

All runtime occurrences captured from the instrumented target application are wrapped into `RuntimeEvent` instances `[src/hook/RuntimeEvent.ts:69-125]`.

### Runtime Event Types
The `RuntimeEventType` enum classifies captured telemetry `[src/hook/RuntimeEvent.ts:39-50]`:
* `HOOK`: Method/function interception events (`'h'`)
* `MEMORY`: Memory read/write or allocation events (`'m'`)
* `NETWORK`: Network communication captured (`'n'`)
* `FILESYSTEM`: File access operations (`'f'`)
* `HOOK_ERROR` / `FRAG_ERROR`: Instrumentation runtime faults (`'he'`, `'fe'`)
* `INPUT_EVT`: UI or system input events (`'ev'`)
* `SCREENSHOT`: Captured screen states (`'ss'`)
* `FUZZER`: Fuzzing test case outputs (`'fz'`)

### Hook Message Structure (`HookMessageV2`)
When a hook triggers inside Frida, it transmits a payload encapsulated by `HookMessageV2` `[src/hook/HookMessageV2.ts:74-83]`. It links the message to a specific hook ID (`hid`), fragment ID (`fid`), and serializes clean JSON objects without circular references for desktop synchronization `[src/hook/HookMessageV2.ts:33-122]`.

```mermaid
sequenceDiagram
    participant Target as InstrumentedApp (Frida)
    participant HS as HookSession (src/HookSession.ts)
    participant RE as RuntimeEvent (src/hook/RuntimeEvent.ts)
    participant HM2 as HookMessageV2 (src/hook/HookMessageV2.ts)

    Target->>HS: Send Frida Message (JSON)
    HS->>HM2: Wrap raw payload into HookMessageV2
    HM2->>RE: Encapsulate into RuntimeEvent
    RE->>HS: Push to message stack & emit via Bus
```
*Sources: `src/hook/RuntimeEvent.ts:39-125`, `src/hook/HookMessageV2.ts:28-123`, `src/HookSession.ts:167-171`*

---

## 4. Web API Surface (`HOOK_WEB_API` & `RUNTIME_WEB_API`)

The web layer exposes endpoints to control hooking sessions, execute Frida scripts, and inspect active runtimes.

### `HOOK_WEB_API` Endpoints
Defined in `src/webapi/hook.web.api.ts`, key routes include:
* `POST /app/detach`: Unloads the active Frida script from the target process `[src/webapi/hook.web.api.ts:55-84]`
* `POST /app/kill`: Terminates the instrumented target process by PID `[src/webapi/hook.web.api.ts:88-121]`
* `POST /frida/exec`: Compiles and executes custom Frida agent scripts `[src/webapi/hook.web.api.ts:125-168]`

### `RUNTIME_WEB_API` Endpoints
Defined in `src/webapi/runtime.web.api.ts`, key routes include:
* `POST /session/:sessid/stop`: Stops an active runtime session via `RuntimeManager` `[src/webapi/runtime.web.api.ts:86-110]`
* `POST /session/:sessid/pause`: Pauses execution monitoring for a session `[src/webapi/runtime.web.api.ts:112-136]`
* `GET /sessions/list`: Lists all runtime sessions associated with the project `[src/webapi/runtime.web.api.ts:162-181]`

```mermaid
graph TD
    Client["Web GUI / CLI"] -->|POST /app/detach| HAPI["HOOK_WEB_API (src/webapi/hook.web.api.ts)"]
    Client -->|POST /session/:sessid/stop| RAPI["RUNTIME_WEB_API (src/webapi/runtime.web.api.ts)"]
    HAPI --> HM["HookManager (src/hook/HookManager.ts)"]
    RAPI --> RM["RuntimeManager (src/runtime/RuntimeManager.ts)"]
```
*Sources: `src/webapi/hook.web.api.ts:51-168`, `src/webapi/runtime.web.api.ts:49-181`, `src/runtime/RuntimeManager.ts:136-155`*

---

# Page: Hook Model, Builders & Script Generation

# Hook Model, Builders & Script Generation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [inspectors/UI_Generic/main.ts](inspectors/UI_Generic/main.ts)
- [src/HookVariable.ts](src/HookVariable.ts)
- [src/ProjectWorkspace.ts](src/ProjectWorkspace.ts)
- [src/audit/common/Metadata.ts](src/audit/common/Metadata.ts)
- [src/device/template/DeviceTemplateAPI.ts](src/device/template/DeviceTemplateAPI.ts)
- [src/device/template/DeviceTemplateFactory.ts](src/device/template/DeviceTemplateFactory.ts)
- [src/errors/DataSourceException.ts](src/errors/DataSourceException.ts)
- [src/errors/HookManagerException.ts](src/errors/HookManagerException.ts)
- [src/errors/KeyPointManagerException.ts](src/errors/KeyPointManagerException.ts)
- [src/errors/NativeHookBuilderException.ts](src/errors/NativeHookBuilderException.ts)
- [src/errors/PlatformManagerException.ts](src/errors/PlatformManagerException.ts)
- [src/graphics/presets/roles.presets.ts](src/graphics/presets/roles.presets.ts)
- [src/hook/AbstractHook.ts](src/hook/AbstractHook.ts)
- [src/hook/HookDbApi.ts](src/hook/HookDbApi.ts)
- [src/hook/HookFragmentPreset.ts](src/hook/HookFragmentPreset.ts)
- [src/hook/HookStrategy.ts](src/hook/HookStrategy.ts)
- [src/hook/HookStrategySelector.ts](src/hook/HookStrategySelector.ts)
- [src/hook/HookTemplateFragment.ts](src/hook/HookTemplateFragment.ts)
- [src/hook/JavaMethodHook.ts](src/hook/JavaMethodHook.ts)
- [src/hook/KeyPoint.ts](src/hook/KeyPoint.ts)
- [src/hook/KeyPointGenerator.ts](src/hook/KeyPointGenerator.ts)
- [src/hook/KeyPointManager.ts](src/hook/KeyPointManager.ts)
- [src/hook/NativeFunctionHook.ts](src/hook/NativeFunctionHook.ts)
- [src/hook/builders/JavaHookBuilder.ts](src/hook/builders/JavaHookBuilder.ts)
- [src/hook/builders/NativeHookBuilder.ts](src/hook/builders/NativeHookBuilder.ts)
- [src/platform/PlatformManager.ts](src/platform/PlatformManager.ts)
- [src/webapi/keypoint.web.api.ts](src/webapi/keypoint.web.api.ts)

</details>



## Purpose and Scope
This page details the dynamic instrumentation and code generation subsystem in Dexcalibur. It covers the core hook models (`AbstractHook`, `HookStrategy`, and `HookTemplateFragment`), the code generation engines (`JavaHookBuilder` and `NativeHookBuilder`), injection lifecycle checkpoints (`KeyPoint`, `KeyPointManager`, and `KeyPointGenerator`), and script compilation persistence via `HookDbApi` and `HookManagerException`.

---

## 1. Hook Abstraction Model (`AbstractHook`, `HookStrategy`, and `HookTemplateFragment`)

Dexcalibur models instrumentation around three pillars: the abstract hook representation, pattern-matching instrumentation strategies, and reusable code template fragments.

*   `AbstractHook`: Defined in `[src/hook/AbstractHook.ts:55-126]()`, serves as the base class for all Java and native hooks. It manages execution variables (`_varMap`), life-cycle checkpoints (`_loadkp`, `_unloadkp`), and hook execution positions (`_before`, `_after`, `_replace`).
*   `HookStrategy`: Defined in `[src/hook/HookStrategy.ts:83-149]()`, represents rules that scan application graphs for patterns and automatically generate instrumentation templates. A strategy holds a `HookStrategySelector` instance along with optional `before`, `after`, and `replace` template fragments.
*   `HookTemplateFragment`: Defined in `[src/hook/HookTemplateFragment.ts:37-78]`, represents a discrete piece of code template attached to a specific injection location (before, after, or replacing a method/function call). It manages weights (`_w`), preprocessing flags (`_preproc`), and event auto-emission (`autoEmit`, `emitEvent`).

### Diagram: Hook Strategy and Fragment Model

```mermaid
graph TD
    A["HookStrategy"] -->|"contains search"| B["HookStrategySelector"]
    A -->|"before fragment"| C["HookTemplateFragment"]
    A -->|"after fragment"| D["HookTemplateFragment"]
    A -->|"replace fragment"| E["HookTemplateFragment"]
    C -->|"generates code via"| F["AbstractHook"]
    D -->|"generates code via"| F
    E -->|"generates code via"| F
    F -->|"bound to"| G["KeyPoint"]
```
Sources: `[src/hook/AbstractHook.ts:55-126]()`, `[src/hook/HookStrategy.ts:83-149]()`, `[src/hook/HookTemplateFragment.ts:37-78]()`

---

## 2. Hook Code Builders (`JavaHookBuilder` and `NativeHookBuilder`)

Once strategies and templates are evaluated against code models, builders compile them into Frida-compatible JavaScript or TypeScript implementations.

*   `JavaHookBuilder`: Located in `[src/hook/builders/JavaHookBuilder.ts:48-186]()`, constructs Frida Java hook code. It translates Java basic types (`ModelBasicType`) and object types (`ModelObjectType`) into Frida-compatible overload signatures and parameter helpers via `makeArgsHelper()` and `makeArgsHelperTS()`.
*   `NativeHookBuilder`: Located in `[src/hook/builders/NativeHookBuilder.ts:52-159]()`, handles native function instrumentation. It processes `ModelVariable` arrays, maps CPU context registers or stack offsets (`getValueFromCpuContext`), and generates memory reading statements (`getReadCodeFor`) using Frida memory APIs such as `readCString`, `readS32`, and `readU32`.

### Diagram: Builder Code Generation Flow

```mermaid
graph TD
    HB["JavaHookBuilder"] -->|"makeArgsHelper()"| JS["Frida Java Overload"]
    NB["NativeHookBuilder"] -->|"makeArgsHelper()"| NS["Frida Native Args/Context"]
    JS -->|"mergeFragments()"| FS["Compiled Frida Script"]
    NS -->|"mergeFragments()"| FS
```
Sources: `[src/hook/builders/JavaHookBuilder.ts:48-186]`, `[src/hook/builders/NativeHookBuilder.ts:52-159]`

---

## 3. Key Points and Injection Timing (`KeyPoint`, `KeyPointManager`, and `KeyPointGenerator`)

Hooks are loaded and unloaded dynamically during application execution at specific application states called Key Points.

*   `KeyPoint`: Defined in `[src/hook/KeyPoint.ts:86-123]()`, models a timestamp or state checkpoint in the target application's runtime. It maintains node associations (`node`), conditions (`condition`), and execution code cache (`code`).
*   `KeyPointManager`: Defined in `[src/hook/KeyPointManager.ts:78-117]()`, orchestrates key point registration and lifecycle state. It provisions built-in internal key points such as binary loading (`_createBinLoadKeyPoint`), Java application load (`_createJavaAppKeyPoint`), and boot readiness (`_createBootReadyKeyPoint`).
*   `KeyPointGenerator`: Defined in `[src/hook/KeyPointGenerator.ts:83-101]()`, acts as a utility to generate injection tokens and language-specific instrumentation stubs for fields and methods.

Sources: `[src/hook/KeyPoint.ts:86-123]()`, `[src/hook/KeyPointManager.ts:78-117]()`, `[src/hook/KeyPointGenerator.ts:83-101]()`

---

## 4. Persistence, Database API & Error Hierarchy

Generated strategies, hooks, sessions, and events are persisted and monitored through specialized database APIs and error wrappers.

*   `HookDbApi`: Defined in `[src/hook/HookDbApi.ts:38-67]()`, provides MongoDB collection wrappers (`strategies`, `fragments`, `sets`, `jhooks`, `nhooks`, `sessions`, `events`) built on top of `ProjectDatabase`.
*   `HookManagerException`: Defined in `[src/errors/HookManagerException.ts:32-79]()`, extends `MonitoredError` to categorize hook-related failures, including syntax errors (`SCRIPT_SYNTAX_ERROR`), compilation failures (`SCRIPT_COMPILATION_FAILED`), and missing fragments.

### Diagram: Hook Persistence and Error Routing

```mermaid
graph TD
    HDB["HookDbApi"] -->|"persists strategies"| S["strategies (MongodbDbCollection)"]
    HDB -->|"persists fragments"| F["fragments (MongodbDbCollection)"]
    HDB -->|"persists Java hooks"| JH["jhooks (MongodbDbCollection)"]
    HDB -->|"persists native hooks"| NH["nhooks (MongodbDbCollection)"]
    HDB -->|"throws on failure"| HME["HookManagerException"]
    HME -->|"extends"| ME["MonitoredError"]
```
Sources: `[src/hook/HookDbApi.ts:38-67]()`, `[src/errors/HookManagerException.ts:32-79]()`

---

# Page: Fuzzing

# Fuzzing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/fuzzing/FuzzManager.ts](src/fuzzing/FuzzManager.ts)
- [src/fuzzing/FuzzSession.ts](src/fuzzing/FuzzSession.ts)
- [src/fuzzing/FuzzTestCase.ts](src/fuzzing/FuzzTestCase.ts)
- [src/fuzzing/common.ts](src/fuzzing/common.ts)
- [src/fuzzing/generator/DictGenerator.ts](src/fuzzing/generator/DictGenerator.ts)
- [src/fuzzing/generator/SqlDictionaries.ts](src/fuzzing/generator/SqlDictionaries.ts)

</details>



## Purpose and Scope
The fuzzing subsystem within Dexcalibur provides an automated dynamic testing framework designed to evaluate application robustness, uncover input validation flaws, and test specific code paths (methods, hooks, or terminal points) with targeted payloads. The subsystem is structured around `FuzzManager` [src/fuzzing/FuzzManager.ts:52-198]() for orchestration, `FuzzSession` [src/fuzzing/FuzzSession.ts:109-384]() for execution context, `FuzzTestCase` [src/fuzzing/FuzzTestCase.ts:47-80]() for individual input mappings, and specialized input/dictionary generators [src/fuzzing/generator/DictGenerator.ts:24-38]() backed by vulnerability payload dictionaries [src/fuzzing/generator/SqlDictionaries.ts:27-188]().

---

## 4.3.1 FuzzManager and Session Orchestration

`FuzzManager` acts as the central coordinator for all fuzzing operations within a `DexcaliburProject` [src/fuzzing/FuzzManager.ts:52-69](). It manages session persistence via the project database, handles active session caching, and bridges event listeners from the global message bus [src/fuzzing/FuzzManager.ts:159-197]().

```mermaid
graph TD
    subgraph "Natural Language Space to Code Entity Space"
      A["Project Context"] --> B["FuzzManager"]
      B --> C["FuzzSession"]
      C --> D["FuzzTestCase"]
    end

    subgraph "Code Entity Space"
      DexcaliburProject["DexcaliburProject.ts"] --> FuzzManager["FuzzManager.ts:52"]
      FuzzManager --> FuzzSession["FuzzSession.ts:109"]
      FuzzSession --> FuzzTestCase["FuzzTestCase.ts:47"]
      FuzzManager --> Bus["Bus.ts (FuzzingEvent)"]
    end

    B -.-> FuzzSession
    C -.-> FuzzTestCase

    style DexcaliburProject fill:#none,stroke:#333,stroke-width:2px
    style FuzzManager fill:#none,stroke:#333,stroke-width:2px
    style FuzzSession fill:#none,stroke:#333,stroke-width:2px
    style FuzzTestCase fill:#none,stroke:#333,stroke-width:2px
```

*Diagram 1: Fuzzing Architecture and Bus Integration mapping natural concepts to code entities.*

Sources: `src/fuzzing/FuzzManager.ts:52-69`, `src/fuzzing/FuzzSession.ts:109-138`, `src/fuzzing/FuzzTestCase.ts:47-80`

### Key Lifecycle Methods in `FuzzManager`
- `getSessionByUID(pUserAccount, pSess)`: Retrieves a persisted session object from the project database [src/fuzzing/FuzzManager.ts:85-91]().
- `createSession(pUserAccount, pOpts)`: Instantiates a new `FuzzSession`, assigns a unique identifier through the project database, and saves it [src/fuzzing/FuzzManager.ts:103-123]().
- `getLiveSession(pSess)`: Looks up active sessions in the local cache, enforcing that master node instances cannot execute live sessions directly [src/fuzzing/FuzzManager.ts:146-152]().
- `registerListener()`: Subscribes to `FuzzingEvent` tokens (`START`, `STOP`, `PAUSE`, `RESUME`, `STEP_START`, `STEP_END`, `STEP_CRASH`) on the message bus to control and monitor active sessions [src/fuzzing/FuzzManager.ts:159-197]().

Sources: `src/fuzzing/FuzzManager.ts:85-197`

---

## 4.3.2 Test Cases and Event Flow

A `FuzzSession` implements the `INode` ORM interface (`NodeInternalType.FUZZ_SESS`) [src/fuzzing/FuzzSession.ts:109-113]() and orchestrates test execution using generators and resolvers. When a session sets a terminal point (`setTerminalPoint`), it can dynamically generate trigger hooks inside the target methods using `_createTriggerFragment` [src/fuzzing/FuzzSession.ts:181-210]().

Each individual testing iteration is encapsulated by `FuzzTestCase` [src/fuzzing/FuzzTestCase.ts:47-80](), which records input value dictionaries (`inputValueDict`) and captures runtime message events (`messages`) dispatched by the instrumented app [src/fuzzing/FuzzTestCase.ts:50-52]().

```mermaid
graph TD
    subgraph "Fuzzing Execution Flow"
      Start["FuzzingEvent.START"] --> Manager["FuzzManager.registerListener()"]
      Manager --> Session["FuzzSession.start()"]
      Session --> Generator["IFuzzGenerator.next()"]
      Generator --> TestCase["FuzzTestCase"]
      TestCase --> Hook["HookManager / Frida Agent"]
      Hook --> Event["RuntimeEvent / FuzzingEvent.STEP_END"]
      Event --> Resolver["IFuzzResolver.process()"]
    end
```

*Diagram 2: Sequence of a Fuzzing Step and Event Resolution.*

Sources: `src/fuzzing/FuzzManager.ts:159-197`, `src/fuzzing/FuzzSession.ts:181-213`, `src/fuzzing/FuzzTestCase.ts:47-75`

Sources: `src/fuzzing/FuzzManager.ts:159-197`, `src/fuzzing/FuzzSession.ts:181-213`, `src/fuzzing/FuzzTestCase.ts:47-75`

---

## 4.3.3 Dictionaries and Input Generators

The fuzzing subsystem relies on generator classes conforming to the `IFuzzGenerator` interface [src/fuzzing/common.ts:54-57]() to produce input values for test cases.

### `DictGenerator`
`DictGenerator` takes a predefined array of payloads (`dict`) and sequentially iterates through them via its `next()` method [src/fuzzing/generator/DictGenerator.ts:24-38]():

```typescript
export class DictGenerator implements IFuzzGenerator {
    dict: any[];
    index: number = 0;
    constructor(pDict: any[]) {
        this.dict = pDict;
    }
    init() {
        this.index = 0;
    }
    next() {
        return this.dict[this.index++];
    }
}
```
Sources: `src/fuzzing/generator/DictGenerator.ts:24-38`

### Payload Dictionaries (`SqlDictionaries.ts`)
Dexcalibur bundles specialized attack vector dictionaries, such as SQL injection payloads, blind injection delays, and authentication bypass strings [src/fuzzing/generator/SqlDictionaries.ts:27-188]():
- `SqlDict_blindInjection`: Time-based and boolean sleep queries (`sleep(5)#`, `pg_sleep(5)--`, `waitfor delay`) [src/fuzzing/generator/SqlDictionaries.ts:27-69]().
- `SqlDict_loginPassword`: Authentication bypass strings (`" or "a"="a`, `admin' or '1'='1`) [src/fuzzing/generator/SqlDictionaries.ts:71-144]().
- `SqlDict_mssqlPayload`: MSSQL-specific command execution and union queries [src/fuzzing/generator/SqlDictionaries.ts:146-171]().
- `SqlDict_mysqlPayload`: MySQL injection tests [src/fuzzing/generator/SqlDictionaries.ts:173-188]().

Sources: `src/fuzzing/generator/DictGenerator.ts:24-38`, `src/fuzzing/generator/SqlDictionaries.ts:27-188`

---

# Page: Devices & Platforms

# Devices & Platforms

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/AdbWrapper.ts](src/AdbWrapper.ts)
- [src/Bridge.ts](src/Bridge.ts)
- [src/Device.ts](src/Device.ts)
- [src/DeviceManager.ts](src/DeviceManager.ts)
- [src/webapi/device.web.api.ts](src/webapi/device.web.api.ts)
- [src/webapi/probe-server.web.api.ts](src/webapi/probe-server.web.api.ts)

</details>



## Purpose & Scope

The Devices & Platforms subsystem manages physical and virtual target environments where applications and binaries are deployed, analyzed, and dynamically instrumented. It abstracts communication channels through bridge interfaces, models device capabilities and kernels, provisions emulators, and coordinates external analysis tools (such as Frida and Radare2). 

As a parent page, this section provides a high-level architecture overview of device management. For deep technical implementation details, refer to the following child pages:
- [Device Manager & ADB Bridges](#5.1)
- [Virtual Devices & Emulators](#5.2)
- [Platform Models & Input Events](#5.3)
- [External Tool Helpers](#5.4)

---

## Device & Bridge Architecture Overview

Dexcalibur interacts with connected hardware and emulators through a unified bridge abstraction layer. The `DeviceManager` coordinates device discovery, state tracking, and persistence, while concrete implementations like `AdbWrapper` handle platform-specific protocol execution (such as ADB commands, file pushing/pulling, and shell spawning).

```mermaid
graph TD
    DM["DeviceManager"] -->|manages| DEV["Device"]
    DM -->|uses| BSF["BridgeSuperFactory"]
    BSF -->|creates| ADB["AdbWrapper"]
    ADB -.implements.-> BRG["IBridge"]
    DEV -->|bound to| BRG

    subgraph "Code Entity Space"
        DM
        DEV
        BSF
        ADB
        BRG
    end
```
*Sources: [src/DeviceManager.ts:84-190](), [src/Device.ts:130-187](), [src/Bridge.ts:56-226](), [src/AdbWrapper.ts:101-140]()*

---

## 5.1 Device Manager & ADB Bridges

The `DeviceManager` class (`[src/DeviceManager.ts:84-112]`) serves as the central registry for all connected targets. Devices are represented as persistent entities via the `Device` class (`[src/Device.ts:130-187]()`), which implements the `INode` interface for storage in the engine database. 

Communication over Android Debug Bridge is encapsulated by `AdbWrapper` (`[src/AdbWrapper.ts:101-115]()`), which implements the `IBridge` interface (`[src/Bridge.ts:56-180]()`). This enables unified execution of shell commands, privilege escalation strategies (EoP via `su` or root), app installations, and file system traversals exposed through `DEVICE_WEB_API` (`[src/webapi/device.web.api.ts:50-112]()`) and the probe server (`[src/webapi/probe-server.web.api.ts:35-99]()`).

For complete details on enrollment workflows, device profiling options, and bridge commands, see [Device Manager & ADB Bridges](#5.1).

*Sources: [src/DeviceManager.ts:84-190](), [src/Device.ts:130-187](), [src/Bridge.ts:56-180](), [src/AdbWrapper.ts:101-115](), [src/webapi/device.web.api.ts:50-112](), [src/webapi/probe-server.web.api.ts:35-99]*

---

## 5.2 Virtual Devices & Emulators

Dexcalibur features automated provisioning for virtual devices and Android Virtual Devices (AVDs). The `VirtualDeviceFactory` automates emulator generation, configuration tuning, and lifecycle control (startup, shutdown, and process monitoring). Templates define baseline properties for emulated targets to ensure reproducible analysis environments.

For complete details on AVD/AEMU helper utilities, device template schemas, and emulator configuration parameters, see [Virtual Devices & Emulators](#5.2).

*Sources: [src/DeviceManager.ts:43-53]()*

---

## 5.3 Platform Models & Input Events

Platform modeling tracks OS versions, SDK levels, kernel architectures, and subsystem capabilities through `PlatformManager` and associated profile structures. Additionally, the platform subsystem captures input events, coordinates touch/key injection, and manages device-level recording sessions for automated user-journey analysis.

For complete details on kernel modeling, input subsystems, and recording sessions, see [Platform Models & Input Events](#5.3).

*Sources: [src/DeviceManager.ts:31-32](), [src/Device.ts:28-29]*

---

## 5.4 External Tool Helpers

Binary analysis and instrumentation rely heavily on external tools. Dexcalibur integrates these utilities through dedicated helper classes and the `External` abstraction layer. This includes `FridaHelper` for dynamic instrumentation server management, `R2Helper` for Radare2 binary parsing, along with specialized helpers for APKs, DEX files, and archive extraction via Binwalk.

```mermaid
graph TD
    EXT["External Abstraction"] --> FH["FridaHelper"]
    EXT --> R2["R2Helper"]
    EXT --> AH["ApkHelper"]
    EXT --> DH["DexHelper"]
    FH -->|controls| PROBE["Probe Server API"]

    subgraph "Code Entity Space"
        EXT
        FH
        R2
        AH
        DH
        PROBE
    end
```
*Sources: [src/DeviceManager.ts:34-36](), [src/webapi/probe-server.web.api.ts:35-99]*

For complete details on tool wrappers, process execution abstractions, and binary utility integrations, see [External Tool Helpers](#5.4).

---

# Page: Device Manager & ADB Bridges

# Device Manager & ADB Bridges

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/AdbWrapper.ts](src/AdbWrapper.ts)
- [src/Bridge.ts](src/Bridge.ts)
- [src/Device.ts](src/Device.ts)
- [src/DeviceManager.ts](src/DeviceManager.ts)
- [src/core/IStringIndex.ts](src/core/IStringIndex.ts)
- [src/credentials/TestCredentials.ts](src/credentials/TestCredentials.ts)
- [src/device/DeviceProfile.ts](src/device/DeviceProfile.ts)
- [src/device/DeviceProfileFactory.ts](src/device/DeviceProfileFactory.ts)
- [src/device/GenericDeviceProfile.ts](src/device/GenericDeviceProfile.ts)
- [src/errors/AbiException.ts](src/errors/AbiException.ts)
- [src/errors/DeviceManagerException.ts](src/errors/DeviceManagerException.ts)
- [src/errors/HookScriptBuilderException.ts](src/errors/HookScriptBuilderException.ts)
- [src/errors/JavaHookBuilderException.ts](src/errors/JavaHookBuilderException.ts)
- [src/webapi/device.web.api.ts](src/webapi/device.web.api.ts)
- [src/webapi/probe-server.web.api.ts](src/webapi/probe-server.web.api.ts)

</details>



## Purpose and Scope
This page details the device management subsystem in Dexcalibur, which coordinates physical and virtual devices, communication bridges, device profiling, enrollment strategies, and remote control endpoints. The core components include `DeviceManager`, the `Device` persistence entity, the `IBridge` abstraction layer with `AdbWrapper`, and the associated `DEVICE_WEB_API` and probe server routing.

---

## 1. Device Manager & Device Entity

The device management subsystem is anchored by `DeviceManager`, which maintains the registry of connected hardware and virtual devices, tracks bridge capabilities, and coordinates device discovery and compatibility checks.

`DeviceManager` is initialized with an active `DexcaliburEngine` instance [src/DeviceManager.ts:138-190] and instantiates the default `BridgeSuperFactory` utilizing `AdbWrapperFactory` configured with the host `adb` binary path. It exposes methods such as `searchCompatibleDevice()` to match target operating systems and application units against available devices [src/DeviceManager.ts:201-209].

The `Device` class implements the `INode` interface from the Dexcalibur ORM ecosystem [src/Device.ts:130-187], enabling properties like `uid`, `id`, `type` (OperatingSystem), `model`, `product`, and nested `platform` definitions to be persisted or serialized.

```mermaid
classDiagram
    direction TB
    class "DexcaliburEngine" as DexcaliburEngine {
        +getToolManager()
    }
    class "DeviceManager" as DeviceManager {
        +BridgeSuperFactory bridgeFactory
        +Record devices
        +searchCompatibleDevice()
    }
    class "Device" as Device {
        +String uid
        +String id
        +OperatingSystem type
        +String model
        +Platform platform
        +getDefaultBridge()
    }
    class "BridgeSuperFactory" as BridgeSuperFactory {
        +getFactory()
    }

    DexcaliburEngine --> DeviceManager : "initializes"
    DeviceManager --> Device : "manages"
    DeviceManager --> BridgeSuperFactory : "owns"
```
*Sources: [src/DeviceManager.ts:138-190](), [src/Device.ts:130-187](), [src/Bridge.ts:197-226]()*

---

## 2. Bridges and ADB Wrapper

Communication with target devices is abstracted through the `IBridge` interface [src/Bridge.ts:56-180], which defines a uniform contract for shell execution, file transfer (`pull`, `push`), package listing, and process monitoring.

`AdbWrapper` implements `IBridge` to manage devices connected via Android Debug Bridge (`adb`) [src/AdbWrapper.ts:101-227]. It supports both USB (`U`) and TCP/WIFI (`T`) transport modes and manages privilege escalation (Elevation of Privilege / EoP) through `PrivilegedExecutionStrategy` objects (e.g., standard `su` shell execution or emulator `root` triggers) [src/AdbWrapper.ts:184-227].

The `BridgeSuperFactory` acts as a registry for bridge factories, resolving specific transport implementations based on protocol prefixes (e.g., `adb+usb`, `adb+tcp`) [src/Bridge.ts:197-226].

```mermaid
graph TD
    subgraph "Bridge Subsystem"
        IBridge["IBridge interface"]
        AdbWrapper["AdbWrapper class"]
        BridgeSuperFactory["BridgeSuperFactory"]
        AdbWrapperFactory["AdbWrapperFactory"]
    end

    BridgeSuperFactory -->|registers| AdbWrapperFactory
    AdbWrapperFactory -->|instantiates| AdbWrapper
    AdbWrapper -.implements.- IBridge
    AdbWrapper -->|executes| PrivilegedExecutionStrategy["PrivilegedExecutionStrategy"]
```
*Sources: [src/Bridge.ts:56-226](), [src/AdbWrapper.ts:101-227]()*

---

## 3. Device Enrollment & Profiling

Device enrollment registers a device into a Dexcalibur workspace with specific configuration options defined by `DeviceEnrollmentOptions` [src/DeviceManager.ts:71-77], including `eopStrategy`, Frida settings, and `profiling` options.

Profiling gathers system properties, trust configurations, build metadata, and network topologies through `DeviceProfile` [src/device/DeviceProfile.ts:72-153]. The `DeviceProfileFactory` dynamically instantiates subclasses (such as `AndroidDeviceProfile` or `GenericDeviceProfile`) depending on the target `OperatingSystem` [src/device/DeviceProfileFactory.ts:27-49].

```mermaid
graph LR
    Device["Device entity"] -->|profiled by| DeviceProfile["DeviceProfile"]
    DeviceProfileFactory["DeviceProfileFactory"] -->|creates| DeviceProfile
    DeviceProfile --> SystemProfile["GenericSystemProfile"]
    DeviceProfile --> TrustProfile["GenericTrustProfile"]
    DeviceProfile --> BuildProfile["GenericBuildProfile"]
    DeviceProfile --> NetworkProfile["GenericNetworkProfile"]
```
*Sources: [src/DeviceManager.ts:71-77](), [src/device/DeviceProfile.ts:72-153](), [src/device/DeviceProfileFactory.ts:27-49]()*

---

## 4. Web APIs & Probe Server

Device-related operations are exposed to the web front-end via `DEVICE_WEB_API` and `PROBE_SERVER_WEB_API`.

`DEVICE_WEB_API` (defined in `src/webapi/device.web.api.ts:50-112`) manages filesystem navigation and content retrieval endpoints (`/fs/list`, `/fs/content`) utilizing the target device's default bridge under user or privileged contexts.

`PROBE_SERVER_WEB_API` (defined in `src/webapi/probe-server.web.api.ts:35-99`) controls the lifecycle of the Frida instrumentation agent on the target device via `FridaHelper`:
- `/start`: Initiates the Frida server agent with timeout and privilege parameters [src/webapi/probe-server.web.api.ts:37-99].
- `/stop`: Terminates the running Frida server instance [src/webapi/probe-server.web.api.ts:101-143].
- `/status`: Queries the active status of the probe server [src/webapi/probe-server.web.api.ts:146-179].

```mermaid
sequenceDiagram
    participant WebClient as "WebClient"
    participant ProbeAPI as "PROBE_SERVER_WEB_API"
    participant FridaH as "FridaHelper"
    participant Dev as "Device"

    WebClient->>ProbeAPI: POST /start (dev, privileged, timeout)
    ProbeAPI->>Dev: Resolve Device instance
    ProbeAPI->>FridaH: startServer(device, options)
    FridaH-->>ProbeAPI: boolean (success)
    ProbeAPI-->>WebClient: Send Success Response
```
*Sources: [src/webapi/device.web.api.ts:50-112](), [src/webapi/probe-server.web.api.ts:35-179]()`

---

# Page: Virtual Devices & Emulators

# Virtual Devices & Emulators

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/CoreConst.ts](src/CoreConst.ts)
- [src/DexcaliburUpdater.ts](src/DexcaliburUpdater.ts)
- [src/analyzer/CompositionAnalyzer.ts](src/analyzer/CompositionAnalyzer.ts)
- [src/device/error/VirtualDeviceFactoryException.ts](src/device/error/VirtualDeviceFactoryException.ts)
- [src/device/maker/AemuHelper.ts](src/device/maker/AemuHelper.ts)
- [src/device/maker/AndroidVirtualDeviceFactory.ts](src/device/maker/AndroidVirtualDeviceFactory.ts)
- [src/device/maker/AvdHelper.ts](src/device/maker/AvdHelper.ts)
- [src/device/maker/DeviceInstance.ts](src/device/maker/DeviceInstance.ts)
- [src/device/maker/EmulatorOption.ts](src/device/maker/EmulatorOption.ts)
- [src/device/maker/VdevEvent.ts](src/device/maker/VdevEvent.ts)
- [src/device/maker/VirtualDeviceFactory.ts](src/device/maker/VirtualDeviceFactory.ts)
- [src/device/template/DeviceTemplate.ts](src/device/template/DeviceTemplate.ts)
- [src/elixir/ElixirInstructionBuilder.ts](src/elixir/ElixirInstructionBuilder.ts)
- [src/elixir/common.ts](src/elixir/common.ts)
- [src/emulator/EmulatorConfig.ts](src/emulator/EmulatorConfig.ts)
- [src/internals/patches.ts](src/internals/patches.ts)

</details>



## Purpose & Scope
This page details the virtual device provisioning, template management, and emulator integration subsystems of Dexcalibur. It covers how `VirtualDeviceFactory` coordinates device allocation, how `DeviceTemplate` defines persistent configurations, and how Android emulators (AEMU) are spawned, monitored, and managed via `AndroidVirtualDeviceFactory` and `AemuHelper`.

Sources: `[src/device/maker/VirtualDeviceFactory.ts:37-39]()`

---

## Virtual Device Factory (`VirtualDeviceFactory`)

The `VirtualDeviceFactory` class is the primary orchestration entry point for allocating, starting, stopping, and destroying virtual and physical devices. It enforces access control policies using `AccessControl` before delegating platform-specific actions to handlers like `AndroidVirtualDeviceFactory`.

```mermaid
graph TD
    subgraph "Code Entity Space"
        UA["UserAccount"]
        DT["DeviceTemplate"]
        VDF["VirtualDeviceFactory"]
        AC["AccessControl"]
        AVDF["AndroidVirtualDeviceFactory"]
        DM["DeviceManager"]
    end

    UA -->|pUserAccount| VDF
    DT -->|pTemplate| VDF
    VDF -->|isAuthorized| AC
    VDF -->|OS check OperatingSystem.ANDROID| AVDF
    AVDF -->|save| DM
```
Sources: `[src/device/maker/VirtualDeviceFactory.ts:39-78]()`

Key methods in `VirtualDeviceFactory`:
- `provisionDevice(pUserAccount, pTemplate, pOrg)`: Validates allocation rights (`DEV_ALLOC_VIRT` or `DEV_ALLOC_PHY`) and delegates to OS-specific factories `[src/device/maker/VirtualDeviceFactory.ts:57-78]()`.
- `startDevice(pUserAccount, pDevice)`: Checks `DEV_INS_START` permissions and initiates runtime startup `[src/device/maker/VirtualDeviceFactory.ts:103-123]()`.
- `stopDevice(pUserAccount, pDevice, pInstance)`: Enforces `DEV_INS_KILL` rules to terminate device instances `[src/device/maker/VirtualDeviceFactory.ts:133-149]()`.

Sources: `[src/device/maker/VirtualDeviceFactory.ts:39-150]()`

---

## Device Templates (`DeviceTemplate`)

Device templates encapsulate immutable structural options for target environments. Implemented as an ORM node (`DeviceTemplate`), they register with the engine database (`ENGINE_DB`) under the node type `device_template`.

```mermaid
graph TD
    subgraph "Code Entity Space"
        INode["INode"]
        Auditable["Auditable"]
        DT["DeviceTemplate"]
        Type["DeviceTemplate.TYPE"]
    end

    Auditable -->|extends| DT
    DT -.implements.-> INode
    Type -->|defines schema| DT
```
Sources: `[src/device/template/DeviceTemplate.ts:62-104]()`

Properties stored on `DeviceTemplate`:
- `uuid`: Primary key string identifier `[src/device/template/DeviceTemplate.ts:74]()`.
- `os`: Target `OperatingSystem` enumeration (e.g., `OperatingSystem.ANDROID`) `[src/device/template/DeviceTemplate.ts:77]()`.
- `arch`: Target `Architecture` (e.g., `Architecture.AARCH64`) `[src/device/template/DeviceTemplate.ts:78]()`.
- `virtual`: Boolean flag indicating if the template targets an emulator `[src/device/template/DeviceTemplate.ts:82]()`.
- `extra`: Record of auxiliary metadata blob properties `[src/device/template/DeviceTemplate.ts:84]()`.

Sources: `[src/device/template/DeviceTemplate.ts:62-138]()`

---

## Android Virtual Devices & AEMU Helpers

Android device emulation is managed via `AndroidVirtualDeviceFactory`, `AvdHelper`, and `AemuHelper`. When provisioning an Android virtual device, the system allocates consecutive local ports for the console and ADB interfaces, falling within the range `ADB_CONSOLE_PORT_MIN` (5554) to `ADB_CONSOLE_PORT_MAX` (5682).

```mermaid
graph TD
    subgraph "Code Entity Space"
        AVDF["AndroidVirtualDeviceFactory"]
        AvdHelp["AvdHelper"]
        AemuHelp["AemuHelper"]
        DM["DeviceManager"]
        DI["DeviceInstance"]
    end

    AVDF -->|createDevice| AvdHelp
    AVDF -->|findFreeAdbPort| AVDF
    AVDF -->|firstStart| AemuHelp
    AVDF -->|scan and enroll| DM
    AVDF -->|createDeviceInstance| DI
```
Sources: `[src/device/maker/AndroidVirtualDeviceFactory.ts:38-107]()`

Port allocation logic scans existing active devices managed by `DeviceManager` to locate a free even-numbered console port, ensuring the adjacent odd-numbered port is available for ADB connection:
- `findFreeAdbPort()`: Iterates through busy ports, incrementing by 2 to satisfy console/adb bindings `[src/device/maker/AndroidVirtualDeviceFactory.ts:112-133]()`.
- `AemuHelper`: Wraps emulator CLI options (`-memory`, `-wipe-data`, `-port`, `-engine`, etc.) defined in `AemuHelper.options` `[src/device/maker/AemuHelper.ts:99-149]()`.

Sources: `[src/device/maker/AndroidVirtualDeviceFactory.ts:112-133](), [src/device/maker/AemuHelper.ts:99-149]()`

---

## Running Instances & Configuration (`DeviceInstance`, `EmulatorConfig`)

Runtime activity for virtual devices is tracked via `DeviceInstance` and configured via `EmulatorConfig`.

- `DeviceInstance`: An ORM-backed node (`device_instance`) recording runtime parameters including OS process ID (`pid`), device UUID reference, start/stop timestamps, and session logs `[src/device/maker/DeviceInstance.ts:62-76]()`. Its unique identifier is computed via a SHA-256 hash of the device, PID, and start time `[src/device/maker/DeviceInstance.ts:94]()`.
- `EmulatorConfig`: Manages memory region layouts (`memRegions`), binary inputs (`inputs`), CPU contexts (`cpuContext`), and analysis session boundaries (`sessions`) for low-level emulation targets `[src/emulator/EmulatorConfig.ts:40-129]()`.

Sources: `[src/device/maker/DeviceInstance.ts:62-136](), [src/emulator/EmulatorConfig.ts:40-129]()`

---

# Page: Platform Models & Input Events

# Platform Models & Input Events

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/AppPackage.ts](src/AppPackage.ts)
- [src/ModelSyscall.ts](src/ModelSyscall.ts)
- [src/android/AndroidInputEvent.ts](src/android/AndroidInputEvent.ts)
- [src/android/profiles/AndroidInputProfile.ts](src/android/profiles/AndroidInputProfile.ts)
- [src/android/profiles/AndroidSystemProfile.ts](src/android/profiles/AndroidSystemProfile.ts)
- [src/deviceEvent/AndroidEventRecordSession.ts](src/deviceEvent/AndroidEventRecordSession.ts)
- [src/deviceEvent/InputEventCode.ts](src/deviceEvent/InputEventCode.ts)
- [src/deviceEvent/InputEventType.ts](src/deviceEvent/InputEventType.ts)
- [src/graphics/models/ModelUiComponent.ts](src/graphics/models/ModelUiComponent.ts)
- [src/graphics/models/ModelUiComponentType.ts](src/graphics/models/ModelUiComponentType.ts)
- [src/graphics/models/ModelUiEvent.ts](src/graphics/models/ModelUiEvent.ts)
- [src/graphics/models/ModelUiEventType.ts](src/graphics/models/ModelUiEventType.ts)
- [src/graphics/models/ModelUiRole.ts](src/graphics/models/ModelUiRole.ts)
- [src/graphics/presets/cmptypes.presets.ts](src/graphics/presets/cmptypes.presets.ts)
- [src/platform/DeviceEventCollector.ts](src/platform/DeviceEventCollector.ts)
- [src/platform/EventRecordSession.ts](src/platform/EventRecordSession.ts)
- [src/platform/InputEvent.ts](src/platform/InputEvent.ts)
- [src/platform/InputSubsystem.ts](src/platform/InputSubsystem.ts)
- [src/platform/Platform.ts](src/platform/Platform.ts)
- [src/platform/kernels/common/Kernel.ts](src/platform/kernels/common/Kernel.ts)
- [src/platform/kernels/common/KernelFactory.ts](src/platform/kernels/common/KernelFactory.ts)
- [src/platform/kernels/linux/LinuxInputEventCodes.ts](src/platform/kernels/linux/LinuxInputEventCodes.ts)
- [src/platform/kernels/linux/LinuxKernel.ts](src/platform/kernels/linux/LinuxKernel.ts)
- [test/AndroidPhysicalEventWrapper.test.ts](test/AndroidPhysicalEventWrapper.test.ts)
- [test/DeviceEventCollector.test.ts](test/DeviceEventCollector.test.ts)

</details>



## Purpose & Scope
This page details Dexcalibur’s platform modeling, kernel definition layer, input subsystems, and device event collection mechanism. It covers how target execution environments (such as Android, Linux, or custom firmware platforms) are structured using `Platform` and kernel information (`KernelInfo`), how physical or virtual input devices are cataloged via input subsystems (`InputSubsystem`, `InputDeviceType`), and how raw input events are streamed, parsed, and recorded through `DeviceEventCollector` and `EventRecordSession`.

---

## 1. Platform Models & Kernels

Dexcalibur models target environments using the `Platform` class, which captures operating system parameters, hardware architectures, binaries, and kernel specifications (`src/platform/Platform.ts:1-170]`). Platforms can represent physical devices, virtual machine images, or containerized environments.

Kernels and their hardware interaction capabilities are represented through a modular factory and info catalog pattern:
- **`KernelInfo`**: Encapsulates target OS versions, architectures, and input subsystems (`src/platform/kernels/common/Kernel.ts`()).
- **`KernelInfoFactory`**: Retrieves or instantiates kernel descriptors for specific architecture/OS combinations (`src/platform/kernels/common/KernelFactory.ts`()).
- **`LinuxKernel` / `LinuxKernelInfo_aarch64_v4`**: Provides concrete implementations for Linux and Android AARCH64 kernel variants, registering event interfaces, fingerprint readers, and haptic feedback devices (`src/platform/kernels/linux/LinuxKernel.ts:47-130]`).

```mermaid
graph TD
    Platform["Platform (src/platform/Platform.ts)"] --> KernelInfo["KernelInfo (src/platform/kernels/common/Kernel.ts)"]
    KernelInfoFactory["KernelInfoFactory (src/platform/kernels/common/KernelFactory.ts)"] --> KernelInfo
    KernelInfo --> LinuxKernelInfo["LinuxKernelInfo_aarch64_v4 (src/platform/kernels/linux/LinuxKernel.ts)"]
    LinuxKernelInfo --> InputSubsystem["InputSubsystem (src/platform/InputSubsystem.ts)"]
```
*Sources: `src/platform/Platform.ts:1-170]`, `src/platform/kernels/common/Kernel.ts]`, `src/platform/kernels/common/KernelFactory.ts]`, `src/platform/kernels/linux/LinuxKernel.ts:47-130]*`

---

## 2. Input Subsystems & Device Profiling

The input subsystem models the kernel input event interface (`/dev/input/event*`), allowing Dexcalibur to inspect connected peripherals, touchscreens, keyboards, and custom hardware buttons.

- **`InputSubsystem`**: Aggregates `InputDeviceType` definitions [src/platform/kernels/linux/LinuxKernel.ts:58-128]().
- **`InputDeviceType`**: Defines matching path patterns (e.g., `/^\/dev\/input\/event(?<num>\d+)$/`) and associated event types (`InputEventType`) [src/platform/kernels/linux/LinuxKernel.ts:61-94]().
- **`AndroidInputProfile`**: Scans and profiles input devices during device enrollment, merging kernel-level knowledge bases with actual device properties [src/android/profiles/AndroidInputProfile.ts:63-169]().

```mermaid
graph TD
    AndroidInputProfile["AndroidInputProfile (src/android/profiles/AndroidInputProfile.ts)"] --> KernelInfo["KernelInfo"]
    KernelInfo --> InputSubsystem["InputSubsystem"]
    InputSubsystem --> InputDeviceType["InputDeviceType (src/platform/kernels/common/InputDeviceType.ts)"]
    InputDeviceType --> InputEventType["InputEventType (src/platform/InputEventType.ts)"]
```
*Sources: `src/android/profiles/AndroidInputProfile.ts:63-169]`, `src/platform/kernels/linux/LinuxKernel.ts:47-130]*`

---

## 3. Device Event Collection & Recording Sessions

To automate interaction testing and replay user gestures, Dexcalibur captures raw input streams from the kernel event nodes.

### Core Components
- **`DeviceEventCollector`**: Spawns monitoring processes (e.g., `cat /dev/input/eventX`) via an `IBridge` instance, reads raw buffers from `stdout`, and delegates decoding to an `IInputDeviceDecoder` (`src/platform/DeviceEventCollector.ts:33-94]`).
- **`EventRecordSession`**: Manages the lifecycle of an active recording session, buffering incoming `InputEvent` records tied to a specific device and input source (`src/platform/EventRecordSession.ts`()).
- **`AndroidEventRecordSession`**: Legacy or direct record session wrapper utilizing `getevent`-style raw binary chunk parsing (`src/deviceEvent/AndroidEventRecordSession.ts:32-143]`).

### Event Codes & Types
- **`AndroidInputEvent` / `InputEventCode`**: Exhaustive mappings of Linux/Android input event codes (`EV_KEY`, `EV_ABS`, `EV_SYN`, `SYN_REPORT`, `KEY_A`, etc.) (`src/android/AndroidInputEvent.ts:33-114]`).
- **`LinuxInputDeviceDecoder`**: Parses binary input structs (`struct input_event` containing timeval seconds, microseconds, type, code, and value) from raw buffers into structured `InputEvent` objects (`src/platform/kernels/linux/LinuxInputDeviceDecoder.ts]`, `src/platform/DeviceEventCollector.ts:92-94]`).

```mermaid
graph TD
    Bridge["IBridge (src/Bridge.ts)"] -->|Spawns cat /dev/input/eventX| DeviceEventCollector["DeviceEventCollector (src/platform/DeviceEventCollector.ts)"]
    DeviceEventCollector -->|Passes Buffer Chunk| Decoder["LinuxInputDeviceDecoder (src/platform/kernels/linux/LinuxInputDeviceDecoder.ts)"]
    Decoder -->|Decodes InputEvent[]| Session["EventRecordSession (src/platform/EventRecordSession.ts)"]
    Session -->|Stores Stream| RecordedEvents["Recorded Input Events"]
```
*Sources: `src/platform/DeviceEventCollector.ts:33-94]`, `src/deviceEvent/AndroidEventRecordSession.ts:32-143]`, `src/android/AndroidInputEvent.ts:33-114]*`

---

# Page: External Tool Helpers

# External Tool Helpers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/ApkHelper.ts](src/ApkHelper.ts)
- [src/BinwalkHelper.ts](src/BinwalkHelper.ts)
- [src/DexHelper.ts](src/DexHelper.ts)
- [src/FridaHelper.ts](src/FridaHelper.ts)
- [src/JavaHelper.ts](src/JavaHelper.ts)
- [src/R2Factory.ts](src/R2Factory.ts)
- [src/R2Helper.ts](src/R2Helper.ts)
- [src/ShellHelper.ts](src/ShellHelper.ts)
- [src/SmaliDisassembler.ts](src/SmaliDisassembler.ts)
- [src/errors/GlobalSettingsException.ts](src/errors/GlobalSettingsException.ts)
- [src/errors/RuntimeSecurityException.ts](src/errors/RuntimeSecurityException.ts)
- [src/external/External.ts](src/external/External.ts)
- [src/external/R2Pipe.ts](src/external/R2Pipe.ts)

</details>



This page details Dexcalibur's external tool abstraction layer and the specific helper wrappers (`FridaHelper`, `RadareHelper`, `ApkHelper`, `DexHelper`, `BinwalkHelper`, `JavaHelper`, and `ShellHelper`) used to interface with underlying host binaries, runtimes, and reverse-engineering engines.

---

## 1. The External Abstraction Layer (`Tool`, `ExternalHelper`, `ToolManager`)

Dexcalibur isolates external binary dependencies (such as Java, Frida, Radare2, Apktool, Baksmali, and Binwalk) using an object-oriented wrapper pattern found in `src/external/External.ts`. 

- **`Tool`**: Represents an individual external binary/tool, storing its UID, configured file path (`_p`), and version (`_v`) [src/external/External.ts:36-102]().
- **`ExternalHelper`**: Serves as the base class for all tool-specific helper classes [src/external/External.ts:114-188](). It provides static initialization against `Tool` instances via `ExternalHelper.init(pTool)` [src/external/External.ts:146-148](), executable path resolution via `ExternalHelper.getExtPath()` [src/external/External.ts:158-167](), and execution context/workflow tracking through `Workflow` integration [src/external/External.ts:175-187]().
- **`ToolManager`**: Manages the dictionary of configured external tools [src/external/External.ts:197-241]() read from global engine settings.

```mermaid
graph TD
    ToolManager["External.ToolManager"] -->|instantiates| Tool["External.Tool"]
    ExternalHelper["External.ExternalHelper"] -->|references| Tool
    ExternalHelper -->|subclassed by| FridaHelper["FridaHelper"]
    ExternalHelper -->|subclassed by| RadareHelper["RadareHelper"]
    ExternalHelper -->|subclassed by| ApkHelper["ApkHelper"]
    ExternalHelper -->|subclassed by| DexHelper["DexHelper"]
    ExternalHelper -->|subclassed by| BinwalkHelper["BinwalkHelper"]
    ExternalHelper -->|subclassed by| JavaHelper["JavaHelper"]
    ExternalHelper -->|subclassed by| ShellHelper["ShellHelper"]

    subgraph "Code Entity Space"
        ToolManager
        Tool
        ExternalHelper
        FridaHelper
        RadareHelper
        ApkHelper
        DexHelper
        BinwalkHelper
        JavaHelper
        ShellHelper
    end
```

Sources: `src/external/External.ts`

---

## 2. Frida Instrumentation Helper (`FridaHelper`)

`FridaHelper` extends `External.ExternalHelper` and provides methods for dynamic binary instrumentation, device interaction, and session management using the `frida` Node.js module.

### Core Capabilities
- **Execution Modes**: Supports `FridaHelper.SPAWN` (`0x1`), `FridaHelper.ATTACH_BY_NAME` (`0x2`), and `FridaHelper.ATTACH_BY_PID` (`0x3`) [src/FridaHelper.ts:60-63]().
- **Session Orchestration**: `FridaHelper.exec()` initializes target processes or connects to running application pids on targeted `Device` instances [src/FridaHelper.ts:158-205]().
- **Server Deployment**: Manages installation configurations (`FridaInstallOptions`) including offline binaries, custom remote release paths, and device-side binary placement (`/data/local/tmp/frida-server`) [src/FridaHelper.ts:86-114]().

Sources: `src/FridaHelper.ts`

---

## 3. Radare2 & `R2Pipe` Integration (`RadareHelper`, `R2Pipe`, `RadareFactory`)

Native binary analysis is delegated to Radare2 via `RadareHelper` (implementing `INativeHelper`) [src/R2Helper.ts:185-186]() and managed through `RadareFactory` [src/R2Factory.ts:30-82]().

### Data Flow & Architecture
- **`R2Pipe`**: Manages low-level command dispatching to a local or remote `radare2` instance over standard I/O pipes or HTTP ports (`R2Pipe.open()`, `R2Pipe.getPort()`) [src/external/R2Pipe.ts:95-217](). Commands are serialized through an RxJS `Subject<R2Cmd>` queue [src/external/R2Pipe.ts:122-125]().
- **`RadareHelper`**: Implements high-level native queries (sections, functions, symbols, types) translating raw R2 JSON outputs into Dexcalibur model objects (`ModelExecutableSection`, `ModelFunction`, `ModelCpuInstruction`, etc.) [src/R2Helper.ts:25-46]().
- **`RadareFactory`**: Instantiates and caches per-file helper instances supporting both local spawned processes (`newLocalInstance`) and remote HTTP targets (`newRemoteInstance`) [src/R2Factory.ts:30-82]().

```mermaid
graph TD
    RadareFactory["RadareFactory"] -->|creates| RadareHelper["RadareHelper"]
    RadareHelper -->|wraps| R2Pipe["R2Pipe"]
    R2Pipe -->|spawns / communicates| Radare2Process["radare2 binary"]
    R2Pipe -->|publishes commands via| RxSubject["Subject<R2Cmd>"]

    subgraph "Natural Language & Code Space"
        RadareFactory
        RadareHelper
        R2Pipe
        RxSubject
        Radare2Process
    end
```

Sources: `src/R2Helper.ts`, `src/R2Factory.ts`, `src/external/R2Pipe.ts`

---

## 4. APK and DEX Extraction Helpers (`ApkHelper`, `DexHelper`)

Static unpacking of Android packages and Dalvik bytecode disassembly rely on Java-based tools wrapped by `ApkHelper` and `DexHelper`.

### `ApkHelper` (Apktool)
- Handles APK extraction and resource decoding using `apktool.jar` [src/ApkHelper.ts:62-69]().
- Supports options such as `-r` (`no_res`), `-m` (`match`), and `-f` (`force`), alongside JDK Zip64 validation workarounds (`disableZip64ExtraFieldValidation`) [src/ApkHelper.ts:107-143]().

### `DexHelper` (Baksmali)
- Handles `.dex` disassembly into Smali source code using `baksmali.jar` [src/DexHelper.ts:46-60]().
- `DexHelper.disassemble()` executes the baksmali CLI utility via `child_process.execFile` [src/DexHelper.ts:118-140]().

Sources: `src/ApkHelper.ts`, `src/DexHelper.ts`

---

## 5. Binary and Utility Helpers (`BinwalkHelper`, `JavaHelper`, `ShellHelper`)

### `BinwalkHelper`
- Implements `IFileAnalyzer` to scan firmware or binary structures for embedded file formats and magic bytes [src/BinwalkHelper.ts:44-55]().
- Parses command-line output into structured `ModelFile` and `ModelFileSection` objects [src/BinwalkHelper.ts:79-134]().

### `JavaHelper`
- Resolves the system Java Runtime Environment (JRE) path via `DEXCALIBUR_JAVA` environment variables or tool configuration [src/JavaHelper.ts:29-37]().
- Verifies JRE installation integrity using `--version` checks [src/JavaHelper.ts:40-54]().

### `ShellHelper`
- Provides platform-aware shell command execution and character escaping (`escapeMSDOS` for Windows `cmd.exe`, `espaceShell` for POSIX `/bin/sh`) [src/ShellHelper.ts:33-98]().

Sources: `src/BinwalkHelper.ts`, `src/JavaHelper.ts`, `src/ShellHelper.ts`

---

# Page: Audit & Assurance

# Audit & Assurance

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/NodeSchema.ts](src/NodeSchema.ts)
- [src/audit/AuditManager.ts](src/audit/AuditManager.ts)
- [src/audit/SignatureServerAPI.ts](src/audit/SignatureServerAPI.ts)
- [src/audit/common/Asset.ts](src/audit/common/Asset.ts)
- [src/audit/common/AssuranceModel.ts](src/audit/common/AssuranceModel.ts)
- [src/audit/common/AssuranceReport.ts](src/audit/common/AssuranceReport.ts)
- [src/audit/common/AssuranceScanner.ts](src/audit/common/AssuranceScanner.ts)
- [src/audit/common/Control.ts](src/audit/common/Control.ts)
- [src/audit/common/ControlAssessment.ts](src/audit/common/ControlAssessment.ts)
- [src/audit/common/GenericScanner.ts](src/audit/common/GenericScanner.ts)
- [src/audit/errors/AuditManagerException.ts](src/audit/errors/AuditManagerException.ts)
- [src/audit/scanner/PrivacyScanner.ts](src/audit/scanner/PrivacyScanner.ts)
- [src/webapi/audit.web.api.ts](src/webapi/audit.web.api.ts)

</details>



## Purpose and Scope
The Audit & Assurance subsystem in Dexcalibur provides automated security, privacy, and compliance assessment workflows for mobile applications and binaries. It evaluates codebase entities against predefined assurance models, security policies, and threat taxonomies using static analysis (SAST), dynamic analysis (DAST), and interactive application security testing (IAST) principles. 

For comprehensive details on specific components, refer to the child pages:
- [Assurance Models, Controls & Threats](#6.1)
- [Scanners, Scheduling & Reports](#6.2)

---

## 6.1. Assurance Models, Controls & Threats

Assurance models serve as the structural framework for evaluation, defining hierarchies of security and privacy controls, assets, constraints, and threat models. The core data structures are managed through `AssuranceModel`, `Control`, and `ControlAssessment` classes, which interact with remote signature servers to synchronize baseline control definitions.

For deep technical details, implementation specifics, and signature server synchronization flows, see [Assurance Models, Controls & Threats](#6.1).

```mermaid
graph TD
    subgraph "Natural Language Space"
        AM["Assurance Model"] --> C["Security Control"]
        C --> CA["Control Assessment / Rules"]
        AM --> AS["Primary/Secondary Assets"]
        AM --> TH["Global Threats"]
    end
    subgraph "Code Entity Space"
        AM_cls["AssuranceModel src/audit/common/AssuranceModel.ts"] --> C_cls["Control src/audit/common/Control.ts"]
        C_cls --> CA_cls["ControlAssessment src/audit/common/ControlAssessment.ts"]
        AM_cls --> AST_cls["Asset src/audit/common/Asset.ts"]
        AM_cls --> THR_cls["Threat src/audit/common/Threat.ts"]
    end
    AM -.-> AM_cls
    C -.-> C_cls
    CA -.-> CA_cls
    AS -.-> AST_cls
    TH -.-> THR_cls
```
*Sources: `src/audit/common/AssuranceModel.ts:105-186]`, `src/audit/common/Control.ts:59-97]`, `src/audit/common/ControlAssessment.ts:133-161]`, `src/audit/common/Asset.ts:38-59]*

---

## 6.2. Scanners, Scheduling & Reports

The scanning subsystem coordinates static and dynamic execution flows via `AuditManager`, orchestrating scan orders and invoking concrete scanners such as `PrivacyScanner` and `GenericScanner`. Scan findings are compiled into `AssuranceReport` instances, producing key performance indicators (KPIs), metrics, and Bills of Materials (BOM).

For deep technical details on scan lifecycles, rule execution engines, and reporting schemas, see [Scanners, Scheduling & Reports](#6.2).

```mermaid
graph TD
    subgraph "Natural Language Space"
        MGR["Audit Manager"] --> SC["Privacy / Generic Scanners"]
        SC --> REP["Assurance Report"]
        REP --> KPI["Indicators & KPIs"]
        MGR --> SIG["Signature Server API"]
    end
    subgraph "Code Entity Space"
        AMgr_cls["AuditManager src/audit/AuditManager.ts"] --> PS_cls["PrivacyScanner src/audit/scanner/PrivacyScanner.ts"]
        PS_cls --> AR_cls["AssuranceReport src/audit/common/AssuranceReport.ts"]
        AR_cls --> IND_cls["Indicator src/audit/common/Indicator.ts"]
        AMgr_cls --> SSA_cls["SignatureServerAPI src/audit/SignatureServerAPI.ts"]
    end
    MGR -.-> AMgr_cls
    SC -.-> PS_cls
    REP -.-> AR_cls
    KPI -.-> IND_cls
    SIG -.-> SSA_cls
```
*Sources: `src/audit/AuditManager.ts:92-106]`, `src/audit/scanner/PrivacyScanner.ts:105-131]`, `src/audit/common/AssuranceReport.ts:136-176]`, `src/audit/SignatureServerAPI.ts:53-64]*

---

# Page: Assurance Models, Controls & Threats

# Assurance Models, Controls & Threats

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/NodeSchema.ts](src/NodeSchema.ts)
- [src/audit/AuditManager.ts](src/audit/AuditManager.ts)
- [src/audit/SignatureServerAPI.ts](src/audit/SignatureServerAPI.ts)
- [src/audit/common/Asset.ts](src/audit/common/Asset.ts)
- [src/audit/common/AssuranceModel.ts](src/audit/common/AssuranceModel.ts)
- [src/audit/common/AssuranceReport.ts](src/audit/common/AssuranceReport.ts)
- [src/audit/common/AssuranceScanner.ts](src/audit/common/AssuranceScanner.ts)
- [src/audit/common/CodeConstraint.ts](src/audit/common/CodeConstraint.ts)
- [src/audit/common/CodeThreat.ts](src/audit/common/CodeThreat.ts)
- [src/audit/common/Constraint.ts](src/audit/common/Constraint.ts)
- [src/audit/common/ConstraintMatch.ts](src/audit/common/ConstraintMatch.ts)
- [src/audit/common/Control.ts](src/audit/common/Control.ts)
- [src/audit/common/ControlAssessment.ts](src/audit/common/ControlAssessment.ts)
- [src/audit/common/GenericScanner.ts](src/audit/common/GenericScanner.ts)
- [src/audit/common/SecurityAsset.ts](src/audit/common/SecurityAsset.ts)
- [src/audit/common/SecurityConstraint.ts](src/audit/common/SecurityConstraint.ts)
- [src/audit/common/SecurityConstraintModels.ts](src/audit/common/SecurityConstraintModels.ts)
- [src/audit/common/Threat.ts](src/audit/common/Threat.ts)
- [src/audit/errors/AuditManagerException.ts](src/audit/errors/AuditManagerException.ts)
- [src/audit/scanner/PrivacyScanner.ts](src/audit/scanner/PrivacyScanner.ts)
- [src/webapi/audit.web.api.ts](src/webapi/audit.web.api.ts)

</details>



## Purpose and Scope
This page details the technical implementation of Dexcalibur's audit and assurance subsystem. It covers the core modeling entities—`AssuranceModel`, `Control`, `ControlAssessment`, `Asset`, and `Threat`—along with the remote synchronization architecture via `SignatureServerAPI` and the local orchestration performed by `AuditManager` and assurance scanners (`PrivacyScanner`, `GenericScanner`). 

These components enable automated static (SAST), dynamic (DAST), and interactive (IAST) security and privacy assessments against structured compliance referentials.

---

## 1. Assurance Model Architecture & Hierarchy (`AssuranceModel`)

An assurance model (`AssuranceModel`) serves as the top-level container for an assessment referential (e.g., privacy, security, quality). It extends `Auditable` and implements `INode` for persistent storage and ORM integration [src/audit/common/AssuranceModel.ts:105]().

### Key Classes & Properties
* **`AssuranceModel`**: Defined in `src/audit/common/AssuranceModel.ts:105` [src/audit/common/AssuranceModel.ts:105](). Maps properties like `id`, `scannerID`, `name`, `description`, `primaryAssets`, `secondaryAssets`, `globalThreats`, and `controls`.
* **`ControlNode` & `ControlTree`**: Represents the hierarchical tree of control objectives. Nodes are identified by a canonical URI (`ControlNodeCanonicalUID`) separated by dots (`.`) from root `*` [src/audit/common/AssuranceModel.ts:83-97]().

```mermaid
graph TD
    AM["AssuranceModel"] -->|contains| CN["ControlNode"]
    CN -->|has| CTRL["Control"]
    CN -->|has| CA["ControlAssessment"]
    CN -->|children| SUB["ControlNode"]
    AM -->|references| ASSET["Asset"]
    AM -->|references| THR["Threat"]

    classDef default stroke:#333,fill:none;
```
*Sources: [src/audit/common/AssuranceModel.ts:83-165]()*

The ORM schema for `AssuranceModel` specifies primary keys, validation regexes for identifiers, and database property converters (`sleep` / `wakeUp`) to serialize control hierarchies [src/audit/common/AssuranceModel.ts:109-182]().

---

## 2. Controls and Control Assessments (`Control`, `ControlAssessment`)

Controls represent standardized security or compliance objectives, while control assessments tie those objectives directly to executable analysis rules.

### Control Structure
`Control` implements `IControl` (`src/audit/common/Control.ts:59`) [src/audit/common/Control.ts:59]() and manages nested child controls, metadata, and assessment lists:
* `id` / `getUID()`: Unique control identifier [src/audit/common/Control.ts:67]().
* `assessments`: Array of associated `ControlAssessment` instances [src/audit/common/Control.ts:88]().

### Control Assessments & Analysis Types
`ControlAssessment` (`src/audit/common/ControlAssessment.ts:133`) [src/audit/common/ControlAssessment.ts:133]() holds concrete rules (`MerlinPrimitive[]`) used during scans. It defines three distinct `AnalysisType` execution modes [src/audit/common/ControlAssessment.ts:42-77]():
1. **`SAST`**: Static code and graph analysis using `MerlinSearchRequest` or `MerlinRule`.
2. **`DAST`**: Dynamic instrumentation rules establishing Frida hooks to trigger evaluation.
3. **`IAST`**: Interactive execution tracking hook events, runtime triggers, and custom actions.

```mermaid
classDiagram
    class IControl {
        <<interface>>
        +toJsonObject()
    }
    class Control {
        +String id
        +String name
        +Control[] children
        +ControlAssessment[] assessments
        +isControl() boolean
    }
    class ControlAssessment {
        +String id
        +AnalysisType analType
        +TestType testType
        +MerlinPrimitive[] rules
        +MatchOccurence[] matches
        +toJsonObject()
        +fromJsonObject(opts)
    }
    IControl <|.. Control
    IControl <|.. ControlAssessment
    Control "1" *-- "*" ControlAssessment : contains
    ControlAssessment --> "1..*" MerlinPrimitive : evaluates
```
*Sources: [src/audit/common/Control.ts:59-192](), [src/audit/common/ControlAssessment.ts:42-153]() *

---

## 3. Assets, Threats & Constraints

Assurance models link compliance controls to abstract application attack surfaces via assets and threats.

* **`Asset` (`src/audit/common/Asset.ts:38`)**: Represents primary and secondary assets (e.g., PII types, encryption keys, credentials) with properties like `id`, `name`, `description`, and `styles` [src/audit/common/Asset.ts:38-59]().
* **`Threat` & `CodeThreat`**: Model potential security breaches or privacy leaks associated with control violations.
* **`CodeConstraint` & `ConstraintMatch`**: Map pattern matching requirements against the codebase (e.g., matching regexes on `ModelMethod`, `ModelClass`, or `ModelStringValue`) [src/audit/common/AssuranceScanner.ts:129-175]().

*Sources: [src/audit/common/Asset.ts:38-59](), [src/audit/common/AssuranceScanner.ts:129-175]()*

---

## 4. Signature Server Integration (`SignatureServerAPI` & `AUDIT_WEB_API`)

Dexcalibur decouples assurance definitions from local execution by synchronizing models, trackers, and device models from a remote Signature Server via HTTP clients.

### SignatureServerAPI Client
`SignatureServerAPI` (`src/audit/SignatureServerAPI.ts:53`) [src/audit/SignatureServerAPI.ts:53]() provides asynchronous REST methods using the `got` HTTP library:
* `getTrackers()`: Fetches global tracker control definitions [src/audit/SignatureServerAPI.ts:66]().
* `getModels()`: Retrieves remote assurance models [src/audit/SignatureServerAPI.ts:116]().
* `getAssuranceModel(pModelUID)`: Fetches a specific model by sanitized UUID [src/audit/SignatureServerAPI.ts:156]().

### REST API Endpoints (`AUDIT_WEB_API`)
Exposed through `src/webapi/audit.web.api.ts:48` [src/webapi/audit.web.api.ts:48](), enabling the frontend or CLI to manage audit artifacts:
* `GET /trackers/all`: Lists all tracking signatures [src/webapi/audit.web.api.ts:55]().
* `PUT /trackers/:id`: Updates an existing tracker control [src/webapi/audit.web.api.ts:79]().
* `GET /dashboard/:modelID`: Loads project-specific dashboard metrics for a model [src/webapi/audit.web.api.ts:160]().

```mermaid
sequenceDiagram
    participant WebUI as "WebServer / AUDIT_WEB_API"
    participant AM as "AuditManager"
    participant SSA as "SignatureServerAPI"
    participant Remote as "Remote Signature Server"

    WebUI->>AM: "listAllModels(pUser)"
    AM->>SSA: "getModels()"
    SSA->>Remote: "GET /api/signatures/models"
    Remote-->>SSA: "JSON assurance models"
    SSA-->>AM: "AssuranceModel[]"
    AM-->>WebUI: "Mapped model records"
```
*Sources: [src/audit/SignatureServerAPI.ts:53-129](), [src/webapi/audit.web.api.ts:55-174]() *

---

## 5. Audit Orchestration & Scanning Pipeline

The auditing subsystem orchestrates scans across projects, compiling findings into structured assurance reports.

### AuditManager
`AuditManager` (`src/audit/AuditManager.ts:92`) [src/audit/AuditManager.ts:92]() manages model loading, caching, scan order retrieval, and scanner factory instantiation (`ScannerFactory`) [src/audit/AuditManager.ts:96-139]().

### Assurance Scanners (`AssuranceScanner`, `PrivacyScanner`, `GenericScanner`)
* **`AssuranceScanner` (`src/audit/common/AssuranceScanner.ts:54`)**: Base class providing static scan traversal (`staticScan`), matching code constraints against methods, classes, and string constants [src/audit/common/AssuranceScanner.ts:109-175]().
* **`PrivacyScanner` (`src/audit/scanner/PrivacyScanner.ts:105`)**: Specialized scanner evaluating privacy controls, tracker libraries, and PII flows [src/audit/scanner/PrivacyScanner.ts:105-157]().
* **`GenericScanner` (`src/audit/common/GenericScanner.ts:90`)**: Executes multi-purpose control assessments using Merlin search primitives [src/audit/common/GenericScanner.ts:90-168]().

### Assurance Reports (`AssuranceReport`)
Scan findings are aggregated into `AssuranceReport` instances (`src/audit/common/AssuranceReport.ts:136`) [src/audit/common/AssuranceReport.ts:136](). An assurance report tracks start/termination timestamps, matching rules (`matches`), assets, global threats, and KPIs [src/audit/common/AssuranceReport.ts:147-205]().

```mermaid
graph TD
    AMGR["AuditManager"] -->|instantiates| SF["ScannerFactory"]
    SF -->|creates| PS["PrivacyScanner"]
    PS -->|executes controls| CN["ControlNode"]
    CN -->|evaluates rules| MER["MerlinSearchRequest / MerlinRule"]
    MER -->|yields matches| REP["AssuranceReport"]
    REP -->|persists to| PDB["ProjectDatabase"]

    classDef default stroke:#333,fill:none;
```
*Sources: [src/audit/AuditManager.ts:92-106](), [src/audit/scanner/PrivacyScanner.ts:105-165](), [src/audit/common/AssuranceReport.ts:136-185]()*

---

# Page: Scanners, Scheduling & Reports

# Scanners, Scheduling & Reports

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [inspectors/ContentProvider/main.ts](inspectors/ContentProvider/main.ts)
- [inspectors/Fragments/main.ts](inspectors/Fragments/main.ts)
- [inspectors/Webviews/main.ts](inspectors/Webviews/main.ts)
- [src/NodeSchema.ts](src/NodeSchema.ts)
- [src/audit/AuditManager.ts](src/audit/AuditManager.ts)
- [src/audit/PolicyRuleFactory.ts](src/audit/PolicyRuleFactory.ts)
- [src/audit/SignatureServerAPI.ts](src/audit/SignatureServerAPI.ts)
- [src/audit/common/Asset.ts](src/audit/common/Asset.ts)
- [src/audit/common/AssuranceModel.ts](src/audit/common/AssuranceModel.ts)
- [src/audit/common/AssuranceReport.ts](src/audit/common/AssuranceReport.ts)
- [src/audit/common/AssuranceScanner.ts](src/audit/common/AssuranceScanner.ts)
- [src/audit/common/Control.ts](src/audit/common/Control.ts)
- [src/audit/common/ControlAssessment.ts](src/audit/common/ControlAssessment.ts)
- [src/audit/common/GenericScanner.ts](src/audit/common/GenericScanner.ts)
- [src/audit/common/Indicator.ts](src/audit/common/Indicator.ts)
- [src/audit/common/ScanOrder.ts](src/audit/common/ScanOrder.ts)
- [src/audit/errors/AuditManagerException.ts](src/audit/errors/AuditManagerException.ts)
- [src/audit/kpi/IndicatorBuilder.ts](src/audit/kpi/IndicatorBuilder.ts)
- [src/audit/scanner/PrivacyScanner.ts](src/audit/scanner/PrivacyScanner.ts)
- [src/audit/scanner/SecurityScanner.ts](src/audit/scanner/SecurityScanner.ts)
- [src/bom/CycloneDX.ts](src/bom/CycloneDX.ts)
- [src/parser/ElfParser.ts](src/parser/ElfParser.ts)
- [src/parser/MachOParser.ts](src/parser/MachOParser.ts)
- [src/webapi/audit.web.api.ts](src/webapi/audit.web.api.ts)

</details>



This page details the audit, assurance, and scanning subsystem in Dexcalibur. This architecture provides automated static and dynamic security/privacy assessments, control validations against standard frameworks, distributed scan orchestration via `ScanOrder`, and structured assurance reporting containing Key Performance Indicators (KPIs) and Bill of Materials (BOM) elements.

---

## 1. AuditManager Architecture & Scan Flow

The `AuditManager` class serves as the central orchestrator for loading, managing, and executing security and privacy assurance models within project and engine contexts [src/audit/AuditManager.ts:92-106](). It coordinates scanner factories (`ScannerFactory`), interacts with remote signature servers (`SignatureServerAPI`), and delegates scan execution to specific assurance scanners.

### AuditManager Operations & Web API Routing

Client interactions with the audit subsystem flow through `AUDIT_WEB_API`, defined in `src/webapi/audit.web.api.ts` [src/webapi/audit.web.api.ts:48-48](). The web layer exposes endpoints to list trackers, manage control signatures, query assurance models, and trigger dashboard builds [src/webapi/audit.web.api.ts:55-175]().

```mermaid
graph TD
    Client["ClientRequest"] --> WebAPI["AUDIT_WEB_API src/webapi/audit.web.api.ts"]
    WebAPI --> AuditMgr["AuditManager src/audit/AuditManager.ts"]
    AuditMgr --> SigServer["SignatureServerAPI src/audit/SignatureServerAPI.ts"]
    AuditMgr --> ScannerFac["ScannerFactory src/audit/scanner/ScannerFactory.ts"]
    ScannerFac --> Scanner["AssuranceScanner src/audit/common/AssuranceScanner.ts"]

    subclassDef default stroke:#333,stroke-width:2px;
```
*Sources: [src/audit/AuditManager.ts:92-106](), [src/webapi/audit.web.api.ts:48-48](), [src/audit/SignatureServerAPI.ts:53-63]()*

`AuditManager` exposes core methods for retrieving models globally or per organization:
- `listAllModels(pUser)`: Queries remote signature servers and returns a dictionary of `AssuranceModel` instances [src/audit/AuditManager.ts:153-169]().
- `listProjectModels(pUser, pProject)`: Fetches project-specific models [src/audit/AuditManager.ts:204-205]().
- `getScanOrder(pUser, pOrder)`: Retrieves persistent `ScanOrder` nodes from the engine database [src/audit/AuditManager.ts:134-140]().

*Sources: [src/audit/AuditManager.ts:134-205](), [src/webapi/audit.web.api.ts:48-175]()*

---

## 2. Scanners: Privacy, Security & Control Assessments

Assurance scanning is driven by specialized scanner implementations that inherit from `AssuranceScanner` [src/audit/common/AssuranceScanner.ts:54-54](). 

### AssuranceScanner and Static Analysis Execution

The base `AssuranceScanner` class provides baseline report generation (`staticScan`) which iterates over code constraints (`CodeConstraint`) matched against methods, classes, and strings stored in the search database [src/audit/common/AssuranceScanner.ts:109-176]().

```mermaid
graph TD
    RunScan["AssuranceScanner.run src/audit/common/AssuranceScanner.ts"] --> StaticScan["AssuranceScanner.staticScan src/audit/common/AssuranceScanner.ts"]
    StaticScan --> MergeConst["AssuranceScanner._mergeCodeConstraints src/audit/common/AssuranceScanner.ts"]
    MergeConst --> SearchAPI["SearchAPI src/SearchAPI.ts"]
    SearchAPI --> Report["AssuranceReport src/audit/common/AssuranceReport.ts"]

    subclassDef default stroke:#333,stroke-width:2px;
```
*Sources: [src/audit/common/AssuranceScanner.ts:105-176]()*

### PrivacyScanner & SecurityScanner

- **`PrivacyScanner`**: Implements specialized checks for privacy assessments (`PrivacyScanner`), evaluating PII types, data flows, permissions, and tracker libraries via `doAssessment()` [src/audit/scanner/PrivacyScanner.ts:105-152]().
- **`SecurityScanner`**: Focuses on vulnerability patterns, cryptographic misuse, and security control validation.
- **`Control` & `ControlAssessment`**: Assurance models are structured as trees of `Control` nodes [src/audit/common/Control.ts:59-59]() containing child controls and `ControlAssessment` instances [src/audit/common/ControlAssessment.ts:133-136](). Each `ControlAssessment` defines analysis types (`SAST`, `DAST`, `IAST`) and sets of execution rules (`MerlinPrimitive`) [src/audit/common/ControlAssessment.ts:133-153]().

*Sources: [src/audit/common/AssuranceScanner.ts:54-87](), [src/audit/scanner/PrivacyScanner.ts:105-157](), [src/audit/common/Control.ts:59-97](), [src/audit/common/ControlAssessment.ts:133-153]()`

---

## 3. Scheduling & Scan Orders

Scans are scheduled and tracked asynchronously using `ScanOrder` objects [src/audit/common/ScanOrder.ts:98-98](). 

### ScanOrder Lifecycle & Queue Flow

A `ScanOrder` represents an explicit command to audit a project under specific parameters:
1. **Estimation & Signing**: Costs and parameters are validated and signed via the licensing subsystem [src/audit/common/ScanOrder.ts:79-80]().
2. **Queueing**: Signed orders are enqueued in the master server's global scan queue [src/audit/common/ScanOrder.ts:82-82]().
3. **Execution**: If no active slave engine node exists for the target project, a worker node is spawned with webhook notification configured [src/audit/common/ScanOrder.ts:84-88]().
4. **Reporting**: The master receives findings, metrics, and signatures from the worker node [src/audit/common/ScanOrder.ts:90-95]().

`ScanOrder` implements the `INode` ORM interface, storing metadata in MongoDB collections under `NodeInternalType.SCAN_ORDER` [src/audit/common/ScanOrder.ts:98-123]().

*Sources: [src/audit/common/ScanOrder.ts:75-123]()*

---

## 4. Assurance Reports, KPIs and BOM

Scan outcomes are encapsulated within `AssuranceReport` [src/audit/common/AssuranceReport.ts:136-136](). 

### Report Structure & Data Model

`AssuranceReport` implements `INode` [src/audit/common/AssuranceReport.ts:136-138]() and tracks:
- Execution timings (`started`, `terminated`, `time`) [src/audit/common/AssuranceReport.ts:147-159]().
- Associated project and device references [src/audit/common/AssuranceReport.ts:165-168]().
- Primary assets, secondary assets, and global threats (`ConstraintMatch`) [src/audit/common/AssuranceReport.ts:177-180]().
- Raw control matches (`_rawMatches`) mapped by canonical control node UUIDs [src/audit/common/AssuranceReport.ts:184-184]().
- Key Performance Indicators (`Indicator[]`) and metadata elements [src/audit/common/AssuranceReport.ts:200-202]().

Integration with Bill of Materials (BOM) reporting leverages CycloneDX data structures (`CycloneDX.DataFlow`) defined in assurance models [src/audit/common/AssuranceModel.ts:48-49]().

*Sources: [src/audit/common/AssuranceReport.ts:136-205](), [src/audit/common/AssuranceModel.ts:48-52]()*

---

# Page: Inspectors (Plugins)

# Inspectors (Plugins)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/HookPrologue.ts](src/HookPrologue.ts)
- [src/HookRevision.ts](src/HookRevision.ts)
- [src/HookSet.ts](src/HookSet.ts)
- [src/Inspector.ts](src/Inspector.ts)
- [src/InspectorFactory.ts](src/InspectorFactory.ts)
- [src/InspectorFrontController.ts](src/InspectorFrontController.ts)
- [src/InspectorManager.ts](src/InspectorManager.ts)
- [src/errors/InspectorFactoryException.ts](src/errors/InspectorFactoryException.ts)
- [src/errors/InspectorManagerException.ts](src/errors/InspectorManagerException.ts)

</details>



Dexcalibur uses an extensible plugin architecture known as **Inspectors** to encapsulate reverse engineering heuristics, static analysis classifiers, dynamic hooking strategies, REST endpoints, and UI extensions. Every built-in analysis capability and instrumentation rule within Dexcalibur is delivered via inspectors located in the plugin ecosystem.

For details, see the child pages:
- [Inspector Framework](#7.1)
- [Bundled Inspectors Catalog](#7.2)

---

## 7.1 Inspector Framework

The inspector framework governs the lifecycle, instantiation, instrumentation generation, and web front controllers for plugins. An `Inspector` instance (`[src/Inspector.ts:103-110]`) is tied to a specific project context (`[src/Inspector.ts:145-145]()`) and is created by an `InspectorFactory` (`[src/InspectorFactory.ts:144-145]()`) managed by `InspectorManager` (`[src/InspectorManager.ts:101-105]()`).

Inspectors can be deployed at various milestones defined by `INSPECTOR_TYPE` (`[src/Inspector.ts:61-67]()`), ranging from application boot (`BOOT`) to post-application scan (`POST_APP_SCAN`) or on-demand execution (`ON_DEMAND`). Each inspector may package a `HookSet` (`[src/HookSet.ts:59-60]()`) containing hooking strategies (`HookStrategy`), custom event listeners (`[src/InspectorFactory.ts:66-68]()`), and an `InspectorFrontController` (`[src/InspectorFrontController.ts:44-48]()`) to handle custom REST routes.

### Inspector Architecture and Component Relationships

```mermaid
graph TD
    IM[InspectorManager] -->|Enumerates| IF[InspectorFactory]
    IF -->|Instantiates| INS[Inspector]
    INS -->|Contains| HS[HookSet]
    INS -->|Registers| IFC[InspectorFrontController]
    HS -->|Defines| STR[HookStrategy]
    HS -->|Uses| PRO[HookPrologue]
    
    sub:CodeEntities["Code Entities"]
    IM -.->|"src/InspectorManager.ts"| IM
    IF -.->|"src/InspectorFactory.ts"| IF
    INS -.->|"src/Inspector.ts"| INS
    HS -.->|"src/HookSet.ts"| HS
    IFC -.->|"src/InspectorFrontController.ts"| IFC
```
*Figure 1: Inspector plugin subsystem architecture bridging management, factories, and runtime hooks.*

Sources: `[src/Inspector.ts:103-110]()`, `[src/InspectorManager.ts:101-105]()`, `[src/InspectorFactory.ts:144-145]()`, `[src/HookSet.ts:59-60]()`, `[src/InspectorFrontController.ts:44-48]()`

For deep technical details on the framework, lifecycle management, event bus integration, and web UIs, see [Inspector Framework](#7.1).

---

## 7.2 Bundled Inspectors Catalog

Dexcalibur bundles a comprehensive set of default inspectors within the source repository (`inspectors/`) that are automatically discovered and registered by `InspectorManager.enumerateLocal()` (`[src/InspectorManager.ts:196-216]()`). These built-in plugins cover application topography mapping, dynamic class loaders, keystore monitoring, network traffic inspection (HTTP/HTTPS), container detection (Firebase, Flutter), root detection mechanisms, and bytecode sanitization.

### Bundled Inspector Catalog Overview

```mermaid
graph TD
    DL[DynamicLoaderInspector] -->|Monitors| DEX[ClassLoadersAndDynamicCode]
    NH[NetworkHttpInspector] -->|Intercepts| HTTP[OkHttpAndNetworkAPIs]
    KS[KeystoreInspector] -->|Tracks| CRYPTO[AndroidKeystoreAndCipherAPIs]
    RD[RootDetectionInspector] -->|Bypasses| ROOT[RootChecksAndSuBinaries]
    
    sub:Catalog["Bundled Inspectors Catalog"]
    DL -.->|"inspectors/"| DL
    NH -.->|"inspectors/"| NH
    KS -.->|"inspectors/"| KS
    RD -.->|"inspectors/"| RD
```
*Figure 2: Representative bundled inspectors mapping runtime behaviors to security analysis domains.*

Sources: `[src/InspectorManager.ts:196-216]()`

For a comprehensive walkthrough of each bundled inspector, their configuration, and specific hooking rules, see [Bundled Inspectors Catalog](#7.2).

---

# Page: Inspector Framework

# Inspector Framework

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [inspectors/ApplicationTopography/web/activity.html](inspectors/ApplicationTopography/web/activity.html)
- [inspectors/ApplicationTopography/web/main.html](inspectors/ApplicationTopography/web/main.html)
- [inspectors/ApplicationTopography/web/provider.html](inspectors/ApplicationTopography/web/provider.html)
- [inspectors/ApplicationTopography/web/receiver.html](inspectors/ApplicationTopography/web/receiver.html)
- [inspectors/ApplicationTopography/web/service.html](inspectors/ApplicationTopography/web/service.html)
- [inspectors/BytecodeCleaner/web/main.html](inspectors/BytecodeCleaner/web/main.html)
- [inspectors/DataClassifier/web/main.html](inspectors/DataClassifier/web/main.html)
- [inspectors/DynamicLoader/web/main.html](inspectors/DynamicLoader/web/main.html)
- [src/HookPrologue.ts](src/HookPrologue.ts)
- [src/HookRevision.ts](src/HookRevision.ts)
- [src/HookSet.ts](src/HookSet.ts)
- [src/Inspector.ts](src/Inspector.ts)
- [src/InspectorFactory.ts](src/InspectorFactory.ts)
- [src/InspectorFrontController.ts](src/InspectorFrontController.ts)
- [src/InspectorManager.ts](src/InspectorManager.ts)
- [src/errors/InspectorFactoryException.ts](src/errors/InspectorFactoryException.ts)
- [src/errors/InspectorManagerException.ts](src/errors/InspectorManagerException.ts)

</details>



## Purpose and Scope

The Inspector Framework is the extensible plugin architecture of Dexcalibur. It encapsulates automated analyzers, heuristic hook generators (`HookStrategy`), custom REST API endpoints, and web GUI components (`src/Inspector.ts`). Every built-in analysis pipeline and instrumentation feature in Dexcalibur is delivered through the inspector plugin model (`src/Inspector.ts:74-81`).

Sources: `src/Inspector.ts:1-102`

---

## Core Classes & Architecture

Dexcalibur structures plugins around three primary classes: `Inspector`, `InspectorFactory`, and `InspectorManager`.

| Class | Role | File Citation |
| :--- | :--- | :--- |
| `Inspector` | Represents an active plugin instance bound to a specific `DexcaliburProject`. Manages runtime event listeners, hook sets, and UI state. | `[src/Inspector.ts:103-203]()` |
| `InspectorFactory` | Serves as the blueprint prototype for an inspector. Stores metadata, default tags, hook templates, and database serialization configurations. | `[src/InspectorFactory.ts:144-186]()` |
| `InspectorManager` | Engine-level controller (`getInstance()`) responsible for loading, enumerating local plugins from the `inspectors/` directory, and managing project-inspector associations. | `[src/InspectorManager.ts:101-123]()` |

Sources: `[src/Inspector.ts:103-203]`, `[src/InspectorManager.ts:101-123]`, `[src/InspectorFactory.ts:144-186]()`

---

## Inspector Lifecycle & Deployment Flow

Inspectors are deployed at specific milestones during application analysis or project instantiation, defined by the `INSPECTOR_TYPE` enumeration (`src/Inspector.ts:61-67`):

* `INSPECTOR_TYPE.BOOT`: Deployed immediately when a project is initialized or opened (`src/Inspector.ts:62`).
* `INSPECTOR_TYPE.POST_APP_SCAN`: Triggered after static application analysis finishes (`src/Inspector.ts:63`).
* `INSPECTOR_TYPE.POST_PLATFORM_SCAN`: Triggered after platform/OS components are scanned (`src/Inspector.ts:64`).
* `INSPECTOR_TYPE.POST_DEV_SCAN`: Triggered after device profiling (`src/Inspector.ts:65`).
* `INSPECTOR_TYPE.ON_DEMAND`: Deployed explicitly via user action or API request (`src/Inspector.ts:66`).

Title: Inspector Enumeration and Instantiation Flow

```mermaid
graph TD
    IM[InspectorManager] -->|enumerateLocal| IF[InspectorFactory]
    IF -->|creates instance| INS[Inspector]
    INS -->|binds context| PRJ[DexcaliburProject]
    PRJ -->|triggers step| IT{INSPECTOR_TYPE}
    IT -->|BOOT| RUN[Inspector.running = true]
    IT -->|POST_APP_SCAN| RUN
    IT -->|ON_DEMAND| RUN
```
Sources: `[src/Inspector.ts:61-102]`, `[src/InspectorManager.ts:196-216]()`

---

## Hook Sets and Hook Prologues

Inspectors frequently declare hooking capabilities through `HookSet` and `HookPrologue` instances (`src/HookSet.ts:59-165`, `src/HookPrologue.ts:31-60`). 

* **`HookSet`**: Groups multiple `HookStrategy` objects, shared variables (`share`), required modules (`requires`), and target tags (`tags`) (`src/HookSet.ts:120-143`).
* **`HookPrologue`**: Represents a static initialization code block injected prior to hook execution. It supports token replacement (such as `@@__CTX__@@` replaced with a hashed context token) to prevent variable collisions across different hook sets (`src/HookPrologue.ts:85-99`).

Title: HookSet and HookPrologue Architecture

```mermaid
graph TD
    HS[HookSet] -->|contains| HP[HookPrologue]
    HS -->|contains| STR[HookStrategy]
    HP -->|buildScript replaces @@__CTX__@@| BSL[builtScript]
    HS -->|injectContext| HM[HookManager]
    STR -->|generates| HFR[Hook Fragments]
```
Sources: `[src/HookSet.ts:59-165]`, `[src/HookPrologue.ts:31-111]()`

---

## Front Controller & Inspector Web UIs

Each inspector can provide a custom front controller (`InspectorFrontController`) to manage dedicated REST endpoints, WebSocket message handlers, and static HTML UI assets located under `inspectors/[InspectorName]/web/` (`src/Inspector.ts:200`).

Examples of bundled inspectors with specialized front controllers and web UIs include:
* **ApplicationTopography**: Displays app manifests, permissions, activities, services, receivers, and intent filters (`inspectors/ApplicationTopography/web/main.html`).
* **BytecodeCleaner**: Provides utility tools for removing NOP instructions, cleaning redundant `goto` jumps, and renaming wrappers (`inspectors/BytecodeCleaner/web/main.html`).
* **DynamicLoader**: Inspects dynamic class loading, reflection invocation heuristics, and loaded dex files (`inspectors/DynamicLoader/web/main.html`).

Sources: `[src/Inspector.ts:200]`, `[inspectors/ApplicationTopography/web/main.html:1-197]`, `[inspectors/BytecodeCleaner/web/main.html:64-113]`, `[inspectors/DynamicLoader/web/main.html:60-93]()`

---

## Error Handling

Exceptions specific to inspector instantiation, loading, and strategy registration are managed via the `InspectorFactoryException` and `InspectorManagerException` classes, which extend the core `MonitoredError` error hierarchy (`src/errors/InspectorFactoryException.ts:32-59`).

Common error codes include:
* `HOOKSET_CANNOT_BE_CREATED`: Triggered when a hook set fails validation during factory instantiation (`src/errors/InspectorFactoryException.ts:35`).
* `INSPECTOR_NOT_FOUND`: Thrown when a requested inspector UID does not exist locally or remotely (`src/errors/InspectorFactoryException.ts:37`).
* `DUPLICATED_HOOK_STRATEGY`: Raised when multiple strategies share identical names within a single hook set (`src/errors/InspectorFactoryException.ts:39`).

Sources: `[src/errors/InspectorFactoryException.ts:25-59]()`

---

# Page: Bundled Inspectors Catalog

# Bundled Inspectors Catalog

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [inspectors/AccessibilityInteractionClient/main.ts](inspectors/AccessibilityInteractionClient/main.ts)
- [inspectors/ApplicationTopography/main.ts](inspectors/ApplicationTopography/main.ts)
- [inspectors/BytecodeCleaner/main.ts](inspectors/BytecodeCleaner/main.ts)
- [inspectors/BytecodeCleaner/service/main.ts](inspectors/BytecodeCleaner/service/main.ts)
- [inspectors/BytecodeCleaner/src/Rules.ts](inspectors/BytecodeCleaner/src/Rules.ts)
- [inspectors/CryptoEncryption/main.ts](inspectors/CryptoEncryption/main.ts)
- [inspectors/DataClassifier/main.ts](inspectors/DataClassifier/main.ts)
- [inspectors/DynamicLoader/main.ts](inspectors/DynamicLoader/main.ts)
- [inspectors/DynamicLoader/service/main.ts](inspectors/DynamicLoader/service/main.ts)
- [inspectors/FileDescriptor/main.ts](inspectors/FileDescriptor/main.ts)
- [inspectors/FileProvider/main.ts](inspectors/FileProvider/main.ts)
- [inspectors/FileSystem/main.ts](inspectors/FileSystem/main.ts)
- [inspectors/Fingerprint/main.ts](inspectors/Fingerprint/main.ts)
- [inspectors/Firebase/main.ts](inspectors/Firebase/main.ts)
- [inspectors/Flutter/main.ts](inspectors/Flutter/main.ts)
- [inspectors/HashIdentifier/main.ts](inspectors/HashIdentifier/main.ts)
- [inspectors/IssueObserver/main.ts](inspectors/IssueObserver/main.ts)
- [inspectors/JavaRegexMatcher/main.ts](inspectors/JavaRegexMatcher/main.ts)
- [inspectors/JavaUtilsObject/main.ts](inspectors/JavaUtilsObject/main.ts)
- [inspectors/Keystore/main.ts](inspectors/Keystore/main.ts)
- [inspectors/Kotlin/main.ts](inspectors/Kotlin/main.ts)
- [inspectors/NetworkHttp/main.ts](inspectors/NetworkHttp/main.ts)
- [inspectors/Okhttp/main.ts](inspectors/Okhttp/main.ts)
- [inspectors/RootDetection/main.ts](inspectors/RootDetection/main.ts)
- [src/actionnable/CustomCode.ts](src/actionnable/CustomCode.ts)
- [src/platform/kernels/common/InputDevice.ts](src/platform/kernels/common/InputDevice.ts)
- [test/FirebaseHookArguments.test.mjs](test/FirebaseHookArguments.test.mjs)
- [test/HookSet.test.ts](test/HookSet.test.ts)

</details>



## Purpose and Scope
This page provides a comprehensive technical walkthrough of the bundled inspectors located in the `inspectors/` directory of the Dexcalibur codebase. Inspectors act as modular extension packages that leverage Dexcalibur's `InspectorFactory` [inspectors/DynamicLoader/main.ts:36-36]() and `HookSet` mechanisms to inject dynamic instrumentation strategies, parse specific asset types, listen to engine/runtime event buses, and expose custom web API services.

---

## 1. Dynamic Loading & Reflection Inspectors

### DynamicLoader
The `DynamicLoader` inspector observes custom class loading, dynamic DEX loading, and Java Reflection API usage at runtime. It is initialized at step `INSPECTOR_TYPE.POST_APP_SCAN` [inspectors/DynamicLoader/main.ts:45-45]() and registers multiple hook strategies targeting reflection and class loader APIs [inspectors/DynamicLoader/main.ts:76-174]().

* **Key Hooks:**
  * `Reflection_getMethod`: Hooks `java.lang.Class.getMethod` [inspectors/DynamicLoader/main.ts:78-83]() to capture method reflections.
  * `Reflection_invoke`: Hooks `java.lang.reflect.Method.invoke` [inspectors/DynamicLoader/main.ts:100-105]() to track dynamic method invocations.
  * `Reflection_Class.forName`: Hooks `java.lang.Class.forName` [inspectors/DynamicLoader/main.ts:126-131]().
  * `DexCL_findClass`: Hooks `dalvik.system.BaseDexClassLoader.findClass` [inspectors/DynamicLoader/main.ts:147-153]().
  * `DexCL_new`: Hooks `dalvik.system.DexClassLoader.<init>` [inspectors/DynamicLoader/main.ts:168-173]().

The inspector includes a front controller service (`inspectors/DynamicLoader/service/main.ts`) that exposes endpoints to query invoked methods (`getInvokedMethod`), external DEX files (`getExternalDex`), and discovered classes (`getElementsDiscovered`) [inspectors/DynamicLoader/service/main.ts:36-51]().

### FileDescriptor
The `FileDescriptor` inspector tracks file creation and filesystem path resolution inside Java code [inspectors/FileDescriptor/main.ts:34-37](). It hooks `java.io.File` constructors [inspectors/FileDescriptor/main.ts:46-110]() and triggers `model.string.new` events when new file paths are constructed dynamically [inspectors/FileDescriptor/main.ts:136-146]().

Sources: [inspectors/DynamicLoader/main.ts:24-174](), [inspectors/DynamicLoader/service/main.ts:22-107](), [inspectors/FileDescriptor/main.ts:22-156]()

---

## 2. Application Topography & Component Mapping

### ApplicationTopography
The `ApplicationTopography` inspector builds topological maps of Android application components (Activities, Services, Receivers, Providers) and correlates Android Intent actions with security risk metrics, reachability endpoints, and purpose tags [inspectors/ApplicationTopography/main.ts:42-72]().

* **Intent Mapping (`ANDROID_INTENT_TAG_MAPPING`):** Associates system actions (e.g., `android.app.action.ADD_DEVICE_ADMIN`, `android.intent.action.CALL`) with classification attributes like `reach.eptype.ep-ui-handler`, `reach.exp.pr-high`, and `purpose.security` [inspectors/ApplicationTopography/main.ts:43-53]().

Sources: [inspectors/ApplicationTopography/main.ts:22-72]()

---

## 3. Network & Communication Inspectors

### NetworkHttp
The `NetworkHttp` inspector intercepts HTTP and HTTPS communications across libraries like OkHttp and Retrofit [inspectors/NetworkHttp/main.ts:28-41](). 

* **Strategies:**
  * `OkHttp_Request_Builder` & `OkHttp_Request_prepare`: Hooks `url` methods on OkHttp request builders [inspectors/NetworkHttp/main.ts:53-111]().
  * `OkHttp_Request_execute`: Hooks request execution (`execute`) to extract full request bodies, headers, and redacted URLs [inspectors/NetworkHttp/main.ts:113-151]().
  * `Retrofit_Response`: Intercepts `com.squareup.retrofit2.Response` initialization to capture response codes and metadata [inspectors/NetworkHttp/main.ts:154-166]().

### Okhttp
The `Okhttp` inspector specializes in low-level OkHttp URL canonicalization and character encoding sets [inspectors/Okhttp/main.ts:28-37](). It hooks `canonicalize` signatures to inspect encoding sets such as `USERNAME_ENCODE_SET`, `PATH_SEGMENT_ENCODE_SET`, and `QUERY_ENCODE_SET` [inspectors/Okhttp/main.ts:50-97]().

Sources: [inspectors/NetworkHttp/main.ts:24-166](), [inspectors/Okhttp/main.ts:22-103]()

---

## 4. Crypto, Keystore & Data Classification Inspectors

### Keystore
The `Keystore` inspector monitors Java Cryptography Architecture (JCA) Keystore operations [inspectors/Keystore/main.ts:30-42]().
* **Hooks:**
  * `instance`: Detects `KeyStore.getInstance()` calls across multiple overloads [inspectors/Keystore/main.ts:50-71]().
  * `load`: Intercepts `KeyStore.load(InputStream, char[])` to capture streams and passwords [inspectors/Keystore/main.ts:73-97]().
  * `Init custom keystore`: Intercepts `KeyStore.<init>` constructors [inspectors/Keystore/main.ts:99-119]().
* **Event Listeners:** Automatically tags BouncyCastle Keystore (`.bks`) files upon parsing via `data.file.parsed` [inspectors/Keystore/main.ts:133-143]().

### DataClassifier
The `DataClassifier` inspector performs heuristic analysis and tags byte arrays, strings, hashes, and symmetric/asymmetric keys [inspectors/DataClassifier/main.ts:64-91](). It listens to `disass.datablock.new` and `model.string.new` events to apply character set and URI formatting tags [inspectors/DataClassifier/main.ts:96-139]().

### HashIdentifier
The `HashIdentifier` inspector provides extensive pattern matching and regex classification for cryptographic hashes (CRC, MD5, SHA, DES, MySQL, bcrypt, etc.) against known hashcat and John the Ripper signatures [inspectors/HashIdentifier/main.ts:32-85]().

### Firebase
The `Firebase` inspector monitors Firebase services including Authentication and Cloud Firestore [inspectors/Firebase/main.ts:28-37]().
* **Strategies:**
  * `FirebaseAuth_getInstance`: Hooks `com.google.firebase.auth.FirebaseAuth.getInstance` [inspectors/Firebase/main.ts:47-71]().
  * `Firestore Get instance` & `Firestore`: Hooks Firestore database instances and collection references [inspectors/Firebase/main.ts:73-108]().
  * `Firestore Add document`: Intercepts document insertions into Firestore collections [inspectors/Firebase/main.ts:110-125]().

Sources: [inspectors/Keystore/main.ts:22-145](), [inspectors/DataClassifier/main.ts:22-140](), [inspectors/HashIdentifier/main.ts:22-85](), [inspectors/Firebase/main.ts:22-132]()

---

## 5. Security Assurance & Detection Inspectors

### RootDetection
The `RootDetection` inspector identifies root detection mechanisms, administrative root applications (`SuperSU`, `Magisk`), dangerous package managers, and su binary presence checks [inspectors/RootDetection/main.ts:32-120](). It registers custom in-memory collections (`rasp_root`) and security detection tags (`security.detection.root`) [inspectors/RootDetection/main.ts:127-160]().

### IssueObserver
The `IssueObserver` inspector tracks security exceptions and runtime error logs [inspectors/IssueObserver/main.ts:33-41](). It hooks `java.lang.SecurityException` constructors to capture security violations and log runtime exceptions [inspectors/IssueObserver/main.ts:43-101]().

Sources: [inspectors/RootDetection/main.ts:24-197](), [inspectors/IssueObserver/main.ts:22-103]()

---

## Architecture Diagrams

### Diagram 1: Inspector Factory and Hook Execution Flow
The following diagram bridges natural language concepts to code entities (`InspectorFactory`, `ModelMethod`, `HookStrategy`, `DXC.send`) during inspector initialization and instrumentation execution.

```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Inspector Plugin Definition"] --> B["Hook Strategy Configuration"]
        B --> C["Runtime Event Emission"]
    end

    subgraph "Code Entity Space"
        D["InspectorFactory"] --> E["HookSet"]
        E --> F["ModelMethod Search DSL"]
        F --> G["AbstractHook / HookStrategy"]
        G --> H["DXC.send() Agent Script"]
        H --> I["BusEvent Publication"]
    end

    A -.-> D
    B -.-> E
    B -.-> F
    C -.-> I
```
Sources: [inspectors/DynamicLoader/main.ts:36-174](), [src/InspectorFactory.js](), [src/ModelMethod.js]()

### Diagram 2: Dynamic Inspector Data Flow & Front Controller Service
This diagram illustrates how inspectors process runtime events and expose data through Inspector Front Controllers (`InspectorFrontController`).

```mermaid
graph TD
    subgraph "Runtime & Static Analysis"
        J["DexcaliburProject"] --> K["DynamicLoader Inspector"]
        J --> L["NetworkHttp Inspector"]
        K --> M["Inspection Database (InMemory)"]
        L --> N["BusEvent Bus"]
    end

    subgraph "Front Controller & API"
        M --> O["InspectorFrontController"]
        O --> P["getInvokedMethod()"]
        O --> Q["getExternalDex()"]
        O --> R["cleanupSavedDex()"]
    end

    K -.-> M
    O -.-> inspectors/DynamicLoader/service/main.ts
```
Sources: [inspectors/DynamicLoader/main.ts:36-69](), [inspectors/DynamicLoader/service/main.ts:29-107](), [src/InspectorFrontController.js]()

---

# Page: Web Layer & APIs

# Web Layer & APIs

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/DexcaliburEngine.ts](src/DexcaliburEngine.ts)
- [src/DexcaliburProject.ts](src/DexcaliburProject.ts)
- [src/TerminalServer.ts](src/TerminalServer.ts)
- [src/TerminalSession.ts](src/TerminalSession.ts)
- [src/User.ts](src/User.ts)
- [src/UserRole.ts](src/UserRole.ts)
- [src/WebServer.ts](src/WebServer.ts)
- [src/database/EngineDatabase.ts](src/database/EngineDatabase.ts)
- [src/errors/EngineDatabaseException.ts](src/errors/EngineDatabaseException.ts)
- [src/errors/UserServiceException.ts](src/errors/UserServiceException.ts)
- [src/user/UserPreferences.ts](src/user/UserPreferences.ts)
- [src/webapi/auth.web.api.ts](src/webapi/auth.web.api.ts)
- [src/webapi/project.web.api.ts](src/webapi/project.web.api.ts)
- [src/webapi/user.web.api.ts](src/webapi/user.web.api.ts)

</details>



## Purpose & Scope

The web layer of Dexcalibur serves as the primary communication bridge between the core analysis engine and external clients (such as web browsers, command-line clients, automated testing harnesses, and IDE plugins). Centered around the `WebServer` class [src/WebServer.ts:177], the architecture exposes a rich Express-based REST API surface enriched with Model Context Protocol (MCP) metadata, real-time WebSocket communication channels, interactive terminal session managers, and mounted front-end static assets.

This parent page provides a high-level architectural overview of how these sub-systems interact. For comprehensive technical breakdowns, consult the child pages:
- [REST API Surface](#8.1)
- [WebSocket & Terminal Services](#8.2)
- [Web GUIs & Static Assets](#8.3)

```mermaid
graph TD
    Client["Client Request"] --> WebServer["WebServer\n[src/WebServer.ts:177]"]
    WebServer --> REST["REST/MCP APIs\n[DelegateWebApi]"]
    WebServer --> WS["WebSocket Server\n[src/WebsocketServer.ts]"]
    WebServer --> Assets["Web GUIs & Static Assets\n[src/webserver/WebGuiHelper.ts]"]
    
    WS --> Terminal["TerminalServer\n[src/TerminalServer.ts:45]"]
    Terminal --> Session["TerminalSession\n[src/TerminalSession.ts:43]"]

    subCode["Code Entity Mapping"]
    classDef default fill:#fff,stroke:#000,stroke-width:1px;
```
*Sources: [src/WebServer.ts:177-185], [src/TerminalServer.ts:45-55], [src/DexcaliburEngine.ts:35-42]*

---

## 8.1 REST API Surface

Dexcalibur structures its HTTP endpoints using the `DelegateWebApi` pattern [src/WebServer.ts:70], allowing modular registration of routes across different functional domains. Request pagination, windowing, and filtering are handled by utility classes like `WebApiWindowing` [src/WebServer.ts:68], ensuring uniform data access controls across endpoints.

The REST API catalogue is partitioned into dedicated domain modules mounted by `WebServer` [src/WebServer.ts:49-88], including project management (`project.web.api.ts` [src/WebServer.ts:56]), code inspection (`code.web.api.ts` [src/WebServer.ts:57]), application control (`app.web.api.ts` [src/WebServer.ts:53]), device interactions (`device.web.api.ts` [src/WebServer.ts:49]), user and session handling (`user.web.api.ts` [src/WebServer.ts:61], `auth.web.api.ts` [src/WebServer.ts:50]), security audits (`audit.web.api.ts` [src/WebServer.ts:71]), filesystem utilities (`fs.web.api.ts` [src/WebServer.ts:60]), health checks (`health.web.api.ts` [src/WebServer.ts:78]), and marketplace plugins (`mkplace.web.api.ts` [src/WebServer.ts:81]). Many routes also declare MCP schema documentation (`McpDoc`) to support AI-driven interactions and tool calling.

For details, see [REST API Surface](#8.1).

```mermaid
graph TD
    Req["HTTP Request"] --> WebServer["WebServer\n[src/WebServer.ts:177]"]
    WebServer --> Delegate["DelegateWebApi\n[src/webapi/DelegateWebApi.ts]"]
    Delegate --> ProjApi["PROJECT_WEB_API\n[src/webapi/project.web.api.ts:45]"]
    Delegate --> AuthApi["AUTH_WEB_API\n[src/webapi/auth.web.api.ts:41]"]
    Delegate --> UserApi["USER_WEB_API\n[src/webapi/user.web.api.ts:33]"]
    
    ProjApi --> ProjMgt["ProjectManager\n[src/project/ProjectManager.ts]"]
    AuthApi --> UserService["UserService\n[src/user/UserService.ts]"]
    UserApi --> UserService
```
*Sources: [src/WebServer.ts:49-88], [src/webapi/project.web.api.ts:45], [src/webapi/auth.web.api.ts:41], [src/webapi/user.web.api.ts:33]*

---

## 8.2 WebSocket & Terminal Services

Real-time streaming, live log observation, and remote shell multiplexing are managed via bidirectional communication channels. The `WebsocketServer` instance [src/DexcaliburEngine.ts:40] handles protocols and services such as statistics tracking (`stat`), terminal multiplexing (`xterm`), and hooking runtime events (`hookm`).

Interactive shells and device execution environments are governed by `TerminalServer` [src/TerminalServer.ts:45], which spawns and manages individual `TerminalSession` instances [src/TerminalSession.ts:43]. These sessions support local process streams (`sh`, `bash`) or direct ADB bridge shells against target devices (`dev`) with ownership validations and permission checks [src/TerminalServer.ts:124-180].

For details, see [WebSocket & Terminal Services](#8.2).

*Sources: [src/DexcaliburEngine.ts:40-41], [src/TerminalServer.ts:45-180], [src/TerminalSession.ts:43-85]*

---

## 8.3 Web GUIs & Static Assets

The web layer also handles the delivery of static front-end applications, template rendering, and administrative user interfaces. Configuration parsing is driven by `WebGuiHelper` and `WebGuiConfiguration` [src/DexcaliburEngine.ts:65-66, src/WebServer.ts:72], which determine whether professional or home UI assets should be mounted.

Static assets—including login pages, notification templates, configuration sheets, and packaged UI bundles—are loaded from the server's asset directories and served under configurable route prefixes with appropriate MIME type resolution (`MimeHelper`) [src/WebServer.ts:156-174].

For details, see [Web GUIs & Static Assets](#8.3).

*Sources: [src/DexcaliburEngine.ts:65-66], [src/WebServer.ts:72-174]*

---

# Page: REST API Surface

# REST API Surface

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/ModelCall.ts](src/ModelCall.ts)
- [src/ModelStringValue.ts](src/ModelStringValue.ts)
- [src/NativeAnalyzerProfile.ts](src/NativeAnalyzerProfile.ts)
- [src/TerminalServer.ts](src/TerminalServer.ts)
- [src/TerminalSession.ts](src/TerminalSession.ts)
- [src/User.ts](src/User.ts)
- [src/UserRole.ts](src/UserRole.ts)
- [src/analyzer/NativeAnalyzerCommands.ts](src/analyzer/NativeAnalyzerCommands.ts)
- [src/android/analyzer/AndroidNativeAnalyzerProfile.ts](src/android/analyzer/AndroidNativeAnalyzerProfile.ts)
- [src/billing/ProductRelease.ts](src/billing/ProductRelease.ts)
- [src/billing/ReversenseProduct.ts](src/billing/ReversenseProduct.ts)
- [src/common/Resource.ts](src/common/Resource.ts)
- [src/database/MongoDbMerlinBackend.ts](src/database/MongoDbMerlinBackend.ts)
- [src/errors/EngineDatabaseException.ts](src/errors/EngineDatabaseException.ts)
- [src/errors/UserServiceException.ts](src/errors/UserServiceException.ts)
- [src/ios/analyzer/IosNativeAnalyzerProfile.ts](src/ios/analyzer/IosNativeAnalyzerProfile.ts)
- [src/user/UserPreferences.ts](src/user/UserPreferences.ts)
- [src/webapi/android.web.api.ts](src/webapi/android.web.api.ts)
- [src/webapi/auth.web.api.ts](src/webapi/auth.web.api.ts)
- [src/webapi/code.web.api.ts](src/webapi/code.web.api.ts)
- [src/webapi/fs.web.api.ts](src/webapi/fs.web.api.ts)
- [src/webapi/health.web.api.ts](src/webapi/health.web.api.ts)
- [src/webapi/mkplace.web.api.ts](src/webapi/mkplace.web.api.ts)
- [src/webapi/native.web.api.ts](src/webapi/native.web.api.ts)
- [src/webapi/project.web.api.ts](src/webapi/project.web.api.ts)
- [src/webapi/user.web.api.ts](src/webapi/user.web.api.ts)

</details>



### Purpose and Scope

The REST API surface of Dexcalibur provides a modular, authenticated interface for interacting with analysis projects, static code models, dynamic instrumentation sessions, device controllers, and platform subsystems. The API layer is architected around a delegation pattern implemented by `DelegateWebApi` [src/webapi/code.web.api.ts:22] and mounted through the central `WebServer` [src/webapi/code.web.api.ts:23]. This page details the routing framework, request processing lifecycle, windowing/filtering mechanics, and provides a complete technical catalogue of the core WebAPI modules.

Sources: `src/webapi/code.web.api.ts:22-24`

---

## The `DelegateWebApi` Pattern & Routing Architecture

Dexcalibur decouples route definitions from the core HTTP server by using the `DelegateWebApi` pattern. Individual domains (such as code analysis, project management, and device control) define their own instances of `DelegateWebApi` (e.g., `CODE_WEB_API` [src/webapi/code.web.api.ts:55], `PROJECT_WEB_API` [src/webapi/project.web.api.ts:45], `HEALTH_WEB_API` [src/webapi/health.web.api.ts:27]). These modules register routes using helper methods like `addAsyncAuthenticatedRoute` and `addAsyncPublicRoute`.

Requests are encapsulated into `DelegateRequest` and responses into `DelegateResponse` objects, which abstract underlying Express.js types while granting access to active project contexts (`req.dxc.project`), user sessions (`req.dxc.sess`), and global server instances (`req.dxc.$`).

```mermaid
graph TD
  Client["Client HTTP Request"] -->|HTTP /api/...| WebServer["WebServer"]
  WebServer -->|Delegate routing| DelegateWebApi["DelegateWebApi"]
  DelegateWebApi -->|Authenticated check| AuthCheck["UserSession / AccessControl"]
  AuthCheck -->|Route dispatch| RouteHandler["Async Route Handler"]
  RouteHandler -->|Query / Finder| DexcaliburProject["DexcaliburProject"]
  RouteHandler -->|JSON response| SendSuccess["WebServer.sendSuccess()"]

  classDef default fill:none,stroke:#000,stroke-width:1px;
```
*Figure 1: Request routing and dispatch flow through `DelegateWebApi`.*

Sources: `src/webapi/code.web.api.ts:55`, `src/webapi/project.web.api.ts:45`, `src/webapi/health.web.api.ts:27`

---

## Windowing, Filtering & Query Parameters

Query endpoints across Dexcalibur Web APIs standardize pagination, filtering, field selection, and search queries through query string parameters. Operations on code packages, files, and projects parse parameters such as `format`, `query`, `filter`, `fields`, `offset`, and `size`.

As implemented in `CODE_WEB_API` (`/package`) [src/webapi/code.web.api.ts:61] and `PROJECT_WEB_API` (`/list`) [src/webapi/project.web.api.ts:111], query processing follows a structured pipeline:
1. **Parameter Extraction:** Reading `format` (e.g., `list` or `tree`), regex patterns (`query`), structural or metadata filters (`filter`), and projected `fields` [src/webapi/code.web.api.ts:70-74].
2. **Pagination:** Extracting `offset` and `size` to populate `Page` objects (`{ offset: 0, size: -1, sort: [...] }`) for database queries [src/webapi/project.web.api.ts:149-160].
3. **Execution & Transformation:** Querying through `FinderResult` collections and serializing results using custom inclusion parameters (`toJsonObject({ include: fields })`) [src/webapi/code.web.api.ts:75,120].

Sources: `src/webapi/code.web.api.ts:61-125`, `src/webapi/project.web.api.ts:111-160`

---

## Catalogue of WebAPI Modules

The Dexcalibur REST API surface is segmented into several functional namespaces, each managed by a dedicated `DelegateWebApi` module.

```mermaid
graph TD
  RootAPI["DelegateWebApi Root Router"] --> ProjAPI["PROJECT_WEB_API (/project)"]
  RootAPI --> CodeAPI["CODE_WEB_API (/package, /method)"]
  RootAPI --> AndroidAPI["ANDROID_WEB_API (/content, /activities, /component)"]
  RootAPI --> NativeAPI["NATIVE_WEB_API (/func, /search)"]
  RootAPI --> HealthAPI["HEALTH_WEB_API (/uuid, /started, /ready)"]

  ProjAPI --> ProjActive["Active & List Projects"]
  CodeAPI --> CodePackage["Package & Method Simplification"]
  AndroidAPI --> AndroidManifest["Manifest Dump & Component XREFs"]
  NativeAPI --> NativeFunc["Native Functions & Syscall Search"]
  HealthAPI --> HealthStatus["Node UUID & Readiness Probes"]

  classDef default fill:none,stroke:#000,stroke-width:1px;
```
*Figure 2: Catalogue of core WebAPI modules and their associated route domains.*

### 1. Project Module (`PROJECT_WEB_API`)
* **File:** `src/webapi/project.web.api.ts`
* **Endpoints:**
  * `GET /active`: Retrieves active projects associated with the current user account session [src/webapi/project.web.api.ts:50-67].
  * `POST /active`: Sets the default active project UID within the user session [src/webapi/project.web.api.ts:68-107].
  * `GET /list`: Lists projects filtered by organization (`oid`) and application unit (`aid`), supporting pagination and sorting [src/webapi/project.web.api.ts:110-170].

### 2. Code Module (`CODE_WEB_API`)
* **File:** `src/webapi/code.web.api.ts`
* **Endpoints:**
  * `GET /package`: Lists or builds package hierarchies, supporting regex matching (`query`), post-filtering, and field projections [src/webapi/code.web.api.ts:61-128].
  * `POST /method/simplify/:id`: Triggers and retrieves bytecode simplification routines for target methods [src/webapi/code.web.api.ts:133-161].

### 3. Android & Application Module (`ANDROID_WEB_API`)
* **File:** `src/webapi/android.web.api.ts`
* **Endpoints:**
  * `GET /content`: Dumps the application Android manifest via `AndroidAppAnalyzer` [src/webapi/android.web.api.ts:47-60].
  * `PUT /content`: Updates the raw Android manifest code [src/webapi/android.web.api.ts:61-78].
  * `GET /activities`: Returns all parsed application activities [src/webapi/android.web.api.ts:81-109].
  * `POST /component/:uid`: Scans cross-references (XREFs) from Android components (Activities, Services, Receivers, Providers) to target APIs with configurable depth [src/webapi/android.web.api.ts:113-160].

### 4. Native Module (`NATIVE_WEB_API`)
* **File:** `src/webapi/native.web.api.ts`
* **Endpoints:**
  * `GET /func`: Retrieves native function metadata and executes targeted native analysis commands (e.g., decompilation or control-flow analysis) [src/webapi/native.web.api.ts:46-115].
  * `GET /search/:type`: Executes binary search queries (such as syscall searches or string matches) against ELF/Mach-O binaries using `NativeAnalyzer` [src/webapi/native.web.api.ts:118-164].

### 5. Health Module (`HEALTH_WEB_API`)
* **File:** `src/webapi/health.web.api.ts`
* **Endpoints:**
  * `GET /uuid`: Returns the unique instance node UUID (private authenticated endpoint) [src/webapi/health.web.api.ts:35-50].
  * `GET /started`: Simple liveness probe returning HTTP 200 [src/webapi/health.web.api.ts:53-67].
  * `GET /ready`: Readiness probe verifying database connectivity and organization manager readiness [src/webapi/health.web.api.ts:70-91].

### 6. Additional Modules (`fs`, `audit`, `marketplace`, `tags`, etc.)
Other `DelegateWebApi` instances handle auxiliary subsystems:
* **FS API:** Manages project workspace file browsing and upload/download streams.
* **Audit API:** Triggers assurance model scans, security/privacy checks, and KPI/BOM generation.
* **Marketplace API:** Interacts with external repositories and product releases.
* **Tags API:** Manages tag definitions and taxonomy mapping across ORM nodes.

Sources: `src/webapi/project.web.api.ts:49-170`, `src/webapi/code.web.api.ts:61-161`, `src/webapi/android.web.api.ts:47-160`, `src/webapi/native.web.api.ts:46-164`, `src/webapi/health.web.api.ts:35-91`

---

# Page: WebSocket & Terminal Services

# WebSocket & Terminal Services

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [connectors/inmemory/InMemoryMerlinBackend.ts](connectors/inmemory/InMemoryMerlinBackend.ts)
- [dexcalibur.ts](dexcalibur.ts)
- [src/DexcaliburWorkspace.ts](src/DexcaliburWorkspace.ts)
- [src/Logger.ts](src/Logger.ts)
- [src/TerminalServer.ts](src/TerminalServer.ts)
- [src/TerminalSession.ts](src/TerminalSession.ts)
- [src/User.ts](src/User.ts)
- [src/UserRole.ts](src/UserRole.ts)
- [src/Utils.ts](src/Utils.ts)
- [src/WebsocketServer.ts](src/WebsocketServer.ts)
- [src/errors/EngineDatabaseException.ts](src/errors/EngineDatabaseException.ts)
- [src/errors/UserServiceException.ts](src/errors/UserServiceException.ts)
- [src/user/UserPreferences.ts](src/user/UserPreferences.ts)
- [src/webapi/auth.web.api.ts](src/webapi/auth.web.api.ts)
- [src/webapi/project.web.api.ts](src/webapi/project.web.api.ts)
- [src/webapi/user.web.api.ts](src/webapi/user.web.api.ts)
- [src/webserver/www/README.md](src/webserver/www/README.md)
- [tsconfig.test.json](tsconfig.test.json)

</details>



## Purpose and Scope
This document details the architecture and implementation of the WebSocket server and interactive terminal services in Dexcalibur. It covers the `WebsocketServer` protocol dispatcher, `SocketSession` lifecycle management, authentication validation, `TerminalServer` orchestration of local and device shells (`SH`, `DEV`, `BASH`), and distributed engine node proxying between master and slave instances.

Sources: `src/WebsocketServer.ts:47-148` [src/WebsocketServer.ts:47-148](), `src/TerminalServer.ts:45-116` [src/TerminalServer.ts:45-116]()

---

## 1. WebSocket Server Architecture & Protocols (`WebsocketServer`)

The `WebsocketServer` class initializes a WebSocket server layered on top of an underlying `http.Server` or `https.Server` instance [src/WebsocketServer.ts:158-176](). It manages incoming connection requests, validates request origins [src/WebsocketServer.ts:189-194](), and dispatches sub-protocols such as `term-protocol` [src/WebsocketServer.ts:197]() for interactive terminal sessions.

Internally, the server maintains two major registry mappings:
- `_wsclients`: A dictionary mapping `EngineNodeUUID` to `WebSocketClient` instances for distributed node communication [src/WebsocketServer.ts:66]().
- `_usrSockets`: A nested dictionary tracking authenticated user socket sessions by `UserAccountUUID` and token [src/WebsocketServer.ts:68]().

### Diagram: WebSocket Connection Dispatcher
```mermaid
graph TD
    subcode ["Code Entity Space"]
    Client["WebSocket Client"] -->|Request| WS["WebsocketServer.init()"]
    WS -->|Validate Origin| OriginCheck["WebsocketServer.originIsAllowed()"]
    OriginCheck -->|Accepted| SubProto{"Protocol Check"}
    SubProto -->|term-protocol| TermConn["TerminalServer.processCommand()"]
    SubProto -->|node-protocol| NodeReg["EngineNodeManager"]
    end
```
Sources: `src/WebsocketServer.ts:60-199` [src/WebsocketServer.ts:60-199]()

---

## 2. Socket Sessions & Authentication

Socket connections are secured via token validation and session restoration mechanisms integrated with the user management subsystem [src/WebsocketServer.ts:139-148]().

The `SocketSession` interface tracks connection metadata:
```typescript
export interface SocketSession {
    created: number;
    user?: any;
    socket: any;
}
```
[src/WebsocketServer.ts:47-51]()

Tokens are validated against active user sockets, ensuring that connection sessions expire after a predefined threshold (e.g., 48 hours):
```typescript
isTokenValid(pUUID: string, pToken: string): boolean {
    return (this._usrSockets[pUUID] != null) && (this._usrSockets[pUUID][pToken] != null)
        && (((new Date()).getTime() - this._usrSockets[pUUID][pToken].created) < 48*3600*1000);
}
```
[src/WebsocketServer.ts:139-142]()

Sources: `src/WebsocketServer.ts:47-148` [src/WebsocketServer.ts:47-148]()

---

## 3. Terminal Services (`TerminalServer` & `TerminalSession`)

The `TerminalServer` class manages interactive shell sessions across local environments and connected devices [src/TerminalServer.ts:45-48](). 

### Session Types
Supported terminal session types are defined in `TerminalSessionType` [src/TerminalServer.ts:32-36]():
- `SH`: Standard shell (`sh`)
- `DEV`: Device-targeted ADB/Frida shell
- `BASH`: Bourne-Again SHell (`bash`)

### Command Processing Flow
Incoming WebSocket messages are parsed as JSON commands (`new`, `exec`, etc.) within `TerminalServer.processCommand()` [src/TerminalServer.ts:124-128](). Depending on the requested type (`TerminalSessionType.DEV` or local shells), the server provisions a new `TerminalSession` or attaches the authenticated `User` as a session owner [src/TerminalServer.ts:136-180]().

### Diagram: Terminal Session Lifecycle
```mermaid
graph TD
    subcode ["Code Entity Space"]
    User["User"] -->|JSON Command| TS["TerminalServer.processCommand()"]
    TS -->|Check Existing| GetSess["TerminalServer.getSession()"]
    GetSess -->|Not Found| CreateSess{"Session Type"}
    CreateSess -->|DEV| NewDev["TerminalServer.newDeviceSession()"]
    CreateSess -->|SH/BASH| NewLoc["TerminalServer.newLocalSession()"]
    NewDev --> AddOwner["TerminalSession.addOwner()"]
    NewLoc --> AddOwner
    AddOwner --> SendOut["TerminalServer.sendOutput()"]
    end
```
Sources: `src/TerminalServer.ts:45-196` [src/TerminalServer.ts:45-196](), `src/User.ts:61-129` [src/User.ts:61-129]()

---

## 4. Engine Node Proxying & Master-Slave Websockets

Dexcalibur supports distributed execution models where master nodes coordinate remote slave nodes over WebSocket channels [dexcalibur.ts:86-125](). 

The CLI parameters parsed in `dexcalibur.ts` configure node roles:
- `--master-node`: Boots the engine as a master coordinator [dexcalibur.ts:86-89]().
- `--slave-node`: Boots the engine as a remote worker node [dexcalibur.ts:98-101]().
- `--master-uri` / `--master-ssl`: Defines connection coordinates and encryption settings for slave-to-master communication [dexcalibur.ts:102-109]().
- `--self-registration` / `--self-registration-secret`: Enables automated worker enrollment using shared secrets [dexcalibur.ts:118-125]().

Remote slave nodes register their `WebSocketClient` connections into the master's `_wsclients` registry [src/WebsocketServer.ts:66](), enabling the master node to proxy inspection tasks, static analysis, and instrumentation payloads across distributed hardware targets.

Sources: `dexcalibur.ts:86-125` [dexcalibur.ts:86-125](), `src/WebsocketServer.ts:60-68` [src/WebsocketServer.ts:60-68]()

---

# Page: Web GUIs & Static Assets

# Web GUIs & Static Assets

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/CI.yml](.github/workflows/CI.yml)
- [.github/workflows/DockerExtra.yml](.github/workflows/DockerExtra.yml)
- [assets/emails/activate_account.tpl.html](assets/emails/activate_account.tpl.html)
- [docker/uis_x64/Dockerfile](docker/uis_x64/Dockerfile)
- [scripts/os_scripts/darwin.build.sh](scripts/os_scripts/darwin.build.sh)
- [scripts/os_scripts/darwin.prebuild.sh](scripts/os_scripts/darwin.prebuild.sh)
- [scripts/os_scripts/darwin.test.js](scripts/os_scripts/darwin.test.js)
- [scripts/os_scripts/linux.build.sh](scripts/os_scripts/linux.build.sh)
- [scripts/os_scripts/linux.prebuild.sh](scripts/os_scripts/linux.prebuild.sh)
- [src/core/email/EmailSender.ts](src/core/email/EmailSender.ts)
- [src/core/email/error/EmailSenderException.ts](src/core/email/error/EmailSenderException.ts)
- [src/webserver/WebGuiHelper.ts](src/webserver/WebGuiHelper.ts)

</details>



## Purpose and Scope

This section covers the configuration parsing mechanisms, user interface (UI) mounting strategies, and static asset organization within Dexcalibur's web layer. Specifically, it examines how `WebGuiHelper` parses serialized UI configurations, how the Pro and Home web user interfaces are staged and mounted into the web server directory structure during builds and container packaging, and how auxiliary static assets (such as email templates and configuration files) are structured and dispatched.

---

## 1. WebGuiHelper & Configuration Parsing

Dexcalibur exposes a configurable set of web graphical user interfaces through its web server layer. The configuration string defining these GUIs is parsed using the `WebGuiHelper` utility class [src/webserver/WebGuiHelper.ts:29-69]().

### Configuration String Format

The configuration string expected by `WebGuiHelper.parse()` follows a strict grammar:

$$\text{GUI\_NAME} [ : \text{PPT\_NAME} [ = \text{PPT\_VAL} ] ]* [ , \text{GUI\_NAME} [ : \text{PPT\_NAME} [ = \text{PPT\_VAL} ] ] ]*$$

- **GUI Name**: The identifier of the user interface module (e.g., `pro`, `home`).
- **Property Name/Value**: Optional key-value parameters separated by `=` and chained with colons `:`.
- **Multiple GUIs**: Multiple GUI configurations are separated by commas `,`.

### Implementation Details

`WebGuiHelper` provides a static `parse` method that iterates through comma-separated and colon-delimited blocks to instantiate and populate `WebGuiConfiguration` objects [src/webserver/WebGuiHelper.ts:49-69]().

```typescript
// Conceptual overview of WebGuiHelper parsing logic
export class WebGuiHelper {
    static parse(pStrCfg: string): WebGuiConfiguration[] {
        // Splits by comma, processes properties via colon and equals delimiters
        // [src/webserver/WebGuiHelper.ts:49-69]()
    }
}
```

```mermaid
graph TD
    A["Input String (pStrCfg)"] --> B["Split by ',' (guis)"]
    B --> C["Map each GUI block"]
    C --> D["Split by ':' (params)"]
    D --> E["Extract GUI Name (params.shift)"]
    D --> F["Split remaining by '=' (v[0], v[1])"]
    F --> G["cfg.addProperty(v[0], v[1])"]
    E --> H["Push WebGuiConfiguration to array"]
    G --> H
    
    classDef default stroke:#000,fill:none;
```
*Title: WebGuiHelper Parsing Flow*

**Sources:** `[src/webserver/WebGuiHelper.ts:29-69]()`

---

## 2. Pro & Home UI Mounting

Dexcalibur supports multiple web interfaces, commonly referred to as the **Home UI** (standard web dashboard) and the **Pro UI** (`dxc-ui-reverse`). During the build, continuous integration (CI), and containerization pipelines, these separately maintained UI distributions are downloaded, uncompressed, and mounted directly into the server's static web root directory (`src/webserver/www/`).

### Build-Time and CI Staging

In GitHub Actions workflows (`.github/workflows/CI.yml`) and platform build scripts (`scripts/os_scripts/darwin.build.sh`, `scripts/os_scripts/linux.build.sh`), release artifacts for the Pro and Home UIs are retrieved and copied into the target web distribution paths.

- **Pro UI Mount Point**: `src/webserver/www/pro`
- **Home UI Mount Point**: `src/webserver/www/home`

```bash
# Example from CI workflow un-archiving Pro UI
cp -r ./_uis/pro/dist/dxc-ui-reverse ./src/webserver/www/pro
cp -r ./_uis/pro/dist/dxc-ui-reverse ./dist/src/webserver/www/pro
```
*Reference:* `[.github/workflows/CI.yml:194-208]()`, `[scripts/os_scripts/darwin.build.sh:68-80]().`

### Docker Container Staging

In Dockerfile staging (`docker/uis_x64/Dockerfile`), compressed UI archives are unpacked directly into the artifact web directories before setting the container entrypoint.

```dockerfile
# Extracting Home UI
COPY dxc-home-dist.tar.gz $ARTIFACTS_FOLDER_UIS/dxc-home-dist.tar.gz
RUN cd $ARTIFACTS_FOLDER_UIS && \
    tar xvf $ARTIFACTS_FOLDER_UIS/dxc-home-dist.tar.gz && \
    mv $ARTIFACTS_FOLDER_UIS/dist/dexcalibur-home $ARTIFACTS_FOLDER/dist/src/webserver/www/home

# Extracting Pro UI
COPY dxc-pro-dist.tar.gz $ARTIFACTS_FOLDER_UIS/dxc-pro-dist.tar.gz
RUN cd $ARTIFACTS_FOLDER_UIS && \
    tar xvf $ARTIFACTS_FOLDER_UIS/dxc-pro-dist.tar.gz && \
    mv $ARTIFACTS_FOLDER_UIS/dist/dxc-ui-reverse $ARTIFACTS_FOLDER/dist/src/webserver/www/pro
```
*Reference:* `[docker/uis_x64/Dockerfile:12-25]()`.

```mermaid
graph TD
    subgraph "External Artifacts"
        A["dxc-pro-dist.tar.gz"]
        B["dxc-home-dist.tar.gz"]
    end

    subgraph "CI or Docker Staging"
        C["Extract Pro UI"]
        D["Extract Home UI"]
    end

    subgraph "Dexcalibur Server Directory Space"
        E["src/webserver/www/pro"]
        F["src/webserver/www/home"]
    end

    A --> C --> E
    B --> D --> F

    classDef default stroke:#000,fill:none;
```
*Title: UI Artifacts Staging and Mounting Architecture*

**Sources:** `[.github/workflows/CI.yml:194-208]()`, `[scripts/os_scripts/darwin.build.sh:68-80]()`, `[docker/uis_x64/Dockerfile:12-25]()`

---

## 3. Static Assets & Email Templates

Beyond the web user interfaces, Dexcalibur maintains a collection of non-compiled static assets located in the `assets/` workspace directory. These include email notification templates, configuration templates, and auxiliary styling assets.

### Email Templates and Notification Dispatch

Email assets (such as account activation templates found in `assets/emails/activate_account.tpl.html`) are managed by the core email subsystem. 

- **Template Location**: `assets/emails/`
- **Email Dispatcher**: `EmailSender` class defined in `[src/core/email/EmailSender.ts:37-138]()`.
- **Exception Handling**: `EmailSenderException` handles missing API keys or transmission failures [src/core/email/error/EmailSenderException.ts:26-42]().

```mermaid
graph TD
    A["EmailSender"] -->|Reads API Key| B["SecretManager"]
    A -->|Constructs Body| C["createBody()"]
    C -->|Sends HTTP POST| D["Scaleway Transactional Email API"]
    E["assets/emails/activate_account.tpl.html"] -.->|Provides HTML Template| A
    F["EmailSenderException"] -.->|Handles Errors| A

    classDef default stroke:#000,fill:none;
```
*Title: Email Dispatcher and Template Integration*

**Sources:** `[src/core/email/EmailSender.ts:37-138]()`, `[src/core/email/error/EmailSenderException.ts:26-42]`, `[assets/emails/activate_account.tpl.html:1-187]()`

---

# Page: Identity, Access & Multi-tenancy

# Identity, Access & Multi-tenancy

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/user/UserAccount.ts](src/user/UserAccount.ts)
- [src/user/UserService.ts](src/user/UserService.ts)
- [src/user/auth/AuthenticationService.ts](src/user/auth/AuthenticationService.ts)
- [src/user/session/SessionData.ts](src/user/session/SessionData.ts)
- [src/user/session/SessionService.ts](src/user/session/SessionService.ts)
- [src/user/session/SessionSettings.ts](src/user/session/SessionSettings.ts)
- [src/user/session/SessionStore.ts](src/user/session/SessionStore.ts)
- [src/user/session/UserSession.ts](src/user/session/UserSession.ts)
- [src/webapi/DelegateWebApi.ts](src/webapi/DelegateWebApi.ts)
- [src/webapi/settings.web.api.ts](src/webapi/settings.web.api.ts)

</details>



## Purpose and Scope
This page provides a high-level overview of Dexcalibur's identity, authentication, session management, access control (RBAC/ABAC), and multi-tenancy architecture. Dexcalibur handles multi-user environments, isolated workspaces, project permissions, and integration with external identity providers (OIDC, local authentication, API keys). 

As a parent page, this document outlines the core subsystems and links to detailed child pages:
- [Authentication & Sessions](#9.1)
- [Access Control (RBAC/ABAC)](#9.2)
- [Organizations, Applications & Licensing](#9.3)

Sources:
- `src/user/auth/AuthenticationService.ts:1-170` [src/user/auth/AuthenticationService.ts]()
- `src/user/UserService.ts:1-110` [src/user/UserService.ts]()

---

## 9.1 Authentication & Sessions

Dexcalibur uses `AuthenticationService` [src/user/auth/AuthenticationService.ts:141-170]() and `UserService` [src/user/UserService.ts:80-110]() to manage user accounts (`UserAccount`) and handle authentication through modular strategies including local username/password, OIDC (OpenID Connect), passwordless methods, and API keys. Sessions are managed via `UserSession` [src/user/session/UserSession.ts:76-90](), backed by `SessionStore` [src/user/session/SessionStore.ts:56-75]() and coordinated by `SessionService` [src/user/session/SessionService.ts:50-70]() to integrate with Express and ensure secure cookie handling and expiration tracking.

```mermaid
graph TD
    subgraph "Natural Language Space -> Code Entity Space"
      Req["Incoming HTTP Request"] --> AuthSvc["AuthenticationService"]
      AuthSvc --> LocalStrat["LocalStrategy / OidcAuthModule"]
      LocalStrat --> UserAcct["UserAccount"]
      AuthSvc --> SessSvc["SessionService"]
      SessSvc --> UserSess["UserSession"]
      UserSess --> SessStore["SessionStore"]
      SessStore --> DB[(MongodbDbCollection)]
    end
```
*Diagram 1: Authentication and Session Pipeline mapping natural concepts to code entities.*

For technical details, configuration parameters, and implementation specifics, see [Authentication & Sessions](#9.1).

Sources:
- `src/user/auth/AuthenticationService.ts:141-170` [src/user/auth/AuthenticationService.ts]()
- `src/user/UserAccount.ts:100-114` [src/user/UserAccount.ts]()
- `src/user/UserService.ts:80-110` [src/user/UserService.ts]()
- `src/user/session/UserSession.ts:76-90` [src/user/session/UserSession.ts]()
- `src/user/session/SessionStore.ts:56-75` [src/user/session/SessionStore.ts]()
- `src/user/session/SessionService.ts:50-70` [src/user/session/SessionService.ts]()

---

## 9.2 Access Control (RBAC/ABAC)

Access control across global settings, project scopes, and organizational boundaries is governed by `AccessControlManager` [src/user/auth/AuthenticationService.ts:42-43]() and associated control models. Dexcalibur implements Role-Based Access Control (RBAC) and Attribute-Based Access Control (ABAC) using classes like `AccessControl`, roles, user groups, and security zones (`SecurityZone`) to restrict API routes and project resources.

```mermaid
graph TD
    subgraph "Authorization Space"
      ReqContext["DelegateRequest / UserSession"] --> ACM["AccessControlManager"]
      ACM --> ProjACL["ProjectAccessControl"]
      ACM --> OrgACL["OrganizationAccessControl"]
      ACM --> GlobACL["GlobalAccessControl"]
      ProjACL --> Check["Role & Attribute Evaluation"]
    end
```
*Diagram 2: Access control enforcement workflow connecting requests to security rule evaluators.*

For detailed breakdowns of roles, attributes, and permission enforcement, see [Access Control (RBAC/ABAC)](#9.2).

Sources:
- `src/user/auth/AuthenticationService.ts:42-43` [src/user/auth/AuthenticationService.ts]()
- `src/user/UserService.ts:46-66` [src/user/UserService.ts]()
- `src/security/SecurityZone.ts:1-20` [src/security/SecurityZone.ts]()

---

## 9.3 Organizations, Applications & Licensing

Multi-tenancy and hierarchy management are structured around organizations (`OrganizationUnit`), user memberships, application units (`ApplicationUnit`), external marketplace connections (such as the Play Store), billing, and licensing components. These structures allow multiple teams or tenants to isolate their respective reverse engineering projects and asset repositories within the same Dexcalibur engine instance.

For full architecture details regarding organizational partitioning and licensing models, see [Organizations, Applications & Licensing](#9.3).

Sources:
- `src/user/auth/AuthenticationService.ts:48-51` [src/user/auth/AuthenticationService.ts]()
- `src/user/UserAccount.ts:43-88` [src/user/UserAccount.ts]()

---

# Page: Authentication & Sessions

# Authentication & Sessions

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [dexcalibur-adm.mts](dexcalibur-adm.mts)
- [src/Auditable.ts](src/Auditable.ts)
- [src/DexcaliburServerChildProcess.ts](src/DexcaliburServerChildProcess.ts)
- [src/INode.ts](src/INode.ts)
- [src/Settings.ts](src/Settings.ts)
- [src/core/InternalSecretManager.ts](src/core/InternalSecretManager.ts)
- [src/core/db/DbmsConnSettings.ts](src/core/db/DbmsConnSettings.ts)
- [src/core/secrets/Secret.ts](src/core/secrets/Secret.ts)
- [src/core/secrets/error/InternalSecretException.ts](src/core/secrets/error/InternalSecretException.ts)
- [src/core/settings/SignatureServerSettings.ts](src/core/settings/SignatureServerSettings.ts)
- [src/security/SafetyCheck.ts](src/security/SafetyCheck.ts)
- [src/security/SecurityCheck.ts](src/security/SecurityCheck.ts)
- [src/security/SecurityZone.ts](src/security/SecurityZone.ts)
- [src/settings/AbstractSettings.ts](src/settings/AbstractSettings.ts)
- [src/user/Person.ts](src/user/Person.ts)
- [src/user/UserAccount.ts](src/user/UserAccount.ts)
- [src/user/UserService.ts](src/user/UserService.ts)
- [src/user/auth/AuthModule.ts](src/user/auth/AuthModule.ts)
- [src/user/auth/AuthenticationPolicy.ts](src/user/auth/AuthenticationPolicy.ts)
- [src/user/auth/AuthenticationService.ts](src/user/auth/AuthenticationService.ts)
- [src/user/auth/AuthenticationSettings.ts](src/user/auth/AuthenticationSettings.ts)
- [src/user/auth/modules/LocalAuthModule.ts](src/user/auth/modules/LocalAuthModule.ts)
- [src/user/auth/modules/OidcAuthModule.ts](src/user/auth/modules/OidcAuthModule.ts)
- [src/user/auth/passport/LocalStrategy.ts](src/user/auth/passport/LocalStrategy.ts)
- [src/user/session/SessionData.ts](src/user/session/SessionData.ts)
- [src/user/session/SessionService.ts](src/user/session/SessionService.ts)
- [src/user/session/SessionSettings.ts](src/user/session/SessionSettings.ts)
- [src/user/session/SessionStore.ts](src/user/session/SessionStore.ts)
- [src/user/session/UserSession.ts](src/user/session/UserSession.ts)
- [src/webapi/DelegateWebApi.ts](src/webapi/DelegateWebApi.ts)
- [src/webapi/settings.web.api.ts](src/webapi/settings.web.api.ts)

</details>



## Purpose and Scope

This page documents the authentication and session management subsystem in Dexcalibur. It covers the core service classes (`AuthenticationService`, `UserService`), policy enforcement (`AuthenticationSettings`, `AuthenticationPolicy`), credential storage and schemas (`UserAccount`), and session lifecycle management (`UserSession`, `SessionStore`).

Sources: `[src/user/auth/AuthenticationService.ts:141-170](), [src/user/UserService.ts:79-115](), [src/user/session/UserSession.ts:76-139](), [src/user/session/SessionStore.ts:56-76]()`

---

## 1. Authentication Service & Configuration

The authentication subsystem is centralized around `AuthenticationService` and configured via `AuthenticationSettings` and `AuthenticationPolicy`. 

### `AuthenticationService` and Auth Modules
`AuthenticationService` initializes authentication mechanisms, manages loaded auth modules (local, OIDC, API key), and integrates with Express middleware via Passport strategies [src/user/auth/AuthenticationService.ts:141-170](). Supported authentication types are governed by `AuthenticationPolicy`, which defines rules such as brute-force protection delays, maximum attempt thresholds, and reset windows [src/user/auth/AuthenticationPolicy.ts:42-65]().

```mermaid
graph TD
    subcode["Code Entity Space"]
    AS["AuthenticationService\n[src/user/auth/AuthenticationService.ts]"]
    AP["AuthenticationPolicy\n[src/user/auth/AuthenticationPolicy.ts]"]
    AST["AuthenticationSettings\n[src/user/auth/AuthenticationSettings.ts]"]
    LAM["LocalAuthModule\n[src/user/auth/modules/LocalAuthModule.ts]"]
    OAM["OidcAuthModule\n[src/user/auth/modules/OidcAuthModule.ts]"]

    AST --> AP
    AS --> AP
    AS --> AST
    AS --> LAM
    AS --> OAM
```
*Figure 1: Authentication configuration and module mapping.*

Sources: `[src/user/auth/AuthenticationService.ts:141-193](), [src/user/auth/AuthenticationPolicy.ts:42-65](), [src/user/auth/AuthenticationSettings.ts:69-120]()`

---

## 2. User Accounts & Management

User accounts are modeled using the `UserAccount` class, which implements both `IPersistent` and `INode` for database mapping. The `UserService` class acts as the orchestrator for user lookup, creation, and persistence operations.

### `UserAccount` Schema & Properties
`UserAccount` defines schema fields using `@reversense/dexcalibur-orm` `NodeType` definitions [src/user/UserAccount.ts:100-140](). Key properties include:
- `_uid`: Unique identifier for the account (`UserAccountUUID`) [src/user/UserAccount.ts:120-124]()
- `_username`: Unique username string [src/user/UserAccount.ts:129-134]()
- `_password`: Hashed password string [src/user/UserAccount.ts:135-139]()
- `_salt`: Cryptographic salt [src/user/UserAccount.ts:140-144]()
- `_roles`: Array of assigned role UUIDs [src/user/UserAccount.ts:155-159]()

### `UserService` Operations
`UserService` manages global user collections and connects to the underlying engine database adapter [src/user/UserService.ts:79-115](). It supplies helpers like `UserService.findUser()` to query user records across engines [src/user/UserService.ts:125-133]().

Sources: `[src/user/UserAccount.ts:100-172](), [src/user/UserService.ts:79-133]()`

---

## 3. Sessions & Session Store

Dexcalibur uses custom session wrapping around Express session management via `UserSession` and `SessionStore`.

### `UserSession`
`UserSession` encapsulates session metadata, user account reference (`_acc`), active project associations (`_project`), and cookies [src/user/session/UserSession.ts:76-139](). It implements `IPersistent` and `INode` under the `USER_SESSION` internal type [src/user/session/UserSession.ts:76-85]().

### `SessionStore`
`SessionStore` implements the data persistence layer required by session middleware, interacting with MongoDB collections (`MongodbDbCollection`) [src/user/session/SessionStore.ts:56-76](). It provides standard CRUD operations:
- `get(pSID, pCallback)`: Retrieves a session by its session ID (`_uid`), checks expiration status via `UserService`, and hydrates associated `UserAccount` objects [src/user/session/SessionStore.ts:132-168]().
- `set(pSID, pSession, pCallback)`: Persists session state updates [src/user/session/SessionStore.ts:174-181]().
- `destroy(pSID, pCallback)`: Removes the session entry from the collection [src/user/session/SessionStore.ts:110-125]().

```mermaid
graph TD
    subcode["Code Entity Space"]
    REQ["Incoming Express Request\n[src/webapi/DelegateWebApi.ts]"] --> SM["SessionMiddleware\n[src/user/session/SessionMiddleware.ts]"]
    SM --> SS["SessionStore\n[src/user/session/SessionStore.ts]"]
    SS --> DB["MongodbDbCollection\n[@reversense/dexcalibur-orm-mongodb]"]
    SS --> US["UserSession\n[src/user/session/UserSession.ts]"]
    US --> UA["UserAccount\n[src/user/UserAccount.ts]"]
```
*Figure 2: Session resolution data flow from incoming requests to persistent storage.*

Sources: `[src/user/session/UserSession.ts:76-194](), [src/user/session/SessionStore.ts:56-181](), [src/webapi/DelegateWebApi.ts:107-117]()`

---

## 4. API Integration & Delegates

Web API endpoints validate sessions and enforce authentication policies using middleware exposed through `DelegateWebApi` [src/webapi/DelegateWebApi.ts:149-188](). Protected routes ensure that `req.user` and `req.session` are fully populated before dispatching control to route handlers.

Sources: `[src/webapi/DelegateWebApi.ts:149-217]()`

---

# Page: Access Control (RBAC/ABAC)

# Access Control (RBAC/ABAC)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/user/acl/Access.ts](src/user/acl/Access.ts)
- [src/user/acl/AccessAttribute.ts](src/user/acl/AccessAttribute.ts)
- [src/user/acl/AccessControl.ts](src/user/acl/AccessControl.ts)
- [src/user/acl/AccessControlManager.ts](src/user/acl/AccessControlManager.ts)
- [src/user/acl/AccessFactory.ts](src/user/acl/AccessFactory.ts)
- [src/user/acl/DelegateAccessControl.ts](src/user/acl/DelegateAccessControl.ts)
- [src/user/acl/Zones.ts](src/user/acl/Zones.ts)
- [src/user/acl/rbac/GlobalAccessContol.ts](src/user/acl/rbac/GlobalAccessContol.ts)
- [src/user/acl/rbac/ProjectAccessContol.ts](src/user/acl/rbac/ProjectAccessContol.ts)
- [src/user/acl/rbac/SettingsAccessContol.ts](src/user/acl/rbac/SettingsAccessContol.ts)
- [src/user/acl/rbac/UserRole.ts](src/user/acl/rbac/UserRole.ts)

</details>



## Purpose and Scope
This page details the implementation of Role-Based Access Control (RBAC) and Attribute-Based Access Control (ABAC) within Dexcalibur. The access control subsystem governs authorization across server instances, global configurations, organizations, application units, and individual projects. It centers around the `AccessControl` singleton and `AccessControlManager`, enforcing security boundaries via typed `AccessZone` scopes, delegate controllers, and granular permission attributes.

Sources: `[src/user/acl/AccessControl.ts:22-50](), [src/user/acl/AccessControlManager.ts:46-55]()`

---

## Core Access Control Architecture
Dexcalibur organizes permissions around specific operations called access points (`Access`). Each access point represents a distinct capability (e.g., reading project settings, managing users, or restarting the server).

### Access and AccessControl
The `Access` class [src/user/acl/Access.ts:70-99]() defines individual privileges, categorizing them by an `AccessType` (`READ`, `WRITE`, or `EXE`), a unique string identifier (`AccessUID`), and a description. 

The `AccessControl` class [src/user/acl/AccessControl.ts:50-50]() acts as a registry and central enforcement point. It maintains a static dictionary of system-wide privileges, such as:
- Server management: `SRV_INSTANCE_MGT` `[src/user/acl/AccessControl.ts:57-57]()`
- Organization management: `ORG_OU_READ`, `ORG_OU_MODIFY`, `ORG_USR_MGT` `[src/user/acl/AccessControl.ts:60-69]()`
- Project operations: `PROJ_SETTINGS_EDIT`, `PROJ_OPEN_ANY`, `PROJ_DELETE_ANY` `[src/user/acl/AccessControl.ts:84-92]()`
- Global controls: `GLOBAL_SETTINGS_EDIT`, `SERVER_RESTART` `[src/user/acl/AccessControl.ts:102-105]()`

Sources: `[src/user/acl/Access.ts:47-99](), [src/user/acl/AccessControl.ts:50-114]()`

### AccessControlManager
The `AccessControlManager` class [src/user/acl/AccessControlManager.ts:55-55]() initializes the security subsystem, registers domain-specific zones, and manages permission matrices (`AclMatrix`) linking roles to access points. During initialization (`init()`), it hooks up delegated controllers and provisions built-in service roles and internal accounts (such as `INTERNAL_USER_ACCOUNT_UUID`) [src/user/acl/AccessControlManager.ts:93-115]().

```mermaid
graph TD
        ACM["AccessControlManager"] -->|init| AC["AccessControl"]
        AC -->|registers| AZ["AccessZone"]
        AC -->|defines| ACC["Access"]
        ACM -->|instantiates| PAC["ProjectAccessControl"]
        ACM -->|instantiates| GAC["GlobalAccessControl"]
        ACM -->|instantiates| SAC["SettingsAccessControl"]
        PAC -->|extends| DAC["DelegateAccessControl"]
```
Sources: `[src/user/acl/AccessControlManager.ts:55-125](), [src/user/acl/Zones.ts:22-29]()`

---

## Zones and Attribute-Based Access Control (ABAC)
Security boundaries are partitioned into `AccessZone` enums [src/user/acl/Zones.ts:22-29]() which define the context of an operation:
- `GLOBAL` ('g'): Global settings and engine-wide parameters.
- `GENERIC` ('e'): Universal operations.
- `PROJECT` ('p'): Project-specific isolation.
- `ORGANIZATION` ('o'): Multi-tenant organization units.
- `AUDIT` ('a'): Audit controls and reporting.
- `HOST` ('h'): Host system interfaces.

### Delegate Access Control & Attributes
Domain-specific authorization rules extend `DelegateAccessControl` [src/user/acl/DelegateAccessControl.ts:31-70](). ABAC attributes are modeled via `AccessAttribute` [src/user/acl/AccessAttribute.ts:37-118](), which binds metadata such as resource owners or assigned user groups to internal types (`NodeInternalType`).

```mermaid
graph TD
    DAC["DelegateAccessControl"] -->|subclassed by| PAC["ProjectAccessControl"]
    DAC -->|subclassed by| GAC["GlobalAccessControl"]
    DAC -->|subclassed by| SAC["SettingsAccessControl"]
    PAC -->|uses| AAT["AccessAttribute"]
    AAT -->|maps metadata| NIA["NodeInternalType"]
```
Sources: `[src/user/acl/DelegateAccessControl.ts:31-57](), [src/user/acl/AccessAttribute.ts:37-48](), [src/user/acl/rbac/ProjectAccessContol.ts:31-40]()`

---

## RBAC Implementations and Project Filters

### ProjectAccessControl
`ProjectAccessControl` manages authorization scopes within the `PROJECT` zone [src/user/acl/rbac/ProjectAccessContol.ts:31-84](). It registers key attributes such as `OWNER` and `TESTER` [src/user/acl/rbac/ProjectAccessContol.ts:37-40](). Additionally, it provides database filter generators like `getOwnerFilter()` and `getAppMembersFilter()` to restrict query results based on user account UUIDs [src/user/acl/rbac/ProjectAccessContol.ts:46-68]().

```mermaid
graph TD
    Req["QueryRequest"] --> PAC["ProjectAccessControl"]
    PAC -->|getOwnerFilter| OF["MongoDBOwnerFilter"]
    PAC -->|getAppMembersFilter| AF["MongoDBMemberFilter"]
    OF --> DB["EngineDatabase"]
    AF --> DB
```
Sources: `[src/user/acl/rbac/ProjectAccessContol.ts:31-81]()`

### Global and Settings Access Controls
- `GlobalAccessControl`: Manages cross-cutting resources, mapping attributes like `OWNER`, `ORG` (organization unit), and `APP` (application unit) [src/user/acl/rbac/GlobalAccessContol.ts:32-42]().
- `SettingsAccessControl`: Governs global configuration modifications under the global zone [src/user/acl/rbac/SettingsAccessContol.ts:32-56]().

Sources: `[src/user/acl/rbac/GlobalAccessContol.ts:32-61](), [src/user/acl/rbac/SettingsAccessContol.ts:32-54]()`

---

## Exception Handling
Access violations and misconfigurations throw specialized errors defined across the exception hierarchy:
- `AccessException`: Base class for errors carrying an `AccesErrCode` (e.g., `VIOLATION`, `NO_ZONE`, `ATTR_UNKNOWN`) [src/user/acl/Access.ts:102-115]().
- `AccessControlException`: Raised when security checks or policy evaluations fail `[src/user/AccessControlException.ts]()`.

Sources: `[src/user/acl/Access.ts:36-45, 102-115]()`

---

# Page: Organizations, Applications & Licensing

# Organizations, Applications & Licensing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/billing/BusinessPlan.ts](src/billing/BusinessPlan.ts)
- [src/billing/ProductRelease.ts](src/billing/ProductRelease.ts)
- [src/billing/Purchase.ts](src/billing/Purchase.ts)
- [src/billing/ReversenseProduct.ts](src/billing/ReversenseProduct.ts)
- [src/common/Resource.ts](src/common/Resource.ts)
- [src/credit/LicenceManager.ts](src/credit/LicenceManager.ts)
- [src/credit/Product.ts](src/credit/Product.ts)
- [src/errors/OrganizationManagerException.ts](src/errors/OrganizationManagerException.ts)
- [src/errors/ProjectManagerException.ts](src/errors/ProjectManagerException.ts)
- [src/errors/ProjectSchedulerException.ts](src/errors/ProjectSchedulerException.ts)
- [src/organization/ApplicationStore.ts](src/organization/ApplicationStore.ts)
- [src/organization/ApplicationUnit.ts](src/organization/ApplicationUnit.ts)
- [src/organization/OrganizationManager.ts](src/organization/OrganizationManager.ts)
- [src/organization/OrganizationUnit.ts](src/organization/OrganizationUnit.ts)
- [src/organization/conn/Connection.ts](src/organization/conn/Connection.ts)
- [src/webapi/mkplace.web.api.ts](src/webapi/mkplace.web.api.ts)
- [src/webapi/organization.web.api.ts](src/webapi/organization.web.api.ts)

</details>



## Purpose and Scope

This page documents the organizational hierarchy, application management, external store connections, licensing, and billing subsystems of Dexcalibur. These components provide multi-tenancy boundaries, link target mobile applications to projects, interface with external software markets (such as Google Play, F-Droid, and APKPure), and manage feature access through commercial licenses, product catalogs, and subscription business plans.

Sources: 
- `src/organization/OrganizationManager.ts:89-102` [src/organization/OrganizationManager.ts:89-102]()
- `src/organization/OrganizationUnit.ts:97-124` [src/organization/OrganizationUnit.ts:97-124]()
- `src/organization/ApplicationUnit.ts:70-81` [src/organization/ApplicationUnit.ts:70-81]()
- `src/credit/LicenceManager.ts:49-60` [src/credit/LicenceManager.ts:49-60]()

---

## 1. Organization Management (`OrganizationManager` & `OrganizationUnit`)

Dexcalibur enforces a multi-tenant isolation model anchored around **Organization Units** (`OrganizationUnit`). An organization unit encapsulates company details, global security policies, audit settings, access lists, user group mappings, external connections, and billing thresholds.

### `OrganizationManager` Core Operations

The `OrganizationManager` class acts as the service controller for all organization-related operations, interfacing with the engine database (`DexcaliburEngine`) and access control subsystems (`AccessControl`).

```typescript
export class OrganizationManager {
    private _ctx:DexcaliburEngine;
    private _emailBuilder:OrganizationEmailBuilder;
    private _emailSender:EmailSender;
    // ...
}
```
*Cited from: `src/organization/OrganizationManager.ts:89-102` [src/organization/OrganizationManager.ts:89-102]()*

Key responsibilities include:
- **Listing Organizations**: `listOrganizations(pUserAccount)` verifies user authorization (`AccessControl.access.ORG_OU_READ`) and filters accessible organizational units based on membership or global administrative privileges [src/organization/OrganizationManager.ts:103-134]().
- **Lifecycle & Invitations**: Provisioning new organization records, handling member invitations, and triggering confirmation/activation emails via `EmailSender` [src/organization/OrganizationManager.ts:137-150]().

### `OrganizationUnit` Schema Properties

An `OrganizationUnit` extends `Auditable` and implements `INode`. It stores metadata and configuration policies:

| Property | Type | Description |
| :--- | :--- | :--- |
| `uuid` | `string` (UUID) | Primary key identifying the organization unit [src/organization/OrganizationUnit.ts:125-130]() |
| `name` | `string` | Common name of the organization [src/organization/OrganizationUnit.ts:131-134]() |
| `companyName` | `string` | Formal legal company name [src/organization/OrganizationUnit.ts:135-138]() |
| `description` | `string` | Optional summary description [src/organization/OrganizationUnit.ts:139-143]() |
| `owner` | `string` | User account UUID of the organization owner [src/organization/OrganizationUnit.ts:144-148]() |
| `settings` | `BLOB` (Object) | Global policy parameters (`starredModels`, `inputTTL`, `traceTTL`, `reportTTL`) [src/organization/OrganizationUnit.ts:149-157]() |
| `members` | `string` (Array) | Authorized user account UUIDs belonging to the organization [src/organization/OrganizationUnit.ts:158-162]() |

### Web API Surface (`ORG_WEB_API`)

Organization endpoints are exposed via `ORG_WEB_API` (`src/webapi/organization.web.api.ts`) using the `DelegateWebApi` pattern:
- `GET /ou/list`: Retrieves all organization units accessible to the authenticated caller [src/webapi/organization.web.api.ts:53-78]().
- `POST /ou/create`: Provisions a new organization unit under the authenticated context [src/webapi/organization.web.api.ts:80-141]().
- `GET /ou/org/:uid`: Fetches specific organization details sanitized against the target `SecurityZone` [src/webapi/organization.web.api.ts:145-165]().

```mermaid
classDiagram
    class OrganizationManager {
        -_ctx: DexcaliburEngine
        -_emailSender: EmailSender
        +listOrganizations(pUserAccount) Promise~OrganizationUnit[]~
        +createOrganizations(pUserAccount, pOpts) Promise~OrganizationUnit~
        +sendActivationMail(pUserAccount, pTokenLifetime, pOrg) Promise
    }
    class OrganizationUnit {
        +uuid: OrganizationUnitUUID
        +name: string
        +companyName: string
        +owner: UserAccountUUID
        +settings: SettingPolicy
        +members: UserAccountUUID[]
        +toJsonObject(pOpts, pZone) any
    }
    class ORG_WEB_API {
        +addAsyncAuthenticatedRoute()
    }
    OrganizationManager --> OrganizationUnit : "manages"
    ORG_WEB_API --> OrganizationManager : "delegates to"
```
*Diagram 1: Organization Management Class Architecture*

Sources:
- `src/organization/OrganizationManager.ts:89-150` [src/organization/OrganizationManager.ts:89-150]()
- `src/organization/OrganizationUnit.ts:97-165` [src/organization/OrganizationUnit.ts:97-165]()
- `src/webapi/organization.web.api.ts:49-165` [src/webapi/organization.web.api.ts:49-165]()

---

## 2. Applications, Stores & External Connections (`ApplicationUnit` & `Connection`)

### Application Units (`ApplicationUnit`)

An `ApplicationUnit` models a target software application across its lifecycle, linking multiple analysis projects (`DexcaliburProject`), target devices, compliance policies, and binary assets [src/organization/ApplicationUnit.ts:70-125]().

Key properties of `ApplicationUnit`:
- `packageID`: Unique package identifier (e.g., `com.facebook.lite`) [src/organization/ApplicationUnit.ts:98-102]().
- `projects`: Array of associated project UUIDs [src/organization/ApplicationUnit.ts:108-112]().
- `orgUnit`: Parent organization reference [src/organization/ApplicationUnit.ts:113]().
- `policies`: Custom assurance and scan policies configured for the application [src/organization/ApplicationUnit.ts:126-144]().

### External Store Connections (`Connection`)

The `Connection` entity abstracts third-party repositories, cloud providers, and app marketplaces used to download application binaries or sync remote resources.

```typescript
export enum ConnectionProtocol {
    DOCKER="docker_registry",
    HTTP="http",
    HTTP_BASIC="http_basic",
    HTTP_REALM="http_realm",
    FTP="ftp",
    SSH="ssh",
    PLAYSTORE="playstore",
    APKPURE="apkpure",
    FDROID="fdroid",
    HUAWAIAPPG="huawaiappstore",
    APPSTORE="appstore",
    OPENAI="openai",
    CLAUDE="claude",
    LLM="llm",
    SCW="scw",
    AWS="aws",
    GCP="gcp",
    CORL="corl"
}
```
*Cited from: `src/organization/conn/Connection.ts:59-78` [src/organization/conn/Connection.ts:59-78]()*

Connections support structured secret mappings (`SecretMapping`) and metadata attributes (`FieldMapping`) to authenticate against endpoints like Google Play, F-Droid, or AWS S3 buckets without exposing plaintext credentials in database records [src/organization/conn/Connection.ts:38-57]().

```mermaid
graph TD
    subgraph "External Stores & Services"
        PS["playstore"]
        FD["fdroid"]
        AP["apkpure"]
        AWS["aws"]
    end
    subgraph "Code Entity Space"
        CM["Connection"]
        CP["ConnectionProtocol"]
        AU["ApplicationUnit"]
        OU["OrganizationUnit"]
    end
    OU -->|"owns"| CM
    OU -->|"owns"| AU
    AU -->|"links"| CP
    CM -->|"protocol mapping"| PS
    CM -->|"protocol mapping"| FD
    CM -->|"protocol mapping"| AP
    CM -->|"protocol mapping"| AWS
```
*Diagram 2: External Connections and Application Units Entity Mapping*

Sources:
- `src/organization/ApplicationUnit.ts:70-144` [src/organization/ApplicationUnit.ts:70-144]()
- `src/organization/conn/Connection.ts:30-143` [src/organization/conn/Connection.ts:30-143]()

---

## 3. Licensing, Billing & Marketplace (`LicenceManager`, `BusinessPlan` & `ReversenseProduct`)

Dexcalibur enforces enterprise licensing, usage quotas, and product catalogs using three primary subsystems: `LicenceManager`, `BusinessPlan`, and `ReversenseProduct`.

### Licensing & Product Activation (`LicenceManager`)

The `LicenceManager` static class maintains the local software shop catalog and active project wallets [src/credit/LicenceManager.ts:49-60](). It handles dynamic service activation based on license keys attached to analysis projects.

- `activateProduct(pProject, pProductCode)`: Validates project license tokens against `LicenceManager.wallet` and instantiates required security scanners or plugins [src/credit/LicenceManager.ts:61-94]().
- `getProduct(pProject, pProductCode)`: Retrieves active product instances, instantiating them on-demand if not already cached in the workspace wallet [src/credit/LicenceManager.ts:102-119]().
- `registerNewProduct(pProduct, pConstructor)`: Registers available shop items and their factory constructors [src/credit/LicenceManager.ts:153-162]().

### Billing Plans & Quotas (`BusinessPlan`)

The `BusinessPlan` class models the financial and operational constraints assigned to an organization unit [src/billing/BusinessPlan.ts:60-82]().

```typescript
export enum BusinessPlanType {
    SUBSCRIPTION= 'sub',
    SCAN='scan'
}
```
*Cited from: `src/billing/BusinessPlan.ts:32-35` [src/billing/BusinessPlan.ts:32-35]()*

Key verification methods on `BusinessPlan`:
- `hasFreeScanSlot(pProduct)`: Asserts remaining scan credits for specific product types [src/billing/BusinessPlan.ts:142-148]().
- `canPerformScan(pSubject, pPlans, pProduct)`: Iterates through active wallet purchases to verify token validity, expiration timestamps, and subject scope restrictions [src/billing/BusinessPlan.ts:184-202]().
- `ResourceThresholds`: Enforces limits such as `concurrentNodes` (default max 3) [src/billing/BusinessPlan.ts:53-55, 79-81]().

### Reversense Products (`ReversenseProduct`)

A `ReversenseProduct` node defines commercial capabilities (such as privacy scanners, vulnerability referentials, or AI assistants) available via the marketplace [src/billing/ReversenseProduct.ts:63-142](). Each product specifies release bundles (`ProductRelease`), pricing tiers, author contacts, and version enforcement patterns [src/billing/ReversenseProduct.ts:68-114]().

```mermaid
classDiagram
    class LicenceManager {
        +shop: Record~string, ReversenseProduct~
        +wallet: Record~LicenseNo, ActivatedServices~
        +activateProduct(pProject, pProductCode) Product
        +getProduct(pProject, pProductCode) Product
        +registerNewProduct(pProduct, pConstructor) void
    }
    class BusinessPlan {
        +org: OrganizationUnitUUID
        +wallet: Purchase[]
        +credits: Record~ReversenseProductUUID, Record~BusinessPlanType, number~~
        +thresholds: ResourceThresholds
        +canPerformScan(pSubject, pPlans, pProduct) boolean
        +hasFreeScanSlot(pProduct) void
    }
    class ReversenseProduct {
        +code: ReversenseProductUUID
        +name: string
        +releases: ProductRelease[]
        +price: number
        +is(pCode) boolean
        +addRelease(pRelease) ProductRelease[]
    }
    class Purchase {
        +product: ReversenseProductUUID
        +plan: BusinessPlanType
        +hasExpired() boolean
    }
    LicenceManager --> ReversenseProduct : "catalogs"
    BusinessPlan --> Purchase : "contains wallet items"
    Purchase --> ReversenseProduct : "licenses"
```
*Diagram 3: Licensing, Billing and Product Catalog Data Flow*

Sources:
- `src/credit/LicenceManager.ts:49-179` [src/credit/LicenceManager.ts:49-179]()
- `src/billing/BusinessPlan.ts:32-226` [src/billing/BusinessPlan.ts:32-226]()
- `src/billing/ReversenseProduct.ts:63-142` [src/billing/ReversenseProduct.ts:63-142]()

---

# Page: Persistence Layer

# Persistence Layer

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/Analyzer.ts](src/Analyzer.ts)
- [src/AnalyzerDatabase.ts](src/AnalyzerDatabase.ts)
- [src/DataLocation.ts](src/DataLocation.ts)
- [src/ModelResource.ts](src/ModelResource.ts)
- [src/SearchAPI.ts](src/SearchAPI.ts)
- [src/analyzer/ProjectInput.ts](src/analyzer/ProjectInput.ts)
- [src/analyzer/StringAnalyzer.ts](src/analyzer/StringAnalyzer.ts)
- [src/android/AndroidAppAnalyzer.ts](src/android/AndroidAppAnalyzer.ts)
- [src/android/analyzer/AndroidPackageAnalyzer.ts](src/android/analyzer/AndroidPackageAnalyzer.ts)
- [src/database/ProjectDatabase.ts](src/database/ProjectDatabase.ts)
- [src/tags/TagManager.ts](src/tags/TagManager.ts)
- [src/tags/common/TagPresets.ts](src/tags/common/TagPresets.ts)

</details>



## Purpose and Scope

The persistence layer in Dexcalibur is responsible for storing, indexing, and retrieving project metadata, static code analysis structures, dynamic session events, and binary assets. It bridges the engine core with backend storage systems—primarily MongoDB for durable per-project records and GridFS for large binaries—while utilizing high-performance in-memory connectors for active analysis caches and query resolution.

As a parent page, this section provides a high-level architectural view of the database subsystems and object-relational mapping (ORM) abstractions. For granular technical details, refer to the child pages:
- [Engine & Project Databases](#10.1)
- [ORM & In-Memory Connectors](#10.2)

---

## 10.1. Engine & Project Databases

Dexcalibur organizes data storage into engine-level scopes and isolated per-project databases. Each project is assigned a dedicated MongoDB collection namespace managed through the `ProjectDatabase` class (`[src/database/ProjectDatabase.ts:117-137]()`), which coordinates persistence across classes, methods, fields, tags, and analyzer states. 

Binary assets, APKs, and large static payloads are stored using MongoDB's GridFS file database (`[src/database/ProjectDatabase.ts:127]()`), enabling efficient streaming and chunked retrieval. Additionally, searching and indexing capabilities across project artifacts are accelerated through the `MongoDbMerlinBackend` (`[src/database/ProjectDatabase.ts:135]()`), supporting complex search requests (`[src/Analyzer.ts:73]()`) and pattern matching.

```mermaid
graph TD
    Engine["DexcaliburEngine"] -->|Global Settings| EngineDB["Engine Database"]
    Project["DexcaliburProject"] -->|Manages| ProjDB["ProjectDatabase"]
    ProjDB -->|Binary Storage| GridFS["GridFSBucket"]
    ProjDB -->|Search Indexing| Merlin["MongoDbMerlinBackend"]
```
*Figure 1: Database Architecture Mapping (Natural Language to Code Entity Space)*

For details, see [Engine & Project Databases](#10.1).

Sources: `[src/database/ProjectDatabase.ts:117-137](), [src/Analyzer.ts:73]()`

---

## 10.2. ORM & In-Memory Connectors

To abstract database interactions, Dexcalibur implements a custom ORM layer built on top of `NodeProperty` decorators and type definitions (`[src/ModelResource.ts:60-122]()`). Model classes inherit serialization rules that transform complex object graphs into database-ready documents and reconstruct them upon hydration.

During active static analysis, `AnalyzerDatabase` coordinates both persistent database adapters and volatile in-memory connectors such as `InMemoryDbCollection` and `InMemoryDbIndex` (`[src/database/ProjectDatabase.ts:71-73](), [src/AnalyzerDatabase.ts:109-112]()`). These in-memory structures provide low-latency lookups for code entities (`[src/SearchAPI.ts:76-131]()`) before changes are flushed to permanent storage by automated save schedulers.

```mermaid
graph TD
    Model["Model Objects"] -->|Schema Definition| NodeProp["NodeProperty"]
    Analyzer["AnalyzerDatabase"] -->|Persistent Adapter| MongoAdapter["MongodbAdapter"]
    Analyzer -->|Volatile Cache| InMemory["InMemoryDbCollection"]
    Search["SearchAPISelector"] -->|Query Lookups| InMemory
```
*Figure 2: ORM and Connector Abstraction Mapping (Natural Language to Code Entity Space)*

For details, see [ORM & In-Memory Connectors](#10.2).

Sources: `[src/ModelResource.ts:60-122](), [src/database/ProjectDatabase.ts:71-73](), [src/AnalyzerDatabase.ts:109-112](), [src/SearchAPI.ts:76-131]()`

---

# Page: Engine & Project Databases

# Engine & Project Databases

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/Analyzer.ts](src/Analyzer.ts)
- [src/AnalyzerDatabase.ts](src/AnalyzerDatabase.ts)
- [src/DataLocation.ts](src/DataLocation.ts)
- [src/DexcaliburEngine.ts](src/DexcaliburEngine.ts)
- [src/DexcaliburProject.ts](src/DexcaliburProject.ts)
- [src/ModelResource.ts](src/ModelResource.ts)
- [src/NodeSchema.ts](src/NodeSchema.ts)
- [src/SearchAPI.ts](src/SearchAPI.ts)
- [src/WebServer.ts](src/WebServer.ts)
- [src/analyzer/ProjectInput.ts](src/analyzer/ProjectInput.ts)
- [src/analyzer/StringAnalyzer.ts](src/analyzer/StringAnalyzer.ts)
- [src/android/AndroidAppAnalyzer.ts](src/android/AndroidAppAnalyzer.ts)
- [src/android/analyzer/AndroidPackageAnalyzer.ts](src/android/analyzer/AndroidPackageAnalyzer.ts)
- [src/audit/AuditManager.ts](src/audit/AuditManager.ts)
- [src/audit/SignatureServerAPI.ts](src/audit/SignatureServerAPI.ts)
- [src/audit/common/Asset.ts](src/audit/common/Asset.ts)
- [src/audit/common/AssuranceModel.ts](src/audit/common/AssuranceModel.ts)
- [src/audit/common/AssuranceReport.ts](src/audit/common/AssuranceReport.ts)
- [src/audit/common/AssuranceScanner.ts](src/audit/common/AssuranceScanner.ts)
- [src/audit/common/Control.ts](src/audit/common/Control.ts)
- [src/audit/common/ControlAssessment.ts](src/audit/common/ControlAssessment.ts)
- [src/audit/common/GenericScanner.ts](src/audit/common/GenericScanner.ts)
- [src/audit/errors/AuditManagerException.ts](src/audit/errors/AuditManagerException.ts)
- [src/audit/scanner/PrivacyScanner.ts](src/audit/scanner/PrivacyScanner.ts)
- [src/database/EngineDatabase.ts](src/database/EngineDatabase.ts)
- [src/database/ProjectDatabase.ts](src/database/ProjectDatabase.ts)
- [src/tags/TagManager.ts](src/tags/TagManager.ts)
- [src/tags/common/TagPresets.ts](src/tags/common/TagPresets.ts)
- [src/webapi/audit.web.api.ts](src/webapi/audit.web.api.ts)

</details>



## Purpose and Scope
This page details the persistence layer architecture in Dexcalibur, focusing on the global engine-level database (`EngineDatabase`), per-project databases (`ProjectDatabase`), binary storage via GridFS, the MongoDB Merlin search backend (`MongoDbMerlinBackend`), and ORM node mappings (`NodeSchema`). Dexcalibur leverages MongoDB via the `@reversense/dexcalibur-orm` and `@reversense/dexcalibur-orm-mongodb` packages to store static analysis results, dynamic session logs, project configurations, and metadata.

---

## 1. EngineDatabase Connection

The `EngineDatabase` class manages the global server database connection (`INTERNAL_DB = "dxcserver"`), storing engine-wide state such as registered projects, devices, user accounts, sessions, system logs, and global assurance models [src/database/EngineDatabase.ts:1-126]().

### Key Responsibilities & Implementation
- **Connection Management**: Instantiated by `DexcaliburEngine`, it uses `MongodbAdapter` to connect to the MongoDB instance based on global settings [src/database/EngineDatabase.ts:121-142]().
- **Global Collections**: Manages core engine collections including `projects`, `devices`, `accounts`, `sessions`, `scans`, and `reports` [src/database/EngineDatabase.ts:84-103]().
- **File Database Interface**: Implements `IFileDatabase` to coordinate file storage operations across the engine scope [src/database/EngineDatabase.ts:126]().

```mermaid
graph TD
    subcode["Code Entity Space"]
    ED["EngineDatabase"] --> MA["MongodbAdapter"]
    ED --> C1["projects: MongodbDbCollection"]
    ED --> C2["devices: MongodbDbCollection"]
    ED --> C3["accounts: MongodbDbCollection"]
    ED --> C4["sessions: MongodbDbCollection"]
    ED --> C5["scans: MongodbDbCollection"]
    
    style ED fill:none,stroke:#000,stroke-width:1px
    style MA fill:none,stroke:#000,stroke-width:1px
    style C1 fill:none,stroke:#000,stroke-width:1px
    style C2 fill:none,stroke:#000,stroke-width:1px
    style C3 fill:none,stroke:#000,stroke-width:1px
    style C4 fill:none,stroke:#000,stroke-width:1px
    style C5 fill:none,stroke:#000,stroke-width:1px
```
*Figure 1: EngineDatabase collection architecture.*

Sources: `src/database/EngineDatabase.ts:84-155]()`

---

## 2. Per-Project ProjectDatabase

Each `DexcaliburProject` instance possesses an isolated `ProjectDatabase` instance (`src/database/ProjectDatabase.ts`), which handles all persistence operations for application-specific code models, hooks, and runtime events [src/database/ProjectDatabase.ts:117-136]().

### Database Naming & Isolation
Project databases are prefixed with `dxc_` followed by the project identifier (`PROJECT_DB_PREFIX = "dxc_"`) [src/database/ProjectDatabase.ts:110]().

### Supported Node Types
`ProjectDatabase` defines a comprehensive list of supported ORM `NodeType` instances representing static and dynamic analysis models [src/database/ProjectDatabase.ts:146-180]():
- **Tags & State**: `Tag.TYPE`, `TagCategory.TYPE`, `AnalyzerState.TYPE` [src/database/ProjectDatabase.ts:147-149]()
- **Code Models**: `ModelClass.TYPE`, `ModelPackage.TYPE`, `ModelMethod.TYPE`, `ModelField.TYPE`, `ModelFunction.TYPE` [src/database/ProjectDatabase.ts:172-180]()
- **Hook & Runtime**: `HookSession.TYPE`, `KeyPoint.TYPE`, `JavaMethodHook.TYPE`, `NativeFunctionHook.TYPE`, `RuntimeEvent.TYPE` [src/database/ProjectDatabase.ts:150-161]()

```mermaid
graph TD
    subcode["Code Entity Space"]
    DP["ProjectDatabase"] --> MA2["MongodbAdapter"]
    DP --> BE["MongoDbMerlinBackend"]
    DP --> FS["GridFSBucket"]
    DP --> MC["ModelClass.TYPE"]
    DP --> MM["ModelMethod.TYPE"]
    DP --> HS["HookSession.TYPE"]

    style DP fill:none,stroke:#000,stroke-width:1px
    style MA2 fill:none,stroke:#000,stroke-width:1px
    style BE fill:none,stroke:#000,stroke-width:1px
    style FS fill:none,stroke:#000,stroke-width:1px
    style MC fill:none,stroke:#000,stroke-width:1px
    style MM fill:none,stroke:#000,stroke-width:1px
    style HS fill:none,stroke:#000,stroke-width:1px
```
*Figure 2: ProjectDatabase internal components.*

Sources: `src/database/ProjectDatabase.ts:117-180]()`

---

## 3. GridFS File Database

For storing binary files, application packages (APK, IPA), raw disassembly dumps, and workspace attachments, `ProjectDatabase` initializes a `GridFSBucket` (`_wsBucket`) [src/database/ProjectDatabase.ts:127]() integrated through `ProjectFileDatabase` and `FileManager` utilities [src/database/ProjectDatabase.ts:77-80]() to manage binary large objects (BLOBs) efficiently within MongoDB.

Sources: `src/database/ProjectDatabase.ts:75-80](), [src/database/ProjectDatabase.ts:127()`

---

## 4. Mongo Merlin Backend

The `ProjectDatabase` embeds a `MongoDbMerlinBackend` (`_merlinBE`) [src/database/ProjectDatabase.ts:135]() to power complex code model queries and DSL searches (`MerlinSearchRequest`) [src/database/ProjectDatabase.ts:72,121](). It translates search selectors directly into optimized MongoDB queries against the project collections.

Sources: `src/database/ProjectDatabase.ts:81-135]()`

---

## 5. NodeSchema Mappings

The persistence subsystem uses `NodeSchema` (`src/NodeSchema.ts`) to map domain model classes to ORM node definitions and configure data sources via `DataSourceHelper` [src/NodeSchema.ts:116-145]().

### Data Source Mapping
`DataSourceHelper` registers distinct retrieval strategies for different execution contexts:
- **`MEM`**: In-memory lookup via `InMemoryConnector` [src/NodeSchema.ts:116-123]()
- **`FILE`**: Filesystem-backed entry retrieval [src/NodeSchema.ts:124-131]()
- **`PROJECT_DB`**: Asynchronous database fetcher querying `ProjectDatabase` collections [src/NodeSchema.ts:132-145]()

```mermaid
graph TD
    subcode["Code Entity Space"]
    NS["NodeSchema"] --> DSH["DataSourceHelper"]
    DSH --> SRC1["MEM: InMemoryConnector"]
    DSH --> SRC2["FILE: FileDatabase"]
    DSH --> SRC3["PROJECT_DB: ProjectDatabase"]

    style NS fill:none,stroke:#000,stroke-width:1px
    style DSH fill:none,stroke:#000,stroke-width:1px
    style SRC1 fill:none,stroke:#000,stroke-width:1px
    style SRC2 fill:none,stroke:#000,stroke-width:1px
    style SRC3 fill:none,stroke:#000,stroke-width:1px
```
*Figure 3: NodeSchema and DataSourceHelper bindings.*

Sources: `src/NodeSchema.ts:116-145()`

---

# Page: ORM & In-Memory Connectors

# ORM & In-Memory Connectors

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [connectors/inmemory/InMemoryDb.ts](connectors/inmemory/InMemoryDb.ts)
- [connectors/inmemory/InMemoryDbCollection.ts](connectors/inmemory/InMemoryDbCollection.ts)
- [connectors/inmemory/InMemoryDbIndex.ts](connectors/inmemory/InMemoryDbIndex.ts)
- [connectors/inmemory/SerializedObject.ts](connectors/inmemory/SerializedObject.ts)
- [connectors/inmemory/adapter.ts](connectors/inmemory/adapter.ts)
- [src/Architecture.ts](src/Architecture.ts)
- [src/ModelFileSection.ts](src/ModelFileSection.ts)
- [src/binary/ABI.ts](src/binary/ABI.ts)
- [src/persist/PersistenceCache.ts](src/persist/PersistenceCache.ts)
- [src/persist/orm/DbAbstraction.ts](src/persist/orm/DbAbstraction.ts)
- [src/persist/orm/IPersistent.ts](src/persist/orm/IPersistent.ts)
- [src/persist/orm/NodeProperty.ts](src/persist/orm/NodeProperty.ts)

</details>



This page documents the Object-Relational Mapping (ORM) abstraction layer, persistence caching mechanisms, and in-memory database connectors used by Dexcalibur. It details how data schemas are defined via `NodeProperty`, how persistence interfaces (`IPersistent`, `IDatabase`, `IDbCollection`, `IDbIndex`) structure storage, and how the in-memory connector (`InMemoryConnector`) manages transient and serialized entities alongside the Merlin search backend.

---

## 10.2.1 NodeProperty & Database Abstraction Interfaces

Dexcalibur decouples its data models from underlying storage engines using a custom ORM and abstraction layer defined in `src/persist/orm/DbAbstraction.ts` and `src/persist/orm/NodeProperty.ts`.

### Core Database Abstraction Enums and Interfaces
*   `DbDataType`: Enumerates supported primitive and complex data types (e.g., `STRING`, `BLOB`, `INTEGER`, `BOOLEAN`, `DATETIME`) [src/persist/orm/DbAbstraction.ts:26-65]().
*   `DbKeyType`: Defines key constraints (`PRIMARY`, `FOREIGN`, `COMPOSITE`) [src/persist/orm/DbAbstraction.ts:67-71]().
*   `IDatabaseAdapter`: Interface for database connector drivers handling connections, lifecycle management, and retrieval of collections or indexes [src/persist/orm/DbAbstraction.ts:158-172]().
*   `IDatabase`: Represents a logical database instance containing collections and indexes [src/persist/orm/DbAbstraction.ts:175-204]().
*   `IDbSet`, `IDbCollection`, `IDbIndex`: Set interfaces defining operations for key-value maps (`IDbCollection`) and ordered index arrays (`IDbIndex`) [src/persist/orm/DbAbstraction.ts:83-149]().

### NodeProperty Configuration
The `NodeProperty` class defines schema attributes for individual properties on a `NodeType`. It supports method chaining to set data types, constraints, uniqueness, defaults, and relations (`single` or `multiple`) [src/persist/orm/NodeProperty.ts:35-265]().

```typescript
// Example usage pattern for defining node properties
(new NodeProperty("o")).type(DbDataType.INTEGER).def(-1).descr("Offset")
```

```mermaid
classDiagram
    direction TB
    class IDatabaseAdapter {
        +exists() boolean
        +connect(pOptions) any
        +getDB() IDatabase
        +getIndex(pName) IDbIndex
        +getCollection(pName) IDbCollection
    }
    class IDatabase {
        +conn IDatabaseAdapter
        +newCollection(name, pNodeType) IDbCollection
        +newIndex(name, pNodeType) IDbIndex
        +getIndex(name, pNodeType) IDbIndex
    }
    class IDbSet {
        +map(fn) void
        +getAsList() any[]
        +size() number
        +toJsonObject() any
    }
    class IDbCollection {
        +setEntry(key, value)
        +getEntry(key) any
        +hasEntry(key) boolean
    }
    class IDbIndex {
        +insert(ref, force)
        +getEntry(offset) any
    }
    class NodeProperty {
        +_name string
        +_type DbDataType
        +_key DbKeyType
        +type(pType) NodeProperty
        +key(pKeyType) NodeProperty
        +single(pNodeType) NodeProperty
        +multiple(pNodeType, pFkName) NodeProperty
    }

    IDatabaseAdapter --> IDatabase : "manages"
    IDatabase --> IDbCollection : "contains"
    IDatabase --> IDbIndex : "contains"
    IDbSet <|-- IDbCollection
    IDbSet <|-- IDbIndex
```
*Sources: `src/persist/orm/DbAbstraction.ts:83-204`(), `src/persist/orm/NodeProperty.ts:35-265`()*

---

## 10.2.2 The Persistent Entity Model (`IPersistent`)

Entities that participate in Dexcalibur's persistence layer implement the `IPersistent` interface. This interface standardizes internal type classification and unique identifier retrieval across all model classes.

*   `__`: Represents the internal node type (`NodeInternalType`) [src/persist/orm/IPersistent.ts:28]().
*   `getUID()`: Returns a unique identifier for the persistent object instance [src/persist/orm/IPersistent.ts:30]().

```mermaid
classDiagram
    direction TB
    class IPersistent {
        +__ NodeInternalType
        +getUID() any
    }
    class ModelFileSection {
        +__: NodeInternalType
        +o: number
        +l: number
        +t: string
        +getOffset() number
        +getUID() any
    }

    IPersistent <|.. ModelFileSection
```
*Sources: `src/persist/orm/IPersistent.ts:26-31`(), `src/ModelFileSection.ts:36-49`()*

---

## 10.2.3 Persistence Cache Architecture

The `PersistenceCache` class manages an in-memory caching layer for persisted collections and indexes, optimizing retrieval performance for frequently accessed nodes.

*   `_d`: An internal array storing cached entry data objects [src/persist/PersistenceCache.ts:71]().
*   `_i`: A map of secondary indexes (`CacheIndexes`) mapped by property name [src/persist/PersistenceCache.ts:81]().
*   Key methods include `has()`, `indexOf()`, `getEntry()`, and `removeEntry()` which allow O(1) lookups across indexed node properties [src/persist/PersistenceCache.ts:134-235]().

```mermaid
graph TD
    A["PersistenceCache"] --> B["_inames Array"]
    A --> C["_i CacheIndexes Map"]
    A --> D["_d Entries Array"]
    C --> E["Index Property (e.g. uid)"]
    E --> F["Offset in _d"]
    D --> G["Cached Entity Object"]
```
*Sources: `src/persist/PersistenceCache.ts:61-235`()*

---

## 10.2.4 In-Memory Connectors & Database Engines

When running without a persistent MongoDB backend or for volatile runtime data (such as dynamically loaded DEX bytecode and intercepted method hooks), Dexcalibur uses the in-memory connector package located under `connectors/inmemory/`.

### Components
*   `InMemoryConnector`: Implements `IDatabaseAdapter` to instantiate and manage in-memory database sessions (`InMemoryDb`) [connectors/inmemory/adapter.ts:22-143]().
*   `InMemoryDb`: Implements `IDatabase`, storing collections and indexes in local memory dictionaries (`indexes`) [connectors/inmemory/InMemoryDb.ts:21-198]().
*   `InMemoryDbCollection`: Implements `IDbCollection` as a key-value mapping structure (`values`) [connectors/inmemory/InMemoryDbCollection.ts:21-189]().
*   `InMemoryDbIndex`: Implements `IDbIndex` as an ordered array (`refs`) [connectors/inmemory/InMemoryDbIndex.ts:22-239]().
*   `SerializedObject`: Provides helper utilities for serializing and unserializing complex model graphs against a registry of core classes (`ModelClass`, `ModelMethod`, `UserAccount`, etc.) [connectors/inmemory/SerializedObject.ts:30-96]().

```mermaid
classDiagram
    direction TB
    class InMemoryConnector {
        +ctx DexcaliburProject
        +db: InMemoryDb
        +connect(pOptions) boolean
        +getDB() IDatabase
    }
    class InMemoryDb {
        +conn: InMemoryConnector
        +indexes: any
        +newCollection(name, pNodeType) IDbCollection
        +newIndex(name, pNodeType) IDbIndex
    }
    class InMemoryDbCollection {
        +name: string
        +values: any
        +setEntry(key, value)
        +getEntry(key) any
    }
    class InMemoryDbIndex {
        +name: string
        +refs: any[]
        +insert(ref, force)
        +getEntry(offset) any
    }

    InMemoryConnector --> InMemoryDb : "initializes"
    InMemoryDb --> InMemoryDbCollection : "manages"
    InMemoryDb --> InMemoryDbIndex : "manages"
```
*Sources: `connectors/inmemory/adapter.ts:22-143`(), `connectors/inmemory/InMemoryDb.ts:21-198`(), `connectors/inmemory/InMemoryDbCollection.ts:21-36`(), `connectors/inmemory/InMemoryDbIndex.ts:22-43`()*

---

## 10.2.5 Indexing and Merlin Backend Integration

Both `InMemoryDbIndex` and `InMemoryDbCollection` delegate advanced query execution to an instance of `InMemoryMerlinBackend` associated with the index or collection set.

*   `merlinBackend`: An instance of `InMemoryMerlinBackend` initialized alongside indexes and collections [connectors/inmemory/InMemoryDbIndex.ts:31-43](), [connectors/inmemory/InMemoryDbCollection.ts:30-36]().
*   `search(pRequest, pResult)`: Executes complex `MerlinSearchRequest` queries against in-memory records, returning filtered result sets conforming to `IDbIndex` [connectors/inmemory/InMemoryDbIndex.ts:236-239](), [connectors/inmemory/InMemoryDbCollection.ts:142-144]().

```mermaid
sequenceDiagram
    participant Caller
    participant InMemoryDbIndex
    participant InMemoryMerlinBackend

    Caller->>InMemoryDbIndex: search(pRequest, pResult)
    InMemoryDbIndex->>InMemoryMerlinBackend: search(pRequest, pResult)
    InMemoryMerlinBackend-->>InMemoryDbIndex: Promise<IDbIndex>
    InMemoryDbIndex-->>Caller: Resolved IDbIndex Result
```
*Sources: `connectors/inmemory/InMemoryDbIndex.ts:236-239`(), `connectors/inmemory/InMemoryDbCollection.ts:142-144`()*

---

# Page: Build, Packaging & Testing

# Build, Packaging & Testing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/CI.yml](.github/workflows/CI.yml)
- [.github/workflows/DockerExtra.yml](.github/workflows/DockerExtra.yml)
- [scripts/os_scripts/darwin.build.sh](scripts/os_scripts/darwin.build.sh)
- [scripts/os_scripts/darwin.prebuild.sh](scripts/os_scripts/darwin.prebuild.sh)
- [scripts/os_scripts/darwin.test.js](scripts/os_scripts/darwin.test.js)
- [scripts/os_scripts/linux.build.sh](scripts/os_scripts/linux.build.sh)
- [scripts/os_scripts/linux.prebuild.sh](scripts/os_scripts/linux.prebuild.sh)
- [src/webserver/WebGuiHelper.ts](src/webserver/WebGuiHelper.ts)

</details>



## Purpose and Scope
This page serves as a high-level overview of the build, packaging, deployment, and testing infrastructure of Dexcalibur. The codebase relies on automated GitHub Actions workflows [/.github/workflows/CI.yml:1-208], containerization pipelines [/.github/workflows/DockerExtra.yml:1-147], platform-specific shell scripts [scripts/os_scripts/linux.build.sh:1-97], and structured unit test suites to maintain cross-platform stability and deployment readiness.

For detailed information, refer to the child pages:
- [CI/CD & Build Scripts](#11.1)
- [Docker Images & Deployment](#11.2)
- [Test Infrastructure](#11.3)

---

## Build and Deployment Pipeline Architecture

The following diagram bridges the natural language concepts of build triggers and packaging steps to their concrete files and build scripts within the repository.

```mermaid
graph TD
    Trigger[Workflow Trigger] -->|github_action| GHWorkflow[".github/workflows/CI.yml"]
    GHWorkflow -->|matrix_test| NodeTest["Node Test Job"]
    GHWorkflow -->|build_core| BuildScript["Build Script Execution"]
    
    subgraph BuildScripts ["OS Build Scripts"]
        LinuxBuild["scripts/os_scripts/linux.build.sh"]
        DarwinBuild["scripts/os_scripts/darwin.build.sh"]
    end
    
    BuildScript --> LinuxBuild
    BuildScript --> DarwinBuild
    
    LinuxBuild -->|transpile| TSC["TypeScript Compiler tsc"]
    DarwinBuild -->|transpile| TSC
    
    TSC --> PackageArtifacts["Tarball & Node Packaging"]
    
    DockerTrigger[Docker Trigger] --> DockerWorkflow[".github/workflows/DockerExtra.yml"]
    DockerWorkflow --> DockerBase["docker/linux_x64/Dockerfile.base"]
```
*Sources: [/.github/workflows/CI.yml:1-158], [/.github/workflows/DockerExtra.yml:35-89], [scripts/os_scripts/linux.build.sh:1-97], [scripts/os_scripts/darwin.build.sh:1-92]*

---

## 11.1 CI/CD & Build Scripts

The continuous integration pipeline is defined via GitHub Actions workflows [/.github/workflows/CI.yml:1-87] which orchestrate automated testing across multiple Node.js versions (`20`, `22`, `24`) [/.github/workflows/CI.yml:88-102] and handle static analysis. Platform-specific build scripts (`linux.build.sh`, `darwin.build.sh`) handle environment preparation, TypeScript transpilation (`tsc`), dependency pruning, and artifact bundling [scripts/os_scripts/linux.build.sh:1-97, scripts/os_scripts/darwin.build.sh:1-92].

For deep dives into GitHub Actions workflows, OS-specific prebuild/build steps, `tsconfig` variants, `.npmignore`, and packaging rules, see [CI/CD & Build Scripts](#11.1).

*Sources: [/.github/workflows/CI.yml:1-208], [scripts/os_scripts/linux.build.sh:1-97], [scripts/os_scripts/darwin.build.sh:1-92], [scripts/os_scripts/linux.prebuild.sh:1-2], [scripts/os_scripts/darwin.prebuild.sh:1-2]*

---

## 11.2 Docker Images & Deployment

Deployment configurations include container definitions for base environments and application runtimes [/.github/workflows/DockerExtra.yml:1-89]. Toolchain provisioning, environment variables, port mappings, and volume mounts are managed to support headless execution and remote engine nodes. Web GUI configurations are parsed via [src/webserver/WebGuiHelper.ts:29-69] to mount specific user interfaces into the web server.

For details on base/app Dockerfiles, toolchain provisioning via `dexcalibur-adm`, environment variables, and UI image mounting, see [Docker Images & Deployment](#11.2).

*Sources: [/.github/workflows/DockerExtra.yml:1-147], [src/webserver/WebGuiHelper.ts:29-69]*

---

## 11.3 Test Infrastructure

The testing framework validates core engine behaviors, authentication services, parsers, and inspectors through automated test suites [/.github/workflows/CI.yml:88-102]. Test execution leverages specialized fixtures, workspace layouts, and execution helpers to simulate runtime environments and inspect analysis outputs.

For information regarding the `test/` directory layout, test fixtures, `TestHelper`/`TestExecHelper`, and unit test patterns across settings and parsers, see [Test Infrastructure](#11.3).

*Sources: [/.github/workflows/CI.yml:88-102], [scripts/os_scripts/darwin.test.js:1-1]*

---

# Page: CI/CD & Build Scripts

# CI/CD & Build Scripts

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/CI.yml](.github/workflows/CI.yml)
- [.github/workflows/DockerExtra.yml](.github/workflows/DockerExtra.yml)
- [.npmignore](.npmignore)
- [.npmignore.default](.npmignore.default)
- [.npmignore.prebuilt](.npmignore.prebuilt)
- [.npmrc](.npmrc)
- [.projid](.projid)
- [CHANGELOG.md](CHANGELOG.md)
- [build.sh](build.sh)
- [scripts/os_scripts/darwin.build.sh](scripts/os_scripts/darwin.build.sh)
- [scripts/os_scripts/darwin.postbuild-electron.sh](scripts/os_scripts/darwin.postbuild-electron.sh)
- [scripts/os_scripts/darwin.prebuild-electron.sh](scripts/os_scripts/darwin.prebuild-electron.sh)
- [scripts/os_scripts/darwin.prebuild-node.sh](scripts/os_scripts/darwin.prebuild-node.sh)
- [scripts/os_scripts/darwin.prebuild.sh](scripts/os_scripts/darwin.prebuild.sh)
- [scripts/os_scripts/darwin.test.js](scripts/os_scripts/darwin.test.js)
- [scripts/os_scripts/linux.build.sh](scripts/os_scripts/linux.build.sh)
- [scripts/os_scripts/linux.prebuild-electron.sh](scripts/os_scripts/linux.prebuild-electron.sh)
- [scripts/os_scripts/linux.prebuild-node.sh](scripts/os_scripts/linux.prebuild-node.sh)
- [scripts/os_scripts/linux.prebuild.sh](scripts/os_scripts/linux.prebuild.sh)
- [scripts/run_os_script.mjs](scripts/run_os_script.mjs)
- [src/analyzer/INativeHelper.ts](src/analyzer/INativeHelper.ts)
- [src/webserver/WebGuiHelper.ts](src/webserver/WebGuiHelper.ts)
- [test/CryptoUtils.test.mts](test/CryptoUtils.test.mts)
- [test/ModelFile.test.ts](test/ModelFile.test.ts)
- [test/R2Helper.test.ts](test/R2Helper.test.ts)
- [test/RunOsScript.test.mjs](test/RunOsScript.test.mjs)
- [tsconfig.json](tsconfig.json)

</details>



## Purpose and Scope
This section covers the continuous integration, build orchestration, packaging, and platform-specific compilation scripts used within the Dexcalibur codebase. It details GitHub Actions workflows, operating-system-specific build/prebuild scripts (`os_scripts`), TypeScript configuration variants (`tsconfig.json`), npm packaging exclusions (`.npmignore`), and native binding post-installation routines (`build.sh` and electron post-build handlers).

---

## 1. GitHub Actions CI/CD Workflows

Dexcalibur utilizes GitHub Actions workflows defined in the `.github` directory to automate testing, static analysis, container builds, and release packaging. The primary pipeline is defined in `.github/workflows/CI.yml`, while auxiliary containerization workflows are located in `.github/workflows/DockerExtra.yml`.

The workflow triggers on pushes to `main`, release publication events, or manual dispatches (`workflow_dispatch`), allowing configurable inputs such as static analysis execution, skipping tests, or specifying target SDK versions `.github/workflows/CI.yml:1-55`.

```mermaid
graph TD
    sub:Workflow["GitHub Actions CI Pipeline (.github/workflows/CI.yml)"]
    sub:Detect["detect-node-version job"] --> sub:Test["test job (Node 20, 22, 24)"]
    sub:Test --> sub:Static["static-analysis job (Qodana)"]
    sub:Detect --> sub:Build["build job (ubuntu-latest)"]
    sub:Build --> sub:Artifacts["Publish Deno & Node Tarballs"]
    sub:Build --> sub:Agent["Install Reversense Agent"]
    sub:Build --> sub:UI["Install dxc-ui-reverse"]

    style sub:Workflow fill:none,stroke:#000,stroke-width:2px
```
*Diagram: High-level flow of the main CI/CD workflow jobs.*

Sources: `[.github/workflows/CI.yml:1-208](), [.github/workflows/DockerExtra.yml:1-89]()`

---

## 2. Per-Platform Build Scripts (`os_scripts`)

Platform-specific scripts manage the preparation, compilation, and assembly of the distribution bundle (`dist/`). These scripts handle environment variables like `DXC_USE_ARTIFACTS`, pull down external agent builds, and package required application assets.

### Linux and macOS Build Scripts
The build scripts clean the `./dist` directory, transpile TypeScript files using `tsc`, copy dependencies, and verify the existence of agent binaries (`scripts/os_scripts/linux.build.sh`, `scripts/os_scripts/darwin.build.sh`).

```mermaid
graph TD
    sub:BuildScript["os_scripts Build Pipeline"]
    sub:Clean["Clean dist/ folder"] --> sub:Transpile["Transpile TS via tsc"]
    sub:Transpile --> sub:AgentCheck["Verify/Download dexcalibur-agent"]
    sub:AgentCheck --> sub:CopyAssets["Copy scripts, node_modules, package.json, assets"]
    sub:CopyAssets --> sub:TestMode{"DXC_TEST_BUILD == 1?"}
    sub:TestMode -- "Yes" --> sub:CopyTest["Copy ./test directory"]
    sub:TestMode -- "No" --> sub:Terminate["Build Terminated"]

    style sub:BuildScript fill:none,stroke:#000,stroke-width:2px
```
*Diagram: Execution sequence within platform build scripts.*

Sources: `[scripts/os_scripts/darwin.build.sh:1-94](), [scripts/os_scripts/linux.build.sh:1-97](), [build.sh:1-23]()`

---

## 3. Electron & Native Binding Post-Build Processing

When compiling for desktop deployment or integrating with Electron-based UIs (such as `dxc-ui-reverse`), native bindings like `frida` and `better-sqlite3` require specific platform adjustments, symbol stripping, and architecture codesigning (e.g., Apple Silicon `arm64`).

```mermaid
graph TD
    sub:PostBuild["darwin.postbuild-electron.sh"]
    sub:CleanNode["Remove existing frida_binding.node"] --> sub:CopyBinding["Copy electron_frida_binding.node"]
    sub:CopyBinding --> sub:Sign{"Architecture is arm64?"}
    sub:Sign -- "Yes" --> sub:Codesign["Perform ad-hoc codesign with DXC_SIGNING_IDENTITY"]
    sub:Sign -- "No" --> sub:LinkUI{"dexcalibur-ui present?"}
    sub:Codesign --> sub:LinkUI
    sub:LinkUI -- "Yes" --> sub:Symlink["Create symbolic link to dxc-web node_modules"]
    sub:LinkUI -- "No" --> sub:Done["Post-build Complete"]

    style sub:PostBuild fill:none,stroke:#000,stroke-width:2px
```
*Diagram: Post-build electron environment configuration and code signing.*

Sources: `[scripts/os_scripts/darwin.postbuild-electron.sh:1-65]()`

---

## 4. TypeScript Configuration (`tsconfig.json`)

The TypeScript compiler configuration targets modern Node.js environments (`ES2022`) using `NodeNext` module resolution to seamlessly interoperate with ES modules across the engine and inspectors.

```json
{
  "compilerOptions": {
    "lib": ["es2022"],
    "target": "ES2022",
    "module": "NodeNext",
    "declaration": true,
    "outDir": "./dist",
    "moduleResolution": "nodenext",
    "allowJs": true
  },
  "include": [
    "src/**/*.ts",
    "dexcalibur.ts",
    "dexcalibur-adm.mts",
    "connectors/**/*.ts",
    "inspectors/**/*.ts"
  ]
}
```

Key compiler properties enforce strict type checking, declaration file generation for external consumers, and proper scoping of source files under `src/`, root entrypoints (`dexcalibur.ts`, `dexcalibur-adm.mts`), and inspector modules (`inspectors/**/*.ts`).

Sources: `[tsconfig.json:1-36]()`

---

## 5. Packaging & Distribution Exclusions (`.npmignore`)

To keep published npm packages lightweight and secure, development files, test fixtures, source code, and intermediate build caches are excluded via `.npmignore`.

```text
.npmrc
.nyc_output/
.github/
.idea/
.gitignore
node_modules/*
docker/*
src/*
dist/webserver/*
test/*
bin/*
inspectors/*
out/*
```

Sources: `[.npmignore:1-16]()`

---

# Page: Docker Images & Deployment

# Docker Images & Deployment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docker/base/linux_x64/Dockerfile](docker/base/linux_x64/Dockerfile)
- [docker/linux_arm64/Dockerfile.deprecated](docker/linux_arm64/Dockerfile.deprecated)
- [docker/linux_x64/Dockerfile](docker/linux_x64/Dockerfile)
- [docker/linux_x64/Dockerfile.backup](docker/linux_x64/Dockerfile.backup)
- [docker/linux_x64/Dockerfile.base](docker/linux_x64/Dockerfile.base)
- [docker/linux_x64_base/Dockerfile](docker/linux_x64_base/Dockerfile)
- [docker/mac_arm64/Dockerfile](docker/mac_arm64/Dockerfile)
- [docker/mac_arm64/Dockerfile.old](docker/mac_arm64/Dockerfile.old)
- [docker/mac_x64/Dockerfile.deprecated](docker/mac_x64/Dockerfile.deprecated)
- [docker/scripts/start.sh](docker/scripts/start.sh)
- [docker/uis_x64/Dockerfile](docker/uis_x64/Dockerfile)
- [src/parser/DexParser.ts](src/parser/DexParser.ts)
- [src/parser/common/AndroidBinaryResourceUtils.ts](src/parser/common/AndroidBinaryResourceUtils.ts)

</details>



Dexcalibur provides a containerized deployment architecture designed to isolate heavy reversing toolchains, mobile SDKs, and analysis workspaces. The container ecosystem is split into a stable **Base Image** containing non-volatile third-party tools, a **Main Application Image** containing the core server and toolchain provisioning, and **UI Overlay Images** that mount distinct web interfaces.

---

## 1. Base Image Architecture

The foundational layer for Dexcalibur on Linux x64 is defined in `docker/linux_x64/Dockerfile.base` [docker/linux_x64/Dockerfile.base:1-163]() (and alternative base definitions like `docker/base/linux_x64/Dockerfile` [docker/base/linux_x64/Dockerfile:1-198]()). It uses `eclipse-temurin:21-jdk-jammy` as its parent image to provide a robust Java 21 and Ubuntu Jammy runtime environment.

### Provisioned Toolchain Components
The base image installs core system packages, compilers, and security tools required for static/dynamic analysis:
- **Runtime & Compilers**: Node.js (Node 18/24 via NodeSource), Python 3, Rust (`rustup`), `build-essential`, `pkg-config`, `libssl-dev`.
- **Android SDK**: Android command-line tools (`ANDROID_SDK_ROOT` set to `/home/dexcalibur-bin/android`) and platform-tools via `sdkmanager` [docker/linux_x64/Dockerfile.base:35-36, 142]().
- **Analysis Binaries (Source-Built)**:
  - `apkeep` (v0.17.0) [docker/linux_x64/Dockerfile.base:26, 110-120]() built from source via cargo.
  - `binwalk` (v3.1.0) [docker/linux_x64/Dockerfile.base:25, 123-136]() with extraction symlink adjustments (`BINWALK_RM_EXTRACTION_SYMLINK=1`).
  - `radare2` cloned and installed from its official repository [docker/linux_x64/Dockerfile.base:144-149]().
- **Java Reversing Utilities**: `apktool` (v2.12.0) and `baksmali` (v2.5.2) JAR files downloaded into temporary staging folders [docker/linux_x64/Dockerfile.base:23-24, 153-155]().
- **Orchestration**: `kubectl` binary installed at `/usr/local/bin/kubectl` [docker/linux_x64/Dockerfile.base:63-68]() for cluster-mode node management.

```mermaid
graph TD
    Parent["eclipse-temurin:21-jdk-jammy"] --> SysDeps["System Packages & Build Essentials"]
    SysDeps --> Node["Node.js & npm"]
    SysDeps --> Rust["Rust Toolchain (.cargo)"]
    SysDeps --> Python["Python 3 & pip"]
    SysDeps --> Kube["Kubernetes kubectl"]
    
    SysDeps --> AndroidSDK["Android SDK & platform-tools"]
    AndroidSDK --> Apkeep["apkeep (Rust binary)"]
    AndroidSDK --> Binwalk["binwalk (Rust/Python)"]
    AndroidSDK --> Radare2["radare2 (Native binary)"]
    
    SysDeps --> Apktool["apktool.jar"]
    SysDeps --> Baksmali["baksmali.jar"]
```
*Sources: [docker/linux_x64/Dockerfile.base:1-163](), [docker/base/linux_x64/Dockerfile:1-198]()*

---

## 2. Main Application Image & Toolchain Provisioning

The main container image (`docker/linux_x64/Dockerfile`) inherits from `dexcalibur-base:latest` [docker/linux_x64/Dockerfile:9]() and packages the compiled Dexcalibur server release archive (`dxc-server-linux.tar.gz`) [docker/linux_x64/Dockerfile:88]().

### Build Arguments and Environment Variables
The image accepts build arguments that map directly into runtime environment variables controlling ports, database connections, and heap sizes:

| Environment Variable | Default Value | Description |
|----------------------|---------------|-------------|
| `DXC_USER_SRV` | `dexcalibur-bin` | Unprivileged service user executing the server |
| `DXC_HTTP_PORT` | `8080` | Main REST API and HTTP server port [docker/linux_x64/Dockerfile:18]() |
| `DXC_WS_PORT` | `8001` | WebSocket server port [docker/linux_x64/Dockerfile:19]() |
| `DXC_HTTPS_PORT` | `8443` | Secured HTTPS endpoint port [docker/linux_x64/Dockerfile:20]() |
| `DXC_HEAP_SZ` | `4096` | Node.js V8 heap size limit (MB) [docker/linux_x64/Dockerfile:21]() |
| `DXC_DB_HOST` / `PORT` | `127.0.0.1` / `27017` | MongoDB connection parameters [docker/linux_x64/Dockerfile:24-25]() |

```mermaid
graph TD
    BaseImg["dexcalibur-base:latest"] --> CopyServer["Copy dxc-server-linux.tar.gz"]
    CopyServer --> Unpack["Extract Server Archive"]
    Unpack --> AdmServer["node ./dexcalibur-adm.mjs server --create-home"]
    AdmServer --> DBAuth["Generate db.credentials"]
    DBAuth --> AdmTools["node ./dexcalibur-adm.mjs tools --name=..."]
    AdmTools --> Verify["Verify Installation (--check)"]
    Verify --> Entrypoint["ENTRYPOINT node ./dexcalibur.js"]
```
*Sources: [docker/linux_x64/Dockerfile:1-147]()*

### Toolchain Provisioning via `dexcalibur-adm`
During build time, the container executes `dexcalibur-adm.mjs` commands to register external analysis tool paths and configure the workspace home directory [docker/linux_x64/Dockerfile:100-138]():
```bash
node ./dexcalibur-adm.mjs tools --name=java --path=java
node ./dexcalibur-adm.mjs tools --name=python --path=python3
node ./dexcalibur-adm.mjs tools --name=frida --path=frida
node ./dexcalibur-adm.mjs tools --name=radare2 --path=r2
node ./dexcalibur-adm.mjs tools --name=adb --path=${ANDROID_SDK_ROOT}/platform-tools/adb
node ./dexcalibur-adm.mjs tools --name=binwalk --path=binwalk
node ./dexcalibur-adm.mjs tools --name=shell --path=/bin/sh
node ./dexcalibur-adm.mjs tools --name=baksmali --path=${DXC_USER_HOME}/.dexcalibur/.dxc/bin/baksmali.jar
node ./dexcalibur-adm.mjs tools --name=apktool --path=${DXC_USER_HOME}/.dexcalibur/.dxc/bin/apktool.jar
```
*Sources: [docker/linux_x64/Dockerfile:122-130]()*

---

## 3. UI Images & Overlay Architecture

Dexcalibur decouples its web interfaces from the core server engine. The UI overlay image (`docker/uis_x64/Dockerfile`) builds upon the core server image and injects pre-compiled frontend bundles (`dxc-home-dist.tar.gz` and `dxc-pro-dist.tar.gz`) into the webserver document root [docker/uis_x64/Dockerfile:1-27]().

```mermaid
graph TD
    CoreServer["rg.fr-par.scw.cloud/reversense/dxc-core-server"] --> CreateFolder["Create artifacts_uis folder"]
    CreateFolder --> ExtractHome["Extract dxc-home-dist.tar.gz"]
    CreateFolder --> ExtractPro["Extract dxc-pro-dist.tar.gz"]
    ExtractHome --> MoveHome["Move to /dist/src/webserver/www/home"]
    ExtractPro --> MovePro["Move to /dist/src/webserver/www/pro"]
    MoveHome --> Entry["ENTRYPOINT node ./dexcalibur.js"]
    MovePro --> Entry
```
*Sources: [docker/uis_x64/Dockerfile:1-27]()*

---

## 4. Volumes, Ports, and Runtime Execution

### Volumes
Containers declare three primary mount points in their Dockerfile specifications to ensure state persistence across container lifecycles:
1. `${DXC_USER_HOME}/workspace`: Stores project databases, analysis outputs, decompiled sources, and local `.dxc` configurations [docker/linux_x64/Dockerfile:64](), [docker/base/linux_x64/Dockerfile:97]().
2. `/uis`: Mount point for static web UI assets loaded by the web server [docker/linux_x64/Dockerfile:64]().
3. `/security`: Holds TLS certificates, keystores, and authentication material [docker/linux_x64/Dockerfile:64]().

### Exposed Ports
The container exposes the following ports for client connections and instrumentation proxying:
- `EXPOSE 8080`: HTTP REST API & Web GUI [docker/linux_x64/Dockerfile:142]()
- `EXPOSE 8001`: WebSocket server [docker/linux_x64/Dockerfile:142]()
- `EXPOSE 8443`: HTTPS secure endpoint [docker/linux_x64/Dockerfile:142]()

### Runtime Initialization (`start.sh`)
When deployed via orchestration scripts or custom Compose setups, container startup is managed by `docker/scripts/start.sh` [docker/scripts/start.sh:1-27](). It verifies database readiness using environment variables (`DXC_DB_HOST`, `DXC_DB_PORT`, `DXC_DB_CONN`, `DXC_DB_CREDS`), writes a `db_ready.lock` file once the database probe succeeds, and launches the core engine [docker/scripts/start.sh:4-27]():
```bash
node ./dist/dexcalibur.js --gui=$DXC_PRODUCTS
```
*Sources: [docker/scripts/start.sh:1-27]()*

---
Sources:
- [docker/linux_x64/Dockerfile]()
- [docker/linux_x64/Dockerfile.base]()
- [docker/uis_x64/Dockerfile]()
- [docker/base/linux_x64/Dockerfile]()
- [docker/scripts/start.sh]()

---

# Page: Test Infrastructure

# Test Infrastructure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/TestHelper.ts](src/TestHelper.ts)
- [src/actionnable/TraceRouteHelper.ts](src/actionnable/TraceRouteHelper.ts)
- [src/common/ActionDates.ts](src/common/ActionDates.ts)
- [src/tests/TestExecHelper.ts](src/tests/TestExecHelper.ts)
- [test/AdbWrapper.test.ts](test/AdbWrapper.test.ts)
- [test/AdbWrapperFactory.test.ts](test/AdbWrapperFactory.test.ts)
- [test/AuthenticationPolicy.test.ts](test/AuthenticationPolicy.test.ts)
- [test/AuthenticationService.test.ts](test/AuthenticationService.test.ts)
- [test/AuthenticationSettings.test.ts](test/AuthenticationSettings.test.ts)
- [test/ConnectorFactory.test.ts](test/ConnectorFactory.test.ts)
- [test/DeviceManager.test.ts](test/DeviceManager.test.ts)
- [test/DexcaliburProject.test.ts](test/DexcaliburProject.test.ts)
- [test/DexcaliburWorkspace.test.ts](test/DexcaliburWorkspace.test.ts)
- [test/GlobalSettings.test.ts](test/GlobalSettings.test.ts)
- [test/Hook.test.ts](test/Hook.test.ts)
- [test/HookManager.test.ts](test/HookManager.test.ts)
- [test/Inspector.test.ts](test/Inspector.test.ts)
- [test/InspectorFactory.test.ts](test/InspectorFactory.test.ts)
- [test/InspectorFrontController.test.ts](test/InspectorFrontController.test.ts)
- [test/InspectorManager.test.ts](test/InspectorManager.test.ts)
- [test/JavaScriptHelper.test.ts](test/JavaScriptHelper.test.ts)
- [test/K8sHelper.test.ts](test/K8sHelper.test.ts)
- [test/ModelMethod.test.ts](test/ModelMethod.test.ts)
- [test/ModelObjectType.test.ts](test/ModelObjectType.test.ts)
- [test/PasswordAuthenticator.test.ts](test/PasswordAuthenticator.test.ts)
- [test/Platform.test.ts](test/Platform.test.ts)
- [test/ProjectAccessControl.test.ts](test/ProjectAccessControl.test.ts)
- [test/ServerSettings.test.ts](test/ServerSettings.test.ts)
- [test/SessionService.test.ts](test/SessionService.test.ts)
- [test/SessionSettings.test.ts](test/SessionSettings.test.ts)
- [test/SmaliParser.test.ts](test/SmaliParser.test.ts)
- [test/TraceRouteHelper.test.ts](test/TraceRouteHelper.test.ts)
- [test/UserAccount.test.ts](test/UserAccount.test.ts)
- [test/UserService.test.ts](test/UserService.test.ts)
- [test/UserSession.test.ts](test/UserSession.test.ts)
- [test/Validator.test.ts](test/Validator.test.ts)
- [tsconfig.test2.json](tsconfig.test2.json)

</details>



The test infrastructure provides a robust suite of tools, fixtures, helper classes, and configuration files designed to execute unit and integration tests across Dexcalibur's core engine, static analysis parsers, dynamic instrumentation wrappers, authentication services, and web layer components. Tests rely primarily on **Mocha** as the test runner and **Chai** for assertions, executing under Node.js with NodeNext module resolution.

---

## 1. Test Directory Layout & Fixtures

The test suite is organized under the root `test/` directory, mirroring major architectural modules and providing pre-packaged test workspaces, configuration templates, and binary fixtures.

*   `test/config/config.json`: Contains global test configuration pointers, referenced during test boot sequences [src/TestHelper.ts:73-74]().
*   `test/ws/`: Provides a pre-initialized Dexcalibur workspace fixture containing mock directory trees (`.dxc/bin/platform-tools/adb`) used by device and wrapper tests [test/AdbWrapper.test.ts:14-15]().
*   `test/*.test.ts`: Individual test suites targeting specific classes such as `AdbWrapper` [test/AdbWrapper.test.ts:18-18](), `AuthenticationService` [test/AuthenticationService.test.ts:28-28](), `ServerSettings` [test/ServerSettings.test.ts:37-37](), and `SmaliParser` [test/SmaliParser.test.ts:8-8]().

```
test/
├── AdbWrapper.test.ts
├── AuthenticationService.test.ts
├── DexcaliburProject.test.ts
├── GlobalSettings.test.ts
├── InspectorManager.test.ts
├── PasswordAuthenticator.test.ts
├── ServerSettings.test.ts
├── SmaliParser.test.ts
├── TraceRouteHelper.test.ts
├── config/
│   └── config.json
└── ws/
    └── .dxc/
        └── bin/
            └── platform-tools/
                └── adb
```

Sources: `src/TestHelper.ts:73-74`, `test/AdbWrapper.test.ts:14-15`, `test/ServerSettings.test.ts:37-37`

---

## 2. Test Helpers & Execution Interceptors (`TestHelper` & `TestExecHelper`)

Unit tests often need to interact with engine states, mock external shell commands (like `adb`, `traceroute`, or `kubectl`), and provision temporary configurations without modifying production workspaces. Dexcalibur provides two primary utility classes: `TestHelperClass` (exposed as `TestHelper`) [src/TestHelper.ts:60-61]() and `TestExecHelperClass` (exposed via `TestExecHelper`) [src/tests/TestExecHelper.ts:5]().

### `TestHelperClass`
Defined in `src/TestHelper.ts`, `TestHelperClass` manages test configuration loading, Express application instances for HTTP testing, workspace path assignment, and synchronous/asynchronous command interception [src/TestHelper.ts:60-174]().

*   `newConfiguration()`: Instantiates a `Configuration` object, imports the test configuration file specified in `test/config/config.json`, and points the workspace path to `test/workspace/` [src/TestHelper.ts:110-116]().
*   `interceptExec(pInterceptor, pReturn)`: Registers a test predicate function and a canned return string to mock child process execution [src/TestHelper.ts:127-130]().
*   `execSync(pCmd)` / `execAsync(pCmd)`: Evaluates registered interceptors against the incoming command string; returns mock data if a match is found, otherwise falls back to native `child_process` execution [src/TestHelper.ts:153-174]().

### `TestExecHelperClass`
Similar to `TestHelper`, `TestExecHelperClass` (found in `src/tests/TestExecHelper.ts`) provides fine-grained interception categorized by `InterceptorType` (`EXEC`, `EXEC_ASYNC`) using regular expression matchers (`testRE`) [test/TraceRouteHelper.test.ts:3-28](), allowing helpers like `TraceRouteHelper` [test/TraceRouteHelper.test.ts:8-52]() and `K8sHelper` [test/K8sHelper.test.ts:8-30]() to execute deterministic unit tests in isolated environments.

```mermaid
graph TD
    subgraph "Natural Language Space: Test Framework"
        A["Test Suite"] --> B["TestHelper Class"]
        A --> C["TestExecHelper Class"]
    end

    subgraph "Code Entity Space: src/"
        B --> D["src/TestHelper.ts:TestHelperClass"]
        C --> E["src/tests/TestExecHelper.ts:TestExecHelperClass"]
        D --> F["src/Configuration.ts:Configuration"]
        D --> G["src/DexcaliburEngine.ts:DexcaliburEngine"]
        E --> H["src/actionnable/TraceRouteHelper.ts:TraceRouteHelper"]
    end

    style A fill:#fff,stroke:#000,stroke-width:1px
    style B fill:#fff,stroke:#000,stroke-width:1px
    style C fill:#fff,stroke:#000,stroke-width:1px
    style D fill:#fff,stroke:#000,stroke-width:1px
    style E fill:#fff,stroke:#000,stroke-width:1px
    style F fill:#fff,stroke:#000,stroke-width:1px
    style G fill:#fff,stroke:#000,stroke-width:1px
    style H fill:#fff,stroke:#000,stroke-width:1px
```

Sources: `src/TestHelper.ts:60-174`, `src/tests/TestExecHelper.ts:5-5`, `test/TraceRouteHelper.test.ts:3-52`, `test/K8sHelper.test.ts:8-30`

---

## 3. TypeScript Testing Configuration (`tsconfig.test2.json`)

Test compilation and typing are governed by `tsconfig.test2.json`. This configuration targets `ES2022`, enforces `NodeNext` module resolution, and explicitly includes type definitions for `node`, `mocha`, and `chai` [tsconfig.test2.json:1-23]().

```json
{
  "compilerOptions": {
    "lib": ["es2022"],
    "target": "ES2022",
    "module": "NodeNext",
    "moduleResolution": "nodenext",
    "types": ["node", "mocha", "chai"]
  },
  "include": ["src/**/*.ts", "dexcalibur.ts", "inspectors/**/*.ts"]
}
```

Sources: `tsconfig.test2.json:1-30`

---

## 4. Unit Test Patterns Across Subsystems

Test suites across Dexcalibur follow consistent structural patterns utilizing `describe` and `it` blocks from Mocha alongside `expect` assertions from Chai [test/ServerSettings.test.ts:37-75]().

### Settings Tests
Settings tests validate hierarchical defaults, partial overrides, and serialization across `GlobalSettings` and `ServerSettings` [test/GlobalSettings.test.ts:8-44](), [test/ServerSettings.test.ts:37-75](). Mocks of parent settings classes simulate inheritance when testing nested options [test/ServerSettings.test.ts:14-35]().

### Authentication & Security Tests
Authentication tests initialize `AuthenticationService` and `PasswordAuthenticator` against isolated in-memory user databases (`userdb.json`) [test/AuthenticationService.test.ts:32-50](), [test/PasswordAuthenticator.test.ts:33-51](). Test cases verify credential validation, missing or invalid usernames, policy enforcement, and persistence functions [test/AuthenticationService.test.ts:81-114](), [test/PasswordAuthenticator.test.ts:115-187]().

### Parsers & Wrappers Tests
Binary and text parsers utilize static test inputs or intercepted system calls. For example, `AdbWrapper.test.ts` sets up test flags (`process.env.DXC_TEST_MODE = "1"`) and intercepts shell outputs to validate device list parsing (`_parseDeviceList`) [test/AdbWrapper.test.ts:12-199](). Similarly, `SmaliParser.test.ts` validates Smali modifier bitmask calculations and Fully Qualified Class Name (FQCN) parsing [test/SmaliParser.test.ts:8-218]().

### Inspectors & Project Tests
Project and inspector tests instantiate `DexcaliburProject` and `InspectorManager` within mock engine contexts to verify lifecycle steps, hook set loading, and AST pattern matching [test/DexcaliburProject.test.ts:36-106](), [test/InspectorManager.test.ts:9-50]().

Sources: `test/GlobalSettings.test.ts:8-44`, `test/ServerSettings.test.ts:14-75`, `test/AuthenticationService.test.ts:32-114`, `test/PasswordAuthenticator.test.ts:33-187`, `test/AdbWrapper.test.ts:12-199`, `test/SmaliParser.test.ts:8-218`, `test/DexcaliburProject.test.ts:36-106`, `test/InspectorManager.test.ts:9-50`

---

## 5. Mocking and Process Interception Data Flow

During execution of helper classes or command wrappers, process execution requests flow through `TestHelper` or `TestExecHelper` to determine whether a mock interceptor matches the command string before falling back to native execution [src/TestHelper.ts:132-174]().

```mermaid
sequenceDiagram
    participant Test as "TestCase"
    participant Helper as "TestHelperClass"
    participant Interceptor as "InterceptorsStore"
    participant OS as "ChildProcess"

    Test->>Helper: "execSync(pCmd)"
    activate Helper
    Helper->>Interceptor: "filterInterceptor('exec', pCmd)"
    activate Interceptor
    Interceptor-->>Helper: "{success: true, ret: mockOutput}"
    deactivate Interceptor

    alt Match Found
        Helper-->>Test: "Return mockOutput"
    else No Match
        Helper->>OS: "_child_process_.execSync(pCmd)"
        activate OS
        OS-->>Helper: "Actual stdout/stderr"
        deactivate OS
        Helper-->>Test: "Return actual output"
    end
    deactivate Helper
```

```mermaid
graph TD
    subgraph "Natural Language Space: Command Execution Flow"
        A["Test Invocation"] --> B["TestHelper.execAsync"]
        B --> C["Filter Interceptors"]
        C --> D["Return Mock Result"]
        C --> E["Fallback to child_process.exec"]
    end

    subgraph "Code Entity Space: Implementation"
        B --> F["src/TestHelper.ts:execAsync"]
        C --> G["src/TestHelper.ts:filterInterceptor"]
        D --> H["src/TestHelper.ts:interceptExec"]
        E --> I["child_process:promisify(exec)"]
    end

    style A fill:#fff,stroke:#000,stroke-width:1px
    style B fill:#fff,stroke:#000,stroke-width:1px
    style C fill:#fff,stroke:#000,stroke-width:1px
    style D fill:#fff,stroke:#000,stroke-width:1px
    style E fill:#fff,stroke:#000,stroke-width:1px
    style F fill:#fff,stroke:#000,stroke-width:1px
    style G fill:#fff,stroke:#000,stroke-width:1px
    style H fill:#fff,stroke:#000,stroke-width:1px
    style I fill:#fff,stroke:#000,stroke-width:1px
```

Sources: `src/TestHelper.ts:127-174`

---

# Page: Glossary

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [dexcalibur-adm.mts](dexcalibur-adm.mts)
- [src/AdbWrapper.ts](src/AdbWrapper.ts)
- [src/AdbWrapperFactory.ts](src/AdbWrapperFactory.ts)
- [src/Bridge.ts](src/Bridge.ts)
- [src/Device.ts](src/Device.ts)
- [src/DeviceManager.ts](src/DeviceManager.ts)
- [src/DexcaliburEngine.ts](src/DexcaliburEngine.ts)
- [src/DexcaliburProject.ts](src/DexcaliburProject.ts)
- [src/DexcaliburServerChildProcess.ts](src/DexcaliburServerChildProcess.ts)
- [src/HookPrologue.ts](src/HookPrologue.ts)
- [src/HookRevision.ts](src/HookRevision.ts)
- [src/HookSession.ts](src/HookSession.ts)
- [src/HookSet.ts](src/HookSet.ts)
- [src/INode.ts](src/INode.ts)
- [src/Inspector.ts](src/Inspector.ts)
- [src/InspectorFactory.ts](src/InspectorFactory.ts)
- [src/InspectorFrontController.ts](src/InspectorFrontController.ts)
- [src/InspectorManager.ts](src/InspectorManager.ts)
- [src/NodeSchema.ts](src/NodeSchema.ts)
- [src/Settings.ts](src/Settings.ts)
- [src/WebServer.ts](src/WebServer.ts)
- [src/audit/AuditManager.ts](src/audit/AuditManager.ts)
- [src/audit/SignatureServerAPI.ts](src/audit/SignatureServerAPI.ts)
- [src/audit/common/Asset.ts](src/audit/common/Asset.ts)
- [src/audit/common/AssuranceModel.ts](src/audit/common/AssuranceModel.ts)
- [src/audit/common/AssuranceReport.ts](src/audit/common/AssuranceReport.ts)
- [src/audit/common/AssuranceScanner.ts](src/audit/common/AssuranceScanner.ts)
- [src/audit/common/Control.ts](src/audit/common/Control.ts)
- [src/audit/common/ControlAssessment.ts](src/audit/common/ControlAssessment.ts)
- [src/audit/common/GenericScanner.ts](src/audit/common/GenericScanner.ts)
- [src/audit/errors/AuditManagerException.ts](src/audit/errors/AuditManagerException.ts)
- [src/audit/scanner/PrivacyScanner.ts](src/audit/scanner/PrivacyScanner.ts)
- [src/core/db/DbmsConnSettings.ts](src/core/db/DbmsConnSettings.ts)
- [src/core/settings/SignatureServerSettings.ts](src/core/settings/SignatureServerSettings.ts)
- [src/database/EngineDatabase.ts](src/database/EngineDatabase.ts)
- [src/device/DeviceFactory.ts](src/device/DeviceFactory.ts)
- [src/errors/InspectorFactoryException.ts](src/errors/InspectorFactoryException.ts)
- [src/errors/InspectorManagerException.ts](src/errors/InspectorManagerException.ts)
- [src/hook/HookManager.ts](src/hook/HookManager.ts)
- [src/hook/HookMessageV2.ts](src/hook/HookMessageV2.ts)
- [src/hook/HookScriptBuilder.ts](src/hook/HookScriptBuilder.ts)
- [src/hook/HookWorkspace.ts](src/hook/HookWorkspace.ts)
- [src/hook/RuntimeEvent.ts](src/hook/RuntimeEvent.ts)
- [src/search/Merlin.ts](src/search/Merlin.ts)
- [src/search/MerlinAndroidRule.ts](src/search/MerlinAndroidRule.ts)
- [src/search/MerlinFlutterRule.ts](src/search/MerlinFlutterRule.ts)
- [src/search/MerlinIosRule.ts](src/search/MerlinIosRule.ts)
- [src/search/MerlinRule.ts](src/search/MerlinRule.ts)
- [src/search/MerlinSearchAPI.ts](src/search/MerlinSearchAPI.ts)
- [src/search/MerlinSearchRequest.ts](src/search/MerlinSearchRequest.ts)
- [src/search/MerlinTizenRule.ts](src/search/MerlinTizenRule.ts)
- [src/search/MerlinUnserializer.ts](src/search/MerlinUnserializer.ts)
- [src/search/SearchAPISelector.ts](src/search/SearchAPISelector.ts)
- [src/search/SearchRequestCondition.ts](src/search/SearchRequestCondition.ts)
- [src/settings/AbstractSettings.ts](src/settings/AbstractSettings.ts)
- [src/user/Person.ts](src/user/Person.ts)
- [src/user/auth/AuthenticationPolicy.ts](src/user/auth/AuthenticationPolicy.ts)
- [src/user/auth/AuthenticationSettings.ts](src/user/auth/AuthenticationSettings.ts)
- [src/webapi/audit.web.api.ts](src/webapi/audit.web.api.ts)
- [src/webapi/device.web.api.ts](src/webapi/device.web.api.ts)
- [src/webapi/hook.web.api.ts](src/webapi/hook.web.api.ts)
- [src/webapi/probe-server.web.api.ts](src/webapi/probe-server.web.api.ts)

</details>



## Purpose and Scope
This page provides precise technical definitions for Dexcalibur-specific architectural entities, domain models, instrumentation structures, and configuration files. Each term includes its implementation context, key classes or functions, and code citations across the repository.

---

## 1. Core Engine & Infrastructure

### Engine Node
* **Definition**: A distributed node instance operating within Dexcalibur's master/slave architecture, handling remote project tasks, scan scheduling, and synchronization.
* **Implementation**: Managed by `EngineNodeManager` (`src/core/EngineNodeManager.ts:69`) and initialized via `DexcaliburEngine` (`src/DexcaliburEngine.ts:69`). Nodes carry a unique `EngineNodeUUID` and can function in master, slave, or controller modes (`src/DexcaliburEngine.ts:126-134`).
* **Sources**: `[src/DexcaliburEngine.ts:69-134]()`

### Workspace (.dxc)
* **Definition**: The root storage directory structure on the host file system used by Dexcalibur to store project databases, binaries, configurations, and logs.
* **Implementation**: Represented by `DexcaliburWorkspace` (`src/DexcaliburWorkspace.ts:29`), which provisions directory trees for binaries, devices, and workspace metadata.
* **Sources**: `[src/DexcaliburWorkspace.ts:29-35]()`

### dxc.json
* **Definition**: The global configuration file containing server settings, database connection strings, SSL options, and workspace paths.
* **Implementation**: Parsed and managed within `Settings.ServerSettings` (`src/Settings.ts:129`) under the constant `GLOBAL_CFG_NAME` (`src/Settings.ts:95`).
* **Sources**: `[src/Settings.ts:95-130]()`

### Security Zone
* **Definition**: Logical boundaries used to partition access control rules, policy evaluation, and asset visibility across the platform.
* **Implementation**: Defined as `SecurityZone` (`src/security/SecurityZone.ts:32`) and integrated into global settings and authentication policies.
* **Sources**: `[src/Settings.ts:32-32](), [src/security/SecurityZone.ts:32-35]()`

### Workflow
* **Definition**: An asynchronous task and background job tracker used by the engine to manage long-running analysis workflows and status updates.
* **Implementation**: Represented by `Workflow` and `WorkflowUUID` (`src/Workflow.ts:44`), tracked through `DexcaliburEngine` (`src/DexcaliburEngine.ts:44`).
* **Sources**: `[src/DexcaliburEngine.ts:44-44], [src/Workflow.ts:44-48]()`

---

## 2. Static Analysis & Code Models

### Node / INode
* **Definition**: Graph entity representing code elements (classes, methods, fields, files) or metadata elements stored in the project database.
* **Implementation**: Defined by the interface `INode` (`@reversense/dexcalibur-orm`, referenced in `src/INode.ts:128` and `src/NodeSchema.ts:54`), mapping abstract graph nodes.
* **Sources**: `[src/INode.ts:128-128], [src/NodeSchema.ts:54-58]()`

### ORM Node
* **Definition**: Database mapping schema that bridges in-memory domain objects to persistence layers via object-relational mapping.
* **Implementation**: Configured using `NodeSchema` (`src/NodeSchema.ts:59`) and database adapters (`@reversense/dexcalibur-orm`).
* **Sources**: `[src/NodeSchema.ts:59-65]()`

### Tag
* **Definition**: Metadata labels attached to code entities, vulnerabilities, or audit findings for classification and filtering.
* **Implementation**: Managed by `TagManager` (`src/tags/TagManager.ts:71`) and persisted via ORM schemas (`src/NodeSchema.ts:54`).
* **Sources**: `[src/DexcaliburProject.ts:71-71], [src/NodeSchema.ts:54-56]()`

### DataScope
* **Definition**: Security and taint analysis context object used to limit or expand the scope of data flow propagation tracking.
* **Implementation**: Defined in `DataScope.ts` (`src/DataScope.ts:65`) and instantiated within analysis passes.
* **Sources**: `[src/DexcaliburProject.ts:65-65], [src/DataScope.ts:1-25]()`

### ProjectInput
* **Definition**: Abstraction representing files, APKs, binaries, or raw inputs ingested into a `DexcaliburProject` for analysis.
* **Implementation**: Defined by `ProjectInput`, `ProjectInputType`, and `ProjectInputPurpose` (`src/analyzer/ProjectInput.ts:79`).
* **Sources**: `[src/DexcaliburEngine.ts:79-79], [src/analyzer/ProjectInput.ts:1-30]()`

### DDVM (Dexcalibur DVM)
* **Definition**: Dexcalibur's internal Dalvik/Java pseudo-code execution and emulation model used for static simulation and bytecode simplification.
* **Implementation**: Implemented by `DexcaliburVM` (`src/DexcaliburVM.ts:47`) alongside `Simplifier` (`src/DexcaliburVM.ts:48`) and `SmaliDisassembler` (`src/DexcaliburVM.ts:49`).
* **Sources**: `[src/DexcaliburProject.ts:47-50]()`

### Merlin
* **Definition**: Advanced code search and rule matching engine utilizing DSL queries to scan class models, methods, and bytecode instructions.
* **Implementation**: Encapsulated by `MerlinSearchAPI` (`src/search/MerlinSearchAPI.ts:101`) and `Merlin` (`dexcalibur-adm.mts:28`) using `MerlinSearchRequest` (`src/DexcaliburProject.ts:121`).
* **Sources**: `[src/DexcaliburProject.ts:101-125], [dexcalibur-adm.mts:28-30]()`

---

## 3. Dynamic Instrumentation & Hooking

### Hook
* **Definition**: An instrumentation script structure compiled for deployment via Frida to intercept method calls, native functions, or system calls.
* **Implementation**: Represented by `AbstractHook` (`src/hook/AbstractHook.ts:43`), `JavaMethodHook` (`src/NodeSchema.ts:29`), and `NativeFunctionHook` (`src/NodeSchema.ts:30`).
* **Sources**: `[src/NodeSchema.ts:29-32], [src/hook/AbstractHook.ts:1-45]()`

### KeyPoint
* **Definition**: A designated injection or semantic anchor point within bytecode or native binary analysis where hooks can be attached.
* **Implementation**: Represented by `KeyPoint` (`src/hook/KeyPoint.ts:125`) and orchestrated by `KeyPointManager` (`src/DexcaliburProject.ts:66`).
* **Sources**: `[src/DexcaliburProject.ts:66-66], [src/hook/KeyPoint.ts:1-30]()`

### Frida Mode
* **Definition**: Enumeration defining how Frida attaches to or spawns the target application during a dynamic instrumentation session.
* **Implementation**: Defined by `FRIDA_MODE` (`src/hook/HookManager.ts:87`), supporting `SPAWN`, `ATTACH_GADGET`, `ATTACH_APP`, `ATTACH_PID`, and `INJECTED`.
* **Sources**: `[src/hook/HookManager.ts:87-93]()`

### Runtime Event
* **Definition**: Events emitted by the Frida instrumentation agent during runtime execution, capturing method arguments, return values, and logs.
* **Implementation**: Defined by `RuntimeEvent` and `RuntimeEventType` (`src/hook/RuntimeEvent.ts:40`), processed via `HookSession` (`src/hook/RuntimeEvent.ts:27`).
* **Sources**: `[src/webapi/hook.web.api.ts:27-40]()`

### Session
* **Definition**: Represents an active instrumentation session (`HookSession` linked to Frida) or an authenticated user web session (`UserSession`).
* **Implementation**: Managed by `HookManager` (`src/hook/HookManager.ts:160`) and `UserSession` (`src/WebServer.ts:46`).
* **Sources**: `[src/WebServer.ts:46-46], [src/hook/HookManager.ts:160-165]()`

---

## 4. Devices, Platforms & Integration

### Bridge
* **Definition**: An abstraction layer for communicating with connected mobile or hardware devices.
* **Implementation**: Defined by the `IBridge` interface (`src/Bridge.ts:25`), primarily implemented as `AdbWrapper` (`src/AdbWrapper.ts:101`) for ADB communication.
* **Sources**: `[src/DeviceManager.ts:25-25], [src/AdbWrapper.ts:101-110]()`

### EoP (Privileged Execution Strategy)
* **Definition**: Elevation of Privilege strategy used by bridges to execute commands with root permissions (e.g., via `su` or `adb root`).
* **Implementation**: Modelled by `PrivilegedExecutionStrategy` (`src/AdbWrapper.ts:115`) with configurable phases (`src/AdbWrapper.ts:202`).
* **Sources**: `[src/AdbWrapper.ts:115-120], [src/AdbWrapper.ts:202-212]()`

### Enrollment
* **Definition**: The process of registering, profiling, and initializing a physical or virtual device within Dexcalibur's device registry.
* **Implementation**: Managed by `DeviceManager` (`src/DeviceManager.ts:71`) using `DeviceEnrollmentOptions`.
* **Sources**: `[src/DeviceManager.ts:71-78]()`

### Probe Server
* **Definition**: A lightweight server component or agent endpoint deployed on target devices or integration environments for advanced metrics and interaction.
* **Implementation**: Exposed via `PROBE_SERVER_WEB_API` (`src/WebServer.ts:52`) and routed through `src/webapi/probe-server.web.api.ts`.
* **Sources**: `[src/WebServer.ts:52-52], [src/webapi/probe-server.web.api.ts:1-20]()`

---

## 5. Audit, Assurance & Inspectors

### Inspector
* **Definition**: A modular plugin component that bundles analysis logic, hook sets, and dedicated web user interface controllers.
* **Implementation**: Defined by `Inspector` (`src/Inspector.ts:45`) and managed by `InspectorManager` (`src/DexcaliburEngine.ts:37`).
* **Sources**: `[src/DexcaliburEngine.ts:37-37], [src/DexcaliburProject.ts:45-46]()`

### Assurance Model
* **Definition**: A formalized model defining security controls, asset requirements, and compliance evaluation rules for assurance audits.
* **Implementation**: Represented by `AssuranceModel` (`src/audit/common/AssuranceModel.ts:28`) and evaluated via `AuditManager` (`src/DexcaliburEngine.ts:64`).
* **Sources**: `[src/DexcaliburEngine.ts:64-64], [src/webapi/audit.web.api.ts:28-28]()`

### Control
* **Definition**: An individual security check, compliance rule, or tracker evaluated against application code and configuration artifacts.
* **Implementation**: Represented by `Control` (`src/audit/common/Control.ts:29`) and managed via assurance APIs (`src/webapi/audit.web.api.ts:29`).
* **Sources**: `[src/webapi/audit.web.api.ts:29-29], [src/audit/common/Control.ts:1-30]()`

### Report / KPI
* **Definition**: Structured audit output containing compliance assessments, vulnerability metrics, and Key Performance Indicators.
* **Implementation**: Implemented by `AssuranceReport` (`src/audit/common/AssuranceReport.ts:27`) and `Indicator` (`src/NodeSchema.ts:77`).
* **Sources**: `[src/webapi/audit.web.api.ts:27-27], [src/NodeSchema.ts:77-78]()`

---

## 6. Web Layer, Organization & Multi-tenancy

### Windowing
* **Definition**: Pagination, sorting, and filtering helper mechanism applied to REST API query results.
* **Implementation**: Implemented by `WebApiWindowing` (`src/webapi/internals/WebApiWindowing.js`, referenced in `src/WebServer.ts:68`).
* **Sources**: `[src/WebServer.ts:68-68]`

### ApplicationUnit
* **Definition**: Organizational grouping representing a specific mobile or desktop application package managed within a tenant unit.
* **Implementation**: Defined as `ApplicationUnit` (`src/organization/ApplicationUnit.ts:112`) and linked to organization structures.
* **Sources**: `[src/DexcaliburProject.ts:112-112], [src/organization/ApplicationUnit.ts:1-20]()`

### OrganizationUnit
* **Definition**: Tenant organization node supporting multi-tenancy models, user access controls, and resource partitioning.
* **Implementation**: Defined as `OrganizationUnit` (`src/organization/OrganizationUnit.ts:45`) managed by `OrganizationManager` (`src/DexcaliburEngine.ts:81`).
* **Sources**: `[src/DexcaliburEngine.ts:81-81], [src/DeviceManager.ts:45-45]()`

---

## 7. Architecture Mapping Diagrams

### Diagram 1: Runtime & Instrumentation Execution Space
```mermaid
graph TD
    Engine["DexcaliburEngine\nsrc/DexcaliburEngine.ts"] --> Proj["DexcaliburProject\nsrc/DexcaliburProject.ts"]
    Proj --> HM["HookManager\nsrc/hook/HookManager.ts"]
    HM --> Sess["HookSession\nsrc/HookSession.ts"]
    HM --> FH["FridaHelper\nsrc/FridaHelper.ts"]
    FH --> Dev["Device\nsrc/Device.ts"]
    Dev --> Bridge["AdbWrapper\nsrc/AdbWrapper.ts"]
```
*Sources: `[src/DexcaliburEngine.ts:34-41](), [src/DexcaliburProject.ts:41-44](), [src/hook/HookManager.ts:24-37](), [src/Device.ts:1-20](), [src/AdbWrapper.ts:101-110]()`*

### Diagram 2: Persistence & Data Model Space
```mermaid
graph TD
    DBEngine["EngineDatabase\nsrc/database/EngineDatabase.ts"] --> Schema["NodeSchema\nsrc/NodeSchema.ts"]
    ProjDB["ProjectDatabase\nsrc/database/ProjectDatabase.ts"] --> Schema
    Schema --> INode["INode / Node\nsrc/INode.ts"]
    Schema --> Orm["@reversense/dexcalibur-orm"]
```
*Sources: `[src/NodeSchema.ts:54-60](), [src/database/EngineDatabase.ts:1-30](), [src/database/ProjectDatabase.ts:1-35]()`*