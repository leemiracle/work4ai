<!-- source: DeepWiki mcp.deepwiki.com · repo reversenseorg/dexcalibur · page 12 Glossary · fetched 2026-11-16 -->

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