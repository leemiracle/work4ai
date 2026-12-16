<!-- source: DeepWiki mcp.deepwiki.com · repo helios-decompiler/standalone-app · page 1 Overview · fetched 2026-11-16 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [README.md](README.md)
- [pom.xml](pom.xml)
- [src/main/java/com/heliosdecompiler/helios/Helios.java](src/main/java/com/heliosdecompiler/helios/Helios.java)

</details>



Helios standalone-app is an all-in-one Java reverse engineering graphical user interface designed to integrate multiple modern decompilers, disassemblers, assemblers, and bytecode manipulation tools into a cohesive workspace [README.md:1-5](). The application provides a modular environment where users can inspect Java class files, APKs, dex files, and raw binaries through various pluggable views and editors [README.md:8-16]().

At its architectural core, Helios leverages Google Guice for dependency injection, JavaFX for its user interface rendering, and an extensible transformer subsystem to process bytecode formats.

```mermaid
graph TD
    HeliosMain["Helios.main(String[] args)"] --> EventBus["AsyncEventBus (Helios.java)"]
    HeliosMain --> GuiceWiring["Guice.createInjector(AbstractModule)"]
    GuiceWiring --> UIController["UserInterfaceController (UserInterfaceController.java)"]
    GuiceWiring --> Config["XMLConfiguration (Helios.java)"]
    UIController --> JavaFXGraphics["JavaFXGraphicsProvider (JavaFXGraphicsProvider.java)"]
    JavaFXGraphics --> TransformerAPI["Transformer Subsystem (DecompilerController)"]

    subgraph "Code Entity Space"
        HeliosMain
        EventBus
        GuiceWiring
        UIController
        Config
        JavaFXGraphics
        TransformerAPI
    end
```
*Sources: [src/main/java/com/heliosdecompiler/helios/Helios.java:54-110](), [README.md:1-15]*

---

## High-Level Architecture

The system architecture is structured around several decoupled layers:
1. **Bootstrap & Lifecycle (`Helios.java`)**: Manages startup initialization, character set overrides, data directory checks, configuration loading via Apache Commons Configuration, and dependency injection wiring [src/main/java/com/heliosdecompiler/helios/Helios.java:54-110]().
2. **Controller & Services Layer**: Non-UI and UI controllers bound via Guice handle workspace state, opened files, background asynchronous tasks, configurations, localization, and OS-specific integrations.
3. **Transformer Subsystem**: Provides a standard abstraction over various third-party and native reverse-engineering tools (such as CFR, Fernflower, Procyon, Krakatau, and Enjarify), converting bytecode between raw data models, AST representations, and textual formats.
4. **GUI Layer (JavaFX)**: Implements rich views, syntax-highlighted code editors using RSyntaxTextArea or custom JavaFX nodes, file tree navigation, and modal dialogs driven by `GuiceFXMLLoader`.
5. **Extensibility & Utilities**: Offers an addon loading mechanism, Guava-based event bus (`AsyncEventBus`), and cross-platform helper utilities (`OSUtils`).

---

## Child Pages & Detailed Documentation

For comprehensive details on specific subsystems, refer to the child pages:

* **1.1. Getting Started & User Guide** — Covers downloading and executing the application, essential keyboard shortcuts (`Ctrl-O`, `Ctrl-T`, `F5`), the `.helios` configuration and data directory structure, the `addons` folder, and temporary workspace handling [README.md:6-28]().
* **1.2. Application Bootstrap** — Details the `Helios.main` lifecycle sequence, splash screen execution, UTF-8 charset forcing via reflection, directory validation, Guice module wiring, configuration loading, command-line argument processing (`-o`/`--open`), and global error handling [src/main/java/com/heliosdecompiler/helios/Helios.java:54-154]().
* **1.3. Build & Packaging** — Details the Maven configuration (`pom.xml`), shading rules and dependency filtering, Launch4j Windows executable generation (`helios-standalone.exe`), macOS application bundle and DMG creation via `appbundle-maven-plugin`, and version token replacement [pom.xml:1-151]().

```mermaid
graph TD
    Parent["Overview (Page 1)"] --> Child1["Getting Started & User Guide (Page 1.1)"]
    Parent --> Child2["Application Bootstrap (Page 1.2)"]
    Parent --> Child3["Build & Packaging (Page 1.3)"]

    subgraph "Child Documentation Hierarchy"
        Child1
        Child2
        Child3
    end
```
*Sources: [pom.xml:1-151](), [src/main/java/com/heliosdecompiler/helios/Helios.java:54-154](), [README.md:1-28]*

---

