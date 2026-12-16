<!-- source: DeepWiki mcp.deepwiki.com · repo iBotPeaches/Apktool · page 7 Utility Systems · fetched 2026-11-16 -->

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

