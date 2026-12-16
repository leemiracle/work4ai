<!-- source: DeepWiki mcp.deepwiki.com · repo REAndroid/ARSCLib · page 2 APK Module System · fetched 2026-11-16 -->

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

