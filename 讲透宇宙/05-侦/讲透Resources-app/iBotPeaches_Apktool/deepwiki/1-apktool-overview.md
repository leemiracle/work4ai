<!-- source: DeepWiki mcp.deepwiki.com · repo iBotPeaches/Apktool · page 1 Apktool Overview · fetched 2026-11-16 -->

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

