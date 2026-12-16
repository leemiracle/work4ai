<!-- source: DeepWiki mcp.deepwiki.com · repo helios-decompiler/standalone-app · page 4 GUI Layer (JavaFX) · fetched 2026-11-16 -->

# GUI Layer (JavaFX)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/main/java/com/heliosdecompiler/helios/controller/files/OpenedFileController.java](src/main/java/com/heliosdecompiler/helios/controller/files/OpenedFileController.java)
- [src/main/java/com/heliosdecompiler/helios/gui/JavaFXApplication.java](src/main/java/com/heliosdecompiler/helios/gui/JavaFXApplication.java)
- [src/main/resources/views/menuBar.fxml](src/main/resources/views/menuBar.fxml)

</details>



The GUI layer of Helios is built on JavaFX and managed via Google Guice dependency injection through the `cathive-fx-guice` extension [src/main/java/com/heliosdecompiler/helios/gui/JavaFXApplication.java:19-21](). The user interface is defined using FXML templates and structured around modular components, nested controllers, and a tabbed editor workspace.

Sources: `src/main/java/com/heliosdecompiler/helios/gui/JavaFXApplication.java:19-21`

---

## Architecture Overview

The graphical user interface initializes via `JavaFXApplication`, which extends `GuiceApplication` [src/main/java/com/heliosdecompiler/helios/gui/JavaFXApplication.java:45](). During startup, it loads the root layout (`/views/main.fxml`) using Guice's `GuiceFXMLLoader` [src/main/java/com/heliosdecompiler/helios/gui/JavaFXApplication.java:53-77]() and configures custom factories and stages [src/main/java/com/heliosdecompiler/helios/gui/JavaFXApplication.java:91-105]().

```mermaid
graph TD
    A["JavaFXApplication"] -->|"loads via GuiceFXMLLoader"| B["main.fxml"]
    B -->|"instantiates"| C["MainViewController"]
    C -->|"includes"| D["MenuBarController"]
    C -->|"includes"| E["FileTreeController"]
    C -->|"includes"| F["AllFilesViewerController"]
    C -->|"includes"| G["StatusBarController"]
    
    classDef default stroke:#333,fill:#fff;
```
*Figure 1: High-Level GUI Component Hierarchy.*

Sources: `src/main/java/com/heliosdecompiler/helios/gui/JavaFXApplication.java:45-111`, `src/main/resources/views/menuBar.fxml:1-28`

---

## Sub-Topics and Child Pages

The GUI layer is divided into specialized modules detailed in the following child pages:

### 4.1 Main View & Nested Controllers
Covers the core application window framework, including `JavaFXApplication`, `MainViewController`, the Guice FXML loader integration, menu bar shortcuts and dialog triggers via `MenuBarController`, status updates via `StatusBarController`, path editing, and transformer configuration screens. For details, see [Main View & Nested Controllers](#4.1).

Sources: `src/main/java/com/heliosdecompiler/helios/gui/JavaFXApplication.java:45-111`, `src/main/resources/views/menuBar.fxml:1-28`

### 4.2 File Tree Navigation
Explores `FileTreeController`, tree diffing algorithms, asynchronous updates via `Platform.runLater`, incremental search mechanisms, drag-and-drop operations, JAR export capabilities, and custom tree cells with icons representing various file types. For details, see [File Tree Navigation](#4.2).

Sources: `src/main/java/com/heliosdecompiler/helios/controller/files/OpenedFileController.java:34-74`

### 4.3 Editor Views
Examines the `EditorView` interface contract, syntax-highlighted decompiler and disassembler views with zoom support (`DecompilerView`, `DisassemblerView`), text and hex editors, view factories, and tab management within `AllFilesViewerController`. For details, see [Editor Views](#4.3).

Sources: `src/main/java/com/heliosdecompiler/helios/gui/JavaFXApplication.java:30-32`

### 4.4 Dialogs, Messaging & Error Reporting
Details the `MessageHandler` abstraction and its concrete implementation `JavaFXMessageHandler`, file choosers with filters, exception popup views, long message dialogs, and global error handling handlers. For details, see [Dialogs, Messaging & Error Reporting](#4.4).

Sources: `src/main/java/com/heliosdecompiler/helios/gui/JavaFXApplication.java:80`

---

