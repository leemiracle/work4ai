<!-- source: DeepWiki mcp.deepwiki.com · repo Ayrx/JNIAnalyzer · page 1 Overview · fetched 2026-11-16 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [JNIAnalyzer/extension.properties](JNIAnalyzer/extension.properties)
- [README.md](README.md)

</details>



## Purpose and Scope

`JNIAnalyzer` is a Ghidra extension designed to streamline the analysis of Android NDK native libraries (`.so` files) [README.md:1-4] [JNIAnalyzer/extension.properties:1-2]. It automates the tedious processes of recovering Java Native Interface (JNI) method signatures, resolving dynamic registrations via `RegisterNatives`, and parsing application packages to map native functions back to their Java counterparts [README.md:16-43] [JNIAnalyzer/extension.properties:1-2]. 

This parent page provides a high-level summary of the extension's capabilities and architecture. For detailed installation steps, build configurations, and comprehensive workflow documentation, refer to the child pages:
- [Installation and Getting Started](#1.1)
- [Analysis Workflow and Concepts](#1.2)

Sources: `README.md:1-49`, `JNIAnalyzer/extension.properties:1-5`

---

## Extension Architecture and Core Components

The extension bridges static analysis in Ghidra with external application artifacts like APKs and dynamic trace logs. It comprises three primary user-facing Ghidra scripts supported by a shared core utility library (`me.ayrx`) [README.md:14-43].

```mermaid
graph TD
    User["User/Ghidra Workspace"] --> JNI[JNIAnalyzer.java]
    User --> Reg[RegisterNatives.java]
    User --> Trace[TraceRegisterNatives.java]
    
    JNI --> Utils[JNIUtils]
    Reg --> Utils
    Trace --> Utils
    
    JNI --> Jadx["ParseJNIMethods / JadxDecompiler"]
    Trace --> Gson["Gson JSON Parser"]
    Reg --> PCode["Ghidra P-Code / HighFunction"]
    
    Utils --> GDT["jni_all.gdt Archive"]
    
    classDef default fill:none,stroke:#000,stroke-width:1px;
```
*Figure 1: High-level architectural overview mapping user scripts to core utility and parsing modules.*

Sources: `README.md:14-43`, `JNIAnalyzer/extension.properties:1-2`

---

## Analysis Pipelines

The extension supports multiple analysis entry points depending on the available input data (raw binaries, APKs, or runtime execution traces):

```mermaid
graph LR
    APK["APK File"] -->|ParseJNIMethods| Jadx["JadxDecompiler"]
    Jadx -->|Extract Signatures| JNI[JNIAnalyzer.java]
    JNI -->|Apply Types| Ghidra[Ghidra Listing]
    
    JSON["Trace JSON"] -->|Gson Parse| Trace[TraceRegisterNatives.java]
    Trace -->|Rebase & Label| Ghidra
    
    Binary["Native Library"] -->|P-Code Analysis| Reg[RegisterNatives.java]
    Reg -->|Identify JNINativeMethod| Ghidra
    
    classDef default fill:none,stroke:#000,stroke-width:1px;
```
*Figure 2: End-to-end data flow mapping input artifacts through analysis modules to the Ghidra database.*

Sources: `README.md:16-43`

---

## Child Pages

For deeper technical details, implementation specifics, and operational guides, please consult the child documentation:

- **1.1 Installation and Getting Started**: Covers building the extension package with Gradle (`-PGHIDRA_INSTALL_DIR`), installing the distribution `.zip` archive via Ghidra's Extension Manager, and executing the provided scripts [README.md:8-12].
- **1.2 Analysis Workflow and Concepts**: Details the end-to-end usage flow (APK parsing via `jadx`, signature application, trace JSON ingestion, and P-Code based discovery), alongside opt-out mechanisms like `JNIAnalyzer:IGNORE` [README.md:22-25, 36-41] [JNIAnalyzer/extension.properties:2].

Sources: `README.md:8-43`, `JNIAnalyzer/extension.properties:1-2`

---

