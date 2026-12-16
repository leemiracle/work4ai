<!-- source: DeepWiki mcp.deepwiki.com · repo Ayrx/JNIAnalyzer · page 4 Build, Packaging and Module Layout · fetched 2026-11-16 -->

# Build, Packaging and Module Layout

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [JNIAnalyzer/Module.manifest](JNIAnalyzer/Module.manifest)
- [JNIAnalyzer/build.gradle](JNIAnalyzer/build.gradle)

</details>



## Purpose and Scope

This page provides a high-level overview of the build infrastructure, packaging format, dependency management, and directory layout of the `JNIAnalyzer` Ghidra extension. `JNIAnalyzer` follows the standard Ghidra module structure, integrating a Gradle build system, a pinned Gradle wrapper, pre-packaged third-party libraries, processor definitions, and resource directories. 

Because this is a parent page, it introduces the core structural components and delegates granular technical details to dedicated child pages.

Sources: [build.gradle:1-34](), [Module.manifest:1-1]()

---

## 4.1 Gradle Build and Wrapper

The build system relies on a standard Ghidra extension configuration that interfaces directly with an active Ghidra installation via the `GHIDRA_INSTALL_DIR` environment variable or project property [build.gradle:1-34](). 

```mermaid
graph TD
    A["Environment Variable GHIDRA_INSTALL_DIR"] -->|Resolved by| B["build.gradle"]
    C["Project Property -PGHIDRA_INSTALL_DIR"] -->|Resolved by| B
    B -->|Applies Script| D["support/buildExtension.gradle"]
    D -->|Generates| E["Ghidra Extension ZIP"]

    classDef default stroke:#000,fill:none;
```
*Figure 1: Gradle Extension Build Flow*

For details on configuration scripts, manifest properties, and wrapper execution, see [Gradle Build and Wrapper](#4.1).

Sources: [build.gradle:1-34](), [Module.manifest:1-1]()

---

## 4.2 Bundled Dependencies (lib/)

`JNIAnalyzer` vendors 39 third-party JAR files directly inside the module's directory structure to support standalone parsing of Android applications and DEX bytecode within Ghidra without requiring external dependency resolution during the build.

```mermaid
graph TD
    A["lib/ Directory"] -->|Contains| B["jadx Stack"]
    A -->|Contains| C["smali / dexlib2"]
    A -->|Contains| D["Guava & Gson"]
    A -->|Contains| E["Logback & SLF4J"]
    A -->|Contains| F["RxJava Stack"]

    classDef default stroke:#000,fill:none;
```
*Figure 2: Bundled Library Categories*

For a complete catalog of vendored JARs and their specific integration rationales, see [Bundled Dependencies (lib/)](#4.2).

Sources: [build.gradle:1-34]()

---

## 4.3 data/ Directory: Archives, Sleigh Skeletons and Ant Build

The `data/` directory houses ancillary resources required by the extension, including data type archives (`jni_all.gdt`), build automation scripts (`data/build.xml`), compiler/processor argument configurations (`sleighArgs.txt`), and template files from the base module skeleton.

For details on archive contents and data management, see [data/ Directory: Archives, Sleigh Skeletons and Ant Build](#4.3).

Sources: [Module.manifest:1-1]()

---

## 4.4 Repository Hygiene, Resources and Tests

Project hygiene and runtime resources are organized across standard source control ignore patterns, image assets for Ghidra UI integration (`src/main/resources/images`), and a test source tree structure.

```mermaid
graph TD
    A["Repository Root"] -->|Ignored by| B[".gitignore"]
    A -->|UI Assets| C["src/main/resources/images"]
    A -->|Test Skeleton| D["src/test/java"]

    classDef default stroke:#000,fill:none;
```
*Figure 3: Resources and Hygiene Structure*

For specifics regarding ignore configurations and the test suite posture, see [Repository Hygiene, Resources and Tests](#4.4).

Sources: [Module.manifest:1-1]()

---

