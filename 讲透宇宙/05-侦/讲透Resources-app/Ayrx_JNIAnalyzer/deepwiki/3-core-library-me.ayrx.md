<!-- source: DeepWiki mcp.deepwiki.com · repo Ayrx/JNIAnalyzer · page 3 Core Library (me.ayrx) · fetched 2026-11-16 -->

# Core Library (me.ayrx)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [JNIAnalyzer/src/main/java/me/ayrx/jnianalyzer/JNIAnalyzerException.java](JNIAnalyzer/src/main/java/me/ayrx/jnianalyzer/JNIAnalyzerException.java)
- [JNIAnalyzer/src/main/java/me/ayrx/jnianalyzer/JNIUtils.java](JNIAnalyzer/src/main/java/me/ayrx/jnianalyzer/JNIUtils.java)

</details>



The `me.ayrx.jnianalyzer` package houses the core supporting Java library for JNIAnalyzer. It provides modular services for Ghidra data type management, APK parsing via jadx integration, and decompiler helper utilities. 

As a parent page, this section provides a high-level architectural overview of the core library components. For deep technical details, see the child pages:
- [JNIUtils and the jni_all Data Type Archive](#3.1)
- [APK Parsing with jadx (ParseJNIMethods, MethodInformation)](#3.2)
- [DecompilerHelper and Error Handling](#3.3)

```mermaid
graph TD
    sub-title["Core Library Component Overview"]
    A["JNIAnalyzer Ghidra Scripts"] --> B["me.ayrx.jnianalyzer.JNIUtils"]
    A --> C["ParseJNIMethods"]
    A --> D["DecompilerHelper"]
    B --> E["DataTypeManagerService"]
    B --> F["jni_all.gdt"]
    C --> G["JadxDecompiler"]
    D --> H["DecompInterface"]
    
    style A fill:#fff,stroke:#333,stroke-width:2px
    style B fill:#fff,stroke:#333,stroke-width:2px
    style E fill:#fff,stroke:#333,stroke-width:2px
    style F fill:#fff,stroke:#333,stroke-width:2px
```

Sources: [JNIAnalyzer/src/main/java/me/ayrx/jnianalyzer/JNIUtils.java:17-56]()

---

## 3.1 JNIUtils and the jni_all Data Type Archive

The `JNIUtils` class encapsulates Ghidra API interactions required to retrieve JNI-specific data types, load data type archives (`.gdt`), and format structures in the Ghidra listing view. It interacts with Ghidra's `DataTypeManagerService` to find or open `jni_all.gdt` [JNIAnalyzer/src/main/java/me/ayrx/jnianalyzer/JNIUtils.java:27-42] and clears listing ranges to apply `JNINativeMethod` array types [JNIAnalyzer/src/main/java/me/ayrx/jnianalyzer/JNIUtils.java:44-54].

For detailed implementation logic, error handling, and archive management, see [JNIUtils and the jni_all Data Type Archive](#3.1).

```mermaid
graph TD
    sub-title["JNIUtils Workflow"]
    JNIUtils["JNIUtils.getDataTypeManageFromArchiveFile"] --> CheckService["DataTypeManagerService.getDataTypeManagers"]
    CheckService --> Found{"Archive Found?"}
    Found -- Yes --> ReturnMgr["Return existing DataTypeManager"]
    Found -- No --> LoadFile["Application.getModuleDataFile(\"JNIAnalyzer\", \"jni_all.gdt\")"]
    LoadFile --> OpenArchive["DataTypeManagerService.openArchive"]
    OpenArchive --> ReturnMgr
    
    ReturnMgr --> ApplyType["JNIUtils.applyJNINativeMethodType"]
    ApplyType --> ClearListing["FlatProgramAPI.clearListing"]
    ClearListing --> CreateData["FlatProgramAPI.createData ArrayDataType"]
```

Sources: [JNIAnalyzer/src/main/java/me/ayrx/jnianalyzer/JNIUtils.java:17-56]()

---

## 3.2 APK Parsing with jadx (ParseJNIMethods, MethodInformation)

To map native methods back to their original Java signatures, the library integrates jadx components. The parsing utility extracts DEX contents, traverses classes and methods, identifies native declarations, and translates their Java types into JNI signature strings.

For further information regarding method mapping, symbol generation, and data structures, see [APK Parsing with jadx (ParseJNIMethods, MethodInformation)](#3.2).

Sources: [JNIAnalyzer/src/main/java/me/ayrx/jnianalyzer/JNIUtils.java:17-56]()

---

## 3.3 DecompilerHelper and Error Handling

The core library provides helper utilities to streamline interaction with Ghidra's decompiler subsystem (`DecompInterface`), setting up default configurations for high-level P-Code analysis. Additionally, custom runtime exceptions such as `JNIAnalyzerException` are defined to handle analysis failures uniformly [JNIAnalyzer/src/main/java/me/ayrx/jnianalyzer/JNIAnalyzerException.java:3-8].

```mermaid
graph TD
    sub-title["Exception Handling Architecture"]
    ExceptionClass["me.ayrx.jnianalyzer.JNIAnalyzerException"] --> BaseException["java.lang.Exception"]
    DecompHelper["DecompilerHelper"] --> ExceptionClass
    JNIUtils["JNIUtils"] --> ExceptionClass
```

For configuration defaults, timeout handlings, and exception usage patterns, see [DecompilerHelper and Error Handling](#3.3).

Sources: [JNIAnalyzer/src/main/java/me/ayrx/jnianalyzer/JNIAnalyzerException.java:3-8]()

---

