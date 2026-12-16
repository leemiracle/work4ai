<!-- source: DeepWiki mcp.deepwiki.com · repo REAndroid/ARSCLib · page 1 Overview · fetched 2026-11-16 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LICENSE](LICENSE)
- [README.md](README.md)
- [build.gradle](build.gradle)
- [src/main/java/com/reandroid/arsc/ARSCLib.java](src/main/java/com/reandroid/arsc/ARSCLib.java)
- [src/main/java/com/reandroid/arsc/model/FrameworkTable.java](src/main/java/com/reandroid/arsc/model/FrameworkTable.java)

</details>



ARSCLib is a Java library designed for reading, writing, and manipulating Android binary resources [`README.md:1-3`](). It is developed based on the AOSP structure of `androidfw/ResourceTypes.h` to serve as a complete replacement for `aapt`/`aapt2` [`README.md:3`](). The library provides comprehensive capabilities for working with resource tables (`resources.arsc`), binary XML files like `AndroidManifest.xml`, DEX files, and APK archives across all Java-supported platforms [`README.md:4-32`].

This parent page introduces ARSCLib's purpose, capabilities, and high-level architecture. For detailed guides and subsystem documentation, refer to the child pages and linked system sections below.

Sources: [README.md:1-32](), [build.gradle:1-10]()

## Purpose and Capabilities

ARSCLib empowers developers to inspect, modify, and generate Android packages programmatically [`README.md:4-16`]. Key capabilities include:
- Reading, writing, and modifying resource tables (`resources.arsc`) [README.md:4-5]()
- Handling binary XML files (`AndroidManifest.xml` and resource XMLs) [`README.md:6`]().
- Converting resources between binary formats and readable JSON or XML strings [`README.md:7-16`].
- Managing framework tables via `FrameworkTable` for system resource resolution [src/main/java/com/reandroid/arsc/model/FrameworkTable.java:40-48]().

Sources: [README.md:4-16](), [src/main/java/com/reandroid/arsc/model/FrameworkTable.java:40-48]()

## Child Pages and System Navigation

As a parent page, this document provides a high-level summary. Detailed discussions are organized into the following child pages and library modules:

- **Getting Started**: Setting up ARSCLib via Gradle dependencies and using basic code examples from the README [README.md:35-141](). For details, see [Getting Started](#1.1).
- **Testing and CI**: Test suite layout and GitHub Actions workflows. For details, see [Testing and CI](#1.2).
- **APK Module System**: Overview of `ApkModule` and archive manipulation [README.md:84-138](). For details, see [APK Module System](#2).
- **Resource Table System**: Overview of `resources.arsc` structure, package blocks, and resource values [README.md:68-110](). For details, see [Resource Table System](#3).
- **XML Processing System**: Binary XML handling, manifests, DOM, and pull parsers [README.md:87-130](). For details, see [XML Processing System](#4).
- **DEX File System**: DEX files, classes, methods, fields, and Smali integration. For details, see [DEX File System](#5).
- **Utility Systems**: Block abstractions, strings, collections, and JSON helpers [ARSCLib.java:21-58](). For details, see [Utility Systems](#6).
- **Advanced Topics**: Resource merging, shrinking, and performance optimization. For details, see [Advanced Topics](#7).

Sources: [README.md:35-141](), [src/main/java/com/reandroid/arsc/ARSCLib.java:21-58]()

## High-Level Architecture

The library core is organized around property management, version tracking, and resource table extensions such as `FrameworkTable`.

### Architecture Overview Diagram

```mermaid
graph TD
    ARSCLib["ARSCLib"] --> Properties["loadProperties"]
    ARSCLib --> Version["getVersion"]
    TableBlock["TableBlock"] --> FrameworkTable["FrameworkTable"]
    FrameworkTable --> VersionCode["getVersionCode"]
```

Sources: [src/main/java/com/reandroid/arsc/ARSCLib.java:21-58](), [src/main/java/com/reandroid/arsc/model/FrameworkTable.java:40-91]()

### Code Entity Mapping Diagram

```mermaid
graph TD
    LibraryCore["LibraryCore"] --> ARSCLibClass["com.reandroid.arsc.ARSCLib"]
    LibraryCore --> FrameworkTableClass["com.reandroid.arsc.model.FrameworkTable"]
    ARSCLibClass --> PropertyMethods["getName_getVersion_getRepo"]
    FrameworkTableClass --> FrameworkMethods["optimize_getVersionCode_setFrameworkName"]
```

Sources: [src/main/java/com/reandroid/arsc/ARSCLib.java:24-39](), [src/main/java/com/reandroid/arsc/model/FrameworkTable.java:40-112]()

---

