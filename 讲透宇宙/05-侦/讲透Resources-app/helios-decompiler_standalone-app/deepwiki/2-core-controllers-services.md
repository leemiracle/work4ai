<!-- source: DeepWiki mcp.deepwiki.com · repo helios-decompiler/standalone-app · page 2 Core Controllers & Services · fetched 2026-11-16 -->

# Core Controllers & Services

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/main/java/com/heliosdecompiler/helios/Message.java](src/main/java/com/heliosdecompiler/helios/Message.java)
- [src/main/java/com/heliosdecompiler/helios/controller/LanguageController.java](src/main/java/com/heliosdecompiler/helios/controller/LanguageController.java)
- [src/main/java/com/heliosdecompiler/helios/controller/PathController.java](src/main/java/com/heliosdecompiler/helios/controller/PathController.java)
- [src/main/java/com/heliosdecompiler/helios/controller/ProcessController.java](src/main/java/com/heliosdecompiler/helios/controller/ProcessController.java)
- [src/main/java/com/heliosdecompiler/helios/controller/RecentFileController.java](src/main/java/com/heliosdecompiler/helios/controller/RecentFileController.java)
- [src/main/java/com/heliosdecompiler/helios/controller/UpdateController.java](src/main/java/com/heliosdecompiler/helios/controller/UpdateController.java)
- [src/main/java/com/heliosdecompiler/helios/controller/ui/impl/WindowsUIController.java](src/main/java/com/heliosdecompiler/helios/controller/ui/impl/WindowsUIController.java)

</details>



The **Core Controllers & Services** layer constitutes the non-UI business logic of Helios. Managed and injected entirely via Google Guice as `@Singleton` components, these controllers handle file loading, background execution, configuration state, localization, updates, and operating system integration. They act as the intermediary between raw input sources (disk files, network endpoints, CLI arguments) and the JavaFX user interface views.

This is a parent page providing a high-level architectural overview of the core services. For deep technical implementation details, consult the respective child pages linked below.

---

```mermaid
graph TD
    sub:Guice["Guice Dependency Injection"] --> OC["OpenedFileController"]
    sub:Guice --> RC["RecentFileController"]
    sub:Guice --> PC["PathController"]
    sub:Guice --> BC["ProcessController"]
    sub:Guice --> UC["UpdateController"]
    sub:Guice --> LC["LanguageController"]
    sub:Guice --> WUI["WindowsUIController"]

    OC -->|Manages| OF["OpenedFile"]
    RC -->|Stores Paths| CFG["Configuration"]
    PC -->|Loads Path Files| OF
    BC -->|Tracks| PR["Process"]
    UC -->|Checks CI Build| NET["CI Server"]

    classDef default fill:none,stroke:#000,stroke-width:1px;
    class OC,RC,PC,BC,UC,LC,WUI,OF,CFG,PR,NET default;
```
*Figure 1: Core Controllers and Services dependency and management topology.*

Sources: 
- `src/main/java/com/heliosdecompiler/helios/controller/ProcessController.java:34-81`
- `src/main/java/com/heliosdecompiler/helios/controller/RecentFileController.java:34-68`
- `src/main/java/com/heliosdecompiler/helios/controller/PathController.java:36-91`
- `src/main/java/com/heliosdecompiler/helios/controller/UpdateController.java:41-149`

---

## 2.1 Opened Files & Workspace Model

The workspace model revolves around parsing, caching, and tree-representing loaded archives, class files, and raw resources. The `OpenedFileController` oversees the lifecycle of open workspace structures, mapping them into hierarchical `TreeNode` data models for file tree rendering. Additionally, the `RecentFileController` persists history data to the underlying configuration storage [src/main/java/com/heliosdecompiler/helios/controller/RecentFileController.java:41-60] to populate quick-access menus.

For details, see [Opened Files & Workspace Model](#2.1).

Sources:
- `src/main/java/com/heliosdecompiler/helios/controller/RecentFileController.java:34-68`

---

## 2.2 Background Tasks & Processes

To keep the JavaFX UI thread responsive during long-running bytecode parsing, decompilation, or external process launching, Helios uses an asynchronous task wrapper (`BackgroundTask` and `BackgroundTaskHelper`). The `ProcessController` tracks and manages native external processes (such as `java`, `javac`, or external tooling scripts), supporting safe termination and asynchronous wait loops [src/main/java/com/heliosdecompiler/helios/controller/ProcessController.java:42-68].

For details, see [Background Tasks & Processes](#2.2).

```mermaid
sequenceDiagram
    participant UI as "UserInterface"
    participant PC as "ProcessController"
    participant BTH as "BackgroundTaskHelper"
    participant OS as "OperatingSystem"

    UI->>PC: launchProcess(ProcessBuilder)
    PC->>OS: ProcessBuilder.start()
    OS-->>PC: Process
    PC->>BTH: submit(BackgroundTask)
    Note over PC,BTH: Asynchronously waits for process completion
    PC-->>UI: return Process
    opt User Aborts
        UI->>PC: clear() / destroyForcibly()
        PC->>OS: process.destroyForcibly()
    end
```
*Figure 2: Process execution and background task lifecycle managed by `ProcessController`.*

Sources:
- `src/main/java/com/heliosdecompiler/helios/controller/ProcessController.java:34-81`

---

## 2.3 Configuration, Settings & Localization

State management and user preferences are maintained via Apache Commons Configuration backed by XML configuration storage. The `PathController` manages classpaths and workspace directories loaded from configuration keys [src/main/java/com/heliosdecompiler/helios/controller/PathController.java:51-72]. Meanwhile, `LanguageController` and the `Message` enum handle internationalization, pulling string resources from properties bundles [src/main/java/com/heliosdecompiler/helios/controller/LanguageController.java:27-42, src/main/java/com/heliosdecompiler/helios/Message.java:21-133].

For details, see [Configuration, Settings & Localization](#2.3).

Sources:
- `src/main/java/com/heliosdecompiler/helios/controller/PathController.java:36-91`
- `src/main/java/com/heliosdecompiler/helios/controller/LanguageController.java:27-42`
- `src/main/java/com/heliosdecompiler/helios/Message.java:21-133`

---

## 2.4 Updates & OS Integration

Helios features self-update capabilities via the `UpdateController`, which queries continuous integration (CI) endpoints for version semver comparisons and binary downloads [src/main/java/com/heliosdecompiler/helios/controller/UpdateController.java:41-149]. Operating system integrations, such as Windows file explorer registry context menu bindings, are managed through platform-specific controllers like `WindowsUIController` implementing the `UserInterfaceController` contract [src/main/java/com/heliosdecompiler/helios/controller/ui/impl/WindowsUIController.java:33-44].

For details, see [Updates & OS Integration](#2.4).

Sources:
- `src/main/java/com/heliosdecompiler/helios/controller/UpdateController.java:41-149`
- `src/main/java/com/heliosdecompiler/helios/controller/ui/impl/WindowsUIController.java:33-44`

---

