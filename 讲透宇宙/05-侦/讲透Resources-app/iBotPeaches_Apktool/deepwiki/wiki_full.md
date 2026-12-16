# Page: Apktool Overview

# Apktool Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/analyze.yml](.github/workflows/analyze.yml)
- [.github/workflows/build.yml](.github/workflows/build.yml)
- [.github/workflows/gradle.yml](.github/workflows/gradle.yml)
- [README.md](README.md)
- [brut.apktool/apktool-cli/src/main/java/brut/apktool/Main.java](brut.apktool/apktool-cli/src/main/java/brut/apktool/Main.java)
- [brut.apktool/apktool-lib/src/main/java/brut/androlib/ApkBuilder.java](brut.apktool/apktool-lib/src/main/java/brut/androlib/ApkBuilder.java)
- [brut.apktool/apktool-lib/src/main/java/brut/androlib/ApkDecoder.java](brut.apktool/apktool-lib/src/main/java/brut/androlib/ApkDecoder.java)
- [brut.apktool/apktool-lib/src/main/java/brut/androlib/Config.java](brut.apktool/apktool-lib/src/main/java/brut/androlib/Config.java)
- [build.gradle.kts](build.gradle.kts)
- [gradle/scripts/publishing.gradle](gradle/scripts/publishing.gradle)

</details>



This document provides a comprehensive overview of Apktool, an open-source tool for reverse engineering Android APK files. It explains the purpose, architecture, multi-module repository layout, and main components of the system. For detailed information about the installation process, see [Installation](#1.1).

## Purpose and Function

Apktool is a tool designed for reverse engineering third-party, closed, binary Android applications (APKs). It provides functionality to:

1. Decode resources to near-original form.
2. Disassemble DEX code to human-readable Smali format.
3. Make modifications to the resources and code.
4. Rebuild the application back into a working APK.

Apktool was created to facilitate legitimate modifications such as app localization, adding new features, integrating with custom platforms, and application analysis and debugging.

Sources: [brut.apktool/apktool-cli/src/main/java/brut/apktool/Main.java:45-48](), [brut.apktool/apktool-lib/src/main/java/brut/androlib/ApkDecoder.java:46-48]()

## Key Features

| Feature | Description | Code Reference |
|---------|-------------|----------------|
| Resource Decoding | Extracts and decodes Android binary XML files, layouts, and resources. | `brut.androlib.res.ResDecoder` [brut.apktool/apktool-lib/src/main/java/brut/androlib/ApkDecoder.java:66-66]() |
| Smali Disassembly | Converts DEX bytecode into human-readable Smali code via `SmaliDecoder`. | `brut.androlib.smali.SmaliDecoder` [brut.apktool/apktool-lib/src/main/java/brut/androlib/ApkDecoder.java:64-65]() |
| APK Rebuilding | Reassembles modified files back into a working APK via `ApkBuilder`. | `brut.androlib.ApkBuilder` [brut.apktool/apktool-lib/src/main/java/brut/androlib/ApkBuilder.java:49-52]() |
| Framework Resource Handling | Manages vendor/device-specific framework resources via `Framework` class. | `brut.androlib.res.Framework` [brut.apktool/apktool-cli/src/main/java/brut/apktool/Main.java:28-28]() |
| Configuration-aware Processing | Preserves resource qualifiers and compression settings in `apktool.yml`. | `brut.androlib.Config` [brut.apktool/apktool-lib/src/main/java/brut/androlib/Config.java:22-25]() |
| Project Organization | Creates structured directories for easy modification. | `brut.apktool.Main` [brut.apktool/apktool-cli/src/main/java/brut/apktool/Main.java:45-48]() |

Sources: [brut.apktool/apktool-cli/src/main/java/brut/apktool/Main.java:19-28](), [brut.apktool/apktool-lib/src/main/java/brut/androlib/ApkDecoder.java:46-67](), [brut.apktool/apktool-lib/src/main/java/brut/androlib/Config.java:22-25]()

## System Architecture and Module Layout

Apktool's architecture is organized into functional layers and a multi-module repository layout (`apktool-cli`, `apktool-lib`, and the `brut.j.*` utility packages).

**Diagram: System Component to Code Entity Architecture**
```mermaid
graph TB
    subgraph "apktool-cli Module"
        CLI["brut.apktool.Main"]
    end
    
    subgraph "apktool-lib Module"
        Decoder["brut.androlib.ApkDecoder"]
        Builder["brut.androlib.ApkBuilder"]
        ConfigObj["brut.androlib.Config"]
        ResDecoder["brut.androlib.res.ResDecoder"]
    end
    
    subgraph "brut.j.* Utility Modules"
        Common["brut.common.Log"]
        Util["brut.util.SystemUtils"]
        Yaml["brut.androlib.meta.ApkInfo"]
        Zip["brut.androlib.ApkFile"]
    end
    
    CLI -->|"instantiates/configures"| Decoder
    CLI -->|"instantiates/configures"| Builder
    CLI -->|"passes options"| ConfigObj
    
    Decoder -->|"uses"| ResDecoder
    Decoder -->|"uses"| Zip
    Decoder -->|"serializes meta"| Yaml
    
    Builder -->|"uses"| Util
    Decoder -->|"throws exceptions"| Common
```
Sources: [build.gradle.kts:134-142](), [brut.apktool/apktool-cli/src/main/java/brut/apktool/Main.java:19-32](), [brut.apktool/apktool-lib/src/main/java/brut/androlib/ApkDecoder.java:46-76]()

The repository multi-module layout defined in the build configuration comprises:
- `apktool-cli`: Contains the command-line interface entry point (`brut.apktool.Main`) [brut.apktool/apktool-cli/src/main/java/brut/apktool/Main.java:45-48]().
- `apktool-lib`: Implements core logic such as `ApkDecoder` [brut.apktool/apktool-lib/src/main/java/brut/androlib/ApkDecoder.java:46-48](), `ApkBuilder` [brut.apktool/apktool-lib/src/main/java/brut/androlib/ApkBuilder.java:49-52](), and `Config` [brut.apktool/apktool-lib/src/main/java/brut/androlib/Config.java:22-25]().
- `brut.j.common`, `brut.j.util`, `brut.j.xml`, `brut.j.yaml`, `brut.j.zip`: Shared utility packages providing low-level stream handling, directory abstractions, zip operations, and custom YAML parsing.

Sources: [build.gradle.kts:134-142](), [brut.apktool/apktool-cli/src/main/java/brut/apktool/Main.java:45-48](), [brut.apktool/apktool-lib/src/main/java/brut/androlib/ApkDecoder.java:46-48]()

## Command Processing Flow

The `Main` class [brut.apktool/apktool-cli/src/main/java/brut/apktool/Main.java:45-48]() processes arguments, configures logging verbosity, and dispatches to core routines or builders.

**Diagram: CLI Routing to Core Execution Functions**
```mermaid
flowchart TD
    User["CLI Input"] --> Main["brut.apktool.Main"]
    Main --> Parse["org.apache.commons.cli.CommandLineParser"]
    Parse --> Dispatch{Command Type}
    
    Dispatch -->|"decode (d)"| Decode["brut.androlib.ApkDecoder.decode()"]
    Dispatch -->|"build (b)"| Build["brut.androlib.ApkBuilder.build()"]
    Dispatch -->|"install-framework (if)"| Framework["brut.androlib.res.Framework"]
    
    Decode --> Smali["brut.androlib.smali.SmaliDecoder"]
    Build --> Aapt["brut.androlib.res.AaptInvoker"]
```
Sources: [brut.apktool/apktool-cli/src/main/java/brut/apktool/Main.java:45-100](), [brut.apktool/apktool-lib/src/main/java/brut/androlib/ApkDecoder.java:82-120]()

## APK Decoding Process

The `ApkDecoder` class [brut.apktool/apktool-lib/src/main/java/brut/androlib/ApkDecoder.java:46-48]() orchestrates the decoding pipeline, managing multi-threaded workers via `BackgroundWorker` [brut.apktool/apktool-lib/src/main/java/brut/androlib/ApkDecoder.java:67-67]() when multiple jobs are configured.

Sources: [brut.apktool/apktool-lib/src/main/java/brut/androlib/ApkDecoder.java:46-136]()

## Decoded Output Structure

When Apktool decodes an APK, it structures the output directory with standard folders for sources (`smali/`), decoded resources (`res/`), the manifest (`AndroidManifest.xml`), configuration metadata (`apktool.yml`), and raw/original backups (`original/`).

Sources: [brut.apktool/apktool-lib/src/main/java/brut/androlib/ApkDecoder.java:82-122]()

## Child Pages

For more detailed information, please see the following child pages:
- [Installation](#1.1) — Explain how to install and set up Apktool using platform-specific wrapper scripts (`apktool.bat`, `apktool.sh`, `apktool`), including JVM flags and fast-mode detection.
- [Project Layout and Contributing](#1.2) — Describe the multi-module repository layout, roadmap, contribution guidelines, issue templates, security policy, and configuration files.

---

# Page: Installation

# Installation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [scripts/linux/apktool](scripts/linux/apktool)
- [scripts/osx/apktool](scripts/osx/apktool)
- [scripts/windows/apktool.bat](scripts/windows/apktool.bat)

</details>



This document explains how to install and set up Apktool using the platform-specific wrapper scripts (`apktool.bat`, `apktool.sh`, `apktool` for macOS/Linux). It covers downloading required files, platform-specific wrapper scripts, internal script architecture for command-line execution, JVM flags, and fast-mode detection. For information about building Apktool from source, see the Build System documentation ([8.1]()).

Sources: [scripts/windows/apktool.bat:1-85](), [scripts/linux/apktool:1-82](), [scripts/osx/apktool:1-83]()

---

## Prerequisites and Java Discovery

Apktool requires a Java Runtime Environment (JRE) to execute. The platform wrapper scripts locate the Java executable using platform-specific lookup logic before launching the `apktool.jar` archive.

| Platform | Java Discovery Mechanism | Code Reference |
|----------|-------------------------|----------------|
| Windows | Checks `JAVA_HOME` environment variable, falling back to `java.exe` in the system `PATH` | [scripts/windows/apktool.bat:6-10]() |
| Linux/macOS | Relies on the `java` binary available in the execution `PATH`, supporting custom `-J` option injection | [scripts/linux/apktool:67-71](), [scripts/linux/apktool:82]() |

Sources: [scripts/windows/apktool.bat:6-10](), [scripts/linux/apktool:67-71](), [scripts/linux/apktool:82]()

---

## Download Options

Apktool releases are distributed as standalone JAR files containing the bundled application logic and dependencies:

| Distribution Channel | Description |
|---------------------|-------------|
| Official GitHub / Release Repository | Standard distribution channel for production-ready JAR files and release wrapper scripts |
| Project Homepage | Documentation and download links at `apktool.org` |

---

## Installation by Platform

### Windows Installation

**File Required:** `apktool.bat` [scripts/windows/apktool.bat:1-85]()

The Windows installation relies on a batch script that sets up code page encoding, resolves the Java runtime, detects versioned JARs, and executes Apktool with optimized heap and compatibility flags.

```mermaid
graph TB
    User["User executes 'apktool.bat'"]
    SetJava["Set java_exe: Check %JAVA_HOME% [scripts/windows/apktool.bat:8-10]"]
    FindJar["Locate JAR file: apktool.jar or apktool_*.jar [scripts/windows/apktool.bat:15-59]"]
    Version["Version selection: Parse semantic version and select highest [scripts/windows/apktool.bat:30-58]"]
    FastCmd["Detect fastCommand: .apk -> d, directory -> b [scripts/windows/apktool.bat:68-79]"]
    Execute["Execute Java: -jar -Xmx1024M -Duser.language=en [scripts/windows/apktool.bat:82]"]
    
    User --> SetJava
    SetJava --> FindJar
    FindJar --> Version
    Version --> FastCmd
    FastCmd --> Execute
```

Sources: [scripts/windows/apktool.bat:1-85]()

**Key Features:**
- **UTF-8 Code Page**: Sets code page `65001` via `chcp 65001` for proper international character support [scripts/windows/apktool.bat:4]().
- **Semantic Version Selection**: Automatically evaluates files matching `apktool*.jar` to find the highest major, minor, and patch version [scripts/windows/apktool.bat:20-59]().
- **Fast Mode**: Automatically assigns `d` (decode) for `.apk` file arguments or `b` (build) for directory arguments if no explicit command is provided [scripts/windows/apktool.bat:68-79]().

Sources: [scripts/windows/apktool.bat:1-85]()

---

### Linux and macOS Installation

**File Required:** `apktool` (Bash shell scripts) [scripts/linux/apktool:1-82](), [scripts/osx/apktool:1-83]()

The Unix-based wrappers resolve symlinks recursively to locate their absolute installation directory, discover versioned JARs, augment the `PATH` variable for `aapt2` binary resolution, and execute the JVM.

```mermaid
graph TB
    User["User executes 'apktool'"]
    Symlink["Resolve symlinks: Follow chain to actual script location [scripts/linux/apktool:24-34]"]
    FindJar["Locate jarfile: apktool.jar or highest apktool_*.jar [scripts/linux/apktool:42-53]"]
    JOpts["Parse -J parameters: Extract javaOpts from command line [scripts/linux/apktool:67-71]"]
    SetPath["Add current dir to $PATH for aapt2 [scripts/linux/apktool:79-81]"]
    Execute["Execute java $javaOpts: -Xmx1024M -Dfile.encoding=utf-8 [scripts/linux/apktool:82]"]
    
    User --> Symlink
    Symlink --> FindJar
    FindJar --> JOpts
    JOpts --> SetPath
    SetPath --> Execute
```

Sources: [scripts/linux/apktool:1-82](), [scripts/osx/apktool:1-83]()

**Platform Differences:**
| Feature | Linux Wrapper (`scripts/linux/apktool`) | macOS Wrapper (`scripts/osx/apktool`) |
|---------|----------------------------------------|--------------------------------------|
| Headless Mode | Not explicitly forced | Sets `-Djava.awt.headless=true` [scripts/osx/apktool:83]() |
| Version Sorting | Uses `sort -V` [scripts/linux/apktool:46]() | Uses `sort -V` [scripts/osx/apktool:47]() |

**Advanced Usage:**
Custom JVM parameters can be injected via the `-J` command-line prefix (e.g., `apktool -JXmx2048M d app.apk`), which extracts the option and passes it directly to the Java runtime [scripts/linux/apktool:67-71]().

Sources: [scripts/linux/apktool:1-82](), [scripts/osx/apktool:1-83]()

---

## Wrapper Script Architecture

### JAR Discovery Mechanism

The wrapper scripts use a tiered resolution mechanism to locate either a generic `apktool.jar` or the highest versioned `apktool_*.jar` file in the installation directory.

```mermaid
graph TD
    Start["Script directory: %~dp0 or $progdir [scripts/windows/apktool.bat:14, scripts/linux/apktool:36]"]
    CheckSimple["Check for 'apktool.jar' [scripts/windows/apktool.bat:15, scripts/linux/apktool:42]"]
    UseSimple["Use 'apktool.jar' [scripts/windows/apktool.bat:16, scripts/linux/apktool:42]"]
    ScanVersioned["Scan for 'apktool_*.jar' [scripts/windows/apktool.bat:26, scripts/linux/apktool:46]"]
    ParseVersion["Parse versions: Extract major.minor.patch [scripts/windows/apktool.bat:30-34]"]
    SelectMax["Select highest: Semantic version comparison [scripts/windows/apktool.bat:41-58]"]
    UseVersioned["Use selected versioned JAR [scripts/windows/apktool.bat:62]"]
    Error["Exit with error: can't find jar [scripts/linux/apktool:50-51]"]
    
    Start --> CheckSimple
    CheckSimple -->|Exists| UseSimple
    CheckSimple -->|Not found| ScanVersioned
    ScanVersioned -->|Files found| ParseVersion
    ScanVersioned -->|No files| Error
    ParseVersion --> SelectMax
    SelectMax --> UseVersioned
```

Sources: [scripts/windows/apktool.bat:12-66](), [scripts/linux/apktool:42-53](), [scripts/osx/apktool:42-54]()

**Version Parsing Details:**
- **Windows**: Uses delayed expansion loops to tokenize filenames separated by `_` and `-`, parsing numeric components into `major`, `minor`, and `patch` variables for comparative logic [scripts/windows/apktool.bat:13-59]().
- **Linux/macOS**: Executes core utilities (`ls "$libdir"/apktool_*.jar 2>/dev/null | sort -V | tail -n 1`) to determine the latest semantic version [scripts/linux/apktool:46](), [scripts/osx/apktool:47]().

Sources: [scripts/windows/apktool.bat:12-66](), [scripts/linux/apktool:42-53](), [scripts/osx/apktool:42-54]()

---

### Java Execution Parameters & Fast-Mode Detection

To accommodate large resource tables and non-standard APK packaging structures, the wrapper scripts enforce specific JVM flags:

| Parameter | Value | Purpose | Reference |
|-----------|-------|---------|-----------|
| `-Xmx1024M` | 1024 MB | Sets the maximum memory pool size for resource-heavy operations | [scripts/linux/apktool:61]() |
| `-Dfile.encoding=utf-8` | `utf-8` / `UTF8` | Enforces uniform character encoding across diverse OS environments | [scripts/windows/apktool.bat:82](), [scripts/linux/apktool:61]() |
| `-Djdk.util.zip.disableZip64ExtraFieldValidation=true` | `true` | Bypasses strict ZIP64 extra field validation for malformed APKs | [scripts/windows/apktool.bat:82](), [scripts/linux/apktool:61]() |
| `-Djava.awt.headless=true` | `true` | Prevents graphical environment bindings on macOS | [scripts/osx/apktool:83]() |

**Fast-Mode Detection:**
On Windows, `apktool.bat` inspects the first argument's file attributes (`%~a1`). If it is a directory, `fastCommand` is assigned `b`; if it is an `.apk` file, `fastCommand` is assigned `d` [scripts/windows/apktool.bat:68-79]().

Sources: [scripts/windows/apktool.bat:68-82](), [scripts/linux/apktool:61](), [scripts/osx/apktool:62,83]()

---

## Verification and Initialization Flow

Running the wrapper script without arguments verifies that the installation environment and JAR path are correctly configured. If the JAR is missing, the script terminates with an error message [scripts/linux/apktool:50-51](); on Windows, non-interactive shell executions pause to display error output [scripts/windows/apktool.bat:85]().

```mermaid
graph TD
    Main["Main (apktool-cli entry point)"]
    Config["Config (apktool-lib configuration container)"]
    ApkDecoder["ApkDecoder (apktool-lib decoding engine)"]
    ApkBuilder["ApkBuilder (apktool-lib building engine)"]
    
    Main -->|Parses CLI Args| Config
    Main -->|Initializes Engine| ApkDecoder
    Main -->|Initializes Engine| ApkBuilder
    ApkDecoder -->|Reads Options| Config
    ApkBuilder -->|Reads Options| Config
```

Sources: [scripts/windows/apktool.bat:82](), [scripts/linux/apktool:50-52](), [scripts/osx/apktool:83]()

---

# Page: Project Layout and Contributing

# Project Layout and Contributing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.editorconfig](.editorconfig)
- [.github/CONTRIBUTING.md](.github/CONTRIBUTING.md)
- [CONTRIBUTORS.md](CONTRIBUTORS.md)
- [ROADMAP.md](ROADMAP.md)
- [SECURITY.md](SECURITY.md)
- [brut.j.util/build.gradle.kts](brut.j.util/build.gradle.kts)
- [settings.gradle.kts](settings.gradle.kts)

</details>



## Purpose and Scope

This document details the multi-module project structure of the Apktool repository, its future development roadmap, contribution workflows, coding styles, workspace configurations, and security policies. It serves as an architectural onboarding reference for engineers navigating the repository layout and contributing code.

Sources: `settings.gradle.kts:1-17`, `.github/CONTRIBUTING.md:1-21`, `ROADMAP.md:1-62`, `.editorconfig:1-15`, `SECURITY.md:1-6`

---

## Multi-Module Repository Layout

Apktool is organized as a multi-module Gradle project rooted in `settings.gradle.kts:6-10`. The repository separates low-level utility libraries (`brut.j.*`) from domain-specific APK processing (`apktool-lib`) and command-line execution (`apktool-cli`).

The dependency hierarchy flows from foundational utility modules up to the CLI application layer:

```mermaid
graph TD
    subgraph "UtilitySubsystems"
        A["brut.j.common"]
        B["brut.j.util"] --> A
        C["brut.j.zip"] --> A
        C --> B
        D["brut.j.xml"] --> A
        E["brut.j.yaml"] --> A
    end
    subgraph "CoreAndCLIModules"
        F["brut.apktool:apktool-lib"] --> A
        F --> B
        F --> C
        F --> D
        F --> E
        G["brut.apktool:apktool-cli"] --> F
        G --> A
    end
```
*Figure 1: Module dependency relationships across the multi-project Gradle build (`settings.gradle.kts`).*

Sources: `settings.gradle.kts:1-17`, `brut.j.util/build.gradle.kts:1-5`

### Module Breakdown and Code Mapping
To bridge system responsibilities to code entities, the repository components map to the following gradle projects and functional scopes:

| Module Name (`settings.gradle.kts`) | Primary Responsibility / Classes |
| :--- | :--- |
| `brut.j.common` | Base exception definitions and common utility primitives `settings.gradle.kts:8`. |
| `brut.j.util` | File system helpers, stream wrappers, and Guava integrations `brut.j.util/build.gradle.kts:1-5`. |
| `brut.j.zip` | Archive handling (`ZipArchive`, `ZipFileEntry`) for uniform APK/directory access `settings.gradle.kts:8`. |
| `brut.j.xml` | Custom XML pull parsing, DOM utilities, and stream encoders `settings.gradle.kts:8`. |
| `brut.j.yaml` | Hand-rolled lightweight YAML parser and serializer (`YamlPullParser`, `YamlSerializer`) `settings.gradle.kts:8`. |
| `brut.apktool:apktool-lib` | Core APK analysis, decoding, building, resource parsing, and Smali integration routines `settings.gradle.kts:9`. |
| `brut.apktool:apktool-cli` | Command-line interface entry point, argument parsing, and command routing `settings.gradle.kts:9`. |

```mermaid
graph LR
    subgraph "CodeEntitySpace"
        CLI["brut.apktool:apktool-cli"] --> LIB["brut.apktool:apktool-lib"]
        LIB --> YAML["brut.j.yaml:YamlPullParser"]
        LIB --> ZIP["brut.j.zip:ZipArchive"]
        LIB --> XML["brut.j.xml"]
        LIB --> UTIL["brut.j.util"]
        UTIL --> COMMON["brut.j.common"]
    end
```
*Figure 2: Component-to-code mapping connecting Gradle modules to parsing and utility systems.*

Sources: `settings.gradle.kts:6-10`, `brut.j.util/build.gradle.kts:1-5`

---

## Project Roadmap

The future development and architectural evolution of Apktool are tracked across several key initiatives defined in `ROADMAP.md`:

```mermaid
graph LR
    subgraph "RoadmapInitiatives"
        RM1["AutomaticRemappingOfResourceId"]
        RM2["ImplicitQualifiersCleanup"]
        RM3["QualifierPluginSystem"]
        RM4["NonReferenceResources"]
        RM5["SplitAndAndroidSupport"]
        RM6["VersionRelevantFrameworks"]
    end
```
*Figure 3: Core architectural roadmap items for upcoming Apktool releases (`ROADMAP.md`).*

### Key Roadmap Items
1. **Automatic Remapping of Resource IDs**: Moving away from static `public.xml` pinning by utilizing `dexlib2` to dynamically rewrite resource IDs after `resources.arsc` compilation `ROADMAP.md:1-10`.
2. **Implicit Qualifiers Cleanup**: Resolving mismatches between folder directory names and resource qualifier parsing (addressing historical regression issues) `ROADMAP.md:12-22`.
3. **Qualifier Plugin System**: Introducing an extension or override mechanism to support non-standard OEM qualifier variations without violating AOSP standards `ROADMAP.md:23-32`.
4. **Non-reference Resources**: Addressing abandoned resources inside the `/res` directory that lack entries in the resource table (`resources.arsc`) `ROADMAP.md:33-40`.
5. **Android & Split APK Support**: Exploring native on-device execution constraints and full architectural support for multi-APK splits (`--split`) `ROADMAP.md:42-51`.
6. **Version-Relevant Framework Files**: Transitioning from a single bundled framework file to an on-demand, version-matched framework repository download system `ROADMAP.md:53-61`.

Sources: `ROADMAP.md:1-62`

---

## Contribution Guidelines and Code Styles

Contributions to Apktool are managed via GitHub/Bitbucket pull requests referencing active issue tickets `.github/CONTRIBUTING.md:5-7`. 

### Development Expectations
* **Unit Tests**: Contributors must include unit tests for bug fixes and new features `.github/CONTRIBUTING.md:9`.
* **Build Verification**: Executing Gradle builds will automatically execute the entire test suite; any failure aborts the build process `.github/CONTRIBUTING.md:11`.
* **IDE Setup**: IntelliJ IDEA is the primary development environment with native Gradle support and debugger integration `.github/CONTRIBUTING.md:13`.

### Code Style Standards
Apktool adheres to a coding standard derived from the Android Open Source Project (AOSP) guidelines `.github/CONTRIBUTING.md:18-19`:
* **Indentation**: Exactly 4 spaces per indentation level (no hard tabs) `.github/CONTRIBUTING.md:20`, `.editorconfig:5-6`.
* **Line Length**: Right margin restricted to a maximum of 120 characters `.github/CONTRIBUTING.md:21`.
* **Imports**: Java files must use single-class imports (`ij_java_use_single_class_imports = true`) `.editorconfig:10-11`.
* **YAML Files**: Yaml configuration files (`.yml`) use a 2-space indentation rule `.editorconfig:13-14`.
* **Character Set & Endings**: UTF-8 encoding with forced trailing newlines across all files `.editorconfig:3-8`.

Sources: `.github/CONTRIBUTING.md:1-21`, `.editorconfig:1-15`

---

## Security Policy

Security vulnerabilities within Apktool are handled privately prior to public disclosure.

* **Vulnerability Reporting**: Discovered vulnerabilities should be reported directly to Connor Tumbleson via electronic mail (`connor.tumbleson@gmail.com`) `SECURITY.md:1-5`.
* **Response Commitment**: All reported security vulnerabilities are acknowledged and addressed promptly `SECURITY.md:6`.

Sources: `SECURITY.md:1-6`

---

# Page: Command Line Interface

# Command Line Interface

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [brut.apktool/apktool-cli/src/main/java/brut/apktool/Main.java](brut.apktool/apktool-cli/src/main/java/brut/apktool/Main.java)
- [brut.apktool/apktool-lib/src/main/java/brut/androlib/ApkBuilder.java](brut.apktool/apktool-lib/src/main/java/brut/androlib/ApkBuilder.java)
- [brut.apktool/apktool-lib/src/main/java/brut/androlib/ApkDecoder.java](brut.apktool/apktool-lib/src/main/java/brut/androlib/ApkDecoder.java)
- [brut.apktool/apktool-lib/src/main/java/brut/androlib/Config.java](brut.apktool/apktool-lib/src/main/java/brut/androlib/Config.java)

</details>



This document provides a high-level overview of the Apktool Command Line Interface (CLI), centered around the `brut.apktool.Main` entry point [brut.apktool/apktool-cli/src/main/java/brut/apktool/Main.java:45-48](). The CLI parses shell arguments, configures execution parameters via the `Config` object [brut.androlib/Config.java:22-84](), and routes requests to core library components such as `ApkDecoder` [brut.androlib/apktool-lib/src/main/java/brut/androlib/ApkDecoder.java:46-60]() and `ApkBuilder` [brut.androlib/apktool-lib/src/main/java/brut/androlib/ApkBuilder.java:49-60]().

---

## Purpose and Scope

This page serves as the parent overview for Apktool's command-line processing. It outlines command routing, execution flow, and how commands interface with the underlying library. 

For detailed technical implementations of option parsing, argument validation, and flag mappings, see [Command Options and Argument Parsing](#2.1). For details on framework installation, storage directories, and tag management, see [Framework Management Commands](#2.2).

Sources:
- [brut.apktool/apktool-cli/src/main/java/brut/apktool/Main.java:45-48]()
- [brut.androlib/Config.java:22-84]()
- [brut.androlib/apktool-lib/src/main/java/brut/androlib/ApkDecoder.java:46-60]()
- [brut.androlib/apktool-lib/src/main/java/brut/androlib/ApkBuilder.java:49-60]()

---

## System Overview and Entry Point

The CLI execution begins in `brut.apktool.Main.main(String[] args)`. The main method inspects the command-line arguments, sets up logging levels, and dispatches execution to specific command handlers. Parameters are encapsulated within a `Config` instance that governs options across decoding, building, and framework operations.

### Diagram: CLI System Context

```mermaid
flowchart TB
    subgraph "CLI Layer"
        User["User"]
        apktool_script["apktool shell/bat script"]
        Main_java["brut.apktool.Main"]
    end

    subgraph "Core Library"
        ApkDecoder["brut.androlib.ApkDecoder"]
        ApkBuilder["brut.androlib.ApkBuilder"]
        Framework["brut.androlib.res.Framework"]
        Config["brut.androlib.Config"]
    end

    User --> apktool_script
    apktool_script --> Main_java
    Main_java -->|"cmdDecode"| ApkDecoder
    Main_java -->|"cmdBuild"| ApkBuilder
    Main_java -->|"cmdInstallFramework"| Framework
    Main_java --> Config
    Config -.-> ApkDecoder
    Config -.-> ApkBuilder
    Config -.-> Framework
```

Sources:
- [brut.apktool/apktool-cli/src/main/java/brut/apktool/Main.java:312-354]()
- [brut.androlib/Config.java:22-84]()

---

## Command Routing and Available Commands

`Main.java` routes subcommands (such as `decode`, `build`, or `install-framework`) to their respective handler methods using Apache Commons CLI.

### Diagram: Command Routing in Main.java

```mermaid
flowchart TD
    Main_main["Main.main(String[] args)"]
    cmdDecode["cmdDecode(String[] args)"]
    cmdBuild["cmdBuild(String[] args)"]
    cmdInstallFramework["cmdInstallFramework(String[] args)"]
    cmdCleanFrameworks["cmdCleanFrameworks(String[] args)"]
    cmdListFrameworks["cmdListFrameworks(String[] args)"]
    cmdPublicizeResources["cmdPublicizeResources(String[] args)"]

    Main_main -->|"decode / d"| cmdDecode
    Main_main -->|"build / b"| cmdBuild
    Main_main -->|"if / install-framework"| cmdInstallFramework
    Main_main -->|"cf / clean-frameworks"| cmdCleanFrameworks
    Main_main -->|"lf / list-frameworks"| cmdListFrameworks
    Main_main -->|"pr / publicize-resources"| cmdPublicizeResources
```

### Supported Commands Overview

| Command | Aliases | Description | Handler Method |
| :--- | :--- | :--- | :--- |
| `decode` | `d` | Disassemble an APK into sources, resources, and metadata | `cmdDecode` [brut.apktool/apktool-cli/src/main/java/brut/apktool/Main.java:391-450]() |
| `build` | `b` | Reassemble a decoded project directory back into an APK | `cmdBuild` [brut.apktool/apktool-cli/src/main/java/brut/apktool/Main.java:451-500]() |
| `install-framework` | `if` | Install framework resources for reference resolution | `cmdInstallFramework` [brut.apktool/apktool-cli/src/main/java/brut/apktool/Main.java:558-588]() |
| `clean-frameworks` | `cf` | Clear cached framework files | `cmdCleanFrameworks` [brut.apktool/apktool-cli/src/main/java/brut/apktool/Main.java:589-610]() |
| `list-frameworks` | `lf` | List installed framework files | `cmdListFrameworks` [brut.apktool/apktool-cli/src/main/java/brut/apktool/Main.java:611-630]() |
| `publicize-resources` | `pr` | Make all resources inside an APK public | `cmdPublicizeResources` [brut.apktool/apktool-cli/src/main/java/brut/apktool/Main.java:631-655]() |

Sources:
- [brut.apktool/apktool-cli/src/main/java/brut/apktool/Main.java:312-354]()
- [brut.apktool/apktool-cli/src/main/java/brut/apktool/Main.java:391-450]()
- [brut.apktool/apktool-cli/src/main/java/brut/apktool/Main.java:451-500]()
- [brut.apktool/apktool-cli/src/main/java/brut/apktool/Main.java:558-655]()

---

## Command Options and Argument Parsing (Child Page Link)

Command option definitions use Apache Commons CLI `Option` builders [brut.apktool/apktool-cli/src/main/java/brut/apktool/Main.java:48-213](). Flags specify operational controls such as output paths (`-o`), forcing directory deletion (`-f`), job concurrency (`-j`), and raw attribute handling. 

For full details on option definitions, validation conflicts, error handling, and how CLI flags map directly onto fields inside the `Config` object, see [Command Options and Argument Parsing](#2.1).

Sources:
- [brut.apktool/apktool-cli/src/main/java/brut/apktool/Main.java:48-213]()
- [brut.androlib/Config.java:22-84]()

---

## Framework Management Commands (Child Page Link)

Framework management commands (`install-framework`, `list-frameworks`, `clean-frameworks`, and `publicize-resources`) interact directly with the `Framework` class to manage resources necessary for compiling and decoding vendor-specific APKs (such as `framework-res.apk`).

For details on directory storage, framework tags, bundled `android-framework.jar` resources, and invocation flows, see [Framework Management Commands](#2.2).

Sources:
- [brut.apktool/apktool-cli/src/main/java/brut/apktool/Main.java:558-655]()
- [brut.androlib/res/Framework.java:27-50]()

---

# Page: Command Options and Argument Parsing

# Command Options and Argument Parsing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [brut.apktool/apktool-cli/build.gradle.kts](brut.apktool/apktool-cli/build.gradle.kts)
- [brut.apktool/apktool-cli/src/main/java/brut/apktool/Main.java](brut.apktool/apktool-cli/src/main/java/brut/apktool/Main.java)
- [brut.apktool/apktool-lib/src/main/java/brut/androlib/ApkBuilder.java](brut.apktool/apktool-lib/src/main/java/brut/androlib/ApkBuilder.java)
- [brut.apktool/apktool-lib/src/main/java/brut/androlib/ApkDecoder.java](brut.apktool/apktool-lib/src/main/java/brut/androlib/ApkDecoder.java)
- [brut.apktool/apktool-lib/src/main/java/brut/androlib/Config.java](brut.apktool/apktool-lib/src/main/java/brut/androlib/Config.java)

</details>



This page documents how Apktool parses command-line arguments using Apache Commons CLI, sets up logging and verbosity levels, enforces option validation and conflict resolution, and maps CLI flags onto the `brut.androlib.Config` object for decode and build pipelines.

---

## Apache Commons CLI Option Definitions

The command-line interface entry point is defined in `brut.apktool.Main` [brut.apktool/apktool-cli/src/main/java/brut/apktool/Main.java:45-185](). Apktool uses Apache Commons CLI (`org.apache.commons.cli.*`) to define, parse, and validate command-line flags. 

Options are categorized into three main groups:
1. **Common / Global Options**: Applicable across multiple commands (e.g., `-v`/`--verbose`, `-q`/`--quiet`, `-j`/`--jobs`, `-p`/`--frame-path`, `-t`/`--frame-tag`, `-f`/`--force`).
2. **Decode Options**: Specific to the `decode` action (e.g., `-a`/`--all-src`, `-s`/`--no-src`, `--no-debug-info`, `-r`/`--no-res`, `--only-manifest`, `--res-resolve-mode`, `--keep-broken-res`, `--ignore-raw-values`, `--match-original`, `--no-assets`, `-o`/`--output`).
3. **Build Options**: Specific to the `build` action (e.g., `-f`/`--force`, `--no-apk`, `--no-crunch`, `--copy-original`, `--debuggable`, `--net-sec-conf`).

```mermaid
title "CLI Option Definition and Parsing Architecture"
graph TD
    UserCmd["CommandLineInput"] --> MainParser["brut.apktool.Main"]
    MainParser --> CommonsCLI["org.apache.commons.cli.CommandLineParser"]
    CommonsCLI --> OptionsDef["org.apache.commons.cli.Options"]
    
    OptionsDef --> CommonOpts["CommonOptions"]
    OptionsDef --> DecodeOpts["DecodeOptions"]
    OptionsDef --> BuildOpts["BuildOptions"]
    
    MainParser --> ConfigPopulate["brut.androlib.Config"]
    ConfigPopulate --> ApkDecoder["brut.androlib.ApkDecoder"]
    ConfigPopulate --> ApkBuilder["brut.androlib.ApkBuilder"]
```
Sources: `brut.apktool/apktool-cli/src/main/java/brut/apktool/Main.java:45-185`, `brut.apktool/apktool-lib/src/main/java/brut/androlib/Config.java:22-84`

---

## Verbosity and Logging Setup

Apktool configures its logging infrastructure through Java's standard `java.util.logging` framework combined with `brut.common.Log`. The verbosity level is determined by checking global flags such as `-v` (`--verbose`) and `-q` (`--quiet`).

The `Main` class defines a private `Verbosity` enum:
```java
private enum Verbosity { NORMAL, VERBOSE, QUIET }
```
[brut.apktool/apktool-cli/src/main/java/brut/apktool/Main.java:46-46]()

Depending on the chosen verbosity flag, the root logger's level and console handlers are adjusted:
- **QUIET (`-q`)**: Suppresses all normal output by raising log levels or silencing handlers.
- **NORMAL**: Standard log output (`INFO` level for normal progress indicators).
- **VERBOSE (`-v`)**: Sets underlying loggers to `FINE` or `FINEST`, dumping detailed debugging info during resource decoding and baksmaling.

```mermaid
title "Verbosity Logging Flow"
graph TD
    CLI_Args["CLIArguments"] --> ParseMain["brut.apktool.Main.main"]
    ParseMain --> CheckVerbosity["CheckVerbosityFlag"]
    
    CheckVerbosity -->|"-q / --quiet"| SetQuiet["Verbosity.QUIET"]
    CheckVerbosity -->|"-v / --verbose"| SetVerbose["Verbosity.VERBOSE"]
    CheckVerbosity -->|"Default"| SetNormal["Verbosity.NORMAL"]
    
    SetQuiet --> ApplyJulQuiet["ConfigureJULWarning"]
    SetVerbose --> ApplyJulVerbose["ConfigureJULFine"]
    SetNormal --> ApplyJulNormal["ConfigureJULInfo"]
```
Sources: `brut.apktool/apktool-cli/src/main/java/brut/apktool/Main.java:45-57`

---

## Option Validation and Conflicts

During argument parsing, `Main` verifies that mutually exclusive options are not selected simultaneously, and that required arguments (such as input files or output directories) are provided.

Key validation checks include:
- Ensuring source decoding options (`--all-src` vs `--no-src`) do not conflict [brut.apktool/apktool-cli/src/main/java/brut/apktool/Main.java:96-104]().
- Verifying that output paths and framework directories exist or can be created [brut.apktool/apktool-lib/src/main/java/brut/androlib/ApkDecoder.java:89-102]().
- Validating integer arguments for `--jobs` (`-j`), ensuring positive thread counts [brut.apktool/apktool-cli/src/main/java/brut/apktool/Main.java:61-67]().

Sources: `brut.apktool/apktool-cli/src/main/java/brut/apktool/Main.java:58-65`, `brut.apktool/apktool-lib/src/main/java/brut/androlib/Config.java:56-84`

---

## CLI Flag Mapping to the Config Object

Once Apache Commons CLI successfully parses the tokenized command line into a `CommandLine` object, Apktool translates these flags into fields on the `brut.androlib.Config` instance. This `Config` object is subsequently passed into `ApkDecoder` or `ApkBuilder`.

The following table summarizes how CLI options map to `Config` methods:

| CLI Option | Long Option | Config Field / Setter | Description |
| :--- | :--- | :--- | :--- |
| `-j <num>` | `--jobs` | `Config.setJobs(int)` | Number of parallel worker threads |
| `-p <dir>` | `--frame-path` | `Config.setFrameworkDirectory(String)` | Custom framework directory path |
| `-t <tag>` | `--frame-tag` | `Config.setFrameworkTag(String)` | Framework tag identifier |
| `-f` | `--force` | `Config.setForced(boolean)` | Force overwrite / delete output directory |
| `-v` | `--verbose` | `Config.setVerbose(boolean)` | Enable verbose logging mode |
| `-a` | `--all-src` | `Config.setDecodeSources(DecodeSources.FULL)` | Decode all source files (.dex) |
| `-s` | `--no-src` | `Config.setDecodeSources(DecodeSources.NONE)` | Skip decoding source files |
| — | `--no-debug-info` | `Config.setBaksmaliDebugMode(boolean)` | Omit local/param/line debug info in smali |
| `-r` | `--no-res` | `Config.setDecodeResources(DecodeResources.NONE)` | Skip resource decoding |
| — | `--only-manifest` | `Config.setDecodeResources(DecodeResources.ONLY_MANIFEST)` | Decode only `AndroidManifest.xml` |
| — | `--keep-broken-res` | `Config.setKeepBrokenResources(boolean)` | Continue decoding despite resource errors |
| — | `--ignore-raw-values` | `Config.setIgnoreRawValues(boolean)` | Ignore raw attribute values in XML |
| — | `--no-apk` | `Config.setNoApk(boolean)` | Skip repacking built files into APK |
| — | `--no-crunch` | `Config.setNoCrunch(boolean)` | Skip resource crunching during build |
| — | `--debuggable` | `Config.setDebuggable(boolean)` | Set `android:debuggable="true"` in manifest |
| — | `--net-sec-conf` | `Config.setNetSecConf(boolean)` | Inject network security configuration |

Sources: `brut.apktool/apktool-cli/src/main/java/brut/apktool/Main.java:48-185`, `brut.apktool/apktool-lib/src/main/java/brut/androlib/Config.java:22-272`

---

# Page: Framework Management Commands

# Framework Management Commands

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [brut.apktool/apktool-lib/src/main/java/brut/androlib/meta/ApkInfo.java](brut.apktool/apktool-lib/src/main/java/brut/androlib/meta/ApkInfo.java)
- [brut.apktool/apktool-lib/src/main/java/brut/androlib/meta/SdkInfo.java](brut.apktool/apktool-lib/src/main/java/brut/androlib/meta/SdkInfo.java)
- [brut.apktool/apktool-lib/src/main/java/brut/androlib/res/Framework.java](brut.apktool/apktool-lib/src/main/java/brut/androlib/res/Framework.java)
- [brut.apktool/apktool-lib/src/main/java/brut/androlib/res/table/ResConfig.java](brut.apktool/apktool-lib/src/main/java/brut/androlib/res/table/ResConfig.java)
- [brut.apktool/apktool-lib/src/main/java/brut/androlib/res/table/value/ResCustom.java](brut.apktool/apktool-lib/src/main/java/brut/androlib/res/table/value/ResCustom.java)
- [brut.apktool/apktool-lib/src/main/resources/prebuilt/android-framework.jar](brut.apktool/apktool-lib/src/main/resources/prebuilt/android-framework.jar)

</details>



## Purpose and Scope

This page documents the framework management subsystem in Apktool, centered around the `brut.androlib.res.Framework` class `[brut.apktool/apktool-lib/src/main/java/brut/androlib/res/Framework.java:48-77]()`. Apktool requires access to Android framework resources (such as platform definitions in `resources.arsc`) to correctly decode and recompile applications that depend on stock or vendor-specific framework APIs. This document details framework storage directory resolution across operating systems, the implementation of core framework commands (`install-framework`, `list-frameworks`, `clean-frameworks`, and resource publicization), framework tagging (`--tag`), and the fallback mechanism using the bundled `android-framework.jar`.

Sources: `[brut.apktool/apktool-lib/src/main/java/brut/androlib/res/Framework.java:48-77]()`

---

## The `Framework` Class and Storage Architecture

The `brut.androlib.res.Framework` class `[brut.apktool/apktool-lib/src/main/java/brut/androlib/res/Framework.java:48-77]()` manages the lifecycle and storage of framework files. Framework files are lightweight ZIP containers holding a modified `resources.arsc` and an optional `AndroidManifest.xml`. 

Storage locations are determined dynamically in `Framework.getDirectory()` based on the host operating system and configuration parameters via `Config` `[brut.apktool/apktool-lib/src/main/java/brut/androlib/res/Framework.java:51-70]`, `[brut.apktool/apktool-lib/src/main/java/brut/androlib/res/Framework.java:149-162]()`:
* **macOS**: `~/Library/apktool/framework`
* **Windows**: `%LOCALAPPDATA%\apktool\framework`
* **Linux / Unix**: `$XDG_DATA_HOME/apktool/framework` (falling back to `~/.local/share/apktool/framework` if `XDG_DATA_HOME` is unset).

Users can also override the default storage directory by specifying a custom path via `Config.getFrameworkDirectory()` `[brut.apktool/apktool-lib/src/main/java/brut/androlib/res/Framework.java:151-152]()`.

```mermaid
graph TD
    ConfigGetFrameworkDirectory["Config.getFrameworkDirectory()"] -->|Path Specified| UseCustomFileDir["Path.get(path)"]
    ConfigGetFrameworkDirectory -->|Path Null/Empty| SystemUtilsIS_OS_MAC_OSX["SystemUtils.IS_OS_MAC_OSX"]
    SystemUtilsIS_OS_MAC_OSX -->|True| MacPath["Paths.get(home, 'Library')"]
    SystemUtilsIS_OS_MAC_OSX -->|False| SystemUtilsIS_OS_WINDOWS["SystemUtils.IS_OS_WINDOWS"]
    SystemUtilsIS_OS_WINDOWS -->|True| WinPath["Paths.get(home, 'AppData', 'Local')"]
    SystemUtilsIS_OS_WINDOWS -->|False| XdgEnv["System.getenv('XDG_DATA_HOME')"]
    XdgEnv -->|Set & Absolute| XdgPath["Paths.get(xdgDataHome)"]
    XdgEnv -->|Unset/Invalid| LocalSharePath["Paths.get(home, '.local', 'share')"]
    MacPath --> FrameworkGetDirectory["Framework.getDirectory()"]
    WinPath --> FrameworkGetDirectory
    XdgPath --> FrameworkGetDirectory
    LocalSharePath --> FrameworkGetDirectory
    UseCustomFileDir --> FrameworkGetDirectory
```
Sources: `[brut.apktool/apktool-lib/src/main/java/brut/androlib/res/Framework.java:51-70]`, `[brut.apktool/apktool-lib/src/main/java/brut/androlib/res/Framework.java:149-162]()`

---

## Framework Management Operations

Apktool exposes four primary operations related to framework management through the CLI and `Framework` class:

| Command | Description | Code Reference |
| :--- | :--- | :--- |
| `install-framework` | Parses an input framework APK, publicizes its resources, and stores it in the framework directory. | `[brut.apktool/apktool-lib/src/main/java/brut/androlib/res/Framework.java:79-123]()` |
| `list-frameworks` | Lists installed framework files from the framework storage directory. | `[brut.apktool/apktool-lib/src/main/java/brut/androlib/res/Framework.java:149-162]()` |
| `clean-frameworks` | Deletes stored framework files from the framework directory. | `[brut.apktool/apktool-lib/src/main/java/brut/androlib/res/Framework.java:149-162]()` |
| `publicize-resources` | Forces all resource entry specs in `resources.arsc` to be public (`SPEC_PUBLIC`). | `[brut.apktool/apktool-lib/src/main/java/brut/androlib/res/Framework.java:125-147]()` |

### Installation Flow (`install-framework`)

When `Framework.install(Path)` is invoked `[brut.apktool/apktool-lib/src/main/java/brut/androlib/res/Framework.java:79-123]()`, Apktool performs the following steps:
1. Opens the target APK file as a `ZipArchive` and extracts `resources.arsc` `[brut.apktool/apktool-lib/src/main/java/brut/androlib/res/Framework.java:83-84]()`.
2. Parses the resource table via `BinaryResourceParser` with flag collection enabled `[brut.apktool/apktool-lib/src/main/java/brut/androlib/res/Framework.java:125-129]()`.
3. Applies publicization bitmasks to all resource entry specifications (`SPEC_PUBLIC`) `[brut.apktool/apktool-lib/src/main/java/brut/androlib/res/Framework.java:136-144]()`.
4. Writes a lightweight framework APK containing `resources.arsc` (stored uncompressed with valid CRC32) and `AndroidManifest.xml` to the framework directory using the package ID as the filename (e.g., `1.apk`) `[brut.apktool/apktool-lib/src/main/java/brut/androlib/res/Framework.java:86-109]()`.

```mermaid
sequenceDiagram
    participant CLI as "ApktoolCLI"
    participant FW as "Framework"
    participant PARSER as "BinaryResourceParser"
    participant ZIP as "ZipOutputStream"

    CLI->>FW: "install(Path apkFile)"
    FW->>FW: "ZipArchive(apkFile) -> extract resources.arsc"
    FW->>PARSER: "parseAndPublicizeResources(byte[] data)"
    PARSER-->>FW: "ResTable table & getEntrySpecFlagsOffsets()"
    FW->>FW: "ByteBuffer.wrap(data).putInt(position, flags | 0x40000000)"
    FW->>ZIP: "Files.newOutputStream(outFile) [pkgId.apk]"
    FW->>ZIP: "out.putNextEntry(resources.arsc & AndroidManifest.xml)"
    FW-->>CLI: "Log.i(TAG, Framework installed to: outFile)"
```
Sources: `[brut.apktool/apktool-lib/src/main/java/brut/androlib/res/Framework.java:79-147]()`

---

## Bundled Android Framework and Resolution

If a required framework file (such as package `1.apk` for standard Android resources) is missing from the framework storage directory, Apktool falls back to the prebuilt resource bundled inside `apktool-lib`.

* **Resource Location**: `brut/androlib/res/prebuilt/android-framework.jar` `[brut.apktool/apktool-lib/src/main/resources/prebuilt/android-framework.jar:1-44]()`
* **Mechanism**: During resource table loading, if `Framework.getFile(int, String)` cannot locate the requested package ID in the framework directory, it falls back to utilizing or extracting the bundled framework assets `[brut.apktool/apktool-lib/src/main/java/brut/androlib/res/Framework.java:164-176]()`.

Sources: `[brut.apktool/apktool-lib/src/main/resources/prebuilt/android-framework.jar:1-44]`, `[brut.apktool/apktool-lib/src/main/java/brut/androlib/res/Framework.java:164-176]()`

---

## Resource Publicization Mechanism

To allow third-party applications to reference internal or restricted framework attributes and styles without compilation errors, Apktool publicizes framework resources during installation.

In `Framework.parseAndPublicizeResources(byte[])` `[brut.apktool/apktool-lib/src/main/java/brut/androlib/res/Framework.java:125-147]()`:
1. `BinaryResourceParser` parses the resource table with `enableCollectFlagsOffsets()` `[brut.apktool/apktool-lib/src/main/java/brut/androlib/res/Framework.java:127-128]()`.
2. The method iterates over collected flag offsets (`parser.getEntrySpecFlagsOffsets()`) `[brut.apktool/apktool-lib/src/main/java/brut/androlib/res/Framework.java:137]()`.
3. For each entry specification, it applies a bitwise OR operation with `0x40000000` (`ResTable_typeSpec::SPEC_PUBLIC`), marking every resource entry as public `[brut.apktool/apktool-lib/src/main/java/brut/androlib/res/Framework.java:141-143]()`.

Sources: `[brut.apktool/apktool-lib/src/main/java/brut/androlib/res/Framework.java:125-147]()`

---

# Page: APK Processing

# APK Processing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [brut.apktool/apktool-cli/src/main/java/brut/apktool/Main.java](brut.apktool/apktool-cli/src/main/java/brut/apktool/Main.java)
- [brut.apktool/apktool-lib/src/main/java/brut/androlib/ApkBuilder.java](brut.apktool/apktool-lib/src/main/java/brut/androlib/ApkBuilder.java)
- [brut.apktool/apktool-lib/src/main/java/brut/androlib/ApkDecoder.java](brut.apktool/apktool-lib/src/main/java/brut/androlib/ApkDecoder.java)
- [brut.apktool/apktool-lib/src/main/java/brut/androlib/Config.java](brut.apktool/apktool-lib/src/main/java/brut/androlib/Config.java)

</details>



This document provides an overview of Apktool's core APK processing pipeline, explaining how Android application packages (`.apk` files) are transformed bidirectionally through decode and build operations. This page focuses on the high-level architecture and workflow orchestration provided by the `ApkDecoder` and `ApkBuilder` classes.

For detailed information about the decoding process, see [APK Decoding](#3.1). For build process details, see [APK Building](#3.2). For configuration options that control processing behavior, see [Configuration System](#3.3).

## Purpose and Scope

APK Processing encompasses the complete lifecycle of transforming APK files:
- **Decoding**: Converting binary APK format into human-readable and editable source files.
- **Building**: Recompiling modified sources back into a functional APK.

The core processing layer coordinates multiple subsystems including DEX disassembly (baksmali), resource decoding, manifest extraction, and file management. All processing operations are parameterized through a `Config` object that flows through the entire pipeline.

## Core Processing Classes

### ApkDecoder

The `ApkDecoder` class orchestrates the complete APK decoding workflow. It manages parallel processing via a `BackgroundWorker`, error propagation, and coordinates specialized decoders for smali and resources.

**Class Structure:**
- Location: `brut.apktool/apktool-lib/src/main/java/brut/androlib/ApkDecoder.java`
- Primary Method: `decode(Path outDir)` [brut.apktool/apktool-lib/src/main/java/brut/androlib/ApkDecoder.java:82-136]()
- Key Fields:
  - `mApkFile`: The input APK as an `ApkFile` [brut.apktool/apktool-lib/src/main/java/brut/androlib/ApkDecoder.java:61-61]()
  - `mConfig`: `Config` object controlling decode behavior [brut.apktool/apktool-lib/src/main/java/brut/androlib/ApkDecoder.java:62-62]()
  - `mSmaliDecoder`: Specialized decoder for DEX files [brut.apktool/apktool-lib/src/main/java/brut/androlib/ApkDecoder.java:65-65]()
  - `mResDecoder`: `ResDecoder` instance for resources [brut.apktool/apktool-lib/src/main/java/brut/androlib/ApkDecoder.java:66-66]()
  - `mWorker`: `BackgroundWorker` for parallel processing [brut.apktool/apktool-lib/src/main/java/brut/androlib/ApkDecoder.java:67-67]()

Sources: [brut.apktool/apktool-lib/src/main/java/brut/androlib/ApkDecoder.java:46-76]()

### ApkBuilder

The `ApkBuilder` class orchestrates APK compilation and packaging. It coordinates source compilation, resource building via `AaptInvoker`, and final APK assembly.

**Class Structure:**
- Location: `brut.apktool/apktool-lib/src/main/java/brut/androlib/ApkBuilder.java`
- Primary Method: `build(Path outFile)` [brut.apktool/apktool-lib/src/main/java/brut/androlib/ApkBuilder.java:74-110]()
- Key Fields:
  - `mApkDir`: The decoded APK directory [brut.apktool/apktool-lib/src/main/java/brut/androlib/ApkBuilder.java:52-52]()
  - `mConfig`: `Config` object controlling build behavior [brut.apktool/apktool-lib/src/main/java/brut/androlib/ApkBuilder.java:55-55]()
  - `mApkInfo`: `ApkInfo` metadata loaded from `apktool.yml` [brut.apktool/apktool-lib/src/main/java/brut/androlib/ApkBuilder.java:58-58]()
  - `mSmaliBuilder`: `SmaliBuilder` for DEX files [brut.apktool/apktool-lib/src/main/java/brut/androlib/ApkBuilder.java:59-59]()
  - `mAaptInvoker`: `AaptInvoker` for AAPT/AAPT2 execution [brut.apktool/apktool-lib/src/main/java/brut/androlib/ApkBuilder.java:60-60]()

Sources: [brut.apktool/apktool-lib/src/main/java/brut/androlib/ApkBuilder.java:49-72]()

## Processing Pipeline Overview

Title: "System Workflow Diagram"
```mermaid
flowchart TB
    subgraph CLI["brut.apktool.Main"]
        Main["Main.java"]
        cmdDecode["cmdDecode"]
        cmdBuild["cmdBuild"]
    end
    
    subgraph Decode["brut.androlib.ApkDecoder"]
        DecEntry["decode"]
        DecSources["decodeSources"]
        DecResources["decodeResources"]
        DecManifest["decodeManifest"]
        DecCopy["copyRawFiles copyOriginalFiles copyUnknownFiles"]
        DecWrite["writeApkInfo"]
    end
    
    subgraph Build["brut.androlib.ApkBuilder"]
        BldEntry["build"]
        BldSources["buildSources"]
        BldResources["buildResources"]
        BldCopy["copyOriginalFiles"]
        BldPackage["buildApkFile"]
    end
    
    subgraph Support["Shared Infrastructure"]
        Config["brut.androlib.Config"]
        Worker["brut.util.BackgroundWorker"]
        ApkInfo["brut.androlib.meta.ApkInfo"]
    end
    
    Main --> cmdDecode
    Main --> cmdBuild
    cmdDecode --> DecEntry
    cmdBuild --> BldEntry
    
    DecEntry --> DecSources
    DecEntry --> DecResources
    DecEntry --> DecManifest
    DecSources --> DecCopy
    DecResources --> DecCopy
    DecManifest --> DecCopy
    DecCopy --> DecWrite
    
    BldEntry --> BldSources
    BldEntry --> BldResources
    BldSources --> BldCopy
    BldResources --> BldCopy
    BldCopy --> BldPackage
    
    Config -.-> DecEntry
    Config -.-> BldEntry
    Worker -.-> DecSources
    Worker -.-> BldSources
    DecWrite --> ApkInfo
    ApkInfo --> BldEntry
```

Sources: [brut.apktool/apktool-cli/src/main/java/brut/apktool/Main.java:1-185](), [brut.apktool/apktool-lib/src/main/java/brut/androlib/ApkDecoder.java:82-136](), [brut.apktool/apktool-lib/src/main/java/brut/androlib/ApkBuilder.java:74-110]()

## Decode Workflow

The decode operation transforms a binary APK into editable source files. The workflow executes three core decoding operations (Sources, Resources, Manifest) followed by file organization tasks.

Title: "Decode Sequence Diagram"
```mermaid
sequenceDiagram
    participant Main as Main
    participant Decoder as ApkDecoder
    participant SmaliDec as SmaliDecoder
    participant ResDec as ResDecoder
    participant FS as FileSystem
    
    Main->>Decoder: decode(outDir)
    activate Decoder
    
    Decoder->>Decoder: Files.exists/delete/create
    
    par Parallel/Sequential Decode Operations
        Decoder->>SmaliDec: decodeSources(outDir)
        SmaliDec-->>Decoder: smali/ directories
    and
        Decoder->>ResDec: decodeResources(outDir)
        ResDec-->>Decoder: res/ directory
    and
        Decoder->>ResDec: decodeManifest(outDir)
        ResDec-->>Decoder: AndroidManifest.xml
    end
    
    Decoder->>FS: copyOriginalFiles(outDir)
    Decoder->>FS: copyRawFiles(outDir)
    Decoder->>FS: copyUnknownFiles(outDir)
    Decoder->>FS: writeApkInfo(outDir)
    
    deactivate Decoder
    Decoder-->>Main: completion
```

**Key Methods:**
- `decodeSources()` [brut.apktool/apktool-lib/src/main/java/brut/androlib/ApkDecoder.java:138-153]() - Handles DEX file disassembly or raw copying.
- `decodeResources()` [brut.apktool/apktool-lib/src/main/java/brut/androlib/ApkDecoder.java:179-189]() - Processes resources or copies `resources.arsc` raw.
- `decodeManifest()` [brut.apktool/apktool-lib/src/main/java/brut/androlib/ApkDecoder.java:191-201]() - Extracts and decodes manifest.
- `copyRawFiles()` [brut.apktool/apktool-lib/src/main/java/brut/androlib/ApkDecoder.java:227-241]() - Copies assets and raw resources.
- `copyOriginalFiles()` [brut.apktool/apktool-lib/src/main/java/brut/androlib/ApkDecoder.java:243-258]() - Preserves original signatures/certificates.
- `copyUnknownFiles()` [brut.apktool/apktool-lib/src/main/java/brut/androlib/ApkDecoder.java:260-277]() - Handles non-standard files.
- `writeApkInfo()` [brut.apktool/apktool-lib/src/main/java/brut/androlib/ApkDecoder.java:279-320]() - Generates `apktool.yml` metadata via `ApkInfo`.

For detailed decode process documentation, see [APK Decoding](#3.1).

Sources: [brut.apktool/apktool-lib/src/main/java/brut/androlib/ApkDecoder.java:82-320]()

## Build Workflow

The build operation recompiles source files into a functional APK. The workflow assembles compiled components and packages them with proper compression settings.

Title: "Build Sequence Diagram"
```mermaid
sequenceDiagram
    participant Main as Main
    participant Builder as ApkBuilder
    participant SmaliBldr as SmaliBuilder
    participant AaptInv as AaptInvoker
    participant Zip as ZipOutputStream
    
    Main->>Builder: build(outFile)
    activate Builder
    
    Builder->>Builder: ApkInfo.load(apktool.yml)
    Builder->>Builder: Files.createDirectories(build/apk)
    
    par Parallel/Sequential Build Operations
        Builder->>SmaliBldr: buildSources()
        SmaliBldr-->>Builder: classes.dex files
    and
        Builder->>AaptInv: buildResources()
        AaptInv-->>Builder: resources.arsc
    end
    
    Builder->>Builder: copyOriginalFiles()
    
    alt if !mConfig.isNoApk()
        Builder->>Zip: buildApkFile(outFile)
        Zip-->>Builder: final APK
    end
    
    deactivate Builder
    Builder-->>Main: completion
```

**Key Methods:**
- `buildSources()` [brut.apktool/apktool-lib/src/main/java/brut/androlib/ApkBuilder.java:112-151]() - Compiles smali directories or copies raw DEX.
- `buildResources()` [brut.apktool/apktool-lib/src/main/java/brut/androlib/ApkBuilder.java:182-205]() - Routes to resource compilation via `AaptInvoker`.
- `copyOriginalFiles()` [brut.apktool/apktool-lib/src/main/java/brut/androlib/ApkBuilder.java:319-341]() - Restores signatures if configured.
- `buildApkFile()` [brut.apktool/apktool-lib/src/main/java/brut/androlib/ApkBuilder.java:343-380]() - Packages everything into final APK using `ZipUtils`.

For detailed build process documentation, see [APK Building](#3.2).

Sources: [brut.apktool/apktool-lib/src/main/java/brut/androlib/ApkBuilder.java:74-380]()

## Configuration System

The `Config` class is a central configuration object that parameterizes all processing operations. It contains settings for both decode and build workflows and flows through the entire processing pipeline.

Title: "Configuration Component Relationship"
```mermaid
graph LR
    subgraph ConfigSpace["brut.androlib.Config"]
        C["Config"]
    end

    subgraph ProcessorSpace["Orchestration Layer"]
        AD["ApkDecoder"]
        AB["ApkBuilder"]
    end

    subgraph ToolSpace["Specialized Engines"]
        SD["SmaliDecoder"]
        RD["ResDecoder"]
        SB["SmaliBuilder"]
        AI["AaptInvoker"]
    end

    C -- "mDecodeSources" --> AD
    C -- "mDecodeResources" --> AD
    C -- "mJobs" --> AD
    C -- "mJobs" --> AB
    
    AD -- "mBaksmaliDebugMode" --> SD
    AD -- "Config" --> RD
    AB -- "minSdkVersion" --> SB
    AB -- "Config" --> AI
```

### Configuration Categories

| Category | Key Options | Reference |
|----------|-------------|-----------|
| Source Processing | `mDecodeSources`, `mBaksmaliDebugMode` | [brut.apktool/apktool-lib/src/main/java/brut/androlib/Config.java:39-40]() |
| Resource Processing | `mDecodeResources`, `mDecodeResolve`, `mKeepBrokenResources` | [brut.apktool/apktool-lib/src/main/java/brut/androlib/Config.java:41-44]() |
| Asset Processing | `mDecodeAssets` | [brut.apktool/apktool-lib/src/main/java/brut/androlib/Config.java:46-46]() |
| Build Options | `mNoApk`, `mNoCrunch`, `mCopyOriginal`, `mDebuggable`, `mNetSecConf` | [brut.apktool/apktool-lib/src/main/java/brut/androlib/Config.java:48-53]() |
| Common Options | `mJobs`, `mFrameworkDirectory`, `mFrameworkTag`, `mForced` | [brut.apktool/apktool-lib/src/main/java/brut/androlib/Config.java:31-35]() |

For detailed configuration documentation, see [Configuration System](#3.3).

Sources: [brut.apktool/apktool-lib/src/main/java/brut/androlib/Config.java:22-239]()

## Parallelization and Performance

Both `ApkDecoder` and `ApkBuilder` support multi-threaded processing for performance optimization using a `BackgroundWorker`.

### BackgroundWorker System

When `Config.getJobs() > 1`, processing operations create a `BackgroundWorker` to parallelize independent tasks like smali disassembly and assembly.

**Parallelizable Operations:**

| Operation | Method | Parallel Tasks |
|-----------|--------|----------------|
| DEX Disassembly | `decodeSourcesSmali()` | One job per DEX file [brut.apktool/apktool-lib/src/main/java/brut/androlib/ApkDecoder.java:155-169]() |
| DEX Assembly | `buildSourcesSmali()` | One job per smali directory [brut.apktool/apktool-lib/src/main/java/brut/androlib/ApkBuilder.java:153-167]() |

**Error Handling in Parallel Mode:**
Both classes use `AtomicReference<Exception> mFirstError` to capture the first error from any thread. After parallel work completes, the main thread checks `mFirstError.get()` and throws the captured exception [brut.apktool/apktool-lib/src/main/java/brut/androlib/ApkDecoder.java:112-117]().

Sources: [brut.apktool/apktool-lib/src/main/java/brut/androlib/ApkDecoder.java:82-87](), [brut.apktool/apktool-lib/src/main/java/brut/androlib/ApkBuilder.java:74-79]()

## CLI Integration

The `Main` class routes user commands to the appropriate processing operation:

**Command Routing:**
- `cmdDecode()` [brut.apktool/apktool-cli/src/main/java/brut/apktool/Main.java]() - Parses decode options, creates `ApkDecoder`, invokes `decode()`.
- `cmdBuild()` [brut.apktool/apktool-cli/src/main/java/brut/apktool/Main.java]() - Parses build options, creates `ApkBuilder`, invokes `build()`.

**Option Parsing:**
- Options defined as `Option` objects [brut.apktool/apktool-cli/src/main/java/brut/apktool/Main.java:51-185]().
- Apache Commons CLI parser processes arguments [brut.apktool/apktool-cli/src/main/java/brut/apktool/Main.java]()
- Parsed values populate the `Config` object [brut.apktool/apktool-cli/src/main/java/brut/apktool/Main.java]()

Sources: [brut.apktool/apktool-cli/src/main/java/brut/apktool/Main.java:1-185](), [brut.apktool/apktool-lib/src/main/java/brut/androlib/ApkDecoder.java:46-136](), [brut.apktool/apktool-lib/src/main/java/brut/androlib/ApkBuilder.java:49-110]()

---

# Page: APK Decoding

# APK Decoding

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [brut.apktool/apktool-cli/src/main/java/brut/apktool/Main.java](brut.apktool/apktool-cli/src/main/java/brut/apktool/Main.java)
- [brut.apktool/apktool-lib/src/main/java/brut/androlib/ApkBuilder.java](brut.apktool/apktool-lib/src/main/java/brut/androlib/ApkBuilder.java)
- [brut.apktool/apktool-lib/src/main/java/brut/androlib/ApkDecoder.java](brut.apktool/apktool-lib/src/main/java/brut/androlib/ApkDecoder.java)
- [brut.apktool/apktool-lib/src/main/java/brut/androlib/ApkFile.java](brut.apktool/apktool-lib/src/main/java/brut/androlib/ApkFile.java)
- [brut.apktool/apktool-lib/src/main/java/brut/androlib/Config.java](brut.apktool/apktool-lib/src/main/java/brut/androlib/Config.java)
- [brut.apktool/apktool-lib/src/main/java/brut/androlib/res/ResDecoder.java](brut.apktool/apktool-lib/src/main/java/brut/androlib/res/ResDecoder.java)

</details>



## Purpose and Scope

This document details the core workflow of the `ApkDecoder` class in Apktool [brut.apktool/apktool-lib/src/main/java/brut/androlib/ApkDecoder.java:46](), which handles the extraction, disassembly, and transformation of a compiled Android application package (APK) into a structured directory of human-readable sources, decoded XML resources, raw assets, and metadata (`apktool.yml`). 

For the inverse process of rebuilding these decoded directories back into installable APK packages, see [APK Building](3.2).

Sources: [brut.apktool/apktool-lib/src/main/java/brut/androlib/ApkDecoder.java:46-81]()

## Decoding Process Overview

The decoding process is orchestrated by `ApkDecoder.decode(Path outDir)` [brut.apktool/apktool-lib/src/main/java/brut/androlib/ApkDecoder.java:82-136](). It validates the input APK via `ApkFile` [brut.apktool/apktool-lib/src/main/java/brut/androlib/ApkFile.java:47-49](), sets up the output directory structure (enforcing overwrite protection via `OutDirExistsException` unless forced), and sequences the disassembly of DEX bytecode, resource table parsing, manifest decoding, asset extraction, and metadata serialization.

### Workflow Diagram

```mermaid
flowchart TD
    CLI["Main.main()"] -->|"1. Instantiate"| DEC["ApkDecoder.decode()"]
    DEC -->|"2. Wrap APK"| APK["ApkFile mApkFile"]
    DEC -->|"3. Validate Output"| DIR["Files.createDirectories(outDir)"]
    DEC -->|"4. Sources"| SRC["decodeSources(outDir)"]
    DEC -->|"5. Resources"| RES["decodeResources(outDir)"]
    DEC -->|"6. Manifest"| MAN["decodeManifest(outDir)"]
    SRC -->|"SmaliDecoder"| OUT["Output Directory"]
    RES -->|"ResDecoder"| OUT
    MAN -->|"ResDecoder"| OUT
    DEC -->|"7. Raw/Unknown/Original"| RAW["copyOriginalFiles() / copyRawFiles() / copyUnknownFiles()"]
    RAW --> OUT
    OUT -->|"8. Serialization"| META["writeApkInfo() -> apktool.yml"]
```

Sources: [brut.apktool/apktool-lib/src/main/java/brut/androlib/ApkDecoder.java:82-136]()

## Command Line Interface and Configuration Flow

Command line flags parsed by Apache Commons CLI in `Main` [brut.apktool/apktool-cli/src/main/java/brut/apktool/Main.java:48]() populate the `Config` instance [brut.apktool/apktool-lib/src/main/java/brut/androlib/Config.java:22](). The `Config` object controls feature toggles within `ApkDecoder`, `SmaliDecoder`, and `ResDecoder`.

### Key Decoding Options

| CLI Option | Long Form | Configuration Method | Description |
|------------|-----------|----------------------|-------------|
| `-s` | `--no-src` | `mConfig.setDecodeSources(DecodeSources.NONE)` | Skips disassembling DEX bytecode [brut.apktool/apktool-cli/src/main/java/brut/apktool/Main.java:101-104]() |
| `-a` | `--all-src` | `mConfig.setDecodeSources(DecodeSources.FULL)` | Decodes all sources, including unknown DEX files [brut.apktool/apktool-cli/src/main/java/brut/apktool/Main.java:96-99]() |
| `-r` | `--no-res` | `mConfig.setDecodeResources(DecodeResources.NONE)` | Skips decoding compiled binary resources [brut.apktool/apktool-cli/src/main/java/brut/apktool/Main.java:111-114]() |
| `-f` | `--force` | `mConfig.setForced(true)` | Force deletes existing output directory [brut.apktool/apktool-cli/src/main/java/brut/apktool/Main.java:91-94]() |
| `-j` | `--jobs` | `mConfig.setJobs(num)` | Sets parallel thread pool size [brut.apktool/apktool-cli/src/main/java/brut/apktool/Main.java:61-67]() |

Sources: [brut.apktool/apktool-cli/src/main/java/brut/apktool/Main.java:51-185](), [brut.apktool/apktool-lib/src/main/java/brut/androlib/Config.java:38-76]()

## Decoding Pipeline Architecture

`ApkDecoder` acts as the primary coordinator, leveraging helper components like `SmaliDecoder`, `ResDecoder`, and `BackgroundWorker` for multi-threaded processing.

### Code Entity Association

```mermaid
classDiagram
    class ApkDecoder {
        -ApkFile mApkFile
        -Config mConfig
        -SmaliDecoder mSmaliDecoder
        -ResDecoder mResDecoder
        -BackgroundWorker mWorker
        +decode(Path outDir)
        -decodeSources(Path outDir)
        -decodeResources(Path outDir)
        -decodeManifest(Path outDir)
    }

    class SmaliDecoder {
        -Path mApkFile
        -boolean mDebugMode
        +decode(String fileName, Path outDir)
    }

    class ResDecoder {
        -ApkFile mApkFile
        -Config mConfig
        -ResTable mTable
        +decodeResources(Path outDir)
        +decodeManifest(Path outDir)
    }

    class BackgroundWorker {
        -ExecutorService mExecutor
        +submit(Runnable task)
        +waitForFinish()
        +shutdownNow()
    }

    ApkDecoder --> SmaliDecoder : "mSmaliDecoder" [brut.apktool/apktool-lib/src/main/java/brut/androlib/ApkDecoder.java:65]()
    ApkDecoder --> ResDecoder : "mResDecoder" [brut.apktool/apktool-lib/src/main/java/brut/androlib/ApkDecoder.java:66]()
    ApkDecoder --> BackgroundWorker : "mWorker" [brut.apktool/apktool-lib/src/main/java/brut/androlib/ApkDecoder.java:67]()
```

Sources: [brut.apktool/apktool-lib/src/main/java/brut/androlib/ApkDecoder.java:61-68]()

## Detailed Decoding Workflow

### Source Code Disassembly
The `decodeSources` method inspects entries in the APK archive [brut.apktool/apktool-lib/src/main/java/brut/androlib/ApkDecoder.java:138-153]().
- **File Matching**: Standard extraction matches `CLASSES_FILES_PATTERN` (`classes([2-9]|[1-9][0-9]+)?\.dex`). When full sources mode (`--all-src`) is active, any file ending with `.dex` is processed [brut.apktool/apktool-lib/src/main/java/brut/androlib/ApkDecoder.java:50-55, 138-144]().
- **Disassembly vs Raw**: If source decoding is disabled (`--no-src`), raw DEX files are copied directly via `copyRawFile` [brut.apktool/apktool-lib/src/main/java/brut/androlib/ApkDecoder.java:145-147](). Otherwise, `SmaliDecoder` disassembles bytecode into Smali files [brut.apktool/apktool-lib/src/main/java/brut/androlib/ApkDecoder.java:84-85, 148]()
- **Concurrency**: If `mConfig.getJobs() > 1`, disassembly tasks are scheduled concurrently using `BackgroundWorker` [brut.apktool/apktool-lib/src/main/java/brut/androlib/ApkDecoder.java:87, 156-169]().

Sources: [brut.apktool/apktool-lib/src/main/java/brut/androlib/ApkDecoder.java:49-60, 138-182]()

### Resource and Manifest Decoding
Managed via `ResDecoder`, the resource pipeline parses `resources.arsc` and decodes compiled binary XML files [brut.apktool/apktool-lib/src/main/java/brut/androlib/res/ResDecoder.java:77-126]().
- **Resource Table Loading**: Loads package metadata and entries into `ResTable` [brut.apktool/apktool-lib/src/main/java/brut/androlib/res/ResDecoder.java:82]()
- **File and Value Decoders**: Utilizes `BinaryXmlResourceParser`, `ResXmlSerializer`, and `ResFileDecoder` to decode XMLs, 9-patches, and raw streams [brut.apktool/apktool-lib/src/main/java/brut/androlib/res/ResDecoder.java:87-97]().
- **Manifest Extraction**: Transforms the binary `AndroidManifest.xml` into human-readable text format using the underlying resource parsing machinery.

Sources: [brut.apktool/apktool-lib/src/main/java/brut/androlib/res/ResDecoder.java:77-126]()

### File Classification and Compression Tracking
Files inside the APK are categorized to govern how they are treated during decoding and subsequent reconstruction:
- **Standard Files**: Identified by `STANDARD_FILES_PATTERN`, including `resources.arsc`, `RAW_DIRS` (`assets`, `lib`), DEX files, and original metadata files [brut.apktool/apktool-lib/src/main/java/brut/androlib/ApkDecoder.java:49-55]().
- **Compression Tracking**: `NO_COMPRESS_EXTS` tracks file extensions (e.g., `.png`, `.so`, `.dex`, `.mp3`) that should remain uncompressed (stored) in rebuilt APKs [brut.apktool/apktool-lib/src/main/java/brut/androlib/ApkDecoder.java:56-59]().
- **Unknown Files**: Files residing outside standard directories that are not recognized by the Android build system are routed to `unknown/` via `copyUnknownFiles` so they can be faithfully restored during building.

Sources: [brut.apktool/apktool-lib/src/main/java/brut/androlib/ApkDecoder.java:49-59]()

### Metadata Serialization (`apktool.yml`)
The final phase of `ApkDecoder.decode` invokes `writeApkInfo(outDir)` [brut.apktool/apktool-lib/src/main/java/brut/androlib/ApkDecoder.java:122](). This serializes package configuration, SDK versions, shared libraries, and file compression states into `apktool.yml` using Apktool's custom YAML subsystem.

Sources: [brut.apktool/apktool-lib/src/main/java/brut/androlib/ApkDecoder.java:122]()

## Output Directory Structure

| Path / Directory | Description | Generating Method |
|------------------|-------------|-------------------|
| `smali/` / `smali_classesN/` | Disassembled Smali bytecode | `decodeSourcesSmaliJob` [brut.apktool/apktool-lib/src/main/java/brut/androlib/ApkDecoder.java:171-182]() |
| `res/` | Decoded resource files and values XMLs | `ResDecoder.decodeResources` [brut.apktool/apktool-lib/src/main/java/brut/androlib/res/ResDecoder.java:77]() |
| `AndroidManifest.xml` | Decoded application manifest | `ResDecoder.decode` (via manifest pass) |
| `assets/` | Raw application assets | `copyRawFiles` [brut.apktool/apktool-lib/src/main/java/brut/androlib/ApkDecoder.java:120]() |
| `lib/` | Native shared libraries (`.so`) | `copyRawFiles` [brut.apktool/apktool-lib/src/main/java/brut/androlib/ApkDecoder.java:120]() |
| `unknown/` | Unrecognized files preserved for rebuild | `copyUnknownFiles` [brut.apktool/apktool-lib/src/main/java/brut/androlib/ApkDecoder.java:121]() |
| `apktool.yml` | Application metadata and build configuration | `writeApkInfo` [brut.apktool/apktool-lib/src/main/java/brut/androlib/ApkDecoder.java:122]() |

Sources: [brut.apktool/apktool-lib/src/main/java/brut/androlib/ApkDecoder.java:108-122]()

---

# Page: APK Building

# APK Building

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [brut.apktool/apktool-cli/src/main/java/brut/apktool/Main.java](brut.apktool/apktool-cli/src/main/java/brut/apktool/Main.java)
- [brut.apktool/apktool-lib/src/main/java/brut/androlib/ApkBuilder.java](brut.apktool/apktool-lib/src/main/java/brut/androlib/ApkBuilder.java)
- [brut.apktool/apktool-lib/src/main/java/brut/androlib/ApkDecoder.java](brut.apktool/apktool-lib/src/main/java/brut/androlib/ApkDecoder.java)
- [brut.apktool/apktool-lib/src/main/java/brut/androlib/Config.java](brut.apktool/apktool-lib/src/main/java/brut/androlib/Config.java)
- [brut.apktool/apktool-lib/src/main/java/brut/androlib/res/AaptInvoker.java](brut.apktool/apktool-lib/src/main/java/brut/androlib/res/AaptInvoker.java)
- [brut.apktool/apktool-lib/src/main/java/brut/androlib/res/table/value/ResEnum.java](brut.apktool/apktool-lib/src/main/java/brut/androlib/res/table/value/ResEnum.java)
- [brut.apktool/apktool-lib/src/main/java/brut/androlib/res/table/value/ResFlags.java](brut.apktool/apktool-lib/src/main/java/brut/androlib/res/table/value/ResFlags.java)

</details>



This document details the APK building workflow in Apktool, focusing on the orchestration of source compilation, resource compilation via `aapt2`, manifest patching (debuggable status and network security configurations), multi-dex handling, and final APK assembly with strict compression control.

For information about the reverse process, see [APK Decoding](3.1). For an overview of the global pipeline, see [APK Processing](3).

---

## Purpose and Scope

This page covers:
- The execution flow managed by `ApkBuilder` (`[brut.apktool/apktool-lib/src/main/java/brut/androlib/ApkBuilder.java:49-110]()`).
- Source compilation handling raw `.dex` files versus assembling Smali directories (`[brut.apktool/apktool-lib/src/main/java/brut/androlib/ApkBuilder.java:112-151]()`).
- Resource compilation and linkage utilizing `AaptInvoker` (`[brut.apktool/apktool-lib/src/main/java/brut/androlib/res/AaptInvoker.java:37-190]()`).
- Manifest patching and configuration options driven by `Config` (`[brut.apktool/apktool-lib/src/main/java/brut/androlib/Config.java:22-84]()`).
- Final packaging, compression policies, and parallel job execution via `BackgroundWorker`.

Sources:
[brut.apktool/apktool-lib/src/main/java/brut/androlib/ApkBuilder.java:49-110]()
[brut.apktool/apktool-lib/src/main/java/brut/androlib/res/AaptInvoker.java:37-190]()
[brut.apktool/apktool-lib/src/main/java/brut/androlib/Config.java:22-84]()

---

## High-Level Build Architecture

The build process reads a decoded project directory, parses metadata from `apktool.yml`, compiles resources and source code, and packages them into a target APK file using `ApkBuilder.build()` (`[brut.apktool/apktool-lib/src/main/java/brut/androlib/ApkBuilder.java:74-110]()`).

Title: High-Level Build Architecture and Code Entities
```mermaid
flowchart TD
    User["User"] -->|"apktool b dir"| Main["Main.main()"]
    Main -->|instantiates| ApkBuilder["ApkBuilder (ApkBuilder.java)"]
    ApkBuilder -->|calls| BuildMethod["ApkBuilder.build()"]
    BuildMethod -->|invokes| BuildSources["ApkBuilder.buildSources()"]
    BuildMethod -->|invokes| BuildResources["ApkBuilder.buildResources()"]
    BuildSources -->|uses| SmaliBuilder["SmaliBuilder (SmaliBuilder.java)"]
    BuildResources -->|uses| AaptInvoker["AaptInvoker (AaptInvoker.java)"]
    BuildMethod -->|packages| BuildApkFile["ApkBuilder.buildApkFile()"]
```
Sources:
[brut.apktool/apktool-cli/src/main/java/brut/apktool/Main.java:19-30]()
[brut.apktool/apktool-lib/src/main/java/brut/androlib/ApkBuilder.java:49-110]()

---

## Source Compilation and Multi-Dex Handling

Source compilation is handled by `ApkBuilder.buildSources()` (`[brut.apktool/apktool-lib/src/main/java/brut/androlib/ApkBuilder.java:112-151]()`), which scans the project root directory for pre-compiled DEX files and Smali directories.

### DEX File Resolution Workflow
1. **Raw DEX Files**: Files matching `*.dex` directly in the project root (e.g., `classes.dex`, `classes2.dex`) are checked for modifications and copied directly to the staging build directory (`[brut.apktool/apktool-lib/src/main/java/brut/androlib/ApkBuilder.java:113-124]()`).
2. **Smali Directories**: Directories named `smali` or starting with `smali_` are mapped to their respective DEX outputs. For instance, `smali` maps to `classes.dex`, while `smali_classes2` or `smali_classes2@some_pkg` are parsed, sanitized, and targeted to `classes2.dex` (`[brut.apktool/apktool-lib/src/main/java/brut/androlib/ApkBuilder.java:126-150]()`).
3. **Smali Assembly**: If a raw DEX file does not already override it, `SmaliBuilder` compiles the disassembled Smali text files back into bytecode (`[brut.apktool/apktool-lib/src/main/java/brut/androlib/smali/SmaliBuilder.java]()`, invoked via `[brut.apktool/apktool-lib/src/main/java/brut/androlib/ApkBuilder.java:77]`).

Title: DEX File Resolution and Smali Assembly Pipeline
```mermaid
flowchart TD
    ScanDir["Files.list(mApkDir)"] --> CheckType{"Is Directory or DEX?"}
    CheckType -->|Raw .dex| RawDex["Copy Raw .dex File"]
    CheckType -->|Directory| SmaliDir{"Matches smali or smali_*?"}
    SmaliDir -->|Yes| SanitizePath["IOUtils.sanitizePath()"]
    SanitizePath --> CompileSmali["ApkBuilder.buildSourcesSmaliJob()"]
    CompileSmali -->|invokes| SmaliBuilderBuild["SmaliBuilder.build()"]
```
Sources:
[brut.apktool/apktool-lib/src/main/java/brut/androlib/ApkBuilder.java:112-180]()

---

## Resource Compilation and Manifest Patching via `AaptInvoker`

Resource compilation and final linkage are managed by `AaptInvoker` (`[brut.apktool/apktool-lib/src/main/java/brut/androlib/res/AaptInvoker.java:37-190]()`). It interfaces directly with the platform-specific binary of `aapt2` (`[brut.apktool/apktool-lib/src/main/java/brut/androlib/res/AaptManager.java]()`).

### Two-Step AAPT2 Pipeline
1. **Compilation (`aapt2 compile`)**:
   - Compiles flat files from the decoded resource directory (`res/`) into an intermediate zip container (`resources.zip`) (`[brut.apktool/apktool-lib/src/main/java/brut/androlib/res/AaptInvoker.java:62-108]()`).
   - Applies flags such as `--legacy`, `--no-crunch`, and feature flags derived from `ApkInfo` (`[brut.apktool/apktool-lib/src/main/java/brut/androlib/res/AaptInvoker.java:88-100]()`).
2. **Linkage (`aapt2 link`)**:
   - Links the compiled `resources.zip` with `AndroidManifest.xml` and framework dependencies (`-I` flags for framework files) (`[brut.apktool/apktool-lib/src/main/java/brut/androlib/res/AaptInvoker.java:116-189]()`).
   - Injects package configurations, sparse/compact entry flags, and package renaming metadata (`[brut.apktool/apktool-lib/src/main/java/brut/androlib/res/AaptInvoker.java:130-156]()`).

### Manifest Patching Options
During the build workflow, specific flags alter manifest attributes and behavior as managed through `Config` (`[brut.apktool/apktool-lib/src/main/java/brut/androlib/Config.java:48-84]()`):
- **Debuggable Flag (`--debuggable` / `mDebuggable`)**: Injects or updates `android:debuggable="true"` in the application element of `AndroidManifest.xml`.
- **Network Security Configuration (`--net-sec-conf` / `mNetSecConf`)**: Automatically provisions a default network security configuration XML file if requested.

Sources:
[brut.apktool/apktool-lib/src/main/java/brut/androlib/res/AaptInvoker.java:37-190]()
[brut.apktool/apktool-lib/src/main/java/brut/androlib/Config.java:48-84]()

---

## Final APK Assembly and Compression Control

Once sources and resources are compiled, `ApkBuilder` packages everything into the target ZIP/APK container (`[brut.apktool/apktool-lib/src/main/java/brut/androlib/ApkBuilder.java:99-100]()`).

### Compression Control
`ApkInfo` maintains a do-not-compress specification loaded from `apktool.yml`. During APK assembly:
- File extensions and patterns listed in `doNotCompress` are written with `ZipEntry.STORED` compression method rather than `ZipEntry.DEFLATED`.
- For stored entries, correct uncompressed size and CRC32 checksums are explicitly computed before writing to the ZIP stream.

Title: APK Assembly Compression Control Workflow
```mermaid
flowchart TD
    StartAssembly["ApkBuilder.buildApkFile()"] --> CheckCompression{"File matches doNotCompress?"}
    CheckCompression -->|Yes| StoredMethod["Set ZipEntry.STORED and calculate CRC32"]
    CheckCompression -->|No| DeflatedMethod["Set ZipEntry.DEFLATED"]
    StoredMethod --> WriteZip["Write entry to ZipOutputStream"]
    DeflatedMethod --> WriteZip
```
Sources:
[brut.apktool/apktool-lib/src/main/java/brut/androlib/ApkBuilder.java:49-110]()

---

## Concurrency, Parallelism, and Error Handling

Apktool supports parallel processing via the `BackgroundWorker` class.
- **Job Allocation**: When the user specifies `-j` or `--jobs` with a value greater than `1`, `BackgroundWorker` initializes a thread pool (`[brut.apktool/apktool-lib/src/main/java/brut/androlib/ApkBuilder.java:79]()`).
- **Error Propagation**: Tasks running asynchronously catch exceptions and record the first failure using an `AtomicReference<Exception>` (`mFirstError`). Once all threads complete, `ApkBuilder` evaluates `mFirstError` and rethrows any captured `AndrolibException` (`[brut.apktool/apktool-lib/src/main/java/brut/androlib/ApkBuilder.java:92-97]()`).

Sources:
[brut.apktool/apktool-lib/src/main/java/brut/androlib/ApkBuilder.java:74-110]()

---

## Summary Table of Build Components

| Class / Component | Role in Build Pipeline | File Path |
| :--- | :--- | :--- |
| `ApkBuilder` | Orchestrates directory loading, source/resource triggering, and final ZIP packaging | [brut.apktool/apktool-lib/src/main/java/brut/androlib/ApkBuilder.java:49-110]() |
| `SmaliBuilder` | Compiles Smali text files back into executable `.dex` byte arrays | [brut.apktool/apktool-lib/src/main/java/brut/androlib/smali/SmaliBuilder.java]() |
| `AaptInvoker` | Constructs command parameters and invokes `aapt2 compile` and `aapt2 link` | [brut.apktool/apktool-lib/src/main/java/brut/androlib/res/AaptInvoker.java:37-190]() |
| `Config` | Holds user-configured options such as `debuggable`, `netSecConf`, and job counts | [brut.apktool/apktool-lib/src/main/java/brut/androlib/Config.java:22-84]() |

Sources:
[brut.apktool/apktool-lib/src/main/java/brut/androlib/ApkBuilder.java:49-110]()
[brut.apktool/apktool-lib/src/main/java/brut/androlib/res/AaptInvoker.java:37-190]()
[brut.apktool/apktool-lib/src/main/java/brut/androlib/Config.java:22-84]()

---

# Page: Configuration System

# Configuration System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [brut.apktool/apktool-lib/src/main/java/brut/androlib/meta/ApkInfo.java](brut.apktool/apktool-lib/src/main/java/brut/androlib/meta/ApkInfo.java)
- [brut.apktool/apktool-lib/src/main/java/brut/androlib/meta/ResourcesInfo.java](brut.apktool/apktool-lib/src/main/java/brut/androlib/meta/ResourcesInfo.java)
- [brut.apktool/apktool-lib/src/main/java/brut/androlib/meta/SdkInfo.java](brut.apktool/apktool-lib/src/main/java/brut/androlib/meta/SdkInfo.java)
- [brut.apktool/apktool-lib/src/main/java/brut/androlib/meta/UsesFramework.java](brut.apktool/apktool-lib/src/main/java/brut/androlib/meta/UsesFramework.java)
- [brut.apktool/apktool-lib/src/main/java/brut/androlib/meta/VersionInfo.java](brut.apktool/apktool-lib/src/main/java/brut/androlib/meta/VersionInfo.java)
- [brut.apktool/apktool-lib/src/main/java/brut/androlib/res/table/ResConfig.java](brut.apktool/apktool-lib/src/main/java/brut/androlib/res/table/ResConfig.java)
- [brut.apktool/apktool-lib/src/main/java/brut/androlib/res/table/value/ResCustom.java](brut.apktool/apktool-lib/src/main/java/brut/androlib/res/table/value/ResCustom.java)
- [brut.apktool/apktool-lib/src/main/java/brut/androlib/res/xml/ResXmlSerializer.java](brut.apktool/apktool-lib/src/main/java/brut/androlib/res/xml/ResXmlSerializer.java)
- [brut.apktool/apktool-lib/src/main/resources/prebuilt/android-framework.jar](brut.apktool/apktool-lib/src/main/resources/prebuilt/android-framework.jar)
- [brut.apktool/apktool-lib/src/test/resources/testapp/apktool.yml](brut.apktool/apktool-lib/src/test/resources/testapp/apktool.yml)

</details>



## Purpose and Scope

The Configuration System in Apktool manages all runtime settings and metadata that control APK decoding and building operations. This system consists of two primary components: the `Config` object, which holds transient runtime options passed from the command line, and the `ApkInfo` object, which stores persistent APK metadata in `apktool.yml`. Together, these components parameterize the behavior of decoders, builders, and resource processors throughout the pipeline.

The system utilizes a custom YAML implementation (`YamlPullParser` and `YamlSerializer` in `brut.j.yaml`) to handle serialization of metadata, ensuring that rebuilds are consistent with the original APK's structure, such as SDK versions, package names, and compression settings.

Sources: `[brut.apktool/apktool-lib/src/main/java/brut/androlib/meta/ApkInfo.java:33-76]`, `[brut.apktool/apktool-lib/src/main/java/brut/androlib/meta/SdkInfo.java:25-111]`

## Configuration Components

The configuration system comprises two distinct data objects with different lifecycles and purposes:

Title: "Configuration System Architecture"
```mermaid
graph TB
    subgraph "CLI Layer"
        CLIArgs["Command-Line Arguments<br/>--force, --no-src, etc."]
    end
    
    subgraph "Configuration Objects"
        ConfigObj["Config<br/>brut.androlib.Config<br/>Runtime options"]
        ApkInfoObj["ApkInfo<br/>brut.androlib.meta.ApkInfo<br/>APK metadata"]
    end
    
    subgraph "Storage"
        YML["apktool.yml<br/>Serialized metadata"]
    end
    
    subgraph "Consumers"
        Decoder["ApkDecoder"]
        Builder["ApkBuilder"]
        ResDecoder["ResourcesDecoder"]
        SmaliDecoder["SmaliDecoder"]
        AaptInvoker["AaptInvoker"]
    end
    
    CLIArgs --> ConfigObj
    
    Decoder --> ApkInfoObj
    ApkInfoObj --> YML
    YML --> Builder
    
    ConfigObj --> Decoder
    ConfigObj --> Builder
    ConfigObj --> ResDecoder
    ConfigObj --> SmaliDecoder
    ConfigObj --> AaptInvoker
    
    ApkInfoObj --> Builder
    ApkInfoObj --> AaptInvoker
```

Sources: `[brut.apktool/apktool-lib/src/main/java/brut/androlib/meta/ApkInfo.java:33-76]`

### Config Class

The `Config` class stores transient runtime options that control decode and build behavior. It is instantiated at startup and populated from command-line arguments.

**Key characteristics:**
- Created once per CLI invocation.
- Options organized into categories: common, decode, and build.
- Controls external tool paths, such as the custom `aapt2` binary.

Sources: `[brut.apktool/apktool-lib/src/main/java/brut/androlib/meta/ApkInfo.java:33-76]`

### ApkInfo Class

The `ApkInfo` class stores persistent APK metadata extracted during decoding and used during building. This metadata is serialized to `apktool.yml` in the output directory via `YamlPullParser` and `YamlSerializer`.

**Key characteristics:**
- Created during decode from APK analysis.
- Contains `SdkInfo`, `VersionInfo`, `ResourcesInfo`, and `UsesFramework` data `[brut.apktool/apktool-lib/src/main/java/brut/androlib/meta/ApkInfo.java:36-40]`.
- Stores the `mDoNotCompress` list to ensure files that were stored raw in the original APK remain uncompressed in the new build `[brut.apktool/apktool-lib/src/main/java/brut/androlib/meta/ApkInfo.java:42-42]`.
- Includes `mFeatureFlags` mapping to support modern Android features `[brut.apktool/apktool-lib/src/main/java/brut/androlib/meta/ApkInfo.java:41-41]`.

Sources: `[brut.apktool/apktool-lib/src/main/java/brut/androlib/meta/ApkInfo.java:33-148]`

## Configuration Flow

Configuration flows through the system in two phases: creation during initialization, and consumption during operations.

Title: "Configuration Lifecycle Sequence"
```mermaid
sequenceDiagram
    participant CLI as Main CLI
    participant Config as Config Object
    participant Decoder as ApkDecoder
    participant ApkInfo as ApkInfo Object
    participant YML as apktool.yml
    
    Note over CLI,Config: "Initialization Phase"
    CLI->>Config: "new Config()"
    CLI->>Config: "setJobs(), setFrameworkDirectory(), etc."
    
    Note over Decoder,YML: "Decode Phase"
    CLI->>Decoder: "new ApkDecoder(apkFile, config)"
    Decoder->>ApkInfo: "new ApkInfo()"
    Decoder->>Decoder: "Use config options for decode behavior"
    ApkInfo->>YML: "save(outDir)"
```

Sources: `[brut.apktool/apktool-lib/src/main/java/brut/androlib/meta/ApkInfo.java:68-76]`

## Metadata Serialization (`apktool.yml`)

Apktool uses a custom YAML serialization framework to store `ApkInfo`. Classes implementing `YamlSerializable` must define `onEntry(YamlPullParser)` and `serialize(YamlSerializer)`.

### YamlPullParser and YamlSerializer

The system uses `YamlPullParser` and `YamlSerializer` to process `apktool.yml` without external heavyweight dependencies.
- **`YamlPullParser`**: Parses input streams into structured key-value entries, lists, and nested blocks `[brut.apktool/apktool-lib/src/main/java/brut/androlib/meta/ApkInfo.java:60-66]`.
- **`YamlSerializer`**: Handles writing indentation, keys, maps, sequences, and objects by serializing `YamlSerializable` implementors `[brut.apktool/apktool-lib/src/main/java/brut/androlib/meta/ApkInfo.java:72-76]`.

Sources: `[brut.apktool/apktool-lib/src/main/java/brut/androlib/meta/ApkInfo.java:60-148]`

### Metadata Objects

#### SdkInfo
Stores SDK version requirements (`minSdkVersion`, `targetSdkVersion`, `maxSdkVersion`).
- `minSdkVersion`: Minimum required SDK level `[brut.apktool/apktool-lib/src/main/java/brut/androlib/meta/SdkInfo.java:65-65]`.
- `targetSdkVersion`: Target SDK level `[brut.apktool/apktool-lib/src/main/java/brut/androlib/meta/SdkInfo.java:66-66]`.
- `maxSdkVersion`: Maximum supported SDK level `[brut.apktool/apktool-lib/src/main/java/brut/androlib/meta/SdkInfo.java:67-67]`.

Sources: `[brut.apktool/apktool-lib/src/main/java/brut/androlib/meta/SdkInfo.java:25-111]`

#### VersionInfo
Stores application versioning data (`versionCode` and `versionName`).
- `versionCode`: Integer version identifier `[brut.apktool/apktool-lib/src/main/java/brut/androlib/meta/VersionInfo.java:26-26]`.
- `versionName`: String version representation `[brut.apktool/apktool-lib/src/main/java/brut/androlib/meta/VersionInfo.java:27-27]`.

Sources: `[brut.apktool/apktool-lib/src/main/java/brut/androlib/meta/VersionInfo.java:25-63]`

#### UsesFramework
Tracks framework dependencies required to rebuild the APK.
- `ids`: List of framework integer IDs `[brut.apktool/apktool-lib/src/main/java/brut/androlib/meta/UsesFramework.java:28-28]`.
- `tag`: Optional string tag for specific framework versions `[brut.apktool/apktool-lib/src/main/java/brut/androlib/meta/UsesFramework.java:29-29]`.

Sources: `[brut.apktool/apktool-lib/src/main/java/brut/androlib/meta/UsesFramework.java:27-67]`

#### ResourcesInfo
Tracks package metadata and parsing flags.
- `packageId`: Integer resource package ID `[brut.apktool/apktool-lib/src/main/java/brut/androlib/meta/ResourcesInfo.java:26-26]`.
- `packageName`: String package name `[brut.apktool/apktool-lib/src/main/java/brut/androlib/meta/ResourcesInfo.java:27-27]`.
- `sparseEntries` / `compactEntries` / `keepRawValues`: Boolean flags controlling resource table optimization handling `[brut.apktool/apktool-lib/src/main/java/brut/androlib/meta/ResourcesInfo.java:28-30]`.

Sources: `[brut.apktool/apktool-lib/src/main/java/brut/androlib/meta/ResourcesInfo.java:25-90]`

#### Do-Not-Compress List
`ApkInfo` maintains an `mDoNotCompress` collection of strings `[brut.apktool/apktool-lib/src/main/java/brut/androlib/meta/ApkInfo.java:42-42]`. During decode, files stored raw in the original APK are added to this list. During build, this list ensures the same files remain uncompressed in the output APK.

Sources: `[brut.apktool/apktool-lib/src/main/java/brut/androlib/meta/ApkInfo.java:33-193]`

---

# Page: Resource Processing

# Resource Processing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [brut.apktool/apktool-lib/src/main/java/brut/androlib/res/ResDecoder.java](brut.apktool/apktool-lib/src/main/java/brut/androlib/res/ResDecoder.java)

</details>



This document describes the resource processing subsystem in Apktool. It covers how Apktool decodes and reconstructs Android application resources, focusing on the dual-pipeline approach for resource tables (`resources.arsc`) and resource files (XML, PNG, etc.).

**Scope:**  
- This page covers the decoding and transformation of Android resources, including the parsing of the resource table, decoding of individual files, and the generation of human-readable resource outputs.
- For details on the overall APK decode/build pipeline, see [APK Processing](#3).
- For specifics on the ARSC resource table, resource values, and identity qualifiers, see [Android Resource Table (ARSC)](#4.1).
- For binary and text XML resource handling, see [XML Resource Handling](#4.2).
- For file-level decoding logic and stream decoders, see [Resource File Decoding](#4.3).

---

## Purpose of Resource Processing

Android APKs store resources in both a binary resource table (`resources.arsc`) and as individual files (e.g., XML layouts, PNG images). Apktool's resource processing system is responsible for:

- Decoding the binary resource table into structured, editable XML files.
- Decoding and transforming individual resource files (binary XML, 9-patch PNGs, etc.) into human-readable formats.
- Mapping resource metadata to file outputs and maintaining resource integrity for later rebuilding.
- Managing framework resources required for decoding system-dependent applications.

Sources:  
[brut.apktool/apktool-lib/src/main/java/brut/androlib/res/decoder/ResFileDecoder.java:1-50]()  
[brut.apktool/apktool-lib/src/main/java/brut/androlib/res/ResDecoder.java:53-75]()  

---

## High-Level Architecture

The resource processing subsystem is composed of several key classes and workflows. The following diagram maps the main code entities to their roles in the resource processing pipeline.

### Diagram: "Resource Processing Pipeline (Code Entities)"

```mermaid
graph TD
    subgraph "APK_Input"
        APK_File["ApkFile"]
        ARSC["resources.arsc"]
        res_files["res/*"]
    end

    subgraph "Resource_Table_Decoding"
        ResDecoder["ResDecoder"]
        ResTable["ResTable"]
        BinaryResourceParser["BinaryResourceParser"]
    end

    subgraph "File_Decoding"
        ResFileDecoder["ResFileDecoder"]
        ResStreamDecoder["ResStreamDecoder"]
        ResNinePatchStreamDecoder["ResNinePatchStreamDecoder"]
        ResXmlPullStreamDecoder["ResXmlPullStreamDecoder"]
        ResRawStreamDecoder["ResRawStreamDecoder"]
    end

    APK_File --> ARSC
    APK_File --> res_files

    ARSC --> BinaryResourceParser
    BinaryResourceParser --> ResTable
    ResDecoder --> ResTable

    res_files --> ResFileDecoder
    ResFileDecoder --> ResStreamDecoder
    ResStreamDecoder --> ResNinePatchStreamDecoder
    ResStreamDecoder --> ResXmlPullStreamDecoder
    ResStreamDecoder --> ResRawStreamDecoder
```

Sources:  
[brut.apktool/apktool-lib/src/main/java/brut/androlib/res/decoder/ResFileDecoder.java:36-96]()  
[brut.apktool/apktool-lib/src/main/java/brut/androlib/res/ResDecoder.java:53-70]()  
[brut.apktool/apktool-lib/src/main/java/brut/androlib/res/table/ResTable.java:1-60]()  

---

## Resource Decoding Workflow

The resource decoding process is orchestrated by the `ResDecoder` class [brut.apktool/apktool-lib/src/main/java/brut/androlib/res/ResDecoder.java:53-76](). The workflow consists of two main branches:

1. **Resource Table Decoding:**  
   - The binary `resources.arsc` file is parsed into an in-memory `ResTable` structure via `ResTable.load()` [brut.apktool/apktool-lib/src/main/java/brut/androlib/res/ResDecoder.java:81-81]().
   - For details, see [Android Resource Table (ARSC)](#4.1).

2. **Resource File Decoding:**  
   - Each resource entry representing a file (e.g., `ResFileReference`) is examined and routed to the appropriate decoder based on its type [brut.apktool/apktool-lib/src/main/java/brut/androlib/res/ResDecoder.java:106-110]().
   - For details, see [Resource File Decoding](#4.3).

### Diagram: "Resource Decoding Flow"

```mermaid
flowchart TD
    ResDecoder_decode["ResDecoder.decodeResources"]
    ResTable_load["ResTable.load"]
    ResFileDecoder_decode["ResFileDecoder.decode"]
    ValuesXmls["generateValuesXmls"]

    ResDecoder_decode --> ResTable_load
    ResDecoder_decode -->|Iterates ResFileReference| ResFileDecoder_decode
    ResDecoder_decode -->|Serializes Values| ValuesXmls
```

Sources:  
[brut.apktool/apktool-lib/src/main/java/brut/androlib/res/ResDecoder.java:76-125]()  

---

## Resource File Decoding: Type Routing

The `ResFileDecoder` class determines the type of each resource file and dispatches it to the correct decoder. The routing logic is primarily based on file extension and resource type.

| File Extension | Resource Type | Decoder Type (`ResFileDecoder.Type`) | Output Format |
| :--- | :--- | :--- | :--- |
| `.xml`, `.xsd` | Not `raw` | `BINARY_XML` | Human-readable XML |
| `.9.png` | Any | `PNG_9PATCH` | PNG with 9-patch chunks |
| Other | Any | `UNKNOWN` | Raw copy (fallback) |

Sources:  
[brut.apktool/apktool-lib/src/main/java/brut/androlib/res/ResDecoder.java:86-95]()  

---

## Error Handling and Fallbacks

- **Missing Files:** If a resource entry points to a file that does not exist in the input directory, file decoders gracefully handle the missing payload.
- **Decoding Failures:** If a binary XML is malformed, exception handlers catch parsing errors and trigger appropriate fallbacks.
- **Table Consistency:** Unparseable or problematic entries are handled to maintain table consistency during round-tripping.

Sources:  
[brut.apktool/apktool-lib/src/main/java/brut/androlib/res/ResDecoder.java:112-116]()

---

## Relationship to Other Systems

- **XML Handling:** Uses `ResXmlSerializer` to generate values XMLs and publicized resources [brut.apktool/apktool-lib/src/main/java/brut/androlib/res/ResDecoder.java:120-124](). For details, see [XML Resource Handling](#4.2).
- **Configuration:** Uses `ResConfig` and qualifiers to determine output directory paths (e.g., `res/values-v21/`) via qualifier formatting [brut.apktool/apktool-lib/src/main/java/brut/androlib/res/ResDecoder.java:150-168]().
- **Building:** The `ApkBuilder` uses tool invocations to re-compile these processed resources back into binary form.

Sources:  
[brut.apktool/apktool-lib/src/main/java/brut/androlib/res/ResDecoder.java:120-168]()

---

## Summary Table: Key Classes and Responsibilities

| Class Name | Responsibility | File Path |
| :--- | :--- | :--- |
| `ResDecoder` | Orchestrates the high-level resource decoding process | [brut.apktool/apktool-lib/src/main/java/brut/androlib/res/ResDecoder.java]() |
| `ResTable` | Manages the in-memory representation of `resources.arsc` | [brut.apktool/apktool-lib/src/main/java/brut/androlib/res/table/ResTable.java]() |
| `ResFileDecoder` | Routes and decodes individual resource files (XML, 9-patch) | [brut.apktool/apktool-lib/src/main/java/brut/androlib/res/decoder/ResFileDecoder.java]() |
| `BinaryResourceParser` | Specialized parser for `resources.arsc` and binary XML streams | [brut.apktool/apktool-lib/src/main/java/brut/androlib/res/decoder/BinaryResourceParser.java]() |

Sources:  
[brut.apktool/apktool-lib/src/main/java/brut/androlib/res/ResDecoder.java:53-70]()  
[brut.apktool/apktool-lib/src/main/java/brut/androlib/res/table/ResTable.java:1-50]()  
[brut.apktool/apktool-lib/src/main/java/brut/androlib/res/decoder/ResFileDecoder.java:1-50]()  

---

## See Also

- [Android Resource Table (ARSC)](#4.1)
- [XML Resource Handling](#4.2)
- [Resource File Decoding](#4.3)

---

# Page: Android Resource Table (ARSC)

# Android Resource Table (ARSC)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [brut.apktool/apktool-lib/src/main/java/brut/androlib/res/data/ResStringPool.java](brut.apktool/apktool-lib/src/main/java/brut/androlib/res/data/ResStringPool.java)
- [brut.apktool/apktool-lib/src/main/java/brut/androlib/res/decoder/BinaryResourceParser.java](brut.apktool/apktool-lib/src/main/java/brut/androlib/res/decoder/BinaryResourceParser.java)
- [brut.apktool/apktool-lib/src/main/java/brut/androlib/res/decoder/ResChunkPullParser.java](brut.apktool/apktool-lib/src/main/java/brut/androlib/res/decoder/ResChunkPullParser.java)
- [brut.apktool/apktool-lib/src/main/java/brut/androlib/res/table/ResPackage.java](brut.apktool/apktool-lib/src/main/java/brut/androlib/res/table/ResPackage.java)
- [brut.apktool/apktool-lib/src/main/java/brut/androlib/res/table/ResPackageGroup.java](brut.apktool/apktool-lib/src/main/java/brut/androlib/res/table/ResPackageGroup.java)
- [brut.apktool/apktool-lib/src/main/java/brut/androlib/res/table/ResTable.java](brut.apktool/apktool-lib/src/main/java/brut/androlib/res/table/ResTable.java)
- [brut.apktool/apktool-lib/src/main/java/brut/androlib/res/xml/ResStringEncoder.java](brut.apktool/apktool-lib/src/main/java/brut/androlib/res/xml/ResStringEncoder.java)
- [brut.apktool/apktool-lib/src/test/java/brut/androlib/meta/ApkInfoReaderTest.java](brut.apktool/apktool-lib/src/test/java/brut/androlib/meta/ApkInfoReaderTest.java)
- [brut.apktool/apktool-lib/src/test/java/brut/androlib/res/xml/EscapeXmlValueTest.java](brut.apktool/apktool-lib/src/test/java/brut/androlib/res/xml/EscapeXmlValueTest.java)

</details>



The Android Resource Table (ARSC) is a binary format used by Android applications to store compiled resources in the `resources.arsc` file. In Apktool, the ARSC decoding subsystem is responsible for parsing this binary data, converting it into an in-memory object model (`ResTable` and related classes), and enabling resource modification and rebuilding. This page provides a high-level overview of the ARSC file structure, chunk traversal, string pools, and overall object model.

For deep technical details on specific aspects, refer to the child pages:
- Resource Value Types: see [Resource Value Types](#4.1.1)
- Resource Identity and Configuration Qualifiers: see [Resource Identity and Configuration Qualifiers](#4.1.2)
- For XML resource handling, see [XML Resource Handling](#4.2).

Sources: [brut.apktool/apktool-lib/src/main/java/brut/androlib/res/decoder/BinaryResourceParser.java:133-157](), [brut.apktool/apktool-lib/src/main/java/brut/androlib/res/table/ResTable.java:36-58]()

## ARSC Role and Parsing Architecture

The ARSC file serves as the central index for all compiled Android resources. `BinaryResourceParser` reads the raw byte stream from `resources.arsc`, traversing chunks via `ResChunkPullParser`, and constructs the hierarchical `ResTable`, `ResPackage`, and `ResPackageGroup` model.

### System-to-Code Mapping

Diagram: ARSC Parsing Pipeline to Code Entities
```mermaid
flowchart TD
    "resources.arsc["resources.arsc (binary file)"]" --> "BinaryResourceParser.parse()["BinaryResourceParser.parse()"]
    "BinaryResourceParser.parse()["BinaryResourceParser.parse()"]" --> "ResTable["ResTable (object model)"]"
    "ResTable["ResTable (object model)"]" --> "ResPackageGroup["ResPackageGroup"]"
    "ResPackageGroup["ResPackageGroup"]" --> "ResPackage["ResPackage"]"
    "ResPackage["ResPackage"]" --> "ResTypeSpec["ResTypeSpec"]"
    "ResPackage["ResPackage"]" --> "ResType["ResType"]"
```

Sources: [brut.apktool/apktool-lib/src/main/java/brut/androlib/res/decoder/BinaryResourceParser.java:133-157](), [brut.apktool/apktool-lib/src/main/java/brut/androlib/res/table/ResTable.java:36-58]()

## ARSC File Structure & Chunk Traversal

The ARSC file is structured as a sequence of binary chunks governed by `ResChunkHeader` and navigated using `ResChunkPullParser`. Each chunk contains a type, header size, and total chunk size.

- **`ResChunkPullParser`**: Iterates sequentially through chunks in the binary stream, validating headers and providing stream management helpers [brut.apktool/apktool-lib/src/main/java/brut/androlib/res/decoder/ResChunkPullParser.java:26-191]().
- **String Pools**: `ResStringPool` parses string blocks supporting both UTF-8 and UTF-16 encodings, handling global values as well as package-level type and key names [brut.apktool/apktool-lib/src/main/java/brut/androlib/res/data/ResStringPool.java:68-107](), [brut.apktool/apktool-lib/src/main/java/brut/androlib/res/table/ResTable.java:76-105]().

Sources: [brut.apktool/apktool-lib/src/main/java/brut/androlib/res/decoder/ResChunkPullParser.java:26-191](), [brut.apktool/apktool-lib/src/main/java/brut/androlib/res/data/ResStringPool.java:68-107]()

## Resource Table Object Model

The parsed resource table forms a structured hierarchy managed by `ResTable`, which coordinates package groups (`ResPackageGroup`) and individual package definitions (`ResPackage`).

- **`ResTable`**: Top-level entry point holding package groups and handling framework/library package reference resolution [brut.apktool/apktool-lib/src/main/java/brut/androlib/res/table/ResTable.java:36-58]().
- **`ResPackageGroup`**: Groups related packages together, facilitating multi-package resource resolution [brut.apktool/apktool-lib/src/main/java/brut/androlib/res/table/ResPackageGroup.java:29-42]().
- **`ResPackage`**: Represents a specific package namespace, containing type specifications (`ResTypeSpec`), configuration types (`ResType`), entry definitions, overlayables, and resource aliases [brut.apktool/apktool-lib/src/main/java/brut/androlib/res/table/ResPackage.java:31-53]().

For detailed coverage of resource values, see [Resource Value Types](#4.1.1). For identity packing, type specs, and configuration qualifiers, see [Resource Identity and Configuration Qualifiers](#4.1.2).

Sources: [brut.apktool/apktool-lib/src/main/java/brut.apktool/apktool-lib/src/main/java/brut/androlib/res/table/ResTable.java:36-58](), [brut.apktool/apktool-lib/src/main/java/brut/androlib/res/table/ResPackage.java:31-53]()

## Advanced ARSC Features

`BinaryResourceParser` and `ResPackage` support several advanced and modern ARSC features:
- **Sparse and Compact Entries**: Optimized resource entry layouts indicated by `TYPE_FLAG_SPARSE` (binary search over sparse entry IDs) and `ENTRY_FLAG_COMPACT` (direct inline type/value encoding) [brut.apktool/apktool-lib/src/main/java/brut/androlib/res/decoder/BinaryResourceParser.java:58-81]().
- **Overlayables**: Managed via `ResOverlayable` to define overlay policies for resource overriding [brut.apktool/apktool-lib/src/main/java/brut/androlib/res/table/ResPackage.java:38-50]().
- **Feature Flags**: Extracted via feature flag handling to support conditional resource evaluation [brut.apktool/apktool-lib/src/main/java/brut/androlib/res/decoder/BinaryResourceParser.java:78-81]().

Sources: [brut.apktool/apktool-lib/src/main/java/brut/androlib/res/decoder/BinaryResourceParser.java:58-81](), [brut.apktool/apktool-lib/src/main/java/brut/androlib/res/table/ResPackage.java:38-50]()

---

# Page: Resource Value Types

# Resource Value Types

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [brut.apktool/apktool-lib/src/main/java/brut/androlib/res/AaptInvoker.java](brut.apktool/apktool-lib/src/main/java/brut/androlib/res/AaptInvoker.java)
- [brut.apktool/apktool-lib/src/main/java/brut/androlib/res/data/ResChunkHeader.java](brut.apktool/apktool-lib/src/main/java/brut/androlib/res/data/ResChunkHeader.java)
- [brut.apktool/apktool-lib/src/main/java/brut/androlib/res/data/StyledString.java](brut.apktool/apktool-lib/src/main/java/brut/androlib/res/data/StyledString.java)
- [brut.apktool/apktool-lib/src/main/java/brut/androlib/res/table/ResEntry.java](brut.apktool/apktool-lib/src/main/java/brut/androlib/res/table/ResEntry.java)
- [brut.apktool/apktool-lib/src/main/java/brut/androlib/res/table/value/ResAttribute.java](brut.apktool/apktool-lib/src/main/java/brut/androlib/res/table/value/ResAttribute.java)
- [brut.apktool/apktool-lib/src/main/java/brut/androlib/res/table/value/ResBag.java](brut.apktool/apktool-lib/src/main/java/brut/androlib/res/table/value/ResBag.java)
- [brut.apktool/apktool-lib/src/main/java/brut/androlib/res/table/value/ResEnum.java](brut.apktool/apktool-lib/src/main/java/brut/androlib/res/table/value/ResEnum.java)
- [brut.apktool/apktool-lib/src/main/java/brut/androlib/res/table/value/ResFlags.java](brut.apktool/apktool-lib/src/main/java/brut/androlib/res/table/value/ResFlags.java)
- [brut.apktool/apktool-lib/src/main/java/brut/androlib/res/table/value/ResPlural.java](brut.apktool/apktool-lib/src/main/java/brut/androlib/res/table/value/ResPlural.java)
- [brut.apktool/apktool-lib/src/main/java/brut/androlib/res/table/value/ResPrimitive.java](brut.apktool/apktool-lib/src/main/java/brut/androlib/res/table/value/ResPrimitive.java)
- [brut.apktool/apktool-lib/src/main/java/brut/androlib/res/table/value/ResReference.java](brut.apktool/apktool-lib/src/main/java/brut/androlib/res/table/value/ResReference.java)
- [brut.apktool/apktool-lib/src/main/java/brut/androlib/res/table/value/ResString.java](brut.apktool/apktool-lib/src/main/java/brut/androlib/res/table/value/ResString.java)
- [brut.apktool/apktool-lib/src/main/java/brut/androlib/res/table/value/ResStyle.java](brut.apktool/apktool-lib/src/main/java/brut/androlib/res/table/value/ResStyle.java)
- [brut.apktool/apktool-lib/src/main/java/brut/androlib/res/table/value/ResValue.java](brut.apktool/apktool-lib/src/main/java/brut/androlib/res/table/value/ResValue.java)

</details>



This document details the internal representation and processing of resource values within Apktool's resource table package, specifically exploring the `brut.androlib.res.table.value` hierarchy (`ResValue`, `ResItem`, `ResBag`, `ResPrimitive`, `ResString`, `ResReference`, `ResFileReference`, `ResArray`, `ResStyle`, `ResAttribute`, `ResEnum`, `ResFlags`, `ResPlural`, `ResCustom`) and supporting data structures like `StyledString`.

## Core Hierarchy and Abstract Base Classes

All parsed resource values in Apktool's resource table extend from the abstract base class `ResValue`. Below it, values bifurcate into scalar items (`ResItem`) and composite collections (`ResBag`).

Diagram: Resource Value Hierarchy Mapping to Code Entities (`brut.androlib.res.table.value`)
```mermaid
classDiagram
    direction TB
    class ResValue["ResValue"]
    class ResItem["ResItem"]
    class ResBag["ResBag"]
    class ResPrimitive["ResPrimitive"]
    class ResString["ResString"]
    class ResReference["ResReference"]
    class ResFileReference["ResFileReference"]
    class ResCustom["ResCustom"]
    class ResArray["ResArray"]
    class ResStyle["ResStyle"]
    class ResAttribute["ResAttribute"]
    class ResEnum["ResEnum"]
    class ResFlags["ResFlags"]
    class ResPlural["ResPlural"]

    ResValue <|-- ResItem
    ResValue <|-- ResBag
    ResItem <|-- ResPrimitive
    ResItem <|-- ResString
    ResItem <|-- ResReference
    ResItem <|-- ResFileReference
    ResItem <|-- ResCustom
    ResBag <|-- ResArray
    ResBag <|-- ResStyle
    ResBag <|-- ResAttribute
    ResAttribute <|-- ResEnum
    ResAttribute <|-- ResFlags
    ResBag <|-- ResPlural
```

Sources: `brut.apktool/apktool-lib/src/main/java/brut/androlib/res/table/value/ResBag.java:23-77`

---

## Primitive and Scalar Value Types

Scalar values represent single-typed entries decoded directly from resource table chunks or resource maps.

### ResPrimitive
`ResPrimitive` represents raw primitive values such as integers, booleans, floating-point numbers, dimensions, fractions, and colors [brut.apktool/apktool-lib/src/main/java/brut/androlib/res/table/value/ResPrimitive.java:29-66]. It handles complex unit transformations—such as decoding Android's packed complex dimension/fraction representation into human-readable strings like `dp`, `sp`, `px`, or `%` [brut.apktool/apktool-lib/src/main/java/brut/androlib/res/table/value/ResPrimitive.java:73-127].

### ResString
`ResString` encapsulates string resource values [brut.apktool/apktool-lib/src/main/java/brut/androlib/res/table/value/ResString.java:28-41]. It provides serialization routines that check compatibility against resource type specs (`ResTypeSpec`) and handle escape encoding via `ResStringEncoder` [brut.apktool/apktool-lib/src/main/java/brut/androlib/res/table/value/ResString.java:44-81].

### ResReference, ResFileReference, and ResCustom
- `ResReference` stores pointers to other resources via a `ResPackage` and `ResId`, distinguishing between normal resource references (`@pkg:type/name`) and theme attribute references (`?pkg:type/name`) [brut.apktool/apktool-lib/src/main/java/brut/androlib/res/table/value/ResReference.java:32-49]. It includes dynamic resource ID remapping for shared libraries [brut.apktool/apktool-lib/src/main/java/brut/androlib/res/table/value/ResReference.java:81-88].
- `ResFileReference` points to external file assets (such as drawables and raw layouts) via string paths.
- `ResCustom` acts as a placeholder or custom value representation (such as dummy IDs injected during lazy resolution [brut.apktool/apktool-lib/src/main/java/brut/androlib/res/table/value/ResEnum.java:64-70]).

Sources: `brut.apktool/apktool-lib/src/main/java/brut/androlib/res/table/value/ResPrimitive.java:29-127`, `brut.apktool/apktool-lib/src/main/java/brut/androlib/res/table/value/ResString.java:28-81`, `brut.apktool/apktool-lib/src/main/java/brut/androlib/res/table/value/ResReference.java:32-88`, `brut.apktool/apktool-lib/src/main/java/brut/androlib/res/table/value/ResEnum.java:64-70`

---

## Complex Bag Value Types

Bags represent composite resources consisting of multiple sub-entries (such as style attributes, arrays, and plurals). The parsing routing logic is centralized in `ResBag.parse()` [brut.apktool/apktool-lib/src/main/java/brut/androlib/res/table/value/ResBag.java:32-47].

Diagram: Bag Routing Logic and Factory Methods (`brut.androlib.res.table.value.ResBag`)
```mermaid
graph TD
    A["RawItem[] rawItems"] --> B["ResBag.parse(String typeName, ResReference parent, RawItem[] rawItems)"]
    B -->|"typeName == array"| C["ResArray.parse(ResReference parent, RawItem[] rawItems)"]
    B -->|"typeName == attr / ^attr-private"| D["ResAttribute.parse(ResReference parent, RawItem[] rawItems)"]
    B -->|"typeName == plurals"| E["ResPlural.parse(ResReference parent, RawItem[] rawItems)"]
    B -->|"typeName == style"| F["ResStyle.parse(ResReference parent, RawItem[] rawItems)"]
    
    D -->|"Type Flag contains ATTR_TYPE_ENUM"| G["ResEnum"]
    D -->|"Type Flag contains ATTR_TYPE_FLAGS"| H["ResFlags"]
    D -->|"Standard Attribute"| I["ResAttribute"]
```

Sources: `brut.apktool/apktool-lib/src/main/java/brut/androlib/res/table/value/ResBag.java:32-47`, `brut.apktool/apktool-lib/src/main/java/brut/androlib/res/table/value/ResAttribute.java:78-131`

### ResArray and ResPlural
- `ResArray` parses homogeneous or heterogeneous lists of `ResItem` objects and infers array type wrappers (`string-array`, `integer-array`, or generic `array`) during values XML serialization [brut.apktool/apktool-lib/src/main/java/brut/androlib/res/table/value/ResArray.java:29-77].
- `ResPlural` manages quantity-based strings (`zero`, `one`, `few`, `many`, etc.) [brut.apktool/apktool-lib/src/main/java/brut/androlib/res/table/value/ResPlural.java:30-102].

### ResAttribute, ResEnum, and ResStyle
- `ResAttribute` defines custom attributes, tracking flags, minimum/maximum scalar bounds, and base formatting constraints (`ATTR_TYPE_REFERENCE`, `ATTR_TYPE_STRING`, etc.) [brut.apktool/apktool-lib/src/main/java/brut/androlib/res/table/value/ResAttribute.java:31-76].
- `ResEnum` extends `ResAttribute` to handle mutually exclusive named choice values mapping to integer codes [brut.apktool/apktool-lib/src/main/java/brut/androlib/res/table/value/ResEnum.java:32-43].
- `ResFlags` extends `ResAttribute` to handle bitmask combination flags, utilizing internal priority and bit-count sorting algorithms to reconstitute flag combinations [brut.apktool/apktool-lib/src/main/java/brut/androlib/res/table/value/ResFlags.java:33-45, 103-112].
- `ResStyle` encapsulates style definitions containing parent references and key-value pairs (`ResStyle.Item`) [brut.apktool/apktool-lib/src/main/java/brut/androlib/res/table/value/ResStyle.java:34-84].

Sources: `brut.apktool/apktool-lib/src/main/java/brut/androlib/res/table/value/ResArray.java:29-77`, `brut.apktool/apktool-lib/src/main/java/brut/androlib/res/table/value/ResAttribute.java:31-131`, `brut.apktool/apktool-lib/src/main/java/brut/androlib/res/table/value/ResEnum.java:32-43`, `brut.apktool/apktool-lib/src/main/java/brut/androlib/res/table/value/ResFlags.java:33-112`, `brut.apktool/apktool-lib/src/main/java/brut/androlib/res/table/value/ResPlural.java:30-102`, `brut.apktool/apktool-lib/src/main/java/brut/androlib/res/table/value/ResStyle.java:34-84`

---

## Supporting Types and Styled Strings

### StyledString
Located in package `brut.androlib.res.data`, `StyledString` implements Java's `CharSequence` interface to preserve HTML-like span formatting tags (`<b>`, `<i>`, `<font>`) embedded within compiled Android binary string pools [brut.apktool/apktool-lib/src/main/java/brut/androlib/res/data/StyledString.java:21-37]. Nested `Span` inner records track character offset boundaries (`mFirstChar`, `mLastChar`) and tag names [brut.apktool/apktool-lib/src/main/java/brut/androlib/res/data/StyledString.java:77-105].

### Symbol and Item Containers
- `ResAttribute.Symbol` pairs a name reference (`ResReference`) with a primitive integer value (`ResPrimitive`) for enums and bitflags [brut.apktool/apktool-lib/src/main/java/brut/androlib/res/table/value/ResAttribute.java:133-150].
- `ResStyle.Item` pairs an attribute key reference with a corresponding `ResItem` value inside style definitions [brut.apktool/apktool-lib/src/main/java/brut/androlib/res/table/value/ResStyle.java:62-79].

Sources: `brut.apktool/apktool-lib/src/main/java/brut/androlib/res/data/StyledString.java:21-105`, `brut.apktool/apktool-lib/src/main/java/brut/androlib/res/table/value/ResAttribute.java:133-150`, `brut.apktool/apktool-lib/src/main/java/brut/androlib/res/table/value/ResStyle.java:62-79`

---

# Page: Resource Identity and Configuration Qualifiers

# Resource Identity and Configuration Qualifiers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [brut.apktool/apktool-lib/src/main/java/brut/androlib/meta/ApkInfo.java](brut.apktool/apktool-lib/src/main/java/brut/androlib/meta/ApkInfo.java)
- [brut.apktool/apktool-lib/src/main/java/brut/androlib/meta/SdkInfo.java](brut.apktool/apktool-lib/src/main/java/brut/androlib/meta/SdkInfo.java)
- [brut.apktool/apktool-lib/src/main/java/brut/androlib/res/table/ResConfig.java](brut.apktool/apktool-lib/src/main/java/brut/androlib/res/table/ResConfig.java)
- [brut.apktool/apktool-lib/src/main/java/brut/androlib/res/table/ResEntrySpec.java](brut.apktool/apktool-lib/src/main/java/brut/androlib/res/table/ResEntrySpec.java)
- [brut.apktool/apktool-lib/src/main/java/brut/androlib/res/table/ResId.java](brut.apktool/apktool-lib/src/main/java/brut/androlib/res/table/ResId.java)
- [brut.apktool/apktool-lib/src/main/java/brut/androlib/res/table/ResOverlayable.java](brut.apktool/apktool-lib/src/main/java/brut/androlib/res/table/ResOverlayable.java)
- [brut.apktool/apktool-lib/src/main/java/brut/androlib/res/table/ResType.java](brut.apktool/apktool-lib/src/main/java/brut/androlib/res/table/ResType.java)
- [brut.apktool/apktool-lib/src/main/java/brut/androlib/res/table/ResTypeSpec.java](brut.apktool/apktool-lib/src/main/java/brut/androlib/res/table/ResTypeSpec.java)
- [brut.apktool/apktool-lib/src/main/java/brut/androlib/res/table/value/ResArray.java](brut.apktool/apktool-lib/src/main/java/brut/androlib/res/table/value/ResArray.java)
- [brut.apktool/apktool-lib/src/main/java/brut/androlib/res/table/value/ResCustom.java](brut.apktool/apktool-lib/src/main/java/brut/androlib/res/table/value/ResCustom.java)
- [brut.apktool/apktool-lib/src/main/java/brut/androlib/res/table/value/ResItem.java](brut.apktool/apktool-lib/src/main/java/brut/androlib/res/table/value/ResItem.java)
- [brut.apktool/apktool-lib/src/main/resources/prebuilt/android-framework.jar](brut.apktool/apktool-lib/src/main/resources/prebuilt/android-framework.jar)

</details>



This leaf page details the internal representation of Android resource identities, type definitions, entry specifications, overlayable resource policies, and configuration qualifiers within Apktool's resource processing subsystem. It covers bit-packed resource identifiers, validation rules for obfuscated or malicious inputs, policy-based overlay constraints, and device configuration parameters.

## ResId Packing and Bit Manipulation

Android resource identifiers (`ResId`) are 32-bit integers structured into three distinct bit-fields: a package ID (bits 24–31), a type ID (bits 16–23), and an entry ID (bits 0–15). Apktool encapsulates these values in the `ResId` class (`[brut.apktool/apktool-lib/src/main/java/brut/androlib/res/table/ResId.java:22-100]()`), which extends `Number` and implements `Comparable<ResId>` to support efficient caching and comparison.

The `ResId` class provides factory methods to instantiate identifiers from raw 32-bit integers or individual components, enforcing range assertions via `[brut.apktool/apktool-lib/src/main/java/brut/androlib/res/table/ResId.java:37-40]()`:

```java
public static ResId of(int pkgId, int typeId, int entryId) {
    assert (pkgId & 0xFF) == pkgId && (typeId & 0xFF) == typeId && (entryId & 0xFFFF) == entryId;
    return of((pkgId << 24) | (typeId << 16) | entryId);
}
```

To minimize memory overhead during large resource table parsing, `ResId` maintains a static cache map (`sCache`) that deduplicates instances (`[brut.apktool/apktool-lib/src/main/java/brut/androlib/res/table/ResId.java:25-35]()`). Component extraction is performed via unsigned bit-shifting:
* `pkgId()`: Shifts right by 24 bits and masks with `0xFF` (`[brut.apktool/apktool-lib/src/main/java/brut/androlib/res/table/ResId.java:42-44]()`).
* `typeId()`: Shifts right by 16 bits and masks with `0xFF` (`[brut.apktool/apktool-lib/src/main/java/brut/androlib/res/table/ResId.java:46-48]()`).
* `entryId()`: Masks with `0xFFFF` (`[brut.apktool/apktool-lib/src/main/java/brut/androlib/res/table/ResId.java:50-52]()`).

### Diagram: Resource Identity Code Mapping

```mermaid
graph TD
    subgraph "Natural Language Space"
        A["32-bit Resource ID"] --> B["Package ID (8-bit)"]
        A --> C["Type ID (8-bit)"]
        A --> D["Entry ID (16-bit)"]
    end

    subgraph "Code Entity Space"
        E["ResId.java"] --> F["ResId.of(int pkgId, int typeId, int entryId)"]
        F --> G["ResId.pkgId() >>> 24 & 0xFF"]
        F --> H["ResId.typeId() >>> 16 & 0xFF"]
        F --> I["ResId.entryId() & 0xFFFF"]
        F --> J["sCache (HashMap<Integer, ResId>)"]
    end

    B --> F
    C --> F
    D --> F
```
Sources: `brut.apktool/apktool-lib/src/main/java/brut/androlib/res/table/ResId.java`

---

## Resource Type Specifications and Types

Resource types in an APK are managed via `ResTypeSpec` (`[brut.apktool/apktool-lib/src/main/java/brut/androlib/res/table/ResTypeSpec.java:26-148]()`) and `ResType` (`[brut.apktool/apktool-lib/src/main/java/brut/androlib/res/table/ResType.java:23-85]()`). A `ResTypeSpec` represents the specification of a resource type within a package (e.g., `layout`, `string`, `drawable`), defining its ID, name, and whether it represents a bag structure (`[brut.apktool/apktool-lib/src/main/java/brut/androlib/res/table/ResTypeSpec.java:38-105]()`).

### Type Validation and Security

Because obfuscated or malicious APKs may contain invalid or malformed type names, `ResTypeSpec` validates type names against a strict whitelist via `isValidTypeName(String)` (`[brut.apktool/apktool-lib/src/main/java/brut/androlib/res/table/ResTypeSpec.java:50-80]()`). If a type name fails validation, Apktool falls back to a deterministic format: `invalid%02X` (`[brut.apktool/apktool-lib/src/main/java/brut/androlib/res/table/ResTypeSpec.java:47]`).

Standard type formats are mapped statically in `STANDARD_TYPE_FORMATS` to validate value compatibility through `isValueCompatible(ResItem)` (`[brut.apktool/apktool-lib/src/main/java/brut/androlib/res/table/ResTypeSpec.java:27-36, 107-122]()`).

`ResType` associates a `ResTypeSpec` with a specific device configuration (`ResConfig`) and an optional feature flag (`FeatureFlag`) (`[brut.apktool/apktool-lib/src/main/java/brut/androlib/res/table/ResType.java:23-33]()`).

Sources: `brut.apktool/apktool-lib/src/main/java/brut/androlib/res/table/ResTypeSpec.java`, `brut.apktool/apktool-lib/src/main/java/brut/androlib/res/table/ResType.java`

---

## Resource Entries and Entry Specifications

`ResEntrySpec` (`[brut.apktool/apktool-lib/src/main/java/brut/androlib/res/table/ResEntrySpec.java:19-103]()`) defines the specification of an individual resource entry within a `ResTypeSpec`, tracking its local entry ID, its computed `ResId`, and its name.

### Entry Name Sanitization

To prevent parsing errors during XML generation and source reconstruction, `ResEntrySpec` inspects entry names using `isValidEntryName(String)` (`[brut.apktool/apktool-lib/src/main/java/brut/androlib/res/table/ResEntrySpec.java:37-55]()`). Entry names must:
1. Not be empty (`[brut.apktool/apktool-lib/src/main/java/brut/androlib/res/table/ResEntrySpec.java:39-42]()`).
2. Start with a valid Java identifier start character (`[brut.apktool/apktool-lib/src/main/java/brut/androlib/res/table/ResEntrySpec.java:44-46]()`).
3. Contain only valid Java identifier parts, periods (`.`), or hyphens (`-`) (`[brut.apktool/apktool-lib/src/main/java/brut/androlib/res/table/ResEntrySpec.java:48-53]()`).

If an entry name violates these constraints (e.g., due to obfuscation or empty strings in the key string pool), Apktool prefixes the entry with `RENAMED_PREFIX` followed by its `ResId` (`[brut.apktool/apktool-lib/src/main/java/brut/androlib/res/table/ResEntrySpec.java:34]()`).

Sources: `brut.apktool/apktool-lib/src/main/java/brut/androlib/res/table/ResEntrySpec.java`

---

## Overlayable Resources

Android runtime resource overlay (RRO) configurations are modeled by `ResOverlayable` (`[brut.apktool/apktool-lib/src/main/java/brut/androlib/res/table/ResOverlayable.java:28-213]()`). It groups resource entries into security policies that dictate which system or vendor partitions are permitted to overlay specific resources.

### Policy Flags and Serialization

`ResOverlayable` supports bitwise policy flags such as `FLAG_PUBLIC`, `FLAG_SYSTEM_PARTITION`, `FLAG_VENDOR_PARTITION`, `FLAG_SIGNATURE`, and `FLAG_ACTOR_SIGNATURE` (`[brut.apktool/apktool-lib/src/main/java/brut/androlib/res/table/ResOverlayable.java:31-48]()`). 

During resource decoding, policies are serialized into `<overlayable>` XML structures via `serializeToXml(XmlSerializer)` (`[brut.apktool/apktool-lib/src/main/java/brut/androlib/res/table/ResOverlayable.java:79-111]()`). Entries referenced by `ResId` arrays within each policy are resolved back to their corresponding `ResEntrySpec` objects using `mPackage.getEntrySpec(...)` (`[brut.apktool/apktool-lib/src/main/java/brut/androlib/res/table/ResOverlayable.java:132-162]()`).

Sources: `brut.apktool/apktool-lib/src/main/java/brut/androlib/res/table/ResOverlayable.java`

---

## Configuration Qualifiers and SDK Version Parsing

Device configurations are represented by `ResConfig` (`[brut.apktool/apktool-lib/src/main/java/brut/androlib/res/table/ResConfig.java:22-711]()`), which mirrors the Android `ResTable_config` structure. It defines constants for device metrics including screen orientation, touchscreens, densities (`DENSITY_LOW`, `DENSITY_MEDIUM`, `DENSITY_HIGH`, `DENSITY_XHIGH`, `DENSITY_XXHIGH`, `DENSITY_XXXHIGH`), keyboard types, navigation modes, UI mode types (including MIUI extensions like `UI_MODE_TYPE_GODZILLAUI`), and SDK version thresholds (`[brut.apktool/apktool-lib/src/main/java/brut/androlib/res/table/ResConfig.java:22-148]()`).

### SDK Version Resolution

SDK version parsing is handled by `SdkInfo.toSdkVersionInt(String)` (`[brut.apktool/apktool-lib/src/main/java/brut/androlib/meta/SdkInfo.java:149-194]()`). This function translates standard Android SDK level strings and codenames into integer constants:
* Codenames like `"Base"`, `"Cupcake"`, `"Froyo"`, `"Gingerbread"`, `"Honeycomb"`, `"IceCreamSandwich"`, `"JellyBean"`, `"KitKat"`, `"Lollipop"`, `"Marshmallow"`, `"Nougat"`, `"O"`, `"P"`, `"Q"`, `"R"`, `"S"`, `"Tiramisu"`, `"UpsideDownCake"`, `"VanillaIceCream"`, and `"Baklava"` map to their respective version integers (`[brut.apktool/apktool-lib/src/main/java/brut/androlib/meta/SdkInfo.java:169-194]()`).
* Development indicators like `"SDK_CUR_DEVELOPMENT"` map to `SdkInfo.SDK_CUR_DEVELOPMENT` (10,000) (`[brut.apktool/apktool-lib/src/main/java/brut/androlib/meta/SdkInfo.java:63]()`).
* Numeric strings are parsed via `Long.parseLong` with bounds checking (`[brut.apktool/apktool-lib/src/main/java/brut/androlib/meta/SdkInfo.java:155-167]()`).

### Diagram: Configuration and Overlay Architecture

```mermaid
graph TD
    subgraph "Natural Language Space"
        N1["Device Configuration (Locale, Density, SDK)"] --> N2["Runtime Overlay Policy"]
        N3["SDK Codenames (Tiramisu, UpsideDownCake)"] --> N4["Target SDK Version Bounds"]
    end

    subgraph "Code Entity Space"
        E1["ResConfig.java"] --> E2["Density & UI Mode Constants"]
        E3["SdkInfo.java"] --> E4["toSdkVersionInt(String)"]
        E5["ResOverlayable.java"] --> E6["Policy Flags & serializeToXml()"]
    end

    N1 --> E1
    N2 --> E5
    N3 --> E4
    N4 --> E3
```
Sources: `brut.apktool/apktool-lib/src/main/java/brut/androlib/res/table/ResConfig.java`, `brut.apktool/apktool-lib/src/main/java/brut/androlib/meta/SdkInfo.java`, `brut.apktool/apktool-lib/src/main/java/brut/androlib/res/table/ResOverlayable.java`

---

# Page: XML Resource Handling

# XML Resource Handling

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [brut.apktool/apktool-cli/proguard-rules.pro](brut.apktool/apktool-cli/proguard-rules.pro)
- [brut.apktool/apktool-lib/src/main/java/brut/androlib/meta/ResourcesInfo.java](brut.apktool/apktool-lib/src/main/java/brut/androlib/meta/ResourcesInfo.java)
- [brut.apktool/apktool-lib/src/main/java/brut/androlib/meta/UsesFramework.java](brut.apktool/apktool-lib/src/main/java/brut/androlib/meta/UsesFramework.java)
- [brut.apktool/apktool-lib/src/main/java/brut/androlib/meta/VersionInfo.java](brut.apktool/apktool-lib/src/main/java/brut/androlib/meta/VersionInfo.java)
- [brut.apktool/apktool-lib/src/main/java/brut/androlib/res/data/FeatureFlag.java](brut.apktool/apktool-lib/src/main/java/brut/androlib/res/data/FeatureFlag.java)
- [brut.apktool/apktool-lib/src/main/java/brut/androlib/res/decoder/BinaryXmlResourceParser.java](brut.apktool/apktool-lib/src/main/java/brut/androlib/res/decoder/BinaryXmlResourceParser.java)
- [brut.apktool/apktool-lib/src/main/java/brut/androlib/res/decoder/ManifestPullEventHandler.java](brut.apktool/apktool-lib/src/main/java/brut/androlib/res/decoder/ManifestPullEventHandler.java)
- [brut.apktool/apktool-lib/src/main/java/brut/androlib/res/decoder/ResXmlPullEventHandler.java](brut.apktool/apktool-lib/src/main/java/brut/androlib/res/decoder/ResXmlPullEventHandler.java)
- [brut.apktool/apktool-lib/src/main/java/brut/androlib/res/decoder/ResXmlPullStreamDecoder.java](brut.apktool/apktool-lib/src/main/java/brut/androlib/res/decoder/ResXmlPullStreamDecoder.java)
- [brut.apktool/apktool-lib/src/main/java/brut/androlib/res/xml/ResXmlSerializer.java](brut.apktool/apktool-lib/src/main/java/brut/androlib/res/xml/ResXmlSerializer.java)
- [brut.j.xml/src/main/java/brut/xml/XmlUtils.java](brut.j.xml/src/main/java/brut/xml/XmlUtils.java)
- [brut.j.xml/src/main/java/brut/xmlpull/XmlPullUtils.java](brut.j.xml/src/main/java/brut/xmlpull/XmlPullUtils.java)
- [gradle/libs.versions.toml](gradle/libs.versions.toml)

</details>



This document describes the XML resource handling subsystem in Apktool. It covers the utilities and processes involved in parsing, encoding, escaping, patching, and transforming Android XML resources during APK decode and build operations. The focus is on the classes and methods that operate on XML data, including binary-to-text transformation, string encoding, event handling, and DOM-based utilities.

---

## Purpose and Scope

This page documents:
- The core XML processing utilities: `XmlPullUtils`, `XmlUtils`, and `ResXmlUtils`.
- The mechanism for transforming Android's binary XML into human-readable XML via `BinaryXmlResourceParser` and `ResXmlPullStreamDecoder`.
- Custom serialization and formatting via `ResXmlSerializer`.
- String encoding, escaping, and attribute processing.
- Stream event handlers, including `ResXmlPullEventHandler`, `ManifestPullEventHandler`, and `SimpleXmlPullEventHandler`.

Sources:
- [brut.apktool/apktool-lib/src/main/java/brut/androlib/res/decoder/BinaryXmlResourceParser.java:38-131]()
- [brut.j.xml/src/main/java/brut/xmlpull/XmlPullUtils.java:25-121]()

---

## System Overview

Android APKs contain resources in both binary and text XML formats. Apktool must decode binary XML files (such as layouts and manifests) into readable text XML, apply transformations, handle event interception during stream copying, and re-encode or escape values correctly.

### Diagram: XML Processing Entities and Data Flow

This diagram bridges natural language concepts to concrete code entities across `brut.androlib.res.decoder`, `brut.androlib.res.xml`, and `brut.xmlpull`.

```mermaid
flowchart TD
subgraph "brut.androlib.res.decoder"
    BinaryXmlResourceParser["BinaryXmlResourceParser"]
    ResXmlPullStreamDecoder["ResXmlPullStreamDecoder"]
    ManifestPullEventHandler["ManifestPullEventHandler"]
    ResXmlPullEventHandler["ResXmlPullEventHandler"]
end

subgraph "brut.androlib.res.xml"
    ResXmlSerializer["ResXmlSerializer"]
end

subgraph "brut.xmlpull"
    XmlPullUtils["XmlPullUtils"]
    SimpleXmlPullEventHandler["SimpleXmlPullEventHandler"]
end

subgraph "brut.xml"
    XmlUtils["XmlUtils"]
end

BinaryXmlResourceParser -->|"implements XmlPullParser"| ResXmlPullStreamDecoder
ResXmlPullStreamDecoder -->|"invokes copy()"| XmlPullUtils
XmlPullUtils -->|"triggers onEvent()"| ManifestPullEventHandler
ManifestPullEventHandler -->|"extends"| ResXmlPullEventHandler
XmlPullUtils -->|"defaults to"| SimpleXmlPullEventHandler
XmlPullUtils -->|"writes events to"| ResXmlSerializer
XmlUtils -->|"manages DOM"| W3CDom["org.w3c.dom.Document"]
```
Sources:
- [brut.apktool/apktool-lib/src/main/java/brut/androlib/res/decoder/BinaryXmlResourceParser.java:38-38]()
- [brut.apktool/apktool-lib/src/main/java/brut/androlib/res/decoder/ResXmlPullStreamDecoder.java:29-33]()
- [brut.apktool/apktool-lib/src/main/java/brut/androlib/res/decoder/ManifestPullEventHandler.java:25-34]()
- [brut.apktool/apktool-lib/src/main/java/brut/androlib/res/xml/ResXmlSerializer.java:31-31]()
- [brut.j.xml/src/main/java/brut/xmlpull/XmlPullUtils.java:25-44]()
- [brut.j.xml/src/main/java/brut/xml/XmlUtils.java:52-52]()

---

## Binary-to-Text XML Transformation

The transformation of binary XML (`.xml` files inside APKs) to human-readable text XML is handled by a streaming pipeline.

### BinaryXmlResourceParser
`BinaryXmlResourceParser` implements the `XmlPullParser` interface to provide a streaming view of binary Android XML data [brut.apktool/apktool-lib/src/main/java/brut/androlib/res/decoder/BinaryXmlResourceParser.java:38-38](). It parses chunk headers such as `RES_XML_TYPE`, initializes internal string pools (`ResStringPool`), and tracks scopes via `NamespaceStack` [brut.apktool/apktool-lib/src/main/java/brut/androlib/res/decoder/BinaryXmlResourceParser.java:45-70]().

### XmlPullUtils and Event Interception
`XmlPullUtils` provides low-level utility methods to copy events from an `XmlPullParser` to an `XmlSerializer` [brut.j.xml/src/main/java/brut/xmlpull/XmlPullUtils.java:33-40](). It supports an `XmlPullEventHandler` interface allowing custom hooks to inspect or alter parsing flow [brut.j.xml/src/main/java/brut/xmlpull/XmlPullUtils.java:37-44](). If no handler is provided, it defaults to `SimpleXmlPullEventHandler` [brut.j.xml/src/main/java/brut/xmlpull/XmlPullUtils.java:42-44](). During iteration, it handles namespace prefix normalization, attributes, tags, text, CDATA, comments, and entity references [brut.j.xml/src/main/java/brut/xmlpull/XmlPullUtils.java:52-120]().

### ResXmlPullStreamDecoder
`ResXmlPullStreamDecoder` orchestrates the conversion by configuring `BinaryXmlResourceParser` with an input stream and `ResXmlSerializer` with an output stream, then invoking `XmlPullUtils.copy()` with an optional event handler [brut.apktool/apktool-lib/src/main/java/brut/androlib/res/decoder/ResXmlPullStreamDecoder.java:29-57](). Parser errors are caught and handled accordingly.

Sources:
- [brut.apktool/apktool-lib/src/main/java/brut/androlib/res/decoder/BinaryXmlResourceParser.java:38-131]()
- [brut.j.xml/src/main/java/brut/xmlpull/XmlPullUtils.java:25-121]()
- [brut.apktool/apktool-lib/src/main/java/brut/androlib/res/decoder/ResXmlPullStreamDecoder.java:29-57]()

---

## XML Serialization and Encoding

### ResXmlSerializer
`ResXmlSerializer` implements `XmlSerializer` to generate well-formed, indented text XML [brut.apktool/apktool-lib/src/main/java/brut/androlib/res/xml/ResXmlSerializer.java:31-31](). It manages namespace prefix stacks, generates standard XML prolog headers, and handles pretty-print indentation for element trees.

Sources:
- [brut.apktool/apktool-lib/src/main/java/brut/androlib/res/xml/ResXmlSerializer.java:31-225]()

---

## Event Handlers: ManifestPullEventHandler, ResXmlPullEventHandler, and SimpleXmlPullEventHandler

Event handlers implement the `XmlPullEventHandler` interface to intercept events during `XmlPullUtils.copy()` [brut.j.xml/src/main/java/brut/xmlpull/XmlPullUtils.java:37-67]().

### SimpleXmlPullEventHandler
`SimpleXmlPullEventHandler` acts as the default passthrough handler when no custom transformation is required, returning `false` on event callbacks to let standard copying proceed.

### ResXmlPullEventHandler
`ResXmlPullEventHandler` serves as a base event handler that interacts with `ApkInfo` metadata during streaming operations [brut.apktool/apktool-lib/src/main/java/brut/androlib/res/decoder/ResXmlPullEventHandler.java:26-43]().

### ManifestPullEventHandler
`ManifestPullEventHandler` extends `ResXmlPullEventHandler` to specialize in parsing `AndroidManifest.xml` files during decoding [brut.apktool/apktool-lib/src/main/java/brut/androlib/res/decoder/ManifestPullEventHandler.java:25-31]().
- **Manifest Root Inspection**: At depth 1 on the `<manifest>` start tag, it extracts package names, version codes, and version names into `ResourcesInfo` and `VersionInfo` objects [brut.apktool/apktool-lib/src/main/java/brut/androlib/res/decoder/ManifestPullEventHandler.java:64-92]().
- **SDK Info Parsing**: At depth 2 on the `<uses-sdk>` tag, it extracts `minSdkVersion`, `targetSdkVersion`, and `maxSdkVersion` into `SdkInfo` [brut.apktool/apktool-lib/src/main/java/brut/androlib/res/decoder/ManifestPullEventHandler.java:35-58]().
- **Conditional Suppression**: It can optionally hide SDK info tags depending on analysis mode [brut.apktool/apktool-lib/src/main/java/brut/androlib/res/decoder/ManifestPullEventHandler.java:54-57]().

Sources:
- [brut.j.xml/src/main/java/brut/xmlpull/XmlPullUtils.java:37-67]()
- [brut.apktool/apktool-lib/src/main/java/brut/androlib/res/decoder/ResXmlPullEventHandler.java:26-43]()
- [brut.apktool/apktool-lib/src/main/java/brut/androlib/res/decoder/ManifestPullEventHandler.java:25-93]()

---

## DOM Utilities and Security (`brut.j.xml`)

`brut.j.xml` provides general-purpose XML tooling built around standard W3C DOM and SAX parsers [brut.j.xml/src/main/java/brut/xml/XmlUtils.java:20-54]().

### XmlUtils
`XmlUtils` provides robust document loading, parsing, and XPath evaluation utilities configured securely by default [brut.j.xml/src/main/java/brut/xml/XmlUtils.java:55-164]().
- **Security Features**: Disallows DOCTYPE declarations (`FEATURE_DISALLOW_DOCTYPE_DECL`) and external DTD loading to prevent XML External Entity (XXE) vulnerabilities [brut.j.xml/src/main/java/brut/xml/XmlUtils.java:62-76]().
- **Document Methods**: Offers `newDocument()`, `parseDocument()`, `loadDocument()`, and `saveDocument()` for reading and writing XML DOM trees [brut.j.xml/src/main/java/brut/xml/XmlUtils.java:85-133]().
- **XPath Evaluation**: Evaluates XPath expressions against `Document` instances with built-in namespace context resolution.

### Diagram: DOM-Based Document Processing

```mermaid
flowchart LR
FileSource["XML File"] --> LoadDoc["XmlUtils.loadDocument()"]
LoadDoc --> DomDoc["org.w3c.dom.Document"]
DomDoc --> XPathEval["XmlUtils.evaluateXPath()"]
DomDoc --> SaveDoc["XmlUtils.saveDocument()"]
SaveDoc --> FileTarget["Output XML File"]
```
Sources:
- [brut.j.xml/src/main/java/brut/xml/XmlUtils.java:52-164]()

---

## Summary of Key Classes

| Class / Interface | Package | Primary Responsibility |
| --- | --- | --- |
| `BinaryXmlResourceParser` | `brut.androlib.res.decoder` | Implements `XmlPullParser` for binary Android XML (`.xml`) files [brut.apktool/apktool-lib/src/main/java/brut/androlib/res/decoder/BinaryXmlResourceParser.java:38](). |
| `ResXmlPullStreamDecoder` | `brut.androlib.res.decoder` | Decodes binary XML streams into human-readable text XML [brut.apktool/apktool-lib/src/main/java/brut/androlib/res/decoder/ResXmlPullStreamDecoder.java:29](). |
| `ManifestPullEventHandler` | `brut.androlib.res.decoder` | Intercepts parser events to extract package, version, and SDK metadata [brut.apktool/apktool-lib/src/main/java/brut/androlib/res/decoder/ManifestPullEventHandler.java:25](). |
| `XmlPullUtils` | `brut.xmlpull` | High-performance copying of XML events between parser and serializer with `XmlPullEventHandler` support [brut.j.xml/src/main/java/brut/xmlpull/XmlPullUtils.java:33](). |
| `SimpleXmlPullEventHandler` | `brut.xmlpull` | Default passthrough event handler for XML event copying [brut.j.xml/src/main/java/brut/xmlpull/XmlPullUtils.java:42](). |
| `ResXmlSerializer` | `brut.androlib.res.xml` | Custom `XmlSerializer` implementation for formatting decoded XML [brut.apktool/apktool-lib/src/main/java/brut/androlib/res/xml/ResXmlSerializer.java:31](). |
| `XmlUtils` | `brut.xml` | Secure W3C DOM parsing, document serialization, and XPath evaluation [brut.j.xml/src/main/java/brut/xml/XmlUtils.java:52](). |

Sources:
- [brut.apktool/apktool-lib/src/main/java/brut/androlib/res/decoder/BinaryXmlResourceParser.java:38-131]()
- [brut.apktool/apktool-lib/src/main/java/brut/androlib/res/decoder/ResXmlPullStreamDecoder.java:29-57]()
- [brut.apktool/apktool-lib/src/main/java/brut/androlib/res/decoder/ManifestPullEventHandler.java:25-93]()
- [brut.j.xml/src/main/java/brut/xmlpull/XmlPullUtils.java:33-120]()
- [brut.apktool/apktool-lib/src/main/java/brut/androlib/res/xml/ResXmlSerializer.java:31-225]()
- [brut.j.xml/src/main/java/brut/xml/XmlUtils.java:52-164]()

---

# Page: Resource File Decoding

# Resource File Decoding

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [brut.apktool/apktool-lib/src/main/java/brut/androlib/exceptions/InFileNotFoundException.java](brut.apktool/apktool-lib/src/main/java/brut/androlib/exceptions/InFileNotFoundException.java)
- [brut.apktool/apktool-lib/src/main/java/brut/androlib/exceptions/OutDirExistsException.java](brut.apktool/apktool-lib/src/main/java/brut/androlib/exceptions/OutDirExistsException.java)
- [brut.apktool/apktool-lib/src/main/java/brut/androlib/exceptions/UndefinedResObjectException.java](brut.apktool/apktool-lib/src/main/java/brut/androlib/exceptions/UndefinedResObjectException.java)
- [brut.apktool/apktool-lib/src/main/java/brut/androlib/res/data/LayoutBounds.java](brut.apktool/apktool-lib/src/main/java/brut/androlib/res/data/LayoutBounds.java)
- [brut.apktool/apktool-lib/src/main/java/brut/androlib/res/data/NinePatchData.java](brut.apktool/apktool-lib/src/main/java/brut/androlib/res/data/NinePatchData.java)
- [brut.apktool/apktool-lib/src/main/java/brut/androlib/res/decoder/ResFileDecoder.java](brut.apktool/apktool-lib/src/main/java/brut/androlib/res/decoder/ResFileDecoder.java)
- [brut.apktool/apktool-lib/src/main/java/brut/androlib/res/decoder/ResRawStreamDecoder.java](brut.apktool/apktool-lib/src/main/java/brut/androlib/res/decoder/ResRawStreamDecoder.java)

</details>



## Purpose and Scope

This page documents how Apktool decodes individual resource files during APK decompilation. Resource file decoding transforms binary resource files (XML layouts, 9-patch PNGs, etc.) into human-readable formats that can be edited and rebuilt. This process is distinct from resource table decoding (see [Android Resource Table (ARSC)](4.1)) which handles `resources.arsc` parsing, and from XML processing utilities (see [XML Resource Handling](4.2)) which provide low-level XML transformation capabilities.

The file decoding system is implemented primarily in `ResFileDecoder` and operates on individual `ResEntry` objects that represent file references in the resource table.

Sources: [brut.apktool/apktool-lib/src/main/java/brut/androlib/res/decoder/ResFileDecoder.java:39-135]()

## Architecture Overview

### File Decoding Workflow

```mermaid
graph TB
    ResEntry["ResEntry<br/>(resource table entry)"]
    ResFileDecoder["ResFileDecoder<br/>decode()"]
    TypeDetection["Type Detection<br/>Extension-based"]
    DecoderMap["Map&lt;Type, ResStreamDecoder&gt;<br/>Decoder registry"]
    
    TypeUnknown["Type.UNKNOWN"]
    TypeXML["Type.BINARY_XML"]
    Type9Patch["Type.PNG_9PATCH"]
    
    RawDecoder["ResRawStreamDecoder<br/>Copy as-is"]
    XMLDecoder["ResXmlPullStreamDecoder<br/>Binary→Text XML"]
    PatchDecoder["ResNinePatchStreamDecoder<br/>Extract 9-patch data"]
    
    OutputFile["Output File<br/>(human-readable)"]
    Fallback["Fallback Handler<br/>Replace with NULL value"]
    
    ResEntry --> ResFileDecoder
    ResFileDecoder --> TypeDetection
    TypeDetection --> DecoderMap
    
    DecoderMap --> TypeUnknown
    DecoderMap --> TypeXML
    DecoderMap --> Type9Patch
    
    TypeUnknown --> RawDecoder
    TypeXML --> XMLDecoder
    Type9Patch --> PatchDecoder
    
    RawDecoder --> OutputFile
    XMLDecoder --> OutputFile
    PatchDecoder --> OutputFile
    XMLDecoder -.failure.-> RawDecoder
    PatchDecoder -.failure.-> RawDecoder
    RawDecoder -.failure.-> Fallback
```

Sources: [brut.apktool/apktool-lib/src/main/java/brut/androlib/res/decoder/ResFileDecoder.java:39-50](), [brut.apktool/apktool-lib/src/main/java/brut/androlib/res/decoder/ResFileDecoder.java:72-134]()

The file decoding system uses a type-based routing architecture. Each file is classified into one of three types (`UNKNOWN`, `BINARY_XML`, `PNG_9PATCH`), then dispatched to the appropriate `ResStreamDecoder` implementation. Failed decoding attempts gracefully fall back to simpler decoders.

Sources: [brut.apktool/apktool-lib/src/main/java/brut/androlib/res/decoder/ResFileDecoder.java:39-50](), [brut.apktool/apktool-lib/src/main/java/brut/androlib/res/decoder/ResFileDecoder.java:72-134]()

## ResFileDecoder Class Structure

### Core Components

| Component | Type | Purpose |
|-----------|------|---------|
| `Type` enum | Enumeration | Defines file type categories: `UNKNOWN`, `BINARY_XML`, `PNG_9PATCH` [brut.apktool/apktool-lib/src/main/java/brut/androlib/res/decoder/ResFileDecoder.java:41]() |
| `mDecoders` | `Map<Type, ResStreamDecoder>` | Registry mapping file types to decoder implementations [brut.apktool/apktool-lib/src/main/java/brut/androlib/res/decoder/ResFileDecoder.java:44]() |
| `decode(ResEntry, ...)` | Method | Main entry point for decoding a single resource file [brut.apktool/apktool-lib/src/main/java/brut/androlib/res/decoder/ResFileDecoder.java:51-110]() |
| `decode(Type, ...)` | Private method | Internal decoder dispatch and stream management [brut.apktool/apktool-lib/src/main/java/brut/androlib/res/decoder/ResFileDecoder.java:112-134]() |

Sources: [brut.apktool/apktool-lib/src/main/java/brut/androlib/res/decoder/ResFileDecoder.java:38-50]()

### ResStreamDecoder Routing and Implementations

```mermaid
graph LR
    Interface["&lt;&lt;interface&gt;&gt;<br/>ResStreamDecoder<br/>decode(InputStream, OutputStream)"]
    
    Raw["ResRawStreamDecoder<br/>Direct copy via ByteStreams"]
    XML["ResXmlPullStreamDecoder<br/>Binary XML→Text"]
    NinePatch["ResNinePatchStreamDecoder<br/>9-patch extraction"]
    
    Interface -.implements.-> Raw
    Interface -.implements.-> XML
    Interface -.implements.-> NinePatch
```

Sources: [brut.apktool/apktool-lib/src/main/java/brut/androlib/res/decoder/ResRawStreamDecoder.java:26-36]()

Apktool provides several `ResStreamDecoder` implementations, such as `ResRawStreamDecoder` which utilizes Google Guava's `ByteStreams.copy` to transfer data streams directly [brut.apktool/apktool-lib/src/main/java/brut/androlib/res/decoder/ResRawStreamDecoder.java:26-36]().

Sources: [brut.apktool/apktool-lib/src/main/java/brut/androlib/res/decoder/ResRawStreamDecoder.java:26-36]()

## File Type Detection Logic

### Extension-Based Classification

```mermaid
flowchart TD
    Start["Input: ResEntry with<br/>ResFileReference value"]
    GetPath["Extract file path<br/>from ResFileReference"]
    
    CheckExists{"File exists<br/>in input APK?"}
    ToStringValue["Convert to ResString<br/>Fall back to string value"]
    
    GetExt["Extract file extension"]
    Special9Patch{"Extension ends with<br/>'.9.png'?"}
    Set9PatchExt["Set ext = '9.png'"]
    NormalExt["Get extension via<br/>IOUtils.getFileExtension()"]
    
    CheckRaw{"Entry type name is<br/>'raw'?"}
    SetUnknown1["Set type = UNKNOWN"]
    
    CheckEmpty{"Extension<br/>is empty?"}
    SetUnknown2["Set type = UNKNOWN"]
    
    MatchExt{"Extension matches<br/>xml/xsd?"}
    SetXML["Set type = BINARY_XML"]
    
    Match9Patch{"Extension is<br/>'9.png'?"}
    Set9Patch["Set type = PNG_9PATCH"]
    SetUnknown3["Set type = UNKNOWN"]
    
    Start --> GetPath
    GetPath --> CheckExists
    CheckExists -->|No| ToStringValue
    CheckExists -->|Yes| GetExt
    
    GetExt --> Special9Patch
    Special9Patch -->|Yes| Set9PatchExt
    Special9Patch -->|No| NormalExt
    
    Set9PatchExt --> CheckRaw
    NormalExt --> CheckRaw
    
    CheckRaw -->|Yes| SetUnknown1
    CheckRaw -->|No| CheckEmpty
    
    CheckEmpty -->|Yes| SetUnknown2
    CheckEmpty -->|No| MatchExt
    
    MatchExt -->|Yes| SetXML
    MatchExt -->|No| Match9Patch
    
    Match9Patch -->|Yes| Set9Patch
    Match9Patch -->|No| SetUnknown3
```

Sources: [brut.apktool/apktool-lib/src/main/java/brut/androlib/res/decoder/ResFileDecoder.java:51-77]()

Type detection uses file extensions with special handling:
- **9-patch PNGs**: Detected by checking if the filename ends with `.9.png` [brut.apktool/apktool-lib/src/main/java/brut/androlib/res/decoder/ResFileDecoder.java:62]().
- **XML files**: `.xml` and `.xsd` extensions trigger binary XML decoding [brut.apktool/apktool-lib/src/main/java/brut/androlib/res/decoder/ResFileDecoder.java:68-72]().
- **Raw resources**: Files where the entry type name equals `"raw"` are treated as `UNKNOWN` [brut.apktool/apktool-lib/src/main/java/brut/androlib/res/decoder/ResFileDecoder.java:67]().
- **Missing extensions**: Empty extensions are treated as `UNKNOWN` [brut.apktool/apktool-lib/src/main/java/brut/androlib/res/decoder/ResFileDecoder.java:67]().

Sources: [brut.apktool/apktool-lib/src/main/java/brut/androlib/res/decoder/ResFileDecoder.java:51-77]()

## Path Generation and Mapping

### Output Path Construction

The decoder generates output paths based on resource metadata rather than using input file paths directly, ensuring a normalized output directory layout:

```mermaid
graph LR
    Entry["ResEntry<br/>type='drawable'<br/>config='-hdpi'<br/>name='icon'"]
    
    TypeName["getType().getName()<br/>'drawable'"]
    Qualifiers["getType().getConfig().toQualifiers()<br/>'-hdpi'"]
    Name["getName()<br/>'icon'"]
    Extension["File Extension<br/>'.png'"]
    
    Concat["String concatenation"]
    Result["Output path:<br/>'res/drawable-hdpi/icon.png'"]
    
    Entry --> TypeName
    Entry --> Qualifiers
    Entry --> Name
    Entry --> Extension
    
    TypeName --> Concat
    Qualifiers --> Concat
    Name --> Concat
    Extension --> Concat
    
    Concat --> Result
```

Sources: [brut.apktool/apktool-lib/src/main/java/brut/androlib/res/decoder/ResFileDecoder.java:80-81]()

The output path formula is: `res/{typeName}{qualifiers}/{entryName}.{extension}` [brut.apktool/apktool-lib/src/main/java/brut/androlib/res/decoder/ResFileDecoder.java:80-81]().

Sources: [brut.apktool/apktool-lib/src/main/java/brut/androlib/res/decoder/ResFileDecoder.java:80-81]()

### File Path Mapping

When input and output paths differ, the mapping is recorded in `resFileMap` for later use during rebuilding [brut.apktool/apktool-lib/src/main/java/brut/androlib/res/decoder/ResFileDecoder.java:84]().

Sources: [brut.apktool/apktool-lib/src/main/java/brut/androlib/res/decoder/ResFileDecoder.java:84]()

## Nine-Patch Decoding and Data Structures

The 9-patch decoding subsystem extracts internal chunk structures from compiled 9-patch PNGs.

### Core Data Structures

- **`NinePatchData`**: Represents 9-patch stretch regions and padding values. It defines magic constant `MAGIC = 0x6E705463` (`npTc`) and `COLOR_TICK = 0xFF000000` [brut.apktool/apktool-lib/src/main/java/brut/androlib/res/data/NinePatchData.java:23-26](). The `read(BinaryDataInputStream in)` method parses division arrays and padding bounds [brut.apktool/apktool-lib/src/main/java/brut/androlib/res/data/NinePatchData.java:40-56]().
- **`LayoutBounds`**: Represents layout bounds data chunks. It defines magic constant `MAGIC = 0x6E704C62` (`npLb`) and `COLOR_TICK = 0xFFFF0000` [brut.apktool/apktool-lib/src/main/java/brut/androlib/res/data/LayoutBounds.java:23-25](). The `read(BinaryDataInputStream in)` method parses reverse-byte integer boundaries [brut.apktool/apktool-lib/src/main/java/brut/androlib/res/data/LayoutBounds.java:36-43]().

Sources: [brut.apktool/apktool-lib/src/main/java/brut/androlib/res/data/NinePatchData.java:23-57](), [brut.apktool/apktool-lib/src/main/java/brut/androlib/res/data/LayoutBounds.java:23-44]()

## Decoder Dispatch, Fallback Logic, and Exception Types

### Decoding Attempt Sequence

```mermaid
sequenceDiagram
    participant RFD as ResFileDecoder
    participant Map as mDecoders Map
    participant Primary as Primary Decoder
    participant Raw as ResRawStreamDecoder
    participant Entry as ResEntry
    
    RFD->>RFD: Detect type (BINARY_XML/PNG_9PATCH/UNKNOWN)
    
    alt Type != UNKNOWN
        RFD->>Map: Get decoder for type
        RFD->>Primary: decode(in, out)
        
        alt RawXmlEncounteredException
            Primary-->>RFD: Exception thrown
            Note over RFD: Log debug: "Could not decode binary XML"
            RFD->>Raw: decode(in, out) as UNKNOWN
        else NinePatchNotFoundException
            Primary-->>RFD: Exception thrown
            Note over RFD: Log debug: "Could not find 9-patch chunk"
            RFD->>Raw: decode(in, out) as UNKNOWN
        else Success
            Primary-->>RFD: File written
        end
    else Type == UNKNOWN
        RFD->>Raw: decode(in, out)
    end
    
    alt Final failure
        Raw-->>RFD: AndrolibException / IOException
        RFD->>Entry: setValue(ResPrimitive.NULL)
        Note over RFD: Log warning: "Could not file decode, replacing with NULL"
    end
```

Sources: [brut.apktool/apktool-lib/src/main/java/brut/androlib/res/decoder/ResFileDecoder.java:87-110]()

The decoder implements a multi-tier fallback strategy:
1. **Primary Decoder**: Attempts specialized decoding based on file type [brut.apktool/apktool-lib/src/main/java/brut/androlib/res/decoder/ResFileDecoder.java:90-93]().
2. **Exception Interception**: Catches specialized exceptions such as `RawXmlEncounteredException` [brut.apktool/apktool-lib/src/main/java/brut/androlib/res/decoder/ResFileDecoder.java:94-96]() or `NinePatchNotFoundException` [brut.apktool/apktool-lib/src/main/java/brut/androlib/res/decoder/ResFileDecoder.java:97-102](), falling back to raw stream copying.
3. **Null Value Fallback**: If an `AndrolibException` or `IOException` occurs during raw decoding or stream handling, the resource entry value is replaced with `ResPrimitive.NULL` [brut.apktool/apktool-lib/src/main/java/brut/androlib/res/decoder/ResFileDecoder.java:106-109]().

Sources: [brut.apktool/apktool-lib/src/main/java/brut/androlib/res/decoder/ResFileDecoder.java:87-110]()

### Exception Types

Resource file decoding and file handling leverage several custom exception types under `brut.androlib.exceptions`:
- **`AndrolibException`**: Base exception class for all androlib operations [brut.apktool/apktool-lib/src/main/java/brut/androlib/exceptions/OutDirExistsException.java:21]().
- **`RawXmlEncounteredException`**: Thrown when a file expected to be binary XML turns out to be raw/plain text XML [brut.apktool/apktool-lib/src/main/java/brut/androlib/exceptions/RawXmlEncounteredException.java]() (handled in [brut.apktool/apktool-lib/src/main/java/brut/androlib/res/decoder/ResFileDecoder.java:94-96]()).
- **`NinePatchNotFoundException`**: Thrown when a `.9.png` file lacks the required chunk [brut.apktool/apktool-lib/src/main/java/brut/androlib/exceptions/NinePatchNotFoundException.java]() (handled in [brut.apktool/apktool-lib/src/main/java/brut/androlib/res/decoder/ResFileDecoder.java:97-102]()).
- **`InFileNotFoundException`**: Thrown when an input file cannot be located or read [brut.apktool/apktool-lib/src/main/java/brut/androlib/exceptions/InFileNotFoundException.java:21-25]().
- **`UndefinedResObjectException`**: Thrown when a requested resource object is undefined [brut.apktool/apktool-lib/src/main/java/brut/androlib/exceptions/UndefinedResObjectException.java:19-24]().

Sources: [brut.apktool/apktool-lib/src/main/java/brut/androlib/exceptions/InFileNotFoundException.java:21-25](), [brut.apktool/apktool-lib/src/main/java/brut/androlib/exceptions/OutDirExistsException.java:21-25](), [brut.apktool/apktool-lib/src/main/java/brut/androlib/exceptions/UndefinedResObjectException.java:19-24](), [brut.apktool/apktool-lib/src/main/java/brut/androlib/res/decoder/ResFileDecoder.java:94-102]()

---

# Page: DEX Processing

# DEX Processing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [brut.apktool/apktool-lib/src/main/java/brut/androlib/smali/SmaliBuilder.java](brut.apktool/apktool-lib/src/main/java/brut/androlib/smali/SmaliBuilder.java)
- [brut.apktool/apktool-lib/src/main/java/brut/androlib/smali/SmaliDecoder.java](brut.apktool/apktool-lib/src/main/java/brut/androlib/smali/SmaliDecoder.java)
- [gradlew.bat](gradlew.bat)

</details>



This page provides a high-level overview of DEX (Dalvik Executable) file processing in Apktool, detailing how application bytecode is disassembled into human-readable Smali files and reassembled back into binary DEX containers. 

As a PARENT page, this document outlines the architecture and workflows. For comprehensive technical details, consult the child pages:
- [Smali Decoding and Building](#5.1)
- [Concurrency and BackgroundWorker](#5.2)

## System Overview

DEX processing bridges binary Android bytecode and text-based Smali representations. During decoding, `ApkDecoder` invokes `SmaliDecoder` to extract and disassemble DEX entries [brut.apktool/apktool-lib/src/main/java/brut/androlib/smali/SmaliDecoder.java:36-63](). During building, `ApkBuilder` invokes `SmaliBuilder` to compile Smali directories back into binary DEX [brut.apktool/apktool-lib/src/main/java/brut/androlib/smali/SmaliBuilder.java:42-55]().

### DEX Processing System-to-Code Mapping

**Diagram: DEX Processing Architecture and Entities**

```mermaid
flowchart TD
    "ApkDecoder" --> "SmaliDecoder"
    "SmaliDecoder" --> "Baksmali"
    "ApkBuilder" --> "SmaliBuilder"
    "SmaliBuilder" --> "DexBuilder"

    subgraph "Core Classes"
        "SmaliDecoder"
        "SmaliBuilder"
        "ZipDexContainer"
        "DexBuilder"
    end

    "SmaliDecoder" -.-> "ZipDexContainer"
    "SmaliBuilder" -.-> "DexBuilder"
```

Sources: [brut.apktool/apktool-lib/src/main/java/brut/androlib/smali/SmaliDecoder.java:36-53](), [brut.apktool/apktool-lib/src/main/java/brut/androlib/smali/SmaliBuilder.java:42-58]()

## Smali Decoding and Building

Apktool integrates the third-party `baksmali` and `smali` libraries (via `dexlib2`) to handle bytecode translation. 

- **Decoding:** `SmaliDecoder` utilizes `ZipDexContainer` to locate and unpack standard and multi-DEX files (such as `classes.dex`, `classes2.dex`) into designated `smali*` directories [brut.apktool/apktool-lib/src/main/java/brut/androlib/smali/SmaliDecoder.java:43-115](). It configures `BaksmaliOptions` for parameter registers, locals directives, and debug information [brut.apktool/apktool-lib/src/main/java/brut/androlib/smali/SmaliDecoder.java:126-138]().
- **Building:** `SmaliBuilder` parses `.smali` files using an ANTLR-based lexer and parser (`smaliFlexLexer`, `smaliParser`), walking the resulting AST with `smaliTreeWalker` to populate a `DexBuilder` which writes out the final DEX file [brut.apktool/apktool-lib/src/main/java/brut/androlib/smali/SmaliBuilder.java:57-135]().

For detailed coverage of decoder/builder classes, options, multi-DEX handling, and debug injectors, see [Smali Decoding and Building](#5.1).

Sources: [brut.apktool/apktool-lib/src/main/java/brut/androlib/smali/SmaliDecoder.java:36-150](), [brut.apktool/apktool-lib/src/main/java/brut/androlib/smali/SmaliBuilder.java:42-136]()

## Concurrency and BackgroundWorker

To optimize performance when processing large APKs containing multiple DEX files, Apktool employs a multi-tiered concurrency model. `ApkDecoder` schedules parallel disassembly tasks across multiple DEX files using a worker queue, while `SmaliDecoder` concurrently processes classes within individual DEX files up to available processor limits [brut.apktool/apktool-lib/src/main/java/brut/androlib/smali/SmaliDecoder.java:124-124]().

For detailed information on the `BackgroundWorker` model, job scheduling, and parallel task execution, see [Concurrency and BackgroundWorker](#5.2).

Sources: [brut.apktool/apktool-lib/src/main/java/brut/androlib/smali/SmaliDecoder.java:123-125]()

---

# Page: Smali Decoding and Building

# Smali Decoding and Building

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [brut.apktool/apktool-lib/src/main/java/brut/androlib/smali/SmaliBuilder.java](brut.apktool/apktool-lib/src/main/java/brut/androlib/smali/SmaliBuilder.java)
- [brut.apktool/apktool-lib/src/main/java/brut/androlib/smali/SmaliDecoder.java](brut.apktool/apktool-lib/src/main/java/brut/androlib/smali/SmaliDecoder.java)
- [brut.apktool/apktool-lib/src/test/java/brut/androlib/DefaultBaksmaliVariableTest.java](brut.apktool/apktool-lib/src/test/java/brut/androlib/DefaultBaksmaliVariableTest.java)
- [gradlew.bat](gradlew.bat)

</details>



## Purpose and Scope
This section covers the mechanics of DEX bytecode transformation within Apktool, bridging binary DEX files and human-readable Smali text representation. The core components responsible for this bidirectional pipeline are `SmaliDecoder` and `SmaliBuilder`, which wrap and configure the external `baksmali` and `smali` disassembler/assembler libraries (`dexlib2`) [brut.apktool/apktool-lib/src/main/java/brut/androlib/smali/SmaliDecoder.java:17-35](), [brut.apktool/apktool-lib/src/main/java/brut/androlib/smali/SmaliBuilder.java:17-41]().

---

## Architecture Overview

The following diagram bridges the high-level concepts of Smali processing to their specific implementation classes and methods within the codebase.

```mermaid
graph TD
    subgraph NaturalLanguageSpace["Natural Language Space"]
        A["Smali Decoding"] --> B["Smali Building"]
    end

    subgraph CodeEntitySpace["Code Entity Space"]
        SD["SmaliDecoder\n(brut.androlib.smali.SmaliDecoder)"] --> ZDC["ZipDexContainer\n(com.android.tools.smali.dexlib2.dexbacked.ZipDexContainer)"]
        SD --> BS["Baksmali\n(com.android.tools.smali.baksmali.Baksmali)"]
        BS --> BSO["BaksmaliOptions\n(com.android.tools.smali.baksmali.BaksmaliOptions)"]
        
        SB["SmaliBuilder\n(brut.androlib.smali.SmaliBuilder)"] --> DB["DexBuilder\n(com.android.tools.smali.dexlib2.writer.builder.DexBuilder)"]
        SB --> SP["smaliParser\n(com.android.tools.smali.smali.smaliParser)"]
        SB --> STW["smaliTreeWalker\n(com.android.tools.smali.smali.smaliTreeWalker)"]
    end

    A -.-> SD
    B -.-> SB
```
Sources: [brut.apktool/apktool-lib/src/main/java/brut/androlib/smali/SmaliDecoder.java:17-53](), [brut.apktool/apktool-lib/src/main/java/brut/androlib/smali/SmaliBuilder.java:42-53]()

---

## Smali Decoding (`SmaliDecoder`)

`SmaliDecoder` manages the extraction and disassembly of DEX files contained inside an APK archive. Upon initialization, it instantiates a `ZipDexContainer` to inspect the target APK file (`Path`) and eagerly loads its root entry to validate accessibility [brut.apktool/apktool-lib/src/main/java/brut/androlib/smali/SmaliDecoder.java:36-53]().

### Key Operations
1. **Container Inspection**: `decode(String dexName, Path outDir)` locates the target dex entry and discovers any secondary or auxiliary dex files associated in a multi-dex environment [brut.apktool/apktool-lib/src/main/java/brut/androlib/smali/SmaliDecoder.java:63-95]().
2. **Directory Mapping**: Determines the output directory name based on the dex entry name (e.g., `classes.dex` maps to `smali`, while secondary dex files map to `smali_classes2` or custom paths) [brut.apktool/apktool-lib/src/main/java/brut/androlib/smali/SmaliDecoder.java:106-112]().
3. **Disassembly Configuration**: `decodeFile(DexBackedDexFile dexFile, Path smaliDir)` sets up `BaksmaliOptions` to regulate register naming, directives, and debug information [brut.apktool/apktool-lib/src/main/java/brut/androlib/smali/SmaliDecoder.java:123-149]().

```java
BaksmaliOptions options = new BaksmaliOptions();
options.parameterRegisters = true;
options.localsDirective = true;
options.sequentialLabels = true;
options.debugInfo = mDebugMode;
```
*(Simplified representation of options initialized in `SmaliDecoder.java`)* [brut.apktool/apktool-lib/src/main/java/brut/androlib/smali/SmaliDecoder.java:126-130]()

Sources: [brut.apktool/apktool-lib/src/main/java/brut/androlib/smali/SmaliDecoder.java:36-150]()

---

## Smali Building (`SmaliBuilder`)

`SmaliBuilder` performs the inverse operation, assembling human-readable `.smali` source trees back into binary `.dex` files via `DexBuilder` [brut.apktool/apktool-lib/src/main/java/brut/androlib/smali/SmaliBuilder.java:42-55]().

### Compilation Pipeline
1. **API Level Clamping**: The constructor limits the target opcode API level to `29` or below (corresponding to DEX version up to `039`) via `Math.min(apiLevel, 29)` to maintain compatibility constraints [brut.apktool/apktool-lib/src/main/java/brut/androlib/smali/SmaliBuilder.java:48-53]().
2. **Directory Traversal**: Uses `Files.walk(smaliDir)` to scan all regular `.smali` files recursively within the specified source folder [brut.apktool/apktool-lib/src/main/java/brut/androlib/smali/SmaliBuilder.java:59-67]().
3. **Lexing and Parsing**: `buildFile(Path smaliFile, DexBuilder dexBuilder)` reads each file using `smaliFlexLexer`, builds token streams via ANTLR (`CommonTokenStream`), runs `smaliParser`, and evaluates the syntax tree with `smaliTreeWalker` to populate the `DexBuilder` [brut.apktool/apktool-lib/src/main/java/brut/androlib/smali/SmaliBuilder.java:97-135]().
4. **Data Serialization**: Writes the compiled bytecode out via `FileDataStore` to the destination `.dex` file target [brut.apktool/apktool-lib/src/main/java/brut/androlib/smali/SmaliBuilder.java:88-91]().

Sources: [brut.apktool/apktool-lib/src/main/java/brut/androlib/smali/SmaliBuilder.java:42-136]()

---

## Baksmali Options and Debug Information

Baksmali behavior is fine-tuned through `BaksmaliOptions` configured inside `SmaliDecoder.decodeFile()`. These settings govern code readability and debug fidelity:

| Option Property | Default Value | Description |
| :--- | :--- | :--- |
| `parameterRegisters` | `true` | Uses parameter names (`p0`, `p1`, etc.) instead of raw register indices (`v` registers). |
| `localsDirective` | `true` | Emits the `.locals` directive to declare local register counts. |
| `sequentialLabels` | `true` | Orders basic block labels sequentially. |
| `debugInfo` | `mDebugMode` | Controls whether line numbers, local variable scopes, and source file declarations are emitted. Enabled when debug mode is active. |
| `codeOffsets` | `false` | Omits inline instruction code offset comments. |

Sources: [brut.apktool/apktool-lib/src/main/java/brut/androlib/smali/SmaliDecoder.java:126-137]()

---

## Multi-DEX Handling

When processing applications containing multiple DEX files, `SmaliDecoder.decode()` identifies entries matching the primary dex pattern and inspects the `ZipDexContainer` for numbered extensions (e.g., `classes2.dex`, `classes3.dex`) [brut.apktool/apktool-lib/src/main/java/brut/androlib/smali/SmaliDecoder.java:63-95]().

```mermaid
graph TD
    APK["ZipDexContainer\n(ZipDexContainer.java)"] --> Primary["classes.dex\n(smali/)"]
    APK --> Sec2["classes2.dex\n(smali_classes2/)"]
    APK --> SecN["classesN.dex\n(smali_classesN/)"]
```
Sources: [brut.apktool/apktool-lib/src/main/java/brut/androlib/smali/SmaliDecoder.java:63-116]()

---

## End-to-End Smali Flow

The flow chart below illustrates the code-level transformation stages from an APK container to disassembled directories and back to compiled DEX files.

```mermaid
graph LR
    subgraph CodeExecutionFlow["Code Execution Flow"]
        A["Path apkFile"] -->|new SmaliDecoder| B["ZipDexContainer.getEntry"]
        B -->|SmaliDecoder.decode| C["Baksmali.disassembleDexFile"]
        C -->|Path smaliDir| D["SmaliBuilder.build"]
        D -->|SmaliBuilder.buildFile| E["smaliParser & smaliTreeWalker"]
        E -->|DexBuilder.writeTo| F["Path dexFile"]
    end
```
Sources: [brut.apktool/apktool-lib/src/main/java/brut/androlib/smali/SmaliDecoder.java:42-146](), [brut.apktool/apktool-lib/src/main/java/brut/androlib/smali/SmaliBuilder.java:55-135]()

---

# Page: Concurrency and BackgroundWorker

# Concurrency and BackgroundWorker

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [brut.apktool/apktool-cli/src/main/java/brut/apktool/Main.java](brut.apktool/apktool-cli/src/main/java/brut/apktool/Main.java)
- [brut.apktool/apktool-lib/src/main/java/brut/androlib/ApkBuilder.java](brut.apktool/apktool-lib/src/main/java/brut/androlib/ApkBuilder.java)
- [brut.apktool/apktool-lib/src/main/java/brut/androlib/ApkDecoder.java](brut.apktool/apktool-lib/src/main/java/brut/androlib/ApkDecoder.java)
- [brut.apktool/apktool-lib/src/main/java/brut/androlib/Config.java](brut.apktool/apktool-lib/src/main/java/brut/androlib/Config.java)
- [brut.apktool/apktool-lib/src/main/java/brut/androlib/res/decoder/ResNinePatchStreamDecoder.java](brut.apktool/apktool-lib/src/main/java/brut/androlib/res/decoder/ResNinePatchStreamDecoder.java)
- [brut.j.util/src/main/java/brut/util/TextUtils.java](brut.j.util/src/main/java/brut/util/TextUtils.java)

</details>



## Purpose and Scope
This page documents the concurrency model and background worker infrastructure used in Apktool. Specifically, it details how the `--jobs` option controls parallel processing, how `BackgroundWorker` schedules and joins asynchronous tasks, and how multi-dex and resource/smali processing are parallelized during both the decoding (`ApkDecoder`) and building (`ApkBuilder`) phases.

Sources: [`brut.apktool/apktool-lib/src/main/java/brut/androlib/ApkDecoder.java:1-323`](), [`brut.apktool/apktool-lib/src/main/java/brut/androlib/ApkBuilder.java:1-432`](), [`brut.apktool/apktool-lib/src/main/java/brut/androlib/Config.java:1-272`]()

---

## 1. The `--jobs` Option and Configuration
Concurrency in Apktool is governed by the `--jobs` (or `-j`) command-line option [brut.apktool/apktool-cli/src/main/java/brut/apktool/Main.java:61-67](). 

When parsed, the integer value is stored in the `Config` object [brut.apktool/apktool-lib/src/main/java/brut/androlib/Config.java:92-98](). By default, Apktool initializes `mJobs` to scale with the host machine's available cores, capped at a maximum of 8 threads [brut.apktool/apktool-lib/src/main/java/brut/androlib/Config.java:60]():

```java
mJobs = Math.min(Runtime.getRuntime().availableProcessors(), 8);
```

If the user specifies `-j 1` or lower (where multi-threading is disabled), tasks execute synchronously on the main thread. If `mJobs > 1`, a `BackgroundWorker` is instantiated with `mConfig.getJobs() - 1` worker threads (leaving one thread for coordination/main execution) [brut.apktool/apktool-lib/src/main/java/brut/androlib/ApkDecoder.java:83-86]().

```mermaid
graph TD
    CLI["Main.java (jobsOption)"] -->|"--jobs <num>"| CFG["Config.setJobs(num)"]
    CFG -->|getJobs() > 1| DEC["ApkDecoder / ApkBuilder"]
    DEC -->|"(jobs - 1)"| BW["BackgroundWorker"]
    CFG -->|getJobs() <= 1| SYN["Synchronous Execution"]

    subclass["Code Entities"]
    style CLI fill:#fff,stroke:#000,stroke-width:1px
    style CFG fill:#fff,stroke:#000,stroke-width:1px
    style DEC fill:#fff,stroke:#000,stroke-width:1px
    style BW fill:#fff,stroke:#000,stroke-width:1px
```
*Figure 1: Flow of the jobs configuration from CLI input to worker pool initialization.*

Sources: [`brut.apktool/apktool-cli/src/main/java/brut/apktool/Main.java:61-67`](), [`brut.apktool/apktool-lib/src/main/java/brut/androlib/Config.java:56-98`](), [`brut.apktool/apktool-lib/src/main/java/brut/androlib/ApkDecoder.java:83-86`](), [`brut.apktool/apktool-lib/src/main/java/brut/androlib/ApkBuilder.java:78-79`]()

---

## 2. The `BackgroundWorker` Model
The `BackgroundWorker` utility abstracts thread pool execution for independent batch operations. During APK decoding and building, heavy operations like baksmaling multiple DEX files or assembling multiple smali directories are submitted as asynchronous tasks.

### Lifecycle Management
1. **Instantiation**: Created inside `ApkDecoder.decode()` [brut.apktool/apktool-lib/src/main/java/brut/androlib/ApkDecoder.java:83-86]() or `ApkBuilder.build()` [brut.apktool/apktool-lib/src/main/java/brut/androlib/ApkBuilder.java:78]() when jobs exceed 1.
2. **Submission**: Tasks are submitted to the worker via `.submit(...)`, wrapping the target logic in a safe execution block [brut.apktool/apktool-lib/src/main/java/brut/androlib/ApkDecoder.java:156-169]() [brut.apktool/apktool-lib/src/main/java/brut/androlib/ApkBuilder.java:154-167]().
3. **Joining (`waitForFinish`)**: The main thread waits for all submitted tasks to complete before proceeding to subsequent single-threaded steps (such as copying assets, raw files, or writing `apktool.yml`) [brut.apktool/apktool-lib/src/main/java/brut/androlib/ApkDecoder.java:112-117]() [brut.apktool/apktool-lib/src/main/java/brut/androlib/ApkBuilder.java:92-97]().
4. **Shutdown (`shutdownNow`)**: In a `finally` block, the worker is shut down to release thread pool resources [brut.apktool/apktool-lib/src/main/java/brut/androlib/ApkDecoder.java:128-130]() [brut.apktool/apktool-lib/src/main/java/brut/androlib/ApkBuilder.java:106-108]().

Sources: [`brut.apktool/apktool-lib/src/main/java/brut/androlib/ApkDecoder.java:83-135`](), [`brut.apktool/apktool-lib/src/main/java/brut/androlib/ApkBuilder.java:74-110`]()

---

## 3. Parallelism in `ApkDecoder` (Decoding Phase)
During APK decoding, `ApkDecoder.decodeSources(Path outDir)` scans the input APK for DEX files (`classes.dex`, `classes2.dex`, etc.) [brut.apktool/apktool-lib/src/main/java/brut/androlib/ApkDecoder.java:138-153]().

When `BackgroundWorker` is active (`mWorker != null`), each DEX file is dispatched to a background worker thread via `decodeSourcesSmali` [brut.apktool/apktool-lib/src/main/java/brut/androlib/ApkDecoder.java:155-169]():

```java
private void decodeSourcesSmali(Path outDir, String name) throws AndrolibException {
    if (mWorker != null) {
        mWorker.submit(() -> {
            if (mFirstError.get() == null) {
                try {
                    decodeSourcesSmaliJob(outDir, name);
                } catch (Exception ex) {
                    mFirstError.compareAndSet(null, ex);
                }
            }
        });
    } else {
        decodeSourcesSmaliJob(outDir, name);
    }
}
```

Sources: [`brut.apktool/apktool-lib/src/main/java/brut/androlib/ApkDecoder.java:138-170`]()

---

## 4. Parallelism in `ApkBuilder` (Building Phase)
Similarly, during the building phase, `ApkBuilder.buildSources()` identifies multiple `smali` or `smali_*` directories and compiles them into their respective `.dex` files concurrently [brut.apktool/apktool-lib/src/main/java/brut/androlib/ApkBuilder.java:112-150]().

```mermaid
graph TD
    subgraph "ApkDecoder / ApkBuilder"
    A["Main Thread Start"] --> B{"mWorker != null?"}
    B -->|Yes| C["Submit Smali Job to BackgroundWorker"]
    B -->|No| D["Execute Synchronous Job"]
    C --> E["Worker Threads Execute in Parallel"]
    D --> E
    E --> F["waitForFinish()"]
    F --> G{"mFirstError != null?"}
    G -->|Yes| H["Throw First Exception"]
    G -->|No| I["Proceed to Next Pipeline Step"]
    end
```
*Figure 2: Execution and synchronization lifecycle for parallel source processing.*

Sources: [`brut.apktool/apktool-lib/src/main/java/brut/androlib/ApkBuilder.java:112-150`](), [`brut.apktool/apktool-lib/src/main/java/brut/androlib/ApkDecoder.java:112-117`]()

---

## 5. Cross-Thread Exception Handling
Because background threads execute asynchronously, exceptions thrown within a worker task cannot be simply thrown up the caller stack without crashing or getting lost. Apktool handles this via thread-safe atomic references:

- An `AtomicReference<Exception> mFirstError` is instantiated in the decoder/builder constructor [brut.apktool/apktool-lib/src/main/java/brut/androlib/ApkDecoder.java:75]() [brut.apktool/apktool-lib/src/main/java/brut/androlib/ApkBuilder.java:71]().
- When a task catches an exception, it attempts to record itself using `mFirstError.compareAndSet(null, ex)` [brut.apktool/apktool-lib/src/main/java/brut/androlib/ApkDecoder.java:162]() [brut.apktool/apktool-lib/src/main/java/brut/androlib/ApkBuilder.java:160](). This ensures only the *first* failure is captured, preventing subsequent errors from overwriting the root cause.
- Tasks check `mFirstError.get() == null` before starting work to fast-fail and abort unnecessary remaining computations [brut.apktool/apktool-lib/src/main/java/brut/androlib/ApkDecoder.java:158]() [brut.apktool/apktool-lib/src/main/java/brut/androlib/ApkBuilder.java:156]().
- After `mWorker.waitForFinish()`, the main thread checks `mFirstError.get()` and rethrows the stored exception [brut.apktool/apktool-lib/src/main/java/brut/androlib/ApkDecoder.java:113-116]() [brut.apktool/apktool-lib/src/main/java/brut/androlib/ApkBuilder.java:94-96]().

Sources: [`brut.apktool/apktool-lib/src/main/java/brut/androlib/ApkDecoder.java:63-76`](), [`brut.apktool/apktool-lib/src/main/java/brut/androlib/ApkDecoder.java:156-165`](), [`brut.apktool/apktool-lib/src/main/java/brut/androlib/ApkBuilder.java:56-72`](), [`brut.apktool/apktool-lib/src/main/java/brut/androlib/ApkBuilder.java:154-164`]()

---

# Page: External Tools Integration

# External Tools Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [brut.apktool/apktool-lib/src/main/resources/prebuilt/linux/aapt2](brut.apktool/apktool-lib/src/main/resources/prebuilt/linux/aapt2)
- [brut.apktool/apktool-lib/src/main/resources/prebuilt/macosx/aapt2](brut.apktool/apktool-lib/src/main/resources/prebuilt/macosx/aapt2)
- [brut.apktool/apktool-lib/src/main/resources/prebuilt/windows/aapt2.exe](brut.apktool/apktool-lib/src/main/resources/prebuilt/windows/aapt2.exe)
- [brut.apktool/apktool-lib/src/test/resources/testapp/res/values-mcc001/layouts.xml](brut.apktool/apktool-lib/src/test/resources/testapp/res/values-mcc001/layouts.xml)

</details>



This page provides an overview of how Apktool integrates with external tools—specifically the Android Asset Packaging Tool (`aapt2`) and the Smali/Baksmali DEX disassembler/assembler—alongside various third-party utility libraries required for APK processing [brut.apktool/apktool-lib/src/main/java/brut/androlib/res/AaptManager.java:27-35](). Because Apktool acts as a bridge between high-level project files and low-level Android binaries, it must manage, provision, and orchestrate these external dependencies reliably across multiple host platforms (Linux, macOS, and Windows).

This is a parent page. For deep technical details, see the child pages:
- For AAPT binary provisioning, platform detection, command construction, and custom builds, see [AAPT Manager and Prebuilt Binaries](#6.1) — Document `AaptManager`'s binary provisioning and version detection, `AaptInvoker`'s command construction, platform-specific `aapt2` binaries (`linux`/`macosx`/`windows`), and the custom AOSP build process for modified `aapt2`.
- For third-party dependency integrations (smali/baksmali via JitPack, Guava, Apache Commons, XMLPull) and shading, see [Smali/Baksmali and Third-Party Libraries](#6.2) — Document the external library integrations: `smali`/`baksmali`, `r8`, `guava`, `commons-cli`, `xmlpull`, and how they are wired into `apktool-lib` and shaded into the fat jar.

---

## Purpose and Scope

This document covers:
- The high-level architectural relationship between Apktool's core processing components (`ApkDecoder`, `ApkBuilder`) and external tools.
- How binary tools like `aapt2` are provisioned and invoked via `AaptManager` [brut.apktool/apktool-lib/src/main/java/brut/androlib/res/AaptManager.java:27-35]() and `AaptInvoker` [brut.apktool/apktool-lib/src/main/java/brut/androlib/res/AaptInvoker.java:33-43]().
- How embedded libraries (`smali`/`baksmali`, `guava`, `commons`) are integrated into `apktool-lib` and packaged into the final distribution.

**Sources:**
[brut.apktool/apktool-lib/src/main/java/brut/androlib/res/AaptManager.java:27-35](),
[brut.apktool/apktool-lib/src/main/java/brut/androlib/res/AaptInvoker.java:33-43]()

---

## Overview: External Tools in the Apktool Pipeline

Apktool relies on two primary categories of external tools during decoding and building: native binary executables for resource compilation/linking, and Java libraries for DEX disassembly/assembly and data structures.

| Tool Category | Tool Name | Role in Apktool | Integration Mechanism |
|---|---|---|---|
| Native Binary | `aapt2` | Resource compilation and APK linking | Extracted from JAR resources at runtime and executed via `OS.exec()` [brut.j.util/src/main/java/brut/util/OS.java:137-154]() |
| Java Library | `smali` / `baksmali` | DEX-to-Smali disassembly and Smali-to-DEX assembly | Direct Java API invocation via embedded dependencies |
| Utility Libraries | Guava, Commons-CLI, Commons-IO | Collections, command parsing, IO streams | Shaded/bundled via Gradle dependencies into the fat JAR |

**Sources:**
[brut.apktool/apktool-lib/src/main/java/brut/androlib/res/AaptManager.java:27-35](),
[brut.j.util/src/main/java/brut/util/OS.java:137-154](),
[brut.apktool/apktool-lib/src/main/java/brut/androlib/res/AaptInvoker.java:33-43]()

---

### Diagram: External Tools Integration Points in Apktool

```mermaid
flowchart TB
    subgraph Core_Processing ["Core Processing Space"]
        ApkDecoder["brut.androlib.ApkDecoder"]
        ApkBuilder["brut.androlib.ApkBuilder"]
    end
    subgraph Resource_Processing ["Resource Processing Space"]
        AaptManager["brut.androlib.res.AaptManager"]
        AaptInvoker["brut.androlib.res.AaptInvoker"]
    end
    subgraph DEX_Processing ["DEX Processing Space"]
        SmaliDecoder["brut.androlib.src.SmaliDecoder"]
        SmaliBuilder["brut.androlib.src.SmaliBuilder"]
    end
    subgraph External_Binaries ["External Binaries Space"]
        aapt2_bin["aapt2 (binary)"]
    end
    subgraph Embedded_Libraries ["Embedded Libraries Space"]
        smaliLib["smali/baksmali (library)"]
    end

    ApkBuilder --> AaptInvoker
    AaptInvoker --> AaptManager
    AaptManager --> aapt2_bin
    ApkDecoder --> SmaliDecoder
    ApkBuilder --> SmaliBuilder
    SmaliDecoder --> smaliLib
    SmaliBuilder --> smaliLib
```

**Sources:**
[brut.apktool/apktool-lib/src/main/java/brut/androlib/res/AaptManager.java:27-35](),
[brut.j.util/src/main/java/brut/util/OS.java:137-140](),
[brut.apktool/apktool-lib/src/main/java/brut/androlib/res/AaptInvoker.java:39-57]()

---

## 1. AAPT2 Management and Provisioning

The Android Asset Packaging Tool (`aapt2`) handles resource compilation (`aapt2 compile`) and final APK packaging/linking (`aapt2 link`) [brut.apktool/apktool-lib/src/main/java/brut/androlib/res/AaptInvoker.java:67-188](). Because `aapt2` is a native binary, Apktool packages platform-specific executables inside the `apktool-lib` resource path under `/prebuilt/` [brut.apktool/apktool-lib/src/main/resources/prebuilt/linux/aapt2](), [brut.apktool/apktool-lib/src/main/resources/prebuilt/macosx/aapt2](), [brut.apktool/apktool-lib/src/main/resources/prebuilt/windows/aapt2.exe]().

At runtime, `AaptManager` detects the host operating system and architecture, extracts the appropriate binary to a temporary file using `Jar.getResourceAsFile()`, ensures executable permissions are set via `File.setExecutable()`, and verifies version compatibility [brut.apktool/apktool-lib/src/main/java/brut/androlib/res/AaptManager.java:37-88](). Subsequently, `AaptInvoker` constructs and executes shell commands with the appropriate flags and resource include paths [brut.apktool/apktool-lib/src/main/java/brut/androlib/res/AaptInvoker.java:67-188]().

For detailed documentation on binary provisioning, platform support, command construction, and the AOSP build process for modified binaries, see [AAPT Manager and Prebuilt Binaries](#6.1).

**Sources:**
[brut.apktool/apktool-lib/src/main/java/brut/androlib/res/AaptManager.java:27-102](),
[brut.apktool/apktool-lib/src/main/java/brut/androlib/res/AaptInvoker.java:33-188](),
[brut.j.util/src/main/java/brut/util/Jar.java:37-48](),
[brut.apktool/apktool-lib/src/main/resources/prebuilt/linux/aapt2](),
[brut.apktool/apktool-lib/src/main/resources/prebuilt/macosx/aapt2](),
[brut.apktool/apktool-lib/src/main/resources/prebuilt/windows/aapt2.exe]()

---

### Diagram: AaptManager Binary Provisioning Flow

```mermaid
flowchart TD
    AaptManager_get["brut.androlib.res.AaptManager.getBinaryFile()"]
    OSDetection["brut.util.OSDetection.is64Bit()"]
    Jar_extract["brut.util.Jar.getResourceAsFile()"]
    TempFile["java.io.File (temp aapt2 binary)"]
    File_exec["java.io.File.setExecutable()"]

    AaptManager_get --> OSDetection
    AaptManager_get --> Jar_extract
    Jar_extract --> TempFile
    AaptManager_get --> File_exec
    File_exec --> TempFile
```

**Sources:**
[brut.apktool/apktool-lib/src/main/java/brut/androlib/res/AaptManager.java:37-77](),
[brut.j.util/src/main/java/brut/util/Jar.java:37-48]()

---

## 2. Smali/Baksmali and Third-Party Dependencies

Unlike `aapt2`, which runs as an external OS process, Smali and Baksmali are integrated directly as Java libraries sourced via JitPack or local project dependencies. They power `SmaliDecoder` and `SmaliBuilder` to translate DEX bytecodes into human-readable Smali text files and vice versa [brut.apktool/apktool-lib/src/main/java/brut/androlib/src/SmaliDecoder.java:1-50](), [brut.apktool/apktool-lib/src/main/java/brut/androlib/src/SmaliBuilder.java:1-50]().

In addition to Smali, Apktool relies on several third-party foundational libraries—such as Google Guava for data structures, Apache Commons CLI for command parsing, Apache Commons IO for stream handling, and XMLPull parsers—which are wired into `apktool-lib` and shaded into the final executable fat JAR during the Gradle build process.

For detailed documentation on library versions, repository wiring, shading rules, and integration patterns, see [Smali/Baksmali and Third-Party Libraries](#6.2).

**Sources:**
[brut.apktool/apktool-lib/src/main/java/brut/androlib/src/SmaliDecoder.java:1-50](),
[brut.apktool/apktool-lib/src/main/java/brut/androlib/src/SmaliBuilder.java:1-50]()

---

## 3. Utility Support for External Tools

To facilitate smooth execution and interaction with external binaries and file systems, Apktool provides robust cross-platform utilities in `brut.j.util` and `brut.j.common` [brut.j.util/src/main/java/brut/util/OS.java:137-221]():

- **OS Execution**: `OS.exec()` and `OS.execAndReturn()` manage process execution, error streams, and exit codes [brut.j.util/src/main/java/brut/util/OS.java:137-175](). Internal worker classes like `StreamForwarder` and `StreamCollector` capture subprocess logs.
- **Resource Extraction**: `Jar.getResourceAsFile()` and `Jar.extractToTmp()` safely extract packaged binary executables from within the application JAR to temporary file system locations [brut.j.util/src/main/java/brut/util/Jar.java:30-71]().

**Sources:**
[brut.j.util/src/main/java/brut/util/OS.java:137-221](),
[brut.j.util/src/main/java/brut/util/Jar.java:30-71]()

---

## 4. Related Pages

- [AAPT Manager and Prebuilt Binaries](#6.1)
- [Smali/Baksmali and Third-Party Libraries](#6.2)
- [APK Processing](#3)
- [DEX Processing](#5)

**Sources:**
[brut.apktool/apktool-lib/src/main/java/brut/androlib/res/AaptManager.java:27-35]()

---

# Page: AAPT Manager and Prebuilt Binaries

# AAPT Manager and Prebuilt Binaries

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [INTERNAL.md](INTERNAL.md)
- [brut.apktool/apktool-lib/src/main/java/brut/androlib/res/AaptManager.java](brut.apktool/apktool-lib/src/main/java/brut/androlib/res/AaptManager.java)
- [brut.apktool/apktool-lib/src/main/resources/prebuilt/linux/aapt2](brut.apktool/apktool-lib/src/main/resources/prebuilt/linux/aapt2)
- [brut.apktool/apktool-lib/src/main/resources/prebuilt/macosx/aapt2](brut.apktool/apktool-lib/src/main/resources/prebuilt/macosx/aapt2)
- [brut.apktool/apktool-lib/src/main/resources/prebuilt/windows/aapt2.exe](brut.apktool/apktool-lib/src/main/resources/prebuilt/windows/aapt2.exe)
- [brut.apktool/apktool-lib/src/test/java/brut/androlib/res/AaptVersionTest.java](brut.apktool/apktool-lib/src/test/java/brut/androlib/res/AaptVersionTest.java)
- [brut.apktool/apktool-lib/src/test/resources/testapp/res/values-mcc001/layouts.xml](brut.apktool/apktool-lib/src/test/resources/testapp/res/values-mcc001/layouts.xml)

</details>



## Purpose and Scope
This page documents how Apktool manages, provisions, and executes the Android Asset Packaging Tool (`aapt2`). It details the `AaptManager` class implementation for platform detection, binary extraction, and version parsing; the `AaptInvoker` pipeline for constructing and running `compile` and `link` commands; the platform-specific prebuilt binaries (`linux`, `macosx`, `windows`); and the rationale behind using custom-modified AOSP binaries.

---

## 1. Binary Provisioning and Platform Detection (`AaptManager`)

The `AaptManager` class (`brut.androlib.res.AaptManager`) is responsible for resolving the appropriate AAPT2 binary for the host operating system and architecture [brut.apktool/apktool-lib/src/main/java/brut/androlib/res/AaptManager.java:29-68](). 

### Provisioning Workflow
1. **Architecture Verification**: `AaptManager.getBinaryFile()` verifies that the runtime environment is 64-bit by invoking `SystemUtils.IS_64BIT`. If the host is 32-bit, an `AndrolibException` is thrown because 32-bit binaries are no longer supported [brut.apktool/apktool-lib/src/main/java/brut/androlib/res/AaptManager.java:37-42]().
2. **Platform Identification**: It checks host platform flags via `SystemUtils`:
   - Unix/Linux: maps to `/prebuilt/linux/aapt2` [brut.apktool/apktool-lib/src/main/java/brut/androlib/res/AaptManager.java:45-46]()
   - macOS: maps to `/prebuilt/macosx/aapt2` [brut.apktool/apktool-lib/src/main/java/brut/androlib/res/AaptManager.java:47-48]()
   - Windows: maps to `/prebuilt/windows/aapt2.exe` [brut.apktool/apktool-lib/src/main/java/brut/androlib/res/AaptManager.java:49-58]()
3. **Extraction**: The resource is extracted from the JAR classpath to a temporary file using `JarUtils.getResourceAsFile()` [brut.apktool/apktool-lib/src/main/java/brut/androlib/res/AaptManager.java:61-65]().
4. **Execution Permissions**: `AaptManager.setBinaryExecutable()` ensures the extracted file has execution privileges by setting `PosixFilePermission.OWNER_EXECUTE` on POSIX systems [brut.apktool/apktool-lib/src/main/java/brut/androlib/res/AaptManager.java:70-83]().

### Diagram: AaptManager Provisioning Flow
```mermaid
flowchart TD
    Start([AaptManager.getBinaryFile]) --> CheckArch["SystemUtils.IS_64BIT"]
    CheckArch -- "32-bit" --> Err1["Throw AndrolibException"]
    CheckArch -- "64-bit" --> CheckOS{OS Detection}
    CheckOS -- "Unix/Linux" --> PathLinux["/prebuilt/linux/aapt2"]
    CheckOS -- "macOS" --> PathMac["/prebuilt/macosx/aapt2"]
    CheckOS -- "Windows" --> PathWin["/prebuilt/windows/aapt2.exe"]
    PathLinux --> Extract["JarUtils.getResourceAsFile"]
    PathMac --> Extract
    PathWin --> Extract
    Extract --> Perms["AaptManager.setBinaryExecutable"]
    Perms --> End([Return Path binFile])
```
Sources: [brut.apktool/apktool-lib/src/main/java/brut/androlib/res/AaptManager.java:37-83]()

---

## 2. Version Detection and Parsing

To ensure compatibility, `AaptManager` can query the binary version by executing the binary with the `version` command-line argument [brut.apktool/apktool-lib/src/main/java/brut/androlib/res/AaptManager.java:85-94]().

### Key Version Methods
- `AaptManager.getBinaryVersion(Path binFile)`: Executes `[binFile.toString(), "version"]` using `SystemUtils.executeAndReturn()` and passes the output string to `getVersionFromString()` [brut.apktool/apktool-lib/src/main/java/brut/androlib/res/AaptManager.java:85-94]().
- `AaptManager.getVersionFromString(String versionStr)`: Parses the version string prefix to determine whether it corresponds to AAPT 2 (`2:` or `2.`) or AAPT 1 (`v0.`) [brut.apktool/apktool-lib/src/main/java/brut/androlib/res/AaptManager.java:96-107]().

Testing for these version strings is covered by `AaptVersionTest` [brut.apktool/apktool-lib/src/test/java/brut/androlib/res/AaptVersionTest.java:24-33]().

Sources: [brut.apktool/apktool-lib/src/main/java/brut/androlib/res/AaptManager.java:85-107](), [brut.apktool/apktool-lib/src/test/java/brut/androlib/res/AaptVersionTest.java:24-33]()

---

## 3. Command Construction and Execution (`AaptInvoker`)

`AaptInvoker` (`brut.androlib.res.AaptInvoker`) manages the two-phase resource compilation and linking process (`compile` and `link`).

### Compilation Phase (`aapt2 compile`)
If a resource directory (`resDir`) is provided, `AaptInvoker` compiles loose resource files into flat archive files (`resources.zip`).
- Arguments added:
  - `compile` subcommand
  - `-o [resZip]`
  - `--dir [resDir]`
  - `--legacy` (treats certain strict errors as warnings)
  - `--no-crunch` (if configured in `Config`)
  - `--feature-flags` (if defined in `ApkInfo`)

### Linking Phase (`aapt2 link`)
The `link` command aggregates compiled resources, the AndroidManifest, and framework includes into the final APK.
- Arguments added:
  - `link` subcommand
  - `-o [outFile]` and `--manifest [manifest]`
  - Package ID handling (`--shared-lib`, `--package-id`, `--allow-reserved-package-id`)
  - Package renaming (`--rename-resources-package`)
  - Optimization flags (`--enable-sparse-encoding`, `--enable-compact-entries`, `--keep-raw-values`)
  - Stability flags (`--no-auto-version`, `--no-version-vectors`, `--no-version-transitions`, `--no-resource-deduping`, `--no-compile-sdk-metadata`, `--warn-manifest-validation`)
  - Framework includes (`-I [includeFile]`)

### Diagram: AaptInvoker Command Construction Flow
```mermaid
graph LR
    subgraph DataSources
        AI["ApkInfo"]
        CFG["Config"]
        RI["ResourcesInfo"]
    end

    subgraph AaptInvokerLogic
        INV["AaptInvoker.invoke"]
        CMP["Compile: aapt2 compile --dir --legacy"]
        LNK["Link: aapt2 link --manifest --no-auto-version"]
    end

    AI --> RI
    RI --> INV
    CFG --> INV
    INV --> CMP
    INV --> LNK
    CMP --> EXEC1["SystemUtils.execute"]
    LNK --> EXEC2["SystemUtils.execute"]
```
Sources: [brut.apktool/apktool-lib/src/main/java/brut/androlib/res/AaptManager.java:29-108]()

---

## 4. Platform Binaries and Custom AOSP Build Rationale

Apktool bundles prebuilt AAPT2 binaries compiled from a custom AOSP fork located under `brut.apktool/apktool-lib/src/main/resources/prebuilt/`:
- Linux: `prebuilt/linux/aapt2` (64-bit ELF executable) [brut.apktool/apktool-lib/src/main/resources/prebuilt/linux/aapt2:1-2]()
- macOS: `prebuilt/macosx/aapt2` (Universal/fat binary supporting x86_64 and arm64) [brut.apktool/apktool-lib/src/main/resources/prebuilt/macosx/aapt2:1-3]()
- Windows: `prebuilt/windows/aapt2.exe` (64-bit PE/COFF executable) [brut.apktool/apktool-lib/src/main/resources/prebuilt/windows/aapt2.exe:1-3]()

### Rationale for Custom Binaries
The standard upstream AAPT2 distributed via the Android SDK enforces rigid verification checks that often fail when rebuilding modified or older APKs. The custom AOSP build process introduces modifications such as:
1. **Relaxed Validation**: Suppressing strict checks on malformed or non-standard manifest entries and resource structures via warning flags like `--warn-manifest-validation`.
2. **Static Linking**: Ensuring binaries execute cleanly across a wide range of host Linux distributions without strict glibc or shared library dependencies.

Sources: [brut.apktool/apktool-lib/src/main/resources/prebuilt/linux/aapt2:1](), [brut.apktool/apktool-lib/src/main/resources/prebuilt/macosx/aapt2:1](), [brut.apktool/apktool-lib/src/main/resources/prebuilt/windows/aapt2.exe:1]()

---

# Page: Smali/Baksmali and Third-Party Libraries

# Smali/Baksmali and Third-Party Libraries

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [brut.apktool/apktool-cli/build.gradle.kts](brut.apktool/apktool-cli/build.gradle.kts)
- [brut.apktool/apktool-cli/proguard-rules.pro](brut.apktool/apktool-cli/proguard-rules.pro)
- [brut.apktool/apktool-lib/build.gradle.kts](brut.apktool/apktool-lib/build.gradle.kts)
- [brut.apktool/apktool-lib/src/main/java/brut/androlib/res/decoder/ResXmlPullStreamDecoder.java](brut.apktool/apktool-lib/src/main/java/brut/androlib/res/decoder/ResXmlPullStreamDecoder.java)
- [brut.apktool/apktool-lib/src/test/java/brut/androlib/DoubleExtensionUnknownFileTest.java](brut.apktool/apktool-lib/src/test/java/brut/androlib/DoubleExtensionUnknownFileTest.java)
- [brut.j.util/src/main/java/brut/util/Pair.java](brut.j.util/src/main/java/brut/util/Pair.java)
- [gradle/libs.versions.toml](gradle/libs.versions.toml)

</details>



## Purpose and Scope
This document details the external library integrations utilized by Apktool, specifically focusing on `smali` and `baksmali` (sourced via the Android Tools ecosystem), R8, Google Guava, Apache Commons CLI, XmlPull, and how these dependencies are tracked in the Gradle version catalog, wired into `apktool-lib`, and encapsulated within the final distribution artifact using Shadow and R8 optimization.

---

## 1. Version Catalog and Dependency Definitions
Apktool manages all external dependencies centrally using a Gradle Version Catalog located at `gradle/libs.versions.toml`. This file defines precise version pins and module coordinates for third-party libraries [gradle/libs.versions.toml:1-22]().

```toml
[versions]
baksmali = "3.0.10"
commons_cli = "1.11.0"
guava = "33.7.2-jre"
junit = "4.13.2"
r8 = "9.1.31"
smali = "3.0.10"
xmlpull = "1.1.3.1"
xmlunit = "2.14.0"
maven-publish = "0.37.0"

[libraries]
baksmali = { module = "com.android.tools.smali:smali-baksmali", version.ref = "baksmali" }
commons_cli = { module = "commons-cli:commons-cli", version.ref = "commons_cli"}
guava = { module = "com.google.guava:guava", version.ref = "guava" }
junit = { module = "junit:junit", version.ref = "junit" }
r8 = { module = "com.android.tools:r8", version.ref = "r8" }
smali = { module = "com.android.tools.smali:smali", version.ref = "smali" }
xmlpull = { module = "xmlpull:xmlpull", version.ref = "xmlpull" }
xmlunit = { module = "org.xmlunit:xmlunit-legacy", version.ref = "xmlunit" }
```

Sources: `gradle/libs.versions.toml:1-22`

---

## 2. Smali and Baksmali Integration
Smali and baksmali serve as the underlying assembler and disassembler engines for Dalvik Executable (`.dex`) files. Apktool consumes `com.android.tools.smali:smali` and `com.android.tools.smali:smali-baksmali` (version `3.0.10`) [gradle/libs.versions.toml:2-18]() to handle modern Android runtime structures, debugging information injection, and instruction set conversions.

These libraries are directly consumed by `apktool-lib` during DEX processing stages, such as decoding classes into text representations and assembling them back into binary DEX containers.

```mermaid
graph TD
    ApkDecoderAndBuilder[""ApkDecoder & ApkBuilder""] -->|"invokes"| SmaliLib[""com.android.tools.smali:smali""]
    ApkDecoderAndBuilder -->|"invokes"| BaksmaliLib[""com.android.tools.smali:smali-baksmali""]
    SmaliLib -->|"parses/writes"| DexFiles[""dex / smali files""]
    BaksmaliLib -->|"disassembles"| DexFiles
```
*Figure 1: Smali/Baksmali integration mapping to processing components.*

Sources: `gradle/libs.versions.toml:2-18`, `brut.apktool/apktool-lib/build.gradle.kts:8-9`

---

## 3. Core Third-Party Libraries
In addition to the smali engine, Apktool relies on several robust open-source libraries for standard operations:

* **Google Guava (`com.google.guava:guava`, version `33.7.2-jre`)**: Provides collection utilities, functional primitives, and immutable data structures used throughout parsing and metadata tracking [gradle/libs.versions.toml:4]().
* **Apache Commons CLI (`commons-cli:commons-cli`, version `1.11.0`)**: Powers option parsing within `apktool-cli`, translating command-line flags into internal configuration states [gradle/libs.versions.toml:3]().
* **R8 (`com.android.tools:r8`, version `9.1.31`)**: Provides code minimization, shrinking, and compilation optimizations via `com.android.tools.r8.R8` [gradle/libs.versions.toml:6](), [brut.apktool/apktool-cli/build.gradle.kts:73]().
* **XmlPull (`xmlpull:xmlpull`, version `1.1.3.1`)**: Supplies lightweight XML pull parsing APIs used by classes like `BinaryXmlResourceParser` and `ResXmlPullStreamDecoder` to traverse and stream binary XML resources efficiently [brut.apktool/apktool-lib/src/main/java/brut/androlib/res/decoder/ResXmlPullStreamDecoder.java:30-56](), [gradle/libs.versions.toml:8]().

Sources: `gradle/libs.versions.toml:1-20`, `brut.apktool/apktool-lib/src/main/java/brut/androlib/res/decoder/ResXmlPullStreamDecoder.java:30-56`, `brut.apktool/apktool-cli/build.gradle.kts:63-85`

---

## 4. Wiring into `apktool-lib` and Shadowing
Dependencies are declared directly inside the `apktool-lib` module build configuration via implementation and API configuration blocks [brut.apktool/apktool-lib/build.gradle.kts:1-14]():

```kotlin
dependencies {
    api(project(":brut.j.common"))
    api(project(":brut.j.util"))
    api(project(":brut.j.xml"))
    api(project(":brut.j.yaml"))
    api(project(":brut.j.zip"))

    implementation(libs.baksmali)
    implementation(libs.smali)
    implementation(libs.guava)

    testImplementation(libs.junit)
    testImplementation(libs.xmlunit)
}
```

During the packaging phase handled in `apktool-cli/build.gradle.kts`, dependencies are assembled into a single executable fat jar using the `shadowJar` task and optimized/processed through the R8 engine (`com.android.tools.r8.R8`) [brut.apktool/apktool-cli/build.gradle.kts:45-85](). 

Proguard rules defined in `brut.apktool/apktool-cli/proguard-rules.pro` ensure that essential entry points and annotations (such as `brut.apktool.Main` and J2ObjC weak annotations) are preserved during optimization [brut.apktool/apktool-cli/proguard-rules.pro:1-11]():

```pro
-keep class brut.apktool.Main {
    public static void main(java.lang.String[]);
}
-keepclassmembers enum * {
    static **[] values();
    static ** valueOf(java.lang.String);
}
-dontwarn com.google.j2objc.annotations.Weak
-dontwarn com.google.j2objc.annotations.RetainedWith
```

```mermaid
graph TD
    LibsToml["libs.versions.toml"] -->|"defines versions"| LibBuild["apktool-lib/build.gradle.kts"]
    CliBuild["apktool-cli/build.gradle.kts"] -->|"configures tasks"| ShadowJarTask["shadowJar"]
    ShadowJarTask -->|"bundles dependencies"| FatJar["apktool.jar"]
    FatJar -->|"optimized via R8"| ProguardRules["proguard-rules.pro"]
```
*Figure 2: Dependency resolution, shadowing, and R8 optimization flow.*

Sources: `brut.apktool/apktool-lib/build.gradle.kts:1-14`, `brut.apktool/apktool-cli/proguard-rules.pro:1-12`, `brut.apktool/apktool-cli/build.gradle.kts:45-85`, `gradle/libs.versions.toml:1-22`

---

# Page: Utility Systems

# Utility Systems

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [brut.j.common/build.gradle.kts](brut.j.common/build.gradle.kts)
- [brut.j.util/src/main/java/brut/util/SystemUtils.java](brut.j.util/src/main/java/brut/util/SystemUtils.java)

</details>



## Purpose and Scope

This document describes the cross-cutting utility systems that support Apktool's core APK processing operations across multiple packages (`brut.j.common`, `brut.j.util`, `brut.j.xml`, `brut.j.yaml`, and `brut.j.zip`). These systems provide platform abstraction, file system virtualization, process execution, binary stream handling, configuration serialization, and resource management capabilities used throughout the codebase.

The utility systems are organized into several key modules:
- **`brut.j.common`**: Shared logging foundations and common interfaces.
- **`brut.j.util`**: Platform-agnostic OS utilities, text manipulation, and stream helpers (`TextUtils`, `BinaryDataInputStream`, `BackgroundWorker`, `SystemUtils`) [brut.util/SystemUtils.java:34-132]().
- **`brut.j.zip`**: Uniform ZIP archive and file entry access (`ZipArchive`, `ZipFileEntry`, `ZipDirEntry`, `ZipUtils`).
- **`brut.j.yaml`**: Hand-rolled YAML serialization and parsing (`YamlPullParser`, `YamlSerializer`, `YamlUtils`).

For detailed documentation on specific sub-systems, see:
- [OS and Platform Utilities](#7.1) — Detailed coverage of `SystemUtils`, `IOUtils`, `JarUtils`, `BackgroundWorker`, `BinaryDataInputStream`, `TextUtils`, `Pair`, and `Log`.
- [ZIP and File Operations (brut.j.zip)](#7.2) — Detailed coverage of `ZipArchive`, `ZipFileEntry`, `ZipDirEntry`, `ZipUtils`, and `ApkFile` integration.
- [YAML Subsystem (brut.j.yaml)](#7.3) — Detailed coverage of `YamlPullParser`, `YamlSerializer`, and `apktool.yml` configuration parsing.

Sources: [brut.util/SystemUtils.java:34-132]()

## System Architecture

The utility systems provide the foundational layer upon which APK decoding, building, and resource management logic are constructed.

Diagram: Overview of Utility Modules and Components
```mermaid
graph TB
    subgraph "Utility Subsystems"
        Common["brut.j.common"]
        Util["brut.j.util"]
        Xml["brut.j.xml"]
        Yaml["brut.j.yaml"]
        Zip["brut.j.zip"]
    end

    subgraph "Core Integration"
        ApkLib["apktool-lib"]
        ApkCli["apktool-cli"]
    end

    ApkLib --> Common
    ApkLib --> Util
    ApkLib --> Xml
    ApkLib --> Yaml
    ApkLib --> Zip
    ApkCli --> Util

    classDef default fill:none,stroke:#000,stroke-width:1px;
```

Sources: [brut.util/SystemUtils.java:34-132]()

## OS and Platform Utilities

The `brut.j.util` and `brut.j.common` modules provide platform-agnostic wrappers for common file system tasks, process execution, binary data input streams, and text manipulation [brut.util/SystemUtils.java:34-132](). Classes like `SystemUtils` handle OS detection (`IS_OS_LINUX`, `IS_OS_MAC_OSX`, `IS_OS_WINDOWS`), 64-bit architecture checks, and external process execution (`SystemUtils.execute`, `SystemUtils.executeAndReturn`) [brut.util/SystemUtils.java:38-131]().

Diagram: Natural Language Space to Code Entity Space for OS and Stream Utilities
```mermaid
graph LR
    subgraph "Natural Language Space"
        TextProcessing["Text and Color Parsing"]
        BinaryParsing["Binary Stream Traversal"]
        PlatformOps["Platform Execution and OS Detection"]
    end

    subgraph "Code Entity Space"
        TextUtilsCls["TextUtils"]
        BinInputStream["BinaryDataInputStream"]
        SysUtils["SystemUtils"]
    end

    TextProcessing --> TextUtilsCls
    BinaryParsing --> BinInputStream
    PlatformOps --> SysUtils

    classDef default fill:none,stroke:#000,stroke-width:1px;
```

For details, see [OS and Platform Utilities](#7.1).

Sources: [brut.util/SystemUtils.java:34-132]()

## ZIP and File Operations (brut.j.zip)

The `brut.j.zip` module provides a unified abstraction layer that allows Apktool to interact with APK packages and directories transparently. It includes classes like `ZipArchive`, `ZipFileEntry`, `ZipDirEntry`, and `ZipUtils` for path normalization, sanitization, and entry lookup, ensuring robust cross-platform file access without path traversal vulnerabilities.

For details, see [ZIP and File Operations (brut.j.zip)](#7.2).

Sources: [brut.util/SystemUtils.java:34-132]()

## YAML Subsystem (brut.j.yaml)

The `brut.j.yaml` module contains a lightweight, hand-rolled YAML parser and serializer designed specifically to read and write Apktool project metadata files (`apktool.yml`). It implements `YamlPullParser`, `YamlSerializer`, and `YamlUtils` to process configuration properties without heavy external dependencies, validating indentation and structure during serialization.

For details, see [YAML Subsystem (brut.j.yaml)](#7.3).

Sources: [brut.util/SystemUtils.java:34-132]()

---

# Page: OS and Platform Utilities

# OS and Platform Utilities

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [brut.apktool/apktool-lib/src/main/java/brut/androlib/res/decoder/ResNinePatchStreamDecoder.java](brut.apktool/apktool-lib/src/main/java/brut/androlib/res/decoder/ResNinePatchStreamDecoder.java)
- [brut.j.common/build.gradle.kts](brut.j.common/build.gradle.kts)
- [brut.j.util/src/main/java/brut/util/BinaryDataInputStream.java](brut.j.util/src/main/java/brut/util/BinaryDataInputStream.java)
- [brut.j.util/src/main/java/brut/util/IOUtils.java](brut.j.util/src/main/java/brut/util/IOUtils.java)
- [brut.j.util/src/main/java/brut/util/SystemUtils.java](brut.j.util/src/main/java/brut/util/SystemUtils.java)
- [brut.j.util/src/main/java/brut/util/TextUtils.java](brut.j.util/src/main/java/brut/util/TextUtils.java)

</details>



## Purpose and Scope

This document covers the platform abstraction layer in Apktool, which provides OS-agnostic utilities for file operations, process execution, platform detection, binary data input streams, and text parsing helpers. These components located across `brut.j.util` and `brut.j.common` ensure cross-platform compatibility across Windows, macOS, and Linux.

---

## Overview of Utility Subsystems

The OS and platform utilities subsystem is organized into several foundational classes that isolate platform-specific behavior and provide high-performance data manipulation primitives.

| Component | File Path | Purpose |
|-----------|-----------|---------|
| `SystemUtils` | [brut.j.util/src/main/java/brut/util/SystemUtils.java:34-132]() | Platform identification, operating system/architecture detection, and asynchronous process execution |
| `IOUtils` | [brut.j.util/src/main/java/brut/util/IOUtils.java:35-270]() | Canonical path resolution, recursive file/directory traversal, deletion, and movement |
| `BinaryDataInputStream` | [brut.j.util/src/main/java/brut/util/BinaryDataInputStream.java:31-350]() | Little-endian/big-endian binary stream reader implementing `DataInput` |
| `TextUtils` | [brut.j.util/src/main/java/brut/util/TextUtils.java:19-568]() | String manipulation, hex/color parsing, and character classification |

Sources: [brut.j.util/src/main/java/brut/util/SystemUtils.java:34-132](), [brut.j.util/src/main/java/brut/util/IOUtils.java:35-270](), [brut.j.util/src/main/java/brut/util/BinaryDataInputStream.java:31-350](), [brut.j.util/src/main/java/brut/util/TextUtils.java:19-568]()

---

## Platform Detection and Process Execution (`SystemUtils`)

The `SystemUtils` class identifies the host operating system and CPU architecture by evaluating standard Java system properties and environment variables [brut.j.util/src/main/java/brut/util/SystemUtils.java:38-60](). It also manages external process lifecycles with stream redirection.

### Platform Identification
- **OS Constants**: Evaluates `System.getProperty("os.name")` to set `IS_OS_LINUX`, `IS_OS_MAC_OSX`, and `IS_OS_WINDOWS` [brut.j.util/src/main/java/brut/util/SystemUtils.java:38-46]().
- **Bitness Detection**: Checks `PROCESSOR_ARCHITEW6432` / `PROCESSOR_ARCHITECTURE` on Windows or `sun.arch.data.model` on Unix-like systems to determine `IS_64BIT` [brut.j.util/src/main/java/brut/util/SystemUtils.java:48-60]().

### Process Execution Helpers
- **`execute(String[] cmd)`**: Spawns a process via `ProcessBuilder`, closes standard input to prevent hangs, and spawns daemon `StreamForwarder` threads to route process output and error streams through `Log.i` and `Log.w` [brut.j.util/src/main/java/brut/util/SystemUtils.java:62-81]().
- **`executeAndReturn(String[] cmd)`**: Captures combined process output into a string with a 15-second execution timeout safeguard [brut.j.util/src/main/java/brut/util/SystemUtils.java:106-131]().

Sources: [brut.j.util/src/main/java/brut/util/SystemUtils.java:34-132]()

---

## File and Directory Operations (`IOUtils`)

The `IOUtils` class provides robust path sanitization and recursive file system utilities.

### Key File Utilities
- **Canonical Path Resolution**: `toCanonicalPath(Path path)` constructs absolute paths and resolves existing portions through `toRealPath()` while handling missing tail components safely [brut.j.util/src/main/java/brut/util/IOUtils.java:39-63]().
- **Parent Directory Provisioning**: `createParentDirectories(Path path)` ensures parent directory hierarchies exist [brut.j.util/src/main/java/brut/util/IOUtils.java:97-103]().
- **Recursive Delete**: `deleteDirectory(Path path)` walks file trees to delete files and subdirectories post-order [brut.j.util/src/main/java/brut/util/IOUtils.java:105-128]().
- **Directory Movement**: `moveDirectory(Path src, Path dest)` safely moves directory structures recursively with destination validation [brut.j.util/src/main/java/brut/util/IOUtils.java:130-170]().

Sources: [brut.j.util/src/main/java/brut/util/IOUtils.java:35-270]()

---

## Binary Data Stream Reading (`BinaryDataInputStream`)

Apktool requires specialized binary reading capabilities for parsing Android binary formats (like `resources.arsc` and compiled binary XML), which are predominantly little-endian. `BinaryDataInputStream` extends `FilterInputStream` and implements `DataInput` [brut.j.util/src/main/java/brut/util/BinaryDataInputStream.java:31-350]().

Key capabilities include:
- **`jumpTo(long pos)`**: Moves the stream forward to an absolute position, guarding against illegal backwards jumps [brut.j.util/src/main/java/brut/util/BinaryDataInputStream.java:80-93]().
- **Primitive and Array Readers**: Reads signed/unsigned bytes, shorts, ints, and longs (`readIntArray`, `readShortArray`, etc.) respecting the configured `ByteOrder` [brut.j.util/src/main/java/brut/util/BinaryDataInputStream.java:121-143]().
- **String Decoders**: `readAscii(int len)` and `readUtf16(int len)` read fixed-length or null-terminated character buffers [brut.j.util/src/main/java/brut/util/BinaryDataInputStream.java:145-175]().

Sources: [brut.j.util/src/main/java/brut/util/BinaryDataInputStream.java:31-350]()

---

## Text and Parsing Utilities (`TextUtils`)

The `TextUtils` class provides helper functions for string inspection, suffix matching, character classification, hexadecimal decoding, and color parsing.

- **`matchSuffix(CharSequence text, String... suffixes)`**: Evaluates whether a character sequence ends with any of the supplied suffix strings [brut.j.util/src/main/java/brut/util/TextUtils.java:68-91]().
- **`countMatches(CharSequence text, char ch)`**: Counts occurrences of a target character within a text sequence [brut.j.util/src/main/java/brut/util/TextUtils.java:93-101]().
- **`isPrintableChar(char ch)`**: Validates whether a character falls within printable Unicode ranges [brut.j.util/src/main/java/brut/util/TextUtils.java:103-106]().
- **`parseColor(CharSequence text)`**: Decodes Android hex color strings (`#RGB`, `#ARGB`, `#RRGGBB`, `#AARRGGBB`) into integer color values [brut.j.util/src/main/java/brut/util/TextUtils.java:121-151]().

Sources: [brut.j.util/src/main/java/brut/util/TextUtils.java:19-568]()

---

## Code Entity Mappings

The following diagrams bridge natural language utility concepts to their concrete implementation classes within `brut.j.util`.

Diagram: "PlatformUtilitiesCodeMapping"
```mermaid
graph LR
    PlatformDetection["Platform Detection"] --> SystemUtilsClass["brut.util.SystemUtils"]
    FileAndProcess["File & Process Operations"] --> IOUtilsClass["brut.util.IOUtils"]
    BinaryStreams["Binary Stream Reading"] --> BinaryDataInputStreamClass["brut.util.BinaryDataInputStream"]
    TextParsing["Text & Color Parsing"] --> TextUtilsClass["brut.util.TextUtils"]
    
    subgraph Code_Entity_Space
        SystemUtilsClass
        IOUtilsClass
        BinaryDataInputStreamClass
        TextUtilsClass
    end
```
Sources: [brut.j.util/src/main/java/brut/util/SystemUtils.java:34-132](), [brut.j.util/src/main/java/brut/util/IOUtils.java:35-270](), [brut.j.util/src/main/java/brut/util/BinaryDataInputStream.java:31-350](), [brut.j.util/src/main/java/brut/util/TextUtils.java:19-568]()

Diagram: "ProcessExecutionAndStreamFlow"
```mermaid
graph TB
    subgraph Execution_Pipeline
        exec["SystemUtils.execute(String[] cmd)"]
        PB["ProcessBuilder"]
        SF_OUT["StreamForwarder OUTPUT"]
        SF_ERR["StreamForwarder ERROR"]
        Wait["process.waitFor()"]
    end
    
    exec --> PB
    PB --> SF_OUT
    PB --> SF_ERR
    SF_OUT --> Wait
    SF_ERR --> Wait
```
Sources: [brut.j.util/src/main/java/brut/util/SystemUtils.java:62-81]()

---

# Page: ZIP and File Operations (brut.j.zip)

# ZIP and File Operations (brut.j.zip)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [brut.apktool/apktool-lib/src/main/java/brut/androlib/ApkFile.java](brut.apktool/apktool-lib/src/main/java/brut/androlib/ApkFile.java)
- [brut.apktool/apktool-lib/src/main/java/brut/androlib/res/xml/ResXmlUtils.java](brut.apktool/apktool-lib/src/main/java/brut/androlib/res/xml/ResXmlUtils.java)
- [brut.apktool/apktool-lib/src/test/java/brut/androlib/BaseTest.java](brut.apktool/apktool-lib/src/test/java/brut/androlib/BaseTest.java)
- [brut.j.zip/build.gradle.kts](brut.j.zip/build.gradle.kts)
- [brut.j.zip/src/main/java/brut/zip/ZipArchive.java](brut.j.zip/src/main/java/brut/zip/ZipArchive.java)
- [brut.j.zip/src/main/java/brut/zip/ZipArchiveEntry.java](brut.j.zip/src/main/java/brut/zip/ZipArchiveEntry.java)
- [brut.j.zip/src/main/java/brut/zip/ZipUtils.java](brut.j.zip/src/main/java/brut/zip/ZipUtils.java)

</details>



This document describes the `brut.j.zip` module and its integration with `ApkFile`, providing a high-performance, memory-efficient, and secure virtual archive layer for inspecting, navigating, and extracting ZIP archives and APK containers within Apktool.

For OS-level platform detection and JAR resource extraction, see [7.1 OS and Platform Utilities](). For resource-specific file decoding, see [4.3 Resource File Decoding]().

---

## 1. Overview of `brut.j.zip` and Architecture

The `brut.j.zip` package abstracts standard Java ZIP operations (`java.util.zip.ZipFile`) into structured container and entry wrappers: `ZipArchive` and `ZipArchiveEntry` [brut.j.zip/src/main/java/brut/zip/ZipArchive.java:34-44](), [brut.j.zip/src/main/java/brut/zip/ZipArchiveEntry.java:30-42](). It works in tandem with `ApkFile` in `apktool-lib` to provide uniform access to APK structures [brut.apktool/apktool-lib/src/main/java/brut/androlib/ApkFile.java:33-40]().

```mermaid
classDiagram
    class ApkFile {
        -Path mPath
        -ZipArchive mArchive
        -ApkInfo mApkInfo
        +ensureOpen()
        +getEntry(String name) ZipArchiveEntry
        +extract(Path dest)
    }

    class ZipArchive {
        -Path mPath
        -ZipFile mZip
        -Map~String, ZipArchiveEntry~ mEntries
        -ZipArchiveEntry[] mSortedEntries
        -boolean mClosed
        +ensureLoaded()
        +hasEntry(String name) boolean
        +getEntry(String name) ZipArchiveEntry
        +entries(String prefix) Stream
        +extract(Path dest)
    }

    class ZipArchiveEntry {
        -ZipArchive mArchive
        -String mName
        -ZipEntry mEntry
        +getInputStream() InputStream
        +getData() byte[]
        +extract(Path dest)
    }

    class ZipUtils {
        +normalizeForFs(String name) String
    }

    ApkFile --> ZipArchive : "owns and delegates to"
    ZipArchive --> ZipArchiveEntry : "contains entries"
    ZipArchive ..> ZipUtils : "sanitizes via"
```

**Diagram: ZIP Subsystem Code Entity Mapping**
```mermaid
graph TD
    Subsystem[""ZIP Virtual File System""] -->|Container Handle| ZA["brut.zip.ZipArchive"]
    Subsystem -->|File Entry Object| ZAE["brut.zip.ZipArchiveEntry"]
    Subsystem -->|Path Sanitizer| ZU["brut.zip.ZipUtils"]
    Subsystem -->|Missing Entry Exception| ZNSE["brut.zip.ZipNoSuchEntryException"]
    Subsystem -->|APK Facade| AF["brut.androlib.ApkFile"]

    AF -->|Delegates to| ZA
    ZA -->|Wraps entries in| ZAE
    ZA -->|Sanitizes paths with| ZU
```

Sources: [brut.j.zip/src/main/java/brut/zip/ZipArchive.java:34-86](), [brut.j.zip/src/main/java/brut/zip/ZipArchiveEntry.java:30-42](), [brut.apktool/apktool-lib/src/main/java/brut/androlib/ApkFile.java:33-79]()

---

## 2. `ZipArchive` and `ZipArchiveEntry` Implementation

`ZipArchive` acts as a `Closeable` container around `java.util.zip.ZipFile` [brut.j.zip/src/main/java/brut/zip/ZipArchive.java:34-65](). To optimize performance when inspecting APKs, `ZipArchive` defers loading entry maps until an explicit query or extraction method is invoked (`ensureLoaded()`) [brut.j.zip/src/main/java/brut/zip/ZipArchive.java:67-86]().

### Lazy Loading and Sorted Indexing
When `ensureLoaded()` runs, it iterates over all ZIP entries, skips directories, registers files into a `HashMap`, and logs any duplicate entry names [brut.j.zip/src/main/java/brut/zip/ZipArchive.java:67-86](). 
For prefix-based queries (e.g., finding all resources under `res/`), `ZipArchive` maintains a sorted array of entries (`sortedEntries()`) and utilizes binary search (`lowerBound`) to locate ranges efficiently [brut.j.zip/src/main/java/brut/zip/ZipArchive.java:88-143]().

```mermaid
sequenceDiagram
    participant Caller as "Client Code"
    participant ZA as "ZipArchive"
    participant ZF as "ZipFile"
    participant ZAE as "ZipArchiveEntry"

    Caller->>ZA: entries("res/")
    ZA->>ZA: ensureLoaded()
    alt mEntries == null
        ZA->>ZF: entries()
        loop For each ZipEntry
            ZA-->>ZAE: new ZipArchiveEntry(...)
        end
    end
    ZA->>ZA: sortedEntries() & binary search
    ZA-->>Caller: Stream<ZipArchiveEntry>
```

Sources: [brut.j.zip/src/main/java/brut/zip/ZipArchive.java:67-143](), [brut.j.zip/src/main/java/brut/zip/ZipArchiveEntry.java:30-50]()

---

## 3. Path Normalization, Sanitization, and Security (`ZipUtils`)

`ZipUtils.normalizeForFs(String name)` performs rigorous input validation and path sanitization to prevent path traversal vulnerabilities (such as `..` sequences or absolute paths) when extracting archives across different operating systems [brut.j.zip/src/main/java/brut/zip/ZipUtils.java:36-118]().

### Normalization and Security Rules
1. **Empty Checks**: Throws an `IllegalArgumentException` if the entry name is empty [brut.j.zip/src/main/java/brut/zip/ZipUtils.java:37-40]().
2. **Absolute Path Rejection**: Rejects paths starting with `/` or Windows drive letters (e.g., `C:`) [brut.j.zip/src/main/java/brut/zip/ZipUtils.java:41-43,120-124]().
3. **Null Byte Prevention**: Rejects entry names containing null characters (`\0`) [brut.j.zip/src/main/java/brut/zip/ZipUtils.java:49-51]().
4. **Slash & Segment Normalization**: Rewrites backslashes to platform separators on Windows, collapses repeated slashes, drops `.` segments, and throws an exception on `..` traversal segments [brut.j.zip/src/main/java/brut/zip/ZipUtils.java:52-77]().
5. **Windows Device Names & PUA**: Detects and rejects reserved Windows device names (e.g., `CON`, `NUL`, `AUX`) and reserved characters mapped to Private Use Area (PUA) codepoints [brut.j.zip/src/main/java/brut/zip/ZipUtils.java:78-98]().

```mermaid
graph TD
    Input["Raw ZIP Entry Name"] --> CheckEmpty["Empty?"]
    CheckEmpty -->|Yes| Err1["IllegalArgumentException"]
    CheckEmpty -->|No| CheckAbs["Absolute Path / Drive?"]
    CheckAbs -->|Yes| Err2["IllegalArgumentException"]
    CheckAbs -->|No| CheckNull["Contains \\0?"]
    CheckNull -->|Yes| Err3["IllegalArgumentException"]
    CheckNull -->|No| CheckTraversal["Contains '..' segment?"]
    CheckTraversal -->|Yes| Err4["IllegalArgumentException"]
    CheckTraversal -->|No| Normalize["Normalize slashes, drop '.' segments"]
    Normalize --> Output["Clean FS-Safe Path"]
```

Sources: [brut.j.zip/src/main/java/brut/zip/ZipUtils.java:36-124]()

---

## 4. Uniform APK and Directory Access via `ApkFile`

`ApkFile` serves as Apktool's primary abstraction for reading APK containers [brut.apktool/apktool-lib/src/main/java/brut/androlib/ApkFile.java:33-40](). It wraps `ZipArchive` and provides constants for reproducible builds (`TIME_LOCAL` set to `2009-01-01` and `TIME_MILLIS`) [brut.apktool/apktool-lib/src/main/java/brut/androlib/ApkFile.java:34-40]().

Methods like `hasEntries()`, `getEntry(String name)`, and `extract(Path dest)` transparently open the underlying `ZipArchive` lazily and delegate calls while wrapping IO exceptions into `AndrolibException` [brut.apktool/apktool-lib/src/main/java/brut/androlib/ApkFile.java:71-125]().

Sources: [brut.apktool/apktool-lib/src/main/java/brut/androlib/ApkFile.java:33-130]()

---

# Page: YAML Subsystem (brut.j.yaml)

# YAML Subsystem (brut.j.yaml)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [brut.apktool/apktool-lib/src/test/java/brut/androlib/meta/ApkInfoSerializationTest.java](brut.apktool/apktool-lib/src/test/java/brut/androlib/meta/ApkInfoSerializationTest.java)
- [brut.apktool/apktool-lib/src/test/resources/meta/serialization.yml](brut.apktool/apktool-lib/src/test/resources/meta/serialization.yml)
- [brut.j.yaml/src/main/java/brut/yaml/YamlPullParser.java](brut.j.yaml/src/main/java/brut/yaml/YamlPullParser.java)
- [brut.j.yaml/src/main/java/brut/yaml/YamlSerializable.java](brut.j.yaml/src/main/java/brut/yaml/YamlSerializable.java)
- [brut.j.yaml/src/main/java/brut/yaml/YamlSerializer.java](brut.j.yaml/src/main/java/brut/yaml/YamlSerializer.java)
- [brut.j.yaml/src/main/java/brut/yaml/YamlSyntaxException.java](brut.j.yaml/src/main/java/brut/yaml/YamlSyntaxException.java)
- [brut.j.yaml/src/main/java/brut/yaml/YamlUtils.java](brut.j.yaml/src/main/java/brut/yaml/YamlUtils.java)

</details>



## Purpose and Scope

The `brut.j.yaml` module provides a hand-rolled, lightweight YAML parsing and serialization engine specifically tailored for Apktool's metadata file (`apktool.yml`). Because standard third-party YAML libraries can be heavy, complex, or prone to classpath conflicts when shaded into fat JARs, Apktool implements a custom, zero-dependency subset parser and serializer (`YamlPullParser`, `YamlSerializer`, and `YamlUtils`) with strict indentation validation (`YamlSyntaxException`) and domain object binding (`YamlSerializable`).

This document details the classes, parsing state machine, indentation rules, escaping logic, and how metadata flows through the YAML subsystem.

Sources: `brut.j.yaml/src/main/java/brut/yaml/YamlPullParser.java:30-44](), [brut.j.yaml/src/main/java/brut/yaml/YamlSerializer.java:29-36](), [brut.j.yaml/src/main/java/brut/yaml/YamlSerializable.java:21-25](), [brut.j.yaml/src/main/java/brut/yaml/YamlSyntaxException.java:19-24`()

---

## 1. Module Structure and Core Classes

The YAML subsystem is housed under the `brut.yaml` package within the `brut.j.yaml` sub-project, depending only on `brut.j.util` for shared text handling.

| Class / Interface | Role / Description |
| --- | --- |
| `YamlPullParser` | Stream-based line parser that reads YAML documents, maintains block depths, detects sequence vs. mapping types, and handles lookaheads (`[brut.j.yaml/src/main/java/brut/yaml/YamlPullParser.java:30-44]()`). |
| `YamlSerializer` | Stream-based writer that outputs hierarchical maps, sequences, primitives, and custom `YamlSerializable` objects with uniform indentation (`[brut.j.yaml/src/main/java/brut/yaml/YamlSerializer.java:29-36]()`). |
| `YamlSerializable` | Interface implemented by domain metadata classes to self-deserialize via `YamlPullParser` and serialize via `YamlSerializer` (`[brut.j.yaml/src/main/java/brut/yaml/YamlSerializable.java:21-25]()`). |
| `YamlSyntaxException` | Specialized `RuntimeException` thrown upon structural formatting violations, tracking the exact line number where the error occurred (`[brut.j.yaml/src/main/java/brut/yaml/YamlSyntaxException.java:19-24]()`). |

```mermaid
graph TD
    subgraph subcode["Code Entity Space"]
        YamlPullParser["YamlPullParser"] --> YamlSyntaxException["YamlSyntaxException"]
        YamlSerializer["YamlSerializer"] --> YamlSerializable["YamlSerializable"]
        YamlPullParser -.-> YamlSerializable
    end

    subgraph natural["Natural Language Space"]
        N1["Stream Reading & Block Indentation Validation"] --> YamlPullParser
        N2["Hierarchical Object Writing"] --> YamlSerializer
    end

    style YamlPullParser fill:none,stroke:#333,stroke-width:2px
    style YamlSerializer fill:none,stroke:#333,stroke-width:2px
    style YamlSerializable fill:none,stroke:#333,stroke-width:2px
    style YamlSyntaxException fill:none,stroke:#333,stroke-width:2px
```
*Title: YAML Subsystem Entity Architecture*  
Sources: `[brut.j.yaml/src/main/java/brut/yaml/YamlPullParser.java:30-44](), [brut.j.yaml/src/main/java/brut/yaml/YamlSerializer.java:29-36](), [brut.j.yaml/src/main/java/brut/yaml/YamlSerializable.java:21-25](), [brut.j.yaml/src/main/java/brut/yaml/YamlSyntaxException.java:19-24`()

---

## 2. Parsing Engine (`YamlPullParser`)

`YamlPullParser` processes an input stream line by line using a buffered reader (`[brut.j.yaml/src/main/java/brut/yaml/YamlPullParser.java:31]()`). It tracks indentation levels using an internal stack of `Block` objects to differentiate between nested mappings (`Block.MAP`) and sequences (`Block.SEQ`).

### Key Parsing Behaviors
* **Comment Removal**: Strips full-line comments starting with `#` and inline comments where the `#` is preceded by whitespace (`[brut.j.yaml/src/main/java/brut/yaml/YamlPullParser.java:64-85]()`).
* **Indentation Validation**: Enforces that only spaces are used for indentation (`[brut.j.yaml/src/main/java/brut/yaml/YamlPullParser.java:97-104]()`). If tab characters or inconsistent block indentations are encountered, a `YamlSyntaxException` is immediately thrown with the current line counter (`[brut.j.yaml/src/main/java/brut/yaml/YamlSyntaxException.java:19-24]()`).
* **Lookahead Buffer**: Maintains `mCurrent` and `mLookahead` entry states to peek at upcoming token pairs during deserialization (`[brut.j.yaml/src/main/java/brut/yaml/YamlPullParser.java:35-36]()`).

```mermaid
graph TD
    Start["InputStream"] --> Read["BufferedReader.readLine"]
    Read --> CheckEmpty{"Empty or Comment?"}
    CheckEmpty -- Yes --> Read
    CheckEmpty -- No --> ValIndent{"Indentation Check"}
    ValIndent -- "Has Tabs" --> Err["YamlSyntaxException"]
    ValIndent -- "Valid Spaces" --> BlockMatch{"Match Block Stack Depth"}
    BlockMatch --> MapSeq{"Map or Sequence Item?"}
    MapSeq --> Emit["Yield Entry to Consumer"]

    style Start fill:none,stroke:#333,stroke-width:2px
    style Read fill:none,stroke:#333,stroke-width:2px
    style CheckEmpty fill:none,stroke:#333,stroke-width:2px
    style ValIndent fill:none,stroke:#333,stroke-width:2px
    style Err fill:none,stroke:#333,stroke-width:2px
    style BlockMatch fill:none,stroke:#333,stroke-width:2px
    style MapSeq fill:none,stroke:#333,stroke-width:2px
    style Emit fill:none,stroke:#333,stroke-width:2px
```
*Title: YamlPullParser Execution Flow*  
Sources: `[brut.j.yaml/src/main/java/brut/yaml/YamlPullParser.java:30-168`()

---

## 3. Serialization Engine (`YamlSerializer`)

`YamlSerializer` writes structured configuration states to an `OutputStream` using a `BufferedWriter` (`[brut.j.yaml/src/main/java/brut/yaml/YamlSerializer.java:29-36]()`). It maintains a depth counter (`mDepth`) to automatically emit double-space indentation increments for nested maps and lists (`[brut.j.yaml/src/main/java/brut/yaml/YamlSerializer.java:31-61]()`).

### Supported Write Operations
* **Primitives**: `writeString`, `writeInt`, `writeBool` write key-value pairs with automatic value formatting and escaping (`[brut.j.yaml/src/main/java/brut/yaml/YamlSerializer.java:74-84]()`).
* **Objects**: `writeObject` accepts custom `YamlSerializable` objects or lambda consumers to recursively increment block depth (`[brut.j.yaml/src/main/java/brut/yaml/YamlSerializer.java:90-105]()`).
* **Collections & Maps**: `writeStringMap`, `writeIntMap`, `writeBoolMap`, and collection sequences (`writeStringSeq`, `writeIntSeq`) iterate over entries, formatting each line with correct indentation and sequence markers (`-`) (`[brut.j.yaml/src/main/java/brut/yaml/YamlSerializer.java:107-150]()`).

```mermaid
graph TD
    ClientCode["Config Object"] --> YamlSerializer["YamlSerializer.writeObject"]
    YamlSerializer --> Indent["writeIndent"]
    Indent --> Key["encodeKey"]
    Key --> ValChoice{"Value Type"}
    ValChoice -- "Primitive" --> EscVal["YamlUtils.encodeString"]
    ValChoice -- "Collection" --> Recurse["Increment Depth and Write Children"]
    EscVal --> Output["BufferedWriter.write"]
    Recurse --> Output

    style ClientCode fill:none,stroke:#333,stroke-width:2px
    style YamlSerializer fill:none,stroke:#333,stroke-width:2px
    style Indent fill:none,stroke:#333,stroke-width:2px
    style Key fill:none,stroke:#333,stroke-width:2px
    style ValChoice fill:none,stroke:#333,stroke-width:2px
    style EscVal fill:none,stroke:#333,stroke-width:2px
    style Recurse fill:none,stroke:#333,stroke-width:2px
    style Output fill:none,stroke:#333,stroke-width:2px
```
*Title: YamlSerializer Data Flow*  
Sources: `[brut.j.yaml/src/main/java/brut/yaml/YamlSerializer.java:29-150`()

---

## 4. String Escaping and Utilities (`YamlUtils`)

`YamlUtils` handles conversion between raw Java strings and YAML-compliant representations (`[brut.j.yaml/src/main/java/brut/yaml/YamlUtils.java:21-149]()`). 

* **`encodeString(String str)`**: Detects control characters, leading/trailing whitespace, quotes, and non-printable characters, mapping them to standard YAML escape sequences (e.g., `\n`, `\t`) or Java-style Unicode escapes (`\uXXXX`) (`[brut.j.yaml/src/main/java/brut/yaml/YamlUtils.java:25-149]()`). If special characters or control codes are found, the string is wrapped in single or double quotes.
* **`decodeString(String str)`**: Reverses the escaping process when parsing quoted strings back into Java runtime values (`[brut.j.yaml/src/main/java/brut/yaml/YamlUtils.java:151-175]()`).

Sources: `[brut.j.yaml/src/main/java/brut/yaml/YamlUtils.java:21-175`()

---

## 5. Metadata Integration and Indentation Validation (`apktool.yml`)

The primary consumer of `brut.j.yaml` is Apktool's metadata serialization layer (`ApkInfo`), which reads and writes `apktool.yml` during decoding and building processes as validated by integration tests like `ApkInfoSerializationTest` (`[brut.apktool/apktool-lib/src/test/java/brut/androlib/meta/ApkInfoSerializationTest.java:29-36]()`).

### Syntax Validation and Error Handling
Because `apktool.yml` structure is rigid, formatting errors like incorrect indentation or mixing tabs and spaces cause `YamlPullParser` to throw `YamlSyntaxException` (`[brut.j.yaml/src/main/java/brut/yaml/YamlPullParser.java:97-104]()`). For example, when invalid indentation or tabs are utilized, `YamlSyntaxException` catches the discrepancy and reports the exact line number (`[brut.j.yaml/src/main/java/brut/yaml/YamlSyntaxException.java:19-24]()`):

```java
throw new YamlSyntaxException(mPosition, "Only spaces can be used for indentation.");
```

Sources: `[brut.apktool/apktool-lib/src/test/java/brut/androlib/meta/ApkInfoSerializationTest.java:29-36](), [brut.apktool/apktool-lib/src/test/resources/meta/serialization.yml:1-23](), [brut.j.yaml/src/main/java/brut/yaml/YamlPullParser.java:97-104](), [brut.j.yaml/src/main/java/brut/yaml/YamlSyntaxException.java:19-24`()

---

# Page: Build System

# Build System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [brut.j.util/build.gradle.kts](brut.j.util/build.gradle.kts)
- [build.gradle.kts](build.gradle.kts)
- [settings.gradle.kts](settings.gradle.kts)

</details>



This document provides a high-level overview of Apktool's Gradle-based build system, its multi-module architecture, and the automated processes for generating optimized artifacts.

For detailed technical specifications, refer to the child pages:
- [Gradle Build Configuration](#8.1) — Build scripts, module structure, and task details.
- [Gradle Wrapper](#8.2) — Wrapper lifecycle and security.
- [Dependency Management](#8.3) — Version catalogs and external library resolution.
- [Release Process](#8.4) — Versioning logic, signing, and publishing workflows.

## Project Structure

Apktool is organized into a multi-module hierarchy defined in `settings.gradle.kts` [settings.gradle.kts:7-10](). The `apktool-cli` module serves as the final aggregation point, depending on `apktool-lib`, which in turn depends on foundational `brut.j.*` utility modules.

### Code Entity Mapping: Modules to Build Logic
The following diagram illustrates how the logical system components map to specific Gradle modules and their internal dependency relationships.

Title: Module Dependency and Build File Mapping
```mermaid
graph TD
    subgraph "Application Layer"
        CLI[":brut.apktool:apktool-cli"]:::code
    end

    subgraph "Core Logic Layer"
        LIB[":brut.apktool:apktool-lib"]:::code
    end

    subgraph "Foundation Layer (brut.j.*)"
        COMMON[":brut.j.common"]:::code
        UTIL[":brut.j.util"]:::code
        XML[":brut.j.xml"]:::code
        YAML[":brut.j.yaml"]:::code
        ZIP[":brut.j.zip"]:::code
    end

    CLI -- "implementation" --> LIB
    LIB -- "api" --> COMMON
    LIB -- "api" --> UTIL
    LIB -- "api" --> XML
    LIB -- "api" --> YAML
    LIB -- "api" --> ZIP
    
    UTIL -- "implementation" --> COMMON
    
    classDef code font-family:monospace,fill:none,stroke-dasharray: 5 5
```
Sources: [settings.gradle.kts:7-10](), [brut.j.util/build.gradle.kts:1-4]()

## Gradle Configuration and Wrapper

The project uses the Gradle Kotlin DSL (`.gradle.kts`) for all build scripts. Consistency across environments is maintained via the Gradle Wrapper, which is configured to use the `ALL` distribution type [build.gradle.kts:148-150]().

- **Java Compatibility**: Building requires JDK 17 or newer [build.gradle.kts:12-14](), but bytecode compatibility targets Java 8 via the `release` property in `JavaCompile` tasks [build.gradle.kts:82-86]().
- **Testing Infrastructure**: The build supports running tests on older JVM versions via the `testJdkVersion` property, using the `foojay-resolver-convention` toolchain plugin [build.gradle.kts:114-132](), [settings.gradle.kts:1-4]().
- **Toolchain Management**: Subprojects are configured to use a Java 17 toolchain for compilation [build.gradle.kts:76-80]().

For details, see [Gradle Build Configuration](#8.1) and [Gradle Wrapper](#8.2).

## Artifact Generation Pipeline

Apktool produces executable artifacts through a pipeline involving compilation, resource expansion, and packaging. The default build tasks are specified as `build`, `shadowJar`, and `proguard` [build.gradle.kts:10-10]().

### Code Entity Mapping: Task Pipeline
The following diagram maps the natural language "Build Pipeline" to specific Gradle `Task` entities and versioning logic defined in the root build script.

Title: Artifact Generation Pipeline (Tasks to Entities)
```mermaid
flowchart LR
    subgraph "Source Space"
        SRC["Java/Resources"]
        GIT[".git metadata"]
    end

    subgraph "Task Space"
        T1["gitDescribe"]:::task
        T2["shadowJar"]:::task
        T3["proguard"]:::task
    end

    subgraph "Artifact Space"
        VER["apktoolVersion"]
        FAT["apktool-cli-all.jar"]
        FINAL["apktool.jar"]
    end

    GIT --> T1
    T1 -- "git describe --tags" --> VER
    SRC --> T2
    VER --> T2
    T2 -- "Aggregate RuntimeDeps" --> FAT
    FAT --> T3
    T3 -- "Optimization" --> FINAL

    classDef task font-family:monospace,fill:none
```
Sources: [build.gradle.kts:10-10](), [build.gradle.kts:17-26](), [build.gradle.kts:40-55]()

## Dependency Management

External libraries are managed via a Version Catalog [settings.gradle.kts:12-16](). This centralizes versions for critical components like Guava and common libraries.

| Dependency | Purpose | Module Usage |
|------------|---------|--------------|
| `guava` | Google core libraries | `brut.j.util` [brut.j.util/build.gradle.kts:1-4]() |

For details, see [Dependency Management](#8.3).

## Release and Publishing

The release process involves dynamic versioning based on Git tags. If the `release` task is not in the start parameters, the system defaults to a `SNAPSHOT` build [build.gradle.kts:39-50]().

- **Versioning Logic**: The build script executes `git describe --tags` [build.gradle.kts:17-26]() and `git rev-parse --abbrev-ref HEAD` [build.gradle.kts:28-37]() to determine the `gitRevision` and `apktoolVersion`.
- **Publishing**: Library modules apply a specialized `publishing.gradle` script to handle Maven Central deployment [build.gradle.kts:134-142]().
- **Official Releases**: The `release` task [build.gradle.kts:144-146]() triggers the production of non-snapshot versions using the base version defined in the script [build.gradle.kts:3-4](), [build.gradle.kts:51-55]().

For details, see [Release Process](#8.4).

Sources: [build.gradle.kts:3-150](), [settings.gradle.kts:1-16](), [brut.j.util/build.gradle.kts:1-4]()

---

# Page: Gradle Build Configuration

# Gradle Build Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [brut.apktool/apktool-cli/build.gradle.kts](brut.apktool/apktool-cli/build.gradle.kts)
- [brut.apktool/apktool-lib/build.gradle.kts](brut.apktool/apktool-lib/build.gradle.kts)
- [brut.apktool/apktool-lib/src/test/java/brut/androlib/DoubleExtensionUnknownFileTest.java](brut.apktool/apktool-lib/src/test/java/brut/androlib/DoubleExtensionUnknownFileTest.java)
- [brut.j.util/build.gradle.kts](brut.j.util/build.gradle.kts)
- [brut.j.util/src/main/java/brut/util/Pair.java](brut.j.util/src/main/java/brut/util/Pair.java)
- [build.gradle.kts](build.gradle.kts)
- [settings.gradle.kts](settings.gradle.kts)

</details>



## Purpose and Scope

This document covers the Gradle-based build system for Apktool, including the multi-module project structure, build task definitions, version management strategy, Java 8 compatibility enforcement, version injection, and test JDK toolchains. For information about the Gradle Wrapper system itself, see [8.2 Gradle Wrapper](). For dependency version details, see [8.3 Dependency Management](). For the release and publishing workflow, see [8.4 Release Process]().

Sources: [build.gradle.kts:1-150](), [settings.gradle.kts:1-16]()

## Project Structure

Apktool is organized as a multi-module Gradle project with utility modules (`brut.j.*`) and application modules (`apktool-lib`, `apktool-cli`).

Title: Apktool Module Dependency Graph
```mermaid
graph TB
    Root["Root Project<br/>settings.gradle.kts"]
    
    subgraph "Utility Modules (brut.j.*)"
        Common["brut.j.common"]
        Util["brut.j.util"]
        XML["brut.j.xml"]
        YAML["brut.j.yaml"]
        ZIP["brut.j.zip"]
    end
    
    subgraph "Application Modules"
        Lib["apktool-lib<br/>brut.apktool/apktool-lib"]
        CLI["apktool-cli<br/>brut.apktool/apktool-cli"]
    end
    
    Root --> Common
    Root --> Util
    Root --> XML
    Root --> YAML
    Root --> ZIP
    Root --> Lib
    Root --> CLI
    
    Lib --> Common
    Lib --> Util
    Lib --> XML
    Lib --> YAML
    Lib --> ZIP
    
    CLI --> Lib
```
Sources: [settings.gradle.kts:7-10](), [brut.apktool/apktool-lib/build.gradle.kts:2-6](), [brut.apktool/apktool-cli/build.gradle.kts:9-13]()

**Module Structure Declaration**

The module hierarchy is defined in `settings.gradle.kts` [settings.gradle.kts:7-10]().

| Module | Path | Purpose |
|--------|------|---------|
| `brut.j.common` | Root level | Base utility classes and exceptions |
| `brut.j.util` | Root level | File, stream, and OS utilities [brut.j.util/build.gradle.kts:1-4]() |
| `brut.j.xml` | Root level | XML parsing and serialization utilities |
| `brut.j.yaml` | Root level | YAML configuration support for `apktool.yml` |
| `brut.j.zip` | Root level | ZIP file abstractions and handling |
| `apktool-lib` | `brut.apktool/apktool-lib` | Core APK processing logic [brut.apktool/apktool-lib/build.gradle.kts:1-16]() |
| `apktool-cli` | `brut.apktool/apktool-cli` | CLI entry point and argument parsing [brut.apktool/apktool-cli/build.gradle.kts:1-30]() |

Sources: [settings.gradle.kts:7-10](), [brut.apktool/apktool-lib/build.gradle.kts:1-16](), [brut.apktool/apktool-cli/build.gradle.kts:1-30](), [brut.j.util/build.gradle.kts:1-4]()

## Version Management

### Project Versioning Strategy

Apktool uses a Git-based versioning scheme that distinguishes between release builds and snapshot builds. The version is computed dynamically at build time using the `gitDescribe` and `gitBranch` lazy properties in `build.gradle.kts` [build.gradle.kts:17-37]().

Title: Version Injection Data Flow
```mermaid
graph LR
    GitRepo["Git Repository"]
    
    subgraph "Version Calculation (build.gradle.kts)"
        CheckTask["startParameter.taskNames"]
        
        subgraph "Release Build"
            RelVer["apktoolVersion = version - suffix"]
            RelRev["gitRevision = ''"]
        end
        
        subgraph "Snapshot Build"
            GitDesc["gitDescribe: git describe --tags"]
            GitBranch["gitBranch: git rev-parse --abbrev-ref HEAD"]
            SnapVer["apktoolVersion = hash - SNAPSHOT"]
            SnapRev["gitRevision = hash"]
        end
    end
    
    GitRepo --> CheckTask
    CheckTask -->|"'release' in taskNames"| RelVer
    CheckTask -->|"default"| GitDesc
    GitDesc --> SnapVer
    GitBranch --> SnapVer
    GitDesc --> SnapRev
```
Sources: [build.gradle.kts:3-58](), [brut.apktool/apktool-cli/build.gradle.kts:1-2](), [brut.apktool/apktool-cli/build.gradle.kts:22-29]()

**Version Calculation Logic**

The version computation in `build.gradle.kts` [build.gradle.kts:39-55]() performs the following:

1.  **Git Information Retrieval**: Uses `git describe --tags` [build.gradle.kts:19-22]() to get the tag-based description and `git rev-parse --abbrev-ref HEAD` [build.gradle.kts:30-33]() to get the active branch.
2.  **Task-Based Selection**: Checks if the `release` task is present in `gradle.startParameter.taskNames` [build.gradle.kts:39]().
3.  **Snapshot Version**: For non-release builds, sets `apktoolVersion` to `$hash-SNAPSHOT` [build.gradle.kts:48](). If no `.git` folder is found, it falls back to `dirty` [build.gradle.kts:43-44]().
4.  **Release Version**: For release builds, sets `apktoolVersion` using `version` and `suffix` [build.gradle.kts:53]().

These properties are stored in project extra properties (`gitRevision` and `apktoolVersion`) [build.gradle.kts:57-58]() and embedded into `apktool.properties` via `processResources` [brut.apktool/apktool-cli/build.gradle.kts:22-29]().

Sources: [build.gradle.kts:3-58](), [brut.apktool/apktool-cli/build.gradle.kts:1-2](), [brut.apktool/apktool-cli/build.gradle.kts:22-29]()

## Build Configuration

### Build Compatibility and Toolchains

The build system enforces strict JDK requirements while maintaining backward compatibility for runtime execution.

*   **Build Requirement**: Root build script requires Gradle to run on JDK 17 or newer [build.gradle.kts:12-14]().
*   **Java 8 Compatibility Enforcement**: Subprojects configure the Java 17 toolchain [build.gradle.kts:76-80]() but set `options.release.set(8)` to emit Java 8 compatible bytecode [build.gradle.kts:82-86]().
*   **Test JDK Toolchains**: CI and local builds can test against older runtimes (like Java 8 or 11) using the `-PtestJdkVersion` Gradle property [build.gradle.kts:114-132](). The Foojay toolchain resolver (`id("org.gradle.toolchains.foojay-resolver-convention")`) automatically provisions the requested JDK from Azul (`JvmVendorSpec.AZUL`) [settings.gradle.kts:1-4](), [build.gradle.kts:114-121]().
*   **Headless Environment**: Tests configure `java.awt.headless = true` and disable ZIP64 extra field validation to handle legacy APK structures safely [brut.apktool/apktool-lib/build.gradle.kts:25-35]().

Sources: [build.gradle.kts:12-14](), [build.gradle.kts:76-86](), [build.gradle.kts:114-132](), [settings.gradle.kts:1-4](), [brut.apktool/apktool-lib/build.gradle.kts:25-35]()

### Module Dependency Configuration

The dependency graph connects utility libraries to the core engine and CLI wrapper.

*   **apktool-lib**: Depends on all `brut.j.*` modules via `api` and integrates third-party libraries such as `smali`, `baksmali`, and `guava` [brut.apktool/apktool-lib/build.gradle.kts:1-14]().
*   **apktool-cli**: Depends on `apktool-lib` and `commons-cli`, declaring a custom `r8` configuration for compilation [brut.apktool/apktool-cli/build.gradle.kts:9-13]().

Sources: [brut.apktool/apktool-lib/build.gradle.kts:1-14](), [brut.apktool/apktool-cli/build.gradle.kts:9-13]()

## Build Tasks

### Custom Artifact Generation

The `apktool-cli` module defines tasks for building uber-jars and shrinking code via R8.

Title: Final Artifact Pipeline (shadowJar and proguard)
```mermaid
graph TB
    Build["Task: build"]
    Clean["Task: cleanOutputDirectory"]
    Shadow["Task: shadowJar<br/>Jar"]
    R8["Task: proguard<br/>JavaExec: com.android.tools.r8.R8"]
    
    subgraph "apktool-cli/build.gradle.kts"
        Clean -->|Delete build/libs| Shadow
        Shadow -->|Extract runtimeClasspath & zipTree| ShadowManifest["Set Main-Class: brut.apktool.Main"]
        ShadowManifest --> Output1["build/libs/apktool-cli-all.jar"]
        Output1 --> R8
        R8 -->|"--release --classfile --pg-conf proguard-rules.pro"| Output2["build/libs/apktool_$apktoolVersion.jar"]
    end
    
    Build --> Clean
```
Sources: [brut.apktool/apktool-cli/build.gradle.kts:32-85]()

**shadowJar Task**

The `shadowJar` task creates a standalone executable JAR by packing all runtime dependencies [brut.apktool/apktool-cli/build.gradle.kts:45-61](). It sets the manifest attribute `Main-Class` to `brut.apktool.Main` [brut.apktool/apktool-cli/build.gradle.kts:51]() and uses `DuplicatesStrategy.EXCLUDE` [brut.apktool/apktool-cli/build.gradle.kts:52]().

**proguard (R8) Task**

The `proguard` task runs after `shadowJar` to optimize the output artifact using the R8 compiler [brut.apktool/apktool-cli/build.gradle.kts:63-85](). It invokes `com.android.tools.r8.R8` [brut.apktool/apktool-cli/build.gradle.kts:73]() with flags `--release`, `--classfile`, and `--no-minification` [brut.apktool/apktool-cli/build.gradle.kts:75-78](), referencing `proguard-rules.pro` [brut.apktool/apktool-cli/build.gradle.kts:66]().

Sources: [brut.apktool/apktool-cli/build.gradle.kts:37-85]()

### Resource Processing and Version Injection

The `processResources` task in `apktool-cli` injects the calculated version and Git revision into `apktool.properties` [brut.apktool/apktool-cli/build.gradle.kts:22-29]():

```kotlin
processResources {
    from("src/main/resources") {
        include("apktool.properties")
        expand("version" to apktoolVersion, "gitrev" to gitRevision)
        duplicatesStrategy = DuplicatesStrategy.INCLUDE
    }
}
```

Sources: [brut.apktool/apktool-cli/build.gradle.kts:22-29]()

### Archive Configuration and Reproducibility

Archives generated across `apktool-cli` ensure reproducible builds by disabling timestamps and standardizing file orders [brut.apktool/apktool-cli/build.gradle.kts:32-35]():

```kotlin
tasks.withType<AbstractArchiveTask>().configureEach {
    isPreserveFileTimestamps = false
    isReproducibleFileOrder = true
}
```

Sources: [brut.apktool/apktool-cli/build.gradle.kts:32-35]()

---

# Page: Gradle Wrapper

# Gradle Wrapper

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [brut.apktool/apktool-lib/src/main/java/brut/androlib/smali/SmaliBuilder.java](brut.apktool/apktool-lib/src/main/java/brut/androlib/smali/SmaliBuilder.java)
- [brut.apktool/apktool-lib/src/main/java/brut/androlib/smali/SmaliDecoder.java](brut.apktool/apktool-lib/src/main/java/brut/androlib/smali/SmaliDecoder.java)
- [gradle/wrapper/gradle-wrapper.jar](gradle/wrapper/gradle-wrapper.jar)
- [gradle/wrapper/gradle-wrapper.properties](gradle/wrapper/gradle-wrapper.properties)
- [gradlew](gradlew)
- [gradlew.bat](gradlew.bat)

</details>



## Purpose and Scope

The Gradle Wrapper is a bootstrapping mechanism that ensures consistent Gradle versions across all development environments and CI/CD pipelines without requiring manual Gradle installation. This system automatically downloads and caches the correct Gradle distribution specified in the project configuration, executing builds with version consistency guaranteed.

In the Apktool project, the wrapper is currently configured to use **Gradle 9.8.2** [gradle/wrapper/gradle-wrapper.properties:3-3]().

For information about the broader build system configuration and tasks, see [Gradle Build Configuration](8.1). For dependency management details, see [Dependency Management](8.3).

Sources: `[gradle/wrapper/gradle-wrapper.properties:3-3]()`

---

## System Architecture

The Gradle Wrapper consists of four primary components: platform-specific shell scripts (`gradlew`, `gradlew.bat`), a configuration file (`gradle-wrapper.properties`), and an executable JAR (`gradle-wrapper.jar`) containing the wrapper implementation. The scripts serve as thin launchers that invoke the JAR, which handles distribution resolution, download, caching, and delegation to the actual Gradle distribution.

Title: Gradle Wrapper Component Architecture
```mermaid
graph TB
    subgraph "EntryPoints"
        UnixScript["gradlew"]
        WinScript["gradlew.bat"]
    end
    
    subgraph "WrapperJarComponents"
        WrapperJar["gradle-wrapper.jar"]
        GradleWrapperMain["org.gradle.wrapper.GradleWrapperMain"]
        WrapperExecutor["org.gradle.wrapper.WrapperExecutor"]
        WrapperConfig["org.gradle.wrapper.WrapperConfiguration"]
        ExclusiveAccess["org.gradle.internal.file.locking.ExclusiveFileAccessManager"]
        PathChecker["org.gradle.internal.file.PathTraversalChecker"]
    end
    
    subgraph "DistributionManagement"
        Install["org.gradle.wrapper.Install"]
        Download["org.gradle.wrapper.Download"]
        PathAssembler["org.gradle.wrapper.PathAssembler"]
        GradleUserHome["org.gradle.wrapper.GradleUserHomeLookup"]
    end
    
    subgraph "Configuration"
        Properties["gradle-wrapper.properties"]
    end
    
    subgraph "GradleDistribution"
        DistCache["~/.gradle/wrapper/dists/gradle-9.8.2-bin/"]
        ActualGradle["ActualGradleDistribution"]
    end
    
    UnixScript --> WrapperJar
    WinScript --> WrapperJar
    WrapperJar --> GradleWrapperMain
    GradleWrapperMain --> WrapperExecutor
    WrapperExecutor --> WrapperConfig
    WrapperConfig --> Properties
    
    WrapperExecutor --> Install
    Install --> Download
    Install --> PathAssembler
    Install --> ExclusiveAccess
    PathAssembler --> PathChecker
    PathAssembler --> GradleUserHome
    
    Download --> DistCache
    Install --> DistCache
    DistCache --> ActualGradle
    WrapperExecutor --> ActualGradle
```

Sources: `[gradle/wrapper/gradle-wrapper.jar:1-36]()`, `[gradlew:1-248]()`, `[gradlew.bat:1-112]()`, `[gradle/wrapper/gradle-wrapper.properties:1-9]()`

---

## Wrapper Scripts

### Unix Script (gradlew)

The `gradlew` script is a POSIX-compliant shell script [gradlew:21-41](). It performs environment detection, Java discovery, classpath setup, and invocation of `GradleWrapperMain`.

| Function | Lines | Purpose |
|----------|-------|---------|
| Environment Setup | [gradlew:67-90]() | Resolves symlinks and sets `APP_HOME` |
| OS Detection | [gradlew:105-115]() | Detects Cygwin, MSYS, Darwin, NonStop |
| Java Discovery | [gradlew:119-142]() | Locates Java executable via `JAVA_HOME` or PATH |
| File Descriptor Limits | [gradlew:144-161]() | Increases max FD on POSIX systems |
| Path Conversion | [gradlew:171-199]() | Converts paths for Cygwin/MSYS environments |
| Execution | [gradlew:211-248]() | Launches `org.gradle.wrapper.GradleWrapperMain` |

The script executes the Java command by passing the `gradle-wrapper.jar` as the `-jar` argument [gradlew:1-248]().

Sources: `[gradlew:1-248]()`

### Windows Script (gradlew.bat)

The `gradlew.bat` script provides equivalent functionality for Windows environments using batch scripting.

| Section | Lines | Purpose |
|---------|-------|---------|
| Environment Setup | [gradlew.bat:26-36]() | Sets `APP_HOME` and `DIRNAME` variables |
| Memory Defaults | [gradlew.bat:65-66]() | Sets `-Xmx64m -Xms64m` as default JVM options |
| Java Discovery | [gradlew.bat:68-97]() | Locates `java.exe` via `JAVA_HOME` or PATH |
| Execution | [gradlew.bat:99-108]() | Launches wrapper JAR with project arguments |
| Exit Handling | [gradlew.bat:109-112]() | Propagates error levels back to the caller |

The script launches the JVM using `%JAVA_EXE%` and points to the wrapper JAR at `%APP_HOME%\gradle\wrapper\gradle-wrapper.jar` [gradlew.bat:107-107]().

Sources: `[gradlew.bat:1-112]()`

---

## Wrapper JAR Implementation

### Main Entry Point & Configuration

The `gradle-wrapper.jar` contains the compiled classes responsible for the distribution lifecycle [gradle/wrapper/gradle-wrapper.jar:1-36](). The `GradleWrapperMain` class is the primary entry point. It orchestrates the wrapper execution flow by parsing arguments and delegating to the `WrapperExecutor`.

Title: Execution Delegation Flow
```mermaid
graph LR
    Main["org.gradle.wrapper.GradleWrapperMain.main()"] --> ParseArgs["ParseCommandLineArguments"]
    ParseArgs --> CreateConfig["CreateWrapperConfiguration"]
    CreateConfig --> CreateExecutor["InstantiateWrapperExecutor"]
    CreateExecutor --> Execute["org.gradle.wrapper.WrapperExecutor.execute()"]
    Execute --> InstallDist["org.gradle.wrapper.Install.install()"]
    InstallDist --> ExecGradle["ExecuteActualGradleProcess"]
```

Sources: `[gradle/wrapper/gradle-wrapper.jar:1-36]()`, `[gradle/wrapper/gradle-wrapper.properties:1-9]()`

### Distribution Installation and Security

The `Install` class manages Gradle distribution acquisition. It ensures thread safety and security through specialized internal utilities:

1. **ExclusiveFileAccessManager**: Used to coordinate access to the distribution directory, ensuring that multiple concurrent wrapper processes (e.g., in a parallel CI environment) do not corrupt the installation.
2. **PathTraversalChecker**: Validates that paths resolved from the distribution configuration do not contain malicious traversal sequences (e.g., `../`), preventing security vulnerabilities during extraction.

Title: Installation Sequence with Security Checks
```mermaid
sequenceDiagram
    participant Executor as org.gradle.wrapper.WrapperExecutor
    participant Install as org.gradle.wrapper.Install
    participant Lock as org.gradle.internal.file.locking.ExclusiveFileAccessManager
    participant PathCheck as org.gradle.internal.file.PathTraversalChecker
    participant Download as org.gradle.wrapper.Download
    participant FileSystem as LocalFileSystem
    
    Executor->>Install: install(config)
    Install->>Lock: access(distributionDir)
    Lock->>PathCheck: verify(path)
    PathCheck-->>Lock: valid
    
    alt Distribution missing
        Install->>Download: download(url, destination)
        Download->>FileSystem: write ZIP
        Install->>Install: unzipDistribution
        Install->>FileSystem: createMarkerFile
    end
    
    Lock-->>Install: releaseLock
    Install-->>Executor: distributionDir
```

Sources: `[gradle/wrapper/gradle-wrapper.jar:1-36]()`

---

## Configuration File

The `gradle-wrapper.properties` file specifies the Gradle version and download configuration [gradle/wrapper/gradle-wrapper.properties:1-9]().

| Property | Value | Description |
|----------|-------|-------------|
| `distributionUrl` | `https\://services.gradle.org/distributions/gradle-9.8.2-bin.zip` | Gradle 9.8.2 distribution |
| `distributionBase` | `GRADLE_USER_HOME` | Base directory resolves to `~/.gradle` |
| `distributionPath` | `wrapper/dists` | Relative path under base |
| `networkTimeout` | `10000` | 10-second download timeout |
| `retries` | `2` | Number of retry attempts for network failures |
| `retryBackOffMs` | `500` | Delay between retries |
| `validateDistributionUrl` | `true` | Validates distribution URL format |
| `zipStoreBase` | `GRADLE_USER_HOME` | Base directory for downloaded ZIPs |
| `zipStorePath` | `wrapper/dists` | Relative path for ZIP storage |

Sources: `[gradle/wrapper/gradle-wrapper.properties:1-9]()`

---

## Version Consistency & Security

The wrapper ensures deterministic builds by:

1. **Fixed Distribution URL**: Specified as `gradle-9.8.2-bin.zip` [gradle/wrapper/gradle-wrapper.properties:3-3]().
2. **Validation**: `validateDistributionUrl=true` ensures the URL is checked before attempting a download [gradle/wrapper/gradle-wrapper.properties:7-7]().
3. **Path Integrity**: Uses `PathTraversalChecker` to prevent extraction-based attacks.
4. **Concurrency Control**: Uses `ExclusiveFileAccessManager` to prevent race conditions during the initial download/extraction.

Sources: `[gradle/wrapper/gradle-wrapper.properties:1-9]()`, `[gradle/wrapper/gradle-wrapper.jar:1-36]()`

---

# Page: Dependency Management

# Dependency Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/dependabot.yml](.github/dependabot.yml)
- [brut.apktool/apktool-cli/proguard-rules.pro](brut.apktool/apktool-cli/proguard-rules.pro)
- [brut.apktool/apktool-lib/src/main/java/brut/androlib/res/decoder/ResXmlPullStreamDecoder.java](brut.apktool/apktool-lib/src/main/java/brut/androlib/res/decoder/ResXmlPullStreamDecoder.java)
- [gradle/libs.versions.toml](gradle/libs.versions.toml)

</details>



## Purpose and Scope

This document describes Apktool's dependency management system, including the centralized version catalog, external library dependencies, inter-module dependencies, ProGuard rules, and automated dependency updates. It covers how dependencies are declared, versioned, and resolved across the multi-module Gradle project.

For information about the Gradle build configuration and module structure, see [8.1 Gradle Build Configuration](). For details on the release process and artifact publishing, see [8.4 Release Process]().

Sources: [gradle/libs.versions.toml:1-23]()

---

## Version Catalog System

Apktool uses Gradle's version catalog feature to centralize dependency version management in a single TOML file. This system separates version numbers from dependency declarations, enabling consistent versioning across all modules and simplifying dependency updates.

### Catalog Structure

The version catalog is defined in `gradle/libs.versions.toml` [gradle/libs.versions.toml:1-23]() and consists of three sections:

**Versions Section** [gradle/libs.versions.toml:1-11]()
```toml
[versions]
baksmali = "3.0.10"
commons_cli = "1.11.0"
guava = "33.7.2-jre"
junit = "4.13.2"
r8 = "9.1.31"
smali = "3.0.10"
xmlpull = "1.1.3.1"
xmlunit = "2.14.0"
maven-publish = "0.37.0"
```

**Libraries Section** [gradle/libs.versions.toml:12-21]()
```toml
[libraries]
baksmali = { module = "com.android.tools.smali:smali-baksmali", version.ref = "baksmali" }
commons_cli = { module = "commons-cli:commons-cli", version.ref = "commons_cli"}
guava = { module = "com.google.guava:guava", version.ref = "guava" }
junit = { module = "junit:junit", version.ref = "junit" }
r8 = { module = "com.android.tools:r8", version.ref = "r8" }
smali = { module = "com.android.tools.smali:smali", version.ref = "smali" }
xmlpull = { module = "xmlpull:xmlpull", version.ref = "xmlpull" }
xmlunit = { module = "org.xmlunit:xmlunit-legacy", version.ref = "xmlunit" }
```

**Plugins Section** [gradle/libs.versions.toml:22-23]()
```toml
[plugins]
vanniktech-maven-publish = { id = "com.vanniktech.maven.publish", version.ref = "maven-publish" }
```

### Version Catalog Flow

The following diagram illustrates how the version catalog bridges the gap between the TOML configuration and the actual Gradle build files.

**Diagram: Version Catalog Resolution Flow**
```mermaid
graph TB
    subgraph "VersionCatalogDefinition[NaturalLanguageSpace]"
        TOML["gradle/libs.versions.toml"]
        VER["versionsSection"]
        LIB["librariesSection"]
    end
    
    subgraph "GradleResolution[CodeEntitySpace]"
        CATALOG["VersionCatalogAccessorLibs"]
    end
    
    subgraph "ModuleBuildFiles"
        CLI_BUILD["apktool-cli/build.gradle.kts"]
        LIB_BUILD["apktool-lib/build.gradle.kts"]
    end
    
    subgraph "DependencyReferences"
        COMMONS_CLI["libs.commons_cli"]
        GUAVA["libs.guava"]
        SMALI["libs.smali"]
        R8["libs.r8"]
    end
    
    TOML --> VER
    TOML --> LIB
    VER -.version.ref.-> LIB
    
    LIB --> CATALOG
    
    CATALOG --> CLI_BUILD
    CATALOG --> LIB_BUILD
    
    CLI_BUILD --> COMMONS_CLI
    CLI_BUILD --> R8
    LIB_BUILD --> GUAVA
    LIB_BUILD --> SMALI
```

Sources: [gradle/libs.versions.toml:1-23]()

---

## External Dependencies

Apktool relies on several external libraries for core functionality. These dependencies are declared in the version catalog and consumed by various modules.

### Core External Dependencies

| Library | Version | Group:Artifact | Purpose |
|---------|---------|----------------|---------|
| `smali` | 3.0.10 | `com.android.tools.smali:smali` | DEX assembly operations |
| `baksmali` | 3.0.10 | `com.android.tools.smali:smali-baksmali` | DEX disassembly operations |
| `guava` | 33.7.2-jre | `com.google.guava:guava` | Core utilities (collections, I/O) |
| `commons-cli` | 1.11.0 | `commons-cli:commons-cli` | Command-line parsing |
| `xmlpull` | 1.1.3.1 | `xmlpull:xmlpull` | XML pull parsing API |

Sources: [gradle/libs.versions.toml:1-21]()

### Build and Test Dependencies

| Library | Version | Group:Artifact | Purpose | Scope |
|---------|---------|----------------|---------|-------|
| `r8` | 9.1.31 | `com.android.tools:r8` | Code optimization/shrinking | Build-time only |
| `junit` | 4.13.2 | `junit:junit` | Unit testing framework | Test-only |
| `xmlunit` | 2.14.0 | `org.xmlunit:xmlunit-legacy` | XML comparison in tests | Test-only |

Sources: [gradle/libs.versions.toml:1-21]()

### Dependency Usage by Module

The following diagram shows how specific code entities in the build system map to external dependencies.

**Diagram: External Dependency Usage by Module**
```mermaid
graph LR
    subgraph "ExternalDependencies[CodeEntities]"
        SMALI["libs.smali"]
        BAKSMALI["libs.baksmali"]
        GUAVA["libs.guava"]
        COMMONS_CLI["libs.commons_cli"]
        R8["libs.r8"]
    end
    
    subgraph "ApktoolModules"
        CLI["apktool-cli"]
        LIB["apktool-lib"]
    end
    
    CLI -->|implementation| LIB
    CLI -->|implementation| COMMONS_CLI
    CLI -->|r8| R8
    
    LIB -->|implementation| BAKSMALI
    LIB -->|implementation| SMALI
    LIB -->|implementation| GUAVA
```

Sources: [gradle/libs.versions.toml:1-21]()

---

## Module Dependencies

Apktool is structured as a multi-module project with clear dependency hierarchies. The project includes several foundation modules that support the core library and CLI.

### Module Structure

The project defines foundation modules supporting the core processing library and command-line interface [gradle/libs.versions.toml:1-23]():
- `brut.j.common` - Base utilities
- `brut.j.util` - File and process utilities
- `brut.j.dir` - Directory abstractions
- `brut.j.xml` - XML processing utilities
- `brut.j.yaml` - YAML processing utilities
- `apktool-lib` - Core APK processing library
- `apktool-cli` - Command-line interface

### Module Dependency Graph

**Diagram: Inter-Module Dependencies**
```mermaid
graph TB
    subgraph "UserFacing"
        CLI["apktool-cli"]
    end
    
    subgraph "CoreLibrary"
        LIB["apktool-lib"]
    end
    
    subgraph "FoundationUtilities"
        COMMON["brut.j.common"]
        UTIL["brut.j.util"]
        DIR["brut.j.dir"]
        XML["brut.j.xml"]
        YAML["brut.j.yaml"]
    end
    
    CLI --> LIB
    
    LIB --> COMMON
    LIB --> UTIL
    LIB --> DIR
    LIB --> XML
    LIB --> YAML
```

Sources: [gradle/libs.versions.toml:1-23]()

---

## ProGuard Rules and Dependency Impact

The `apktool-cli` module applies R8 optimization to the final JAR [brut.apktool/apktool-cli/proguard-rules.pro:1-11](). ProGuard rules `brut.apktool/apktool-cli/proguard-rules.pro` [brut.apktool/apktool-cli/proguard-rules.pro:1-11]() are required to keep the entry point and handle dependency-specific warnings:

```proguard
-keep class brut.apktool.Main {
    public static void main(java.lang.String[]);
}
-keepclassmembers enum * {
    static **[] values();
    static ** valueOf(java.lang.String);
}

# https://github.com/iBotPeaches/Apktool/pull/3670#issuecomment-2296326878
-dontwarn com.google.j2objc.annotations.Weak
-dontwarn com.google.j2objc.annotations.RetainedWith
```

The `-dontwarn` rules are essential for Guava, as it includes references to J2ObjC annotations that are not present on the classpath at build time [brut.apktool/apktool-cli/proguard-rules.pro:9-11]().

Sources: [brut.apktool/apktool-cli/proguard-rules.pro:1-11]()

---

## Automated Dependency Updates via Dependabot

Apktool automates dependency monitoring and upgrade proposals using Dependabot configured in `.github/dependabot.yml` [.github/dependabot.yml:1-15](). Dependabot tracks weekly updates for both Gradle dependencies and GitHub Actions workflows [.github/dependabot.yml:1-15]().

Sources: [.github/dependabot.yml:1-15]()

---

# Page: Release Process

# Release Process

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/analyze.yml](.github/workflows/analyze.yml)
- [.github/workflows/build.yml](.github/workflows/build.yml)
- [.github/workflows/gradle.yml](.github/workflows/gradle.yml)
- [.jitpack.yml](.jitpack.yml)
- [INTERNAL.md](INTERNAL.md)
- [README.md](README.md)
- [gradle/scripts/publishing.gradle](gradle/scripts/publishing.gradle)

</details>



## Purpose and Scope

This document describes the manual release workflow for publishing official Apktool versions. The process covers version tagging, artifact building, GPG signing, Maven Central publishing via the `com.vanniktech.maven.publish` plugin [gradle/scripts/publishing.gradle:1-5](), multi-platform distribution (GitHub Releases, Bitbucket, Backup server), and post-release documentation updates.

For information about the automated CI/CD pipeline that runs on every commit, see [CI/CD Pipeline](9.1). For general build system configuration, see [Gradle Build Configuration](8.1).

Sources: [INTERNAL.md:1-221](), [gradle/scripts/publishing.gradle:1-5]()

---

## Overview

Apktool follows a manual release process documented in [INTERNAL.md:1-221](). Releases are distributed across multiple platforms simultaneously, with each artifact cryptographically signed and verified. The build and publication pipeline maps specific Gradle tasks and extension configurations to ensure artifact integrity.

### Build and Publishing Pipeline

```mermaid
flowchart TD
    subgraph GradleTasks ["Gradle Execution Tasks"]
    clean["clean"]
    build["build"]
    shadowJar["shadowJar"]
    proguard["proguard"]
    release["release"]
    publish["publish"]
    end
    
    subgraph PublishingPlugin ["Vanniktech Plugin Integration"]
    vanniktech["com.vanniktech.maven.publish"]
    mavenPublishing["mavenPublishing"]
    publishToMavenCentral["publishToMavenCentral()"]
    signAllPublications["signAllPublications()"]
    end
    
    clean --> build
    build --> shadowJar
    shadowJar --> proguard
    proguard --> release
    release --> publish
    publish --> vanniktech
    vanniktech --> mavenPublishing
    mavenPublishing --> publishToMavenCentral
    mavenPublishing --> signAllPublications
```

Sources: [INTERNAL.md:49-62](), [gradle/scripts/publishing.gradle:1-8]()

---

## Version Management

### Version Variables

The version is controlled by properties configured in the root build scripts [INTERNAL.md:11-18](). During development, the release suffix is set to `SNAPSHOT` for unofficial builds [INTERNAL.md:17-18](). For official releases, the suffix is removed entirely [INTERNAL.md:17-21]().

### Version Commit Pattern

The release commit must follow a strict pattern:
1. **Single change**: Only modify the version suffix variable (remove `SNAPSHOT`) [INTERNAL.md:21-25]().
2. **Commit message**: `version bump (x.x.x)` - exactly this format [INTERNAL.md:25-25]().
3. **No other changes**: Isolate version change from feature/fix commits [INTERNAL.md:23-25]().

### Git Tagging

After creating the version commit, tag it with a GPG signature using the Git command interface:

```bash
git tag -a vx.x.x -m "changed version to vx.x.x" -s
```

The `-s` flag creates a GPG-signed tag for cryptographic verification [INTERNAL.md:27-33]().

Sources: [INTERNAL.md:9-33]()

---

## Build Configuration and Credentials

### Gradle Properties Setup

A `gradle.properties` file in the project root must contain signing and repository credentials required by the publishing configuration [INTERNAL.md:35-47]().

### Publishing Configuration and Credentials Mapping

```mermaid
flowchart LR
    subgraph Credentials ["gradle.properties"]
    keyId["signing.keyId"]
    password["signing.password"]
    ringFile["signing.secretKeyRingFile"]
    mcUser["mavenCentralUsername"]
    mcPass["mavenCentralPassword"]
    end
    
    subgraph PluginConfig ["publishing.gradle"]
    signAll["signAllPublications()"]
    pubMaven["publishToMavenCentral()"]
    coords["coordinates('org.apktool', project.name, project.apktoolVersion)"]
    end
    
    Credentials --> PluginConfig
```

Sources: [INTERNAL.md:35-47](), [gradle/scripts/publishing.gradle:1-8]()

These credentials enable:
- **GPG signing**: All artifacts are signed using `signAllPublications()` [gradle/scripts/publishing.gradle:5]().
- **Maven publishing**: Direct upload to Sonatype/Maven Central via `publishToMavenCentral()` [gradle/scripts/publishing.gradle:4]().

Sources: [INTERNAL.md:35-47](), [gradle/scripts/publishing.gradle:1-8]()

---

## Building Release Artifacts

### Clean Build Process

Start with a clean slate to avoid stale artifacts by executing `./gradlew clean` [INTERNAL.md:59-60](). Then execute the full release build from the tagged commit with no subsequent changes [INTERNAL.md:59-62](). Building Apktool (and publishing Maven artifacts) requires JDK 17+ [INTERNAL.md:56-57]().

```bash
./gradlew build shadowJar proguard release publish
```

| Task / Plugin | Role in Codebase |
|---------------|------------------|
| `build` | Compiles code and runs tests [INTERNAL.md:49-62]() |
| `shadowJar` | Bundles dependencies into a fat JAR [INTERNAL.md:49-62]() |
| `proguard` | Optimizes and obfuscates bytecode [INTERNAL.md:49-62]() |
| `release` | Activates release build logging and metadata injection [INTERNAL.md:49-62]() |
| `publish` | Triggers `com.vanniktech.maven.publish` to upload artifacts [gradle/scripts/publishing.gradle:1-5]() |

Sources: [INTERNAL.md:51-62](), [gradle/scripts/publishing.gradle:1-5]()

---

## Testing and Hash Verification

### Manual Binary Verification

Before distribution, test the release binary against bugs fixed in this version to ensure no regression occurred [INTERNAL.md:69-73]().

### Hash Generation and Canonical Verification

Generate cryptographic hashes for the distribution JAR (`apktool_x.x.x.jar`) [INTERNAL.md:74-81]():

```bash
md5sum apktool_x.x.x.jar
sha256sum apktool_x.x.x.jar
```

These local hashes serve as the canonical reference. All distributed copies across mirror servers and package repositories must match these checksums precisely [INTERNAL.md:80-92]().

Sources: [INTERNAL.md:69-92]()

---

## Multi-Platform Distribution

Apktool releases are published to multiple destinations simultaneously:
1. **GitHub Releases**: Primary user download channel carrying the signed binary [INTERNAL.md:107-126]().
2. **Bitbucket Downloads**: Legacy repository mirror [INTERNAL.md:106-117]().
3. **Backup Server**: SSH-accessible mirror on `connortumbleson.com` where checksum manifests (`md5.md5sum`, `sha256.shasum`) are updated and audited [INTERNAL.md:108-148]().
4. **Maven Central (Sonatype)**: Staging repository where artifacts are closed, audited, and promoted for dependency consumption [INTERNAL.md:150-157]().

Sources: [INTERNAL.md:96-157]()

---

## Release Checklist

- [ ] Remove `SNAPSHOT` suffix from version properties [INTERNAL.md:13-21]().
- [ ] Commit version bump with message `version bump (x.x.x)` [INTERNAL.md:23-25]().
- [ ] Create signed tag `git tag -a vx.x.x -m "changed version to vx.x.x" -s` [INTERNAL.md:27-33]().
- [ ] Configure `gradle.properties` with GPG and Sonatype credentials [INTERNAL.md:35-47]().
- [ ] Execute `./gradlew clean build shadowJar proguard release publish` [INTERNAL.md:49-62]().
- [ ] Generate local MD5 and SHA256 checksums [INTERNAL.md:80-92]().
- [ ] Push commits and tags to GitHub and Bitbucket [INTERNAL.md:96-103]().
- [ ] Upload artifacts to GitHub Releases, Bitbucket, and the backup server [INTERNAL.md:104-148]().
- [ ] Close and release the staging repository on Sonatype [INTERNAL.md:150-157]().
- [ ] Publish release blog post and update GitHub milestones [INTERNAL.md:159-213]().

Sources: [INTERNAL.md:1-221]()

---

# Page: Development and CI/CD

# Development and CI/CD

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/analyze.yml](.github/workflows/analyze.yml)
- [.github/workflows/build.yml](.github/workflows/build.yml)
- [.github/workflows/gradle.yml](.github/workflows/gradle.yml)
- [README.md](README.md)
- [gradle/scripts/publishing.gradle](gradle/scripts/publishing.gradle)

</details>



## Purpose and Scope

This document provides an overview of Apktool's development workflows and continuous integration/continuous deployment (CI/CD) infrastructure. It covers automated testing, multi-platform build validation, security analysis, and artifact generation processes that run on every code change.

As a parent page, this document gives a high-level summary. For detailed GitHub Actions workflows, build matrices, and pre-verification steps, see [CI/CD Pipeline](#9.1). For testing infrastructure details, base classes, and fixture patterns, see [Testing Framework](#9.2). For notable regression tests categorized by theme, see [Regression Test Catalog](#9.3). For Gradle build configurations, see [Gradle Build Configuration](#8.1). For manual release procedures, see [Release Process](#8.4).

Sources: [.github/workflows/build.yml:1-125](), [.github/workflows/analyze.yml:1-37]()

## Development Workflow Overview

Apktool follows a standard GitHub-based development workflow with automated CI/CD processes triggered on code changes. The development cycle consists of local development via Gradle, continuous integration on GitHub Actions across multiple OS/JDK combinations, static analysis via CodeQL, and binary verification of `aapt2` executables [.github/workflows/build.yml:25-73](), [.github/workflows/analyze.yml:11-37]().

### Workflow Integration Diagram

```mermaid
title "Workflow Integration to Code Entities"
flowchart TB
    subgraph "LocalDevelopment"
        Dev["Developer"]
        LocalBuild["Gradle Build Tasks<br/>./gradlew build shadowJar proguard"]
        Commit["git commit"]
    end
    
    subgraph "GitHubActionsWorkflows"
        Push["git push / PR"]
        BuildWorkflow[".github/workflows/build.yml"]
        AnalyzeWorkflow[".github/workflows/analyze.yml"]
        GradleWorkflow[".github/workflows/gradle.yml"]
    end
    
    subgraph "TestAndVerificationInfrastructure"
        AaptVerify["AAPT2 Binary Verification<br/>brut.apktool/apktool-lib/src/main/resources/prebuilt/"]
        TestRunner["BaseTest Suite<br/>brut.androlib.BaseTest"]
    end
    
    subgraph "ArtifactsAndPublishing"
        ArtifactGen["apktool.jar Generation<br/>brut.apktool/apktool-cli/build/libs/"]
        Publishing["Maven Central Publishing<br/>gradle/scripts/publishing.gradle"]
    end
    
    Dev --> LocalBuild
    LocalBuild --> Commit
    Commit --> Push
    Push --> BuildWorkflow
    Push --> AnalyzeWorkflow
    Push --> GradleWorkflow
    
    BuildWorkflow --> AaptVerify
    AaptVerify --> TestRunner
    TestRunner --> ArtifactGen
    ArtifactGen --> Publishing
```

Sources: [.github/workflows/build.yml:1-125](), [.github/workflows/analyze.yml:1-37](), [.github/workflows/gradle.yml:1-24](), [brut.apktool/apktool-lib/src/test/java/brut/androlib/BaseTest.java:39-164](), [gradle/scripts/publishing.gradle:1-38]()

## Continuous Integration Architecture

The CI system is implemented using GitHub Actions workflows organized into three primary pipelines:

| Workflow | File | Trigger | Purpose |
| :--- | :--- | :--- | :--- |
| **CI** | `.github/workflows/build.yml` | Push to `main`, PRs with code changes | Main build/test pipeline with multi-platform validation [.github/workflows/build.yml:1-16]() |
| **Gradle Validate** | `.github/workflows/gradle.yml` | Changes to `gradle-wrapper.jar` | Validates Gradle wrapper integrity [.github/workflows/gradle.yml:1-10]() |
| **Analyze** | `.github/workflows/analyze.yml` | Push/PR to `main` | CodeQL security scanning [.github/workflows/analyze.yml:1-6]() |

### Concurrency Control

All workflows implement concurrency groups to cancel in-progress runs when new commits are pushed:

```yaml
concurrency:
  group: ${{ github.workflow }}-${{ github.ref }}
  cancel-in-progress: true
```

For detailed descriptions of job definitions, matrix strategies, and artifact publishing steps, see [CI/CD Pipeline](#9.1).

Sources: [.github/workflows/build.yml:17-19](), [.github/workflows/gradle.yml:11-13](), [.github/workflows/analyze.yml:7-9]()

## Build and Test Automation Overview

### AAPT Binary Verification

Before running the main build matrix, the CI system verifies that all embedded `aapt2` binaries under `brut.apktool/apktool-lib/src/main/resources/prebuilt/` are executable and properly linked across macOS, Linux, and Windows [.github/workflows/build.yml:21-60](). For details on pre-verification, see [CI/CD Pipeline](#9.1).

### Build Matrix and Test Infrastructure

The core build job `build-and-test-with-Java-8-and-later` evaluates a matrix of operating systems (`ubuntu-latest`, `macOS-latest`, `windows-latest`) and test JDK versions (`8`, `11`, `17`, `21`, `25`) [.github/workflows/build.yml:61-72]().

The test suite relies heavily on `BaseTest` (`brut.androlib.BaseTest`), which sets up XMLUnit protections, temporary directories via `OS.createTempDirectory()`, binary folder comparisons, and framework cleanups [.github/apktool-lib/src/test/java/brut/androlib/BaseTest.java:39-190]().

### Testing Architecture Diagram

```mermaid
title "Testing Infrastructure Mapping to BaseTest"
flowchart LR
    subgraph "TestCases"
        BuildAndDecode["BuildAndDecodeTest"]
        RegressionTests["Regression Tests"]
    end
    
    subgraph "BaseInfrastructure"
        BaseTest["brut.androlib.BaseTest"]
        ConfigInit["Config Initialization<br/>brut.androlib.Config"]
        TmpDir["Temporary Directory<br/>brut.util.OS.createTempDirectory()"]
    end
    
    subgraph "AssertionsAndComparisons"
        XmlUnit["XMLUnit XMLAssert<br/>compareXmlFiles()"]
        BinaryComp["Binary Folder Check<br/>compareBinaryFolder()"]
        FrameworkClean["Framework Cleanup<br/>brut.androlib.res.Framework"]
    end
    
    BuildAndDecode --> BaseTest
    RegressionTests --> BaseTest
    
    BaseTest --> ConfigInit
    BaseTest --> TmpDir
    
    BaseTest --> XmlUnit
    BaseTest --> BinaryComp
    BaseTest --> FrameworkClean
```

For detailed testing patterns, XML comparison strategies, and resource fixtures, see [Testing Framework](#9.2). For specific bug regressions cataloged by theme, see [Regression Test Catalog](#9.3).

Sources: [.github/workflows/build.yml:61-91](), [brut.apktool/apktool-lib/src/test/java/brut.androlib/BaseTest.java:39-190]()

## Artifact Generation and Security Analysis

Upon successful test execution, artifacts such as `apktool.jar` are packaged from `brut.apktool/apktool-cli/build/libs/` [.github/workflows/build.yml:122-125](). Formal releases utilize Maven Central publishing via the `com.vanniktech.maven.publish` plugin [gradle/scripts/publishing.gradle:1-38](). 

Security and static code quality analysis are continuously maintained via CodeQL scanning (`.github/workflows/analyze.yml`) and wrapper validation (`.github/workflows/gradle.yml`) [.github/workflows/analyze.yml:1-37](), [.github/workflows/gradle.yml:1-24](). For further details on artifact publishing and vulnerability scanning, see [CI/CD Pipeline](#9.1).

Sources: [.github/workflows/build.yml:92-125](), [.github/workflows/analyze.yml:1-37](), [.github/workflows/gradle.yml:1-24](), [gradle/scripts/publishing.gradle:1-38]()

---

# Page: CI/CD Pipeline

# CI/CD Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/dependabot.yml](.github/dependabot.yml)
- [.github/workflows/analyze.yml](.github/workflows/analyze.yml)
- [.github/workflows/build.yml](.github/workflows/build.yml)
- [.github/workflows/gradle.yml](.github/workflows/gradle.yml)
- [README.md](README.md)
- [gradle/scripts/publishing.gradle](gradle/scripts/publishing.gradle)

</details>



This document describes the automated continuous integration and deployment infrastructure for Apktool, including GitHub Actions workflows, build matrix testing, prebuilt binary verification, dependency updates, and artifact publishing. The CI/CD pipeline ensures code quality, cross-platform compatibility, and automated testing across multiple operating systems and Java versions.

For manual release procedures and publishing to Maven/GitHub, see [Release Process](#8.4). For test execution details, see [Testing Framework](#9.2).

---

## Overview

Apktool uses GitHub Actions to automate building, testing, artifact generation, dependency updates, and static security analysis. The CI/CD pipeline consists of primary automated workflows:

| Workflow | File | Purpose |
|----------|------|---------|
| **CI** | `.github/workflows/build.yml` | Main build/test pipeline with OS/JDK matrix and prebuilt `aapt2` verification [.github/workflows/build.yml:1-125]() |
| **Gradle Validate** | `.github/workflows/gradle.yml` | Validates `gradle-wrapper.jar` integrity [.github/workflows/gradle.yml:1-24]() |
| **Analyze** | `.github/workflows/analyze.yml` | CodeQL security analysis for Java and Kotlin [.github/workflows/analyze.yml:1-37]() |
| **Dependabot** | `.github/dependabot.yml` | Weekly dependency update automation for GitHub Actions and Gradle [.github/dependabot.yml:1-15]() |

The pipeline executes on every push to `main` and on pull requests modifying relevant source files, ensuring continuous validation of code changes.

Sources: [.github/workflows/build.yml:1-125](), [.github/workflows/gradle.yml:1-24](), [.github/workflows/analyze.yml:1-37](), [.github/dependabot.yml:1-15]()

---

## Workflow Architecture

Title: "Workflow Architecture and Job Dependencies"
```mermaid
graph TB
    subgraph "Triggers"
        PushMain["PushToMain"]
        PullRequest["PullRequest"]
        FileChanges["FileChanges"]
    end
    
    subgraph "CI Workflow (build.yml)"
        AaptMac["analyze-mac-aapt"]
        AaptLinux["analyze-linux-aapt"]
        AaptWin["analyze-windows-aapt"]
        BuildTest["build-and-test-with-Java-8-and-later"]
        Upload["upload-artifact"]
    end
    
    subgraph "Gradle Validation (gradle.yml)"
        GradleVal["validate-gradle-wrapper"]
    end
    
    subgraph "CodeQL Analysis (analyze.yml)"
        CodeQL["analyze"]
    end
    
    subgraph "Outputs"
        Artifact["apktool.jar"]
        DependencyGraph["DependencyGraph"]
        SecurityReport["SecurityReport"]
    end
    
    PushMain --> FileChanges
    PullRequest --> FileChanges
    
    FileChanges --> AaptMac
    FileChanges --> AaptLinux
    FileChanges --> AaptWin
    FileChanges --> GradleVal
    
    PushMain --> CodeQL
    PullRequest --> CodeQL
    
    AaptMac --> BuildTest
    AaptLinux --> BuildTest
    AaptWin --> BuildTest
    
    BuildTest --> Upload
    
    Upload --> Artifact
    Upload --> DependencyGraph
    CodeQL --> SecurityReport
```

The architecture enforces a dependency chain where `aapt2` binary verification jobs must complete successfully before the build and test matrix executes [.github/workflows/build.yml:63-66](). This ensures that embedded binaries are executable on all target platforms before running the full test suite.

Sources: [.github/workflows/build.yml:17-19](), [.github/workflows/build.yml:63-66](), [.github/workflows/analyze.yml:1-9]()

---

## AAPT Binary Verification

Before running the main build matrix, the pipeline verifies that platform-specific `aapt2` binaries embedded in the JAR (`brut.apktool/apktool-lib/src/main/resources/prebuilt`) are executable and functional.

Title: "AAPT Binary Verification Data Flow"
```mermaid
graph LR
    subgraph "Binary Locations"
        BinPath["BINARY_PATH"]
        MacBin["macosx-aapt2"]
        LinuxBin["linux-aapt2"]
        WinBin["windows-aapt2"]
    end
    
    subgraph "Verification Steps"
        Checkout["CheckoutCode"]
        ExecTest["ExecuteBinary"]
        StaticCheck["StaticLinkingCheck"]
    end
    
    subgraph "Runners"
        MacRunner["macos-latest"]
        LinuxRunner["ubuntu-latest"]
        WinRunner["windows-latest"]
    end
    
    BinPath --> MacBin
    BinPath --> LinuxBin
    BinPath --> WinBin
    
    MacBin --> MacRunner
    LinuxBin --> LinuxRunner
    WinBin --> WinRunner
    
    MacRunner --> Checkout
    LinuxRunner --> Checkout
    WinRunner --> Checkout
    
    Checkout --> ExecTest
    ExecTest --> StaticCheck
```

### Verification Details

Each platform-specific job performs two validation steps:

1. **Executable Test**: Runs `${{ env.BINARY_PATH }}/<platform>/${{ matrix.file }} version` to verify the binary executes successfully [.github/workflows/build.yml:33](), [.github/workflows/build.yml:45](), [.github/workflows/build.yml:57]().
2. **Static Linking Check**: Uses platform tools to inspect dependencies:
   - **macOS**: `otool -L` checks dynamic library linking [.github/workflows/build.yml:35]().
   - **Linux**: `ldd` verifies shared object dependencies [.github/workflows/build.yml:47]().
   - **Windows**: `ldd` via the runner environment [.github/workflows/build.yml:59]().

**Configuration Environment:**

```yaml
env:
  BINARY_PATH: brut.apktool/apktool-lib/src/main/resources/prebuilt
```
[.github/workflows/build.yml:21-23]()

**Matrix Strategy:**

| Job | Runner | Binary | Verification Command |
|-----|--------|--------|---------------------|
| `analyze-mac-aapt` | `macos-latest` | `aapt2` | `${{ env.BINARY_PATH }}/macosx/aapt2 version` [.github/workflows/build.yml:33]() |
| `analyze-linux-aapt` | `ubuntu-latest` | `aapt2` | `${{ env.BINARY_PATH }}/linux/aapt2 version` [.github/workflows/build.yml:45]() |
| `analyze-windows-aapt` | `windows-latest` | `aapt2.exe` | `${{ env.BINARY_PATH }}/windows/aapt2.exe version` [.github/workflows/build.yml:57]() |

Sources: [.github/workflows/build.yml:21-60]()

---

## Build Matrix

The main build and test job (`build-and-test-with-Java-8-and-later`) executes across a combination of operating systems and Java versions [.github/workflows/build.yml:61-72]().

### Matrix Configuration

Title: "Build Matrix Execution Pipeline"
```mermaid
graph TB
    subgraph "Matrix Dimensions"
        OS["OperatingSystemsMatrix"]
        JDK["JavaVersionsMatrix"]
    end
    
    subgraph "Build Tasks"
        Checkout["actions/checkout@v7"]
        Setup["actions/setup-java@v6"]
        GradleSetup["gradle/actions/setup-gradle@v6.4.0"]
        Build["gradlew build shadowJar proguard"]
    end
    
    OS --> Checkout
    JDK --> Checkout
    Checkout --> Setup
    Setup --> GradleSetup
    GradleSetup --> Build
```

### Build Execution Steps

1. **Checkout**: Retrieves source code using `actions/checkout@v7` [.github/workflows/build.yml:74]().
2. **Java Setup**: Configures Zulu OpenJDK distribution (JDK 17 for building, while tests run against `matrix.test-java`) [.github/workflows/build.yml:75-78]().
3. **Gradle Setup**: Configures Gradle caching via `gradle/actions/setup-gradle@v6.4.0` [.github/workflows/build.yml:80-82]().
4. **Build Tasks**: Executes platform-specific Gradle wrappers with property injection:
   - **Linux/macOS**: `./gradlew build shadowJar proguard -PtestJdkVersion=${{ matrix.test-java }}` [.github/workflows/build.yml:84-86]().
   - **Windows**: `./gradlew.bat build shadowJar proguard -PtestJdkVersion=${{ matrix.test-java }}` [.github/workflows/build.yml:88-90]().

The `fail-fast: true` configuration terminates all matrix jobs immediately if any single combination fails [.github/workflows/build.yml:69]().

Sources: [.github/workflows/build.yml:61-91]()

---

## Artifact Generation and Publishing

Following successful matrix execution, the `upload-artifact` job builds the canonical release package on Ubuntu with JDK 17 [.github/workflows/build.yml:92-125]().

### Configuration Details

**Conditional Execution:**
- Repository must be `iBotPeaches/Apktool` [.github/workflows/build.yml:95]().
- Branch must be `refs/heads/main` [.github/workflows/build.yml:95]().

**Dependency Graph Submission:**
```yaml
- uses: gradle/actions/setup-gradle@v6.4.0
  with:
    cache-provider: basic
    dependency-graph: generate-and-submit
```
[.github/workflows/build.yml:108-111]()
This automatically uploads the Maven dependency graph to GitHub for vulnerability scanning.

**Artifact Details:**
- **Artifact Name**: `apktool.jar` [.github/workflows/build.yml:124]()
- **Path Pattern**: `brut.apktool/apktool-cli/build/libs/apktool_v*` [.github/workflows/build.yml:125]()
- **Uploader Action**: `actions/upload-artifact@v7` [.github/workflows/build.yml:122]()

Sources: [.github/workflows/build.yml:92-125]()

---

## Gradle Wrapper Validation

The `Gradle Validate` workflow (`.github/workflows/gradle.yml`) ensures supply-chain integrity for the build system wrapper [.github/workflows/gradle.yml:1-24]().

Title: "Gradle Wrapper Validation Pipeline"
```mermaid
graph TB
    subgraph "Triggers"
        PushWrapper["PushWrapper"]
        PRWrapper["PRWrapper"]
    end
    
    subgraph "Validation Job"
        Checkout["actions/checkout@v7"]
        SetupJava["actions/setup-java@v6"]
        ValidateAction["gradle/actions/wrapper-validation@v6.4.0"]
    end
    
    PushWrapper --> Checkout
    PRWrapper --> Checkout
    Checkout --> SetupJava
    SetupJava --> ValidateAction
```

The `gradle/actions/wrapper-validation@v6.4.0` action cryptographically verifies `gradle/wrapper/gradle-wrapper.jar` against official Gradle checksums [.github/workflows/gradle.yml:24]().

Sources: [.github/workflows/gradle.yml:1-24]()

---

## CodeQL Security Analysis

The `Analyze` workflow (`.github/workflows/analyze.yml`) runs GitHub's CodeQL engine to perform static code analysis on Java and Kotlin source files [.github/workflows/analyze.yml:1-37]().

Title: "CodeQL Analysis Workflow"
```mermaid
graph LR
    subgraph "Trigger Events"
        PushMain["PushToMain"]
        PullReq["PullRequestToMain"]
    end
    
    subgraph "CodeQL Workflow"
        CheckoutCode["actions/checkout@v7"]
        InitCodeQL["github/codeql-action/init@v4"]
        Autobuild["github/codeql-action/autobuild@v4"]
        Analyze["github/codeql-action/analyze@v4"]
    end
    
    PushMain --> CheckoutCode
    PullReq --> CheckoutCode
    CheckoutCode --> InitCodeQL
    InitCodeQL --> Autobuild
    Autobuild --> Analyze
```

The `autobuild` step automatically builds the Gradle project to instrument classes for security queries [.github/workflows/analyze.yml:33-34]().

Sources: [.github/workflows/analyze.yml:1-37]()

---

## Dependabot Configuration

Automated dependency maintenance is configured via `.github/dependabot.yml`:

```yaml
version: 2
updates:
  - package-ecosystem: github-actions
    directory: /
    schedule:
      interval: weekly
      time: "04:00"
      timezone: "America/New_York"

  - package-ecosystem: gradle
    directory: /
    schedule:
      interval: weekly
      time: "04:00"
      timezone: "America/New_York"
```
[.github/dependabot.yml:1-15]()

Dependabot checks for updates to GitHub Actions and Gradle dependencies on a weekly schedule (Mondays at 04:00 EST) and opens pull requests automatically [.github/dependabot.yml:1-15]().

Sources: [.github/dependabot.yml:1-15]()

---

## Workflow Triggers and Concurrency

### Trigger Configurations

- **CI Workflow (`build.yml`)**: Triggered on pushes to `main` (all files) and pull requests touching `.java`, `.kts`, resources, test fixtures, workflows, dependency catalogs, or wrapper files [.github/workflows/build.yml:1-16]().
- **Gradle Validate (`gradle.yml`)**: Triggered on changes to `gradle-wrapper.jar` [.github/workflows/gradle.yml:1-10]().
- **Analyze (`analyze.yml`)**: Triggered on pushes and PRs to `main` [.github/workflows/analyze.yml:1-6]().

### Concurrency Control

All workflows implement concurrency groups to cancel outdated runs when new commits are pushed:

```yaml
concurrency:
  group: ${{ github.workflow }}-${{ github.ref }}
  cancel-in-progress: true
```
[.github/workflows/build.yml:17-19](), [.github/workflows/gradle.yml:11-13](), [.github/workflows/analyze.yml:7-9]()

Sources: [.github/workflows/build.yml:1-19](), [.github/workflows/gradle.yml:1-13](), [.github/workflows/analyze.yml:1-9]()

---

# Page: Testing Framework

# Testing Framework

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [brut.apktool/apktool-lib/src/main/java/brut/androlib/res/xml/ResXmlUtils.java](brut.apktool/apktool-lib/src/main/java/brut/androlib/res/xml/ResXmlUtils.java)
- [brut.apktool/apktool-lib/src/test/java/brut/androlib/AndResGuardTest.java](brut.apktool/apktool-lib/src/test/java/brut/androlib/AndResGuardTest.java)
- [brut.apktool/apktool-lib/src/test/java/brut/androlib/BaseTest.java](brut.apktool/apktool-lib/src/test/java/brut/androlib/BaseTest.java)
- [brut.apktool/apktool-lib/src/test/java/brut/androlib/BuildAndDecodeApkTest.java](brut.apktool/apktool-lib/src/test/java/brut/androlib/BuildAndDecodeApkTest.java)
- [brut.apktool/apktool-lib/src/test/java/brut/androlib/BuildAndDecodeJarTest.java](brut.apktool/apktool-lib/src/test/java/brut/androlib/BuildAndDecodeJarTest.java)
- [brut.apktool/apktool-lib/src/test/java/brut/androlib/CompactResourceTest.java](brut.apktool/apktool-lib/src/test/java/brut/androlib/CompactResourceTest.java)
- [brut.apktool/apktool-lib/src/test/java/brut/androlib/LargeCompactResourceTest.java](brut.apktool/apktool-lib/src/test/java/brut/androlib/LargeCompactResourceTest.java)
- [brut.apktool/apktool-lib/src/test/java/brut/androlib/LargeIntsInManifestTest.java](brut.apktool/apktool-lib/src/test/java/brut/androlib/LargeIntsInManifestTest.java)
- [brut.apktool/apktool-lib/src/test/java/brut/androlib/NetworkConfigTest.java](brut.apktool/apktool-lib/src/test/java/brut/androlib/NetworkConfigTest.java)
- [brut.apktool/apktool-lib/src/test/java/brut/androlib/NoNetworkConfigTest.java](brut.apktool/apktool-lib/src/test/java/brut/androlib/NoNetworkConfigTest.java)
- [brut.apktool/apktool-lib/src/test/java/brut/androlib/ProviderAttributeTest.java](brut.apktool/apktool-lib/src/test/java/brut/androlib/ProviderAttributeTest.java)
- [brut.apktool/apktool-lib/src/test/java/brut/androlib/StrippedNamespaceTest.java](brut.apktool/apktool-lib/src/test/java/brut/androlib/StrippedNamespaceTest.java)
- [brut.apktool/apktool-lib/src/test/resources/testapp/AndroidManifest.xml](brut.apktool/apktool-lib/src/test/resources/testapp/AndroidManifest.xml)
- [brut.j.zip/src/main/java/brut/zip/ZipArchive.java](brut.j.zip/src/main/java/brut/zip/ZipArchive.java)
- [brut.j.zip/src/main/java/brut/zip/ZipUtils.java](brut.j.zip/src/main/java/brut/zip/ZipUtils.java)

</details>



## Purpose and Scope

This document describes Apktool's testing infrastructure, centered around the `BaseTest` class defined in `brut.androlib.BaseTest` `[brut.apktool/apktool-lib/src/test/java/brut/androlib/BaseTest.java:38-164]`. The framework provides reusable test fixtures, XML comparison strategies via XMLUnit `[brut.apktool/apktool-lib/src/test/java/brut/androlib/BaseTest.java:35-50]`, and file comparison methods `[brut.apktool/apktool-lib/src/test/java/brut/androlib/BaseTest.java:114-130]`. It enables integration testing of APK decode/build cycles by comparing decoded APK contents against expected outputs, verifying resource compression `[brut.apktool/apktool-lib/src/test/java/brut/androlib/BuildAndDecodeApkTest.java:76-85]`, and testing security-related scenarios like manifest attribute patching `[brut.apktool/apktool-lib/src/test/java/brut/androlib/BuildAndDecodeApkTest.java:93-111]`, alongside structured testapp resource fixtures `[brut.apktool/apktool-lib/src/test/resources/testapp/AndroidManifest.xml:1-23]`.

## Test Infrastructure Overview

The testing framework provides a structured base class that all test cases extend, establishing common fixtures and comparison utilities. It relies on JUnit 4 and XMLUnit for structural validation.

### Natural Language to Code Entity Space: Test Infrastructure
```mermaid
graph TB
    subgraph "JUnit Framework"
        JUnit["JUnit4<br/>TestRunner"]
    end
    
    subgraph "Apktool Test Infrastructure"
        BaseTest["BaseTest<br/>brut.androlib.BaseTest"]
        TestFixtures["StaticTestFixtures<br/>sConfig, sTmpDir<br/>sTestOrigDir, sTestNewDir"]
        Lifecycle["LifecycleMethods<br/>@BeforeClass, @AfterClass"]
    end
    
    subgraph "XML Comparison"
        XMLUnit["XMLUnitLibrary<br/>custommonkey.xmlunit"]
        DetailedDiff["DetailedDiff<br/>Element-level comparison"]
        ElementQualifier["ElementQualifier<br/>ElementNameAndAttributeQualifier"]
    end
    
    subgraph "Test Utilities"
        CopyRes["copyResourceDir()<br/>Extract test data"]
        ReadText["readTextFile()<br/>Read file content"]
        CompareBin["compareBinaryFolder()<br/>File existence check"]
        CompareXML["compareXmlFiles()<br/>Structural comparison"]
    end
    
    subgraph "Concrete Test Implementations"
        BuildDecode["BuildAndDecodeJarTest<br/>brut.androlib.BuildAndDecodeJarTest"]
        Compression["UnknownCompressionTest<br/>brut.androlib.AndResGuardTest"]
        Manifest["LargeIntsInManifestTest<br/>brut.androlib.LargeIntsInManifestTest"]
        Provider["ProviderAttributeTest<br/>brut.androlib.ProviderAttributeTest"]
        BuildDecodeApk["BuildAndDecodeApkTest<br/>brut.androlib.BuildAndDecodeApkTest"]
        AndRes["AndResGuardTest<br/>brut.androlib.AndResGuardTest"]
        Compact["CompactResourceTest<br/>brut.androlib.CompactResourceTest"]
    end
    
    JUnit --> ConcreteTests
    ConcreteTests --> BuildDecode
    ConcreteTests --> Compression
    ConcreteTests --> Manifest
    ConcreteTests --> Provider
    ConcreteTests --> BuildDecodeApk
    ConcreteTests --> AndRes
    ConcreteTests --> Compact
    
    BuildDecode & Compression & Manifest & Provider & BuildDecodeApk & AndRes & Compact --> BaseTest
    
    BaseTest --> TestFixtures
    BaseTest --> Lifecycle
    BaseTest --> CopyRes
    BaseTest --> ReadText
    BaseTest --> CompareBin
    BaseTest --> CompareXML
    
    CompareXML --> XMLUnit
    XMLUnit --> DetailedDiff
    DetailedDiff --> ElementQualifier
```

Sources: `[brut.apktool/apktool-lib/src/test/java/brut/androlib/BaseTest.java:17-51]()`, `[brut.apktool/apktool-lib/src/test/java/brut/androlib/BuildAndDecodeApkTest.java:35-36]()`

---

## BaseTest Class

The `BaseTest` class serves as the foundation for all integration tests, providing shared configuration, temporary directory management, and comparison utilities `[brut.apktool/apktool-lib/src/test/java/brut/androlib/BaseTest.java:38-164]`.

### Static Test Fixtures

The framework maintains static fixtures shared across all tests within a class `[brut.apktool/apktool-lib/src/test/java/brut/androlib/BaseTest.java:41-45]`:

| Fixture | Type | Purpose | Source Citation |
|---------|------|---------|-----------------|
| `sConfig` | `Config` | Test configuration instance with tag "TEST" | `[brut.apktool/apktool-lib/src/test/java/brut/androlib/BaseTest.java:41-41]()` |
| `sTmpDir` | `Path` | Temporary directory for test artifacts | `[brut.apktool/apktool-lib/src/test/java/brut/androlib/BaseTest.java:42-42]()` |
| `sTestOrigDir` | `Path` | Directory containing original/control files | `[brut.apktool/apktool-lib/src/test/java/brut/androlib/BaseTest.java:43-43]()` |
| `sTestNewDir` | `Path` | Directory containing newly decoded files | `[brut.apktool/apktool-lib/src/test/java/brut/androlib/BaseTest.java:44-44]()` |

### Lifecycle Management

The test lifecycle follows JUnit's class-level setup/teardown pattern to minimize overhead when processing large APKs `[brut.apktool/apktool-lib/src/test/java/brut/androlib/BaseTest.java:56-74]`:

```mermaid
sequenceDiagram
    participant JUnit as "JUnitRunner"
    participant BaseTest as "BaseTest"
    participant Framework as "Framework"
    participant OS as "Files/IOUtils"
    
    Note over JUnit,OS: "Class-Level Setup"
    JUnit->>BaseTest: "@BeforeClass beforeEachClass()"
    BaseTest->>BaseTest: "sConfig = new Config(TAG)"
    BaseTest->>Framework: "cleanFrameworkFile()"
    Framework->>OS: "deleteIfExists(1.apk)"
    BaseTest->>OS: "createTempDirectory(BRUT)"
    OS-->>BaseTest: "sTmpDir"
    
    Note over JUnit,OS: "Test Execution"
    loop "For each test method"
        JUnit->>BaseTest: "@Before beforeEachTest()"
        BaseTest->>BaseTest: "sConfig = new Config(TAG)"
        JUnit->>BaseTest: "@Test testMethod()"
    end
    
    Note over JUnit,OS: "Class-Level Teardown"
    JUnit->>BaseTest: "@AfterClass afterEachClass()"
    BaseTest->>OS: "deleteDirectory(sTmpDir)"
    BaseTest->>Framework: "cleanFrameworkFile()"
```

The framework file cleanup ensures that tests do not rely on pre-existing framework installations in the user's home directory `[brut.apktool/apktool-lib/src/test/java/brut/androlib/BaseTest.java:52-54]()`.

Sources: `[brut.apktool/apktool-lib/src/test/java/brut/androlib/BaseTest.java:56-74]()`

---

## Test Utilities & Comparison Strategies

`BaseTest` includes utility methods to bridge the gap between resources stored in the JAR and the local filesystem, alongside XMLUnit comparison strategies `[brut.apktool/apktool-lib/src/test/java/brut/androlib/BaseTest.java:46-164]`.

### Helper Methods

* **`copyResourceDir(Class<?> clz, String path, Path dest)`**: Recursively copies a directory from test resources to a destination directory `[brut.apktool/apktool-lib/src/test/java/brut/androlib/BaseTest.java:89-92]()`.
* **`readTextFile(Path file)`**: Reads the entire content of a file into a `String` using `Files.readAllBytes` `[brut.apktool/apktool-lib/src/test/java/brut/androlib/BaseTest.java:94-96]()`.
* **`readHeaderOfFile(Path file, int size)`**: Reads a specific number of bytes from the start of a file for magic number or header validation `[brut.apktool/apktool-lib/src/test/java/brut/androlib/BaseTest.java:98-108]()`.

### XML Comparison

XML files are compared using XMLUnit with XXE protection, attribute order ignoring, and whitespace ignoring enabled `[brut.apktool/apktool-lib/src/test/java/brut/androlib/BaseTest.java:46-50]`:

| Method | Strategy | Source Citation |
|--------|----------|-----------------|
| `compareXmlFiles(String path)` | Basic structural comparison using `assertXMLEqual` | `[brut.apktool/apktool-lib/src/test/java/brut/androlib/BaseTest.java:140-142]()` |
| `compareValuesFiles(String path)` | Resource-specific comparison using `ElementNameAndAttributeQualifier("name")`. This ensures that `<string name="a">` matches `<string name="a">` even if element order has changed | `[brut.apktool/apktool-lib/src/test/java/brut/androlib/BaseTest.java:132-138]()` |

### Binary and Folder Comparison

* **`compareBinaryFolder(String path)`**: Verifies that all regular files present in the control directory also exist in the test directory `[brut.apktool/apktool-lib/src/test/java/brut/androlib/BaseTest.java:114-130]()`.

Sources: `[brut.apktool/apktool-lib/src/test/java/brut/androlib/BaseTest.java:46-164]()`

---

## Build and Decode Patterns

### Natural Language to Code Entity Space: Build and Decode Workflow
```mermaid
graph LR
    subgraph "Setup Phase"
        Resource["Test Resource Folder<br/>testapp"]
        Copy["BaseTest.copyResourceDir()<br/>brut.androlib.BaseTest"]
        OrigDir["sTestOrigDir<br/>Path"]
    end
    
    subgraph "Processing Phase"
        Builder["ApkBuilder.build()<br/>brut.androlib.ApkBuilder"]
        Artifact["Generated APK<br/>testapp.apk"]
        Decoder["ApkDecoder.decode()<br/>brut.androlib.ApkDecoder"]
        NewDir["sTestNewDir<br/>Path"]
    end
    
    subgraph "Validation Phase"
        CompXML["BaseTest.compareXmlFiles()<br/>brut.androlib.BaseTest"]
        CompVal["BaseTest.compareValuesFiles()<br/>brut.androlib.BaseTest"]
        ApkInfoLoad["ApkInfo.load()<br/>brut.androlib.meta.ApkInfo"]
    end
    
    Resource --> Copy --> OrigDir
    OrigDir --> Builder --> Artifact
    Artifact --> Decoder --> NewDir
    NewDir --> CompXML & CompVal & ApkInfoLoad
```

Sources: `[brut.apktool/apktool-lib/src/test/java/brut/androlib/BuildAndDecodeApkTest.java:38-56]()`

### Standard BuildAndDecodeTest Pattern

`BuildAndDecodeApkTest` exercises the full bidirectional pipeline `[brut.apktool/apktool-lib/src/test/java/brut/androlib/BuildAndDecodeApkTest.java:35-197]`:
1. Unpack original resources using `copyResourceDir` `[brut.apktool/apktool-lib/src/test/java/brut/androlib/BuildAndDecodeApkTest.java:44-44]`.
2. Build into an APK via `ApkBuilder` `[brut.apktool/apktool-lib/src/test/java/brut/androlib/BuildAndDecodeApkTest.java:50-50]`.
3. Decode the resulting APK via `ApkDecoder` `[brut.apktool/apktool-lib/src/test/java/brut/androlib/BuildAndDecodeApkTest.java:53-53]`.
4. Validate resource integrity, feature flags, zero-byte file compression settings, and manifest attributes `[brut.apktool/apktool-lib/src/test/java/brut/androlib/BuildAndDecodeApkTest.java:69-111]`.

### Specialized Feature & Edge Case Tests

* **Compact Resources**: `CompactResourceTest` verifies decoding of sparse and compact resource tables with thousands of string entries `[brut.apktool/apktool-lib/src/test/java/brut/androlib/CompactResourceTest.java:28-47]()`.
* **Large Compact Resources**: `LargeCompactResourceTest` ensures large-scale resource table processing succeeds without memory or indexing exceptions `[brut.apktool/apktool-lib/src/test/java/brut/androlib/LargeCompactResourceTest.java:28-47]()`.
* **Network Security Configuration**: `NoNetworkConfigTest` and `NetworkConfigTest` validate network security config injection and manifest attribute correlation `[brut.apktool/apktool-lib/src/test/java/brut/androlib/NoNetworkConfigTest.java:29-83]()`.
* **Provider Attributes**: `ProviderAttributeTest` confirms string replacement and provider tag preservation across multiple decode/build cycles `[brut.apktool/apktool-lib/src/test/java/brut/androlib/ProviderAttributeTest.java:25-59]()`.

Sources: `[brut.apktool/apktool-lib/src/test/java/brut/androlib/BuildAndDecodeApkTest.java:35-197]`, `[brut.apktool/apktool-lib/src/test/java/brut/androlib/CompactResourceTest.java:28-47]`, `[brut.apktool/apktool-lib/src/test/java/brut/androlib/NoNetworkConfigTest.java:29-83]`

---

## TestApp Resource Fixtures

Apktool includes comprehensive resource fixtures under `testapp`, which serve as reference validation points for resource parsing, formatting strings, and manifest features `[brut.apktool/apktool-lib/src/test/resources/testapp/AndroidManifest.xml:1-23]`.

### TestApp AndroidManifest.xml

The `testapp/AndroidManifest.xml` fixture exercises advanced manifest parsing features including feature flags, app categories, accessibility services, and typed metadata `[brut.apktool/apktool-lib/src/test/resources/testapp/AndroidManifest.xml:1-23]`:

```xml
<?xml version="1.0" encoding="utf-8"?>
<manifest xmlns:android="http://schemas.android.com/apk/res/android" android:appCategory="game" package="brut.apktool.testapp" platformBuildVersionCode="23" platformBuildVersionName="6.0-2438415">
    <uses-feature android:glEsVersion="0x20000" />
    <uses-feature android:glEsVersion="0x30002" />
    <application android:label="Issue2799 &amp; B" android:enableOnBackInvokedCallback="true" android:isAccessibilityTool="false">
        <service android:name=".MyAccessibilityService" android:foregroundServiceType="shortService">
            <meta-data
                android:name="android.accessibilityservice"
                android:resource="@xml/accessibility_service_config" />
        </service>
        <fragment android:name=".views.Issue3427"/>
        <meta-data android:name="test_int" android:value="12345" />
        <meta-data android:name="test_int_as_string" android:value="\12345" />
    </application>
    <activity android:name=".MainActivity" android:featureFlag="brut.feature.activity">
        <intent-filter>
            <action android:name="android.intent.action.MAIN" />
            <category android:name="android.intent.category.LAUNCHER" />
        </intent-filter>
    </activity>
    <uses-permission android:name="android.permission.BLUETOOTH_SCAN" android:usesPermissionFlags="neverForLocation" />
    <permission android:featureFlag="brut.feature.permission" android:label="Test Permission" android:name="brut.permission.TEST" android:permissionGroup="android.permission-group.UNDEFINED" android:protectionLevel="signature" />
</manifest>
```

Sources: `[brut.apktool/apktool-lib/src/test/resources/testapp/AndroidManifest.xml:1-23]()`

---

# Page: Regression Test Catalog

# Regression Test Catalog

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [brut.apktool/apktool-lib/src/test/java/brut/androlib/AndroidOreoNotSparseTest.java](brut.apktool/apktool-lib/src/test/java/brut/androlib/AndroidOreoNotSparseTest.java)
- [brut.apktool/apktool-lib/src/test/java/brut/androlib/AndroidOreoSparseTest.java](brut.apktool/apktool-lib/src/test/java/brut/androlib/AndroidOreoSparseTest.java)
- [brut.apktool/apktool-lib/src/test/java/brut/androlib/DecodeResolveTest.java](brut.apktool/apktool-lib/src/test/java/brut/androlib/DecodeResolveTest.java)
- [brut.apktool/apktool-lib/src/test/java/brut/androlib/Empty9PatchTest.java](brut.apktool/apktool-lib/src/test/java/brut/androlib/Empty9PatchTest.java)
- [brut.apktool/apktool-lib/src/test/java/brut/androlib/ExternalEntityTest.java](brut.apktool/apktool-lib/src/test/java/brut/androlib/ExternalEntityTest.java)
- [brut.apktool/apktool-lib/src/test/java/brut/androlib/MinifiedArscTest.java](brut.apktool/apktool-lib/src/test/java/brut/androlib/MinifiedArscTest.java)
- [brut.apktool/apktool-lib/src/test/java/brut/androlib/MissingVersionManifestTest.java](brut.apktool/apktool-lib/src/test/java/brut/androlib/MissingVersionManifestTest.java)
- [brut.apktool/apktool-lib/src/test/java/brut/androlib/OutsideOfDirectoryEntryTest.java](brut.apktool/apktool-lib/src/test/java/brut/androlib/OutsideOfDirectoryEntryTest.java)
- [brut.apktool/apktool-lib/src/test/java/brut/androlib/ParentDirectoryTraversalTest.java](brut.apktool/apktool-lib/src/test/java/brut/androlib/ParentDirectoryTraversalTest.java)
- [brut.apktool/apktool-lib/src/test/java/brut/androlib/ReferenceVersionCodeTest.java](brut.apktool/apktool-lib/src/test/java/brut/androlib/ReferenceVersionCodeTest.java)
- [brut.apktool/apktool-lib/src/test/java/brut/androlib/SharedLibraryTest.java](brut.apktool/apktool-lib/src/test/java/brut/androlib/SharedLibraryTest.java)
- [brut.apktool/apktool-lib/src/test/java/brut/androlib/SkipAssetTest.java](brut.apktool/apktool-lib/src/test/java/brut/androlib/SkipAssetTest.java)
- [brut.apktool/apktool-lib/src/test/java/brut/androlib/SparseFlagTest.java](brut.apktool/apktool-lib/src/test/java/brut/androlib/SparseFlagTest.java)
- [brut.apktool/apktool-lib/src/test/java/brut/androlib/UnknownCompressionTest.java](brut.apktool/apktool-lib/src/test/java/brut/androlib/UnknownCompressionTest.java)

</details>



## Purpose and Scope

The regression test catalog documents the suite of targeted tests in `brut.androlib` designed to prevent the reintroduction of known bugs, edge-case failures, and security vulnerabilities during Apktool development. These tests cover secure APK extraction, non-standard resource table structures, compression preservation, shared library dependency resolution, manifest parsing edge cases, and metadata serialization consistency.

---

## 1. Security and Path Traversal Regression Tests

Path traversal attacks and malformed archive entries (often referred to as "Zip Slip") attempt to write files outside of the intended extraction directory during decoding. Apktool enforces strict checks on archive paths. Furthermore, XXE (XML External Entity) prevention tests verify that malicious DOCTYPE declarations are rejected during building.

Key regression tests in this category include:
*   `ParentDirectoryTraversalTest` (`issue1498`): Ensures that APKs containing relative path elements or malformed directory entries are handled safely without writing to parent directories [brut.apktool/apktool-lib/src/test/java/brut/androlib/ParentDirectoryTraversalTest.java:24-40]().
*   `OutsideOfDirectoryEntryTest` (`issue1589`): Verifies that files attempting to escape the target directory structure are safely skipped during `ApkDecoder` execution [brut.apktool/apktool-lib/src/test/java/brut/androlib/OutsideOfDirectoryEntryTest.java:25-42]().
*   `ExternalEntityTest` (`doctype`): Verifies that external entity expansion and malicious doctypes trigger a `SAXException` wrapped in an `AndrolibException` during `ApkBuilder` execution [brut.apktool/apktool-lib/src/test/java/brut/androlib/ExternalEntityTest.java:25-40]().

Title: Path Traversal and Security Code Entity Flow
```mermaid
graph TD
    ParentDirectoryTraversalTest -->|Configures| Config
    Config -->|Passed to| ApkDecoder
    ApkDecoder -->|Validates Paths via| ExtFile
    OutsideOfDirectoryEntryTest -->|Decodes via| ApkDecoder
    ExternalEntityTest -->|Invokes| ApkBuilder
    ApkBuilder -->|Catches| AndrolibException
    AndrolibException -->|Wraps| SAXException

    sub1["Sources: brut.apktool/apktool-lib/src/test/java/brut/androlib/ParentDirectoryTraversalTest.java, brut.apktool/apktool-lib/src/test/java/brut/androlib/OutsideOfDirectoryEntryTest.java, brut.apktool/apktool-lib/src/test/java/brut/androlib/ExternalEntityTest.java"]
    style sub1 fill:none,stroke:none
```
Sources: `brut.apktool/apktool-lib/src/test/java/brut/androlib/ParentDirectoryTraversalTest.java`, `brut.apktool/apktool-lib/src/test/java/brut/androlib/OutsideOfDirectoryEntryTest.java`, `brut.apktool/apktool-lib/src/test/java/brut/androlib/ExternalEntityTest.java`

---

## 2. Compression Handling and Asset Filtering Tests

When rebuilding an APK, maintaining the original compression level (stored vs. deflated) of raw assets and resource files is critical for application performance and integrity. Asset filtering tests verify selective decoding of assets.

`UnknownCompressionTest` and `SkipAssetTest` exercise multiple compression and filtering scenarios:
*   `pkmExtensionDeflatedTest`: Verifies that `.pkm` texture files maintain their deflated compression level (`8`) through decode-build cycles [brut.apktool/apktool-lib/src/test/java/brut/androlib/UnknownCompressionTest.java:54-64]().
*   `doubleExtensionStoredTest`: Verifies that files with multiple extensions (e.g., `two.extension.file`) retain a stored compression level (`0`) [brut.apktool/apktool-lib/src/test/java/brut/androlib/UnknownCompressionTest.java:67-76]().
*   `confirmJsonFileIsDeflatedTest`: Ensures `.json` files default to deflated streams [brut.apktool/apktool-lib/src/test/java/brut/androlib/UnknownCompressionTest.java:79-86]().
*   `confirmPngFileIsStoredTest`: Validates asset compression handling overrides or preservation rules for specific graphic formats [brut.apktool/apktool-lib/src/test/java/brut/androlib/UnknownCompressionTest.java:89-96]().
*   `checkIfEnablingSkipAssetWorks`: Validates that setting `Config.DecodeAssets.NONE` skips extraction of asset directories such as Kotlin builtins [brut.apktool/apktool-lib/src/test/java/brut/androlib/SkipAssetTest.java:34-43]().

Title: Compression and Asset Filtering Code Entity Mapping
```mermaid
graph TD
    UnknownCompressionTest -->|Loads| unknown_compression.apk
    unknown_compression.apk -->|Decodes via| ApkDecoder
    ApkDecoder -->|Rebuilds via| ApkBuilder
    ApkBuilder -->|Inspects File via| ApkFile
    SkipAssetTest -->|Sets Config| ConfigSetDecodeAssets["Config.setDecodeAssets"]
    ConfigSetDecodeAssets -->|Controls Extraction in| ApkDecoder

    sub2["Sources: brut.apktool/apktool-lib/src/test/java/brut/androlib/UnknownCompressionTest.java, brut.apktool/apktool-lib/src/test/java/brut/androlib/SkipAssetTest.java"]
    style sub2 fill:none,stroke:none
```
Sources: `brut.apktool/apktool-lib/src/test/java/brut/androlib/UnknownCompressionTest.java`, `brut.apktool/apktool-lib/src/test/java/brut/androlib/SkipAssetTest.java`

---

## 3. Sparse, Compact, and Minified ARSC Regression Tests

Android's binary resource table (`resources.arsc`) format often contains minified or custom package structures generated by obfuscators or alternative build pipelines, as well as sparse entries introduced in Android Oreo.

Notable tests:
*   `MinifiedArscTest` (`issue1157`): Validates decoding of minified resource tables where custom view attributes and namespaces are resolved correctly into XML output files like `res/xml/custom.xml` [brut.apktool/apktool-lib/src/test/java/brut/androlib/MinifiedArscTest.java:25-49]().
*   `AndroidOreoSparseTest` (`issue1594`): Verifies proper decode and build cycle behavior for sparse resource tables introduced in Android Oreo (API 26), ensuring correct generation of directories like `res/values-v26/strings.xml` [brut.apktool/apktool-lib/src/test/java/brut/androlib/AndroidOreoSparseTest.java:25-53]().
*   `AndroidOreoNotSparseTest` (`issue1594`): Validates non-sparse resource table variants for Oreo packages during round-trip decoding and building [brut.apktool/apktool-lib/src/test/java/brut/androlib/AndroidOreoNotSparseTest.java:25-48]().

Title: ARSC Parsing and Oreo Resource Flow
```mermaid
graph TD
    MinifiedArscTest -->|Decodes via| ApkDecoder
    AndroidOreoSparseTest -->|Processes sparse.apk| ApkDecoder
    AndroidOreoNotSparseTest -->|Processes not_sparse.apk| ApkDecoder
    ApkDecoder -->|Invokes| BinaryResourceParser
    BinaryResourceParser -->|Parses| ResTable
    ResTable -->|Rebuilt by| ApkBuilder

    sub3["Sources: brut.apktool/apktool-lib/src/test/java/brut/androlib/MinifiedArscTest.java, brut.apktool/apktool-lib/src/test/java/brut/androlib/AndroidOreoSparseTest.java, brut.apktool/apktool-lib/src/test/java/brut/androlib/AndroidOreoNotSparseTest.java"]
    style sub3 fill:none,stroke:none
```
Sources: `brut.apktool/apktool-lib/src/test/java/brut/androlib/MinifiedArscTest.java`, `brut.apktool/apktool-lib/src/test/java/brut/androlib/AndroidOreoSparseTest.java`, `brut.apktool/apktool-lib/src/test/java/brut/androlib/AndroidOreoNotSparseTest.java`

---

## 4. Shared Libraries and JAR Building Tests

Apktool supports compiling and decoding applications that depend on external shared libraries (frameworks or shared APKs exposing public resources).

Key test classes:
*   `SharedLibraryTest`: Validates the workflow for shared library dependency injection by registering compiled shared libraries into `Config.getLibraryFiles()` and decoding/building client packages [brut.apktool/apktool-lib/src/test/java/brut/androlib/SharedLibraryTest.java:25-57]().

Title: Shared Library Processing Flow
```mermaid
graph TD
    SharedLibraryTest -->|Decodes/Builds| libraryApk["library.apk"]
    libraryApk -->|Registers Path| ConfigGetLibraryFiles["Config.getLibraryFiles"]
    ConfigGetLibraryFiles -->|Decodes Client| clientApk["client.apk"]

    sub4["Sources: brut.apktool/apktool-lib/src/test/java/brut/androlib/SharedLibraryTest.java"]
    style sub4 fill:none,stroke:none
```
Sources: `brut.apktool/apktool-lib/src/test/java/brut/androlib/SharedLibraryTest.java`

---

## 5. Manifest Edge Cases and Attribute Regression Tests

Android Manifests and compiled XML files occasionally feature missing version attributes or reference expressions used where literals are expected.

Key test classes:
*   `MissingVersionManifestTest` (`issue1264`): Confirms that manifests missing standard version attributes parse gracefully without throwing `NullPointerExceptions`, resulting in a `null` `versionName` loaded via `ApkInfo.load()` [brut.apktool/apktool-lib/src/test/java/brut/androlib/MissingVersionManifestTest.java:26-43]().
*   `ReferenceVersionCodeTest` (`issue1234`): Validates handling when resource references are encountered in version fields [brut.apktool/apktool-lib/src/test/java/brut/androlib/ReferenceVersionCodeTest.java:26-43]().

Sources: `brut.apktool/apktool-lib/src/test/java/brut/androlib/MissingVersionManifestTest.java`, `brut.apktool/apktool-lib/src/test/java/brut/androlib/ReferenceVersionCodeTest.java`

---

## 6. Resource Resolution and Decoding Configuration Tests

Decoding modes govern how deeply resource tables resolve type references, attributes, and colors during disassembly.

*   `DecodeResolveTest` (`issue2836`): Validates `Config.DecodeResolve` modes (`DEFAULT`, `GREEDY`, and `LAZY`) to ensure that tag counts and element definitions in resource files such as `attrs.xml`, `colors.xml`, and `public.xml` adhere to expected thresholds [brut.apktool/apktool-lib/src/test/java/brut/androlib/DecodeResolveTest.java:28-101]().

Sources: `brut.apktool/apktool-lib/src/test/java/brut/androlib/DecodeResolveTest.java`

---

# Page: Glossary

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [brut.apktool/apktool-cli/src/main/java/brut/apktool/Main.java](brut.apktool/apktool-cli/src/main/java/brut/apktool/Main.java)
- [brut.apktool/apktool-lib/src/main/java/brut/androlib/ApkBuilder.java](brut.apktool/apktool-lib/src/main/java/brut/androlib/ApkBuilder.java)
- [brut.apktool/apktool-lib/src/main/java/brut/androlib/ApkDecoder.java](brut.apktool/apktool-lib/src/main/java/brut/androlib/ApkDecoder.java)
- [brut.apktool/apktool-lib/src/main/java/brut/androlib/Config.java](brut.apktool/apktool-lib/src/main/java/brut/androlib/Config.java)
- [brut.apktool/apktool-lib/src/main/java/brut/androlib/res/decoder/BinaryResourceParser.java](brut.apktool/apktool-lib/src/main/java/brut/androlib/res/decoder/BinaryResourceParser.java)
- [brut.apktool/apktool-lib/src/main/java/brut/androlib/res/table/ResPackage.java](brut.apktool/apktool-lib/src/main/java/brut/androlib/res/table/ResPackage.java)
- [brut.apktool/apktool-lib/src/main/resources/prebuilt/linux/aapt2](brut.apktool/apktool-lib/src/main/resources/prebuilt/linux/aapt2)
- [brut.apktool/apktool-lib/src/main/resources/prebuilt/macosx/aapt2](brut.apktool/apktool-lib/src/main/resources/prebuilt/macosx/aapt2)
- [brut.apktool/apktool-lib/src/main/resources/prebuilt/windows/aapt2.exe](brut.apktool/apktool-lib/src/main/resources/prebuilt/windows/aapt2.exe)
- [brut.apktool/apktool-lib/src/test/resources/testapp/res/values-mcc001/layouts.xml](brut.apktool/apktool-lib/src/test/resources/testapp/res/values-mcc001/layouts.xml)

</details>



This glossary defines technical terms, domain-specific jargon, abbreviations, and internal architectural concepts used within the Apktool codebase. It serves as a reference for onboarding engineers to understand how Android-specific concepts map to Java implementation.

## Core Domain Terms

### APK (Android Package)
The standard package format for Android applications. In Apktool, an APK is typically wrapped or accessed via `ApkFile` or directory abstractions to handle its contents as either a ZIP archive or a flat directory on disk.
*   **Implementation**: `brut.androlib.ApkFile` [brut.apktool/apktool-lib/src/main/java/brut/androlib/ApkDecoder.java:68-75]().
*   **Decoding/Building**: Managed by `ApkDecoder` [brut.apktool/apktool-lib/src/main/java/brut/androlib/ApkDecoder.java:45-81]() and `ApkBuilder` [brut.apktool/apktool-lib/src/main/java/brut/androlib/ApkBuilder.java:48-73]().

Sources: [brut.apktool/apktool-lib/src/main/java/brut/androlib/ApkDecoder.java:45-81](), [brut.apktool/apktool-lib/src/main/java/brut/androlib/ApkBuilder.java:48-73]()

### ARSC (Android Resource Table)
The `resources.arsc` file found inside an APK. It contains the compiled binary resource table that maps resource IDs to values or file paths.
*   **Implementation**: `brut.androlib.res.table.ResTable`.
*   **Data Flow**: Parsed into a `ResTable` object during decoding using `BinaryResourceParser` [brut.apktool/apktool-lib/src/main/java/brut/androlib/res/decoder/BinaryResourceParser.java:45-147]().

Sources: [brut.apktool/apktool-lib/src/main/java/brut/androlib/res/decoder/BinaryResourceParser.java:45-147]()

### Framework
A set of resources provided by the Android OS or device manufacturers (e.g., `framework-res.apk`). Apktool requires these to resolve resource IDs not defined within the app itself.
*   **Implementation**: `brut.androlib.res.Framework`.
*   **Management**: Framework files are installed and stored in platform-specific default directories managed via `Main` [brut.apktool/apktool-cli/src/main/java/brut/apktool/Main.java:69-82]().

Sources: [brut.apktool/apktool-cli/src/main/java/brut/apktool/Main.java:69-82]()

### Smali / Baksmali
The assembler and disassembler for the DEX format used by Dalvik/ART. Apktool integrates these to convert binary `.dex` files into human-readable `.smali` files and back.
*   **Implementation**: `brut.androlib.smali.SmaliDecoder` [brut.apktool/apktool-lib/src/main/java/brut/androlib/ApkDecoder.java:83-85]() and `SmaliBuilder` [brut.apktool/apktool-lib/src/main/java/brut/androlib/ApkBuilder.java:76-76]().

Sources: [brut.apktool/apktool-lib/src/main/java/brut/androlib/ApkDecoder.java:83-85](), [brut.apktool/apktool-lib/src/main/java/brut/androlib/ApkBuilder.java:76-76]()

---

## Architectural Concepts

### BackgroundWorker
A concurrency utility used to parallelize CPU-intensive tasks like Smali disassembly/assembly. It manages a pool of threads based on the user-provided `jobs` configuration.
*   **Implementation**: `brut.util.BackgroundWorker`.
*   **Usage**: Initialized in `ApkDecoder` [brut.apktool/apktool-lib/src/main/java/brut/androlib/ApkDecoder.java:86-86]() and `ApkBuilder` [brut.apktool/apktool-lib/src/main/java/brut/androlib/ApkBuilder.java:78-78]() when `mConfig.getJobs() > 1`.

Sources: [brut.apktool/apktool-lib/src/main/java/brut/androlib/ApkDecoder.java:83-87](), [brut.apktool/apktool-lib/src/main/java/brut/androlib/ApkBuilder.java:78-78]()

### Config
A configuration object that carries all user-defined parameters from the CLI (verbosity, framework paths, decoding flags) through the entire processing pipeline.
*   **Implementation**: `brut.androlib.Config` [brut.apktool/apktool-lib/src/main/java/brut/androlib/Config.java:22-84]().

Sources: [brut.apktool/apktool-lib/src/main/java/brut/androlib/Config.java:22-84]()

---

## Code Entity Mapping

### Action to Entity Mapping
This diagram bridges user-facing commands to the core classes that execute them.

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        A["DecodeAnAPK"]
        B["InstallFramework"]
    end

    subgraph "CodeEntitySpace"
        A --> Main["Main.java"]
        Main --> Decoder["ApkDecoder.java"]
        Decoder --> SmaliDec["SmaliDecoder.java"]
        Decoder --> ResDec["ResDecoder.java"]

        B --> Main
        Main --> Frame["Framework.java"]
    end
```
Sources: [brut.apktool/apktool-cli/src/main/java/brut/apktool/Main.java:19-41](), [brut.apktool/apktool-lib/src/main/java/brut/androlib/ApkDecoder.java:45-86]()

### Data Flow: Resource Parsing
This diagram tracks the transformation of the binary `resources.arsc` file into a structured `ResTable`.

```mermaid
flowchart LR
    subgraph "InputSpace"
        ARSC["resources.arsc"]
    end

    subgraph "ProcessingSpace"
        BRP["BinaryResourceParser.java"]
    end

    subgraph "ObjectSpace"
        RT["ResTable.java"]
        RP["ResPackage.java"]
    end

    ARSC --> BRP
    BRP --> RT
    RT --> RP
```
Sources: [brut.apktool/apktool-lib/src/main/java/brut/androlib/res/decoder/BinaryResourceParser.java:45-147](), [brut.apktool/apktool-lib/src/main/java/brut/androlib/res/table/ResPackage.java:31-53]()

---

## Technical Abbreviations & Jargon

| Term | Full Name / Definition | Code Pointer |
| :--- | :--- | :--- |
| **AAPT / AAPT2** | Android Asset Packaging Tool. Used to compile and link resources. | `brut.androlib.res.AaptManager` [brut.apktool/apktool-lib/src/main/java/brut/androlib/res/AaptManager.java]() |
| **DEX** | Dalvik Executable. The compiled code format for Android. | `ApkDecoder` [brut.apktool/apktool-lib/src/main/java/brut/androlib/ApkDecoder.java:137-152]() |
| **Config** | Container for execution options managed across CLI and library. | `brut.androlib.Config` [brut.apktool/apktool-lib/src/main/java/brut/androlib/Config.java:22-84]() |

Sources: [brut.apktool/apktool-lib/src/main/java/brut/androlib/res/AaptManager.java](), [brut.apktool/apktool-lib/src/main/java/brut/androlib/ApkDecoder.java:137-152](), [brut.apktool/apktool-lib/src/main/java/brut/androlib/Config.java:22-84]()

---

## Build System Terminology

### Version Suffixes and Configurations
*   **Config**: Central container for execution options managed via `brut.androlib.Config` [brut.apktool/apktool-lib/src/main/java/brut/androlib/Config.java:22-84]().
*   **Version Management**: Tracks current apktool release strings and runtime configurations across CLI and library components [brut.apktool/apktool-cli/src/main/java/brut/apktool/Main.java:19-41]().

Sources: [brut.apktool/apktool-cli/src/main/java/brut/apktool/Main.java:19-41](), [brut.apktool/apktool-lib/src/main/java/brut/androlib/Config.java:22-84]()