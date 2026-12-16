<!-- source: DeepWiki mcp.deepwiki.com · repo REAndroid/ARSCLib · page 7 Advanced Topics · fetched 2026-11-16 -->

# Advanced Topics

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/main/java/com/reandroid/arsc/refactor/ResourceMergeOption.java](src/main/java/com/reandroid/arsc/refactor/ResourceMergeOption.java)
- [src/main/java/com/reandroid/common/DiagnosticsReporter.java](src/main/java/com/reandroid/common/DiagnosticsReporter.java)
- [src/main/java/com/reandroid/graph/ApkBuildOption.java](src/main/java/com/reandroid/graph/ApkBuildOption.java)
- [src/main/java/com/reandroid/graph/ApkBuilder.java](src/main/java/com/reandroid/graph/ApkBuilder.java)
- [src/main/java/com/reandroid/graph/BaseDexClassProcessor.java](src/main/java/com/reandroid/graph/BaseDexClassProcessor.java)
- [src/main/java/com/reandroid/graph/RequiredClassesScanner.java](src/main/java/com/reandroid/graph/RequiredClassesScanner.java)
- [src/main/java/com/reandroid/graph/RequiredEntriesScanner.java](src/main/java/com/reandroid/graph/RequiredEntriesScanner.java)
- [src/main/java/com/reandroid/graph/VitalClassesSet.java](src/main/java/com/reandroid/graph/VitalClassesSet.java)
- [src/main/java/com/reandroid/graph/cleaners/UnusedClassComponentCleaner.java](src/main/java/com/reandroid/graph/cleaners/UnusedClassComponentCleaner.java)
- [src/main/java/com/reandroid/graph/cleaners/UnusedClassesCleaner.java](src/main/java/com/reandroid/graph/cleaners/UnusedClassesCleaner.java)
- [src/main/java/com/reandroid/graph/cleaners/UnusedCleaner.java](src/main/java/com/reandroid/graph/cleaners/UnusedCleaner.java)

</details>



This page serves as a high-level parent overview for advanced usage patterns in ARSCLib, including resource merging, code/resource shrinking via the `graph` package, and performance optimization for large APK architectures. Detailed technical specifications and implementation guides are maintained in the respective child pages.

For general library usage, refer to [Getting Started](#1.1). For foundational module architectures, see the [APK Module System](#2) and [Resource Table System](#3).

---

## 7.1 Resource Merging

Resource merging combines resource tables, entries, and configurations across multiple APKs or split bundles into a unified module container. ARSCLib handles filtering, conflict resolution, and undeclared reference resolution during the merge pipeline.

### Overview of Resource Merging

The merging process relies on configuration flags and predicates managed by `ResourceMergeOption` [src/main/java/com/reandroid/arsc/refactor/ResourceMergeOption.java:41-51](), which controls entry preservation, config filtering, and resource name whitelists. When merging multi-package setups or split APK modules, `ResourceBuilder` coordinates the recombination of package blocks and table structures.

For detailed instructions, split APK amalgamation, and conflict handling strategies, see [Resource Merging](#7.1).

```mermaid
Title: "Resource Merging Architecture"
flowchart TD
    A["ResourceMergeOption"] --> B["ResourceBuilder"]
    B --> C["TableBlock"]
    C --> D["PackageBlock"]
    D --> E["MergedModule"]
```
Sources: [src/main/java/com/reandroid/arsc/refactor/ResourceMergeOption.java:41-51](), [src/main/java/com/reandroid/graph/ApkBuilder.java:52-60]()

---

## 7.2 Code and Resource Shrinking (graph package)

The `com.reandroid.graph` package provides automated code and resource shrinking capabilities. It analyzes DEX bytecodes, manifests, and resource files to prune unused classes, methods, fields, annotations, and resource entries.

### Shrinking Pipeline and Code Entities

Code shrinking is orchestrated by `ApkBuilder` [src/main/java/com/reandroid/graph/ApkBuilder.java:34-42](), which iteratively invokes class and resource cleaners. The process relies on `VitalClassesSet` [src/main/java/com/reandroid/graph/VitalClassesSet.java:45-60]() to identify entry points (such as XML declarations, services, and native bindings) and `RequiredClassesScanner` [src/main/java/com/reandroid/graph/RequiredClassesScanner.java:27-38]() to traverse class dependencies. Unused components are then cleaned by classes like `UnusedClassesCleaner` [src/main/java/com/reandroid/graph/cleaners/UnusedClassesCleaner.java:29-36]().

For detailed instructions on setting build options (`ApkBuildOption`), running scanners, and configuring keep rules, see [Code and Resource Shrinking (graph package)](#7.2).

```mermaid
Title: "Shrinking Pipeline Mapping"
flowchart TD
    A["ApkBuildOption"] --> B["ApkBuilder"]
    B --> C["VitalClassesSet"]
    B --> D["RequiredClassesScanner"]
    B --> E["RequiredEntriesScanner"]
    C --> F["UnusedClassesCleaner"]
    D --> F
    E --> G["ResourceBuilder"]
```
Sources: [src/main/java/com/reandroid/graph/ApkBuilder.java:34-76](), [src/main/java/com/reandroid/graph/VitalClassesSet.java:45-60](), [src/main/java/com/reandroid/graph/RequiredClassesScanner.java:27-38](), [src/main/java/com/reandroid/graph/RequiredEntriesScanner.java:36-52](), [src/main/java/com/reandroid/graph/cleaners/UnusedClassesCleaner.java:29-36]()

---

## 7.3 Performance Optimization

Processing massive APK files containing gigabytes of assets and DEX code requires mindful memory and CPU management. ARSCLib supports targeted loading, streaming operations, and selective decoding to minimize overhead.

### Optimization Strategies

Key performance patterns include lazy-loading specific manifest or DEX sections, avoiding full table deserialization when inspecting isolated components, and compressing string pools during iterative rebuilds. 

For detailed benchmarks, memory management techniques, and framework caching strategies, see [Performance Optimization](#7.3).

```mermaid
Title: "Performance Optimization Flow"
flowchart TD
    A["LargeApkModule"] --> B["SelectiveLoading"]
    B --> C["TargetedUpdates"]
    C --> D["IncrementalWriting"]
```
Sources: [src/main/java/com/reandroid/apk/ApkModule.java:1-100]()

---

