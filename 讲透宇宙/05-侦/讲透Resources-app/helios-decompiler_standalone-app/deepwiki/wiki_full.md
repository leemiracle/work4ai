# Page: Overview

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

# Page: Getting Started & User Guide

# Getting Started & User Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [README.md](README.md)
- [src/main/java/com/heliosdecompiler/helios/Constants.java](src/main/java/com/heliosdecompiler/helios/Constants.java)
- [src/main/resources/enjarify-82d72ee92730e858b6ec3615d6dc74c9331e56e8.zip](src/main/resources/enjarify-82d72ee92730e858b6ec3615d6dc74c9331e56e8.zip)

</details>



## Purpose & Scope

This leaf page provides technical instructions and operational guides for setting up, running, and navigating the Helios standalone application. It covers execution entry points, default keybindings, workspace models, file locations, and the structural layout of the local configuration and runtime directories managed by `com.heliosdecompiler.helios.Constants` [src/main/java/com/heliosdecompiler/helios/Constants.java:22-39]().

Sources: [src/main/java/com/heliosdecompiler/helios/Constants.java:22-39]()

---

## Downloading & Running the Application

Helios is distributed as an all-in-one Java reverse engineering suite [README.md:4](). Users can download the latest builds directly from the continuous integration server [README.md:6](). 

Because Helios bundles native toolchains and requires specific charset and memory configurations, it is typically launched as an executable fat JAR or platform-specific wrapper (such as Windows `.exe` or macOS `.app` bundles). Upon execution, Helios initializes its core runtime context, sets up configuration trees, and boots the JavaFX user interface.

Sources: [README.md:4-6]()

---

## Keyboard Shortcuts & Navigation

Helios exposes several keyboard shortcuts to manage sessions, navigate nodes, and control view panes without relying entirely on mouse interactions. The UI maps standard key combinations to workspace actions:

* **Open File (`Ctrl-O`)**: Invokes the file chooser dialog to load new files or archives into the workspace tree [README.md:8]().
* **Tree Navigation (`Arrow Keys`)**: Navigates through the hierarchical `TreeNode` items inside the file tree component [README.md:8-9]().
* **Open File in Editor (`Enter` / Click)**: Loads the selected tree node into the active editor view [README.md:9]().
* **Open View Menu (`Ctrl-T`)**: Pops up a contextual view selector menu at the current cursor position to toggle specific decompiler, disassembler, hex, or text views [README.md:11-12]().
* **New Session (`Ctrl-N`)**: Clears the GUI and resets all open views and workspace models [README.md:17]().
* **Refresh Files (`F5`)**: Reloads modified files from disk to inspect external updates [README.md:19-20]().
* **Close Active File (`Ctrl-W`)**: Closes the currently focused opened file [README.md:22]().
* **Close Active View (`Ctrl-Shift-W`)**: Closes the currently active editor view pane [README.md:22]().

Sources: [README.md:8-23]()

### Diagram: User Action to Shortcut Routing

```mermaid
graph TD
    User["User Input"] -->|Ctrl-O| OpenFile["OpenFile Action"]
    User -->|Ctrl-T| ViewMenu["View Selector Popup"]
    User -->|Ctrl-N| NewSession["Reset GUI Session"]
    User -->|F5| Refresh["Reload Files from Disk"]
    User -->|Ctrl-W| CloseFile["Close Active File"]
    User -->|Ctrl-Shift-W| CloseView["Close Active View"]
    User -->|ArrowKeys| TreeNav["Navigate TreeNode"]
```
Sources: [README.md:8-23]()

---

## The `.helios` Data Directory & Configuration

State, binaries, and auxiliary packages are isolated inside a dedicated hidden data directory located in the user's home directory. This directory structure is programmatically defined in `com.heliosdecompiler.helios.Constants` [src/main/java/com/heliosdecompiler/helios/Constants.java:29-34]().

### Core Path Constants

| System Component | Field in `Constants.java` | Target Path / Description |
|------------------|---------------------------|---------------------------|
| Data Root | `Constants.DATA_DIR` | `~/.helios/` [src/main/java/com/heliosdecompiler/helios/Constants.java:29-30]() |
| Enjarify Toolkit | `Constants.ENJARIFY_DIR` | `~/.helios/enjarify/<version>/` [src/main/java/com/heliosdecompiler/helios/Constants.java:31-32]() |
| Addons Directory | `Constants.ADDONS_DIR` | `~/.helios/addons/` [src/main/java/com/heliosdecompiler/helios/Constants.java:33]() |
| XML Settings | `Constants.SETTINGS_FILE_XML` | `~/.helios/settings.xml` [src/main/java/com/heliosdecompiler/helios/Constants.java:34]() |

Sources: [src/main/java/com/heliosdecompiler/helios/Constants.java:29-34]()

### Diagram: Constants Data Directory Mapping

```mermaid
graph TD
    HomeDir["User Home Directory"] --> DataDir["Constants.DATA_DIR (.helios)"]
    DataDir --> SettingsFile["Constants.SETTINGS_FILE_XML (settings.xml)"]
    DataDir --> AddonsFolder["Constants.ADDONS_DIR (addons/)"]
    DataDir --> EnjarifyFolder["Constants.ENJARIFY_DIR (enjarify/)"]
    EnjarifyFolder --> EnjarifyVersion["Constants.ENJARIFY_VERSION (82d72ee...)"]
```
Sources: [src/main/java/com/heliosdecompiler/helios/Constants.java:29-34]()

---

## Addons Folder & Temporary Workspaces

### Addons Directory
Third-party extensions, plugins, and custom addons must be placed inside `Constants.ADDONS_DIR` (`~/.helios/addons/`) [README.md:26-28](). During bootstrap, Helios scans this directory to load supplementary modules and integrate them into the event bus system.

### Temporary Workspace
Workspace files extracted or decompressed during analysis are written to the default operating system temporary file directory [README.md:24](). These files act as working copies for decompilers and hex viewers and can be safely purged when the application is closed [README.md:24](). Non-Java packaged binaries (such as Python scripts required by Enjarify) are unpacked into `Constants.ENJARIFY_DIR` [src/main/java/com/heliosdecompiler/helios/Constants.java:31-32]() during initial execution.

Sources: [README.md:24-28](), [src/main/java/com/heliosdecompiler/helios/Constants.java:31-33]()

---

# Page: Application Bootstrap

# Application Bootstrap

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/main/java/com/heliosdecompiler/helios/Helios.java](src/main/java/com/heliosdecompiler/helios/Helios.java)
- [src/main/java/com/heliosdecompiler/helios/gui/JavaFXGraphicsProvider.java](src/main/java/com/heliosdecompiler/helios/gui/JavaFXGraphicsProvider.java)
- [src/main/java/com/heliosdecompiler/helios/gui/JavaFXSplashScreen.java](src/main/java/com/heliosdecompiler/helios/gui/JavaFXSplashScreen.java)
- [src/main/java/com/heliosdecompiler/helios/ui/GraphicsProvider.java](src/main/java/com/heliosdecompiler/helios/ui/GraphicsProvider.java)

</details>



## Purpose and Scope

This page details the application startup sequence, environment setup, dependency injection wiring, command-line argument parsing, and global error handling implemented in the Helios standalone application. The primary entry point for the application is `com.heliosdecompiler.helios.Helios.main(String[] args)` [src/main/java/com/heliosdecompiler/helios/Helios.java:54-110]().

---

## Initialization Lifecycle (`Helios.main`)

The bootstrap sequence coordinates localization initialization, splash screen rendering, system charset enforcement, file system workspace verification, Guice dependency container setup, configuration loading, UI controller initialization, path indexing, update checking, and CLI argument processing.

```mermaid
sequenceDiagram
    title "Helios Bootstrap Sequence"
    actor User as "User"
    participant Main as "Helios.main"
    participant Lang as "LanguageController"
    participant GP as "GraphicsProvider"
    participant Conf as "loadConfiguration"
    participant Inj as "Guice.createInjector"
    participant UI as "UserInterfaceController"
    
    User->>Main: "java -jar helios.jar [args]"
    Main->>Lang: "new LanguageController()"
    Main->>GP: "getGraphicsProvider().newInstance()"
    Main->>GP: "startSplash()"
    Main->>Main: "Override Charset to UTF-8"
    Main->>Main: "Verify DATA_DIR and ADDONS_DIR"
    Main->>Conf: "loadConfiguration()"
    Main->>Inj: "Guice.createInjector(...)"
    Main->>UI: "initialize()"
    Main->>GP: "prepare(mainInjector)"
    Main->>GP: "start()"
    Main->>Main: "PathController.reload()"
    Main->>Main: "UpdateController.doUpdate()"
    Main->>Main: "handleCommandLine(args, mainInjector)"
```
Sources: [src/main/java/com/heliosdecompiler/helios/Helios.java:54-105](), [src/main/java/com/heliosdecompiler/helios/ui/GraphicsProvider.java:22-50]()

---

## Environment Preparation & Charset Override

Before any UI components are created, the bootstrap routine enforces strict environment constraints:

1. **Localization**: Instantiates `LanguageController` and initializes the message bundle catalogs [src/main/java/com/heliosdecompiler/helios/Helios.java:56-57]().
2. **Graphics Provider**: Resolves the `GraphicsProvider` implementation. By default, it looks up the system property `com.heliosdecompiler.standaloneapp.GraphicsProvider`, falling back to `com.heliosdecompiler.helios.gui.JavaFXGraphicsProvider` [src/main/java/com/heliosdecompiler/helios/Helios.java:112-114]().
3. **Splash Screen**: Spawns the JavaFX splash screen asynchronously via `JavaFXGraphicsProvider.startSplash()` [src/main/java/com/heliosdecompiler/helios/gui/JavaFXGraphicsProvider.java:35-41]() and `JavaFXSplashScreen` [src/main/java/com/heliosdecompiler/helios/gui/JavaFXSplashScreen.java:38-94]().
4. **Charset Enforcement**: Overrides the JVM default charset via reflection on `Charset.class`, forcing `StandardCharsets.UTF_8` [src/main/java/com/heliosdecompiler/helios/Helios.java:64-68]().
5. **Data Directories**: Validates and creates `.helios` application workspace directories (`Constants.DATA_DIR` and `Constants.ADDONS_DIR`), throwing a `RuntimeException` if directory creation fails or if paths point to existing regular files [src/main/java/com/heliosdecompiler/helios/Helios.java:69-76]().

Sources: [src/main/java/com/heliosdecompiler/helios/Helios.java:56-76](), [src/main/java/com/heliosdecompiler/helios/gui/JavaFXGraphicsProvider.java:29-41](), [src/main/java/com/heliosdecompiler/helios/gui/JavaFXSplashScreen.java:38-94]()

---

## Guice Module Wiring & Configuration

Once the base environment is validated, configuration settings are loaded from XML and the dependency injection container is assembled.

```mermaid
classDiagram
    title "Bootstrap Dependency Injection Wiring"
    class Helios {
      +main(String[] args)
      -loadConfiguration() Configuration
      +getUIControllerImpl() Class
    }
    class Injector {
      +getInstance(Class)
    }
    class Configuration {
      <<interface>>
    }
    class EventBus {
      <<interface>>
    }
    class MessageHandler {
      <<interface>>
    }
    class UserInterfaceController {
      <<interface>>
    }
    class JavaFXMessageHandler {
      +handle(...)
    }
    class WindowsUIController {
      +initialize()
    }
    class UnsupportedUIController {
      +initialize()
    }

    Helios --> Injector : "Guice.createInjector()"
    Injector --> Configuration : "bind(Configuration).toInstance(configuration)"
    Injector --> EventBus : "bind(EventBus).toInstance(eventBus)"
    Injector --> MessageHandler : "bind(MessageHandler).to(JavaFXMessageHandler)"
    Injector --> UserInterfaceController : "bind(UserInterfaceController).to(uiController)"
    JavaFXMessageHandler --|> MessageHandler : "implements"
    WindowsUIController --|> UserInterfaceController : "implements"
    UnsupportedUIController --|> UserInterfaceController : "implements"
```

### Configuration Loading
`loadConfiguration()` utilizes Apache Commons Configuration (`XMLConfiguration`) to load `Constants.SETTINGS_FILE_XML` [src/main/java/com/heliosdecompiler/helios/Helios.java:132-142](). If the configuration file does not exist, a new XML configuration is instantiated and saved [src/main/java/com/heliosdecompiler/helios/Helios.java:135-138](). Auto-save is enabled on the configuration builder [src/main/java/com/heliosdecompiler/helios/Helios.java:140]().

### UI Controller Selection
`getUIControllerImpl()` inspects the host operating system via `OSUtils.getOS()` [src/main/java/com/heliosdecompiler/helios/Helios.java:124-130](). If running on Windows, it loads `WindowsUIController`; otherwise, it defaults to `UnsupportedUIController` [src/main/java/com/heliosdecompiler/helios/Helios.java:125-129]().

### Event Bus
An asynchronous Guice event bus (`AsyncEventBus`) backed by a cached thread pool (`Executors.newCachedThreadPool()`) is instantiated and bound as a singleton instance [src/main/java/com/heliosdecompiler/helios/Helios.java:78, 90]().

Sources: [src/main/java/com/heliosdecompiler/helios/Helios.java:78-93, 124-142]()

---

## Command-Line Interface (`-o` / `--open`)

After initializing UI graphics, background path scanning (`PathController.reload()`), and background update checks (`UpdateController.doUpdate()`) [src/main/java/com/heliosdecompiler/helios/Helios.java:103-104](), `handleCommandLine` parses arguments using Apache Commons CLI [src/main/java/com/heliosdecompiler/helios/Helios.java:105, 144-154]().

- **Supported Options**: `-o`, `--open <file>` — opens target files immediately upon startup [src/main/java/com/heliosdecompiler/helios/Helios.java:146-152]().

Sources: [src/main/java/com/heliosdecompiler/helios/Helios.java:105, 144-154]()

---

## Global Error Handling

Any unhandled `Throwable` escaping the main bootstrap sequence is caught by the top-level `try-catch` block in `Helios.main` [src/main/java/com/heliosdecompiler/helios/Helios.java:106-109](). 

The `displayError(Throwable t)` method performs the following actions:
1. Prints the full stack trace to standard error (`t.printStackTrace()`) [src/main/java/com/heliosdecompiler/helios/Helios.java:117]().
2. Wraps the stack trace into a `StringWriter` and `PrintWriter` [src/main/java/com/heliosdecompiler/helios/Helios.java:118-119]().
3. Displays a modal Swing dialog (`JOptionPane.showMessageDialog`) containing the exception message and stack trace, titled with the simple name of the exception class [src/main/java/com/heliosdecompiler/helios/Helios.java:120-121]().
4. Terminates the process with exit code `1` (`System.exit(1)`) [src/main/java/com/heliosdecompiler/helios/Helios.java:108]().

Sources: [src/main/java/com/heliosdecompiler/helios/Helios.java:106-122]()

---

# Page: Build & Packaging

# Build & Packaging

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [pom.xml](pom.xml)
- [src/main/resources/VERSION](src/main/resources/VERSION)
- [standalone-app.icns](standalone-app.icns)
- [standalone-app.ico](standalone-app.ico)

</details>



This page covers the build, compilation, and packaging configuration defined in the project configuration files. It details the Maven build lifecycle, dependency shading, token replacement for versioning, and platform-specific executable generation for Windows and macOS.

## Build Pipeline Overview

The build process is orchestrated entirely through Maven (`pom.xml`) using the default build lifecycle phases, specifically targeting the `prepare-package` and `package` phases. 

```mermaid
graph TD
    subgraph "Maven Build Phases"
        Compile["compile phase"] --> PreparePackage["prepare-package phase"]
        PreparePackage --> Package["package phase"]
    end

    subgraph "Plugin Executions"
        Compile --> CompilerPlugin["maven-compiler-plugin"]
        PreparePackage --> ReplacerPlugin["com.google.code.maven-replacer-plugin:replacer"]
        Package --> ShadePlugin["maven-shade-plugin"]
        Package --> AppBundlePlugin["sh.tak.appbundler:appbundle-maven-plugin"]
        Package --> Launch4jPlugin["com.akathist.maven.plugins.launch4j:launch4j-maven-plugin"]
    end

    subgraph "Artifact Outputs & Assets"
        ReplacerPlugin --> VersionToken["src/main/resources/VERSION"]
        ShadePlugin --> FatJar["helios-standalone.jar"]
        AppBundlePlugin --> DMG["helios-standalone.dmg"]
        AppBundlePlugin --> ICNS["standalone-app.icns"]
        Launch4jPlugin --> EXE["helios-standalone.exe"]
        Launch4jPlugin --> ICO["standalone-app.ico"]
    end

    style Compile fill:#none,stroke:#000,stroke-width:2px
    style PreparePackage fill:#none,stroke:#000,stroke-width:2px
    style Package fill:#none,stroke:#none
```
Sources: [pom.xml:25-151](), [src/main/resources/VERSION:1-1](), [standalone-app.icns:1-7](), [standalone-app.ico:1-2]()

## Compiler Configuration & Project Properties

The project is configured for Java 1.8 target compatibility with UTF-8 source encoding [pom.xml:11-12](). The source directory points to `src/main/java` and builds to a final artifact name of `helios-standalone` [pom.xml:16-18]().

The `maven-compiler-plugin` enforces Java 1.8 source and target compliance:

```xml
<plugin>
    <artifactId>maven-compiler-plugin</artifactId>
    <version>3.5.1</version>
    <configuration>
        <source>1.8</source>
        <target>1.8</target>
    </configuration>
</plugin>
```
Sources: [pom.xml:25-32]()

## Version Token Replacement

During the `prepare-package` phase, the project uses the `replacer` plugin to inject the dynamic Maven project version into the application's runtime version descriptor [pom.xml:34-54](). 

The template file `src/main/resources/VERSION` initially contains a placeholder token `42.0.0` [src/main/resources/VERSION:1-1](). The `replacer` configuration matches this token in `target/classes/VERSION` and overwrites it with `${project.version}` [pom.xml:45-54]().

```xml
<plugin>
    <groupId>com.google.code.maven-replacer-plugin</groupId>
    <artifactId>replacer</artifactId>
    <version>1.5.3</version>
    <executions>
        <execution>
            <phase>prepare-package</phase>
            <goals>
                <goal>replace</goal>
            </goals>
        </execution>
    </executions>
    <configuration>
        <file>target/classes/VERSION</file>
        <replacements>
            <replacement>
                <token>42.0.0</token>
                <value>${project.version}</value>
            </replacement>
        </replacements>
    </configuration>
</plugin>
```
Sources: [pom.xml:34-54](), [src/main/resources/VERSION:1-1]()

## Fat-Jar Assembly with Maven Shade

The `maven-shade-plugin` packages the application along with its runtime dependencies into a single executable fat-jar during the `package` phase [pom.xml:76-121]().

```mermaid
graph TD
    ShadeExecution["maven-shade-plugin:shade"] --> SetMainClass["ManifestResourceTransformer: Main-Class com.heliosdecompiler.helios.Helios"]
    ShadeExecution --> ApplyFilters["Artifact Filters: exclude META-INF, java, html, txt, prebuilt"]
    ShadeExecution --> IncludeArtifacts["Explicit Includes: rsyntaxtextarea, commons-logging"]
    ShadeExecution --> Minimize["minimizeJar: true"]
    Minimize --> FinalJar["helios-standalone.jar"]
```
Sources: [pom.xml:76-121]()

Key shade configuration features include:
* **Manifest Transformation**: Sets the main entry point to `com.heliosdecompiler.helios.Helios` [pom.xml:85-91]().
* **Filtering**: Strips out metadata (`META-INF/**`), source files (`**/*.java`), documentation (`**/*.html`, `*.txt`), and prebuilt binaries (`prebuilt/**`) across all artifacts, while explicitly preserving `com.fifesoft:rsyntaxtextarea` and `commons-logging` [pom.xml:93-116]().
* **Minimization**: Enables bytecode-level jar minimization (`<minimizeJar>true</minimizeJar>`) to prune unused classes [pom.xml:117-117]().

Sources: [pom.xml:76-121]()

## Windows Executable Packaging (Launch4j)

Windows native executable generation is handled by the `launch4j-maven-plugin` [pom.xml:123-151](). It wraps the shaded jar (`helios-standalone.jar`) into a GUI-header Windows executable (`helios-standalone.exe`) [pom.xml:133-136]().

Configuration parameters enforce specific runtime requirements:
* **Header Type**: Set to `gui` to suppress command-line console windows [pom.xml:134-134]().
* **Icon Asset**: Embedded using `standalone-app.ico` [pom.xml:143-143]().
* **JRE Constraints**: Requires a minimum Java version of `1.8.0`, prefers installed JREs, and sets file encoding to UTF-8 via JVM options (`-Dfile.encoding=UTF-8`) [pom.xml:144-150]().

Sources: [pom.xml:123-151](), [standalone-app.ico:1-2]()

## macOS Application Bundle and DMG Packaging

For macOS distribution, the `appbundle-maven-plugin` builds a native OS X application bundle and compresses it into a disk image (`helios-standalone.dmg`) during the `package` phase [pom.xml:56-74]().

