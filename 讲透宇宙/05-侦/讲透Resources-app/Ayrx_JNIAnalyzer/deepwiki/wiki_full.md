# Page: Overview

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

# Page: Installation and Getting Started

# Installation and Getting Started

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [JNIAnalyzer/build.gradle](JNIAnalyzer/build.gradle)
- [JNIAnalyzer/gradlew](JNIAnalyzer/gradlew)
- [README.md](README.md)

</details>



## Purpose and Scope

This section covers the end-to-end setup workflow for the JNIAnalyzer Ghidra extension. It details how the Gradle build system resolves the target Ghidra installation directory, how the extension is packaged into a distribution zip, how to install it via Ghidra's extension manager, and how to execute the provided scripts (`JNIAnalyzer.java`, `RegisterNatives.java`, and `TraceRegisterNatives.java`) within the Ghidra script environment.

Sources: [README.md:1-48](), [JNIAnalyzer/build.gradle:1-33]()

---

## Building the Extension with Gradle

JNIAnalyzer relies on Ghidra's built-in extension build infrastructure. To compile the project and generate a distribution package, you must provide the absolute path to your local Ghidra installation directory. This can be achieved either by setting an environment variable or by passing a Gradle project property.

### Gradle Configuration Mechanics

The build configuration is handled by `JNIAnalyzer/build.gradle`, which checks for the presence of `GHIDRA_INSTALL_DIR` in either the system environment or project properties. If found, it dynamically applies Ghidra's shared `buildExtension.gradle` script from the support directory; otherwise, it aborts with a `GradleException`.

```groovy
def ghidraInstallDir

if (System.env.GHIDRA_INSTALL_DIR) {
	ghidraInstallDir = System.env.GHIDRA_INSTALL_DIR
}
else if (project.hasProperty("GHIDRA_INSTALL_DIR")) {
	ghidraInstallDir = project.getProperty("GHIDRA_INSTALL_DIR")
}

if (ghidraInstallDir) {
	apply from: new File(ghidraInstallDir).getCanonicalPath() + "/support/buildExtension.gradle"
}
else {
	throw new GradleException("GHIDRA_INSTALL_DIR is not defined!")
}
```

### Build Commands

To build the extension package, run one of the following commands from the root of the cloned repository:

Using a project property:
```bash
gradle -PGHIDRA_INSTALL_DIR=/path/to/ghidra
```

Using an environment variable:
```bash
export GHIDRA_INSTALL_DIR=/path/to/ghidra
gradle buildExtension
```

Successful execution compiles the Java source files, bundles the required dependencies from `lib/`, and outputs a distribution zip file into the `dist/` directory.

```mermaid
graph TD
    UserInput["User Input (-PGHIDRA_INSTALL_DIR)"] --> BuildGradle["JNIAnalyzer/build.gradle"]
    BuildGradle --> CheckEnv{"GHIDRA_INSTALL_DIR defined?"}
    CheckEnv -->|Yes| ApplyScript["Apply buildExtension.gradle"]
    CheckEnv -->|No| ThrowErr["Throw GradleException"]
    ApplyScript --> PackageExt["Generate .zip in dist/"]
```
*Figure 1.1: Gradle build configuration flow and property resolution.*

Sources: [README.md:8-13](), [JNIAnalyzer/build.gradle:1-33]()

---

## Installing the Extension in Ghidra

Once the extension zip file has been built successfully, it must be installed into your Ghidra workspace:

1. Launch Ghidra and open the **Project Window** [README.md:8-11]().
2. Navigate to the top menu and select `File` -> `Install Extensions...` [README.md:8-11]().
3. Click the `+` (Add Extension) button in the dialog window.
4. Browse to the cloned repository folder and select the generated `.zip` archive located within the `dist/` directory [README.md:8-11]().
5. Ensure the checkbox next to the newly added `JNIAnalyzer` extension is checked and click **OK** [README.md:8-11]().
6. **Restart Ghidra** to load the extension classes, scripts, and data archives into the environment [README.md:8-12]().

Sources: [README.md:8-13]()

---

## Running the Scripts

After restarting Ghidra with the extension installed, three user-facing scripts become available through Ghidra's Script Manager (`Window` -> `Script Manager`).

```mermaid
graph TD
    GhidraUI["Ghidra Script Manager Window"] --> JNIAnalyzerScript["JNIAnalyzer.java"]
    GhidraUI --> RegNativesScript["RegisterNatives.java"]
    GhidraUI --> TraceScript["TraceRegisterNatives.java"]
    
    JNIAnalyzerScript -->|"Extracts APK methods via jadx"| MethodMatch["Function Signature Application"]
    RegNativesScript -->|"P-code analysis of JNIEnv offset 0x35c"| PCodeScan["RegisterNatives Detection"]
    TraceScript -->|"Parses JSON trace output via Gson"| TraceIngest["Dynamic Symbol Rebasing"]
```
*Figure 1.2: Script execution routing from Ghidra UI to core implementation tasks.*

