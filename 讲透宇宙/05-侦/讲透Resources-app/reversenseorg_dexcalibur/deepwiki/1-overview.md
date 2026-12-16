<!-- source: DeepWiki mcp.deepwiki.com · repo reversenseorg/dexcalibur · page 1 Overview · fetched 2026-11-16 -->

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

