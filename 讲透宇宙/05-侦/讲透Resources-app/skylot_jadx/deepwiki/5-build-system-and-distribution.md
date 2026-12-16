<!-- source: DeepWiki mcp.deepwiki.com · repo skylot/jadx · page 5 Build System and Distribution · fetched 2026-11-16 -->

# Build System and Distribution

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [build.gradle.kts](build.gradle.kts)
- [buildSrc/build.gradle.kts](buildSrc/build.gradle.kts)
- [buildSrc/src/main/kotlin/jadx-java.gradle.kts](buildSrc/src/main/kotlin/jadx-java.gradle.kts)
- [jadx-cli/build.gradle.kts](jadx-cli/build.gradle.kts)
- [jadx-core/build.gradle.kts](jadx-core/build.gradle.kts)
- [jadx-gui/build.gradle.kts](jadx-gui/build.gradle.kts)
- [jadx-plugins/jadx-aab-input/build.gradle.kts](jadx-plugins/jadx-aab-input/build.gradle.kts)
- [jadx-plugins/jadx-dex-input/build.gradle.kts](jadx-plugins/jadx-dex-input/build.gradle.kts)
- [jadx-plugins/jadx-java-convert/build.gradle.kts](jadx-plugins/jadx-java-convert/build.gradle.kts)
- [jadx-plugins/jadx-kotlin-metadata/build.gradle.kts](jadx-plugins/jadx-kotlin-metadata/build.gradle.kts)
- [jadx-plugins/jadx-smali-input/build.gradle.kts](jadx-plugins/jadx-smali-input/build.gradle.kts)

</details>



This document describes the Gradle-based build system used to compile JADX from source code into distributable artifacts. It covers the Gradle wrapper configuration, multi-module project structure, custom Gradle plugins, packaging tasks, and distribution formats. The build system produces three primary distribution bundles: a cross-platform ZIP, a Windows executable without a JRE, and a Windows executable with a bundled JRE.

---

## Purpose and Scope

The JADX build system orchestrates the compilation of various modules (core, GUI, CLI, and numerous plugins), enforces code quality standards, and produces platform-specific artifacts [build.gradle.kts:32-35](). It utilizes Gradle with Kotlin DSL and custom convention plugins defined in the `buildSrc` directory [buildSrc/build.gradle.kts:1-3]().

Key responsibilities include:
- **Compilation**: Building Java and Kotlin modules targeting Java bytecode [buildSrc/src/main/kotlin/jadx-java.gradle.kts:27-35]().
- **Code Quality**: Enforcing standards via Spotless and Checkstyle [build.gradle.kts:32-38]().
- **Testing**: Executing integration and unit tests with parallel execution [buildSrc/src/main/kotlin/jadx-java.gradle.kts:41-55]().
- **Packaging**: Generating shadow JARs (fat JARs), Windows executables via Launch4j, and custom JREs via jlink [jadx-gui/build.gradle.kts:8-10]().
- **Distribution**: Assembling final ZIP archives for various platforms [build.gradle.kts:147-192]().

Sources: [build.gradle.kts:32-35](), [buildSrc/build.gradle.kts:1-3](), [buildSrc/src/main/kotlin/jadx-java.gradle.kts:27-55](), [jadx-gui/build.gradle.kts:8-10]()

---

## Build System Architecture

The build system is structured as a hierarchical Gradle project where the root script coordinates global tasks and distribution, while `buildSrc` provides reusable logic.

### Build System Component Architecture
```mermaid
graph TB
    subgraph "Build_Configuration_Logic_(buildSrc)"
        BS["buildSrc/build.gradle.kts"]
        JP["jadx-java.gradle.kts"]
    end
    
    subgraph "Main_Application_Modules"
        CORE["jadx-core/build.gradle.kts"]
        GUI["jadx-gui/build.gradle.kts"]
        CLI["jadx-cli/build.gradle.kts"]
    end
    
    subgraph "Input_Plugins"
        DEX["jadx-dex-input/build.gradle.kts"]
        AAB["jadx-aab-input/build.gradle.kts"]
        KOT["jadx-kotlin-metadata/build.gradle.kts"]
    end

    BS --> JP
    
    JP --> CORE
    JP --> GUI
    JP --> CLI
    
    CORE --> GUI
    CORE --> CLI
    DEX --> CORE
```

Sources: [buildSrc/build.gradle.kts:1-3](), [buildSrc/src/main/kotlin/jadx-java.gradle.kts:3-6](), [jadx-core/build.gradle.kts:1-3](), [jadx-gui/build.gradle.kts:3-6](), [jadx-cli/build.gradle.kts:1-5]()

