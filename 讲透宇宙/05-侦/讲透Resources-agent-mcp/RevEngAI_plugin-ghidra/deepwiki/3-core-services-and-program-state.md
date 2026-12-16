<!-- source: DeepWiki mcp.deepwiki.com · repo RevEngAI/plugin-ghidra · page 3 Core Services and Program State · fetched 2026-11-16 -->

# Core Services and Program State

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/main/java/ai/reveng/toolkit/ghidra/core/services/api/GhidraRevengService.java](src/main/java/ai/reveng/toolkit/ghidra/core/services/api/GhidraRevengService.java)

</details>



The Core Services and Program State module serves as the primary bridge between Ghidra's internal program representations and the RevEng.AI portal backend analyses. At the center of this layer is `GhidraRevengService`, which translates Ghidra objects (such as `Program`, `Function`, and address spaces) into domain entities understood by the RevEng.AI API, manages local property maps, and coordinates synchronization state between the static analysis workspace and remote portal analyses `[src/main/java/ai/reveng/toolkit/ghidra/core/services/api/GhidraRevengService.java:61-74]()`.

```mermaid
graph TD
    UI["Plugin User Interface"] -->|Invokes Methods| Service["GhidraRevengService"]
    Service -->|Translates to REST| ApiClient["TypedApiImplementation"]
    ApiClient -->|HTTP Requests| Backend["RevEng.AI Portal"]
    Service -->|Persists State| ProgramOptions["Program Options & Property Maps"]

    sub-title["Core Architecture Bridge"]
```
Sources: `[src/main/java/ai/reveng/toolkit/ghidra/core/services/api/GhidraRevengService.java:74-128]()`

---

## 3.1 GhidraRevengService

`GhidraRevengService` is the core orchestrator class that wraps the REST API client and provides high-level operations for registered Ghidra programs (`AnalysedProgram`, `ProgramWithID`, and `FunctionWithID`). It manages internal property maps such as `RevEngAI_FunctionID_Map` to maintain persistent associations between Ghidra functions and remote function IDs, handles signature and data type fetching, and monitors analysis statuses `[src/main/java/ai/reveng/toolkit/ghidra/core/services/api/GhidraRevengService.java:74-128]`.

For complete details on program wrappers, status caching, and signature/data type handling, see [GhidraRevengService](#3.1).

Sources: `[src/main/java/ai/reveng/toolkit/ghidra/core/services/api/GhidraRevengService.java:74-149]()`

---

## 3.2 Synchronisation Services

Synchronization services maintain consistency between local edits made inside the Ghidra disassembler/decompiler and remote analyses hosted on the RevEng.AI portal. Services like `AutoUnstripSyncService` and `LocalEditSyncService` handle polling, name reconciliation, canonicalisation, and prevent infinite update loops using suppression guards such as `pushbackSuppressed` `[src/main/java/ai/reveng/toolkit/ghidra/core/services/api/GhidraRevengService.java:81-88]`.

```mermaid
graph TD
    LocalEdits["Ghidra Local Edits"] -->|Captured By| LocalEditSync["LocalEditSyncService"]
    LocalEditSync -->|Pushes Updates| RevengService["GhidraRevengService"]
    PortalUpdates["Remote Portal Analysis"] -->|Polled By| AutoUnstripSync["AutoUnstripSyncService"]
    AutoUnstripSync -->|Pulls Updates| RevengService
    RevengService -->|Guarded By| Guard["pushbackSuppressed AtomicBoolean"]

    sub-title["Synchronization and State Flow"]
```
Sources: `[src/main/java/ai/reveng/toolkit/ghidra/core/services/api/GhidraRevengService.java:74-88]()`

For details on polling architectures, conflict resolution, and `SyncSummary` semantics, see [Synchronisation Services](#3.2).

Sources: `[src/main/java/ai/reveng/toolkit/ghidra/core/services/api/GhidraRevengService.java:74-88]()`

---

## 3.3 Logging and Utilities

The core layer also provides diagnostic support and utility functions through services like `ReaiLoggingService`, console log consumers, and various helper classes. These utilities standardize logging behavior across plugin components and dispatch plugin-level events to update the UI.

For details on logging configurations, helper utilities, and event management, see [Logging and Utilities](#3.3).

Sources: `[src/main/java/ai/reveng/toolkit/ghidra/core/services/api/GhidraRevengService.java:1-40]()`

---

