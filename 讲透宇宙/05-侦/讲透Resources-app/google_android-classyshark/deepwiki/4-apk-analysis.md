<!-- source: DeepWiki mcp.deepwiki.com · repo google/android-classyshark · page 4 APK Analysis · fetched 2026-11-16 -->

# APK Analysis

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ClassySharkWS/src/com/google/classyshark/silverghost/translator/apk/ApkTranslator.java](ClassySharkWS/src/com/google/classyshark/silverghost/translator/apk/ApkTranslator.java)
- [ClassySharkWS/src/com/google/classyshark/silverghost/translator/apk/dashboard/ApkDashboard.java](ClassySharkWS/src/com/google/classyshark/silverghost/translator/apk/dashboard/ApkDashboard.java)
- [ClassySharkWS/src/com/google/classyshark/silverghost/translator/apk/dashboard/ApkNativeMethodsVisitor.java](ClassySharkWS/src/com/google/classyshark/silverghost/translator/apk/dashboard/ApkNativeMethodsVisitor.java)
- [ClassySharkWS/src/com/google/classyshark/silverghost/translator/apk/dashboard/ClassesDexDataEntry.java](ClassySharkWS/src/com/google/classyshark/silverghost/translator/apk/dashboard/ClassesDexDataEntry.java)
- [ClassySharkWS/src/com/google/classyshark/silverghost/translator/apk/dashboard/manifest/AndroidManifestPlainTextReader.java](ClassySharkWS/src/com/google/classyshark/silverghost/translator/apk/dashboard/manifest/AndroidManifestPlainTextReader.java)
- [ClassySharkWS/src/com/google/classyshark/silverghost/translator/apk/dashboard/manifest/ManifestInspector.java](ClassySharkWS/src/com/google/classyshark/silverghost/translator/apk/dashboard/manifest/ManifestInspector.java)
- [ClassySharkWS/src/com/google/classyshark/silverghost/translator/java/dex/MultidexReader.java](ClassySharkWS/src/com/google/classyshark/silverghost/translator/java/dex/MultidexReader.java)

</details>



## Purpose and Scope

The APK Analysis system in ClassyShark provides comprehensive examination of Android Application Packages (APKs). It extracts and presents critical information about DEX files, native libraries, Android manifest configurations, and potential security issues, enabling developers to understand the structure and characteristics of APK files. This page documents the architecture and key components of the APK analysis subsystem.

