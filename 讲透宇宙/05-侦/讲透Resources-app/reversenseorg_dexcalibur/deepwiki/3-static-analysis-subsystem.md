<!-- source: DeepWiki mcp.deepwiki.com · repo reversenseorg/dexcalibur · page 3 Static Analysis Subsystem · fetched 2026-11-16 -->

# Static Analysis Subsystem

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [inspectors/AndroidPermissions/main.ts](inspectors/AndroidPermissions/main.ts)
- [inspectors/PermissionAnalyzer/main.ts](inspectors/PermissionAnalyzer/main.ts)
- [inspectors/SecurityRating/main.ts](inspectors/SecurityRating/main.ts)
- [src/Analyzer.ts](src/Analyzer.ts)
- [src/AnalyzerDatabase.ts](src/AnalyzerDatabase.ts)
- [src/ApkPackagePatcher.ts](src/ApkPackagePatcher.ts)
- [src/BusEvent.ts](src/BusEvent.ts)
- [src/DataAnalyzer.ts](src/DataAnalyzer.ts)
- [src/DataLocation.ts](src/DataLocation.ts)
- [src/MagicHelper.ts](src/MagicHelper.ts)
- [src/ModelResource.ts](src/ModelResource.ts)
- [src/SearchAPI.ts](src/SearchAPI.ts)
- [src/analyzer/ProjectInput.ts](src/analyzer/ProjectInput.ts)
- [src/analyzer/StringAnalyzer.ts](src/analyzer/StringAnalyzer.ts)
- [src/android/AndroidAppAnalyzer.ts](src/android/AndroidAppAnalyzer.ts)
- [src/android/analyzer/AndroidDataAnalyzer.ts](src/android/analyzer/AndroidDataAnalyzer.ts)
- [src/android/analyzer/AndroidPackageAnalyzer.ts](src/android/analyzer/AndroidPackageAnalyzer.ts)
- [src/database/ProjectDatabase.ts](src/database/ProjectDatabase.ts)
- [src/formats/identifier/FileFormatDetector.ts](src/formats/identifier/FileFormatDetector.ts)
- [src/tags/TagManager.ts](src/tags/TagManager.ts)
- [src/tags/common/TagPresets.ts](src/tags/common/TagPresets.ts)

</details>



## Purpose and Scope

The Static Analysis Subsystem serves as the core static processing pipeline for Dexcalibur. It handles raw inputs, detects file formats, parses bytecode and binary structures, constructs an in-memory object model, and executes platform-specific analyzers for Android, iOS, and native binaries. Finally, it indexes all artifacts into a searchable database using the Merlin query engine and `SearchAPI`. 

This is a parent page providing a high-level overview of the static analysis architecture. For deep technical details, consult the linked child sections.

---

## Analysis Pipeline Overview

The static analysis pipeline begins when project inputs are ingested, categorized, and passed through format detectors (`FileFormatDetector`) and dedicated analysis units (`DataAnalyzer`, `AndroidAppAnalyzer`, `NativeAnalyzer`).

Title: Static Analysis Pipeline Flow
```mermaid
graph TD
  PI["ProjectInput (src/analyzer/ProjectInput.ts)"] --> DA["DataAnalyzer (src/DataAnalyzer.ts)"]
  DA --> FFD["FileFormatDetector (src/formats/identifier/FileFormatDetector.ts)"]
  DA --> AAA["AndroidAppAnalyzer (src/android/AndroidAppAnalyzer.ts)"]
  DA --> NA["NativeAnalyzer (src/NativeAnalyzer.ts)"]
  AAA --> ADB["AnalyzerDatabase (src/AnalyzerDatabase.ts)"]
  NA --> ADB
  ADB --> SRV["ResolverV2 (src/Analyzer.ts)"]
```
Sources: `[src/analyzer/ProjectInput.ts:33-207](), [src/DataAnalyzer.ts:69-120](), [src/android/AndroidAppAnalyzer.ts:85-117](), [src/AnalyzerDatabase.ts:45-144](), [src/Analyzer.ts:98-189]()`

---

## 3.1 Code Model & Smali/Dalvik Representation

Dexcalibur maintains a comprehensive object model for Dalvik bytecode, Java structures, and generic code constructs. Classes, methods, fields, and instructions are represented by core model classes such as `ModelClass`, `ModelMethod`, `ModelField`, and `ModelInstruction`. Smali parsing utilities construct these nodes directly from disassembled text, while type systems manage basic and object types.

For details, see [Code Model & Smali/Dalvik Representation](#3.1).

Sources: `[src/Analyzer.ts:31-56](), [src/AnalyzerDatabase.ts:35-43]()`

---

## 3.2 Analyzers & Resolver

Symbol resolution and artifact linkage are handled by analyzers like `ResolverV2`, `DataAnalyzer`, and `StringAnalyzer`. `ResolverV2` resolves inherited fields and methods, manages missing or missing-implementation classes, and ties references together across packages. `DataAnalyzer` orchestrates file-level scanning, data scopes (`DataScope`), and security zones.

For details, see [Analyzers & Resolver](#3.2).

Sources: `[src/Analyzer.ts:98-189](), [src/DataAnalyzer.ts:69-194]()`

---

## 3.3 Android Application Analysis

Android-specific application analysis covers APK ingestion, manifest parsing (`AndroidManifest`), resource extraction (`ModelResource`), and analysis of Android components (Activities, Services, Broadcast Receivers, Content Providers). It integrates with package analyzers (`AndroidPackageAnalyzer`) and helper tools to inspect app metadata, permissions (`ModelPermission`), and icons.

For details, see [Android Application Analysis](#3.3).

Sources: `[src/android/AndroidAppAnalyzer.ts:85-117](), [src/android/analyzer/AndroidPackageAnalyzer.ts:72-122](), [src/ModelResource.ts:58-134]()`

---

## 3.4 Native, iOS & Binary Format Analysis

Beyond Dalvik bytecode, Dexcalibur handles native ELF, Mach-O binaries, raw blobs, and platform-specific assets through `NativeAnalyzer` and format parsers. It models functions, sections, and memory layouts, supporting cross-platform binaries and iOS app structures.

For details, see [Native, iOS & Binary Format Analysis](#3.4).

Sources: `[src/Analyzer.ts:47-49]()`

---

## 3.5 Search: Merlin Engine

Querying the rich object database is facilitated by the `SearchAPI` and the Merlin search engine. `SearchAPISelector` provides indexed access to packages, classes, methods, fields, and syscalls, while the Merlin domain-specific language (DSL) allows complex rule-based matching across project data.

Title: Search API and Finder Architecture
```mermaid
graph TD
  SAI["SearchAPI (src/SearchAPI.ts)"] --> SAS["SearchAPISelector (src/SearchAPI.ts)"]
  SAI --> FIN["Finder (src/search/Finder.ts)"]
  SAS --> ADB["AnalyzerDatabase (src/AnalyzerDatabase.ts)"]
  FIN --> ADB
  ADB --> MC["ModelClass (src/ModelClass.ts)"]
  ADB --> MM["ModelMethod (src/ModelMethod.ts)"]
```
Sources: `[src/SearchAPI.ts:76-222](), [src/AnalyzerDatabase.ts:45-144]()`

For details, see [Search: Merlin Engine](#3.5).

---