```mermaid
graph TD
    AppBundleExec["appbundle-maven-plugin:bundle"] --> SetMainClassOSX["mainClass: com.heliosdecompiler.helios.Helios"]
    AppBundleExec --> SetName["bundleName: Helios Decompiler"]
    AppBundleExec --> SetIcon["iconFile: standalone-app.icns"]
    AppBundleExec --> GenerateDMG["generateDiskImageFile: true -> helios-standalone.dmg"]
```
Sources: [pom.xml:56-74]()

The bundle embeds `standalone-app.icns` as its primary application icon and executes `com.heliosdecompiler.helios.Helios` as the primary application class [pom.xml:60-62](), [standalone-app.icns:1-7]().

Sources: [pom.xml:56-74](), [standalone-app.icns:1-7]()

---

# Page: Core Controllers & Services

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

# Page: Opened Files & Workspace Model

# Opened Files & Workspace Model

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/main/java/com/heliosdecompiler/helios/Message.java](src/main/java/com/heliosdecompiler/helios/Message.java)
- [src/main/java/com/heliosdecompiler/helios/controller/LanguageController.java](src/main/java/com/heliosdecompiler/helios/controller/LanguageController.java)
- [src/main/java/com/heliosdecompiler/helios/controller/PathController.java](src/main/java/com/heliosdecompiler/helios/controller/PathController.java)
- [src/main/java/com/heliosdecompiler/helios/controller/ProcessController.java](src/main/java/com/heliosdecompiler/helios/controller/ProcessController.java)
- [src/main/java/com/heliosdecompiler/helios/controller/RecentFileController.java](src/main/java/com/heliosdecompiler/helios/controller/RecentFileController.java)
- [src/main/java/com/heliosdecompiler/helios/controller/files/OpenedFile.java](src/main/java/com/heliosdecompiler/helios/controller/files/OpenedFile.java)
- [src/main/java/com/heliosdecompiler/helios/controller/files/OpenedFileController.java](src/main/java/com/heliosdecompiler/helios/controller/files/OpenedFileController.java)
- [src/main/java/com/heliosdecompiler/helios/gui/JavaFXApplication.java](src/main/java/com/heliosdecompiler/helios/gui/JavaFXApplication.java)
- [src/main/java/com/heliosdecompiler/helios/gui/controller/AllFilesViewerController.java](src/main/java/com/heliosdecompiler/helios/gui/controller/AllFilesViewerController.java)
- [src/main/java/com/heliosdecompiler/helios/gui/controller/editors/EditorController.java](src/main/java/com/heliosdecompiler/helios/gui/controller/editors/EditorController.java)
- [src/main/java/com/heliosdecompiler/helios/gui/model/TreeNode.java](src/main/java/com/heliosdecompiler/helios/gui/model/TreeNode.java)

</details>



This page documents the core models and controllers responsible for managing opened archives and individual files (`OpenedFile`), structuring their contents into hierarchical tree structures (`TreeNode`), managing file-loading lifecycles (`OpenedFileController`), and tracking recently accessed files (`RecentFileController`).

---

## 1. OpenedFile & TreeNode Model

The workspace model bridges raw file system artifacts (such as ZIP archives, JARs, or standalone `.class` files) with in-memory representations consumed by the JavaFX navigation and editor layers.

### OpenedFile Implementation
`OpenedFile` encapsulates a target file on disk (`java.nio.file.Path`) and its uncompressed contents. When instantiated, it executes `reset()` which invokes `readQuick()` to parse the underlying binary stream [src/main/java/com/heliosdecompiler/helios/controller/files/OpenedFile.java:49-54](). 

`readQuick()` attempts to read the file via `Files.readAllBytes()` and parse it as a ZIP archive using `java.util.zip.ZipInputStream` [src/main/java/com/heliosdecompiler/helios/controller/files/OpenedFile.java:97-110]().
* If zip entries are discovered, each non-directory entry name and its corresponding byte array are populated into `fileContents` (`Map<String, byte[]>`) [src/main/java/com/heliosdecompiler/helios/controller/files/OpenedFile.java:110-117]().
* If the zip input stream yields no entries (indicating a non-zip file, such as a raw `.class` or binary file), the entire file byte array is mapped directly using the target file's string representation as the key [src/main/java/com/heliosdecompiler/helios/controller/files/OpenedFile.java:123-126]().

### TreeNode Implementation
`TreeNode` represents a node in the hierarchical navigation tree displayed by `FileTreeController` [src/main/java/com/heliosdecompiler/helios/gui/model/TreeNode.java:25-35](). Each node contains:
* `displayName`: The string label for the tree cell [src/main/java/com/heliosdecompiler/helios/gui/model/TreeNode.java:27]().
* `parent`: A reference to the parent `TreeNode` (null for root nodes) [src/main/java/com/heliosdecompiler/helios/gui/model/TreeNode.java:28]().
* `children`: A mapping of child display names to `TreeNode` instances (`Map<String, TreeNode>`) [src/main/java/com/heliosdecompiler/helios/gui/model/TreeNode.java:29]().
* `metadata`: A generic key-value store (`Map<String, Object>`) used to attach workspace flags and context [src/main/java/com/heliosdecompiler/helios/gui/model/TreeNode.java:30]().

Metadata keys defined in `OpenedFile` include:
* `FULL_PATH_KEY` (`"full-path"`): The slash-delimited path within the archive [src/main/java/com/heliosdecompiler/helios/controller/files/OpenedFile.java:37]()
* `IS_ROOT_FILE` (`"root-file"`): Boolean flag identifying root archive nodes [src/main/java/com/heliosdecompiler/helios/controller/files/OpenedFile.java:38]()
* `IS_LEAF` (`"is-leaf"`): Boolean flag identifying navigable file leaves [src/main/java/com/heliosdecompiler/helios/controller/files/OpenedFile.java:39]()
* `OPENED_FILE` (`"opened-file"`): Reference back to the parent `OpenedFile` instance [src/main/java/com/heliosdecompiler/helios/controller/files/OpenedFile.java:40]()

Title: Workspace Data Structure Architecture
```mermaid
graph TD
    FileObj["File target"] --> OpenedFileClass["OpenedFile.java"]
    OpenedFileClass --> ReadQuick["OpenedFile.readQuick()"]
    ReadQuick --> ZipStream["ZipInputStream / ByteArrayInputStream"]
    ZipStream --> FileContents["OpenedFile.fileContents (Map<String, byte[]>)"]
    FileContents --> ResetTree["OpenedFile.reset()"]
    ResetTree --> RootNode["TreeNode.java (root)"]
    RootNode --> CreateChild["TreeNode.createChild(String)"]
    CreateChild --> SetFlags["TreeNode.setFlag(String, boolean)"]
    SetFlags --> MetaMap["TreeNode.metadata (Map<String, Object>)"]
```
Sources: `[src/main/java/com/heliosdecompiler/helios/controller/files/OpenedFile.java:36-136]()`, `[src/main/java/com/heliosdecompiler/helios/gui/model/TreeNode.java:25-89]()`

---

## 2. OpenedFileController Load, Reload & Unload

`OpenedFileController` is a singleton service annotated with `@Singleton` that manages the active collection of opened files in the workspace [src/main/java/com/heliosdecompiler/helios/controller/files/OpenedFileController.java:34-36]().

### Core State and Methods
* `loadedFiles`: An observable map (`ObservableMap<String, OpenedFile>`) tracking loaded files by their file names [src/main/java/com/heliosdecompiler/helios/controller/files/OpenedFileController.java:36]().
* `openFile(File selectedFile)`: Registers the file with `RecentFileController`, then submits an asynchronous `BackgroundTask` via `BackgroundTaskHelper` to instantiate and store the `OpenedFile` [src/main/java/com/heliosdecompiler/helios/controller/files/OpenedFileController.java:51-56]().
* `reload(FileTreeController controller)`: Submits a background task to call `reset()` on all currently loaded `OpenedFile` instances, refreshing their contents from disk, and then triggers `controller.updateTree()` [src/main/java/com/heliosdecompiler/helios/controller/files/OpenedFileController.java:66-73]().
* `clear()`: Empties the `loadedFiles` map [src/main/java/com/heliosdecompiler/helios/controller/files/OpenedFileController.java:62-64]().

Title: OpenedFileController Workflow Data Flow
```mermaid
graph TD
    UserAction["User Action (Open File)"] --> OpenFileMethod["OpenedFileController.openFile(File)"]
    OpenFileMethod --> RecentAdd["RecentFileController.addRecentFile(File)"]
    OpenFileMethod --> TaskSubmit["BackgroundTaskHelper.submit(BackgroundTask)"]
    TaskSubmit --> ThreadExec["Async Background Execution"]
    ThreadExec --> InitOpenedFile["new OpenedFile(MessageHandler, File)"]
    InitOpenedFile --> PutLoaded["OpenedFileController.loadedFiles.put(...)"]
    
    ReloadAction["User Action (Reload)"] --> ReloadMethod["OpenedFileController.reload(FileTreeController)"]
    ReloadMethod --> ReloadTask["BackgroundTaskHelper.submit(BackgroundTask)"]
    ReloadTask --> LoopFiles["OpenedFile.reset() foreach file"]
    LoopFiles --> UpdateTree["FileTreeController.updateTree()"]
```
Sources: `[src/main/java/com/heliosdecompiler/helios/controller/files/OpenedFileController.java:34-74]()`, `[src/main/java/com/heliosdecompiler/helios/controller/RecentFileController.java:34-68]()`

---

## 3. RecentFileController & Path Integration

`RecentFileController` manages the persistence and retrieval of recently opened file paths using Apache Commons Configuration [src/main/java/com/heliosdecompiler/helios/controller/RecentFileController.java:34-37]().

### Recent File Tracking
* `addRecentFile(File file)`: Retrieves the existing list of recent file paths from the configuration (`Settings.RECENT_FILES_KEY`), enforces the maximum size limit (`Settings.MAX_RECENT_FILES_KEY`, defaulting to 10), removes duplicates, inserts the new canonical path at index `0`, and updates the configuration [src/main/java/com/heliosdecompiler/helios/controller/RecentFileController.java:41-59]().
* `getRecentFiles()`: Returns a list of `File` objects mapped from the stored configuration strings [src/main/java/com/heliosdecompiler/helios/controller/RecentFileController.java:62-67]().

### PathController Integration
Related to workspace files, `PathController` periodically reloads workspace paths defined in configuration settings (`Settings.PATH_KEY`), instantiating `OpenedFile` objects for each valid path found on disk under thread-safe locking (`ReentrantLock`) [src/main/java/com/heliosdecompiler/helios/controller/PathController.java:36-72]().

Sources: `[src/main/java/com/heliosdecompiler/helios/controller/RecentFileController.java:34-68]`, `[src/main/java/com/heliosdecompiler/helios/controller/PathController.java:36-91]()`

---

# Page: Background Tasks & Processes

# Background Tasks & Processes

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/main/java/com/heliosdecompiler/helios/Message.java](src/main/java/com/heliosdecompiler/helios/Message.java)
- [src/main/java/com/heliosdecompiler/helios/controller/LanguageController.java](src/main/java/com/heliosdecompiler/helios/controller/LanguageController.java)
- [src/main/java/com/heliosdecompiler/helios/controller/PathController.java](src/main/java/com/heliosdecompiler/helios/controller/PathController.java)
- [src/main/java/com/heliosdecompiler/helios/controller/ProcessController.java](src/main/java/com/heliosdecompiler/helios/controller/ProcessController.java)
- [src/main/java/com/heliosdecompiler/helios/controller/RecentFileController.java](src/main/java/com/heliosdecompiler/helios/controller/RecentFileController.java)
- [src/main/java/com/heliosdecompiler/helios/controller/backgroundtask/BackgroundTask.java](src/main/java/com/heliosdecompiler/helios/controller/backgroundtask/BackgroundTask.java)
- [src/main/java/com/heliosdecompiler/helios/gui/controller/BackgroundTaskController.java](src/main/java/com/heliosdecompiler/helios/gui/controller/BackgroundTaskController.java)

</details>



## Purpose and Scope

This page covers the asynchronous background task execution framework (`BackgroundTask` and `BackgroundTaskHelper`) and the external process management layer (`ProcessController`). These subsystems ensure that long-running operations (such as loading files, rebuilding paths, executing external compilers/decompilers, or spawning arbitrary processes) do not block the JavaFX Application Thread, while providing users with cancellation capabilities and real-time visibility into active operations.

---

## 1. Asynchronous Task Execution Model

The background task system is anchored by `BackgroundTask`, which implements `Runnable` to encapsulate an asynchronous unit of execution [src/main/java/com/heliosdecompiler/helios/controller/backgroundtask/BackgroundTask.java:23-46]. 

### Key Classes & Fields
* **`BackgroundTask`**: Stores the task's display name (`displayName`), visibility flag (`show`), core executable action (`Runnable action`), cancellation hook (`Runnable onCancel`), execution state (`cancelled`), and its associated `Future<?>` handle [src/main/java/com/heliosdecompiler/helios/controller/backgroundtask/BackgroundTask.java:25-30].
* **`BackgroundTaskHelper`**: The service responsible for submitting tasks to an underlying executor service, managing thread pools, and tracking active/visible running task instances.

When a task is cancelled via `cancel()`, the internal `Future` is cancelled with interruption enabled (`true`), and the `onCancel` hook is immediately executed [src/main/java/com/heliosdecompiler/helios/controller/backgroundtask/BackgroundTask.java:56-62].

```mermaid
graph TD
    A["BackgroundTaskHelper"] -->|submits| B["BackgroundTask"]
    B -->|wraps| C["Runnable action"]
    B -->|delegates to| D["Future<?> future"]
    B -->|on cancellation| E["Runnable onCancel"]

    classDef default fill:none,stroke:#000,stroke-width:1px;
```
*Sources: [src/main/java/com/heliosdecompiler/helios/controller/backgroundtask/BackgroundTask.java:23-67]*

---

## 2. External Process Management (`ProcessController`)

The `ProcessController` singleton tracks and manages native external processes spawned by Helios (e.g., Krakatau, Enjarify, or custom process builders) [src/main/java/com/heliosdecompiler/helios/controller/ProcessController.java:34-35]. It thread-safely maintains a list of active `Process` instances using a `ReentrantLock` [src/main/java/com/heliosdecompiler/helios/controller/ProcessController.java:36-37].

### Process Launch and Background Wrapper
When `launchProcess(ProcessBuilder launch)` is invoked, it starts the process, registers it under the concurrency lock, and automatically wraps its completion lifecycle inside a `BackgroundTask` submitted to `BackgroundTaskHelper` [src/main/java/com/heliosdecompiler/helios/controller/ProcessController.java:42-66]:

1. **Start**: `Process process = launch.start();` [src/main/java/com/heliosdecompiler/helios/controller/ProcessController.java:43]
2. **Registration**: Adds the process to the internal `processes` list within a lock block [src/main/java/com/heliosdecompiler/helios/controller/ProcessController.java:44-49].
3. **Task Wrapping**: Submits a `BackgroundTask` formatted with `Message.TASK_LAUNCH_PROCESS` [src/main/java/com/heliosdecompiler/helios/controller/ProcessController.java:50].
4. **Completion / Cleanup**: The background thread calls `process.waitFor()`. Once finished, the process is removed from the active list [src/main/java/com/heliosdecompiler/helios/controller/ProcessController.java:51-57].
5. **Cancellation / Termination**: If cancelled, `process.destroyForcibly()` is invoked, and the process is purged from the tracking list [src/main/java/com/heliosdecompiler/helios/controller/ProcessController.java:58-65].

The `clear()` method iterates through all active processes, forcibly destroys them, and clears the collection during application shutdown or workspace resets [src/main/java/com/heliosdecompiler/helios/controller/ProcessController.java:70-80].

```mermaid
graph TD
    A["ProcessController.launchProcess"] -->|ProcessBuilder.start| B["Process"]
    B -->|add to list| C["ReentrantLock lock"]
    B -->|submit task| D["BackgroundTaskHelper"]
    D -->|wraps in| E["BackgroundTask"]
    E -->|on cancel / exit| F["Process.destroyForcibly"]

    classDef default fill:none,stroke:#000,stroke-width:1px;
```
*Sources: [src/main/java/com/heliosdecompiler/helios/controller/ProcessController.java:34-80]*

---

## 3. UI Integration & Task Monitoring (`BackgroundTaskController`)

The `BackgroundTaskController` manages the JavaFX staging and UI representation for active background tasks [src/main/java/com/heliosdecompiler/helios/gui/controller/BackgroundTaskController.java:39-42].

* **Bindings**: It observes changes in `backgroundTaskHelper.visibleRunningInstances()` using a JavaFX `ListChangeListener` [src/main/java/com/heliosdecompiler/helios/gui/controller/BackgroundTaskController.java:69-71].
* **Dynamic Loading**: When tasks are added, entries are dynamically loaded using `GuiceFXMLLoader` (`/views/backgroundTaskEntry.fxml`), populated with display names, and bound via a bidirectional `BiMap<BackgroundTask, HBox>` (`nodes`) [src/main/java/com/heliosdecompiler/helios/gui/controller/BackgroundTaskController.java:72-80].
* **Thread Dispatching**: UI insertions and removals are explicitly dispatched onto the JavaFX Application Thread using `Platform.runLater` [src/main/java/com/heliosdecompiler/helios/gui/controller/BackgroundTaskController.java:82-85, 95-98].
* **Cancellation Flow**: User actions triggering task cancellation call `cancel(HBox root)`, which resolves the corresponding `BackgroundTask` from the inverse node map and invokes `task.cancel()` [src/main/java/com/heliosdecompiler/helios/gui/controller/BackgroundTaskController.java:105-108].

```mermaid
graph TD
    A["BackgroundTaskHelper.visibleRunningInstances"] -->|ListChangeListener| B["BackgroundTaskController"]
    B -->|GuiceFXMLLoader.load| C["backgroundTaskEntry.fxml"]
    C -->|HBox root node| D["ListView<HBox> root"]
    B -->|user click cancel| E["BackgroundTask.cancel"]
    E -->|invokes| F["Future.cancel & onCancel"]

    classDef default fill:none,stroke:#000,stroke-width:1px;
```
*Sources: [src/main/java/com/heliosdecompiler/helios/gui/controller/BackgroundTaskController.java:39-119]*

---

# Page: Configuration, Settings & Localization

# Configuration, Settings & Localization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/main/java/com/heliosdecompiler/helios/LocalSocket.java](src/main/java/com/heliosdecompiler/helios/LocalSocket.java)
- [src/main/java/com/heliosdecompiler/helios/Message.java](src/main/java/com/heliosdecompiler/helios/Message.java)
- [src/main/java/com/heliosdecompiler/helios/Settings.java](src/main/java/com/heliosdecompiler/helios/Settings.java)
- [src/main/java/com/heliosdecompiler/helios/api/events/Events.java](src/main/java/com/heliosdecompiler/helios/api/events/Events.java)
- [src/main/java/com/heliosdecompiler/helios/api/events/Listener.java](src/main/java/com/heliosdecompiler/helios/api/events/Listener.java)
- [src/main/java/com/heliosdecompiler/helios/controller/LanguageController.java](src/main/java/com/heliosdecompiler/helios/controller/LanguageController.java)
- [src/main/java/com/heliosdecompiler/helios/controller/PathController.java](src/main/java/com/heliosdecompiler/helios/controller/PathController.java)
- [src/main/java/com/heliosdecompiler/helios/controller/ProcessController.java](src/main/java/com/heliosdecompiler/helios/controller/ProcessController.java)
- [src/main/java/com/heliosdecompiler/helios/controller/RecentFileController.java](src/main/java/com/heliosdecompiler/helios/controller/RecentFileController.java)
- [src/main/java/com/heliosdecompiler/helios/controller/configuration/IntegerSetting.java](src/main/java/com/heliosdecompiler/helios/controller/configuration/IntegerSetting.java)
- [src/main/java/com/heliosdecompiler/helios/controller/configuration/Setting.java](src/main/java/com/heliosdecompiler/helios/controller/configuration/Setting.java)
- [src/main/java/com/heliosdecompiler/helios/controller/configuration/Troolean.java](src/main/java/com/heliosdecompiler/helios/controller/configuration/Troolean.java)
- [src/main/resources/HeliosStandaloneLang.properties](src/main/resources/HeliosStandaloneLang.properties)

</details>



## Purpose and Scope
This page details the configuration management, settings infrastructure, path handling, and localization subsystems of the Helios standalone application. It covers how persistent user preferences are defined using Apache Commons Configuration backend, strongly-typed configuration classes (`Setting`, `IntegerSetting`, `Troolean`), workspace path tracking via `PathController`, and the internationalization framework powered by `LanguageController`, `Message`, and `HeliosStandaloneLang.properties`.

---

## 1. Configuration Architecture & XMLConfiguration
Helios persists user preferences and configuration settings (such as executable paths, recent files, and open workspace locations) using Apache Commons Configuration. Guice injects a shared `Configuration` instance into controllers like `PathController` and `RecentFileController`.

Settings constants are organized in `Settings.java` as raw string keys:
* `python2` execution paths `[src/main/java/com/heliosdecompiler/helios/Settings.java:20-20]()`
* Last opened directory `[src/main/java/com/heliosdecompiler/helios/Settings.java:21-21]()`
* Workspace path configurations `[src/main/java/com/heliosdecompiler/helios/Settings.java:22-22]()`
* Recent files list and bounds `[src/main/java/com/heliosdecompiler/helios/Settings.java:23-24]()`