---

## Gradle Wrapper System

The Gradle Wrapper ensures reproducible builds by using a specific Gradle version across all development and CI environments.

- **Properties**: Defines the distribution URL and properties for verification.
- **Scripts**: `gradlew` (Unix) and `gradlew.bat` (Windows) handle the bootstrapping of the Gradle environment.
- **JVM Configuration**: The build can be customized via environment variables like `JADX_BUILD_JAVA_VERSION` [build.gradle.kts:19-30]() and `JADX_TEST_JAVA_VERSION` [jadx-core/build.gradle.kts:24-36]().

For details, see [Gradle Wrapper System](#5.1).

Sources: [build.gradle.kts:19-30](), [jadx-core/build.gradle.kts:24-36]()

---

## Build Configuration and Modules

JADX uses a multi-module structure where functionality is isolated into specific projects (e.g., `jadx-core`, `jadx-gui`, `jadx-plugins`).

### Convention Plugins (buildSrc)
Common build logic is encapsulated in `buildSrc`:
- **`jadx-java`**: Sets Java compatibility and configures testing with JUnit 5 [buildSrc/src/main/kotlin/jadx-java.gradle.kts:27-47]().
- **`jadx-library`**: Handles common library configurations for shared modules.

### Dependency Management
Dependencies are managed per-module. `jadx-gui` depends on `jadx-core`, `jadx-cli`, and various UI libraries like `flatlaf` and `rsyntaxtextarea` [jadx-gui/build.gradle.kts:13-50](). `jadx-core` serves as the base for most plugins [jadx-core/build.gradle.kts:5-7]().

For details, see [Build Configuration and Modules](#5.2).

Sources: [buildSrc/src/main/kotlin/jadx-java.gradle.kts:27-47](), [jadx-core/build.gradle.kts:5-7](), [jadx-gui/build.gradle.kts:13-50]()

---

## Distribution and Packaging

JADX produces several distribution formats to support different user needs and platforms.

### Packaging Pipeline Architecture
```mermaid
graph LR
    subgraph "Compilation"
        SRC["Source Code"] --> JAR["Standard JARs"]
    end
    
    subgraph "Packaging_Tasks"
        JAR --> SJ["shadowJar"]
        SJ --> L4J["launch4j"]
        SJ --> JLK["runtime (jlink)"]
    end
    
    subgraph "Distribution_Artifacts"
        SJ --> PACK["pack (Universal ZIP)"]
        L4J --> DWIN["distWin (Windows ZIP)"]
        JLK --> DJRE["distWinWithJre (Win+JRE ZIP)"]
    end
```

- **Shadow JAR**: The shadow plugin creates "fat" JARs containing all dependencies for the GUI [jadx-gui/build.gradle.kts:8]().
- **Launch4j**: Generates native Windows `.exe` wrappers that point to the shadow JAR [jadx-gui/build.gradle.kts:9]().
- **jlink (Runtime)**: The `beryx.runtime` plugin creates a stripped-down, custom JRE for the "with-JRE" distribution [jadx-gui/build.gradle.kts:10]().

### Distribution Formats
| Format | Task | Description |
|--------|------|-------------|
| **Cross-platform** | `pack` | ZIP containing shell/batch scripts and universal shadow JARs [build.gradle.kts:147-159](). |
| **Windows** | `distWin` | ZIP containing a Launch4j `.exe` and the GUI shadow JAR [build.gradle.kts:161-171](). |
| **Windows + JRE** | `distWinWithJre` | ZIP containing the `.exe`, JAR, and a bundled custom JRE [build.gradle.kts:173-182](). |

For details, see [Distribution and Packaging](#5.3).

Sources: [jadx-gui/build.gradle.kts:8-10](), [build.gradle.kts:147-182]()

---

## CI/CD and Quality Tools

JADX employs various quality tools to maintain code health, managed primarily through the root build script.

- **Spotless**: Enforces code formatting for Java (Eclipse formatter), Kotlin (ktlint), and Gradle scripts [build.gradle.kts:37-58]().
- **Checkstyle**: Validates Java code against predefined style rules [buildSrc/src/main/kotlin/jadx-java.gradle.kts:5]().

For details, see [CI/CD and Quality Tools](#5.4).

Sources: [build.gradle.kts:37-58](), [buildSrc/src/main/kotlin/jadx-java.gradle.kts:5]()

---