### 1. JNIAnalyzer.java (Signature Application)
* **Purpose**: Uses the [jadx](https://github.com/skylot/jadx) decompiler engine to extract native method signatures from an APK file and apply them to matching functions within the binary [README.md:16-20]().
* **Behavior**: Overwrites existing return types and parameter definitions [README.md:22-23](). To protect specific functions from being modified, annotate them with `JNIAnalyzer:IGNORE` in the function comment [README.md:24-25]().

### 2. RegisterNatives.java (Experimental P-Code Analysis)
* **Purpose**: Scans functions for dynamic registration calls via `RegisterNatives` [README.md:36-41]().
* **Behavior**: Uses Ghidra's P-Code API to resolve varnodes and locate references, applying the `JNINativeMethod` structure type to relevant data structures [README.md:38-41]().

### 3. TraceRegisterNatives.java (Trace Ingestion)
* **Purpose**: Parses JSON output generated by external tracing tools [README.md:29-32]().
* **Behavior**: Rebases addresses against the image base and labels dynamically registered method arrays in the Ghidra listing [README.md:31-32]().

Sources: [README.md:14-44]()

---

# Page: Analysis Workflow and Concepts

# Analysis Workflow and Concepts

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [JNIAnalyzer/data/jni_all.gdt](JNIAnalyzer/data/jni_all.gdt)
- [JNIAnalyzer/extension.properties](JNIAnalyzer/extension.properties)
- [JNIAnalyzer/ghidra_scripts/JNIAnalyzer.java](JNIAnalyzer/ghidra_scripts/JNIAnalyzer.java)
- [README.md](README.md)

</details>



This page documents the end-to-end analysis workflow provided by the JNIAnalyzer suite. It details how input binaries and APKs are processed, how native method signatures are resolved and applied using `jadx` and Ghidra APIs, how `RegisterNatives` calls are tracked via P-Code and trace JSON data, and how functions can be opted out of analysis using the `JNIAnalyzer:IGNORE` directive.

---

## 1. End-to-End Usage Flow: APK to Signature Application

The primary analysis workflow is orchestrated by `JNIAnalyzer.java`, which automates the extraction of native method signatures from an Android APK file and applies them directly to corresponding functions within a Ghidra binary project [JNIAnalyzer/ghidra_scripts/JNIAnalyzer.java:28-42]().

When the script is executed inside Ghidra, it initializes a `JNIUtils` helper instance, loads the bundled `jni_all.gdt` data type archive, prompts the user for an APK file, and parses out method metadata using `ParseJNIMethods.parse()` [JNIAnalyzer/ghidra_scripts/JNIAnalyzer.java:34-42](). 

Simultaneously, the script enumerates all defined functions in the open Ghidra program listing [JNIAnalyzer/ghidra_scripts/JNIAnalyzer.java:43-50](). Functions whose names begin with the JNI export prefix `Java_` are evaluated [JNIAnalyzer/ghidra_scripts/JNIAnalyzer.java:51]() to determine whether they should be processed or skipped.

```mermaid
title "End-to-End Analysis Workflow"
graph TD
    A["APKFile"] -->|ParseJNIMethods.parse| B["ArrayList<MethodInformation> methodsList"]
    C["Binary Functions"] -->|getFirstFunction| D["CheckJavaPrefix"]
    D -->|CommentContainsJNIAnalyzerIGNORE| E["ignoredFunctions"]
    D -->|ValidJNI| F["HashMap functions"]
    B -->|BucketByName| G["HashMap methodMap"]
    G -->|generateNativeMethodName| H["Overload Resolution"]
    H -->|applyFunctionSignature| I["Ghidra Program Listing"]
    F -->|applyFunctionSignature| I
    J["JNI_OnLoad/JNI_OnUnload"] -->|applyJNIOnLoadSignature| I
```

Sources: [JNIAnalyzer/ghidra_scripts/JNIAnalyzer.java:33-113](), [README.md:16-28]()

---

## 2. Opt-Out Mechanism (`JNIAnalyzer:IGNORE`)

During function enumeration, `JNIAnalyzer.java` checks each function's comment field for the annotation `JNIAnalyzer:IGNORE` [JNIAnalyzer/ghidra_scripts/JNIAnalyzer.java:53-56](). If this token is present, the function's name is added to an internal `ignoredFunctions` list [JNIAnalyzer/ghidra_scripts/JNIAnalyzer.java:55](), and the function is excluded from signature overwriting.

This mechanism protects manually curated function signatures, custom return types, or parameter names from being clobbered during batch re-analysis.

```java
String comment = function.getComment();
if (comment != null && comment.contains("JNIAnalyzer:IGNORE")) {
    ignoredFunctions.add(function.getName());
} else {
    functions.put(function.getName(), function);
    println(function.getName());
}
```

Sources: [JNIAnalyzer/ghidra_scripts/JNIAnalyzer.java:53-60](), [README.md:22-25](), [JNIAnalyzer/extension.properties:2]()

---

## 3. Alternative Workflows: Trace JSON and P-Code Discovery

Beyond static APK parsing via `JNIAnalyzer.java`, the extension supports dynamic and decompiler-assisted discovery pipelines:

1. **RegisterNatives P-Code Analysis (`RegisterNatives.java`)**: Uses Ghidra's decompiler and P-Code API to locate dynamic `RegisterNatives` invocations [README.md:36-41](). Because runtime registration resolves function pointers dynamically, `RegisterNatives.java` traverses varnodes and checks offsets against the `JNIEnv` function pointer table (specifically looking around offset `0x35c`).
2. **Trace Ingestion (`TraceRegisterNatives.java`)**: Parses external execution trace JSON outputs produced by `trace_registernatives` [README.md:29-32](). It uses Gson to deserialize trace events, rebases addresses against the program's image base, and labels method arrays accordingly.

```mermaid
title "JNIAnalyzer Script Architecture and Data Flow"
graph TD
    subgraph CodeEntitySpace ["Code Entity Space"]
        J1["JNIAnalyzer.java"]
        J2["RegisterNatives.java"]
        J3["TraceRegisterNatives.java"]
        U["me.ayrx.jnianalyzer.JNIUtils"]
        P["me.ayrx.jnianalyzer.ParseJNIMethods"]
    end
    
    APK["APK File"] -->|parse| P
    P --> J1
    J1 -->|getDataTypeManageFromArchiveFile| U
    
    JSON["trace_registernatives JSON"] --> J3
    J3 --> U
    
    Decompiler["Ghidra HighFunction / P-Code"] --> J2
    J2 --> U
```

Sources: [README.md:16-43](), [JNIAnalyzer/ghidra_scripts/JNIAnalyzer.java:34-41]()

---

# Page: Ghidra Scripts

# Ghidra Scripts

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [JNIAnalyzer/ghidra_scripts/README.txt](JNIAnalyzer/ghidra_scripts/README.txt)
- [README.md](README.md)

</details>



## Purpose and Scope

This section provides a high-level overview of the user-facing Ghidra scripts provided by `JNIAnalyzer`. These scripts automate the recovery of Java Native Interface (JNI) function signatures, resolve dynamic `RegisterNatives` calls using P-Code analysis, and ingest execution traces from external instrumentation tools. All scripts leverage shared helper methods and data types managed by the core library `me.ayrx.JNIUtils` [README.md:3-43]().

As this is a parent page, the descriptions below are high-level summaries. For comprehensive technical walk-throughs, implementation details, and edge-case handling, refer to the child pages linked in each subsection.

```mermaid
graph TD
    ScriptOne["ghidra_scripts/JNIAnalyzer.java"] --> SharedUtils["me.ayrx.JNIUtils"]
    ScriptTwo["ghidra_scripts/RegisterNatives.java"] --> SharedUtils
    ScriptThree["ghidra_scripts/TraceRegisterNatives.java"] --> SharedUtils
    SharedUtils --> DataArchive["jni_all.gdt"]
```

Sources: `README.md:1-49`

---

## Overview of Scripts

The `ghidra_scripts/` directory houses the primary entry points invoked by analysts inside the Ghidra GUI. The table below summarizes their core responsibilities, inputs, and integration points with the binary analysis workflow.

| Script Name | Primary Purpose | Input Source | Child Page Link |
| :--- | :--- | :--- | :--- |
| `JNIAnalyzer.java` | Static signature extraction and application | APK file (parsed via `jadx`) | [JNIAnalyzer.java — Signature Application](#2.1) |
| `RegisterNatives.java` | P-Code analysis for dynamic registration | Decompiled Ghidra function (`HighFunction`) | [RegisterNatives.java — P-Code Analysis](#2.2) |
| `TraceRegisterNatives.java` | Ingestion of runtime execution traces | JSON trace export file | [TraceRegisterNatives.java — Trace Ingestion](#2.3) |

Sources: `README.md:14-43`

---

## 2.1 JNIAnalyzer.java — Signature Application

The `JNIAnalyzer.java` script automates the mapping of Java native methods from an Android APK to their corresponding native functions within the Ghidra binary. By utilizing `jadx` under the hood, it extracts method signatures, computes mangled symbol names (including handling overloaded methods and Unicode escape sequences), and applies return types and parameter configurations across matching binary functions [README.md:16-25]().

```mermaid
graph TD
    ApkFile["APKInput"] --> JadxEngine["jadx Decompiler"]
    JadxEngine --> ManglingProc["Name Mangling and Overload Resolution"]
    ManglingProc --> GhidraListing["ghidra_scripts/JNIAnalyzer.java"]
    GhidraListing --> ApplySig["applyFunctionSignature"]
```

For detailed implementation walkthroughs, name mangling rules, Unicode conversion logic, and comment-based opt-outs like `JNIAnalyzer:IGNORE`, see [JNIAnalyzer.java — Signature Application](#2.1).

Sources: `README.md:16-28`

---

## 2.2 RegisterNatives.java — P-Code Analysis

Because many modern Android applications resolve native functions dynamically at runtime via `JNIEnv->RegisterNatives`, static symbol matching is often insufficient. The experimental `RegisterNatives.java` script inspects Ghidra's intermediate P-Code representation (`HighFunction` and `VarnodeAST`) to detect calls to `RegisterNatives`, trace register/varnode dependencies, check JNIEnv offsets (such as `0x35c`), and automatically apply `JNINativeMethod` structure definitions [README.md:36-43]().

```mermaid
graph TD
    FunctionCall["Decompiled Function"] --> PCodeAnalysis["VarnodeAST / HighFunction Analysis"]
    PCodeAnalysis --> JNIEnvCheck["JNIEnv Offset Check 0x35c"]
    JNIEnvCheck --> StructApply["JNINativeMethod Structure Assignment"]
```

For details on varnode resolution, caller traversal algorithms, and limitations of this experimental analysis, see [RegisterNatives.java — P-Code Analysis](#2.2).

Sources: `README.md:36-43`

---

## 2.3 TraceRegisterNatives.java — Trace Ingestion

When dynamic instrumentation tools (such as `trace_registernatives`) record native method registrations at runtime, `TraceRegisterNatives.java` ingests the resulting JSON exports to annotate the Ghidra project [README.md:29-33](). It parses the JSON structure using Gson, rebases recorded addresses against the target binary's image base, and labels method arrays and registration sites.

```mermaid
graph TD
    JsonOutput["trace_registernatives JSON"] --> GsonParser["Gson Parser"]
    GsonParser --> AddressRebase["Image Base Rebasing"]
    AddressRebase --> Labeling["Label Method Arrays in Ghidra"]
```

For specifics on JSON schema parsing, address calculation, and array labeling logic, see [TraceRegisterNatives.java — Trace Ingestion](#2.3).

Sources: `README.md:29-34`

---

# Page: JNIAnalyzer.java — Signature Application

# JNIAnalyzer.java — Signature Application

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [JNIAnalyzer/data/jni_all.gdt](JNIAnalyzer/data/jni_all.gdt)
- [JNIAnalyzer/ghidra_scripts/JNIAnalyzer.java](JNIAnalyzer/ghidra_scripts/JNIAnalyzer.java)

</details>



## Purpose and Scope
This page provides a high-level walkthrough of `JNIAnalyzer.java`, the primary Ghidra script responsible for parsing JNI methods from an Android APK via jadx, enumerating native functions in the Ghidra listing, and applying correct type signatures using the `jni_all.gdt` data type archive [JNIAnalyzer/ghidra_scripts/JNIAnalyzer.java:1-42](). 

For deep technical details regarding JNI name mangling rules, special character escapes, and overload resolution, see [JNI Name Mangling and Overload Resolution](#2.1.1).

---

## 1. Execution Flow and `run()` Walkthrough

The script execution begins in the `run()` method of `JNIAnalyzer` [JNIAnalyzer/ghidra_scripts/JNIAnalyzer.java:34-34](). It coordinates several services to bridge APK metadata with native binary symbols:

1. **Environment Initialization**: Instantiates `JNIUtils` and retrieves the `DataTypeManager` associated with the `jni_all.gdt` archive [JNIAnalyzer/ghidra_scripts/JNIAnalyzer.java:35-38]().
2. **APK Parsing**: Prompts the user to select an APK file using `askFile` and delegates parsing to `ParseJNIMethods.parse(apkFile)` to obtain a list of `MethodInformation` objects [JNIAnalyzer/ghidra_scripts/JNIAnalyzer.java:40-41]().
3. **Listing Enumeration**: Iterates through all functions defined in the Ghidra binary [JNIAnalyzer/ghidra_scripts/JNIAnalyzer.java:49-50](). It filters functions starting with `Java_` and checks for a `JNIAnalyzer:IGNORE` comment opt-out [JNIAnalyzer/ghidra_scripts/JNIAnalyzer.java:51-56](). It also intercepts lifecycle entry points (`JNI_OnLoad` and `JNI_OnUnload`) [JNIAnalyzer/ghidra_scripts/JNIAnalyzer.java:62-66]().

```mermaid
graph TD
    A["run()"] --> B["JNIUtils(state, this)"]
    B --> C["askFile() / ParseJNIMethods.parse()"]
    C --> D["getFirstFunction() / getFunctionAfter()"]
    D --> E{"Name starts with Java_?"}
    E -- Yes --> F{"Contains JNIAnalyzer:IGNORE?"}
    F -- Yes --> G[Skip Function]
    F -- No --> H[Add to functions Map]
    E -- No --> I{"Is JNI_OnLoad / JNI_OnUnload?"}
    I -- Yes --> J["applyJNIOnLoadSignature()"]
```

Sources: [JNIAnalyzer/ghidra_scripts/JNIAnalyzer.java:34-68]()

---

## 2. Function Matching and Overload Resolution

Once native methods are extracted from the APK and binary functions are gathered, `JNIAnalyzer` buckets the parsed methods by their Java method name [JNIAnalyzer/ghidra_scripts/JNIAnalyzer.java:76-89](). 

- **Non-Overloaded Functions**: If a method name appears only once (`methodList.size() == 1`), `generateNativeMethodName` is invoked with `isOverloaded = false` [JNIAnalyzer/ghidra_scripts/JNIAnalyzer.java:95-98]().
- **Overloaded Functions**: If multiple methods share the same name (`methodList.size() > 1`), `isOverloaded = true` is passed to append the full argument signature suffix required by JNI overload naming conventions [JNIAnalyzer/ghidra_scripts/JNIAnalyzer.java:103-109]().

For detailed information on how Java method names, parameter types, and unicode characters are mangled into native symbol names, see [JNI Name Mangling and Overload Resolution](#2.1.1).

Sources: [JNIAnalyzer/ghidra_scripts/JNIAnalyzer.java:76-112]()

---

## 3. Signature Application (`applyFunctionSignature` & `applyJNIOnLoadSignature`)

After matching a native function name against the symbol table, the script applies the resolved data types using `applyFunctionSignature` [JNIAnalyzer/ghidra_scripts/JNIAnalyzer.java:115-144](). 

### Parameter Mapping Table

| Parameter Index | Parameter Name | Data Type Source (`jni_all.gdt`) | Description |
| :--- | :--- | :--- | :--- |
| `0` | `env` | `/jni_all.h/JNIEnv *` | JNI interface pointer |
| `1` | `thiz` | `/jni_all.h/jclass` or `jobject` | Object instance (`jobject`) or class reference (`jclass` if static) |
| `2+` | `a0`, `a1`, ... | `/jni_all.h/<argType>` | Mapped Java method arguments |
| Return | Return Parameter | `/jni_all.h/<returnType>` | Method return value or `void` |

Additionally, `applyJNIOnLoadSignature` applies the standard `JNI_OnLoad` and `JNI_OnUnload` signatures (`JavaVM *` and `reserved` parameters, returning `jint` or `void`) [JNIAnalyzer/ghidra_scripts/JNIAnalyzer.java:146-166]().

Sources: [JNIAnalyzer/ghidra_scripts/JNIAnalyzer.java:115-166]()

---

# Page: JNI Name Mangling and Overload Resolution

# JNI Name Mangling and Overload Resolution

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [JNIAnalyzer/data/jni_all.gdt](JNIAnalyzer/data/jni_all.gdt)
- [JNIAnalyzer/ghidra_scripts/JNIAnalyzer.java](JNIAnalyzer/ghidra_scripts/JNIAnalyzer.java)
- [JNIAnalyzer/src/main/java/me/ayrx/jnianalyzer/MethodInformation.java](JNIAnalyzer/src/main/java/me/ayrx/jnianalyzer/MethodInformation.java)

</details>



## Purpose and Scope

This page details the implementation of JNI (Java Native Interface) name mangling and overload resolution within the `JNIAnalyzer` Ghidra extension. Specifically, it examines how Java method names, package paths, class names, and type signatures are transformed into C/C++ native symbol names (such as `Java_com_example_MyClass_nativeMethod`) during signature application.

Sources: `[JNIAnalyzer/ghidra_scripts/JNIAnalyzer.java:168-183]()`

---

## Native Method Name Generation

When `JNIAnalyzer` processes an APK file, it extracts native method declarations via `ParseJNIMethods.parse()` [[JNIAnalyzer/ghidra_scripts/JNIAnalyzer.java:41]()] and builds a mapping of method names to their respective `MethodInformation` structures [[JNIAnalyzer/ghidra_scripts/JNIAnalyzer.java:79-89]()]. 

To match these Java methods against the native functions discovered in the Ghidra listing (which typically start with `Java_`), the script invokes `generateNativeMethodName(MethodInformation methodInfo, boolean isOverloaded)` [[JNIAnalyzer/ghidra_scripts/JNIAnalyzer.java:97](), [JNIAnalyzer/ghidra_scripts/JNIAnalyzer.java:105]()].

### Transformation Rules

The mangling process applies sequential character replacements and structural formatting:
1. **Underscore Escaping**: All literal underscores (`_`) in the method name are replaced with `_1` [[JNIAnalyzer/ghidra_scripts/JNIAnalyzer.java:171]()].
2. **Unicode Escape Mangling**: Non-standard characters or unicode sequences are processed via `mangleUnicode` [[JNIAnalyzer/ghidra_scripts/JNIAnalyzer.java:172]()].
3. **Component Separation**: Package names, class names, and the method name (separated by dots in fully qualified representations) are split and joined using single underscores, prefixed with `Java_` [[JNIAnalyzer/ghidra_scripts/JNIAnalyzer.java:174-175]()].

Sources: `[JNIAnalyzer/ghidra_scripts/JNIAnalyzer.java:168-176]()`

---

## Overload Resolution and Argument Signatures

Java allows method overloading (multiple methods with the same name but different parameter types). Because native C/C++ linkers do not natively support function overloading based on parameter types in this context, JNI appends an argument signature suffix when overloads exist.

### Overload Suffix Construction

If the `isOverloaded` flag is evaluated as `true` (determined by checking if multiple `MethodInformation` records share the same `methodName` in `methodMap`) [[JNIAnalyzer/ghidra_scripts/JNIAnalyzer.java:95-111]()], the native name appends `__` followed by a mangled version of the method's argument signature:
* Underscores (`_`) are replaced with `_1` [[JNIAnalyzer/ghidra_scripts/JNIAnalyzer.java:180]()].
* Semicolons (`;`) representing end of object types are replaced with `_2` [[JNIAnalyzer/ghidra_scripts/JNIAnalyzer.java:181]()].
* Array brackets (`[`) are replaced with `_3` [[JNIAnalyzer/ghidra_scripts/JNIAnalyzer.java:182]()].
* Unicode escapes are applied via `mangleUnicode` [[JNIAnalyzer/ghidra_scripts/JNIAnalyzer.java:183]()].

```mermaid
graph TD
    A["MethodInformation"] --> B{IsOverloaded}
    B -- "False" --> C["Java_Package_Class_Method"]
    B -- "True" --> D["Java_Package_Class_Method__ArgumentSignature"]
    C --> E["Ghidra Function Lookup"]
    D --> E
```
Sources: `[JNIAnalyzer/ghidra_scripts/JNIAnalyzer.java:95-112](), [JNIAnalyzer/ghidra_scripts/JNIAnalyzer.java:177-183]()`

---

## Unicode Escape Sequences (`_0XXXX`)

Java identifiers and signatures can contain characters outside the standard ASCII range. JNI specification requires these characters to be encoded using escape sequences starting with `_0`, followed by the 4-digit hexadecimal representation of the unicode value (e.g., `_0000` or custom unicode transformations handled by `mangleUnicode`).

```mermaid
graph LR
    subgraph "NaturalLanguageSpace"
    J["Java Method Name & Signature"]
    end
    
    subgraph "CodeEntitySpace"
    M["MethodInformation.java"] --> N["JNIAnalyzer.java:generateNativeMethodName()"]
    N --> O["_1 (Underscore Escape)"]
    N --> P["_2 (Semicolon Escape)"]
    N --> Q --> R["_0XXXX (Unicode Escape)"]
    end

    J --> M
```
Sources: `[JNIAnalyzer/ghidra_scripts/JNIAnalyzer.java:168-183](), [src/main/java/me/ayrx/jnianalyzer/MethodInformation.java:1-21]()`

---

# Page: RegisterNatives.java — P-Code Analysis

# RegisterNatives.java — P-Code Analysis

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [JNIAnalyzer/ghidra_scripts/RegisterNatives.java](JNIAnalyzer/ghidra_scripts/RegisterNatives.java)
- [JNIAnalyzer/src/main/java/me/ayrx/apat/decompiler/DecompilerHelper.java](JNIAnalyzer/src/main/java/me/ayrx/apat/decompiler/DecompilerHelper.java)

</details>



## Purpose and Scope
This page details the implementation and technical operation of `RegisterNatives.java`, an experimental Ghidra script located in `ghidra_scripts/RegisterNatives.java`. The script leverages Ghidra's decompiler engine and P-code intermediate representation to identify dynamic native method registrations via the JNI `RegisterNatives` function. It resolves complex varnode derivation chains, handles parameter propagation through caller functions, and automatically applies `JNINativeMethod` data types to identified method arrays.

Sources: [ghidra_scripts/RegisterNatives.java:1-267]()

---

## Script Execution Flow (`run`)
When executed within Ghidra, the script initializes the JNI environment utilities and configures the decompiler interface using `DecompilerHelper.defaultDecompiler()`. It retrieves the function containing the current user cursor address, decompiles it into a high-level function representation (`HighFunction`), and scans all P-code operations for indirect calls (`CALLIND`) that match `RegisterNatives` registration patterns.

```mermaid
graph TD
    A["run()"] --> B["JNIUtils(...)"]
    A --> C["DecompilerHelper.defaultDecompiler()"]
    C --> D["decompileFunction(...)"]
    D --> E["getHighFunction()"]
    E --> F["getPcodeOps()"]
    F --> G{"pcodeOpAST.getOpcode() == CALLIND?"}
    G -- Yes --> H["checkRegisterNatives(...)"]
    H -- Match --> I["registerNativesList.add(...)"]
    G -- No --> F
    I --> J["Process varnodes for methods and nMethods"]

    classDef default stroke:#000,fill:none;
```
*Figure 1: `run()` Execution and P-code Traversal Flow*

Sources: [ghidra_scripts/RegisterNatives.java:60-84](), [src/main/java/me/ayrx/apat/decompiler/DecompilerHelper.java:7-18]()

---

## Varnode Resolution (`processVarnode`)
Once a `RegisterNatives` call is identified, the script inspects input varnodes representing the method array pointer (`methods`, input 3) and the method count (`nMethods`, input 4). The `processVarnode` method recursively traverses the Abstract Syntax Tree (AST) defined by the decompiler to resolve symbolic variables down to absolute addresses or constants.

Supported P-code operators handled during recursive resolution include:
*   `PcodeOp.CAST` and `PcodeOp.COPY`: Unwraps direct assignments.
*   `PcodeOp.INT_ADD` and `PcodeOp.PTRSUB`: Evaluates pointer arithmetic additions.
*   `PcodeOp.PTRADD`: Computes scaled array indexing offsets (`base + index * element_size`).
*   `PcodeOp.INDIRECT`: Resolves indirect references.

If a varnode resolves to a `HighParam`, a `VarnodeIsParamException` is thrown, triggering caller traversal logic.

```mermaid
graph TD
    A["processVarnode(VarnodeAST node)"] --> B{"node.isConstant()?"}
    B -- Yes --> C["Return node.getOffset()"]
    B -- No --> D{"node.getHigh() instanceof HighParam?"}
    D -- Yes --> E["Throw VarnodeIsParamException"]
    D -- No --> F["Get parent PcodeOpAST"]
    F --> G{"parent.getOpcode()"}
    G -- CAST/COPY --> H["Process input(0)"]
    G -- INT_ADD/PTRSUB --> I["Process input(0) + input(1)"]
    G -- PTRADD --> J["Process input(0) + input(1) * input(2)"]
    G -- INDIRECT --> K["Process input(0)"]

    classDef default stroke:#000,fill:none;
```
*Figure 2: Recursive Varnode Resolution Logic*

Sources: [ghidra_scripts/RegisterNatives.java:138-173]()

---

## Caller Traversal and Parameter Tracking (`processParam`)
When the `methods` pointer resolves to a function parameter (`HighParam`), local analysis within a single function is insufficient. The `processParam` method identifies all calling functions (`fc`) referencing the current function via `f.getCallingFunctions()`, decompiles each caller, and scans their P-code operations to trace how arguments are passed into the registration wrapper.

```mermaid
graph TD
    A["processParam()"] --> B["Extract HighParam slots"]
    B --> C["f.getCallingFunctions()"]
    C --> D["Loop over callers fc"]
    D --> E["decompileFunction(fc)"]
    E --> F["Iterate caller PcodeOps"]
    F --> G["Resolve argument origins across call boundaries"]

    classDef default stroke:#000,fill:none;
```
*Figure 3: Caller Traversal Flow for Parameter-based Method Arrays*

Sources: [ghidra_scripts/RegisterNatives.java:175-194]()

---

## Auxiliary Classes and Exception Handling
To manage control flow during recursive AST analysis, `RegisterNatives.java` defines several internal helper classes:

| Class Name | Base Class / Purpose | Code Reference |
| :--- | :--- | :--- |
| `UnsupportedOperationException` | Custom exception for unrecognized P-code opcodes during varnode traversal. | [ghidra_scripts/RegisterNatives.java:36-40]() |
| `VarnodeIsParamException` | Exception carrying a `VarnodeAST` node when a pointer resolves to a function parameter instead of a static constant. | [ghidra_scripts/RegisterNatives.java:42-48]() |
| `MethodsArrayPair` | Data holder storing `addr` (memory address) and `length` (array element count) for discovered native method arrays. | [ghidra_scripts/RegisterNatives.java:50-58]() |

Sources: [ghidra_scripts/RegisterNatives.java:36-58]()

---

# Page: TraceRegisterNatives.java — Trace Ingestion

# TraceRegisterNatives.java — Trace Ingestion

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [JNIAnalyzer/ghidra_scripts/TraceRegisterNatives.java](JNIAnalyzer/ghidra_scripts/TraceRegisterNatives.java)
- [JNIAnalyzer/lib/gson-2.8.5.jar](JNIAnalyzer/lib/gson-2.8.5.jar)

</details>



## Purpose and Scope

This page provides full technical documentation for `TraceRegisterNatives.java`, which corresponds to Section 2.3 of the JNIAnalyzer Ghidra extension [JNIAnalyzer/ghidra_scripts/TraceRegisterNatives.java:2-71](). 

`TraceRegisterNatives.java` is a Ghidra script designed to ingest dynamic analysis trace output (specifically JSON files from tools tracking `RegisterNatives` invocations, such as Frida scripts) and feed that information back into the Ghidra workspace. Its core responsibilities include parsing structured JSON logs using Gson [JNIAnalyzer/ghidra_scripts/TraceRegisterNatives.java:40-43](), rebasing raw memory addresses against the current program's image base [JNIAnalyzer/ghidra_scripts/TraceRegisterNatives.java:37](), [JNIAnalyzer/ghidra_scripts/TraceRegisterNatives.java:46](), applying `JNINativeMethod` array data types via `JNIUtils` [JNIAnalyzer/ghidra_scripts/TraceRegisterNatives.java:62](), and generating descriptive labels for method structures [JNIAnalyzer/ghidra_scripts/TraceRegisterNatives.java:63]().

---

## Script Architecture and Data Flow

The script runs as a Ghidra headless or GUI script (`GhidraScript`) [JNIAnalyzer/ghidra_scripts/TraceRegisterNatives.java:17](). It relies heavily on `me.ayrx.jnianalyzer.JNIUtils` to handle type application and interaction with Ghidra's data type managers.

```
+-----------------------------------+
|      trace_registernatives.json   |
+-----------------------------------+
                  |
                  v  (Gson Streaming Reader)
+-----------------------------------+
|      RegisterNativesCall[]        |  <-- Inner class data container
+-----------------------------------+
                  |
                  |-- name (Class Name)
                  |-- methods_ptr (Raw Address Offset)
                  |-- nMethods (Array Length)
                  v
+-----------------------------------+
| Ghidra Program ImageBase Offset   |
+-----------------------------------+
                  |
                  v
+-----------------------------------+
| JNIUtils.applyJNINativeMethodType |  <-- Applies array structures
+-----------------------------------+
                  |
                  v
+-----------------------------------+
| createLabel(_METHODS_ARRAY)       |  <-- Labels target memory address
+-----------------------------------+
```
*Sources: [JNIAnalyzer/ghidra_scripts/TraceRegisterNatives.java:1-71]()*

---

## Key Classes and Implementation Details

### `RegisterNativesCall` Data Model
To deserialize the incoming JSON trace data, `TraceRegisterNatives` defines a private nested helper class `RegisterNativesCall` [JNIAnalyzer/ghidra_scripts/TraceRegisterNatives.java:26-31](). Each entry in the JSON array maps directly to the fields of this class:

| Field Name | Type | Description |
| :--- | :--- | :--- |
| `name` | `String` | Fully qualified Java class name (e.g., `com.example.App`) [JNIAnalyzer/ghidra_scripts/TraceRegisterNatives.java:27]() |
| `methods_ptr` | `String` | Hexadecimal string representing the pointer to the `JNINativeMethod` array [JNIAnalyzer/ghidra_scripts/TraceRegisterNatives.java:28]() |
| `nMethods` | `long` | Number of methods present in the array [JNIAnalyzer/ghidra_scripts/TraceRegisterNatives.java:29]() |
| `backtrace` | `ArrayList<String>` | Execution backtrace addresses leading to the `RegisterNatives` call [JNIAnalyzer/ghidra_scripts/TraceRegisterNatives.java:30]() |

*Sources: [JNIAnalyzer/ghidra_scripts/TraceRegisterNatives.java:26-31]()*

### Execution Flow (`run()` method)

1. **Initialization**: Instantiates a `JNIUtils` helper wrapper bound to the current Ghidra state and retrieves the program's image base address [JNIAnalyzer/ghidra_scripts/TraceRegisterNatives.java:34-37]().
2. **File Selection**: Prompts the user via Ghidra's dialog system (`askFile`) to select the `trace_registernatives` JSON file [JNIAnalyzer/ghidra_scripts/TraceRegisterNatives.java:39]().
3. **JSON Parsing**: Initializes Google's `Gson` library alongside a `JsonReader` to parse the file stream into an array of `RegisterNativesCall` objects [JNIAnalyzer/ghidra_scripts/TraceRegisterNatives.java:40-43]().
4. **Address Rebasing & Logging**:
   - Iterates through each parsed call entry [JNIAnalyzer/ghidra_scripts/TraceRegisterNatives.java:44]().
   - Resolves the absolute memory location of the methods array by adding the parsed offset to the program's `imageBase` [JNIAnalyzer/ghidra_scripts/TraceRegisterNatives.java:46]().
   - Rebases backtrace addresses similarly for logging and visualization [JNIAnalyzer/ghidra_scripts/TraceRegisterNatives.java:49-59]().
5. **Ghidra Listing Modification**:
   - Calls `jniUtils.applyJNINativeMethodType(methods, nMethods)` to structure the raw bytes as an array of `JNINativeMethod` structures [JNIAnalyzer/ghidra_scripts/TraceRegisterNatives.java:62]().
   - Applies a human-readable label to the address using the pattern `<ClassName>_METHODS_ARRAY` (replacing dots with underscores) [JNIAnalyzer/ghidra_scripts/TraceRegisterNatives.java:63]().
   - Gracefully catches `CodeUnitInsertionException` if the address falls outside mapped binary sections (e.g., dynamic heap or stack allocations) [JNIAnalyzer/ghidra_scripts/TraceRegisterNatives.java:64-68]().

---

## Interaction Diagram

The sequence below illustrates how `TraceRegisterNatives` interacts with Ghidra's internal subsystems and external JSON parsers.

```mermaid
sequenceDiagram
    participant User
    participant Script as TraceRegisterNatives.java
    participant Gson as Gson Library
    participant Utils as JNIUtils
    participant Ghidra as Ghidra Program

    User->>Script: run()
    Script->>Ghidra: currentProgram.getImageBase()
    Script->>User: askFile("Select trace_registernatives JSON file")
    User-->>Script: infoFile (JSON)
    Script->>Gson: fromJson(reader, RegisterNativesCall[].class)
    Gson-->>Script: callList[]
    
    loop For each RegisterNativesCall
        Script->>Script: Compute absolute address (imageBase + methods_ptr)
        Script->>Utils: applyJNINativeMethodType(methods, nMethods)
        Utils-->>Ghidra: Apply data type & clear listing units
        Script->>Ghidra: createLabel(methods, className + "_METHODS_ARRAY")
    end
```
*Sources: [JNIAnalyzer/ghidra_scripts/TraceRegisterNatives.java:33-70](), [me.ayrx.jnianalyzer.JNIUtils]()/*

---

## Sources

- [JNIAnalyzer/ghidra_scripts/TraceRegisterNatives.java:1-71]()
- [JNIAnalyzer/lib/gson-2.8.5.jar]()

---

# Page: Core Library (me.ayrx)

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

# Page: JNIUtils and the jni_all Data Type Archive

# JNIUtils and the jni_all Data Type Archive

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [JNIAnalyzer/data/jni_all.gdt](JNIAnalyzer/data/jni_all.gdt)
- [JNIAnalyzer/ghidra_scripts/JNIAnalyzer.java](JNIAnalyzer/ghidra_scripts/JNIAnalyzer.java)
- [JNIAnalyzer/src/main/java/me/ayrx/jnianalyzer/JNIUtils.java](JNIAnalyzer/src/main/java/me/ayrx/jnianalyzer/JNIUtils.java)

</details>



## Purpose and Scope

The `JNIUtils` class (`[src/main/java/me/ayrx/jnianalyzer/JNIUtils.java:17-56]`) serves as a core infrastructure component within `JNIAnalyzer`. It bridges Ghidra scripts (such as `JNIAnalyzer.java` `[ghidra_scripts/JNIAnalyzer.java:28-113]()`) and the underlying Ghidra programmatic APIs by managing JNI-specific data types. The primary responsibilities of `JNIUtils` include querying or loading the bundled `jni_all.gdt` data type archive (`[data/jni_all.gdt:1-15]()`), resolving JNI type definitions (`JNIEnv`, `JNINativeMethod`, `jobject`, `jclass`, etc.), and programmatically defining arrays of `JNINativeMethod` structures within a binary's listing.

Sources: `[src/main/java/me/ayrx/jnianalyzer/JNIUtils.java:17-56]()`, `[ghidra_scripts/JNIAnalyzer.java:28-113]()`, `[data/jni_all.gdt:1-15]()`

---

## Loading `jni_all.gdt` via `DataTypeManagerService`

When Ghidra scripts require access to JNI type layouts, they invoke `getDataTypeManageFromArchiveFile()` on an instance of `JNIUtils` (`[src/main/java/me/ayrx/jnianalyzer/JNIUtils.java:27-42]()`). This method interacts with Ghidra's `DataTypeManagerService` (`[src/main/java/me/ayrx/jnianalyzer/JNIUtils.java:28]()`) to locate an already-open archive or load it from disk if absent.

The execution flow of `getDataTypeManageFromArchiveFile()` proceeds as follows:
1. It queries the current Ghidra tool state for the `DataTypeManagerService` (`[src/main/java/me/ayrx/jnianalyzer/JNIUtils.java:28]()`).
2. It retrieves all active data type managers and inspects their names (`[src/main/java/me/ayrx/jnianalyzer/JNIUtils.java:31-36]`). If an archive named `"jni_all"` is already open, it returns that manager immediately (`[src/main/java/me/ayrx/jnianalyzer/JNIUtils.java:33-35]`).
3. If no open archive is found, it resolves the file location using Ghidra's `Application.getModuleDataFile("JNIAnalyzer", "jni_all.gdt")` (`[src/main/java/me/ayrx/jnianalyzer/JNIUtils.java:39]`).
4. It opens the archive file via `service.openArchive(...)` and returns its associated `DataTypeManager` (`[src/main/java/me/ayrx/jnianalyzer/JNIUtils.java:40-41]`).

```mermaid
title "Archive Loading Data Flow"
graph TD
    A["JNIAnalyzerScript"] -->|Calls| B["JNIUtils.getDataTypeManageFromArchiveFile()"]
    B -->|Queries| C["DataTypeManagerService"]
    C -->|Inspects active managers| D{"Is 'jni_all' open?"}
    D -->|Yes| E["Return existing DataTypeManager"]
    D -->|No| F["Application.getModuleDataFile('JNIAnalyzer', 'jni_all.gdt')"]
    F -->|Opens file| G["DataTypeManagerService.openArchive()"]
    G -->|Returns manager| E
```

Sources: `[src/main/java/me/ayrx/jnianalyzer/JNIUtils.java:27-42]()`

---

## Applying `JNINativeMethod` Array Types and Listing Management

To parse and annotate `RegisterNatives` tables in native binaries, `JNIUtils` provides the `applyJNINativeMethodType(Address methods, long nMethods)` method (`[src/main/java/me/ayrx/jnianalyzer/JNIUtils.java:44-54]()`). This method is responsible for clearing conflicting disassembly data and laying down structured array definitions over raw memory regions.

### Implementation Details

1. **Type Resolution**: It retrieves the `DataTypeManager` via `getDataTypeManageFromArchiveFile()` and extracts the compound type `/jni_all.h/JNINativeMethod` (`[src/main/java/me/ayrx/jnianalyzer/JNIUtils.java:45-46]()`).
2. **Offset Calculation**: It computes the memory range of the array by multiplying the size of a single `JNINativeMethod` structure by the number of methods (`nMethods`), subtracting the default pointer size of the target program (`[src/main/java/me/ayrx/jnianalyzer/JNIUtils.java:48-49]()`).
3. **Listing Clearance**: It clears existing listings and data interpretations in the target address range by calling `this.api.clearListing(methods, methods.add(offset))` (`[src/main/java/me/ayrx/jnianalyzer/JNIUtils.java:50]()`).
4. **Data Creation**: It constructs an `ArrayDataType` wrapping the `JNINativeMethod` type with dimensions `(int) nMethods` and applies it to the program listing via `this.api.createData(...)` (`[src/main/java/me/ayrx/jnianalyzer/JNIUtils.java:52-53]()`).

```mermaid
title "JNINativeMethod Array Application Workflow"
graph TD
    A["TraceRegisterNatives / RegisterNatives Script"] -->|Passes Address & Count| B["JNIUtils.applyJNINativeMethodType(Address methods, long nMethods)"]
    B -->|Fetches Manager| C["getDataTypeManageFromArchiveFile()"]
    C -->|Extracts type| D["DataType: /jni_all.h/JNINativeMethod"]
    D -->|Calculates span| E["Compute offset = size * nMethods - pointerSize"]
    E -->|Clears memory| F["FlatProgramAPI.clearListing(methods, methods.add(offset))"]
    F -->|Constructs Array| G["ArrayDataType(jniNativeMethodType, nMethods, length)"]
    G -->|Applies to listing| H["FlatProgramAPI.createData(methods, arrayDataType)"]
```

Sources: `[src/main/java/me/ayrx/jnianalyzer/JNIUtils.java:44-54]()`

---

## Integration with Ghidra Scripts

`JNIUtils` is instantiated directly within Ghidra scripts by passing the script's `GhidraState` and a `FlatProgramAPI` reference (`[ghidra_scripts/JNIAnalyzer.java:35]()`). 

The following diagram maps natural language concepts of JNI type analysis to their concrete code entities within the `me.ayrx.jnianalyzer` package and Ghidra API classes:

```mermaid
title "Natural Language to Code Entity Mapping"
graph LR
    subgraph "Natural Language Space"
        NL1["JNI Archive Manager"]
        NL2["JNI Type Archive File"]
        NL3["Native Method Array Struct"]
        NL4["Script Flat API Bridge"]
    end

    subgraph "Code Entity Space"
        CE1["DataTypeManagerService"]
        CE2["jni_all.gdt"]
        CE3["JNINativeMethod"]
        CE4["JNIUtils"]
    end

    NL1 -->|Implemented by| CE1
    NL2 -->|Loaded via| CE2
    NL3 -->|Defined as| CE3
    NL4 -->|Encapsulated in| CE4
```

Sources: `[src/main/java/me/ayrx/jnianalyzer/JNIUtils.java:17-56]`, `[ghidra_scripts/JNIAnalyzer.java:28-36]`, `[data/jni_all.gdt:1-15]()`

---

# Page: APK Parsing with jadx (ParseJNIMethods, MethodInformation)

# APK Parsing with jadx (ParseJNIMethods, MethodInformation)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [JNIAnalyzer/lib/jadx-core-1.4.5.jar](JNIAnalyzer/lib/jadx-core-1.4.5.jar)
- [JNIAnalyzer/lib/jadx-dex-input-1.4.5.jar](JNIAnalyzer/lib/jadx-dex-input-1.4.5.jar)
- [JNIAnalyzer/lib/jadx-plugins-api-1.4.5.jar](JNIAnalyzer/lib/jadx-plugins-api-1.4.5.jar)
- [JNIAnalyzer/src/main/java/me/ayrx/jnianalyzer/MethodInformation.java](JNIAnalyzer/src/main/java/me/ayrx/jnianalyzer/MethodInformation.java)
- [JNIAnalyzer/src/main/java/me/ayrx/jnianalyzer/ParseJNIMethods.java](JNIAnalyzer/src/main/java/me/ayrx/jnianalyzer/ParseJNIMethods.java)

</details>



## Purpose and Scope
This section details how JNIAnalyzer extracts native method definitions from Android APK binaries using the `jadx` decompilation framework (`JadxDecompiler`). It covers the implementation of `ParseJNIMethods`, the structure of `MethodInformation`, and the precise mapping logic that translates DEX argument types and signatures into JNI-compatible C/C++ types and descriptors (`[JNIAnalyzer/src/main/java/me/ayrx/jnianalyzer/ParseJNIMethods.java:1-196]`, `[JNIAnalyzer/src/main/java/me/ayrx/jnianalyzer/MethodInformation.java:1-21]`).

---

## 1. APK Parsing Pipeline and Native Method Discovery

The static analysis pipeline begins by passing the target APK file to `ParseJNIMethods.parse(File apk)` [JNIAnalyzer/src/main/java/me/ayrx/jnianalyzer/ParseJNIMethods.java:14-14](). 

### Execution Flow
1. **Configuration & Initialization**: A new instance of `JadxArgs` is instantiated, debug information extraction is disabled via `setDebugInfo(false)`, and the target APK file is added to the input files collection [JNIAnalyzer/src/main/java/me/ayrx/jnianalyzer/ParseJNIMethods.java:15-17]().
2. **Decompiler Loading**: A `JadxDecompiler` instance is created with these arguments and loaded into memory [JNIAnalyzer/src/main/java/me/ayrx/jnianalyzer/ParseJNIMethods.java:18-19]().
3. **Filtering Native Methods**: The decompiler retrieves all parsed classes via `jadx.getClasses()`. Each method within every class is inspected using `method.getAccessFlags().isNative()` to identify native declarations [JNIAnalyzer/src/main/java/me/ayrx/jnianalyzer/ParseJNIMethods.java:23-29]().

```mermaid
graph TD
    A["File apk"] -->|Added to| B["JadxArgs"]
    B -->|Initialized in| C["ParseJNIMethods.parse"]
    C -->|Instantiates| D["JadxDecompiler"]
    D -->|Executes load| E["jadx.getClasses"]
    E -->|Iterates methods| F["JavaMethod"]
    F -->|Evaluates isNative| G["nativeMethods ArrayList"]
    
    classDef default stroke:#000,fill:#fff;
```
Sources: `[JNIAnalyzer/src/main/java/me/ayrx/jnianalyzer/ParseJNIMethods.java:14-29]()`

---

## 2. Method Information Structure (`MethodInformation`)

Once native methods are isolated, their signatures and properties are mapped into `MethodInformation` data transfer objects. The class holds fields representing the parsed Java method metadata [JNIAnalyzer/src/main/java/me/ayrx/jnianalyzer/MethodInformation.java:5-20]().

| Field Name | Type | Description |
| :--- | :--- | :--- |
| `methodName` | `String` | Fully qualified method name retrieved via `method.getFullName()` |
| `argumentSignature` | `String` | Concatenated JNI type descriptors for all parameters |
| `argumentTypes` | `ArrayList<String>` | List of mapped JNI types (e.g., `jint`, `jobject`, `jstring`) |
| `returnType` | `String` | Mapped JNI return type |
| `isStatic` | `boolean` | Flag indicating whether the native method is static |

Sources: `[JNIAnalyzer/src/main/java/me/ayrx/jnianalyzer/MethodInformation.java:5-21]()`

---

## 3. Type Mapping and Signature Resolution

For each native `JavaMethod`, arguments and return types are parsed into JNI representations [JNIAnalyzer/src/main/java/me/ayrx/jnianalyzer/ParseJNIMethods.java:33-51](). Two independent conversion paths exist: one for constructing internal JNI argument signatures (`parseArgumentSignature`) and another for resolving native C types (`parseArgumentType`) [JNIAnalyzer/src/main/java/me/ayrx/jnianalyzer/ParseJNIMethods.java:56-80]().

```mermaid
graph TD
    A["JavaMethod"] -->|Extracts Arguments| B["ArgType argument"]
    B -->|Calls parseArgumentSignature| C["JNI Signature Descriptor"]
    B -->|Calls parseArgumentType| D["Native JNI C Type"]
    C -->|Primitive| E["convertPrimitiveSignature"]
    C -->|Array| F["Recursive Array Signature"]
    C -->|Object| G["Object Descriptor L...;"]
    D -->|Primitive| H["convertPrimitive"]
    D -->|Array| I["convertArray"]
    D -->|String/Object| J["jstring / jobject"]

    classDef default stroke:#000,fill:#fff;
```
Sources: `[JNIAnalyzer/src/main/java/me/ayrx/jnianalyzer/ParseJNIMethods.java:33-80]()`

### Primitive and Array Conversions
* **Primitives**: Mapped using `convertPrimitive()` and `convertPrimitiveSignature()` for types such as `boolean` (`Z` / `jboolean`), `int` (`I` / `jint`), and `void` (`V` / `void`) [JNIAnalyzer/src/main/java/me/ayrx/jnianalyzer/ParseJNIMethods.java:118-194]().
* **Arrays**: Array types are evaluated using `convertArray()`, checking the root element to return appropriate array types like `jintArray`, `jobjectArray`, or `jbooleanArray` [JNIAnalyzer/src/main/java/me/ayrx/jnianalyzer/ParseJNIMethods.java:82-116]().
* **Strings**: Explicitly checked against `Java.lang.String` to map to `jstring` instead of a generic `jobject` [JNIAnalyzer/src/main/java/me/ayrx/jnianalyzer/ParseJNIMethods.java:68-80]().

Sources: `[JNIAnalyzer/src/main/java/me/ayrx/jnianalyzer/ParseJNIMethods.java:68-194]()`

---

# Page: DecompilerHelper and Error Handling

# DecompilerHelper and Error Handling

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [JNIAnalyzer/ghidra_scripts/RegisterNatives.java](JNIAnalyzer/ghidra_scripts/RegisterNatives.java)
- [JNIAnalyzer/src/main/java/me/ayrx/apat/decompiler/DecompilerHelper.java](JNIAnalyzer/src/main/java/me/ayrx/apat/decompiler/DecompilerHelper.java)
- [JNIAnalyzer/src/main/java/me/ayrx/jnianalyzer/JNIAnalyzerException.java](JNIAnalyzer/src/main/java/me/ayrx/jnianalyzer/JNIAnalyzerException.java)

</details>



This section details the configuration and initialization of Ghidra's decompiler subsystem via `me.ayrx.apat.decompiler.DecompilerHelper` and the custom exception handling mechanism implemented by `me.ayrx.jnianalyzer.JNIAnalyzerException`. These components provide a standardized environment for P-code analysis scripts and error propagation within the core library.

---

## 1. Decompiler Configuration (`DecompilerHelper`)

Advanced analysis scripts—such as those performing P-code traversal for `RegisterNatives` detection—require a pre-configured decompiler instance (`ghidra.app.decompiler.DecompInterface`). Rather than duplicating boilerplate setup across scripts, `me.ayrx.apat.decompiler.DecompilerHelper` exposes a static factory method `defaultDecompiler()` that establishes optimal defaults for AST and P-code extraction [JNIAnalyzer/src/main/java/me/ayrx/apat/decompiler/DecompilerHelper.java:5-18]().

The configuration steps executed by `defaultDecompiler()` include:
*   `toggleSyntaxTree(true)`: Enables the generation of the decompiler syntax tree, which is mandatory for extracting `HighFunction`, `PcodeOpAST`, and `VarnodeAST` instances [JNIAnalyzer/src/main/java/me/ayrx/apat/decompiler/DecompilerHelper.java:10]().
*   `toggleCCode(true)`: Enables high-level C-code token generation [JNIAnalyzer/src/main/java/me/ayrx/apat/decompiler/DecompilerHelper.java:11]().
*   `toggleParamMeasures(false)`: Disables parameter usage and measurement calculations to reduce processing overhead [JNIAnalyzer/src/main/java/me/ayrx/apat/decompiler/DecompilerHelper.java:12]().
*   `toggleJumpLoads(false)`: Disables switch jump-table load optimizations [JNIAnalyzer/src/main/java/me/ayrx/apat/decompiler/DecompilerHelper.java:13]().
*   `setSimplificationStyle("decompile")`: Configures the decompiler simplification rule group to use the standard `"decompile"` pass [JNIAnalyzer/src/main/java/me/ayrx/apat/decompiler/DecompilerHelper.java:15]().

Scripts like `RegisterNatives.java` instantiate this helper during execution initialization [JNIAnalyzer/ghidra_scripts/RegisterNatives.java:64-65]():

```java
this.decomplib = DecompilerHelper.defaultDecompiler();
this.decomplib.openProgram(this.currentProgram);
```

### Decompiler Initialization Flow
```mermaid
graph TD
    A["ScriptExecution"] -->|Calls| B["DecompilerHelper.defaultDecompiler()"]
    B -->|Instantiates| C["DecompInterface"]
    C -->|Applies| D["toggleSyntaxTree(true)"]
    C -->|Applies| E["toggleCCode(true)"]
    C -->|Applies| F["toggleParamMeasures(false)"]
    C -->|Applies| G["toggleJumpLoads(false)"]
    C -->|Applies| H["setSimplificationStyle('decompile')"]
    C -->|Returns| I["ConfiguredDecompInterface"]
    I -->|PassedTo| J["RegisterNatives.run()"]
```
Sources: [JNIAnalyzer/src/main/java/me/ayrx/apat/decompiler/DecompilerHelper.java:5-18](), [JNIAnalyzer/ghidra_scripts/RegisterNatives.java:60-66]()

---

## 2. Error Handling with `JNIAnalyzerException`

To isolate failures occurring during JNI signature parsing, APK inspection, or data type application, the core library defines a custom checked exception: `me.ayrx.jnianalyzer.JNIAnalyzerException` [JNIAnalyzer/src/main/java/me/ayrx/jnianalyzer/JNIAnalyzerException.java:3-8]().

```java
public class JNIAnalyzerException extends Exception {
	public JNIAnalyzerException(String message) {
		super(message);
	}
}
```

This exception is thrown by core utilities when unexpected states are encountered (e.g., malformed signature strings or missing data types) and is caught by Ghidra script entry points to print descriptive error diagnostics without crashing the Ghidra workspace.

### JNIAnalyzer Exception Hierarchy
```mermaid
graph TD
    A["java.lang.Exception"] -->|Extends| B["JNIAnalyzerException"]
    B -->|ThrownBy| C["JNIUtils / Core Parsers"]
    C -->|CaughtIn| D["GhidraScript.run()"]
    D -->|OutputsVia| E["println()"]
```
Sources: [JNIAnalyzer/src/main/java/me/ayrx/jnianalyzer/JNIAnalyzerException.java:1-8]()

---

# Page: Build, Packaging and Module Layout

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

# Page: Gradle Build and Wrapper

# Gradle Build and Wrapper

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [JNIAnalyzer/Module.manifest](JNIAnalyzer/Module.manifest)
- [JNIAnalyzer/build.gradle](JNIAnalyzer/build.gradle)
- [JNIAnalyzer/extension.properties](JNIAnalyzer/extension.properties)
- [JNIAnalyzer/gradle/wrapper/gradle-wrapper.jar](JNIAnalyzer/gradle/wrapper/gradle-wrapper.jar)
- [JNIAnalyzer/gradle/wrapper/gradle-wrapper.properties](JNIAnalyzer/gradle/wrapper/gradle-wrapper.properties)
- [JNIAnalyzer/gradlew](JNIAnalyzer/gradlew)
- [JNIAnalyzer/gradlew.bat](JNIAnalyzer/gradlew.bat)

</details>



## Purpose and Scope
This section details the build infrastructure, packaging metadata, and execution wrapper for the JNIAnalyzer extension. It covers `build.gradle`, which integrates with an existing Ghidra installation; `extension.properties`, which supplies metadata for Ghidra's extension manager; the module manifest placeholder; and the pinned Gradle 7.5.1 wrapper (`gradlew`, `gradlew.bat`, and `gradle-wrapper.properties`) used to ensure a consistent build environment across platforms.

---

## 1. Build Configuration (`build.gradle` and `extension.properties`)

The build configuration relies on Ghidra's extension framework. The root `build.gradle` file is responsible for locating a local Ghidra installation via the `GHIDRA_INSTALL_DIR` environment variable or Gradle project property (`[JNIAnalyzer/build.gradle:20-25]`). If the installation directory cannot be resolved, the build fails with a `GradleException` (`[JNIAnalyzer/build.gradle:31]`). Otherwise, it delegates build lifecycle management to Ghidra's bundled `buildExtension.gradle` script (`[JNIAnalyzer/build.gradle:28]`).

```mermaid
graph TD
    User["User Environment"] -->|"-PGHIDRA_INSTALL_DIR or env var"| BuildScript["build.gradle"]
    BuildScript -->|"Check GHIDRA_INSTALL_DIR"| Validate{"Directory Defined?"}
    Validate -->|No| ThrowErr["Throw GradleException"]
    Validate -->|Yes| ApplyExt["Apply support/buildExtension.gradle"]
    ApplyExt -->|Build Extension| Output["Ghidra Extension ZIP"]

    sub5["Code Entity Space"]
    click BuildScript "[JNIAnalyzer/build.gradle:1-33]()"
    click Validate "[JNIAnalyzer/build.gradle:20-27]()"
    click ThrowErr "[JNIAnalyzer/build.gradle:31-31]()"
    click ApplyExt "[JNIAnalyzer/build.gradle:28-28]()"
```

**Sources:** `[JNIAnalyzer/build.gradle:1-33]()`

Extension metadata is defined in `extension.properties`, which specifies the extension's display name (`JNIAnalyzer`), author (`Ayrx`), version placeholder (`@extversion@`), and a functional description (`[JNIAnalyzer/extension.properties:1-4]()`). The description explicitly documents the behavior of overwriting function signatures and details the `JNIAnalyzer:IGNORE` comment opt-out mechanism (`[JNIAnalyzer/extension.properties:2]()`).

**Sources:** `[JNIAnalyzer/extension.properties:1-4]()`

---

## 2. Gradle Wrapper and Execution Scripts

To decouple the build from the host system's installed Gradle version, JNIAnalyzer bundles a pinned Gradle wrapper configuration targeting Gradle 7.5.1 (`[JNIAnalyzer/gradle/wrapper/gradle-wrapper.properties:3]()`). 

The POSIX shell script `gradlew` and Windows batch script `gradlew.bat` locate a compatible Java Runtime Environment (`JAVA_HOME`), configure initial memory options (`DEFAULT_JVM_OPTS='"-Xmx64m" "-Xms64m"'`), set up the classpath to point to `gradle-wrapper.jar`, and invoke `org.gradle.wrapper.GradleWrapperMain` (`[JNIAnalyzer/gradlew:89-117]`, `[JNIAnalyzer/gradlew.bat:36-74]()`).

```mermaid
graph TD
    CLI["User Command (gradlew / gradlew.bat)"] --> LocateJava["Locate JAVA_HOME / java.exe"]
    LocateJava --> SetJVM["Set DEFAULT_JVM_OPTS (-Xmx64m -Xms64m)"]
    SetJVM --> InitCP["Set CLASSPATH to gradle-wrapper.jar"]
    InitCP --> InvokeMain["Execute org.gradle.wrapper.GradleWrapperMain"]
    InvokeMain --> ReadProps["Read gradle-wrapper.properties"]
    ReadProps --> DownloadGradle["Download/Run Gradle 7.5.1 Distribution"]

    sub6["Code Entity Space"]
    click LocateJava "[JNIAnalyzer/gradlew:121-140]()"
    click SetJVM "[JNIAnalyzer/gradlew:89-89]()"
    click InitCP "[JNIAnalyzer/gradlew:117-117]()"
    click InvokeMain "[JNIAnalyzer/gradlew.bat:74-74]()"
    click ReadProps "[JNIAnalyzer/gradle/wrapper/gradle-wrapper.properties:1-5]()"
```

**Sources:** `[JNIAnalyzer/gradle/wrapper/gradle-wrapper.properties:1-5]()`, `[JNIAnalyzer/gradlew:89-140]()`, `[JNIAnalyzer/gradlew.bat:36-74]()`

---

## 3. Module Metadata (`Module.manifest`)

The `Module.manifest` file is present in the module root as part of the standard Ghidra extension skeleton (`[JNIAnalyzer/Module.manifest:1]()`). In this codebase, it is left empty as all necessary extension parameters are handled via `extension.properties` and Ghidra's build extension scripts.

**Sources:** `[JNIAnalyzer/Module.manifest:1-1]()`

---

# Page: Bundled Dependencies (lib/)

# Bundled Dependencies (lib/)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [JNIAnalyzer/lib/README.txt](JNIAnalyzer/lib/README.txt)
- [JNIAnalyzer/lib/dexlib2-2.2.7.jar](JNIAnalyzer/lib/dexlib2-2.2.7.jar)
- [JNIAnalyzer/lib/gson-2.8.5.jar](JNIAnalyzer/lib/gson-2.8.5.jar)
- [JNIAnalyzer/lib/guava-27.1-jre.jar](JNIAnalyzer/lib/guava-27.1-jre.jar)
- [JNIAnalyzer/lib/jadx-core-1.4.5.jar](JNIAnalyzer/lib/jadx-core-1.4.5.jar)
- [JNIAnalyzer/lib/jadx-dex-input-1.4.5.jar](JNIAnalyzer/lib/jadx-dex-input-1.4.5.jar)
- [JNIAnalyzer/lib/jadx-plugins-api-1.4.5.jar](JNIAnalyzer/lib/jadx-plugins-api-1.4.5.jar)
- [JNIAnalyzer/lib/slf4j-api-1.7.26.jar](JNIAnalyzer/lib/slf4j-api-1.7.26.jar)

</details>



## Purpose and Scope

The `lib/` directory in JNIAnalyzer serves as the local repository for 39 vendored Java Archive (JAR) dependencies required by the extension. Because Ghidra extensions run inside a constrained Java environment managed by Ghidra's extension classloader, relying on external dynamic dependency resolution (such as Maven or Gradle runtime fetching) is impractical or impossible during offline analysis. Checking in these dependencies ensures that the extension is fully self-contained, reproducible, and ready for distribution as a standalone `.zip` extension package.

According to `[JNIAnalyzer/lib/README.txt:1-3]()`, the `lib` directory is explicitly intended to hold JAR files upon which the module depends, and can be stripped or omitted only if no external libraries are needed.

```
Sources: [JNIAnalyzer/lib/README.txt:1-3]()
```

---

## Catalog of Vendored Libraries

The 39 JARs checked into `lib/` encompass several core functional stacks required for APK parsing, DEX manipulation, JSON serialization, logging, and data structures.

### 1. JADX Decompiler Stack (`jadx-core`, `jadx-plugins-api`, `jadx-dex-input`)
JNIAnalyzer uses jadx libraries to parse Android application packages (APKs), load DEX bytecode, and extract native method declarations. 
* **`jadx-core-1.4.5.jar`**: Provides the primary decompiler entry points, code node referencing (`jadx/api/data/impl/JadxCodeRef`, `JadxCodeRename`), and resource loaders (`jadx/api/ResourcesLoader`) `[JNIAnalyzer/lib/jadx-core-1.4.5.jar:1-48]`.
* **`jadx-plugins-api-1.4.5.jar`**: Manages plugin lifecycles, plugin loading (`jadx/api/plugins/JadxPluginManager`), and plugin metadata configuration (`jadx/api/plugins/JadxPluginInfo`) `[JNIAnalyzer/lib/jadx-plugins-api-1.4.5.jar:1-20]`.
* **`jadx-dex-input-1.4.5.jar`**: Implements DEX input plugins (`jadx/plugins/input/dex/DexFileLoader`), Smali code formatting (`jadx/plugins/input/dex/smali/SmaliCodeWriter`), and instruction formatting (`jadx/plugins/input/dex/smali/InsnFormatter`) `[JNIAnalyzer/lib/jadx-dex-input-1.4.5.jar:1-20]`.

### 2. DEX and Smali Manipulation (`dexlib2`)
* **`dexlib2-2.2.7.jar`**: Supplies low-level DEX file reading, writing, and opcode manipulation capabilities (`org/jf/dexlib2/Opcode`) used alongside jadx for handling Dalvik bytecode structures `[JNIAnalyzer/lib/dexlib2-2.2.7.jar:1-10]`.

### 3. Serialization and Ingestion (`gson`)
* **`gson-2.8.5.jar`**: Google's JSON parsing library. It is used extensively by `TraceRegisterNatives.java` to deserialize JSON trace outputs containing `RegisterNatives` invocation records (`com/google/gson/Gson`, `JsonStreamParser`, `JsonDeserializer`) `[JNIAnalyzer/lib/gson-2.8.5.jar:1-20]`.

### 4. Collections and Utilities (`guava`)
* **`guava-27.1-jre.jar`**: Google Core Libraries for Java. Provides collections, functional primitives, caching, and concurrency utilities (`com/google/common/base/Absent`, `AbstractIterator`, `GwtCompatible`) consumed across both jadx and JNIAnalyzer internal utility classes `[JNIAnalyzer/lib/guava-27.1-jre.jar:1-25]`.

### 5. Logging Infrastructure (`slf4j`, `logback`)
* **`slf4j-api-1.7.26.jar`**: Simple Logging Facade for Java. Provides the logging interface (`org/slf4j/event/LoggingEvent`, `BasicMarker`, `Level`) utilized across backend analysis components `[JNIAnalyzer/lib/slf4j-api-1.7.26.jar:1-20]`. Companion bindings (such as Logback implementations) manage console and file output formatting.

```
Sources: [JNIAnalyzer/lib/jadx-core-1.4.5.jar:1-48](), [JNIAnalyzer/lib/jadx-plugins-api-1.4.5.jar:1-20](), [JNIAnalyzer/lib/jadx-dex-input-1.4.5.jar:1-20](), [JNIAnalyzer/lib/dexlib2-2.2.7.jar:1-10](), [JNIAnalyzer/lib/gson-2.8.5.jar:1-20](), [JNIAnalyzer/lib/guava-27.1-jre.jar:1-25](), [JNIAnalyzer/lib/slf4j-api-1.7.26.jar:1-20]()
```

---

## Architectural Role and Data Flow

The bundled dependencies directly back the core analysis logic in `me.ayrx`. For example, APK parsing relies on `JadxDecompiler` instances backed by `jadx-core`, while trace ingestion depends on `Gson` parsing structures from `gson-2.8.5.jar`.

Diagram: Dependency to Code Entity Mapping
```mermaid
graph TD
    subgraph "Vendored JARs in lib/"
        JadxCore["jadx-core-1.4.5.jar"]
        GsonJar["gson-2.8.5.jar"]
        GuavaJar["guava-27.1-jre.jar"]
        DexInput["jadx-dex-input-1.4.5.jar"]
    end

    subgraph "Code Entity Space"
        ParseJNIMethods["ParseJNIMethods.java"]
        TraceRegisterNatives["TraceRegisterNatives.java"]
        DecompilerHelper["DecompilerHelper.java"]
    end

        JadxCore -->|"provides JadxDecompiler"| ParseJNIMethods
        GsonJar -->|"provides Gson parsing"| TraceRegisterNatives
        GuavaJar -->|"provides collections"| DecompilerHelper
        DexInput -->|"provides DexFileLoader"| ParseJNIMethods

    classDef default stroke:#000,fill:#fff;
```
```
Sources: [JNIAnalyzer/lib/jadx-core-1.4.5.jar:1-48](), [JNIAnalyzer/lib/gson-2.8.5.jar:1-20](), [JNIAnalyzer/lib/guava-27.1-jre.jar:1-25](), [JNIAnalyzer/lib/jadx-dex-input-1.4.5.jar:1-20]()
```

---

## Ghidra Runtime Classloader Integration

Ghidra extensions require all third-party libraries to reside within the extension's local `lib/` directory so that Ghidra's extension manifest (`Module.manifest`) can correctly bundle them into the distribution ZIP and inject them into the extension classloader space at runtime.

Diagram: Ghidra Extension Loading Model
```mermaid
graph TD
    GhidraExtensionManager["Ghidra Extension Manager"] -->|"reads Module.manifest"| ExtensionZip["JNIAnalyzer Extension Zip"]
    ExtensionZip -->|"loads jars from"| LibDir["JNIAnalyzer/lib/"]
    
    subgraph "Loaded Libraries"
        LibDir --> J1["jadx-core-1.4.5.jar"]
        LibDir --> J2["gson-2.8.5.jar"]
        LibDir --> J3["guava-27.1-jre.jar"]
    end

    J1 --> ExtensionClassLoader["Extension ClassLoader"]
    J2 --> ExtensionClassLoader
    J3 --> ExtensionClassLoader
    
    ExtensionClassLoader --> GhidraJVM["Ghidra JVM Runtime"]

    classDef default stroke:#000,fill:#fff;
```
```
Sources: [JNIAnalyzer/lib/README.txt:1-3]()
```

---

# Page: data/ Directory: Archives, Sleigh Skeletons and Ant Build

# data/ Directory: Archives, Sleigh Skeletons and Ant Build

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [JNIAnalyzer/data/README.txt](JNIAnalyzer/data/README.txt)
- [JNIAnalyzer/data/build.xml](JNIAnalyzer/data/build.xml)
- [JNIAnalyzer/data/languages/skel.cspec](JNIAnalyzer/data/languages/skel.cspec)
- [JNIAnalyzer/data/languages/skel.ldefs](JNIAnalyzer/data/languages/skel.ldefs)
- [JNIAnalyzer/data/languages/skel.opinion](JNIAnalyzer/data/languages/skel.opinion)
- [JNIAnalyzer/data/languages/skel.pspec](JNIAnalyzer/data/languages/skel.pspec)
- [JNIAnalyzer/data/languages/skel.sinc](JNIAnalyzer/data/languages/skel.sinc)
- [JNIAnalyzer/data/languages/skel.slaspec](JNIAnalyzer/data/languages/skel.slaspec)
- [JNIAnalyzer/data/sleighArgs.txt](JNIAnalyzer/data/sleighArgs.txt)

</details>



## Purpose and Scope
This page details the contents of the `data/` directory within the JNIAnalyzer module. It covers the purpose of storing editable data files outside the compiled `.jar`, the unused Sleigh language specification templates inherited from the Ghidra module skeleton, the Ant build configuration used for compiling Sleigh processors, and data type archives utilized by the core library.

---

## 1. Structure and Purpose of the `data/` Directory
The `data/` directory is structured to hold external configuration, build tools, templates, and data archives that are packaged into the distribution ZIP or TAR file rather than embedded directly inside the compiled Java `.jar` archive [JNIAnalyzer/data/README.txt:1-3](). Placing files here permits user modifications without recompiling the Java code.

The directory layout includes an optional `languages/` subdirectory for Sleigh language specifications, an Ant build script, configuration arguments, and data type archives [JNIAnalyzer/data/README.txt:5-8]().

```mermaid
graph TD
    DataDir["data/ Directory"] --> Readme["README.txt"]
    DataDir --> BuildXml["build.xml"]
    DataDir --> SleighArgs["sleighArgs.txt"]
    DataDir --> Languages["languages/"]
    Languages --> SkelLdefs["skel.ldefs"]
    Languages --> SkelCspec["skel.cspec"]
    Languages --> SkelPspec["skel.pspec"]
    Languages --> SkelSlaspec["skel.slaspec"]
    Languages --> SkelSinc["skel.sinc"]
    Languages --> SkelOpinion["skel.opinion"]
```
*Sources: [JNIAnalyzer/data/README.txt:1-15](), [JNIAnalyzer/data/build.xml:1-50](), [JNIAnalyzer/data/languages/skel.ldefs:1-20]()*

---

## 2. Sleigh Skeleton Language Files (`data/languages/`)
The module template includes a complete set of Sleigh language specification files for a skeleton processor (`skel`). These files demonstrate how to define a custom processor architecture in Ghidra, though they are currently disabled and unused by JNIAnalyzer.

### Component Files
* **`skel.ldefs`**: Language definitions file. It registers the processor specification, endianness, word size, and compiler specifications [JNIAnalyzer/data/languages/skel.ldefs:5-19](). The language definition block is fully commented out using XML comments to prevent the skeleton language from appearing inside Ghidra [JNIAnalyzer/data/README.txt:10-11](), [JNIAnalyzer/data/languages/skel.ldefs:6-19]().
* **`skel.cspec`**: Compiler specification defining data organization, pointer size (16-bit / 2 bytes), global memory spaces, stack pointers, segment operators, and calling conventions (`__asmA`, `__asmAF`, `__stdcall`) [JNIAnalyzer/data/languages/skel.cspec:5-129]().
* **`skel.pspec`**: Processor specification configuring the program counter register (`PC`), alternate register groups (`AF_`, `BC_`, `DE_`, `HL_`), and default entry-point symbols (`RST0` through `RST7`) [JNIAnalyzer/data/languages/skel.pspec:5-23]().
* **`skel.slaspec`**: Main Sleigh specification file defining little-endianness, byte alignment, memory spaces (`ram`, `io`, `register`), context registers, flag bit macros (`C_flag`, `N_flag`, `PV_flag`, `H_flag`, `Z_flag`, `S_flag`), and including `skel.sinc` [JNIAnalyzer/data/languages/skel.slaspec:1-39]().
* **`skel.sinc`**: Sleigh include file defining instruction tokens (`opbyte`, `data8`, `data16`), register attachments, parsing macros (`push16`, `pop16`, `setResultFlags`), and assembly instruction semantics for the skeleton processor [JNIAnalyzer/data/languages/skel.sinc:1-220]().
* **`skel.opinion`**: Importer opinions mapping ELF and COFF loader constraints to the `skel` processor specification. Commented out to prevent automatic loader binding [JNIAnalyzer/data/languages/skel.opinion:1-12]().

```mermaid
graph TD
    SkelLdefs["skel.ldefs"] -->|"References"| SkelSla["skel.sla (Compiled)"]
    SkelSlaspec["skel.slaspec"] -->|"Includes"| SkelSinc["skel.sinc"]
    SkelSlaspec --> SkelSla
    SkelCspec["skel.cspec"] -->|"Defines Calling Conventions"| SkelLdefs
    SkelPspec["skel.pspec"] -->|"Defines Registers & Symbols"| SkelLdefs
    SkelOpinion["skel.opinion"] -->|"Loader Constraints"| SkelLdefs
    Note["Note: Commented out in ldefs / unused"] -.-> SkelLdefs
```
*Sources: [JNIAnalyzer/data/README.txt:10-11](), [JNIAnalyzer/data/languages/skel.cspec:1-129](), [JNIAnalyzer/data/languages/skel.ldefs:1-20](), [JNIAnalyzer/data/languages/skel.opinion:1-12](), [JNIAnalyzer/data/languages/skel.pspec:1-23](), [JNIAnalyzer/data/languages/skel.sinc:1-220](), [JNIAnalyzer/data/languages/skel.slaspec:1-40]*

---

## 3. Ant Build System and Sleigh Compilation (`build.xml`, `sleighArgs.txt`)
To compile custom Sleigh language definitions into binary `.sla` files, the module provides an Ant build file (`data/build.xml`) [JNIAnalyzer/data/build.xml:1-50]().

### Build Mechanics
1. **Properties Import**: Imports `../.antProperties.xml` (generated by the GhidraDev Eclipse plugin) to locate the Ghidra installation path (`ghidra.install.dir`) [JNIAnalyzer/data/build.xml:13-14]().
2. **Class Path Setup**: Resolves required libraries from Ghidra's framework path (`SoftwareModeling`, `Generic`, and `Utility` lib directories) [JNIAnalyzer/data/build.xml:19-31]().
3. **Execution**: Invokes `ghidra.pcodeCPort.slgh_compile.SleighCompile` via a Java task, passing arguments defined in `sleighArgs.txt` and targeting the `./languages` directory [JNIAnalyzer/data/build.xml:9-46]().
4. **`sleighArgs.txt`**: Contains optional command-line flags (one per line) supplied to the Sleigh compiler, requiring that the `-a` option is omitted [JNIAnalyzer/data/sleighArgs.txt:1-6]().

```mermaid
graph TD
    AntBuild[build.xml] -->|"Imports"| AntProps[.antProperties.xml]
    AntProps --> GhidraDir[ghidra.install.dir]
    AntBuild --> ClassPath[sleigh.class.path]
    ClassPath --> SleighCompileClass[ghidra.pcodeCPort.slgh_compile.SleighCompile]
    SleighCompileClass -->|"Reads args"| SleighArgs[sleighArgs.txt]
    SleighCompileClass -->|"Compiles"| LanguagesDir[./languages]
```
*Sources: [JNIAnalyzer/data/build.xml:1-50](), [JNIAnalyzer/data/sleighArgs.txt:1-6]*

---

## 4. Data Type Archives (`jni_all.gdt`)
Though not explicitly configured in the Ant build file, the `data/` directory structure in Ghidra module extensions commonly hosts Ghidra Data Type (`.gdt`) archives. In the context of JNIAnalyzer, the core utility class relies on loading `jni_all.gdt` to access pre-defined structures such as `JavaVM`, `JNIEnv`, and `JNINativeMethod`. These archives are loaded dynamically by `JNIUtils` through Ghidra's `DataTypeManagerService` to ensure standard Android NDK types are available during signature application.

*Sources: [JNIAnalyzer/data/README.txt:1-16]*

---

# Page: Repository Hygiene, Resources and Tests

# Repository Hygiene, Resources and Tests

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [JNIAnalyzer/src/main/resources/images/README.txt](JNIAnalyzer/src/main/resources/images/README.txt)
- [JNIAnalyzer/src/test/java/README.test.txt](JNIAnalyzer/src/test/java/README.test.txt)

</details>



This page documents repository hygiene practices, version control exclusion rules, resource directories, and the test structure within the `JNIAnalyzer` codebase. It covers the `.gitignore` patterns, static asset locations, and the current state of test coverage and test skeletons.

---

## 1. Repository Exclusion and `.gitignore`

The project utilizes a standard ignore pattern configuration to prevent build artifacts, IDE-specific configurations, and compiled binaries from being tracked in version control [.gitignore:1-10](). 

The ignore rules target several distinct categories of files:
- **Build and Distribution Outputs**: Excludes local build directories, compiled binary outputs, and distribution archives (`*bin/`, `*dist/`, `*build/`) [.gitignore:1-3]().
- **Build Tool Caches**: Excludes Gradle configuration and cache directories (`*.gradle/`, `*.antProperties.xml`) [.gitignore:4-5]().
- **IDE Metadata**: Excludes project workspace and configuration files for IDEs like Eclipse (`*.settings/`, `*.classpath`, `*.project`) and IntelliJ IDEA (`.idea/`) [.gitignore:6-10]().

The following diagram illustrates the relationship between workspace outputs and the `.gitignore` filtering rules:

```mermaid
graph TD
    A["Developer Workspace"] --> B["Build Execution"]
    B --> C["bin/ Output"]
    B --> D["build/ Output"]
    B --> E["dist/ Output"]
    A --> F["IDE Activity"]
    F --> G[".idea/ Directory"]
    F --> H["*.settings/ Directory"]
    
    C --> I[".gitignore Exclusion Filter"]
    D --> I
    E --> I
    G --> I
    H --> I
    
    I --> J["Clean Git Repository"]

    classDef default fill:#fff,stroke:#000,stroke-width:1px;
```
*Diagram 1: Build Artifact Exclusion Flow mapping local workspace modifications against `.gitignore` filters.*

Sources:
- `.gitignore:1-11`

---

## 2. Resource Directory Structure (`src/main/resources/images`)

The `src/main/resources/images/` directory is allocated for storing visual assets, such as extension icons and toolbar button graphics used within the Ghidra extension interface [JNIAnalyzer/src/main/resources/images/README.txt:1-2](). 

As specified by the placeholder documentation inside the folder, any custom icons required by the Ghidra module are intended to reside here [JNIAnalyzer/src/main/resources/images/README.txt:1-2](). Currently, the directory contains only the structural `README.txt` file outlining its intended purpose [JNIAnalyzer/src/main/resources/images/README.txt:1-2]().

The following table summarizes the resources directory layout:

| Path | File / Component | Purpose |
| :--- | :--- | :--- |
| `src/main/resources/images/` | `README.txt` | Placeholder documenting the target usage for UI icons and images [JNIAnalyzer/src/main/resources/images/README.txt:1-2]() |

Sources:
- `JNIAnalyzer/src/main/resources/images/README.txt:1-3`

---

## 3. Test Skeleton and Absence of Automated Tests

The repository includes a test directory placeholder structure under `src/test/java/` [JNIAnalyzer/src/test/java/README.test.txt:1-2](). 

According to the template instructions in `README.test.txt`, the package hierarchy within `src/test/java/` is expected to mirror the main source tree (`src/main/java/`) to accommodate standard unit test architectures [JNIAnalyzer/src/test/java/README.test.txt:1-2](). However, **there are currently no automated test cases, testing frameworks (such as JUnit), or integration test suites implemented in the codebase**. 

The directory layout for testing assets is mapped out below:

```mermaid
graph TD
    A["JNIAnalyzer Source Tree"] --> B["src/main/java/me/ayrx/"]
    A --> C["src/test/java/"]
    
    C --> D["README.test.txt"]
    
    B --> E["JNIUtils.java"]
    B --> F["JNIAnalyzer.java"]
    B --> G["RegisterNatives.java"]
    
    C -.->|"Mirrored Package Structure (Unimplemented)"| B

    classDef default fill:#fff,stroke:#000,stroke-width:1px;
```
*Diagram 2: Mapping between the main package structure and the unimplemented test directory skeleton.*

Sources:
- `JNIAnalyzer/src/test/java/README.test.txt:1-3`

---

# Page: Glossary

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [JNIAnalyzer/data/jni_all.gdt](JNIAnalyzer/data/jni_all.gdt)
- [JNIAnalyzer/ghidra_scripts/JNIAnalyzer.java](JNIAnalyzer/ghidra_scripts/JNIAnalyzer.java)
- [JNIAnalyzer/ghidra_scripts/RegisterNatives.java](JNIAnalyzer/ghidra_scripts/RegisterNatives.java)
- [JNIAnalyzer/src/main/java/me/ayrx/apat/decompiler/DecompilerHelper.java](JNIAnalyzer/src/main/java/me/ayrx/apat/decompiler/DecompilerHelper.java)
- [JNIAnalyzer/src/main/java/me/ayrx/jnianalyzer/JNIUtils.java](JNIAnalyzer/src/main/java/me/ayrx/jnianalyzer/JNIUtils.java)
- [README.md](README.md)

</details>



This page provides comprehensive definitions of JNI, Ghidra, and project-specific terms used throughout the `JNIAnalyzer` codebase. It serves as a technical reference linking conceptual terminology to specific classes, functions, and data structures within the repository.

---

## 1. JNI & Android Runtime Terms

### `JNIEnv`
A pointer to the thread-local Java Native Interface environment structure. It provides the function table through which native code interacts with the Java Virtual Machine (e.g., calling methods, manipulating objects, handling exceptions). In `JNIAnalyzer`, `JNIEnv *` is explicitly injected as the first parameter of all recovered native functions [JNIAnalyzer/ghidra_scripts/JNIAnalyzer.java:120-121]().

### `JNINativeMethod`
A C struct defined in JNI header files containing three fields: method name (`char* name`), method signature (`char* signature`), and function pointer (`void* fnPtr`). Android native libraries register dynamic native methods by passing arrays of this structure to `RegisterNatives`. The project applies type definitions for this structure via `JNIUtils.applyJNINativeMethodType()` [JNI/src/main/java/me/ayrx/jnianalyzer/JNIUtils.java:44-54]().

### `JavaVM`
A pointer to the Java Virtual Machine invocation interface representation (`JavaVM *`), allowing native threads to attach/detach from the VM. In `JNIAnalyzer`, it is applied as the first parameter type when setting signatures for `JNI_OnLoad` and `JNI_OnUnload` functions [JNIAnalyzer/ghidra_scripts/JNIAnalyzer.java:151-152]().

### DEX / smali
DEX (Dalvik Executable) is the compiled bytecode format executed by the Android Runtime (ART). Smali is the human-readable assembly representation of DEX bytecode. `JNIAnalyzer` interacts indirectly with DEX through `jadx`, which parses APK files to extract native method declarations [README.md:18-20]().

### Name Mangling & Unicode Mangling
The process of transforming fully qualified Java class and method names into valid C/C++ symbol names suitable for dynamic linking (e.g., converting `com.example.MyClass.myMethod` to `Java_com_example_MyClass_myMethod`). Because Java identifiers can contain characters not allowed in C symbols, special escape sequences are used: underscores are replaced with `_1`, and unicode characters are encoded as `_0XXXX` [JNIAnalyzer/ghidra_scripts/JNIAnalyzer.java:168-183]().

```mermaid
graph TD
    JavaMethod["Java Method Name & Signature"] -->|Replace '_' with '_1'| EscapeUnderscore["Escaped Underscores"]
    EscapeUnderscore -->|Encode Unicode as '_0XXXX'| MangledName["Mangled Native Symbol Name"]
    MangledName -->|Matched Against| GhidraSymbol["Ghidra Function Listing"]
    
    subclass JavaMethod,EscapeUnderscore,MangledName,GhidraSymbol codeNode
```
*Sources: [JNIAnalyzer/ghidra_scripts/JNIAnalyzer.java:168-183]()*

---

## 2. Ghidra & Decompiler Architecture

### `DataTypeManager`
Ghidra service and interface responsible for managing data types (structures, primitives, typedefs) within a program or archive context. Retrieved via `DataTypeManagerService` to load JNI type archives [JNIAnalyzer/src/main/java/me/ayrx/jnianalyzer/JNIUtils.java:27-42]().

### `jni_all.gdt`
A bundled Ghidra Data Type Archive (`.gdt`) stored in the module data directory. It contains pre-defined type definitions for JNI primitives and structures (`JNIEnv`, `JNINativeMethod`, `jobject`, `jint`, etc.) required by analysis scripts [JNIAnalyzer/src/main/java/me/ayrx/jnianalyzer/JNIUtils.java:39-42]().

### `DecompInterface`
Ghidra's primary interface for invoking the decompiler engine on functions. Configured via `DecompilerHelper.defaultDecompiler()` with syntax tree toggles and simplification styles to inspect intermediate representations [JNIAnalyzer/src/main/java/me/ayrx/apat/decompiler/DecompilerHelper.java:7-18]().

### Image Base
The virtual memory address where a native library (ELF shared object) is loaded in memory. `TraceRegisterNatives.java` uses the image base offset to rebase absolute memory addresses found in JSON trace logs.
*Sources: [README.md:29-33]()*

---

## 3. P-Code & Intermediate Representation

### P-Code
Ghidra's low-level, machine-independent intermediate language. P-code breaks down complex processor instructions into simple, atomic register and memory transfer operations, enabling architecture-agnostic analysis [JNIAnalyzer/ghidra_scripts/RegisterNatives.java:73-84]().

### `HighFunction`
The decompiler's high-level representation of a function, containing high-level variables, control flow graphs, and syntax trees of P-code operations (`PcodeOpAST`) [JNIAnalyzer/ghidra_scripts/RegisterNatives.java:71]().

### `VarnodeAST`
An abstract syntax tree node representing a specific instance of a variable, constant, or register in P-code operations. `RegisterNatives.java` recursively traverses `VarnodeAST` objects to trace the data origin of pointers passed to `RegisterNatives` [JNIAnalyzer/ghidra_scripts/RegisterNatives.java:138-173]().

### `HighParam`
A subclass of `Varnode` representing a function parameter within the high-level decompiler representation. Encountered when a `RegisterNatives` argument traces back to a caller's parameter rather than a static constant [JNIAnalyzer/ghidra_scripts/RegisterNatives.java:143-145]().

```mermaid
graph TD
    Decomp["DecompInterface.decompileFunction()"] --> HF["HighFunction"]
    HF --> Ops["PcodeOpAST (CALLIND)"]
    Ops --> CheckCall["checkRegisterNatives()"]
    CheckCall -->|Extract Arguments| Node["VarnodeAST (methods pointer)"]
    Node --> Process{"processVarnode()"}
    Process -->|Constant| Const["Constant Offset"]
    Process -->|HighParam| Param["VarnodeIsParamException"]
    Param --> TraverseCallers["RegisterNatives.processParam()"]
    
    subclass Decomp,HF,Ops,CheckCall,Node,Process,Const,Param,TraverseCallers codeNode
```
*Sources: [JNIAnalyzer/ghidra_scripts/RegisterNatives.java:69-173]()*

---

## 4. Project-Specific Entities

### `JNIAnalyzer:IGNORE`
A special comment string checked by `JNIAnalyzer.java` during function enumeration. If a function starting with `Java_` contains this tag in its comment, the script skips automated signature application [JNIAnalyzer/ghidra_scripts/JNIAnalyzer.java:53-56]().

### `MethodsArrayPair`
A helper class defined within `RegisterNatives.java` that bundles a memory address (`addr`) and element count (`length`) representing a discovered `JNINativeMethod` array [JNIAnalyzer/ghidra_scripts/RegisterNatives.java:50-58]().

### `JNIUtils`
A core utility class (`me.ayrx.jnianalyzer.JNIUtils`) instantiated by Ghidra scripts to handle shared operations such as locating/opening the `jni_all` data type archive and applying `JNINativeMethod` array structures to listings [JNIAnalyzer/src/main/java/me/ayrx/jnianalyzer/JNIUtils.java:17-56]().

### `jadx`
An open-source DEX-to-Java decompiler integrated as a dependency library (`jadx-core`). It parses target APK files to extract native method signatures for `JNIAnalyzer.java` [README.md:18-20]().

---