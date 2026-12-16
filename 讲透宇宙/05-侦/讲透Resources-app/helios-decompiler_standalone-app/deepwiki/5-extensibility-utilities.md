<!-- source: DeepWiki mcp.deepwiki.com · repo helios-decompiler/standalone-app · page 5 Extensibility & Utilities · fetched 2026-11-16 -->

# Extensibility & Utilities

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/main/java/com/heliosdecompiler/helios/LocalSocket.java](src/main/java/com/heliosdecompiler/helios/LocalSocket.java)
- [src/main/java/com/heliosdecompiler/helios/Settings.java](src/main/java/com/heliosdecompiler/helios/Settings.java)
- [src/main/java/com/heliosdecompiler/helios/api/events/Events.java](src/main/java/com/heliosdecompiler/helios/api/events/Events.java)
- [src/main/java/com/heliosdecompiler/helios/api/events/Listener.java](src/main/java/com/heliosdecompiler/helios/api/events/Listener.java)
- [src/main/java/com/heliosdecompiler/helios/utils/Utils.java](src/main/java/com/heliosdecompiler/helios/utils/Utils.java)

</details>



This section provides a high-level overview of Helios's extensibility framework, event-driven architecture, and shared utility systems. Helios supports runtime addon loading, inter-process communication, asynchronous event dispatching, and various platform-specific or functional helper utilities.

For comprehensive technical details, implementation specifics, and deep dives into child topics, refer to the following child pages:
- Addon API & Event Bus: [Addon API & Event Bus](#5.1)
- Shared Utilities: [Shared Utilities](#5.2)
- Bundled Resources & Licensing: [Bundled Resources & Licensing](#5.3)

---

## 5.1. Addon API & Event Bus

The extensibility layer of Helios centers around the event bus system managed by `Events` and `Listener`, inter-process communication via `LocalSocket`, and dynamic addon initialization. The event bus operates on an asynchronous `ExecutorService` loop (`EVENT_LOOP`) that dispatches registered event and request types to registered `Listener` implementations, handling errors through `ExceptionHandler` [src/main/java/com/heliosdecompiler/helios/api/events/Events.java:26-71]().

Standard listener hooks include pre-compilation actions, filetype association modifications (`FiletypeAssociationCreateEvent`, `FiletypeAssociationEditEvent`, `FiletypeAssociationDeleteEvent`), tree update requests, recent file handling, and view refreshes [src/main/java/com/heliosdecompiler/helios/api/events/Listener.java:21-61](). Single-instance enforcement and inter-process communication are handled by `LocalSocket`, which binds to a local TCP port to coordinate application requests [src/main/java/com/heliosdecompiler/helios/LocalSocket.java:26-41]().

For details, see [Addon API & Event Bus](#5.1).

### Event Dispatch Architecture

```mermaid
graph TD
    A["Caller"] --> B["Events.callEvent(T consume)"]
    B --> C["EVENT_LOOP (ExecutorService)"]
    C --> D["METHOD_MAP lookup"]
    D --> E["Listener implementations"]
    E -->|Error| F["ExceptionHandler.handle(e)"]

    sub:Events["src/main/java/com/heliosdecompiler/helios/api/events/Events.java"]
    sub:Listener["src/main/java/com/heliosdecompiler/helios/api/events/Listener.java"]
```

Sources: [src/main/java/com/heliosdecompiler/helios/api/events/Events.java:26-71](), [src/main/java/com/heliosdecompiler/helios/api/events/Listener.java:21-61](), [src/main/java/com/heliosdecompiler/helios/LocalSocket.java:26-41]()

---

## 5.2. Shared Utilities

Helios provides a collection of shared helpers and functional primitives to support operations across controllers and views. General utility functions such as collection searching (`Utils.find`) are centralized in the `Utils` class [src/main/java/com/heliosdecompiler/helios/utils/Utils.java:27-37](). Additionally, settings identifiers and keys are maintained in `Settings` to unify configuration lookups for execution paths and recent file histories [src/main/java/com/heliosdecompiler/helios/Settings.java:19-25]().

Operating system detection (`OSUtils`), functional monads (`Either`/`Result`), and resource loading abstractions supplement these utilities, providing robust fallback behaviors and streamlined resource management across different host environments.

For details, see [Shared Utilities](#5.2).

### Utility Components

```mermaid
graph TD
    A["Utils"] -->|"Collection searching"| B["Utils.find()"]
    C["Settings"] -->|"Defines keys"| D["Settings.PYTHON2_KEY / Settings.PATH_KEY"]
    
    sub:Utils["src/main/java/com/heliosdecompiler/helios/utils/Utils.java"]
    sub:Settings["src/main/java/com/heliosdecompiler/helios/Settings.java"]
```

Sources: [src/main/java/com/heliosdecompiler/helios/utils/Utils.java:27-37](), [src/main/java/com/heliosdecompiler/helios/Settings.java:19-25]()

---

## 5.3. Bundled Resources & Licensing

To ensure out-of-the-box functionality across platforms, Helios bundles essential tool configurations, resource properties, and licensing artifacts within its deployment archives. This includes compiler and disassembler resource property definitions, third-party library licenses stored under the `LICENSES` directory, formal `NOTICE` and `LICENSE` files, as well as application icons and CSS stylesheets.

These resources are embedded within the shade fat-jar and platform-specific packaging wrappers to ensure uniform execution environments regardless of the host machine's pre-installed developer toolchains.

For details, see [Bundled Resources & Licensing](#5.3).

Sources: [pom.xml]()

---

