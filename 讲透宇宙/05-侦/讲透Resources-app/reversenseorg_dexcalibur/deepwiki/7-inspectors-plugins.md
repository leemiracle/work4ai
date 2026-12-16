<!-- source: DeepWiki mcp.deepwiki.com · repo reversenseorg/dexcalibur · page 7 Inspectors (Plugins) · fetched 2026-11-16 -->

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