Sources: `[src/main/java/com/heliosdecompiler/helios/Settings.java:1-25]`, `[src/main/java/com/heliosdecompiler/helios/controller/RecentFileController.java:34-43]()`

---

## 2. Strongly-Typed Settings Infrastructure
To manage complex option types beyond primitive strings, Helios provides an object-oriented configuration abstraction layer under `com.heliosdecompiler.helios.controller.configuration`.

### `Setting` Abstract Base Class
The generic `Setting<SettingType, SettingOwner>` class defines the contract for configuration properties, including validation, serialization, default values, and application logic:
* `getClazz()` returns the underlying Java type.
* `getDefault()` yields the fallback default value.
* `apply(SettingOwner owner, SettingType value)` updates the target owner object when a setting changes.

```java
public abstract class Setting<SettingType, SettingOwner> {
    public abstract void apply(SettingOwner owner, SettingType value);
    // ...
}
```

Sources: `[src/main/java/com/heliosdecompiler/helios/controller/configuration/Setting.java:1-62]()`

### `IntegerSetting` Subclass
`IntegerSetting<T>` extends `Setting<Integer, T>` to support bounded numeric properties with step specifications, suitable for UI sliders or numeric spinners:
* `getMin()` / `getMax()` define range bounds.
* `getStep()` defines increment granularity.

Sources: `[src/main/java/com/heliosdecompiler/helios/controller/configuration/IntegerSetting.java:1-46]()`

### `Troolean` Enum
The `Troolean` tri-state boolean enum models configuration options that can be explicitly enabled, disabled, or left neutral:
* `TRUE`: Represents an affirmative state.
* `FALSE`: Represents a negative state.
* `NEITHER`: Represents an unset or fallback state.

Sources: `[src/main/java/com/heliosdecompiler/helios/controller/configuration/Troolean.java:1-40]()`

### Configuration Architecture Diagram
The following diagram maps high-level configuration concepts (Natural Language Space) to their corresponding code components (Code Entity Space):

```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Python Executable Preference"]
        B["Recent File History Bounds"]
        C["Tri-State Toggle Option"]
    end

    subgraph "Code Entity Space"
        D["Settings.PYTHON2_KEY"] -->|String Key| E["Apache Commons Configuration"]
        F["Settings.MAX_RECENT_FILES_KEY"] -->|Limit Int| E
        G["Troolean.NEITHER"] -->|Enum State| H["Setting Subclasses"]
    end

    A -.-> D
    B -.-> F
    C -.-> G
```
Sources: `[src/main/java/com/heliosdecompiler/helios/Settings.java:1-25]`, `[src/main/java/com/heliosdecompiler/helios/controller/configuration/Troolean.java:1-40]()`

---

## 3. Path Management (`PathController`)
The `PathController` singleton manages directories and files registered in the current workspace path configuration. 

### Key Methods and Data Flow
* `reload()`: Asynchronously reads path strings from the Guice-injected `Configuration` via `Settings.PATH_KEY`, verifies their existence on disk, instantiates `OpenedFile` wrappers, and updates thread-safe internal lists under a `ReentrantLock`.
* `getFiles()`: Returns thread-safe snapshots of raw `File` objects.
* `getOpenedFiles()`: Returns thread-safe snapshots of wrapped `OpenedFile` instances.

```mermaid
graph TD
    A["PathController.reload"] -->|Fetch Path Strings| B["Configuration"]
    B --> C["Settings.PATH_KEY"]
    C --> D{"File Exists?"}
    D -->|Yes| E["Create OpenedFile"]
    D -->|No| F["Skip File"]
    E --> G["Store in pathOpenedFiles / pathFiles"]
```
Sources: `[src/main/java/com/heliosdecompiler/helios/controller/PathController.java:35-91]()`

---

## 4. Localization Subsystem (`LanguageController` & `Message`)
Helios handles internationalization and UI string formatting via `LanguageController`, the `Message` enum, and Java Resource Bundles.

### `LanguageController`
`LanguageController` loads the `HeliosStandaloneLang` resource bundle upon initialization and exposes `getLang(Message.FormattedMessage)` to format localized messages with runtime arguments:

```java
@Singleton
public class LanguageController {
    private ResourceBundle lang;
    public LanguageController() {
        lang = ResourceBundle.getBundle("HeliosStandaloneLang");
    }
    // ...
}
```

Sources: `[src/main/java/com/heliosdecompiler/helios/controller/LanguageController.java:1-42]()`

### `Message` Enum & Formatting
The `Message` enum centralizes all translatable string identifiers across startup, updater, filetypes, generic actions, background tasks, and error handling. Each enum constant maps to a properties key and defines its expected argument count.

* `format(String... args)` validates argument length and returns a `FormattedMessage`.
* `FormattedMessage.getText()` delegates lookup to `LanguageController`.

Sources: `[src/main/java/com/heliosdecompiler/helios/Message.java:1-133]()`, `[src/main/resources/HeliosStandaloneLang.properties:1-56]()`

### Localization Subsystem Diagram
The diagram below maps user-facing localization keys (Natural Language Space) to the internal localization pipeline classes (Code Entity Space):

```mermaid
graph TD
    subgraph "Natural Language Space"
        L1["Preparing Environment Text"]
        L2["Decompilation Task Message"]
    end

    subgraph "Code Entity Space"
        M1["Message.STARTUP_PREPARING_ENVIRONMENT"] -->|Key lookup| LC["LanguageController.getLang"]
        M2["Message.TASK_DECOMPILE_FILE"] -->|Key lookup| LC
        LC --> RB["ResourceBundle HeliosStandaloneLang"]
        RB --> PR["HeliosStandaloneLang.properties"]
    end

    L1 -.-> M1
    L2 -.-> M2
```
Sources: `[src/main/java/com/heliosdecompiler/helios/Message.java:21-60]`, `[src/main/java/com/heliosdecompiler/helios/controller/LanguageController.java:26-42]`, `[src/main/resources/HeliosStandaloneLang.properties:17-50]()`

---

# Page: Updates & OS Integration

# Updates & Open Systems Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/main/java/com/heliosdecompiler/helios/controller/UpdateController.java](src/main/java/com/heliosdecompiler/helios/controller/UpdateController.java)
- [src/main/java/com/heliosdecompiler/helios/controller/ui/UserInterfaceController.java](src/main/java/com/heliosdecompiler/helios/controller/ui/UserInterfaceController.java)
- [src/main/java/com/heliosdecompiler/helios/controller/ui/impl/UnsupportedUIController.java](src/main/java/com/heliosdecompiler/helios/controller/ui/impl/UnsupportedUIController.java)
- [src/main/java/com/heliosdecompiler/helios/controller/ui/impl/WindowsUIController.java](src/main/java/com/heliosdecompiler/helios/controller/ui/impl/WindowsUIController.java)
- [src/main/java/com/heliosdecompiler/helios/utils/OSUtils.java](src/main/java/com/heliosdecompiler/helios/utils/OSUtils.java)

</details>



## Purpose & Scope
This section covers the application update pipeline, host operating system detection utilities, and native operating system UI integrations. Specifically, it details `[src/main/java/com/heliosdecompiler/helios/controller/UpdateController.java:41-174]()`, which coordinates CI release checks and binary downloads; `[src/main/java/com/heliosdecompiler/helios/utils/OSUtils.java:19-48]()`, which identifies the runtime environment; and the `[src/main/java/com/heliosdecompiler/helios/controller/ui/UserInterfaceController.java:19-23]()` abstraction layer along with its implementations `[src/main/java/com/heliosdecompiler/helios/controller/ui/impl/WindowsUIController.java:33-183]()` and `[src/main/java/com/heliosdecompiler/helios/controller/ui/impl/UnsupportedUIController.java:25-40]()`.

---

## 1. Update Management (`UpdateController`)

The `[src/main/java/com/heliosdecompiler/helios/controller/UpdateController.java:41-174]()` singleton controller manages remote version verification and automated artifact retrieval. It interfaces with a continuous integration (CI) server endpoint to query release metadata, parse JSON responses, compare semantic versions, and prompt users to download platform-specific executables or archives.

### Key Functions
- `getVersion()`: Reads the local `/VERSION` resource stream via `Class.getResource("/VERSION")`, returning a SemVer-compliant version string or defaulting to `"42.0.0"` [src/main/java/com/heliosdecompiler/helios/controller/UpdateController.java:55-66]().
- `getHeliosLocation()`: Resolves the absolute file path of the running application binary from the `ProtectionDomain` and `CodeSource` [src/main/java/com/heliosdecompiler/helios/controller/UpdateController.java:68-88]().
- `doUpdate()`: Queries the CI JSON API, parses release parameters (`CHANGELOG` and `RELEASE_VERSION`) from `hudson.plugins.release.SafeParametersAction`, compares the remote version against the local version using `com.github.zafarkhaja.semver.Version`, and triggers a download prompt via `MessageHandler` [src/main/java/com/heliosdecompiler/helios/controller/UpdateController.java:90-149]().

### Update Flow Diagram

```mermaid
graph TD
    A["UpdateController.doUpdate()"] --> B["HttpURLConnection (UPDATE_URL)"]
    B --> C["Gson Parse JSON Response"]
    C --> D["Extract RELEASE_VERSION & CHANGELOG"]
    D --> E{"latestVersion > thisVersion?"}
    E -- Yes --> F["MessageHandler.prompt()"]
    F --> G["OSUtils.getOS()"]
    G --> H{"Determine Platform Target"}
    H -- Windows --> I["DOWNLOAD_URL_WINDOWS (.exe)"]
    H -- macOS --> J["DOWNLOAD_URL_OSX (.dmg)"]
    H -- Other --> K["DOWNLOAD_URL (.jar)"]
    I & J & K --> L["MessageHandler.chooseFile().promptSave()"]
    L --> M["Download & Save Binary"]
```
*Sources: `[src/main/java/com/heliosdecompiler/helios/controller/UpdateController.java:41-174]()`*

---

## 2. Host Operating System Utilities (`OSUtils`)

The `[src/main/java/com/heliosdecompiler/helios/utils/OSUtils.java:19-48]()` utility class provides lightweight, static environment inspection by querying the `os.name` system property.

### `OS` Enumeration & Detection
The `OSUtils.getOS()` method normalizes the system property string to lower case and matches substrings against known operating systems:
- `WINDOWS`: Contains `"windows"`
- `MAC`: Contains `"mac"`
- `LINUX`: Contains `"linux"`
- `SUNOS`: Contains `"sunos"`
- `FREEBSD`: Contains `"freebsd"`
- `UNKNOWN`: Fallback for unrecognized platforms

Sources: `[src/main/java/com/heliosdecompiler/helios/utils/OSUtils.java:19-48]()`

---

## 3. OS-Specific UI Integration (`UserInterfaceController`)

To decouple platform-specific desktop integrations (such as file explorer shell extensions) from core application views, Helios uses the `[src/main/java/com/heliosdecompiler/helios/controller/ui/UserInterfaceController.java:19-23]()` interface.

### Implementations
- **`WindowsUIController`**: Injected on Windows hosts, this controller executes `reg` shell commands to modify `HKCU\Software\Classes\*\shell\helios`, registering an `"Open with Helios"` context menu option that launches the application with the `--open "%1"` argument [src/main/java/com/heliosdecompiler/helios/controller/ui/impl/WindowsUIController.java:33-96]().
- **`UnsupportedUIController`**: Acting as a fallback for non-Windows environments, this controller intercepts context menu registration requests and gracefully reports that the feature is Windows-only via the `MessageHandler` [src/main/java/com/heliosdecompiler/helios/controller/ui/impl/UnsupportedUIController.java:25-40]().

### UI Integration Architecture

```mermaid
graph TD
    A["UserInterfaceController"] --> B["WindowsUIController"]
    A --> C["UnsupportedUIController"]
    B --> D["OSUtils.getOS() == OS.WINDOWS"]
    D --> E["Runtime.getRuntime().exec('reg add...')"]
    E --> F["MessageHandler.handleMessage()"]
    C --> G["MessageHandler.handleMessage(Message.GENERIC_WINDOWS_ONLY)"]
```
*Sources: `[src/main/java/com/heliosdecompiler/helios/controller/ui/UserInterfaceController.java:19-23]()`, `[src/main/java/com/heliosdecompiler/helios/controller/ui/impl/WindowsUIController.java:33-96]()`, `[src/main/java/com/heliosdecompiler/helios/controller/ui/impl/UnsupportedUIController.java:25-40]()`*

---

# Page: Transformer Subsystem

# Transformer Subsystem

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/main/java/com/heliosdecompiler/helios/controller/transformers/BaseTransformerController.java](src/main/java/com/heliosdecompiler/helios/controller/transformers/BaseTransformerController.java)
- [src/main/java/com/heliosdecompiler/helios/controller/transformers/TransformerController.java](src/main/java/com/heliosdecompiler/helios/controller/transformers/TransformerController.java)
- [src/main/java/com/heliosdecompiler/helios/controller/transformers/TransformerType.java](src/main/java/com/heliosdecompiler/helios/controller/transformers/TransformerType.java)
- [src/main/java/com/heliosdecompiler/helios/controller/transformers/disassemblers/ProcyonDisassemblerController.java](src/main/java/com/heliosdecompiler/helios/controller/transformers/disassemblers/ProcyonDisassemblerController.java)
- [src/main/java/com/heliosdecompiler/helios/transformers/Transformer.java](src/main/java/com/heliosdecompiler/helios/transformers/Transformer.java)
- [src/main/java/com/heliosdecompiler/helios/transformers/compilers/JavaCompiler.java](src/main/java/com/heliosdecompiler/helios/transformers/compilers/JavaCompiler.java)

</details>



The transformer subsystem is responsible for coordinating external bytecode analysis and transformation tools—including decompilers, disassembler pipelines, assemblers, compilers, and format converters—and binding them to the Helios controller and GUI layers. 

