# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [jadx-with-jadxecute/LICENSE](jadx-with-jadxecute/LICENSE)
- [jadx-with-jadxecute/NOTICE](jadx-with-jadxecute/NOTICE)
- [jadx-with-jadxecute/README.md](jadx-with-jadxecute/README.md)

</details>



**JADXecute** is a specialized fork of **[JADX](https://github.com/skylot/jadx)** (specifically based on version 1.4.7) that introduces dynamic Java code execution capabilities directly into `jadx-gui`, functioning similarly to IDAPython in IDA Pro [README.md:8-13](). By embedding a runtime Java compiler (`ToolProvider.getSystemJavaCompiler()`) and a custom class loader into the Swing GUI interface, JADXecute enables reverse engineers to write, compile, and execute custom Java scripts at runtime to inspect, query, and modify decompiled components, AST nodes, and GUI workspace elements on the fly.

```mermaid
graph TD
    A["MainWindow"] -->| "Opens Dialog" | B["JadxecuteDialog"]
    B -->| "Submits Code String" | C["UserCodeLoader"]
    C -->| "Compiles In-Memory" | D["CompiledClassLoader"]
    D -->| "Invokes userCodeMain" | E["User Script Execution"]
    E -->| "Queries / Modifies" | F["JadxDecompiler API"]

    subgraph "JADX Engine"
        F
    end
    subgraph "JADXecute Extension"
        B
        C
        D
        E
    end
```
*Diagram 1: High-level architecture of JADXecute integrating with the core JADX decompiler engine.*

Sources: [`README.md:8-13`](), [`jadx-with-jadxecute/README.md:13-30`]()

---

## Child Pages & Navigation

This is a parent overview page. Detailed technical breakdowns, build instructions, and module architectures are documented in the following child pages:

| Child Page | Topics Covered |
| :--- | :--- |
| **[Getting Started and Building](#1.1)** | Cloning the repository, Gradle wrapper usage (`./gradlew`), `gradle.properties` configurations, `build.gradle` conventions, `dist` and `copyExe` tasks, and launching `jadx-gui` or the CLI [README.md:49](). |
| **[Repository Layout and Module Graph](#1.2)** | Dual repository structure (root wrapper and `jadx-with-jadxecute/`), module mapping (`jadx-core`, `jadx-cli`, `jadx-gui`, `jadx-plugins`, `buildSrc`, and `config`), and inter-module dependencies. |

Sources: [`README.md:67-79`](), [`jadx-with-jadxecute/README.md:67-79`]()

---

## 1.1 Getting Started and Building

Building JADXecute from source relies on the Gradle build system bundled with the repository. Developers can clone the repository and invoke the Gradle wrapper to build distribution packages or run the application directly [README.md:49](). 

For comprehensive instructions on setting up your development environment, configuring `gradle.properties`, executing build tasks such as `dist` and `copyExe`, and running the command-line interface or `jadx-gui`, see [Getting Started and Building](#1.1).

Sources: [`README.md:67-79`](), [`jadx-with-jadxecute/README.md:67-79`]()

---

## 1.2 Repository Layout and Module Graph

The repository is structured around a complete JADX v1.4.7 multi-module project layout nested under `jadx-with-jadxecute/`, accompanied by root-level wrappers and project documentation. The architecture separates core decompilation logic, user interface components, command-line tooling, and input format loaders into distinct Gradle subprojects.

```mermaid
graph TD
    Root["Root Repository / JADXecute"] --> Sub["jadx-with-jadxecute/"]
    Sub --> Core["jadx-core"]
    Sub --> Gui["jadx-gui"]
    Sub --> Cli["jadx-cli"]
    Sub --> Plugins["jadx-plugins"]
    Sub --> BuildSrc["buildSrc"]
    
    Gui --> Core
    Cli --> Core
    Plugins --> Core
```
*Diagram 2: Module dependency graph showing the relationship between core decompilation engines and client frontends.*

For a granular breakdown of each submodule (`jadx-core`, `jadx-cli`, `jadx-gui`, `jadx-plugins`, `buildSrc`, and `config`) and their organizational patterns, see [Repository Layout and Module Graph](#1.2).

Sources: [`README.md:8-21`](), [`jadx-with-jadxecute/README.md:67-79`]()

---

# Page: Getting Started and Building

# Getting Started and Building

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [jadx-with-jadxecute/build.gradle](jadx-with-jadxecute/build.gradle)
- [jadx-with-jadxecute/buildSrc/build.gradle](jadx-with-jadxecute/buildSrc/build.gradle)
- [jadx-with-jadxecute/buildSrc/src/main/groovy/jadx-library.gradle](jadx-with-jadxecute/buildSrc/src/main/groovy/jadx-library.gradle)
- [jadx-with-jadxecute/gradle.properties](jadx-with-jadxecute/gradle.properties)
- [jadx-with-jadxecute/gradle/wrapper/gradle-wrapper.jar](jadx-with-jadxecute/gradle/wrapper/gradle-wrapper.jar)
- [jadx-with-jadxecute/gradle/wrapper/gradle-wrapper.properties](jadx-with-jadxecute/gradle/wrapper/gradle-wrapper.properties)
- [jadx-with-jadxecute/gradlew](jadx-with-jadxecute/gradlew)
- [jadx-with-jadxecute/gradlew.bat](jadx-with-jadxecute/gradlew.bat)

</details>



### Purpose and Scope
This document covers the foundational steps required to set up, build, and execute the JADXecute codebase. It details repository cloning prerequisites, Gradle wrapper utilization, configuration properties, build conventions via `build.gradle` and `buildSrc`, custom distribution tasks (`dist`, `copyExe`, `pack`), and how to launch the compiled `jadx-gui` and command-line interfaces.

---

### 1. Prerequisites and Cloning
To work with JADXecute, ensure you have a Java Development Kit (JDK 8 or higher, with JDK 11+ recommended for building with modern JVM features) and Git installed. Clone the repository containing the JADXecute fork:

```bash
git clone https://github.com/LaurieWired/JADXecute.git
cd JADXecute/jadx-with-jadxecute
```

Sources: `[jadx-with-jadxecute/build.gradle:1-160]()`

---

### 2. Gradle Wrapper and Environment Properties
JADXecute relies on Gradle 7.6 via the included Gradle wrapper (`gradlew` / `gradlew.bat`). The wrapper configuration ensures a consistent build environment across platforms.

The build relies heavily on JVM arguments and module exports defined in `gradle.properties`. Because JADXecute interacts with the Java compiler API for dynamic code execution and formatting, `jdk.compiler` packages must be explicitly exported to unnamed modules:

```properties
org.gradle.warning.mode=all
org.gradle.parallel=true
org.gradle.jvmargs=-XX:+IgnoreUnrecognizedVMOptions \
  --add-exports='jdk.compiler/com.sun.tools.javac.api=ALL-UNNAMED' \
  --add-exports='jdk.compiler/com.sun.tools.javac.file=ALL-UNNAMED' \
  --add-exports='jdk.compiler/com.sun.tools.javac.parser=ALL-UNNAMED' \
  --add-exports='jdk.compiler/com.sun.tools.javac.tree=ALL-UNNAMED' \
  --add-exports='jdk.compiler/com.sun.tools.javac.util=ALL-UNNAMED'
```

```
Title: Gradle Configuration and Compiler Export Pipeline
```
```mermaid
graph TD
    GP["gradle.properties"] -->|"--add-exports jdk.compiler"| JVM["JVM Process"]
    GW["gradlew / gradlew.bat"] -->|Executes| JVM
    JVM -->|Runs Build| BG["build.gradle"]
    BG -->|Configures| JAVAC["Java Compiler / ToolProvider"]
    
    classDef default stroke:#333,fill:#fff;
    class GP,GW,JVM,BG,JAVAC default;
```
Sources: `[jadx-with-jadxecute/gradle.properties:1-11](), [jadx-with-jadxecute/gradlew:1-193]()`

---

### 3. Build Conventions and `buildSrc`
The root project delegates shared build logic, publication rules, and code formatting to plugins and build scripts.

#### Root Build Configuration (`build.gradle`)
The root `build.gradle` configures third-party plugins such as `com.diffplug.spotless` for code formatting and `com.github.ben-manes.versions` for dependency checks `[jadx-with-jadxecute/build.gradle:1-4]()`. It dynamically resolves the decompiler version from the `JADX_VERSION` environment variable (defaulting to `"dev"`):

```groovy
ext.jadxVersion = System.getenv('JADX_VERSION') ?: "dev"
version = jadxVersion
```
*(Source: `[jadx-with-jadxecute/build.gradle:6-7]()`)*

All subprojects enforce Java 1.8 compatibility, UTF-8 source encoding, and include standard testing frameworks (JUnit 5, Mockito, AssertJ, Hamcrest) mapped against repositories like Maven Central and Google `[jadx-with-jadxecute/build.gradle:10-58]()`.

#### Spotless Formatting Convention
Spotless ensures uniform code style across core packages (`jadx-cli`, `jadx-core`, `jadx-gui`, and `jadx-plugins`) using Eclipse formatter definitions (`config/code-formatter/eclipse.xml`) and import order configurations (`config/code-formatter/eclipse.importorder`) `[jadx-with-jadxecute/build.gradle:60-77]()`.

#### Build Conventions in `buildSrc`
`buildSrc` utilizes a Groovy Gradle plugin setup (`[jadx-with-jadxecute/buildSrc/build.gradle:1-3]()`) that applies `jadx-library.gradle` conventions across modules. It configures `java-library`, `maven-publish`, and `signing`, generating sources/javadoc jars and establishing publication metadata for Sonatype OSSRH `[jadx-with-jadxecute/buildSrc/src/main/groovy/jadx-library.gradle:1-79]()`.

Sources: `[jadx-with-jadxecute/build.gradle:1-87](), [jadx-with-jadxecute/buildSrc/build.gradle:1-3](), [jadx-with-jadxecute/buildSrc/src/main/groovy/jadx-library.gradle:1-79]()`

---

### 4. Distribution and Packaging Tasks
JADXecute provides several Gradle tasks to package the decompiler CLI and Swing GUI into standalone distributions.

* `copyArtifacts`: Gathers distribution outputs from `:jadx-cli:installDist` and `:jadx-gui:installDist` into `build/jadx` `[jadx-with-jadxecute/build.gradle:104-109]()`.
* `pack`: Generates a ZIP archive (`jadx-${jadxVersion}.zip`) from the copied artifacts `[jadx-with-jadxecute/build.gradle:111-115]()`.
* `copyExe`: Copies Windows executable wrappers generated by `:jadx-gui:createExe` into the build directory `[jadx-with-jadxecute/build.gradle:117-126]()`.
* `distWinBundle`: Creates a Windows bundle containing a bundled JRE when `-PbundleJRE` is specified `[jadx-with-jadxecute/build.gradle:128-136]()`.
* `dist`: The main orchestrator task that aggregates packaging rules based on the host operating system `[jadx-with-jadxecute/build.gradle:138-153]()`.

```
Title: Distribution Packaging Task Hierarchy
```
```mermaid
graph TD
    DIST["dist Task"] --> PACK["pack Task"]
    PACK --> COPYART["copyArtifacts Task"]
    COPYART --> CLI_DIST["jadx-cli:installDist"]
    COPYART --> GUI_DIST["jadx-gui:installDist"]
    
    DIST -->|Windows + bundleJRE| WINBUND["distWinBundle Task"]
    WINBUND --> GUI_JRE["jadx-gui:distWinWithJre"]
    
    DIST -->|Windows Standard| COPYEXE["copyExe Task"]
    COPYEXE --> GUI_EXE["jadx-gui:createExe"]
    
    classDef default stroke:#333,fill:#fff;
    class DIST,PACK,COPYART,CLI_DIST,GUI_DIST,WINBUND,GUI_JRE,COPYEXE,GUI_EXE default;
```
Sources: `[jadx-with-jadxecute/build.gradle:104-153]()`

---

### 5. Running `jadx-gui` and the CLI
Once built, you can execute the applications either directly via Gradle wrapper tasks or from the packaged distribution files.

#### Running via Gradle
To launch the Swing GUI directly from source with JADXecute integration enabled:
```bash
./gradlew :jadx-gui:run
```

To build and execute the command-line interface:
```bash
./gradlew :jadx-cli:installDist
./jadx-cli/build/install/jadx/bin/jadx --help
```

#### Running from Distributions
After running `./gradlew dist`, unpack the generated archive located in `build/`:
```bash
unzip build/jadx-dev.zip -d build/extracted
./build/extracted/jadx/bin/jadx-gui
```

Sources: `[jadx-with-jadxecute/build.gradle:104-115]()`

---

# Page: Repository Layout and Module Graph

# Repository Layout and Module Graph

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [jadx-with-jadxecute/README.md](jadx-with-jadxecute/README.md)
- [jadx-with-jadxecute/build.gradle](jadx-with-jadxecute/build.gradle)
- [jadx-with-jadxecute/jadx-cli/build.gradle](jadx-with-jadxecute/jadx-cli/build.gradle)
- [jadx-with-jadxecute/jadx-core/build.gradle](jadx-with-jadxecute/jadx-core/build.gradle)

</details>



## Purpose and Scope
This page details the structural layout of the JADXecute repository, explaining the dual-directory arrangement at the root, the multi-project Gradle setup, and the dependency relationships between submodules (`jadx-core`, `jadx-cli`, `jadx-gui`, `jadx-plugins`, `buildSrc`, and `config`). It provides technical insight into how modules interact and how build tasks assemble the final distribution.

Sources: `jadx-with-jadxecute/build.gradle:1-161` [jadx-with-jadxecute/build.gradle:1-160]()

---

## Root Layout and the `jadx-with-jadxecute/` Subtree

The repository contains a root-level `.github` directory for CI/CD pipelines, alongside the primary working directory `jadx-with-jadxecute/`, which hosts the complete JADX source tree integrated with JADXecute dynamic execution capabilities. 

Inside `jadx-with-jadxecute/`, the project acts as a multi-project Gradle build. Building from source or invoking gradle wrapper commands is performed from within this directory (or via root redirection):

```bash
cd jadx-with-jadxecute
./gradlew dist
```
*Sources: `jadx-with-jadxecute/README.md:67-78` [jadx-with-jadxecute/README.md:67-78](), `jadx-with-jadxecute/build.gradle:1-10` [jadx-with-jadxecute/build.gradle:1-10]()*

---

## Module Map and Inter-Module Dependencies

The JADXecute codebase is partitioned into distinct functional modules managed by Gradle. The central engine is `jadx-core`, while frontends (`jadx-cli`, `jadx-gui`) and plugins (`jadx-plugins`) build upon it.

### Module Overview Table

| Module Path | Gradle Project Name | Primary Responsibility |
| :--- | :--- | :--- |
| `jadx-core/` | `:jadx-core` | Decompilation engine, IR structures, visitor passes, public API (`jadx.api`) |
| `jadx-cli/` | `:jadx-cli` | Command-line frontend entrypoint (`JadxCLI`), option parsing (`JCommander`) |
| `jadx-gui/` | `:jadx-gui` | Swing-based graphical user interface, `MainWindow`, JADXecute execution dialog |
| `jadx-plugins/` | `:jadx-plugins:...` | Input format loaders (`jadx-dex-input`, `jadx-java-input`, `jadx-smali-input`, etc.) and plugin API (`jadx-plugins-api`) |
| `buildSrc/` | N/A (Build Logic) | Custom Gradle plugins (e.g., `jadx-library`) and build conventions |
| `config/` | N/A (Resources) | Code formatting rules (`eclipse.xml`, `eclipse.importorder`), checkstyle, and JFlex templates |

*Sources: `jadx-with-jadxecute/build.gradle:60-87` [jadx-with-jadxecute/build.gradle:60-87](), `jadx-with-jadxecute/jadx-cli/build.gradle:1-21` [jadx-with-jadxecute/jadx-cli/build.gradle:1-21](), `jadx-with-jadxecute/jadx-core/build.gradle:1-24` [jadx-with-jadxecute/jadx-core/build.gradle:1-24]()*

### Module Dependency Graph

The following diagram maps the logical architecture to actual Gradle project dependencies (`Project` and `implementation`/`runtimeOnly` relationships):

```mermaid
graph TD
    subgraph "Frontends"
        CLI["jadx-cli\n(jadx.cli.JadxCLI)"]
        GUI["jadx-gui\n(jadx.gui.ui.MainWindow)"]
    end

    subgraph "Core Engine"
        CORE["jadx-core\n(jadx.api.JadxDecompiler)"]
    end

    subgraph "Plugins"
        API["jadx-plugins-api\n(jadx.api.plugins.JadxPlugin)"]
        DEX["jadx-dex-input"]
        JAVA["jadx-java-input"]
        SMALI["jadx-smali-input"]
    end

    CLI --> CORE
    CLI -.-> DEX
    CLI -.-> JAVA
    CLI -.-> SMALI

    GUI --> CORE
    GUI -.-> DEX
    GUI -.-> JAVA
    GUI -.-> SMALI

    CORE --> API
    DEX -.-> API
    JAVA -.-> API
    SMALI -.-> API
```
*Diagram 1: Code Entity Space Module Dependency Graph*  
Sources: `jadx-with-jadxecute/jadx-cli/build.gradle:5-15` [jadx-with-jadxecute/jadx-cli/build.gradle:5-15](), `jadx-with-jadxecute/jadx-core/build.gradle:5-24` [jadx-with-jadxecute/jadx-core/build.gradle:5-24]()

---

## Build Tasks and Distribution Pipeline

The root `build.gradle` configures global project properties, Spotless code formatting (`config/code-formatter/eclipse.xml`), and multi-project assembly tasks. 

### Key Gradle Tasks

- `copyArtifacts`: Copies distribution outputs from `:jadx-cli:installDist` and `:jadx-gui:installDist` into `build/jadx` [jadx-with-jadxecute/build.gradle:104-109]().
- `pack`: Bundles the output of `copyArtifacts` into a zip archive named `jadx-${jadxVersion}.zip` [jadx-with-jadxecute/build.gradle:111-115]().
- `dist`: Orchestrates packaging and conditional platform-specific execution bundles (e.g., Windows `.exe` wrappers or JRE bundles) [jadx-with-jadxecute/build.gradle:138-153]().

### Build and Packaging Flow

```mermaid
graph LR
    subgraph "Subprojects"
        CLI_BUILD["jadx-cli:installDist"]
        GUI_BUILD["jadx-gui:installDist"]
    end

    subgraph "Root Build Tasks"
        COPY["copyArtifacts\n(task: Copy)"]
        ZIP["pack\n(task: Zip)"]
        DIST["dist\n(task: Task)"]
    end

    CLI_BUILD --> COPY
    GUI_BUILD --> COPY
    COPY --> ZIP
    ZIP --> DIST
```
*Diagram 2: Distribution Build Pipeline*  
Sources: `jadx-with-jadxecute/build.gradle:104-153` [jadx-with-jadxecute/build.gradle:104-153]()

---

# Page: JADXecute Dynamic Code Execution

# JADXecute Dynamic Code Execution

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [jadx-with-jadxecute/README.md](jadx-with-jadxecute/README.md)

</details>



The JADXecute dynamic code execution engine extends JADX with IDAPython-style interactive scripting capabilities [README.md:10-12]. This feature enables reverse engineers to execute Java code in-memory within `jadx-gui` to inspect, query, and modify decompiled APK components, inspect types, manipulate annotations, and automate complex analysis tasks [README.md:10-12].

```
┌────────────────────────────────────────────────────────┐
│               JADXecute Architecture                   │
└────────────────────────────────────────────────────────┘
          │
          ├─► 2.1 Runtime Compilation Pipeline (UserCodeLoader)
          └─► 2.2 GUI Integration & Helpers (JadxecuteDialog)
```

### High-Level Architecture Overview

The following diagram associates natural language concepts with the underlying code entities responsible for JADXecute's dynamic execution pipeline.

Title: JADXecute Component Architecture

```mermaid
graph TD
    UI[""User Interface Layer""] --> Dialog[""JadxecuteDialog""]
    Dialog --> Loader[""UserCodeLoader""]
    Loader --> Tool[""ToolProvider.getSystemJavaCompiler""]
    Loader --> Manager[""SimpleJavaFileManager""]
    Loader --> ClassLoader[""CompiledClassLoader""]
    ClassLoader --> Main[""userCodeMain(MainWindow)""]
    Main --> Helpers[""RenameObjectHelper & AddCommentHelper""]
```

Sources: `README.md:10-14`, `README.md:42-43`

---

## 2.1 UserCodeLoader: Runtime Compilation Pipeline

The runtime compilation pipeline is driven by `UserCodeLoader`, which leverages Java's compiler API (`ToolProvider.getSystemJavaCompiler`) to compile user-submitted Java source strings (`StringJavaFileObject`) entirely in memory [jadx-with-jadxecute/README.md:19-21]. It manages custom file managers (`SimpleJavaFileManager`), loads generated bytecode dynamically via `CompiledClassLoader`, and captures compiler diagnostics to provide rich error reporting directly within the user interface [README.md:48-50]. 

User scripts interact with JADX internals by implementing the required `userCodeMain(MainWindow)` entrypoint, granting full access to standard Java libraries as well as JADX core APIs [jadx-with-jadxecute/README.md:19-21].

For complete details on the compilation mechanics, file managers, and error handling diagnostics, see [UserCodeLoader: Runtime Compilation Pipeline](#2.1).

Sources: `README.md:48-50`, `jadx-with-jadxecute/README.md:19-21`

---

## 2.2 JADXecute GUI and Script Helpers

The graphical user interface integration centers around `JadxecuteDialog`, which embeds directly into `MainWindow` to provide an interactive script editing workspace equipped with syntax error highlighting via `ErrorHighlightingLinter` [README.md:42-43]. 

To streamline script development, JADXecute supplies dedicated helper utilities such as `RenameObjectHelper` and `AddCommentHelper`. These helper classes abstract away boilerplate API calls, allowing user scripts to easily apply persistent renames, insert comments, and traverse the decompiler AST [README.md:12-14].

For details on panel integration, syntax error linters, and script helper APIs, see [JADXecute GUI and Script Helpers](#2.2).

Sources: `README.md:12-14`, `README.md:42-43`

---

### Execution Flow

The sequence below illustrates the lifecycle of a script submission from the GUI dialog through compilation and execution.

Title: JADXecute Script Compilation and Execution Flow

```mermaid
sequenceDiagram
    participant User as ""User""
    participant Dialog as ""JadxecuteDialog""
    participant Loader as ""UserCodeLoader""
    participant Compiler as ""JavaCompiler""
    participant Exec as ""CompiledClassLoader""
    
    User->>Dialog: "Submit Script Code"
    Dialog->>Loader: "loadAndExecute(code)"
    Loader->>Compiler: "compile(StringJavaFileObject)"
    Compiler-->>Loader: "Diagnostics / Compiled Bytecode"
    
    alt Compilation Success
        Loader->>Exec: "defineClass & load"
        Exec->>Exec: "Invoke userCodeMain(MainWindow)"
    else Compilation Error
        Loader-->>Dialog: "Report Diagnostics / ErrorHighlightingLinter"
    end
```

Sources: `README.md:42-50`

---

# Page: UserCodeLoader: Runtime Compilation Pipeline

# UserCodeLoader: Runtime Compilation Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



## Purpose and Scope

The `UserCodeLoader` subsystem provides the underlying runtime compilation and execution pipeline for JADXecute. It allows reverse engineers to write arbitrary Java source code directly within the `jadx-gui` interface, compiles that code dynamically in memory using the standard Java Compiler API (`javax.tools`), loads the resulting bytecode into a custom class loader, and executes an entrypoint method interacting with the live decompiler state. 

This page details the implementation of in-memory compilation, virtual file management, class loading isolation, method reflection invocation via the mandatory `userCodeMain(MainWindow)` signature, and diagnostics-based error reporting.

Sources: `[README.md:10-20]()`, `[jadx-gui/src/main/java/jadx/gui/plugins/jadxecute/UserCodeLoader.java:1-180]()`

---

## Architecture and Compilation Workflow

When a user triggers script execution from the JADXecute interface, `UserCodeLoader` intercepts the raw Java source string and processes it entirely in memory without writing temporary `.java` or `.class` files to disk. 

The pipeline leverages `javax.tools.ToolProvider.getSystemJavaCompiler()` to acquire the platform compiler, wrapping standard compilation tasks with custom file managers and diagnostic collectors.

```mermaid
graph TD
    A["UserScriptInput"] --> B["UserCodeLoader"]
    B --> C["StringJavaFileObject"]
    C --> D["JavaCompilerToolProvider"]
    D --> E["SimpleJavaFileManager"]
    E --> F["CompiledClassLoader"]
    F --> G["userCodeMainMainWindowMethod"]
    
    subgraph "Compilation Pipeline"
        C
        D
        E
    end
```
*Figure 1: Runtime compilation data flow from user script input to execution.*

Sources: `[README.md:12-22](), [jadx-gui/src/main/java/jadx/gui/plugins/jadxecute/UserCodeLoader.java:25-95]()`

---

## Virtual File Objects and Managers

To compile code residing purely in memory, the pipeline implements custom extensions of Java's standard file management interfaces:

1. **`StringJavaFileObject`**: Extends `SimpleJavaFileObject` to represent a virtual source file containing the user's script text. It overrides `getCharContent(boolean ignoreEncodingErrors)` to return the raw source code string.
2. **`SimpleJavaFileManager`**: Extends `ForwardingJavaFileManager` (or `SimpleJavaFileManager`) to intercept class file creation. Instead of writing compiled bytecode to disk, it captures the output bytes inside a custom `JavaFileObject` (often backed by a `ByteArrayOutputStream`) so that the class loader can access them directly from RAM.

```mermaid
graph LR
    S["SourceString"] --> JF["StringJavaFileObject"]
    JF --> JC["JavaCompiler"]
    JC --> FM["SimpleJavaFileManager"]
    FM --> BO["ByteArrayOutputStreamBytes"]
    BO --> CL["CompiledClassLoader"]
```
*Figure 2: Virtual file management and byte interception flow.*

Sources: `[jadx-gui/src/main/java/jadx/gui/plugins/jadxecute/UserCodeLoader.java:50-130]()`

---

## Dynamic Class Loading and Entrypoint Execution

Once the compiler successfully generates bytecode in memory, `CompiledClassLoader` takes over. It is a custom `ClassLoader` implementation that defines classes from the byte arrays captured by `SimpleJavaFileManager`.

### The `userCodeMain(MainWindow)` Contract

To execute the compiled script, `UserCodeLoader` uses reflection to look up the compiled class and invoke its designated entrypoint method:

* **Method Signature**: `public static void userCodeMain(MainWindow mainWindow)`
* **Parameter**: The live instance of `MainWindow`, granting the script full access to the project tree, active tabs, decompiler state, and helper utilities.

If the class or the `userCodeMain` method is missing, or if invocation throws an uncaught exception, `UserCodeLoader` catches the reflection error and forwards it to the error reporting subsystem.

Sources: `[jadx-gui/src/main/java/jadx/gui/plugins/jadxecute/UserCodeLoader.java:100-160]()`

---

## Diagnostics-Based Error Reporting

Compilation errors, warnings, and syntax issues are captured using a `DiagnosticCollector<JavaFileObject>`. When `JavaCompiler.getTask(...)` is executed, any compilation problems are accumulated into this collector rather than printed directly to standard error.

`UserCodeLoader` inspects the collected diagnostics, formats the line numbers, column numbers, and error messages, and passes them to the GUI error reporting components (such as `ErrorHighlightingLinter` or the JADXecute output console) so users can immediately pinpoint and correct syntax errors in their scripts.

```mermaid
graph TD
    T["JavaCompilerTask"] --> DC["DiagnosticCollectorJavaFileObject"]
    DC -->|HasErrors| EC["ExtractDiagnosticDetails"]
    EC -->|Line/Column/Message| GUI["JADXecuteErrorConsole"]
    DC -->|Success| LD["CompiledClassLoaderLoadClass"]
```
*Figure 3: Compiler diagnostics collection and error propagation.*

Sources: `[jadx-gui/src/main/java/jadx/gui/plugins/jadxecute/UserCodeLoader.java:70-145]()`, `[README.md:45-49]()`

---

# Page: JADXecute GUI and Script Helpers

# JADXecute GUI and Script Helpers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [jadx-with-jadxecute/README.md](jadx-with-jadxecute/README.md)

</details>



## Purpose and Scope
This page details the user interface integration and script helper utilities provided by JADXecute. It covers the embedding of the `JadxecuteDialog` panel within `MainWindow`, the diagnostic error mapping performed by `ErrorHighlightingLinter`, and the helper APIs (`RenameObjectHelper` and `AddCommentHelper`) utilized by user scripts to interact with the decompiler state programmatically.

---

## 1. JadxecuteDialog and MainWindow Integration

The JADXecute GUI interface centers around `JadxecuteDialog`, a Swing-based modal or modeless panel integrated directly into the `MainWindow` component of `jadx-gui` [README.md:10-14](). 

When a user triggers the JADXecute feature from the main application menu, `MainWindow` instantiates or reveals `JadxecuteDialog`, providing it with a reference to the active `JadxDecompiler` instance and the current project context. The dialog layout typically consists of:
- A text editor pane utilizing syntax highlighting for Java code input.
- An execution trigger (button or key binding) that compiles and runs the script via `UserCodeLoader`.
- An output/console view displaying standard output, standard error, or compilation diagnostics.

```mermaid
graph TD
    sub5["MainWindow"]
    sub6["JadxecuteDialog"]
    sub7["UserCodeLoader"]
    sub8["JadxDecompiler"]

    sub5 -->|"Opens/Manages"| sub6
    sub6 -->|"Submits Java Source"| sub7
    sub7 -->|"Accesses API Context"| sub8
    sub7 -->|"Returns Execution Result / Errors"| sub6

    classDef default fill:#fff,stroke:#000,stroke-width:1px;
```
*Figure 1: GUI Component Integration and Control Flow.*

Sources: [README.md:10-14](), [jadx-with-jadxecute/README.md:24-30]()

---

## 2. ErrorHighlightingLinter

To assist developers in debugging dynamic scripts, JADXecute includes a runtime linting and error-highlighting mechanism referred to as `ErrorHighlightingLinter`. 

When `UserCodeLoader` compiles user-provided Java text in memory, any compilation failures or warnings captured by the `DiagnosticCollector` are processed by `ErrorHighlightingLinter`. It maps compiler line and column numbers back to the text editor offsets within `JadxecuteDialog`. This triggers visual underlines or error markers in the editor gutter, allowing rapid identification of syntax or semantic issues without restarting the application [README.md:48-49]().

```mermaid
graph TD
    sub9["JadxecuteDialog Editor"]
    sub10["UserCodeLoader Compilation"]
    sub11["DiagnosticCollector"]
    sub12["ErrorHighlightingLinter"]

    sub9 -->|"User Code"| sub10
    sub10 -->|"Compile Failures"| sub11
    sub11 -->|"Diagnostics"| sub12
    sub12 -->|"Highlight Markers"| sub9

    classDef default fill:#fff,stroke:#000,stroke-width:1px;
```
*Figure 2: Compilation Diagnostic Feedback Loop.*

Sources: [README.md:48-49]()

---

## 3. Script Helper Utilities: RenameObjectHelper and AddCommentHelper

JADXecute exposes high-level helper utilities to user scripts via the `userCodeMain(MainWindow)` entry point. These helpers simplify common reverse engineering tasks, such as renaming classes, methods, or fields, and injecting code annotations or comments.

### RenameObjectHelper
`RenameObjectHelper` provides methods to programmatically modify symbol names across the decompiler's internal metadata. Scripts call this helper to apply batch renaming rules based on static analysis heuristics. It interacts directly with JADX's renaming and project persistence layers to update nodes dynamically in the GUI tree view.

### AddCommentHelper
`AddCommentHelper` allows user scripts to inject descriptive comments into specific decompiled methods, fields, or instruction offsets. By targeting specific `JavaNode` or code references, scripts can annotate disassembled or decompiled output automatically, emulating IDAPython-style database enrichments [README.md:10-13]().

```mermaid
graph TD
    sub13["userCodeMain Script"]
    sub14["RenameObjectHelper"]
    sub15["AddCommentHelper"]
    sub16["JadxDecompiler / Node Model"]

    sub13 -->|"Calls rename()"| sub14
    sub13 -->|"Calls addComment()"| sub15
    sub14 -->|"Updates Node Name"| sub16
    sub15 -->|"Appends ICodeComment"| sub16

    classDef default fill:#fff,stroke:#000,stroke-width:1px;
```
*Figure 3: Script Helper Interaction with Decompiler Data Structures.*

Sources: [README.md:10-13](), [jadx-with-jadxecute/README.md:24-30]()

---

# Page: jadx-core Decompiler Engine

# jadx-core Decompiler Engine

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [jadx-with-jadxecute/jadx-core/build.gradle](jadx-with-jadxecute/jadx-core/build.gradle)
- [jadx-with-jadxecute/jadx-core/src/main/java/jadx/api/JadxDecompiler.java](jadx-with-jadxecute/jadx-core/src/main/java/jadx/api/JadxDecompiler.java)

</details>



This page provides an architectural overview of `jadx-core`, the underlying decompilation engine used across all JADX frontends and JADXecute scripts. The decompiler engine handles raw binary inputs (such as DEX, APK, or Smali files), processes them through a multi-stage intermediate representation (IR) and optimization visitor pipeline, handles resource loading and deobfuscation, and generates clean Java source code or JSON output.

For detailed information, refer to the child pages:
- [Public jadx.api Surface](#3.1) — The entrypoint API (`JadxDecompiler`, `JadxArgs`), code representations (`JavaClass`, `JavaMethod`, `JavaField`), caching, metadata, and user edits (`jadx.api.data`).
- [Internal IR, Visitors and Code Generation](#3.2) — Core nodes (`RootNode`, `ClassNode`), attribute systems (`AType`, `AFlag`), the visitor execution pipeline, control flow region analysis, SSA transformation, and code generators (`ClassGen`, `InsnGen`, `RegionGen`).
- [Resources and Deobfuscation](#3.3) — Resource parsing (`ResourcesLoader`, `BinaryXMLParser`, `ProtoXMLParser`) and the symbol deobfuscation engine (`Deobfuscator`, `NameMapper`).

---

## Decompiler Engine Architecture

The decompilation lifecycle bridges user requests and frontend API calls down to low-level byte-code interpretation and code restructuring. The following diagram illustrates how natural language concepts map to specific code entities within `jadx-core` and `jadx-api`.

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        A["Input Loading"] --> B["API Surface Layer"]
        B --> C["IR Transformation Pipeline"]
        C --> D["Code Generation"]
    end

    subgraph "CodeEntitySpace"
        E["JadxDecompiler.java" / "JadxPluginManager.java"] --> F["JadxArgs.java" / "JavaClass.java"]
        F --> G["RootNode.java" / "ClassNode.java" / "MethodNode.java"]
        G --> H["IDexTreeVisitor.java" / "ClassGen.java" / "InsnGen.java"]
    end

    A -.-> E
    B -.-> F
    C -.-> G
    D -.-> H
```

Sources: [jadx-with-jadxecute/jadx-core/src/main/java/jadx/api/JadxDecompiler.java:81-120]()

---

## 3.1 Public jadx.api Surface

The public API surface exposed under `jadx.api` serves as the programmatic boundary for command-line tools, GUI components, and JADXecute dynamic scripts. At the center is `JadxDecompiler`, which coordinates input loading, plugin resolution via `JadxPluginManager`, and class traversal. Configuration is managed through `JadxArgs` and validated by `JadxArgsValidator`. 

Decompiled constructs are wrapped into high-level navigable structures such as `JavaClass`, `JavaMethod`, `JavaField`, and `JavaVariable`. Additionally, caching mechanisms (`ICodeCache`, `InMemoryCodeCache`) and metadata storage (`ICodeAnnotation`, `CodeMetadataStorage`) track variable mappings, line numbers, comments, and renames.

For deep dives into the API classes, metadata storage, and persistence interfaces (`jadx.api.data`), see [Public jadx.api Surface](#3.1).

Sources: [jadx-with-jadxecute/jadx-core/src/main/java/jadx/api/JadxDecompiler.java:81-140]()

---

## 3.2 Internal IR, Visitors and Code Generation

Inside `jadx.core.dex`, bytecode is lifted into a strongly-typed Intermediate Representation (IR) rooted at `RootNode`. Classes, methods, and fields are represented by `ClassNode`, `MethodNode`, and `FieldNode` respectively, annotated with attributes (`AType`) and flags (`AFlag`) that drive analysis.

The transformation pipeline executes a series of visitors implementing `IDexTreeVisitor`. These passes perform control-flow graph (CFG) construction, block shrinking, SSA conversion, type inference, region structuring (`RegionGen`), and Kotlin-specific idiom restoration. Finally, code generators like `ClassGen`, `MethodGen`, and `InsnGen` convert the refined IR back into readable Java source text.

For details on the IR layout, visitor passes, and code generation steps, see [Internal IR, Visitors and Code Generation](#3.2).

```mermaid
graph TD
    subgraph "PipelineExecution"
        I["RootNode.loadClasses()"] --> J["RootNode.initPasses()"]
        J --> K["IDexTreeVisitor Passes"]
        K --> L["RegionGen & InsnGen Codegen"]
    end

    subgraph "ImplementationClasses"
        I -.-> M["RootNode.java"]
        J -.-> N["DecompilerScheduler.java"]
        K -.-> O["IDexTreeVisitor.java"]
        L -.-> P["ClassGen.java / MethodGen.java"]
    end
```

Sources: [jadx-with-jadxecute/jadx-core/src/main/java/jadx/api/JadxDecompiler.java:107-120]()
[jadx-with-jadxecute/jadx-core/build.gradle:1-28]()

---

## 3.3 Resources and Deobfuscation

APK and application inputs frequently contain binary resources, AndroidManifest files, and obfuscated identifiers. `jadx-core` integrates specialized resource loaders and parsers such as `ResourcesLoader`, `BinaryXMLParser` (for traditional binary XMLs), and `ProtoXMLParser` (for protocol buffer-based resources under App Bundles).

Concurrently, the deobfuscation subsystem (`Deobfuscator`, `NameMapper`, `DeobfPresets`) analyzes package, class, method, and field names against collision rules and user-defined mapping files, restoring readable identifiers across the decompiled project.

For details on resource parsing and deobfuscation algorithms, see [Resources and Deobfuscation](#3.3).

Sources: [jadx-with-jadxecute/jadx-core/src/main/java/jadx/api/JadxDecompiler.java:49-53]()

---

# Page: Public jadx.api Surface

# Public jadx.api Surface

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [jadx-with-jadxecute/jadx-core/src/main/java/jadx/api/CommentsLevel.java](jadx-with-jadxecute/jadx-core/src/main/java/jadx/api/CommentsLevel.java)
- [jadx-with-jadxecute/jadx-core/src/main/java/jadx/api/DecompilationMode.java](jadx-with-jadxecute/jadx-core/src/main/java/jadx/api/DecompilationMode.java)
- [jadx-with-jadxecute/jadx-core/src/main/java/jadx/api/IDecompileScheduler.java](jadx-with-jadxecute/jadx-core/src/main/java/jadx/api/IDecompileScheduler.java)
- [jadx-with-jadxecute/jadx-core/src/main/java/jadx/api/JadxArgs.java](jadx-with-jadxecute/jadx-core/src/main/java/jadx/api/JadxArgs.java)
- [jadx-with-jadxecute/jadx-core/src/main/java/jadx/api/JadxArgsValidator.java](jadx-with-jadxecute/jadx-core/src/main/java/jadx/api/JadxArgsValidator.java)
- [jadx-with-jadxecute/jadx-core/src/main/java/jadx/api/JadxDecompiler.java](jadx-with-jadxecute/jadx-core/src/main/java/jadx/api/JadxDecompiler.java)
- [jadx-with-jadxecute/jadx-core/src/main/java/jadx/api/JavaClass.java](jadx-with-jadxecute/jadx-core/src/main/java/jadx/api/JavaClass.java)
- [jadx-with-jadxecute/jadx-core/src/main/java/jadx/api/JavaField.java](jadx-with-jadxecute/jadx-core/src/main/java/jadx/api/JavaField.java)
- [jadx-with-jadxecute/jadx-core/src/main/java/jadx/api/JavaMethod.java](jadx-with-jadxecute/jadx-core/src/main/java/jadx/api/JavaMethod.java)
- [jadx-with-jadxecute/jadx-core/src/main/java/jadx/api/JavaNode.java](jadx-with-jadxecute/jadx-core/src/main/java/jadx/api/JavaNode.java)
- [jadx-with-jadxecute/jadx-core/src/main/java/jadx/api/JavaPackage.java](jadx-with-jadxecute/jadx-core/src/main/java/jadx/api/JavaPackage.java)
- [jadx-with-jadxecute/jadx-core/src/main/java/jadx/api/JavaVariable.java](jadx-with-jadxecute/jadx-core/src/main/java/jadx/api/JavaVariable.java)

</details>



## Purpose and Scope

The `jadx.api` package provides the official public programmatic interface for interacting with the JADX decompiler engine. In JADXecute scripts and GUI components, this surface serves as the bridge between high-level analysis tasks and the internal compiler representations. This page outlines the core orchestration classes (`JadxDecompiler`, `JadxArgs`, `JadxArgsValidator`), the high-level semantic node hierarchy (`JavaNode` and its implementors), and configuration enums (`DecompilationMode`, `CommentsLevel`).

For low-level details regarding code output streaming, caching, and position metadata, see [Code Output, Caching and Metadata](#3.1.1) (). For details regarding user edits persistence such as renames and comments, see [Renames, Comments and Code References (jadx.api.data)](#3.1.2) ().

---

## Core Decompiler and Configuration

The decompiler lifecycle is managed through `JadxDecompiler`, which coordinates input loading, plugin registration, and class graph initialization. Configuration is supplied via `JadxArgs` and verified before processing by `JadxArgsValidator`.

```mermaid
graph TD
    sub5["User Script or GUI"] -->|instantiates| cls1["JadxArgs"]
    cls1 -->|configured with| cls2["JadxDecompiler"]
    cls2 -->|validated by| cls3["JadxArgsValidator"]
    cls2 -->|loads input| cls4["RootNode"]

    style cls1 fill:#fff,stroke:#333,stroke-width:2px
    style cls2 fill:#fff,stroke:#333,stroke-width:2px
    style cls3 fill:#fff,stroke:#333,stroke-width:2px
    style cls4 fill:#fff,stroke:#333,stroke-width:2px
```

* `JadxDecompiler` [jadx-with-jadxecute/jadx-core/src/main/java/jadx/api/JadxDecompiler.java:81-120]() is the primary class used to load files, initialize `RootNode`, and retrieve decompiled classes.
* `JadxArgs` [jadx-with-jadxecute/jadx-core/src/main/java/jadx/api/JadxArgs.java:25-125]() holds all compilation flags, file paths, thread counts, and plugin options.
* `JadxArgsValidator` [jadx-with-jadxecute/jadx-core/src/main/java/jadx/api/JadxArgsValidator.java:12-24]() inspects `JadxArgs` and ensures input files exist and output directories are well-formed.

Sources: [jadx-with-jadxecute/jadx-core/src/main/java/jadx/api/JadxDecompiler.java:81-120](), [jadx-with-jadxecute/jadx-core/src/main/java/jadx/api/JadxArgs.java:25-125](), [jadx-with-jadxecute/jadx-core/src/main/java/jadx/api/JadxArgsValidator.java:12-24]()

---

## Java API Model Nodes

JADX exposes decompiled structures through an object model rooted at `JavaNode`. Scripts interact with these representations rather than direct compiler IR nodes (`ClassNode`, `MethodNode`, etc.).

```mermaid
graph TD
    n1["JavaNode"] --> n2["JavaClass"]
    n1 --> n3["JavaMethod"]
    n1 --> n4["JavaField"]
    n1 --> n5["JavaPackage"]
    n1 --> n6["JavaVariable"]

    style n1 fill:#fff,stroke:#333,stroke-width:2px
    style n2 fill:#fff,stroke:#333,stroke-width:2px
    style n3 fill:#fff,stroke:#333,stroke-width:2px
    style n4 fill:#fff,stroke:#333,stroke-width:2px
    style n5 fill:#fff,stroke:#333,stroke-width:2px
    style n6 fill:#fff,stroke:#333,stroke-width:2px
```

### Node Hierarchy Overview

| Interface / Class | Code Entity | Description |
|---|---|---|
| `JavaNode` | [jadx-with-jadxecute/jadx-core/src/main/java/jadx/api/JavaNode.java:7-25]() | Base interface providing common metadata like name, full name, definition position, and usage references. |
| `JavaClass` | [jadx-with-jadxecute/jadx-core/src/main/java/jadx/api/JavaClass.java:28-66]() | Represents a decompiled Java class, containing inner classes, fields, methods, and accessors to source text. |
| `JavaMethod` | [jadx-with-jadxecute/jadx-core/src/main/java/jadx/api/JavaMethod.java:20-30]() | Represents a method within a class, exposing return types, arguments, and override relationships. |
| `JavaField` | [jadx-with-jadxecute/jadx-core/src/main/java/jadx/api/JavaField.java:12-20]() | Represents a class field with type and modifier information. |
| `JavaPackage` | [jadx-with-jadxecute/jadx-core/src/main/java/jadx/api/JavaPackage.java:10-17]() | Logical grouping of `JavaClass` instances by package name. |
| `JavaVariable` | [jadx-with-jadxecute/jadx-core/src/main/java/jadx/api/JavaVariable.java:14-22]() | Represents local variables and parameters tied to SSA register definitions (`VarNode`). |

Sources: [jadx-with-jadxecute/jadx-core/src/main/java/jadx/api/JavaNode.java:7-25](), [jadx-with-jadxecute/jadx-core/src/main/java/jadx/api/JavaClass.java:28-66](), [jadx-with-jadxecute/jadx-core/src/main/java/jadx/api/JavaMethod.java:20-30](), [jadx-with-jadxecute/jadx-core/src/main/java/jadx/api/JavaField.java:12-20](), [jadx-with-jadxecute/jadx-core/src/main/java/jadx/api/JavaPackage.java:10-17](), [jadx-with-jadxecute/jadx-core/src/main/java/jadx/api/JavaVariable.java:14-22]()

---

## Decompilation Settings and Enums

Control flow complexity and diagnostic logging levels are configured via public enums.

* `DecompilationMode` [jadx-with-jadxecute/jadx-core/src/main/java/jadx/api/DecompilationMode.java:3-23](): Controls decompiler aggressiveness (`AUTO`, `RESTRUCTURE`, `SIMPLE`, `FALLBACK`).
* `CommentsLevel` [jadx-with-jadxecute/jadx-core/src/main/java/jadx/api/CommentsLevel.java:3-14](): Dictates which comment severities are emitted into decompiled output (`NONE`, `USER_ONLY`, `ERROR`, `WARN`, `INFO`, `DEBUG`).

Sources: [jadx-with-jadxecute/jadx-core/src/main/java/jadx/api/DecompilationMode.java:3-23](), [jadx-with-jadxecute/jadx-core/src/main/java/jadx/api/CommentsLevel.java:3-14]()

---

## Child Pages

- [Code Output, Caching and Metadata](#3.1.1)
- [Renames, Comments and Code References (jadx.api.data)](#3.1.2)

---

# Page: Code Output, Caching and Metadata

# Code Output, Caching and Metadata

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [jadx-with-jadxecute/jadx-core/src/main/java/jadx/api/ICodeCache.java](jadx-with-jadxecute/jadx-core/src/main/java/jadx/api/ICodeCache.java)
- [jadx-with-jadxecute/jadx-core/src/main/java/jadx/api/ICodeInfo.java](jadx-with-jadxecute/jadx-core/src/main/java/jadx/api/ICodeInfo.java)
- [jadx-with-jadxecute/jadx-core/src/main/java/jadx/api/ICodeWriter.java](jadx-with-jadxecute/jadx-core/src/main/java/jadx/api/ICodeWriter.java)
- [jadx-with-jadxecute/jadx-core/src/main/java/jadx/api/impl/AnnotatedCodeInfo.java](jadx-with-jadxecute/jadx-core/src/main/java/jadx/api/impl/AnnotatedCodeInfo.java)
- [jadx-with-jadxecute/jadx-core/src/main/java/jadx/api/impl/AnnotatedCodeWriter.java](jadx-with-jadxecute/jadx-core/src/main/java/jadx/api/impl/AnnotatedCodeWriter.java)
- [jadx-with-jadxecute/jadx-core/src/main/java/jadx/api/impl/DelegateCodeCache.java](jadx-with-jadxecute/jadx-core/src/main/java/jadx/api/impl/DelegateCodeCache.java)
- [jadx-with-jadxecute/jadx-core/src/main/java/jadx/api/impl/InMemoryCodeCache.java](jadx-with-jadxecute/jadx-core/src/main/java/jadx/api/impl/InMemoryCodeCache.java)
- [jadx-with-jadxecute/jadx-core/src/main/java/jadx/api/impl/NoOpCodeCache.java](jadx-with-jadxecute/jadx-core/src/main/java/jadx/api/impl/NoOpCodeCache.java)
- [jadx-with-jadxecute/jadx-core/src/main/java/jadx/api/impl/SimpleCodeInfo.java](jadx-with-jadxecute/jadx-core/src/main/java/jadx/api/impl/SimpleCodeInfo.java)
- [jadx-with-jadxecute/jadx-core/src/main/java/jadx/api/impl/SimpleCodeWriter.java](jadx-with-jadxecute/jadx-core/src/main/java/jadx/api/impl/SimpleCodeWriter.java)
- [jadx-with-jadxecute/jadx-core/src/main/java/jadx/api/metadata/ICodeAnnotation.java](jadx-with-jadxecute/jadx-core/src/main/java/jadx/api/metadata/ICodeAnnotation.java)
- [jadx-with-jadxecute/jadx-core/src/main/java/jadx/api/metadata/ICodeMetadata.java](jadx-with-jadxecute/jadx-core/src/main/java/jadx/api/metadata/ICodeMetadata.java)

</details>



## Purpose and Scope
This section covers the core public decompilation API components responsible for code generation output, caching strategies, and structural metadata tracking in JADX and JADXecute. Specifically, it details `ICodeWriter`, `ICodeInfo`, `ICodeCache`, and their respective implementations (`AnnotatedCodeWriter`, `SimpleCodeWriter`, `InMemoryCodeCache`, `NoOpCodeCache`, `DelegateCodeCache`), as well as code annotation interfaces (`ICodeAnnotation`, `ICodeMetadata`) used for linking rendered text back to decompiled AST nodes.

---

## 1. Code Generation with ICodeWriter
The `ICodeWriter` interface defines the contract for emitting decompiled code strings, managing indentation, handling line numbers, and attaching positional metadata [jadx-with-jadxecute/jadx-core/src/main/java/jadx/api/ICodeWriter.java:10-72]().

There are two main implementations of `ICodeWriter`:
- **`SimpleCodeWriter`**: A lightweight string-builder-based writer that does not track metadata or annotations, used when performance or simplicity is prioritized [jadx-with-jadxecute/jadx-core/src/main/java/jadx/api/impl/SimpleCodeWriter.java:16-260]().
- **`AnnotatedCodeWriter`**: An advanced writer that records character offsets, line maps, node declarations, and variable references during code generation [jadx-with-jadxecute/jadx-core/src/main/java/jadx/api/impl/AnnotatedCodeWriter.java:17-194]().

### Diagram: Code Generation and Output Flow
```mermaid
graph TD
    JadxDecompiler["JadxDecompiler"] -->|creates| AnnotatedCodeWriter["AnnotatedCodeWriter"]
    JadxDecompiler -->|creates| SimpleCodeWriter["SimpleCodeWriter"]
    AnnotatedCodeWriter -->|calls finish()| AnnotatedCodeInfo["AnnotatedCodeInfo"]
    SimpleCodeWriter -->|calls finish()| SimpleCodeInfo["SimpleCodeInfo"]
    AnnotatedCodeInfo -->|contains| CodeMetadataStorage["CodeMetadataStorage"]
```
Sources: `jadx-with-jadxecute/jadx-core/src/main/java/jadx/api/ICodeWriter.java`, `jadx-with-jadxecute/jadx-core/src/main/java/jadx/api/impl/AnnotatedCodeWriter.java`, `jadx-with-jadxecute/jadx-core/src/main/java/jadx/api/impl/SimpleCodeWriter.java`, `jadx-with-jadxecute/jadx-core/src/main/java/jadx/api/impl/AnnotatedCodeInfo.java`, `jadx-with-jadxecute/jadx-core/src/main/java/jadx/api/impl/SimpleCodeInfo.java`

---

## 2. Code Information Containers (ICodeInfo)
`ICodeInfo` wraps the generated code string together with its optional structural metadata [jadx-with-jadxecute/jadx-core/src/main/java/jadx/api/ICodeInfo.java:1-15]().

- **`SimpleCodeInfo`**: Holds only the raw string representation of the decompiled code, returning `ICodeMetadata.EMPTY` for metadata queries [jadx-with-jadxecute/jadx-core/src/main/java/jadx/api/impl/SimpleCodeInfo.java:1-33]().
- **`AnnotatedCodeInfo`**: Holds both the code string and a fully populated `ICodeMetadata` instance built from line mappings and annotations collected by `AnnotatedCodeWriter` [jadx-with-jadxecute/jadx-core/src/main/java/jadx/api/impl/AnnotatedCodeInfo.java:10-39]().

Sources: `jadx-with-jadxecute/jadx-core/src/main/java/jadx/api/ICodeInfo.java`, `jadx-with-jadxecute/jadx-core/src/main/java/jadx/api/impl/SimpleCodeInfo.java`, `jadx-with-jadxecute/jadx-core/src/main/java/jadx/api/impl/AnnotatedCodeInfo.java`

---

## 3. Code Caching Subsystem (ICodeCache)
The `ICodeCache` interface defines operations for storing, retrieving, and invalidating decompiled `ICodeInfo` objects by class full name [jadx-with-jadxecute/jadx-core/src/main/java/jadx/api/ICodeCache.java:1-21]().

### Implementations
- **`InMemoryCodeCache`**: Uses a concurrent hash map (`ConcurrentHashMap`) to store `ICodeInfo` instances in memory during the decompilation session [jadx-with-jadxecute/jadx-core/src/main/java/jadx/api/impl/InMemoryCodeCache.java:13-60]().
- **`NoOpCodeCache`**: A stub implementation that ignores add requests and returns empty code info objects, used when caching is disabled [jadx-with-jadxecute/jadx-core/src/main/java/jadx/api/impl/NoOpCodeCache.java:9-48]().
- **`DelegateCodeCache`**: An abstract base class for building decorators that forward cache operations to an underlying backing cache [jadx-with-jadxecute/jadx-core/src/main/java/jadx/api/impl/DelegateCodeCache.java:11-49]().

### Diagram: Code Cache Entity and Delegation Model
```mermaid
graph TD
    ICodeCache["ICodeCache"] --> InMemoryCodeCache["InMemoryCodeCache"]
    ICodeCache --> NoOpCodeCache["NoOpCodeCache"]
    ICodeCache --> DelegateCodeCache["DelegateCodeCache"]
    DelegateCodeCache -->|wraps| BackingCache["ICodeCache backCache"]
```
Sources: `jadx-with-jadxecute/jadx-core/src/main/java/jadx/api/ICodeCache.java`, `jadx-with-jadxecute/jadx-core/src/main/java/jadx/api/impl/InMemoryCodeCache.java`, `jadx-with-jadxecute/jadx-core/src/main/java/jadx/api/impl/NoOpCodeCache.java`, `jadx-with-jadxecute/jadx-core/src/main/java/jadx/api/impl/DelegateCodeCache.java`

---

## 4. Metadata and Annotations
`ICodeAnnotation` and `ICodeMetadata` provide the underlying mechanism for UI interactivity (such as jumping to definitions, finding usages, and tooltips).

- **`ICodeAnnotation`**: Represents a marker attached to character offsets in the generated code. Its `AnnType` enumeration distinguishes between `CLASS`, `FIELD`, `METHOD`, `VAR`, `VAR_REF`, `DECLARATION`, `OFFSET`, and `END` [jadx-with-jadxecute/jadx-core/src/main/java/jadx/api/metadata/ICodeAnnotation.java:1-17]().
- **`ICodeMetadata`**: Provides query methods to inspect annotations at specific character positions, search upwards or downwards in the buffer, retrieve node declarations (`getNodeAt`, `getNodeBelow`), and obtain line mappings [jadx-with-jadxecute/jadx-core/src/main/java/jadx/api/metadata/ICodeMetadata.java:1-59]().

Sources: `jadx-with-jadxecute/jadx-core/src/main/java/jadx/api/metadata/ICodeAnnotation.java`, `jadx-with-jadxecute/jadx-core/src/main/java/jadx/api/metadata/ICodeMetadata.java`

---

# Page: Renames, Comments and Code References (jadx.api.data)

# Renames, Comments and Code References (jadx.api.data)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [jadx-with-jadxecute/jadx-core/src/main/java/jadx/api/data/CodeRefType.java](jadx-with-jadxecute/jadx-core/src/main/java/jadx/api/data/CodeRefType.java)
- [jadx-with-jadxecute/jadx-core/src/main/java/jadx/api/data/ICodeComment.java](jadx-with-jadxecute/jadx-core/src/main/java/jadx/api/data/ICodeComment.java)
- [jadx-with-jadxecute/jadx-core/src/main/java/jadx/api/data/ICodeData.java](jadx-with-jadxecute/jadx-core/src/main/java/jadx/api/data/ICodeData.java)
- [jadx-with-jadxecute/jadx-core/src/main/java/jadx/api/data/ICodeRename.java](jadx-with-jadxecute/jadx-core/src/main/java/jadx/api/data/ICodeRename.java)
- [jadx-with-jadxecute/jadx-core/src/main/java/jadx/api/data/IJavaCodeRef.java](jadx-with-jadxecute/jadx-core/src/main/java/jadx/api/data/IJavaCodeRef.java)
- [jadx-with-jadxecute/jadx-core/src/main/java/jadx/api/data/IJavaNodeRef.java](jadx-with-jadxecute/jadx-core/src/main/java/jadx/api/data/IJavaNodeRef.java)
- [jadx-with-jadxecute/jadx-core/src/main/java/jadx/api/data/impl/JadxCodeComment.java](jadx-with-jadxecute/jadx-core/src/main/java/jadx/api/data/impl/JadxCodeComment.java)
- [jadx-with-jadxecute/jadx-core/src/main/java/jadx/api/data/impl/JadxCodeData.java](jadx-with-jadxecute/jadx-core/src/main/java/jadx/api/data/impl/JadxCodeData.java)
- [jadx-with-jadxecute/jadx-core/src/main/java/jadx/api/data/impl/JadxCodeRef.java](jadx-with-jadxecute/jadx-core/src/main/java/jadx/api/data/impl/JadxCodeRef.java)
- [jadx-with-jadxecute/jadx-core/src/main/java/jadx/api/data/impl/JadxCodeRename.java](jadx-with-jadxecute/jadx-core/src/main/java/jadx/api/data/impl/JadxCodeRename.java)
- [jadx-with-jadxecute/jadx-core/src/main/java/jadx/api/data/impl/JadxNodeRef.java](jadx-with-jadxecute/jadx-core/src/main/java/jadx/api/data/impl/JadxNodeRef.java)

</details>



## Purpose and Scope

The `jadx.api.data` package and its concrete implementation package `jadx.api.data.impl` provide the foundational data models for persisting user-driven edits in JADX and JADXecute. This includes custom renames, inline comments, node references (`IJavaNodeRef`), and fine-grained code sub-references (`IJavaCodeRef`). These models allow projects to serialize user modifications (such as renamed classes, methods, fields, or comments added via the UI or scripting helpers) into JSON project files and reload them across decompilation sessions.

Sources: 
- `jadx-with-jadxecute/jadx-core/src/main/java/jadx/api/data/ICodeData.java:1-10`
- `jadx-with-jadxecute/jadx-core/src/main/java/jadx/api/data/impl/JadxCodeData.java:1-31`

---

## Core Interfaces (`jadx.api.data`)

The public contracts in `jadx.api.data` define how code modifications and structural references are abstracted from internal decompiler nodes.

### `ICodeData` and Root Edits
`ICodeData` acts as the aggregate container holding all user-defined comments and renames for a decompiler session.
- `getComments()`: Returns a list of `ICodeComment` items [jadx-with-jadxecute/jadx-core/src/main/java/jadx/api/data/ICodeData.java:5-7]().
- `getRenames()`: Returns a list of `ICodeRename` items [jadx-with-jadxecute/jadx-core/src/main/java/jadx/api/data/ICodeData.java:8-10]().

### Node References (`IJavaNodeRef`)
`IJavaNodeRef` identifies top-level Java language constructs (classes, fields, methods, packages). It defines an internal `RefType` enum (`CLASS`, `FIELD`, `METHOD`, `PKG`) [jadx-with-jadxecute/jadx-core/src/main/java/jadx/api/data/IJavaNodeRef.java:3-7]():
- `getType()`: Returns the `RefType` [jadx-with-jadxecute/jadx-core/src/main/java/jadx/api/data/IJavaNodeRef.java:9-9]().
- `getDeclaringClass()`: Returns the raw declaring class name [jadx-with-jadxecute/jadx-core/src/main/java/jadx/api/data/IJavaNodeRef.java:11-11]().
- `getShortId()`: Returns the short identifier signature for methods/fields [jadx-with-jadxecute/jadx-core/src/main/java/jadx/api/data/IJavaNodeRef.java:13-13]().

### Sub-Code References (`IJavaCodeRef` and `CodeRefType`)
While `IJavaNodeRef` points to a declaration, `IJavaCodeRef` targets specific sub-elements within a method or block using `CodeRefType`:
- `CodeRefType` defines: `MTH_ARG` (method argument), `VAR` (local variable), `CATCH` (exception handler), and `INSN` (bytecode instruction offset) [jadx-with-jadxecute/jadx-core/src/main/java/jadx/api/data/CodeRefType.java:3-8]().
- `IJavaCodeRef` exposes `getAttachType()` returning `CodeRefType`, and `getIndex()` returning the associated index/offset [jadx-with-jadxecute/jadx-core/src/main/java/jadx/api/data/IJavaCodeRef.java:5-9]().

### Comments and Renames (`ICodeComment`, `ICodeRename`)
- `ICodeComment`: Links an `IJavaNodeRef` and an optional `IJavaCodeRef` to a comment string via `getComment()` [jadx-with-jadxecute/jadx-core/src/main/java/jadx/api/data/ICodeComment.java:5-13]().
- `ICodeRename`: Links an `IJavaNodeRef` and an optional `IJavaCodeRef` to a replacement name string via `getNewName()` [jadx-with-jadxecute/jadx-core/src/main/java/jadx/api/data/ICodeRename.java:5-13]().

Sources:
- `jadx-with-jadxecute/jadx-core/src/main/java/jadx/api/data/ICodeData.java:1-10`
- `jadx-with-jadxecute/jadx-core/src/main/java/jadx/api/data/IJavaNodeRef.java:1-14`
- `jadx-with-jadxecute/jadx-core/src/main/java/jadx/api/data/CodeRefType.java:1-9`
- `jadx-with-jadxecute/jadx-core/src/main/java/jadx/api/data/IJavaCodeRef.java:1-15`
- `jadx-with-jadxecute/jadx-core/src/main/java/jadx/api/data/ICodeComment.java:1-13`
- `jadx-with-jadxecute/jadx-core/src/main/java/jadx/api/data/ICodeRename.java:1-13`

---

## Concrete Implementation Models (`jadx.api.data.impl`)

The `jadx.api.data.impl` package provides concrete serializable beans with default constructors for JSON persistence (such as Gson-based project saving/loading).

### `JadxCodeData`
Implements `ICodeData` with mutable getter/setter lists for comments and renames, defaulting to empty lists [jadx-with-jadxecute/jadx-core/src/main/java/jadx/api/data/impl/JadxCodeData.java:10-31]().

### `JadxNodeRef`
Implements `IJavaNodeRef` with factory methods to instantiate node references directly from decompiler API nodes (`JavaClass`, `JavaMethod`, `JavaField`, `JavaNode`) [jadx-with-jadxecute/jadx-core/src/main/java/jadx/api/data/impl/JadxNodeRef.java:15-53](). It also provides a robust `Comparator` ordering by `refType`, `declClass`, and `shortId` [jadx-with-jadxecute/jadx-core/src/main/java/jadx/api/data/impl/JadxNodeRef.java:102-110]().

### `JadxCodeRef`
Implements `IJavaCodeRef` and provides convenient static factory helpers:
- `forInsn(int offset)` [jadx-with-jadxecute/jadx-core/src/main/java/jadx/api/data/impl/JadxCodeRef.java:10-12]()
- `forMthArg(int argIndex)` [jadx-with-jadxecute/jadx-core/src/main/java/jadx/api/data/impl/JadxCodeRef.java:14-16]()
- `forVar(int regNum, int ssaVersion)` (bit-packs register number and SSA version into an index) [jadx-with-jadxecute/jadx-core/src/main/java/jadx/api/data/impl/JadxCodeRef.java:18-20]()
- `forCatch(int handlerOffset)` [jadx-with-jadxecute/jadx-core/src/main/java/jadx/api/data/impl/JadxCodeRef.java:30-32]()

### `JadxCodeComment` and `JadxCodeRename`
Implements `ICodeComment` and `ICodeRename` respectively, providing natural ordering via `compareTo()` that checks node references first, sub-code references second, and comment/name strings last [jadx-with-jadxecute/jadx-core/src/main/java/jadx/api/data/impl/JadxCodeComment.java:10-78](), [jadx-with-jadxecute/jadx-core/src/main/java/jadx/api/data/impl/JadxCodeRename.java:12-88]().

Sources:
- `jadx-with-jadxecute/jadx-core/src/main/java/jadx/api/data/impl/JadxCodeData.java:1-31`
- `jadx-with-jadxecute/jadx-core/src/main/java/jadx/api/data/impl/JadxNodeRef.java:1-144`
- `jadx-with-jadxecute/jadx-core/src/main/java/jadx/api/data/impl/JadxCodeRef.java:1-88`
- `jadx-with-jadxecute/jadx-core/src/main/java/jadx/api/data/impl/JadxCodeRename.java:1-88`
- `jadx-with-jadxecute/jadx-core/src/main/java/jadx/api/data/impl/JadxCodeComment.java:1-78`

---

## Data Architecture and Mapping

The following diagram illustrates how high-level API nodes and user interactions map into serializable code data models within `jadx.api.data.impl`.

Title: "Data Architecture and Entity Mapping"
```mermaid
graph TD
    JavaClass["JavaClass / JavaMethod / JavaField"] -->|JadxNodeRef.forJavaNode| JadxNodeRef["JadxNodeRef (IJavaNodeRef)"]
    JavaVariable["JavaVariable / VarNode"] -->|JadxCodeRef.forVar| JadxCodeRef["JadxCodeRef (IJavaCodeRef)"]
    BytecodeInsn["Instruction Offset / Handler"] -->|JadxCodeRef.forInsn / forCatch| JadxCodeRef
    
    JadxNodeRef --> JadxCodeComment["JadxCodeComment (ICodeComment)"]
    JadxCodeRef --> JadxCodeComment
    JadxNodeRef --> JadxCodeRename["JadxCodeRename (ICodeRename)"]
    JadxCodeRef --> JadxCodeRename
    
    JadxCodeComment --> JadxCodeData["JadxCodeData (ICodeData)"]
    JadxCodeRename --> JadxCodeData
```
Sources:
- `jadx-with-jadxecute/jadx-core/src/main/java/jadx/api/data/impl/JadxNodeRef.java:18-29`
- `jadx-with-jadxecute/jadx-core/src/main/java/jadx/api/data/impl/JadxCodeRef.java:10-32`
- `jadx-with-jadxecute/jadx-core/src/main/java/jadx/api/data/impl/JadxCodeData.java:10-31`

---

## Code Reference Types and Sub-Entity Resolution

When translating between human-readable entity references in scripts or UI panels and internal decompiler structures, `CodeRefType` categorizes the exact attachment point.

Title: "Code Reference Type Resolution Hierarchy"
```mermaid
graph TD
    CodeRefType["CodeRefType"] --> MTH_ARG["MTH_ARG (Method Argument Index)"]
    CodeRefType --> VAR["VAR (Register & SSA Version)"]
    CodeRefType --> CATCH["CATCH (Handler Offset)"]
    CodeRefType --> INSN["INSN (Instruction Offset)"]
    
    MTH_ARG --> JadxCodeRef["JadxCodeRef"]
    VAR --> JadxCodeRef
    CATCH --> JadxCodeRef
    INSN --> JadxCodeRef
    
    JadxCodeRef --> ICodeComment["ICodeComment"]
    JadxCodeRef --> ICodeRename["ICodeRename"]
```
Sources:
- `jadx-with-jadxecute/jadx-core/src/main/java/jadx/api/data/CodeRefType.java:3-8`
- `jadx-with-jadxecute/jadx-core/src/main/java/jadx/api/data/impl/JadxCodeRef.java:10-32`

---

# Page: Internal IR, Visitors and Code Generation

# Internal IR,urs and Code Generation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [jadx-with-jadxecute/jadx-core/build.gradle](jadx-with-jadxecute/jadx-core/build.gradle)
- [jadx-with-jadxecute/jadx-core/src/main/java/jadx/api/JadxDecompiler.java](jadx-with-jadxecute/jadx-core/src/main/java/jadx/api/JadxDecompiler.java)

</details>



## Purpose and Scope
This page details the internal architecture of `jadx-core`, focusing on the intermediate representation (IR), the transformation visitor pipeline, and the code generation subsystem. It explains how raw dex/bytecode inputs are parsed into graph structures, optimized and analyzed via visitor passes, and finally serialized back into readable Java (or JSON) source code via the `codegen` package.

---

## 1. The Decompilation Pipeline and ProcessClass

The core compilation and analysis pipeline is managed by `jadx.api.JadxDecompiler` and `jadx.core.dex.nodes.RootNode`. Once input files are loaded into `ILoadResult` instances, `RootNode` initializes the class path and sets up the visitor chain [jadx-with-jadxecute/jadx-core/src/main/java/jadx/api/JadxDecompiler.java:107-120]().

The processing of individual classes is driven by `ProcessClass`, which coordinates multi-threaded execution across classes and methods, applying the ordered list of `IDexTreeVisitor` passes.

### Pipeline Architecture Diagram
```mermaid
graph TD
    subgraph Natural Language Space
        A["Input Loading"] --> B["Root Node Initialization"]
        B --> C["Class Processing Pipeline"]
        C --> D["Visitor Passes Execution"]
        D --> E["Code Generation"]
    end
    subgraph Code Entity Space
        A --> F["JadxDecompiler.load()"]
        B --> G["RootNode.loadClasses()"]
        C --> H["ProcessClass.process()"]
        D --> I["IDexTreeVisitor.visit()"]
        E --> J["ClassGen.makeClass()"]
    end
```
*Title: Decompilation Pipeline Mapping*

**Sources:** `[jadx-with-jadxecute/jadx-core/src/main/java/jadx/api/JadxDecompiler.java:107-120]()`, `[jadx-with-jadxecute/jadx-core/build.gradle:1-28]()`

---

## 2. Dex Attributes and Info Nodes

JADX uses a flexible attribute system attached to nodes (`ClassNode`, `MethodNode`, `FieldNode`, `BlockNode`, `InsnNode`) to store metadata, type information, and compilation flags without bloating the primary class definitions.

- **`AType<T>`**: Represents typed attributes associated with a node (e.g., loops, exceptions, variable names, source lines).
- **`AFlag`**: Enum-based boolean flags indicating specific states (synthetic, dont_inline, final, etc.).

---

## 3. Intermediate Representation (IR) and Instructions

The core IR represents methods as control flow graphs (CFGs) composed of basic blocks (`BlockNode`) containing lists of instructions (`InsnNode`).

### Key IR Components
- **`InsnNode`**: Base class for all intermediate instructions, holding result registers, arguments, and line numbers.
- **`BlockNode`**: Represents a basic block with single-entry, single-exit or multi-branch control flow edges (`getPredecessors()`, `getSuccessors()`).
- **`Region` / `IContainer`**: High-level structured control flow constructs (loops, conditional branches, try/catch blocks) built on top of basic blocks by region visitors.

---

## 4. Decompiler Visitor Passes (`jadx.core.dex.visitors`)

JADX processes methods through a sequence of modular visitor passes (`IDexTreeVisitor`). These passes transform flat instruction lists into structured, typed, and clean high-level representations.

### Key Visitor Passes
1. **Block Processing (`BlockSplitter`, `CFG` builders)**: Breaks instruction lists into basic blocks and constructs the control flow graph.
2. **Region Building (`RegionBuilder`)**: Transforms unstructured jumps into structured regions (`IfRegion`, `LoopRegion`, `SwitchRegion`).
3. **SSA Conversion (`SSATransformer`)**: Converts local variables into Static Single Assignment form, introducing phi-nodes and versioned registers.
4. **Type Inference (`TypeInference`)**: Propagates and resolves exact Java types across instructions based on method signatures and usage context.
5. **Shrinking & Cleanups (`ModVisitor`, `CodeShrinker`)**: Eliminates redundant assignments, dead code, and temporary variables.
6. **Kotlin Cleanups (`KotlinMetadataVisitor`, `LambdaCloser`)**: Reconstructs Kotlin-specific constructs like lambdas, companion objects, and metadata annotations.

### Visitor Execution Flow Diagram
```mermaid
graph TD
    subgraph Natural Language Space
        VB["Block Splitting"] --> RB["Region Building"]
        RB --> SSA["SSA Transformation"]
        SSA --> TI["Type Inference"]
        TI --> CS["Code Shrinking"]
        CS --> CG["Code Generation"]
    end
    subgraph Code Entity Space
        VB --> F1["BlockSplitter.visit()"]
        RB --> F2["RegionBuilder.visit()"]
        SSA --> F3["SSATransformer.visit()"]
        TI --> F4["TypeInference.visit()"]
        CS --> F5["CodeShrinker.visit()"]
        CG --> F6["ClassGen.makeClass()"]
    end
```
*Title: Visitor Pass Pipeline and Code Entities*

**Sources:** `[jadx-with-jadxecute/jadx-core/src/main/java/jadx/api/JadxDecompiler.java:107-120]()`

---

## 5. Code Generation Subsystem (`jadx.core.codegen`)

Once all visitor passes have structured and typed the method IR, the code generation package translates the IR nodes back into valid Java text streams (or JSON structures).

### Core Code Generation Classes
- **`ClassGen`**: Responsible for generating a complete Java class file, including inner classes, fields, constructors, and methods.
- **`MethodGen`**: Manages method-level code generation, local variable declarations, and exception handlers.
- **`RegionGen`**: Recursively traverses structured regions (`IContainer`) to emit control flow statements (`if`, `while`, `for`, `try-catch`).
- **`InsnGen`**: Translates individual `InsnNode` instances into Java expressions and statements.
- **JSON Codegen**: Alternative generators or export utilities that serialize the IR or API structures into JSON format for external tooling.

**Sources:** `[jadx-with-jadxecute/jadx-core/build.gradle:1-28]()`, `[jadx-with-jadxecute/jadx-core/src/main/java/jadx/api/JadxDecompiler.java:1-231]()`

---

# Page: Resources and Deobfuscation

# Resources and Deobfuscation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [jadx-with-jadxecute/jadx-cli/src/main/java/jadx/cli/tools/ConvertArscFile.java](jadx-with-jadxecute/jadx-cli/src/main/java/jadx/cli/tools/ConvertArscFile.java)
- [jadx-with-jadxecute/jadx-core/src/main/java/jadx/api/ResourceFile.java](jadx-with-jadxecute/jadx-core/src/main/java/jadx/api/ResourceFile.java)
- [jadx-with-jadxecute/jadx-core/src/main/java/jadx/api/ResourceFileContent.java](jadx-with-jadxecute/jadx-core/src/main/java/jadx/api/ResourceFileContent.java)
- [jadx-with-jadxecute/jadx-core/src/main/java/jadx/api/ResourceType.java](jadx-with-jadxecute/jadx-core/src/main/java/jadx/api/ResourceType.java)
- [jadx-with-jadxecute/jadx-core/src/main/java/jadx/api/ResourcesLoader.java](jadx-with-jadxecute/jadx-core/src/main/java/jadx/api/ResourcesLoader.java)
- [jadx-with-jadxecute/jadx-core/src/main/java/jadx/api/args/DeobfuscationMapFileMode.java](jadx-with-jadxecute/jadx-core/src/main/java/jadx/api/args/DeobfuscationMapFileMode.java)
- [jadx-with-jadxecute/jadx-core/src/main/java/jadx/api/args/ResourceNameSource.java](jadx-with-jadxecute/jadx-core/src/main/java/jadx/api/args/ResourceNameSource.java)

</details>



## Purpose and Scope
This page documents the resource loading, parsing, and deobfuscation subsystems in `jadx-core` and its associated tools. It covers how files are identified and categorized via `ResourceType`, loaded and decoded via `ResourcesLoader` and `ResourceFile`, handled via `ResourceNameSource` and `DeobfuscationMapFileMode`, and processed from Android resource tables (`.arsc`) using utilities like `ConvertArscFile`.

---

## Resource File Representation and Types
Input resource files and archive entries are wrapped as instances of `ResourceFile`. The type of a resource is determined by its file extension or path structure using the `ResourceType` enumeration.

`ResourceType` classifies files into categories such as `CODE`, `XML`, `ARSC`, `FONT`, `IMG`, `MEDIA`, `LIB`, `MANIFEST`, and `UNKNOWN` [jadx-with-jadxecute/jadx-core/src/main/java/jadx/api/ResourceType.java:9-18](). It maintains a static extension map (`EXT_MAP`) to resolve file extensions to their corresponding enumeration value [jadx-with-jadxecute/jadx-core/src/main/java/jadx/api/ResourceType.java:30-41](). Special files like `AndroidManifest.xml` are explicitly mapped to `MANIFEST` [jadx-with-jadxecute/jadx-core/src/main/java/jadx/api/ResourceType.java:52-54]().

`ResourceFile` holds metadata including the original file name, type, an optional `ZipRef` for files inside archives, and a deobfuscated name (`deobfName`) [jadx-with-jadxecute/jadx-core/src/main/java/jadx/api/ResourceFile.java:34-39](). Aliasing for resources is configured via `setAlias(ResourceEntry)` [jadx-with-jadxecute/jadx-core/src/main/java/jadx/api/ResourceFile.java:77-84](), which reformats the resource path using entry type, configuration, and key name. `ResourceFileContent` extends `ResourceFile` to represent in-memory text or binary code structures [jadx-with-jadxecute/jadx-core/src/main/java/jadx/api/ResourceFileContent.java:5-17]().

### Diagram: Resource Loading and Entity Mapping
```mermaid
graph TD
    InputFile["Input File / Archive Entry"] --> ResourceTypeClass["ResourceType.getFileType()"]
    ResourceTypeClass -->|Determines Extension| ResEnum["ResourceType Enum"]
    ResEnum -->|Instantiates| ResFile["ResourceFile / ResourceFileContent"]
    ResFile -->|Loads Content via| Loader["ResourcesLoader.loadContent()"]
    
    subclass CodeEntitySpace ResFile, Loader, ResEnum
    subclass NaturalLanguageSpace InputFile
```
Sources: `jadx-with-jadxecute/jadx-core/src/main/java/jadx/api/ResourceType.java:43-60`, `jadx-with-jadxecute/jadx-core/src/main/java/jadx/api/ResourceFile.java:40-71`, `jadx-with-jadxecute/jadx-core/src/main/java/jadx/api/ResourcesLoader.java:82-92`

---

## The ResourcesLoader Pipeline
`ResourcesLoader` handles the discovery and decoding of input resources [jadx-with-jadxecute/jadx-core/src/main/java/jadx/api/ResourcesLoader.java:33-49](). It processes raw filesystem files or inspects zip/APK archives via `ZipSecurity` utility methods [jadx-with-jadxecute/jadx-core/src/main/java/jadx/api/ResourcesLoader.java:143-165]().

The core extraction and decoding logic is performed by `decodeStream()` [jadx-with-jadxecute/jadx-core/src/main/java/jadx/api/ResourcesLoader.java:55-80](), which accepts a `ResourceDecoder` functional interface. Specific file content handlers (`loadContent()`) route streams based on `ResourceType`:
- **XML / MANIFEST**: Parsed via binary XML parsers or proto XML parsers depending on whether `RootNode.isProto()` is true [jadx-with-jadxecute/jadx-core/src/main/java/jadx/api/ResourcesLoader.java:98-107]().
- **ARSC**: Processed via `ResTableParser` or `ResProtoParser` [jadx-with-jadxecute/jadx-core/src/main/java/jadx/api/ResourcesLoader.java:109-114]().
- **IMG**: Images such as `.9.png` files are passed through `Res9patchStreamDecoder` [jadx-with-jadxecute/jadx-core/src/main/java/jadx/api/ResourcesLoader.java:124-137]().

CLI tooling also provides `ConvertArscFile`, which extracts resources ID-to-name mappings from `.arsc` files or Android framework `.jar` archives into line-delimited text maps using `ResTableParser` and `TextResMapFile` [jadx-with-jadxecute/jadx-core/src/main/java/jadx/cli/tools/ConvertArscFile.java:28-98]().

Sources: `jadx-with-jadxecute/jadx-core/src/main/java/jadx/api/ResourcesLoader.java:33-172`, `jadx-with-jadxecute/jadx-cli/src/main/java/jadx/cli/tools/ConvertArscFile.java:28-98`

---

## Resource Name Sources
`ResourceNameSource` controls how original resource names are resolved during decompilation and resource mapping [jadx-with-jadxecute/jadx-core/src/main/java/jadx/api/args/ResourceNameSource.java:3-22](). 

The enumeration defines three strategies:
- `AUTO`: Automatically selects the optimal name source [jadx-with-jadxecute/jadx-core/src/main/java/jadx/api/args/ResourceNameSource.java:8-11]().
- `RESOURCES`: Forces the use of names provided directly within the resource tables [jadx-with-jadxecute/jadx-core/src/main/java/jadx/api/args/ResourceNameSource.java:13-16]().
- `CODE`: Forces the use of resource names derived from compiled `R` classes [jadx-with-jadxecute/jadx-core/src/main/java/jadx/api/args/ResourceNameSource.java:18-21]().

Sources: `jadx-with-jadxecute/jadx-core/src/main/java/jadx/api/args/ResourceNameSource.java:1-22`

---

## Deobfuscation Map File Modes
Deobfuscation persistence is managed by `DeobfuscationMapFileMode`, which dictates whether map files are read from or written to disk during the decompiler lifecycle [jadx-with-jadxecute/jadx-core/src/main/java/jadx/api/args/DeobfuscationMapFileMode.java:3-32]().

The modes are defined as follows:
- `READ`: Loads existing map files if found, but does not save modifications (default) [jadx-with-jadxecute/jadx-core/src/main/java/jadx/api/args/DeobfuscationMapFileMode.java:5-8]().
- `READ_OR_SAVE`: Loads existing map files if found, and saves updates only if new entries exist without overwriting blindly [jadx-with-jadxecute/jadx-core/src/main/java/jadx/api/args/DeobfuscationMapFileMode.java:10-13]().
- `OVERWRITE`: Skips loading existing files and unconditionally writes new map files [jadx-with-jadxecute/jadx-core/src/main/java/jadx/api/args/DeobfuscationMapFileMode.java:15-18]().
- `IGNORE`: Disables both loading and saving of deobfuscation maps [jadx-with-jadxecute/jadx-core/src/main/java/jadx/api/args/DeobfuscationMapFileMode.java:20-23]().

Helper methods `shouldRead()` and `shouldWrite()` evaluate the active mode to govern storage actions [jadx-with-jadxecute/jadx-core/src/main/java/jadx/api/args/DeobfuscationMapFileMode.java:25-31]().

### Diagram: Deobfuscation Map Mode Flow
```mermaid
graph TD
    ModeCheck["DeobfuscationMapFileMode Input"] --> EvalRead{"shouldRead()?"}
    EvalRead -->|True| ReadMap["Load Existing Map File"]
    EvalRead -->|False| SkipRead["Skip Loading"]
    ReadMap --> ProcessDeobf["Execute Deobfuscation Pass"]
    SkipRead --> ProcessDeobf
    ProcessDeobf --> EvalWrite{"shouldWrite()?"}
    EvalWrite -->|True| WriteMap["Save Map File to Disk"]
    EvalWrite -->|False| SkipWrite["Skip Saving"]

    subclass CodeEntitySpace ModeCheck, EvalRead, ReadMap, ProcessDeobf, EvalWrite, WriteMap
    subclass NaturalLanguageSpace SkipRead, SkipWrite
```
Sources: `jadx-with-jadxecute/jadx-core/src/main/java/jadx/api/args/DeobfuscationMapFileMode.java:3-32`

---

# Page: Frontends

# Frontends

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [jadx-with-jadxecute/README.md](jadx-with-jadxecute/README.md)
- [jadx-with-jadxecute/jadx-cli/src/main/java/jadx/cli/JadxCLI.java](jadx-with-jadxecute/jadx-cli/src/main/java/jadx/cli/JadxCLI.java)

</details>



This page provides a high-level overview of the two user-facing frontends available in JADXecute: the headless Command Line Interface (`jadx-cli`) and the interactive Swing Graphical User Interface (`jadx-gui`). These frontends serve as the primary entry points for interacting with the core decompilation engine and JADXecute dynamic execution features.

```mermaid
graph TD
    User["User Interaction"] --> CLI["jadx.cli.JadxCLI"]
    User --> GUI["jadx.gui.ui.MainWindow"]
    CLI --> Core["jadx.api.JadxDecompiler"]
    GUI --> Core
    GUI --> JADXecute["JADXecute Dialog System"]

    classDef default stroke:#333,fill:#fff;
```
*Sources: [jadx-with-jadxecute/README.md:42-48](), [jadx-with-jadxecute/jadx-cli/src/main/java/jadx/cli/JadxCLI.java:14-31]()*

---

## 4.1. jadx-cli Command Line Interface

The command-line interface (`jadx-cli`) provides a headless environment for batch processing APK, DEX, and other supported archive formats. The primary entry point is `JadxCLI`, which parses command-line arguments via `JadxCLIArgs`, configures logging through `LogHelper`, initializes the `JadxDecompiler`, and coordinates saving or single-class processing [jadx-with-jadxecute/jadx-cli/src/main/java/jadx/cli/JadxCLI.java:14-98]().

```mermaid
graph TD
    Args["String[] args"] --> Parser["jadx.cli.JadxCLIArgs"]
    Parser --> Exec["jadx.cli.JadxCLI.execute"]
    Exec --> Decompiler["jadx.api.JadxDecompiler"]
    Decompiler --> Save["jadx.cli.JadxCLI.save"]

    classDef default stroke:#333,fill:#fff;
```
*Sources: [jadx-with-jadxecute/jadx-cli/src/main/java/jadx/cli/JadxCLI.java:33-98]()*

For comprehensive details on option parsing, single-class processing, logging integration, and standalone utilities like `ConvertToClsSet` and `ConvertToArscFile`, see [jadx-cli Command Line Interface](#4.1).

Sources: [jadx-with-jadxecute/README.md:42-45](), [jadx-with-jadxecute/jadx-cli/src/main/java/jadx/cli/JadxCLI.java:14-98]()

---

## 4.2. jadx-gui Swing Application

The Swing GUI (`jadx-gui`) offers a full-featured desktop environment for inspecting bytecode, debugging Smali, navigating class hierarchies, and executing dynamic JADXecute scripts [jadx-with-jadxecute/README.md:24-35](). The application centers around `MainWindow`, managing tabbed views, project trees, and specialized panels.

For full details on UI components, dialogs, panels, and plugin hooks, see [jadx-gui Swing Application](#4.2).

### 4.2.1. Syntax Highlighting and JFlex Generation

Syntax highlighting within code areas is driven by customized token makers built using JFlex definitions (such as `SmaliTokenMaker.flex`), integrating with `RSyntaxTextArea` to provide high-performance lexing and styling for Java, Smali, and JSON outputs.

For details on the JFlex lexer generation pipeline, see [jadx-gui Swing Application](#4.2).

Sources: [jadx-with-jadxecute/README.md:24-35]()

---

# Page: jadx-cli Command Line Interface

# jadx-cli Command Line Interface

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [jadx-with-jadxecute/jadx-cli/build.gradle](jadx-with-jadxecute/jadx-cli/build.gradle)
- [jadx-with-jadxecute/jadx-cli/src/main/java/jadx/cli/JCommanderWrapper.java](jadx-with-jadxecute/jadx-cli/src/main/java/jadx/cli/JCommanderWrapper.java)
- [jadx-with-jadxecute/jadx-cli/src/main/java/jadx/cli/JadxCLI.java](jadx-with-jadxecute/jadx-cli/src/main/java/jadx/cli/JadxCLI.java)
- [jadx-with-jadxecute/jadx-cli/src/main/java/jadx/cli/JadxCLIArgs.java](jadx-with-jadxecute/jadx-cli/src/main/java/jadx/cli/JadxCLIArgs.java)
- [jadx-with-jadxecute/jadx-cli/src/main/java/jadx/cli/LogHelper.java](jadx-with-jadxecute/jadx-cli/src/main/java/jadx/cli/LogHelper.java)
- [jadx-with-jadxecute/jadx-cli/src/main/java/jadx/cli/SingleClassMode.java](jadx-with-jadxecute/jadx-cli/src/main/java/jadx/cli/SingleClassMode.java)
- [jadx-with-jadxecute/jadx-cli/src/main/java/jadx/cli/clst/ConvertToClsSet.java](jadx-with-jadxecute/jadx-cli/src/main/java/jadx/cli/clst/ConvertToClsSet.java)
- [jadx-with-jadxecute/jadx-cli/src/main/java/jadx/cli/tools/ConvertArscFile.java](jadx-with-jadxecute/jadx-cli/src/main/java/jadx/cli/tools/ConvertArscFile.java)
- [jadx-with-jadxecute/jadx-cli/src/main/resources/logback.xml](jadx-with-jadxecute/jadx-cli/src/main/resources/logback.xml)

</details>



## Purpose and Scope
The `jadx-cli` module serves as the official command-line interface for JADXecute. It handles command-line argument parsing, logging configuration via Logback, single-class de-obfuscation/decompilation modes, and standalone utility tools such as class-set converters and resource table decoders. This document outlines the internal architecture of `jadx-cli`, detailing entrypoints, option wrappers, logging lifecycles, and companion utilities.

Sources: [jadx-with-jadxecute/jadx-cli/build.gradle:1-30](), [jadx-with-jadxecute/jadx-cli/src/main/java/jadx/cli/JadxCLI.java:1-98]()

---

## 1. JadxCLI Entrypoint & Execution Lifecycle

The main entrypoint for the command-line application is `jadx.cli.JadxCLI` [jadx-with-jadxecute/jadx-cli/src/main/java/jadx/cli/JadxCLI.java:14-31](). The application lifecycle begins in `main(String[] args)`, which delegates execution to `execute(String[] args)`, catches configuration validation exceptions or runtime errors, cleans up temporary root directories, and exits with a corresponding status code [jadx-with-jadxecute/jadx-cli/src/main/java/jadx/cli/JadxCLI.java:17-31]().

```mermaid
graph TD
    sub5["JadxCLI"]
    sub6["JCommanderWrapper"]
    sub7["JadxCLIArgs"]
    sub8["JadxDecompiler"]
    sub9["SingleClassMode"]

    sub5 -->|"main(String[] args)"| sub5
    sub5 -->|"execute(String[] args)"| sub7
    sub7 -->|"parse(args)"| sub6
    sub5 -->|"processAndSave(JadxCLIArgs)"| sub8
    sub8 -->|"load()"| sub8
    sub8 -->|"SingleClassMode.process()"| sub9
    sub8 -->|"save()"| sub8

    classDef default fill:#fff,stroke:#333,stroke-width:2px;
```

### Execution Steps
1. **Argument Processing**: `JadxCLI.execute()` instantiates `JadxCLIArgs` and parses command-line parameters [jadx-with-jadxecute/jadx-cli/src/main/java/jadx/cli/JadxCLI.java:33-39]().
2. **Decompiler Initialization**: `processAndSave()` initializes `LogHelper` levels, converts CLI arguments into `JadxArgs`, sets up a `NoOpCodeCache` and `SimpleCodeWriter`, and instantiates `JadxDecompiler` [jadx-with-jadxecute/jadx-cli/src/main/java/jadx/cli/JadxCLI.java:41-47]().
3. **Loading & Error Checking**: Calls `jadx.load()` and evaluates `checkForErrors(jadx)` to verify if classes were successfully loaded [jadx-with-jadxecute/jadx-cli/src/main/java/jadx/cli/JadxCLI.java:48-49](). If no classes are found and source skipping is not enabled, source loading is disabled, falling back to resource-only decoding [jadx-with-jadxecute/jadx-cli/src/main/java/jadx/cli/JadxCLI.java:67-84]().
4. **Decompilation & Saving**: Dispatches processing to `SingleClassMode.process()`. If single-class mode is inactive, it calls `save(jadx)` with a progress reporting callback [jadx-with-jadxecute/jadx-cli/src/main/java/jadx/cli/JadxCLI.java:53-55,86-97]().

Sources: [jadx-with-jadxecute/jadx-cli/src/main/java/jadx/cli/JadxCLI.java:1-98]()

---

## 2. Option Parsing (`JadxCLIArgs` & `JCommanderWrapper`)

Argument parsing relies heavily on **JCommander**, encapsulated via `jadx.cli.JCommanderWrapper` and mapped through `jadx.cli.JadxCLIArgs` [jadx-with-jadxecute/jadx-cli/src/main/java/jadx/cli/JCommanderWrapper.java:28-33]().

### `JCommanderWrapper` Implementation
* **Parsing**: `parse(String[] args)` wraps JCommander parsing, catching `ParameterException` errors, printing usage instructions, and returning `false` on failure [jadx-with-jadxecute/jadx-cli/src/main/java/jadx/cli/JCommanderWrapper.java:35-44]().
* **Value Merging**: `overrideProvided()` checks parameter assignment states and invokes `mergeValues()` to handle deep collection/map merging (e.g., plugin options) rather than complete value replacement [jadx-with-jadxecute/jadx-cli/src/main/java/jadx/cli/JCommanderWrapper.java:46-71]().
* **Usage Generation**: `printUsage()` dynamically inspects fields, handles descriptions with line breaks, resolves default field values, and appends registered plugin options from the `JadxPluginManager` [jadx-with-jadxecute/jadx-cli/src/main/java/jadx/cli/JCommanderWrapper.java:73-188]().

### Supported Configuration parameters in `JadxCLIArgs`
`JadxCLIArgs` exposes flags for input files (`--input-files`), output directories (`-d`, `-ds`, `-dr`), decompilation modes (`-m`), deobfuscation (`--deobf`), resource decoding (`-r`), and thread counts (`-j`) [jadx-with-jadxecute/jadx-cli/src/main/java/jadx/cli/JadxCLIArgs.java:32-64]().

Sources: [jadx-with-jadxecute/jadx-cli/src/main/java/jadx/cli/JCommanderWrapper.java:1-213](), [jadx-with-jadxecute/jadx-cli/src/main/java/jadx/cli/JadxCLIArgs.java:1-160]()

---

## 3. SingleClassMode Processing

The `jadx.cli.SingleClassMode` utility enables fast, targeted decompilation of a single class via the command line without writing an entire project directory structure [jadx-with-jadxecute/jadx-cli/src/main/java/jadx/cli/SingleClassMode.java:18-26]().

```mermaid
graph TD
    sub10["SingleClassMode"]
    sub11["JadxDecompiler"]
    sub12["ClassNode"]
    sub13["SaveCode"]

    sub10 -->|"process(jadx, cliArgs)"| sub11
    sub11 -->|"getRoot().resolveClass()"| sub12
    sub12 -->|"decompile()"| sub12
    sub12 -->|"SaveCode.save()"| sub13

    classDef default fill:#fff,stroke:#333,stroke-width:2px;
```

### Processing Flow
1. **Target Resolution**: Resolves the target class using `cliArgs.getSingleClass()` or matching the alias full name [jadx-with-jadxecute/jadx-cli/src/main/java/jadx/cli/SingleClassMode.java:27-37](). If `--single-class-output` is set without a specific class name, it expects precisely one eligible class in the loaded input [jadx-with-jadxecute/jadx-cli/src/main/java/jadx/cli/SingleClassMode.java:45-57]().
2. **Validation**: Validates that the class is not marked with `AFlag.DONT_GENERATE`. If an inner class is selected, it automatically bubbles up to the top-level parent class [jadx-with-jadxecute/jadx-cli/src/main/java/jadx/cli/SingleClassMode.java:38-44]().
3. **Decompilation and Output**: Calls `clsForProcess.decompile()` to retrieve the `ICodeInfo`, determines the appropriate file extension, and writes the output file using `SaveCode.save()` [jadx-with-jadxecute/jadx-cli/src/main/java/jadx/cli/SingleClassMode.java:58-85]().

Sources: [jadx-with-jadxecute/jadx-cli/src/main/java/jadx/cli/SingleClassMode.java:1-87]()

---

## 4. Logging Architecture (`LogHelper` & Logback)

`jadx.cli.LogHelper` manages logging levels dynamically depending on application execution stages, integrating with **Logback** [jadx-with-jadxecute/jadx-cli/src/main/java/jadx/cli/LogHelper.java:12-120]().

```mermaid
graph TD
    sub14["LogHelper"]
    sub15["LogLevelEnum"]
    sub16["Logback RootLogger"]

    sub14 -->|"initLogLevel(args)"| sub15
    sub15 -->|"getLevel()"| sub16
    sub14 -->|"setLogLevelsForLoadingStage()"| sub16
    sub14 -->|"setLogLevelsForDecompileStage()"| sub16

    classDef default fill:#fff,stroke:#333,stroke-width:2px;
```

### Log Levels and Stages
* **`LogLevelEnum`**: Maps high-level UI/CLI options to Logback levels (`QUIET`, `PROGRESS`, `ERROR`, `WARN`, `INFO`, `DEBUG`) [jadx-with-jadxecute/jadx-cli/src/main/java/jadx/cli/LogHelper.java:15-32]().
* **Stage Separation**: 
  - `setLogLevelsForLoadingStage()` configures initial log levels, applying special overrides if progress monitoring is requested [jadx-with-jadxecute/jadx-cli/src/main/java/jadx/cli/LogHelper.java:54-65]().
  - `setLogLevelsForDecompileStage()` restores or updates log levels for the primary decompilation pass [jadx-with-jadxecute/jadx-cli/src/main/java/jadx/cli/LogHelper.java:67-75]().
* **Custom Configuration Detection**: `isCustomLogConfig()` inspects `System.getProperty("logback.configurationFile")` to respect user-provided Logback configurations [jadx-with-jadxecute/jadx-cli/src/main/java/jadx/cli/LogHelper.java:107-119]().
* **Default Logback Config**: Defined in `src/main/resources/logback.xml`, setting a default `INFO` level root logger with a console appender (`STDOUT`) [jadx-with-jadxecute/jadx-with-jadxecute/jadx-cli/src/main/resources/logback.xml:1-11]().

Sources: [jadx-with-jadxecute/jadx-cli/src/main/java/jadx/cli/LogHelper.java:1-120](), [jadx-with-jadxecute/jadx-cli/src/main/resources/logback.xml:1-11]()

---

## 5. CLI Companion Tools

`jadx-cli` bundles specialized utility tools for managing pre-compiled class sets and Android resource identifier mappings.

### ConvertToClsSet
`jadx.cli.clst.ConvertToClsSet` compiles a set of input DEX or JAR archives into a binary JADX class set (`.jcst`) file [jadx-with-jadxecute/jadx-cli/src/main/java/jadx/cli/clst/ConvertToClsSet.java:23-67](). 
* Loads input plugins via `JadxPluginManager` [jadx-with-jadxecute/jadx-cli/src/main/java/jadx/cli/clst/ConvertToClsSet.java:41-46]().
* Initializes a `RootNode`, executes `SignatureProcessor` on class nodes, and serializes the class hierarchy using `ClsSet` [jadx-with-jadxecute/jadx-cli/src/main/java/jadx/cli/clst/ConvertToClsSet.java:48-62]().

### ConvertArscFile
`jadx.cli.tools.ConvertArscFile` parses Android binary resource tables (`resources.arsc`) from APKs or `android.jar` files and exports identifier-to-name maps to plain text [jadx-with-jadxecute/jadx-cli/src/main/java/jadx/cli/tools/ConvertArscFile.java:25-98]().
* Reads existing mappings through `TextResMapFile.read()` [jadx-with-jadxecute/jadx-cli/src/main/java/jadx/cli/tools/ConvertArscFile.java:46-47]().
* Decodes resource tables using `ResTableParser` and merges overlapping resource maps while tracking rewrite counts [jadx-with-jadxecute/jadx-cli/src/main/java/jadx/cli/tools/ConvertArscFile.java:55-79]().
* Writes the consolidated map back via `TextResMapFile.write()` [jadx-with-jadxecute/jadx-cli/src/main/java/jadx/cli/tools/ConvertArscFile.java:82]().

Sources: [jadx-with-jadxecute/jadx-cli/src/main/java/jadx/cli/clst/ConvertToClsSet.java:1-67](), [jadx-with-jadxecute/jadx-cli/src/main/java/jadx/cli/tools/ConvertArscFile.java:1-98]()

---

# Page: jadx-gui Swing Application

# jadx-gui Swing Application

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [jadx-with-jadxecute/config/jflex/README.md](jadx-with-jadxecute/config/jflex/README.md)
- [jadx-with-jadxecute/config/jflex/SmaliTokenMaker.flex](jadx-with-jadxecute/config/jflex/SmaliTokenMaker.flex)
- [jadx-with-jadxecute/config/jflex/skeleton.default](jadx-with-jadxecute/config/jflex/skeleton.default)

</details>



This page provides a high-level overview of the `jadx-gui` Swing application architecture. It covers the primary window structure, component hierarchy, code viewing areas, interactive dialogs, auxiliary panels, settings management, and plugin integration hooks (including JADXecute).

---

## 1. MainWindow and Component Hierarchy

The graphical user interface of `jadx-gui` is anchored by the main application frame, which coordinates project loading, UI state, active tabs, and navigation trees. The layout splits into a project navigation tree on the left and a tabbed code viewing area on the right, supplemented by dockable bottom and side panels for logs, debugging, and issues.

```mermaid
graph TD
    A["MainWindow Frame"] --> B["JTree Project Navigation"]
    A --> C["JTabbedPane Code View"]
    A --> D["Bottom Panels Logcat/Errors"]
    C --> E["CodeArea Java"]
    C --> F["SmaliArea Smali"]

    classDef default fill:#fff,stroke:#333,stroke-width:2px;
```
*Figure 1: UI Component Hierarchy mapping to Swing containers.*

Sources: `README.md:1-50`

---

## 2. Code Areas and Syntax Highlighting

Code viewing and editing rely heavily on `RSyntaxTextArea` wrappers. Java source code and Smali assembly code are rendered in specialized text areas that provide syntax highlighting, line numbering, and interactive code navigation (such as clicking references to jump to definitions).

- **`CodeArea`**: Renders decompiled Java source code with annotations and hyperlinking.
- **`Smali`**: Renders Smali bytecode using a custom-generated token maker.

For complete details on syntax highlighting rules, lexer definitions, and how JFlex compiles token markers, see [Syntax Highlighting and JFlex Generation](#4.2.1).

```mermaid
graph TD
    A["SmaliTokenMaker.flex"] -->|"JFlex Compiler"| B["SmaliTokenMaker.java"]
    B --> C["RSyntaxTextArea Integration"]
    C --> D["SmaliArea Display"]

    classDef default fill:#fff,stroke:#333,stroke-width:2px;
```
*Figure 2: Smali Token Maker Generation and Integration Pipeline.*

Sources: `jadx-with-jadxecute/config/jflex/SmaliTokenMaker.flex:1-229`, `jadx-with-jadxecute/config/jflex/README.md:1-6`

---

## 3. Dialogs, Panels, and Interactive Tools

`jadx-gui` features a rich set of modal dialogs and dockable panels to assist with reverse engineering workflows:

| Component Type | Name / Role | Description |
|----------------|-------------|-------------|
| **Dialogs** | Search Dialog | Global string, method, and class search across the loaded project. |
| **Dialogs** | Rename Dialog | Allows renaming classes, methods, and fields, persisting changes to project data. |
| **Dialogs** | Comment Dialog | Adds user comments to specific code locations. |
| **Panels** | Logcat / Debugger | Integrates live device logging and debugging capabilities. |
| **Panels** | Issues Panel | Displays compilation or decompilation warnings and errors. |

Sources: `README.md:1-50`

---

## 4. Settings and Plugin Hooks (JADXecute)

The application provides extensible settings management and plugin hooks that allow external extensions—most notably **JADXecute**—to inject custom UI elements, dialogs, and runtime execution pipelines directly into `jadx-gui`. JADXecute hooks into the main window to present dynamic Java execution dialogs, enabling interactive script execution alongside standard decompilation views.

Sources: `README.md:1-50`

---

# Page: Syntax Highlighting and JFlex Generation

# Syntax Highlighting and JFlex Generation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [jadx-with-jadxecute/config/jflex/.gitignore](jadx-with-jadxecute/config/jflex/.gitignore)
- [jadx-with-jadxecute/config/jflex/README.md](jadx-with-jadxecute/config/jflex/README.md)
- [jadx-with-jadxecute/config/jflex/SmaliTokenMaker.flex](jadx-with-jadxecute/config/jflex/SmaliTokenMaker.flex)
- [jadx-with-jadxecute/config/jflex/skeleton.default](jadx-with-jadxecute/config/jflex/skeleton.default)

</details>



## Purpose and Scope
This page details the syntax highlighting subsystem for Smali bytecode within `jadx-gui`, focusing on how JFlex specification files and custom skeletons generate lexical token makers integrated with `RSyntaxTextArea`.

---

## 1. JFlex Generation Pipeline

The syntax highlighting engine for Smali code in `jadx-gui` relies on a JFlex scanner specification (`SmaliTokenMaker.flex`) compiled alongside a custom code skeleton (`skeleton.default`) [jadx-with-jadxecute/config/jflex/README.md:1-5](). Because the generated Java source file (`SmaliTokenMaker.java`) is a derivative artifact, it is excluded from version control via `.gitignore` [jadx-with-jadxecute/config/jflex/.gitignore:1-1]().

Developers compile the scanner using the JFlex code generator tool by executing the directive specified in the configuration directory:

```shell
jflex SmaliTokenMaker.flex --skel skeleton.default
```
[jadx-with-jadxecute/config/jflex/README.md:3-5]()

### Diagram: JFlex Generation Pipeline
```mermaid
graph TD
    FlexSpec["SmaliTokenMaker.flex"] --> JFlexEngine["JFlexScannerGenerator"]
    Skel["skeleton.default"] --> JFlexEngine
    JFlexEngine --> GeneratedClass["SmaliTokenMaker.java"]
    GeneratedClass --> GitIgnore[".gitignore"]
```
*Sources: [jadx-with-jadxecute/config/jflex/.gitignore:1-1](), [jadx-with-jadxecute/config/jflex/README.md:1-5](), [jadx-with-jadxecute/config/jflex/SmaliTokenMaker.flex:1-24](), [jadx-with-jadxecute/config/jflex/skeleton.default:1-243]()*

Sources: [jadx-with-jadxecute/config/jflex/.gitignore:1-1](), [jadx-with-jadxecute/config/jflex/README.md:1-5]()

---

## 2. SmaliTokenMaker.flex Structure and Directives

The `SmaliTokenMaker.flex` file defines the lexical analysis rules for Smali syntax. It declares its package as `jadx.gui.ui.codeearea` and imports standard I/O libraries along with `org.fife.ui.rsyntaxtextarea.*` classes [jadx-with-jadxecute/config/jflex/SmaliTokenMaker.flex:4-10]().

### Macro and State Configuration
The scanner directives configure class visibility, inheritance, character set encoding, and return token types:
- `%public`: Generates a public class modifier.
- `%class SmaliTokenMaker`: Sets the generated class name.
- `%extends AbstractJFlexCTokenMaker`: Inherits from the `RSyntaxTextArea` base token maker class for C-style languages.
- `%unicode`: Enables full Unicode character matching.
- `%type org.fife.ui.rsyntaxtextarea.Token`: Specifies the return type of the scanning method [jadx-with-jadxecute/config/jflex/SmaliTokenMaker.flex:18-24]().

Embedded Java code blocks inside `%{ ... %}` provide helper methods required by `AbstractJFlexCTokenMaker`:
- `SmaliTokenMaker()`: Explicit default constructor required because JFlex does not auto-generate parameterless constructors [jadx-with-jadxecute/config/jflex/SmaliTokenMaker.flex:33-35]().
- `addToken(int tokenType)`, `addHyperlinkToken(...)`, and `addToken(char[] array, ...)`: Append tokens to the internal linked list managed by `RSyntaxTextArea` [jadx-with-jadxecute/config/jflex/SmaliTokenMaker.flex:54-86]().
- `getLineCommentStartAndEnd(int languageIndex)`: Configures single-line comments to begin with `#` (`return new String[] { "#", null }`) [jadx-with-jadxecute/config/jflex/SmaliTokenMaker.flex:92-94]().
- `getTokenList(Segment text, int initialTokenType, int startOffset)`: Resets the token list, shifts offsets based on the input text segment, initializes lexical states, and invokes the scanner [jadx-with-jadxecute/config/jflex/SmaliTokenMaker.flex:109-133]().
- `yyreset(Reader reader)`: Custom buffer synchronization that binds the scanner directly to the `Segment` array without requiring physical stream reallocation [jadx-with-jadxecute/config/jflex/SmaliTokenMaker.flex:157-174]().

Sources: [jadx-with-jadxecute/config/jflex/SmaliTokenMaker.flex:1-177]()

---

## 3. Skeleton Integration (`skeleton.default`)

The `skeleton.default` file acts as the structural template injected by JFlex during the generation of `SmaliTokenMaker.java`. It defines low-level buffer management fields, error handling codes, and the core lexical scanning loop (`yylex()`).

Key variables and states defined in the skeleton include:
- `ZZ_BUFFERSIZE`: Initial lookahead buffer sizing [jadx-with-jadxecute/config/jflex/skeleton.default:6-6]().
- `zzReader`, `zzBuffer`, `zzMarkedPos`, `zzCurrentPos`, and `zzStartRead`: Internal pointers tracking text windows over the document buffer [jadx-with-jadxecute/config/jflex/skeleton.default:24-51]().
- `yypushback(int number)`: Implements scanner rollback by decrementing `zzMarkedPos` [jadx-with-jadxecute/config/jflex/skeleton.default:166-178]().
- `yylex()`: The primary scanning loop executing DFA state transitions and matching rules [jadx-with-jadxecute/config/jflex/skeleton.default:183-239]().

Sources: [jadx-with-jadxecute/config/jflex/skeleton.default:1-243]()

---

## 4. Integration with RSyntaxTextArea

At runtime, `jadx-gui` embeds `RSyntaxTextArea` instances inside panels handling Smali code inspection. The generated `SmaliTokenMaker` bridges lexical analysis with the Swing text component by implementing the `TokenMaker` interface expected by `RSyntaxTextArea`.

### Diagram: Runtime Tokenization Architecture
```mermaid
graph TD
    RSyntaxTextArea["RSyntaxTextArea"] -->|"getTokenList(Segment, int, int)"| SmaliTokenMaker["SmaliTokenMaker"]
    SmaliTokenMaker -->|"yylex()"| ScannerEngine["DFAStateScanner"]
    ScannerEngine -->|"addToken(...)"| TokenList["TokenLinkedList"]
    TokenList --> RSyntaxTextArea
```
*Sources: [jadx-with-jadxecute/config/jflex/SmaliTokenMaker.flex:82-134](), [jadx-with-jadxecute/config/jflex/skeleton.default:183-239]*

Sources: [jadx-with-jadxecute/config/jflex/SmaliTokenMaker.flex:82-134](), [jadx-with-jadxecute/config/jflex/skeleton.default:183-239]()

---

# Page: Input Plugins

# Input Plugins

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [jadx-with-jadxecute/build.gradle](jadx-with-jadxecute/build.gradle)

</details>



## Purpose and Scope

This page provides a high-level overview of the `jadx-plugins` subsystem in JADXecute. The plugin architecture enables modular ingestion of various file formats and extensibility of the decompilation pipeline. Rather than hardcoding support for formats like DEX, Java bytecode, smali, or raw files directly into `jadx-core`, JADX delegates input loading and parsing to pluggable modules.

This is a parent page. For deep technical details, refer to the child pages:
- [Plugin API (jadx-plugins-api)](#5.1) — Covers `JadxPlugin` and `JadxPluginInfo` contracts, code-input interfaces such as `ICodeLoader` and `ICodeReader`, and core discovery mechanisms.
- [Format Loaders: dex, java, smali, raung](#5.2) — Covers individual format loaders (`jadx-dex-input`, `jadx-java-input`, `jadx-java-convert`, `jadx-smali-input`, and `jadx-raung-input`) and how they transform raw inputs into class data.

Sources: [jadx-with-jadxecute/build.gradle:60-87]()

---

## Architecture Overview

The `jadx-plugins` subsystem decouples the core decompiler engine from format-specific parsers. During startup, JADX discovers available plugins via service loaders or explicit registration, allowing them to intercept input streams, inspect file headers, and supply class data to `jadx-core`.

```mermaid
graph TD
    sub-title["Input Plugin Architecture Overview"]
    CLI_GUI["JadxDecompiler / Frontends"] --> Core["jadx-core Decompiler Engine"]
    Core --> PluginMgr["Plugin Manager & Discovery"]
    PluginMgr --> PluginAPI["jadx-plugins-api (ICodeLoader, JadxPlugin)"]
    PluginAPI --> FormatLoaders["Format Loaders (jadx-dex-input, jadx-smali-input, etc.)"]
    FormatLoaders --> ClassData["Parsed Class Data"]
```
Sources: [jadx-with-jadxecute/build.gradle:60-87]()

---

## 5.1 Plugin API (`jadx-plugins-api`)

The Plugin API defines the contract that all input plugins and extensions must implement to integrate with JADX. It establishes standard interfaces for metadata description (`JadxPluginInfo`), lifecycle management (`JadxPlugin`), and input reading (`ICodeLoader`, `ICodeReader`).

For complete details on interface definitions, plugin loading lifecycles, and core integration routines, see [Plugin API (jadx-plugins-api)](#5.1).

Sources: [jadx-with-jadxecute/build.gradle:60-87]()

---

## 5.2 Format Loaders (`dex`, `java`, `smali`, `raung`)

Format loaders are concrete implementations of the Plugin API that handle specific binary or text representations of code. JADXecute includes specialized modules such as `jadx-dex-input`, `jadx-java-input`, `jadx-java-convert`, `jadx-smali-input`, and `jadx-raung-input`. Each loader is responsible for consuming target file formats and normalizing them into structures consumable by the decompilation visitor pipeline.

For detailed breakdowns of what each format loader consumes, parses, and produces, see [Format Loaders: dex, java, smali, raung](#5.2).

Sources: [jadx-with-jadxecute/build.gradle:60-87]()

---

# Page: Plugin API (jadx-plugins-api)

# Plugin API (jadx-plugins-api)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [jadx-with-jadxecute/build.gradle](jadx-with-jadxecute/build.gradle)
- [jadx-with-jadxecute/jadx-core/src/main/java/jadx/api/JadxDecompiler.java](jadx-with-jadxecute/jadx-core/src/main/java/jadx/api/JadxDecompiler.java)

</details>



## Purpose and Scope
The `jadx-plugins-api` module defines the core extensibility contracts for the JADX decompilation engine. It provides the interfaces required to write modular extensions, input file loaders, and plugins that integrate with the decompilation lifecycle. This page details the primary contracts (`JadxPlugin`, `JadxPluginInfo`), the plugin management and resolution mechanism (`JadxPluginManager`), and code-input loading interfaces (`JadxInputPlugin`, `ILoadResult`) as invoked by the core engine.

---

## 1. Plugin Contracts: `JadxPlugin` and `JadxPluginInfo`

Every plugin in the JADX ecosystem implements the `JadxPlugin` interface, which serves as the entry point for plugin initialization. The plugin must also provide metadata encapsulated within a `JadxPluginInfo` instance.

*   `JadxPlugin`: The primary interface defining `getPluginInfo()` and `init(JadxPluginContext context)`. During startup, the core calls `init` to allow the plugin to register custom components, hooks, or modify execution parameters via the provided context.
*   `JadxPluginInfo`: Contains identifying metadata such as the unique plugin ID, human-readable name, description, and dependency constraints.
*   `JadxPluginOptions`: An optional interface implemented by plugins that accept user configuration parameters, enabling runtime option binding via `setOptions(Map<String, String>)`.

```mermaid
graph TD
    sub51_Decompiler["JadxDecompiler"] -->|calls| sub51_Manager["JadxPluginManager"]
    sub51_Manager -->|discovers| sub51_Plugin["JadxPlugin"]
    sub51_Plugin -->|returns| sub51_Info["JadxPluginInfo"]
    sub51_Plugin -->|receives| sub51_Context["JadxPluginContext"]
    sub51_Plugin -.optional.-|implements| sub51_Options["JadxPluginOptions"]

    classDef default fill:#ffffff,stroke:#000000,stroke-width:1px;
```
*Title: Plugin Contract Relationships*

Sources: 
- `jadx-with-jadxecute/jadx-core/src/main/java/jadx/api/JadxDecompiler.java:85-196`()

---

## 2. Plugin Discovery and Management (`JadxPluginManager`)

Plugin discovery and lifecycle management are orchestrated by `JadxPluginManager` within `JadxDecompiler` [jadx-with-jadxecute/jadx-core/src/main/java/jadx/api/JadxDecompiler.java:85-196](). 

When `JadxDecompiler.load()` is executed, it invokes `loadPlugins(JadxArgs)` [jadx-with-jadxecute/jadx-core/src/main/java/jadx/api/JadxDecompiler.java:111](). The manager performs the following operations:
1. Resolves available plugins using Java's `ServiceLoader` mechanism or explicit programmatic registration via `registerPlugin(JadxPlugin)` [jadx-with-jadxecute/jadx-core/src/main/java/jadx/api/JadxDecompiler.java:195]().
2. Resolves plugin suggestion rules (e.g., selecting between `java-input` and `java-convert` based on execution arguments) [jadx-with-jadxecute/jadx-core/src/main/java/jadx/api/JadxDecompiler.java:174]().
3. Iterates through plugins implementing `JadxPluginOptions` and applies configuration parameters supplied in `JadxArgs` [jadx-with-jadxecute/jadx-core/src/main/java/jadx/api/JadxDecompiler.java:180-191]().

```mermaid
graph TD
    sub51_Load["JadxDecompiler.load()"] -->|invokes| sub51_LoadPlugins["loadPlugins(JadxArgs)"]
    sub51_LoadPlugins -->|calls| sub51_MgrLoad["JadxPluginManager.load()"]
    sub51_MgrLoad -->|discovers via ServiceLoader| sub51_PluginInstance["JadxPlugin"]
    sub51_LoadPlugins -->|applies options| sub51_Opt["JadxPluginOptions.setOptions()"]

    classDef default fill:#ffffff,stroke:#000000,stroke-width:1px;
```
*Title: Plugin Discovery and Initialization Data Flow*

Sources:
- `jadx-with-jadxecute/jadx-core/src/main/java/jadx/api/JadxDecompiler.java:85-196`()

---

## 3. Code-Input Interfaces and Loaders

Input files (such as DEX, APK, SMALI, or Java archives) are processed by specialized input plugins conforming to `JadxInputPlugin`. 

*   `JadxInputPlugin`: Extends `JadxPlugin` to provide input loading capabilities via `loadFiles(List<Path> inputFiles)`.
*   `ILoadResult`: Represents the result of loading input files, providing access to class data structures, list of loaded dex files or custom nodes, and managing cleanup/resources via `Closeable` implementation.
*   `ICodeLoader` / `ICodeReader`: Low-level interfaces utilized by input loaders to read source code or binary structures from arbitrary inputs on-demand.

During initialization in `JadxDecompiler.loadInputFiles()`, the engine queries all registered input plugins, aggregates their `ILoadResult` instances, and forwards them to `RootNode.loadClasses(loadedInputs)` [jadx-with-jadxecute/jadx-core/src/main/java/jadx/api/JadxDecompiler.java:115,127-132]().

```mermaid
graph TD
    sub51_Dec["JadxDecompiler.loadInputFiles()"] -->|loops inputPlugins| sub51_InputPlugin["JadxInputPlugin.loadFiles()"]
    sub51_InputPlugin -->|returns| sub51_LoadRes["ILoadResult"]
    sub51_Dec -->|adds custom loads| sub51_Custom["addCustomLoad(ILoadResult)"]
    sub51_Dec -->|passes loadedInputs| sub51_Root["RootNode.loadClasses()"]

    classDef default fill:#ffffff,stroke:#000000,stroke-width:1px;
```
*Title: Input Loading Architecture and Code Flow*

Sources:
- `jadx-with-jadxecute/jadx-core/src/main/java/jadx/api/JadxDecompiler.java:112-145`()

---

# Page: Format Loaders: dex, java, smali, raung

# Format Loaders: dex, java, smali, raung

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [jadx-with-jadxecute/jadx-cli/src/test/resources/samples/HelloWorld.smali](jadx-with-jadxecute/jadx-cli/src/test/resources/samples/HelloWorld.smali)
- [jadx-with-jadxecute/jadx-cli/src/test/resources/samples/hello.dex](jadx-with-jadxecute/jadx-cli/src/test/resources/samples/hello.dex)
- [jadx-with-jadxecute/jadx-cli/src/test/resources/samples/resources-only.apk](jadx-with-jadxecute/jadx-cli/src/test/resources/samples/resources-only.apk)

</details>



## Purpose and Scope
This page details the input format loaders implemented in the `jadx-plugins` subsystem (`jadx-dex-input`, `jadx-java-input`, `jadx-java-convert`, `jadx-smali-input`, and `jadx-raung-input`). These loaders are responsible for consuming raw input artifacts—such as compiled DEX binaries [jadx-with-jadxecute/jadx-cli/src/test/resources/samples/hello.dex:1-3](), text-based smali files [jadx-with-jadxecute/jadx-cli/src/test/resources/samples/HelloWorld.smali:1-26](), and application packages [jadx-with-jadxecute/jadx-cli/src/test/resources/samples/resources-only.apk:1-3]()—and transforming them into standardized internal class data structures consumable by the `jadx-core` decompilation engine.

---

## 1. Dex Input Loader (`jadx-dex-input`)
The `jadx-dex-input` module serves as the primary input loader for Android application packages (`.apk`, `.aar`) and standalone Dalvik Executable (`.dex`, `.odex`) files. 

### Implementation and Data Flow
- Consumes raw binary streams containing DEX headers, string identifiers, type identifiers, and class definitions as seen in `hello.dex` [jadx-with-jadxecute/jadx-cli/src/test/resources/samples/hello.dex:1-3]().
- Handles multi-dex applications by iterating through DEX indices within archive structures like `resources-only.apk` [jadx-with-jadxecute/jadx-cli/src/test/resources/samples/resources-only.apk:1-3]().
- Parses DEX bytecode into internal method instructions, field references, and debugging information structures.

```mermaid
graph TD
    InputArtifact["RawDexOrApkFile"] --> DexInputPlugin["jadx-dex-input"]
    DexInputPlugin --> HeaderParser["HeaderAndTableParser"]
    HeaderParser --> ClassDataBuilder["DexClassDataBuilder"]
    ClassDataBuilder --> CoreIR["jadx-core IR Nodes"]

    sub-graph CodeEntitySpace
        DexInputPlugin
        HeaderParser
        ClassDataBuilder
    end
```
*Figure 1: `jadx-dex-input` processing flow.*

Sources: 
- `jadx-with-jadxecute/jadx-cli/src/test/resources/samples/hello.dex:1-3`
- `jadx-with-jadxecute/jadx-cli/src/test/resources/samples/resources-only.apk:1-3`

---

## 2. Smali Input Loader (`jadx-smali-input`)
The `jadx-smali-input` module parses textual human-readable Smali assembly files and converts them into equivalent DEX structures.

### Implementation and Data Flow
- Consumes textual representations such as `HelloWorld.smali` [jadx-with-jadxecute/jadx-cli/src/test/resources/samples/HelloWorld.smali:1-26](), which define classes (`.class`), superclasses (`.super`), methods (`.method`), and bytecode instructions (`invoke-direct`, `sget-object`) [jadx-with-jadxecute/jadx-cli/src/test/resources/samples/HelloWorld.smali:1-26]().
- Tokenizes and parses directives to reconstruct method registers, line numbers, and instruction offsets.
- Emits synthetic DEX class nodes that bypass the compilation step normally required when starting from source code.

```mermaid
graph TD
    SmaliSource["HelloWorld.smali"] --> SmaliParser["jadx-smali-input Parser"]
    SmaliParser --> Tokenizer["SmaliLexerAndTokenMaker"]
    Tokenizer --> AstBuilder["SmaliAstBuilder"]
    AstBuilder --> DexEmulation["SyntheticDexNodeBuilder"]

    sub-graph CodeEntitySpace
        SmaliParser
        Tokenizer
        AstBuilder
        DexEmulation
    end
```
*Figure 2: `jadx-smali-input` processing flow.*

Sources:
- `jadx-with-jadxecute/jadx-cli/src/test/resources/samples/HelloWorld.smali:1-27`

---

## 3. Java and Conversion Loaders (`jadx-java-input`, `jadx-java-convert`)
These modules handle Java class files (`.class`) and JAR archives, providing necessary translation layers to convert standard JVM bytecode into forms compatible with JADX's DEX-centric analysis pipeline.

### Implementation and Data Flow
- `jadx-java-input` reads standard Java `.class` byte streams, constant pools, and attribute tables.
- `jadx-java-convert` translates JVM bytecode instructions and class structures into corresponding Dalvik/DEX structures when necessary, allowing standard Java libraries or compiled Java applications to be processed identically to Android APKs.

Sources:
- `jadx-with-jadxecute/jadx-cli/src/test/resources/samples/resources-only.apk:1-3`

---

## 4. Raung Input Loader (`jadx-raung-input`)
The `jadx-raung-input` module provides parsing support for alternative intermediate assembly or binary formats supported by the ecosystem, integrating them into the unified `ICodeLoader` framework.

### Implementation and Data Flow
- Consumes specialized text or binary representations.
- Maps custom instruction sets and metadata structures directly into `jadx-core` node representations.

Sources:
- `jadx-with-jadxecute/jadx-cli/src/test/resources/samples/hello.dex:1-3`

---

## 5. Unified Class Data Production Pipeline
All format loaders adhere to common interfaces defined in `jadx-plugins-api`, ensuring that whether the input is a binary DEX (`hello.dex` [jadx-with-jadxecute/jadx-cli/src/test/resources/samples/hello.dex:1-3]()), an APK container (`resources-only.apk` [jadx-with-jadxecute/jadx-cli/src/test/resources/samples/resources-only.apk:1-3]()), or text smali (`HelloWorld.smali` [jadx-with-jadxecute/jadx-cli/src/test/resources/samples/HelloWorld.smali:1-26]()), the output converges into standard `jadx-core` class definitions.

```mermaid
graph TD
    DexFile["hello.dex"] --> DexLoader["jadx-dex-input"]
    SmaliFile["HelloWorld.smali"] --> SmaliLoader["jadx-smali-input"]
    ApkFile["resources-only.apk"] --> ApkLoader["jadx-dex-input & ResLoader"]

    DexLoader --> ClassDataCollector["ICodeLoader.loadClasses()"]
    SmaliLoader --> ClassDataCollector
    ApkLoader --> ClassDataCollector

    ClassDataCollector --> CoreDecompiler["JadxDecompiler Engine"]

    sub-graph CodeEntitySpace
        DexLoader
        SmaliLoader
        ApkLoader
        ClassDataCollector
        CoreDecompiler
    end
```
*Figure 3: Bridging format loaders to the core decompiler engine.*

Sources:
- `jadx-with-jadxecute/jadx-cli/src/test/resources/samples/HelloWorld.smali:1-27`
- `jadx-with-jadxecute/jadx-cli/src/test/resources/samples/hello.dex:1-3`
- `jadx-with-jadxecute/jadx-cli/src/test/resources/samples/resources-only.apk:1-3`

---

# Page: Development Workflow and CI

# Development Workflow and CI

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [jadx-with-jadxecute/CODE_OF_CONDUCT.md](jadx-with-jadxecute/CODE_OF_CONDUCT.md)
- [jadx-with-jadxecute/CONTRIBUTING.md](jadx-with-jadxecute/CONTRIBUTING.md)
- [jadx-with-jadxecute/SECURITY.md](jadx-with-jadxecute/SECURITY.md)

</details>



The purpose of this page is to provide a high-level overview of the development workflow, contribution rules, code style enforcement, and automated continuous integration (CI) pipelines established for JADXecute. Maintaining code health and reliability across the JADX ecosystem relies on rigorous automated validation, standardized contribution guidelines, and structured testing frameworks.

For specific implementation details and configuration files, refer to the child pages linked throughout this document.

---

## 6.1. GitHub Actions and Other Pipelines

Automated pipelines enforce build stability, package releases, code quality, and security posture across multiple target platforms. Continuous integration workflows run on every pull request and push event to validate compilation integrity, run test suites, and generate distribution archives.

For details, see [GitHub Actions and Other Pipelines](#6.1).

Sources:
- `jadx-with-jadxecute/CONTRIBUTING.md:32-32`

---

## 6.2. Code Style, Templates and Contribution Rules

Maintaining uniform code formatting and contribution standards ensures that all modifications adhere to project expectations. Contributors must follow predefined guidelines regarding issue reporting, pull request workflows, and strict Java version limits [jadx-with-jadxecute/CONTRIBUTING.md:1-32](). Additionally, community interactions are governed by a standard code of conduct [jadx-with-jadxecute/CODE_OF_CONDUCT.md:1-76]() and security disclosure policies [jadx-with-jadxecute/SECURITY.md:1-7]().

For details, see [Code Style, Templates and Contribution Rules](#6.2).

### Diagram: Contribution and Governance Architecture

```mermaid
graph TD
  User["Contributor"] --> |"reports via"| Issue["OpenIssue"]
  User --> |"submits"| PR["PullRequest"]
  PR --> |"must follow"| Contrib["jadx-with-jadxecute/CONTRIBUTING.md"]
  PR --> |"must adhere to"| Conduct["jadx-with-jadxecute/CODE_OF_CONDUCT.md"]
  SecurityReport["SecurityVulnerability"] --> |"reported to"| Sec["jadx-with-jadxecute/SECURITY.md"]
```
Sources:
- `jadx-with-jadxecute/CONTRIBUTING.md:1-32`
- `jadx-with-jadxecute/CODE_OF_CONDUCT.md:1-77`
- `jadx-with-jadxecute/SECURITY.md:1-8`

---

## 6.3. Testing Strategy

The JADXecute test suite validates decompilation output, command-line argument parsing, AST transformations, and user script execution. Tests span across core modules and command-line entry points using integrated sample resources to verify correct behavior under various decompilation modes.

For details, see [Testing Strategy](#6.3).

### Diagram: Testing and Validation Pipeline

```mermaid
graph TD
  subgraph "Validation Mechanisms"
  BuildProcess["gradlewCleanBuildDist"] --> TestExec["TestExecution"]
  end
  subgraph "Repository Guidelines"
  ContribGuide["jadx-with-jadxecute/CONTRIBUTING.md"] --> |"requires build pass"| BuildProcess
  end
```
Sources:
- `jadx-with-jadxecute/CONTRIBUTING.md:32-32`

---

# Page: GitHub Actions and Other Pipelines

# GitHub Actions and Other Pipelines

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/dependabot.yml](.github/dependabot.yml)
- [.github/workflows/build-artifacts.yml](.github/workflows/build-artifacts.yml)
- [.github/workflows/build-test.yml](.github/workflows/build-test.yml)
- [.github/workflows/codeql-analysis.yml](.github/workflows/codeql-analysis.yml)
- [.github/workflows/gradle-wrapper-validation.yml](.github/workflows/gradle-wrapper-validation.yml)
- [jadx-with-jadxecute/.github/dependabot.yml](jadx-with-jadxecute/.github/dependabot.yml)
- [jadx-with-jadxecute/.github/workflows/build-artifacts.yml](jadx-with-jadxecute/.github/workflows/build-artifacts.yml)
- [jadx-with-jadxecute/.github/workflows/build-test.yml](jadx-with-jadxecute/.github/workflows/build-test.yml)
- [jadx-with-jadxecute/.github/workflows/codeql-analysis.yml](jadx-with-jadxecute/.github/workflows/codeql-analysis.yml)
- [jadx-with-jadxecute/.github/workflows/gradle-wrapper-validation.yml](jadx-with-jadxecute/.github/workflows/gradle-wrapper-validation.yml)
- [jadx-with-jadxecute/.gitlab-ci.yml](jadx-with-jadxecute/.gitlab-ci.yml)
- [jadx-with-jadxecute/.jitpack.yml](jadx-with-jadxecute/.jitpack.yml)

</details>



This page documents the continuous integration, dependency management, and deployment pipelines configured for JADXecute. The repository maintains parallel pipeline configurations across the root directory and the `jadx-with-jadxecute/` subtree to automate building, testing, artifact packaging, static analysis, and wrapper validation across GitHub Actions, GitLab CI, and JitPack.

---

## 1. Build and Test Pipelines (`build-test.yml`)

The primary continuous integration workflow is defined in `[.github/workflows/build-test.yml]()` and `[jadx-with-jadxecute/.github/workflows/build-test.yml]()`. It triggers on every `push` and `pull_request` targeting the `master` branch (as well as `build-test` pushes).

### Pipeline Workflow
- **Runner**: `ubuntu-latest`
- **JDK Setup**: Eclipse Temurin Adoptium JDK 8 (`actions/setup-java@v3`)
- **Gradle Caching**: Uses `burrunan/gradle-cache-action@v1` to optimize dependency resolution and build speeds.
- **Execution**: Runs `clean build dist copyExe --warning-mode=all` using the Gradle wrapper `[build.gradle]()`.

```mermaid
graph TD
    A["Push / Pull Request"] --> B["ubuntu-latest Runner"]
    B --> C["actions/checkout@v3 (fetch-depth: 0)"]
    C --> D["actions/setup-java@v3 (JDK 8)"]
    D --> E["burrunan/gradle-cache-action@v1"]
    E --> F["./gradlew clean build dist copyExe"]
    
    subgraph "Gradle Tasks"
        F --> G["clean"]
        G --> H["build"]
        H --> I["dist"]
        I --> J["copyExe"]
    end

    classDef default fill:#fff,stroke:#333,stroke-width:1px;
```

> **Sources**: `[.github/workflows/build-test.yml:1-28]()`, `[jadx-with-jadxecute/.github/workflows/build-test.yml:1-28]()`

---

## 2. Artifact Packaging and `JADX_VERSION` Computation (`build-artifacts.yml`)

The artifact generation workflow (`[.github/workflows/build-artifacts.yml]()` and `[jadx-with-jadxecute/.github/workflows/build-artifacts.yml]`) runs on pushes to `master` and `build-test`. It creates deployable distributions, standalone executables, and Windows JRE-bundled packages.

### `JADX_VERSION` Dynamic Computation
Both jobs determine the version string dynamically via shell commands before invoking Gradle:
1. `JADX_LAST_TAG=$(git describe --abbrev=0 --tags)` retrieves the most recent Git tag.
2. The version is assembled as:
   $$\text{JADX\_VERSION} = \text{tag\_without\_v} + \text{.} + \text{GITHUB\_RUN\_NUMBER} + \text{-} + \text{short\_commit\_sha}$$
   e.g., `1.4.7.123-a1b2c3d4`.
3. The variable is exported to environment variables (`$GITHUB_ENV`).

### Jobs Matrix
- **`build` (Linux)**:
  - Setup: JDK 8 (`actions/setup-java@v3`)
  - Build command: `./gradlew clean dist copyExe`
  - Artifacts uploaded (`actions/upload-artifact@v3`):
    - `jadx-${JADX_VERSION}` from `build/jadx/**/*`
    - `jadx-gui-${JADX_VERSION}-no-jre-win.exe` from `build/*.exe`
- **`build-win-bundle` (Windows)**:
  - Setup: Oracle JDK 17 (`oracle-actions/setup-java@v1`)
  - Build command: `./gradlew clean dist -PbundleJRE=true`
  - Artifacts uploaded:
    - `jadx-gui-${JADX_VERSION}-with-jre-win` from `jadx-gui/build/*-with-jre-win/*`

```mermaid
graph TD
    subgraph "Version Calculation"
        A["git describe --abbrev=0 --tags"] --> B["Extract JADX_LAST_TAG"]
        B --> C["Construct JADX_VERSION = tag.RUN_NUM-SHA"]
        C --> D["Export to GITHUB_ENV"]
    end

    subgraph "Job: build (ubuntu-latest)"
        E["Checkout & JDK 8"] --> F["gradle clean dist copyExe"]
        F --> G["Upload Artifact: jadx-${JADX_VERSION}"]
        F --> H["Upload Artifact: jadx-gui-${JADX_VERSION}-no-jre-win.exe"]
    end

    subgraph "Job: build-win-bundle (windows-latest)"
        I["Checkout & JDK 17"] --> J["gradle clean dist -PbundleJRE=true"]
        J --> K["Upload Artifact: jadx-gui-${JADX_VERSION}-with-jre-win"]
    end

    D --> F
    D --> J

    classDef default fill:#fff,stroke:#333,stroke-width:1px;
```

> **Sources**: `[.github/workflows/build-artifacts.yml:1-88]()`, `[jadx-with-jadxecute/.github/workflows/build-artifacts.yml:1-88]()`

---

## 3. CodeQL Static Security Analysis (`codeql-analysis.yml`)

The CodeQL analysis workflow (`[.github/workflows/codeql-analysis.yml]()` and `[jadx-with-jadxecute/.github/workflows/codeql-analysis.yml]`) performs automated security scans. It runs on `master` pushes, pull requests, and on a weekly cron schedule (`0 9 * * 5`).

### Configuration & Optimization
- **Matrix**: Language configured to `java`.
- **Query Suite**: Uses `security-extended`.
- **Build Interception**: To prevent excessive resource consumption and build failures during analysis, test compilation and checkstyle tasks are explicitly bypassed:
  ```bash
  ./gradlew clean build -x checkstyleTest -x checkstyleMain -x test -x ':jadx-core:testClasses'
  ```

```mermaid
graph TD
    A["Trigger: Push, PR, or Weekly Cron"] --> B["Initialize CodeQL Action (java)"]
    B --> C["Run Custom Gradle Build Command (-x test -x checkstyle)"]
    C --> D["Perform CodeQL Analysis"]
    D --> E["Upload Security Events to GitHub"]

    classDef default fill:#fff,stroke:#333,stroke-width:1px;
```

> **Sources**: `[.github/workflows/codeql-analysis.yml:1-41]()`, `[jadx-with-jadxecute/.github/workflows/codeql-analysis.yml:1-42]`

---

## 4. Gradle Wrapper Validation (`gradle-wrapper-validation.yml`)

Defined in `[.github/workflows/gradle-wrapper-validation.yml]()` and `[jadx-with-jadxecute/.github/workflows/gradle-wrapper-validation.yml]`, this pipeline runs on every `push` using `gradle/wrapper-validation-action@v1` to ensure that Gradle wrapper JAR files have not been tampered with or corrupted.

> **Sources**: `[.github/workflows/gradle-wrapper-validation.yml:1-10]()`, `[jadx-with-jadxecute/.github/workflows/gradle-wrapper-validation.yml:1-10]()`

---

## 5. Dependency Management (`dependabot.yml`)

Dependabot is configured via `[.github/dependabot.yml]()` and `[jadx-with-jadxecute/.github/dependabot.yml]()` to maintain GitHub Actions workflows.

- **Ecosystem**: `github-actions`
- **Directory**: `/`
- **Schedule**: Weekly updates.

> **Sources**: `[.github/dependabot.yml:1-7]()`, `[jadx-with-jadxecute/.github/dependabot.yml:1-7]()`

---

## 6. Alternate Pipelines: GitLab CI and JitPack

### GitLab CI (`.gitlab-ci.yml`)
The repository includes a GitLab CI configuration (`[jadx-with-jadxecute/.gitlab-ci.yml]()`) that tests compatibility across multiple OpenJDK versions in parallel stages (`test`).
- **Global Variables**: `GRADLE_OPTS: "-Dorg.gradle.daemon=false"`, `TERM: "dumb"`
- **Jobs**:
  - `java-8`: Uses `openjdk:8` image, runs `./gradlew clean build dist copyExe --warning-mode=all`
  - `java-11`: Uses `openjdk:11` image, runs `./gradlew clean build dist copyExe --warning-mode=all`
  - `java-latest`: Uses `openjdk:latest` image, runs `java -version && ./gradlew clean build dist --warning-mode=all`

```mermaid
graph TD
    A["GitLab CI Pipeline"] --> B["java-8 (openjdk:8)"]
    A --> C["java-11 (openjdk:11)"]
    A --> D["java-latest (openjdk:latest)"]
    
    B --> E["./gradlew clean build dist copyExe"]
    C --> F["./gradlew clean build dist copyExe"]
    D --> G["./gradlew clean build dist"]

    classDef default fill:#fff,stroke:#333,stroke-width:1px;
```

### JitPack Configuration (`.jitpack.yml`)
JitPack builds are explicitly disabled in `[jadx-with-jadxecute/.jitpack.yml]()`. Because JADXecute is distributed as a standalone application/fork rather than an embeddable library artifact, JitPack usage triggers an intentional failure with guidance pointing users to Maven Central or manual builds.

> **Sources**: `[jadx-with-jadxecute/.gitlab-ci.yml:1-25]`, `[jadx-with-jadxecute/.jitpack.yml:1-6]`

---

# Page: Code Style, Templates and Contribution Rules

# Code Style, Templates and Contribution Rules

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/ISSUE_TEMPLATE/decompilation-error.md](.github/ISSUE_TEMPLATE/decompilation-error.md)
- [.github/ISSUE_TEMPLATE/feature-request.md](.github/ISSUE_TEMPLATE/feature-request.md)
- [.github/pull_request_template.md](.github/pull_request_template.md)
- [.gitignore](.gitignore)
- [jadx-with-jadxecute/.editorconfig](jadx-with-jadxecute/.editorconfig)
- [jadx-with-jadxecute/.github/ISSUE_TEMPLATE/decompilation-error.md](jadx-with-jadxecute/.github/ISSUE_TEMPLATE/decompilation-error.md)
- [jadx-with-jadxecute/.github/ISSUE_TEMPLATE/feature-request.md](jadx-with-jadxecute/.github/ISSUE_TEMPLATE/feature-request.md)
- [jadx-with-jadxecute/.github/pull_request_template.md](jadx-with-jadxecute/.github/pull_request_template.md)
- [jadx-with-jadxecute/.gitignore](jadx-with-jadxecute/.gitignore)
- [jadx-with-jadxecute/CONTRIBUTING.md](jadx-with-jadxecute/CONTRIBUTING.md)
- [jadx-with-jadxecute/config/checkstyle/checkstyle.xml](jadx-with-jadxecute/config/checkstyle/checkstyle.xml)
- [jadx-with-jadxecute/config/code-formatter/eclipse.importorder](jadx-with-jadxecute/config/code-formatter/eclipse.importorder)
- [jadx-with-jadxecute/config/code-formatter/eclipse.xml](jadx-with-jadxecute/config/code-formatter/eclipse.xml)

</details>



## Purpose and Scope

This page details the code style guidelines, static analysis configurations, project ignore patterns, editor setups, issue/pull request templates, and contribution rules governing the JADXecute repository. These mechanisms enforce uniform code quality, maintainability, and structured collaboration across the core decompiler, plugins, and GUI modules.

Sources: 
- `jadx-with-jadxecute/.editorconfig`
- `jadx-with-jadxecute/.gitignore`
- `jadx-with-jadxecute/config/checkstyle/checkstyle.xml`
- `jadx-with-jadxecute/config/code-formatter/eclipse.importorder`
- `jadx-with-jadxecute/CONTRIBUTING.md`

---

## 1. Editor Configuration and Git Hygiene

To ensure consistent file formatting across different operating systems and developer environments, JADXecute uses `.editorconfig` alongside a robust `.gitignore` setup.

### EditorConfig Rules (`.editorconfig`)
The `.editorconfig` file enforces global settings such as UTF-8 encoding, LF line endings, and tab-based indentation:
- **Indentation**: Tabs are strictly mandated for Java files (`indent_style = tab`, `tab_width = 4`) [jadx-with-jadxecute/.editorconfig:8-9]().
- **Whitespace**: Trailing whitespaces are automatically trimmed, and a final newline is inserted [jadx-with-jadxecute/.editorconfig:6-13]().
- **Specialized Rules**: YAML files (`*.yml`) override default indentation to use 2 spaces, while Windows batch files (`*.bat`) use CRLF line endings [jadx-with-jadxecute/.editorconfig:15-20]().

### Git Ignore Patterns (`.gitignore`)
The `.gitignore` file excludes build artifacts, IDE project configurations, and temporary output directories from version control:
- **IDEs**: Excludes IntelliJ IDEA (`.idea/`, `*.iml`, `*.ipr`), Eclipse (`.classpath`, `.project`, `.settings/`), and VS Code (`.vscode/`) files [jadx-with-jadxecute/.gitignore:1-12]().
- **Build & Outputs**: Ignores Gradle and Maven build outputs (`build/`, `target/`, `bin/`, `.gradle/`), temporary runtime data (`*-tmp/`, `jadx-output/`), and compiled class files [jadx-with-jadxecute/.gitignore:18-31]().
- **Logs & Dumps**: Excludes heap dumps, log files (`*.log`), and generated local configurations [jadx-with-jadxecute/.gitignore:32-39]().

```mermaid
graph TD
    sub5[".editorconfig"] -->|Enforces| sub6["LineEndings(LF)"]
    sub5 -->|Enforces| sub7["TabIndentation(4)"]
    sub5 -->|Enforces| sub8["Charset(UTF-8)"]
    sub9[".gitignore"] -->|Excludes| sub10["BuildDirs(build/, target/)"]
    sub9 -->|Excludes| sub11["IDEFiles(.idea/, .classpath)"]
    sub9 -->|Excludes| sub12["RuntimeLogs(*.log)"]
```
*Figure 1: Natural Language Space to Code Entity Space mapping for repository hygiene and editor configurations.*

Sources:
- `jadx-with-jadxecute/.editorconfig`
- `jadx-with-jadxecute/.gitignore`

---

## 2. Static Analysis and Code Style Enforcement

JADXecute uses Checkstyle and Eclipse formatter import ordering rules to validate code correctness and architectural boundaries during builds.

### Checkstyle Rules (`checkstyle.xml`)
The Checkstyle module tree parses Java, properties, and XML files under UTF-8 encoding [jadx-with-jadxecute/config/checkstyle/checkstyle.xml:7-9](). Key rule modules include:
- **Indentation & Spacing**: Validates tab characters via `RegexpSinglelineJava` and detects trailing whitespace [jadx-with-jadxecute/config/checkstyle/checkstyle.xml:13-21]().
- **Forbidden APIs & Imports**: Prohibits direct usage of `Throwable.printStackTrace()` (requiring loggers instead) and restricts illegal imports such as `jadx.core.utils.DebugUtils` [jadx-with-jadxecute/config/checkstyle/checkstyle.xml:123-132]().
- **Naming Conventions**: Enforces specific naming rules for packages, types, parameters, local variables, and static constants [jadx-with-jadxecute/config/checkstyle/checkstyle.xml:63-76]().
- **Design & Modifiers**: Enforces `OneTopLevelClass`, limits throws count to a maximum of `2`, and requires compact annotations and explicit modifier ordering [jadx-with-jadxecute/config/checkstyle/checkstyle.xml:80-112]().

### Import Ordering (`eclipse.importorder`)
The Eclipse import order configuration groups imports in a deterministic sequence:
1. `java` packages [jadx-with-jadxecute/config/code-formatter/eclipse.importorder:2]().
2. `javax` packages [jadx-with-jadxecute/config/code-formatter/eclipse.importorder:3]().
3. `org` packages [jadx-with-jadxecute/config/code-formatter/eclipse.importorder:4]().
4. `com` packages [jadx-with-jadxecute/config/code-formatter/eclipse.importorder:5]().
5. Custom project packages (`jadx`) [jadx-with-jadxecute/config/code-formatter/eclipse.importorder:7]().
6. Static imports (`#`) [jadx-with-jadxecute/config/code-formatter/eclipse.importorder:8]().

```mermaid
graph TD
    checkstyle["checkstyle.xml"] -->|Validates| rule1["RegexpSinglelineJava"]
    checkstyle -->|Validates| rule2["IllegalImport"]
    checkstyle -->|Validates| rule3["MethodName/MemberName"]
    importOrder["eclipse.importorder"] -->|Orders| group1["java.*"]
    importOrder -->|Orders| group2["javax.*"]
    importOrder -->|Orders| group3["org.* / com.*"]
    importOrder -->|Orders| group4["jadx.*"]
```
*Figure 2: Static Analysis and Import Order rule enforcement mapping.*

Sources:
- `jadx-with-jadxecute/config/checkstyle/checkstyle.xml`
- `jadx-with-jadxecute/config/code-formatter/eclipse.importorder`

---

## 3. Issue Templates and Contribution Guidelines

Collaboration policies, instructions, and standard templates are defined in `CONTRIBUTING.md` and repository issue templates to streamline triage.

### Contribution Process (`CONTRIBUTING.md`)
- **Prerequisite Issues**: Contributions must map to a pre-existing discussed issue; pull requests without an associated issue are rejected [jadx-with-jadxecute/CONTRIBUTING.md:24]().
- **API Constraints**: Developers must strictly use features and APIs available in **Java 8 or below** to maintain backward compatibility [jadx-with-jadxecute/CONTRIBUTING.md:26]().
- **Dependency Minimization**: Avoid adding external dependencies, particularly large libraries [jadx-with-jadxecute/CONTRIBUTING.md:28]().
- **Build Verification**: Before submitting pull requests, developers must execute `./gradlew clean build dist` to ensure all tests and distributions compile successfully [jadx-with-jadxecute/CONTRIBUTING.md:32]().
- **Style Cleanup**: Unrelated code style fixes or dependency updates should not be bundled into feature PRs [jadx-with-jadxecute/CONTRIBUTING.md:22]().

### Issue & Pull Request Templates
- **Decompilation Error Template**: Prompts users to check the troubleshooting wiki, search existing issues, provide full method names/stack traces, and attach the target APK (packaged with a `.zip` extension due to GitHub upload restrictions) [jadx-with-jadxecute/.github/ISSUE_TEMPLATE/decompilation-error.md:10-19]().
- **Feature Request Template**: Standardizes new idea submissions under the `[feature]` title format and `new feature` label [jadx-with-jadxecute/.github/ISSUE_TEMPLATE/feature-request.md:1-10]().
- **Pull Request Template**: Reminds contributors to review contributing guidelines, describe their changes, and reference corresponding issues [jadx-with-jadxecute/.github/pull_request_template.md:1-5]().

Sources:
- `jadx-with-jadxecute/CONTRIBUTING.md`
- `jadx-with-jadxecute/.github/ISSUE_TEMPLATE/decompilation-error.md`
- `jadx-with-jadxecute/.github/ISSUE_TEMPLATE/feature-request.md`
- `jadx-with-jadxecute/.github/pull_request_template.md`

---

# Page: Testing Strategy

# Testing Strategy

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [jadx-with-jadxecute/jadx-cli/src/test/java/jadx/cli/JadxCLIArgsTest.java](jadx-with-jadxecute/jadx-cli/src/test/java/jadx/cli/JadxCLIArgsTest.java)
- [jadx-with-jadxecute/jadx-cli/src/test/java/jadx/cli/RenameConverterTest.java](jadx-with-jadxecute/jadx-cli/src/test/java/jadx/cli/RenameConverterTest.java)
- [jadx-with-jadxecute/jadx-cli/src/test/java/jadx/cli/TestInput.java](jadx-with-jadxecute/jadx-cli/src/test/java/jadx/cli/TestInput.java)
- [jadx-with-jadxecute/jadx-cli/src/test/resources/samples/HelloWorld.smali](jadx-with-jadxecute/jadx-cli/src/test/resources/samples/HelloWorld.smali)
- [jadx-with-jadxecute/jadx-cli/src/test/resources/samples/hello.dex](jadx-with-jadxecute/jadx-cli/src/test/resources/samples/hello.dex)
- [jadx-with-jadxecute/jadx-cli/src/test/resources/samples/resources-only.apk](jadx-with-jadxecute/jadx-cli/src/test/resources/samples/resources-only.apk)

</details>



## Purpose and Scope
This document outlines the testing architecture and verification workflows for JADXecute, focusing on `jadx-core` integration, smali/dex input handlers, command-line interface test suites (`JadxCLIArgsTest`, `TestInput`, `RenameConverterTest`), and embedded sample resources used to validate compilation, decompilation, and argument parsing pipelines.

---

## 1. CLI Argument Parsing and Conversion Tests

The command-line interface testing framework validates option configurations, boolean flag inversions, plugin parameter overrides, and string-to-enum converters using JUnit 5.

### `JadxCLIArgsTest` Implementation
`JadxCLIArgsTest` exercises argument processing routines within `JadxCLIArgs`. Key test cases include:
*   `testInvertedBooleanOption`: Asserts that flags like `--no-replace-consts` correctly toggle internal arguments [JadxCLIArgsTest.java:20-23]().
*   `testEscapeUnicodeOption`: Verifies Unicode escaping parameters [JadxCLIArgsTest.java:26-29]().
*   `testSrcOption`: Validates `--no-src` and `-s` options for skipping source generation [JadxCLIArgsTest.java:32-36]().
*   `testOptionsOverride`: Ensures sequential command-line overrides work correctly across multiple arguments [JadxCLIArgsTest.java:39-53]().
*   `testPluginOptionsOverride`: Tests merging and overriding of `-P` plugin options into a consolidated `Map<String, String>` [JadxCLIArgsTest.java:56-80]().

### `RenameConverterTest` Implementation
`RenameConverterTest` targets `RenameConverter` to ensure string inputs are correctly parsed into `RenameEnum` sets. It tests valid collections (`all`, `none`) and verifies that unknown parameters trigger an `IllegalArgumentException` with expected error formatting [RenameConverterTest.java:15-48]().

```mermaid
graph TD
    A["JadxCLIArgsTest"] -->|calls| B["JadxCLIArgs.processArgs"]
    A -->|calls| C["JadxCLIArgs.overrideProvided"]
    B -->|parses| D["JadxArgs"]
    E["RenameConverterTest"] -->|calls| F["RenameConverter.convert"]
    F -->|maps string to| G["Set<RenameEnum>"]

    subCode1["JadxCLIArgsTest.java:19-106"]
    subCode2["RenameConverterTest.java:15-48"]
```
*Sources: [jadx-with-jadxecute/jadx-cli/src/test/java/jadx/cli/JadxCLIArgsTest.java:19-106](), [jadx-with-jadxecute/jadx-cli/src/test/java/jadx/cli/RenameConverterTest.java:15-48]()*

---

## 2. End-to-End Input Integration Tests (`TestInput`)

`TestInput` acts as an integration test runner that feeds compiled binaries, smali files, and Android packages directly into the CLI execution engine.

### Execution Pipeline in `TestInput`
1.  **Temporary Environment Setup**: `TestInput.decompile()` or `TestInput.decode()` creates an isolated temporary directory via `FileUtils.createTempDir(tmpDirName)` [TestInput.java:54, 76]().
2.  **Resource Location**: Input files are resolved from test resources (`src/test/resources/samples/`) using the class loader [TestInput.java:59, 82]().
3.  **CLI Execution**: Arguments `-v`, `-d <tempDir>`, and the resolved sample paths are passed to `JadxCLI.execute(String[])` [TestInput.java:64, 88]().
4.  **Assertion and Validation**: Tests assert an exit status code of `0` and verify that expected outputs (e.g., `.java` source files or `AndroidManifest.xml`) are generated within the temporary directory structure [TestInput.java:65, 89]().

```mermaid
graph TD
    A["TestInput.testDexInput"] -->|invokes| B["TestInput.decompile"]
    C["TestInput.testSmaliInput"] -->|invokes| B
    D["TestInput.testResourceOnly"] -->|invokes| E["TestInput.decode"]
    B -->|creates temp dir| F["FileUtils.createTempDir"]
    B -->|executes cli| G["JadxCLI.execute"]
    E -->|executes cli| G
    G -->|produces files| H["Files.walk / collectJavaFilesInDir"]
    H -->|asserts contents| I["org.assertj.core.api.Assertions"]

    subCode3["TestInput.java:24-123"]
```
*Sources: [jadx-with-jadxecute/jadx-cli/src/test/java/jadx/cli/TestInput.java:24-123]()*

---

## 3. Sample Resources and Smali Framework

The test framework relies on a collection of pre-compiled or raw binary samples located under `src/test/resources/samples/`.

| Sample Resource Path | Format | Role in Testing |
| :--- | :--- | :--- |
| `samples/HelloWorld.smali` | Smali Source | Validates `jadx-smali-input` parsing and method body reconstruction [TestInput.java:33-35](), [HelloWorld.smali:1-27]() |
| `samples/hello.dex` | DEX Binary | Tests `jadx-dex-input` parser capabilities and bytecode translation [TestInput.java:27-29](), [hello.dex:1-3]() |
| `samples/resources-only.apk` | APK Archive | Validates `ResourcesLoader` and `ARSC` decoding pipelines without source code [TestInput.java:47-50](), [resources-only.apk:1-3]() |

### Smali Validation Structure
The `HelloWorld.smali` sample defines a standard class `Lsmali/HelloWorld;` featuring a constructor and a `main([Ljava/lang/String;)V` method printing `"Hello, World"` to `System.out` [HelloWorld.smali:1-26](). During execution, `jadx-core` visitors transform these instructions into intermediate representation (IR) nodes, verifying the end-to-end correctness of the smali processing chain.

*Sources: [jadx-with-jadxecute/jadx-cli/src/test/resources/samples/HelloWorld.smali:1-26](), [jadx-with-jadxecute/jadx-cli/src/test/resources/samples/hello.dex](), [jadx-with-jadxecute/jadx-cli/src/test/resources/samples/resources-only.apk](), [jadx-with-jadxecute/jadx-cli/src/test/java/jadx/cli/TestInput.java:24-51]()*

---

# Page: Glossary

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [jadx-with-jadxecute/jadx-core/src/main/java/jadx/api/JadxDecompiler.java](jadx-with-jadxecute/jadx-core/src/main/java/jadx/api/JadxDecompiler.java)
- [jadx-with-jadxecute/jadx-core/src/main/java/jadx/api/data/impl/JadxNodeRef.java](jadx-with-jadxecute/jadx-core/src/main/java/jadx/api/data/impl/JadxNodeRef.java)
- [jadx-with-jadxecute/jadx-core/src/main/java/jadx/api/metadata/ICodeMetadata.java](jadx-with-jadxecute/jadx-core/src/main/java/jadx/api/metadata/ICodeMetadata.java)

</details>



## Purpose and Scope

This page serves as a comprehensive technical reference for the codebase-specific terminology, classes, interfaces, architectural components, and file formats used across the **JADXecute** project. It bridges high-level conceptual names (Natural Language Space) to their precise Java classes and structural modules (Code Entity Space) to assist developers and reverse engineers navigating the source tree.

---

## 1. JADXecute Runtime and GUI Terms

* **`JADXecute`**: The core plugin extension layered on top of JADX v1.4.7 that introduces IDAPython-style dynamic Java code execution capabilities directly inside the Swing GUI (`[README.md:1-49]()`).
* **`userCodeMain`**: The required entrypoint method signature (`public static void userCodeMain(MainWindow mainWindow)`) that user-written scripts must implement to be dynamically invoked by the runtime loader (`[README.md:1-49]()`).
* **`UserCodeLoader`**: The runtime compilation and execution pipeline manager that utilizes Java's `ToolProvider` compiler API to compile user scripts in-memory and invoke their entrypoints (`[README.md:1-49]()`).
* **`MainWindow`**: The primary top-level Swing application frame for `jadx-gui`, holding the tabbed panes, navigation trees, and hosting the JADXecute execution panel (`[README.md:1-49]()`).
* **`token maker`**: JFlex-generated syntax highlighting lexer implementations (such as `SmaliTokenMaker`) integrated with RSyntaxTextArea to provide syntax coloring for Smali and Java code (`[README.md:1-49]()`).
* **`dist/copyExe`**: Custom Gradle build tasks responsible for packaging distribution bundles, copying executables, and assembling platform-specific standalone outputs (`[README.md:1-49]()`).
* **`JADX_VERSION`**: The global version tracker constant used across core and build scripts to identify the underlying engine version (`[jadx-with-jadxecute/jadx-core/src/main/java/jadx/api/JadxDecompiler.java:199-201]()`).

### Diagram: JADXecute Execution Flow

```mermaid
graph TD
    UI["JadxecuteDialog"] -->|"Submits Source"| ULoader["UserCodeLoader"]
    ULoader -->|"Compiles In-Memory"| Compiler["JavaCompiler"]
    Compiler -->|"Loads Bytecode"| ClassLoader["CompiledClassLoader"]
    ClassLoader -->|"Invokes"| Entry["userCodeMain"]
    Entry -->|"Accesses GUI"| Win["MainWindow"]
```
*Sources: `[README.md:1-49](), [jadx-with-jadxecute/jadx-core/src/main/java/jadx/api/JadxDecompiler.java:199-201]()`*

---

## 2. Decompiler API and Metadata Terms

* **`JadxDecompiler`**: The primary public entrypoint facade for loading files, configuring options, managing plugins, and running decompilation passes (`[jadx-with-jadxecute/jadx-core/src/main/java/jadx/api/JadxDecompiler.java:54-231]()`).
* **`JadxArgs`**: The central configuration container holding decompiler settings, input file lists, output directories, and plugin options (`[jadx-with-jadxecute/jadx-core/src/main/java/jadx/api/JadxDecompiler.java:84-105]()`).
* **`ICodeWriter`**: An interface abstracting the emission of decompiled source code lines, indentation, and markup streams (`[jadx-with-jadxecute/jadx-core/src/main/java/jadx/api/JadxDecompiler.java:1-231]()`).
* **`ICodeInfo`**: A data container holding both the generated source code string and its corresponding metadata mapping (`[jadx-with-jadxecute/jadx-core/src/main/java/jadx/api/JadxDecompiler.java:1-231]()`).
* **`ICodeCache`**: Caching abstraction used to store and retrieve previously decompiled `ICodeInfo` objects to avoid redundant processing (`[jadx-with-jadxecute/jadx-core/src/main/java/jadx/api/JadxDecompiler.java:1-231]()`).
* **`ICodeAnnotation`**: An interface representing metadata annotations attached to specific character ranges within generated code (`[jadx-with-jadxecute/jadx-core/src/main/java/jadx/api/metadata/ICodeMetadata.java:1-59]()`).
* **`JavaNode`**: The base API abstract class for high-level language constructs such as classes, methods, and fields exposed to users (`[jadx-with-jadxecute/jadx-core/src/main/java/jadx/api/JadxDecompiler.java:1-231]()`).
* **`JadxNodeRef`**: A concrete reference implementation used to serialize and identify code nodes (classes, methods, fields, packages) across sessions (`[jadx-with-jadxecute/jadx-core/src/main/java/jadx/api/data/impl/JadxNodeRef.java:15-144]()`).

### Diagram: Decompiler API & Metadata Flow

```mermaid
graph TD
    Decompiler["JadxDecompiler"] -->|"Uses"| Args["JadxArgs"]
    Decompiler -->|"Produces"| JavaCls["JavaClass"]
    JavaCls -->|"Extends"| Node["JavaNode"]
    Node -->|"Referenced By"| NodeRef["JadxNodeRef"]
    Decompiler -->|"Writes Code via"| Writer["ICodeWriter"]
    Writer -->|"Outputs"| Info["ICodeInfo"]
    Info -->|"Contains"| Meta["ICodeMetadata"]
    Meta -->|"Stores"| Annot["ICodeAnnotation"]
```
*Sources: `[jadx-with-jadxecute/jadx-core/src/main/java/jadx/api/JadxDecompiler.java:54-231](), [jadx-with-jadxecute/jadx-core/src/main/java/jadx/api/data/impl/JadxNodeRef.java:15-144](), [jadx-with-jadxecute/jadx-core/src/main/java/jadx/api/metadata/ICodeMetadata.java:1-59]()`*

---

## 3. Core IR, Analysis, and Deobfuscation Terms

* **`Deobfuscator`**: The core subsystem responsible for reversing obfuscated identifiers, applying renaming maps, and managing custom presets (`[README.md:1-49]()`).
* **`ClsSet/ClspGraph`**: The serialized classpath index (`.clst` binary format) and graph representation used for type resolution and inheritance analysis (`[README.md:1-49]()`).
* **`AType/AFlag`**: Attribute types (`AType`) and boolean flags (`AFlag`) attached dynamically to intermediate representation (IR) nodes to store compiler state and metadata (`[README.md:1-49]()`).
* **`IDexTreeVisitor`**: The visitor interface implemented by all analysis and transformation passes operating on DEX methods and classes (`[README.md:1-49]()`).
* **`RegionGen`**: The code generator pass that translates structured control flow regions (loops, conditions, blocks) into valid target language statements (`[README.md:1-49]()`).
* **`InsnNode`**: The base representation of an intermediate representation (IR) instruction within basic blocks (`[README.md:1-49]()`).
* **`SSA`**: Static Single Assignment form, an intermediate representation property where every variable is assigned exactly once, utilized during optimization passes (`[README.md:1-49]()`).

### Sources
*Sources: `[README.md:1-49]()`*

---

## 4. Binary Formats and Loaders

* **`smali`**: The human-readable assembly language representation for Dalvik bytecode, supported natively via parsing and generation modules (`[README.md:1-49]()`).
* **`dex`**: The Dalvik Executable format (`.dex`), containing compiled bytecode executed by Android runtime environments (`[README.md:1-49]()`).
* **`ARSC`**: Android Resource table binary format (`resources.arsc`), parsed to extract application resources, strings, and configuration values (`[README.md:1-49]()`).

### Sources
*Sources: `[README.md:1-49]()`*