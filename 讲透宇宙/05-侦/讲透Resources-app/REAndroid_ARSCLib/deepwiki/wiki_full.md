# Page: Overview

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

# Page: Getting Started

# Getting Started

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/gradle-test.yml](.github/workflows/gradle-test.yml)
- [LICENSE](LICENSE)
- [README.md](README.md)
- [build.gradle](build.gradle)

</details>



This guide provides technical instructions for setting up and integrating ARSCLib into your Java or Android project, configuring build dependencies, building the library from source, and utilizing core APIs to load, modify, and create APK modules and resources.

Sources: [build.gradle:1-50](), [README.md:1-58]()

## Installation and Project Setup

ARSCLib can be integrated into your project using Maven Central or by including the compiled JAR file directly.

### Maven / Gradle Integration

Add ARSCLib as a dependency in your project's `build.gradle` file:

```gradle
repositories {
    mavenCentral()
}
dependencies {
    implementation("io.github.reandroid:ARSCLib:+")
}
```

### Direct JAR Integration

Alternatively, you can place the precompiled JAR file in your project's `libs` directory and reference it:

```gradle
dependencies {
    implementation(files("$rootProject.projectDir/libs/ARSCLib.jar"))
}
```

### Building from Source

To build the library JAR from source using Gradle:

```bash
git clone https://github.com/REAndroid/ARSCLib.git
cd ARSCLib
./gradlew jar
# Built jar will be placed at ./build/libs/ARSCLib-x.x.x.jar
```

Sources: [build.gradle:1-50](), [README.md:35-58]()

## Library Overview & Architecture

ARSCLib is structured around several modular subsystems designed to parse, modify, and serialize Android binary resource formats (`resources.arsc`), binary XML (`AndroidManifest.xml`, layout XMLs), DEX bytecode, and ZIP archive entries without relying on external AAPT/AAPT2 binaries.

- **APK Module System**: Orchestrates overall APK structure via `ApkModule`, managing archive entries (`ZipEntryMap`), resource tables (`TableBlock`), and manifests (`AndroidManifestBlock`).
- **Resource Table System**: Represents `resources.arsc` through hierarchical blocks (`TableBlock`, `PackageBlock`, `TypeBlock`, `Entry`).
- **XML Processing System**: Parses and serializes binary XML into DOM trees (`ResXmlDocument`, `ResXmlElement`, `ResXmlAttribute`).
- **DEX File System**: Handles Dalvik Executable parsing, class/method/field refactoring, and bytecode structures.

Sources: [README.md:1-34]()

## Basic Usage & Workflow

The primary entry point for manipulating APKs is the `ApkModule` class. Below is the typical workflow for initializing, modifying, and writing an APK module.

Title: APK Module Workflow
```mermaid
flowchart TD
    A["Create/Load ApkModule\n`new ApkModule()` / `ApkModule.loadApkFile()`"] --> B["Access Core Blocks"]
    B --> C1["Get/Modify Manifest\n`AndroidManifestBlock`"]
    B --> C2["Get/Modify Resources\n`TableBlock` / `PackageBlock`"]
    B --> C3["Add/Remove Files\n`ZipEntryMap` / `InputSource`"]
    C1 --> D["Save Changes\n`apkModule.writeApk()`"]
    C2 --> D
    C3 --> D
    D --> E["Output APK File\n`File outFile`"]
```
Sources: [README.md:60-141]()

### Core Component Relationships

Title: ARSCLib Core Component Relationships
```mermaid
graph TD
    subgraph "APK Module System"
        ApkModule["ApkModule"] --> ZipEntryMap["ZipEntryMap"]
        ApkModule --> TableBlock["TableBlock"]
        ApkModule --> AndroidManifestBlock["AndroidManifestBlock"]
    end
    
    subgraph "Resource Table System"
        TableBlock --> PackageBlock["PackageBlock"]
        PackageBlock --> SpecTypePair["SpecTypePair"]
        SpecTypePair --> TypeBlock["TypeBlock"]
        TypeBlock --> Entry["Entry"]
    end
    
    subgraph "XML Processing System"
        AndroidManifestBlock --> ResXmlDocument["ResXmlDocument"]
        ResXmlDocument --> ResXmlElement["ResXmlElement"]
        ResXmlElement --> ResXmlAttribute["ResXmlAttribute"]
    end
    
    ApkModule -.-> InputSource["InputSource"]
    ZipEntryMap -.-> InputSource
```
Sources: [README.md:60-141]()

## Complete Example Walkthrough

The following example demonstrates creating a new APK module from scratch, initializing the Android framework references, creating package blocks, adding multi-locale string resources and raw color values, configuring the `AndroidManifestBlock`, adding a dummy DEX file via `ByteInputSource`, and writing the output APK file.

```java
import com.reandroid.apk.AndroidFrameworks;
import com.reandroid.apk.ApkModule;
import com.reandroid.apk.FrameworkApk;
import com.reandroid.archive.ByteInputSource;
import com.reandroid.arsc.chunk.PackageBlock;
import com.reandroid.arsc.chunk.TableBlock;
import com.reandroid.arsc.chunk.xml.AndroidManifestBlock;
import com.reandroid.arsc.chunk.xml.ResXmlAttribute;
import com.reandroid.arsc.chunk.xml.ResXmlElement;
import com.reandroid.arsc.coder.EncodeResult;
import com.reandroid.arsc.coder.ValueCoder;
import com.reandroid.arsc.value.Entry;

import java.io.File;
import java.io.IOException;

public class ARSCLibExample {

    public static void createNewApk() throws IOException {
        ApkModule apkModule = new ApkModule();

        TableBlock tableBlock = new TableBlock();
        AndroidManifestBlock manifest = new AndroidManifestBlock();

        apkModule.setTableBlock(tableBlock);
        apkModule.setManifest(manifest);

        FrameworkApk framework = apkModule.initializeAndroidFramework(
                AndroidFrameworks.getLatest().getVersionCode());

        PackageBlock packageBlock = tableBlock.newPackage(0x7f, "com.example");

        Entry appIcon = packageBlock.getOrCreate("", "drawable", "ic_launcher");
        EncodeResult color = ValueCoder.encode("#006400");
        appIcon.setValueAsRaw(color.valueType, color.value);

        Entry appNameDefault = packageBlock.getOrCreate("", "string", "app_name");
        appNameDefault.setValueAsString("My Application");

        Entry appNameDe = packageBlock.getOrCreate("-de", "string", "app_name");
        appNameDe.setValueAsString("Meine Bewerbung");

        Entry appNameRu = packageBlock.getOrCreate("-ru-rRU", "string", "app_name");
        appNameRu.setValueAsString("Мое заявление");

        manifest.setPackageName("com.example");
        manifest.setVersionCode(100);
        manifest.setVersionName("1.0.0");
        manifest.setIconResourceId(appIcon.getResourceId());
        manifest.setCompileSdkVersion(framework.getVersionCode());
        manifest.setCompileSdkVersionCodename(framework.getVersionName());
        manifest.setPlatformBuildVersionCode(framework.getVersionCode());
        manifest.setPlatformBuildVersionName(framework.getVersionName());

        manifest.addUsesPermission("android.permission.INTERNET");
        manifest.addUsesPermission("android.permission.READ_EXTERNAL_STORAGE");
        manifest.setApplicationLabel(appNameDefault.getResourceId());

        ResXmlElement mainActivity = manifest.getOrCreateMainActivity("android.app.Activity");
        ResXmlAttribute labelAttribute = mainActivity
                .getOrCreateAndroidAttribute(AndroidManifestBlock.NAME_label, AndroidManifestBlock.ID_label);
        labelAttribute.setValueAsString("Hello World");

        ByteInputSource dummyDex = new ByteInputSource(new byte[0], "classes.dex");
        apkModule.add(dummyDex);

        File outFile = new File("test_out.apk");
        apkModule.writeApk(outFile);
    }
}
```

Sources: [README.md:60-141]()

## Common Operations & Troubleshooting

### Loading and Saving APKs
- **Loading**: Use `ApkModule.loadApkFile(File)` to read existing APK archives and parse their internal resource tables, manifests, and ZIP entries.
- **Saving**: Call `apkModule.writeApk(File)` to serialize modified blocks back into a valid APK archive.

### Framework Resources
When dealing with APKs referencing Android system attributes or framework styles, initialize the appropriate framework version using `apkModule.initializeAndroidFramework(int versionCode)` or `apkModule.initializeAndroidFramework(null)` for the latest bundled version.

Sources: [README.md:60-141]()

---

# Page: Testing and CI

# Testing and CI

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/gradle-test.yml](.github/workflows/gradle-test.yml)
- [src/main/java/com/reandroid/arsc/base/Block.java](src/main/java/com/reandroid/arsc/base/Block.java)
- [src/main/java/com/reandroid/arsc/base/BlockDiff.java](src/main/java/com/reandroid/arsc/base/BlockDiff.java)
- [src/main/java/com/reandroid/arsc/base/BlockLocator.java](src/main/java/com/reandroid/arsc/base/BlockLocator.java)
- [src/main/java/com/reandroid/arsc/coder/xml/XmlCoder.java](src/main/java/com/reandroid/arsc/coder/xml/XmlCoder.java)
- [src/main/java/com/reandroid/arsc/value/ResTableMapEntry.java](src/main/java/com/reandroid/arsc/value/ResTableMapEntry.java)
- [src/test/java/com/reandroid/TestUtils.java](src/test/java/com/reandroid/TestUtils.java)
- [src/test/java/com/reandroid/apk/ApkModuleCoderTest.java](src/test/java/com/reandroid/apk/ApkModuleCoderTest.java)
- [src/test/java/com/reandroid/apk/ApkModuleTest.java](src/test/java/com/reandroid/apk/ApkModuleTest.java)
- [src/test/java/com/reandroid/arsc/array/SparseOffsetsArrayTest.java](src/test/java/com/reandroid/arsc/array/SparseOffsetsArrayTest.java)
- [src/test/java/com/reandroid/arsc/chunk/PackageBlockTest.java](src/test/java/com/reandroid/arsc/chunk/PackageBlockTest.java)
- [src/test/java/com/reandroid/arsc/value/AttributeTypeTest.java](src/test/java/com/reandroid/arsc/value/AttributeTypeTest.java)
- [src/test/java/com/reandroid/arsc/value/ValueTypeTest.java](src/test/java/com/reandroid/arsc/value/ValueTypeTest.java)
- [src/test/java/com/reandroid/dex/SampleDexFileCreator.java](src/test/java/com/reandroid/dex/SampleDexFileCreator.java)
- [src/test/java/com/reandroid/xml/StyleDocumentTest.java](src/test/java/com/reandroid/xml/StyleDocumentTest.java)
- [src/test/resources/type_id_offset.apk](src/test/resources/type_id_offset.apk)

</details>



## Purpose and Scope
This page details the test suite layout under `src/test` and the Continuous Integration (CI) configuration defined by the GitHub Actions `gradle-test` workflow. ARSCLib employs a combination of integration tests for full APK parsing/serialization pipelines and isolated unit tests for structural blocks, resource configurations, coders, and DEX creation.

---

## Test Suite Layout & Architecture

The test directory (`src/test/java/com/reandroid`) contains both broad integration tests verifying complete APK decode/encode cycles and targeted unit tests for individual component parsers and value coders. Tests rely on JUnit 4 and frequently enforce execution order using `@FixMethodOrder(MethodSorters.NAME_ASCENDING)` to validate sequential transformation steps.

### Key Test Classes and Roles

*   `com.reandroid.apk.ApkModuleTest`: Validates `ApkModule` creation, reading APKs with specific structural flags (such as non-zero type ID offsets), synthetic XML generation, and writing/reloading modules [src/test/java/com/reandroid/apk/ApkModuleTest.java:42-113].
*   `com.reandroid.apk.ApkModuleCoderTest`: Performs end-to-end decoding and encoding roundtrips for both XML and JSON representations, utilizing `BlockDiff` to guarantee that structural blocks remain identical after encoding [src/test/java/com/reandroid/apk/ApkModuleCoderTest.java:17-133].
*   `com.reandroid.dex.SampleDexFileCreator`: A utility builder used by tests to synthesize valid `DexFile` instances, including application classes, activity classes, constructors, and bytecode instructions [src/test/java/com/reandroid/dex/SampleDexFileCreator.java:11-102].
*   `com.reandroid.xml.StyleDocumentTest`: Tests styled string extraction, HTML conversion, and string pool parsing [src/test/java/com/reandroid/xml/StyleDocumentTest.java:11-26].
*   `com.reandroid.arsc.chunk.PackageBlockTest` & `ValueTypeTest`: Unit tests validating resource ID bounds, package ID validations, color types, and integer formatters [src/test/java/com/reandroid/arsc/chunk/PackageBlockTest.java:1-33], [src/test/java/com/reandroid/arsc/value/ValueTypeTest.java:1-48].

### Diagram: Test Verification Data Flow

```mermaid
graph TD
    AMT["ApkModuleTest::createApkModule"] -->| "Generates & Writes" | GenAPK["generated.apk"]
    GenAPK -->| "Loads & Decodes" | AMCT["ApkModuleCoderTest"]
    AMCT -->| "Decode to XML" | XMLDir["decode_xml"]
    AMCT -->| "Decode to JSON" | JSONDir["decode_json"]
    XMLDir -->| "Encode Xml" | EncodedAPK["encoded_xml.apk"]
    EncodedAPK -->| "Reload Module" | Mod2["ApkModule_encoded"]
    Mod2 -->| "Compare Block Hierarchy" | BD["BlockDiff::find"]
    BD -->| "Assert Zero Diff" | AssertPass["Test Success"]

    subgraph "Code Entities"
    AMT
    AMCT
    BD
    end
```
Sources: [src/test/java/com/reandroid/apk/ApkModuleTest.java:42-113](), [src/test/java/com/reandroid/apk/ApkModuleCoderTest.java:17-133]()

---

## Integration Tests Implementation

The integration test suite programmatically constructs a functional APK module from scratch to verify block serialization correctness without relying solely on pre-existing binary assets.

In `ApkModuleTest`, the method `createApkModule()` executes the following pipeline:
1. Instantiates a clean `ApkModule` [src/test/java/com/reandroid/apk/ApkModuleTest.java:77]().
2. Builds a synthetic `AndroidManifestBlock` and `TableBlock` [src/test/java/com/reandroid/apk/ApkModuleTest.java:78-79]().
3. Adds a mock `classes.dex` generated by `SampleDexFileCreator` containing application and activity definitions [src/test/java/com/reandroid/apk/ApkModuleTest.java:98-103]().
4. Writes the assembled module to disk and reloads it via `ApkModule.loadApkFile(generated_apk)` [src/test/java/com/reandroid/apk/ApkModuleTest.java:108-109]().

```mermaid
graph TD
    CFG["ApkModuleTest::createApkModule"] -->| "1. Create Manifest" | MBlock["AndroidManifestBlock"]
    CFG -->| "2. Create Table" | TBlock["TableBlock"]
    CFG -->| "3. Add Dex" | Dex["SampleDexFileCreator::createApplicationClass"]
    MBlock -->| "Write Stream" | Mod["ApkModule"]
    TBlock -->| "Write Stream" | Mod
    Dex -->| "Write Stream" | Mod
    Mod -->| "writeApk" | OutFile["generated.apk"]
    OutFile -->| "loadApkFile" | Reloaded["ApkModule Reloaded"]

    subgraph "Code Entities"
    CFG
    MBlock
    TBlock
    Dex
    Mod
    end
```
Sources: [src/test/java/com/reandroid/apk/ApkModuleTest.java:75-113](), [src/test/java/com/reandroid/dex/SampleDexFileCreator.java:13-29]()

---

## Continuous Integration Workflow (`gradle-test.yml`)

Continuous integration is managed through GitHub Actions, ensuring that all pull requests and pushes to the `main` branch successfully execute the test suite and build distribution artifacts.

The workflow configuration is located at `.github/workflows/gradle-test.yml`:

*   **Triggers**: Executes on `push` and `pull_request` events targeting the `main` branch [-.github/workflows/gradle-test.yml:3-7]().
*   **Environment**: Runs on `ubuntu-latest` with Eclipse Temurin JDK 8 [-.github/workflows/gradle-test.yml:15-23]().
*   **Build Actions**: Utilizes the Gradle wrapper to execute `./gradlew test jar` [-.github/workflows/gradle-test.yml:25-26]().
*   **Artifact Preservation**: Uploads the resulting library output from `build/libs` under the artifact name `ARSCLib` [-.github/workflows/gradle-test.yml:27-31]().

### Diagram: GitHub Actions CI Pipeline

```mermaid
graph TD
    Push["Git Push / PR"] -->| "Trigger" | Checkout["actions/checkout@v4"]
    Checkout -->| "Prepare JVM" | SetupJava["actions/setup-java@v4 (JDK 8 Temurin)"]
    SetupJava -->| "Configure Gradle" | SetupGradle["gradle/actions/setup-gradle@v4"]
    SetupGradle -->| "Run Tasks" | GradleExec["./gradlew test jar"]
    GradleExec -->| "Publish Output" | Upload["actions/upload-artifact@v4 (ARSCLib)"]

    subgraph "CI Pipeline"
    Checkout
    SetupJava
    SetupGradle
    GradleExec
    Upload
    end
```
Sources: [-.github/workflows/gradle-test.yml:1-31]()

---

# Page: APK Module System

# APK Module System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/main/java/com/reandroid/apk/ApkModule.java](src/main/java/com/reandroid/apk/ApkModule.java)
- [src/main/java/com/reandroid/apk/ApkModuleCoder.java](src/main/java/com/reandroid/apk/ApkModuleCoder.java)
- [src/main/java/com/reandroid/apk/ApkModuleJsonDecoder.java](src/main/java/com/reandroid/apk/ApkModuleJsonDecoder.java)
- [src/main/java/com/reandroid/apk/ApkModuleJsonEncoder.java](src/main/java/com/reandroid/apk/ApkModuleJsonEncoder.java)
- [src/main/java/com/reandroid/apk/ApkModuleXmlDecoder.java](src/main/java/com/reandroid/apk/ApkModuleXmlDecoder.java)
- [src/main/java/com/reandroid/apk/ApkModuleXmlEncoder.java](src/main/java/com/reandroid/apk/ApkModuleXmlEncoder.java)
- [src/main/java/com/reandroid/apk/ApkUtil.java](src/main/java/com/reandroid/apk/ApkUtil.java)
- [src/main/java/com/reandroid/apk/PathMap.java](src/main/java/com/reandroid/apk/PathMap.java)
- [src/main/java/com/reandroid/apk/PathSanitizer.java](src/main/java/com/reandroid/apk/PathSanitizer.java)
- [src/main/java/com/reandroid/apk/ResFile.java](src/main/java/com/reandroid/apk/ResFile.java)
- [src/main/java/com/reandroid/apk/SingleJsonTableInputSource.java](src/main/java/com/reandroid/apk/SingleJsonTableInputSource.java)
- [src/main/java/com/reandroid/apk/SplitJsonTableInputSource.java](src/main/java/com/reandroid/apk/SplitJsonTableInputSource.java)
- [src/main/java/com/reandroid/apk/xmlencoder/FilePathEncoder.java](src/main/java/com/reandroid/apk/xmlencoder/FilePathEncoder.java)
- [src/main/java/com/reandroid/apk/xmlencoder/XMLEncodeSource.java](src/main/java/com/reandroid/apk/xmlencoder/XMLEncodeSource.java)
- [src/main/java/com/reandroid/apk/xmlencoder/XMLTableBlockEncoder.java](src/main/java/com/reandroid/apk/xmlencoder/XMLTableBlockEncoder.java)
- [src/main/java/com/reandroid/archive/BlockInputSource.java](src/main/java/com/reandroid/archive/BlockInputSource.java)
- [src/main/java/com/reandroid/archive/io/CountingOutputStream.java](src/main/java/com/reandroid/archive/io/CountingOutputStream.java)

</details>



The APK Module System is the central orchestration component of ARSCLib, responsible for loading, manipulating, and saving Android application packages (APKs). It provides a high-level API for working with APK files and their contents, including resource tables, Android manifests, and file entries.

Sources: [src/main/java/com/reandroid/apk/ApkModule.java:68-103]()

## Overview and Architecture

The APK Module System is built around the `ApkModule` class, which serves as the main entry point for APK manipulation [src/main/java/com/reandroid/apk/ApkModule.java:68-103](). It manages the core components of an APK, including resource tables (`TableBlock`), Android manifests (`AndroidManifestBlock`), and archive entries (`ZipEntryMap`).

```mermaid
graph TD
    ApkModule["ApkModule"] --> ZipEntryMap["ZipEntryMap"]
    ApkModule --> TableBlock["TableBlock"]
    ApkModule --> AndroidManifestBlock["AndroidManifestBlock"]
    ApkModule --> UncompressedFiles["UncompressedFiles"]
    ApkModule --> ApkSignatureBlock["ApkSignatureBlock"]
    
    ZipEntryMap --> InputSource["InputSource"]
    InputSource --> BlockInputSource["BlockInputSource"]
    InputSource --> FileInputSource["FileInputSource"]
```

Sources: [src/main/java/com/reandroid/apk/ApkModule.java:68-103](), [src/main/java/com/reandroid/archive/BlockInputSource.java:25-45]()

---

## Child Pages & Sub-Topics

### 2.1 Loading and Saving APKs

The module system supports reading raw APK files, directory structures, and multi-apk bundles (`ApkBundle`), as well as writing modified outputs back to disk or streams with signature preservation and path sanitization (`PathSanitizer`) [src/main/java/com/reandroid/apk/PathSanitizer.java:25-50]().

For details, see [Loading and Saving APKs](#2.1).

Sources: [src/main/java/com/reandroid/apk/ApkModule.java:68-103](), [src/main/java/com/reandroid/apk/PathSanitizer.java:25-50]()

### 2.2 XML Decoding and Encoding

ARSCLib provides comprehensive pipelines for translating binary XML (`ResXmlDocument`) and resource tables into readable human-editable trees (XML/JSON), and back into binary form (`ApkModuleXmlDecoder`, `ApkModuleXmlEncoder`, `XMLTableBlockEncoder`) [src/main/java/com/reandroid/apk/ApkModuleXmlDecoder.java:39-66](), [src/main/java/com/reandroid/apk/ApkModuleXmlEncoder.java:33-48](), [src/main/java/com/reandroid/apk/xmlencoder/XMLTableBlockEncoder.java:45-80]().

For details, see [XML Decoding and Encoding](#2.2).

Sources: [src/main/java/com/reandroid/apk/ApkModuleXmlDecoder.java:39-66](), [src/main/java/com/reandroid/apk/ApkModuleXmlEncoder.java:33-48](), [src/main/java/com/reandroid/apk/xmlencoder/XMLTableBlockEncoder.java:45-80]()

### 2.3 Archive and ZIP Layer

Underlying the module abstraction is a robust ZIP and APK archive handling layer. `ZipEntryMap` manages entries backed by various `InputSource` implementations (such as `FileInputSource` and `BlockInputSource`), handling compression settings, alignment, and uncompressed storage paths (`UncompressedFiles`) [src/main/java/com/reandroid/apk/ApkModule.java:71-97](), [src/main/java/com/reandroid/archive/BlockInputSource.java:25-45]().

For details, see [Archive and ZIP Layer](#2.3).

Sources: [src/main/java/com/reandroid/apk/ApkModule.java:71-97](), [src/main/java/com/reandroid/archive/BlockInputSource.java:25-45]()

### 2.4 Android Frameworks

To correctly resolve framework references (e.g., `android:` attributes or system styles), `ApkModule` integrates external framework tables (`FrameworkApk`, `FrameworkTable`) based on target/compile SDK versions [src/main/java/com/reandroid/apk/ApkModule.java:84-140]().

For details, see [Android Frameworks](#2.4).

Sources: [src/main/java/com/reandroid/apk/ApkModule.java:84-140]()

---

# Page: Loading and Saving APKs

# Loading and Saving APKs

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/main/java/com/reandroid/apk/AndroidManifestBlockMerger.java](src/main/java/com/reandroid/apk/AndroidManifestBlockMerger.java)
- [src/main/java/com/reandroid/apk/AndroidManifestBlockSplitSanitizer.java](src/main/java/com/reandroid/apk/AndroidManifestBlockSplitSanitizer.java)
- [src/main/java/com/reandroid/apk/ApkBundle.java](src/main/java/com/reandroid/apk/ApkBundle.java)
- [src/main/java/com/reandroid/apk/ApkModule.java](src/main/java/com/reandroid/apk/ApkModule.java)
- [src/main/java/com/reandroid/apk/ApkModuleXmlDecoder.java](src/main/java/com/reandroid/apk/ApkModuleXmlDecoder.java)
- [src/main/java/com/reandroid/apk/ApkModuleXmlEncoder.java](src/main/java/com/reandroid/apk/ApkModuleXmlEncoder.java)
- [src/main/java/com/reandroid/apk/ApkSplitInfoCleaner.java](src/main/java/com/reandroid/apk/ApkSplitInfoCleaner.java)
- [src/main/java/com/reandroid/apk/PathMap.java](src/main/java/com/reandroid/apk/PathMap.java)
- [src/main/java/com/reandroid/apk/PathSanitizer.java](src/main/java/com/reandroid/apk/PathSanitizer.java)
- [src/main/java/com/reandroid/apk/ResFile.java](src/main/java/com/reandroid/apk/ResFile.java)
- [src/main/java/com/reandroid/apk/xmlencoder/FilePathEncoder.java](src/main/java/com/reandroid/apk/xmlencoder/FilePathEncoder.java)
- [src/main/java/com/reandroid/apk/xmlencoder/XMLTableBlockEncoder.java](src/main/java/com/reandroid/apk/xmlencoder/XMLTableBlockEncoder.java)
- [src/main/java/com/reandroid/app/AndroidManifest.java](src/main/java/com/reandroid/app/AndroidManifest.java)

</details>



This page documents how to load existing APKs and save modified APKs using ARSCLib, alongside advanced topics such as `ApkBundle` merging, split APK sanitization, and filesystem path sanitization. The `ApkModule` class serves as the central component for these operations, providing programmatic control over APK archives, resource tables (`TableBlock`), and binary manifests (`AndroidManifestBlock`).

Sources: [src/main/java/com/reandroid/apk/ApkModule.java:68-103](), [src/main/java/com/reandroid/apk/ApkBundle.java:29-90]()

## Overview and Core Components

An APK in ARSCLib is managed via `ApkModule`, which wraps a `ZipEntryMap` containing the raw file entries, a parsed `TableBlock` for `resources.arsc`, and an `AndroidManifestBlock` for `AndroidManifest.xml`. When handling multiple split APKs (such as an Android App Bundle export), `ApkBundle` coordinates multi-module management and merging.

Title: "APK Module and Bundle Architecture"
```mermaid
flowchart TD
    subcode["ApkBundle"]
    submodule["ApkModule"]
    subzip["ZipEntryMap"]
    subtable["TableBlock"]
    submanifest["AndroidManifestBlock"]

    ApkBundle -->|"manages map of"| ApkModule
    ApkModule -->|"contains"| ZipEntryMap
    ApkModule -->|"parses"| TableBlock
    ApkModule -->|"parses"| AndroidManifestBlock
    ZipEntryMap -->|"stores"| InputSource
```
Sources: [src/main/java/com/reandroid/apk/ApkModule.java:68-103](), [src/main/java/com/reandroid/apk/ApkBundle.java:29-36]()

## Loading APKs

ARSCLib provides static factory methods to ingest APK files from various storage media.

### Loading from File, Bytes, or Stream

- **File**: `ApkModule.loadApkFile(File)` reads an APK archive from disk.
- **Bytes**: `ApkModule.loadApkBytes(byte[])` ingests raw memory buffers.
- **Stream**: `ApkModule.loadApkStream(InputStream)` reads from an active input stream.

```java
File apkFile = new File("app.apk");
ApkModule apkModule = ApkModule.loadApkFile(apkFile);
```

Sources: [src/main/java/com/reandroid/apk/ApkModule.java:1432]()

## ApkBundle Merging and Split Sanitization

When dealing with split APKs or App Bundles, `ApkBundle` allows loading a directory of split APKs via `ApkBundle.loadApkDirectory(File)` and combining them into a single monolithic `ApkModule` using `ApkBundle.mergeModules()`.

### Merging Workflow

The merge pipeline resolves the base module (or largest resource table module), merges secondary resource tables, combines manifest nodes via `AndroidManifestBlockMerger`, and applies split sanitization.

Title: "ApkBundle Merging and Split Sanitization Pipeline"
```mermaid
flowchart TD
    LoadDir["ApkBundle.loadApkDirectory(File)"] --> GetList["ApkBundle.getApkModuleList()"]
    GetList --> MergeMods["ApkBundle.mergeModules(boolean)"]
    MergeMods --> BaseSel["ApkBundle.getBaseModule() / getLargestTableModule()"]
    BaseSel --> MergeTable["TableBlock.merge()"]
    MergeTable --> ManifestMerge["AndroidManifestBlockMerger.merge()"]
    ManifestMerge --> SplitSan["AndroidManifestBlockSplitSanitizer.sanitize()"]
    SplitSan --> CleanInfo["ApkSplitInfoCleaner.cleanSplitInfo()"]
    CleanInfo --> ResultMod["Merged ApkModule"]
```
Sources: [src/main/java/com/reandroid/apk/ApkBundle.java:38-90](), [src/main/java/com/reandroid/apk/AndroidManifestBlockMerger.java:81-108](), [src/main/java/com/reandroid/apk/AndroidManifestBlockSplitSanitizer.java:87-99](), [src/main/java/com/reandroid/apk/ApkSplitInfoCleaner.java:35-40]()

### Android Manifest Merging and Split Sanitization

- **`AndroidManifestBlockMerger`**: Coordinates the merging of component declarations (activities, services, providers) from split manifests into the base manifest while excluding forbidden tags like `<uses-split>` [src/main/java/com/reandroid/apk/AndroidManifestBlockMerger.java:37-44]().
- **`AndroidManifestBlockSplitSanitizer`**: Removes split-specific attributes (such as `isFeatureSplit`, `splitTypes`, `requiredSplitTypes`) and cleans up metadata tags like `com.android.vending.splits` [src/main/java/com/reandroid/apk/AndroidManifestBlockSplitSanitizer.java:39-68]().
- **`ApkSplitInfoCleaner`**: Removes placeholder missing-split activities (e.g., `com.google.android.play.core.missingsplits`) and unlinked asset packs [src/main/java/com/reandroid/apk/ApkSplitInfoCleaner.java:35-40]().

Sources: [src/main/java/com/reandroid/apk/AndroidManifestBlockMerger.java:37-108](), [src/main/java/com/reandroid/apk/AndroidManifestBlockSplitSanitizer.java:87-140](), [src/main/java/com/reandroid/apk/ApkSplitInfoCleaner.java:35-137]()

## Path Sanitization (`PathSanitizer`)

When writing or processing APK archives across different operating systems (such as Windows or macOS) or packing untrusted modules, `PathSanitizer` ensures path validity, handles case-insensitive filesystem collisions, and prunes excessively long path hierarchies [src/main/java/com/reandroid/apk/PathSanitizer.java:25-50]().

```java
PathSanitizer sanitizer = new PathSanitizer(apkModule.getZipEntryMap().listInputSources(), true);
sanitizer.setCaseInsensitive(true);
sanitizer.sanitize();
```

Sources: [src/main/java/com/reandroid/apk/PathSanitizer.java:25-50]()

## Saving APKs

After performing modifications, resource updates, or bundle merging, `ApkModule` can output the resulting package via several writers.

### Output Destinations

- **File**: `apkModule.writeApk(File)` writes the archive using `ApkFileWriter`.
- **Byte Array**: `apkModule.writeApkBytes()` serializes the APK into memory.
- **Output Stream**: `apkModule.writeApk(OutputStream)` streams the output using `ApkStreamWriter`.

```java
File outputFile = new File("modified.apk");
apkModule.writeApk(outputFile);
```

Sources: [src/main/java/com/reandroid/apk/ApkModule.java:498-513]()

## Compression and Performance Considerations

- **Uncompressed Files**: Certain file types or native libraries (.so) can be marked as stored uncompressed using `UncompressedFiles` [src/main/java/com/reandroid/apk/ApkModule.java:78-93]().
- **Progress Tracking**: Long-running write operations accept a `WriteProgress` listener to report block writing progress [src/main/java/com/reandroid/archive/WriteProgress.java]().
- **Resource Closing**: Always invoke `apkModule.close()` to release underlying streams and temporary file descriptors.

Sources: [src/main/java/com/reandroid/apk/ApkModule.java:68-86](), [src/main/java/com/reandroid/archive/WriteProgress.java]()

---

# Page: XML Decoding and Encoding

# XML Decoding and Encoding

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/main/java/com/reandroid/apk/ApkModule.java](src/main/java/com/reandroid/apk/ApkModule.java)
- [src/main/java/com/reandroid/apk/ApkModuleCoder.java](src/main/java/com/reandroid/apk/ApkModuleCoder.java)
- [src/main/java/com/reandroid/apk/ApkModuleDecoder.java](src/main/java/com/reandroid/apk/ApkModuleDecoder.java)
- [src/main/java/com/reandroid/apk/ApkModuleEncoder.java](src/main/java/com/reandroid/apk/ApkModuleEncoder.java)
- [src/main/java/com/reandroid/apk/ApkModuleJsonDecoder.java](src/main/java/com/reandroid/apk/ApkModuleJsonDecoder.java)
- [src/main/java/com/reandroid/apk/ApkModuleJsonEncoder.java](src/main/java/com/reandroid/apk/ApkModuleJsonEncoder.java)
- [src/main/java/com/reandroid/apk/ApkModuleRawDecoder.java](src/main/java/com/reandroid/apk/ApkModuleRawDecoder.java)
- [src/main/java/com/reandroid/apk/ApkModuleRawEncoder.java](src/main/java/com/reandroid/apk/ApkModuleRawEncoder.java)
- [src/main/java/com/reandroid/apk/ApkModuleXmlDecoder.java](src/main/java/com/reandroid/apk/ApkModuleXmlDecoder.java)
- [src/main/java/com/reandroid/apk/ApkModuleXmlEncoder.java](src/main/java/com/reandroid/apk/ApkModuleXmlEncoder.java)
- [src/main/java/com/reandroid/apk/ApkUtil.java](src/main/java/com/reandroid/apk/ApkUtil.java)
- [src/main/java/com/reandroid/apk/DexDecoder.java](src/main/java/com/reandroid/apk/DexDecoder.java)
- [src/main/java/com/reandroid/apk/DexFileRawDecoder.java](src/main/java/com/reandroid/apk/DexFileRawDecoder.java)
- [src/main/java/com/reandroid/apk/DexFileRawEncoder.java](src/main/java/com/reandroid/apk/DexFileRawEncoder.java)
- [src/main/java/com/reandroid/apk/DexProfileDecoder.java](src/main/java/com/reandroid/apk/DexProfileDecoder.java)
- [src/main/java/com/reandroid/apk/DexProfileEncoder.java](src/main/java/com/reandroid/apk/DexProfileEncoder.java)
- [src/main/java/com/reandroid/apk/PathMap.java](src/main/java/com/reandroid/apk/PathMap.java)
- [src/main/java/com/reandroid/apk/PathSanitizer.java](src/main/java/com/reandroid/apk/PathSanitizer.java)
- [src/main/java/com/reandroid/apk/ResFile.java](src/main/java/com/reandroid/apk/ResFile.java)
- [src/main/java/com/reandroid/apk/SingleJsonTableInputSource.java](src/main/java/com/reandroid/apk/SingleJsonTableInputSource.java)
- [src/main/java/com/reandroid/apk/SplitJsonTableInputSource.java](src/main/java/com/reandroid/apk/SplitJsonTableInputSource.java)
- [src/main/java/com/reandroid/apk/xmlencoder/FilePathEncoder.java](src/main/java/com/reandroid/apk/xmlencoder/FilePathEncoder.java)
- [src/main/java/com/reandroid/apk/xmlencoder/XMLEncodeSource.java](src/main/java/com/reandroid/apk/xmlencoder/XMLEncodeSource.java)
- [src/main/java/com/reandroid/apk/xmlencoder/XMLTableBlockEncoder.java](src/main/java/com/reandroid/apk/xmlencoder/XMLTableBlockEncoder.java)
- [src/main/java/com/reandroid/archive/BlockInputSource.java](src/main/java/com/reandroid/archive/BlockInputSource.java)
- [src/main/java/com/reandroid/archive/io/CountingOutputStream.java](src/main/java/com/reandroid/archive/io/CountingOutputStream.java)
- [src/main/java/com/reandroid/dex/common/FullRefresh.java](src/main/java/com/reandroid/dex/common/FullRefresh.java)

</details>



This page documents the XML decoding and encoding system in ARSCLib, which is responsible for converting between binary XML formats used in Android APKs and human-readable XML formats. This system is a critical component for APK manipulation, allowing developers to extract, modify, and repackage XML resources.

For information about the XML Processing System in general, see [XML Processing System](#4).

## Overview

The XML decoding and encoding system provides bidirectional conversion between binary XML files stored in APK archives and human-readable text XML files used for editing.

```mermaid
---
title: "XML Decoding and Encoding Pipeline"
---
flowchart LR
    subgraph BinaryFormat["Binary Format"]
        BinaryXML["Binary XML"]
        ResXmlDocument["ResXmlDocument"]
    end
    
    subgraph ConversionSystem["Conversion System"]
        XmlDecoder["ApkModuleXmlDecoder"]
        XmlEncoder["ApkModuleXmlEncoder"]
    end
    
    subgraph TextFormat["Human-Readable Format"]
        TextXML["Text XML"]
    end
    
    BinaryXML <--> ResXmlDocument
    ResXmlDocument --> XmlDecoder
    XmlDecoder --> TextXML
    TextXML --> XmlEncoder
    XmlEncoder --> ResXmlDocument
```

Sources: [src/main/java/com/reandroid/apk/ApkModuleXmlDecoder.java:39-145](), [src/main/java/com/reandroid/apk/ApkModuleXmlEncoder.java:33-98](), [src/main/java/com/reandroid/apk/ResFile.java:97-120]()

## Key Components

### XML Decoding Process

The decoding process converts binary XML files into human-readable text XML files. This is handled primarily by `ApkModuleXmlDecoder` extending `ApkModuleDecoder`.

```mermaid
---
title: "XML Decoding Flow"
---
flowchart TD
    Decoder["ApkModuleXmlDecoder"] --> |"decodeResourceTable()"| TableBlock["TableBlock"]
    Decoder --> |"decodeAndroidManifest()"| ManifestBlock["AndroidManifestBlock"]
    
    TableBlock --> |"decodePublicXml()"| PublicXml["public.xml"]
    TableBlock --> |"decodeValues()"| ValuesXml["Values XML files"]
    TableBlock --> |"decodeResFiles()"| ResFiles["ResFile"]
    
    ResFiles --> |"isBinaryXml()"| BinCheck["Binary XML?"]
    BinCheck --> |"Yes"| DecResXml["decodeResXml() -> ResXmlDocument"]
    BinCheck --> |"No"| DecResRaw["decodeResRaw() -> Raw Write"]
    
    DecResXml --> |"serializeXml()"| TextXml["Text XML Output"]
```

Sources: [src/main/java/com/reandroid/apk/ApkModuleXmlDecoder.java:39-145](), [src/main/java/com/reandroid/apk/ResFile.java:138-190]()

Key methods in the decoding process:
1. `decodeResourceTable()`: Decodes the resource table, public.xml configurations, and values. [src/main/java/com/reandroid/apk/ApkModuleXmlDecoder.java:60-66]()
2. `decodeResFiles()`: Iterates through registered resource files, handling binary XML serialization versus raw file extraction. [src/main/java/com/reandroid/apk/ApkModuleXmlDecoder.java:87-115]()
3. `decodeResXml()`: Reads binary resource XML via `ResXmlDocument` and serializes it to disk. [src/main/java/com/reandroid/apk/ApkModuleXmlDecoder.java:130-145]()

### XML Encoding Process

The encoding process converts human-readable XML files back into binary format for inclusion in APK archives. This is managed by `ApkModuleXmlEncoder` and `XMLTableBlockEncoder`.

```mermaid
---
title: "XML Encoding Flow"
---
flowchart TD
    Encoder["ApkModuleXmlEncoder"] --> |"buildResources()"| MainDir["Main Directory"]
    
    MainDir --> |"buildTableBlock()"| TableEncoder["XMLTableBlockEncoder"]
    MainDir --> |"encodeManifestBinary()"| BinManifest["Binary Manifest"]
    MainDir --> |"encodeManifestXml()"| XmlManifest["XML Manifest -> XMLEncodeSource"]
    MainDir --> |"scanResFilesDirectory()"| ResFiles["Resource Files"]
    
    TableEncoder --> |"scanMainDirectory()"| ResDir["res/values directory"]
    ResDir --> |"loadPublicXmlFiles()"| PublicXml["public.xml"]
    
    ResFiles --> |"endsWith('.xml')"| XmlFiles["XML File"]
    ResFiles --> |"else"| RawFiles["Raw File"]
    
    XmlFiles --> |"XMLEncodeSource"| EncodedXml["Binary XML Source"]
    RawFiles --> |"FileInputSource"| RawSource["Raw File Source"]
```

Sources: [src/main/java/com/reandroid/apk/ApkModuleXmlEncoder.java:33-136](), [src/main/java/com/reandroid/apk/xmlencoder/XMLTableBlockEncoder.java:81-118](), [src/main/java/com/reandroid/apk/xmlencoder/XMLEncodeSource.java:24-86]()

Key classes and methods in the encoding pipeline:
- `ApkModuleXmlEncoder.buildResources()`: Orchestrates manifest and resource directory scanning. [src/main/java/com/reandroid/apk/ApkModuleXmlEncoder.java:43-48]()
- `XMLTableBlockEncoder.scanMainDirectory()`: Scans resource directories and parses `public.xml` to construct the `TableBlock`. [src/main/java/com/reandroid/apk/xmlencoder/XMLTableBlockEncoder.java:81-84]()
- `XMLEncodeSource`: Wraps an `XMLParserSource` to lazily compile text XML into a binary `ResXmlDocument` byte array stream. [src/main/java/com/reandroid/apk/xmlencoder/XMLEncodeSource.java:18-86]()

Sources: [src/main/java/com/reandroid/apk/ApkModuleXmlEncoder.java:33-136](), [src/main/java/com/reandroid/apk/xmlencoder/XMLTableBlockEncoder.java:81-118](), [src/main/java/com/reandroid/apk/xmlencoder/XMLEncodeSource.java:18-86]()

## Resource File Processing

Resource files span layouts, drawables, raw assets, and values. `ResFile` bridges `InputSource` entries with resource table entries.

```mermaid
---
title: "ResFile Inspection and Resolution"
---
flowchart TD
    ResFile["ResFile"] --> |"isBinaryXml()"| Check["Check Header / Content"]
    Check --> |"BlockInputSource"| BlockCheck["Inspect Block Instance"]
    BlockCheck --> |"ResXmlDocument"| IsBin["Binary XML = true"]
    Check --> |"File Stream"| HeaderCheck["ResXmlDocument.isResXmlBlock()"]
    
    ResFile --> |"buildOutFile()"| FileOut["Target File Path Construction"]
    ResFile --> |"setFilePath()"| UpdatePath["Update Entry Values & Alias"]
```

Sources: [src/main/java/com/reandroid/apk/ResFile.java:38-195]()

Sources: [src/main/java/com/reandroid/apk/ResFile.java:38-195]()

## Path Handling and Sanitization

`PathSanitizer` handles operating system path constraints (such as case-insensitive filesystems on Windows/macOS) and ensures resource paths conform to APK requirements.

```mermaid
---
title: "Path Sanitization Flow"
---
flowchart TD
    Sanitizer["PathSanitizer"] --> |"sanitize()"| Steps["Execution Steps"]
    Steps --> |"sanitizeCaseInsensitiveOs()"| OSCheck["Detect Duplicate Lowercase Aliases"]
    OSCheck --> |"Collision Found"| UniqueName["createUniqueName() & Remap Alias"]
    
    Steps --> |"sanitizeResFiles()"| ResCheck["Sanitize Resource Aliases"]
    ResCheck --> |"Depth & Length Checks"| TruncatePath["Normalize Path Segments"]
```

Sources: [src/main/java/com/reandroid/apk/PathSanitizer.java:33-145]()

Sources: [src/main/java/com/reandroid/apk/PathSanitizer.java:33-145]()

## Integration with APK Module System

The decoding and encoding components are integrated directly into `ApkModule`, providing unified entry points for loading, decoding, modifying, encoding, and saving APK packages.

```mermaid
---
title: "ApkModule Integration with Encoders and Decoders"
---
flowchart LR
    Module["ApkModule"] --> |"decode(File)"| Decoder["ApkModuleXmlDecoder"]
    Module --> |"encode(File)"| Encoder["ApkModuleXmlEncoder"]
    
    Decoder --> |"Decode Tables & Manifest"| Disk["Decoded Directory Structure"]
    Disk --> |"Modify XML / Resources"| DiskModified["Modified Files"]
    DiskModified --> |"Scan & Build"| Encoder
    Encoder --> |"Write Archive"| OutputAPK["Output APK / ZipEntryMap"]
```

Sources: [src/main/java/com/reandroid/apk/ApkModule.java:68-147](), [src/main/java/com/reandroid/apk/ApkModuleDecoder.java:52-64](), [src/main/java/com/reandroid/apk/ApkModuleEncoder.java:40-56]()

Sources: [src/main/java/com/reandroid/apk/ApkModule.java:68-147](), [src/main/java/com/reandroid/apk/ApkModuleDecoder.java:52-64](), [src/main/java/com/reandroid/apk/ApkModuleEncoder.java:40-56]()

## Summary

The XML decoding and encoding architecture in ARSCLib translates between binary-encoded XML chunks (`ResXmlDocument`, `AndroidManifestBlock`) and human-readable text XML files. By coupling `ApkModuleXmlDecoder` and `ApkModuleXmlEncoder` with resource table builders (`XMLTableBlockEncoder`), developers can fully inspect, manipulate, and rebuild complex Android resource hierarchies.

Sources: [src/main/java/com/reandroid/apk/ApkModuleXmlDecoder.java:39-145](), [src/main/java/com/reandroid/apk/ApkModuleXmlEncoder.java:33-136]()

---

# Page: Archive and ZIP Layer

# Archive and ZIP Layer

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/main/java/com/reandroid/apk/DexFileInputSource.java](src/main/java/com/reandroid/apk/DexFileInputSource.java)
- [src/main/java/com/reandroid/archive/Archive.java](src/main/java/com/reandroid/archive/Archive.java)
- [src/main/java/com/reandroid/archive/ArchiveBytes.java](src/main/java/com/reandroid/archive/ArchiveBytes.java)
- [src/main/java/com/reandroid/archive/ArchiveEntry.java](src/main/java/com/reandroid/archive/ArchiveEntry.java)
- [src/main/java/com/reandroid/archive/ArchiveFile.java](src/main/java/com/reandroid/archive/ArchiveFile.java)
- [src/main/java/com/reandroid/archive/InputSource.java](src/main/java/com/reandroid/archive/InputSource.java)
- [src/main/java/com/reandroid/archive/PathTree.java](src/main/java/com/reandroid/archive/PathTree.java)
- [src/main/java/com/reandroid/archive/ZipAlign.java](src/main/java/com/reandroid/archive/ZipAlign.java)
- [src/main/java/com/reandroid/archive/ZipEntryMap.java](src/main/java/com/reandroid/archive/ZipEntryMap.java)
- [src/main/java/com/reandroid/archive/block/CommonHeader.java](src/main/java/com/reandroid/archive/block/CommonHeader.java)
- [src/main/java/com/reandroid/archive/block/LocalFileHeader.java](src/main/java/com/reandroid/archive/block/LocalFileHeader.java)
- [src/main/java/com/reandroid/archive/io/ArchiveEntrySource.java](src/main/java/com/reandroid/archive/io/ArchiveEntrySource.java)
- [src/main/java/com/reandroid/archive/io/ArchiveFileEntrySource.java](src/main/java/com/reandroid/archive/io/ArchiveFileEntrySource.java)
- [src/main/java/com/reandroid/archive/io/ZipFileInput.java](src/main/java/com/reandroid/archive/io/ZipFileInput.java)
- [src/main/java/com/reandroid/archive/io/ZipFileOutput.java](src/main/java/com/reandroid/archive/io/ZipFileOutput.java)
- [src/main/java/com/reandroid/archive/io/ZipOutput.java](src/main/java/com/reandroid/archive/io/ZipOutput.java)
- [src/main/java/com/reandroid/archive/model/LocalFileDirectory.java](src/main/java/com/reandroid/archive/model/LocalFileDirectory.java)
- [src/main/java/com/reandroid/archive/writer/ApkWriter.java](src/main/java/com/reandroid/archive/writer/ApkWriter.java)
- [src/main/java/com/reandroid/archive/writer/ArchiveOutputSource.java](src/main/java/com/reandroid/archive/writer/ArchiveOutputSource.java)
- [src/main/java/com/reandroid/archive/writer/DataDescriptorFactory.java](src/main/java/com/reandroid/archive/writer/DataDescriptorFactory.java)
- [src/main/java/com/reandroid/archive/writer/HeaderInterceptor.java](src/main/java/com/reandroid/archive/writer/HeaderInterceptor.java)
- [src/main/java/com/reandroid/archive/writer/HeaderInterceptorChain.java](src/main/java/com/reandroid/archive/writer/HeaderInterceptorChain.java)
- [src/main/java/com/reandroid/archive/writer/OutputSource.java](src/main/java/com/reandroid/archive/writer/OutputSource.java)
- [src/main/java/com/reandroid/archive/writer/ZipAligner.java](src/main/java/com/reandroid/archive/writer/ZipAligner.java)
- [src/main/java/com/reandroid/common/FileChannelInputStream.java](src/main/java/com/reandroid/common/FileChannelInputStream.java)
- [src/main/java/com/reandroid/utils/CompareUtil.java](src/main/java/com/reandroid/utils/CompareUtil.java)
- [src/main/java/com/reandroid/utils/Crc32.java](src/main/java/com/reandroid/utils/Crc32.java)
- [src/main/java/com/reandroid/utils/io/FilePermissions.java](src/main/java/com/reandroid/utils/io/FilePermissions.java)
- [src/main/java/com/reandroid/utils/io/FileUtil.java](src/main/java/com/reandroid/utils/io/FileUtil.java)
- [src/main/java/com/reandroid/utils/io/IOUtil.java](src/main/java/com/reandroid/utils/io/IOUtil.java)

</details>



### Purpose and Scope

The Archive and ZIP layer (`com.reandroid.archive`, `com.reandroid.archive.writer`, `com.reandroid.archive.io`, and `com.reandroid.utils.io`) provides high-performance reading, manipulation, alignment, and writing capabilities for ZIP archives and Android APK files. Designed for memory efficiency, the layer avoids loading entire archive payloads into memory by leveraging NIO `FileChannel` streams, virtualized input sources, and customized local/central directory parsers.

---

### 1. Core Abstractions: `InputSource` and `Archive`

The foundation of ARSCLib's archive system relies on two primary abstractions: `InputSource` and `Archive`.

* `InputSource`: An abstract representation of a virtual entry within an archive [src/main/java/com/reandroid/archive/InputSource.java:28-41](). It manages properties such as the entry name, alias, compression method (`Archive.DEFLATED` vs `Archive.STORED`), CRC-32 checksum, length, and provides abstract stream access via `openStream()` [src/main/java/com/reandroid/archive/InputSource.java:43-182]().
* `Archive<T>`: A generic abstract class handling archive traversal [src/main/java/com/reandroid/archive/Archive.java:37-53](). It parses the `CentralFileDirectory`, `EndRecord`, and `LocalFileDirectory` to construct an index of `ArchiveEntry` objects [src/main/java/com/reandroid/archive/Archive.java:44-53]().
* `ArchiveFile`: Concrete subclass extending `Archive<ZipFileInput>` for disk-based archive reading and zero-copy stored entry extraction [src/main/java/com/reandroid/archive/ArchiveFile.java:26-56]().

```mermaid
graph TD
    subcode ["Code Entity Space"]
    ZipFileInput["ZipFileInput"] -->|supplies data| CentralFileDirectory["CentralFileDirectory"]
    CentralFileDirectory -->|reads| EndRecord["EndRecord"]
    CentralFileDirectory -->|builds| LocalFileDirectory["LocalFileDirectory"]
    LocalFileDirectory -->|creates list| ArchiveEntry["ArchiveEntry"]
    ArchiveEntry -->|wrapped by| ArchiveFileEntrySource["ArchiveFileEntrySource"]
    ArchiveFileEntrySource -->|extends| InputSource["InputSource"]

    sublang ["Natural Language Space"]
    N1["File Byte Stream"] -.-> ZipFileInput
    N2["Central Directory Parser"] -.-> CentralFileDirectory
    N3["Local Header Directory"] -.-> LocalFileDirectory
    N4["Virtual File Entry Source"] -.-> InputSource

    classDef default stroke:#000,fill:#fff;
```
**Sources:** `[src/main/java/com/reandroid/archive/Archive.java:37-53]`, `[src/main/java/com/reandroid/archive/ArchiveFile.java:26-56]`, `[src/main/java/com/reandroid/archive/InputSource.java:28-41]`

---

### 2. Managing Entries: `ZipEntryMap`

`ZipEntryMap` encapsulates a `LinkedHashMap<String, InputSource>` to provide ordered, efficient access and manipulation of archive contents [src/main/java/com/reandroid/archive/ZipEntryMap.java:26-38]().

* **Iteration and Filtering:** Provides predicates and directory-scoped queries such as `withinDirectory(String, boolean)` and `iterator(Predicate)` [src/main/java/com/reandroid/archive/ZipEntryMap.java:50-69]().
* **Path Management:** Reconstructs path trees via `getPathTree()` and exports alias maps via `toAliasMap()` [src/main/java/com/reandroid/archive/ZipEntryMap.java:74-86]().
* **Mutations:** Supports bulk and individual removal (`remove()`, `removeDir()`, `removeIf()`) and addition operations (`addAll()`) while invalidating internal cached arrays [src/main/java/com/reandroid/archive/ZipEntryMap.java:113-192]().

**Sources:** `[src/main/java/com/reandroid/archive/ZipEntryMap.java:26-192]`

---

### 3. Writing Archives and Alignment: `OutputSource`, `ApkWriter`, and `ZipAligner`

Writing archives involves streaming entries through `OutputSource`, applying compression or store methods, and aligning uncompressed data boundaries.

* `OutputSource`: Coordinates writing an `InputSource` to a `ZipOutput`, handling on-the-fly deflation via `DeflaterOutputStream`, CRC-32 calculation, and local file header (`LocalFileHeader`) updates [src/main/java/com/reandroid/archive/writer/OutputSource.java:34-77]().
* `ZipAligner`: Enforces 4-byte alignment for standard APK entries and 4096-byte (page) alignment for native libraries (`lib/*.so`) [src/main/java/com/reandroid/archive/writer/ZipAligner.java:28-139](). The `align(long, LocalFileHeader)` function calculates required padding and sets the alignment field in the local header [src/main/java/com/reandroid/archive/writer/ZipAligner.java:73-92]().

```mermaid
graph TD
    subcode ["Code Entity Space"]
    ApkWriter["ApkWriter"] -->|iterates entries| OutputSource["OutputSource"]
    OutputSource -->|queries alignment| ZipAligner["ZipAligner"]
    ZipAligner -->|sets padding| LocalFileHeader["LocalFileHeader"]
    OutputSource -->|writes bytes| ZipFileOutput["ZipFileOutput"]
    OutputSource -->|generates| CentralEntryHeader["CentralEntryHeader"]

    sublang ["Natural Language Space"]
    N1["Archive Writer Orchestrator"] -.-> ApkWriter
    N2["Entry Output Streamer"] -.-> OutputSource
    N3["Alignment Predicate Engine"] -.-> ZipAligner
    N4["File Channel Output Sink"] -.-> ZipFileOutput

    classDef default stroke:#000,fill:#fff;
```
**Sources:** `[src/main/java/com/reandroid/archive/writer/OutputSource.java:34-143]`, `[src/main/java/com/reandroid/archive/writer/ZipAligner.java:28-139]`, `[src/main/java/com/reandroid/archive/io/ZipFileOutput.java:26-67]`

---

### 4. File IO and Stream Utilities

ARSCLib includes robust, self-contained utilities for file operations, channel streaming, and buffering:

* `FileUtil`: Provides path combination (`combineFilePath`, `combineUnixPath`, `getParent`), filename/extension extraction (`getFileName`, `getExtension`), temporary file generation (`toTmpName`, `toUniqueTmpName`), and DEX file enumeration (`listClassesDex`, `getClassesDexNumber`) [src/main/java/com/reandroid/utils/io/FileUtil.java:31-198]().
* `IOUtil`: Simplifies UTF-8 string reading/writing, full stream reading (`readFully`), buffered copying (`writeAll`), and safe resource closure (`closeQuietly`) [src/main/java/com/reandroid/utils/io/IOUtil.java:24-127]().
* `FileChannelInputStream`: A high-performance `InputStream` implementation backed by an NIO `FileChannel` with custom internal buffering, skip optimizations, and auto-closing semantics [src/main/java/com/reandroid/common/FileChannelInputStream.java:27-76]().
* `ZipFileOutput`: A `ZipOutput` wrapper around a `FileChannel` that optimizes writing performance using direct buffer wrapping and OS-level transfer functions (`transferFrom`) [src/main/java/com/reandroid/archive/io/ZipFileOutput.java:26-67]().

**Sources:** `[src/main/java/com/reandroid/utils/io/FileUtil.java:31-198]`, `[src/main/java/com/reandroid/utils/io/IOUtil.java:24-127]`, `[src/main/java/com/reandroid/common/FileChannelInputStream.java:27-76]`, `[src/main/java/com/reandroid/archive/io/ZipFileOutput.java:26-128]`

---

# Page: Android Frameworks

# Android Frameworks

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/main/java/com/reandroid/apk/AndroidFrameworks.java](src/main/java/com/reandroid/apk/AndroidFrameworks.java)
- [src/main/java/com/reandroid/apk/FrameworkApk.java](src/main/java/com/reandroid/apk/FrameworkApk.java)
- [src/main/java/com/reandroid/apk/FrameworkOptimizer.java](src/main/java/com/reandroid/apk/FrameworkOptimizer.java)
- [src/main/java/com/reandroid/apk/framework/InternalFrameworks.java](src/main/java/com/reandroid/apk/framework/InternalFrameworks.java)
- [src/main/java/com/reandroid/app/AndroidApiLevel.java](src/main/java/com/reandroid/app/AndroidApiLevel.java)
- [src/main/java/com/reandroid/arsc/ARSCLib.java](src/main/java/com/reandroid/arsc/ARSCLib.java)
- [src/main/java/com/reandroid/arsc/model/FrameworkTable.java](src/main/java/com/reandroid/arsc/model/FrameworkTable.java)
- [src/main/resources/frameworks/android/android-26.apk](src/main/resources/frameworks/android/android-26.apk)
- [src/main/resources/frameworks/android/android-28.apk](src/main/resources/frameworks/android/android-28.apk)
- [src/main/resources/frameworks/android/android-29.apk](src/main/resources/frameworks/android/android-29.apk)
- [src/main/resources/frameworks/android/android-30.apk](src/main/resources/frameworks/android/android-30.apk)
- [src/main/resources/frameworks/android/android-31.apk](src/main/resources/frameworks/android/android-31.apk)
- [src/main/resources/frameworks/android/android-32.apk](src/main/resources/frameworks/android/android-32.apk)
- [src/main/resources/frameworks/android/android-33.apk](src/main/resources/frameworks/android/android-33.apk)
- [src/main/resources/frameworks/android/android-35.apk](src/main/resources/frameworks/android/android-35.apk)
- [src/main/resources/frameworks/android/android-36.apk](src/main/resources/frameworks/android/android-36.apk)
- [src/main/resources/frameworks/android/android-37.apk](src/main/resources/frameworks/android/android-37.apk)

</details>



The Android Frameworks module provides the core infrastructure for resolving, managing, and optimizing Android framework resources (`resources.arsc` and `AndroidManifest.xml`) required when parsing, decoding, merging, or building third-party APKs. Because Android applications frequently reference system resources (e.g., `@android:id/...` or `?android:attr/...`), ARSCLib bundles multiple versions of the Android framework and offers automated API level matching, optimized resource table models, and framework compression utilities.

---

## 1. Framework Management Architecture

ARSCLib decouples framework retrieval logic through a manager pattern. The static entry point is `AndroidFrameworks`, which delegates operations to an underlying `FrameworkManager` instance [src/main/java/com/reandroid/apk/AndroidFrameworks.java:21-63](). By default, ARSCLib uses `InternalFrameworks`, which scans and loads framework APKs bundled directly within the library's resource path (`/frameworks/android/`) [src/main/java/com/reandroid/apk/framework/InternalFrameworks.java:29-200]().

```mermaid
graph TD
    "StaticEntry"["AndroidFrameworks"] -->|"getLatest() / getBestMatch()"| "ManagerInterface"["FrameworkManager"]
    "ManagerInterface" -->|"Default Implementation"| "InternalImpl"["InternalFrameworks"]
    "InternalImpl" -->|"Scans Resources"| "ResPath"["/frameworks/android/android-XX.apk"]
    "InternalImpl" -->|"Loads Buffer"| "TargetApk"["FrameworkApk"]

    classDef default fill:none,stroke:#000,stroke-width:2px;
```
*Figure 1: Framework resolution architecture mapping natural language requests to code components.*

Sources:
- `src/main/java/com/reandroid/apk/AndroidFrameworks.java:21-63`
- `src/main/java/com/reandroid/apk/framework/InternalFrameworks.java:29-200`

---

## 2. Bundled Framework APKs and `FrameworkApk`

Framework APKs bundled in ARSCLib (ranging from API 23 to 36+) [src/main/java/com/reandroid/apk/framework/InternalFrameworks.java:198-199]() are represented programmatically by the `FrameworkApk` class, which extends `ApkModule` [src/main/java/com/reandroid/apk/FrameworkApk.java:36](). 

`FrameworkApk` optimizes storage and runtime memory by stripping away layout files, assets, dex files, and non-essential entries, retaining only `AndroidManifest.xml` and `resources.arsc` [src/main/java/com/reandroid/apk/FrameworkApk.java:32-35]().

```mermaid
graph TD
    "ApkModuleBase"["ApkModule"] -->|"Extended by"| "FrameworkApkClass"["FrameworkApk"]
    "FrameworkApkClass" -->|"Loads Table"| "TableLoader"["FrameworkTable.load()"]
    "FrameworkApkClass" -->|"Optimizes via"| "Optimizer"["FrameworkOptimizer"]
    "Optimizer" -->|"Strips files"| "ZipMap"["ZipEntryMap"]
    "Optimizer" -->|"Compresses"| "Manifest"["AndroidManifestBlock"]

    classDef default fill:none,stroke:#000,stroke-width:2px;
```
*Figure 2: `FrameworkApk` structure and optimization pipeline.*

The `FrameworkOptimizer` class performs the heavy lifting of shrinking framework APK contents by clearing extra file paths from the `ZipEntryMap`, reducing manifest nodes down to the core `<application>` tag, and removing unused string pool elements [src/main/java/com/reandroid/apk/FrameworkOptimizer.java:45-153]().

Sources:
- `src/main/java/com/reandroid/apk/FrameworkApk.java:36-199`
- `src/main/java/com/reandroid/apk/FrameworkOptimizer.java:37-153`

---

## 3. Framework Resource Tables (`FrameworkTable`)

When a framework APK's resource table is loaded, it is instantiated as a `FrameworkTable` (subclassing `TableBlock`) [src/main/java/com/reandroid/arsc/model/FrameworkTable.java:40](). `FrameworkTable` adds specialized features for identifying system packages and optimizing memory footprints:

* **Android Identification**: Validates if the table represents the core `android` package with package ID `0x01` [src/main/java/com/reandroid/arsc/model/FrameworkTable.java:51-54]().
* **Entry Optimization**: Ensures non-null default entries (`ensureTypeBlockNonNullEntries`) and removes redundant configuration entries across type blocks [src/main/java/com/reandroid/arsc/model/FrameworkTable.java:125-153]().
* **String Pool Shrinking**: Purges unused table strings and normalizes title references [src/main/java/com/reandroid/arsc/model/FrameworkTable.java:170-194]().

Sources:
- `src/main/java/com/reandroid/arsc/model/FrameworkTable.java:40-198`

---

## 4. API Level Handling (`AndroidApiLevel`)

ARSCLib models Android platform releases and SDK integer versions through the `AndroidApiLevel` class [src/main/java/com/reandroid/app/AndroidApiLevel.java:18](). It maintains constants for every major release—from `B` (API 1, Android 1.0) up through modern releases like `UPSIDE_DOWN_CAKE` (API 34), `VANILLA_ICE_CREAM` (API 35), `BAKLAVA` (API 36), and `CINNAMON_BUN` (API 37)—along with special targets like `ANDROID_PLATFORM` [src/main/java/com/reandroid/app/AndroidApiLevel.java:20-104](). 

Each `AndroidApiLevel` instance implements `Comparable<AndroidApiLevel>` and encapsulates:
* Field name (`name`)
* Integer API level (`api`)
* Minimum and maximum version strings (`version`, `versionMax`)
* Public release codename description (`description`) [src/main/java/com/reandroid/app/AndroidApiLevel.java:151-163]()

Sources:
- `src/main/java/com/reandroid/app/AndroidApiLevel.java:18-163`

---

# Page: Resource Table System

# Resource Table System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/main/java/com/reandroid/arsc/array/EntryArray.java](src/main/java/com/reandroid/arsc/array/EntryArray.java)
- [src/main/java/com/reandroid/arsc/array/PackageArray.java](src/main/java/com/reandroid/arsc/array/PackageArray.java)
- [src/main/java/com/reandroid/arsc/array/SpecTypePairArray.java](src/main/java/com/reandroid/arsc/array/SpecTypePairArray.java)
- [src/main/java/com/reandroid/arsc/array/TypeBlockArray.java](src/main/java/com/reandroid/arsc/array/TypeBlockArray.java)
- [src/main/java/com/reandroid/arsc/chunk/PackageBlock.java](src/main/java/com/reandroid/arsc/chunk/PackageBlock.java)
- [src/main/java/com/reandroid/arsc/chunk/SpecBlock.java](src/main/java/com/reandroid/arsc/chunk/SpecBlock.java)
- [src/main/java/com/reandroid/arsc/chunk/TableBlock.java](src/main/java/com/reandroid/arsc/chunk/TableBlock.java)
- [src/main/java/com/reandroid/arsc/chunk/TypeBlock.java](src/main/java/com/reandroid/arsc/chunk/TypeBlock.java)
- [src/main/java/com/reandroid/arsc/container/SpecTypePair.java](src/main/java/com/reandroid/arsc/container/SpecTypePair.java)
- [src/main/java/com/reandroid/arsc/model/ResourceEntry.java](src/main/java/com/reandroid/arsc/model/ResourceEntry.java)
- [src/main/java/com/reandroid/arsc/value/Entry.java](src/main/java/com/reandroid/arsc/value/Entry.java)

</details>



The Resource Table System is a core component of ARSCLib that manages Android's binary resource tables (`resources.arsc`). It provides a structured representation of all resources in an Android application, enabling programmatic access, modification, and creation of resources.

For information about XML processing, see [XML Processing System](#4). For details on APK bundling and loading, see [APK Module System](#2).

## Overview

The Resource Table System represents the hierarchical structure of Android resources, organized into packages, types, and entries. It handles resource configurations, allowing applications to provide alternative resources for different device configurations (languages, screen sizes, etc.).

```mermaid
graph TD
    TableBlock["TableBlock"] --> StringPool["TableStringPool"]
    TableBlock --> PackageArray["PackageArray"]
    PackageArray --> PackageBlock["PackageBlock"]
    
    PackageBlock --> TypeStringPool["TypeStringPool"]
    PackageBlock --> SpecStringPool["SpecStringPool"]
    PackageBlock --> PackageBody["PackageBody"]
    
    PackageBody --> SpecTypePairArray["SpecTypePairArray"]
    SpecTypePairArray --> SpecTypePair["SpecTypePair"]
    
    SpecTypePair --> SpecBlock["SpecBlock"]
    SpecTypePair --> TypeBlockArray["TypeBlockArray"]
    
    TypeBlockArray --> TypeBlock["TypeBlock"]
    TypeBlock --> EntryArray["EntryArray"]
    EntryArray --> Entry["Entry"]
    
    Entry --> TableEntry["TableEntry"]
    TableEntry --> ValueHeader["ValueHeader"]
    TableEntry --> ResValue["ResValue/ResValueMapArray"]
```

Sources: [src/main/java/com/reandroid/arsc/chunk/TableBlock.java:47-66](). [src/main/java/com/reandroid/arsc/chunk/PackageBlock.java:69-97](). [src/main/java/com/reandroid/arsc/container/SpecTypePair.java:47-67]().

## Resource Table Structure

The resource table follows a hierarchical structure that maps to how Android organizes resources:

```mermaid
classDiagram
    class TableBlock {
        +TableStringPool stringPool
        +PackageArray packageArray
        +getResource(int resourceId)
        +getResource(String type, String name)
    }
    
    class PackageBlock {
        +int id
        +String name
        +TypeStringPool typeStringPool
        +SpecStringPool specStringPool
        +SpecTypePairArray specTypePairArray
        +getResource(int typeId, int entryId)
    }
    
    class SpecTypePair {
        +SpecBlock specBlock
        +TypeBlockArray typeBlockArray
        +getTypeId()
        +getTypeName()
    }
    
    class TypeBlock {
        +byte typeId
        +ResConfig resConfig
        +EntryArray entryArray
        +getEntry(int entryId)
    }
    
    class Entry {
        +getResourceId()
        +getName()
        +getValueType()
        +getValueAsString()
    }
    
    TableBlock "1" --> "*" PackageBlock
    PackageBlock "1" --> "*" SpecTypePair
    SpecTypePair "1" --> "*" TypeBlock
    TypeBlock "1" --> "*" Entry
```

Sources: [src/main/java/com/reandroid/arsc/chunk/TableBlock.java:47-66](). [src/main/java/com/reandroid/arsc/chunk/PackageBlock.java:69-97](). [src/main/java/com/reandroid/arsc/container/SpecTypePair.java:47-67](). [src/main/java/com/reandroid/arsc/chunk/TypeBlock.java:43-64](). [src/main/java/com/reandroid/arsc/value/Entry.java:48-64]().

---

## 3.1. Package Blocks

The `PackageBlock` class acts as the container for a single resource package (such as app resources at `0x7f` or framework resources at `0x01`). It organizes resources using `SpecTypePair` instances which pair `SpecBlock` declarations with `TypeBlockArray` containers holding configuration-specific `TypeBlock` instances. Chunk headers and body structures govern serialization and memory layout.

For full technical details, chunk headers, and package body manipulation, see [Package Blocks](#3.1).

Sources: [src/main/java/com/reandroid/arsc/chunk/PackageBlock.java:69-97](). [src/main/java/com/reandroid/arsc/container/SpecTypePair.java:47-67](). [src/main/java/com/reandroid/arsc/chunk/TypeBlock.java:43-64]().

---

## 3.2. Resource Entries and Values

Resource entries (`Entry`) represent individual resources within a `TypeBlock`. They wrap either standard `ResValue` instances or complex `ResValueMap` bag structures (used for styles, arrays, and plurals). ARSCLib provides extensive typing, attribute formats, and value coding utilities to encode and decode values seamlessly.

For full details on entry layouts, bags, value types, and coding, see [Resource Entries and Values](#3.2).

Sources: [src/main/java/com/reandroid/arsc/value/Entry.java:48-64](). [src/main/java/com/reandroid/arsc/chunk/TypeBlock.java:43-64]().

---

## 3.3. String Pools

String management is central to `resources.arsc` efficiency. ARSCLib implements specialized string pools (`TableStringPool`, `TypeStringPool`, and `SpecStringPool`) using `StringPool` and `StringItem` abstractions, supporting styles, global table strings, type names, and resource name mappings, alongside binary XML string pools and ID maps.

For in-depth information on string pool indexing, styles, and deduplication, see [String Pools](#3.3).

Sources: [src/main/java/com/reandroid/arsc/chunk/TableBlock.java:50-66](). [src/main/java/com/reandroid/arsc/chunk/PackageBlock.java:75-76]().

---

## 3.4. Resource Configurations

The `ResConfig` class represents device configuration qualifiers such as locales, screen densities, orientations, and SDK version flags. It handles parsing qualifiers from string representations (e.g., `en-rUS-xxhdpi-v21`), matching configurations against device specs, and binary serialization.

For detailed parsing rules, specificity comparisons, and configuration serialization, see [Resource Configurations](#3.4).

Sources: [src/main/java/com/reandroid/arsc/value/ResConfig.java:28-40](). [src/main/java/com/reandroid/arsc/chunk/TypeBlock.java:28-29]().

---

## 3.5. Overlayables, Staged Aliases and Identifiers

Advanced features of resource tables include overlayable resource policies (`OverlayableList`), staged API aliases (`StagedAliasList`), and identifier tracking packages (`com.reandroid.arsc.model`). These components enable APK overlay enforcement, API staging compatibility, and robust resource name/ID tracking.

For technical specifics on overlay policies, staged mappings, and identifiers, see [Overlayables, Staged Aliases and Identifiers](#3.5).

Sources: [src/main/java/com/reandroid/arsc/chunk/PackageBlock.java:32-36](). [src/main/java/com/reandroid/arsc/value/StagedAliasEntry.java:1-30]().

---

# Page: Package Blocks

# Package Blocks

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/main/java/com/reandroid/arsc/array/EntryArray.java](src/main/java/com/reandroid/arsc/array/EntryArray.java)
- [src/main/java/com/reandroid/arsc/array/IntegerOffsetArray.java](src/main/java/com/reandroid/arsc/array/IntegerOffsetArray.java)
- [src/main/java/com/reandroid/arsc/array/OffsetArray.java](src/main/java/com/reandroid/arsc/array/OffsetArray.java)
- [src/main/java/com/reandroid/arsc/array/OffsetBlockArray.java](src/main/java/com/reandroid/arsc/array/OffsetBlockArray.java)
- [src/main/java/com/reandroid/arsc/array/PackageArray.java](src/main/java/com/reandroid/arsc/array/PackageArray.java)
- [src/main/java/com/reandroid/arsc/array/ShortOffsetArray.java](src/main/java/com/reandroid/arsc/array/ShortOffsetArray.java)
- [src/main/java/com/reandroid/arsc/array/SparseOffsetsArray.java](src/main/java/com/reandroid/arsc/array/SparseOffsetsArray.java)
- [src/main/java/com/reandroid/arsc/array/SpecTypePairArray.java](src/main/java/com/reandroid/arsc/array/SpecTypePairArray.java)
- [src/main/java/com/reandroid/arsc/array/TypeBlockArray.java](src/main/java/com/reandroid/arsc/array/TypeBlockArray.java)
- [src/main/java/com/reandroid/arsc/chunk/PackageBlock.java](src/main/java/com/reandroid/arsc/chunk/PackageBlock.java)
- [src/main/java/com/reandroid/arsc/chunk/SpecBlock.java](src/main/java/com/reandroid/arsc/chunk/SpecBlock.java)
- [src/main/java/com/reandroid/arsc/chunk/TableBlock.java](src/main/java/com/reandroid/arsc/chunk/TableBlock.java)
- [src/main/java/com/reandroid/arsc/chunk/TypeBlock.java](src/main/java/com/reandroid/arsc/chunk/TypeBlock.java)
- [src/main/java/com/reandroid/arsc/container/PackageBody.java](src/main/java/com/reandroid/arsc/container/PackageBody.java)
- [src/main/java/com/reandroid/arsc/container/SpecTypePair.java](src/main/java/com/reandroid/arsc/container/SpecTypePair.java)
- [src/main/java/com/reandroid/arsc/header/HeaderBlock.java](src/main/java/com/reandroid/arsc/header/HeaderBlock.java)
- [src/main/java/com/reandroid/arsc/header/InfoHeader.java](src/main/java/com/reandroid/arsc/header/InfoHeader.java)
- [src/main/java/com/reandroid/arsc/header/SpecHeader.java](src/main/java/com/reandroid/arsc/header/SpecHeader.java)
- [src/main/java/com/reandroid/arsc/header/TypeHeader.java](src/main/java/com/reandroid/arsc/header/TypeHeader.java)
- [src/main/java/com/reandroid/arsc/io/BlockReader.java](src/main/java/com/reandroid/arsc/io/BlockReader.java)
- [src/main/java/com/reandroid/arsc/item/IntegerArrayBlock.java](src/main/java/com/reandroid/arsc/item/IntegerArrayBlock.java)
- [src/main/java/com/reandroid/arsc/item/ShortArrayBlock.java](src/main/java/com/reandroid/arsc/item/ShortArrayBlock.java)
- [src/main/java/com/reandroid/arsc/item/SpecFlagsArray.java](src/main/java/com/reandroid/arsc/item/SpecFlagsArray.java)
- [src/main/java/com/reandroid/arsc/model/ResourceEntry.java](src/main/java/com/reandroid/arsc/model/ResourceEntry.java)
- [src/main/java/com/reandroid/arsc/value/Entry.java](src/main/java/com/reandroid/arsc/value/Entry.java)
- [src/main/java/com/reandroid/common/ArraySupplier.java](src/main/java/com/reandroid/common/ArraySupplier.java)
- [src/main/java/com/reandroid/common/CountSupplier.java](src/main/java/com/reandroid/common/CountSupplier.java)
- [src/main/java/com/reandroid/common/IntegerArray.java](src/main/java/com/reandroid/common/IntegerArray.java)
- [src/main/java/com/reandroid/utils/collection/EmptyList.java](src/main/java/com/reandroid/utils/collection/EmptyList.java)

</details>



Package blocks are a fundamental component of the Android Resource (`resources.arsc`) file structure. They contain resource definitions for a specific package within an Android application. Each package block maintains its own set of resource types, entries, string pools, and configuration blocks, allowing for structured and modular resource management.

This document details the internal architecture, layout, chunk headers, and class relationships of package blocks (`PackageBlock`, `PackageBody`, `SpecTypePair`, `TypeBlock`) within ARSCLib. For an overview of the parent container, see [Resource Table System](#3).

## Overview and Class Hierarchy

A `PackageBlock` represents a single resource package (such as `android` at ID `0x01` or an application package at ID `0x7F`). It extends `Chunk<PackageHeader>` and implements `ParentChunk`, `JSONConvert<JSONObject>`, `Comparable<PackageBlock>`, and `ResourceLibrary`.

```mermaid
graph TD
    TableBlock["TableBlock"] --> PackageArray["PackageArray"]
    PackageArray --> PackageBlock["PackageBlock"]
    PackageBlock --> PackageHeader["PackageHeader"]
    PackageBlock --> TypeStringPool["TypeStringPool"]
    PackageBlock --> SpecStringPool["SpecStringPool"]
    PackageBlock --> PackageBody["PackageBody"]
    
    PackageBody --> SpecTypePairArray["SpecTypePairArray"]
    PackageBody --> LibraryBlock["LibraryBlock"]
    PackageBody --> StagedAliasList["StagedAliasList"]
    PackageBody --> OverlayableList["OverlayableList"]
    PackageBody --> OverlayablePolicyList["BlockList~OverlayablePolicy~"]
    PackageBody --> UnknownChunkList["BlockList~UnknownChunk~"]
    
    SpecTypePairArray --> SpecTypePair["SpecTypePair"]
    SpecTypePair --> SpecBlock["SpecBlock"]
    SpecTypePair --> TypeBlockArray["TypeBlockArray"]
    
    TypeBlockArray --> TypeBlock["TypeBlock"]
    TypeBlock --> EntryItemOffsetList["EntryItemOffsetList"]
    TypeBlock --> EntryItemList["EntryItemList"]
    EntryItemList --> Entry["Entry"]
```

Sources:
- [src/main/java/com/reandroid/arsc/chunk/PackageBlock.java:69-73]()
- [src/main/java/com/reandroid/arsc/container/PackageBody.java:29-37]()
- [src/main/java/com/reandroid/arsc/chunk/TypeBlock.java:43-59]()

## Package Body and Chunk Headers

The `PackageBody` class (`[src/main/java/com/reandroid/arsc/container/PackageBody.java:29-53]()`) manages the sequential child blocks that follow the package header and string pools. Unlike fixed-size containers, `PackageBody` overrides `onReadBytes(BlockReader)` to dynamically parse and dispatch incoming chunks based on their `ChunkType` header identifiers (`[src/main/java/com/reandroid/arsc/container/PackageBody.java:87-116]`).

```mermaid
classDiagram
    class PackageBlock {
        -TypeStringPool mTypeStringPool
        -SpecStringPool mSpecStringPool
        -PackageBody mBody
        +changePackageId(int, int) void
        +getResource(int) ResourceEntry
        +getSpecTypePairs() Iterator~SpecTypePair~
    }
    
    class PackageBody {
        -SpecTypePairArray mSpecTypePairArray
        -LibraryBlock mLibraryBlock
        -StagedAliasList mStagedAliasList
        -OverlayableList mOverlayableList
        -BlockList~OverlayablePolicy~ mOverlayablePolicyList
        -BlockList~UnknownChunk~ mUnknownChunkList
        +onReadBytes(BlockReader reader) void
    }
    
    class SpecTypePair {
        -SpecBlock mSpecBlock
        -TypeBlockArray mTypeBlockArray
        +getResource(int) ResourceEntry
    }
    
    class TypeBlock {
        -EntryItemList mEntryArray
        -TypeString mTypeString
        +isSparse() boolean
        +isOffset16() boolean
    }

    PackageBlock --> PackageBody
    PackageBody --> SpecTypePair
    SpecTypePair --> TypeBlock
```

Sources:
- [src/main/java/com/reandroid/arsc/chunk/PackageBlock.java:75-97]()
- [src/main/java/com/reandroid/arsc/container/PackageBody.java:31-52]()
- [src/main/java/com/reandroid/arsc/container/SpecTypePair.java:47-51]()
- [src/main/java/com/reandroid/arsc/chunk/TypeBlock.java:43-48]()

## SpecTypePair Architecture

Resources are grouped by resource type (e.g., `string`, `layout`, `drawable`) via `SpecTypePair` (`[src/main/java/com/reandroid/arsc/container/SpecTypePair.java:47-64]()`). Each `SpecTypePair` pairs a `SpecBlock` (containing visibility flags and resource counts for the type) with a `TypeBlockArray` (containing configurations and entries).

```mermaid
graph TD
    subgraph "SpecTypePair Structure"
        SpecBlock["SpecBlock\n- Resource entry flags\n- Entry count metadata"]
        TypeBlockArray["TypeBlockArray\n- Array of TypeBlocks\n- Configuration variants"]
    end
    
    SpecTypePair["SpecTypePair"] --> SpecBlock
    SpecTypePair --> TypeBlockArray
    
    TypeBlockArray --> TB1["TypeBlock (Default Config)"]
    TypeBlockArray --> TB2["TypeBlock (en-US Config)"]
    TypeBlockArray --> TB3["TypeBlock (night Config)"]
```

Sources:
- [src/main/java/com/reandroid/arsc/container/SpecTypePair.java:47-64]()
- [src/main/java/com/reandroid/arsc/chunk/SpecBlock.java]()
- [src/main/java/com/reandroid/arsc/array/TypeBlockArray.java:42-50]()

## TypeBlock Internals

`TypeBlock` (`[src/main/java/com/reandroid/arsc/chunk/TypeBlock.java:43-59]`) encapsulates a specific configuration of a resource type. It features an offset table (`EntryItemOffsetList`) and an entry array (`EntryItemList`).

- **Sparse vs Non-Sparse**: `TypeBlock` supports standard offset arrays and sparse offset arrays (`[src/main/java/com/reandroid/arsc/chunk/TypeBlock.java:91-96]()`, `[src/main/java/com/reandroid/arsc/array/EntryArray.java:52-74]()`).
- **Offset Width**: Supports 16-bit or 32-bit entry offset indexing (`[src/main/java/com/reandroid/arsc/chunk/TypeBlock.java:94-96]()`).

```mermaid
graph LR
    subgraph "TypeBlock Layout"
        TypeHeader["TypeHeader"] --> OffsetList["EntryItemOffsetList\n(Sparse / 16-bit / 32-bit offsets)"]
        OffsetList --> EntryArray["EntryItemList\n(Entry items & complex bags)"]
    end
```

Sources:
- [src/main/java/com/reandroid/arsc/chunk/TypeBlock.java:43-59]()
- [src/main/java/com/reandroid/arsc/array/EntryArray.java:33-74]()

## Resource ID Resolution and Lookup

Resources within a `PackageBlock` are addressed via 32-bit resource identifiers structured as:
`Resource ID = (Package ID << 24) | (Type ID << 16) | Entry ID` (`[src/main/java/com/reandroid/arsc/chunk/PackageBlock.java:123-163]`).

```mermaid
graph TD
    subgraph "Resource ID Decoding"
        ResID["32-bit Resource ID"] --> PkgMask["Package ID (Bits 24-31)"]
        ResID --> TypeMask["Type ID (Bits 16-23)"]
        ResID --> EntryMask["Entry ID (Bits 0-15)"]
    end
    
    PkgMask --> PackageBlock["PackageBlock.getResource()"]
    TypeMask --> SpecTypePair["SpecTypePairLookup"]
    EntryMask --> Entry["Entry / ResourceEntry"]
```

Sources:
- [src/main/java/com/reandroid/arsc/chunk/PackageBlock.java:123-163]()
- [src/main/java/com/reandroid/arsc/container/SpecTypePair.java:96-108]()

## Summary of Key Classes

| Class Name | Package Path | Role |
| :--- | :--- | :--- |
| `PackageBlock` | `com.reandroid.arsc.chunk` | Represents a single resource package block inside `TableBlock`. |
| `PackageBody` | `com.reandroid.arsc.container` | Container for package chunks (`Spec`, `Type`, `Library`, `Overlayable`, `StagedAlias`). |
| `SpecTypePair` | `com.reandroid.arsc.container` | Binds a `SpecBlock` with a `TypeBlockArray` for a given type ID. |
| `TypeBlock` | `com.reandroid.arsc.chunk` | Represents resource entries for a specific type and configuration. |
| `Entry` | `com.reandroid.arsc.value` | Represents an individual resource entry (simple value or complex bag). |

Sources:
- [src/main/java/com/reandroid/arsc/chunk/PackageBlock.java:69-73]()
- [src/main/java/com/reandroid/arsc/container/PackageBody.java:29-37]()
- [src/main/java/com/reandroid/arsc/container/SpecTypePair.java:47-48]()
- [src/main/java/com/reandroid/arsc/chunk/TypeBlock.java:43-45]()
- [src/main/java/com/reandroid/arsc/value/Entry.java:48-50]()

---

# Page: Resource Entries and Values

# Resource Entries and Values

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/main/java/com/reandroid/arsc/array/CompoundItemArray.java](src/main/java/com/reandroid/arsc/array/CompoundItemArray.java)
- [src/main/java/com/reandroid/arsc/array/ResValueMapArray.java](src/main/java/com/reandroid/arsc/array/ResValueMapArray.java)
- [src/main/java/com/reandroid/arsc/coder/ValueCoder.java](src/main/java/com/reandroid/arsc/coder/ValueCoder.java)
- [src/main/java/com/reandroid/arsc/pool/SpecStringPool.java](src/main/java/com/reandroid/arsc/pool/SpecStringPool.java)
- [src/main/java/com/reandroid/arsc/pool/TypeStringPool.java](src/main/java/com/reandroid/arsc/pool/TypeStringPool.java)
- [src/main/java/com/reandroid/arsc/value/AttributeDataFormat.java](src/main/java/com/reandroid/arsc/value/AttributeDataFormat.java)
- [src/main/java/com/reandroid/arsc/value/AttributeType.java](src/main/java/com/reandroid/arsc/value/AttributeType.java)
- [src/main/java/com/reandroid/arsc/value/AttributeValue.java](src/main/java/com/reandroid/arsc/value/AttributeValue.java)
- [src/main/java/com/reandroid/arsc/value/CompoundEntry.java](src/main/java/com/reandroid/arsc/value/CompoundEntry.java)
- [src/main/java/com/reandroid/arsc/value/EntryHeader.java](src/main/java/com/reandroid/arsc/value/EntryHeader.java)
- [src/main/java/com/reandroid/arsc/value/EntryHeaderMap.java](src/main/java/com/reandroid/arsc/value/EntryHeaderMap.java)
- [src/main/java/com/reandroid/arsc/value/ResTableEntry.java](src/main/java/com/reandroid/arsc/value/ResTableEntry.java)
- [src/main/java/com/reandroid/arsc/value/ResValue.java](src/main/java/com/reandroid/arsc/value/ResValue.java)
- [src/main/java/com/reandroid/arsc/value/ResValueMap.java](src/main/java/com/reandroid/arsc/value/ResValueMap.java)
- [src/main/java/com/reandroid/arsc/value/TableEntry.java](src/main/java/com/reandroid/arsc/value/TableEntry.java)
- [src/main/java/com/reandroid/arsc/value/ValueHeader.java](src/main/java/com/reandroid/arsc/value/ValueHeader.java)
- [src/main/java/com/reandroid/arsc/value/array/ArrayBag.java](src/main/java/com/reandroid/arsc/value/array/ArrayBag.java)
- [src/main/java/com/reandroid/arsc/value/array/ArrayBagItem.java](src/main/java/com/reandroid/arsc/value/array/ArrayBagItem.java)
- [src/main/java/com/reandroid/arsc/value/attribute/AttributeBag.java](src/main/java/com/reandroid/arsc/value/attribute/AttributeBag.java)
- [src/main/java/com/reandroid/arsc/value/attribute/AttributeBagItem.java](src/main/java/com/reandroid/arsc/value/attribute/AttributeBagItem.java)
- [src/main/java/com/reandroid/arsc/value/bag/Bag.java](src/main/java/com/reandroid/arsc/value/bag/Bag.java)
- [src/main/java/com/reandroid/arsc/value/bag/BagItem.java](src/main/java/com/reandroid/arsc/value/bag/BagItem.java)
- [src/main/java/com/reandroid/arsc/value/bag/MapBag.java](src/main/java/com/reandroid/arsc/value/bag/MapBag.java)
- [src/main/java/com/reandroid/arsc/value/plurals/PluralsBag.java](src/main/java/com/reandroid/arsc/value/plurals/PluralsBag.java)
- [src/main/java/com/reandroid/arsc/value/plurals/PluralsBagItem.java](src/main/java/com/reandroid/arsc/value/plurals/PluralsBagItem.java)
- [src/main/java/com/reandroid/arsc/value/plurals/PluralsQuantity.java](src/main/java/com/reandroid/arsc/value/plurals/PluralsQuantity.java)
- [src/main/java/com/reandroid/arsc/value/style/StyleBag.java](src/main/java/com/reandroid/arsc/value/style/StyleBag.java)
- [src/main/java/com/reandroid/arsc/value/style/StyleBagItem.java](src/main/java/com/reandroid/arsc/value/style/StyleBagItem.java)
- [src/main/java/com/reandroid/common/Namespace.java](src/main/java/com/reandroid/common/Namespace.java)
- [src/test/java/com/reandroid/arsc/chunk/xml/ResXmlDocumentTest.java](src/test/java/com/reandroid/arsc/chunk/xml/ResXmlDocumentTest.java)

</details>



This page covers the architectural design, classes, and serialization mechanisms for resource entries (`Entry`), simple values (`ResValue`), complex map/bag entries (`ResValueMap`), styles, arrays, plurals, attribute formats (`AttributeDataFormat`), and the value encoding/decoding engine (`ValueCoder`) within ARSCLib.

## Purpose and Scope

Resource entries form the core storage units for individual resources in Android resource tables (`resources.arsc`). An `Entry` links a resource name (via spec strings) to one or more configuration-specific values (`ResValue` or `ResValueMap`). This page details how ARSCLib models simple values, compound bags, attribute formats, and value coding.

Sources: [src/main/java/com/reandroid/arsc/value/TableEntry.java:30-56](), [src/main/java/com/reandroid/arsc/coder/ValueCoder.java:31-71]()

---

## Resource Entry Architecture

An resource entry in ARSCLib is represented by `Entry`, which wraps a header (`ValueHeader` or `EntryHeaderMap`) and a value container (`ResValue` for simple values or `ResValueMapArray` for complex bags).

```mermaid
graph TD
    classDef code font-family:monospace,font-weight:bold;
    
    TableEntry["TableEntry<HEADER, VALUE>"]:::code --> ValueHeader["ValueHeader"]:::code
    TableEntry --> ResValue["ResValue (Simple)"]:::code
    TableEntry --> CompoundEntry["CompoundEntry (Complex)"]:::code
    CompoundEntry --> ResValueMapArray["ResValueMapArray"]:::code
    ResValueMapArray --> ResValueMap["ResValueMap"]:::code
    
    subgraph "Code Entity Mapping"
        ValueHeader -->|manages| Key["getKey() / setKey()"]:::code
        ResValue -->|stores| DataType["getType() / getData()"]:::code
        ResValueMap -->|maps| NameId["getNameId() / getData()"]:::code
    end
```
*Diagram 1: Bridging resource entry abstractions to code entities (`TableEntry`, `ValueHeader`, `ResValue`, `ResValueMap`).*

Sources: [src/main/java/com/reandroid/arsc/value/TableEntry.java:30-56](), [src/main/java/com/reandroid/arsc/value/ValueHeader.java:30-98](), [src/main/java/com/reandroid/arsc/value/ResValueMap.java:28-47]()

---

## Simple Values: ResValue and ValueType

Simple values are stored as direct key-value data structures where the type and data are embedded in the `ResValue` class. 

### Supported Value Types

The library maps raw Android resource type tags to explicit `ValueType` enumerations:

| ValueType | Description | Example / Usage |
|-----------|-------------|-----------------|
| `STRING` | Reference to pool string | `"Hello World"` |
| `REFERENCE` | Resource reference ID | `@string/app_name` |
| `ATTRIBUTE` | Theme attribute reference | `?attr/colorAccent` |
| `INT_DEC` / `DEC` | Decimal integer | `42` |
| `INT_HEX` / `HEX` | Hexadecimal integer | `0x7f010000` |
| `BOOLEAN` | Boolean flag | `true`, `false` |
| `COLOR_ARGB8` | Color specification | `#FF0000` |
| `DIMENSION` | Dimension with unit | `16dp`, `8sp` |
| `FRACTION` | Percentage/fraction | `100%` |

Sources: [src/main/java/com/reandroid/arsc/value/AttributeDataFormat.java:20-64]()

---

## Complex Values and Bags

Complex resources—such as styles, arrays, and plurals—contain multiple items and are modeled using `CompoundEntry` and `ResValueMap`.

```mermaid
graph TD
    classDef code font-family:monospace,font-weight:bold;
    
    CompoundEntry["CompoundEntry"]:::code --> EntryHeaderMap["EntryHeaderMap"]:::code
    CompoundEntry --> ResValueMapArray["ResValueMapArray"]:::code
    ResValueMapArray --> ResValueMap["ResValueMap (Bag Item)"]:::code
    
    subgraph "Bag Types"
        ResValueMap --> StyleBag["StyleBag / StyleBagItem"]:::code
        ResValueMap --> ArrayBag["ArrayBag / ArrayBagItem"]:::code
        ResValueMap --> PluralsBag["PluralsBag / PluralsQuantity"]:::code
        ResValueMap --> AttributeBag["AttributeBag / AttributeBagItem"]:::code
    end
```
*Diagram 2: Compound entry and bag structures linked to specific bag handlers.*

### Styles, Arrays, and Plurals Implementation
- **Styles**: Represented by `StyleBag`, where each `ResValueMap` corresponds to an attribute reference name and its value.
- **Arrays**: Represented by `ArrayBag`, where `ResValueMap` entries hold array indices via `setArrayIndex()` [src/main/java/com/reandroid/arsc/value/ResValueMap.java:34-47]().
- **Plurals**: Represented by `PluralsBag`, mapping quantities (`zero`, `one`, `two`, `few`, `many`, `other`) to string resource values.
- **Attributes**: Represented by `AttributeBag`, containing format definitions and enumeration/flag mappings [src/main/java/com/reandroid/arsc/value/attribute/AttributeBag.java:23-58]().

Sources: [src/main/java/com/reandroid/arsc/value/CompoundEntry.java:30-65](), [src/main/java/com/reandroid/arsc/value/ResValueMap.java:28-47](), [src/main/java/com/reandroid/arsc/value/attribute/AttributeBag.java:23-58]()

---

## Attribute Formats and Value Coding

Attributes define what types of values are legally assignable to them using bitmasks defined in `AttributeDataFormat`.

### Attribute Data Formats

```java
public enum AttributeDataFormat {
    REFERENCE(1<<0, ...),
    STRING(1<<1, ...),
    INTEGER(1<<2, ...),
    BOOL(1<<3, ...),
    COLOR(1<<4, ...),
    FLOAT(1<<5, ...),
    DIMENSION(1<<6, ...),
    FRACTION(1<<7, ...),
    ANY(0x0000FFFF, ...),
    ENUM(1<<16, ...),
    FLAG(1<<17, ...);
}
```

Sources: [src/main/java/com/reandroid/arsc/value/AttributeDataFormat.java:20-64]()

### Value Coder Pipeline

`ValueCoder` handles parsing and encoding between human-readable strings (XML attributes, Smali, JSON) and binary resource values (`EncodeResult`).

```java
public static EncodeResult encodeAttributeValue(boolean validate, Value output, ResourceEntry name, String value) {
    PackageBlock context = output.getPackageBlock();
    EncodeResult encodeResult = encodeReference(context, value);
    if (encodeResult != null) {
        output.setValue(encodeResult);
        return encodeResult;
    }
    // Checks attribute bags for enums/flags or standard formats
    ...
}
```

Sources: [src/main/java/com/reandroid/arsc/coder/ValueCoder.java:31-71]()

---

## Serialization and JSON Conversion

Both simple entries and compound entries implement `JSONConvert<JSONObject>` [src/main/java/com/reandroid/arsc/value/TableEntry.java:30-31](). This allows round-tripping resource entries to and from JSON for debugging, merging, or external manipulation.

- `CompoundEntry.toJson()` serializes the parent ID, header flags, and array of `ResValueMap` items [src/main/java/com/reandroid/arsc/value/CompoundEntry.java:129-135]().
- `ResValueMap.toJson()` exports the map item's name ID and value payload [src/main/java/com/reandroid/arsc/value/ResValueMap.java:185-192]().

Sources: [src/main/java/com/reandroid/arsc/value/TableEntry.java:30-31](), [src/main/java/com/reandroid/arsc/value/CompoundEntry.java:129-141](), [src/main/java/com/reandroid/arsc/value/ResValueMap.java:185-192]()

---

# Page: String Pools

# String Pools

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/main/java/com/reandroid/arsc/chunk/xml/ResXmlIDMap.java](src/main/java/com/reandroid/arsc/chunk/xml/ResXmlIDMap.java)
- [src/main/java/com/reandroid/arsc/item/BooleanReference.java](src/main/java/com/reandroid/arsc/item/BooleanReference.java)
- [src/main/java/com/reandroid/arsc/item/FixedLengthString.java](src/main/java/com/reandroid/arsc/item/FixedLengthString.java)
- [src/main/java/com/reandroid/arsc/item/LongReference.java](src/main/java/com/reandroid/arsc/item/LongReference.java)
- [src/main/java/com/reandroid/arsc/item/ResXmlID.java](src/main/java/com/reandroid/arsc/item/ResXmlID.java)
- [src/main/java/com/reandroid/arsc/item/ResXmlString.java](src/main/java/com/reandroid/arsc/item/ResXmlString.java)
- [src/main/java/com/reandroid/arsc/item/SpecString.java](src/main/java/com/reandroid/arsc/item/SpecString.java)
- [src/main/java/com/reandroid/arsc/item/StringBlock.java](src/main/java/com/reandroid/arsc/item/StringBlock.java)
- [src/main/java/com/reandroid/arsc/item/StringItem.java](src/main/java/com/reandroid/arsc/item/StringItem.java)
- [src/main/java/com/reandroid/arsc/item/StringReference.java](src/main/java/com/reandroid/arsc/item/StringReference.java)
- [src/main/java/com/reandroid/arsc/item/StyleItem.java](src/main/java/com/reandroid/arsc/item/StyleItem.java)
- [src/main/java/com/reandroid/arsc/item/TableString.java](src/main/java/com/reandroid/arsc/item/TableString.java)
- [src/main/java/com/reandroid/arsc/item/TypeString.java](src/main/java/com/reandroid/arsc/item/TypeString.java)
- [src/main/java/com/reandroid/arsc/list/StringItemList.java](src/main/java/com/reandroid/arsc/list/StringItemList.java)
- [src/main/java/com/reandroid/arsc/list/StyleItemList.java](src/main/java/com/reandroid/arsc/list/StyleItemList.java)
- [src/main/java/com/reandroid/arsc/pool/ResXmlStringPool.java](src/main/java/com/reandroid/arsc/pool/ResXmlStringPool.java)
- [src/main/java/com/reandroid/arsc/pool/StringPool.java](src/main/java/com/reandroid/arsc/pool/StringPool.java)
- [src/main/java/com/reandroid/utils/HashSetStore.java](src/main/java/com/reandroid/utils/HashSetStore.java)

</details>



String pools in ARSCLib are specialized data structures that manage string storage, deduplication, encoding, and reference tracking across Android resource tables (`resources.arsc`) and binary XML files (`ResXmlDocument`). This page details the architectural implementation of `StringPool`, its containers, specialized string items, styling mechanisms, and XML ID mapping components.

## Overview and Core Architecture

The string pool system is built around the abstract `StringPool<T>` class [src/main/java/com/reandroid/arsc/pool/StringPool.java:46](), which manages collections of `StringItem` instances [src/main/java/com/reandroid/arsc/pool/StringPool.java:50]() alongside an associated `StyleItemList` [src/main/java/com/reandroid/arsc/pool/StringPool.java:51](). 

### Architecture Diagram

The following diagram bridges the natural language conceptual space to the concrete code entities within `com.reandroid.arsc.pool` and `com.reandroid.arsc.item`.

```mermaid
graph TD
    subgraph "Container Layer"
        StringPool["StringPool<T>"] --> StringItemList["StringItemList<T>"]
        StringPool --> StyleItemList["StyleItemList"]
    end

    subgraph "Item Layer"
        StringItemList --> StringItem["StringItem"]
        StyleItemList --> StyleItem["StyleItem"]
        StyleItem --> StyleSpan["StyleSpan"]
    end

    subgraph "Specialized Implementations"
        StringItem --> TableString["TableString"]
        StringItem --> ResXmlString["ResXmlString"]
        StringItem --> TypeString["TypeString"]
        StringItem --> FixedLengthString["FixedLengthString"]
    end

    Sources["Sources: StringPool.java, StringItemList.java, StyleItemList.java, StringItem.java"]
```

Sources: [src/main/java/com/reandroid/arsc/pool/StringPool.java:46-106](), [src/main/java/com/reandroid/arsc/list/StringItemList.java:35-54](), [src/main/java/com/reandroid/arsc/list/StyleItemList.java:27-33]()

---

## String Pool Containers

The base `StringPool<T>` class inherits from `Chunk<StringPoolHeader>` [src/main/java/com/reandroid/arsc/pool/StringPool.java:46]() and orchestrates the byte layout of offsets, string arrays, alignment items, and styles.

- **`StringItemList<T>`**: Manages the sequence of `StringItem` elements, supporting both UTF-8 and UTF-16 encodings [src/main/java/com/reandroid/arsc/list/StringItemList.java:35-54](). It listens to encoding changes via `onStringEncodingChanged` [src/main/java/com/reandroid/arsc/list/StringItemList.java:51]() and handles sorting [src/main/java/com/reandroid/arsc/list/StringItemList.java:85-94]().
- **`StyleItemList`**: Manages `StyleItem` blocks associated with the pool, adjusting index links when sorted [src/main/java/com/reandroid/arsc/list/StyleItemList.java:27-51]().
- **`MultiMap<String, T> poolMap`**: Provides an internal index lookup map to accelerate string searches and duplicate detection [src/main/java/com/reandroid/arsc/pool/StringPool.java:53](), [src/main/java/com/reandroid/arsc/pool/StringPool.java:170-176]().

Sources: [src/main/java/com/reandroid/arsc/pool/StringPool.java:46-106](), [src/main/java/com/reandroid/arsc/list/StringItemList.java:35-70](), [src/main/java/com/reandroid/arsc/list/StyleItemList.java:27-51]()

---

## String Item Types and Implementations

Strings within pools extend `StringBlock` [src/main/java/com/reandroid/arsc/item/StringBlock.java:23](), which maintains a cached string representation (`mCache`) [src/main/java/com/reandroid/arsc/item/StringBlock.java:25]() and handles binary encoding and decoding [src/main/java/com/reandroid/arsc/item/StringBlock.java:63-64]().

### Specialized String Classes

1. **`StringItem`**: The base item supporting reference tracking (`addReference`, `removeReference`) [src/main/java/com/reandroid/arsc/item/StringItem.java:75-98](), XML/HTML escaping [src/main/java/com/reandroid/arsc/item/StringItem.java:140-164](), and style document generation [src/main/java/com/reandroid/arsc/item/StringItem.java:53-58]().
2. **`TableString`**: Extends `StringItem` for resource tables (`resources.arsc`), implementing custom XML serialization for styled resource values and linking entries [src/main/java/com/reandroid/arsc/item/TableString.java:26-51]().
3. **`TypeString`**: Extends `StringItem` to represent resource type names (e.g., `string`, `drawable`, `attr`) [src/main/java/com/reandroid/arsc/item/TypeString.java:22](), providing helpers like `isTypeAttr()` and `getId()` [src/main/java/com/reandroid/arsc/item/TypeString.java:27-40]().
4. **`FixedLengthString`**: Extends `StringItem` to manage fixed-byte-length strings with custom UTF-16LE encoding and null-padding behavior [src/main/java/com/reandroid/arsc/item/FixedLengthString.java:24-57]().

Sources: [src/main/java/com/reandroid/arsc/item/StringItem.java:42-106](), [src/main/java/com/reandroid/arsc/item/TableString.java:26-51](), [src/main/java/com/reandroid/arsc/item/TypeString.java:22-40](), [src/main/java/com/reandroid/arsc/item/FixedLengthString.java:24-57]()

---

## Styled Strings and Spans

Styled text formatting in Android resource pools is managed via `StyleItem` and `StyleSpan` [src/main/java/com/reandroid/arsc/item/StyleItem.java:36](). 

- **`StyleItem`**: Implements `FixedBlockContainer` and contains a list of `StyleSpan` objects [src/main/java/com/reandroid/arsc/item/StyleItem.java:36-39](). It parses `StyleDocument` instances into formatting spans [src/main/java/com/reandroid/arsc/item/StyleItem.java:96-102]() and vice versa (`build(text)`) [src/main/java/com/reandroid/arsc/item/StyleItem.java:93-95]().
- **Index Reference Linking**: `StyleItem` uses a `StyleIndexReference` to bind itself to its parent `StringItem` index position [src/main/java/com/reandroid/arsc/item/StyleItem.java:148-150]().

Sources: [src/main/java/com/reandroid/arsc/item/StyleItem.java:36-151]()

---

## ResXml String Pools and ID Maps

Binary XML files utilize `ResXmlStringPool` [src/main/java/com/reandroid/arsc/pool/ResXmlStringPool.java:29]() in tandem with `ResXmlIDMap` [src/main/java/com/reandroid/arsc/chunk/xml/ResXmlIDMap.java:27]() to manage attribute names, tag names, and associated resource IDs.

### ResXml Flow Architecture

```mermaid
graph TD
    subgraph "XML Pool Namespace"
        ResXmlStringPool["ResXmlStringPool"] --> ResXmlString["ResXmlString"]
        ResXmlStringPool <--> ResXmlIDMap["ResXmlIDMap"]
    end

    subgraph "Mapping Layer"
        ResXmlIDMap --> ResXmlIDList["ResXmlIDList"]
        ResXmlIDList --> ResXmlID["ResXmlID"]
        ResXmlID <--> ResXmlString
    end

    Sources["Sources: ResXmlStringPool.java, ResXmlIDMap.java, ResXmlID.java, ResXmlString.java"]
```

- **`ResXmlStringPool`**: Extends `StringPool<ResXmlString>` to support namespace URI/prefix association (`getOrCreateNamespaceString`) and style-aware string retrieval [src/main/java/com/reandroid/arsc/pool/ResXmlStringPool.java:29-90]().
- **`ResXmlIDMap`**: Contains a `ResXmlIDList` that maps string pool entries to resource IDs [src/main/java/com/reandroid/arsc/chunk/xml/ResXmlIDMap.java:27-35](). `linkResXmlIDMapInternal()` synchronizes the string pool items with the corresponding `ResXmlID` instances [src/main/java/com/reandroid/arsc/pool/ResXmlStringPool.java:115-127]().

Sources: [src/main/java/com/reandroid/arsc/pool/ResXmlStringPool.java:29-140](), [src/main/java/com/reandroid/arsc/chunk/xml/ResXmlIDMap.java:27-99](), [src/main/java/com/reandroid/arsc/item/ResXmlID.java:26-76]()

---

## Reference Tracking and Pool Operations

String items maintain tracking sets of references (`mReferencedSet`) using `HashSetStore` [src/main/java/com/reandroid/arsc/item/StringItem.java:45](), allowing resource entries or XML attributes referencing a string to be updated automatically if the string index shifts [src/main/java/com/reandroid/arsc/item/StringItem.java:107-121]().

Key maintenance operations exposed by `StringPool` include:
- **Duplicate Compression**: `compressDuplicates()` finds identical string values and transfers references from duplicates to the primary instance [src/main/java/com/reandroid/arsc/pool/StringPool.java:177-186]().
- **Unused String Removal**: `removeUnusedStrings()` strips unreferenced strings from the pool [src/main/java/com/reandroid/arsc/pool/StringPool.java:187-189]().
- **Sorting**: `sort()` reorders string items lexicographically and adjusts associated style indices [src/main/java/com/reandroid/arsc/pool/StringPool.java:125-128](), [src/main/java/com/reandroid/arsc/list/StyleItemList.java:35-51]().

Sources: [src/main/java/com/reandroid/arsc/item/StringItem.java:45-121](), [src/main/java/com/reandroid/arsc/pool/StringPool.java:125-189](), [src/main/java/com/reandroid/arsc/list/StyleItemList.java:35-51]()

---

# Page: Resource Configurations

# Resource Configurations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/main/java/com/reandroid/arsc/value/ResConfig.java](src/main/java/com/reandroid/arsc/value/ResConfig.java)
- [src/main/java/com/reandroid/arsc/value/ResConfigBase.java](src/main/java/com/reandroid/arsc/value/ResConfigBase.java)
- [src/main/java/com/reandroid/arsc/value/ResConfigValueContainer.java](src/main/java/com/reandroid/arsc/value/ResConfigValueContainer.java)
- [src/test/java/com/reandroid/arsc/coder/CoderTest.java](src/test/java/com/reandroid/arsc/coder/CoderTest.java)
- [src/test/java/com/reandroid/arsc/value/ResConfigTest.java](src/test/java/com/reandroid/arsc/value/ResConfigTest.java)

</details>



This section details the implementation of resource configurations (`ResConfig`) in ARSCLib, covering qualifiers, locales, densities, flags, parsing, and serialization mechanics.

## 1. Overview and Purpose
Resource configurations dictate the conditions under which an Android resource entry is selected by the Android runtime. In `resources.arsc`, each `TypeBlock` can contain multiple configuration variants. ARSCLib models these configuration headers using `ResConfig` [src/main/java/com/reandroid/arsc/value/ResConfig.java:28-29]() and its base class `ResConfigBase` [src/main/java/com/reandroid/arsc/value/ResConfigBase.java:28-29](). 

A `ResConfig` block starts with a 4-byte size integer (`configSize`), followed by a byte container (`ResConfigValueContainer`) holding the packed qualifier attribute bytes (such as MCC, MNC, language, region, density, screen dimensions, and version flags).

Sources:
- `src/main/java/com/reandroid/arsc/value/ResConfig.java:28-39`
- `src/main/java/com/reandroid/arsc/value/ResConfigBase.java:28-43`

---

## 2. Structure and Class Hierarchy
The configuration architecture builds upon fixed block containers and byte-level manipulation containers.

```mermaid
classDiagram
    class Block {
        <<abstract>>
    }
    class FixedBlockContainer {
        +addChild(int index, Block block)
    }
    class ResConfigBase {
        -IntegerItem configSize
        -ResConfigValueContainer mValuesContainer
        +getConfigSize() int
        +setConfigSize(int size)
        +trimToSize(int size)
    }
    class ResConfig {
        -String mQualifiers
        +parseQualifiers(String qualifiers) String[]
        +getLocale() String
        +getDensity() Density
        +getOrientation() Orientation
    }
    class ResConfigValueContainer {
        -IntegerItem configSize
        +getByteValue(int offset) int
        +getShortValue(int offset) int
        +getIntValue(int offset) int
    }

    Block <|-- FixedBlockContainer
    FixedBlockContainer <|-- ResConfigBase
    ResConfigBase <|-- ResConfig
    ResConfigBase *-- ResConfigValueContainer : contains
```
*Figure 1: Class hierarchy for resource configuration classes linking `ResConfig` to underlying block containers.*

Sources:
- `src/main/java/com/reandroid/arsc/value/ResConfig.java:28-29`
- `src/main/java/com/reandroid/arsc/value/ResConfigBase.java:28-43`
- `src/main/java/com/reandroid/arsc/value/ResConfigValueContainer.java:21-27`

---

## 3. Qualifiers and Parsing
`ResConfig` provides robust string parsing and serialization for Android resource qualifiers via `QualifierParser`. Qualifiers such as `-en`, `-de-rDE`, `-xxhdpi`, and `-v26` are parsed into binary format or generated back from the binary configuration bytes.

```mermaid
sequenceDiagram
    participant User
    participant ResConfig as ResConfig
    participant QualifierParser as QualifierParser

    User->>ResConfig: parseQualifiers("-en-rUS-xxhdpi")
    ResConfig->>QualifierParser: new QualifierParser(this, qualifiers)
    QualifierParser->>QualifierParser: parse()
    Note over QualifierParser: Splits tokens by dash (-),<br/>matches against mobile country/network codes,<br/>locales, densities, and screen flags.
    QualifierParser-->>ResConfig: errors array or null
    ResConfig-->>User: returns String[] errors
```
*Figure 2: Data flow during qualifier parsing via `ResConfig` and `QualifierParser`.*

### Key Qualifier APIs
- `parseQualifiers(String qualifiers)`: Parses a qualifier string (e.g., `-en-rUS-night`), updating internal bytes, and returning any syntax errors (`[src/main/java/com/reandroid/arsc/value/ResConfig.java:73-77]()`).
- `getLocale()`: Constructs a standard locale string from language, region, and script codes (`[src/main/java/com/reandroid/arsc/value/ResConfig.java:78-98]`).
- `isEqualOrMoreSpecificThan(ResConfig resConfig)`: Compares configuration specificity for resource matching (`[src/main/java/com/reandroid/arsc/value/ResConfig.java:40-63]`).

Sources:
- `src/main/java/com/reandroid/arsc/value/ResConfig.java:40-104`
- `src/test/java/com/reandroid/arsc/value/ResConfigTest.java:10-30`

---

## 4. Value Container and Binary Layout
The binary configuration data is stored inside `ResConfigValueContainer`, which extends `ByteArray` (`[src/main/java/com/reandroid/arsc/value/ResConfigValueContainer.java:21-27]()`). It accommodates variable configuration block sizes (such as `SIZE_48`, `SIZE_56`, `SIZE_64` depending on the Android API level version introduced).

- `getConfigSize()` / `setConfigSize(int size)` manages the total length prefix of the configuration block (`[src/main/java/com/reandroid/arsc/value/ResConfigBase.java:45-84]`).
- `trimToSize(int size)` and `trimToMinimumSize()` optimize storage by stripping trailing zero-padding bytes if higher-version fields are unused (`[src/main/java/com/reandroid/arsc/value/ResConfigBase.java:48-73]`).

Sources:
- `src/main/java/com/reandroid/arsc/value/ResConfigBase.java:45-95`
- `src/main/java/com/reandroid/arsc/value/ResConfigValueContainer.java:21-66`

---

# Page: Overlayables, Staged Aliases and Identifiers

# Overlayables, Staged Aliases and Identifiers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/main/java/com/reandroid/arsc/array/StagedAliasEntryArray.java](src/main/java/com/reandroid/arsc/array/StagedAliasEntryArray.java)
- [src/main/java/com/reandroid/arsc/chunk/Overlayable.java](src/main/java/com/reandroid/arsc/chunk/Overlayable.java)
- [src/main/java/com/reandroid/arsc/chunk/OverlayablePolicy.java](src/main/java/com/reandroid/arsc/chunk/OverlayablePolicy.java)
- [src/main/java/com/reandroid/arsc/chunk/StagedAlias.java](src/main/java/com/reandroid/arsc/chunk/StagedAlias.java)
- [src/main/java/com/reandroid/arsc/list/OverlayableList.java](src/main/java/com/reandroid/arsc/list/OverlayableList.java)
- [src/main/java/com/reandroid/arsc/list/StagedAliasList.java](src/main/java/com/reandroid/arsc/list/StagedAliasList.java)
- [src/main/java/com/reandroid/arsc/model/ResourcePackage.java](src/main/java/com/reandroid/arsc/model/ResourcePackage.java)
- [src/main/java/com/reandroid/arsc/model/ResourceTable.java](src/main/java/com/reandroid/arsc/model/ResourceTable.java)
- [src/main/java/com/reandroid/arsc/model/ResourceType.java](src/main/java/com/reandroid/arsc/model/ResourceType.java)
- [src/main/java/com/reandroid/arsc/refactor/ResourceBuilder.java](src/main/java/com/reandroid/arsc/refactor/ResourceBuilder.java)
- [src/main/java/com/reandroid/arsc/value/StagedAliasEntry.java](src/main/java/com/reandroid/arsc/value/StagedAliasEntry.java)
- [src/main/java/com/reandroid/identifiers/Identifier.java](src/main/java/com/reandroid/identifiers/Identifier.java)
- [src/main/java/com/reandroid/identifiers/ResourceIdentifier.java](src/main/java/com/reandroid/identifiers/ResourceIdentifier.java)
- [src/main/java/com/reandroid/identifiers/TableIdentifier.java](src/main/java/com/reandroid/identifiers/TableIdentifier.java)

</details>



### Purpose and Scope
This section covers three interconnected systems within ARSCLib: **Overlayable** resource policies controlling how packages allow overlays (via `Overlayable` and `OverlayablePolicy`), **Staged Aliases** managing pre-release or staged resource ID mapping (via `StagedAlias` and `StagedAliasEntry`), and the **Identifiers** package (`com.reandroid.identifiers`) which provides a structural representation for tracking resource names, types, packages, and integer IDs across tables.

---

## 1. Overlayable and Policy Architecture

Android resource overlay mechanisms allow system or vendor overlays to replace resource values safely. ARSCLib models these constraints using `Overlayable` chunks, which group overlay policies by actor or overlay name.

- **`Overlayable`**: Represents an overlayable resource block (`[src/main/java/com/reandroid/arsc/chunk/Overlayable.java:35-44]()`). It extends `Chunk<OverlayableHeader>` and implements `Iterable<OverlayablePolicy>` and `JSONConvert<JSONObject>`. It manages an internal `BlockList<OverlayablePolicy>` (`[src/main/java/com/reandroid/arsc/chunk/Overlayable.java:38-44]()`).
- **`OverlayablePolicy`**: Represents a specific security policy block (`[src/main/java/com/reandroid/arsc/chunk/OverlayablePolicy.java:34-44]()`). It holds a `CountedBlockList<PolicyItem>` (`[src/main/java/com/reandroid/arsc/chunk/OverlayablePolicy.java:37-44]()`) where each `PolicyItem` references a target resource ID entry. Policies are tagged with bitwise flags (`[src/main/java/com/reandroid/arsc/chunk/OverlayablePolicy.java:67-72]()`).
- **`OverlayableList`**: A container class extending `BlockList<Overlayable>` (`[src/main/java/com/reandroid/arsc/list/OverlayableList.java:31-36]()`) that coordinates multiple `Overlayable` blocks within a package context, handling merging, parsing, and JSON serialization.

```mermaid
graph TD
    A["OverlayableList"] --> B["Overlayable"]
    B --> C["OverlayableHeader"]
    B --> D["BlockList<OverlayablePolicy>"]
    D --> E["OverlayablePolicy"]
    E --> F["OverlayablePolicyHeader"]
    E --> G["CountedBlockList<PolicyItem>"]
    G --> H["PolicyItem"]

    classDef default fill:#fff,stroke:#000,stroke-width:1px;
```
*Sources: [src/main/java/com/reandroid/arsc/chunk/Overlayable.java:35-44](), [src/main/java/com/reandroid/arsc/chunk/OverlayablePolicy.java:34-44](), [src/main/java/com/reandroid/arsc/list/OverlayableList.java:31-36]()*

---

## 2. Staged Aliases and ID Mapping

During resource compilation or staged releases, resource IDs can undergo remapping. ARSCLib handles this via the `StagedAlias` chunk structure.

- **`StagedAlias`**: Extends `Chunk<StagedAliasHeader>` (`[src/main/java/com/reandroid/arsc/chunk/StagedAlias.java:24-32]()`) and contains a `StagedAliasEntryArray` (`[src/main/java/com/reandroid/arsc/array/StagedAliasEntryArray.java:30-37]()`).
- **`StagedAliasEntryArray`**: Binds to an integer count item and instantiates `StagedAliasEntry` objects dynamically (`[src/main/java/com/reandroid/arsc/array/StagedAliasEntryArray.java:32-72]()`). It allows lookups by staged resource ID (`[src/main/java/com/reandroid/arsc/array/StagedAliasEntryArray.java:48-57]()`).
- **`StagedAliasEntry`**: Extends `ByteArray` with a fixed length of 8 bytes (`[src/main/java/com/reandroid/arsc/value/StagedAliasEntry.java:23-26]()`), storing two 32-bit integers:
  - `stagedResId` at offset `0` (`[src/main/java/com/reandroid/arsc/value/StagedAliasEntry.java:37-42]()`)
  - `finalizedResId` at offset `4` (`[src/main/java/com/reandroid/arsc/value/StagedAliasEntry.java:43-48]()`)

```mermaid
graph TD
    SA["StagedAlias"] --> SH["StagedAliasHeader"]
    SA --> SAA["StagedAliasEntryArray"]
    SAA --> SAE["StagedAliasEntry"]
    SAE --> S_ID["stagedResId (int)"]
    SAE --> F_ID["finalizedResId (int)"]

    classDef default fill:#fff,stroke:#000,stroke-width:1px;
```
*Sources: [src/main/java/com/reandroid/arsc/chunk/StagedAlias.java:24-32](), [src/main/java/com/reandroid/arsc/array/StagedAliasEntryArray.java:30-37](), [src/main/java/com/reandroid/arsc/value/StagedAliasEntry.java:23-48]()*

---

## 3. The Identifiers Package

The `com.reandroid.identifiers` package provides an object model for organizing and querying resource identities independent of the underlying binary table structures.

- **`Identifier`**: The base class for tracking numeric identifiers and string names (`[src/main/java/com/reandroid/identifiers/Identifier.java:23-31]()`). Supports parent/child relationships, tags, comparison, and hex formatting (`[src/main/java/com/reandroid/identifiers/Identifier.java:33-91]()`).
- **`ResourceIdentifier`**: Extends `Identifier` to represent individual resources (`[src/main/java/com/reandroid/identifiers/ResourceIdentifier.java:25-32]()`). It computes full 32-bit resource IDs from package IDs, type IDs, and entry indices (`[src/main/java/com/reandroid/identifiers/ResourceIdentifier.java:84-89]()`).
- **Renaming and Validation**: `ResourceIdentifier` handles naming checks (`hasGoodName()`), prefix cleaning (`renameDollarPrefix()`), and syncing names back to the underlying `PackageBlock` (`renameSpec()`) (`[src/main/java/com/reandroid/identifiers/ResourceIdentifier.java:150-192]()`).

```mermaid
graph TD
    ID["Identifier"] --> RID["ResourceIdentifier"]
    RID --> TID["TypeIdentifier"]
    TID --> PID["PackageIdentifier"]
    PID --> TBLID["TableIdentifier"]

    classDef default fill:#fff,stroke:#000,stroke-width:1px;
```
*Sources: [src/main/java/com/reandroid/identifiers/Identifier.java:23-31](), [src/main/java/com/reandroid/identifiers/ResourceIdentifier.java:25-89]()*

---

# Page: XML Processing System

# XML Processing System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/main/java/com/reandroid/arsc/ApkFile.java](src/main/java/com/reandroid/arsc/ApkFile.java)
- [src/main/java/com/reandroid/arsc/chunk/MainChunk.java](src/main/java/com/reandroid/arsc/chunk/MainChunk.java)
- [src/main/java/com/reandroid/arsc/chunk/xml/AndroidManifestBlock.java](src/main/java/com/reandroid/arsc/chunk/xml/AndroidManifestBlock.java)
- [src/main/java/com/reandroid/arsc/chunk/xml/ResXmlAttribute.java](src/main/java/com/reandroid/arsc/chunk/xml/ResXmlAttribute.java)
- [src/main/java/com/reandroid/arsc/chunk/xml/ResXmlDocument.java](src/main/java/com/reandroid/arsc/chunk/xml/ResXmlDocument.java)
- [src/main/java/com/reandroid/arsc/chunk/xml/ResXmlElement.java](src/main/java/com/reandroid/arsc/chunk/xml/ResXmlElement.java)
- [src/main/java/com/reandroid/arsc/chunk/xml/ResXmlNode.java](src/main/java/com/reandroid/arsc/chunk/xml/ResXmlNode.java)
- [src/main/java/com/reandroid/arsc/chunk/xml/ResXmlPullParser.java](src/main/java/com/reandroid/arsc/chunk/xml/ResXmlPullParser.java)
- [src/main/java/com/reandroid/arsc/chunk/xml/ResXmlStartElement.java](src/main/java/com/reandroid/arsc/chunk/xml/ResXmlStartElement.java)
- [src/main/java/com/reandroid/arsc/chunk/xml/ResXmlTextNode.java](src/main/java/com/reandroid/arsc/chunk/xml/ResXmlTextNode.java)
- [src/main/java/com/reandroid/arsc/value/ValueItem.java](src/main/java/com/reandroid/arsc/value/ValueItem.java)

</details>



The XML Processing System in ARSCLib provides comprehensive capabilities for parsing, manipulating, sanitizing, querying, and serializing binary Android XML (`compiled XML`) resources as well as standard plain-text XML documents. It forms the backbone for handling both `AndroidManifest.xml` and compiled layout or resource files within APK modules.

This is a parent page. For detailed technical information, refer to the child sections:
- [Android Manifest](#4.1) — APIs for manipulating `AndroidManifestBlock`, split detection, and manifest merging/sanitizing helpers.
- [XML Elements and Attributes](#4.2) — Tree structures via `ResXmlElement`, `ResXmlAttribute`, `ResXmlNode`, and namespace internals.
- [Pull Parsers and Serializers](#4.3) — Event-driven `ResXmlPullParser`, `ResXmlSerializer`, KXml bridging, and `XmlSanitizer` utilities.
- [Generic XML DOM, Styles and XMLPath](#4.4) — `com.reandroid.xml` DOM classes, `StyleDocument` text formatting spans, and `XMLPath` query syntax.

Sources: [src/main/java/com/reandroid/arsc/chunk/xml/ResXmlDocument.java:33-40](), [src/main/java/com/reandroid/arsc/chunk/xml/AndroidManifestBlock.java:40-47]()

## Architecture Overview

The XML module bridges binary XML chunk containers (`ResXmlDocumentChunk`, `ResXmlElementChunk`) with higher-level tree nodes (`ResXmlDocument`, `ResXmlElement`, `ResXmlTextNode`) and standard XML APIs. 

```mermaid
graph TD
    A["Binary APK / File"] -->|"Read Bytes"| B["ResXmlDocument"]
    B -->|"Contains"| C["ResXmlDocumentChunk"]
    C -->|"Node Tree"| D["ResXmlElement"]
    D -->|"Attributes"| E["ResXmlAttribute"]
    
    B -->|"toXml()"| F["XMLDocument (com.reandroid.xml)"]
    B -->|"getResourceParser()"| G["ResXmlPullParser"]
```

Sources: [src/main/java/com/reandroid/arsc/chunk/xml/ResXmlDocument.java:33-40](), [src/main/java/com/reandroid/arsc/chunk/xml/ResXmlElement.java:40-44]()

## Sub-Topics and Child Pages

### 4.1 Android Manifest
`AndroidManifestBlock` extends `ResXmlDocument` to provide high-level application manifest parsing and manipulation. It exposes helper methods for inspecting package names, activity components, split configurations, core app flags, and injecting fused modules.
- For details, see [Android Manifest](#4.1).

Sources: [src/main/java/com/reandroid/arsc/chunk/xml/AndroidManifestBlock.java:40-48]()

### 4.2 XML Elements and Attributes
The core node hierarchy (`ResXmlNode`, `ResXmlElement`, `ResXmlAttribute`, `ResXmlTextNode`) models the compiled binary chunks in memory. Attributes manage strong typing, namespaces, and reference linkages back to resource tables and string pools.
- For details, see [XML Elements and Attributes](#4.2).

Sources: [src/main/java/com/reandroid/arsc/chunk/xml/ResXmlElement.java:40-44](), [src/main/java/com/reandroid/arsc/chunk/xml/ResXmlAttribute.java:51-56]()

### 4.3 Pull Parsers and Serializers
To integrate with standard Android parsing contracts (`XmlResourceParser`) and XML pipelines, ARSCLib implements `ResXmlPullParser` and `ResXmlSerializer`. These wrap node event streams or bridge KXml components while applying sanitizers (`XmlSanitizer`) for escaping/unescaping text.
- For details, see [Pull Parsers and Serializers](#4.3).

Sources: [src/main/java/com/reandroid/arsc/chunk/xml/ResXmlPullParser.java:32-37](), [src/main/java/com/reandroid/arsc/chunk/xml/ResXmlTextNode.java:181-204]()

### 4.4 Generic XML DOM, Styles and XMLPath
The `com.reandroid.xml` package provides standard generic DOM elements (`XMLDocument`, `XMLElement`), style string documentation (`StyleDocument`) for formatted text spans, and an expressive `XMLPath` query engine for querying elements and attributes across documents.
- For details, see [Generic XML DOM, Styles and XMLPath](#4.4).

Sources: [src/main/java/com/reandroid/arsc/chunk/xml/ResXmlDocument.java:17-21](), [src/main/java/com/reandroid/arsc/value/ValueItem.java:40-42]()

---

# Page: Android Manifest

# Android Manifest

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/main/java/com/reandroid/apk/AndroidManifestBlockMerger.java](src/main/java/com/reandroid/apk/AndroidManifestBlockMerger.java)
- [src/main/java/com/reandroid/apk/AndroidManifestBlockSplitSanitizer.java](src/main/java/com/reandroid/apk/AndroidManifestBlockSplitSanitizer.java)
- [src/main/java/com/reandroid/apk/ApkBundle.java](src/main/java/com/reandroid/apk/ApkBundle.java)
- [src/main/java/com/reandroid/app/AndroidManifest.java](src/main/java/com/reandroid/app/AndroidManifest.java)
- [src/main/java/com/reandroid/arsc/ApkFile.java](src/main/java/com/reandroid/arsc/ApkFile.java)
- [src/main/java/com/reandroid/arsc/chunk/MainChunk.java](src/main/java/com/reandroid/arsc/chunk/MainChunk.java)
- [src/main/java/com/reandroid/arsc/chunk/xml/AndroidManifestBlock.java](src/main/java/com/reandroid/arsc/chunk/xml/AndroidManifestBlock.java)
- [src/main/java/com/reandroid/arsc/chunk/xml/ResXmlAttribute.java](src/main/java/com/reandroid/arsc/chunk/xml/ResXmlAttribute.java)
- [src/main/java/com/reandroid/arsc/chunk/xml/ResXmlDocument.java](src/main/java/com/reandroid/arsc/chunk/xml/ResXmlDocument.java)
- [src/main/java/com/reandroid/arsc/chunk/xml/ResXmlElement.java](src/main/java/com/reandroid/arsc/chunk/xml/ResXmlElement.java)
- [src/main/java/com/reandroid/arsc/chunk/xml/ResXmlNode.java](src/main/java/com/reandroid/arsc/chunk/xml/ResXmlNode.java)
- [src/main/java/com/reandroid/arsc/chunk/xml/ResXmlPullParser.java](src/main/java/com/reandroid/arsc/chunk/xml/ResXmlPullParser.java)
- [src/main/java/com/reandroid/arsc/chunk/xml/ResXmlStartElement.java](src/main/java/com/reandroid/arsc/chunk/xml/ResXmlStartElement.java)
- [src/main/java/com/reandroid/arsc/chunk/xml/ResXmlTextNode.java](src/main/java/com/reandroid/arsc/chunk/xml/ResXmlTextNode.java)
- [src/main/java/com/reandroid/arsc/value/ValueItem.java](src/main/java/com/reandroid/arsc/value/ValueItem.java)

</details>



Purpose: AndroidManifestBlock APIs for manipulating the manifest, plus manifest merging/sanitizing helpers.

For information about general XML processing in ARSCLib, see [XML Processing System](#4).

## Overview

The Android manifest file (`AndroidManifest.xml`) is a critical component of every Android application. It contains essential information about the app that the Android system needs, such as the package name, component declarations, permissions, and hardware requirements.

ARSCLib provides a comprehensive API for manipulating Android manifest files in their binary XML format through the `AndroidManifestBlock` class, which extends `ResXmlDocument` and implements the `AndroidManifest` interface.

Sources: [src/main/java/com/reandroid/arsc/chunk/xml/AndroidManifestBlock.java:40-40](), [src/main/java/com/reandroid/app/AndroidManifest.java:22-22]()

## Class Hierarchy

```mermaid
graph TD
    ResXmlNode["ResXmlNode"] --> ResXmlNodeTree["ResXmlNodeTree"]
    ResXmlNodeTree --> ResXmlDocumentOrElement["ResXmlDocumentOrElement"]
    ResXmlDocumentOrElement --> ResXmlDocument["ResXmlDocument"]
    ResXmlDocument --> AndroidManifestBlock["AndroidManifestBlock"]
    
    AndroidManifest["AndroidManifest"] -.-> AndroidManifestBlock
    
    classDef interface stroke-dasharray: 5 5
    class AndroidManifest interface
```

The `AndroidManifestBlock` class extends the XML document hierarchy and implements the `AndroidManifest` interface, which defines constants and methods for working with manifest files.

Sources: [src/main/java/com/reandroid/arsc/chunk/xml/AndroidManifestBlock.java:40-40](), [src/main/java/com/reandroid/arsc/chunk/xml/ResXmlDocument.java:33-34](), [src/main/java/com/reandroid/app/AndroidManifest.java:22-22]()

## Key Components

```mermaid
graph TD
    ApkModule["ApkModule"] --> AndroidManifestBlock["AndroidManifestBlock"]
    AndroidManifestBlock --> ManifestElem["ResXmlElement (manifest)"]
    ManifestElem --> AppElem["ResXmlElement (application)"]
    ManifestElem --> SdkElem["ResXmlElement (uses-sdk)"]
    ManifestElem --> PermElem["ResXmlElement (uses-permission)"]
    AppElem --> ActivityElem["ResXmlElement (activity)"]
    AppElem --> ServiceElem["ResXmlElement (service)"]
    AppElem --> ReceiverElem["ResXmlElement (receiver)"]
    AppElem --> MetaElem["ResXmlElement (meta-data)"]
    ActivityElem --> FilterElem["ResXmlElement (intent-filter)"]
    FilterElem --> ActionElem["ResXmlElement (action)"]
    FilterElem --> CategoryElem["ResXmlElement (category)"]
    
    AndroidManifestBlock --> StringPool["ResXmlStringPool"]
    AndroidManifestBlock --> IDMap["ResXmlIDMap"]
    
    PackageBlock["PackageBlock"] -.-> AndroidManifestBlock
```

The diagram shows the relationship between `AndroidManifestBlock` and other components in the system. The manifest block contains XML elements representing different parts of the manifest structure, and it's linked to a `PackageBlock` for resource resolution.

Sources: [src/main/java/com/reandroid/arsc/chunk/xml/AndroidManifestBlock.java:40-187](), [src/main/java/com/reandroid/arsc/chunk/xml/ResXmlDocument.java:87-96]()

## Manifest Merging and Sanitizing Helpers

When combining split APKs into a single module (such as via `ApkBundle.mergeModules()`), ARSCLib relies on `AndroidManifestBlockMerger` and `AndroidManifestBlockSplitSanitizer` to merge component definitions and clean up split-specific elements [src/main/java/com/reandroid/apk/ApkBundle.java:35-80](), [src/main/java/com/reandroid/apk/AndroidManifestBlockMerger.java:28-184]().

```mermaid
graph LR
    ApkBundle["ApkBundle"] -- "mergeModules()" --> Merger["AndroidManifestBlockMerger"]
    Merger -- "merge()" --> SplitManifest["AndroidManifestBlock (Split)"]
    Merger -- "initializeBase()" --> BaseManifest["AndroidManifestBlock (Base)"]
    Merger -- "sanitize()" --> Sanitizer["AndroidManifestBlockSplitSanitizer"]
```

`AndroidManifestBlockMerger` handles:
- Initializing the base manifest [src/main/java/com/reandroid/apk/AndroidManifestBlockMerger.java:46-52]()
- Merging named child elements (such as `application` sub-elements and `queries`) from split manifests into the base manifest [src/main/java/com/reandroid/apk/AndroidManifestBlockMerger.java:109-150]()
- Excluding specific paths (e.g., `uses-split`) via configurable filter rules [src/main/java/com/reandroid/apk/AndroidManifestBlockMerger.java:41-44]()
- Invoking `AndroidManifestBlockSplitSanitizer` to clean up split attributes (`isSplitRequired`, `split`, etc.) on the merged module [src/main/java/com/reandroid/apk/AndroidManifestBlockMerger.java:102-108]()

Sources: [src/main/java/com/reandroid/apk/ApkBundle.java:35-80](), [src/main/java/com/reandroid/apk/AndroidManifestBlockMerger.java:28-184]()

## Loading and Accessing the Manifest

The Android manifest can be loaded and accessed through `AndroidManifestBlock` APIs or via `ApkModule`:

```java
AndroidManifestBlock manifest = new AndroidManifestBlock();
manifest.readBytes(inputStream);
```

Sources: [src/main/java/com/reandroid/arsc/chunk/xml/AndroidManifestBlock.java:40-47]()

## Common Manifest Operations

### Package and Version Information

```java
// Get package name
String packageName = manifest.getPackageName();

// Set package name
manifest.setPackageName("com.example.app");

// Get/set version code
Integer versionCode = manifest.getVersionCode();
manifest.setVersionCode(2);

// Get/set version name
String versionName = manifest.getVersionName();
manifest.setVersionName("1.0.1");
```

Sources: [src/main/java/com/reandroid/app/AndroidManifest.java:24-36]()

### SDK Versions

```java
// Get/set minimum SDK version
Integer minSdk = manifest.getMinSdkVersion();
manifest.setMinSdkVersion(21);

// Get/set target SDK version
Integer targetSdk = manifest.getTargetSdkVersion();
manifest.setTargetSdkVersion(30);

// Get/set compile SDK version
Integer compileSdk = manifest.getCompileSdkVersion();
manifest.setCompileSdkVersion(31);
```

Sources: [src/main/java/com/reandroid/app/AndroidManifest.java:42-52]()

## Constants

The `AndroidManifest` interface defines attribute resource IDs, attribute names, and tag names used across manifest processing:

| Constant Type | Examples | Purpose |
|---------------|----------|---------|
| Resource IDs | `ID_name`, `ID_icon`, `ID_versionCode` | Android system attribute resource IDs |
| Attribute Names | `NAME_package`, `NAME_versionCode`, `NAME_debuggable` | String names of manifest attributes |
| Tag Names | `TAG_manifest`, `TAG_application`, `TAG_activity` | XML element tag names |

Sources: [src/main/java/com/reandroid/app/AndroidManifest.java:76-154]()

Sources: [src/main/java/com/reandroid/arsc/chunk/xml/AndroidManifestBlock.java:40-187](), [src/main/java/com/reandroid/app/AndroidManifest.java:22-154](), [src/main/java/com/reandroid/apk/ApkBundle.java:29-90](), [src/main/java/com/reandroid/apk/AndroidManifestBlockMerger.java:28-184]()

---

# Page: XML Elements and Attributes

# XML Elements and Attributes

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/main/java/com/reandroid/arsc/ApkFile.java](src/main/java/com/reandroid/arsc/ApkFile.java)
- [src/main/java/com/reandroid/arsc/chunk/Chunk.java](src/main/java/com/reandroid/arsc/chunk/Chunk.java)
- [src/main/java/com/reandroid/arsc/chunk/MainChunk.java](src/main/java/com/reandroid/arsc/chunk/MainChunk.java)
- [src/main/java/com/reandroid/arsc/chunk/xml/AndroidManifestBlock.java](src/main/java/com/reandroid/arsc/chunk/xml/AndroidManifestBlock.java)
- [src/main/java/com/reandroid/arsc/chunk/xml/BaseXmlChunk.java](src/main/java/com/reandroid/arsc/chunk/xml/BaseXmlChunk.java)
- [src/main/java/com/reandroid/arsc/chunk/xml/ResXmlAttribute.java](src/main/java/com/reandroid/arsc/chunk/xml/ResXmlAttribute.java)
- [src/main/java/com/reandroid/arsc/chunk/xml/ResXmlAttributeArray.java](src/main/java/com/reandroid/arsc/chunk/xml/ResXmlAttributeArray.java)
- [src/main/java/com/reandroid/arsc/chunk/xml/ResXmlAttributePosition.java](src/main/java/com/reandroid/arsc/chunk/xml/ResXmlAttributePosition.java)
- [src/main/java/com/reandroid/arsc/chunk/xml/ResXmlDocument.java](src/main/java/com/reandroid/arsc/chunk/xml/ResXmlDocument.java)
- [src/main/java/com/reandroid/arsc/chunk/xml/ResXmlDocumentChunk.java](src/main/java/com/reandroid/arsc/chunk/xml/ResXmlDocumentChunk.java)
- [src/main/java/com/reandroid/arsc/chunk/xml/ResXmlDocumentOrElement.java](src/main/java/com/reandroid/arsc/chunk/xml/ResXmlDocumentOrElement.java)
- [src/main/java/com/reandroid/arsc/chunk/xml/ResXmlElement.java](src/main/java/com/reandroid/arsc/chunk/xml/ResXmlElement.java)
- [src/main/java/com/reandroid/arsc/chunk/xml/ResXmlElementApi.java](src/main/java/com/reandroid/arsc/chunk/xml/ResXmlElementApi.java)
- [src/main/java/com/reandroid/arsc/chunk/xml/ResXmlEndNamespace.java](src/main/java/com/reandroid/arsc/chunk/xml/ResXmlEndNamespace.java)
- [src/main/java/com/reandroid/arsc/chunk/xml/ResXmlNamespaceChunk.java](src/main/java/com/reandroid/arsc/chunk/xml/ResXmlNamespaceChunk.java)
- [src/main/java/com/reandroid/arsc/chunk/xml/ResXmlNode.java](src/main/java/com/reandroid/arsc/chunk/xml/ResXmlNode.java)
- [src/main/java/com/reandroid/arsc/chunk/xml/ResXmlNodeTree.java](src/main/java/com/reandroid/arsc/chunk/xml/ResXmlNodeTree.java)
- [src/main/java/com/reandroid/arsc/chunk/xml/ResXmlPullParser.java](src/main/java/com/reandroid/arsc/chunk/xml/ResXmlPullParser.java)
- [src/main/java/com/reandroid/arsc/chunk/xml/ResXmlStartElement.java](src/main/java/com/reandroid/arsc/chunk/xml/ResXmlStartElement.java)
- [src/main/java/com/reandroid/arsc/chunk/xml/ResXmlStartNamespace.java](src/main/java/com/reandroid/arsc/chunk/xml/ResXmlStartNamespace.java)
- [src/main/java/com/reandroid/arsc/chunk/xml/ResXmlStartNamespaceList.java](src/main/java/com/reandroid/arsc/chunk/xml/ResXmlStartNamespaceList.java)
- [src/main/java/com/reandroid/arsc/chunk/xml/ResXmlTextChunk.java](src/main/java/com/reandroid/arsc/chunk/xml/ResXmlTextChunk.java)
- [src/main/java/com/reandroid/arsc/chunk/xml/ResXmlTextNode.java](src/main/java/com/reandroid/arsc/chunk/xml/ResXmlTextNode.java)
- [src/main/java/com/reandroid/arsc/chunk/xml/UnexpectedResXmlNode.java](src/main/java/com/reandroid/arsc/chunk/xml/UnexpectedResXmlNode.java)
- [src/main/java/com/reandroid/arsc/chunk/xml/UnknownResXmlNode.java](src/main/java/com/reandroid/arsc/chunk/xml/UnknownResXmlNode.java)
- [src/main/java/com/reandroid/arsc/value/ValueItem.java](src/main/java/com/reandroid/arsc/value/ValueItem.java)

</details>



This page documents the XML processing system in ARSCLib, focusing on how XML elements and attributes (`ResXmlElement`, `ResXmlAttribute`, and `ResXmlNode` trees), namespaces, and underlying chunk internals are represented, manipulated, and serialized in binary Android resource files. For information about the Android Manifest specifically, see [Android Manifest](#4.1).

## Overview

ARSCLib provides a comprehensive set of classes for working with binary XML files in Android applications. The system allows for reading, modifying, and writing XML elements and attributes while preserving their binary format, chunk metadata, and resource references.

```mermaid
graph TD
    subgraph "NaturalLanguageSpace:XML_Element_Hierarchy"
        Document["ResXmlDocument"] --> Element["ResXmlElement"]
        Element --> ChildElement["ResXmlElement (Child)"]
        Element --> TextNode["ResXmlTextNode"]
    end
    
    subgraph "CodeEntitySpace:Chunk_Internals"
        Element --> StartElement["ResXmlStartElement"]
        Element --> AttributeArray["ResXmlAttributeArray"]
        AttributeArray --> Attr1["ResXmlAttribute"]
        AttributeArray --> Attr2["ResXmlAttribute"]
        StartElement --> NamespaceList["ResXmlStartNamespaceList"]
        NamespaceList --> NS["ResXmlStartNamespace"]
    end
    
    subgraph "StringPoolSpace:References"
        StringPool["ResXmlStringPool"] --> StringItem["ResXmlString"]
        Attr1 -.-> StringItem
        StartElement -.-> StringItem
    end
```
Sources: [src/main/java/com/reandroid/arsc/chunk/xml/ResXmlElement.java:40-197](), [src/main/java/com/reandroid/arsc/chunk/xml/ResXmlDocument.java:33-178](), [src/main/java/com/reandroid/arsc/chunk/xml/ResXmlAttribute.java:51-191]()

## Core Classes

### ResXmlElement and Node Architecture

`ResXmlElement` is the central class for representing XML elements in binary Android resources. It extends `ResXmlDocumentOrElement` and implements the `Element<ResXmlNode>` interface (`[src/main/java/com/reandroid/arsc/chunk/xml/ResXmlElement.java:40-40]()`).

Key architectural responsibilities:
- Manages element names (`[src/main/java/com/reandroid/arsc/chunk/xml/ResXmlElement.java:46-56]()`) and tag namespaces (`[src/main/java/com/reandroid/arsc/chunk/xml/ResXmlElement.java:66-81]`).
- Encapsulates attribute collections via `ResXmlAttributeArray` [src/main/java/com/reandroid/arsc/chunk/xml/ResXmlStartElement.java:41-41]().
- Maintains node lists through `ResXmlNodeTree` [src/main/java/com/reandroid/arsc/chunk/xml/ResXmlNodeTree.java:35-152]().

```mermaid
classDiagram
    class Block {
        <<Base>>
    }
    Block <|-- WrappedBlock
    WrappedBlock <|-- ResXmlNode
    ResXmlNode <|-- ResXmlNodeTree
    ResXmlNodeTree <|-- ResXmlDocumentOrElement
    ResXmlDocumentOrElement <|-- ResXmlElement
    ResXmlDocumentOrElement <|-- ResXmlDocument
    ResXmlNode <|-- ResXmlTextNode

    class ResXmlElement {
        +getName(): String
        +setName(String): void
        +getNamespace(): ResXmlNamespace
        +getAttributeCount(): int
        +getAttributeAt(int): ResXmlAttribute
        +getAttributes(): Iterator<ResXmlAttribute>
    }

    class ResXmlNodeTree {
        +get(int): ResXmlNode
        +add(ResXmlNode): boolean
        +remove(ResXmlNode): boolean
        +recursive(): Iterator<ResXmlNode>
    }
```
Sources: [src/main/java/com/reandroid/arsc/chunk/xml/ResXmlElement.java:40-197](), [src/main/java/com/reandroid/arsc/chunk/xml/ResXmlNode.java:36-201](), [src/main/java/com/reandroid/arsc/chunk/xml/ResXmlNodeTree.java:35-152]()

### ResXmlAttribute

`ResXmlAttribute` represents XML attributes in binary Android resources. It inherits from `AttributeValue` and implements `Attribute` and `Comparable<ResXmlAttribute>` (`[src/main/java/com/reandroid/arsc/chunk/xml/ResXmlAttribute.java:51-52]()`).

Key capabilities:
- Manages reference pointers (`mNSReference`, `mNameReference`, `mNameIdReference`, `mValueStringReference`) (`[src/main/java/com/reandroid/arsc/chunk/xml/ResXmlAttribute.java:54-57]()`).
- Resolves attribute names and resource entries (`[src/main/java/com/reandroid/arsc/chunk/xml/ResXmlAttribute.java:88-116]()`).
- Handles data encoding/decoding and namespace synchronization (`[src/main/java/com/reandroid/arsc/chunk/xml/ResXmlAttribute.java:71-87]()`).

Sources: [src/main/java/com/reandroid/arsc/chunk/xml/ResXmlAttribute.java:51-191](), [src/main/java/com/reandroid/arsc/value/ValueItem.java:46-207]()

## Working with Elements and Navigation

### Creating and Modifying Elements

Elements can be created inside documents or nested within other elements using document or node tree builders (`[src/main/java/com/reandroid/arsc/chunk/xml/ResXmlDocument.java:136-172]()`).

```java
// Create a new element in a document
ResXmlDocument document = new ResXmlDocument();
ResXmlElement rootElement = document.getOrCreateElement("manifest");

// Create a child element via path or factory
ResXmlElement childElement = rootElement.newElement("application");
```
Sources: [src/main/java/com/reandroid/arsc/chunk/xml/ResXmlDocument.java:136-172](), [src/main/java/com/reandroid/arsc/chunk/xml/ResXmlElement.java:40-94]()

### Tree Navigation

The hierarchical structure of `ResXmlNodeTree` permits recursive node queries, iterator filtering, and depth traversal (`[src/main/java/com/reandroid/arsc/chunk/xml/ResXmlNodeTree.java:57-78]()`).

```java
// Recursively search nodes
Iterator<ResXmlElement> activities = nodeTree.recursive(ResXmlElement.class, 
    element -> element.equalsName("activity"));
```
Sources: [src/main/java/com/reandroid/arsc/chunk/xml/ResXmlNodeTree.java:35-152](), [src/main/java/com/reandroid/arsc/chunk/xml/ResXmlNode.java:36-201]()

## Working with Attributes

### Managing Attributes

Attributes are stored within `ResXmlStartElement` chunk structures and manipulated via array operations (`[src/main/java/com/reandroid/arsc/chunk/xml/ResXmlStartElement.java:41-116]()`).

```java
// Create or update attribute with name and resource ID
ResXmlAttribute versionAttr = element.getOrCreateAttribute("versionCode", 0x0101021b);
versionAttr.setValueAsString("1");
```
Sources: [src/main/java/com/reandroid/arsc/chunk/xml/ResXmlAttribute.java:51-191](), [src/main/java/com/reandroid/arsc/chunk/xml/ResXmlStartElement.java:29-127]()

### Attribute Value Types

Attributes store values mapped to `ValueType` enumerations (`[src/main/java/com/reandroid/arsc/value/ValueItem.java:139-141]()`). Common types include `STRING`, `REFERENCE`, `BOOLEAN`, `INTEGER`, and `FLOAT`.

Sources: [src/main/java/com/reandroid/arsc/chunk/xml/ResXmlAttribute.java:51-191](), [src/main/java/com/reandroid/arsc/value/ValueItem.java:139-169]()

## Namespaces

Namespaces are anchored by `ResXmlStartNamespace` and `ResXmlEndNamespace` chunks, tracked via `ResXmlStartNamespaceList` (`[src/main/java/com/reandroid/arsc/chunk/xml/ResXmlStartNamespace.java:29-41]()`).

```java
// Bind namespace to element
ResXmlNamespace ns = element.getOrCreateNamespace("http://schemas.android.com/apk/res/android", "android");
```
Sources: [src/main/java/com/reandroid/arsc/chunk/xml/ResXmlStartNamespace.java:29-73](), [src/main/java/com/reandroid/arsc/chunk/xml/BaseXmlChunk.java:28-41]()

## Text Nodes

Text and comment content are encapsulated by `ResXmlTextNode` extending `ResXmlNode` (`[src/main/java/com/reandroid/arsc/chunk/xml/ResXmlTextNode.java:36-42]()`). It manages string text blocks, line numbers, and indentation rules (`[src/main/java/com/reandroid/arsc/chunk/xml/ResXmlTextNode.java:56-75]()`).

Sources: [src/main/java/com/reandroid/arsc/chunk/xml/ResXmlTextNode.java:36-132]()

## Pull Parsers and Event Parsing

Binary XML structures can be exposed via standard parsing APIs using `ResXmlPullParser` which wraps event streams (`[src/main/java/com/reandroid/arsc/chunk/xml/ResXmlPullParser.java:32-40]()`).

Sources: [src/main/java/com/reandroid/arsc/chunk/xml/ResXmlPullParser.java:32-52]()

---

# Page: Pull Parsers and Serializers

# Pull Parsers and Serializers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/main/java/com/reandroid/apk/xmlencoder/EncodeException.java](src/main/java/com/reandroid/apk/xmlencoder/EncodeException.java)
- [src/main/java/com/reandroid/arsc/chunk/PolicyFlag.java](src/main/java/com/reandroid/arsc/chunk/PolicyFlag.java)
- [src/main/java/com/reandroid/arsc/chunk/PolicyItem.java](src/main/java/com/reandroid/arsc/chunk/PolicyItem.java)
- [src/main/java/com/reandroid/arsc/chunk/xml/ResXmlEvent.java](src/main/java/com/reandroid/arsc/chunk/xml/ResXmlEvent.java)
- [src/main/java/com/reandroid/arsc/chunk/xml/ResXmlEventParser.java](src/main/java/com/reandroid/arsc/chunk/xml/ResXmlEventParser.java)
- [src/main/java/com/reandroid/arsc/chunk/xml/ResXmlNamespace.java](src/main/java/com/reandroid/arsc/chunk/xml/ResXmlNamespace.java)
- [src/main/java/com/reandroid/arsc/chunk/xml/ResXmlPullSerializer.java](src/main/java/com/reandroid/arsc/chunk/xml/ResXmlPullSerializer.java)
- [src/main/java/com/reandroid/arsc/coder/XmlSanitizer.java](src/main/java/com/reandroid/arsc/coder/XmlSanitizer.java)
- [src/main/java/com/reandroid/arsc/coder/xml/XmlEncodeException.java](src/main/java/com/reandroid/arsc/coder/xml/XmlEncodeException.java)
- [src/main/java/com/reandroid/identifiers/PackageIdentifier.java](src/main/java/com/reandroid/identifiers/PackageIdentifier.java)
- [src/main/java/com/reandroid/xml/CloseableSerializer.java](src/main/java/com/reandroid/xml/CloseableSerializer.java)
- [src/main/java/com/reandroid/xml/XMLFactory.java](src/main/java/com/reandroid/xml/XMLFactory.java)
- [src/main/java/com/reandroid/xml/XMLUtil.java](src/main/java/com/reandroid/xml/XMLUtil.java)
- [src/main/java/com/reandroid/xml/XmlIndentingSerializer.java](src/main/java/com/reandroid/xml/XmlIndentingSerializer.java)
- [src/main/java/com/reandroid/xml/XmlParserToSerializer.java](src/main/java/com/reandroid/xml/XmlParserToSerializer.java)
- [src/main/java/com/reandroid/xml/XmlSerializerWrapper.java](src/main/java/com/reandroid/xml/XmlSerializerWrapper.java)
- [src/main/java/com/reandroid/xml/base/Node.java](src/main/java/com/reandroid/xml/base/Node.java)
- [src/main/java/com/reandroid/xml/base/XmlSerializable.java](src/main/java/com/reandroid/xml/base/XmlSerializable.java)
- [src/main/java/com/reandroid/xml/kxml2/KXmlParser.java](src/main/java/com/reandroid/xml/kxml2/KXmlParser.java)
- [src/main/java/com/reandroid/xml/kxml2/KXmlSerializer.java](src/main/java/com/reandroid/xml/kxml2/KXmlSerializer.java)

</details>



## Purpose and Scope

Section 4.3 details the XML pull parsing and serialization infrastructure within ARSCLib. This subsystem provides bridge components to traverse binary compiled Android resource XML structures (`ResXmlDocument`, `ResXmlElement`) via standard `XmlPullParser` and `XmlSerializer` interfaces, alongside generic text-based kxml2 parsers, parsing-to-serialization pipeline orchestrators (`XmlParserToSerializer`), and specialized text/attribute sanitizers (`XmlSanitizer`, `XMLUtil`).

---

## 1. Pull Parsers and Event Parsing

ARSCLib implements the standard `XmlPullParser` interface across binary resource XML representations and standard text XML files. The binary parser (`ResXmlEventParser`) consumes an iterator of `ResXmlEvent` objects generated by binary chunk traversal, while `KXmlParser` handles text-based parsing.

```mermaid
graph TD
    A["XML Factory (XMLFactory)"] -->|"newPullParser(InputStream)"| B["CloseableParser"]
    A -->|"newPullParser(File)"| B
    C["ResXmlDocument"] -->|"iterator()"| D["ResXmlEventParser"]
    D -->|"implements XmlPullParser"| E["Event Navigation & Attributes"]
    F["KXmlParser"] -->|"implements XmlPullParser"| G["Text XML Parsing"]

    classDef default stroke:#000,fill:none;
```
*Sources: `[src/main/java/com/reandroid/xml/XMLFactory.java:34-68]()`, `[src/main/java/com/reandroid/arsc/chunk/xml/ResXmlEventParser.java:30-47]`, `[src/main/java/com/reandroid/xml/kxml2/KXmlParser.java:35-43]()`*

* **`ResXmlEventParser`**: Defined in `[src/main/java/com/reandroid/arsc/chunk/xml/ResXmlEventParser.java:30-47]()`, this class wraps an iterator of `ResXmlEvent` items, exposing methods like `getCurrentElement()` `[src/main/java/com/reandroid/arsc/chunk/xml/ResXmlEventParser.java:79-85]()`, `getDocument()` `[src/main/java/com/reandroid/arsc/chunk/xml/ResXmlEventParser.java:86-104]()`, and attribute lookups supporting namespace tracking.
* **`KXmlParser`**: Defined in `[src/main/java/com/reandroid/xml/kxml2/KXmlParser.java:35-43]()`, this is a high-performance XML pull parser supporting relaxed DTD modes and custom entity maps.
* **`XMLFactory`**: Defined in `[src/main/java/com/reandroid/xml/XMLFactory.java:34-68]()`, serves as the entry point for instantiating pull parsers from files, input streams, readers, or strings with namespace processing enabled by default.

Sources: `[src/main/java/com/reandroid/xml/XMLFactory.java:34-68]()`, `[src/main/java/com/reandroid/arsc/chunk/xml/ResXmlEventParser.java:30-47]()`, `[src/main/java/com/reandroid/xml/kxml2/KXmlParser.java:35-43]()`

---

## 2. Pull Serializers and Builders

Serializers transform event streams or programmatic calls into serialized byte streams or document object trees.

```mermaid
graph TD
    H["XML Factory (XMLFactory)"] -->|"newSerializer(Writer)"| I["CloseableSerializer"]
    J["ResXmlPullSerializer"] -->|"implements XmlSerializer"| K["Builds ResXmlDocument"]
    L["KXmlSerializer"] -->|"implements XmlSerializer"| M["Writes Plain Text XML with Indentation"]

    classDef default stroke:#000,fill:none;
```
*Sources: `[src/main/java/com/reandroid/xml/XMLFactory.java:70-96]()`, `[src/main/java/com/reandroid/arsc/chunk/xml/ResXmlPullSerializer.java:27-44]()`, `[src/main/java/com/reandroid/xml/kxml2/KXmlSerializer.java:28-48]()`*

* **`ResXmlPullSerializer`**: Defined in `[src/main/java/com/reandroid/arsc/chunk/xml/ResXmlPullSerializer.java:27-44]()`, implements `XmlSerializer` to dynamically construct a `ResXmlDocument` tree structure through parser-like event calls (`startTag`, `attribute`, `text`, `endTag`).
* **`KXmlSerializer`**: Defined in `[src/main/java/com/reandroid/xml/kxml2/KXmlSerializer.java:28-48]()`, handles formatting and writing text XML streams with customizable attribute indentation (`[src/main/java/com/reandroid/xml/kxml2/KXmlSerializer.java:51-56]()`).
* **`XMLFactory`**: Provides `newSerializer()` methods `[src/main/java/com/reandroid/xml/XMLFactory.java:70-96]()` to wrap output streams and writers in closeable serializer layers.

Sources: `[src/main/java/com/reandroid/xml/XMLFactory.java:70-96]()`, `[src/main/java/com/reandroid/arsc/chunk/xml/ResXmlPullSerializer.java:27-44]()`, `[src/main/java/com/reandroid/xml/kxml2/KXmlSerializer.java:28-48]()`

---

## 3. Bridging Parsers to Serializers

The `XmlParserToSerializer` class handles streaming data between any `XmlPullParser` and any `XmlSerializer`.

```mermaid
graph TD
    N["XmlParserToSerializer"] -->|"reads via nextToken()"| O["XmlPullParser"]
    N -->|"writes via serializer methods"| P["XmlSerializer"]
    N -->|"enables feature"| Q["FEATURE_PROCESS_NAMESPACES"]
    N -->|"enables feature"| R["FEATURE_REPORT_NAMESPACE_ATTRIBUTES"]

    classDef default stroke:#000,fill:none;
```
*Sources: `[src/main/java/com/reandroid/xml/XmlParserToSerializer.java:26-41]()`*

* **Constructor & Setup**: Initialized with a parser and serializer, `XmlParserToSerializer` configures namespace processing and report namespace attributes flags `[src/main/java/com/reandroid/xml/XmlParserToSerializer.java:35-41]()`.
* **Streaming Execution**: The `write()` method `[src/main/java/com/reandroid/xml/XmlParserToSerializer.java:55-70]()` iterates through tokens using `parser.nextToken()` and routes each event (Start Document, Start Tag, Text, End Tag, etc.) to the underlying serializer via private handlers like `onStartTag()` `[src/main/java/com/reandroid/xml/XmlParserToSerializer.java:128-153]()` and `onText()` `[src/main/java/com/reandroid/xml/XmlParserToSerializer.java:154-156]()`.

Sources: `[src/main/java/com/reandroid/xml/XmlParserToSerializer.java:26-181]()`

---

## 4. Sanitizers and XML Utilities

XML parsing and encoding require robust handling of special characters, entity references, and attribute value quoting.

* **`XmlSanitizer`**: Located in `[src/main/java/com/reandroid/arsc/coder/XmlSanitizer.java:18-24]()`, provides utilities for quoting whitespaces `[src/main/java/com/reandroid/arsc/coder/XmlSanitizer.java:53-58]()`, unquoting whitespaces `[src/main/java/com/reandroid/arsc/coder/XmlSanitizer.java:59-64]`, escaping special characters (`@`, `?`, `#`) `[src/main/java/com/reandroid/arsc/coder/XmlSanitizer.java:35-40]()`, and decoding values.
* **`XMLUtil`**: Located in `[src/main/java/com/reandroid/xml/XMLUtil.java:28-39]()`, contains helper methods for expecting specific parser events (`expectEvent`) `[src/main/java/com/reandroid/xml/XMLUtil.java:33-39]()`, decoding entity references (`decodeEntityRef`) `[src/main/java/com/reandroid/xml/XMLUtil.java:40-67]()`, splitting qualified tag/attribute names (`splitName`, `splitPrefix`) `[src/main/java/com/reandroid/xml/XMLUtil.java:69-93]()`, and escaping XML reserved characters (`escapeXmlChars`) `[src/main/java/com/reandroid/xml/XMLUtil.java:119-157]()`.

| Utility Class | Key Function | Description |
| --- | --- | --- |
| `XmlSanitizer` | `escapeQuote(String)` | Applies whitespace quoting and special character escaping. |
| `XmlSanitizer` | `unEscapeUnQuote(String)` | Reverses escaping and removes enclosing quotes. |
| `XMLUtil` | `decodeEntityRef(String)` | Decodes standard entities (`lt`, `gt`, `amp`, `quote`, `apos`) and numeric character references. |
| `XMLUtil` | `escapeXmlChars(String, boolean)` | Replaces `<`, `>`, `&`, and quotes with proper XML entity references. |

Sources: `[src/main/java/com/reandroid/arsc/coder/XmlSanitizer.java:18-64]`, `[src/main/java/com/reandroid/xml/XMLUtil.java:28-157]()`

---

# Page: Generic XML DOM, Styles and XMLPath

# Generic XML DOM, Styles and XMLPath

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/main/java/com/reandroid/xml/DocumentSerializer.java](src/main/java/com/reandroid/xml/DocumentSerializer.java)
- [src/main/java/com/reandroid/xml/Span.java](src/main/java/com/reandroid/xml/Span.java)
- [src/main/java/com/reandroid/xml/SpanAttributesDecoder.java](src/main/java/com/reandroid/xml/SpanAttributesDecoder.java)
- [src/main/java/com/reandroid/xml/SpanAttributesEncoder.java](src/main/java/com/reandroid/xml/SpanAttributesEncoder.java)
- [src/main/java/com/reandroid/xml/StyleDocument.java](src/main/java/com/reandroid/xml/StyleDocument.java)
- [src/main/java/com/reandroid/xml/StyleElement.java](src/main/java/com/reandroid/xml/StyleElement.java)
- [src/main/java/com/reandroid/xml/StyleText.java](src/main/java/com/reandroid/xml/StyleText.java)
- [src/main/java/com/reandroid/xml/XMLAttribute.java](src/main/java/com/reandroid/xml/XMLAttribute.java)
- [src/main/java/com/reandroid/xml/XMLCDSect.java](src/main/java/com/reandroid/xml/XMLCDSect.java)
- [src/main/java/com/reandroid/xml/XMLComment.java](src/main/java/com/reandroid/xml/XMLComment.java)
- [src/main/java/com/reandroid/xml/XMLDocType.java](src/main/java/com/reandroid/xml/XMLDocType.java)
- [src/main/java/com/reandroid/xml/XMLDocument.java](src/main/java/com/reandroid/xml/XMLDocument.java)
- [src/main/java/com/reandroid/xml/XMLElement.java](src/main/java/com/reandroid/xml/XMLElement.java)
- [src/main/java/com/reandroid/xml/XMLNode.java](src/main/java/com/reandroid/xml/XMLNode.java)
- [src/main/java/com/reandroid/xml/XMLNodeTree.java](src/main/java/com/reandroid/xml/XMLNodeTree.java)
- [src/main/java/com/reandroid/xml/XMLPath.java](src/main/java/com/reandroid/xml/XMLPath.java)
- [src/main/java/com/reandroid/xml/XMLProcessingInstruction.java](src/main/java/com/reandroid/xml/XMLProcessingInstruction.java)
- [src/main/java/com/reandroid/xml/XMLText.java](src/main/java/com/reandroid/xml/XMLText.java)
- [src/main/java/com/reandroid/xml/base/Attribute.java](src/main/java/com/reandroid/xml/base/Attribute.java)
- [src/test/java/com/reandroid/xml/SpanAttributesDecoderTest.java](src/test/java/com/reandroid/xml/SpanAttributesDecoderTest.java)
- [src/test/java/com/reandroid/xml/XMLDocumentTest.java](src/test/java/com/reandroid/xml/XMLDocumentTest.java)
- [src/test/java/com/reandroid/xml/XMLPathTest.java](src/test/java/com/reandroid/xml/XMLPathTest.java)

</details>



The `com.reandroid.xml` package provides a standalone, lightweight, and efficient DOM (Document Object Model) implementation designed for parsing, manipulating, querying, and serializing general XML documents as well as styled Android text resources. Unlike the binary resource table XML parser (`ResXmlDocument`), the generic XML DOM works directly with plain-text XML structures, HTML fragments, and rich-text span documents.

---

## 1. Generic XML DOM Architecture

The generic DOM model centers around a hierarchical node tree structure. Every node inherits from `XMLNode` [src/main/java/com/reandroid/xml/XMLNode.java:27-100](), which maintains parental references, line/column tracking, and serialization hooks. 

Key core classes include:
- **`XMLNode`**: Abstract base for all tree components, providing debug text generation and base writing routines [src/main/java/com/reandroid/xml/XMLNode.java:27-100]().
- **`XMLNodeTree`**: Extends `XMLNode` to manage child collections (`ArrayCollection<XMLNode>`), supporting node addition, removal, sorting, and recursive iterators [src/main/java/com/reandroid/xml/XMLNodeTree.java:29-209]().
- **`XMLDocument`**: Represents an entire XML file or stream, owning an `XMLDocDeclaration` and the root `XMLElement` [src/main/java/com/reandroid/xml/XMLDocument.java:27-148]().
- **`XMLElement`**: Represents XML tags, handling local/qualified names, namespaces (`XMLNamespace`), child nodes, and attributes (`XMLAttribute`) [src/main/java/com/reandroid/xml/XMLElement.java:37-207]().
- **`XMLAttribute`**: Represents key-value pairs assigned to elements, supporting namespace resolution and value escaping [src/main/java/com/reandroid/xml/XMLAttribute.java:26-208]().
- **`XMLComment`**: Represents XML comment nodes `<!-- ... -->` [src/main/java/com/reandroid/xml/XMLComment.java:25-72]().

### DOM Node Hierarchy Diagram

```mermaid
graph TD
    XMLDoc["XMLDocument (XMLDocument.java)"] --> XMLDec["XMLDocDeclaration"]
    XMLDoc --> RootElem["XMLElement (XMLElement.java)"]
    RootElem --> Attr["XMLAttribute (XMLAttribute.java)"]
    RootElem --> ChildElem["XMLElement (XMLElement.java)"]
    RootElem --> ChildText["XMLText"]
    RootElem --> ChildComment["XMLComment (XMLComment.java)"]
```
*Sources: `src/main/java/com/reandroid/xml/XMLDocument.java`, `src/main/java/com/reandroid/xml/XMLElement.java`, `src/main/java/com/reandroid/xml/XMLAttribute.java`, `src/main/java/com/reandroid/xml/XMLComment.java`, `src/main/java/com/reandroid/xml/XMLNode.java`*

---

## 2. Styled Text and Spans (`StyleDocument`)

Android resource values frequently incorporate HTML-like formatting tags (e.g., `<b>`, `<i>`, `<font color="...">`) inside plain string values to represent spanned text. ARSCLib handles these via the `StyleDocument` and `StyleElement` infrastructure.

- **`StyleDocument`**: Subclasses `XMLDocument` to parse markup strings wrapped in pseudo-tags, exposing iterators for text spans (`getSpans()`) and raw styled texts (`getStyleTexts()`) [src/main/java/com/reandroid/xml/StyleDocument.java:28-176]().
- **`StyleElement`**: Implements the `Span` interface, tracking character index bounds (`getFirstChar()`, `getLastChar()`) and span ordering (`getSpanOrder()`) relative to the root node text length [src/main/java/com/reandroid/xml/StyleElement.java:28-213]().
- **`StyleText`**: Represents text segments within a styled document structure, handling character-level appending and escaped rendering.

```java
// Example usage pattern for parsing styled strings
StyleDocument styleDoc = StyleDocument.create("<b>Bold</b> and <i>Italic</i> text");
Iterator<StyleElement> spans = styleDoc.getSpans();
```

*Sources: `src/main/java/com/reandroid/xml/StyleDocument.java`, `src/main/java/com/reandroid/xml/StyleElement.java`*

---

## 3. XMLPath Query Syntax and Engine

`XMLPath` provides an XPath-like query language optimized for navigating `XMLDocument` or `ResXmlDocument` trees [src/main/java/com/reandroid/xml/XMLPath.java:38-190](). It implements `Predicate<NamedNode>` and allows compiling string paths into traversable query objects [src/test/java/com/reandroid/xml/XMLPathTest.java:55-56]().

### Syntax Rules and Features
- **Absolute / Relative Steps**: `/manifest/application` selects matching child elements.
- **Attributes**: Semicolon syntax denotes attributes (e.g., `/manifest/application/activity;name`) [src/test/java/com/reandroid/xml/XMLPathTest.java:81-83]().
- **Wildcards**: `*` matches any element, `**` (or `/**/`) matches arbitrary nested element depths, and `;*` matches any attribute name [src/test/java/com/reandroid/xml/XMLPathTest.java:89-96,138-139]().
- **Value Filtering**: Equals signs constrain attribute values inline (e.g., `/manifest/application/activity;name="com.test.TestActivity1"`) [src/test/java/com/reandroid/xml/XMLPathTest.java:155-156]().
- **Alternation**: The pipe symbol `|` permits matching alternative node names or query branches [src/test/java/com/reandroid/xml/XMLPathTest.java:116-118]().

### XMLPath Execution Flow

```mermaid
graph LR
    QueryStr["Query String (e.g., /manifest/application;name)"] --> Compile["XMLPath.compile(String) (XMLPath.java)"]
    Compile --> PathInstance["XMLPath instance"]
    PathInstance --> Execution["XMLPath.list(document) / findFirst(document) (XMLPath.java)"]
    Execution --> Result["Matched Node Collection / List<XMLAttribute>"]
```
*Sources: `src/main/java/com/reandroid/xml/XMLPath.java`, `src/test/java/com/reandroid/xml/XMLPathTest.java`*

---

# Page: DEX File System

# DEX File System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/main/java/com/reandroid/dex/model/DexClass.java](src/main/java/com/reandroid/dex/model/DexClass.java)
- [src/main/java/com/reandroid/dex/model/DexClassModule.java](src/main/java/com/reandroid/dex/model/DexClassModule.java)
- [src/main/java/com/reandroid/dex/model/DexClassRepository.java](src/main/java/com/reandroid/dex/model/DexClassRepository.java)
- [src/main/java/com/reandroid/dex/model/DexDirectory.java](src/main/java/com/reandroid/dex/model/DexDirectory.java)
- [src/main/java/com/reandroid/dex/model/DexField.java](src/main/java/com/reandroid/dex/model/DexField.java)
- [src/main/java/com/reandroid/dex/model/DexFile.java](src/main/java/com/reandroid/dex/model/DexFile.java)
- [src/main/java/com/reandroid/dex/model/DexFileSourceSet.java](src/main/java/com/reandroid/dex/model/DexFileSourceSet.java)
- [src/main/java/com/reandroid/dex/model/DexLayout.java](src/main/java/com/reandroid/dex/model/DexLayout.java)
- [src/main/java/com/reandroid/dex/model/DexSectionInfo.java](src/main/java/com/reandroid/dex/model/DexSectionInfo.java)
- [src/main/java/com/reandroid/dex/model/RClass.java](src/main/java/com/reandroid/dex/model/RClass.java)
- [src/main/java/com/reandroid/dex/sections/DexLayoutBlock.java](src/main/java/com/reandroid/dex/sections/DexLayoutBlock.java)

</details>



## Purpose and Scope

The DEX File System module in ARSCLib provides a complete framework for loading, navigating, modifying, refactoring, and serializing Dalvik Executable (`.dex`) files and multidex containers (`[src/main/java/com/reandroid/dex/model/DexDirectory.java:50-52]()`, `[src/main/java/com/reandroid/dex/model/DexFile.java:35-37]()`). This parent page outlines the major sub-components of DEX handling. 

```mermaid
graph TD
    subgraph "DEX Directory and Files"
        DexDirectory["DexDirectory"] -->|contains| DexFile["DexFile"]
        DexFile -->|managed by| DexFileSourceSet["DexFileSourceSet"]
        DexFile -->|uses| DexLayout["DexLayout"]
    end

    subgraph "Layout and Sections"
        DexLayout -->|wraps| DexLayoutBlock["DexLayoutBlock"]
        DexLayoutBlock -->|tracks via| DexSectionInfo["DexSectionInfo"]
    end

    Sources: [src/main/java/com/reandroid/dex/model/DexDirectory.java:50-52](), [src/main/java/com/reandroid/dex/model/DexFile.java:35-37](), [src/main/java/com/reandroid/dex/model/DexLayout.java:39-41](), [src/main/java/com/reandroid/dex/sections/DexLayoutBlock.java:40-42](), [src/main/java/com/reandroid/dex/model/DexFileSourceSet.java:31-33](), [src/main/java/com/reandroid/dex/model/DexSectionInfo.java:23-25]()
```

---

## 5.1. DEX Class Model

The DEX class model forms the primary object graph for navigating classes, methods, and fields within DEX layouts (`[src/main/java/com/reandroid/dex/model/DexClass.java:55-56]()`, `[src/main/java/com/reandroid/dex/model/DexField.java:29-31]()`). Repositories provide unified search capabilities across multi-file structures (`[src/main/java/com/reandroid/dex/model/DexClassRepository.java:54-54]()`).

For complete details on the class hierarchy, methods, fields, and repository queries, see [DEX Class Model](#5.1).

```mermaid
graph TD
    subgraph "Repository and Modules"
        DexClassRepository["DexClassRepository"] -->|implemented by| DexDirectory["DexDirectory"]
        DexClassRepository -->|implemented by| DexFile["DexFile"]
        DexClassRepository -->|implemented by| DexLayout["DexLayout"]
        DexClassModule["DexClassModule"] -->|implemented by| DexLayout["DexLayout"]
    end

    subgraph "Program Elements"
        DexClass["DexClass"] -->|owns| DexMethod["DexMethod"]
        DexClass -->|owns| DexField["DexField"]
    end

    Sources: [src/main/java/com/reandroid/dex/model/DexClass.java:55-56](), [src/main/java/com/reandroid/dex/model/DexDirectory.java:50-52](), [src/main/java/com/reandroid/dex/model/DexFile.java:35-37](), [src/main/java/com/reandroid/dex/model/DexLayout.java:39-41](), [src/main/java/com/reandroid/dex/model/DexClassRepository.java:54-54](), [src/main/java/com/reandroid/dex/model/DexClassModule.java:17-17](), [src/main/java/com/reandroid/dex/model/DexField.java:29-31]()
```

Sources: [src/main/java/com/reandroid/dex/model/DexClass.java:55-56](), [src/main/java/com/reandroid/dex/model/DexDirectory.java:50-52](), [src/main/java/com/reandroid/dex/model/DexFile.java:35-37](), [src/main/java/com/reandroid/dex/model/DexLayout.java:39-41](), [src/main/java/com/reandroid/dex/model/DexClassRepository.java:54-54](), [src/main/java/com/reandroid/dex/model/DexClassModule.java:17-17](), [src/main/java/com/reandroid/dex/model/DexField.java:29-31]()

---

## 5.2. DEX File Structure

DEX files are organized into structured container blocks, fixed headers, section lists, map lists, and ID/data sections (`[src/main/java/com/reandroid/dex/sections/DexLayoutBlock.java:40-42]()`). Merging capabilities allow combining multiple files or extracting specific sections.

For details on header fields, map items, keys, references, and annotations, see [DEX File Structure](#5.2).

Sources: [src/main/java/com/reandroid/dex/sections/DexLayoutBlock.java:40-42]()

---

## 5.3. Bytecode and Instructions

Dalvik instructions are represented through an instruction hierarchy paired with opcodes, payload blocks (such as switch and array data), and exception handling try-catch blocks.

For instruction structure, registers, and opcode parsing details, see [Bytecode and Instructions](#5.3).

Sources: [src/main/java/com/reandroid/dex/model/DexClass.java:65-84]()

---

## 5.4. Smali Integration

ARSCLib supports bidirectional conversion between DEX bytecode structures and Smali text files using `SmaliReader` and `SmaliWriter`, along with comment formatting and file naming handlers.

For details on reading and writing Smali text representations, see [Smali Integration](#5.4).

Sources: [src/main/java/com/reandroid/dex/model/DexClass.java:33-36]()

---

## 5.5. DEX Refactoring

Refactoring tools enable bulk renaming of types, methods, and fields across files, managing dependency updates and reference consistency via rename batches and factories.

For renaming strategies and reference updates, see [DEX Refactoring](#5.5).

Sources: [src/main/java/com/reandroid/dex/model/DexClass.java:85-87]()

---

## 5.6. R Classes and Dex Profiles

The library provides specialized models like `RClass` to bridge resource tables with compiled DEX classes (`[src/main/java/com/reandroid/dex/model/RClass.java:43-44]()`), alongside support for ART profile (`dexopt`) files.

For details on resource ID generation classes and profile handling, see [R Classes and Dex Profiles](#5.6).

Sources: [src/main/java/com/reandroid/dex/model/RClass.java:43-44]()

---

# Page: DEX Class Model

# DEX Class Model

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/main/java/com/reandroid/dex/common/IdDefinition.java](src/main/java/com/reandroid/dex/common/IdDefinition.java)
- [src/main/java/com/reandroid/dex/data/CodeItem.java](src/main/java/com/reandroid/dex/data/CodeItem.java)
- [src/main/java/com/reandroid/dex/data/Def.java](src/main/java/com/reandroid/dex/data/Def.java)
- [src/main/java/com/reandroid/dex/data/FieldDef.java](src/main/java/com/reandroid/dex/data/FieldDef.java)
- [src/main/java/com/reandroid/dex/data/MethodDef.java](src/main/java/com/reandroid/dex/data/MethodDef.java)
- [src/main/java/com/reandroid/dex/id/ClassId.java](src/main/java/com/reandroid/dex/id/ClassId.java)
- [src/main/java/com/reandroid/dex/model/Dex.java](src/main/java/com/reandroid/dex/model/Dex.java)
- [src/main/java/com/reandroid/dex/model/DexClass.java](src/main/java/com/reandroid/dex/model/DexClass.java)
- [src/main/java/com/reandroid/dex/model/DexClassModule.java](src/main/java/com/reandroid/dex/model/DexClassModule.java)
- [src/main/java/com/reandroid/dex/model/DexClassRepository.java](src/main/java/com/reandroid/dex/model/DexClassRepository.java)
- [src/main/java/com/reandroid/dex/model/DexDeclaration.java](src/main/java/com/reandroid/dex/model/DexDeclaration.java)
- [src/main/java/com/reandroid/dex/model/DexDirectory.java](src/main/java/com/reandroid/dex/model/DexDirectory.java)
- [src/main/java/com/reandroid/dex/model/DexField.java](src/main/java/com/reandroid/dex/model/DexField.java)
- [src/main/java/com/reandroid/dex/model/DexFile.java](src/main/java/com/reandroid/dex/model/DexFile.java)
- [src/main/java/com/reandroid/dex/model/DexFileSourceSet.java](src/main/java/com/reandroid/dex/model/DexFileSourceSet.java)
- [src/main/java/com/reandroid/dex/model/DexLayout.java](src/main/java/com/reandroid/dex/model/DexLayout.java)
- [src/main/java/com/reandroid/dex/model/DexMethodParameter.java](src/main/java/com/reandroid/dex/model/DexMethodParameter.java)
- [src/main/java/com/reandroid/dex/model/DexSectionInfo.java](src/main/java/com/reandroid/dex/model/DexSectionInfo.java)
- [src/main/java/com/reandroid/dex/model/RClass.java](src/main/java/com/reandroid/dex/model/RClass.java)
- [src/main/java/com/reandroid/dex/program/AccessibleItem.java](src/main/java/com/reandroid/dex/program/AccessibleItem.java)
- [src/main/java/com/reandroid/dex/program/AccessibleProgram.java](src/main/java/com/reandroid/dex/program/AccessibleProgram.java)
- [src/main/java/com/reandroid/dex/program/ClassProgram.java](src/main/java/com/reandroid/dex/program/ClassProgram.java)
- [src/main/java/com/reandroid/dex/program/FieldProgram.java](src/main/java/com/reandroid/dex/program/FieldProgram.java)
- [src/main/java/com/reandroid/dex/program/MethodProgram.java](src/main/java/com/reandroid/dex/program/MethodProgram.java)
- [src/main/java/com/reandroid/dex/sections/DexLayoutBlock.java](src/main/java/com/reandroid/dex/sections/DexLayoutBlock.java)

</details>



This page documents the DEX class model in ARSCLib, which provides a high-level, object-oriented representation of classes, methods, fields, and other components found in DEX (Dalvik Executable) files. The model allows for programmatic inspection and manipulation of DEX file contents through an intuitive API, supported by `DexDirectory`, `DexFile`, and `DexLayout` repository structures.

For information about the low-level structure of DEX files, see [DEX File Structure](#5.2). For details on Smali integration, see [Bytecode and Instructions](#5.3).

## Overview

The DEX class model provides a hierarchical representation of the classes, methods, fields, and other elements defined in DEX files. It abstracts away the complexities of the underlying binary format, offering a clean API for examining and modifying DEX content.

```mermaid
classDiagram
    direction TB
    
    class "Dex" {
        <<abstract>>
        +uses(Key): boolean
        +getClassRepository(): DexClassRepository
        +removeSelf(): void
        +isRemoved(): boolean
        +append(SmaliWriter): void
    }
    
    class "DexDeclaration" {
        <<abstract>>
        +isAccessibleTo(TypeKey): boolean
        +hasAccessFlag(AccessFlag): boolean
        +getDefinition(): IdDefinition
        +getKey(): ProgramKey
        +getId(): IdItem
        +getDexClass(): DexClass
    }
    
    class "DexClass" {
        +getStaticConstructor(): DexMethod
        +getField(FieldKey): DexField
        +getMethod(MethodKey): DexMethod
        +getSuperClass(): DexClass
        +getInterfaceClasses(): Iterator~DexClass~
        +getDeclaredFields(): Iterator~DexField~
        +getDeclaredMethods(): Iterator~DexMethod~
    }
    
    class "DexMethod" {
        +getInstructions(): Iterator~DexInstruction~
        +getParameters(): Iterator~DexMethodParameter~
        +getRegistersTable(): RegistersTable
        +clearCode(): void
        +clearDebug(): void
    }
    
    class "DexField" {
        +getName(): String
        +setName(String): void
        +getStaticValue(): Key
        +setStaticValue(Key): void
    }
    
    class "DexInstruction" {
        +getAddress(): int
        +getRegister(int): int
        +getKey(): Key
        +setKey(Key): void
        +is(Opcode): boolean
        +replace(Opcode): DexInstruction
    }
    
    class "DexMethodParameter" {
        +getType(): TypeKey
        +getDebugName(): String
        +setDebugName(String): void
    }
    
    Dex <|-- DexDeclaration
    DexDeclaration <|-- DexClass
    DexDeclaration <|-- DexMethod
    DexDeclaration <|-- DexField
    Dex <|-- DexInstruction
    Dex <|-- DexMethodParameter
    DexClass "1" *-- "many" DexMethod : contains
    DexClass "1" *-- "many" DexField : contains
    DexMethod "1" *-- "many" DexInstruction : contains
    DexMethod "1" *-- "many" DexMethodParameter : contains
```

Sources: [src/main/java/com/reandroid/dex/model/Dex.java:16-39](), [src/main/java/com/reandroid/dex/model/DexDeclaration.java:16-154](), [src/main/java/com/reandroid/dex/model/DexClass.java:55-183](), [src/main/java/com/reandroid/dex/data/MethodDef.java:50-123](), [src/main/java/com/reandroid/dex/model/DexField.java:29-161](), [src/main/java/com/reandroid/dex/model/DexDeclaration.java:29-154]()

## Core Repositories and Layout Containers

The model utilizes structural managers such as `DexDirectory`, `DexFile`, and `DexLayout` to organize multiple DEX files and layouts, implementing the `DexClassRepository` interface for global queries.

```mermaid
classDiagram
    direction TB
    
    class "DexDirectory" {
        +merge(MergeOptions, DexClass): boolean
        +merge(DexDirectory): void
        +save(File): void
        +getDexClass(TypeKey): DexClass
    }
    
    class "DexFile" {
        +getContainerBlock(): DexContainerBlock
        +getLayout(int): DexLayout
        +merge(MergeOptions, DexClass): boolean
        +shrink(): int
    }
    
    class "DexLayout" {
        +getDexFile(): DexFile
        +getDexClass(TypeKey): DexClass
        +getOrCreateClass(TypeKey): DexClass
        +getExtendingClasses(TypeKey): Iterator~DexClass~
        +getImplementClasses(TypeKey): Iterator~DexClass~
    }
    
    class "DexClassRepository" {
        <<interface>>
        +getDexClass(TypeKey): DexClass
        +searchClass(TypeKey): DexClass
        +getDexClasses(Predicate): Iterator~DexClass~
        +searchExtending(TypeKey): Iterator~DexClass~
        +searchImplementations(TypeKey): Iterator~DexClass~
    }
    
    DexClassRepository <|-- DexDirectory
    DexClassRepository <|-- DexFile
    DexClassRepository <|-- DexLayout
    DexDirectory "1" *-- "many" DexFile : contains
    DexFile "1" *-- "many" DexLayout : contains
```

Sources: [src/main/java/com/reandroid/dex/model/DexDirectory.java:50-199](), [src/main/java/com/reandroid/dex/model/DexFile.java:35-207](), [src/main/java/com/reandroid/dex/model/DexLayout.java:39-183](), [src/main/java/com/reandroid/dex/model/DexClassRepository.java:54-176]()

## Core Classes

### Dex

`Dex` is the abstract base class for all DEX model elements. It provides common functionality:

- Checking if an element uses a specific key (`uses(Key)`)
- Accessing the class repository (`getClassRepository()`)
- Removing the element from its parent (`removeSelf()`)
- Checking if the element has been removed (`isRemoved()`)
- Serializing to Smali format (`append(SmaliWriter)`)

### DexDeclaration

`DexDeclaration` extends `Dex` and serves as the base class for DEX elements that have access flags and can be referenced by a key. It provides:

- Access flag checking (`hasAccessFlag(AccessFlag)`)
- Accessibility checking (`isAccessibleTo(TypeKey)`)
- Access to the underlying definition (`getDefinition()`)
- Access to the element's key (`getKey()`)
- Access to the element's ID (`getId()`)
- Access to the containing class (`getDexClass()`)

Sources: [src/main/java/com/reandroid/dex/model/Dex.java:16-39](), [src/main/java/com/reandroid/dex/model/DexDeclaration.java:29-154]()

## Class Representation

### DexClass

`DexClass` represents a Java class in the DEX file. It extends `DexDeclaration` and provides methods for:

- Accessing the class's superclass (`getSuperClass()`)
- Accessing implemented interfaces (`getInterfaceClasses()`)
- Accessing fields and methods (`getDeclaredFields()`, `getDeclaredMethods()`)
- Looking up fields and methods by key (`getField(FieldKey)`, `getMethod(MethodKey)`)
- Checking class relationships (`isInstance(TypeKey)`)
- Managing class annotations

```mermaid
classDiagram
    direction TB
    
    class "DexClass" {
        +getKey(): TypeKey
        +getSuperClassKey(): TypeKey
        +setSuperClass(TypeKey): void
        +getInterfacesKey(): TypeListKey
        +addInterface(TypeKey): void
        +removeInterface(TypeKey): void
        +getSourceFileName(): String
        +setSourceFile(String): void
        +getDeclaredFields(): Iterator~DexField~
        +getDeclaredMethods(): Iterator~DexMethod~
        +getStaticConstructor(): DexMethod
        +isInstance(TypeKey): boolean
    }
    
    class "ClassId" {
        +getName(): String
        +setName(String): void
        +getSuperClassKey(): TypeKey
        +getInterfacesKey(): TypeListKey
        +getSourceFileName(): String
        +getClassData(): ClassData
    }
    
    class "ClassData" {
        +getStaticFields(): Iterator~FieldDef~
        +getInstanceFields(): Iterator~FieldDef~
        +getDirectMethods(): Iterator~MethodDef~
        +getVirtualMethods(): Iterator~MethodDef~
    }
    
    DexClass --> ClassId : uses
    ClassId --> ClassData : contains
```

Sources: [src/main/java/com/reandroid/dex/model/DexClass.java:55-183](), [src/main/java/com/reandroid/dex/id/ClassId.java:56-188]()

Key features of `DexClass`:

1. **Class Hierarchy Navigation**:
   - `getSuperClass()`: Returns the superclass as a `DexClass`
   - `getInterfaceClasses()`: Returns an iterator of implemented interfaces
   - `isInstance(TypeKey)`: Checks if this class is an instance of the specified type

2. **Member Access**:
   - `getDeclaredFields()`: Returns all fields declared in this class
   - `getDeclaredMethods()`: Returns all methods declared in this class
   - `getField(FieldKey)`: Looks up a field by key (including inherited fields)
   - `getMethod(MethodKey)`: Looks up a method by key (including inherited methods)

3. **Class Metadata**:
   - `getSourceFileName()`: Gets the source file name
   - `setSourceFile(String)`: Sets the source file name
   - `getKey()`: Gets the class's type key

Sources: [src/main/java/com/reandroid/dex/model/DexClass.java:55-183]()

## Method Representation

### DexMethod

`DexMethod` represents a method in a DEX file. It extends `DexDeclaration` and provides:

- Access to method parameters (`getParameters()`)
- Access to method instructions (`getInstructions()`)
- Method code manipulation (`clearCode()`, `clearDebug()`)
- Register management (`getRegistersTable()`, `setLocalRegistersCount()`)

```mermaid
classDiagram
    direction TB
    
    class "DexMethod" {
        +getKey(): MethodKey
        +getName(): String
        +setName(String): void
        +getInstructions(): Iterator~DexInstruction~
        +getParameters(): Iterator~DexMethodParameter~
        +getRegistersTable(): RegistersTable
        +clearCode(): void
        +clearDebug(): void
        +isStatic(): boolean
        +isVirtual(): boolean
        +isBridge(): boolean
    }
    
    class "MethodDef" {
        +getName(): String
        +setName(String): void
        +getParametersCount(): int
        +getParameter(int): MethodParameterDef
        +getInstructions(): Iterator~Ins~
        +getCodeItem(): CodeItem
        +getDebugInfo(): DebugInfo
    }
    
    class "CodeItem" {
        +getRegistersCount(): int
        +setRegistersCount(int): void
        +getParameterRegistersCount(): int
        +setParameterRegistersCount(int): void
        +getInstructionList(): InstructionList
        +getDebugInfo(): DebugInfo
    }
    
    DexMethod --> MethodDef : uses
    MethodDef --> CodeItem : contains
```

Sources: [src/main/java/com/reandroid/dex/data/MethodDef.java:50-123](), [src/main/java/com/reandroid/dex/data/CodeItem.java:49-123]()

Key features of `DexMethod`:

1. **Method Metadata**:
   - `getName()`: Gets the method name
   - `setName(String)`: Sets the method name
   - `getKey()`: Gets the method's key (containing name, parameters, and return type)

2. **Method Parameters**:
   - `getParameters()`: Returns an iterator of method parameters
   - `hasParameter(int)`: Checks if a parameter exists at the specified index
   - `removeParameter(int)`: Removes a parameter at the specified index

3. **Method Code & Registers**:
   - `getInstructions()`: Returns an iterator of method instructions
   - `getRegistersCount()`: Returns total registers count
   - `getLocalRegistersCount()`: Gets the number of local registers

Sources: [src/main/java/com/reandroid/dex/data/MethodDef.java:50-205]()

## Field Representation

### DexField

`DexField` represents a field in a DEX file. It extends `DexDeclaration` and provides:

- Access to field name (`getName()`, `setName()`)
- Access to static field value (`getStaticValue()`, `setStaticValue()`)
- Specialized value access for integers (`getStaticIntegerValue()`)

```mermaid
classDiagram
    direction TB
    
    class "DexField" {
        +getKey(): FieldKey
        +getName(): String
        +setName(String): void
        +getStaticValue(): Key
        +setStaticValue(Key): void
        +getStaticIntegerValue(): IntegerReference
    }
    
    class "FieldDef" {
        +getKey(): FieldKey
        +getStaticValue(): Key
        +setStaticValue(Key): void
        +isInitializedInStaticConstructor(): boolean
    }
    
    DexField --> FieldDef : uses
```

Sources: [src/main/java/com/reandroid/dex/model/DexField.java:29-161](), [src/main/java/com/reandroid/dex/data/FieldDef.java:40-84]()

Key features of `DexField`:

1. **Field Metadata**:
   - `getName()`: Gets the field name
   - `setName(String)`: Sets the field name
   - `getKey()`: Gets the field's key (containing name and type)

2. **Static Field Values**:
   - `getStaticValue()`: Gets the static field value
   - `setStaticValue(Key)`: Sets the static field value
   - `getStaticIntegerValue()`: Gets the static value as an integer reference

Sources: [src/main/java/com/reandroid/dex/model/DexField.java:29-121]()

## Usage Examples

### Accessing Class Members

```java
// Get a class
DexClass dexClass = dexLayout.getDexClass(TypeKey.create("Lcom/example/MyClass;"));

// Get a method
DexMethod method = dexClass.getDeclaredMethod(MethodKey.create("Lcom/example/MyClass;->myMethod(I)V"));

// Get a field
DexField field = dexClass.getDeclaredField(FieldKey.create("Lcom/example/MyClass;->myField:I"));

// Iterate through declared methods
Iterator<DexMethod> methods = dexClass.getDeclaredMethods();
while (methods.hasNext()) {
    DexMethod m = methods.next();
    // Process method
}

// Iterate through declared fields
Iterator<DexField> fields = dexClass.getDeclaredFields();
while (fields.hasNext()) {
    DexField f = fields.next();
    // Process field
}
```

### Modifying Fields

```java
// Set static field value
DexField field = dexClass.getDeclaredField(FieldKey.create("Lcom/example/MyClass;->myField:I"));
field.setStaticValue(PrimitiveKey.of(42));

// Get static field value
Key value = field.getStaticValue();
```

Sources: [src/main/java/com/reandroid/dex/model/DexClass.java:55-183](), [src/main/java/com/reandroid/dex/model/DexField.java:29-161]()

## Relationship with Low-Level DEX Structures

The DEX class model provides a high-level API that abstracts the underlying DEX file structure. The relationship between high-level model classes and low-level structures is as follows:

| Model Class | Underlying Structure |
|-------------|----------------------|
| `DexClass` | `ClassId`, `ClassData` |
| `DexMethod` | `MethodDef`, `CodeItem` |
| `DexField` | `FieldDef` |

Sources: [src/main/java/com/reandroid/dex/model/DexClass.java:55-183](), [src/main/java/com/reandroid/dex/model/DexField.java:29-161](), [src/main/java/com/reandroid/dex/data/MethodDef.java:50-123]()

---

# Page: DEX File Structure

# DEX File Structure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/main/java/com/reandroid/dex/README.md](src/main/java/com/reandroid/dex/README.md)
- [src/main/java/com/reandroid/dex/base/BlockIntegerPair.java](src/main/java/com/reandroid/dex/base/BlockIntegerPair.java)
- [src/main/java/com/reandroid/dex/base/IndirectIntegerPair.java](src/main/java/com/reandroid/dex/base/IndirectIntegerPair.java)
- [src/main/java/com/reandroid/dex/common/SectionItem.java](src/main/java/com/reandroid/dex/common/SectionItem.java)
- [src/main/java/com/reandroid/dex/common/SectionItemContainer.java](src/main/java/com/reandroid/dex/common/SectionItemContainer.java)
- [src/main/java/com/reandroid/dex/data/StringData.java](src/main/java/com/reandroid/dex/data/StringData.java)
- [src/main/java/com/reandroid/dex/header/CountAndOffsetV41.java](src/main/java/com/reandroid/dex/header/CountAndOffsetV41.java)
- [src/main/java/com/reandroid/dex/header/DexChecksum.java](src/main/java/com/reandroid/dex/header/DexChecksum.java)
- [src/main/java/com/reandroid/dex/header/DexContainerInfo.java](src/main/java/com/reandroid/dex/header/DexContainerInfo.java)
- [src/main/java/com/reandroid/dex/header/DexHeader.java](src/main/java/com/reandroid/dex/header/DexHeader.java)
- [src/main/java/com/reandroid/dex/header/Endian.java](src/main/java/com/reandroid/dex/header/Endian.java)
- [src/main/java/com/reandroid/dex/header/HeaderPiece.java](src/main/java/com/reandroid/dex/header/HeaderPiece.java)
- [src/main/java/com/reandroid/dex/header/Magic.java](src/main/java/com/reandroid/dex/header/Magic.java)
- [src/main/java/com/reandroid/dex/header/Signature.java](src/main/java/com/reandroid/dex/header/Signature.java)
- [src/main/java/com/reandroid/dex/header/UnknownHeaderBytes.java](src/main/java/com/reandroid/dex/header/UnknownHeaderBytes.java)
- [src/main/java/com/reandroid/dex/id/StringId.java](src/main/java/com/reandroid/dex/id/StringId.java)
- [src/main/java/com/reandroid/dex/ins/InstructionException.java](src/main/java/com/reandroid/dex/ins/InstructionException.java)
- [src/main/java/com/reandroid/dex/model/DexMergeOptions.java](src/main/java/com/reandroid/dex/model/DexMergeOptions.java)
- [src/main/java/com/reandroid/dex/pool/DexSectionPool.java](src/main/java/com/reandroid/dex/pool/DexSectionPool.java)
- [src/main/java/com/reandroid/dex/sections/AnnotationSetSection.java](src/main/java/com/reandroid/dex/sections/AnnotationSetSection.java)
- [src/main/java/com/reandroid/dex/sections/DataSection.java](src/main/java/com/reandroid/dex/sections/DataSection.java)
- [src/main/java/com/reandroid/dex/sections/DexContainerBlock.java](src/main/java/com/reandroid/dex/sections/DexContainerBlock.java)
- [src/main/java/com/reandroid/dex/sections/IdSection.java](src/main/java/com/reandroid/dex/sections/IdSection.java)
- [src/main/java/com/reandroid/dex/sections/MapItem.java](src/main/java/com/reandroid/dex/sections/MapItem.java)
- [src/main/java/com/reandroid/dex/sections/MapList.java](src/main/java/com/reandroid/dex/sections/MapList.java)
- [src/main/java/com/reandroid/dex/sections/Marker.java](src/main/java/com/reandroid/dex/sections/Marker.java)
- [src/main/java/com/reandroid/dex/sections/MergeOptions.java](src/main/java/com/reandroid/dex/sections/MergeOptions.java)
- [src/main/java/com/reandroid/dex/sections/Section.java](src/main/java/com/reandroid/dex/sections/Section.java)
- [src/main/java/com/reandroid/dex/sections/SectionArray.java](src/main/java/com/reandroid/dex/sections/SectionArray.java)
- [src/main/java/com/reandroid/dex/sections/SectionList.java](src/main/java/com/reandroid/dex/sections/SectionList.java)
- [src/main/java/com/reandroid/dex/sections/SectionType.java](src/main/java/com/reandroid/dex/sections/SectionType.java)
- [src/main/java/com/reandroid/dex/sections/SpecialSection.java](src/main/java/com/reandroid/dex/sections/SpecialSection.java)
- [src/main/java/com/reandroid/dex/sections/StringDataSection.java](src/main/java/com/reandroid/dex/sections/StringDataSection.java)

</details>



This page provides a high-level overview of the internal organization, headers, container blocks, sections, map lists, id/data sections, and merging options of DEX files as implemented in ARSCLib. 

For detailed information about type, method, field, and protocol keys as well as reference blocks, see [Keys and References](#5.2.1). For details on annotations, encoded values, debug info sequences, and hidden API data, see [Annotations, Values and Debug Info](#5.2.2).

## Overview of DEX File Organization

A DEX file container is structured around a header (`DexHeader`), a map list (`MapList`), and an ordered collection of individual sections managed by `SectionList`. Each layout block within a DEX container coordinates parsing, serialization, and container validation.

```mermaid
graph TD
    sub:SectionList["SectionList"] --> sub:DexHeader["DexHeader"]
    sub:SectionList --> sub:MapList["MapList"]
    sub:SectionList --> sub:Section["Section<T>"]
    sub:Section --> sub:SectionArray["SectionArray<T>"]
    sub:Section --> sub:DexSectionPool["DexSectionPool<T>"]
```
*Figure 1: High-level code entity relationships in `SectionList` and associated structural classes.*

Sources: [src/main/java/com/reandroid/dex/sections/SectionList.java:48-87](), [src/main/java/com/reandroid/dex/sections/Section.java:35-55](), [src/main/java/com/reandroid/dex/sections/MapList.java:33-58]()

## Headers and Special Sections

Every DEX file begins with a header (`DexHeader`) which declares file-level magic numbers, checksums (`DexChecksum`), SHA-1 signatures (`Signature`), file sizes, and count-and-offset pairs for core sections [src/main/java/com/reandroid/dex/header/DexHeader.java:32-106](). 

The `MapList` section acts as a directory of all active sections inside the DEX file, storing `MapItem` entries that map section types to their respective item counts and byte offsets [src/main/java/com/reandroid/dex/sections/MapList.java:33-58](), [src/main/java/com/reandroid/dex/sections/MapItem.java:28-37]().

```mermaid
graph TD
    sub:DexHeader["DexHeader"] --> sub:Magic["Magic"]
    sub:DexHeader --> sub:DexVersion["DexVersion"]
    sub:DexHeader --> sub:DexChecksum["DexChecksum"]
    sub:DexHeader --> sub:Signature["Signature"]
    sub:DexHeader --> sub:CountAndOffset["CountAndOffset"]
    sub:MapList["MapList"] --> sub:MapItem["MapItem"]
    sub:MapItem --> sub:SectionType["SectionType<T>"]
```
*Figure 2: Header and MapList structural code entities.*

Sources: [src/main/java/com/reandroid/dex/header/DexHeader.java:32-106](), [src/main/java/com/reandroid/dex/sections/MapList.java:33-58](), [src/main/java/com/reandroid/dex/sections/MapItem.java:28-37]()

## Section Types and Containers

The `SectionType` class defines all recognized section types within a DEX file (such as `HEADER`, `STRING_ID`, `TYPE_ID`, `CLASS_DATA`, and `CODE`) and acts as a factory for creating section instances [src/main/java/com/reandroid/dex/sections/SectionType.java:64-90](). Sections wrap arrays of `SectionItem` items via `SectionArray` and provide section-level indexing and lookup through `DexSectionPool` [src/main/java/com/reandroid/dex/sections/Section.java:35-55]().

The `SectionList` container manages cleanup operations such as shrinking, clearing duplicate data, and removing unused sections or items [src/main/java/com/reandroid/dex/sections/SectionList.java:48-137]().

Sources: [src/main/java/com/reandroid/dex/sections/SectionList.java:48-137](), [src/main/java/com/reandroid/dex/sections/Section.java:35-55](), [src/main/java/com/reandroid/dex/sections/SectionType.java:64-90]()

## Merge Options and Multi-Layout Handling

ARSCLib supports merging DEX files and handling multi-layout configurations via `DexMergeOptions` and `DexContainerBlock`. `DexMergeOptions` implements rules for class relocation, duplicate handling, and creating subsequent layout blocks when a DEX file fills up [src/main/java/com/reandroid/dex/model/DexMergeOptions.java:27-107]().

Sources: [src/main/java/com/reandroid/dex/model/DexMergeOptions.java:27-107](), [src/main/java/com/reandroid/dex/sections/DexContainerBlock.java:35-61]()

## Detailed Sub-Topics

For further details on specific DEX sub-systems, refer to the following child pages:
- [Keys and References](#5.2.1) — Covers `TypeKey`, `MethodKey`, `FieldKey`, `ProtoKey`, annotation keys, and reference blocks resolving section items.
- [Annotations, Values and Debug Info](#5.2.2) — Covers `AnnotationSet`, `AnnotationItem`, `AnnotationsDirectory`, encoded value blocks, debug information sequences, and hidden API restrictions.

---

# Page: Keys and References

# Keys and References

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/main/java/com/reandroid/dex/base/UsageMarker.java](src/main/java/com/reandroid/dex/base/UsageMarker.java)
- [src/main/java/com/reandroid/dex/common/EditableItem.java](src/main/java/com/reandroid/dex/common/EditableItem.java)
- [src/main/java/com/reandroid/dex/id/CallSiteId.java](src/main/java/com/reandroid/dex/id/CallSiteId.java)
- [src/main/java/com/reandroid/dex/id/MethodHandleId.java](src/main/java/com/reandroid/dex/id/MethodHandleId.java)
- [src/main/java/com/reandroid/dex/id/SourceFile.java](src/main/java/com/reandroid/dex/id/SourceFile.java)
- [src/main/java/com/reandroid/dex/ins/Ins20bc.java](src/main/java/com/reandroid/dex/ins/Ins20bc.java)
- [src/main/java/com/reandroid/dex/ins/InsConstString.java](src/main/java/com/reandroid/dex/ins/InsConstString.java)
- [src/main/java/com/reandroid/dex/ins/InsConstStringJumbo.java](src/main/java/com/reandroid/dex/ins/InsConstStringJumbo.java)
- [src/main/java/com/reandroid/dex/ins/Size4Ins.java](src/main/java/com/reandroid/dex/ins/Size4Ins.java)
- [src/main/java/com/reandroid/dex/key/AnnotationElementKey.java](src/main/java/com/reandroid/dex/key/AnnotationElementKey.java)
- [src/main/java/com/reandroid/dex/key/AnnotationItemKey.java](src/main/java/com/reandroid/dex/key/AnnotationItemKey.java)
- [src/main/java/com/reandroid/dex/key/AnnotationSetKey.java](src/main/java/com/reandroid/dex/key/AnnotationSetKey.java)
- [src/main/java/com/reandroid/dex/key/ArrayKey.java](src/main/java/com/reandroid/dex/key/ArrayKey.java)
- [src/main/java/com/reandroid/dex/key/ArrayKeyHelper.java](src/main/java/com/reandroid/dex/key/ArrayKeyHelper.java)
- [src/main/java/com/reandroid/dex/key/ArrayValueKey.java](src/main/java/com/reandroid/dex/key/ArrayValueKey.java)
- [src/main/java/com/reandroid/dex/key/CallSiteKey.java](src/main/java/com/reandroid/dex/key/CallSiteKey.java)
- [src/main/java/com/reandroid/dex/key/DalvikSignatureBuilder.java](src/main/java/com/reandroid/dex/key/DalvikSignatureBuilder.java)
- [src/main/java/com/reandroid/dex/key/DalvikSignatureKey.java](src/main/java/com/reandroid/dex/key/DalvikSignatureKey.java)
- [src/main/java/com/reandroid/dex/key/EnumKey.java](src/main/java/com/reandroid/dex/key/EnumKey.java)
- [src/main/java/com/reandroid/dex/key/FieldKey.java](src/main/java/com/reandroid/dex/key/FieldKey.java)
- [src/main/java/com/reandroid/dex/key/Key.java](src/main/java/com/reandroid/dex/key/Key.java)
- [src/main/java/com/reandroid/dex/key/KeyList.java](src/main/java/com/reandroid/dex/key/KeyList.java)
- [src/main/java/com/reandroid/dex/key/KeyPair.java](src/main/java/com/reandroid/dex/key/KeyPair.java)
- [src/main/java/com/reandroid/dex/key/KeyUtil.java](src/main/java/com/reandroid/dex/key/KeyUtil.java)
- [src/main/java/com/reandroid/dex/key/MethodHandleKey.java](src/main/java/com/reandroid/dex/key/MethodHandleKey.java)
- [src/main/java/com/reandroid/dex/key/MethodKey.java](src/main/java/com/reandroid/dex/key/MethodKey.java)
- [src/main/java/com/reandroid/dex/key/NullValueKey.java](src/main/java/com/reandroid/dex/key/NullValueKey.java)
- [src/main/java/com/reandroid/dex/key/ParameterisedProtoKey.java](src/main/java/com/reandroid/dex/key/ParameterisedProtoKey.java)
- [src/main/java/com/reandroid/dex/key/ParameterisedTypeKey.java](src/main/java/com/reandroid/dex/key/ParameterisedTypeKey.java)
- [src/main/java/com/reandroid/dex/key/PrimitiveKey.java](src/main/java/com/reandroid/dex/key/PrimitiveKey.java)
- [src/main/java/com/reandroid/dex/key/ProtoKey.java](src/main/java/com/reandroid/dex/key/ProtoKey.java)
- [src/main/java/com/reandroid/dex/key/TypeKey.java](src/main/java/com/reandroid/dex/key/TypeKey.java)
- [src/main/java/com/reandroid/dex/key/TypeListKey.java](src/main/java/com/reandroid/dex/key/TypeListKey.java)
- [src/main/java/com/reandroid/dex/reference/DataItemIndirectReference.java](src/main/java/com/reandroid/dex/reference/DataItemIndirectReference.java)
- [src/main/java/com/reandroid/dex/reference/DataItemUle128Reference.java](src/main/java/com/reandroid/dex/reference/DataItemUle128Reference.java)
- [src/main/java/com/reandroid/dex/reference/DexReference.java](src/main/java/com/reandroid/dex/reference/DexReference.java)
- [src/main/java/com/reandroid/dex/reference/IdSectionReference.java](src/main/java/com/reandroid/dex/reference/IdSectionReference.java)
- [src/main/java/com/reandroid/dex/reference/InsIdSectionReference.java](src/main/java/com/reandroid/dex/reference/InsIdSectionReference.java)
- [src/main/java/com/reandroid/dex/value/SectionIdValue.java](src/main/java/com/reandroid/dex/value/SectionIdValue.java)

</details>



## Purpose and Scope
This page details the implementation of the DEX Key system (`TypeKey`, `MethodKey`, `FieldKey`, `ProtoKey`, annotation keys, and primitive keys) and reference blocks within ARSCLib. Keys provide a lightweight, immutable representation of DEX entities that abstract away raw string indices, table offsets, and integer identifiers, enabling straightforward refactoring, comparison, and Smali generation. Additionally, this page covers how references resolve section items across DEX file layouts.

---

## 1. The Key Interface and Infrastructure

The root of the key system is the `Key` interface (`[src/main/java/com/reandroid/dex/key/Key.java:27-97]()`), which extends `Comparable<Object>` and `SmaliFormat`. It standardizes operations like dependency checking (`uses`), content iteration (`contents()`), key substitution (`replaceKey`), and Smali serialization (`append`).

```
mermaid
graph TD
    KeyInterface["Key (Key.java)"] --> TypeKeyCls["TypeKey"]
    KeyInterface --> NamedTypeKeyCls["NamedTypeKey"]
    KeyInterface --> ProtoKeyCls["ProtoKey"]
    KeyInterface --> AnnotationItemCls["AnnotationItemKey"]
    KeyInterface --> PrimitiveKeyCls["PrimitiveKey"]
    NamedTypeKeyCls --> MethodKeyCls["MethodKey"]
    NamedTypeKeyCls --> FieldKeyCls["FieldKey"]
    FieldKeyCls --> EnumKeyCls["EnumKey"]
```
*Sources: [src/main/java/com/reandroid/dex/key/Key.java:27-97](), [src/main/java/com/reandroid/dex/key/TypeKey.java:34-56](), [src/main/java/com/reandroid/dex/key/MethodKey.java:33-40](), [src/main/java/com/reandroid/dex/key/FieldKey.java:32-36](), [src/main/java/com/reandroid/dex/key/ProtoKey.java:15-24](), [src/main/java/com/reandroid/dex/key/AnnotationItemKey.java:35-44](), [src/main/java/com/reandroid/dex/key/EnumKey.java:25-29]() *

The `KeyUtil` utility class (`[src/main/java/com/reandroid/dex/key/KeyUtil.java:25-129]`) acts as a factory and parser, inspecting raw characters and Smali directives to instantiate appropriate key implementations during parsing.

Sources: `[src/main/java/com/reandroid/dex/key/Key.java:27-97](), [src/main/java/com/reandroid/dex/key/KeyUtil.java:25-129]()`

---

## 2. Structural and Member Keys

### `TypeKey`
`TypeKey` (`[src/main/java/com/reandroid/dex/key/TypeKey.java:34-201]()`) represents a DEX type descriptor (e.g., `Ljava/lang/String;`, `[I`, or primitive types like `I`). It maintains the raw type name (`typeName`) and provides helper methods to query array dimensions, binary names, package keys, and source-compatible representations.

### `MethodKey`
`MethodKey` (`[src/main/java/com/reandroid/dex/key/MethodKey.java:33-158]()`) extends `NamedTypeKey` and implements `MemberKey`. It binds together:
- A declaring `TypeKey` (`[src/main/java/com/reandroid/dex/key/MethodKey.java:35]()`)
- A method name `StringKey` (`[src/main/java/com/reandroid/dex/key/MethodKey.java:35]()`)
- A method prototype `ProtoKey` (`[src/main/java/com/reandroid/dex/key/MethodKey.java:35]()`)

### `FieldKey`
`FieldKey` (`[src/main/java/com/reandroid/dex/key/FieldKey.java:32-110]()`) represents field references and definitions. It couples the declaring `TypeKey`, field name `StringKey`, and the field's value type `TypeKey`. `EnumKey` (`[src/main/java/com/reandroid/dex/key/EnumKey.java:25-75]()`) specializes `FieldKey` to handle `.enum` directives.

### `ProtoKey`
`ProtoKey` (`[src/main/java/com/reandroid/dex/key/ProtoKey.java:15-150]`) represents method prototypes containing parameter lists (`TypeListKey`) and a return type (`TypeKey`). It calculates parameter register offsets and shorty signatures.

Sources: `[src/main/java/com/reandroid/dex/key/TypeKey.java:34-201](), [src/main/java/com/reandroid/dex/key/MethodKey.java:33-158](), [src/main/java/com/reandroid/dex/key/FieldKey.java:32-110](), [src/main/java/com/reandroid/dex/key/EnumKey.java:25-75](), [src/main/java/com/reandroid/dex/key/ProtoKey.java:15-150]()`

---

## 3. Annotation, Primitive, and Composite Keys

### `AnnotationItemKey`
`AnnotationItemKey` (`[src/main/java/com/reandroid/dex/key/AnnotationItemKey.java:35-189]()`) extends `KeyList<AnnotationElementKey>` to represent annotations with visibility (`AnnotationVisibility`) and a target type (`TypeKey`). It supports element lookup, addition, removal, and conversion to maps or method signatures.

### Primitive and Composite Keys
- `PrimitiveKey`: Represents boxed or direct primitive constant values.
- `ArrayValueKey`: Represents array constant blocks (`{...}`) parsed from Smali or binary encoded values.
- `ParameterisedTypeKey` and `ParameterisedProtoKey`: Handle generic signatures and complex type variables `[src/main/java/com/reandroid/dex/key/ParameterisedTypeKey.java:32-100](), [src/main/java/com/reandroid/dex/key/ParameterisedProtoKey.java:28-60]()`.

Sources: `[src/main/java/com/reandroid/dex/key/AnnotationItemKey.java:35-189](), [src/main/java/com/reandroid/dex/key/ParameterisedTypeKey.java:32-100](), [src/main/java/com/reandroid/dex/key/ParameterisedProtoKey.java:28-60]()`

---

## 4. Reference Blocks and Section Item Resolution

References in ARSCLib connect raw offsets, instructions, and index entries to higher-level DEX sections (`DexReference`, `IdSectionReference`, `InsIdSectionReference`). When parsing or rewriting DEX files, reference blocks ensure that item relocations update all referencing instructions and header maps correctly.

```
mermaid
graph TD
    RawDexOffset["Raw DEX Offset / Index"] --> DexReference["DexReference Class"]
    DexReference --> IdSectionReference["IdSectionReference"]
    DexReference --> InsIdSectionReference["InsIdSectionReference"]
    IdSectionReference --> SectionItem["Target Section Item (Type/Method/Field Id)"]
    InsIdSectionReference --> Instruction["Instruction (e.g. const-string)"]
    Instruction --> StringKeyInstance["StringKey / MethodKey"]
```
*Sources: [src/main/java/com/reandroid/dex/reference/DexReference.java](), [src/main/java/com/reandroid/dex/reference/IdSectionReference.java](), [src/main/java/com/reandroid/dex/reference/InsIdSectionReference.java]() *

Sources: `[src/main/java/com/reandroid/dex/reference/DexReference.java](), [src/main/java/com/reandroid/dex/reference/IdSectionReference.java](), [src/main/java/com/reandroid/dex/reference/InsIdSectionReference.java]()`

---

# Page: Annotations, Values and Debug Info

# Annotations, Values and Debug Info

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/main/java/com/reandroid/dex/dalvik/DalvikAnnotation.java](src/main/java/com/reandroid/dex/dalvik/DalvikAnnotation.java)
- [src/main/java/com/reandroid/dex/dalvik/DalvikEnclosing.java](src/main/java/com/reandroid/dex/dalvik/DalvikEnclosing.java)
- [src/main/java/com/reandroid/dex/dalvik/DalvikEnclosingClass.java](src/main/java/com/reandroid/dex/dalvik/DalvikEnclosingClass.java)
- [src/main/java/com/reandroid/dex/dalvik/DalvikEnclosingMethod.java](src/main/java/com/reandroid/dex/dalvik/DalvikEnclosingMethod.java)
- [src/main/java/com/reandroid/dex/dalvik/DalvikInnerClass.java](src/main/java/com/reandroid/dex/dalvik/DalvikInnerClass.java)
- [src/main/java/com/reandroid/dex/dalvik/DalvikMemberClass.java](src/main/java/com/reandroid/dex/dalvik/DalvikMemberClass.java)
- [src/main/java/com/reandroid/dex/dalvik/DalvikMethodParameters.java](src/main/java/com/reandroid/dex/dalvik/DalvikMethodParameters.java)
- [src/main/java/com/reandroid/dex/dalvik/DalvikSignature.java](src/main/java/com/reandroid/dex/dalvik/DalvikSignature.java)
- [src/main/java/com/reandroid/dex/dalvik/DalvikThrows.java](src/main/java/com/reandroid/dex/dalvik/DalvikThrows.java)
- [src/main/java/com/reandroid/dex/data/AnnotationElement.java](src/main/java/com/reandroid/dex/data/AnnotationElement.java)
- [src/main/java/com/reandroid/dex/data/AnnotationGroup.java](src/main/java/com/reandroid/dex/data/AnnotationGroup.java)
- [src/main/java/com/reandroid/dex/data/AnnotationItem.java](src/main/java/com/reandroid/dex/data/AnnotationItem.java)
- [src/main/java/com/reandroid/dex/data/AnnotationsDirectory.java](src/main/java/com/reandroid/dex/data/AnnotationsDirectory.java)
- [src/main/java/com/reandroid/dex/data/ClassData.java](src/main/java/com/reandroid/dex/data/ClassData.java)
- [src/main/java/com/reandroid/dex/data/DataItem.java](src/main/java/com/reandroid/dex/data/DataItem.java)
- [src/main/java/com/reandroid/dex/data/DebugInfo.java](src/main/java/com/reandroid/dex/data/DebugInfo.java)
- [src/main/java/com/reandroid/dex/data/DefArray.java](src/main/java/com/reandroid/dex/data/DefArray.java)
- [src/main/java/com/reandroid/dex/data/EncodedArray.java](src/main/java/com/reandroid/dex/data/EncodedArray.java)
- [src/main/java/com/reandroid/dex/data/FieldDefArray.java](src/main/java/com/reandroid/dex/data/FieldDefArray.java)
- [src/main/java/com/reandroid/dex/data/HiddenApiData.java](src/main/java/com/reandroid/dex/data/HiddenApiData.java)
- [src/main/java/com/reandroid/dex/data/HiddenApiDataList.java](src/main/java/com/reandroid/dex/data/HiddenApiDataList.java)
- [src/main/java/com/reandroid/dex/data/HiddenApiFlagValue.java](src/main/java/com/reandroid/dex/data/HiddenApiFlagValue.java)
- [src/main/java/com/reandroid/dex/data/HiddenApiFlagValueList.java](src/main/java/com/reandroid/dex/data/HiddenApiFlagValueList.java)
- [src/main/java/com/reandroid/dex/data/HiddenApiIndex.java](src/main/java/com/reandroid/dex/data/HiddenApiIndex.java)
- [src/main/java/com/reandroid/dex/data/HiddenApiIndexList.java](src/main/java/com/reandroid/dex/data/HiddenApiIndexList.java)
- [src/main/java/com/reandroid/dex/data/MethodDefArray.java](src/main/java/com/reandroid/dex/data/MethodDefArray.java)
- [src/main/java/com/reandroid/dex/data/StaticFieldDefArray.java](src/main/java/com/reandroid/dex/data/StaticFieldDefArray.java)
- [src/main/java/com/reandroid/dex/debug/DebugAdvance.java](src/main/java/com/reandroid/dex/debug/DebugAdvance.java)
- [src/main/java/com/reandroid/dex/debug/DebugElement.java](src/main/java/com/reandroid/dex/debug/DebugElement.java)
- [src/main/java/com/reandroid/dex/debug/DebugElementBlock.java](src/main/java/com/reandroid/dex/debug/DebugElementBlock.java)
- [src/main/java/com/reandroid/dex/debug/DebugElementType.java](src/main/java/com/reandroid/dex/debug/DebugElementType.java)
- [src/main/java/com/reandroid/dex/debug/DebugEndSequence.java](src/main/java/com/reandroid/dex/debug/DebugEndSequence.java)
- [src/main/java/com/reandroid/dex/debug/DebugLineNumberBlock.java](src/main/java/com/reandroid/dex/debug/DebugLineNumberBlock.java)
- [src/main/java/com/reandroid/dex/debug/DebugRegisterNumber.java](src/main/java/com/reandroid/dex/debug/DebugRegisterNumber.java)
- [src/main/java/com/reandroid/dex/debug/DebugSequence.java](src/main/java/com/reandroid/dex/debug/DebugSequence.java)
- [src/main/java/com/reandroid/dex/debug/DebugSetSourceFileBlock.java](src/main/java/com/reandroid/dex/debug/DebugSetSourceFileBlock.java)
- [src/main/java/com/reandroid/dex/debug/DebugStartLocalBlock.java](src/main/java/com/reandroid/dex/debug/DebugStartLocalBlock.java)
- [src/main/java/com/reandroid/dex/debug/DebugStartLocalExtended.java](src/main/java/com/reandroid/dex/debug/DebugStartLocalExtended.java)
- [src/main/java/com/reandroid/dex/id/IdItem.java](src/main/java/com/reandroid/dex/id/IdItem.java)
- [src/main/java/com/reandroid/dex/model/AnnotatedDex.java](src/main/java/com/reandroid/dex/model/AnnotatedDex.java)
- [src/main/java/com/reandroid/dex/model/RField.java](src/main/java/com/reandroid/dex/model/RField.java)
- [src/main/java/com/reandroid/dex/program/AnnotatedProgram.java](src/main/java/com/reandroid/dex/program/AnnotatedProgram.java)
- [src/main/java/com/reandroid/dex/smali/model/SmaliAnnotationElement.java](src/main/java/com/reandroid/dex/smali/model/SmaliAnnotationElement.java)
- [src/main/java/com/reandroid/dex/smali/model/SmaliAnnotationItem.java](src/main/java/com/reandroid/dex/smali/model/SmaliAnnotationItem.java)
- [src/main/java/com/reandroid/dex/smali/model/SmaliAnnotationSet.java](src/main/java/com/reandroid/dex/smali/model/SmaliAnnotationSet.java)
- [src/main/java/com/reandroid/dex/smali/model/SmaliDebug.java](src/main/java/com/reandroid/dex/smali/model/SmaliDebug.java)
- [src/main/java/com/reandroid/dex/smali/model/SmaliDebugElement.java](src/main/java/com/reandroid/dex/smali/model/SmaliDebugElement.java)
- [src/main/java/com/reandroid/dex/smali/model/SmaliDebugEpilogue.java](src/main/java/com/reandroid/dex/smali/model/SmaliDebugEpilogue.java)
- [src/main/java/com/reandroid/dex/smali/model/SmaliDebugPrologue.java](src/main/java/com/reandroid/dex/smali/model/SmaliDebugPrologue.java)
- [src/main/java/com/reandroid/dex/smali/model/SmaliLineNumber.java](src/main/java/com/reandroid/dex/smali/model/SmaliLineNumber.java)
- [src/main/java/com/reandroid/dex/smali/model/SmaliValueAnnotation.java](src/main/java/com/reandroid/dex/smali/model/SmaliValueAnnotation.java)
- [src/main/java/com/reandroid/dex/value/ArrayValue.java](src/main/java/com/reandroid/dex/value/ArrayValue.java)
- [src/main/java/com/reandroid/dex/value/BooleanValue.java](src/main/java/com/reandroid/dex/value/BooleanValue.java)
- [src/main/java/com/reandroid/dex/value/ByteValue.java](src/main/java/com/reandroid/dex/value/ByteValue.java)
- [src/main/java/com/reandroid/dex/value/CharValue.java](src/main/java/com/reandroid/dex/value/CharValue.java)
- [src/main/java/com/reandroid/dex/value/DexValueBlock.java](src/main/java/com/reandroid/dex/value/DexValueBlock.java)
- [src/main/java/com/reandroid/dex/value/DexValueType.java](src/main/java/com/reandroid/dex/value/DexValueType.java)
- [src/main/java/com/reandroid/dex/value/DoubleValue.java](src/main/java/com/reandroid/dex/value/DoubleValue.java)
- [src/main/java/com/reandroid/dex/value/FloatValue.java](src/main/java/com/reandroid/dex/value/FloatValue.java)
- [src/main/java/com/reandroid/dex/value/IntValue.java](src/main/java/com/reandroid/dex/value/IntValue.java)
- [src/main/java/com/reandroid/dex/value/LongValue.java](src/main/java/com/reandroid/dex/value/LongValue.java)
- [src/main/java/com/reandroid/dex/value/NullValue.java](src/main/java/com/reandroid/dex/value/NullValue.java)
- [src/main/java/com/reandroid/dex/value/NumberValue.java](src/main/java/com/reandroid/dex/value/NumberValue.java)
- [src/main/java/com/reandroid/dex/value/PrimitiveValueBlock.java](src/main/java/com/reandroid/dex/value/PrimitiveValueBlock.java)
- [src/main/java/com/reandroid/dex/value/ShortValue.java](src/main/java/com/reandroid/dex/value/ShortValue.java)

</details>



## Purpose and Scope
This page covers Section 5.2.2 of the ARSCLib wiki, detailing how DEX file data structures manage metadata, annotations, encoded values (such as static field values and array payloads), debugging sequences (line numbers, local variable tables, prologue/epilogue markers), and hidden API restrictions. These components reside primarily in packages `com.reandroid.dex.data`, `com.reandroid.dex.value`, `com.reandroid.dex.debug`, and `com.reandroid.dex.dalvik`.

---

## 1. Annotations Subsystem
ARSCLib models DEX annotations using a hierarchical block layout matching the standard DEX file specification: `AnnotationsDirectory`, `AnnotationSet`, `AnnotationGroup`, `AnnotationItem`, and `AnnotationElement`.

### Annotations Directory and Sets
- **`AnnotationsDirectory`**: Maps classes, fields, methods, and method parameters to their respective annotation sets. It contains directory maps for fields, methods, and parameters `[src/main/java/com/reandroid/dex/data/AnnotationsDirectory.java:46-71]()`.
- **`AnnotationItem`**: Represents an individual annotation structure containing visibility, a type reference (`TypeId`), and a count-backed list of `AnnotationElement` pairs `[src/main/java/com/reandroid/dex/data/AnnotationItem.java:51-83]()`.

```mermaid
graph TD
    classDef default fill:#fff,stroke:#000,stroke-width:1px;
    
    subclass1["AnnotationsDirectory"]
    subclass2["AnnotationSet"]
    subclass3["AnnotationItem"]
    subclass4["AnnotationElement"]
    
    AnnotationsDirectory -->|"fieldsAnnotationMap/methodsAnnotationMap"| AnnotationSet
    AnnotationSet -->|"contains items"| AnnotationItem
    AnnotationItem -->|"visibility & typeId"| TypeId["TypeId"]
    AnnotationItem -->|"elementList"| AnnotationElement
    
    style AnnotationsDirectory fill:#fff,stroke:#000
    style AnnotationSet fill:#fff,stroke:#000
    style AnnotationItem fill:#fff,stroke:#000
    style AnnotationElement fill:#fff,stroke:#000
```
*Diagram 1: Natural Language Space to Code Entity Space mapping for the annotation hierarchy.*

Sources: 
- `src/main/java/com/reandroid/dex/data/AnnotationsDirectory.java`
- `src/main/java/com/reandroid/dex/data/AnnotationItem.java`

---

## 2. Dalvik Standard Annotations
Dalvik uses system annotations to encode class metadata like signatures, inner classes, enclosing methods, and method parameters. ARSCLib provides a abstraction layer via `DalvikAnnotation` and its subclasses to query and modify these high-level structures seamlessly.

- **`DalvikAnnotation`**: Base helper class wrapping an `AnnotatedProgram` and a specific target `TypeKey` `[src/main/java/com/reandroid/dex/dalvik/DalvikAnnotation.java:24-32]()`. It resolves standard DEX system annotations such as `dalvik.annotation.EnclosingClass`, `dalvik.annotation.InnerClass`, `dalvik.annotation.Signature`, and `dalvik.annotation.Throws` `[src/main/java/com/reandroid/dex/dalvik/DalvikAnnotation.java:89-112]()`.

```mermaid
graph TD
    classDef default fill:#fff,stroke:#000,stroke-width:1px;
    
    AnnotatedProgram["AnnotatedProgram"] -->|"has annotations"| DalvikAnnotation
    DalvikAnnotation -->|"DalvikSignature"| TypeKey1["TypeKey.DALVIK_Signature"]
    DalvikAnnotation -->|"DalvikThrows"| TypeKey2["TypeKey.DALVIK_Throws"]
    DalvikAnnotation -->|"DalvikInnerClass"| TypeKey3["TypeKey.DALVIK_InnerClass"]
    DalvikAnnotation -->|"DalvikEnclosingClass"| TypeKey4["TypeKey.DALVIK_EnclosingClass"]
    
    style AnnotatedProgram fill:#fff,stroke:#000
    style DalvikAnnotation fill:#fff,stroke:#000
```
*Diagram 2: Relationship between program structures and Dalvik annotation handlers.*

Sources:
- `src/main/java/com/reandroid/dex/dalvik/DalvikAnnotation.java`

---

## 3. Encoded Value Blocks and Static Fields
Encoded values represent constant values embedded in annotations, encoded arrays, or static field initializers.

### Value Type Hierarchy
- **`DexValueType`**: Defines type flags and factory references for all DEX value types (e.g., `BYTE`, `SHORT`, `INT`, `LONG`, `STRING`, `TYPE`, `FIELD`, `METHOD`, `ENUM`, `ARRAY`, `ANNOTATION`, `NULL`, `BOOLEAN`) `[src/main/java/com/reandroid/dex/value/DexValueType.java:28-51]()`.
- **`DexValueBlock`**: Container holding a `ByteItem` for the encoded type/size header and a value container `[src/main/java/com/reandroid/dex/value/DexValueBlock.java:34-47]()`.
- **`PrimitiveValueBlock`**: Base class for numeric and boolean constant representations, such as `IntValue` [src/main/java/com/reandroid/dex/value/IntValue.java:29-33]() and `PrimitiveValueBlock` [src/main/java/com/reandroid/dex/value/PrimitiveValueBlock.java:26-30]().

### Static Field Initialization
- **`StaticFieldDefArray`**: Manages static fields and interacts with class `EncodedArray` structures to retrieve or cache static initializers [src/main/java/com/reandroid/dex/data/StaticFieldDefArray.java:35-41](). Methods like `getStaticValue()` and `setStaticValue()` manage synchronization and array caching `[src/main/java/com/reandroid/dex/data/StaticFieldDefArray.java:82-91]()`.

Sources:
- `src/main/java/com/reandroid/dex/value/DexValueType.java`
- `src/main/java/com/reandroid/dex/value/DexValueBlock.java`
- `src/main/java/com/reandroid/dex/value/PrimitiveValueBlock.java`
- `src/main/java/com/reandroid/dex/value/IntValue.java`
- `src/main/java/com/reandroid/dex/data/StaticFieldDefArray.java`

---

## 4. Debug Information and Sequences
DEX debug information sequences encode line number mappings, local variable scopes, prologue/epilogue markers, and source file changes for methods.

- **`DebugElement`**: Interface implemented by debug statements tracking target bytecode addresses `[src/main/java/com/reandroid/dex/debug/DebugElement.java:20-22]()`.
- **`DebugRegisterNumber`**: Abstract block providing register number tracking for local variable operations `[src/main/java/com/reandroid/dex/debug/DebugRegisterNumber.java:27-35]()`.
- **`DebugStartLocalExtended`**: Represents extended local variable declarations including type signatures (`StringId`) `[src/main/java/com/reandroid/dex/debug/DebugStartLocalExtended.java:19-28]()`.

Sources:
- `src/main/java/com/reandroid/dex/debug/DebugElement.java`
- `src/main/java/com/reandroid/dex/debug/DebugRegisterNumber.java`
- `src/main/java/com/reandroid/dex/debug/DebugStartLocalExtended.java`

---

## 5. Hidden API Data
Hidden API restrictions in modern Android runtime configurations are processed via dedicated auxiliary data structures (`HiddenApiData`). These blocks attach restricted access flags and API list classifications to class members, ensuring compliance during DEX transformation and building pipelines.

Sources:
- `src/main/java/com/reandroid/dex/data/HiddenApiData.java`

---

# Page: Bytecode and Instructions

# Bytecode and Instructions

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/main/java/com/reandroid/dex/data/InstructionList.java](src/main/java/com/reandroid/dex/data/InstructionList.java)
- [src/main/java/com/reandroid/dex/ins/ArrayDataEntry.java](src/main/java/com/reandroid/dex/ins/ArrayDataEntry.java)
- [src/main/java/com/reandroid/dex/ins/CatchAllHandler.java](src/main/java/com/reandroid/dex/ins/CatchAllHandler.java)
- [src/main/java/com/reandroid/dex/ins/CatchTypedHandler.java](src/main/java/com/reandroid/dex/ins/CatchTypedHandler.java)
- [src/main/java/com/reandroid/dex/ins/ConstNumberLong.java](src/main/java/com/reandroid/dex/ins/ConstNumberLong.java)
- [src/main/java/com/reandroid/dex/ins/ExceptionHandler.java](src/main/java/com/reandroid/dex/ins/ExceptionHandler.java)
- [src/main/java/com/reandroid/dex/ins/HandlerOffset.java](src/main/java/com/reandroid/dex/ins/HandlerOffset.java)
- [src/main/java/com/reandroid/dex/ins/HandlerOffsetArray.java](src/main/java/com/reandroid/dex/ins/HandlerOffsetArray.java)
- [src/main/java/com/reandroid/dex/ins/Ins.java](src/main/java/com/reandroid/dex/ins/Ins.java)
- [src/main/java/com/reandroid/dex/ins/Ins10x.java](src/main/java/com/reandroid/dex/ins/Ins10x.java)
- [src/main/java/com/reandroid/dex/ins/Ins11x.java](src/main/java/com/reandroid/dex/ins/Ins11x.java)
- [src/main/java/com/reandroid/dex/ins/Ins12x.java](src/main/java/com/reandroid/dex/ins/Ins12x.java)
- [src/main/java/com/reandroid/dex/ins/Ins21lh.java](src/main/java/com/reandroid/dex/ins/Ins21lh.java)
- [src/main/java/com/reandroid/dex/ins/Ins21t.java](src/main/java/com/reandroid/dex/ins/Ins21t.java)
- [src/main/java/com/reandroid/dex/ins/Ins22b.java](src/main/java/com/reandroid/dex/ins/Ins22b.java)
- [src/main/java/com/reandroid/dex/ins/Ins22s.java](src/main/java/com/reandroid/dex/ins/Ins22s.java)
- [src/main/java/com/reandroid/dex/ins/Ins22t.java](src/main/java/com/reandroid/dex/ins/Ins22t.java)
- [src/main/java/com/reandroid/dex/ins/Ins22x.java](src/main/java/com/reandroid/dex/ins/Ins22x.java)
- [src/main/java/com/reandroid/dex/ins/Ins23x.java](src/main/java/com/reandroid/dex/ins/Ins23x.java)
- [src/main/java/com/reandroid/dex/ins/Ins31t.java](src/main/java/com/reandroid/dex/ins/Ins31t.java)
- [src/main/java/com/reandroid/dex/ins/Ins32x.java](src/main/java/com/reandroid/dex/ins/Ins32x.java)
- [src/main/java/com/reandroid/dex/ins/Ins3rc.java](src/main/java/com/reandroid/dex/ins/Ins3rc.java)
- [src/main/java/com/reandroid/dex/ins/Ins3rmi.java](src/main/java/com/reandroid/dex/ins/Ins3rmi.java)
- [src/main/java/com/reandroid/dex/ins/Ins3rms.java](src/main/java/com/reandroid/dex/ins/Ins3rms.java)
- [src/main/java/com/reandroid/dex/ins/Ins45cc.java](src/main/java/com/reandroid/dex/ins/Ins45cc.java)
- [src/main/java/com/reandroid/dex/ins/Ins4rcc.java](src/main/java/com/reandroid/dex/ins/Ins4rcc.java)
- [src/main/java/com/reandroid/dex/ins/InsArrayData.java](src/main/java/com/reandroid/dex/ins/InsArrayData.java)
- [src/main/java/com/reandroid/dex/ins/InsArrayDataList.java](src/main/java/com/reandroid/dex/ins/InsArrayDataList.java)
- [src/main/java/com/reandroid/dex/ins/InsBlockList.java](src/main/java/com/reandroid/dex/ins/InsBlockList.java)
- [src/main/java/com/reandroid/dex/ins/InsConstCommentHelper.java](src/main/java/com/reandroid/dex/ins/InsConstCommentHelper.java)
- [src/main/java/com/reandroid/dex/ins/InsConstWide.java](src/main/java/com/reandroid/dex/ins/InsConstWide.java)
- [src/main/java/com/reandroid/dex/ins/InsConstWide16.java](src/main/java/com/reandroid/dex/ins/InsConstWide16.java)
- [src/main/java/com/reandroid/dex/ins/InsConstWide32.java](src/main/java/com/reandroid/dex/ins/InsConstWide32.java)
- [src/main/java/com/reandroid/dex/ins/InsConstWideHigh16.java](src/main/java/com/reandroid/dex/ins/InsConstWideHigh16.java)
- [src/main/java/com/reandroid/dex/ins/InsGoto.java](src/main/java/com/reandroid/dex/ins/InsGoto.java)
- [src/main/java/com/reandroid/dex/ins/InsPackedSwitch.java](src/main/java/com/reandroid/dex/ins/InsPackedSwitch.java)
- [src/main/java/com/reandroid/dex/ins/InsPackedSwitchData.java](src/main/java/com/reandroid/dex/ins/InsPackedSwitchData.java)
- [src/main/java/com/reandroid/dex/ins/InsSparseSwitchData.java](src/main/java/com/reandroid/dex/ins/InsSparseSwitchData.java)
- [src/main/java/com/reandroid/dex/ins/InsSwitch.java](src/main/java/com/reandroid/dex/ins/InsSwitch.java)
- [src/main/java/com/reandroid/dex/ins/InsSwitchPayload.java](src/main/java/com/reandroid/dex/ins/InsSwitchPayload.java)
- [src/main/java/com/reandroid/dex/ins/Opcode.java](src/main/java/com/reandroid/dex/ins/Opcode.java)
- [src/main/java/com/reandroid/dex/ins/PackedSwitchDataList.java](src/main/java/com/reandroid/dex/ins/PackedSwitchDataList.java)
- [src/main/java/com/reandroid/dex/ins/PackedSwitchEntry.java](src/main/java/com/reandroid/dex/ins/PackedSwitchEntry.java)
- [src/main/java/com/reandroid/dex/ins/PayloadData.java](src/main/java/com/reandroid/dex/ins/PayloadData.java)
- [src/main/java/com/reandroid/dex/ins/PayloadEntry.java](src/main/java/com/reandroid/dex/ins/PayloadEntry.java)
- [src/main/java/com/reandroid/dex/ins/RegisterReference.java](src/main/java/com/reandroid/dex/ins/RegisterReference.java)
- [src/main/java/com/reandroid/dex/ins/RegistersIterator.java](src/main/java/com/reandroid/dex/ins/RegistersIterator.java)
- [src/main/java/com/reandroid/dex/ins/RegistersSet.java](src/main/java/com/reandroid/dex/ins/RegistersSet.java)
- [src/main/java/com/reandroid/dex/ins/SizeXIns.java](src/main/java/com/reandroid/dex/ins/SizeXIns.java)
- [src/main/java/com/reandroid/dex/ins/SparseSwitchEntry.java](src/main/java/com/reandroid/dex/ins/SparseSwitchEntry.java)
- [src/main/java/com/reandroid/dex/ins/SparseSwitchEntryKey.java](src/main/java/com/reandroid/dex/ins/SparseSwitchEntryKey.java)
- [src/main/java/com/reandroid/dex/ins/SwitchEntry.java](src/main/java/com/reandroid/dex/ins/SwitchEntry.java)
- [src/main/java/com/reandroid/dex/ins/TryBlock.java](src/main/java/com/reandroid/dex/ins/TryBlock.java)
- [src/main/java/com/reandroid/dex/ins/TryItem.java](src/main/java/com/reandroid/dex/ins/TryItem.java)
- [src/main/java/com/reandroid/dex/model/DexCatch.java](src/main/java/com/reandroid/dex/model/DexCatch.java)
- [src/main/java/com/reandroid/dex/model/DexInstruction.java](src/main/java/com/reandroid/dex/model/DexInstruction.java)
- [src/main/java/com/reandroid/dex/model/DexMethod.java](src/main/java/com/reandroid/dex/model/DexMethod.java)
- [src/main/java/com/reandroid/dex/model/DexTry.java](src/main/java/com/reandroid/dex/model/DexTry.java)
- [src/main/java/com/reandroid/dex/program/InstructionLabel.java](src/main/java/com/reandroid/dex/program/InstructionLabel.java)
- [src/main/java/com/reandroid/graph/BackwardConstValuesFinder.java](src/main/java/com/reandroid/graph/BackwardConstValuesFinder.java)

</details>



## Purpose and Scope
This page documents the DEX bytecode and instruction manipulation systems in ARSCLib. It covers the instruction object hierarchy rooted at `Ins`, the opcode registry (`Opcode`), method instruction containers (`InstructionList`), embedded payloads for arrays and switches (`InsArrayData`, `InsPackedSwitchData`, `InsSparseSwitchData`), and exception handling blocks (`ExceptionHandler`, `TryItem`, `DexTry`).

---

## 1. Instruction Hierarchy (`Ins` and `DexInstruction`)
Dalvik bytecode instructions in ARSCLib are represented at the binary/container layer by the `Ins` class hierarchy [src/main/java/com/reandroid/dex/ins/Ins.java:45-45]() and wrapped at the model layer by `DexInstruction` [src/main/java/com/reandroid/dex/model/DexInstruction.java:59-59]().

- **`Ins`**: Extends `FixedDexContainerWithTool` and implements `Instruction` and `SmaliFormat`. It maintains references to its parent `InstructionList`, its `Opcode`, addressing details, and referencing labels [src/main/java/com/reandroid/dex/ins/Ins.java:45-54](). Subclasses like `SizeXIns` manage fixed-size byte arrays (`ByteArray`) and section references (`InsIdSectionReference`) for instructions referencing string, type, field, or method IDs [src/main/java/com/reandroid/dex/ins/SizeXIns.java:39-59]().
- **`DexInstruction`**: Acts as a high-level facade over `Ins`, providing helper methods to inspect register usage (`usesRegister`), read/write literal values, query strings, fields, and methods, and handle jumbo string conversions (`setStringWithJumbo`) [src/main/java/com/reandroid/dex/model/DexInstruction.java:70-137]().

```mermaid
graph TD
    sub:Ins["Ins (com.reandroid.dex.ins.Ins)"] --> sub:SizeXIns["SizeXIns (com.reandroid.dex.ins.SizeXIns)"]
    sub:Ins --> sub:InsNop["InsNop / Ins10x / etc."]
    sub:DexInstruction["DexInstruction (com.reandroid.dex.model.DexInstruction)"] -->|wraps| sub:Ins
    sub:InstructionList["InstructionList (com.reandroid.dex.data.InstructionList)"] -->|contains| sub:Ins
```
*Sources: [src/main/java/com/reandroid/dex/ins/Ins.java:45-54](), [src/main/java/com/reandroid/dex/ins/SizeXIns.java:39-64](), [src/main/java/com/reandroid/dex/model/DexInstruction.java:59-68]() *

---

## 2. Opcode Registry and Formats (`Opcode`)
The `Opcode<T>` class defines all Dalvik instruction opcodes (e.g., `NOP`, `MOVE`, `CONST`, `RETURN`, `INVOKE`), mapping them to specific `Ins` implementations, register formats, and operand types [src/main/java/com/reandroid/dex/ins/Opcode.java:38-146]().

Key capabilities of `Opcode`:
- **Opcode Definitions**: Static instances for every standard Dalvik opcode [src/main/java/com/reandroid/dex/ins/Opcode.java:40-146]().
- **Format Mapping**: Associates each opcode with a `RegisterFormat` (e.g., `11x`, `22x`, `35c`, `3rc`) and section type requirements for reference resolution.
- **Factory Creation**: Implements `BlockCreator<T>` to instantiate the correct `Ins` subclass during parsing or programmatic code generation [src/main/java/com/reandroid/dex/ins/Opcode.java:38-38]().

*Sources: [src/main/java/com/reandroid/dex/ins/Opcode.java:38-146]()*

---

## 3. Instruction Lists (`InstructionList`)
Methods store their bytecode inside a `CodeItem`, which embeds an `InstructionList` [src/main/java/com/reandroid/dex/data/InstructionList.java:65-71]().

- **`InstructionList`**: Manages an ordered sequence of instructions via an `InsBlockList` and handles position alignment (`DexPositionAlign`) [src/main/java/com/reandroid/dex/data/InstructionList.java:65-87]().
- **Register Manipulation**: Provides `editRegisters()` returning a `RegistersEditor` and methods like `addLocalRegisters(int amount)` to shift local registers and adjust parameter references across the method body [src/main/java/com/reandroid/dex/data/InstructionList.java:89-140]().

*Sources: [src/main/java/com/reandroid/dex/data/InstructionList.java:65-140]()*

---

## 4. Switch and Array Payloads
Certain instructions require inline or trailing data payloads. ARSCLib models these payloads as specialized instruction structures:

- **`InsArrayData`**: Represents fill-array data payloads (`.array-data`), storing width, element counts, and entries (`ArrayDataEntry`) [src/main/java/com/reandroid/dex/ins/InsArrayData.java:37-52](). It provides convenient bulk addition methods for primitive arrays (`addValues(int[])`, `addValues(float[])`, etc.) [src/main/java/com/reandroid/dex/ins/InsArrayData.java:124-166]().
- **`InsPackedSwitchData`**: Represents packed-switch payloads (`.packed-switch`), storing a starting key and a list of target branch offsets [src/main/java/com/reandroid/dex/ins/InsPackedSwitchData.java:32-48](). Supports conversion to sparse switch via `replaceBySparse()` [src/main/java/com/reandroid/dex/ins/InsPackedSwitchData.java:79-100]().
- **`InsSparseSwitchData`**: Represents sparse-switch payloads (`.sparse-switch`), storing explicit key-offset pairs with automatic sorting logic [src/main/java/com/reandroid/dex/ins/InsSparseSwitchData.java:35-53]().

*Sources: [src/main/java/com/reandroid/dex/ins/InsArrayData.java:37-52](), [src/main/java/com/reandroid/dex/ins/InsPackedSwitchData.java:32-48](), [src/main/java/com/reandroid/dex/ins/InsSparseSwitchData.java:35-53]()*

---

## 5. Try-Catch Handlers and Exception Blocks
Exception handling ranges and catch handlers are managed by `TryItem`, `ExceptionHandler`, and wrapped by `DexTry` and `DexCatch` models [src/main/java/com/reandroid/dex/ins/ExceptionHandler.java:41-43](), [src/main/java/com/reandroid/dex/model/DexTry.java:35-36]().

- **`ExceptionHandler`**: Abstract base representing a catch handler entry (`CatchTypedHandler` or `CatchAllHandler`), maintaining `TryStartLabel`, `TryEndLabel`, `HandlerLabel`, and `CatchLabel` [src/main/java/com/reandroid/dex/ins/ExceptionHandler.java:41-66]().
- **`DexTry`**: A model wrapper around `TryItem` providing high-level access to guarded instruction ranges (`getInstructions()`), catch entries, and exception type matching (`traps(TypeKey)`) [src/main/java/com/reandroid/dex/model/DexTry.java:35-143]().

```mermaid
graph TD
    sub:DexTry["DexTry (com.reandroid.dex.model.DexTry)"] -->|wraps| sub:TryItem["TryItem (com.reandroid.dex.ins.TryItem)"]
    sub:TryItem -->|contains| sub:ExceptionHandler["ExceptionHandler (com.reandroid.dex.ins.ExceptionHandler)"]
    sub:ExceptionHandler --> sub:CatchTypedHandler["CatchTypedHandler"]
    sub:ExceptionHandler --> sub:CatchAllHandler["CatchAllHandler"]
    sub:DexCatch["DexCatch (com.reandroid.dex.model.DexCatch)"] -->|wraps| sub:ExceptionHandler
```
*Sources: [src/main/java/com/reandroid/dex/ins/ExceptionHandler.java:41-74](), [src/main/java/com/reandroid/dex/model/DexTry.java:35-46]() *

---

# Page: Smali Integration

# Smali Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/main/java/com/reandroid/common/TextPosition.java](src/main/java/com/reandroid/common/TextPosition.java)
- [src/main/java/com/reandroid/dex/common/AccessFlag.java](src/main/java/com/reandroid/dex/common/AccessFlag.java)
- [src/main/java/com/reandroid/dex/common/DexUtils.java](src/main/java/com/reandroid/dex/common/DexUtils.java)
- [src/main/java/com/reandroid/dex/common/HiddenApiFlag.java](src/main/java/com/reandroid/dex/common/HiddenApiFlag.java)
- [src/main/java/com/reandroid/dex/common/Modifier.java](src/main/java/com/reandroid/dex/common/Modifier.java)
- [src/main/java/com/reandroid/dex/common/OperandType.java](src/main/java/com/reandroid/dex/common/OperandType.java)
- [src/main/java/com/reandroid/dex/common/RegisterFormat.java](src/main/java/com/reandroid/dex/common/RegisterFormat.java)
- [src/main/java/com/reandroid/dex/dalvik/DalvikAnnotationDefault.java](src/main/java/com/reandroid/dex/dalvik/DalvikAnnotationDefault.java)
- [src/main/java/com/reandroid/dex/key/StringKey.java](src/main/java/com/reandroid/dex/key/StringKey.java)
- [src/main/java/com/reandroid/dex/smali/SmaliFileNameFactory.java](src/main/java/com/reandroid/dex/smali/SmaliFileNameFactory.java)
- [src/main/java/com/reandroid/dex/smali/SmaliParseException.java](src/main/java/com/reandroid/dex/smali/SmaliParseException.java)
- [src/main/java/com/reandroid/dex/smali/SmaliReader.java](src/main/java/com/reandroid/dex/smali/SmaliReader.java)
- [src/main/java/com/reandroid/dex/smali/SmaliValidateException.java](src/main/java/com/reandroid/dex/smali/SmaliValidateException.java)
- [src/main/java/com/reandroid/dex/smali/SmaliWriter.java](src/main/java/com/reandroid/dex/smali/SmaliWriter.java)
- [src/main/java/com/reandroid/dex/smali/SmaliWriterSetting.java](src/main/java/com/reandroid/dex/smali/SmaliWriterSetting.java)
- [src/main/java/com/reandroid/dex/smali/formatters/ClassComment.java](src/main/java/com/reandroid/dex/smali/formatters/ClassComment.java)
- [src/main/java/com/reandroid/dex/smali/formatters/MethodComment.java](src/main/java/com/reandroid/dex/smali/formatters/MethodComment.java)
- [src/main/java/com/reandroid/dex/smali/formatters/ResourceIdComment.java](src/main/java/com/reandroid/dex/smali/formatters/ResourceIdComment.java)
- [src/main/java/com/reandroid/dex/smali/formatters/SmaliComment.java](src/main/java/com/reandroid/dex/smali/formatters/SmaliComment.java)
- [src/main/java/com/reandroid/dex/smali/model/Smali.java](src/main/java/com/reandroid/dex/smali/model/Smali.java)
- [src/main/java/com/reandroid/dex/smali/model/SmaliClass.java](src/main/java/com/reandroid/dex/smali/model/SmaliClass.java)
- [src/main/java/com/reandroid/dex/smali/model/SmaliCode.java](src/main/java/com/reandroid/dex/smali/model/SmaliCode.java)
- [src/main/java/com/reandroid/dex/smali/model/SmaliCodeSet.java](src/main/java/com/reandroid/dex/smali/model/SmaliCodeSet.java)
- [src/main/java/com/reandroid/dex/smali/model/SmaliDef.java](src/main/java/com/reandroid/dex/smali/model/SmaliDef.java)
- [src/main/java/com/reandroid/dex/smali/model/SmaliField.java](src/main/java/com/reandroid/dex/smali/model/SmaliField.java)
- [src/main/java/com/reandroid/dex/smali/model/SmaliInstruction.java](src/main/java/com/reandroid/dex/smali/model/SmaliInstruction.java)
- [src/main/java/com/reandroid/dex/smali/model/SmaliInstructionOperand.java](src/main/java/com/reandroid/dex/smali/model/SmaliInstructionOperand.java)
- [src/main/java/com/reandroid/dex/smali/model/SmaliInstructionPayload.java](src/main/java/com/reandroid/dex/smali/model/SmaliInstructionPayload.java)
- [src/main/java/com/reandroid/dex/smali/model/SmaliLabel.java](src/main/java/com/reandroid/dex/smali/model/SmaliLabel.java)
- [src/main/java/com/reandroid/dex/smali/model/SmaliMethod.java](src/main/java/com/reandroid/dex/smali/model/SmaliMethod.java)
- [src/main/java/com/reandroid/dex/smali/model/SmaliPayloadArray.java](src/main/java/com/reandroid/dex/smali/model/SmaliPayloadArray.java)
- [src/main/java/com/reandroid/dex/smali/model/SmaliPayloadPackedSwitch.java](src/main/java/com/reandroid/dex/smali/model/SmaliPayloadPackedSwitch.java)
- [src/main/java/com/reandroid/dex/smali/model/SmaliPayloadSparseSwitch.java](src/main/java/com/reandroid/dex/smali/model/SmaliPayloadSparseSwitch.java)
- [src/main/java/com/reandroid/dex/smali/model/SmaliRegisterSet.java](src/main/java/com/reandroid/dex/smali/model/SmaliRegisterSet.java)
- [src/main/java/com/reandroid/dex/smali/model/SmaliSet.java](src/main/java/com/reandroid/dex/smali/model/SmaliSet.java)
- [src/main/java/com/reandroid/dex/smali/model/SmaliValue.java](src/main/java/com/reandroid/dex/smali/model/SmaliValue.java)
- [src/main/java/com/reandroid/dex/smali/model/SmaliValueArray.java](src/main/java/com/reandroid/dex/smali/model/SmaliValueArray.java)
- [src/main/java/com/reandroid/dex/smali/model/SmaliValueBoolean.java](src/main/java/com/reandroid/dex/smali/model/SmaliValueBoolean.java)
- [src/main/java/com/reandroid/dex/smali/model/SmaliValueByte.java](src/main/java/com/reandroid/dex/smali/model/SmaliValueByte.java)
- [src/main/java/com/reandroid/dex/smali/model/SmaliValueChar.java](src/main/java/com/reandroid/dex/smali/model/SmaliValueChar.java)
- [src/main/java/com/reandroid/dex/smali/model/SmaliValueDouble.java](src/main/java/com/reandroid/dex/smali/model/SmaliValueDouble.java)
- [src/main/java/com/reandroid/dex/smali/model/SmaliValueFactory.java](src/main/java/com/reandroid/dex/smali/model/SmaliValueFactory.java)
- [src/main/java/com/reandroid/dex/smali/model/SmaliValueFloat.java](src/main/java/com/reandroid/dex/smali/model/SmaliValueFloat.java)
- [src/main/java/com/reandroid/dex/smali/model/SmaliValueInteger.java](src/main/java/com/reandroid/dex/smali/model/SmaliValueInteger.java)
- [src/main/java/com/reandroid/dex/smali/model/SmaliValueLong.java](src/main/java/com/reandroid/dex/smali/model/SmaliValueLong.java)
- [src/main/java/com/reandroid/dex/smali/model/SmaliValueNull.java](src/main/java/com/reandroid/dex/smali/model/SmaliValueNull.java)
- [src/main/java/com/reandroid/dex/smali/model/SmaliValueNumber.java](src/main/java/com/reandroid/dex/smali/model/SmaliValueNumber.java)
- [src/main/java/com/reandroid/dex/smali/model/SmaliValueSectionData.java](src/main/java/com/reandroid/dex/smali/model/SmaliValueSectionData.java)
- [src/main/java/com/reandroid/dex/smali/model/SmaliValueShort.java](src/main/java/com/reandroid/dex/smali/model/SmaliValueShort.java)
- [src/test/java/com/reandroid/dex/smali/SmaliFileNameFactoryTest.java](src/test/java/com/reandroid/dex/smali/SmaliFileNameFactoryTest.java)

</details>



This page documents how ARSCLib integrates with Smali, the human-readable assembly language for the Dalvik Virtual Machine. The Smali integration provides capabilities for reading, writing, and manipulating Smali code, enabling conversion between binary DEX files and human-readable Smali files.

For information about the DEX file structure, see [DEX File Structure](#5.2). For information about DEX refactoring capabilities, see [DEX Refactoring](#5.5).

## Overview of Smali Integration

ARSCLib provides a comprehensive set of classes for parsing and generating Smali code. These components enable:

1. Reading Smali files and converting them to DEX structures
2. Writing DEX structures as Smali files
3. Manipulating Smali code programmatically

The Smali integration is primarily built around the following key components:

```mermaid
graph TD
    A["SmaliReader"] --> B["TypeKey"]
    A --> C["MethodKey"]
    A --> D["FieldKey"]
    A --> E["StringKey"]
    
    F["SmaliWriter"] --> B
    F --> C
    F --> D
    F --> E
    
    G["SmaliWriterSetting"] --> F
    
    H["SmaliClass"] --> I["SmaliMethod"]
    H --> J["SmaliField"]
    
    I --> K["SmaliInstruction"]
    I --> L["SmaliDebugElement"]
    
    M["SmaliParseException"] --> A
```

Sources: [src/main/java/com/reandroid/dex/smali/SmaliReader.java:33-760](), [src/main/java/com/reandroid/dex/smali/SmaliWriter.java:40-547](), [src/main/java/com/reandroid/dex/key/TypeKey.java:32-653](), [src/main/java/com/reandroid/dex/key/MethodKey.java:34-452](), [src/main/java/com/reandroid/dex/key/FieldKey.java:31-288]()

## Core Components

### SmaliReader

The `SmaliReader` class is responsible for parsing Smali source code. It provides methods for reading various Smali constructs, managing positions, handling tokens, and decoding strings or numeric fields [src/main/java/com/reandroid/dex/smali/SmaliReader.java:33-760]().

```mermaid
classDiagram
    class SmaliReader {
        +ByteSource byteSource
        +int position
        +Origin origin
        +reset()
        +position(int)
        +skipWhitespacesOrComment()
        +readInteger()
        +readString(int)
        +readEscapedString(char)
        +readSimpleName()
    }
    
    class SmaliParseException {
        +String message
        +SmaliReader reader
        +static expect(SmaliReader, SmaliDirective)
        +static expect(SmaliReader, char)
    }
    
    SmaliParseException --> SmaliReader
```

Sources: [src/main/java/com/reandroid/dex/smali/SmaliReader.java:33-760](), [src/main/java/com/reandroid/dex/smali/SmaliParseException.java:22-123]()

### SmaliWriter

The `SmaliWriter` class is responsible for generating Smali source code from DEX structures. It implements `Appendable` and `Closeable` and provides tracking for indentation, line/column numbers, current register tables, and comments [src/main/java/com/reandroid/dex/smali/SmaliWriter.java:40-547]().

```mermaid
classDiagram
    class SmaliWriter {
        -Writer writer
        -int indent
        -RegistersTable currentRegistersTable
        -SmaliWriterSetting writerSetting
        +append(CharSequence)
        +newLine()
        +indentPlus()
        +indentMinus()
        +appendComment(String)
        +appendRegister(int)
    }
    
    class SmaliWriterSetting {
        -ResourceIdComment resourceIdComment
        -boolean sequentialLabel
        -boolean commentUnicodeStrings
        -boolean localRegistersCount
        +writeResourceIdComment(SmaliWriter, int)
        +writeMethodComment(SmaliWriter, MethodKey)
        +writeClassComment(SmaliWriter, TypeKey)
    }
    
    SmaliWriter --> SmaliWriterSetting
```

Sources: [src/main/java/com/reandroid/dex/smali/SmaliWriter.java:40-547](), [src/main/java/com/reandroid/dex/smali/SmaliWriterSetting.java:30-186]()

### Key Classes

The key classes represent the fundamental elements of Smali code:

- `TypeKey`: Represents a type reference (class, primitive, or array) [src/main/java/com/reandroid/dex/key/TypeKey.java:32-653]()
- `MethodKey`: Represents a method reference [src/main/java/com/reandroid/dex/key/MethodKey.java:34-452]()
- `FieldKey`: Represents a field reference [src/main/java/com/reandroid/dex/key/FieldKey.java:31-288]()
- `StringKey`: Represents a string literal [src/main/java/com/reandroid/dex/key/StringKey.java:32-323]()
- `ProtoKey`: Represents a method prototype (return type and parameters) [src/main/java/com/reandroid/dex/key/ProtoKey.java:13-248]()

```mermaid
classDiagram
    class Key {
        <<interface>>
        +TypeKey getDeclaring()
        +Iterator~Key~ contents()
        +Key replaceKey(Key, Key)
        +append(SmaliWriter)
    }
    
    class TypeKey {
        -String typeName
        +getTypeName()
        +isTypeArray()
        +isPrimitive()
        +getSimpleName()
        +getPackageName()
        +static read(SmaliReader)
    }
    
    class MethodKey {
        -TypeKey declaring
        -StringKey nameKey
        -ProtoKey proto
        +TypeKey getDeclaring()
        +StringKey getNameKey()
        +ProtoKey getProto()
        +static read(SmaliReader)
    }
    
    class FieldKey {
        -TypeKey declaring
        -StringKey name
        -TypeKey type
        +TypeKey getDeclaring()
        +StringKey getNameKey()
        +TypeKey getType()
        +static read(SmaliReader)
    }
    
    class StringKey {
        -String text
        +getString()
        +getQuoted()
        +static read(SmaliReader)
    }
    
    class ProtoKey {
        -TypeListKey parameters
        -TypeKey returnType
        +TypeKey getReturnType()
        +TypeListKey getParameters()
        +static read(SmaliReader)
    }
    
    Key <|-- TypeKey
    Key <|-- MethodKey
    Key <|-- FieldKey
    Key <|-- StringKey
    Key <|-- ProtoKey
    
    MethodKey --> TypeKey
    MethodKey --> StringKey
    MethodKey --> ProtoKey
    
    FieldKey --> TypeKey
    FieldKey --> StringKey
```

Sources: [src/main/java/com/reandroid/dex/key/Key.java:27-93](), [src/main/java/com/reandroid/dex/key/TypeKey.java:32-653](), [src/main/java/com/reandroid/dex/key/MethodKey.java:34-452](), [src/main/java/com/reandroid/dex/key/FieldKey.java:31-288](), [src/main/java/com/reandroid/dex/key/StringKey.java:32-323](), [src/main/java/com/reandroid/dex/key/ProtoKey.java:13-248]()

## Smali Model Classes

ARSCLib provides model classes that represent Smali code structures:

- `SmaliClass`: Represents a class definition [src/main/java/com/reandroid/dex/smali/model/SmaliClass.java:35-291]()
- `SmaliMethod`: Represents a method definition [src/main/java/com/reandroid/dex/smali/model/SmaliMethod.java:42-383]()
- `SmaliField`: Represents a field definition [src/main/java/com/reandroid/dex/smali/model/SmaliField.java:34-216]()

```mermaid
classDiagram
    class SmaliDef {
        <<abstract>>
        -StringKey name
        -int accessFlagsValue
        -int hiddenApiFlagsValue
        -SmaliAnnotationSet annotation
        +getKey()
        +getAccessFlagsValue()
        +setAccessFlagsValue(int)
        +getAnnotationSet()
        +setSmaliAnnotationSet(SmaliAnnotationSet)
    }
    
    class SmaliClass {
        -TypeKey superClass
        -StringKey sourceFile
        -SmaliInterfaceSet interfaces
        -SmaliFieldSet fields
        -SmaliMethodSet methods
        +TypeKey getKey()
        +TypeKey getSuperClassKey()
        +Iterator~SmaliField~ getStaticFields()
        +Iterator~SmaliField~ getInstanceFields()
        +Iterator~SmaliMethod~ getDirectMethods()
        +Iterator~SmaliMethod~ getVirtualMethods()
    }
    
    class SmaliMethod {
        -ProtoKey protoKey
        -SmaliParamSet paramSet
        -SmaliRegistersCount smaliRegistersCount
        -SmaliCodeSet codeSet
        +MethodKey getKey()
        +Iterator~SmaliInstruction~ getInstructions()
        +Iterator~SmaliDebugElement~ getDebugElements()
        +Iterator~SmaliMethodParameter~ getParameters()
    }
    
    class SmaliField {
        -TypeKey type
        -SmaliValue value
        +FieldKey getKey()
        +TypeKey getType()
        +Key getStaticValue()
        +void setStaticValue(Key)
    }
    
    SmaliDef <|-- SmaliClass
    SmaliDef <|-- SmaliMethod
    SmaliDef <|-- SmaliField
```

Sources: [src/main/java/com/reandroid/dex/smali/model/SmaliDef.java:29-178](), [src/main/java/com/reandroid/dex/smali/model/SmaliClass.java:35-291](), [src/main/java/com/reandroid/dex/smali/model/SmaliMethod.java:42-383](), [src/main/java/com/reandroid/dex/smali/model/SmaliField.java:34-216]()

## Reading Smali Code

The process of reading Smali code involves parsing the text representation and constructing the corresponding model objects. Here's how the key components work together:

1. `SmaliReader` reads the Smali source code byte/character stream [src/main/java/com/reandroid/dex/smali/SmaliReader.java:33-760]()
2. Key classes like `TypeKey`, `MethodKey`, etc. parse identifiers using `SmaliReader` [src/main/java/com/reandroid/dex/key/TypeKey.java:446-471]()
3. Model classes like `SmaliClass`, `SmaliMethod`, etc. implement parsing methods that interpret directives [src/main/java/com/reandroid/dex/smali/model/SmaliClass.java:183-197]()

```mermaid
sequenceDiagram
    participant Client
    participant Reader as SmaliReader
    participant TypeK as TypeKey
    participant MethodK as MethodKey
    participant Class as SmaliClass
    
    Client->>Reader: new SmaliReader(bytes)
    Client->>Class: parse(reader)
    Class->>Reader: skipWhitespacesOrComment()
    Class->>Reader: expect(SmaliDirective.CLASS)
    Class->>Reader: AccessFlag.parse(reader)
    Class->>TypeK: read(reader)
    TypeK->>Reader: readASCII()
    TypeK-->>Class: return TypeKey
    
    loop parseNext
        Class->>Reader: SmaliDirective.parse(reader)
        alt directive == METHOD
            Class->>MethodK: read(reader)
            MethodK->>Reader: multiple reads
            MethodK-->>Class: return MethodKey
        end
    end
    
    Class-->>Client: return SmaliClass
```

Sources: [src/main/java/com/reandroid/dex/smali/SmaliReader.java:33-760](), [src/main/java/com/reandroid/dex/key/TypeKey.java:446-471](), [src/main/java/com/reandroid/dex/key/MethodKey.java:418-427](), [src/main/java/com/reandroid/dex/smali/model/SmaliClass.java:183-197]()

## Writing Smali Code

The process of writing Smali code involves converting model objects to their text representation. Here's how the key components work together:

1. Model classes like `SmaliClass`, `SmaliMethod`, etc. implement `append(SmaliWriter)` [src/main/java/com/reandroid/dex/smali/model/SmaliClass.java:195-230](), [src/main/java/com/reandroid/dex/smali/model/SmaliMethod.java:180-198]()
2. Key classes like `TypeKey`, `MethodKey`, etc. append their representations to the stream [src/main/java/com/reandroid/dex/key/TypeKey.java:150-180]()
3. `SmaliWriter` handles formatting, indentation, and comments [src/main/java/com/reandroid/dex/smali/SmaliWriter.java:40-149]()

```mermaid
sequenceDiagram
    participant Client
    participant Writer as SmaliWriter
    participant Class as SmaliClass
    participant Method as SmaliMethod
    participant TypeK as TypeKey
    
    Client->>Writer: new SmaliWriter(writer)
    Client->>Class: append(writer)
    
    Class->>Writer: SmaliDirective.CLASS.append(writer)
    Class->>Writer: Modifier.append(writer, accessFlags)
    Class->>TypeK: getKey().append(writer)
    TypeK->>Writer: append(typeName)
    
    Class->>Writer: newLine()
    Class->>Writer: SmaliDirective.SUPER.append(writer)
    Class->>TypeK: getSuperClassKey().append(writer)
    
    Class->>Method: methods.append(writer)
    Method->>Writer: SmaliDirective.METHOD.append(writer)
    Method->>Writer: multiple appends
    
    Class-->>Client: done
```

Sources: [src/main/java/com/reandroid/dex/smali/SmaliWriter.java:40-149](), [src/main/java/com/reandroid/dex/smali/model/SmaliClass.java:195-230](), [src/main/java/com/reandroid/dex/smali/model/SmaliMethod.java:180-198]()

## Customizing Smali Output and Formatters

ARSCLib provides the `SmaliWriterSetting` class and formatters to customize the Smali output:

- Sequential label generation configuration (`sequentialLabel`) [src/main/java/com/reandroid/dex/smali/SmaliWriterSetting.java:35-55]()
- Unicode string commenting options (`commentUnicodeStrings`) [src/main/java/com/reandroid/dex/smali/SmaliWriterSetting.java:36-69]()
- Resource ID comment generation via `ResourceIdComment` [src/main/java/com/reandroid/dex/smali/formatters/ResourceIdComment.java:32-129]()
- Class and method override/implementation comments (`ClassComment`, `MethodComment`) [src/main/java/com/reandroid/dex/smali/formatters/ClassComment.java:26-100](), [src/main/java/com/reandroid/dex/smali/SmaliWriterSetting.java:113-186]()

```mermaid
classDiagram
    class SmaliWriterSetting {
        -ResourceIdComment resourceIdComment
        -List~MethodComment~ methodCommentList
        -List~ClassComment~ classCommentList
        -boolean sequentialLabel
        -boolean commentUnicodeStrings
        -boolean localRegistersCount
        -int maximumCommentLines
        -boolean enableComments
        +writeResourceIdComment(SmaliWriter, int)
        +writeMethodComment(SmaliWriter, MethodKey)
        +writeClassComment(SmaliWriter, TypeKey)
    }
    
    class ResourceIdComment {
        <<interface>>
        +void writeComment(SmaliWriter, int)
    }
    
    class ClassComment {
        <<interface>>
        +void writeComment(SmaliWriter, TypeKey)
    }
    
    SmaliWriterSetting --> ResourceIdComment
    SmaliWriterSetting --> ClassComment
```

Sources: [src/main/java/com/reandroid/dex/smali/SmaliWriterSetting.java:30-186](), [src/main/java/com/reandroid/dex/smali/formatters/ResourceIdComment.java:32-129](), [src/main/java/com/reandroid/dex/smali/formatters/ClassComment.java:26-100]()

## Handling Access Flags and Modifiers

ARSCLib provides classes to handle access flags and modifiers in Smali code:

- `AccessFlag`: Represents access modifiers like `public`, `private`, `static`, etc [src/main/java/com/reandroid/dex/common/AccessFlag.java:32-108]().
- `HiddenApiFlag`: Represents hidden API restrictions and domain flags [src/main/java/com/reandroid/dex/common/HiddenApiFlag.java:31-216]().
- `Modifier`: Base class defining bitmask values and name mappings [src/main/java/com/reandroid/dex/common/Modifier.java:25-128]().

```mermaid
classDiagram
    class Modifier {
        <<abstract>>
        -int value
        -String name
        +int getValue()
        +String getName()
        +abstract boolean isSet(int)
        +append(SmaliWriter)
    }
    
    class AccessFlag {
        -boolean validForClass
        -boolean validForMethod
        -boolean validForField
        +boolean isSet(int)
        +static Iterator~AccessFlag~ valuesOf(ElementType, int)
    }
    
    class HiddenApiFlag {
        -boolean domainFlag
        +boolean isSet(int)
        +boolean isDomainFlag()
        +static Iterator~HiddenApiFlag~ valuesOf(int)
    }
    
    Modifier <|-- AccessFlag
    Modifier <|-- HiddenApiFlag
```

Sources: [src/main/java/com/reandroid/dex/common/Modifier.java:25-128](), [src/main/java/com/reandroid/dex/common/AccessFlag.java:32-135](), [src/main/java/com/reandroid/dex/common/HiddenApiFlag.java:31-216]()

## Practical Usage Examples

### Reading a Smali File

```java
// Create a SmaliReader from a file or byte array
SmaliReader reader = new SmaliReader(FileUtil.loadBytes(file));

// Parse the Smali class
SmaliClass smaliClass = new SmaliClass();
smaliClass.parse(reader);

// Access class information
TypeKey typeKey = smaliClass.getKey();
TypeKey superClass = smaliClass.getSuperClassKey();

// Iterate through methods
Iterator<SmaliMethod> methods = smaliClass.declaredMethods();
while (methods.hasNext()) {
    SmaliMethod method = methods.next();
    MethodKey methodKey = method.getKey();
    // Process method
}
```

### Writing a Smali File

```java
// Create a SmaliWriter
StringWriter stringWriter = new StringWriter();
SmaliWriter writer = new SmaliWriter(stringWriter);

// Configure writer settings
SmaliWriterSetting setting = new SmaliWriterSetting();
setting.setEnableComments(true);
setting.setLocalRegistersCount(true);
writer.setWriterSetting(setting);

// Write the Smali class
smaliClass.append(writer);
writer.close();

// Get the Smali code as a string
String smaliCode = stringWriter.toString();
```

Sources: [src/main/java/com/reandroid/dex/smali/SmaliReader.java:33-48](), [src/main/java/com/reandroid/dex/smali/SmaliWriter.java:38-65](), [src/main/java/com/reandroid/dex/smali/model/SmaliClass.java:195-230]()

## Conclusion

ARSCLib's Smali integration provides a robust set of tools for reading, writing, and formatting Smali code. By leveraging `SmaliReader`, `SmaliWriter`, and the underlying model classes (`SmaliClass`, `SmaliMethod`, `SmaliField`), applications can seamlessly translate between binary DEX files and human-readable assembly.

Sources: [src/main/java/com/reandroid/dex/smali/SmaliReader.java:33-760](), [src/main/java/com/reandroid/dex/smali/SmaliWriter.java:40-547]()

---

# Page: DEX Refactoring

# DEX Refactoring

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/main/java/com/reandroid/dex/key/TypeKeyReference.java](src/main/java/com/reandroid/dex/key/TypeKeyReference.java)
- [src/main/java/com/reandroid/dex/refactor/Rename.java](src/main/java/com/reandroid/dex/refactor/Rename.java)
- [src/main/java/com/reandroid/dex/refactor/RenameBatch.java](src/main/java/com/reandroid/dex/refactor/RenameBatch.java)
- [src/main/java/com/reandroid/dex/refactor/RenameFactory.java](src/main/java/com/reandroid/dex/refactor/RenameFactory.java)
- [src/main/java/com/reandroid/dex/refactor/RenameFields.java](src/main/java/com/reandroid/dex/refactor/RenameFields.java)
- [src/main/java/com/reandroid/dex/refactor/RenameMethods.java](src/main/java/com/reandroid/dex/refactor/RenameMethods.java)
- [src/main/java/com/reandroid/dex/refactor/RenameTypes.java](src/main/java/com/reandroid/dex/refactor/RenameTypes.java)

</details>



This page documents the DEX refactoring capabilities in ARSCLib, located under `com.reandroid.dex.refactor`. These classes provide programmatic tools for renaming types (classes/packages), methods, and fields across DEX files, managing search-and-replace key mappings, resolving name conflicts, handling locking/unlocking, batching rename tasks, and utilizing factories.

For information about the DEX class model, see [DEX Class Model](#5.1). For details on bytecode and instructions, see [Bytecode and Instructions](#5.3) and [Smali Integration](#5.4).

---

## 1. Overview and Core Architecture

The refactoring system is built around the abstract base class `Rename<T extends Key>`, which implements `SmaliFormat` and `SmaliParser` [src/main/java/com/reandroid/dex/refactor/Rename.java:43-44](). Subclasses specialize in specific DEX elements:
- `RenameTypes`: Manages type and package renaming (`TypeKey`) [src/main/java/com/reandroid/dex/refactor/RenameTypes.java:41]()
- `RenameMethods`: Manages method renaming (`MethodKey`) [src/main/java/com/reandroid/dex/refactor/RenameMethods.java:36]()
- `RenameFields`: Manages field renaming (`FieldKey`) [src/main/java/com/reandroid/dex/refactor/RenameFields.java:29]()

```mermaid
flowchart TD
    subgraph "com.reandroid.dex.refactor"
        Rename["Rename<T extends Key>"]
        RenameTypes["RenameTypes"]
        RenameMethods["RenameMethods"]
        RenameFields["RenameFields"]
        RenameBatch["RenameBatch"]
        RenameFactory["RenameFactory"]

        Rename --> RenameTypes
        Rename --> RenameMethods
        Rename --> RenameFields
    end

    subgraph "com.reandroid.dex.key"
        TypeKey["TypeKey"]
        MethodKey["MethodKey"]
        FieldKey["FieldKey"]
    end

    RenameTypes --> TypeKey
    RenameMethods --> MethodKey
    RenameFields --> FieldKey
    RenameBatch --> Rename
    RenameFactory --> RenameTypes
    RenameFactory --> RenameMethods
    RenameFactory --> RenameFields
```
Sources: [src/main/java/com/reandroid/dex/refactor/Rename.java:43-44](), [src/main/java/com/reandroid/dex/refactor/RenameTypes.java:41](), [src/main/java/com/reandroid/dex/refactor/RenameMethods.java:36](), [src/main/java/com/reandroid/dex/refactor/RenameFields.java:29](), [src/main/java/com/reandroid/dex/refactor/RenameBatch.java:37](), [src/main/java/com/reandroid/dex/refactor/RenameFactory.java:22]()

---

## 2. Refactoring Implementations

### Type Renaming (`RenameTypes`)
`RenameTypes` coordinates class and package renaming using `TypeKey` and `PackageKey` objects [src/main/java/com/reandroid/dex/refactor/RenameTypes.java:41](). 
- It supports package-level searches via `addPackage(DexClassRepository classRepository, String search, String replace, boolean includeSubPackages)` [src/main/java/com/reandroid/dex/refactor/RenameTypes.java:77-79]().
- Configuration flags include `arrayDepth`, `renameSourceClassName`, `skipSourceRenameRootPackageClass`, `fixAccessibility`, `fixInnerSimpleName`, `fixSourceFileName`, and `renameInnerClasses` [src/main/java/com/reandroid/dex/refactor/RenameTypes.java:49-55]().

### Method Renaming (`RenameMethods`)
`RenameMethods` handles `MethodKey` transformations [src/main/java/com/reandroid/dex/refactor/RenameMethods.java:36]().
- Filters out object methods (`isObjectMethod()`) [src/main/java/com/reandroid/dex/refactor/RenameMethods.java:51-56]().
- Finds equivalent methods across class hierarchies using `classRepository.findEquivalentMethods(search)` [src/main/java/com/reandroid/dex/refactor/RenameMethods.java:64]().
- Applies updates to both `MethodId` definitions and `AnnotationItem` entries [src/main/java/com/reandroid/dex/refactor/RenameMethods.java:84-87]().

### Field Renaming (`RenameFields`)
`RenameFields` processes `FieldKey` items [src/main/java/com/reandroid/dex/refactor/RenameFields.java:29]().
- Validates that source and target types match (`search.getType().equals(replace.getType())`) [src/main/java/com/reandroid/dex/refactor/RenameFields.java:45-47]().
- Detects existing declarations via `classRepository.getDeclaredField(replaceKey, true)` [src/main/java/com/reandroid/dex/refactor/RenameFields.java:94-96]().
- Updates matching `FieldId` entries in the repository [src/main/java/com/reandroid/dex/refactor/RenameFields.java:83-88]().

```mermaid
flowchart LR
    subgraph "Rename Execution Flow"
        direction TB
        AddPair["add(classRepository, KeyPair)"]
        CheckLocked["isLocked() / Conflict Check"]
        FindEquivalent["findEquivalent...()"]
        AddToMap["keyPairMap / flippedKeyMap"]
        ApplyRepo["apply(DexClassRepository)"]
    end

    AddPair --> CheckLocked
    CheckLocked -->|Pass| FindEquivalent
    FindEquivalent --> AddToMap
    AddToMap --> ApplyRepo
```
Sources: [src/main/java/com/reandroid/dex/refactor/Rename.java:87-123](), [src/main/java/com/reandroid/dex/refactor/RenameTypes.java:77-118](), [src/main/java/com/reandroid/dex/refactor/RenameMethods.java:46-77](), [src/main/java/com/reandroid/dex/refactor/RenameFields.java:39-67]()

---

## 3. Rename Batches and Factories

### RenameBatch
`RenameBatch` groups multiple `Rename` instances together, implementing `Iterable<Rename<?>>`, `SmaliFormat`, and `SmaliParser` [src/main/java/com/reandroid/dex/refactor/RenameBatch.java:37]().
- **Merging**: `merge()` combines and reconciles class, field, and method renames into a consolidated batch [src/main/java/com/reandroid/dex/refactor/RenameBatch.java:122-129]().
- **Flipping**: `flip()` inverts search and replace keys to reverse refactoring operations [src/main/java/com/reandroid/dex/refactor/RenameBatch.java:130-138]().
- **Serialization**: `append(SmaliWriter writer)` outputs summary comments and serialized directives [src/main/java/com/reandroid/dex/refactor/RenameBatch.java:168-185]().

### RenameFactory
`RenameFactory` provides creation strategies for instantiating `Rename` objects based on `SmaliDirective` types [src/main/java/com/reandroid/dex/refactor/RenameFactory.java:22-23]().
- `DEFAULT_FACTORY`: Standard creation for class, field, and method renames [src/main/java/com/reandroid/dex/refactor/RenameFactory.java:25-40]().
- `RENAME_INNER_CLASSES_FACTORY`: Configures `RenameTypes` with `renameInnerClasses` enabled [src/main/java/com/reandroid/dex/refactor/RenameFactory.java:41-58]().

```mermaid
flowchart TD
    subgraph "RenameBatch & Factory"
        Batch["RenameBatch"]
        IterableRenames["Iterable<Rename<?>>"]
        Factory["RenameFactory"]
        DefaultFac["DEFAULT_FACTORY"]
        InnerFac["RENAME_INNER_CLASSES_FACTORY"]

        Batch --> IterableRenames
        Factory --> DefaultFac
        Factory --> InnerFac
        DefaultFac -->|SmaliDirective.CLASS| RenameTypes["RenameTypes"]
        DefaultFac -->|SmaliDirective.FIELD| RenameFields["RenameFields"]
        DefaultFac -->|SmaliDirective.METHOD| RenameMethods["RenameMethods"]
    end
```
Sources: [src/main/java/com/reandroid/dex/refactor/RenameBatch.java:37-138](), [src/main/java/com/reandroid/dex/refactor/RenameFactory.java:22-58]()

---

## 4. Conflict Resolution and Key Locking

The base `Rename` class implements strict validation to prevent circular or conflicting key renames:
- **Key Pairs & Flipping**: Each entry maintains a primary mapping (`keyPairMap`) and a flipped mapping (`flippedKeyMap`) [src/main/java/com/reandroid/dex/refactor/Rename.java:46-47]().
- **Locking Mechanism**: When a collision or duplicate target is detected, `lockKey(...)` moves the conflicting keys into `lockedKeys` and `lockedFlippedKeys`, removing them from active mappings to prevent ambiguous renames [src/main/java/com/reandroid/dex/refactor/Rename.java:124-141]().
- **Explicit Locking**: Developers can explicitly lock or unlock key pairs using `lock(KeyPair)` and `unlock(KeyPair)` [src/main/java/com/reandroid/dex/refactor/Rename.java:152-171]().

Sources: [src/main/java/com/reandroid/dex/refactor/Rename.java:43-180]()

---

## 5. Example Usage

Below is a conceptual usage pattern demonstrating how to configure and execute package and type renaming with `RenameTypes`:

```java
RenameTypes renameTypes = new RenameTypes();
renameTypes.addPackage(classRepository, "Lcom/example/oldpkg/", "Lcom/example/newpkg/", true);

if (!renameTypes.isEmpty()) {
    int modifiedCount = renameTypes.apply(classRepository);
}
```

Sources: [src/main/java/com/reandroid/dex/refactor/RenameTypes.java:41-118](), [src/main/java/com/reandroid/dex/refactor/Rename.java:43-200]()

---

# Page: R Classes and Dex Profiles

# R Classes and Dex Profiles

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/main/java/com/reandroid/dex/dexopt/DexProfileData.java](src/main/java/com/reandroid/dex/dexopt/DexProfileData.java)
- [src/main/java/com/reandroid/dex/dexopt/HotMethodRegionList.java](src/main/java/com/reandroid/dex/dexopt/HotMethodRegionList.java)
- [src/main/java/com/reandroid/dex/dexopt/MethodBitmap.java](src/main/java/com/reandroid/dex/dexopt/MethodBitmap.java)
- [src/main/java/com/reandroid/dex/dexopt/MethodBitmapElement.java](src/main/java/com/reandroid/dex/dexopt/MethodBitmapElement.java)
- [src/main/java/com/reandroid/dex/dexopt/ProfileBody.java](src/main/java/com/reandroid/dex/dexopt/ProfileBody.java)
- [src/main/java/com/reandroid/dex/dexopt/ProfileClassList.java](src/main/java/com/reandroid/dex/dexopt/ProfileClassList.java)
- [src/main/java/com/reandroid/dex/dexopt/ProfileData.java](src/main/java/com/reandroid/dex/dexopt/ProfileData.java)
- [src/main/java/com/reandroid/dex/dexopt/ProfileDataBody.java](src/main/java/com/reandroid/dex/dexopt/ProfileDataBody.java)
- [src/main/java/com/reandroid/dex/dexopt/ProfileDataFile.java](src/main/java/com/reandroid/dex/dexopt/ProfileDataFile.java)
- [src/main/java/com/reandroid/dex/dexopt/ProfileFile.java](src/main/java/com/reandroid/dex/dexopt/ProfileFile.java)
- [src/main/java/com/reandroid/dex/dexopt/ProfileMetadata.java](src/main/java/com/reandroid/dex/dexopt/ProfileMetadata.java)
- [src/main/java/com/reandroid/dex/resource/R.java](src/main/java/com/reandroid/dex/resource/R.java)
- [src/main/java/com/reandroid/dex/resource/RDeclareStyleable.java](src/main/java/com/reandroid/dex/resource/RDeclareStyleable.java)
- [src/main/java/com/reandroid/dex/resource/RStyleableType.java](src/main/java/com/reandroid/dex/resource/RStyleableType.java)
- [src/main/java/com/reandroid/dex/resource/RType.java](src/main/java/com/reandroid/dex/resource/RType.java)
- [src/main/java/com/reandroid/graph/InlineFieldIntResolver.java](src/main/java/com/reandroid/graph/InlineFieldIntResolver.java)
- [src/main/java/com/reandroid/graph/cleaners/UnusedFieldsCleaner.java](src/main/java/com/reandroid/graph/cleaners/UnusedFieldsCleaner.java)
- [src/main/java/com/reandroid/graph/cleaners/UnusedMethodsCleaner.java](src/main/java/com/reandroid/graph/cleaners/UnusedMethodsCleaner.java)

</details>



## Purpose and Scope
This page details the implementation of resource class models (`R` and `RDeclareStyleable`) that bridge compiled DEX bytecode resource references with binary resource tables (`resources.arsc`), as well as the support for Android Runtime (ART) profile and profile metadata files (`baseline.prof` and `baseline.profm`) used during dexopt optimization.

---

## 1. R Class Resource Models (`com.reandroid.dex.resource`)

ARSCLib models the standard Android `R` class structure found in compiled DEX files, allowing bi-directional navigation, inspection, and manipulation of resource identifiers (`int` fields grouped by type, such as `R.string`, `R.layout`, and `R.styleable`).

The root resource class is modeled by the `R` class [src/main/java/com/reandroid/dex/resource/R.java:33-36](), which inspects a `DexClass` and loads nested resource type classes using `loadTypes()` and `createWithCheck()` [src/main/java/com/reandroid/dex/resource/R.java:69-91]().

```mermaid
graph TD
  subgraph "Code Entity Space"
    R["R (com.reandroid.dex.resource.R)"] --> RType["RType (com.reandroid.dex.resource.RType)"]
    R --> RStyleableType["RStyleableType (com.reandroid.dex.resource.RStyleableType)"]
    RStyleableType --> RDeclareStyleable["RDeclareStyleable (com.reandroid.dex.resource.RDeclareStyleable)"]
    RDeclareStyleable --> TableBlock["TableBlock (com.reandroid.arsc.chunk.TableBlock)"]
    TableBlock --> ResourceEntry["ResourceEntry (com.reandroid.arsc.model.ResourceEntry)"]
  end
```
*Figure 1: R class resource modeling and resolution hierarchy bridging DEX and resource tables.*

Sources: 
- `src/main/java/com/reandroid/dex/resource/R.java` [src/main/java/com/reandroid/dex/resource/R.java:33-91]()
- `src/main/java/com/reandroid/dex/resource/RDeclareStyleable.java` [src/main/java/com/reandroid/dex/resource/RDeclareStyleable.java:47-75]()

### Styleable Attributes (`RDeclareStyleable`)
`RDeclareStyleable` extends `RStyleableItem` to model `declare-styleable` resource arrays [src/main/java/com/reandroid/dex/resource/RDeclareStyleable.java:47-52](). It inspects static class constructors (`<clinit>`) and `sput-object` instructions to discover attribute ID arrays via `InsArrayData` or `PrimitiveArrayFillSequence` [src/main/java/com/reandroid/dex/resource/RDeclareStyleable.java:77-91](). 

When converting to a high-level `DeclareStyleable` model or serializing to XML, it resolves each integer reference back to a `ResourceEntry` using the associated `TableBlock` [src/main/java/com/reandroid/dex/resource/RDeclareStyleable.java:55-75](), extracting attribute formats such as flags, references, or dimensions [src/main/java/com/reandroid/dex/resource/RDeclareStyleable.java:156-165]().

Sources:
- `src/main/java/com/reandroid/dex/resource/RDeclareStyleable.java` [src/main/java/com/reandroid/dex/resource/RDeclareStyleable.java:47-165]()

---

## 2. ART Profile and Dexopt File Support (`com.reandroid.dex.dexopt`)

Android ART profile files (`baseline.prof`) and profile metadata files (`baseline.profm`) provide optimization hints to the ART runtime regarding hot methods, startup execution graphs, and class resolution. ARSCLib provides full reading, writing, JSON conversion, and dex linking support for these binary structures.

### Profile File Architecture
The root container for profile data is `ProfileFile`, which manages profile magic numbers, versions, and profile bodies [src/main/java/com/reandroid/dex/dexopt/ProfileFile.java:35-45](). `ProfileBody` coordinates file-specific data blocks [src/main/java/com/reandroid/dex/dexopt/ProfileBody.java:29-40](), while `ProfileMetadata` links profile classes to `DexFile` instances [src/main/java/com/reandroid/dex/dexopt/ProfileMetadata.java:27-63]().

```mermaid
graph TD
  subgraph "Code Entity Space"
    ProfileFile["ProfileFile (com.reandroid.dex.dexopt.ProfileFile)"] --> ProfileMagic["ProfileMagic"]
    ProfileFile --> ProfileVersion["ProfileVersion"]
    ProfileFile --> ProfileBody["ProfileBody (com.reandroid.dex.dexopt.ProfileBody)"]
    ProfileBody --> DexProfileData["DexProfileData"]
    DexProfileData --> ProfileMetadata["ProfileMetadata (com.reandroid.dex.dexopt.ProfileMetadata)"]
    DexProfileData --> MethodBitmap["MethodBitmap (com.reandroid.dex.dexopt.MethodBitmap)"]
    MethodBitmap --> MethodBitmapElement["MethodBitmapElement (com.reandroid.dex.dexopt.MethodBitmapElement)"]
    MethodBitmapElement --> MethodKey["MethodKey (com.reandroid.dex.key.MethodKey)"]
    MethodBitmapElement --> DexFile["DexFile (com.reandroid.dex.model.DexFile)"]
  end
```
*Figure 2: ART profile file components and DEX method linkage architecture.*

Sources:
- `src/main/java/com/reandroid/dex/dexopt/ProfileFile.java` [src/main/java/com/reandroid/dex/dexopt/ProfileFile.java:35-45]()
- `src/main/java/com/reandroid/dex/dexopt/ProfileBody.java` [src/main/java/com/reandroid/dex/dexopt/ProfileBody.java:29-40]()
- `src/main/java/com/reandroid/dex/dexopt/ProfileMetadata.java` [src/main/java/com/reandroid/dex/dexopt/ProfileMetadata.java:27-63]()
- `src/main/java/com/reandroid/dex/dexopt/MethodBitmap.java` [src/main/java/com/reandroid/dex/dexopt/MethodBitmap.java:35-50]()
- `src/main/java/com/reandroid/dex/dexopt/MethodBitmapElement.java` [src/main/java/com/reandroid/dex/dexopt/MethodBitmapElement.java:27-36]()

### Method Bitmaps and Regions
- **`MethodBitmap`**: Manages startup and post-startup boolean states for methods using `BooleanList` containers backed by a bit-level representation (`BitItem`) [src/main/java/com/reandroid/dex/dexopt/MethodBitmap.java:35-50](). It synchronizes sizes with `DexFile` method ID counts [src/main/java/com/reandroid/dex/dexopt/MethodBitmap.java:130-137]().
- **`MethodBitmapElement`**: Represents an individual method's flags (`STARTUP`, `POST_STARTUP`), mapping indices to `MethodKey` references within a `DexFile` [src/main/java/com/reandroid/dex/dexopt/MethodBitmapElement.java:27-87]().
- **`HotMethodRegionList`**: Manages sorted collections of hot method regions with delta-encoded method indices (`diffWithLastMethodDexIndex`) [src/main/java/com/reandroid/dex/dexopt/HotMethodRegionList.java:28-84]().

Sources:
- `src/main/java/com/reandroid/dex/dexopt/MethodBitmap.java` [src/main/java/com/reandroid/dex/dexopt/MethodBitmap.java:35-142]()
- `src/main/java/com/reandroid/dex/dexopt/MethodBitmapElement.java` [src/main/java/com/reandroid/dex/dexopt/MethodBitmapElement.java:27-87]()
- `src/main/java/com/reandroid/dex/dexopt/HotMethodRegionList.java` [src/main/java/com/reandroid/dex/dexopt/HotMethodRegionList.java:28-84]()

---

# Page: Utility Systems

# Utility Systems

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/main/java/com/reandroid/arsc/value/Value.java](src/main/java/com/reandroid/arsc/value/Value.java)
- [src/main/java/com/reandroid/arsc/value/ValueType.java](src/main/java/com/reandroid/arsc/value/ValueType.java)
- [src/main/java/com/reandroid/graphics/AndroidColor.java](src/main/java/com/reandroid/graphics/AndroidColor.java)
- [src/main/java/com/reandroid/utils/HexUtil.java](src/main/java/com/reandroid/utils/HexUtil.java)
- [src/main/java/com/reandroid/utils/NumbersUtil.java](src/main/java/com/reandroid/utils/NumbersUtil.java)
- [src/main/java/com/reandroid/utils/ObjectsUtil.java](src/main/java/com/reandroid/utils/ObjectsUtil.java)
- [src/main/java/com/reandroid/utils/StringsUtil.java](src/main/java/com/reandroid/utils/StringsUtil.java)
- [src/main/java/com/reandroid/utils/collection/ComputeIterator.java](src/main/java/com/reandroid/utils/collection/ComputeIterator.java)
- [src/main/java/com/reandroid/utils/collection/IndexIterator.java](src/main/java/com/reandroid/utils/collection/IndexIterator.java)
- [src/main/java/com/reandroid/utils/collection/SwapListener.java](src/main/java/com/reandroid/utils/collection/SwapListener.java)
- [src/main/java/com/reandroid/utils/collection/Swappable.java](src/main/java/com/reandroid/utils/collection/Swappable.java)
- [src/test/java/com/reandroid/utils/StringsUtilTest.java](src/test/java/com/reandroid/utils/StringsUtilTest.java)

</details>



The ARSCLib utility systems provide foundational support for core library operations, handling common low-level concerns such as binary block abstraction, string processing, number manipulation, collections, iterators, JSON serialization, and stream helpers. These classes enable higher-level components to focus entirely on APK, DEX, and resource table processing.

As a parent page, this section offers a high-level overview of the utility subsystems. For detailed architectural breakdowns and advanced implementations, refer to the respective child pages:
- For block hierarchies and memory alignment, see [Block System](#6.1).
- For text, number, hexadecimal, object utilities, and color formatting, see [String and Number Utilities](#6.2).
- For custom collection wrappers, mapping structures, and iterator decorators, see [Collections and Iterators](#6.3).
- For bundled JSON serialization and stream/file helpers, see [JSON and IO Helpers](#6.4).

## Overview of Utility Subsystems

The utility architecture bridges raw data parsing and structured resource management via modular helper classes.

Title: Utility Subsystems Overview
```mermaid
graph TD
    subgraph "UtilitySpace"
        StringUtils["StringsUtil"]
        NumberUtils["NumbersUtil"]
        HexUtils["HexUtil"]
        ObjectUtils["ObjectsUtil"]
        ValueTypeEnum["ValueType"]
        ColorClass["AndroidColor"]
    end
    
    NumberUtils --> StringUtils
    HexUtils --> StringUtils
    ValueTypeEnum --> ColorClass
    ColorClass --> HexUtils
```

Sources:
- [src/main/java/com/reandroid/utils/StringsUtil.java:1-35]()
- [src/main/java/com/reandroid/utils/NumbersUtil.java:16-30]()
- [src/main/java/com/reandroid/utils/HexUtil.java:16-35]()
- [src/main/java/com/reandroid/utils/ObjectsUtil.java:16-30]()
- [src/main/java/com/reandroid/graphics/AndroidColor.java:25-45]()
- [src/main/java/com/reandroid/arsc/value/ValueType.java:24-42]()

## 6.1 Block System

The Block System forms the backbone of ARSCLib's memory and serialization model. Classes inherit from abstract base blocks, array containers, and list containers to manage byte arrays and stream parsing automatically. 

For complete details on block structures, readers, headers, and alignment, see [Block System](#6.1).

Sources:
- [src/main/java/com/reandroid/utils/collection/Swappable.java:18-20]()

## 6.2 String and Number Utilities

String and number utilities provide specialized helpers for validation, conversion, and formatting. `StringsUtil` handles ASCII conversions [src/main/java/com/reandroid/utils/StringsUtil.java:28-35]() and character tests [src/main/java/com/reandroid/utils/StringsUtil.java:120-140](), while `NumbersUtil` manages bit widths, unsigned masks, and signed conversions [src/main/java/com/reandroid/utils/NumbersUtil.java:20-58](). `HexUtil` offers robust hex encoding and decoding [src/main/java/com/reandroid/utils/HexUtil.java:19-66](), and `AndroidColor` parses color resource values [src/main/java/com/reandroid/graphics/AndroidColor.java:25-46]().

For complete details on string manipulation, numeric transforms, objects, and color utilities, see [String and Number Utilities](#6.2).

Title: String and Number Utilities Architecture
```mermaid
graph TD
    subgraph "CodeSpace"
        SU["StringsUtil"]
        NU["NumbersUtil"]
        HU["HexUtil"]
        OU["ObjectsUtil"]
        AC["AndroidColor"]
    end
    
    SU -->|"Uses"| OU
    NU -->|"BitWidth"| HU
    HU -->|"HexChar"| SU
    AC -->|"ToHexString"| HU
```

Sources:
- [src/main/java/com/reandroid/utils/StringsUtil.java:24-35]()
- [src/main/java/com/reandroid/utils/NumbersUtil.java:20-58]()
- [src/main/java/com/reandroid/utils/HexUtil.java:19-88]()
- [src/main/java/com/reandroid/utils/ObjectsUtil.java:18-32]()
- [src/main/java/com/reandroid/graphics/AndroidColor.java:25-46]()

## 6.3 Collections and Iterators

ARSCLib implements custom collections and iterator decorators to optimize traversal performance over resource structures. Implementations such as `IndexIterator` [src/main/java/com/reandroid/utils/collection/IndexIterator.java:22-30]() and `ComputeIterator` [src/main/java/com/reandroid/utils/collection/ComputeIterator.java:23-32]() avoid unnecessary object allocations during resource filtering and transformations.

For complete details on custom collections, sorting, swappable interfaces, and iterator decorators, see [Collections and Iterators](#6.3).

Sources:
- [src/main/java/com/reandroid/utils/collection/IndexIterator.java:22-79]()
- [src/main/java/com/reandroid/utils/collection/ComputeIterator.java:23-69]()
- [src/main/java/com/reandroid/utils/collection/SwapListener.java:18-25]()
- [src/main/java/com/reandroid/utils/collection/Swappable.java:18-20]()

## 6.4 JSON and IO Helpers

The library embeds lightweight JSON serialization mechanisms and stream/file helpers to support exporting resource tables, manifests, and module trees into human-readable configuration formats.

For complete details on bundled JSON implementations, resource serialization, and I/O streams, see [JSON and IO Helpers](#6.4).

Sources:
- [src/main/java/com/reandroid/utils/StringsUtil.java:1-25]()

---

# Page: Block System

# Block System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/main/java/com/reandroid/archive/block/LengthPrefixedBlock.java](src/main/java/com/reandroid/archive/block/LengthPrefixedBlock.java)
- [src/main/java/com/reandroid/archive/block/LengthPrefixedList.java](src/main/java/com/reandroid/archive/block/LengthPrefixedList.java)
- [src/main/java/com/reandroid/arsc/array/ShortOffsetArray.java](src/main/java/com/reandroid/arsc/array/ShortOffsetArray.java)
- [src/main/java/com/reandroid/arsc/base/Block.java](src/main/java/com/reandroid/arsc/base/Block.java)
- [src/main/java/com/reandroid/arsc/base/BlockArray.java](src/main/java/com/reandroid/arsc/base/BlockArray.java)
- [src/main/java/com/reandroid/arsc/base/BlockDiff.java](src/main/java/com/reandroid/arsc/base/BlockDiff.java)
- [src/main/java/com/reandroid/arsc/base/BlockLocator.java](src/main/java/com/reandroid/arsc/base/BlockLocator.java)
- [src/main/java/com/reandroid/arsc/base/DirectStreamReader.java](src/main/java/com/reandroid/arsc/base/DirectStreamReader.java)
- [src/main/java/com/reandroid/arsc/container/BlockList.java](src/main/java/com/reandroid/arsc/container/BlockList.java)
- [src/main/java/com/reandroid/arsc/container/CountedBlockList.java](src/main/java/com/reandroid/arsc/container/CountedBlockList.java)
- [src/main/java/com/reandroid/arsc/container/PackageBody.java](src/main/java/com/reandroid/arsc/container/PackageBody.java)
- [src/main/java/com/reandroid/arsc/header/HeaderBlock.java](src/main/java/com/reandroid/arsc/header/HeaderBlock.java)
- [src/main/java/com/reandroid/arsc/header/InfoHeader.java](src/main/java/com/reandroid/arsc/header/InfoHeader.java)
- [src/main/java/com/reandroid/arsc/header/SpecHeader.java](src/main/java/com/reandroid/arsc/header/SpecHeader.java)
- [src/main/java/com/reandroid/arsc/header/StringPoolHeader.java](src/main/java/com/reandroid/arsc/header/StringPoolHeader.java)
- [src/main/java/com/reandroid/arsc/header/TypeHeader.java](src/main/java/com/reandroid/arsc/header/TypeHeader.java)
- [src/main/java/com/reandroid/arsc/io/BlockReader.java](src/main/java/com/reandroid/arsc/io/BlockReader.java)
- [src/main/java/com/reandroid/arsc/item/AlignItem.java](src/main/java/com/reandroid/arsc/item/AlignItem.java)
- [src/main/java/com/reandroid/arsc/item/BlockItem.java](src/main/java/com/reandroid/arsc/item/BlockItem.java)
- [src/main/java/com/reandroid/arsc/item/ByteArray.java](src/main/java/com/reandroid/arsc/item/ByteArray.java)
- [src/main/java/com/reandroid/arsc/item/ByteItem.java](src/main/java/com/reandroid/arsc/item/ByteItem.java)
- [src/main/java/com/reandroid/arsc/item/IntegerItem.java](src/main/java/com/reandroid/arsc/item/IntegerItem.java)
- [src/main/java/com/reandroid/arsc/item/LongItem.java](src/main/java/com/reandroid/arsc/item/LongItem.java)
- [src/main/java/com/reandroid/arsc/item/ShortItem.java](src/main/java/com/reandroid/arsc/item/ShortItem.java)
- [src/test/java/com/reandroid/TestUtils.java](src/test/java/com/reandroid/TestUtils.java)
- [src/test/java/com/reandroid/apk/ApkModuleCoderTest.java](src/test/java/com/reandroid/apk/ApkModuleCoderTest.java)

</details>



The Block System is a fundamental abstraction in ARSCLib that provides a hierarchical structure for handling binary data in Android resource files. It serves as the foundation for representing and manipulating various components of APK files, including resource tables, XML files, and DEX files.

This document explains the core `Block` abstraction, its hierarchy, container types (`BlockList`, `BlockArray`), leaf items (`BlockItem`, `AlignItem`), readers (`BlockReader`), chunk headers (`HeaderBlock`), and how it enables binary data manipulation throughout the library.

Sources: `[src/main/java/com/reandroid/arsc/base/Block.java:26-110]()`, `[src/main/java/com/reandroid/arsc/container/BlockList.java:38-218]()`, `[src/main/java/com/reandroid/arsc/item/BlockItem.java:26-165]()`

## Core Concepts

The Block system provides a unified approach to:
1. Reading and writing binary data streams via `BlockReader` and `OutputStream`.
2. Maintaining hierarchical parent-child relationships and indices `[src/main/java/com/reandroid/arsc/base/Block.java:27-98]()`.
3. Navigating structure nodes and calculating byte counts / offsets `[src/main/java/com/reandroid/arsc/base/Block.java:33-42]()`.
4. Aligning chunk padding through `AlignItem`.

```mermaid
graph TD
    subgraph "Block Hierarchy"
        Block["Block"] --> BlockItem["BlockItem"]
        Block --> BlockList["BlockList"]
        BlockList --> BlockArray["BlockArray"]
        BlockList --> CountedBlockList["CountedBlockList"]
        BlockItem --> AlignItem["AlignItem"]
        BlockItem --> ByteArray["ByteArray"]
        BlockItem --> IntegerItem["IntegerItem"]
        BlockItem --> ShortItem["ShortItem"]
    end
```
Sources: `[src/main/java/com/reandroid/arsc/base/Block.java:26-28]()`, `[src/main/java/com/reandroid/arsc/container/BlockList.java:38-38]()`, `[src/main/java/com/reandroid/arsc/base/BlockArray.java:28-29]()`, `[src/main/java/com/reandroid/arsc/item/BlockItem.java:26-26]`, `[src/main/java/com/reandroid/arsc/item/AlignItem.java:24-24]`

## Block Base Class

The `Block` abstract class (`[src/main/java/com/reandroid/arsc/base/Block.java:26-42]`) is the root of the hierarchy. It provides core operations for calculating sizes, reading/writing bytes, and tracking position within a parent container.

```mermaid
classDiagram
    class Block {
        -int mIndex
        -Block mParent
        -boolean mNull
        -BlockLoad mBlockLoad
        +getBytes() byte[]
        +countBytes() int
        +countUpTo(Block) int
        +locateBlock(int) BlockLocator.Result
        +readBytes(BlockReader) void
        +writeBytes(OutputStream) int
        +isNull() boolean
        +setNull(boolean) void
        +getIndex() int
        +setIndex(int) void
        +getParent() Block
        +setParent(Block) void
    }
```
Sources: `[src/main/java/com/reandroid/arsc/base/Block.java:26-110]()`

### Key Methods and Fields
- **`getBytes()` / `countBytes()`**: Abstract methods implemented by subclasses to retrieve or measure raw payload bytes `[src/main/java/com/reandroid/arsc/base/Block.java:31-32]()`.
- **`readBytes(BlockReader)` / `writeBytes(OutputStream)`**: Final wrappers that invoke `onReadBytes` and `onWriteBytes` while notifying load hooks `[src/main/java/com/reandroid/arsc/base/Block.java:44-68]()`.
- **`countUpTo(Block)` / `locateBlock(int)`**: Traverses children to find byte offsets or identify specific blocks `[src/main/java/com/reandroid/arsc/base/Block.java:33-42]()`.
- **Parent & Index Tracking**: `mParent` points to the container block, and `mIndex` tracks its position in the list `[src/main/java/com/reandroid/arsc/base/Block.java:27-28]()`.

Sources: `[src/main/java/com/reandroid/arsc/base/Block.java:26-110]()`

## Block Containers

Containers manage aggregations of blocks, enabling dynamic sizing and hierarchical operations.

### BlockList

`BlockList` extends `Block` to manage an ordered collection of child blocks backed by an `ArrayCollection` `[src/main/java/com/reandroid/arsc/container/BlockList.java:38-40]()`.

```mermaid
classDiagram
    class BlockList {
        -ArrayCollection~T~ mItems
        -Creator~T~ mCreator
        +get(int) T
        +size() int
        +add(T) boolean
        +remove(int) T
        +setSize(int, boolean) void
        +setElements(T[]) void
        +createAt(int) T
        +createNext() T
        +sort(Comparator) boolean
    }
```
Sources: `[src/main/java/com/reandroid/arsc/container/BlockList.java:38-218]()`

- **Creators**: Uses a `Creator` interface to instantiate new child elements automatically on demand `[src/main/java/com/reandroid/arsc/container/BlockList.java:52-61]()`.
- **Element Management**: Provides `createAt(int)`, `createNext()`, and sorting functions that update child indices `[src/main/java/com/reandroid/arsc/container/BlockList.java:107-217]()`.

Sources: `[src/main/java/com/reandroid/arsc/container/BlockList.java:38-218]()`

### BlockArray

`BlockArray` extends `BlockList` and implements `Creator` and `ArraySupplier` to manage homogeneous arrays of blocks `[src/main/java/com/reandroid/arsc/base/BlockArray.java:28-29]()`.

```mermaid
classDiagram
    class BlockArray {
        +onReadBytes(BlockReader) void
        +setSize(int) void
        +removeAllNull(int) void
        +listItems(boolean) Iterable~T~
        +countNonNull() int
        +indexOf(Object) int
        +lastIndexOf(Object) int
        +iterator(boolean) Iterator~T~
    }
```
Sources: `[src/main/java/com/reandroid/arsc/base/BlockArray.java:28-121]()`

- **Null Handling**: Includes methods like `removeAllNull(int)` and filters for iterating over non-null block instances `[src/main/java/com/reandroid/arsc/base/BlockArray.java:53-120]()`.

Sources: `[src/main/java/com/reandroid/arsc/base/BlockArray.java:28-121]()`

## Block Items

Block items represent primitive or fixed-size data items.

### BlockItem & Primitive Items

`BlockItem` manages a raw `byte[]` buffer and handles reading/writing raw streams `[src/main/java/com/reandroid/arsc/item/BlockItem.java:26-165]()`. Subclasses such as `IntegerItem`, `ShortItem`, and `ByteArray` provide typed accessors.

```mermaid
classDiagram
    class BlockItem {
        -byte[] mBytes
        +countBytes() int
        +getBytes() byte[]
        +onReadBytes(BlockReader) void
        +onWriteBytes(OutputStream) int
        +readBytes(InputStream) int
    }
    class ByteArray {
        +add(byte[]) void
        +set(byte[]) void
        +getInteger(int) int
        +putInteger(int, int) void
    }
    class IntegerItem {
        -boolean bigEndian
        -int mCache
        +set(int) void
        +get() int
    }
    BlockItem <|-- ByteArray
    BlockItem <|-- IntegerItem
```
Sources: `[src/main/java/com/reandroid/arsc/item/BlockItem.java:26-165]()`, `[src/main/java/com/reandroid/arsc/item/ByteArray.java:21-228]()`, `[src/main/java/com/reandroid/arsc/item/IntegerItem.java:23-87]()`

### AlignItem

`AlignItem` manages byte alignment padding within binary streams `[src/main/java/com/reandroid/arsc/item/AlignItem.java:24-155]()`.

```mermaid
classDiagram
    class AlignItem {
        -byte fill
        -int alignment
        -boolean readable
        +align(Block) int
        +align(long) int
        +alignSafe(BlockReader) void
        +setFill(byte) void
        +setAlignment(int) void
    }
    BlockItem <|-- AlignItem
```
Sources: `[src/main/java/com/reandroid/arsc/item/AlignItem.java:24-155]()`

- Calculates padding via `align(int alignment, long value)` to ensure chunks adhere to 4-byte or custom boundaries `[src/main/java/com/reandroid/arsc/item/AlignItem.java:141-152]()`.

Sources: `[src/main/java/com/reandroid/arsc/item/AlignItem.java:24-155]()`

## Readers and Headers

### BlockReader

`BlockReader` extends `InputStream` to provide random-access reading, buffering, and helper methods for primitive types and chunk headers `[src/main/java/com/reandroid/arsc/io/BlockReader.java:24-318]()`.

```mermaid
classDiagram
    class BlockReader {
        -byte[] BUFFER
        -int mPosition
        +readShort() short
        +readInteger() int
        +readHeaderBlock() InfoHeader
        +seek(int) void
        +create(int, int) BlockReader
    }
```
Sources: `[src/main/java/com/reandroid/arsc/io/BlockReader.java:24-318]()`

### HeaderBlock

`HeaderBlock` represents standard Android binary chunk headers (`type`, `headerSize`, `chunkSize`), handling extra padding and header validation `[src/main/java/com/reandroid/arsc/header/HeaderBlock.java:35-237]()`.

```mermaid
classDiagram
    class HeaderBlock {
        -ShortItem mType
        -ShortItem mHeaderSize
        -IntegerItem mChunkSize
        -ByteArray extraBytes
        +getChunkType() ChunkType
        +getHeaderSize() int
        +getChunkSize() int
        +refreshHeader() void
    }
```
Sources: `[src/main/java/com/reandroid/arsc/header/HeaderBlock.java:35-237]()`

Sources: `[src/main/java/com/reandroid/arsc/io/BlockReader.java:24-318]()`, `[src/main/java/com/reandroid/arsc/header/HeaderBlock.java:35-237]()`

---

# Page: String and Number Utilities

# String and Number Utilities

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/main/java/com/reandroid/arsc/value/Value.java](src/main/java/com/reandroid/arsc/value/Value.java)
- [src/main/java/com/reandroid/arsc/value/ValueType.java](src/main/java/com/reandroid/arsc/value/ValueType.java)
- [src/main/java/com/reandroid/graphics/AndroidColor.java](src/main/java/com/reandroid/graphics/AndroidColor.java)
- [src/main/java/com/reandroid/utils/HexUtil.java](src/main/java/com/reandroid/utils/HexUtil.java)
- [src/main/java/com/reandroid/utils/NumbersUtil.java](src/main/java/com/reandroid/utils/NumbersUtil.java)
- [src/main/java/com/reandroid/utils/ObjectsStore.java](src/main/java/com/reandroid/utils/ObjectsStore.java)
- [src/main/java/com/reandroid/utils/ObjectsUtil.java](src/main/java/com/reandroid/utils/ObjectsUtil.java)
- [src/main/java/com/reandroid/utils/StringsUtil.java](src/main/java/com/reandroid/utils/StringsUtil.java)
- [src/main/java/com/reandroid/utils/collection/ComputeIterator.java](src/main/java/com/reandroid/utils/collection/ComputeIterator.java)
- [src/main/java/com/reandroid/utils/collection/IndexIterator.java](src/main/java/com/reandroid/utils/collection/IndexIterator.java)
- [src/main/java/com/reandroid/utils/collection/SwapListener.java](src/main/java/com/reandroid/utils/collection/SwapListener.java)
- [src/main/java/com/reandroid/utils/collection/Swappable.java](src/main/java/com/reandroid/utils/collection/Swappable.java)
- [src/test/java/com/reandroid/utils/StringsUtilTest.java](src/test/java/com/reandroid/utils/StringsUtilTest.java)

</details>



This page documents the utility classes in ARSCLib that provide helper functions for string, number, hexadecimal, object pooling, and color manipulation. These utilities are used throughout the codebase to handle common operations on strings, numbers, bitwise fields, and object containers.

## Overview

The String and Number Utilities system consists of several utility classes that provide static methods for common operations:

1. `StringsUtil` - String manipulation, validation, case checking, and ASCII conversions (`com.reandroid.utils.StringsUtil`) [src/main/java/com/reandroid/utils/StringsUtil.java:24-827]()
2. `NumbersUtil` - Numeric operations, bit-width calculations, and bitfield extraction/insertion (`com.reandroid.utils.NumbersUtil`) [src/main/java/com/reandroid/utils/NumbersUtil.java:18-157]()
3. `HexUtil` - Hexadecimal conversion, formatting, and parsing (`com.reandroid.utils.HexUtil`) [src/main/java/com/reandroid/utils/HexUtil.java:18-314]()
4. `ObjectsUtil` - Object comparison, hashing utilities, and type casting (`com.reandroid.utils.ObjectsUtil`) [src/main/java/com/reandroid/utils/ObjectsUtil.java:18-127]()
5. `ObjectsStore` - Lightweight object container minimizing List creation overhead (`com.reandroid.utils.ObjectsStore`) [src/main/java/com/reandroid/utils/ObjectsStore.java:34-341]()
6. Color Utilities (`AndroidColor` and color value types) for ARGB/RGB color decoding and encoding [src/main/java/com/reandroid/graphics/AndroidColor.java:25-646](), [src/main/java/com/reandroid/arsc/value/ValueType.java:24-148]()

Sources: [src/main/java/com/reandroid/utils/StringsUtil.java:24-827](), [src/main/java/com/reandroid/utils/NumbersUtil.java:18-157](), [src/main/java/com/reandroid/utils/HexUtil.java:18-314](), [src/main/java/com/reandroid/utils/ObjectsUtil.java:18-127](), [src/main/java/com/reandroid/utils/ObjectsStore.java:34-341](), [src/main/java/com/reandroid/graphics/AndroidColor.java:25-646]()

## Key Components

The following diagram bridges natural language functional concepts to concrete code entities within ARSCLib's utility package.

```mermaid
graph TD
    subgraph "Natural Language & Code Entity Mapping"
        Validation["String Validation" --> StringsUtil_isDigits["StringsUtil.isDigits()"]]
        BitMath["Bit Manipulation" --> NumbersUtil_getUInt["NumbersUtil.getUInt()"]]
        HexConversion["Hex Formatting" --> HexUtil_toHex8["HexUtil.toHex8()"]]
        ObjectHolding["Object Container" --> ObjectsStore_isEmpty["ObjectsStore.isEmpty()"]]
        ColorMgmt["Color Handling" --> AndroidColor_toHexString["AndroidColor.toHexString()"]]
    end
```

Sources: [src/main/java/com/reandroid/utils/StringsUtil.java:36-47](), [src/main/java/com/reandroid/utils/NumbersUtil.java:20-22](), [src/main/java/com/reandroid/utils/HexUtil.java:46-48](), [src/main/java/com/reandroid/utils/ObjectsStore.java:36-44](), [src/main/java/com/reandroid/graphics/AndroidColor.java:218-237]()

## StringsUtil

The `StringsUtil` class provides a comprehensive set of methods for string manipulation, validation, and conversion [src/main/java/com/reandroid/utils/StringsUtil.java:24-827]().

### String Validation Methods

`StringsUtil` offers various methods to validate string content:

| Method | Description |
|--------|-------------|
| `isEmpty(String)` | Checks if a string is null or empty |
| `isDigits(String)` | Checks if a string contains only digits [src/main/java/com/reandroid/utils/StringsUtil.java:36-47]() |
| `isAz(String)` | Checks if a string contains only alphabetic characters [src/main/java/com/reandroid/utils/StringsUtil.java:72-83]() |
| `isAzOrDigits(String)` | Checks if a string contains only alphanumeric characters [src/main/java/com/reandroid/utils/StringsUtil.java:60-71]() |
| `isLowerAZ(String)` | Checks if a string contains only lowercase letters [src/main/java/com/reandroid/utils/StringsUtil.java:84-95]() |
| `isUpperAZ(String)` | Checks if a string contains only uppercase letters [src/main/java/com/reandroid/utils/StringsUtil.java:96-107]() |
| `isWhiteSpace(String)` | Checks if a string contains only whitespace characters [src/main/java/com/reandroid/utils/StringsUtil.java:141-143]() |

Sources: [src/main/java/com/reandroid/utils/StringsUtil.java:36-171]()

### String Manipulation Methods

The class provides methods for common string manipulation tasks, such as character removal (`remove`) [src/main/java/com/reandroid/utils/StringsUtil.java:210-224]() and whitespace skipping (`skipWhitespace`) [src/main/java/com/reandroid/utils/StringsUtil.java:144-155]().

Sources: [src/main/java/com/reandroid/utils/StringsUtil.java:144-224]()

Sources: [src/main/java/com/reandroid/utils/StringsUtil.java:24-827]()

## NumbersUtil

The `NumbersUtil` class provides utility methods for numeric operations, bit manipulation, and mathematical functions [src/main/java/com/reandroid/utils/NumbersUtil.java:18-157]().

### Bit Manipulation and Ranges

Methods for working with bits and binary values:

```mermaid
flowchart TD
    subgraph "Bit Operations"
        GetUInt["NumbersUtil.getUInt(int value, int start, int bitCount)"] --> ExtractBits["Extract bits from value"]
        SetUInt["NumbersUtil.setUInt(int out, int value, int start, int bitCount)"] --> InsertBits["Insert bits into value"]
        BitCount["NumbersUtil.bitCount(int i)"] --> CountSetBits["Count number of set bits"]
    end
    
    subgraph "Signed/Unsigned Conversion"
        ToSigned["NumbersUtil.toSigned(int bitsCount, long unsigned)"] --> ConvertToSigned["Convert unsigned to signed long"]
        ToSignedInt["NumbersUtil.toSignedInt(int bitsCount, int unsigned)"] --> ConvertToSignedInt["Convert unsigned to signed int"]
    end
    
    subgraph "Bit Requirements"
        MinBitsSigned["NumbersUtil.minimumBitsForSigned(long num)"] --> CalcBitsSigned["Calculate minimum bits for signed value"]
        MinBitsUnsigned["NumbersUtil.minimumBitsForUnSigned(long unsigned)"] --> CalcBitsUnsigned["Calculate minimum bits for unsigned value"]
    end
```

Sources: [src/main/java/com/reandroid/utils/NumbersUtil.java:20-78]()

### Value Range Methods

| Method | Description |
|--------|-------------|
| `maxValue(int bitsCount)` | Returns the maximum value that can be represented with the given number of bits [src/main/java/com/reandroid/utils/NumbersUtil.java:114-119]() |
| `minValue(int bitsCount)` | Returns the minimum value that can be represented with the given number of bits [src/main/java/com/reandroid/utils/NumbersUtil.java:120-126]() |

Sources: [src/main/java/com/reandroid/utils/NumbersUtil.java:114-126]()

Sources: [src/main/java/com/reandroid/utils/NumbersUtil.java:18-157]()

## HexUtil

The `HexUtil` class provides methods for working with hexadecimal values, including conversion, parsing, and formatting [src/main/java/com/reandroid/utils/HexUtil.java:18-314]().

### Hex Conversion Methods

Methods for converting between different data types and hexadecimal representations:

| Method | Description |
|--------|-------------|
| `toSignedHex(long)` | Converts a signed long to a hex string with proper sign prefix (`0x` or `-0x`) [src/main/java/com/reandroid/utils/HexUtil.java:19-27]() |
| `toHex8(int)` | Formats an integer into an 8-character hex string with `0x` prefix [src/main/java/com/reandroid/utils/HexUtil.java:46-48]() |
| `toHexString(byte[])` | Converts a byte array to a lowercase hex string [src/main/java/com/reandroid/utils/HexUtil.java:89-91]() |
| `fromHexSting(String)` | Parses a hex string into a byte array [src/main/java/com/reandroid/utils/HexUtil.java:124-137]() |
| `parseHexByte(String)` | Parses a hex string into a `byte` value [src/main/java/com/reandroid/utils/HexUtil.java:141-164]() |
| `parseHexShort(String)` | Parses a hex string into a `short` value [src/main/java/com/reandroid/utils/HexUtil.java:165-188]() |

Sources: [src/main/java/com/reandroid/utils/HexUtil.java:18-188]()

Sources: [src/main/java/com/reandroid/utils/HexUtil.java:18-314]()

## ObjectsUtil and ObjectsStore

### ObjectsUtil

The `ObjectsUtil` class provides utility methods for object operations, including comparison, hashing, and type casting [src/main/java/com/reandroid/utils/ObjectsUtil.java:18-127]().

| Method | Description |
|--------|-------------|
| `equals(Object, Object)` | Compares two objects for equality, handling null values safely [src/main/java/com/reandroid/utils/ObjectsUtil.java:52-60]() |
| `equalsArray(Object[], Object[])` | Compares two arrays element by element [src/main/java/com/reandroid/utils/ObjectsUtil.java:61-78]() |
| `hash(Object)` | Generates a hash code for an object [src/main/java/com/reandroid/utils/ObjectsUtil.java:91-96]() |
| `cast(Object)` | Safely casts an object to generic type `T` [src/main/java/com/reandroid/utils/ObjectsUtil.java:24-26]() |

Sources: [src/main/java/com/reandroid/utils/ObjectsUtil.java:18-127]()

### ObjectsStore

`ObjectsStore` is a specialized container utility designed to hold few non-null objects while minimizing `List` allocation overhead [src/main/java/com/reandroid/utils/ObjectsStore.java:28-33]().
- If 0 entries, container is `null`.
- If 1 entry, container is the entry object itself.
- If >1 entries, an internal `ObjectsList` is instantiated.

Sources: [src/main/java/com/reandroid/utils/ObjectsStore.java:28-152]()

## Color Utilities

Color handling relies on `AndroidColor` and `ValueType` mappings [src/main/java/com/reandroid/graphics/AndroidColor.java:25-646](), [src/main/java/com/reandroid/arsc/value/ValueType.java:24-148](). `AndroidColor` supports alpha, red, green, and blue components in both 4-bit and 8-bit color models [src/main/java/com/reandroid/graphics/AndroidColor.java:27-30]().

Sources: [src/main/java/com/reandroid/graphics/AndroidColor.java:25-646](), [src/main/java/com/reandroid/arsc/value/ValueType.java:24-148]()

## Integration with Other Systems

The following diagram maps the integration points between utility classes and core ARSCLib subsystems:

```mermaid
graph TD
    subgraph "Code Entity Integration"
        HexUtil_toHex["HexUtil.toHex()"] --> AndroidColor["AndroidColor.toHexString()"]
        StringsUtil_toUpperCase["StringsUtil.toUpperCase()"] --> ValueType["ValueType.fromName()"]
        ObjectsUtil_equals["ObjectsUtil.equals()"] --> ObjectsStore["ObjectsStore.contains()"]
        NumbersUtil_getUInt["NumbersUtil.getUInt()"] --> Value["Value interface"]
    end
```

Sources: [src/main/java/com/reandroid/utils/HexUtil.java:76-88](), [src/main/java/com/reandroid/graphics/AndroidColor.java:218-237](), [src/main/java/com/reandroid/arsc/value/ValueType.java:85-87](), [src/main/java/com/reandroid/utils/ObjectsStore.java:54-62](), [src/main/java/com/reandroid/utils/NumbersUtil.java:20-22]()

Sources: [src/main/java/com/reandroid/utils/HexUtil.java:76-88](), [src/main/java/com/reandroid/graphics/AndroidColor.java:218-237](), [src/main/java/com/reandroid/arsc/value/ValueType.java:85-87](), [src/main/java/com/reandroid/utils/ObjectsStore.java:54-62](), [src/main/java/com/reandroid/utils/NumbersUtil.java:20-22]()

---

# Page: Collections and Iterators

# Collections and Iterators

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/main/java/com/reandroid/dex/data/AnnotationSet.java](src/main/java/com/reandroid/dex/data/AnnotationSet.java)
- [src/main/java/com/reandroid/utils/collection/ArrayCollection.java](src/main/java/com/reandroid/utils/collection/ArrayCollection.java)
- [src/main/java/com/reandroid/utils/collection/ArrayIterator.java](src/main/java/com/reandroid/utils/collection/ArrayIterator.java)
- [src/main/java/com/reandroid/utils/collection/ArraySort.java](src/main/java/com/reandroid/utils/collection/ArraySort.java)
- [src/main/java/com/reandroid/utils/collection/ArraySupplierIterator.java](src/main/java/com/reandroid/utils/collection/ArraySupplierIterator.java)
- [src/main/java/com/reandroid/utils/collection/ArrayUtil.java](src/main/java/com/reandroid/utils/collection/ArrayUtil.java)
- [src/main/java/com/reandroid/utils/collection/CollectionUtil.java](src/main/java/com/reandroid/utils/collection/CollectionUtil.java)
- [src/main/java/com/reandroid/utils/collection/CombiningIterator.java](src/main/java/com/reandroid/utils/collection/CombiningIterator.java)
- [src/main/java/com/reandroid/utils/collection/ExpandIterator.java](src/main/java/com/reandroid/utils/collection/ExpandIterator.java)
- [src/main/java/com/reandroid/utils/collection/FilterIterator.java](src/main/java/com/reandroid/utils/collection/FilterIterator.java)
- [src/main/java/com/reandroid/utils/collection/GroupMap.java](src/main/java/com/reandroid/utils/collection/GroupMap.java)
- [src/main/java/com/reandroid/utils/collection/InstanceIterator.java](src/main/java/com/reandroid/utils/collection/InstanceIterator.java)
- [src/main/java/com/reandroid/utils/collection/IterableIterator.java](src/main/java/com/reandroid/utils/collection/IterableIterator.java)
- [src/main/java/com/reandroid/utils/collection/LinkedIterator.java](src/main/java/com/reandroid/utils/collection/LinkedIterator.java)
- [src/main/java/com/reandroid/utils/collection/MultiMap.java](src/main/java/com/reandroid/utils/collection/MultiMap.java)
- [src/main/java/com/reandroid/utils/collection/ReversedIterator.java](src/main/java/com/reandroid/utils/collection/ReversedIterator.java)
- [src/main/java/com/reandroid/utils/collection/SizedIterator.java](src/main/java/com/reandroid/utils/collection/SizedIterator.java)
- [src/main/java/com/reandroid/utils/collection/Sorter.java](src/main/java/com/reandroid/utils/collection/Sorter.java)
- [src/main/java/com/reandroid/utils/collection/StartStopIterator.java](src/main/java/com/reandroid/utils/collection/StartStopIterator.java)
- [src/main/java/com/reandroid/utils/collection/UniqueIterator.java](src/main/java/com/reandroid/utils/collection/UniqueIterator.java)
- [src/test/java/com/reandroid/utils/collection/LinkedIteratorTest.java](src/test/java/com/reandroid/utils/collection/LinkedIteratorTest.java)
- [src/test/java/com/reandroid/utils/collection/StartStopIteratorTest.java](src/test/java/com/reandroid/utils/collection/StartStopIteratorTest.java)

</details>



This page documents the collection implementations, custom iterator decorators, sorting utilities, and multi-value maps residing in the `com.reandroid.utils.collection` package. ARSCLib provides its own high-performance collection framework to avoid standard Java stream overhead, optimize memory allocation for massive APK parsing operations, and provide specialized lazy evaluation paths.

---

## 1. ArrayCollection and Core Containers

`ArrayCollection` is a versatile container implementing `List`, `Set`, `Swappable`, and `ArraySupplier`. It backs elements with a direct `Object[]` array (`[src/main/java/com/reandroid/utils/collection/ArrayCollection.java:25-27]()`). 

Key architectural properties of `ArrayCollection`:
- **Dual List/Set Semantics**: Can operate as a list or a set depending on usage context.
- **Initializers and Monitors**: Supports `Initializer<T>` for lazy instantiation and `Monitor<T>` for change tracking (`[src/main/java/com/reandroid/utils/collection/ArrayCollection.java:28-35]()`).
- **In-place Filtering**: Provides optimized `filter(Predicate)` and `filter(Class)` methods that pre-allocate exact capacity arrays based on a preliminary count pass (`[src/main/java/com/reandroid/utils/collection/ArrayCollection.java:89-106]()`).
- **Sorting Integration**: Delegates to `ArraySort.ObjectSort` for high-speed sorting without temporary object churn (`[src/main/java/com/reandroid/utils/collection/ArrayCollection.java:157-169]()`).

```mermaid
graph TD
  AC["ArrayCollection<T>"] --> AS["ArraySupplier<T>"]
  AC --> L["List<T>"]
  AC --> S["Set<T>"]
  AC --> SW["Swappable"]
  AC --> EA["Object[] mElements"]
  AC --> MON["Monitor<T>"]
  AC --> INIT["Initializer<T>"]
```
Sources: `[src/main/java/com/reandroid/utils/collection/ArrayCollection.java:25-84]()`

---

## 2. Iterator Decorators and Pipelines

ARSCLib relies heavily on lazy evaluation via custom `Iterator` implementations. Rather than collecting items into intermediate lists, operations are chained using iterator decorators.

### Key Iterator Classes
- `FilterIterator`: Wraps an underlying iterator, evaluating elements against a `Predicate` (`[src/main/java/com/reandroid/utils/collection/FilterIterator.java:24-34]()`). Subclasses include `FilterIterator.Except` for exclusion filtering (`[src/main/java/com/reandroid/utils/collection/FilterIterator.java:87-95]()`).
- `UniqueIterator`: Extends `FilterIterator` to eliminate duplicate elements dynamically using an internal `HashSet` exclusion set (`[src/main/java/com/reandroid/utils/collection/UniqueIterator.java:25-35]()`).
- `CombiningIterator`: Chains up to four explicit iterators plus an iterator-of-iterators source, enabling seamless merging of multiple collections (`[src/main/java/com/reandroid/utils/collection/CombiningIterator.java:21-37]()`).
- `InstanceIterator`: Filters elements by runtime `Class<T>` instance checks during iteration (`[src/main/java/com/reandroid/utils/collection/InstanceIterator.java:22-32]()`).
- `IterableIterator`: Flattens hierarchical structures by mapping each element to a new iterator (`[src/main/java/com/reandroid/utils/collection/IterableIterator.java:21-28]()`).

```mermaid
graph TD
  NL1["Filtering elements"] --> FI["FilterIterator<T>"]
  NL2["Removing duplicates"] --> UI["UniqueIterator<T>"]
  NL3["Chaining sources"] --> CI["CombiningIterator<T>"]
  NL4["Type filtering"] --> II["InstanceIterator<T>"]
  NL5["Flattening hierarchies"] --> ITI["IterableIterator<E, T>"]

  FI --> IT["Iterator<T>"]
  UI --> IT
  CI --> IT
  II --> IT
  ITI --> IT
```
Sources: `[src/main/java/com/reandroid/utils/collection/FilterIterator.java:24-110]`, `[src/main/java/com/reandroid/utils/collection/UniqueIterator.java:25-65]`, `[src/main/java/com/reandroid/utils/collection/CombiningIterator.java:21-54]`, `[src/main/java/com/reandroid/utils/collection/InstanceIterator.java:22-36]`, `[src/main/java/com/reandroid/utils/collection/IterableIterator.java:21-28]()`

---

## 3. Sorting Infrastructure

Sorting in ARSCLib is managed by the abstract `Sorter` base class and concrete implementations such as `ArraySort`. 

The `Sorter` class implements an optimized sorting partition algorithm that tracks swaps and operates directly on indexed elements without recursion overhead where possible (`[src/main/java/com/reandroid/utils/collection/Sorter.java:18-25]()`). Subclasses implement:
- `setMid(int i)` (`[src/main/java/com/reandroid/utils/collection/Sorter.java:68]()`)
- `compareToMid(int i)` (`[src/main/java/com/reandroid/utils/collection/Sorter.java:69]()`)
- `onSwap(int i, int j)` (`[src/main/java/com/reandroid/utils/collection/Sorter.java:70]()`)

Sources: `[src/main/java/com/reandroid/utils/collection/Sorter.java:18-71]()`

---

## 4. Multi-Value and Specialized Maps

`MultiMap` provides a thread-synchronized map structure capable of associating a single key (`K`) with multiple values (`V`) (`[src/main/java/com/reandroid/utils/collection/MultiMap.java:24-32]()`). 

Key behaviors:
- **Optimized Storage**: Single values are stored directly in the underlying `Map<K, Object>`. When a second value is added, it transitions transparently into an `EntryList<V>` container (`[src/main/java/com/reandroid/utils/collection/MultiMap.java:115-132]()`).
- **Duplicate Detection**: Provides `findDuplicates(Comparator, Consumer)` to scan grouped values for collisions and invoke consumer callbacks (`[src/main/java/com/reandroid/utils/collection/MultiMap.java:34-56]()`).
- **Precise Removal**: Allows fine-grained removal of specific key-value pairs or predicate-based filtering within entry lists (`[src/main/java/com/reandroid/utils/collection/MultiMap.java:134-201]()`).

Sources: `[src/main/java/com/reandroid/utils/collection/MultiMap.java:24-201]()`

---

## 5. Collection Utilities

`CollectionUtil` acts as the primary static helper gateway for collection and iterator manipulation across ARSCLib.

Important utility functions include:
- `collectAll(Collection, Iterator)`: Consumes an iterator into an existing collection (`[src/main/java/com/reandroid/utils/collection/CollectionUtil.java:26-33]()`).
- `toUniqueList(Iterator)`: Instantiates a unique list via `UniqueIterator` (`[src/main/java/com/reandroid/utils/collection/CollectionUtil.java:42-44]()`).
- `toList(Iterator)` / `asHashSet(...)`: Fast conversions handling empty states and initial capacities (`[src/main/java/com/reandroid/utils/collection/CollectionUtil.java:65-68]`, `[src/main/java/com/reandroid/utils/collection/CollectionUtil.java:192-206]()`).
- `count(Iterable)` / `isEmpty(Iterable)`: Safe sizing checks that inspect `Collection` or `SizedItem` instances before falling back to full iteration (`[src/main/java/com/reandroid/utils/collection/CollectionUtil.java:110-129]`, `[src/main/java/com/reandroid/utils/collection/CollectionUtil.java:163-176]()`).

Sources: `[src/main/java/com/reandroid/utils/collection/CollectionUtil.java:24-207]()`

---

# Page: JSON and IO Helpers

# JSON and Immutability/IO Helpers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/main/java/com/reandroid/apk/UncompressedFiles.java](src/main/java/com/reandroid/apk/UncompressedFiles.java)
- [src/main/java/com/reandroid/archive/ArchiveBytes.java](src/main/java/com/reandroid/archive/ArchiveBytes.java)
- [src/main/java/com/reandroid/archive/ByteInputSource.java](src/main/java/com/reandroid/archive/ByteInputSource.java)
- [src/main/java/com/reandroid/archive/io/ZipByteInput.java](src/main/java/com/reandroid/archive/io/ZipByteInput.java)
- [src/main/java/com/reandroid/archive/io/ZipByteOutput.java](src/main/java/com/reandroid/archive/io/ZipByteOutput.java)
- [src/main/java/com/reandroid/arsc/chunk/UnknownChunk.java](src/main/java/com/reandroid/arsc/chunk/UnknownChunk.java)
- [src/main/java/com/reandroid/common/BytesInputStream.java](src/main/java/com/reandroid/common/BytesInputStream.java)
- [src/main/java/com/reandroid/common/BytesOutputStream.java](src/main/java/com/reandroid/common/BytesOutputStream.java)
- [src/main/java/com/reandroid/json/JSONArray.java](src/main/java/com/reandroid/json/JSONArray.java)
- [src/main/java/com/reandroid/json/JSONItem.java](src/main/java/com/reandroid/json/JSONItem.java)
- [src/main/java/com/reandroid/json/JSONObject.java](src/main/java/com/reandroid/json/JSONObject.java)
- [src/main/java/com/reandroid/json/JSONTokener.java](src/main/java/com/reandroid/json/JSONTokener.java)
- [src/main/java/com/reandroid/json/JSONWriter.java](src/main/java/com/reandroid/json/JSONWriter.java)
- [src/main/java/com/reandroid/json/JsonUtil.java](src/main/java/com/reandroid/json/JsonUtil.java)
- [src/main/java/com/reandroid/utils/Crc32.java](src/main/java/com/reandroid/utils/Crc32.java)
- [src/main/java/com/reandroid/utils/io/FileUtil.java](src/main/java/com/reandroid/utils/io/FileUtil.java)
- [src/main/java/com/reandroid/utils/io/IOUtil.java](src/main/java/com/reandroid/utils/io/IOUtil.java)

</details>



## Purpose and Scope
This section details the bundled JSON implementation (`com.reandroid.json`), JSON resource serialization interfaces (`JSONConvert`), and low-level stream/file helper utilities (`com.reandroid.utils.io`, `com.reandroid.common`, `com.reandroid.utils`). These components enable ARSCLib to parse configurations, serialize APK component states (such as uncompressed files), and perform robust file and stream operations without relying on external runtime libraries or conflicting with Android platform-provided `org.json` implementations.

---

## 1. Bundled JSON Implementation (`com.reandroid.json`)

To prevent class loader conflicts when executed inside Android application environments, ARSCLib includes a modified and repackaged subset of standard JSON reference implementations under `com.reandroid.json` [src/main/java/com/reandroid/json/JSONObject.java:1-5]().

### Core Classes
* **`JSONObject`**: A map-backed container using `LinkedHashMap` to maintain insertion order [src/main/java/com/reandroid/json/JSONObject.java:22-27](). Supports parsing from strings, streams, files, readers, or maps [src/main/java/com/reandroid/json/JSONObject.java:100-177]().
* **`JSONArray`**: An `ArrayList`-backed sequence container implementing `Iterable<Object>` [src/main/java/com/reandroid/json/JSONArray.java:21-26]().
* **`JSONItem`**: Abstract base class providing formatting, serialization, and recursive stream writers (`write`, `quote`, `writeValue`) [src/main/java/com/reandroid/json/JSONItem.java:26-103]().
* **`JSONTokener`**: Parses character streams and strings into structured tokens, tracking line numbers and character indices for syntax error reporting [src/main/java/com/reandroid/json/JSONTokener.java:15-144]().
* **`JsonUtil`**: Utility methods bridging file/stream input directly to `JSONConvert` implementations [src/main/java/com/reandroid/json/JsonUtil.java:12-52]().

```mermaid
graph TD
    JSONTokener["JSONTokener"] -->|nextValue| JSONObject["JSONObject"]
    JSONTokener -->|nextValue| JSONArray["JSONArray"]
    JSONObject -->|extends| JSONItem["JSONItem"]
    JSONArray -->|extends| JSONItem
    JsonUtil["JsonUtil"] -->|reads| JSONObject
    JsonUtil -->|reads| JSONArray
    JSONItem -->|writes via| JSONWriter["JSONWriter"]

    subgraph Sources
        s1["src/main/java/com/reandroid/json/JSONObject.java:22-177"]
        s2["src/main/java/com/reandroid/json/JSONArray.java:21-135"]
        s3["src/main/java/com/reandroid/json/JSONItem.java:26-50"]
        s4["src/main/java/com/reandroid/json/JSONTokener.java:15-49"]
        s5["src/main/java/com/reandroid/json/JsonUtil.java:12-52"]
    end
```
Sources: `src/main/java/com/reandroid/json/JSONObject.java:22-177`, `src/main/java/com/reandroid/json/JSONArray.java:21-135`, `src/main/java/com/reandroid/json/JSONItem.java:26-50`, `src/main/java/com/reandroid/json/JSONTokener.java:15-49`, `src/main/java/com/reandroid/json/JsonUtil.java:12-52`

---

## 2. JSON Serialization of Resources (`JSONConvert`)

ARSCLib objects implement the `JSONConvert` interface to support exporting configuration models to JSON and restoring them. A key example is `UncompressedFiles`, which serializes exclusion paths and file extensions [src/main/java/com/reandroid/apk/UncompressedFiles.java:31-151]().

* **`toJson()`**: Constructs a `JSONObject` containing sorted arrays for extensions and path configurations [src/main/java/com/reandroid/apk/UncompressedFiles.java:142-151]().
* **`fromJson(JSONObject json)`**: Populates internal collection states from parsed JSON tokens [src/main/java/com/reandroid/apk/UncompressedFiles.java:153-173]().
* **`JsonUtil.readJSONObject()`**: Facilitates reading stream input into `JSONConvert` targets [src/main/java/com/reandroid/json/JsonUtil.java:25-37]().

```mermaid
graph TD
    File["File / InputStream"] -->|passed to| JsonUtil["JsonUtil.readJSONObject"]
    JsonUtil -->|parses via| JSONTokener["JSONTokener"]
    JSONTokener -->|constructs| JSONObject["JSONObject"]
    JSONObject -->|passed to| UncompressedFiles["UncompressedFiles.fromJson"]
    UncompressedFiles -->|populates| PathList["mPathList / mExtensionList"]

    subgraph Sources
        s1["src/main/java/com/reandroid/json/JsonUtil.java:25-37"]
        s2["src/main/java/com/reandroid/apk/UncompressedFiles.java:31-191"]
    end
```
Sources: `src/main/java/com/reandroid/json/JsonUtil.java:25-37`, `src/main/java/com/reandroid/apk/UncompressedFiles.java:31-191`

---

## 3. Stream and File Utilities (`com.reandroid.utils.io`)

The `com.reandroid.utils.io` package provides cross-platform file path manipulation, atomic writes using temporary files, and efficient buffering streams.

### `FileUtil`
Handles path joining, extraction of filename components, extensions, and DEX file indexing [src/main/java/com/reandroid/utils/io/FileUtil.java:31-198]().
* **`listClassesDex(File dir)`**: Locates and numerically sorts `classes.dex`, `classes2.dex`, etc., within a directory [src/main/java/com/reandroid/utils/io/FileUtil.java:33-50]().
* **`toTmpName(File file)` / `toUniqueTmpName(File file)`**: Generates collision-resistant temporary file targets for atomic writes [src/main/java/com/reandroid/utils/io/FileUtil.java:80-108]().
* **`combineUnixPath(String parent, String name)`**: Unifies path separators across operating systems [src/main/java/com/reandroid/utils/io/FileUtil.java:113-114]().

### `IOUtil`
Provides stream copying, fully buffered reads, and safe resource closure [src/main/java/com/reandroid/utils/io/IOUtil.java:24-127]().
* **`readUtf8(File file)` / `writeUtf8(String content, File file)`**: Simplifies reading and writing text files using UTF-8 encoding with atomic replacement [src/main/java/com/reandroid/utils/io/IOUtil.java:26-42]().
* **`writeAll(InputStream inputStream, OutputStream outputStream)`**: Copies data using dynamically scaling buffers (from 1MB up to 10MB steps) [src/main/java/com/reandroid/utils/io/IOUtil.java:79-101]().
* **`closeQuietly(Object obj)`**: Suppresses exceptions when closing `Closeable` resources [src/main/java/com/reandroid/utils/io/IOUtil.java:119-126]().

Sources: `src/main/java/com/reandroid/utils/io/FileUtil.java:31-198`, `src/main/java/com/reandroid/utils/io/IOUtil.java:24-127`

---

## 4. Checksums and In-Memory Streams

Low-level binary handling is supported through memory-mapped arrays and custom checksum algorithms.

* **`BytesInputStream`**: Extends `InputStream` to read directly from a byte array region with support for marking, resetting, and slicing (`toByteArray`) [src/main/java/com/reandroid/common/BytesInputStream.java:21-126]().
* **`ByteInputSource`**: Wraps raw byte arrays as virtual files inside zip archive writing pipelines [src/main/java/com/reandroid/archive/ByteInputSource.java:24-47]().
* **`Crc32`**: Implements PNG/ZIP-compatible CRC-32 checksum calculations with precomputed lookup tables for byte blocks and streams [src/main/java/com/reandroid/utils/Crc32.java:27-117]().

```mermaid
graph TD
    DiskFile["File on Disk"] -->|read by| FileUtil["FileUtil / IOUtil"]
    FileUtil -->|streams bytes| Crc32["Crc32.of"]
    ByteArray["byte[] Array"] -->|wrapped by| BytesInputStream["BytesInputStream"]
    BytesInputStream -->|supplied to| ByteInputSource["ByteInputSource"]
    ByteInputSource -->|written via| ZipOutput["Archive Output Streams"]

    subgraph Sources
        s1["src/main/java/com/reandroid/utils/io/FileUtil.java:31-50"]
        s2["src/main/java/com/reandroid/utils/io/IOUtil.java:67-109"]
        s3["src/main/java/com/reandroid/common/BytesInputStream.java:21-62"]
        s4["src/main/java/com/reandroid/archive/ByteInputSource.java:24-47"]
        s5["src/main/java/com/reandroid/utils/Crc32.java:27-117"]
    end
```
Sources: `src/main/java/com/reandroid/utils/io/FileUtil.java:31-50`, `src/main/java/com/reandroid/utils/io/IOUtil.java:67-109`, `src/main/java/com/reandroid/common/BytesInputStream.java:21-62`, `src/main/java/com/reandroid/archive/ByteInputSource.java:24-47`, `src/main/java/com/reandroid/utils/Crc32.java:27-117`

---

# Page: Advanced Topics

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

# Page: Resource Merging

# Resource Merging

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/main/java/com/reandroid/apk/AndroidManifestBlockMerger.java](src/main/java/com/reandroid/apk/AndroidManifestBlockMerger.java)
- [src/main/java/com/reandroid/apk/AndroidManifestBlockSplitSanitizer.java](src/main/java/com/reandroid/apk/AndroidManifestBlockSplitSanitizer.java)
- [src/main/java/com/reandroid/apk/ApkBundle.java](src/main/java/com/reandroid/apk/ApkBundle.java)
- [src/main/java/com/reandroid/app/AndroidManifest.java](src/main/java/com/reandroid/app/AndroidManifest.java)
- [src/main/java/com/reandroid/arsc/array/EntryArray.java](src/main/java/com/reandroid/arsc/array/EntryArray.java)
- [src/main/java/com/reandroid/arsc/array/PackageArray.java](src/main/java/com/reandroid/arsc/array/PackageArray.java)
- [src/main/java/com/reandroid/arsc/array/SpecTypePairArray.java](src/main/java/com/reandroid/arsc/array/SpecTypePairArray.java)
- [src/main/java/com/reandroid/arsc/array/TypeBlockArray.java](src/main/java/com/reandroid/arsc/array/TypeBlockArray.java)
- [src/main/java/com/reandroid/arsc/chunk/PackageBlock.java](src/main/java/com/reandroid/arsc/chunk/PackageBlock.java)
- [src/main/java/com/reandroid/arsc/chunk/SpecBlock.java](src/main/java/com/reandroid/arsc/chunk/SpecBlock.java)
- [src/main/java/com/reandroid/arsc/chunk/TableBlock.java](src/main/java/com/reandroid/arsc/chunk/TableBlock.java)
- [src/main/java/com/reandroid/arsc/chunk/TypeBlock.java](src/main/java/com/reandroid/arsc/chunk/TypeBlock.java)
- [src/main/java/com/reandroid/arsc/container/SpecTypePair.java](src/main/java/com/reandroid/arsc/container/SpecTypePair.java)
- [src/main/java/com/reandroid/arsc/model/ResourceEntry.java](src/main/java/com/reandroid/arsc/model/ResourceEntry.java)
- [src/main/java/com/reandroid/arsc/model/ResourcePackage.java](src/main/java/com/reandroid/arsc/model/ResourcePackage.java)
- [src/main/java/com/reandroid/arsc/model/ResourceTable.java](src/main/java/com/reandroid/arsc/model/ResourceTable.java)
- [src/main/java/com/reandroid/arsc/model/ResourceType.java](src/main/java/com/reandroid/arsc/model/ResourceType.java)
- [src/main/java/com/reandroid/arsc/refactor/ResourceBuilder.java](src/main/java/com/reandroid/arsc/refactor/ResourceBuilder.java)
- [src/main/java/com/reandroid/arsc/value/Entry.java](src/main/java/com/reandroid/arsc/value/Entry.java)

</details>



Resource merging is a core capability in ARSCLib that enables combining resources from multiple Android packages (such as split APKs, feature modules, or application bundles) into a unified resource table and package structure.

## Purpose and Scope

This document details the architecture, data flow, and implementation of resource merging within ARSCLib. It covers:
- Hierarchical merge execution from `ApkBundle` down to individual `Entry` elements.
- Name-based resource merging via `PackageBlock`.
- Conflict resolution and reference maintenance across packages.
- Android Manifest merging utilizing `AndroidManifestBlockMerger`.

For general resource table architecture, see [Resource Table System](#3). For archive-level composition, see [Archive and ZIP Layer](#2.3).

Sources: [src/main/java/com/reandroid/apk/ApkBundle.java:38-90](), [src/main/java/com/reandroid/arsc/chunk/PackageBlock.java:739-782]()

## Resource Merging Overview

When dealing with app bundles or split APKs, resources are partitioned across multiple files. `ApkBundle` orchestrates module merging by selecting a base module (or the module with the largest table) and sequentially merging remaining modules into it using `ApkModule.merge()`.

Title: "Resource Merging Execution Flow"
```mermaid
flowchart TD
    A["ApkBundle.mergeModules()"] --> B["ApkBundle.getBaseModule()"]
    B --> C["ApkModule.merge(base)"]
    C --> D["For Each Split ApkModule"]
    D --> E["ApkModule.merge(module)"]
    E --> F["AndroidManifestBlockMerger.merge()"]
    F --> G["TableBlock.sortPackages() & refresh()"]
    G --> H["Generated Merged ApkModule"]

    classDef default font-family:monospace;
```

Sources: [src/main/java/com/reandroid/apk/ApkBundle.java:38-90]()

## Key Components and Code Entities

The resource merging subsystem maps hierarchical ARSC blocks to specific merge operations.

Title: "Code Entity Hierarchy for Resource Merging"
```mermaid
classDef default font-family:monospace;

graph TD
    AB["ApkBundle"] --> AM["ApkModule"]
    AM --> TB["TableBlock"]
    TB --> PB["PackageBlock"]
    PB --> STP["SpecTypePair"]
    STP --> TBK["TypeBlock"]
    TBK --> EA["EntryArray"]
    EA --> EN["Entry"]
    AM --> MB["AndroidManifestBlockMerger"]
```

Sources: [src/main/java/com/reandroid/apk/ApkBundle.java:29-90](), [src/main/java/com/reandroid/arsc/chunk/TableBlock.java:47-66](), [src/main/java/com/reandroid/arsc/chunk/PackageBlock.java:69-97]()

### ApkBundle and Module Coordination
`ApkBundle` (`[src/main/java/com/reandroid/apk/ApkBundle.java:29-219]()`) manages collections of `ApkModule` instances. Its `mergeModules(boolean)` method extracts the base module, merges all other modules into it, and invokes `AndroidManifestBlockMerger` to combine manifest files.

### Hierarchical ARSC Merging Classes
- `PackageBlock` (`[src/main/java/com/reandroid/arsc/chunk/PackageBlock.java:69-782]()`): Merges package-level string pools, libraries, and `SpecTypePairArray` elements.
- `SpecTypePair` (`[src/main/java/com/reandroid/arsc/container/SpecTypePair.java:47-452]()`): Combines resource specification blocks (`SpecBlock`) and configuration type blocks (`TypeBlockArray`).
- `TypeBlock` (`[src/main/java/com/reandroid/arsc/chunk/TypeBlock.java:43-410]()`): Manages configuration-specific entries, combining `EntryItemList`.
- `Entry` (`[src/main/java/com/reandroid/arsc/value/Entry.java:48-700]()`): Merges underlying `TableEntry` values (`ResTableEntry` or `ResTableMapEntry`).

Sources: [src/main/java/com/reandroid/apk/ApkBundle.java:38-90](), [src/main/java/com/reandroid/arsc/chunk/PackageBlock.java:739-782](), [src/main/java/com/reandroid/arsc/container/SpecTypePair.java:419-429](), [src/main/java/com/reandroid/arsc/chunk/TypeBlock.java:336-350](), [src/main/java/com/reandroid/arsc/value/Entry.java:631-651]()

## Hierarchical Merging Process

Resource merging follows a strict top-down traversal matching the binary structure of `resources.arsc`.

Title: "Top-Down Merging Sequence"
```mermaid
sequenceDiagram
    participant AB as "ApkBundle"
    participant PB as "PackageBlock"
    participant STP as "SpecTypePair"
    participant TB as "TypeBlock"
    participant EN as "Entry"

    AB->>PB: merge(PackageBlock coming)
    loop For each SpecTypePair
        PB->>STP: merge(SpecTypePair coming)
        loop For each TypeBlock
            STP->>TB: merge(TypeBlock coming)
            loop For each Entry
                TB->>EN: merge(Entry coming)
            end
        end
    end
```

Sources: [src/main/java/com/reandroid/arsc/chunk/PackageBlock.java:739-753](), [src/main/java/com/reandroid/arsc/container/SpecTypePair.java:419-429](), [src/main/java/com/reandroid/arsc/chunk/TypeBlock.java:336-350](), [src/main/java/com/reandroid/arsc/value/Entry.java:631-651]()

### 1. Package-Level Merging
`PackageBlock.merge(PackageBlock)` verifies matching package IDs, updates names, and merges libraries, spec string pools, and type pair arrays:
```java
public void merge(PackageBlock packageBlock) {
    if (packageBlock == null || packageBlock == this) {
        return;
    }
    if (getId() != packageBlock.getId()) {
        throw new IllegalArgumentException("Cannot merge different id packages");
    }
    setName(packageBlock.getName());
    getLibraryBlock().merge(packageBlock.getLibraryBlock());
    getSpecStringPool().merge(packageBlock.getSpecStringPool());
    getSpecTypePairArray().merge(packageBlock.getSpecTypePairArray());
}
```
Sources: [src/main/java/com/reandroid/arsc/chunk/PackageBlock.java:739-753]()

### 2. Spec-Type Pair Merging
`SpecTypePair.merge(SpecTypePair)` ensures matching type IDs and merges spec blocks and type block arrays:
```java
public void merge(SpecTypePair typePair) {
    if (typePair == null || typePair == this) {
        return;
    }
    if (getTypeId() != typePair.getTypeId()) {
        throw new IllegalArgumentException("Cannot merge different id types");
    }
    getSpecBlock().merge(typePair.getSpecBlock());
    getTypeBlockArray().merge(typePair.getTypeBlockArray());
}
```
Sources: [src/main/java/com/reandroid/arsc/container/SpecTypePair.java:419-429]()

### 3. Type-Block Merging
`TypeBlock.merge(TypeBlock)` synchronizes type names and merges entry item lists:
```java
public void merge(TypeBlock typeBlock) {
    if (typeBlock == null || typeBlock == this) {
        return;
    }
    if (getTypeId() != typeBlock.getTypeId()) {
        throw new IllegalArgumentException("Cannot merge different id types");
    }
    setTypeName(typeBlock.getTypeName());
    if (this.isEmpty()) {
        this.getHeaderBlock().setOffsetType(
                typeBlock.getHeaderBlock().getOffsetType());
    }
    getEntryArray().merge(typeBlock.getEntryArray());
}
```
Sources: [src/main/java/com/reandroid/arsc/chunk/TypeBlock.java:336-350]()

### 4. Entry-Level Merging
`Entry.merge(Entry)` handles nullability checks and delegates value merging to `TableEntry`:
```java
public void merge(Entry entry) {
    if (entry == null || entry == this) {
        return;
    }
    if (isNull() && !entry.isNull()) {
        copyFrom(entry);
        return;
    }
    if (entry.isNull()) {
        return;
    }
    TableEntry<?, ?> tableEntry = getTableEntry();
    TableEntry<?, ?> comingTableEntry = entry.getTableEntry();
    if (tableEntry != null && comingTableEntry != null) {
        tableEntry.merge(comingTableEntry);
    }
}
```
Sources: [src/main/java/com/reandroid/arsc/value/Entry.java:631-651]()

## Name-Based Resource Merging

When resource IDs differ across bundles or packages but resource names align, `PackageBlock.mergeWithName()` provides name-based resolution.

```java
public ResourceEntry mergeWithName(ResourceMergeOption mergeOption, ResourceEntry resourceEntry) {
    ResourceEntry exist = getResource(resourceEntry.getType(), resourceEntry.getName());
    if (exist != null && !exist.isEmpty()) {
        return exist;
    }
    int id = 0;
    Iterator<Entry> iterator = resourceEntry.iterator(mergeOption.getKeepEntryConfigs());
    while (iterator.hasNext()) {
        Entry coming = iterator.next();
        if (coming.isNull()) {
            continue;
        }
        Entry entry = mergeWithName(mergeOption, coming);
        if (id == 0) {
            id = entry.getResourceId();
        }
    }
    ResourceEntry result = getResource(id);
    if (result == null) {
        result = getTableBlock().getResource(id);
    }
    return result;
}
```

Sources: [src/main/java/com/reandroid/arsc/chunk/PackageBlock.java:755-782]()

## Android Manifest Merging

During APK bundle merging, `AndroidManifestBlockMerger` coordinates merging manifest data from split APKs into the base module's manifest block.

Title: "Manifest Merging Pipeline"
```mermaid
flowchart TD
    A["AndroidManifestBlockMerger.initializeBase()"] --> B["For Each Split AndroidManifestBlock"]
    B --> C["AndroidManifestBlockMerger.merge()"]
    C --> D["mergeManifestElement()"]
    D --> E["addNamedElement() (Activities, Services, Providers)"]
    E --> F["AndroidManifestBlockSplitSanitizer.sanitize()"]
    F --> G["Refreshed Base AndroidManifestBlock"]

    classDef default font-family:monospace;
```

`AndroidManifestBlockMerger` iterates through split manifest elements, filters excluded paths (such as `<uses-split>`), checks for existing named elements via `XMLPath`, and moves merged items into correct positions relative to the `<application>` tag.

Sources: [src/main/java/com/reandroid/apk/AndroidManifestBlockMerger.java:28-184]()

## Best Practices

- **Validate Package IDs**: Ensure merging packages share identical package IDs or use `PackageBlock.changePackageId()` before executing package merges.
- **Refresh Tables**: Always invoke `TableBlock.refresh()` and `ZipEntryMap.autoSortApkFiles()` after completing bundle merges to ensure correct binary offsets and zip ordering.
- **Sanitize Manifests**: Pair resource table merges with `AndroidManifestBlockMerger` and `AndroidManifestBlockSplitSanitizer` to remove redundant split declarations.

Sources: [src/main/java/com/reandroid/apk/ApkBundle.java:38-90](), [src/main/java/com/reandroid/apk/AndroidManifestBlockMerger.java:102-108]()

---

# Page: Code and Resource Shrinking (graph package)

# Code and Resource Shrinking (graph package)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/main/java/com/reandroid/arsc/refactor/ResourceMergeOption.java](src/main/java/com/reandroid/arsc/refactor/ResourceMergeOption.java)
- [src/main/java/com/reandroid/common/DiagnosticsReporter.java](src/main/java/com/reandroid/common/DiagnosticsReporter.java)
- [src/main/java/com/reandroid/dex/resource/RDeclareStyleable.java](src/main/java/com/reandroid/dex/resource/RDeclareStyleable.java)
- [src/main/java/com/reandroid/graph/ApkBuildOption.java](src/main/java/com/reandroid/graph/ApkBuildOption.java)
- [src/main/java/com/reandroid/graph/ApkBuilder.java](src/main/java/com/reandroid/graph/ApkBuilder.java)
- [src/main/java/com/reandroid/graph/BaseDexClassProcessor.java](src/main/java/com/reandroid/graph/BaseDexClassProcessor.java)
- [src/main/java/com/reandroid/graph/RequiredClassesScanner.java](src/main/java/com/reandroid/graph/RequiredClassesScanner.java)
- [src/main/java/com/reandroid/graph/RequiredEntriesScanner.java](src/main/java/com/reandroid/graph/RequiredEntriesScanner.java)
- [src/main/java/com/reandroid/graph/VitalClassesSet.java](src/main/java/com/reandroid/graph/VitalClassesSet.java)
- [src/main/java/com/reandroid/graph/cleaners/UnusedClassComponentCleaner.java](src/main/java/com/reandroid/graph/cleaners/UnusedClassComponentCleaner.java)
- [src/main/java/com/reandroid/graph/cleaners/UnusedClassesCleaner.java](src/main/java/com/reandroid/graph/cleaners/UnusedClassesCleaner.java)
- [src/main/java/com/reandroid/graph/cleaners/UnusedCleaner.java](src/main/java/com/reandroid/graph/cleaners/UnusedCleaner.java)
- [src/main/java/com/reandroid/graph/cleaners/UnusedFieldsCleaner.java](src/main/java/com/reandroid/graph/cleaners/UnusedFieldsCleaner.java)
- [src/main/java/com/reandroid/graph/cleaners/UnusedMethodsCleaner.java](src/main/java/com/reandroid/graph/cleaners/UnusedMethodsCleaner.java)

</details>



### Purpose and Scope

The `com.reandroid.graph` package provides an advanced code and resource shrinking framework for Android APKs within ARSCLib. Its primary entry point is `ApkBuilder`, which orchestrates dead code elimination (classes, fields, methods, and annotations), resource minification, resource file purging, and APK rebuilding. This subsystem functions analogously to tools like ProGuard or R8 but operates directly on ARSCLib's internal `DexClassRepository`, `TableBlock`, and `ZipEntryMap` abstractions.

Sources: `[src/main/java/com/reandroid/graph/ApkBuilder.java:34-42](), [src/main/java/com/reandroid/graph/ApkBuildOption.java:29-45]()`

---

## Configuration and Control Options (`ApkBuildOption`)

Shrinking behavior is governed by `ApkBuildOption`, which defines granular toggles and filtering predicates to protect user-specified code and resources from being stripped.

### Key Configuration Flags
* `minifyResources`: Toggles resource table and resource file shrinking (`[src/main/java/com/reandroid/graph/ApkBuildOption.java:31-31]()`).
* `minifyClasses`: Toggles dead class elimination (`[src/main/java/com/reandroid/graph/ApkBuildOption.java:32-32]()`).
* `minifyFields`: Toggles unused field stripping (`[src/main/java/com/reandroid/graph/ApkBuildOption.java:33-33]()`).
* `minifyMethods`: Toggles unused method stripping (`[src/main/java/com/reandroid/graph/ApkBuildOption.java:34-34]()`).
* `cleanAnnotations`: Toggles unused annotation cleanup (`[src/main/java/com/reandroid/graph/ApkBuildOption.java:36-36]()`).
* `processClassNamesOnStrings`: Enables heuristic searches for fully qualified class name strings inside DEX string pools (`[src/main/java/com/reandroid/graph/ApkBuildOption.java:38-38]()`).

Sources: `[src/main/java/com/reandroid/graph/ApkBuildOption.java:29-87]()`

---

## Vital Class Discovery (`VitalClassesSet`)

Before dead classes can be pruned, the library must identify entry points ("vital classes") that cannot be removed under any circumstances. `VitalClassesSet` scans multiple sources within the APK package to seed the dependency graph.

### Scanning Vectors
1. **Android Manifest (`scanOnXml`)**: Activities, services, broadcast receivers, and content providers declared in the manifest block are treated as essential roots `[src/main/java/com/reandroid/graph/VitalClassesSet.java:147-152]()`.
2. **Resource XML Files (`scanOnResourceXmlFiles`)**: Custom View class references found inside layout and XML resource documents `[src/main/java/com/reandroid/graph/VitalClassesSet.java:162-168]()`.
3. **Native Interoperability (`scanUsedByNative`)**: Classes referenced by native JNI bindings.
4. **META-INF Services (`scanUsedByMetaInfServices`)**: Service loader configuration files.
5. **Resource Strings (`scanOnResourceStrings`)**: String resource values that match valid fully-qualified Java class names `[src/main/java/com/reandroid/graph/VitalClassesSet.java:109-124]()`.
6. **DEX String Pool Heuristics (`scanOnDexStrings`)**: Instruction and static value strings referencing valid classes if `processClassNamesOnStrings` is active `[src/main/java/com/reandroid/graph/VitalClassesSet.java:125-146]()`.

```mermaid
graph TD
    A["VitalClassesSet.apply()"] --> B["scanOnXml()"]
    A --> C["scanUsedByNative()"]
    A --> D["scanUsedByMetaInfServices()"]
    A --> E["scanRequiredByUser()"]
    A --> F["scanOnResourceStrings()"]
    A --> G["scanOnDexStrings()"]
    B --> B1["AndroidManifestBlock"]
    B --> B2["ResXmlDocument"]
    F --> F1["TableBlock strings"]
    G --> G1["StringId pool lookup"]
```
Sources: `[src/main/java/com/reandroid/graph/VitalClassesSet.java:45-178]()`

---

## Dependency Graph and Class Scanning (`RequiredClassesScanner`)

`RequiredClassesScanner` traverses the DEX class reference graph starting from the `VitalClassesSet` roots.

### Transitive Closure Algorithm
1. Extracts all main/vital classes from `VitalClassesSet` `[src/main/java/com/reandroid/graph/RequiredClassesScanner.java:53-61]().`
2. Invokes `DexClass.getRequired(...)` on each discovered class to recursively pull in all dependent classes (superclass, interfaces, field types, method parameter/return types, and instruction references) `[src/main/java/com/reandroid/graph/RequiredClassesScanner.java:83-97]()`.
3. Optionally scans DEX string constants for references to unlinked classes if enabled `[src/main/java/com/reandroid/graph/RequiredClassesScanner.java:62-82]()`.

```mermaid
graph TD
    SC["RequiredClassesScanner"] --> VC["VitalClassesSet.getMainClasses()"]
    VC --> DC["DexClassRepository.getDexClass()"]
    DC --> RC["DexClass.getRequired()"]
    RC --> RT["Required TypeKey Set"]
```
Sources: `[src/main/java/com/reandroid/graph/RequiredClassesScanner.java:27-105]()`

---

## Iterative Component Cleaners

Component cleaners extend `UnusedCleaner` and `UnusedClassComponentCleaner` to systematically scan and strip dead structures across iterative passes (up to 25 cycles).

### Cleaner Implementations
* **`UnusedClassesCleaner`**: Compares the repository's classes against the results of `RequiredClassesScanner` and removes unreferenced classes via `DexClassRepository.removeClassesWithKeys(...)` followed by `repository.shrink()` `[src/main/java/com/reandroid/graph/cleaners/UnusedClassesCleaner.java:29-112]()`.
* **`UnusedFieldsCleaner`**: Identifies private fields with no matching `FieldKey` instructions or string references in their declaring class `[src/main/java/com/reandroid/graph/cleaners/UnusedFieldsCleaner.java:27-76]()`.
* **`UnusedMethodsCleaner`**: Strips unused private methods and internal methods whose keys are never loaded or invoked across any active instruction stream (`UnusedMethodsCleaner.loadUnusedInternalMethods()`) `[src/main/java/com/reandroid/graph/cleaners/UnusedMethodsCleaner.java:32-149]()`.
* **`UnusedAnnotationCleaner`**: Cleans unreferenced class annotations.

Sources: `[src/main/java/com/reandroid/graph/cleaners/UnusedClassesCleaner.java:29-112](), [src/main/java/com/reandroid/graph/cleaners/UnusedFieldsCleaner.java:27-76](), [src/main/java/com/reandroid/graph/cleaners/UnusedMethodsCleaner.java:32-149]()`

---

## Resource and File Shrinking (`RequiredEntriesScanner`)

When `minifyResources` is enabled, `RequiredEntriesScanner` determines which resource entries and physical resource files (`ResFile`) are actually in use.

### Scanning Mechanism
1. **User Configurations**: Reads keep-filters and lists from `ResourceMergeOption` `[src/main/java/com/reandroid/graph/RequiredEntriesScanner.java:69-83]()`.
2. **Manifest and Binary XML**: Recursively inspects manifest attributes and resource XML files (`ResXmlDocument.recursiveAttributes()`) for resource IDs and asset paths `[src/main/java/com/reandroid/graph/RequiredEntriesScanner.java:57-101]()`.
3. **DEX Integer References**: Traverses integer values emitted by DEX files via `DexClassRepository.visitIntegers()` and resolves them back to local resource entries in `TableBlock` `[src/main/java/com/reandroid/graph/RequiredEntriesScanner.java:102-109]()`.

```mermaid
graph TD
    RES["RequiredEntriesScanner"] --> M["AndroidManifestBlock"]
    RES --> DX["DexClassRepository.visitIntegers()"]
    RES --> XML["ResXmlDocument.recursiveAttributes()"]
    RES --> CFG["ResourceMergeOption.getKeepResourceName()"]
    M --> RR["Required ResourceName Set"]
    DX --> RR
    XML --> RR
    CFG --> RR
```
Sources: `[src/main/java/com/reandroid/graph/RequiredEntriesScanner.java:36-177]()`

---

## Execution Pipeline (`ApkBuilder`)

`ApkBuilder.apply()` coordinates the full multi-stage build and shrinking lifecycle.

### Execution Steps
1. **Inline Field Resolution**: Resolves inline integer field references if resource minification is active (`resolveInlineIntegerFieldCalls()`) `[src/main/java/com/reandroid/graph/ApkBuilder.java:118-126]()`.
2. **Cyclic DEX Cleaning**: Runs a multi-cycle loop invoking `UnusedFieldsCleaner`, `UnusedMethodsCleaner`, `UnusedAnnotationCleaner`, and `UnusedClassesCleaner` until no further components are removed (`cleanDex()`) `[src/main/java/com/reandroid/graph/ApkBuilder.java:77-117]()`.
3. **Resource Rebuilding**: Initializes `ResourceBuilder` using filtering predicates from `RequiredEntriesScanner`, rebuilding the resource table and manifest (`resourceBuilder.rebuild()`) `[src/main/java/com/reandroid/graph/ApkBuilder.java:52-64]()`.
4. **File Purging**: Removes unreferenced `ResFile` entries from the module's `ZipEntryMap` (`cleanUnusedResFiles()`) `[src/main/java/com/reandroid/graph/ApkBuilder.java:127-146]()`.

```mermaid
graph TD
    AB["ApkBuilder.apply()"] --> IFR["resolveInlineIntegerFieldCalls()"]
    IFR --> CD["cleanDex()"]
    CD --> RB["ResourceBuilder.rebuild()"]
    RB --> CUR["cleanUnusedResFiles()"]
    CUR --> ZIP["ZipEntryMap.remove()"]
```
Sources: `[src/main/java/com/reandroid/graph/ApkBuilder.java:34-184]()`

---

# Page: Performance Optimization

# Performance Optimization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/main/java/com/reandroid/apk/AndroidFrameworks.java](src/main/java/com/reandroid/apk/AndroidFrameworks.java)
- [src/main/java/com/reandroid/apk/FrameworkApk.java](src/main/java/com/reandroid/apk/FrameworkApk.java)
- [src/main/java/com/reandroid/apk/FrameworkOptimizer.java](src/main/java/com/reandroid/apk/FrameworkOptimizer.java)
- [src/main/java/com/reandroid/arsc/chunk/xml/ResXmlIDMap.java](src/main/java/com/reandroid/arsc/chunk/xml/ResXmlIDMap.java)
- [src/main/java/com/reandroid/arsc/item/FixedLengthString.java](src/main/java/com/reandroid/arsc/item/FixedLengthString.java)
- [src/main/java/com/reandroid/arsc/item/ResXmlID.java](src/main/java/com/reandroid/arsc/item/ResXmlID.java)
- [src/main/java/com/reandroid/arsc/item/ResXmlString.java](src/main/java/com/reandroid/arsc/item/ResXmlString.java)
- [src/main/java/com/reandroid/arsc/item/SpecString.java](src/main/java/com/reandroid/arsc/item/SpecString.java)
- [src/main/java/com/reandroid/arsc/item/StringItem.java](src/main/java/com/reandroid/arsc/item/StringItem.java)
- [src/main/java/com/reandroid/arsc/item/StyleItem.java](src/main/java/com/reandroid/arsc/item/StyleItem.java)
- [src/main/java/com/reandroid/arsc/item/TableString.java](src/main/java/com/reandroid/arsc/item/TableString.java)
- [src/main/java/com/reandroid/arsc/item/TypeString.java](src/main/java/com/reandroid/arsc/item/TypeString.java)
- [src/main/java/com/reandroid/arsc/pool/ResXmlStringPool.java](src/main/java/com/reandroid/arsc/pool/ResXmlStringPool.java)
- [src/main/java/com/reandroid/arsc/pool/StringPool.java](src/main/java/com/reandroid/arsc/pool/StringPool.java)
- [src/main/java/com/reandroid/dex/data/AnnotationSet.java](src/main/java/com/reandroid/dex/data/AnnotationSet.java)
- [src/main/java/com/reandroid/utils/HashSetStore.java](src/main/java/com/reandroid/utils/HashSetStore.java)
- [src/main/java/com/reandroid/utils/collection/ArrayCollection.java](src/main/java/com/reandroid/utils/collection/ArrayCollection.java)
- [src/main/java/com/reandroid/utils/collection/ArrayUtil.java](src/main/java/com/reandroid/utils/collection/ArrayUtil.java)
- [src/main/java/com/reandroid/utils/collection/CollectionUtil.java](src/main/java/com/reandroid/utils/collection/CollectionUtil.java)
- [src/main/java/com/reandroid/utils/collection/FilterIterator.java](src/main/java/com/reandroid/utils/collection/FilterIterator.java)
- [src/main/java/com/reandroid/utils/collection/GroupMap.java](src/main/java/com/reandroid/utils/collection/GroupMap.java)
- [src/main/java/com/reandroid/utils/collection/InstanceIterator.java](src/main/java/com/reandroid/utils/collection/InstanceIterator.java)
- [src/main/java/com/reandroid/utils/collection/MultiMap.java](src/main/java/com/reandroid/utils/collection/MultiMap.java)
- [src/main/java/com/reandroid/utils/collection/ReversedIterator.java](src/main/java/com/reandroid/utils/collection/ReversedIterator.java)
- [src/main/java/com/reandroid/utils/collection/UniqueIterator.java](src/main/java/com/reandroid/utils/collection/UniqueIterator.java)

</details>



This page provides guidance on optimizing performance when working with large APKs in ARSCLib. It covers techniques for reducing memory usage, improving string pool compression, framework optimization, and handling resource-intensive operations efficiently.

## Overview

ARSCLib provides mechanisms to optimize performance when processing large APKs, string pools, and framework structures. These optimizations minimize memory overhead and execution time during resource inspection and manipulation.

Title: String Pool Compression Flow
```mermaid
flowchart TD
    SP["StringPool"] --> CD["compressDuplicates()"]
    CD --> EU["ensureStringLinkUnlockedInternal()"]
    EU --> PM["poolMap.findDuplicates()"]
    PM --> TR["first.transferReferences(item)"]
```
Sources: [src/main/java/com/reandroid/arsc/pool/StringPool.java:177-186]()

## String Pool Compression and Deduplication

String pools inside `resources.arsc` and binary XML chunks can grow large. ARSCLib offers deduplication mechanisms via `StringPool`.

Title: StringPool Deduplication Pipeline
```mermaid
flowchart TD
    A["StringPool<T>"] --> B["compressDuplicates()"]
    B --> C["ensureStringLinkUnlockedInternal()"]
    C --> D["MultiMap poolMap"]
    D --> E["findDuplicates()"]
    E --> F["Transfer references & merge items"]
```
Sources: [src/main/java/com/reandroid/arsc/pool/StringPool.java:177-186]()

Methods like `compressDuplicates()` locate duplicate string entries within the pool, updating references so that redundant items can be safely purged or merged, minimizing output size [src/main/java/com/reandroid/arsc/pool/StringPool.java:177-186](). Additionally, unused strings can be identified and removed using `removeUnusedStrings()` [src/main/java/com/reandroid/arsc/pool/StringPool.java:187-189]().

Sources: [src/main/java/com/reandroid/arsc/pool/StringPool.java:177-189]()

## Framework Optimization

Framework APKs (such as framework resources) contain numerous files and non-essential entries. `FrameworkApk` and `FrameworkOptimizer` streamline these resources.

Title: Framework Optimization Workflow
```mermaid
flowchart TD
    FA["FrameworkApk"] --> FO["FrameworkOptimizer"]
    FO --> OT["optimizeTable(FrameworkTable, AndroidManifestBlock)"]
    OT --> CF["clearFiles(ZipEntryMap)"]
    CF --> UC["UncompressedFiles.clearExtensions()"]
```
Sources: [src/main/java/com/reandroid/apk/FrameworkApk.java:177-197](), [src/main/java/com/reandroid/apk/FrameworkOptimizer.java:45-66]()

When `FrameworkApk.optimize()` is invoked, it delegates to `FrameworkOptimizer` to strip away irrelevant assets, compress the manifest to contain only essential application components, and prune unnecessary zip entries [src/main/java/com/reandroid/apk/FrameworkApk.java:177-197](), [src/main/java/com/reandroid/apk/FrameworkOptimizer.java:45-66]().

Sources: [src/main/java/com/reandroid/apk/FrameworkApk.java:177-197](), [src/main/java/com/reandroid/apk/FrameworkOptimizer.java:45-66]()

## Lazy Loading and Reference Linking

To conserve memory during initial parsing, ARSCLib defers expensive operations until explicitly requested.

Title: Lazy Link Unlocking Architecture
```mermaid
flowchart TD
    A["StringItem"] --> B["ensureStringLinkUnlocked()"]
    B --> C["StringPool.ensureStringLinkUnlockedInternal()"]
    C --> D["linkStrings() / reloadPoolMap()"]
```
Sources: [src/main/java/com/reandroid/arsc/item/StringItem.java:82-97](), [src/main/java/com/reandroid/arsc/pool/StringPool.java:132-141]()

String and style items maintain lazy links via `ensureStringLinkUnlocked()`, preventing full index resolution until structural modifications or serialization occur [src/main/java/com/reandroid/arsc/item/StringItem.java:82-97](), [src/main/java/com/reandroid/arsc/pool/StringPool.java:132-141]().

Sources: [src/main/java/com/reandroid/arsc/item/StringItem.java:82-97](), [src/main/java/com/reandroid/arsc/pool/StringPool.java:132-141]()

## Collection and Memory Management Utilities

ARSCLib utilizes high-performance custom collections and utility classes like `ArrayCollection` and `CollectionUtil` to minimize object allocation overhead when querying large sets of items.

Title: Collection Utility Processing
```mermaid
flowchart TD
    A["CollectionUtil"] --> B["count(Iterable)"]
    A --> C["toList(Iterator)"]
    D["ArrayCollection"] --> E["filter(Predicate)"]
    D --> F["sort(Comparator)"]
```
Sources: [src/main/java/com/reandroid/utils/collection/CollectionUtil.java:110-129](), [src/main/java/com/reandroid/utils/collection/ArrayCollection.java:89-97]()

Using `ArrayCollection` and utility iterators allows efficient filtering, counting, and sorting without creating excessive wrapper objects [src/main/java/com/reandroid/utils/collection/CollectionUtil.java:110-129](), [src/main/java/com/reandroid/utils/collection/ArrayCollection.java:89-97]().

Sources: [src/main/java/com/reandroid/utils/collection/CollectionUtil.java:110-129](), [src/main/java/com/reandroid/utils/collection/ArrayCollection.java:89-97]()

## Best Practices for Large APKs

1. **Invoke Framework Optimization**: Use `FrameworkApk.optimize()` on framework or system APKs to eliminate bloat [src/main/java/com/reandroid/apk/FrameworkApk.java:177-197]().
2. **Compress String Pools**: Call `StringPool.compressDuplicates()` prior to serialization to collapse redundant strings [src/main/java/com/reandroid/arsc/pool/StringPool.java:177-186]().
3. **Clean Unused Elements**: Utilize `StringPool.removeUnusedStrings()` to strip dead string resources [src/main/java/com/reandroid/arsc/pool/StringPool.java:187-189]().
4. **Leverage Lazy Link Unlocking**: Avoid premature traversal of string-to-style links until necessary [src/main/java/com/reandroid/arsc/item/StringItem.java:82-97]().

Sources: [src/main/java/com/reandroid/apk/FrameworkApk.java:177-197](), [src/main/java/com/reandroid/arsc/pool/StringPool.java:177-189](), [src/main/java/com/reandroid/arsc/item/StringItem.java:82-97]()

---

# Page: Glossary

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/main/java/com/reandroid/apk/ApkModule.java](src/main/java/com/reandroid/apk/ApkModule.java)
- [src/main/java/com/reandroid/apk/ApkModuleXmlDecoder.java](src/main/java/com/reandroid/apk/ApkModuleXmlDecoder.java)
- [src/main/java/com/reandroid/apk/ApkModuleXmlEncoder.java](src/main/java/com/reandroid/apk/ApkModuleXmlEncoder.java)
- [src/main/java/com/reandroid/apk/PathMap.java](src/main/java/com/reandroid/apk/PathMap.java)
- [src/main/java/com/reandroid/apk/PathSanitizer.java](src/main/java/com/reandroid/apk/PathSanitizer.java)
- [src/main/java/com/reandroid/apk/ResFile.java](src/main/java/com/reandroid/apk/ResFile.java)
- [src/main/java/com/reandroid/apk/xmlencoder/FilePathEncoder.java](src/main/java/com/reandroid/apk/xmlencoder/FilePathEncoder.java)
- [src/main/java/com/reandroid/apk/xmlencoder/XMLTableBlockEncoder.java](src/main/java/com/reandroid/apk/xmlencoder/XMLTableBlockEncoder.java)
- [src/main/java/com/reandroid/arsc/ApkFile.java](src/main/java/com/reandroid/arsc/ApkFile.java)
- [src/main/java/com/reandroid/arsc/array/EntryArray.java](src/main/java/com/reandroid/arsc/array/EntryArray.java)
- [src/main/java/com/reandroid/arsc/array/PackageArray.java](src/main/java/com/reandroid/arsc/array/PackageArray.java)
- [src/main/java/com/reandroid/arsc/array/SpecTypePairArray.java](src/main/java/com/reandroid/arsc/array/SpecTypePairArray.java)
- [src/main/java/com/reandroid/arsc/array/TypeBlockArray.java](src/main/java/com/reandroid/arsc/array/TypeBlockArray.java)
- [src/main/java/com/reandroid/arsc/chunk/MainChunk.java](src/main/java/com/reandroid/arsc/chunk/MainChunk.java)
- [src/main/java/com/reandroid/arsc/chunk/PackageBlock.java](src/main/java/com/reandroid/arsc/chunk/PackageBlock.java)
- [src/main/java/com/reandroid/arsc/chunk/SpecBlock.java](src/main/java/com/reandroid/arsc/chunk/SpecBlock.java)
- [src/main/java/com/reandroid/arsc/chunk/TableBlock.java](src/main/java/com/reandroid/arsc/chunk/TableBlock.java)
- [src/main/java/com/reandroid/arsc/chunk/TypeBlock.java](src/main/java/com/reandroid/arsc/chunk/TypeBlock.java)
- [src/main/java/com/reandroid/arsc/chunk/xml/AndroidManifestBlock.java](src/main/java/com/reandroid/arsc/chunk/xml/AndroidManifestBlock.java)
- [src/main/java/com/reandroid/arsc/chunk/xml/ResXmlAttribute.java](src/main/java/com/reandroid/arsc/chunk/xml/ResXmlAttribute.java)
- [src/main/java/com/reandroid/arsc/chunk/xml/ResXmlDocument.java](src/main/java/com/reandroid/arsc/chunk/xml/ResXmlDocument.java)
- [src/main/java/com/reandroid/arsc/chunk/xml/ResXmlElement.java](src/main/java/com/reandroid/arsc/chunk/xml/ResXmlElement.java)
- [src/main/java/com/reandroid/arsc/chunk/xml/ResXmlNode.java](src/main/java/com/reandroid/arsc/chunk/xml/ResXmlNode.java)
- [src/main/java/com/reandroid/arsc/chunk/xml/ResXmlPullParser.java](src/main/java/com/reandroid/arsc/chunk/xml/ResXmlPullParser.java)
- [src/main/java/com/reandroid/arsc/chunk/xml/ResXmlStartElement.java](src/main/java/com/reandroid/arsc/chunk/xml/ResXmlStartElement.java)
- [src/main/java/com/reandroid/arsc/chunk/xml/ResXmlTextNode.java](src/main/java/com/reandroid/arsc/chunk/xml/ResXmlTextNode.java)
- [src/main/java/com/reandroid/arsc/container/SpecTypePair.java](src/main/java/com/reandroid/arsc/container/SpecTypePair.java)
- [src/main/java/com/reandroid/arsc/model/ResourceEntry.java](src/main/java/com/reandroid/arsc/model/ResourceEntry.java)
- [src/main/java/com/reandroid/arsc/value/Entry.java](src/main/java/com/reandroid/arsc/value/Entry.java)
- [src/main/java/com/reandroid/arsc/value/ValueItem.java](src/main/java/com/reandroid/arsc/value/ValueItem.java)
- [src/main/java/com/reandroid/dex/key/AnnotationSetKey.java](src/main/java/com/reandroid/dex/key/AnnotationSetKey.java)
- [src/main/java/com/reandroid/dex/key/FieldKey.java](src/main/java/com/reandroid/dex/key/FieldKey.java)
- [src/main/java/com/reandroid/dex/key/MethodKey.java](src/main/java/com/reandroid/dex/key/MethodKey.java)
- [src/main/java/com/reandroid/dex/key/ProtoKey.java](src/main/java/com/reandroid/dex/key/ProtoKey.java)
- [src/main/java/com/reandroid/dex/key/TypeKey.java](src/main/java/com/reandroid/dex/key/TypeKey.java)
- [src/main/java/com/reandroid/dex/key/TypeListKey.java](src/main/java/com/reandroid/dex/key/TypeListKey.java)
- [src/main/java/com/reandroid/dex/model/DexClass.java](src/main/java/com/reandroid/dex/model/DexClass.java)
- [src/main/java/com/reandroid/dex/model/DexClassModule.java](src/main/java/com/reandroid/dex/model/DexClassModule.java)
- [src/main/java/com/reandroid/dex/model/DexClassRepository.java](src/main/java/com/reandroid/dex/model/DexClassRepository.java)
- [src/main/java/com/reandroid/dex/model/DexDirectory.java](src/main/java/com/reandroid/dex/model/DexDirectory.java)
- [src/main/java/com/reandroid/dex/model/DexField.java](src/main/java/com/reandroid/dex/model/DexField.java)
- [src/main/java/com/reandroid/dex/model/DexFile.java](src/main/java/com/reandroid/dex/model/DexFile.java)
- [src/main/java/com/reandroid/dex/model/DexFileSourceSet.java](src/main/java/com/reandroid/dex/model/DexFileSourceSet.java)
- [src/main/java/com/reandroid/dex/model/DexLayout.java](src/main/java/com/reandroid/dex/model/DexLayout.java)
- [src/main/java/com/reandroid/dex/model/DexSectionInfo.java](src/main/java/com/reandroid/dex/model/DexSectionInfo.java)
- [src/main/java/com/reandroid/dex/model/RClass.java](src/main/java/com/reandroid/dex/model/RClass.java)
- [src/main/java/com/reandroid/dex/sections/DexLayoutBlock.java](src/main/java/com/reandroid/dex/sections/DexLayoutBlock.java)

</details>



## Purpose and Scope
This page provides precise technical definitions of ARSCLib-specific terminology, architectural abstractions, binary chunk formats, resource table models, DEX file structures, and key representations. Each term is linked directly to its defining classes and implementation files within the codebase to serve as an authoritative reference for developers working with ARSCLib.

---

## 1. Core Abstractions and Containers

### Block
`Block` is the fundamental byte-backed memory and serialization unit in ARSCLib (`[src/main/java/com/reandroid/arsc/base/Block.java]()`). All structured binary data, headers, containers, items, and string pools inherit from `Block`. It manages raw byte arrays, calculates byte offsets, supports hierarchical parent-child relationships, and implements binary reading and writing.

### Chunk
A `Chunk` is a specialized subclass of `Block` that corresponds to standard binary structured blocks found in Android resource tables (`resources.arsc`) and compiled binary XML files (`[src/main/java/com/reandroid/arsc/chunk/Chunk.java]()`). A chunk contains a standard header defining its chunk type identifier, header size, and total byte size.

### ApkModule
`ApkModule` represents a high-level container model for an APK file or split module (`[src/main/java/com/reandroid/apk/ApkModule.java:68-86]()`). It coordinates the zip entry map (`ZipEntryMap`), the resource table (`TableBlock`), the application manifest (`AndroidManifestBlock`), uncompressed files, signatures, and external frameworks.

```mermaid
graph TD
    ApkModule["ApkModule"] --> ZipEntryMap["ZipEntryMap"]
    ApkModule --> TableBlock["TableBlock"]
    ApkModule --> AndroidManifestBlock["AndroidManifestBlock"]
    TableBlock --> PackageBlock["PackageBlock"]
    PackageBlock --> SpecTypePair["SpecTypePair"]
    SpecTypePair --> TypeBlock["TypeBlock"]
```
*Sources: [src/main/java/com/reandroid/apk/ApkModule.java:68-86](), [src/main/java/com/reandroid/arsc/chunk/TableBlock.java:47-48](), [src/main/java/com/reandroid/arsc/chunk/PackageBlock.java:69-73]()*

---

## 2. Resource Table System

### TableBlock
`TableBlock` represents the root chunk of a binary `resources.arsc` resource table (`[src/main/java/com/reandroid/arsc/chunk/TableBlock.java:47-48]()`). It manages the global table string pool (`TableStringPool`) and an array of `PackageBlock` instances.

### PackageBlock
`PackageBlock` represents an individual resource package within a `TableBlock` (`[src/main/java/com/reandroid/arsc/chunk/PackageBlock.java:69-73]()`). It contains package-specific type strings (`TypeStringPool`), spec strings (`SpecStringPool`), library reference arrays, and resource spec-type pairs.

### Entry
`Entry` represents an individual resource entry (`[src/main/java/com/reandroid/arsc/value/Entry.java]()`) defined within a `TypeBlock`. An entry contains resource flags, a key index pointing to the spec string pool, and either a direct resource value (`ResValue`) or a complex resource bag (`ResValueMap`).

### ResConfig
`ResConfig` defines the configuration qualifiers (such as locale, screen density, mobile country code, orientation, and API version) associated with a resource value (`[src/main/java/com/reandroid/arsc/value/ResConfig.java]()`). It enables multi-app configuration matching and resource resolution.

```mermaid
graph TD
    TableBlock["TableBlock"] --> TableStringPool["TableStringPool"]
    TableBlock --> PackageArray["PackageArray"]
    PackageArray --> PackageBlock["PackageBlock"]
    PackageBlock --> TypeStringPool["TypeStringPool"]
    PackageBlock --> SpecTypePairArray["SpecTypePairArray"]
    SpecTypePairArray --> SpecTypePair["SpecTypePair"]
    SpecTypePair --> EntryArray["EntryArray"]
    EntryArray --> Entry["Entry"]
    Entry --> ResConfig["ResConfig"]
    Entry --> ResValue["ResValue"]
```
*Sources: [src/main/java/com/reandroid/arsc/chunk/TableBlock.java:47-66](), [src/main/java/com/reandroid/arsc/chunk/PackageBlock.java:69-96]()*

---

## 3. XML Processing System

### ResXmlDocument
`ResXmlDocument` represents a compiled binary XML document (`[src/main/java/com/reandroid/arsc/chunk/xml/ResXmlDocument.java:33-34]()`), such as a compiled layout, drawable, or manifest file. It handles chunk-based binary parsing, string pools, and DOM tree construction.

### ResXmlElement
`ResXmlElement` represents an XML element node within a binary XML tree (`[src/main/java/com/reandroid/arsc/chunk/xml/ResXmlElement.java:40-44]()`). It manages child nodes, attributes (`ResXmlAttribute`), and namespaces.

### ResXmlAttribute
`ResXmlAttribute` represents an attribute assigned to a `ResXmlElement` (`[src/main/java/com/reandroid/arsc/chunk/xml/ResXmlAttribute.java:51-52]()`). It stores namespace references, name string references, resource name IDs, value types, and raw values.

### AndroidManifestBlock
`AndroidManifestBlock` is a specialized subclass of `ResXmlDocument` optimized for reading, querying, and mutating `AndroidManifest.xml` files (`[src/main/java/com/reandroid/arsc/chunk/xml/AndroidManifestBlock.java:40-40]()`). It provides high-level convenience methods for package names, components, permissions, and attributes.

```mermaid
graph TD
    ResXmlDocument["ResXmlDocument"] --> ResXmlDocumentChunk["ResXmlDocumentChunk"]
    ResXmlDocumentChunk --> ResXmlStringPool["ResXmlStringPool"]
    ResXmlDocumentChunk --> ResXmlNodeList["ResXmlNodeList"]
    ResXmlNodeList --> ResXmlElement["ResXmlElement"]
    ResXmlElement --> ResXmlAttribute["ResXmlAttribute"]
    AndroidManifestBlock["AndroidManifestBlock"] --> ResXmlDocument
```
*Sources: [src/main/java/com/reandroid/arsc/chunk/xml/ResXmlDocument.java:33-40](), [src/main/java/com/reandroid/arsc/chunk/xml/ResXmlElement.java:40-44](), [src/main/java/com/reandroid/arsc/chunk/xml/ResXmlAttribute.java:51-52](), [src/main/java/com/reandroid/arsc/chunk/xml/AndroidManifestBlock.java:40-47]()*

---

## 4. DEX File System and Smali Integration

### DexDirectory
`DexDirectory` manages a collection of `DexFile` instances across an APK or multi-dex module, acting as a unified class repository (`[src/main/java/com/reandroid/dex/model/DexDirectory.java:50-51]()`).

### DexFile
`DexFile` represents a parsed `.dex` container block (`[src/main/java/com/reandroid/dex/model/DexFile.java:35-37]()`) supporting single-layout or multi-layout configurations, header management, section clearing, and merging.

### DexClass
`DexClass` represents a parsed Java class definition (`[src/main/java/com/reandroid/dex/model/DexClass.java:55-58]()`) backed by a `ClassId` and `ClassData`. It exposes declared methods, fields, access flags, and type hierarchies.

### Key
`Key` represents an abstract identifier model (`[src/main/java/com/reandroid/dex/key/TypeKey.java:34-34]()`, `MethodKey`, `FieldKey`, `StringKey`, `ProtoKey`) used throughout DEX processing to uniquely identify types, methods, fields, and prototypes independently of raw file index offsets.

### Ins
`Ins` refers to the instruction hierarchy representing Dalvik bytecode instructions and opcodes parsed from `CodeItem` blocks.

```mermaid
graph TD
    DexDirectory["DexDirectory"] --> DexFile["DexFile"]
    DexFile --> DexContainerBlock["DexContainerBlock"]
    DexContainerBlock --> DexLayout["DexLayout"]
    DexLayout --> ClassId["ClassId"]
    ClassId --> DexClass["DexClass"]
    DexClass --> DexMethod["DexMethod"]
    DexClass --> DexField["DexField"]
    DexMethod --> Ins["DexInstruction / Ins"]
    DexClass --> Key["Key (TypeKey/MethodKey/FieldKey)"]
```
*Sources: [src/main/java/com/reandroid/dex/model/DexDirectory.java:50-58](), [src/main/java/com/reandroid/dex/model/DexFile.java:35-44](), [src/main/java/com/reandroid/dex/model/DexClass.java:55-63](), [src/main/java/com/reandroid/dex/key/TypeKey.java:34-42]()*