For detailed technical implementations, refer to the child pages:
- [Transformer Controller Framework](#3.1)
- [Decompilers](#3.2)
- [Disassemblers & Assemblers](#3.3)
- [Android & Native Tooling](#3.4)

---

## Architecture Overview

The subsystem relies on `TransformerController` to register and maintain maps of available transformer classes categorized by `TransformerType` [src/main/java/com/heliosdecompiler/helios/controller/transformers/TransformerController.java:32-54] [src/main/java/com/heliosdecompiler/helios/controller/transformers/TransformerType.java:24-27]. Individual controller wrappers inherit from `BaseTransformerController`, which manages persistent tool settings via Apache Commons Configuration [src/main/java/com/heliosdecompiler/helios/controller/transformers/BaseTransformerController.java:28-110].

Title: Transformer Controller Hierarchy
```mermaid
graph TD
    TC["TransformerController"] --> TT["TransformerType"]
    TT --> |"DECOMPILER"| DTC["DecompilerController"]
    TT --> |"DISASSEMBLER"| DSC["DisassemblerController"]
    DTC --> CFR["CFRDecompilerController"]
    DTC --> FF["FernflowerDecompilerController"]
    DTC --> KDC["KrakatauDecompilerController"]
    DTC --> PDC["ProcyonDecompilerController"]
    DSC --> JDC["JavapDisassemblerController"]
    DSC --> KDSC["KrakatauDisassemblerController"]
    DSC --> PDSC["ProcyonDisassemblerController"]
```
Sources: `src/main/java/com/heliosdecompiler/helios/controller/transformers/TransformerController.java:32-54`, `src/main/java/com/heliosdecompiler/helios/controller/transformers/TransformerType.java:24-27`

---

## 3.1. Transformer Controller Framework

The transformer controller framework provides the abstract foundation for interacting with external translation tools. `BaseTransformerController` handles configuration serialization, default setting initialization, and validation hooks [src/main/java/com/heliosdecompiler/helios/controller/transformers/BaseTransformerController.java:28-110]. 

For details, see [Transformer Controller Framework](#3.1).

Sources: `src/main/java/com/heliosdecompiler/helios/controller/transformers/BaseTransformerController.java:28-110`

---

## 3.2. Decompilers

Decompilers translate Java bytecode back into readable high-level Java source code. Helios integrates multiple engines (CFR, Fernflower, Procyon, and Krakatau) wrapped by `DecompilerController` subclasses that expose configurable decompiler-specific options to the settings subsystem.

For details, see [Decompilers](#3.2).

Sources: `src/main/java/com/heliosdecompiler/helios/controller/transformers/TransformerController.java:32-54`

---

## 3.3. Disassemblers & Assemblers

Disassemblers and assemblers operate on low-level instructions, converting between bytecode and human-readable text representations. The subsystem also incorporates compilers such as `JavaCompiler` which uses internal javac tooling to compile source code strings into class byte arrays [src/main/java/com/heliosdecompiler/helios/transformers/compilers/JavaCompiler.java:28-80].

Title: Compiler Pipeline Flow
```mermaid
graph LR
    JC["JavaCompiler.compile()"] --> TMP["Files.createTempDirectory('javac')"]
    TMP --> WR["FileUtils.write()"]
    WR --> COM["com.sun.tools.javac.main.Main"]
    COM --> RES["FileUtils.readFileToByteArray()"]
```
Sources: `src/main/java/com/heliosdecompiler/helios/transformers/compilers/JavaCompiler.java:28-80`, `src/main/java/com/heliosdecompiler/helios/transformers/Transformer.java:31-151`

For details, see [Disassemblers & Assemblers](#3.3).

Sources: `src/main/java/com/heliosdecompiler/helios/transformers/compilers/JavaCompiler.java:28-80`, `src/main/java/com/heliosdecompiler/helios/controller/transformers/disassemblers/ProcyonDisassemblerController.java:6-20`

---

## 3.4. Android & Native Tooling

Android and native tooling integration handles non-standard bytecode formats such as DEX files, ARSC resources, and APK packages. This layer integrates Enjarify via an embedded Python runtime, APKTool for resource decoding, and external tool dependencies like `dex2jar` and `dx`.

For details, see [Android & Native Tooling](#3.4).

Sources: `src/main/java/com/heliosdecompiler/helios/controller/transformers/TransformerController.java:32-54`

---

# Page: Transformer Controller Framework

# Transformer Controller Framework

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/main/java/com/heliosdecompiler/helios/controller/addons/JarLauncher.java](src/main/java/com/heliosdecompiler/helios/controller/addons/JarLauncher.java)
- [src/main/java/com/heliosdecompiler/helios/controller/transformers/BaseTransformerController.java](src/main/java/com/heliosdecompiler/helios/controller/transformers/BaseTransformerController.java)
- [src/main/java/com/heliosdecompiler/helios/controller/transformers/TransformerController.java](src/main/java/com/heliosdecompiler/helios/controller/transformers/TransformerController.java)
- [src/main/java/com/heliosdecompiler/helios/controller/transformers/TransformerType.java](src/main/java/com/heliosdecompiler/helios/controller/transformers/TransformerType.java)
- [src/main/java/com/heliosdecompiler/helios/controller/transformers/disassemblers/ProcyonDisassemblerController.java](src/main/java/com/heliosdecompiler/helios/controller/transformers/disassemblers/ProcyonDisassemblerController.java)
- [src/main/java/com/heliosdecompiler/helios/transformers/TransformerSettings.java](src/main/java/com/heliosdecompiler/helios/transformers/TransformerSettings.java)

</details>



## Purpose and Scope
Section 3.1 details the foundational architectural framework responsible for managing transformation tools within the Helios standalone application. This subsystem abstracts and controls various bytecode transformation utilities—such as decompilers and disassemblers—through a unified Guice-managed controller hierarchy. It covers the core registry mechanics (`TransformerController`), category classification (`TransformerType`), base controller abstractions (`BaseTransformerController`), settings management, configuration persistence via Apache Commons Configuration, and integration with result/error handling workflows.

Sources:
- `src/main/java/com/heliosdecompiler/helios/controller/transformers/TransformerController.java:32-54`
- `src/main/java/com/heliosdecompiler/helios/controller/transformers/BaseTransformerController.java:28-110`
- `src/main/java/com/heliosdecompiler/helios/controller/transformers/TransformerType.java:24-56`

---

## Architecture and Class Hierarchy

The transformer framework relies on an inheritance structure anchored by `BaseTransformerController<SettingObject>` and governed globally by the singleton `TransformerController`. 

```mermaid
classDiagram
    direction TB
    class TransformerController {
        -ObservableMap transformerControllers
        +registerTransformerController(TransformerType, Class)
        +getTransformerControllers()
    }
    class TransformerType {
        +DECOMPILER TransformerType
        +DISASSEMBLER TransformerType
        -String internalName
        -String displayName
    }
    class BaseTransformerController {
        #Configuration configuration
        -List settings
        +registerSettings()
        +defaultSettings()
        +createSettings()
        +getSettingValue(Setting)
        +setSettingValue(Setting, T)
        +getConfiguration()
    }
    class DisassemblerController {
    }
    class ProcyonDisassemblerController {
        #registerSettings()
        #defaultSettings()
    }

    TransformerController --> TransformerType : "keys map to"
    TransformerController --> BaseTransformerController : "manages classes"
    BaseTransformerController <|-- DisassemblerController : "extends"
    DisassemblerController <|-- ProcyonDisassemblerController : "extends"
```

*Diagram 1: Code entity relationships bridging the conceptual transformer management layer to concrete controller implementations (`TransformerController`, `TransformerType`, `BaseTransformerController`, and `ProcyonDisassemblerController`).*

Sources:
- `src/main/java/com/heliosdecompiler/helios/controller/transformers/TransformerController.java:32-54`
- `src/main/java/com/heliosdecompiler/helios/controller/transformers/BaseTransformerController.java:28-110`
- `src/main/java/com/heliosdecompiler/helios/controller/transformers/TransformerType.java:24-56`
- `src/main/java/com/heliosdecompiler/helios/controller/transformers/disassemblers/ProcyonDisassemblerController.java:6-20`

---

## Transformer Classification and Registry

The system classifies transformers using the generic `TransformerType<T>` class [src/main/java/com/heliosdecompiler/helios/controller/transformers/TransformerType.java:24-56]. Pre-defined static instances distinguish between categories such as decompilers (`TransformerType.DECOMPILER`) and disassemblers (`TransformerType.DISASSEMBLER`).

The `TransformerController` [src/main/java/com/heliosdecompiler/helios/controller/transformers/TransformerController.java:32-54] acts as the central registry. Annotated with `@Singleton` for Google Guice injection, its constructor registers standard decompiler and disassembler controller classes into an observable hash map (`ObservableMap<TransformerType<?>, List<Class<?>>>`).

```mermaid
sequenceDiagram
    participant Guice as "Guice DI Container"
    participant TC as "TransformerController"
    participant TT as "TransformerType"
    
    Guice->>TC: "newInstance()"
    Note over TC: "Initialize observableHashMap"
    TC->>TT: "DECOMPILER / DISASSEMBLER"
    TC->>TC: "registerTransformerController(DECOMPILER, CFRDecompilerController.class)"
    TC->>TC: "registerTransformerController(DISASSEMBLER, ProcyonDisassemblerController.class)"
```

*Diagram 2: Registration sequence during `TransformerController` initialization.*

Sources:
- `src/main/java/com/heliosdecompiler/helios/controller/transformers/TransformerController.java:32-54`
- `src/main/java/com/heliosdecompiler/helios/controller/transformers/TransformerType.java:24-56`

---

## Settings Creation and Configuration Binding

Every concrete transformer controller extends `BaseTransformerController<SettingObject>` [src/main/java/com/heliosdecompiler/helios/controller/transformers/BaseTransformerController.java:28-110]. This abstract class standardizes parameter configuration, binding options to Apache Commons `XMLConfiguration`.

### Key Settings Mechanisms
- **Registration**: Subclasses implement `registerSettings()` to populate individual configuration parameters via `registerSetting(Class<SettingType> type, Setting<SettingType, SettingObject> setting)` [src/main/java/com/heliosdecompiler/helios/controller/transformers/BaseTransformerController.java:59-69]. Type safety is enforced, ensuring integer options explicitly utilize `IntegerSetting` [src/main/java/com/heliosdecompiler/helios/controller/transformers/BaseTransformerController.java:63-66].
- **Persistence & Retrieval**: Configuration values are read from or written to hierarchical XML configuration nodes scoped by transformer type and internal name (`transformerType.getInternalName() + "." + internalName`) [src/main/java/com/heliosdecompiler/helios/controller/transformers/BaseTransformerController.java:102-109].
- **Instantiation**: `createSettings()` instantiates the underlying transformer-specific native settings object (e.g., `DecompilerSettings`) through `defaultSettings()` and subsequently applies all registered settings configured by the user [src/main/java/com/heliosdecompiler/helios/controller/transformers/BaseTransformerController.java:75-81].

```mermaid
flowchart TD
    Start[Call createSettings] --> Default[Invoke defaultSettings]
    Default --> Loop[Iterate registered settings]
    Loop --> ReadConfig[Fetch value from XMLConfiguration]
    ReadConfig --> CheckNull{Is value null?}
    CheckNull -- Yes --> SetDefault[Assign default value & update config]
    CheckNull -- No --> Deserialize[Deserialize string value]
    SetDefault --> Apply[Apply to SettingObject]
    Deserialize --> Apply
    Apply --> More{More settings?}
    More -- Yes --> Loop
    More -- No --> Return[Return populated SettingObject]
```

*Diagram 3: Data flow for settings object generation and configuration binding.*

Sources:
- `src/main/java/com/heliosdecompiler/helios/controller/transformers/BaseTransformerController.java:28-110`

---

## Result and Error Handling Integration

Transformer controllers coordinate transformation pipelines that accept bytecode class structures (such as `ClassData`) and produce transformation outcomes (such as `TransformationResult`). 

Errors occurring during transformation execution are intercepted by controller wrappers and routed through the application's unified error handling systems (such as `ExceptionHandler`), ensuring that stack traces or failure messages are cleanly captured and surfaced to the UI or logs without destabilizing the application lifecycle.

Sources:
- `src/main/java/com/heliosdecompiler/helios/controller/transformers/BaseTransformerController.java:28-110`
- `src/main/java/com/heliosdecompiler/helios/controller/transformers/TransformerController.java:32-54`

---

# Page: Decompilers

# Decompilers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/main/java/com/heliosdecompiler/helios/controller/transformers/decompilers/CFRDecompilerController.java](src/main/java/com/heliosdecompiler/helios/controller/transformers/decompilers/CFRDecompilerController.java)
- [src/main/java/com/heliosdecompiler/helios/controller/transformers/decompilers/DecompilerController.java](src/main/java/com/heliosdecompiler/helios/controller/transformers/decompilers/DecompilerController.java)
- [src/main/java/com/heliosdecompiler/helios/controller/transformers/decompilers/FernflowerDecompilerController.java](src/main/java/com/heliosdecompiler/helios/controller/transformers/decompilers/FernflowerDecompilerController.java)
- [src/main/java/com/heliosdecompiler/helios/controller/transformers/decompilers/KrakatauDecompilerController.java](src/main/java/com/heliosdecompiler/helios/controller/transformers/decompilers/KrakatauDecompilerController.java)
- [src/main/java/com/heliosdecompiler/helios/controller/transformers/decompilers/ProcyonDecompilerController.java](src/main/java/com/heliosdecompiler/helios/controller/transformers/decompilers/ProcyonDecompilerController.java)

</details>



## Purpose and Scope
This page details the decompilation subsystem in Helios, anchored by the abstract `DecompilerController` class and its concrete implementations for CFR, Fernflower, Procyon, and Krakatau. It covers asynchronous task execution, classpath resolution, setting configurations, and integration with the underlying `transformerapi`.

---

## 1. DecompilerController Architecture
`DecompilerController<SettingObject>` is an abstract base class extending `BaseTransformerController<SettingObject>` [src/main/java/com/heliosdecompiler/helios/controller/transformers/decompilers/DecompilerController.java:37](). It orchestrates asynchronous decompilation jobs via `BackgroundTaskHelper` [src/main/java/com/heliosdecompiler/helios/controller/transformers/decompilers/DecompilerController.java:23,55](), resolves full classpaths from opened files [src/main/java/com/heliosdecompiler/helios/controller/transformers/decompilers/DecompilerController.java:100-120](), and bridges user interactions with backend decompiler implementations [src/main/java/com/heliosdecompiler/helios/controller/transformers/decompilers/DecompilerController.java:43]().

### Key Methods and Data Flow
- `decompile(OpenedFile file, String path, BiConsumer<Boolean, String> consumer)`: Submits a background task via `BackgroundTaskHelper` [src/main/java/com/heliosdecompiler/helios/controller/transformers/decompilers/DecompilerController.java:54-55](), invokes `preDecompile` [src/main/java/com/heliosdecompiler/helios/controller/transformers/decompilers/DecompilerController.java:57](), extracts class data [src/main/java/com/heliosdecompiler/helios/controller/transformers/decompilers/DecompilerController.java:61-62](), runs the decompiler with active settings and classpath [src/main/java/com/heliosdecompiler/helios/controller/transformers/decompilers/DecompilerController.java:64](), and passes results to the consumer [src/main/java/com/heliosdecompiler/helios/controller/transformers/decompilers/DecompilerController.java:71-82]().
- `getClasspath(OpenedFile thisFile)`: Gathers `ClassData` entries from both the current target file and all files managed by `PathController` to supply dependency context to the decompiler [src/main/java/com/heliosdecompiler/helios/controller/transformers/decompilers/DecompilerController.java:100-120]().

```mermaid
graph TD
    A["UserAction"] --> B["DecompilerController.decompile"]
    B --> C["BackgroundTaskHelper.submit"]
    C --> D["DecompilerController.preDecompile"]
    D --> E["ClassData.construct"]
    E --> F["Decompiler.decompile"]
    F --> G["TransformationResult"]
    G --> H["BiConsumer.accept"]

    subgraph "Code Entities"
        B
        C
        D
        E
        F
        G
        H
    end
```
*Sources: [src/main/java/com/heliosdecompiler/helios/controller/transformers/decompilers/DecompilerController.java:37-127]()*

---

## 2. Concrete Decompiler Implementations & Settings

### CFR Decompiler Controller
`CFRDecompilerController` manages the CFR decompiler integration using `CFRSettings` [src/main/java/com/heliosdecompiler/helios/controller/transformers/decompilers/CFRDecompilerController.java:33](). It registers numerous configuration toggles such as string buffering, lambdas, inner classes, and sugar options via raw settings [src/main/java/com/heliosdecompiler/helios/controller/transformers/decompilers/CFRDecompilerController.java:45-102]().

### Fernflower Decompiler Controller
`FernflowerDecompilerController` wraps Fernflower via `FernflowerSettings` [src/main/java/com/heliosdecompiler/helios/controller/transformers/decompilers/FernflowerDecompilerController.java:27](). It defines inner setting classes (`RawBooleanSetting` and `RawIntegerSetting`) that translate UI configurations into string parameters (`"1"` or `"0"`) consumed by Fernflower [src/main/java/com/heliosdecompiler/helios/controller/transformers/decompilers/FernflowerDecompilerController.java:71-94]().

### Procyon Decompiler Controller
`ProcyonDecompilerController` interfaces with Procyon using `DecompilerSettings` [src/main/java/com/heliosdecompiler/helios/controller/transformers/decompilers/ProcyonDecompilerController.java:28](). It maps configuration properties directly to `DecompilerSettings` mutators via method references (e.g., `DecompilerSettings::setShowSyntheticMembers`) [src/main/java/com/heliosdecompiler/helios/controller/transformers/decompilers/ProcyonDecompilerController.java:40-57,59-71]().

### Krakatau Decompiler Controller
`KrakatauDecompilerController` handles Krakatau, which requires an external Python 2 runtime [src/main/java/com/heliosdecompiler/helios/controller/transformers/decompilers/KrakatauDecompilerController.java:37](). It injects configuration and process controllers to verify Python availability during pre-decompilation checks and configure process creation [src/main/java/com/heliosdecompiler/helios/controller/transformers/decompilers/KrakatauDecompilerController.java:40-48,59-85]().

```mermaid
graph TD
    DC["DecompilerController"] --> CFR["CFRDecompilerController"]
    DC --> FF["FernflowerDecompilerController"]
    DC --> PR["ProcyonDecompilerController"]
    DC --> KR["KrakatauDecompilerController"]
    
    CFR --> CFRS["CFRSettings"]
    FF --> FFS["FernflowerSettings"]
    PR --> PRS["DecompilerSettings"]
    KR --> KRS["KrakatauDecompilerSettings"]

    subgraph "Controllers and Settings"
        DC
        CFR
        FF
        PR
        KR
        CFRS
        FFS
        PRS
        KRS
    end
```
*Sources: [src/main/java/com/heliosdecompiler/helios/controller/transformers/decompilers/DecompilerController.java:37](), [src/main/java/com/heliosdecompiler/helios/controller/transformers/decompilers/CFRDecompilerController.java:33](), [src/main/java/com/heliosdecompiler/helios/controller/transformers/decompilers/FernflowerDecompilerController.java:27](), [src/main/java/com/heliosdecompiler/helios/controller/transformers/decompilers/ProcyonDecompilerController.java:28](), [src/main/java/com/heliosdecompiler/helios/controller/transformers/decompilers/KrakatauDecompilerController.java:37]()*

---

# Page: Disassemblers & Assemblers

# Disassemblers & Assemblers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/main/java/com/heliosdecompiler/helios/controller/transformers/disassemblers/DisassemblerController.java](src/main/java/com/heliosdecompiler/helios/controller/transformers/disassemblers/DisassemblerController.java)
- [src/main/java/com/heliosdecompiler/helios/controller/transformers/disassemblers/JavapDisassemblerController.java](src/main/java/com/heliosdecompiler/helios/controller/transformers/disassemblers/JavapDisassemblerController.java)
- [src/main/java/com/heliosdecompiler/helios/controller/transformers/disassemblers/KrakatauDisassemblerController.java](src/main/java/com/heliosdecompiler/helios/controller/transformers/disassemblers/KrakatauDisassemblerController.java)
- [src/main/java/com/heliosdecompiler/helios/transformers/assemblers/Assembler.java](src/main/java/com/heliosdecompiler/helios/transformers/assemblers/Assembler.java)
- [src/main/java/com/heliosdecompiler/helios/transformers/assemblers/SmaliAssembler.java](src/main/java/com/heliosdecompiler/helios/transformers/assemblers/SmaliAssembler.java)
- [src/main/java/com/heliosdecompiler/helios/transformers/compilers/Compiler.java](src/main/java/com/heliosdecompiler/helios/transformers/compilers/Compiler.java)
- [src/main/java/com/heliosdecompiler/helios/transformers/converters/Converter.java](src/main/java/com/heliosdecompiler/helios/transformers/converters/Converter.java)
- [src/main/java/com/heliosdecompiler/helios/utils/APKTool.java](src/main/java/com/heliosdecompiler/helios/utils/APKTool.java)

</details>



This page covers the technical architecture and implementation details of the disassembler, assembler, compiler, and converter pipeline within Helios. It details how binary class bytes are transformed into human-readable bytecode or source listings via `DisassemblerController`, how concrete tools like `JavapDisassemblerController` and `KrakatauDisassemblerController` configure and invoke external or embedded engines, and how companion transformation primitives (`Assembler`, `Compiler`, `Converter`) manage reverse transformations.

---

## DisassemblerController Pipeline

The abstract class `DisassemblerController<SettingObject>` extends `BaseTransformerController<SettingObject>` to manage the end-to-end execution pipeline for disassembling class files [src/main/java/com/heliosdecompiler/helios/controller/transformers/disassemblers/DisassemblerController.java:35-43](). 

When a user triggers a disassembly action on an `OpenedFile` entry, `DisassemblerController.disassemble` schedules an asynchronous task via `BackgroundTaskHelper` [src/main/java/com/heliosdecompiler/helios/controller/transformers/disassemblers/DisassemblerController.java:49-50]().

### Pipeline Execution Flow
1. **Byte Extraction**: Raw class bytes are retrieved from the `OpenedFile` object for the specified internal path [src/main/java/com/heliosdecompiler/helios/controller/transformers/disassemblers/DisassemblerController.java:52]().
2. **Class Data Construction**: `ClassData.construct(data)` parses the raw binary into a structured internal representation [src/main/java/com/heliosdecompiler/helios/controller/transformers/disassemblers/DisassemblerController.java:53]().
3. **Disassembly Execution**: The underlying `Disassembler<SettingObject>` instance executes using settings produced by `createSettings()` [src/main/java/com/heliosdecompiler/helios/controller/transformers/disassemblers/DisassemblerController.java:55]().
4. **Result Resolution**: A `TransformationResult<String>` yields a map of internal class names to text outputs, or formats stdout/stderr error reports if the primary internal name is missing [src/main/java/com/heliosdecompiler/helios/controller/transformers/disassemblers/DisassemblerController.java:57-69]().

```mermaid
graph TD
    A["DisassemblerController.disassemble"] --> B["BackgroundTaskHelper.submit"]
    B --> C["OpenedFile.getContent"]
    C --> D["ClassData.construct"]
    D -->|Valid ClassData| E["Disassembler.disassemble"]
    E --> F["TransformationResult.getTransformationData"]
    F -->|Contains Internal Name| G["BiConsumer.accept(true, output)"]
    F -->|Missing Key| H["Format stdout/stderr Error"]
    H --> I["BiConsumer.accept(false, errorOutput)"]
    D -->|Null ClassData| J["BiConsumer.accept(false, invalidClassMsg)"]
```
*Figure 1: Disassembler Pipeline Architecture bridging controller tasks to transformer APIs.*

Sources: `src/main/java/com/heliosdecompiler/helios/controller/transformers/disassemblers/DisassemblerController.java`

---

## Javap Disassembler

`JavapDisassemblerController` wraps the standard JDK `javap` tool (via `StandardTransformers.Disassemblers.JAVAP`) [src/main/java/com/heliosdecompiler/helios/controller/transformers/disassemblers/JavapDisassemblerController.java:29-32](). It uses `com.sun.tools.javap.Options` as its setting object type.

### Settings Configuration
`registerSettings()` exposes multiple boolean toggles through inner `RawBooleanSetting` instances which directly mutate `Options` fields [src/main/java/com/heliosdecompiler/helios/controller/transformers/disassemblers/JavapDisassemblerController.java:36-78]:
* **verbose**: Sets `verbose`, `showDescriptors`, `showFlags`, and `showAllAttrs` [src/main/java/com/heliosdecompiler/helios/controller/transformers/disassemblers/JavapDisassemblerController.java:37-42]().
* **l**: Configures `showLineAndLocalVariableTables` [src/main/java/com/heliosdecompiler/helios/controller/transformers/disassemblers/JavapDisassemblerController.java:43-45]().
* **public / protected / package / private**: Modifies access options collections and bitmasks (`AccessFlags`) [src/main/java/com/heliosdecompiler/helios/controller/transformers/disassemblers/JavapDisassemblerController.java:46-64]().
* **c**: Toggles `showDisassembled` [src/main/java/com/heliosdecompiler/helios/controller/transformers/disassemblers/JavapDisassemblerController.java:65-67]().

Sources: `src/main/java/com/heliosdecompiler/helios/controller/transformers/disassemblers/JavapDisassemblerController.java`

---

## Krakatau Disassembler

`KrakatauDisassemblerController` integrates the Python-based Krakatau disassembler via `KrakatauDisassemblerSettings` [src/main/java/com/heliosdecompiler/helios/controller/transformers/disassemblers/KrakatauDisassemblerController.java:33]().

### Runtime Process Integration
Unlike pure Java disassemblers, Krakatau requires an external Python 2 runtime environment. `createSettings()` injects the configured Python executable path and a process launcher callback from `ProcessController` [src/main/java/com/heliosdecompiler/helios/controller/transformers/disassemblers/KrakatauDisassemblerController.java:56-61]():

```java
@Override
protected KrakatauDisassemblerSettings createSettings() {
    KrakatauDisassemblerSettings settings = new KrakatauDisassemblerSettings();
    settings.setPythonExecutable(new File(configuration.getString(Settings.PYTHON2_KEY)));
    settings.setProcessCreator(processController::launchProcess);
    return settings;
}
```

Sources: `src/main/java/com/heliosdecompiler/helios/controller/transformers/disassemblers/KrakatauDisassemblerController.java`

---

## Assemblers & Smali Assembler

The `Assembler` base class extends `Transformer` and provides registry mappings (`BY_ID`, `BY_NAME`) alongside the abstract `assemble(String name, String contents)` signature [src/main/java/com/heliosdecompiler/helios/transformers/assemblers/Assembler.java:30-77]().

### SmaliAssembler Workflow
`SmaliAssembler` handles Dalvik bytecode assembly operations [src/main/java/com/heliosdecompiler/helios/transformers/assemblers/SmaliAssembler.java:27](). It establishes an isolated temporary directory structure to translate Smali text files into executable class formats:
1. Creates temporary directories for smali sources, dex outputs, and jar unpacking steps [src/main/java/com/heliosdecompiler/helios/transformers/assemblers/SmaliAssembler.java:41-50]().
2. Writes source contents to `temp.smali` using UTF-8 encoding [src/main/java/com/heliosdecompiler/helios/transformers/assemblers/SmaliAssembler.java:51]().
3. Invokes underlying smali/conversion pipelines and reads compiled class bytes into an `Either<Result, byte[]>` right projection [src/main/java/com/heliosdecompiler/helios/transformers/assemblers/SmaliAssembler.java:83]().
4. Guarantees cleanup of temporary workspace artifacts within a `finally` block [src/main/java/com/heliosdecompiler/helios/transformers/assemblers/SmaliAssembler.java:89-96]().

```mermaid
graph TD
    A["SmaliAssembler.assemble"] --> B["Files.createTempDirectory"]
    B --> C["FileUtils.write temp.smali"]
    C --> D["Run Smali Assembler"]
    D --> E["Convert DEX to JAR"]
    E --> F["Unpack JAR & Locate Class File"]
    F --> G["FileUtils.readFileToByteArray"]
    G --> H["Either.right(byte[])"]
    
    subgraph "Cleanup"
        I["FileUtils.deleteQuietly tempDir"]
    end
    
    H --> I
```
*Figure 2: Smali assembly temporary file workspace lifecycle and cleanup flow.*

Sources: `src/main/java/com/heliosdecompiler/helios/transformers/assemblers/Assembler.java`, `src/main/java/com/heliosdecompiler/helios/transformers/assemblers/SmaliAssembler.java`

---

## Java Compiler & Converters

### Java Compiler
The `Compiler` base class registers internal compilers, notably `JavaCompiler`, allowing Helios to compile raw Java source text back into bytecode via `compile(String name, String contents)` [src/main/java/com/heliosdecompiler/helios/transformers/compilers/Compiler.java:27-78]().

### Converters
The `Converter` abstract class defines binary-to-binary or package format transformations [src/main/java/com/heliosdecompiler/helios/transformers/converters/Converter.java:28](). Four primary implementations exist:
* **ENJARIFY**: Invokes python2 with `-m enjarify.main` inside `Constants.ENJARIFY_DIR` [src/main/java/com/heliosdecompiler/helios/transformers/converters/Converter.java:30-50]().
* **DEX2JAR**: Delegates execution to `com.googlecode.dex2jar.tools.Dex2jarCmd` [src/main/java/com/heliosdecompiler/helios/transformers/converters/Converter.java:51-61]().
* **JAR2DEX**: Placeholder route intended for Android dx toolchains [src/main/java/com/heliosdecompiler/helios/transformers/converters/Converter.java:62-67]().
* **NONE**: No-op pass-through converter [src/main/java/com/heliosdecompiler/helios/transformers/converters/Converter.java:68-72]().

Sources: `src/main/java/com/heliosdecompiler/helios/transformers/compilers/Compiler.java`, `src/main/java/com/heliosdecompiler/helios/transformers/converters/Converter.java`

---

# Page: Android & Native Tooling

# Android & Native Tooling

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/main/java/com/heliosdecompiler/helios/Constants.java](src/main/java/com/heliosdecompiler/helios/Constants.java)
- [src/main/java/com/heliosdecompiler/helios/transformers/assemblers/SmaliAssembler.java](src/main/java/com/heliosdecompiler/helios/transformers/assemblers/SmaliAssembler.java)
- [src/main/java/com/heliosdecompiler/helios/utils/APKTool.java](src/main/java/com/heliosdecompiler/helios/utils/APKTool.java)
- [src/main/resources/LICENSES/enjarify.txt](src/main/resources/LICENSES/enjarify.txt)
- [src/main/resources/enjarify-82d72ee92730e858b6ec3615d6dc74c9331e56e8.zip](src/main/resources/enjarify-82d72ee92730e858b6ec3615d6dc74c9331e56e8.zip)

</details>



## Purpose and Scope

This section documents the Android and native tooling integration within Helios, covering the Dalvik executable (`.dex`) to Java archive (`.jar`) translation pipelines, bundled Python-based Enjarify integration, APK resource decoding via APKTool, and the Smali assembly subsystem.

Sources:
- `src/main/java/com/heliosdecompiler/helios/Constants.java` [src/main/java/com/heliosdecompiler/helios/Constants.java:1-39]()
- `src/main/java/com/heliosdecompiler/helios/utils/APKTool.java` [src/main/java/com/heliosdecompiler/helios/utils/APKTool.java:17-60]()
- `src/main/java/com/heliosdecompiler/helios/transformers/assemblers/SmaliAssembler.java` [src/main/java/com/heliosdecompiler/helios/transformers/assemblers/SmaliAssembler.java:27-100]()

---

## Enjarify Embedded Python Dex→Jar Pipeline

Helios bundles Google's Enjarify tool to translate Dalvik bytecode (`.dex`) into standard Java class archives (`.jar`) with high fidelity. 

### Constants and Directory Layout
The target Enjarify version and extraction locations are centrally defined in `Constants`:
- `ENJARIFY_VERSION`: Specifies the exact commit hash (`82d72ee92730e858b6ec3615d6dc74c9331e56e8`) [src/main/java/com/heliosdecompiler/helios/Constants.java:26-26]().
- `ENJARIFY_DIR`: Resolves to the local data directory under `.helios/enjarify/<version>` [src/main/java/com/heliosdecompiler/helios/Constants.java:31-32]().

The source archive `enjarify-82d72ee92730e858b6ec3615d6dc74c9331e56e8.zip` is bundled within the application resources [src/main/resources/enjarify-82d72ee92730e858b6ec3615d6dc74c9331e56e8.zip:1-3](). It includes Python modules such as `enjarify/__init__.py`, `enjarify/byteio.py`, and `enjarify/dalvik.py` [src/main/resources/enjarify-82d72ee92730e858b6ec3615d6dc74c9331e56e8.zip:31-42]().

### Python 2 Configuration Requirement
Because Enjarify relies on Python 2 syntax and standard libraries, the host environment must have a compatible Python 2 interpreter configured for the background processes to execute successfully.

```mermaid
graph TD
    A["Constants"] -->|Defines ENJARIFY_VERSION| B["ENJARIFY_DIR"]
    B -->|Extracts Zip| C["enjarify-82d72ee92730e858b6ec3615d6dc74c9331e56e8.zip"]
    C -->|Python 2 Runtime| D["enjarify/__init__.py"]
    D --> E["byteio.py"]
    D --> F["dalvik.py"]
```
Sources:
- `src/main/java/com/heliosdecompiler/helios/Constants.java` [src/main/java/com/heliosdecompiler/helios/Constants.java:22-39]()
- `src/main/resources/enjarify-82d72ee92730e858b6ec3615d6dc74c9331e56e8.zip` [src/main/resources/enjarify-82d72ee92730e858b6ec3615d6dc74c9331e56e8.zip:1-42]()

---

## APKTool Usage and Resource Decoding

The `APKTool` utility class provides integration hooks for decoding Android application packages (`.apk`) and extracting application resources [src/main/java/com/heliosdecompiler/helios/utils/APKTool.java:17-60]().

### Implementation Details
`APKTool` leverages `ApkDecoder` to handle resource parsing and manifest extraction:
- **Decoder Configuration**: `decoder.setDecodeSources((short) 0)` disables source decoding via APKTool, leaving dex processing to specialized converters [src/main/java/com/heliosdecompiler/helios/utils/APKTool.java:38-42]().
- **Exception Handling**: Captures specific failure modes including `OutDirExistsException`, `InFileNotFoundException`, `CantFindFrameworkResException`, and general `IOException` / `DirectoryException` [src/main/java/com/heliosdecompiler/helios/utils/APKTool.java:44-59]().

Sources:
- `src/main/java/com/heliosdecompiler/helios/utils/APKTool.java` [src/main/java/com/heliosdecompiler/helios/utils/APKTool.java:17-60]()

---

## Smali Assembler & Conversion Pipeline

`SmaliAssembler` handles the assembly of Smali text representations back into executable Dalvik bytecode and subsequently into Java class files [src/main/java/com/heliosdecompiler/helios/transformers/assemblers/SmaliAssembler.java:27-100]().

### Execution Flow
1. **Workspace Preparation**: Creates a temporary directory structure (`temp.smali`, `temp.dex`, `temp.jar`) [src/main/java/com/heliosdecompiler/helios/transformers/assemblers/SmaliAssembler.java:41-50]().
2. **File Writing**: Writes the input Smali string contents to disk [src/main/java/com/heliosdecompiler/helios/transformers/assemblers/SmaliAssembler.java:51-51]().
3. **Conversion Routing**: Inspects `Settings.APK_CONVERSION` to route the generated `.dex` file through either Enjarify or Dex2Jar converters [src/main/java/com/heliosdecompiler/helios/transformers/assemblers/SmaliAssembler.java:61-65]().
4. **Cleanup**: Ensures all temporary directories and files are purged in the `finally` block using `FileUtils.deleteQuietly` [src/main/java/com/heliosdecompiler/helios/transformers/assemblers/SmaliAssembler.java:89-96]().

```mermaid
graph TD
    A["SmaliAssembler.assemble"] -->|Creates Temp Dir| B["Files.createTempDirectory"]
    B -->|Writes Smali| C["temp.smali"]
    C -->|Smali Compiler| D["temp.dex"]
    D -->|Check Settings.APK_CONVERSION| E{"Converter Type"}
    E -->|Enjarify| F["enjarify/__init__.py"]
    E -->|Dex2Jar| G["dex2jar"]
    F --> H["temp.jar"]
    G --> H
    H --> I["Extract Class Bytecode"]
```
Sources:
- `src/main/java/com/heliosdecompiler/helios/transformers/assemblers/SmaliAssembler.java` [src/main/java/com/heliosdecompiler/helios/transformers/assemblers/SmaliAssembler.java:27-100]()

---

# Page: GUI Layer (JavaFX)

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

# Page: Main View & Nested Controllers

# Main View & Nested Controllers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/main/java/com/heliosdecompiler/helios/gui/controller/MenuBarController.java](src/main/java/com/heliosdecompiler/helios/gui/controller/MenuBarController.java)
- [src/main/java/com/heliosdecompiler/helios/gui/controller/PathEditorController.java](src/main/java/com/heliosdecompiler/helios/gui/controller/PathEditorController.java)
- [src/main/java/com/heliosdecompiler/helios/gui/controller/StatusBarController.java](src/main/java/com/heliosdecompiler/helios/gui/controller/StatusBarController.java)
- [src/main/java/com/heliosdecompiler/helios/gui/controller/TransformerSettingsController.java](src/main/java/com/heliosdecompiler/helios/gui/controller/TransformerSettingsController.java)
- [src/main/resources/views/menuBar.fxml](src/main/resources/views/menuBar.fxml)
- [src/main/resources/views/transformerSettings.fxml](src/main/resources/views/transformerSettings.fxml)

</details>



## Purpose and Scope

This page documents the main application window and its nested controller subsystem within the Helios standalone GUI. It covers how JavaFX views are bound to backend services via Google Guice using `GuiceFXMLLoader`, the architecture of nested controllers (`NestedController`), and specific view controllers such as `MenuBarController`, `StatusBarController`, `PathEditorController`, and `TransformerSettingsController`. 

---

## 1. Main Application Window & Controller Architecture

The primary JavaFX workspace is coordinated by `MainViewController` and broken down into self-contained modular components using the nested controller pattern. Views are defined in FXML resources and instantiated with dependency injection via the Guice integration layer (`GuiceFXMLLoader`).

Child controllers extend `NestedController<MainViewController>`, enabling them to maintain a reference to their parent container and communicate upstream when shortcuts or UI events occur [src/main/java/com/heliosdecompiler/helios/gui/controller/MenuBarController.java:41](), [src/main/java/com/heliosdecompiler/helios/gui/controller/StatusBarController.java:36]().

```mermaid
graph TD
    MainViewController["MainViewController"] --> MenuBar["MenuBarController"]
    MainViewController --> StatusBar["StatusBarController"]
    MainViewController --> FileTree["FileTreeController"]
    MainViewController --> Viewer["AllFilesViewerController"]
    MenuBar --> PathEditor["PathEditorController"]
    MenuBar --> TransformerSettings["TransformerSettingsController"]
    StatusBar --> BackgroundTasks["BackgroundTaskController"]

    classDef default fill:#fff,stroke:#000,stroke-width:1px;
```
*Figure 1: Nested Controller Hierarchy in Helios GUI.*

**Sources:**
- `src/main/java/com/heliosdecompiler/helios/gui/controller/MenuBarController.java:41-41`
- `src/main/java/com/heliosdecompiler/helios/gui/controller/StatusBarController.java:36-36`

---

## 2. Menu Bar and Global Shortcuts (`MenuBarController`)

The application menu bar is managed by `MenuBarController`, backed by `/views/menuBar.fxml` [src/main/resources/views/menuBar.fxml:7](). It registers global keyboard event filters on the primary `Stage` during initialization to handle standard shortcuts [src/main/java/com/heliosdecompiler/helios/gui/controller/MenuBarController.java:75-90]().

### Key Features and Event Handling

* **`Ctrl + O`**: Triggers `onOpen()`, opening a file chooser filtered for Java archives (`.jar`) and class files (`.class`), passing the selection to `OpenedFileController` [src/main/java/com/heliosdecompiler/helios/gui/controller/MenuBarController.java:76-79], [src/main/java/com/heliosdecompiler/helios/gui/controller/MenuBarController.java:144-158]().
* **`Ctrl + N`**: Triggers `onReset()`, prompting the user before clearing the workspace via `OpenedFileController`, `ProcessController`, and viewer tabs [src/main/java/com/heliosdecompiler/helios/gui/controller/MenuBarController.java:81-85], [src/main/java/com/heliosdecompiler/helios/gui/controller/MenuBarController.java:160-168]().
* **`F5`**: Reloads the current file tree hierarchy via `FileTreeController` [src/main/java/com/heliosdecompiler/helios/gui/controller/MenuBarController.java:86-90]().
* **Sub-Dialog Loading**: Pre-loads `pathEditor.fxml` and `transformerSettings.fxml` during initialization using `GuiceFXMLLoader` [src/main/java/com/heliosdecompiler/helios/gui/controller/MenuBarController.java:92-103]().

```mermaid
sequenceDiagram
    participant Stage as "Stage (Main)"
    participant MBC as "MenuBarController"
    participant OFC as "OpenedFileController"
    participant MH as "MessageHandler"

    Stage->>MBC: "Key Event (Ctrl+O)"
    activate MBC
    MBC->>MH: "chooseFile().withExtensionFilter(...)"
    MH-->>MBC: "File selected"
    MBC->>OFC: "openFile(selectedFile)"
    deactivate MBC
```
*Figure 2: File Open Data Flow through MenuBarController.*

**Sources:**
- `src/main/java/com/heliosdecompiler/helios/gui/controller/MenuBarController.java:41-174`
- `src/main/resources/views/menuBar.fxml:5-27`

---

## 3. Status Bar & System Monitoring (`StatusBarController`)

`StatusBarController` controls the status bar at the bottom of the main view, initialized via `StatusBar` [src/main/java/com/heliosdecompiler/helios/gui/controller/StatusBarController.java:36-39](). It aggregates background task metrics and monitors memory utilization.

### Background Task & Memory Polling
1. **Task Tracking**: Listens to `backgroundTaskHelper.visibleRunningInstances()` and updates the background task status label on the JavaFX application thread using `Platform.runLater` [src/main/java/com/heliosdecompiler/helios/gui/controller/StatusBarController.java:60-65]().
2. **Memory Monitor Thread**: Spawns a dedicated daemon thread running an infinite loop (sleeping 500ms intervals) that reads `Constants.USED_MEMORY` and `Constants.TOTAL_MEMORY`, updating the `ProgressBar` element and its tooltip [src/main/java/com/heliosdecompiler/helios/gui/controller/StatusBarController.java:67-80]().
3. **Task View Integration**: Loads `backgroundTasks.fxml` lazily so clicking the background label displays active process details via `BackgroundTaskController` [src/main/java/com/heliosdecompiler/helios/gui/controller/StatusBarController.java:82-92]().

**Sources:**
- `src/main/java/com/heliosdecompiler/helios/gui/controller/StatusBarController.java:36-93`

---

## 4. Path and Environment Configuration (`PathEditorController`)

The `PathEditorController` manages custom search paths used by decompilers and disassembly pipelines (`Settings.PATH_KEY`) [src/main/java/com/heliosdecompiler/helios/gui/controller/PathEditorController.java:41-65]().

* **Cell Editing**: Uses `TextFieldListCell` to allow inline editing of path entries in a `ListView` [src/main/java/com/heliosdecompiler/helios/gui/controller/PathEditorController.java:63]().
* **Stage Lifecycle**: Intercepts close requests (`stage.setOnCloseRequest`), cleans up empty/null entries, commits the updated path list to the Apache Commons `Configuration` object, fires a `PathUpdatedEvent` onto the `EventBus`, and triggers a reload on `PathController` [src/main/java/com/heliosdecompiler/helios/gui/controller/PathEditorController.java:69-76]().
* **File Chooser Integration**: Delegates single-file selection to `JavaFXFileChooserView` when browsing for path entries [src/main/java/com/heliosdecompiler/helios/gui/controller/PathEditorController.java:125-141]().

**Sources:**
- `src/main/java/com/heliosdecompiler/helios/gui/controller/PathEditorController.java:41-183`

---

## 5. Transformer Settings Subsystem (`TransformerSettingsController`)

Managed by `/views/transformerSettings.fxml`, `TransformerSettingsController` builds a dynamic configuration interface grouped by transformer types (`TransformerController`) [src/main/java/com/heliosdecompiler/helios/gui/controller/TransformerSettingsController.java:43-91](), [src/main/resources/views/transformerSettings.fxml:5-36]().

### Dynamic Setting Node Mapping
The controller maps setting value classes to specialized JavaFX UI controls using a `ConfigurationNode` factory strategy [src/main/java/com/heliosdecompiler/helios/gui/controller/TransformerSettingsController.java:63]():

| Setting Value Type | JavaFX Control | Behavior / Binding |
| :--- | :--- | :--- |
| `String.class` | `TextArea` | Updates configuration string value on text property change [src/main/java/com/heliosdecompiler/helios/gui/controller/TransformerSettingsController.java:93-102](). |
| `Boolean.class` | `CheckBox` | Binds selected property directly to controller setting [src/main/java/com/heliosdecompiler/helios/gui/controller/TransformerSettingsController.java:103-113](). |
| `Integer.class` | `Spinner<Integer>` | Instantiates `SpinnerValueFactory.IntegerSpinnerValueFactory` with min, max, start, and step parameters [src/main/java/com/heliosdecompiler/helios/gui/controller/TransformerSettingsController.java:114-126](). |
| `Troolean.class` | `ComboBox<String>` | Populates values ("Neither", "True", "False") and parses selections back to `Troolean` [src/main/java/com/heliosdecompiler/helios/gui/controller/TransformerSettingsController.java:128-140](). |

**Sources:**
- `src/main/java/com/heliosdecompiler/helios/gui/controller/TransformerSettingsController.java:43-141`
- `src/main/resources/views/transformerSettings.fxml:1-36`

---

# Page: File Tree Navigation

# FileTree Navigation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/main/java/com/heliosdecompiler/helios/gui/controller/FileTreeController.java](src/main/java/com/heliosdecompiler/helios/gui/controller/FileTreeController.java)
- [src/main/java/com/heliosdecompiler/helios/gui/controller/tree/DefaultTreeCell.java](src/main/java/com/heliosdecompiler/helios/gui/controller/tree/DefaultTreeCell.java)
- [src/main/java/com/heliosdecompiler/helios/gui/controller/tree/TreeCellFactory.java](src/main/java/com/heliosdecompiler/helios/gui/controller/tree/TreeCellFactory.java)
- [src/main/resources/res/icon.png](src/main/resources/res/icon.png)

</details>



## Purpose and Scope
This page documents the file tree navigation subsystem of the Helios standalone application, centered around `FileTreeController` [src/main/java/com/heliosdecompiler/helios/gui/controller/FileTreeController.java:52-436] and its supporting classes (`DefaultTreeCell` [src/main/java/com/heliosdecompiler/helios/gui/controller/tree/DefaultTreeCell.java:33-121] and `TreeCellFactory` [src/main/java/com/heliosdecompiler/helios/gui/controller/tree/TreeCellFactory.java:26-42]). This subsystem provides hierarchical workspace visualization, incremental search with on-screen tooltips, custom cell rendering, context-menu-driven JAR exports, and keyboard/mouse interaction handling for opened files and archives.

---

## 1. Subsystem Architecture & Component Mapping

The file tree navigation layer bridges the backend workspace model (`OpenedFile`, `TreeNode`) with the JavaFX user interface (`TreeView`, `TreeItem`, custom cells). 

```mermaid
graph TD
    subgraph "Natural Language Space"
      A["File Tree View"] --> B["Custom Tree Cells"]
      B --> C["Export Context Menu"]
      A --> D["Incremental Search"]
    end

    subgraph "Code Entity Space"
      E["FileTreeController"] --> F["TreeView<TreeNode> root"]
      E --> G["TreeCellFactory<TreeNode>"]
      G --> H["DefaultTreeCell<T>"]
      H --> I["updateDisplay(T item, boolean empty)"]
      E --> J["BackgroundTaskHelper"]
    end

    A -.-> E
    B -.-> H
    C -.-> E
    D -.-> E
```
*Sources: `src/main/java/com/heliosdecompiler/helios/gui/controller/FileTreeController.java:52-121`, `src/main/java/com/heliosdecompiler/helios/gui/controller/tree/DefaultTreeCell.java:33-120`, `src/main/java/com/heliosdecompiler/helios/gui/controller/tree/TreeCellFactory.java:26-42`*

### Key Classes
* **`FileTreeController`**: Extends `NestedController<MainViewController>` [src/main/java/com/heliosdecompiler/helios/gui/controller/FileTreeController.java:52]. Manages the main `TreeView` component (`root`), event handlers for key releases/presses, and root-level export actions.
* **`TreeCellFactory`**: Implements `Callback<TreeView<T>, TreeCell<T>>` [src/main/java/com/heliosdecompiler/helios/gui/controller/tree/TreeCellFactory.java:26] to instantiate custom cells with context menu support.
* **`DefaultTreeCell`**: Extends JavaFX `TreeCell<T>` [src/main/java/com/heliosdecompiler/helios/gui/controller/tree/DefaultTreeCell.java:33]. Handles complex graphic and node binding via `HBox` synchronization and weak listeners.

---

## 2. Tree Cell Rendering and Context Menus

The `FileTreeController` sets up a cell factory on initialization that intercepts nodes and injects custom context menus for root-level items (such as opened archives or jars) [src/main/java/com/heliosdecompiler/helios/gui/controller/FileTreeController.java:73-121].

```mermaid
graph TD
    Z["TreeView.setCellFactory"] --> Y["TreeCellFactory.call"]
    Y --> X["DefaultTreeCell constructor"]
    X --> W["DefaultTreeCell.updateItem"]
    W --> V["DefaultTreeCell.updateDisplay"]
    V --> U{"Has Graphic or Node?"}
    U -- Yes --> T["Wrap in HBox and setGraphic"]
    U -- No --> S["Set Text and Graphic directly"]
    W --> R{"Context Menu Function Present?"}
    R -- Yes --> Q["setContextMenu(contextMenuFunction.apply)"]
```
*Sources: `src/main/java/com/heliosdecompiler/helios/gui/controller/FileTreeController.java:73-121`, `src/main/java/com/heliosdecompiler/helios/gui/controller/tree/DefaultTreeCell.java:33-120`, `src/main/java/com/heliosdecompiler/helios/gui/controller/tree/TreeCellFactory.java:26-42`*

### Export Functionality
When a root node is right-clicked, an "Export" menu item is available [src/main/java/com/heliosdecompiler/helios/gui/controller/FileTreeController.java:78-81]. Selecting this triggers a file chooser dialog via `MessageHandler.chooseFile()` [src/main/java/com/heliosdecompiler/helios/gui/controller/FileTreeController.java:83-87], extracts the contents map from the underlying `OpenedFile` [src/main/java/com/heliosdecompiler/helios/gui/controller/FileTreeController.java:89-91], and packages them asynchronously using `BackgroundTaskHelper` into a standard ZIP/JAR output stream [src/main/java/com/heliosdecompiler/helios/gui/controller/FileTreeController.java:93-114].

*Sources: `src/main/java/com/heliosdecompiler/helios/gui/controller/FileTreeController.java:52-121`, `src/main/java/com/heliosdecompiler/helios/gui/controller/tree/DefaultTreeCell.java:33-121`*

---

## 3. Incremental Search and Keyboard Navigation

`FileTreeController` implements custom keyboard event interception on the `TreeView` component to support quick searching and keyboard expansion [src/main/java/com/heliosdecompiler/helios/gui/controller/FileTreeController.java:123-166].

* **Enter Key Handling**: Inspects the selected `TreeItem<TreeNode>`. If the item contains children, it toggles its expansion state; otherwise, it invokes `getParentController().getAllFilesViewerController().handleClick(selected.getValue())` [src/main/java/com/heliosdecompiler/helios/gui/controller/FileTreeController.java:124-133].
* **Incremental Search Tooltip**: Tracks user input when the tree view is focused, presenting a live search popup anchored to the view coordinates via `Tooltip` and window bounds listeners [src/main/java/com/heliosdecompiler/helios/gui/controller/FileTreeController.java:137-154]. Up and down arrow navigation allows cycling through search matches [src/main/java/com/heliosdecompiler/helios/gui/controller/FileTreeController.java:156-165].

*Sources: `src/main/java/com/heliosdecompiler/helios/gui/controller/FileTreeController.java:123-166`*

---

# Page: Editor Views

# Editor Views

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/main/java/com/heliosdecompiler/helios/controller/files/OpenedFile.java](src/main/java/com/heliosdecompiler/helios/controller/files/OpenedFile.java)
- [src/main/java/com/heliosdecompiler/helios/gui/controller/AllFilesViewerController.java](src/main/java/com/heliosdecompiler/helios/gui/controller/AllFilesViewerController.java)
- [src/main/java/com/heliosdecompiler/helios/gui/controller/editors/DisassemblerViewFactory.java](src/main/java/com/heliosdecompiler/helios/gui/controller/editors/DisassemblerViewFactory.java)
- [src/main/java/com/heliosdecompiler/helios/gui/controller/editors/EditorController.java](src/main/java/com/heliosdecompiler/helios/gui/controller/editors/EditorController.java)
- [src/main/java/com/heliosdecompiler/helios/gui/view/editors/DecompilerView.java](src/main/java/com/heliosdecompiler/helios/gui/view/editors/DecompilerView.java)
- [src/main/java/com/heliosdecompiler/helios/gui/view/editors/DisassemblerView.java](src/main/java/com/heliosdecompiler/helios/gui/view/editors/DisassemblerView.java)
- [src/main/java/com/heliosdecompiler/helios/gui/view/editors/EditorView.java](src/main/java/com/heliosdecompiler/helios/gui/view/editors/EditorView.java)
- [src/main/java/com/heliosdecompiler/helios/gui/view/editors/HexEditorView.java](src/main/java/com/heliosdecompiler/helios/gui/view/editors/HexEditorView.java)
- [src/main/java/com/heliosdecompiler/helios/gui/view/editors/TextView.java](src/main/java/com/heliosdecompiler/helios/gui/view/editors/TextView.java)
- [src/main/resources/java-keywords.css](src/main/resources/java-keywords.css)

</details>



This section details the GUI editor subsystem in Helios, responsible for rendering decompiled code, disassemblies, raw text, and binary hex streams inside tabbed panes. It covers the abstract `EditorView` contract, concrete implementations like `DecompilerView` and `DisassemblerView` featuring syntax highlighting and zoom controls, simple text/hex editors, Guice-managed factories, and tab management via `AllFilesViewerController`.

---

## 1. The `EditorView` Abstract Contract

All file viewers and editors in Helios extend the abstract `EditorView` base class [src/main/java/com/heliosdecompiler/helios/gui/view/editors/EditorView.java:25-46](). This contract standardizes how underlying JavaFX nodes are instantiated, annotated with metadata, and saved back to an opened file model.

Key methods defined in `EditorView`:
* `createView(OpenedFile file, String path)`: A `final` template method that invokes `createView0(file, path)` and decorates the resulting JavaFX `Node` properties with references to `editor`, `file`, and `path` [src/main/java/com/heliosdecompiler/helios/gui/view/editors/EditorView.java:27-33]().
* `createView0(OpenedFile file, String path)`: Abstract hook implemented by subclasses to build the specific UI control [src/main/java/com/heliosdecompiler/helios/gui/view/editors/EditorView.java:35]().
* `canSave()`: Indicates whether the view supports persistence back to the file model (defaults to `true`) [src/main/java/com/heliosdecompiler/helios/gui/view/editors/EditorView.java:37-39]().
* `save(Node node)`: Asynchronously serializes the node content into a `byte[]` wrapped in a `CompletableFuture` [src/main/java/com/heliosdecompiler/helios/gui/view/editors/EditorView.java:41-43]().
* `getDisplayName()`: Returns the string title for tab headers and context menus [src/main/java/com/heliosdecompiler/helios/gui/view/editors/EditorView.java:45]().

```mermaid
classDiagram
    class EditorView {
        <<abstract>>
        +final Node createView(OpenedFile file, String path)
        #abstract Node createView0(OpenedFile file, String path)
        +boolean canSave()
        +CompletableFuture_byte_ save(Node node)
        +String getDisplayName()
    }
    class DecompilerView {
        -DecompilerController controller
        #Node createView0(OpenedFile file, String path)
        +String getDisplayName()
    }
    class DisassemblerView {
        -DisassemblerController controller
        #Node createView0(OpenedFile file, String path)
        +boolean canSave()
        +CompletableFuture_byte_ save(Node node)
    }
    class TextView {
        #Node createView0(OpenedFile file, String path)
        +CompletableFuture_byte_ save(Node node)
        +String getDisplayName()
    }
    class HexEditorView {
        #Node createView0(OpenedFile file, String path)
        +CompletableFuture_byte_ save(Node node)
        +String getDisplayName()
    }
    EditorView <|-- DecompilerView
    EditorView <|-- DisassemblerView
    EditorView <|-- TextView
    EditorView <|-- HexEditorView
```

Sources: `src/main/java/com/heliosdecompiler/helios/gui/view/editors/EditorView.java`

---

## 2. Decompiler and Disassembler Views

### `DecompilerView`
`DecompilerView` renders decompiled source code using RichTextFX's `CodeArea` wrapped in a `VirtualizedScrollPane` [src/main/java/com/heliosdecompiler/helios/gui/view/editors/DecompilerView.java:39-105](). 
* **Syntax Highlighting**: Uses regex patterns loaded via `java-keywords.css` (`/java-keywords.css`) to colorize keywords, braces, strings, and comments asynchronously on a single-thread executor [src/main/java/com/heliosdecompiler/helios/gui/view/editors/DecompilerView.java:63-123, src/main/resources/java-keywords.css:1-46]().
* **Zooming**: Filters scroll events (`ScrollEvent.SCROLL`) combined with the shortcut key down state to dynamically increase or decrease the font size using CSS style properties (`-fx-font-size`) [src/main/java/com/heliosdecompiler/helios/gui/view/editors/DecompilerView.java:80-95]().
* **Decompilation Pipeline**: Triggers `DecompilerController.decompile(...)` asynchronously and updates the `CodeArea` text via `Platform.runLater(...)` [src/main/java/com/heliosdecompiler/helios/gui/view/editors/DecompilerView.java:97-102]().

### `DisassemblerView`
`DisassemblerView` mirrors `DecompilerView` but interfaces with `DisassemblerController` implementations [src/main/java/com/heliosdecompiler/helios/gui/view/editors/DisassemblerView.java:58-73](). 
* **Assembling & Saving**: If the underlying controller is a `KrakatauDisassemblerController`, the view enables saving/assembling. Right-clicking opens a context menu with an "Assemble" action that passes the modified text to the Krakatau assembler via `StandardTransformers.Assemblers.KRAKATAU.assemble(...)` [src/main/java/com/heliosdecompiler/helios/gui/view/editors/DisassemblerView.java:84-121, 127-152]().
* **Error Handling**: Captures `KrakatauException` instances to display stdout/stderr logs through the `MessageHandler` [src/main/java/com/heliosdecompiler/helios/gui/view/editors/DisassemblerView.java:134-142]().

Sources: `src/main/java/com/heliosdecompiler/helios/gui/view/editors/DecompilerView.java`, `src/main/java/com/heliosdecompiler/helios/gui/view/editors/DisassemblerView.java`, `src/main/resources/java-keywords.css`

---

## 3. Text and Hex Editors

### `TextView`
`TextView` provides a standard JavaFX `TextArea` for viewing and editing raw text files with UTF-8 encoding [src/main/java/com/heliosdecompiler/helios/gui/view/editors/TextView.java:29-86](). It supports zooming via shortcut scrolling and includes a context menu option to save changes back to the `OpenedFile` buffer [src/main/java/com/heliosdecompiler/helios/gui/view/editors/TextView.java:38-69]().

### `HexEditorView`
`HexEditorView` embeds a `HexArea` component from the `helios-hexeditor` library [src/main/java/com/heliosdecompiler/helios/gui/view/editors/HexEditorView.java:20,27-48](). It initializes the component with `file.getContent(path)` and supports serialization back to byte arrays through its save handler [src/main/java/com/heliosdecompiler/helios/gui/view/editors/HexEditorView.java:31,50-56]().

Sources: `src/main/java/com/heliosdecompiler/helios/gui/view/editors/TextView.java`, `src/main/java/com/heliosdecompiler/helios/gui/view/editors/HexEditorView.java`

---

## 4. Editor Registration and Factories

Editor instances and controllers are bound and instantiated via Google Guice inside `EditorController` [src/main/java/com/heliosdecompiler/helios/gui/controller/editors/EditorController.java:37-54](). 

* `EditorController` maintains a `LinkedHashMap` of registered editors keyed by their display names [src/main/java/com/heliosdecompiler/helios/gui/controller/editors/EditorController.java:40]().
* Decompiler views are instantiated directly wrapping Guice-injected controller instances (`CFRDecompilerController`, `ProcyonDecompilerController`, `FernflowerDecompilerController`, `KrakatauDecompilerController`) [src/main/java/com/heliosdecompiler/helios/gui/controller/editors/EditorController.java:47-50]().
* Disassembler views are created using `DisassemblerViewFactory` (an AssistedInject factory) for `KrakatauDisassemblerController`, `JavapDisassemblerController`, and `ProcyonDisassemblerController` [src/main/java/com/heliosdecompiler/helios/gui/controller/editors/EditorController.java:44,51-53, src/main/java/com/heliosdecompiler/helios/gui/controller/editors/DisassemblerViewFactory.java:23-27]().

```mermaid
graph TD
    GuiceInjector["Injector"] -->|Instantiates| EditorController
    EditorController -->|Registers| Hex[StandardEditors.HEX]
    EditorController -->|Registers| Text[StandardEditors.TEXT]
    EditorController -->|Wraps| CFRDecompilerController --> CFRView[DecompilerView]
    EditorController -->|Uses Factory| DisassemblerViewFactory --> KrakatauDisassemblerController --> DisasmView[DisassemblerView]
    
    subgraph "Editor Registration Flow"
        GuiceInjector
        EditorController
        Hex
        Text
        CFRDecompilerController
        CFRView
        DisassemblerViewFactory
        KrakatauDisassemblerController
        DisasmView
    end
```

Sources: `src/main/java/com/heliosdecompiler/helios/gui/controller/editors/EditorController.java`, `src/main/java/com/heliosdecompiler/helios/gui/controller/editors/DisassemblerViewFactory.java`

---

## 5. File Tabs and `AllFilesViewerController`

`AllFilesViewerController` manages the top-level tab pane where each opened file leaf node gets its own workspace tab (`/views/fileViewer.fxml`) [src/main/java/com/heliosdecompiler/helios/gui/controller/AllFilesViewerController.java:44-48, 157]().

* **Double-Click Handling**: When a user clicks a leaf node in the file tree (`handleClick`), `AllFilesViewerController` checks if a tab already exists for that file path. If not, it constructs a new tab with a `TabPane` container and loads a default editor (such as `HexEditorView`) [src/main/java/com/heliosdecompiler/helios/gui/controller/AllFilesViewerController.java:114-171, src/main/java/com/heliosdecompiler/helios/controller/files/OpenedFile.java:36-39]().
* **Keyboard Shortcuts**:
  * `Cmd + T`: Opens a context menu at the mouse pointer listing all registered `EditorView` types, allowing users to open alternative views of the current file in a new tab [src/main/java/com/heliosdecompiler/helios/gui/controller/AllFilesViewerController.java:65-72, 95-112]().
  * `Cmd + W`: Closes the current active editor tab or file tab depending on `Shift` modifier state [src/main/java/com/heliosdecompiler/helios/gui/controller/AllFilesViewerController.java:73-92]().

```mermaid
sequenceDiagram
    participant Tree as FileTreeController
    participant Controller as AllFilesViewerController
    participant OpenedFile as OpenedFile
    participant Loader as GuiceFXMLLoader

    Tree->>Controller: handleClick(TreeNode value)
    Controller->>OpenedFile: testFlag(OpenedFile.IS_LEAF)
    Controller->>Loader: load(fileViewer.fxml)
    Loader-->>Controller: TabPane
    Controller->>Controller: constructFileTab(TreeNode node)
    Controller->>Controller: openNewEditor(Tab, defaultTransformer)
```

Sources: `src/main/java/com/heliosdecompiler/helios/gui/controller/AllFilesViewerController.java`, `src/main/java/com/heliosdecompiler/helios/controller/files/OpenedFile.java`

---

# Page: Dialogs, Messaging & Error Reporting

# Dialogs, Messaging & Error Reporting

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/main/java/com/heliosdecompiler/helios/gui/controller/JavaFXMessageHandler.java](src/main/java/com/heliosdecompiler/helios/gui/controller/JavaFXMessageHandler.java)
- [src/main/java/com/heliosdecompiler/helios/gui/view/ExceptionPopupView.java](src/main/java/com/heliosdecompiler/helios/gui/view/ExceptionPopupView.java)
- [src/main/java/com/heliosdecompiler/helios/gui/view/LongMessagePopupView.java](src/main/java/com/heliosdecompiler/helios/gui/view/LongMessagePopupView.java)
- [src/main/java/com/heliosdecompiler/helios/handler/ExceptionHandler.java](src/main/java/com/heliosdecompiler/helios/handler/ExceptionHandler.java)
- [src/main/java/com/heliosdecompiler/helios/ui/MessageHandler.java](src/main/java/com/heliosdecompiler/helios/ui/MessageHandler.java)
- [src/main/java/com/heliosdecompiler/helios/ui/views/file/FileChooserView.java](src/main/java/com/heliosdecompiler/helios/ui/views/file/FileChooserView.java)
- [src/main/java/com/heliosdecompiler/helios/ui/views/file/FileFilter.java](src/main/java/com/heliosdecompiler/helios/ui/views/file/FileFilter.java)

</details>



This page documents section 4.4 of the Helios standalone application wiki, focusing on the messaging abstraction layer, JavaFX-specific dialog implementations, file dialog wrappers, popup views, and global exception handling routines.

## Overview & Scope

The messaging and error reporting subsystem decouples UI notification logic from core business logic through the `MessageHandler` interface [src/main/java/com/heliosdecompiler/helios/ui/MessageHandler.java](). Concrete presentation details are handled by `JavaFXMessageHandler` [src/main/java/com/heliosdecompiler/helios/gui/controller/JavaFXMessageHandler.java](), which integrates with JavaFX stages, alert views, file choosers, and global exception handlers.

```
+------------------------------------------------------------+
|                     MessageHandler                         |
|  - handleLongMessage()                                     |
|  - handleException()                                       |
|  - handleError()                                           |
|  - handleMessage()                                         |
|  - prompt()                                                |
|  - chooseFile()                                            |
+------------------------------------------------------------+
                              ^
                              | implements
+------------------------------------------------------------+
|                  JavaFXMessageHandler                      |
|  - Guice @Singleton                                        |
|  - Registers global ExceptionHandler consumers             |
|  - Dispatches JavaFX Alert, ErrorPopupView, etc.           |
+------------------------------------------------------------+
```

Sources: [src/main/java/com/heliosdecompiler/helios/ui/MessageHandler.java](), [src/main/java/com/heliosdecompiler/helios/gui/controller/JavaFXMessageHandler.java]()

## The `MessageHandler` Abstraction

`MessageHandler` is an interface defining contracts for user notifications, long-running text output, prompts, exceptions, and file open/save dialogs [src/main/java/com/heliosdecompiler/helios/ui/MessageHandler.java:25-45]().

| Method Signature | Role |
| ---------------- | ---- |
| `CompletableFuture<Void> handleLongMessage(Message shortMessage, String longMessage)` | Displays an extended text block or log in a scrollable popup. |
| `void handleException(Message.FormattedMessage message, Throwable exception)` | Presents caught exceptions with stack traces. |
| `void handleError(Message.FormattedMessage message, Runnable after)` | Shows an error alert, optionally executing a callback runnable after dismissal. |
| `void handleMessage(Message.FormattedMessage message, Runnable after)` | Displays an informational message, executing a callback runnable if specified. |
| `void prompt(Message.FormattedMessage format, Consumer<Boolean> result)` | Displays a confirmation or boolean prompt to the user. |
| `FileChooserView chooseFile()` | Returns a platform-agnostic file chooser configuration builder. |

Sources: [src/main/java/com/heliosdecompiler/helios/ui/MessageHandler.java:25-45]()

## JavaFX Message Handler Implementation

`JavaFXMessageHandler` is a Guice `@Singleton` class that implements `MessageHandler` [src/main/java/com/heliosdecompiler/helios/gui/controller/JavaFXMessageHandler.java:37-38]() and injects the primary application `Stage` [src/main/java/com/heliosdecompiler/helios/gui/controller/JavaFXMessageHandler.java:40-42]().

Upon initialization (`@FXML initialize`), it registers an error consumer with `ExceptionHandler` [src/main/java/com/heliosdecompiler/helios/gui/controller/JavaFXMessageHandler.java:45-55](). When uncaught or delegated exceptions occur, they are formatted and routed to `handleException(...)`.

Methods such as `handleError` wrap UI updates inside `Platform.runLater(...)`, instantiating `ErrorPopupView` either to block (`showAndWait`) or run asynchronously (`show`) depending on whether an `after` runnable is provided [src/main/java/com/heliosdecompiler/helios/gui/controller/JavaFXMessageHandler.java:140-149]().

```
+--------------------------+     calls      +---------------------------+
|   ExceptionHandler       | -------------> | JavaFXMessageHandler      |
|  - handle(Throwable)     |                |  - accepts(Throwable)     |
+--------------------------+                +---------------------------+
                                                         |
                                            Platform.runLater()
                                                         v
                                            +---------------------------+
                                            | ErrorPopupView / Alert    |
                                            +---------------------------+
```

Sources: [src/main/java/com/heliosdecompiler/helios/gui/controller/JavaFXMessageHandler.java:37-149](), [src/main/java/com/heliosdecompiler/helios/handler/ExceptionHandler.java]()

## File Choosers and Filters

File selection is modeled through abstract `FileChooserView` [src/main/java/com/heliosdecompiler/helios/ui/views/file/FileChooserView.java:25-84]() and configured using `FileFilter` [src/main/java/com/heliosdecompiler/helios/ui/views/file/FileFilter.java:24-40]().

### `FileChooserView`
Provides a builder-pattern API to configure dialog titles, initial directories, initial files, and extension filters before prompting the user for single files, save targets, or multiple files [src/main/java/com/heliosdecompiler/helios/ui/views/file/FileChooserView.java:33-64]():
- `withTitle(Message.FormattedMessage message)` [src/main/java/com/heliosdecompiler/helios/ui/views/file/FileChooserView.java:33-36]()
- `withInitialDirectory(File initialDir)` [src/main/java/com/heliosdecompiler/helios/ui/views/file/FileChooserView.java:38-42]()
- `withInitialFile(File initialFile)` [src/main/java/com/heliosdecompiler/helios/ui/views/file/FileChooserView.java:44-50]()
- `withExtensionFilter(FileFilter filter, boolean selected)` [src/main/java/com/heliosdecompiler/helios/ui/views/file/FileChooserView.java:52-57]()
- `promptSingle()` / `promptSave()` / `promptMultiple()` [src/main/java/com/heliosdecompiler/helios/ui/views/file/FileChooserView.java:59-63]()

### `FileFilter`
Encapsulates filter names derived from localized messages along with associated file extension arrays [src/main/java/com/heliosdecompiler/helios/ui/views/file/FileFilter.java:28-31]().

Sources: [src/main/java/com/heliosdecompiler/helios/ui/views/file/FileChooserView.java:25-84](), [src/main/java/com/heliosdecompiler/helios/ui/views/file/FileFilter.java:24-40]()

## Exception and Long Message Popups

When errors or extensive textual outputs occur, specialized popup view builders construct JavaFX `Alert` dialogs with expandable content panes.

### `ExceptionPopupView`
Constructs an `Alert` of type `ERROR` containing the primary message and an expandable `GridPane` holding a read-only, word-wrapped `TextArea` with the full exception stack trace [src/main/java/com/heliosdecompiler/helios/gui/view/ExceptionPopupView.java:37-97](). Optionally supports disabling the error report submission button via `disallowSendErrorReport()` [src/main/java/com/heliosdecompiler/helios/gui/view/ExceptionPopupView.java:43-46]().

### `LongMessagePopupView`
Similar to `ExceptionPopupView`, this class renders extended text outputs (such as compiler output logs or tool traces) inside an expandable dialog pane (`TextArea`), initialized with a target `Stage`, base `Message`, and the long message `String` [src/main/java/com/heliosdecompiler/helios/gui/view/LongMessagePopupView.java:33-77]().

```
+-------------------------------------------------------+
|                 ExceptionPopupView                    |
|  - Extracts stack trace via StringWriter & PrintWriter|
|  - Adds expandable GridPane with read-only TextArea   |
+-------------------------------------------------------+
```

Sources: [src/main/java/com/heliosdecompiler/helios/gui/view/ExceptionPopupView.java:37-97](), [src/main/java/com/heliosdecompiler/helios/gui/view/LongMessagePopupView.java:33-77]()

## ExceptionHandler

`ExceptionHandler` acts as a static registry and dispatch mechanism for application-wide exceptions [src/main/java/com/heliosdecompiler/helios/handler/ExceptionHandler.java:23-34](). 

Although marked `@Deprecated` [src/main/java/com/heliosdecompiler/helios/handler/ExceptionHandler.java:23](), it remains active during bootstrap and UI initialization. It maintains a list of `Consumer<Throwable>` handlers [src/main/java/com/heliosdecompiler/helios/handler/ExceptionHandler.java:25]() that are invoked whenever `ExceptionHandler.handle(Throwable)` is called [src/main/java/com/heliosdecompiler/helios/handler/ExceptionHandler.java:27-29](). `JavaFXMessageHandler` populates this list with its own consumer to route unhandled exceptions into GUI popup dialogs [src/main/java/com/heliosdecompiler/helios/gui/controller/JavaFXMessageHandler.java:46-55]().

Sources: [src/main/java/com/heliosdecompiler/helios/handler/ExceptionHandler.java:23-34](), [src/main/java/com/heliosdecompiler/helios/gui/controller/JavaFXMessageHandler.java:46-55]()

---

# Page: Extensibility & Utilities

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

# Page: Addon API & Event Bus

# Addon API & Event Bus

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/main/java/com/heliosdecompiler/helios/LocalSocket.java](src/main/java/com/heliosdecompiler/helios/LocalSocket.java)
- [src/main/java/com/heliosdecompiler/helios/Resources.java](src/main/java/com/heliosdecompiler/helios/Resources.java)
- [src/main/java/com/heliosdecompiler/helios/Settings.java](src/main/java/com/heliosdecompiler/helios/Settings.java)
- [src/main/java/com/heliosdecompiler/helios/api/Addon.java](src/main/java/com/heliosdecompiler/helios/api/Addon.java)
- [src/main/java/com/heliosdecompiler/helios/api/events/Events.java](src/main/java/com/heliosdecompiler/helios/api/events/Events.java)
- [src/main/java/com/heliosdecompiler/helios/api/events/FiletypeAssociationCreateEvent.java](src/main/java/com/heliosdecompiler/helios/api/events/FiletypeAssociationCreateEvent.java)
- [src/main/java/com/heliosdecompiler/helios/api/events/FiletypeAssociationDeleteEvent.java](src/main/java/com/heliosdecompiler/helios/api/events/FiletypeAssociationDeleteEvent.java)
- [src/main/java/com/heliosdecompiler/helios/api/events/FiletypeAssociationEditEvent.java](src/main/java/com/heliosdecompiler/helios/api/events/FiletypeAssociationEditEvent.java)
- [src/main/java/com/heliosdecompiler/helios/api/events/Listener.java](src/main/java/com/heliosdecompiler/helios/api/events/Listener.java)
- [src/main/java/com/heliosdecompiler/helios/api/events/PreDecompileEvent.java](src/main/java/com/heliosdecompiler/helios/api/events/PreDecompileEvent.java)
- [src/main/java/com/heliosdecompiler/helios/api/events/requests/RecentFileRequest.java](src/main/java/com/heliosdecompiler/helios/api/events/requests/RecentFileRequest.java)
- [src/main/java/com/heliosdecompiler/helios/api/events/requests/RefreshViewRequest.java](src/main/java/com/heliosdecompiler/helios/api/events/requests/RefreshViewRequest.java)
- [src/main/java/com/heliosdecompiler/helios/api/events/requests/SearchBarRequest.java](src/main/java/com/heliosdecompiler/helios/api/events/requests/SearchBarRequest.java)
- [src/main/java/com/heliosdecompiler/helios/api/events/requests/SearchRequest.java](src/main/java/com/heliosdecompiler/helios/api/events/requests/SearchRequest.java)
- [src/main/java/com/heliosdecompiler/helios/api/events/requests/TreeUpdateRequest.java](src/main/java/com/heliosdecompiler/helios/api/events/requests/TreeUpdateRequest.java)
- [src/main/java/com/heliosdecompiler/helios/controller/addons/JarLauncher.java](src/main/java/com/heliosdecompiler/helios/controller/addons/JarLauncher.java)
- [src/main/java/com/heliosdecompiler/helios/transformers/TransformerSettings.java](src/main/java/com/heliosdecompiler/helios/transformers/TransformerSettings.java)

</details>



## Purpose and Scope

This page documents the extensibility mechanisms of the Helios standalone application. It covers the addon architecture (`Addon`, `JarLauncher`), the asynchronous event bus system (`Events`, `Listener`), specific event and request categories (such as file-type associations and pre-decompile interceptors), and the single-instance inter-process communication mechanism (`LocalSocket`).

Sources: 
- `src/main/java/com/heliosdecompiler/helios/api/Addon.java:19-36` [src/main/java/com/heliosdecompiler/helios/api/Addon.java:19-36]()
- `src/main/java/com/heliosdecompiler/helios/controller/addons/JarLauncher.java:37-80` [src/main/java/com/heliosdecompiler/helios/controller/addons/JarLauncher.java:37-80]()
- `src/main/java/com/heliosdecompiler/helios/api/events/Events.java:26-71` [src/main/java/com/heliosdecompiler/helios/api/events/Events.java:26-71]()

---

## Addon Loading Architecture

Helios supports dynamic loading of external extensions packaged as `.jar` files via `JarLauncher`.

### `Addon` Interface and `JarLauncher`

The abstract base class `Addon` represents the entry point for third-party extensions [src/main/java/com/heliosdecompiler/helios/api/Addon.java:19-36](). The `JarLauncher` class implements the discovery and loading sequence by scanning designated directories for `.jar` files, inspecting their manifests or metadata (`addon.json`), and instantiating them within isolated classloaders [src/main/java/com/heliosdecompiler/helios/controller/addons/JarLauncher.java:37-80]().

```mermaid
graph TD
    File["File (.jar)"] -->|accepted by| JarLauncher["JarLauncher.run(File)"]
    JarLauncher -->|reads entry| Json["addon.json"]
    Json -->|parses field| MainClass["main class path"]
    MainClass -->|instantiates| URLCL["URLClassLoader"]
    URLCL -->|loads class| LoadedClass["Class<?> (Addon)"]
    LoadedClass -->|type check| AddonInstance["Addon.class.cast()"]

    style File fill:#fff,stroke:#333,stroke-width:2px
    style JarLauncher fill:#fff,stroke:#333,stroke-width:2px
    style URLCL fill:#fff,stroke:#333,stroke-width:2px
    style AddonInstance fill:#fff,stroke:#333,stroke-width:2px
```

### Loading Sequence Details

1. **File Acceptance**: `JarLauncher.accept(File)` verifies that the target file name terminates with `.jar` [src/main/java/com/heliosdecompiler/helios/controller/addons/JarLauncher.java:39-41]().
2. **Metadata Extraction**: `JarLauncher.run(File)` opens the `JarFile`, locates the `addon.json` entry, and parses it using Gson to extract the `main` class descriptor [src/main/java/com/heliosdecompiler/helios/controller/addons/JarLauncher.java:49-54]().
3. **Privileged Class Loading**: A `URLClassLoader` is constructed under an `AccessController` privileged block, taking `Helios.class.getClassLoader()` as its parent [src/main/java/com/heliosdecompiler/helios/controller/addons/JarLauncher.java:55-57]().
4. **Reflection & Verification**: The main class is loaded via `Class.forName(main, true, classLoader)` and checked for compatibility with `Addon` before instantiation [src/main/java/com/heliosdecompiler/helios/controller/addons/JarLauncher.java:58-64]().

Sources:
- `src/main/java/com/heliosdecompiler/helios/api/Addon.java:19-36` [src/main/java/com/heliosdecompiler/helios/api/Addon.java:19-36]()
- `src/main/java/com/heliosdecompiler/helios/controller/addons/JarLauncher.java:37-80` [src/main/java/com/heliosdecompiler/helios/controller/addons/JarLauncher.java:37-80]()

---

## Event Bus & Listener Framework

The event subsystem (`Events` and `Listener`) provides a decoupled, asynchronous messaging pipeline across controllers, core services, and loaded addons.

### `Events` Class Mechanics

The `Events` class maintains a thread pool (`EVENT_LOOP`) configured with a fixed size of 4 threads (`"Event Thread"`) and caches a method map reflecting all handler methods declared in `Listener` [src/main/java/com/heliosdecompiler/helios/api/events/Events.java:26-41]().

```mermaid
graph TD
    Caller["Caller / Controller"] -->|calls| CallEvent["Events.callEvent(T)"]
    CallEvent -->|submits task to| EventLoop["EVENT_LOOP (ThreadPool)"]
    EventLoop -->|looks up method| MethodMap["METHOD_MAP"]
    MethodMap -->|invokes on| Listeners["synchronized(listeners) list"]
    Listeners -->|executes| ListenerInstance["Listener methods"]
    ListenerInstance -.->|catches exceptions| ExHandler["ExceptionHandler.handle(e)"]

    style Caller fill:#fff,stroke:#333,stroke-width:2px
    style CallEvent fill:#fff,stroke:#333,stroke-width:2px
    style EventLoop fill:#fff,stroke:#333,stroke-width:2px
    style Listeners fill:#fff,stroke:#333,stroke-width:2px
    style ExHandler fill:#fff,stroke:#333,stroke-width:2px
```

### Event Registration and Dispatch Functions

| Method Signature | Description |
|------------------|-------------|
| `registerListener(Listener listener)` | Registers a new listener instance in a thread-safe synchronized collection [src/main/java/com/heliosdecompiler/helios/api/events/Events.java:43-47](). |
| `callEvent(T consume)` | Submits an event to `EVENT_LOOP`, resolves its handler method via `METHOD_MAP`, and invokes it on all registered listeners [src/main/java/com/heliosdecompiler/helios/api/events/Events.java:49-70](). |

Sources:
- `src/main/java/com/heliosdecompiler/helios/api/events/Events.java:26-71` [src/main/java/com/heliosdecompiler/helios/api/events/Events.java:26-71]()
- `src/main/java/com/heliosdecompiler/helios/api/events/Listener.java:21-61` [src/main/java/com/heliosdecompiler/helios/api/events/Listener.java:21-61]()

---

## Filetype Associations & Request Events

The `Listener` base class provides stub callback methods for application lifecycle events, UI requests, and file-type binding modifications [src/main/java/com/heliosdecompiler/helios/api/events/Listener.java:21-61]().

### Key Event Categories

* **Pre-Decompile Hooks**: `PreDecompileEvent` allows inspection or modification of class bytecode prior to decompilation [src/main/java/com/heliosdecompiler/helios/api/events/PreDecompileEvent.java:21-41]() [src/main/java/com/heliosdecompiler/helios/api/events/Listener.java:22-24]().
* **Filetype Association Events**: Manages user or addon associations between file extensions and specific `Transformer` implementations (`FiletypeAssociationCreateEvent`, `FiletypeAssociationEditEvent`, `FiletypeAssociationDeleteEvent`) [src/main/java/com/heliosdecompiler/helios/api/events/FiletypeAssociationCreateEvent.java:21-37]() [src/main/java/com/heliosdecompiler/helios/api/events/FiletypeAssociationEditEvent.java:21-37]() [src/main/java/com/heliosdecompiler/helios/api/events/FiletypeAssociationDeleteEvent.java:19-29]() [src/main/java/com/heliosdecompiler/helios/api/events/Listener.java:26-36]().
* **UI Navigation & Request Events**: Handles asynchronous requests for tree updates, recent files, search queries, search bars, view refreshes, and file openings (`TreeUpdateRequest`, `RecentFileRequest`, `SearchRequest`, `SearchBarRequest`, `RefreshViewRequest`, `OpenFileEvent`) [src/main/java/com/heliosdecompiler/helios/api/events/Listener.java:38-60]().

Sources:
- `src/main/java/com/heliosdecompiler/helios/api/events/Listener.java:21-61` [src/main/java/com/heliosdecompiler/helios/api/events/Listener.java:21-61]()
- `src/main/java/com/heliosdecompiler/helios/api/events/FiletypeAssociationCreateEvent.java:21-37` [src/main/java/com/heliosdecompiler/helios/api/events/FiletypeAssociationEditEvent.java:21-37]()
- `src/main/java/com/heliosdecompiler/helios/api/events/FiletypeAssociationDeleteEvent.java:19-29` [src/main/java/com/heliosdecompiler/helios/api/events/FiletypeAssociationDeleteEvent.java:19-29]()
- `src/main/java/com/heliosdecompiler/helios/api/events/PreDecompileEvent.java:21-41` [src/main/java/com/heliosdecompiler/helios/api/events/PreDecompileEvent.java:21-41]()

---

## Single-Instance IPC Handling (`LocalSocket`)

Helios enforces single-instance execution and inter-process communication using `LocalSocket` [src/main/java/com/heliosdecompiler/helios/LocalSocket.java:26-41]().

### Implementation Details

`LocalSocket` extends `ServerSocket`, binding to local loopback address (`InetAddress.getLocalHost()`) on port `21354` with a backlog of 50 [src/main/java/com/heliosdecompiler/helios/LocalSocket.java:26-30](). Upon initialization, it spawns a background thread named `"Inter-Process Communications Socket"` that continuously calls `accept()` to handle incoming connection attempts from secondary instances [src/main/java/com/heliosdecompiler/helios/LocalSocket.java:29-39](). Any network or binding errors encountered during the loop are routed through `ExceptionHandler` [src/main/java/com/heliosdecompiler/helios/LocalSocket.java:36-38]().

Sources:
- `src/main/java/com/heliosdecompiler/helios/LocalSocket.java:26-41` [src/main/java/com/heliosdecompiler/helios/LocalSocket.java:26-41]()

---

# Page: Shared Utilities

# Shared Utilities

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/main/java/com/heliosdecompiler/helios/utils/Either.java](src/main/java/com/heliosdecompiler/helios/utils/Either.java)
- [src/main/java/com/heliosdecompiler/helios/utils/OSUtils.java](src/main/java/com/heliosdecompiler/helios/utils/OSUtils.java)
- [src/main/java/com/heliosdecompiler/helios/utils/Result.java](src/main/java/com/heliosdecompiler/helios/utils/Result.java)
- [src/main/java/com/heliosdecompiler/helios/utils/Utils.java](src/main/java/com/heliosdecompiler/helios/utils/Utils.java)

</details>



## Purpose and Scope
The `com.heliosdecompiler.helios.utils` package provides common utility classes, helper functions, operating system detection mechanisms, and functional types used across the Helios standalone-app codebase. These utilities abstract away repetitive boilerplate operations, system-dependent property checks, and generalized error or success representations.

Sources: 
- `[src/main/java/com/heliosdecompiler/helios/utils/Utils.java:1-37]()`
- `[src/main/java/com/heliosdecompiler/helios/utils/OSUtils.java:1-48]()`
- `[src/main/java/com/heliosdecompiler/helios/utils/Either.java:1-52]()`
- `[src/main/java/com/heliosdecompiler/helios/utils/Result.java:1-130]()`

---

## 1. General Collection Helpers (`Utils`)
The `Utils` class provides generic utility methods for manipulating and querying standard Java collections.

### Key Methods
- `find(T needle, Collection<T> haystack)`: Iterates through a given collection (`haystack`) to locate and return an element equal to the specified `needle` via `.equals()`. Returns `null` if the item is absent `[src/main/java/com/heliosdecompiler/helios/utils/Utils.java:27-37]()`.

```java
public static <T> T find(T needle, Collection<T> haystack) {
    for (Iterator<T> iter = haystack.iterator(); iter.hasNext(); ) {
        T next = iter.next();
        if (next.equals(needle)) {
            return next;
        }
    }
    return null;
}
```
*(Cited from `[src/main/java/com/heliosdecompiler/helios/utils/Utils.java:28-36]()`)*

Sources:
- `[src/main/java/com/heliosdecompiler/helios/utils/Utils.java:27-37]()`

---

## 2. Operating System Detection (`OSUtils`)
The `OSUtils` class provides platform identification routines by querying the underlying Java system properties (`os.name`) `[src/main/java/com/heliosdecompiler/helios/utils/OSUtils.java:21-22]()`.

### Detection Logic & Enums
The `getOS()` method maps lowercased substrings of `os.name` to members of the `OS` enumeration (`WINDOWS`, `MAC`, `LINUX`, `SUNOS`, `FREEBSD`, `UNKNOWN`) `[src/main/java/com/heliosdecompiler/helios/utils/OSUtils.java:21-47]()`.

| OS Enum Member | Matching `os.name` Substring |
|----------------|------------------------------|
| `OS.WINDOWS`   | `"windows"`                  |
| `OS.MAC`       | `"mac"`                      |
| `OS.LINUX`     | `"linux"`                    |
| `OS.SUNOS`     | `"sunos"`                    |
| `OS.FREEBSD`   | `"freebsd"`                  |
| `OS.UNKNOWN`   | Default / No match           |

Sources:
- `[src/main/java/com/heliosdecompiler/helios/utils/OSUtils.java:19-48]()`

---

## 3. Functional Either Type (`Either`)
The `Either<A, B>` class implements a disjoint union type representing a value of one of two possible types (historically conventionally used for errors in `left` and successes in `right`) `[src/main/java/com/heliosdecompiler/helios/utils/Either.java:21-28]()`.

### Implementation Details
- **Instantiation**: Factory methods `Either.left(A a)` and `Either.right(B b)` construct instances with one populated field and one `null` field `[src/main/java/com/heliosdecompiler/helios/utils/Either.java:30-36]`.
- **Folding**: The `fold(Consumer<A> error, Consumer<B> success)` method inspects the state. If `right` is `null`, it passes `left` to the error consumer; otherwise, it passes `right` to the success consumer `[src/main/java/com/heliosdecompiler/helios/utils/Either.java:38-43]()`.

Sources:
- `[src/main/java/com/heliosdecompiler/helios/utils/Either.java:21-52]()`

---

## 4. Operation Results (`Result`)
The `Result` interface and its inner classes implement a robust status reporting mechanism for operations such as settings validation, process execution, and decompilation routines `[src/main/java/com/heliosdecompiler/helios/utils/Result.java:19-130]()`.

### Result Types and Creators
`Result` defines standard constants for operation status using `OperationResultCreator` implementations (`DefaultOperationResultCreator` and `InformationalOperationResultCreator`):

* `SUCCESS`: Indicates a successful operation (`Type.SUCCESS`) `[src/main/java/com/heliosdecompiler/helios/utils/Result.java:23]()`.
* `ERROR_OCCURED`: Carries a `Throwable` info argument for validation/general errors (`Type.ERROR_OCCURED`) `[src/main/java/com/heliosdecompiler/helios/utils/Result.java:31]()`.
* `NO_PYTHON2_SET`: Indicates missing Python 2 environment configuration (`Type.NO_PYTHON2_SET`) `[src/main/java/com/heliosdecompiler/helios/utils/Result.java:35]()`.
* `ERROR_OCCURED_IN_PROCESS`: Carries process failure `Throwable` and log `String` info (`Type.ERROR_OCCURED_IN_PROCESS`) `[src/main/java/com/heliosdecompiler/helios/utils/Result.java:42]()`.
* `ERROR_OCCURED_WHILE_DECOMPILING`: Carries error message info strings (`Type.ERROR_OCCURED_WHILE_DECOMPILING`) `[src/main/java/com/heliosdecompiler/helios/utils/Result.java:48]()`.

Sources:
- `[src/main/java/com/heliosdecompiler/helios/utils/Result.java:19-130]()`

---

## Architectural Mapping

### Diagram: Utility Code Entity Space
```mermaid
graph TD
    UtilsClass["Utils.find(T,Collection)"] --> CollectionEval["Collection Iterator Equals Check"]
    OSUtilsClass["OSUtils.getOS()"] --> SystemProp["System.getProperty(os.name)"]
    SystemProp --> OSEnum["OS.WINDOWS / OS.MAC / OS.LINUX"]
    EitherClass["Either<A,B>"] --> LeftRight["left(A) / right(B)"]
    EitherClass --> FoldMethod["fold(Consumer,Consumer)"]
    ResultInterface["Result"] --> ResultTypes["SUCCESS / ERROR_OCCURED / NO_PYTHON2_SET"]
    ResultInterface --> ResultCreators["DefaultOperationResultCreator / InformationalOperationResultCreator"]

    sub-graph Code Entities
        UtilsClass
        OSUtilsClass
        EitherClass
        ResultInterface
    end
```
Sources:
- `[src/main/java/com/heliosdecompiler/helios/utils/Utils.java:27-37]()`
- `[src/main/java/com/heliosdecompiler/helios/utils/OSUtils.java:19-48]()`
- `[src/main/java/com/heliosdecompiler/helios/utils/Either.java:21-52]()`
- `[src/main/java/com/heliosdecompiler/helios/utils/Result.java:19-130]()`

### Diagram: Result & Functional Data Flow
```mermaid
sequenceDiagram
    participant Caller as "Caller"
    participant ResCreator as "OperationResultCreator.create(Object... args)"
    participant InfResult as "InformationalResult"
    participant EitherObj as "Either<A,B>"

    Caller->-ResCreator: "Invoke SUCCESS or ERROR_OCCURED"
    ResCreator->-InfResult: "Instantiate with Object[] info args"
    InfResult->-Caller: "Return Result instance"
    
    Caller->-EitherObj: "Invoke fold(error, success)"
    Note over EitherObj: "Evaluates if right == null"
    EitherObj->-Caller: "Executes appropriate Consumer callback"
```
Sources:
- `[src/main/java/com/heliosdecompiler/helios/utils/Either.java:38-43]()`
- `[src/main/java/com/heliosdecompiler/helios/utils/Result.java:70-98]()`

---

# Page: Bundled Resources & Licensing

# Bundled Resources & Licensing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LICENSE](LICENSE)
- [NOTICE](NOTICE)
- [src/main/resources/LICENSES/Apache License 2.0.txt](src/main/resources/LICENSES/Apache License 2.0.txt)
- [src/main/resources/LICENSES/CFR.txt](src/main/resources/LICENSES/CFR.txt)
- [src/main/resources/LICENSES/Procyon.txt](src/main/resources/LICENSES/Procyon.txt)
- [src/main/resources/com/sun/tools/javac/resources/compiler.properties](src/main/resources/com/sun/tools/javac/resources/compiler.properties)
- [src/main/resources/com/sun/tools/javac/resources/compiler_ja.properties](src/main/resources/com/sun/tools/javac/resources/compiler_ja.properties)
- [src/main/resources/com/sun/tools/javap/resources/javap.properties](src/main/resources/com/sun/tools/javap/resources/javap.properties)

</details>



## Purpose and Scope
This page documents the static assets, internal configuration properties, localization bundles, and legal licensing files bundled within the `helios-decompiler/standalone-app` codebase. Specifically, it covers the embedded OpenJDK compiler (`javac`) and disassembler (`javap`) resource properties utilized for on-the-fly code analysis, the third-party licensing attribution architecture (`NOTICE` and `LICENSE`), and the specific software license texts maintained under the resource paths.

---

## 1. Bundled Compiler and Disassembler Resource Properties
To support built-in Java compilation, type-checking, and class disassembling features without mandating an external JDK installation path at runtime, Helios packages localized resource property files originating from OpenJDK (`javac` and `javap`). 

These properties files manage diagnostic messages, error formatting templates, and command-line usage summaries.

*   `compiler.properties`: Defines standard English diagnostic messages, syntax errors, and annotation processing strings for the compiler subsystem `[src/main/resources/com/sun/tools/javac/resources/compiler.properties:1-180]()`.
*   `compiler_ja.properties`: Provides localized Japanese diagnostic and error messages for the compiler backend `[src/main/resources/com/sun/tools/javac/resources/compiler_ja.properties:1-114]()`.
*   `javap.properties`: Contains command-line options (`-c`, `-v`, `-s`, etc.), usage summaries, and formatting errors for the class file disassembler `[src/main/resources/com/sun/tools/javap/resources/javap.properties:1-88]()`.

```mermaid
graph TD
    HeliosRuntime["Helios Runtime Engine"] --> JavacRes["compiler.properties & compiler_ja.properties"]
    HeliosRuntime --> JavapRes["javap.properties"]
    JavacRes --> CompilerEngine["Built-in Compiler Subsystem"]
    JavapRes --> DisassemblerEngine["Built-in Disassembler Subsystem"]
```
*Sources: [src/main/resources/com/sun/tools/javac/resources/compiler.properties:1-180](), [src/main/resources/com/sun/tools/javac/resources/compiler_ja.properties:1-114](), [src/main/resources/com/sun/tools/javap/resources/javap.properties:1-88]()*

---

## 2. Licensing Framework and Third-Party Attributions
Helios bundles numerous third-party libraries, decompilers, and tools (such as CFR, Procyon, Fernflower, ASM, Smali/Baksmali, and Krakatau). Compliance with respective open-source licenses (MIT, BSD, Apache 2.0, GPLv2 with Classpath Exception, GPLv3) is enforced through a centralized attribution layout in the repository root and resource directories.

### Root Legal Files
*   `NOTICE`: Outlines the third-party dependencies incorporated into the project, including explicit disclaimers regarding Oracle's `javac`/`javap` source usage under the GPLv2 'classpath' exception, as well as GPLv3 packaging details for Krakatau `[NOTICE:1-24]()`.
*   `LICENSE`: Contains the primary full text of the Apache License 2.0 governing the core distribution structure `[LICENSE:1-126]()`.

### Individual License Texts (`LICENSES/` Directory)
Additional license texts are bundled under `src/main/resources/LICENSES/` to satisfy redistribution clauses:
*   `Apache License 2.0.txt`: Standard Apache 2.0 terms applied to components like Procyon and Commons IO `[src/main/resources/LICENSES/Apache License 2.0.txt:1-126]()`.
*   `CFR.txt`: MIT License terms covering the CFR decompiler integration by Lee Benfield `[src/main/resources/LICENSES/CFR.txt:1-21]()`.
*   `Procyon.txt`: Apache 2.0 compliance statement for Mike Strobel's Procyon decompiler engine `[src/main/resources/LICENSES/Procyon.txt:1-8]()`.

```mermaid
graph TD
    DistributionBundle["Helios Distribution Bundle"] --> RootNotice["NOTICE File"]
    DistributionBundle --> RootLicense["LICENSE File"]
    DistributionBundle --> LicenseFolder["src/main/resources/LICENSES/"]
    
    RootNotice --> DepList["Third-Party Dependency Attributions"]
    RootLicense --> ApacheCore["Apache 2.0 Terms"]
    
    LicenseFolder --> CFRText["CFR.txt (MIT)"]
    LicenseFolder --> ProcyonText["Procyon.txt (Apache 2.0)"]
    LicenseFolder --> ApacheText["Apache License 2.0.txt"]
```
*Sources: [NOTICE:1-24](), [LICENSE:1-126](), [src/main/resources/LICENSES/Apache License 2.0.txt:1-126](), [src/main/resources/LICENSES/CFR.txt:1-21](), [src/main/resources/LICENSES/Procyon.txt:1-8]()*

---

## Summary of Bundled Components

| Component / Resource Type | Path Location | Governing License | Primary Role |
| :--- | :--- | :--- | :--- |
| **Compiler Properties** | `com/sun/tools/javac/resources/` | GPLv2 + Classpath Exception | Diagnostic strings and error maps for on-the-fly compilation. |
| **Disassembler Properties** | `com/sun/tools/javap/resources/` | GPLv2 + Classpath Exception | Option parsing and formatting strings for `javap`. |
| **Attribution Notice** | `/NOTICE` | Informational | Third-party copyright notices and component tracking. |
| **Primary License** | `/LICENSE` | Apache 2.0 | Licensing terms for the Helios standalone application. |
| **License Documents** | `src/main/resources/LICENSES/` | Various (MIT, BSD, Apache, GPL) | Full-text license files for bundled engines (CFR, Procyon, etc.). |

*Sources: [NOTICE:1-24](), [LICENSE:1-126](), [src/main/resources/com/sun/tools/javac/resources/compiler.properties:1-180](), [src/main/resources/com/sun/tools/javap/resources/javap.properties:1-88]()*

---

# Page: Glossary

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/main/java/com/heliosdecompiler/helios/Constants.java](src/main/java/com/heliosdecompiler/helios/Constants.java)
- [src/main/java/com/heliosdecompiler/helios/Helios.java](src/main/java/com/heliosdecompiler/helios/Helios.java)
- [src/main/java/com/heliosdecompiler/helios/controller/transformers/TransformerController.java](src/main/java/com/heliosdecompiler/helios/controller/transformers/TransformerController.java)
- [src/main/java/com/heliosdecompiler/helios/controller/transformers/TransformerType.java](src/main/java/com/heliosdecompiler/helios/controller/transformers/TransformerType.java)
- [src/main/java/com/heliosdecompiler/helios/controller/transformers/disassemblers/ProcyonDisassemblerController.java](src/main/java/com/heliosdecompiler/helios/controller/transformers/disassemblers/ProcyonDisassemblerController.java)
- [src/main/java/com/heliosdecompiler/helios/gui/controller/JavaFXMessageHandler.java](src/main/java/com/heliosdecompiler/helios/gui/controller/JavaFXMessageHandler.java)
- [src/main/java/com/heliosdecompiler/helios/ui/MessageHandler.java](src/main/java/com/heliosdecompiler/helios/ui/MessageHandler.java)
- [src/main/resources/enjarify-82d72ee92730e858b6ec3615d6dc74c9331e56e8.zip](src/main/resources/enjarify-82d72ee92730e858b6ec3615d6dc74c9331e56e8.zip)

</details>



This page provides comprehensive technical definitions and implementation details for Helios-specific terms, core classes, data structures, and subsystems. It serves as a reference manual for developers navigating the codebase.

---

## 1. Workspace, File Model & Data Structures

### OpenedFile
`OpenedFile` represents a loaded container or file (such as a `.jar`, `.zip`, `.apk`, or raw `.class` file) within the Helios workspace. It manages the underlying file bytes, provides entry access through virtual file systems, and hooks into `OpenedFileController` for loading, unloading, and refreshing workspace contents.

Sources: `src/main/java/com/heliosdecompiler/helios/controller/files/OpenedFileController.java()`

### TreeNode
`TreeNode` represents a node in the hierarchical navigation tree displayed by `FileTreeController`. It models directories, packages, classes, and archive entries, supporting tree diffing, lazy expansion, and custom icon rendering.

Sources: `src/main/java/com/heliosdecompiler/helios/gui/controller/FileTreeController.java()`

### ClassData
`ClassData` is a data holder structure containing raw class file byte arrays, constant pool details, and class metadata. It serves as the primary input unit passed into disassemblers and decompilers within the transformation pipeline.

Sources: `src/main/java/com/heliosdecompiler/helios/controller/transformers/disassemblers/DisassemblerController.java()`

### TransformationResult
`TransformationResult` encapsulates the output of a transformer execution. It holds either the resulting source code/disassembled text or an error state along with execution metrics.

Sources: `src/main/java/com/heliosdecompiler/helios/controller/transformers/BaseTransformerController.java()`

### DATA_DIR
`DATA_DIR` is a `File` constant pointing to the application's root configuration and workspace directory located at `~/.helios`. It hosts subdirectories such as `addons`, `enjarify`, and `settings.xml`.

```java
public static final File DATA_DIR = new File(
        System.getProperty("user.home") + File.separator + "." + Constants.REPO_NAME.toLowerCase());
```
Sources: `src/main/java/com/heliosdecompiler/helios/Constants.java:29-30`

---

## 2. Transformer Subsystem & External Tooling

### Transformer
An abstract or API-level representation of a code processing engine (such as CFR, Fernflower, Procyon, Krakatau, or Javap). Transformers ingest `ClassData` and produce string-based outputs or modified bytecode.

Sources: `src/main/java/com/heliosdecompiler/helios/controller/transformers/TransformerController.java:33-54()`

### TransformerType
`TransformerType` is a generic class used to categorize different kinds of transformation controllers, such as `TransformerType.DECOMPILER` and `TransformerType.DISASSEMBLER`.

```java
public class TransformerType<T extends BaseTransformerController<?>> {
    public static final TransformerType<DecompilerController<?>> DECOMPILER = new TransformerType<>("decompiler", "Decompiler");
    public static final TransformerType<DisassemblerController<?>> DISASSEMBLER = new TransformerType<>("disassembler", "Disassembler");
...
```
Sources: `src/main/java/com/heliosdecompiler/helios/controller/transformers/TransformerType.java:24-56`

### DecompilerController
`DecompilerController` is the base controller class managing decompiler implementations (CFR, Fernflower, Procyon, Krakatau). It exposes settings binding, configuration builders, and execution hooks for UI editor tabs.

Sources: `src/main/java/com/heliosdecompiler/helios/controller/transformers/decompilers/DecompilerController.java()`

### Krakatau
Krakatau is an integrated Python-based bytecode assembler and disassembler suite. Helios executes Krakatau scripts via external process wrappers (`ProcessController`) to perform round-trip bytecode manipulation.

Sources: `src/main/java/com/heliosdecompiler/helios/controller/transformers/disassemblers/KrakatauDisassemblerController.java()`

### Enjarify
Enjarify is Google's Python-based DEX-to-JAR conversion tool. Bundled as a resource zip (`enjarify-82d72ee92730e858b6ec3615d6dc74c9331e56e8.zip`), Helios unpacks it to `ENJARIFY_DIR` at runtime to convert Android `.dex` packages into standard Java bytecode containers.

Sources: `src/main/java/com/heliosdecompiler/helios/Constants.java:26-32`, `src/main/resources/enjarify-82d72ee92730e858b6ec3615d6dc74c9331e56e8.zip()`

---

## Diagram: Natural Language to Code Entity Space (Transformer Subsystem)

The following diagram bridges natural language concepts of the transformer subsystem to their concrete code entities in Guice and the controller layer.

```mermaid
graph TD
    A["NaturalLanguageTransformerType"] -->|MapsTo| B["TransformerType.DECOMPILER"]
    C["NaturalLanguageDecompilerEngine"] -->|ManagedBy| D["DecompilerController"]
    E["NaturalLanguagePythonAssembler"] -->|ImplementedBy| F["KrakatauDisassemblerController"]
    G["NaturalLanguageDexConverter"] -->|UnpackedTo| H["Constants.ENJARIFY_DIR"]
    
    B --> I["TransformerController"]
    D --> I
    F --> I
```
Sources: `src/main/java/com/heliosdecompiler/helios/controller/transformers/TransformerController.java:33-54`, `src/main/java/com/heliosdecompiler/helios/controller/transformers/TransformerType.java:24-56`, `src/main/java/com/heliosdecompiler/helios/Constants.java:26-33`

---

## 3. Concurrency, Messaging & UI Controllers

### BackgroundTask
`BackgroundTask` represents an asynchronous background operation executed concurrently (managed via `BackgroundTaskHelper` and cached thread pools). It tracks progress and reports status changes to the UI layer.

Sources: `src/main/java/com/heliosdecompiler/helios/utils/BackgroundTaskHelper.java()`

### MessageHandler
`MessageHandler` defines the interface contract for prompt dialogs, error popups, long message viewers, and file choosers across the application.

```java
public interface MessageHandler {
    CompletableFuture<Void> handleLongMessage(Message shortMessage, String longMessage);
    void handleException(Message.FormattedMessage message, Throwable exception);
    void handleError(Message.FormattedMessage message, Runnable after);
    void handleMessage(Message.FormattedMessage message, Runnable after);
    void prompt(Message.FormattedMessage format, Consumer<Boolean> result);
    FileChooserView chooseFile();
}
```
Sources: `src/main/java/com/heliosdecompiler/helios/ui/MessageHandler.java:25-45`

### GraphicsProvider
`GraphicsProvider` is a Service Provider Interface (SPI) loaded dynamically via system properties in `Helios.main()` to initialize the UI framework (e.g., `JavaFXGraphicsProvider`).

Sources: `src/main/java/com/heliosdecompiler/helios/Helios.java:59-63`, `src/main/java/com/heliosdecompiler/helios/ui/GraphicsProvider.java()`

### UserInterfaceController
`UserInterfaceController` is an abstraction layer managing OS-specific UI behaviors, window initialization, and integration hooks (such as `WindowsUIController` vs `UnsupportedUIController`).

```java
public static Class<? extends UserInterfaceController> getUIControllerImpl() throws ClassNotFoundException {
    if (OSUtils.getOS() == OSUtils.OS.WINDOWS) {
        return Class.forName("com.heliosdecompiler.helios.controller.ui.impl.WindowsUIController").asSubclass(UserInterfaceController.class);
    }
    return UnsupportedUIController.class;
}
```
Sources: `src/main/java/com/heliosdecompiler/helios/Helios.java:124-130`, `src/main/java/com/heliosdecompiler/helios/controller/ui/UserInterfaceController.java()`

### NestedController
A design pattern used in JavaFX FXML views where child components have dedicated controller classes linked hierarchically to parent views.

Sources: `src/main/java/com/heliosdecompiler/helios/gui/controller/MainViewController.java()`

### GuiceFXMLLoader
A custom FXMLLoader utility that delegates controller instantiation to Google Guice injectors, allowing dependency injection into JavaFX view controllers.

Sources: `src/main/java/com/heliosdecompiler/helios/gui/GuiceFXMLLoader.java()`

### CodeArea
`CodeArea` is a rich text editing component provided by RichTextFX, used within decompiler and disassembler views to render syntax-highlighted Java source code and bytecode listings.

Sources: `src/main/java/com/heliosdecompiler/helios/gui/view/DecompilerView.java()`

---

## Diagram: Natural Language to Code Entity Space (UI & Bootstrap)

The following diagram maps high-level UI bootstrapping and messaging concepts to their corresponding classes in the codebase.

```mermaid
graph TD
    A["NaturalLanguageStartupSplash"] -->|Invokes| B["GraphicsProvider.startSplash"]
    C["NaturalLanguageDependencyInjector"] -->|Configures| D["Guice.createInjector"]
    E["NaturalLanguageErrorPopup"] -->|ImplementedBy| F["JavaFXMessageHandler"]
    G["NaturalLanguageOSUIHook"] -->|SelectedBy| H["UserInterfaceController"]
    
    B --> I["Helios.main"]
    D --> I
    F --> J["JavaFXMessageHandler"]
    H --> K["WindowsUIController"]
```
Sources: `src/main/java/com/heliosdecompiler/helios/Helios.java:54-130`, `src/main/java/com/heliosdecompiler/helios/gui/controller/JavaFXMessageHandler.java:37-38`

---

## 4. Configuration, Utilities & OS Integration

### Troolean
A three-state configuration type representing `TRUE`, `FALSE`, or `DEFAULT` (unset), allowing hierarchical override of user settings.

Sources: `src/main/java/com/heliosdecompiler/helios/settings/Troolean.java()`

### Either
`Either<L, R>` is a functional container type representing one of two possible values (typically left for errors/failures and right for successful results).

Sources: `src/main/java/com/heliosdecompiler/helios/utils/Either.java()`

### SemVer Update Flow
The semantic versioning update flow executed by `UpdateController`. At startup, Helios queries remote GitHub/CI release endpoints, compares the running version (`Constants.REPO_VERSION`) against the latest semantic release tag, and prompts the user to download updates.

Sources: `src/main/java/com/heliosdecompiler/helios/Helios.java:104`, `src/main/java/com/heliosdecompiler/helios/controller/UpdateController.java()`

Sources: `src/main/java/com/heliosdecompiler/helios/Helios.java:54-142`, `src/main/java/com/heliosdecompiler/helios/Constants.java:22-39`, `src/main/java/com/heliosdecompiler/helios/ui/MessageHandler.java:25-45`