For information about specific APK components like DEX files and manifest analysis, see [DEX Analysis](#4.2) and [Manifest Analysis](#4.3).

## Architecture Overview

The APK Analysis system consists of several interconnected components that extract, process, and present information about APK files.

```mermaid
graph TD
    A["ApkTranslator"] --> B["ApkDashboard"]
    B --> C["MultidexReader"]
    B --> D["JavaDependenciesInspector"]
    B --> E["ManifestInspector"]
    E --> F["AndroidManifestPlainTextReader"]
    E --> G["ReceiverActionsBL"]
    B --> H["ApkNativeMethodsVisitor"]
    C --> I["ClassesDexDataEntry"]
    
    A --> J["SilverGhost"] 
    J --> A
```

Sources: [ClassySharkWS/src/com/google/classyshark/silverghost/translator/apk/ApkTranslator.java:30-82](), [ClassySharkWS/src/com/google/classyshark/silverghost/translator/apk/dashboard/ApkDashboard.java:37-212]()

The analysis process follows these steps:

1. The `ApkTranslator` receives an APK file for analysis
2. It creates an `ApkDashboard` to collect and organize information
3. The `ApkDashboard` uses specialized components to extract different aspects of the APK
4. Results are formatted into a readable table and returned to the caller

## Analysis Flow

The following diagram illustrates the data flow during APK analysis:

```mermaid
sequenceDiagram
    participant User as "User"
    participant AT as "ApkTranslator"
    participant AD as "ApkDashboard"
    participant MDR as "MultidexReader"
    participant MI as "ManifestInspector"
    participant AMPR as "AndroidManifestPlainTextReader"
    
    User->>AT: Provide APK file
    AT->>AD: Create dashboard
    AT->>AD: inspect()
    AD->>MDR: fillApkDashboard()
    MDR->>AD: Extract DEX info
    MDR->>AD: Extract native libraries
    MDR->>AD: Extract class names
    AD->>MI: getManifestRecommendations()
    MI->>AMPR: Parse AndroidManifest.xml
    AMPR->>MI: Return actions with receivers
    MI->>AD: Return manifest analysis
    AD->>AT: Return formatted results
    AT->>User: Display dashboard
```

Sources: [ClassySharkWS/src/com/google/classyshark/silverghost/translator/apk/ApkTranslator.java:53-62](), [ClassySharkWS/src/com/google/classyshark/silverghost/translator/apk/dashboard/ApkDashboard.java:53-55](), [ClassySharkWS/src/com/google/classyshark/silverghost/translator/java/dex/MultidexReader.java:40-143]()

## APK Dashboard

The `ApkDashboard` is the central data structure that collects and organizes information about the APK. It serves as a model for presenting the extracted information to users.

### Data Collected

The dashboard collects several types of information:

| Data Type | Description | Storage Structure |
|-----------|-------------|-------------------|
| DEX Files | Standard DEX files (classes.dex, classes2.dex, etc.) | `classesDexEntries` ArrayList |
| Custom DEX Files | DEX files in non-standard locations | `customClassesDexEntries` ArrayList |
| Native Libraries | .so files in the APK | `nativeLibs` List |
| Native Dependencies | Libraries required by native components | `nativeDependencies` ArrayList |
| Native Errors | Problems with native components | `nativeErrors` List |
| All Classes | Complete list of classes in the APK | `allClasses` List |

Sources: [ClassySharkWS/src/com/google/classyshark/silverghost/translator/apk/dashboard/ApkDashboard.java:39-45]()

### Information Display

The APK Dashboard formats information into a table with recommendations and descriptions:

```mermaid
graph TD
    AD["ApkDashboard.toString()"] --> DT["Create table data"]
    DT --> DC["Add DEX entries"]
    DT --> JE["Add Java dependencies errors"]
    DT --> MR["Add manifest recommendations"]
    DT --> NL["Add native library errors"]
    DC --> T["Format as table"]
    JE --> T
    MR --> T
    NL --> T
    T --> R["Return formatted table"]
```

Sources: [ClassySharkWS/src/com/google/classyshark/silverghost/translator/apk/dashboard/ApkDashboard.java:164-202]()

## DEX Analysis

ClassyShark's APK Analysis system performs detailed examination of DEX files within APKs, including support for multi-dex applications.

### Multi-dex Support

The system can detect and analyze multiple DEX files within an APK:

```mermaid
graph TD
    MDR["MultidexReader"] --> PR["Process regular DEX files"]
    MDR --> PI["Process inner ZIP/JAR with DEX files"]
    PR --> CD["Create ClassesDexDataEntry"]
    PI --> CD
    CD --> SM["Store method counts"]
    CD --> SN["Store native method info"]
    CD --> SC["Store classes with native methods"]
    
    MDR --> RC["Read class names from all DEX files"]
    RC --> SA["Store all class names"]
```

Sources: [ClassySharkWS/src/com/google/classyshark/silverghost/translator/java/dex/MultidexReader.java:40-143](), [ClassySharkWS/src/com/google/classyshark/silverghost/translator/java/dex/MultidexReader.java:145-231]()

### Native Method Analysis

For each DEX file, the system collects information about native methods:

```mermaid
classDiagram
    class ApkNativeMethodsVisitor {
        -ClassesDexDataEntry dexData
        +visitClass()
        +visitMethod()
    }
    
    class ClassesDexDataEntry {
        +int index
        +int nativeMethodsCount
        +Set~String~ classesWithNativeMethods
        +int allMethods
        +List~String~ syntheticAccessors
        +getName()
        +toString()
    }
    
    ApkNativeMethodsVisitor --> ClassesDexDataEntry: Updates
```

Sources: [ClassySharkWS/src/com/google/classyshark/silverghost/translator/apk/dashboard/ApkNativeMethodsVisitor.java:25-59](), [ClassySharkWS/src/com/google/classyshark/silverghost/translator/apk/dashboard/ClassesDexDataEntry.java:23-63]()

## Manifest Analysis

ClassyShark's APK Analysis examines the AndroidManifest.xml file to identify potential security issues and configuration problems.

### Manifest Inspection Process

```mermaid
graph TD
    MI["ManifestInspector"] --> GM["Get manifest content"]
    GM --> AMPTR["Create AndroidManifestPlainTextReader"]
    AMPTR --> GA["Get actions with receivers"]
    GA --> RABL["Process with ReceiverActionsBL"]
    RABL --> BL["Check against blacklist"]
    BL --> RI["Return inspection results"]
```

Sources: [ClassySharkWS/src/com/google/classyshark/silverghost/translator/apk/dashboard/manifest/ManifestInspector.java:25-49](), [ClassySharkWS/src/com/google/classyshark/silverghost/translator/apk/dashboard/manifest/AndroidManifestPlainTextReader.java:42-118]()

### Manifest Content Extraction

The `AndroidManifestPlainTextReader` extracts key information from the manifest using XPath:

1. Receiver actions: Extracts all `<action>` elements within `<receiver>` elements
2. Services: Extracts all `<service>` elements

This information is used to identify potential security issues, such as receivers listening for system broadcasts that might expose sensitive functionality.

Sources: [ClassySharkWS/src/com/google/classyshark/silverghost/translator/apk/dashboard/manifest/AndroidManifestPlainTextReader.java:72-96](), [ClassySharkWS/src/com/google/classyshark/silverghost/translator/apk/dashboard/manifest/AndroidManifestPlainTextReader.java:98-117]()

## Native Library Analysis

The APK Analysis system examines native libraries (.so files) within the APK to identify dependencies and potential issues.

### Native Library Extraction and Analysis

```mermaid
graph TD
    MDR["MultidexReader"] --> DNL["Detect native libraries"]
    DNL --> ENL["Extract native libraries"]
    ENL --> ADR["Analyze dependencies using Elf reader"]
    ADR --> CDP["Collect dependency information"]
    ADR --> DSI["Create DynamicSymbolsInspector"]
    DSI --> CNE["Check for native errors"]
    CNE --> SN["Store native library info"]
```

Sources: [ClassySharkWS/src/com/google/classyshark/silverghost/translator/java/dex/MultidexReader.java:116-133]()

### Native Library Inspection

The system checks for private API usage in native libraries:

```mermaid
graph TD
    AD["ApkDashboard"] --> GP["getPrivateLibErrorTag()"]
    GP --> PNI["PrivateNativeLibsInspector.isPrivate()"]
    PNI --> C["Check against known private APIs"]
    C --> R["Return error if private API found"]
```

Sources: [ClassySharkWS/src/com/google/classyshark/silverghost/translator/apk/dashboard/ApkDashboard.java:82-90]()

## Integration with ClassyShark

The APK Analysis system integrates with the rest of ClassyShark through the `ApkTranslator`, which implements the common `Translator` interface. This allows the APK analysis functionality to be used in both the GUI and CLI interfaces.

```mermaid
classDiagram
    class Translator {
        <<interface>>
        +getClassName()
        +addMapper()
        +apply()
        +getElementsList()
        +getDependencies()
    }
    
    class ApkTranslator {
        -File apkFile
        -ApkDashboard apkDashboard
        -List~ELEMENT~ elements
        +ApkTranslator(File)
        +apply()
        +getElementsList()
        +getDependencies()
    }
    
    Translator <|-- ApkTranslator : implements
```

Sources: [ClassySharkWS/src/com/google/classyshark/silverghost/translator/apk/ApkTranslator.java:30-82]()

## Conclusion

ClassyShark's APK Analysis system provides a comprehensive view of an Android application package, extracting and presenting information about DEX files, native libraries, the Android manifest, and other components. It identifies potential issues and presents the results in a readable format, helping developers understand and improve their Android applications.

---

