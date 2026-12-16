# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [README.md](README.md)
- [appshark-lark.png](appshark-lark.png)
- [doc/en/overview.md](doc/en/overview.md)
- [doc/en/startup.md](doc/en/startup.md)
- [doc/zh/appshark_flow_chart.png](doc/zh/appshark_flow_chart.png)
- [doc/zh/overview.md](doc/zh/overview.md)
- [doc/zh/startup.md](doc/zh/startup.md)
- [run.sh](run.sh)
- [src/main/kotlin/net/bytedance/security/app/EngineInfo.kt](src/main/kotlin/net/bytedance/security/app/EngineInfo.kt)

</details>



AppShark is a static taint analysis platform for Android applications. It is designed to identify security vulnerabilities and privacy compliance issues by tracking data flow from sensitive sources to potentially dangerous sinks. This document provides a high-level overview of AppShark's architecture, workflow, and key components.

For information about specific usage instructions, see [Usage and Configuration](#5).
For information about writing custom rules, see [Rule Definition](#4).

## Purpose and Key Features

AppShark's primary goal is to analyze Android applications to detect potential security vulnerabilities and privacy compliance issues. It is specifically designed to handle large-scale applications (such as Douyin, which currently has approximately 1.5 million methods).

Key features include:

- JSON-based customizable rules for defining security and privacy checks
- Flexible configuration options to balance accuracy with analysis time and resource usage
- Multiple analysis modes to accommodate different use cases
- Comprehensive reporting of vulnerabilities with detailed paths

Sources: [README.md:13-17](), [doc/zh/overview.md:14-21](), [doc/en/overview.md:1-8]()

## System Architecture

AppShark follows a modular architecture with well-defined components that work together to perform static analysis:

```mermaid
flowchart TD
    subgraph "Input"
        A["Android APK"]
        B["Rule Definitions\n(JSON)"]
        C["Configuration\n(JSON5)"]
    end

    subgraph "Core Processing"
        D["APK Processor"]
        E["Code Preprocessor"]
        F["Rule Parser"]
        G["TaintAnalyzer"]
        H["Pointer/Data Flow Analyzer"]
        I["Vulnerability Path Finder"]
        J["Sanitizer"]
        K["Result Generator"]
    end

    subgraph "Output"
        L["results.json"]
        M["HTML Reports"]
    end

    A --> D
    B --> F
    C --> D
    C --> E
    C --> F
    C --> H

    D --> E
    E --> G
    F --> G
    G --> H
    H --> I
    I --> J
    J --> K
    K --> L
    K --> M
```

Sources: [doc/zh/overview.md:22-25](), [doc/en/overview.md:9-12]()

## Analysis Workflow

The AppShark workflow can be broken down into the following stages:

```mermaid
sequenceDiagram
    participant User
    participant APKProcessor as "APK Processor"
    participant Preprocessor as "Code Preprocessor"
    participant RuleParser as "Rule Parser"
    participant TaintAnalyzer
    participant PointerAnalyzer as "Pointer/Data Flow Analyzer" 
    participant PathFinder as "Taint Path Finder"
    participant Sanitizer
    participant ResultGenerator as "Result Generator"

    User->>+APKProcessor: Provide APK, Rules, Config
    APKProcessor->>+Preprocessor: Extract app information
    Preprocessor->>-APKProcessor: Return component info, call graph
    APKProcessor->>+RuleParser: Pass rules and app info
    RuleParser->>+TaintAnalyzer: Create TaintAnalyzer with sources and sinks
    TaintAnalyzer->>+PointerAnalyzer: Perform analysis from entry points
    PointerAnalyzer->>-TaintAnalyzer: Return AnalyzeContext (points-to relations)
    TaintAnalyzer->>+PathFinder: Find paths from sources to sinks
    PathFinder->>+Sanitizer: Filter potential vulnerability paths
    Sanitizer->>-PathFinder: Return valid vulnerability paths
    PathFinder->>-TaintAnalyzer: Return vulnerability paths
    TaintAnalyzer->>+ResultGenerator: Generate results
    ResultGenerator->>-APKProcessor: Create JSON and HTML reports
    APKProcessor->>-User: Return vulnerability reports
```

Sources: [doc/zh/overview.md:28-67](), [doc/en/overview.md:14-52]()

## Key Components

### APK Processor

The APK Processor extracts basic information from Android APK files, including:
- Exported components
- Manifest information
- Potential manifest-related vulnerabilities
- Decompiled Java code using jadx for reference in vulnerability reports

Sources: [doc/zh/overview.md:28-30](), [doc/en/overview.md:14-16]()

### Code Preprocessor

The Code Preprocessor performs three main functions:
1. Generates Static Single Assignment (SSA) form
2. Builds the basic call graph
3. Patches various instructions according to configuration, including callback injection

Sources: [doc/zh/overview.md:32-38](), [doc/en/overview.md:18-24]()

### Rule Parser

The Rule Parser translates user-defined rules from JSON into concrete source and sink specifications. It then identifies relevant analysis entry points based on rule configuration and generates `TaintAnalyzer` objects, which represent a combination of source, sink, and entry point information.

Sources: [doc/zh/overview.md:40-43](), [doc/en/overview.md:26-28]()

### Pointer and Data Flow Analysis

This component performs an in-depth pointer analysis starting from specified entry points. It generates an `AnalyzeContext` that contains:
- Point-to relationships (which pointers can point to which memory locations)
- Data flow relationships (how data flows through the application)

The analysis is based on the academic paper: "P/Taint: unified points-to and taint analysis" (https://dl.acm.org/doi/10.1145/3133926).

Sources: [doc/zh/overview.md:45-49](), [doc/en/overview.md:30-34]()

### Vulnerability Detection

The vulnerability detection module uses:
1. The `TaintAnalyzer` to identify source and sink points
2. The `AnalyzeContext` to obtain data flow information
3. Rule-defined sanitizers to filter out false positives

It searches for paths from sources to sinks in the data flow graph. When a path is found that isn't filtered by sanitizers, it's recorded as a vulnerability.

Sources: [doc/zh/overview.md:51-59](), [doc/en/overview.md:36-44]()

### Result Generation

Each identified vulnerability is presented in a user-readable format. The system generates:
- A comprehensive `results.json` file containing all vulnerability information
- Detailed HTML reports for individual vulnerabilities with path information

Sources: [doc/zh/overview.md:66-67](), [doc/en/overview.md:50-52]()

## Configuration System

AppShark uses a JSON5-based configuration system. The basic configuration includes:

| Configuration Field | Description | Default |
|---------------------|-------------|---------|
| apkPath | Path to the APK file to analyze | Required |
| out | Path to the output directory | ./out |
| rules | Rules to apply (comma-separated) | All JSONs in rulePath |
| rulePath | Directory containing rule definitions | ./config/rules |
| maxPointerAnalyzeTime | Timeout in seconds for analysis from an entry point | - |
| debugRule | Rule name that enables logging for debugging | - |

Additional configuration options are available in `net.bytedance.security.app.ArgumentConfig`.

Sources: [README.md:42-60]()

## Rule System

The rule system allows defining what constitutes a vulnerability through JSON files. Rules typically include:

- Sources: Where sensitive data originates
- Sinks: Where data shouldn't flow to
- Sanitizers: Filters that can validate data, preventing false positives
- Analysis modes: Different approaches to analysis based on needs

Sources: [doc/zh/overview.md:40-43](), [doc/en/overview.md:26-28]()

## Results Format

The analysis results include:

- Basic app information (name, package name, SDK versions)
- Security vulnerabilities grouped by category
- Each vulnerability includes:
  - Category information
  - Severity and possibility ratings
  - Source and sink locations
  - Data flow path
  - URL to a detailed HTML report

Sources: [README.md:67-145]()

---

# Page: Core Architecture

# Core Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/main/kotlin/net/bytedance/security/app/AnalyzeStepByStep.kt](src/main/kotlin/net/bytedance/security/app/AnalyzeStepByStep.kt)
- [src/main/kotlin/net/bytedance/security/app/PLUtils.kt](src/main/kotlin/net/bytedance/security/app/PLUtils.kt)
- [src/main/kotlin/net/bytedance/security/app/PreAnalyzeContext.kt](src/main/kotlin/net/bytedance/security/app/PreAnalyzeContext.kt)
- [src/main/kotlin/net/bytedance/security/app/RuleData.kt](src/main/kotlin/net/bytedance/security/app/RuleData.kt)
- [src/main/kotlin/net/bytedance/security/app/StaticAnalyzeMain.kt](src/main/kotlin/net/bytedance/security/app/StaticAnalyzeMain.kt)
- [src/main/kotlin/net/bytedance/security/app/preprocess/AnalyzePreProcessor.kt](src/main/kotlin/net/bytedance/security/app/preprocess/AnalyzePreProcessor.kt)
- [src/main/kotlin/net/bytedance/security/app/preprocess/MethodVisitorStatistics.kt](src/main/kotlin/net/bytedance/security/app/preprocess/MethodVisitorStatistics.kt)
- [src/main/kotlin/net/bytedance/security/app/rules/Rules.kt](src/main/kotlin/net/bytedance/security/app/rules/Rules.kt)
- [src/test/kotlin/net/bytedance/security/app/rules/RulesTest.kt](src/test/kotlin/net/bytedance/security/app/rules/RulesTest.kt)
- [src/test/kotlin/test/SootHelper.kt](src/test/kotlin/test/SootHelper.kt)

</details>



The Core Architecture of AppShark defines the foundational structure and key components that enable static taint analysis of Android applications. This page explains how the various subsystems interact to process APK files, apply analysis rules, and identify security vulnerabilities and privacy compliance issues.

For information about specific components like APK Processing or Static Analysis Preprocessing, see the respective pages [APK Processing](#2.1) and [Static Analysis Preprocessing](#2.2). For details on the taint analysis system, refer to [Taint Analysis System](#3).

## System Components Overview

AppShark follows a modular architecture designed to separate concerns and enable efficient static analysis of Android applications. The system is composed of several key components that work together to identify security vulnerabilities.

```mermaid
graph TB
    subgraph "Core Components"
        StaticAnalyzeMain["StaticAnalyzeMain"]
        AnalyzeStepByStep["AnalyzeStepByStep"]
        Rules["Rules System"]
        PreAnalyzeContext["PreAnalyzeContext"]
        AnalyzePreProcessor["AnalyzePreProcessor"]
        AnalysisModes["Analysis Modes"]
    end

    StaticAnalyzeMain --> AnalyzeStepByStep
    AnalyzeStepByStep --> Rules
    AnalyzeStepByStep --> PreAnalyzeContext
    PreAnalyzeContext --> AnalyzePreProcessor
    AnalyzeStepByStep --> AnalysisModes

    subgraph "Analysis Modes"
        WholeProcessAnalyze["WholeProcessAnalyzeWrapper"]
        SliceAnalyze["SliceAnalyzeWrapper"]
        AnalysisModes --> WholeProcessAnalyze
        AnalysisModes --> SliceAnalyze
    end

    subgraph "Rule System"
        RuleFactory["RuleFactory"]
        RuleData["RuleData"]
        Rules --> RuleFactory
        Rules --> RuleData
    end

    subgraph "Preprocessing"
        MethodVisitors["Method Visitors"]
        ClassVisitors["Class Visitors"]
        CallGraph["Call Graph"]
        AnalyzePreProcessor --> MethodVisitors
        AnalyzePreProcessor --> ClassVisitors
        AnalyzePreProcessor --> CallGraph
    end
```

Sources: 
- [src/main/kotlin/net/bytedance/security/app/StaticAnalyzeMain.kt:33-79]()
- [src/main/kotlin/net/bytedance/security/app/AnalyzeStepByStep.kt:38-202]()
- [src/main/kotlin/net/bytedance/security/app/rules/Rules.kt:30-131]()
- [src/main/kotlin/net/bytedance/security/app/PreAnalyzeContext.kt:40-209]()
- [src/main/kotlin/net/bytedance/security/app/preprocess/AnalyzePreProcessor.kt:37-161]()

## Analysis Workflow

The analysis workflow in AppShark involves multiple phases, from loading configurations to generating vulnerability reports. This section describes the core execution flow and how different components interact during the analysis process.

```mermaid
sequenceDiagram
    participant Main as "StaticAnalyzeMain"
    participant ASS as "AnalyzeStepByStep"
    participant Soot as "Soot Framework"
    participant Rules as "Rules System"
    participant PAC as "PreAnalyzeContext"
    participant APP as "AnalyzePreProcessor"
    participant Analyzer as "TaintAnalyzer"
    participant Results as "OutputSecResults"

    Main->>ASS: startAnalyze(argumentConfig)
    ASS->>Soot: initSoot()
    ASS->>Main: createCustomClass()
    Main->>Soot: parseApk()
    
    ASS->>Rules: loadRules()
    Rules-->>ASS: return rules
    
    ASS->>PAC: createContext(rules)
    PAC->>APP: run()
    APP-->>PAC: processed context
    
    Note over PAC: Call graph creation
    
    Main->>PAC: loadDynamicRegisterReceiver()
    Main->>PAC: processFragmentEntries()
    Main->>PAC: buildCustomClassCallGraph()
    
    ASS->>ASS: parseRules(ctx, rules)
    ASS-->>Main: return analyzers
    
    alt doWholeProcessMode == true
        Main->>ASS: solveWholeProcess(ctx, analyzers)
    else
        Main->>ASS: solveSliceMode(ctx, analyzers)
    end
    
    ASS->>Results: processResult(ctx)
```

Sources:
- [src/main/kotlin/net/bytedance/security/app/StaticAnalyzeMain.kt:34-78]()
- [src/main/kotlin/net/bytedance/security/app/AnalyzeStepByStep.kt:182-201]()

## Rule Processing System

The rule system is central to AppShark's functionality, defining what constitutes a vulnerability and how the analysis should be performed. Rules are loaded from JSON files and processed to create analyzers that drive the taint analysis.

```mermaid
classDiagram
    class Rules {
        +allRules: List<IRule>
        +loadRules(targetSdk, minSdk)
        +constStringPatterns()
        +newInstances()
        +fields()
    }
    
    class IRuleFactory {
        <<interface>>
        +create(ruleName, ruleData): IRule
    }
    
    class RuleFactory {
        +create(ruleName, ruleData): IRule
    }
    
    class IRule {
        <<interface>>
        +mode: String
        +desc: RuleDescription
        +name: String
    }
    
    class RuleData {
        +desc: RuleDescription
        +source: SourceBody
        +sink: Map<String, SinkBody>
        +sanitizer: Map<String, Map>
        +SliceMode: Boolean
        +DirectMode: Boolean
        +ConstStringMode: Boolean
    }
    
    class TaintFlowRule {
        +source: SourceBody
        +sink: Map<String, SinkBody>
    }
    
    Rules --> IRuleFactory
    RuleFactory ..|> IRuleFactory
    Rules --> "0..*" IRule
    IRuleFactory --> IRule
    RuleData --> RuleDescription
    IRule --> RuleData
    TaintFlowRule ..|> IRule
```

Rules in AppShark follow a structured format that defines:
- **Source**: Where sensitive data originates
- **Sink**: Where data could be misused
- **Sanitizer**: Conditions that mitigate vulnerabilities
- **Analysis Mode**: How the rule should be processed (DirectMode, SliceMode, ConstStringMode)

The rule system loads rule definitions from JSON files and creates rule objects that drive the analysis process. Each rule can specify different analysis behaviors through its mode setting.

Sources:
- [src/main/kotlin/net/bytedance/security/app/rules/Rules.kt:30-131]()
- [src/main/kotlin/net/bytedance/security/app/RuleData.kt:36-326]()
- [src/main/kotlin/net/bytedance/security/app/AnalyzeStepByStep.kt:52-89]()

## Preprocessing System

Before performing taint analysis, AppShark preprocesses the application code to build necessary context information, including call graphs, method references, and field accesses. This preprocessing step is essential for accurate and efficient analysis.

```mermaid
graph TD
    PAC["PreAnalyzeContext"] --> APP["AnalyzePreProcessor"]
    APP --> MV["Method Visitors"]
    APP --> CV["Class Visitors"]
    
    subgraph "Method Visitors"
        SSA["MethodSSAVisitor"]
        Callback["MethodCallbackVisitor"]
        Cache["MethodFieldConstCacheVisitor"]
        Counter["MethodCounter"]
        
        MV --> SSA
        MV --> Callback
        MV --> Cache
        MV --> Counter
    end
    
    subgraph "Class Visitors"
        ClassCounter["ClassCounter"]
        CV --> ClassCounter
    end
    
    SSA --> |"Transforms to SSA form"| SootMethod["Soot Methods"]
    Callback --> |"Enhances Callbacks"| SootMethod
    Cache --> |"Analyzes Constants"| PAC
    Cache --> |"Tracks Fields"| PAC
    Cache --> |"Records Method References"| PAC
    
    PAC --> CG["Call Graph"]
```

The preprocessing system uses a visitor pattern to analyze classes and methods, extracting relevant information and building the analysis context. The `AnalyzePreProcessor` class orchestrates this process, managing parallel execution of visitors for efficient processing.

Key preprocessing tasks include:
1. Transforming methods to Static Single Assignment (SSA) form
2. Enhancing callback methods for better analysis
3. Caching field accesses and constant string references
4. Building the call graph for the application

Sources:
- [src/main/kotlin/net/bytedance/security/app/PreAnalyzeContext.kt:40-209]()
- [src/main/kotlin/net/bytedance/security/app/preprocess/AnalyzePreProcessor.kt:37-161]()
- [src/main/kotlin/net/bytedance/security/app/preprocess/MethodVisitorStatistics.kt:1-22]()

## Analysis Modes

AppShark supports different analysis modes to balance thoroughness with performance. These modes determine how the system approaches the analysis of the Android application.

```mermaid
flowchart TB
    Rules["Rules"] --> |"defines mode"| Mode{"Analysis Mode"}
    Mode --> |"DirectMode"| DirectMode["Specific entry points"]
    Mode --> |"SliceMode"| SliceMode["Source-sink paths"]
    Mode --> |"ConstStringMode"| ConstStringMode["Constant string patterns"]
    
    DirectMode --> Analyze["TaintAnalyzer"]
    SliceMode --> Analyze
    ConstStringMode --> Analyze
    
    Config["Configuration"] --> |"doWholeProcessMode"| AppMode{"Execution Mode"}
    AppMode --> |"true"| WholeProcess["WholeProcessAnalyzeWrapper"]
    AppMode --> |"false"| SliceProcess["SliceAnalyzeWrapper"]
    
    WholeProcess --> |"analyzes entire app"| TwoStage["Two-Stage Pointer Analysis"]
    SliceProcess --> |"analyzes slice"| TwoStage
```

AppShark offers two primary execution strategies:

1. **Whole Program Analysis**:
   - Analyzes the entire application
   - Creates a unified analysis context
   - More thorough but potentially slower
   - Used when `doWholeProcessMode` is set to true

2. **Slice-Based Analysis**:
   - Focuses only on code relevant to specific sources and sinks
   - Can be more efficient for targeted analysis
   - Default mode when `doWholeProcessMode` is false

Within these strategies, rules can specify different modes:
- **DirectMode**: Explicitly defines entry points for analysis
- **SliceMode**: Focuses on paths between sources and sinks
- **ConstStringMode**: Identifies patterns in constant strings

Sources:
- [src/main/kotlin/net/bytedance/security/app/AnalyzeStepByStep.kt:183-201]()
- [src/main/kotlin/net/bytedance/security/app/RuleData.kt:119-126]()
- [src/main/kotlin/net/bytedance/security/app/StaticAnalyzeMain.kt:62-64]()

## Custom Class Generation

A unique aspect of AppShark is its ability to generate "custom classes" to facilitate analysis. The system creates synthetic entry points to ensure complete coverage of the application code, particularly for components that might not have explicit entry points.

```mermaid
graph TB
    PLUtils["PLUtils"] --> |"createCustomClass()"| CustomClass["CustomClass"]
    PLUtils --> |"createWholeProgramAnalyze()"| CustomEntryPoints["Custom Entry Points"]
    PLUtils --> |"createComponentEntry()"| LifecycleMethods["Component Lifecycle"]
    
    CustomClass --> |"contains"| MainMethod["main() method"]
    CustomClass --> |"contains"| VirtualMethods["Virtual methods"]
    
    CustomEntryPoints --> MainMethod
    LifecycleMethods --> VirtualMethods
    
    MainMethod --> |"invokes"| VirtualMethods
    VirtualMethods --> |"invoke"| ApplicationMethods["Application methods"]
```

The `PLUtils` class provides several methods to create synthetic entry points:

1. `createCustomClass()`: Creates a custom class to host synthetic methods
2. `createWholeProgramAnalyze()`: Generates entry points for whole program analysis
3. `entryMethod()`: Creates virtual methods that call target methods in the application
4. `createComponentEntry()`: Creates entries for Android component lifecycle methods

This approach ensures that the static analysis can reach all relevant code paths in the application, even if they are not directly invoked from standard entry points.

Sources:
- [src/main/kotlin/net/bytedance/security/app/PLUtils.kt:134-376]()
- [src/main/kotlin/net/bytedance/security/app/StaticAnalyzeMain.kt:44-51]()
- [src/main/kotlin/net/bytedance/security/app/AnalyzeStepByStep.kt:185-196]()

## Integration and Execution Flow

The following diagram illustrates the complete execution flow of AppShark, from loading configurations to generating results:

```mermaid
flowchart TB
    Start["main()"] --> |"parse config"| Config["ArgumentConfig"]
    Config --> |"initialize"| StaticAnalyzeMain["StaticAnalyzeMain"]
    
    StaticAnalyzeMain --> |"initSoot()"| SootInit["Initialize Soot"]
    SootInit --> |"parseApk()"| APK["Parse APK"]
    APK --> |"loadRules()"| Rules["Load Rules"]
    
    Rules --> |"createContext()"| PreAnalyzeContext["Create PreAnalyzeContext"]
    PreAnalyzeContext --> |"buildCallGraph()"| CallGraph["Build Call Graph"]
    
    CallGraph --> |"parseRules()"| TaintAnalyzers["Create TaintAnalyzers"]
    TaintAnalyzers --> Mode{"Analysis Mode"}
    
    Mode --> |"doWholeProcessMode=true"| WholeProcess["WholeProcessAnalyzeWrapper"]
    Mode --> |"doWholeProcessMode=false"| SliceProcess["SliceAnalyzeWrapper"]
    
    WholeProcess --> |"run()"| TwoStage["Two-Stage Pointer Analysis"]
    SliceProcess --> |"run()"| TwoStage
    
    TwoStage --> |"findPath()"| PathFinder["Taint Path Finder"]
    PathFinder --> |"processResult()"| Results["Generate Results"]
```

The execution flow starts with parsing the configuration file, initializing the Soot framework, and processing the Android APK. It then loads analysis rules, creates the analysis context, and builds the call graph. Based on the configuration, it either performs whole program analysis or slice-based analysis, ultimately finding vulnerability paths and generating results.

Sources:
- [src/main/kotlin/net/bytedance/security/app/StaticAnalyzeMain.kt:34-78]()
- [src/main/kotlin/net/bytedance/security/app/AnalyzeStepByStep.kt:38-202]()
- [src/main/kotlin/net/bytedance/security/app/rules/Rules.kt:30-131]()

## Summary

AppShark's core architecture provides a flexible and powerful framework for static taint analysis of Android applications. The system's modular design allows for different analysis strategies and customizable rule definitions, enabling effective detection of security vulnerabilities and privacy issues.

Key architectural components include:
- Configuration system for controlling analysis behavior
- Rule system for defining vulnerability patterns
- Preprocessing system for building analysis context
- Multiple analysis modes to balance thoroughness and performance
- Custom class generation for comprehensive code coverage
- Result processing system for reporting vulnerabilities

This architecture makes AppShark adaptable to a wide range of security concerns in Android applications, from identifying data leakage to detecting insecure cryptographic usage.

Sources:
- [src/main/kotlin/net/bytedance/security/app/StaticAnalyzeMain.kt:33-105]()
- [src/main/kotlin/net/bytedance/security/app/AnalyzeStepByStep.kt:38-202]()
- [src/main/kotlin/net/bytedance/security/app/PreAnalyzeContext.kt:40-209]()
- [src/main/kotlin/net/bytedance/security/app/rules/Rules.kt:30-131]()

---

# Page: APK Processing

# APK Processing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [build.gradle.kts](build.gradle.kts)
- [config/tools/jadx/bin/wrapper.bat](config/tools/jadx/bin/wrapper.bat)
- [config/tools/jadx/bin/wrapper.sh](config/tools/jadx/bin/wrapper.sh)
- [src/main/kotlin/net/bytedance/security/app/android/AndroidUtils.kt](src/main/kotlin/net/bytedance/security/app/android/AndroidUtils.kt)
- [src/main/kotlin/net/bytedance/security/app/pointer/PLLocalPointer.kt](src/main/kotlin/net/bytedance/security/app/pointer/PLLocalPointer.kt)
- [src/main/kotlin/net/bytedance/security/app/ui/util.kt](src/main/kotlin/net/bytedance/security/app/ui/util.kt)

</details>



## Purpose and Scope

This document details how AppShark processes Android APK files to extract necessary information for static analysis. The APK processing subsystem is responsible for parsing APK files, decompiling DEX to Java source code, extracting manifest data, and analyzing application components. This forms the foundation for subsequent taint analysis and vulnerability detection steps. For information about how the extracted data is preprocessed for static analysis, see [Static Analysis Preprocessing](#2.2).

## Overview

```mermaid
flowchart TD
    APK["Android APK File"] --> AndroidUtils["AndroidUtils.parseApk()"]
    AndroidUtils --> Decompiler["dexToJava()"]
    AndroidUtils --> ManifestParser["ProcessManifest"]
    AndroidUtils --> ResourceParser["ARSCFileParser"]

    Decompiler --> JavaSource["Java Source Code"]
    ManifestParser --> ManifestData["Manifest Data:
    - Package name
    - Application info
    - Components
    - Permissions"]
    ResourceParser --> Resources["Resource Files:
    - Layouts
    - Strings
    - Drawables"]

    ManifestData --> ComponentExtraction["parseAllComponents()"]
    ComponentExtraction --> ComponentSets["Component Sets:
    - exportComponents
    - unExportComponents
    - exportActivities
    - exportServices
    - etc."]

    ComponentSets --> LifecycleInit["initLifeCycle()"]
    LifecycleInit --> EntryPoints["Entry Points Map:
    - compoEntryMap
    - entryCompoMap"]

    JavaSource --> SourceAnalysis["Source Code Analysis"]
    EntryPoints --> PreAnalyzeContext["PreAnalyzeContext"]
    ManifestData --> PreAnalyzeContext
    Resources --> PreAnalyzeContext

    PreAnalyzeContext --> TaintAnalysis["Taint Analysis"]
```

Sources: [src/main/kotlin/net/bytedance/security/app/android/AndroidUtils.kt:129-362]()

## APK Parsing Process

The APK parsing process is initiated by `AndroidUtils.parseApk()`, which serves as the main entry point for processing Android APK files. This method orchestrates several key operations:

1. Calls `parseApkInternal()` to handle the actual parsing
2. Extracts metadata from the APK
3. Decompiles DEX code to Java source (if configured)
4. Parses the Android manifest
5. Processes application resources
6. Identifies application components and their properties

```mermaid
sequenceDiagram
    participant Caller
    participant AndroidUtils
    participant JADX as "JADX Decompiler"
    participant ProcessManifest
    participant ARSCFileParser
    participant LayoutFileParser

    Caller->>AndroidUtils: parseApk(apkPath, jadxPath, outPath, apkNameToolPath)
    AndroidUtils->>AndroidUtils: parseApkInternal()
    AndroidUtils->>AndroidUtils: dexToJava() (if javaSource=true)
    AndroidUtils->>JADX: execute jadx command
    JADX-->>AndroidUtils: decompiled source code
    AndroidUtils->>ARSCFileParser: parse(apkFile)
    ARSCFileParser-->>AndroidUtils: resources
    AndroidUtils->>ProcessManifest: new ProcessManifest(apkFile, resources)
    ProcessManifest-->>AndroidUtils: manifest data
    AndroidUtils->>AndroidUtils: getAppLabelNameIfNeeded()
    AndroidUtils->>AndroidUtils: getDefinedPermissions()
    AndroidUtils->>LayoutFileParser: parseLayoutFileDirect()
    AndroidUtils->>AndroidUtils: parseAllComponents()
    AndroidUtils->>AndroidUtils: set isApkParsed = true
```

Sources: [src/main/kotlin/net/bytedance/security/app/android/AndroidUtils.kt:250-262](), [src/main/kotlin/net/bytedance/security/app/android/AndroidUtils.kt:268-362]()

### Decompilation with Jadx

When `javaSource` is enabled in the configuration, AppShark decompiles the APK's DEX bytecode to Java source code using Jadx. This process is managed by the `dexToJava()` method:

1. Creates an output directory for Java source files
2. Checks for an existing `.done` file to avoid redundant decompilation
3. Constructs and executes the Jadx command with appropriate parameters
4. Sets a timeout to prevent hanging on problematic APKs

The decompilation command uses several performance optimizations:
- `--quiet`: Reduces unnecessary output
- `--no-imports`: Excludes import statements
- `--show-bad-code`: Includes code that couldn't be properly decompiled
- `--no-debug-info`: Excludes debug information
- `--threads-count`: Uses multiple threads for faster decompilation

Sources: [src/main/kotlin/net/bytedance/security/app/android/AndroidUtils.kt:183-248](), [config/tools/jadx/bin/wrapper.sh:1-45](), [config/tools/jadx/bin/wrapper.bat:1-23]()

## Component Analysis

Android applications consist of four main component types: Activities, Services, Broadcast Receivers, and Content Providers. AppShark analyzes these components to identify potential entry points for security analysis.

### Component Extraction

The `parseAllComponents()` method processes components from the manifest and categorizes them:

```mermaid
classDiagram
    class AndroidUtils {
        +exportComponents: Set~SootClass~
        +unExportComponents: Set~SootClass~
        +exportActivities: Set~SootClass~
        +unExportActivities: Set~SootClass~
        +exportServices: Set~SootClass~
        +unExportServices: Set~SootClass~
        +exportReceivers: Set~SootClass~
        +unExportReceivers: Set~SootClass~
        +exportProviders: Set~SootClass~
        +unExportProviders: Set~SootClass~
        +parseAllComponents(manifests: ProcessManifest)
        +parseComponent(component, exportedSet, unExportedSet, type)
    }
```

For each component, AppShark:
1. Determines if it's exported based on manifest declarations
2. Checks associated permissions
3. Creates a `ComponentDescription` object with component metadata
4. Adds the component to the appropriate collection based on type and export status

The export status is particularly important for security analysis, as exported components can be potential entry points for attackers.

Sources: [src/main/kotlin/net/bytedance/security/app/android/AndroidUtils.kt:648-660](), [src/main/kotlin/net/bytedance/security/app/android/AndroidUtils.kt:580-646]()

### Component Description

For each component, a `ComponentDescription` object is created to store metadata:

```mermaid
classDiagram
    class ComponentDescription {
        +exported: Boolean
        +trace: List~String~
        +stringMap: Map~String, String~
        +otherMap: Map~String, Any~
        +toMap(): Map~String, Any~
        +clone(): ComponentDescription
    }
```

This information is stored in various maps:
- `compoXmlMapByType`: Maps component types to their descriptions
- `GlobalCompoXmlMap`: A global map of all components

Sources: [src/main/kotlin/net/bytedance/security/app/android/AndroidUtils.kt:70-101]()

### Dynamic Broadcast Receivers

In addition to statically declared components, AppShark analyzes code to detect dynamically registered broadcast receivers using `loadDynamicRegisterReceiver()`. This method:

1. Searches for calls to `Context.registerReceiver()`
2. Identifies instances where a `BroadcastReceiver` is registered dynamically
3. Adds detected receivers to the `exportReceivers` and `exportComponents` collections
4. Creates corresponding `ComponentDescription` entries

Sources: [src/main/kotlin/net/bytedance/security/app/android/AndroidUtils.kt:432-490]()

## Entry Point Creation

After identifying components, AppShark creates entry points for static analysis using the `initLifeCycle()` method:

```mermaid
flowchart TD
    Components["Components (Activities, Services, etc.)"] --> LifecycleInit["initLifeCycle()"]
    LifecycleInit --> A["Create component entry methods"]
    A --> B["Map components to entries (compoEntryMap)"]
    A --> C["Map entries to components (entryCompoMap)"]
    
    subgraph "Component Entry Creation"
        D["Activities → onCreate(), onStart(), etc."]
        E["Services → onCreate(), onStartCommand(), etc."]
        F["Receivers → onReceive()"]
        G["Providers → query(), insert(), etc."]
    end
    
    B --> D
    B --> E
    B --> F
    B --> G
```

For each component type, AppShark creates synthetic entry methods that represent the component's lifecycle methods. These entry methods serve as starting points for static analysis.

Sources: [src/main/kotlin/net/bytedance/security/app/android/AndroidUtils.kt:499-548]()

## Manifest Data Extraction

The manifest parsing process extracts critical information such as:

| Information Type | Description | Variable in AndroidUtils |
|-----------------|-------------|--------------------------|
| Package Name | Application's unique identifier | `PackageName` |
| Application Name | Name of the application class | `ApplicationName` |
| App Label | User-visible name of the application | `AppLabelName` |
| Version Name | Human-readable version string | `VersionName` |
| Version Code | Internal version number | `VersionCode` |
| Min SDK | Minimum supported Android API level | `MinSdk` |
| Target SDK | Target Android API level | `TargetSdk` |
| Permissions | Required and defined permissions | `usePermissionSet`, `permissionMap` |
| Security Flags | Configuration flags affecting security | `debuggable`, `allowBackup`, `usesCleartextTraffic` |

This information provides context for security analysis and helps identify potential security issues such as insecure configurations.

Sources: [src/main/kotlin/net/bytedance/security/app/android/AndroidUtils.kt:325-359](), [src/main/kotlin/net/bytedance/security/app/android/AndroidUtils.kt:381-430]()

## Resource Processing

AppShark processes Android resources to extract additional information using multiple parser components:

1. `ARSCFileParser`: Parses the binary resource files in the APK
2. `LayoutFileParser`: Extracts information from layout XML files
3. `AXmlHandler`: Processes binary XML files in the APK

These parsers help extract:
- String resources
- Layout definitions
- UI fragments
- Other resource data needed for analysis

The `findFragmentsInLayout()` method is particularly used to identify fragments in layout files, which can be important for security analysis of fragment-based interfaces.

Sources: [src/main/kotlin/net/bytedance/security/app/android/AndroidUtils.kt:551-578](), [src/main/kotlin/net/bytedance/security/app/android/AndroidUtils.kt:667-674]()

## Java Source Analysis

When Java source code is decompiled, it becomes available for source-level analysis. The `JavaAST` component parses Java source files to create an Abstract Syntax Tree (AST) representation, which enables more detailed analysis beyond what bytecode can provide.

```mermaid
flowchart LR
    JavaSource["Java Source Files"] --> JavaAST["JavaAST.parseJavaSource()"]
    JavaAST --> ASTMap["AST Mapping"]
    ASTMap --> MethodAnalysis["Method-level Analysis"]
    
    TargetMethod["Target Method"] --> GetJavaSource["getJavaSource()"]
    GetJavaSource --> GenJavaSourceCache["genJavaSourceCache()"]
    GenJavaSourceCache --> LoadClass["loadClass()"]
    LoadClass --> JavaAST
```

The source analysis provides:
1. Detailed method implementations
2. Formatted source code for vulnerability reporting
3. Context for understanding code behavior

Sources: [src/main/kotlin/net/bytedance/security/app/ui/util.kt:34-143]()

## Integration with Analysis Pipeline

The APK processing output integrates with the broader analysis pipeline in AppShark:

```mermaid
flowchart TD
    AndroidUtils["AndroidUtils.parseApk()"] --> APKProcessed["Processed APK Data"]
    APKProcessed --> PreAnalyzeContext["PreAnalyzeContext Creation"]
    
    PreAnalyzeContext --> CallGraph["Call Graph Construction"]
    PreAnalyzeContext --> PointerAnalysis["Pointer Analysis"]
    
    EntryPoints["Component Entry Points"] --> RuleEngine["Rule Engine"]
    RuleEngine --> SourceSinkAnalysis["Source/Sink Analysis"]
    
    SourceSinkAnalysis --> TaintAnalysis["Taint Analysis"]
    PointerAnalysis --> TaintAnalysis
    
    TaintAnalysis --> Results["Vulnerability Results"]
```

The APK processing phase initializes various data structures that are used throughout the analysis:

1. `PreAnalyzeContext`: Contains component information, entry points, and other analysis context
2. Component maps: Used to identify potential vulnerability entry points
3. Permission data: Used to assess security configurations
4. Source code: Used for detailed analysis and reporting

Sources: [src/main/kotlin/net/bytedance/security/app/android/AndroidUtils.kt:129-135](), [src/main/kotlin/net/bytedance/security/app/pointer/PLLocalPointer.kt:1-139]()

## Performance Considerations

APK processing can be resource-intensive, especially for large applications. AppShark implements several optimizations:

1. Caching decompiled source files (using a `.done` file marker)
2. Multi-threaded decompilation with Jadx
3. Memory usage reduction techniques, such as string shortening in pointers
4. Process timeouts to prevent hanging on problematic APKs

The system also provides configurability through the global config parameters, allowing users to enable or disable Java source decompilation based on their analysis needs.

Sources: [src/main/kotlin/net/bytedance/security/app/android/AndroidUtils.kt:183-248](), [src/main/kotlin/net/bytedance/security/app/pointer/PLLocalPointer.kt:30-31](), [build.gradle.kts:1-86]()

---

# Page: Static Analysis Preprocessing

# Static Analysis Preprocessing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/main/kotlin/net/bytedance/security/app/PLUtils.kt](src/main/kotlin/net/bytedance/security/app/PLUtils.kt)
- [src/main/kotlin/net/bytedance/security/app/PreAnalyzeContext.kt](src/main/kotlin/net/bytedance/security/app/PreAnalyzeContext.kt)
- [src/main/kotlin/net/bytedance/security/app/preprocess/AnalyzePreProcessor.kt](src/main/kotlin/net/bytedance/security/app/preprocess/AnalyzePreProcessor.kt)
- [src/main/kotlin/net/bytedance/security/app/preprocess/MethodPatch.kt](src/main/kotlin/net/bytedance/security/app/preprocess/MethodPatch.kt)
- [src/main/kotlin/net/bytedance/security/app/preprocess/MethodVisitorStatistics.kt](src/main/kotlin/net/bytedance/security/app/preprocess/MethodVisitorStatistics.kt)
- [src/main/kotlin/net/bytedance/security/app/preprocess/Patch.kt](src/main/kotlin/net/bytedance/security/app/preprocess/Patch.kt)
- [src/main/kotlin/net/bytedance/security/app/preprocess/Reflection.kt](src/main/kotlin/net/bytedance/security/app/preprocess/Reflection.kt)
- [src/test/kotlin/test/SootHelper.kt](src/test/kotlin/test/SootHelper.kt)

</details>



The Static Analysis Preprocessing subsystem is responsible for transforming the Android application code into a suitable form for static taint analysis. This critical phase builds the foundation for accurate analysis by constructing the call graph, resolving callbacks and reflection calls, and creating a comprehensive view of the application's structure.

For information about the subsequent pointer analysis phase, see [Pointer Analysis](#3.1). For information about how the APK is initially parsed, see [APK Processing](#2.1).

## Overview

Static Analysis Preprocessing bridges the gap between raw decompiled code and analyzable program representation. It transforms Jimple intermediate representation, constructs a call graph, resolves virtual method calls, handles reflection, patches callbacks, and gathers references to methods, fields, and constants that will be needed during the main analysis phase.

```mermaid
flowchart TD
    subgraph "Input"
        APK[Android APK] --> DecompiledCode[Decompiled Code]
        RuleDefinitions[Rule Definitions]
    end
    
    subgraph "Static Analysis Preprocessing"
        DecompiledCode --> JimpleSSA["Jimple SSA Transformation"]
        JimpleSSA --> CallbackResolution["Callback Resolution"]
        CallbackResolution --> ReflectionResolution["Reflection Resolution"]
        ReflectionResolution --> MethodFieldCache["Method/Field Cache Construction"]
        MethodFieldCache --> CallGraphConstruction["Call Graph Construction"]
    end
    
    subgraph "Output"
        CallGraphConstruction --> AnalysisContext["PreAnalyzeContext"]
        AnalysisContext --> PointerAnalysis["Pointer Analysis"]
    end
    
    RuleDefinitions --> |Used by| JimpleSSA
    RuleDefinitions --> |Used by| MethodFieldCache
```

Sources: [src/main/kotlin/net/bytedance/security/app/PreAnalyzeContext.kt:17-209](), [src/main/kotlin/net/bytedance/security/app/preprocess/AnalyzePreProcessor.kt:17-161]()

## Key Components

### PreAnalyzeContext

The `PreAnalyzeContext` class serves as the central data structure that holds all the information gathered during the preprocessing phase. It contains:

- **Method references**: Tracks caller-callee relationships
- **Field references**: Maps fields to their load/store locations
- **Constant string patterns**: Maps string patterns from rules to locations in code
- **Instance creation references**: Tracks object instantiations
- **Call graph**: Represents the application's complete call hierarchy

```mermaid
classDiagram
    class PreAnalyzeContext {
        +methodDirectRefs: Map<SootMethod, Set<CallSite>>
        +loadFieldRefs: Map<SootField, Set<CallSite>>
        +storeFieldRefs: Map<SootField, Set<CallSite>>
        +constStringPatternMap: Map<String, Set<CallSite>>
        +newInstanceRefs: Map<SootClass, Set<CallSite>>
        +callGraph: CallGraph
        +createContext(rules, callBackEnhance)
        +buildCustomClassCallGraph(rules)
        +findInvokeCallSite(method)
        +findConstStringPatternCallSite(pattern)
        +findInstantCallSite(className)
        +findFieldCallSite(field)
    }
    
    class CallGraph {
        +heirReverseCallGraph: Map
        +directCallGraph: Map
        +heirCallGraph: Map
        +directReverseCallGraph: Map
        +getTopMethods()
    }
    
    class CallSite {
        +caller: SootMethod
        +stmt: Stmt
    }
    
    PreAnalyzeContext o-- CallGraph
    PreAnalyzeContext ..> CallSite
```

Sources: [src/main/kotlin/net/bytedance/security/app/PreAnalyzeContext.kt:39-208]()

### AnalyzePreProcessor

The `AnalyzePreProcessor` orchestrates the preprocessing steps. It uses a visitor pattern to process methods and classes with multiple visitors, each handling a specific aspect of preprocessing:

```mermaid
flowchart TD
    subgraph "AnalyzePreProcessor"
        Init["Initialize Visitors"] --> PClass["Process Classes"]
        PClass --> PMethods["Process Methods"]
        PMethods --> Collect["Collect Results"]
        
        subgraph "Method Visitors"
            SSA["MethodSSAVisitor"]
            Callback["MethodCallbackVisitor"]
            Cache["MethodFieldConstCacheVisitor"]
            Counter["MethodCounter"]
        end
        
        subgraph "Class Visitors"
            ClassCounter["ClassCounter"]
        end
    end
    
    PMethods --> SSA
    PMethods --> Callback
    PMethods --> Cache
    PMethods --> Counter
    PClass --> ClassCounter
```

Sources: [src/main/kotlin/net/bytedance/security/app/preprocess/AnalyzePreProcessor.kt:30-160]()

## Preprocessing Steps

### 1. Jimple SSA Transformation

The first step converts the Jimple intermediate representation of methods into Static Single Assignment (SSA) form, which simplifies subsequent analysis.

Sources: [src/main/kotlin/net/bytedance/security/app/preprocess/AnalyzePreProcessor.kt:121-122]()

### 2. Callback Resolution and Enhancement

Android applications rely heavily on callbacks. The preprocessor identifies and patches callback handlers, ensuring they are properly connected in the call graph.

#### 2.1 Standard Callbacks

Standard callbacks from Android components (like `Activity.onCreate()`, `Fragment.onCreateView()`) are automatically identified and included in the analysis.

#### 2.2 Custom Callback Enhancement

For custom callbacks, particularly in inner classes implementing interfaces, the preprocessor can insert virtual calls to ensure that callback methods are analyzed.

```mermaid
flowchart TD
    Constructor["Constructor Call<br>(e.g., Handler())"] --> |"If in callback config"| CallbackMethods["Insert calls to callback methods<br>(e.g., handleMessage())"]
    Constructor --> |"If callBackEnhance=true<br>and inner class"| InterfaceMethods["Insert calls to interface methods<br>implemented by inner class"]
```

Sources: [src/main/kotlin/net/bytedance/security/app/preprocess/MethodPatch.kt:28-203]()

### 3. Reflection Resolution

Reflection is a major challenge for static analysis. The preprocessor resolves reflective calls by:

1. Identifying reflection patterns (`Class.forName()`, `getMethod()`, `invoke()`)
2. Determining the actual classes and methods being accessed
3. Inserting direct calls to those methods

```mermaid
flowchart TD
    ForName["Class.forName(className)"] --> GetMethod["getMethod(methodName)"]
    GetClass["object.getClass()"] --> GetMethod
    GetMethod --> InvokeMethod["method.invoke(obj, args)"]
    InvokeMethod --> |"Transformed to"| DirectCall["direct method call"]
```

Sources: [src/main/kotlin/net/bytedance/security/app/preprocess/Reflection.kt:28-623]()

### 4. Special Case Patching

Additional patching is done for:

- Static initializers (`<clinit>`) to ensure they are called
- WebView instances from `findViewById()` calls
- Other Android-specific patterns

Sources: [src/main/kotlin/net/bytedance/security/app/preprocess/Patch.kt:30-112]()

### 5. Method and Field Cache Construction

The preprocessor builds caches of method calls, field accesses, and constant strings to speed up the taint analysis:

- Method direct references: maps methods to call sites
- Field load/store references: maps fields to access sites
- Constant string patterns: identifies strings that match rule patterns
- New instance references: tracks object creation sites

Sources: [src/main/kotlin/net/bytedance/security/app/PreAnalyzeContext.kt:46-67]()

### 6. Call Graph Construction

Finally, a comprehensive call graph is built, representing both direct and resolved (through class hierarchy analysis) method calls. This graph is crucial for the subsequent pointer analysis phase.

```mermaid
flowchart TD
    subgraph "Call Graph Construction"
        Direct["Direct Call Relationships"] --> CHA["Class Hierarchy Analysis"]
        CHA --> Complete["Complete Call Graph"]
    end
    
    subgraph "Graph Structure"
        Complete --> DirectGraph["directCallGraph<br>(caller → callee)"]
        Complete --> ReverseGraph["directReverseCallGraph<br>(callee → caller)"]
        Complete --> HeirGraph["heirCallGraph<br>(resolved caller → callee)"]
        Complete --> HeirReverseGraph["heirReverseCallGraph<br>(resolved callee → caller)"]
    end
```

### 7. Custom Entry Point Creation

For whole program analysis, custom entry points are created in a synthetic class to reach otherwise unreachable code:

```mermaid
flowchart TD
    TopMethods["Top Methods<br>(methods with no callers)"] --> CreateCustomEntries["Create custom entries<br>in PLUtils.CUSTOM_CLASS"]
    CreateCustomEntries --> MainEntry["Create main() method<br>that calls all entries"]
    MainEntry --> WholeProgramAnalysis["Enable whole program analysis"]
```

Sources: [src/main/kotlin/net/bytedance/security/app/PLUtils.kt:323-376]()

## Performance Considerations

The preprocessing phase is performance-critical, as it processes all classes and methods in the application. Several optimizations are employed:

### Parallelization

The `AnalyzePreProcessor` uses multiple threads to process methods in parallel, with the degree of parallelism configurable:

```
TaskQueue<SootMethod>("methodPreProcessor", parallelCount) { method, index -> 
    for (methodVisitor in methodsVisitor) {
        methodVisitor[index].visitMethod(method)
    }
}
```

Sources: [src/main/kotlin/net/bytedance/security/app/preprocess/AnalyzePreProcessor.kt:98-105]()

### Performance Monitoring

Long-running method processing is logged for debugging:

```
if (end - start > 10000) {
    Log.logWarn("${this.visitor} visit ${method.signature} cost ${end - start} ms")
}
```

Sources: [src/main/kotlin/net/bytedance/security/app/preprocess/MethodVisitorStatistics.kt:1-22]()

### Library Class Exclusion

Standard library classes are excluded from processing to improve performance:

```
if (isLibraryClass(cls.name)) {
    continue
}
```

Sources: [src/main/kotlin/net/bytedance/security/app/preprocess/AnalyzePreProcessor.kt:82-86]()

## Integration with Other Components

### Input from APK Processing

The Static Analysis Preprocessing phase takes as input:
- Decompiled Jimple code from the APK
- Component information and manifest data
- Rule definitions for taint analysis

### Output to Pointer Analysis

The main output is the `PreAnalyzeContext`, which contains:
- Complete call graph
- Method, field, and constant references
- Cached information for efficient taint analysis

This context is passed to the Pointer Analysis phase [#3.1] which then performs the actual taint flow analysis.

## Summary

The Static Analysis Preprocessing subsystem is a critical bridge between raw code extraction and sophisticated taint analysis in AppShark. It transforms code, builds the call graph, and resolves complex code patterns like callbacks and reflection that would otherwise hinder accurate analysis. The resulting `PreAnalyzeContext` provides a comprehensive view of the application structure, enabling effective and precise vulnerability detection in subsequent analysis phases.

---

# Page: Taint Analysis System

# Taint Analysis System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/main/kotlin/net/bytedance/security/app/AnalyzeStepByStep.kt](src/main/kotlin/net/bytedance/security/app/AnalyzeStepByStep.kt)
- [src/main/kotlin/net/bytedance/security/app/RuleData.kt](src/main/kotlin/net/bytedance/security/app/RuleData.kt)
- [src/main/kotlin/net/bytedance/security/app/ruleprocessor/SliceModeProcessor.kt](src/main/kotlin/net/bytedance/security/app/ruleprocessor/SliceModeProcessor.kt)
- [src/main/kotlin/net/bytedance/security/app/rules/Rules.kt](src/main/kotlin/net/bytedance/security/app/rules/Rules.kt)
- [src/main/kotlin/net/bytedance/security/app/taintflow/TwoStagePointerAnalyze.kt](src/main/kotlin/net/bytedance/security/app/taintflow/TwoStagePointerAnalyze.kt)
- [src/test/kotlin/net/bytedance/security/app/pathfinder/TaintFlowEdgeFinderTest.kt](src/test/kotlin/net/bytedance/security/app/pathfinder/TaintFlowEdgeFinderTest.kt)
- [src/test/kotlin/net/bytedance/security/app/preprocess/SootConcurrentErrorTest.kt](src/test/kotlin/net/bytedance/security/app/preprocess/SootConcurrentErrorTest.kt)
- [src/test/kotlin/net/bytedance/security/app/rules/RulesTest.kt](src/test/kotlin/net/bytedance/security/app/rules/RulesTest.kt)

</details>



## Introduction

The Taint Analysis System is the core vulnerability detection engine within AppShark. It tracks the flow of sensitive data (known as "taint") from source points (where sensitive data originates) to sink points (where the data could be misused). By identifying complete paths from sources to sinks, the system can detect potential security vulnerabilities like data leaks, code injection, and path traversal issues.

This page provides a comprehensive overview of the taint analysis mechanism in AppShark. For detailed information about specific sub-systems, see [Pointer Analysis](#3.1), [Taint Path Finding](#3.2), and [Sanitizer System](#3.3).

Sources: [src/main/kotlin/net/bytedance/security/app/taintflow/TwoStagePointerAnalyze.kt:33-886]()

## Architecture Overview

The Taint Analysis System employs a sophisticated architecture to perform static analysis on Android applications. It combines rule-based definition of security vulnerabilities with precise pointer and data flow analysis to identify potential issues.

```mermaid
flowchart TD
    subgraph "Rules Definition"
        Rules["Rules"] --> RuleFactory
        RuleFactory --> TaintFlowRule["TaintFlow Rules"]
        TaintFlowRule --> |defines| Sources["Source Definitions"]
        TaintFlowRule --> |defines| Sinks["Sink Definitions"]
        TaintFlowRule --> |defines| Sanitizers["Sanitizer Definitions"]
    end

    subgraph "Analysis Entry"
        AppConfig --> AnalyzeMode{Analysis Mode}
        AnalyzeMode -->|WholeProgram| WholeProcessAnalyze["WholeProcessAnalyzeWrapper"]
        AnalyzeMode -->|Slice| SliceAnalyze["SliceAnalyzeWrapper"]
        TaintFlowRule -->|used by| TaintAnalyzer
        WholeProcessAnalyze --> TwoStageAnalysis
        SliceAnalyze --> TwoStageAnalysis
    end

    subgraph "Two-Stage Analysis"
        TwoStageAnalysis["TwoStagePointerAnalyze"] --> Stage1["Stage 1: Initial Analysis"]
        Stage1 --> PointerFlowGraph["Pointer Flow Graph"]
        PointerFlowGraph --> Stage2["Stage 2: Fixed-point Refinement"]
        Stage2 --> AnalyzeContext["Analyze Context"]
    end

    subgraph "Path Finding"
        AnalyzeContext --> TaintPathFinder
        Sources --> |input to| TaintPathFinder
        Sinks --> |input to| TaintPathFinder
        TaintPathFinder --> Paths["Taint Paths"]
        Sanitizers --> |filters| Paths
        Paths --> Results["Vulnerability Reports"]
    end

    classDef primary fill:#f9f9f9,stroke:#333,stroke-width:1px;
    classDef secondary fill:#f9f9f9,stroke:#666,stroke-dasharray: 5 5;
    class TwoStageAnalysis,TaintPathFinder,Rules primary;
    class AnalyzeMode,PointerFlowGraph,Paths secondary;
```

Sources: [src/main/kotlin/net/bytedance/security/app/AnalyzeStepByStep.kt:182-201](), [src/main/kotlin/net/bytedance/security/app/rules/Rules.kt:30-131]()

## Taint Analysis Workflow

The taint analysis process in AppShark follows a structured workflow to identify potential vulnerabilities. This workflow combines rule processing, pointer analysis, and path finding to create a comprehensive analysis.

```mermaid
sequenceDiagram
    participant Rules as "Rules System"
    participant Pre as "PreAnalyzeContext"
    participant Analyzer as "TaintAnalyzer"
    participant TwoStage as "TwoStagePointerAnalyze"
    participant Path as "TaintPathFinder"
    participant Result as "OutputSecResults"

    Rules->>Pre: Create context with rules
    Pre->>Analyzer: Parse rules into analyzers
    Note over Pre,Analyzer: Creates TaintAnalyzer objects based on rule definitions
    
    alt Whole Program Mode
        Pre->>TwoStage: Perform whole-program analysis
    else Slice Mode
        Pre->>TwoStage: Perform slice-based analysis
    end
    
    TwoStage->>TwoStage: Stage 1: Initial pointer analysis
    TwoStage->>TwoStage: Stage 2: Fixed-point refinement
    Note over TwoStage: Builds pointer flow graph and tracks taint propagation
    
    TwoStage->>Path: Identify paths from sources to sinks
    Path->>Result: Generate vulnerability reports
    Result->>Result: Process and deduplicate results
```

Sources: [src/main/kotlin/net/bytedance/security/app/AnalyzeStepByStep.kt:52-201]()

## Rule-Based Taint Definition

AppShark uses a rule-based system to define what constitutes a vulnerability. Rules specify source points (where sensitive data originates), sink points (where vulnerabilities may occur if tainted data reaches them), and sanitizers (which can cleanse tainted data).

### Rule Structure

Rules in AppShark are defined in JSON format and loaded at runtime. Each rule specifies:

- Sources: Methods, fields, or other elements that introduce sensitive data
- Sinks: Methods or operations that could lead to vulnerabilities if they receive tainted data
- Sanitizers: Methods that cleanse or validate tainted data
- Analysis mode: How the analysis should be performed for this rule

```mermaid
classDiagram
    class Rule {
        +name: String
        +mode: String
        +desc: RuleDescription
    }

    class TaintFlowRule {
        +source: SourceBody
        +sink: Map<String, SinkBody>
        +sanitizer: Map<String, Map>
    }

    class SourceBody {
        +Return: List<String>
        +Field: List<String>
        +Param: Map<String, List<String>>
        +ConstString: List<String>
        +NewInstance: List<String>
    }

    class SinkBody {
        +TaintCheck: List<String>
        +NotTaint: List<String>
        +LibraryOnly: Boolean
    }

    Rule <|-- TaintFlowRule
    TaintFlowRule *-- SourceBody
    TaintFlowRule *-- SinkBody
```

Sources: [src/main/kotlin/net/bytedance/security/app/RuleData.kt:35-301](), [src/main/kotlin/net/bytedance/security/app/rules/Rules.kt:30-131]()

## Two-Stage Pointer Analysis

The core of the taint analysis system is the `TwoStagePointerAnalyze` class, which performs a sophisticated two-stage pointer analysis to track how data flows through the application:

1. First Stage: Initial pointer analysis that establishes basic relationships between variables and objects
2. Second Stage: Fixed-point refinement that iteratively improves the precision of the analysis

This approach balances analysis speed with precision, allowing AppShark to handle complex applications efficiently.

### Key Components

| Component | Purpose |
|-----------|---------|
| `TwoStagePointerAnalyze` | Main class that performs the two-stage pointer analysis |
| `AnalyzeContext` | Stores analysis state, including pointer relationships and taint flow |
| `PointerFactory` | Creates pointer objects representing program variables and fields |
| `IPointerFlowRule` | Defines how pointer information propagates |
| `IVariableFlowRule` | Defines how taint propagates between variables |

Sources: [src/main/kotlin/net/bytedance/security/app/taintflow/TwoStagePointerAnalyze.kt:33-74]()

### Pointer Flow Graph

The pointer analysis builds a pointer flow graph (PFG) that represents how data can flow between different program elements:

```mermaid
flowchart LR
    subgraph "Program Elements"
        Local["Local Variables"] -->|points to| Objects
        Fields["Object Fields"] -->|points to| Objects
        Static["Static Fields"] -->|points to| Objects
        Objects -->|has fields| Fields
    end
    
    subgraph "Pointer Analysis"
        PFG["Pointer Flow Graph"]
        PFG -->|tracks flows between| Local
        PFG -->|tracks flows between| Fields
        PFG -->|tracks flows between| Static
        AnalysisContext["Analyze Context"] -->|maintains| PFG
    end
    
    subgraph "Analysis Modes"
        WholeProg["Whole Program Analysis"]
        Slice["Slice-based Analysis"]
        WholeProg -->|uses| PFG
        Slice -->|uses| PFG
    end
```

Sources: [src/main/kotlin/net/bytedance/security/app/taintflow/TwoStagePointerAnalyze.kt:75-111]()

## Analysis Modes

AppShark supports different analysis modes to balance precision, coverage, and performance:

### Whole Program Analysis

In Whole Program Analysis mode, AppShark analyzes the entire application from predefined entry points (such as exported components). This provides comprehensive coverage but may be resource-intensive for large applications.

### Slice-Based Analysis

Slice-Based Analysis mode focuses only on code paths that could potentially connect sources to sinks. This approach is more efficient but may miss complex flows.

```mermaid
flowchart TD
    subgraph "Analysis Mode Selection"
        Config["Configuration"] --> Mode{Analysis Mode}
        Mode -->|doWholeProcessMode=true| Whole["WholeProcessAnalyzeWrapper"]
        Mode -->|doWholeProcessMode=false| Slice["SliceAnalyzeWrapper"]
    end

    subgraph "Whole Program Analysis"
        Whole --> EntryPoints["Predefined Entry Points"]
        EntryPoints --> |analyze| FullApp["Full Application Analysis"] 
        FullApp --> AllPaths["All Possible Paths"]
    end

    subgraph "Slice-Based Analysis"
        Slice --> Sources["Source Points"]
        Slice --> Sinks["Sink Points"]
        Sources --> |find connecting paths| Slices["Code Slices"]
        Sinks --> |find connecting paths| Slices
        Slices --> |analyze| RelevantPaths["Relevant Paths Only"]
    end
```

Sources: [src/main/kotlin/net/bytedance/security/app/AnalyzeStepByStep.kt:183-201](), [src/main/kotlin/net/bytedance/security/app/ruleprocessor/SliceModeProcessor.kt:30-106]()

## Creating TaintAnalyzer Instances

The TaintAnalyzer is the core class that orchestrates the taint analysis process. It's created based on the rules defined in the configuration and is responsible for tracking how taint propagates through the application.

For Slice Mode analysis, TaintAnalyzer instances are created by:
1. Collecting source and sink pointers from the rule definition
2. Finding potential paths between sources and sinks using call graph information
3. Creating a TaintAnalyzer instance for each potential path

```mermaid
flowchart TD
    subgraph "TaintAnalyzer Creation Process"
        Rule["TaintFlowRule"] --> |processed by| TaintRuleCollector["TaintRuleSourceSinkCollector"]
        TaintRuleCollector --> |extracts| Sources["Source Pointers"]
        TaintRuleCollector --> |extracts| Sinks["Sink Pointers"]
        
        Sources --> |for each source| PathFind["Path Finding"]
        Sinks --> |for each sink| PathFind
        PathFind --> |uses| CallGraph["Call Graph"]
        
        PathFind --> |if path exists| AnalyzerCreate["Create TaintAnalyzer"]
        AnalyzerCreate --> |configures| Analyzer["TaintAnalyzer Instance"]
        
        Analyzer --> |performs| TwoStage["Two-Stage Analysis"]
    end
```

Sources: [src/main/kotlin/net/bytedance/security/app/ruleprocessor/SliceModeProcessor.kt:51-106]()

## Taint Propagation

The taint analysis system tracks how tainted data propagates through the application. This involves tracking direct assignments, method calls, field accesses, and other operations that can transfer data.

### Key Taint Propagation Mechanisms

1. **Local Variable Assignment**: When tainted data is assigned to another variable
2. **Method Parameter Passing**: When tainted data is passed as a parameter to a method
3. **Method Return Values**: When methods return tainted data
4. **Field Access**: When tainted data is stored in or retrieved from object fields
5. **Array Operations**: When tainted data is stored in or retrieved from arrays

```mermaid
flowchart LR
    subgraph "Taint Propagation"
        Source["Source"] -->|taints| Var1["Variable 1"]
        Var1 -->|assignment| Var2["Variable 2"]
        Var1 -->|parameter| Method["Method Call"]
        Method -->|return| Var3["Variable 3"]
        Var2 -->|field write| Field["Object Field"]
        Field -->|field read| Var4["Variable 4"]
        Var4 -->|reaches| Sink["Sink"]
    end
```

Sources: [src/main/kotlin/net/bytedance/security/app/taintflow/TwoStagePointerAnalyze.kt:113-442]()

## Handling Method Calls

Method calls are a crucial part of taint analysis, as they can propagate taint between different parts of the application. The `TwoStagePointerAnalyze` class handles both static and instance method calls differently.

### Static Method Calls

For static method calls, the analysis:
1. Checks if the method should be analyzed or skipped based on rules
2. Transfers parameter values from caller to callee
3. Analyzes the method body or applies predefined taint rules
4. Returns taint information to the caller

### Instance Method Calls

For instance method calls, the analysis:
1. Determines the actual runtime type of the object (receiver)
2. Resolves the correct method implementation based on the object type
3. Transfers the receiver object and parameters
4. Analyzes the method or applies taint rules
5. Returns taint information to the caller

```mermaid
flowchart TD
    subgraph "Method Call Processing"
        MethodCall{Method Call Type}
        MethodCall -->|Static| StaticProcess["Process Static Method"]
        MethodCall -->|Instance| InstanceProcess["Process Instance Method"]
        
        subgraph "Static Method Processing"
            StaticProcess --> StaticCheck{Check Method Mode}
            StaticCheck -->|Skip| StaticEnd["End"]
            StaticCheck -->|Analyze| StaticTransfer["Transfer Parameters"]
            StaticTransfer --> StaticAnalyze["Analyze Method"]
            StaticAnalyze --> StaticReturn["Transfer Return Value"]
        end
        
        subgraph "Instance Method Processing"
            InstanceProcess --> InstanceObj["Determine Object Type"]
            InstanceObj --> InstanceDispatch["Dispatch to Correct Method"]
            InstanceDispatch --> InstanceCheck{Check Method Mode}
            InstanceCheck -->|Skip| InstanceEnd["End"]
            InstanceCheck -->|Analyze| InstanceTransfer["Transfer This Pointer and Parameters"]
            InstanceTransfer --> InstanceAnalyze["Analyze Method"]
            InstanceAnalyze --> InstanceReturn["Transfer Return Value"]
        end
    end
```

Sources: [src/main/kotlin/net/bytedance/security/app/taintflow/TwoStagePointerAnalyze.kt:297-341](), [src/main/kotlin/net/bytedance/security/app/taintflow/TwoStagePointerAnalyze.kt:353-424]()

## Fixed-Point Algorithm for Refinement

The second stage of the pointer analysis uses a fixed-point algorithm to refine the pointer and taint information. This iterative process continues until no new information is discovered.

```mermaid
flowchart TD
    subgraph "Fixed-Point Algorithm"
        Start["Start Second Stage"] --> CheckFixed{Is Fixed Point Reached?}
        CheckFixed -->|Yes| End["End Analysis"]
        CheckFixed -->|No| Process["Process New Relationships"]
        Process --> InstanceInvoke["Analyze Instance Invocations"]
        Process --> FieldAccess["Analyze Field Accesses"]
        InstanceInvoke --> Update["Update Pointer Relationships"]
        FieldAccess --> Update
        Update --> CheckFixed
    end
```

Sources: [src/main/kotlin/net/bytedance/security/app/taintflow/TwoStagePointerAnalyze.kt:674-795]()

## Handling Complex Analysis Cases

The taint analysis system includes several mechanisms to handle complex analysis situations:

### Method Analysis Modes

Methods can be analyzed in different modes:
- **Normal Mode**: Full analysis of the method body
- **Obscure Mode**: Use predefined taint rules instead of analyzing the body
- **Skip Mode**: Ignore the method (no taint propagation)

### Context Sensitivity

The analysis maintains context-sensitive information about method calls, allowing it to distinguish between different call sites for the same method.

### Object Sensitivity

The analysis accounts for different object instances when analyzing instance methods, providing object-sensitive results.

```mermaid
stateDiagram-v2
    [*] --> AnalyzeMethod
    AnalyzeMethod --> CheckMode: Determine analysis mode
    
    CheckMode --> SkipMethod: Skip Mode
    SkipMethod --> [*]
    
    CheckMode --> ObscureMethod: Obscure Mode
    ObscureMethod --> ApplyTaintRules: Apply predefined taint rules
    ApplyTaintRules --> [*]
    
    CheckMode --> FullAnalysis: Normal Mode
    FullAnalysis --> CheckDepth: Check trace depth
    CheckDepth --> ExceedDepth: Depth exceeded
    ExceedDepth --> ObscureMethod
    
    CheckDepth --> ProcessStmts: Depth OK
    ProcessStmts --> [*]
```

Sources: [src/main/kotlin/net/bytedance/security/app/taintflow/TwoStagePointerAnalyze.kt:568-617]()

## Integration with the Overall AppShark System

The Taint Analysis System integrates with other components of AppShark to provide a complete vulnerability detection solution:

1. **Rules System**: Defines what constitutes a vulnerability
2. **APK Processing**: Extracts code and metadata from Android applications
3. **Call Graph Construction**: Builds a call graph to determine code reachability
4. **Result Processing**: Formats and reports identified vulnerabilities

```mermaid
flowchart TB
    subgraph "AppShark System"
        APK["Android APK"] --> APKProcess["APK Processing"]
        Rules["Rule Definitions"] --> RuleProcess["Rule Processing"]
        
        APKProcess --> PreAnalysis["Pre-Analysis Context"]
        RuleProcess --> TaintAnalysis["Taint Analysis System"]
        
        PreAnalysis --> TaintAnalysis
        TaintAnalysis --> PathFinding["Path Finding"]
        PathFinding --> Results["Result Processing"]
        Results --> Reports["Vulnerability Reports"]
    end
```

Sources: [src/main/kotlin/net/bytedance/security/app/AnalyzeStepByStep.kt:38-130]()

## Conclusion

The Taint Analysis System is the core vulnerability detection mechanism in AppShark. Through its sophisticated two-stage pointer analysis, rule-based taint definition, and comprehensive path finding, it can accurately identify potential security vulnerabilities in Android applications.

The system balances precision and performance through various analysis modes and optimizations, allowing it to handle complex applications efficiently. By tracking the flow of sensitive data from sources to sinks, it provides actionable security insights for Android application developers and security researchers.

For more detailed information about specific aspects of the taint analysis system, refer to the child pages:
- [Pointer Analysis](#3.1) - Detailed explanation of the two-stage pointer analysis process
- [Taint Path Finding](#3.2) - How paths from sources to sinks are identified and visualized
- [Sanitizer System](#3.3) - How sanitizers work to filter out false positives

---

# Page: Pointer Analysis

# Pointer Analysis

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/main/kotlin/net/bytedance/security/app/ArgumentConfig.kt](src/main/kotlin/net/bytedance/security/app/ArgumentConfig.kt)
- [src/main/kotlin/net/bytedance/security/app/SliceAnalyzeWrapper.kt](src/main/kotlin/net/bytedance/security/app/SliceAnalyzeWrapper.kt)
- [src/main/kotlin/net/bytedance/security/app/WholeProcessAnalyzeWrapper.kt](src/main/kotlin/net/bytedance/security/app/WholeProcessAnalyzeWrapper.kt)
- [src/main/kotlin/net/bytedance/security/app/ruleprocessor/SliceModeProcessor.kt](src/main/kotlin/net/bytedance/security/app/ruleprocessor/SliceModeProcessor.kt)
- [src/main/kotlin/net/bytedance/security/app/taintflow/TwoStagePointerAnalyze.kt](src/main/kotlin/net/bytedance/security/app/taintflow/TwoStagePointerAnalyze.kt)
- [src/test/kotlin/net/bytedance/security/app/pathfinder/TaintFlowEdgeFinderTest.kt](src/test/kotlin/net/bytedance/security/app/pathfinder/TaintFlowEdgeFinderTest.kt)
- [src/test/kotlin/net/bytedance/security/app/preprocess/SootConcurrentErrorTest.kt](src/test/kotlin/net/bytedance/security/app/preprocess/SootConcurrentErrorTest.kt)

</details>



The Pointer Analysis subsystem is a fundamental component of AppShark's static taint analysis engine. It analyzes how references and data flow through an application by tracking points-to relationships between variables, objects, fields, and parameters. This analysis builds the foundation upon which taint tracking is performed to identify security vulnerabilities.

For information about the taint path finding that utilizes the results of pointer analysis, see [Taint Path Finding](#3.2). For details about how AppShark defines rules that guide this analysis, see [Rule Definition](#4).

## Two-Stage Pointer Analysis Overview

AppShark implements a two-stage pointer analysis algorithm designed to balance precision and performance. The primary implementation is found in the `TwoStagePointerAnalyze` class, which coordinates both phases of analysis.

```mermaid
flowchart TD
    subgraph "Phase 1: Initial Points-to Analysis"
        EntryMethod["Entry Method"] --> TraverseCallGraph["Traverse Call Graph"]
        TraverseCallGraph --> AnalyzeStmts["Analyze Statements"]
        AnalyzeStmts --> HandleAssignments["Handle Variable/Field Assignments"]
        AnalyzeStmts --> HandleMethodCalls["Handle Method Calls"]
        HandleMethodCalls --> TransferParams["Transfer Parameters"]
        HandleMethodCalls --> AnalyzeCallees["Analyze Callee Methods"]
        HandleAssignments --> BuildInitialPFG["Build Initial Pointer Flow Graph"]
        TransferParams --> BuildInitialPFG
        AnalyzeCallees --> BuildInitialPFG
    end

    subgraph "Phase 2: Fixed-Point Refinement"
        BuildInitialPFG --> CheckFixedPoint["Check Fixed Point"]
        CheckFixedPoint -->|"Not Reached"| RefinePointsTo["Refine Points-to Sets"]
        RefinePointsTo --> UpdatePointerFlowGraph["Update Pointer Flow Graph"]
        UpdatePointerFlowGraph --> HandleVirtualCalls["Handle Virtual Method Dispatch"]
        HandleVirtualCalls --> CheckFixedPoint
        CheckFixedPoint -->|"Reached"| FinalPointerFlowGraph["Final Pointer Flow Graph"]
    end

    FinalPointerFlowGraph --> TaintAnalysis["Taint Analysis"]
```

Sources: [src/main/kotlin/net/bytedance/security/app/taintflow/TwoStagePointerAnalyze.kt:67-111]()

## Key Data Structures

The pointer analysis system uses several key data structures to track the flow of data:

1. **Pointer Flow Graph**: Represents how data flows between pointers (variables, fields, parameters)
2. **Points-to Sets**: Maps each pointer to the set of objects it may point to
3. **Call Graph**: Tracks caller-callee relationships between methods
4. **Return Value Map**: Tracks the flow of return values from methods

```mermaid
classDiagram
    class TwoStagePointerAnalyze {
        +PointerFactory pt
        +AnalyzeContext ctx
        +doPointerAnalyze()
        -analyzeMethod()
        -secondStageAnalyze()
        -isReachedFixPoint()
    }

    class PointerFactory {
        +allocLocal()
        +allocObject()
        +allocObjectField()
        +allocStaticField()
    }

    class AnalyzeContext {
        +pointerFlowGraph
        +pointerToObjectSet
        +variableFlowGraph
        +rm
        +addPtrEdge()
        +addObjToPTS()
        +getPointToSet()
    }

    class PLPointer {
        <<interface>>
        +signature()
        +ptrType
    }

    class PLLocalPointer {
        +method
        +name
    }

    class PLObject {
        +classType
        +allocSite
    }

    class PLPtrObjectField {
        +object
        +field
    }

    TwoStagePointerAnalyze --> AnalyzeContext : uses
    TwoStagePointerAnalyze --> PointerFactory : uses
    PointerFactory --> PLPointer : creates
    PLPointer <|-- PLLocalPointer
    PLPointer <|-- PLPtrObjectField
    AnalyzeContext --> PLPointer : tracks
    AnalyzeContext --> PLObject : tracks
    PLPtrObjectField --> PLObject : references
```

Sources: [src/main/kotlin/net/bytedance/security/app/taintflow/TwoStagePointerAnalyze.kt:33-66](), [src/main/kotlin/net/bytedance/security/app/taintflow/TwoStagePointerAnalyze.kt:424-508]()

## Phase 1: Initial Points-to Analysis

The first phase analyzes methods starting from the entry points to establish basic pointer relationships:

1. **Method Analysis**: Processes each method statement by statement
2. **Statement Handling**: Different types of statements are processed differently:
   - Assignments: Tracks flow between variables, fields, arrays
   - Method Calls: Analyzes parameter passing and return values
   - Object Creation: Tracks object allocation sites

The key method responsible for this phase is `analyzeMethod()`, which recursively analyzes methods starting from the entry points.

Sources: [src/main/kotlin/net/bytedance/security/app/taintflow/TwoStagePointerAnalyze.kt:121-141](), [src/main/kotlin/net/bytedance/security/app/taintflow/TwoStagePointerAnalyze.kt:144-293]()

## Statement Analysis Process

Different types of statements are handled through specialized processing:

| Statement Type | Handler | Purpose |
|---------------|----------|---------|
| Method Invocation | `staticInvoke()`, `instanceInvoke()` | Analyzes method calls, resolves targets, transfers parameters |
| Assignment | Various handlers based on LHS/RHS | Tracks data flow between variables, fields, arrays |
| Return | `stmtReturn()` | Tracks return values from methods |
| Identity | `identityStmt()` | Handles parameter passing into methods |

The system has specialized handling for different types of assignments:
- Variable to variable: `a = b`
- Field to variable: `a = b.field`
- Variable to field: `a.field = b`
- Constant to variable: `a = "constant"`
- Array access: `a = arr[i]` or `arr[i] = a`

Sources: [src/main/kotlin/net/bytedance/security/app/taintflow/TwoStagePointerAnalyze.kt:297-341](), [src/main/kotlin/net/bytedance/security/app/taintflow/TwoStagePointerAnalyze.kt:353-425]()

## Method Call Resolution

Method calls are a critical part of the analysis as they determine how data flows across method boundaries:

```mermaid
flowchart TD
    MethodCall[Method Call] --> |Static Call| StaticInvoke["staticInvoke()"]
    MethodCall --> |Instance Call| InstanceInvoke["instanceInvoke()"]
    
    InstanceInvoke --> GetBase["Get Base Object"]
    GetBase --> GetReceivingObjects["Get Receiving Objects"]
    GetReceivingObjects --> DispatchCall["dispatchInstanceCall()"]
    DispatchCall --> ResolveTarget["Resolve Target Method"]
    
    StaticInvoke --> TransferParams["transferParams()"]
    ResolveTarget --> TransferParams
    
    TransferParams --> AnalyzeCallee["analyzeMethod()"]
    AnalyzeCallee --> AddToCallGraph["Add to Call Graph"]
    
    subgraph "Method Analysis Mode"
        AnalyzeMode{Analysis Mode}
        AnalyzeMode -->|Normal| RecursiveAnalyze["Recursive Analysis"]
        AnalyzeMode -->|Obscure| PatchMethod["patchMethod()"]
    end
    
    AnalyzeCallee --> AnalyzeMode
```

Sources: [src/main/kotlin/net/bytedance/security/app/taintflow/TwoStagePointerAnalyze.kt:297-341](), [src/main/kotlin/net/bytedance/security/app/taintflow/TwoStagePointerAnalyze.kt:353-425](), [src/main/kotlin/net/bytedance/security/app/taintflow/TwoStagePointerAnalyze.kt:532-555]()

## Phase 2: Fixed-Point Refinement

The second phase iteratively refines the pointer analysis results until a fixed point is reached:

1. **Fixed-Point Algorithm**: Iteratively processes statements that might be affected by newly discovered points-to relationships
2. **Virtual Method Resolution**: Refines method call targets based on concrete object types
3. **Termination**: Continues until no new pointer relationships are discovered

This phase is implemented in the `secondStageAnalyze()` method, which uses the `isReachedFixPoint()` method to determine when to stop the iteration.

Sources: [src/main/kotlin/net/bytedance/security/app/taintflow/TwoStagePointerAnalyze.kt:674-698](), [src/main/kotlin/net/bytedance/security/app/taintflow/TwoStagePointerAnalyze.kt:763-795]()

## Analysis Modes

AppShark supports two main analysis modes that use the pointer analysis system:

1. **Whole Program Analysis**: Analyzes the entire application from a single entry point
2. **Slice-Based Analysis**: Analyzes only the portions of code that may involve flows between specific sources and sinks

```mermaid
flowchart LR
    subgraph "Analysis Mode Selection"
        Config[Configuration] --> Mode{Analysis Mode}
        Mode -->|Whole Program| WholeProgram["WholeProcessAnalyzeWrapper"]
        Mode -->|Slice Based| SliceMode["SliceAnalyzeWrapper"]
    end
    
    subgraph "Whole Program Analysis"
        WholeProgram --> SingleEntry["Single Entry Point"]
        SingleEntry --> GlobalAnalysis["Global TwoStagePointerAnalyze"]
        GlobalAnalysis --> AllTaintAnalyzers["All TaintAnalyzers"]
    end
    
    subgraph "Slice-Based Analysis"
        SliceMode --> SourceSinkPairs["Source-Sink Pairs"]
        SourceSinkPairs --> MultipleEntries["Multiple Entry Points"]
        MultipleEntries --> SliceAnalysis["Per-Slice TwoStagePointerAnalyze"]
        SliceAnalysis --> SourceSinkAnalyzers["Source-Sink TaintAnalyzers"]
    end
```

Sources: [src/main/kotlin/net/bytedance/security/app/WholeProcessAnalyzeWrapper.kt:30-67](), [src/main/kotlin/net/bytedance/security/app/SliceAnalyzeWrapper.kt:39-111](), [src/main/kotlin/net/bytedance/security/app/ruleprocessor/SliceModeProcessor.kt:37-106]()

## Performance Considerations

The pointer analysis system includes several optimizations to manage performance:

1. **Time Limits**: Configurable time limits prevent analysis from running too long
2. **Method Analysis Modes**: Different methods can be analyzed with different levels of precision
3. **Selective Analysis**: Option to skip analyzing methods not related to sources and sinks
4. **Parallelization**: Multiple analyses can run in parallel for different slices

```
val analyzeTimeInSeconds = getConfig().maxPointerAnalyzeTime * 1000.toLong() / 2
```

Sources: [src/main/kotlin/net/bytedance/security/app/WholeProcessAnalyzeWrapper.kt:36](), [src/main/kotlin/net/bytedance/security/app/ArgumentConfig.kt:32](), [src/main/kotlin/net/bytedance/security/app/taintflow/TwoStagePointerAnalyze.kt:75-78]()

## Method Analysis Modes

The system supports different analysis modes for methods:

| Mode | Description |
|------|-------------|
| Normal | Fully analyzes the method |
| Obscure | Uses summary-based analysis with pre-defined rules |
| Skip | Skips analysis of the method entirely |

The `methodAnalyzeMode` parameter in `TwoStagePointerAnalyze` determines how methods are analyzed:

```kotlin
val methodAnalyzeMode = if (getConfig().skipAnalyzeNonRelatedMethods) {
    PruneMethodAnalyzeMode.fromTaintAnalyzers(analyzers, maxDepth, ctx)
} else {
    DefaultMethodAnalyzeMode
}
```

Sources: [src/main/kotlin/net/bytedance/security/app/WholeProcessAnalyzeWrapper.kt:38-41](), [src/main/kotlin/net/bytedance/security/app/SliceAnalyzeWrapper.kt:79-82](), [src/main/kotlin/net/bytedance/security/app/taintflow/TwoStagePointerAnalyze.kt:306-312]()

## Integration with Taint Analysis

The results of pointer analysis are used by the taint analysis system to track the flow of sensitive data:

```mermaid
flowchart TD
    subgraph "Pointer Analysis"
        TwoStagePointerAnalyze --> AnalyzeContext
    end
    
    subgraph "Taint Analysis"
        AnalyzeContext --> TaintPathFinder
        TaintRules[Taint Rules] --> TaintPathFinder
        SourcePointers[Source Pointers] --> TaintPathFinder
        SinkPointers[Sink Pointers] --> TaintPathFinder
        TaintPathFinder --> TaintPaths[Taint Paths]
    end
    
    subgraph "Path Processing"
        TaintPaths --> PathFormatter[Path Formatter]
        PathFormatter --> VulnerabilityReport[Vulnerability Report]
    end
```

The `TaintPathFinder` uses the pointer flow graph and variable flow graph produced by the pointer analysis to find paths from sources to sinks.

Sources: [src/main/kotlin/net/bytedance/security/app/WholeProcessAnalyzeWrapper.kt:53-59](), [src/main/kotlin/net/bytedance/security/app/SliceAnalyzeWrapper.kt:96-98]()

## Configuration Options

Several configuration options affect the behavior of the pointer analysis:

| Option | Description | Default |
|--------|-------------|---------|
| maxPointerAnalyzeTime | Maximum time in seconds for pointer analysis | 600 |
| doWholeProcessMode | Whether to analyze the entire program | false |
| skipAnalyzeNonRelatedMethods | Skip methods not related to sources/sinks | false |
| maxPathLength | Maximum length of taint paths | 32 |
| maxPointerAnalyzeThread | Maximum threads for parallel analysis | 2 |

These options can be configured in the `config.json5` file:

Sources: [src/main/kotlin/net/bytedance/security/app/ArgumentConfig.kt:24-68]()

## Error Handling and Resource Management

The pointer analysis system includes mechanisms to handle errors and manage resources:

1. **Out of Memory Handling**: Special handlers for out-of-memory conditions
2. **Time Limits**: Analysis can be terminated after a configured time limit
3. **Coroutine Management**: Uses Kotlin coroutines for concurrent analysis

Sources: [src/main/kotlin/net/bytedance/security/app/taintflow/TwoStagePointerAnalyze.kt:87-93](), [src/main/kotlin/net/bytedance/security/app/taintflow/TwoStagePointerAnalyze.kt:99-108](), [src/test/kotlin/net/bytedance/security/app/preprocess/SootConcurrentErrorTest.kt:107-133]()

## Conclusion

The pointer analysis system is a critical component of AppShark's taint analysis engine. It provides the foundation for tracking data flow through the application, which is essential for identifying security vulnerabilities. The two-stage approach balances precision and performance, while the configurable options allow adapting the analysis to different applications and resource constraints.

---

# Page: Taint Path Finding

# Taint Path Finding

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/main/kotlin/net/bytedance/security/app/Log.kt](src/main/kotlin/net/bytedance/security/app/Log.kt)
- [src/main/kotlin/net/bytedance/security/app/pathfinder/TaintFlowEdgeFinder.kt](src/main/kotlin/net/bytedance/security/app/pathfinder/TaintFlowEdgeFinder.kt)
- [src/main/kotlin/net/bytedance/security/app/pathfinder/TaintPathFinder.kt](src/main/kotlin/net/bytedance/security/app/pathfinder/TaintPathFinder.kt)
- [src/main/kotlin/net/bytedance/security/app/ui/TaintPathModeHtmlWriter.kt](src/main/kotlin/net/bytedance/security/app/ui/TaintPathModeHtmlWriter.kt)
- [src/main/kotlin/net/bytedance/security/app/util/Profiler.kt](src/main/kotlin/net/bytedance/security/app/util/Profiler.kt)
- [src/main/kotlin/net/bytedance/security/app/util/TaskQueue.kt](src/main/kotlin/net/bytedance/security/app/util/TaskQueue.kt)
- [src/test/kotlin/net/bytedance/security/app/pathfinder/TaintPathFinderTest.kt](src/test/kotlin/net/bytedance/security/app/pathfinder/TaintPathFinderTest.kt)
- [src/test/kotlin/net/bytedance/security/app/util/TaskQueueTest.kt](src/test/kotlin/net/bytedance/security/app/util/TaskQueueTest.kt)

</details>



This page documents the taint path finding system in AppShark, which is responsible for identifying data flow paths from sources to sinks after pointer analysis is complete. For information about the pointer analysis that precedes path finding, see [Pointer Analysis](#3.1).

## Overview

The Taint Path Finder is a critical component that connects the pointer analysis results with the final vulnerability reports. It searches for paths through which sensitive data (from sources) can reach potentially dangerous operations (sinks), considering any sanitizers that might cleanse the data along the way.

```mermaid
flowchart TD
    A["PointerAnalysisResults"] --> B["TaintPathFinder"]
    C["Rule Definition"] --> B
    D["Source Pointers"] --> B
    E["Sink Pointers"] --> B
    F["Sanitizer Rules"] --> B
    B --> G["Path Search (BFS)"]
    G --> H["Path Results"]
    H --> I["Path Visualization"]
    I --> J["Vulnerability Reports"]
    
    class A,C,D,E,F input
    class J output
```

Sources: [src/main/kotlin/net/bytedance/security/app/pathfinder/TaintPathFinder.kt:50-56]()

## Path Finding Process

The taint path finding process involves several steps:

1. Determining which path finding mode to use based on rule type
2. Collecting tainted pointers
3. Searching for paths between sources and sinks
4. Filtering results through sanitizers
5. Generating reports with code context

```mermaid
sequenceDiagram
    participant TP as "TaintPathFinder"
    participant AC as "AnalyzeContext"
    participant SF as "SanitizerFactory"
    participant BFS as "BFS Search"
    participant TR as "TaintPathModeHtmlWriter"
    
    TP->>TP: findPath()
    alt is ConstStringMode or ConstNumberMode
        TP->>TP: findConstPath()
    else
        TP->>TP: findTaintPath()
    end
    
    TP->>AC: collectPropagation(sourcePtr)
    TP->>AC: collectReversePropagation(sinkPtr)
    
    TP->>SF: createSanitizers(rule)
    SF-->>TP: sanitizers
    
    TP->>BFS: bfsSearch(sourcePtr, sinkPtrSet, graph, maxPathLength)
    BFS-->>TP: path or null
    
    alt path found
        TP->>TR: generate path report
        TR-->>TP: HTML report
    end
```

Sources: [src/main/kotlin/net/bytedance/security/app/pathfinder/TaintPathFinder.kt:57-65](), [src/main/kotlin/net/bytedance/security/app/pathfinder/TaintPathFinder.kt:218-223]()

## Path Finding Modes

AppShark supports two main modes for path finding:

### Regular Taint Path Finding

This mode is used for standard taint analysis rules. It searches for paths between source pointers (defined in the rule) and sink pointers, applying sanitizer rules to filter out false positives.

```kotlin
// Simplified process flow
calcPathFromSourceTaint(
    analyzer.sourcePtrSet,  // Source pointers
    analyzer.sinkPtrSet     // Sink pointers
)
```

Sources: [src/main/kotlin/net/bytedance/security/app/pathfinder/TaintPathFinder.kt:218-223]()

### Constant String/Number Analysis

This specialized mode is used for `ConstStringModeRule` and `ConstNumberModeRule`. It finds paths from constant strings or numbers in the code to sink points, allowing detection of hardcoded sensitive values (like API keys, passwords).

```kotlin
// Process in const string mode
for (constStr in strSet) {
    findConstStringPath(constStr, analyzer.sinkPtrSet)
}
```

Sources: [src/main/kotlin/net/bytedance/security/app/pathfinder/TaintPathFinder.kt:69-75](), [src/main/kotlin/net/bytedance/security/app/pathfinder/TaintPathFinder.kt:107-115]()

## Path Search Algorithm

The core of path finding is the breadth-first search (BFS) algorithm, which finds the shortest path from a source pointer to any of the possible sink pointers. 

```mermaid
flowchart TD
    A["Begin BFS with sourcePointer"] --> B["Add source to queue and visited set"]
    B --> C["While queue is not empty"]
    C --> D["Get next pointer from queue"]
    D --> E{"Is pointer in destinations?"}
    E -->|"Yes"| F["Found path: reconstruct from parents map"]
    E -->|"No"| G{"Path length > maxPath?"}
    G -->|"Yes"| H["Path too long: break"]
    G -->|"No"| I["Get all pointers that can be reached"]
    I --> J["For each unvisited reachable pointer"]
    J --> K["Add to queue with depth+1"]
    K --> L["Mark as visited and record parent"]
    L --> C
    F --> M["Reverse reconstructed path"]
    M --> N["Return path if not too long"]
```

Sources: [src/main/kotlin/net/bytedance/security/app/pathfinder/TaintPathFinder.kt:320-383]()

The BFS algorithm:
1. Maintains a queue of pointers to explore
2. Keeps track of visited pointers to avoid cycles
3. Records parent pointers to reconstruct the path
4. Limits path length to avoid excessive resource usage
5. Returns the shortest path from source to sink, if found

## Taint Edge Finding

Once a path of pointers is found, the system identifies the actual code statements (edges) that connect these pointers. This is handled by the `TaintFlowEdgeFinder` which can identify various types of connections:

1. **Local to Local** - Variable assignments within the same method
2. **Local to Field** - Field writes
3. **Field to Local** - Field reads
4. **Local to Parameter** - Method calls with arguments
5. **Local to Return** - Method return values
6. **Method chaining** - Tracking flow through method calls

```mermaid
graph TD
    subgraph "Edge Types"
        A["Local to Local
        r2 = r1 + r3"]
        B["Local to Field
        r0.field = r1"]
        C["Field to Local
        r1 = r0.field"]
        D["Local to Parameter
        obj.method(r1)"]
        E["Return to Local
        r1 = obj.method()"]
    end
    
    subgraph "Edge Finding Process"
        F["Source/Sink Pointers"] --> G["Identify connecting statements"]
        G --> H["Create TaintEdge objects"]
        H --> I["Merge edges into complete path"]
    end
```

Sources: [src/main/kotlin/net/bytedance/security/app/pathfinder/TaintFlowEdgeFinder.kt:39-292]()

## Sanitizer Integration

Before executing path finding, the system checks whether the source is sanitized. If a sanitizer rule matches, the path is considered safe and excluded from results.

```kotlin
// Sanitizer check process
private fun checkSanitizeRules(sourcePtr: PLLocalPointer): Boolean {
    val sanitizeContext = SanitizeContext(analyzeContext, sourcePtr)
    SanitizerFactory.createSanitizers(rule, ctx).forEach {
        if (it.matched(sanitizeContext)) {
            return true
        }
    }
    return false
}
```

Sources: [src/main/kotlin/net/bytedance/security/app/pathfinder/TaintPathFinder.kt:305-316]()

## Result Generation

When a valid path is found, the `TaintPathModeHtmlWriter` generates an HTML report with detailed information:

1. **Data Flow Path** - Shows the sequence of pointers from source to sink
2. **Call Stack** - The sequence of method calls involved
3. **Code Details** - Highlights the actual code statements with source and sink points
4. **Context Information** - Additional details about the entry point and component

```mermaid
graph TD
    A["Path Result"] --> B["TaintPathModeHtmlWriter"]
    B --> C["Generate Vulnerability Info"]
    B --> D["Format Data Flow Path"]
    B --> E["Format Call Stack"]
    B --> F["Format Code Details"]
    F --> G["Highlight Source Statements"]
    F --> H["Highlight Sink Statements"]
    F --> I["Highlight Path Statements"]
    B --> J["Add Context Information"]
    B --> K["Generate HTML Report"]
    B --> L["Add to OutputSecResults"]
```

Sources: [src/main/kotlin/net/bytedance/security/app/ui/TaintPathModeHtmlWriter.kt:46-52](), [src/main/kotlin/net/bytedance/security/app/ui/TaintPathModeHtmlWriter.kt:89-121]()

## Performance Optimization

Taint path finding can be resource-intensive, especially with complex applications. AppShark includes several optimizations:

1. **Max Path Length** - Limits the maximum length of discovered paths
2. **Performance Profiling** - Tracks analysis time and memory usage
3. **Task Queuing** - Allows parallel processing of multiple paths
4. **Timeout Management** - Prevents analyses from running too long

```kotlin
// Path length control
if (path.size >= maxPath) {
    Log.logWarn("path too long: for $name is discarded,currentLen=${path.size},maxLen=$maxPath")
    return null
}
```

Sources: [src/main/kotlin/net/bytedance/security/app/pathfinder/TaintPathFinder.kt:375-379](), [src/main/kotlin/net/bytedance/security/app/util/TaskQueue.kt:46-87](), [src/main/kotlin/net/bytedance/security/app/util/Profiler.kt:101-189]()

## Path Merging and Visualization

The path visualization process involves:

1. Merging taint paths across methods
2. Collecting statements related to each edge
3. Organizing pointers by method
4. Highlighting relevant lines in source code

```mermaid
graph TD
    A["Path Result"] --> B["mergeTaintPath()"]
    B --> C["Organize by Method"]
    B --> D["getTaintEdges()"]
    D --> E["Find statements for each edge"]
    E --> F["Group pointers by method"]
    F --> G["Generate Code Display"]
    G --> H["HTML with Highlighted Statements"]
```

Sources: [src/main/kotlin/net/bytedance/security/app/ui/TaintPathModeHtmlWriter.kt:325-391]()

## Example Path Structure

A complete taint path includes:

| Component | Description |
|-----------|-------------|
| Source Pointer | Start of the flow (user input, sensitive data) |
| Intermediate Pointers | Flow through variables, fields, parameters |
| Sink Pointer | End point where data is used (potentially dangerously) |
| Method Context | Methods containing each pointer |
| Statements | Actual code statements for each step |
| Metadata | Rule information, path characteristics |

Sources: [src/main/kotlin/net/bytedance/security/app/ui/TaintPathModeHtmlWriter.kt:394-432]()

## Debugging Capabilities

For complex rules or troubleshooting, the system provides detailed logging:

```kotlin
// Debug logging for taint path finding
if (isThisSolverNeedLog()) {
    // Log sink tainted set
    // Log source tainted set
    // Log pointer-to-object relationships
    // Log variable flow graph
    // Log pointer flow graph
}
```

Sources: [src/main/kotlin/net/bytedance/security/app/pathfinder/TaintPathFinder.kt:264-293]()

## Integration with Result Processing

After paths are found, they are processed into vulnerability reports:

1. Each path becomes a `VulnerabilityItem`
2. Reports include HTML visualization links
3. Results are categorized by vulnerability type
4. Metadata like affected components is added

Sources: [src/main/kotlin/net/bytedance/security/app/ui/TaintPathModeHtmlWriter.kt:267-319]()

---

# Page: Sanitizer System

# Sanitizer System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/main/kotlin/net/bytedance/security/app/sanitizer/TaintCheckSanitizer.kt](src/main/kotlin/net/bytedance/security/app/sanitizer/TaintCheckSanitizer.kt)
- [src/main/kotlin/net/bytedance/security/app/sanitizer/TaintCheckSanitizerParser.kt](src/main/kotlin/net/bytedance/security/app/sanitizer/TaintCheckSanitizerParser.kt)
- [src/test/kotlin/net/bytedance/security/app/sanitizer/SanitizerFactoryTest.kt](src/test/kotlin/net/bytedance/security/app/sanitizer/SanitizerFactoryTest.kt)
- [src/test/kotlin/net/bytedance/security/app/sanitizer/testdata/PendingIntentMutable.java](src/test/kotlin/net/bytedance/security/app/sanitizer/testdata/PendingIntentMutable.java)
- [src/test/kotlin/net/bytedance/security/app/sanitizer/testdata/pendingIntentMutableActivity.json](src/test/kotlin/net/bytedance/security/app/sanitizer/testdata/pendingIntentMutableActivity.json)
- [src/test/kotlin/net/bytedance/security/app/sanitizer/testdata/pendingIntentMutableBroadcast.json](src/test/kotlin/net/bytedance/security/app/sanitizer/testdata/pendingIntentMutableBroadcast.json)

</details>



The Sanitizer System is a critical component of AppShark's taint analysis framework that helps filter out false positives by defining conditions under which a taint flow should be considered valid or invalid. This system enables analysts to specify constraints that sanitize (eliminate) potential vulnerabilities when certain conditions are met in the code path, improving the precision of analysis results. For information about the overall taint analysis process, see [Taint Analysis System](#3).

## Overview and Purpose

```mermaid
flowchart TD
    TaintAnalysis["Taint Analysis"] --> |"identifies potential"| VulnerabilityPaths["Vulnerability Paths"]
    VulnerabilityPaths --> |"filtered by"| SanitizerSystem["Sanitizer System"]
    SanitizerSystem --> |"produces"| FilteredResults["Filtered Vulnerability Results"]
    
    subgraph "Sanitizer Components"
        SanitizerDefinitions["Sanitizer Definitions\nin Rule Files"] --> |"parsed by"| SanitizerFactory["SanitizerFactory"]
        SanitizerFactory --> |"creates"| SanitizerInstances["Sanitizer Instances"]
        SanitizerInstances --> |"applied to"| PathFiltering["Path Filtering"]
    end
```

Sources: src/main/kotlin/net/bytedance/security/app/sanitizer/TaintCheckSanitizer.kt, src/main/kotlin/net/bytedance/security/app/sanitizer/TaintCheckSanitizerParser.kt

The Sanitizer System works by:

1. Applying sanitizer definitions from rule files to taint paths
2. Checking conditions such as:
   - Whether specific variables are tainted or not tainted
   - Whether certain constant values flow to variables
   - Whether specific methods are called in the path
3. Filtering out paths that meet the sanitizer conditions, reducing false positives

## Sanitizer Types

AppShark implements several types of sanitizers, each serving different filtering needs:

```mermaid
classDiagram
    class ISanitizer {
        <<interface>>
        +matched(SanitizeContext): Boolean
    }
    
    class TaintCheckSanitizer {
        -taints: Set<PLLocalPointer>
        -notTaints: Set<PLLocalPointer>
        -constStrings: Map<PLLocalPointer, List<String>>
        -rule: TaintFlowRule
        +matched(SanitizeContext): Boolean
        +checkAllPtrIsInOneMethod(): Boolean
    }
    
    class SanitizeOrRules {
        -rules: List<ISanitizer>
        +matched(SanitizeContext): Boolean
    }
    
    class MethodCheckSanitizer {
        -methods: List<SootMethod>
        +matched(SanitizeContext): Boolean
    }
    
    class ConstStringCheckSanitizer {
        -constStrings: List<String>
        +matched(SanitizeContext): Boolean
    }
    
    ISanitizer <|-- TaintCheckSanitizer
    ISanitizer <|-- SanitizeOrRules
    ISanitizer <|-- MethodCheckSanitizer
    ISanitizer <|-- ConstStringCheckSanitizer
    
    SanitizeOrRules o-- ISanitizer
```

Sources: src/main/kotlin/net/bytedance/security/app/sanitizer/TaintCheckSanitizer.kt, src/test/kotlin/net/bytedance/security/app/sanitizer/SanitizerFactoryTest.kt

### TaintCheckSanitizer

The most versatile sanitizer type that performs multiple checks:

1. **Taint Condition Check** - Ensures specified variables are tainted
2. **Not-Taint Condition Check** - Ensures specified variables are not tainted
3. **Constant String Check** - Verifies if specific constant strings flow to variables

TaintCheckSanitizer is used when all checks need to pass (AND logic) for sanitization to occur.

```kotlin
class TaintCheckSanitizer(
    val taints: Set<PLLocalPointer>,       // Variables that must be tainted
    val notTaints: Set<PLLocalPointer>,    // Variables that must not be tainted
    val constStrings: Map<PLLocalPointer, List<String>>,  // Constants that must flow to variables
    val rule: TaintFlowRule,
) : ISanitizer
```

Sources: [src/main/kotlin/net/bytedance/security/app/sanitizer/TaintCheckSanitizer.kt:35-40]()

### SanitizeOrRules

Combines multiple sanitizers with OR logic - a path is filtered if any of the contained sanitizers match.

### MethodCheckSanitizer

Filters paths based on whether specific methods are called within the path.

### ConstStringCheckSanitizer

Checks if particular constant strings are present in the path.

## Sanitizer Configuration in Rules

Sanitizers are defined in rule files using JSON configuration. Here's an example structure:

```json
{
  "RuleName": {
    "SliceMode": true,
    "source": {
      "NewInstance": [
        "some.package.Class"
      ]
    },
    "sanitizer": {
      "sanitizerName": {
        "<method.signature>": {
          "TaintCheck": ["p2"],
          "NotTaint": ["p1"],
          "p3": [
            "67108864:&"
          ]
        }
      }
    },
    "sink": {
      "<method.signature>": {
        "TaintCheck": [
          "p2"
        ]
      }
    }
  }
}
```

The key components in a sanitizer definition are:

- **Method Signature**: Identifies the method where sanitization checks should be applied
- **TaintCheck**: List of parameters that must be tainted
- **NotTaint**: List of parameters that must not be tainted
- **Parameter Constraints**: Conditions for parameter values (like `p3` in the example)

Sources: src/test/kotlin/net/bytedance/security/app/sanitizer/testdata/pendingIntentMutableBroadcast.json, src/test/kotlin/net/bytedance/security/app/sanitizer/testdata/pendingIntentMutableActivity.json

## Sanitizer Matching Logic

```mermaid
flowchart TD
    Start["Start Sanitizer Matching"] --> CheckTaints["Check if required\nvariables are tainted"]
    CheckTaints --> |"Yes"| CheckNotTaints["Check if required\nvariables are NOT tainted"]
    CheckTaints --> |"No"| NoMatch["No Match - Path is valid"]
    
    CheckNotTaints --> |"Yes"| CheckConstStrings["Check if required constants\nflow to variables"]
    CheckNotTaints --> |"No"| NoMatch
    
    CheckConstStrings --> |"Yes"| Match["Match - Path is filtered out"]
    CheckConstStrings --> |"No"| NoMatch
```

Sources: [src/main/kotlin/net/bytedance/security/app/sanitizer/TaintCheckSanitizer.kt:41-78]()

The matching logic in `TaintCheckSanitizer` follows these steps:

1. **Taint Check** - Verifies that all variables in `taints` are in the taint set
2. **Not-Taint Check** - Verifies that none of the variables in `notTaints` are in the taint set
3. **Constant String Check** - Verifies that the required constant strings flow to specified variables

All conditions must be met for the sanitizer to match. When a sanitizer matches, the path is considered sanitized (filtered out from the vulnerability results).

## Constant String Matching

The Sanitizer System supports sophisticated string matching patterns for constant values:

```mermaid
flowchart TD
    Input["Input Pattern & Target"] --> PatternType{"Pattern Type"}
    
    PatternType --> |"Exact Match\n(abc)"| ExactMatch["Check if target\nexactly equals pattern"]
    PatternType --> |"Starts With\n(abc*)"| StartsWith["Check if target\nstarts with pattern"]
    PatternType --> |"Ends With\n(*abc)"| EndsWith["Check if target\nends with pattern"]
    PatternType --> |"Contains\n(*abc*)"| Contains["Check if target\ncontains pattern"]
    PatternType --> |"Bit AND Mode\n(67108864:&)"| BitAnd["Check if target & pattern ≠ 0"]
    PatternType --> |"Bit OR Mode\n(67108864:|)"| BitOr["Check if target & pattern = 0"]
    
    ExactMatch --> Result
    StartsWith --> Result
    EndsWith --> Result
    Contains --> Result
    BitAnd --> Result
    BitOr --> Result
    
    Result["Return match result (true/false)"]
```

Sources: [src/main/kotlin/net/bytedance/security/app/sanitizer/TaintCheckSanitizer.kt:96-145]()

The system supports various pattern matching mechanisms:

1. **Exact matching**: Pattern and target must be identical
2. **Wildcard matching**:
   - `pattern*`: Target must start with pattern
   - `*pattern`: Target must end with pattern
   - `*pattern*`: Target must contain pattern
3. **Bit matching** (for numeric values):
   - `value:&`: Checks if `(target & value) != 0`
   - `value:|`: Checks if `(target & value) == 0`

This flexible pattern matching is particularly useful for validating flags, permissions, and configuration values.

## Sanitizer Parsing and Creation

```mermaid
flowchart LR
    RuleDefinition["Rule Definition"] --> |"parsed by"| SanitizerParser["TaintCheckSanitizerParser"]
    SanitizerParser --> |"identifies"| TargetMethods["Target Methods"]
    TargetMethods --> |"finds"| Callsites["Method Call Sites"]
    
    Callsites --> |"for each"| ParameterAnalysis["Parameter Analysis"]
    ParameterAnalysis --> |"creates"| TaintChecks["Taint Checks"]
    ParameterAnalysis --> |"creates"| NotTaintChecks["Not-Taint Checks"]
    ParameterAnalysis --> |"creates"| ConstStringChecks["Constant String Checks"]
    
    TaintChecks --> SanitizerCreation["Sanitizer Creation"]
    NotTaintChecks --> SanitizerCreation
    ConstStringChecks --> SanitizerCreation
    
    SanitizerCreation --> |"creates"| TaintCheckSanitizer["TaintCheckSanitizer"]
    SanitizerCreation --> |"combines with"| SanitizeOrRules["SanitizeOrRules"]
```

Sources: [src/main/kotlin/net/bytedance/security/app/sanitizer/TaintCheckSanitizerParser.kt:34-216]()

The process to create sanitizers:

1. Parse sanitizer definitions from rule files
2. Identify target methods specified in the sanitizer definition
3. Find all call sites for these methods in the codebase
4. For each call site:
   - Analyze parameters to determine what needs to be checked
   - Create appropriate checks based on TaintCheck, NotTaint, and parameter constraints
5. Create TaintCheckSanitizer instances for each valid call site
6. Combine these instances with SanitizeOrRules for OR logic between different call sites

## Example: PendingIntent Mutability Sanitizer

A practical example of sanitizer usage is checking for the FLAG_IMMUTABLE flag in PendingIntent creation:

```json
"sanitizer": {
  "immutable": {
    "<net.bytedance.security.app.sanitizer.testdata.PendingIntentMutable$PendingIntent: net.bytedance.security.app.sanitizer.testdata.PendingIntentMutable$PendingIntent getBroadcast(*)>": {
      "p3": [
        "67108864:&"
      ],
      "TaintCheck": [
        "p2"
      ]
    }
  }
}
```

This sanitizer:
1. Targets the `getBroadcast` method
2. Checks if parameter `p2` (the Intent) is tainted
3. Verifies that parameter `p3` (flags) has the `FLAG_IMMUTABLE` bit set (67108864)

If these conditions are met, the path is considered safe (not vulnerable) and filtered out.

Sources: [src/test/kotlin/net/bytedance/security/app/sanitizer/testdata/pendingIntentMutableBroadcast.json:18-29]()

## Integration with Taint Analysis

```mermaid
flowchart TD
    TaintAnalysis["Taint Analysis"] --> |"identifies"| Paths["Taint Paths"]
    Rules["Rule Definitions"] --> |"define"| Sources["Sources"]
    Rules --> |"define"| Sinks["Sinks"]
    Rules --> |"define"| Sanitizers["Sanitizers"]
    
    Sources --> TaintAnalysis
    Sinks --> TaintAnalysis
    
    Paths --> |"filtered by"| SanitizerSystem["Sanitizer System"]
    Sanitizers --> SanitizerSystem
    
    SanitizerSystem --> |"produces"| FilteredResults["Filtered Vulnerability Results"]
    FilteredResults --> |"presented in"| Reports["Vulnerability Reports"]
```

Sources: src/main/kotlin/net/bytedance/security/app/sanitizer/TaintCheckSanitizer.kt, src/main/kotlin/net/bytedance/security/app/sanitizer/TaintCheckSanitizerParser.kt

The Sanitizer System integrates with the broader taint analysis framework through these steps:

1. The taint analysis engine identifies potential taint paths from sources to sinks
2. For each path, the SanitizerSystem tests applicable sanitizers
3. If any sanitizer matches a path, that path is filtered out
4. Only paths that don't match any sanitizers are reported as vulnerabilities

This integration allows AppShark to reduce false positives by considering context-specific safety mechanisms in the code.

## Conclusion

The Sanitizer System in AppShark provides a powerful mechanism to improve the precision of static taint analysis by filtering out false positives based on context-specific conditions. Through flexible configuration options including taint checks, not-taint checks, and pattern matching on constant values, analysts can define sophisticated filtering rules tailored to specific vulnerability patterns.

This system is particularly valuable for scenarios where certain flags, configurations, or method calls effectively neutralize what would otherwise appear to be a vulnerability from a purely data flow perspective.

---

# Page: Rule Definition

# Rule Definition

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [doc/en/how_to_write_rules.md](doc/en/how_to_write_rules.md)
- [doc/zh/how_to_write_rules.md](doc/zh/how_to_write_rules.md)
- [src/main/kotlin/net/bytedance/security/app/AnalyzeStepByStep.kt](src/main/kotlin/net/bytedance/security/app/AnalyzeStepByStep.kt)
- [src/main/kotlin/net/bytedance/security/app/RuleData.kt](src/main/kotlin/net/bytedance/security/app/RuleData.kt)
- [src/main/kotlin/net/bytedance/security/app/rules/Rules.kt](src/main/kotlin/net/bytedance/security/app/rules/Rules.kt)
- [src/test/kotlin/net/bytedance/security/app/rules/RulesTest.kt](src/test/kotlin/net/bytedance/security/app/rules/RulesTest.kt)

</details>



This page documents the specification and structure of vulnerability detection rules in AppShark. Rules are JSON files that define how AppShark should identify security vulnerabilities in Android applications through taint analysis. Each rule specifies sources (where sensitive data originates), sinks (where data might be used insecurely), and optionally sanitizers (conditions that prevent vulnerability reports). For information about using these rules for analysis, see [Usage and Configuration](#5).

## Rule Structure Overview

AppShark rules are defined in JSON format and consist of several key components:

```mermaid
classDiagram
    class Rule {
        name: String
        mode: String
        desc: RuleDescription
        source: SourceBody
        sink: Map<String, SinkBody>
        sanitizer: Map<String, Map>
        traceDepth: Int
        ...additional options
    }

    class RuleDescription {
        name: String
        category: String
        detail: String
        possibility: String
        wiki: String
        complianceCategory: String
    }

    class SourceBody {
        Return: List<String>
        Field: List<String>
        Param: Map<String, List<String>>
        ConstString: List<String>
        NewInstance: List<String>
    }

    class SinkBody {
        TaintCheck: List<String>
        NotTaint: List<String>
        LibraryOnly: Boolean
    }

    Rule *-- RuleDescription
    Rule *-- SourceBody
    Rule *-- SinkBody
```

Sources: [src/main/kotlin/net/bytedance/security/app/RuleData.kt:34-46](), [src/main/kotlin/net/bytedance/security/app/RuleData.kt:134-166](), [src/main/kotlin/net/bytedance/security/app/RuleData.kt:175-259]()

### Required Fields

| Field | Description |
|-------|-------------|
| `name` | Unique identifier for the rule |
| `desc` | Rule metadata (category, detail, name, possibility, wiki) |
| `mode` | Analysis mode (DirectMode, SliceMode, ConstStringMode, ConstNumberMode, or APIMode) |
| `source` | Definition of where sensitive data originates |
| `sink` | Definition of where data might be used insecurely |

### Optional Fields

| Field | Description |
|-------|-------------|
| `sanitizer` | Conditions that prevent vulnerability reports |
| `traceDepth` | Maximum call depth to analyze from entry points |
| `TaintTweak` | Custom taint propagation rules for this specific rule |
| `targetSdk` | SDK version that this rule applies to |
| `runtimeSdk` | Runtime SDK version that this rule applies to |

Sources: [src/main/kotlin/net/bytedance/security/app/RuleData.kt:71-130]()

## Analysis Modes

AppShark supports several analysis modes, each determining how entry points for analysis are selected:

```mermaid
flowchart TD
    R["Rule"] --> M{"Analysis Mode"}
    
    M -->|"DirectMode"| D["Explicit Entry Points"]
    D --> D1["Specified methods"]
    D --> D2["Exported components"]
    
    M -->|"SliceMode"| S["Source-Sink Determined Entry"]
    S --> S1["Source param mode: Start from source method"]
    S --> S2["Other source mode: Find closest method containing source and sink"]
    
    M -->|"ConstStringMode"| C["String Constant Location"]
    C --> C1["Methods containing\ntarget string constants"]
    
    M -->|"ConstNumberMode"| N["Number Constant Location"]
    N --> N1["Methods containing\ntarget number constants"]
    
    M -->|"APIMode"| A["API Usage Detection"]
    A --> A1["Find all calls to\nspecified APIs"]
```

Sources: [doc/zh/how_to_write_rules.md:359-444](), [doc/en/how_to_write_rules.md:338-421]()

### DirectMode

In DirectMode, the analysis starts from explicitly defined entry points. This is useful when you know exactly which parts of the code should be analyzed.

```json
{
  "ruleName": {
    "DirectMode": true,
    "entry": {
      "methods": [
        "<com.example.App: void vulnerable(java.lang.String)>"
      ]
    },
    "source": { ... },
    "sink": { ... }
  }
}
```

Alternatively, you can use predefined entry points like exported Android components:

```json
{
  "entry": {
    "ExportedCompos": true
  }
}
```

Sources: [doc/zh/how_to_write_rules.md:362-380](), [doc/en/how_to_write_rules.md:340-358]()

### SliceMode

SliceMode automatically determines entry points based on the defined sources and sinks. This is useful when you don't know exactly where to start the analysis, but you know what sources and sinks to focus on.

```json
{
  "ruleName": {
    "SliceMode": true,
    "traceDepth": 8,
    "source": { ... },
    "sink": { ... }
  }
}
```

Sources: [doc/zh/how_to_write_rules.md:382-416](), [doc/en/how_to_write_rules.md:360-391]()

### ConstStringMode

ConstStringMode focuses on methods containing specific string constants. This is useful for finding vulnerabilities related to sensitive strings like cryptographic algorithms or hardcoded credentials.

```json
{
  "ruleName": {
    "ConstStringMode": true,
    "constLen": 4,
    "minLen": 8,
    "targetStringArr": ["AES", "DES", "*ECB*"],
    "source": { ... },
    "sink": { ... }
  }
}
```

Sources: [doc/zh/how_to_write_rules.md:418-432](), [doc/en/how_to_write_rules.md:395-409]()

### ConstNumberMode

Similar to ConstStringMode, but focuses on specific numeric constants:

```json
{
  "ruleName": {
    "ConstNumberMode": true,
    "targetNumberArr": [16],
    "source": { ... },
    "sink": { ... }
  }
}
```

Sources: [doc/zh/how_to_write_rules.md:434-445](), [doc/en/how_to_write_rules.md:411-421]()

### APIMode

APIMode is a simple mode that just checks for the presence of specific API calls, without performing taint analysis:

```json
{
  "ruleName": {
    "APIMode": true,
    "desc": { ... },
    "sink": {
      "<android.bluetooth.BluetoothAdapter: * getName(*)>": {}
    }
  }
}
```

Sources: [doc/zh/how_to_write_rules.md:484-511]()

## Source Definition

Sources define where sensitive data originates in the application. AppShark supports several types of sources:

```mermaid
classDiagram
    class SourceBody {
        Return: Map<String, SourceReturn>
        Field: List<String>
        Param: Map<String, List<String>>
        ConstString: List<String>
        NewInstance: List<String>
    }
    
    class SourceReturn {
        EntryInvoke: Boolean
        LibraryOnly: Boolean
    }
    
    SourceBody -- SourceReturn
    
    note for SourceBody "All source definitions\nresolve to specific variables\nin the application code"
```

Sources: [src/main/kotlin/net/bytedance/security/app/RuleData.kt:135-166]()

### Method Return Values

The most common source type is a method return value:

```json
"source": {
  "Return": [
    "<java.util.zip.ZipEntry: java.lang.String getName()>"
  ]
}
```

This defines variables assigned from the return value of `getName()` as sources.

### Method Parameters

Method parameters can be sources when analyzing overridden methods:

```json
"source": {
  "Param": {
    "<android.webkit.WebViewClient: android.webkit.WebResourceResponse shouldInterceptRequest(android.webkit.WebView,android.webkit.WebResourceRequest)>": [
      "p1"
    ]
  }
}
```

Here, the second parameter (`p1`) of `shouldInterceptRequest` is defined as a source.

### Fields

Object fields can be sources:

```json
"source": {
  "Field": [
    "<android.provider.CalendarContract: android.net.Uri CONTENT_URI>"
  ]
}
```

### Constant Strings

String literals can be sources:

```json
"source": {
  "ConstString": ["path1"]
}
```

### Object Instantiation

Newly created objects can be sources:

```json
"source": {
  "NewInstance": ["android.content.Intent"]
}
```

Sources: [doc/zh/how_to_write_rules.md:57-150](), [doc/en/how_to_write_rules.md:44-135]()

## Sink Definition

Sinks define locations where data might be used insecurely. In AppShark, sinks are associated with method calls and are specified by indicating which part of the method call should be checked for taint:

```mermaid
flowchart TD
    subgraph "Method Call"
        B["Base object (@this)"]
        P0["Parameter 0 (p0)"]
        P1["Parameter 1 (p1)"]
        R["Return value (return)"]
    end
    
    subgraph "Sink Definition Options"
        T["TaintCheck: List of elements to check for taint"]
        N["NotTaint: List of elements that must not be tainted"]
        L["LibraryOnly: Whether to only match methods in libraries"]
    end
    
    T --> |"can specify"| B
    T --> |"can specify"| P0
    T --> |"can specify"| P1
    T --> |"can specify"| R
    
    N --> |"can specify"| B
    N --> |"can specify"| P0
    N --> |"can specify"| P1
    N --> |"can specify"| R
```

Sources: [src/main/kotlin/net/bytedance/security/app/RuleData.kt:175-259]()

### Basic Sink Definition

```json
"sink": {
  "<java.io.FileOutputStream: * <init>(*)>": {
    "TaintCheck": [
      "p*",
      "@this"
    ]
  }
}
```

This defines a sink at the `FileOutputStream` constructor, checking both all parameters (`p*`) and the base object (`@this`) for taint.

### Sink with Library Restriction

```json
"sink": {
  "<com.security.FileWrapper: * <init>(*)>": {
    "LibraryOnly": true,
    "TaintCheck": [
      "p*"
    ]
  }
}
```

This sink only applies if `com.security.FileWrapper` is in a library defined in `EngineConfig.json5`.

### NotTaint Option

The `NotTaint` option specifies which elements must not be tainted for the sink to be reported:

```json
"sink": {
  "<java.lang.String: boolean equals(java.lang.Object)>": {
    "TaintCheck": [
      "@this"
    ],
    "NotTaint": [
      "p0"
    ]
  }
}
```

Sources: [doc/zh/how_to_write_rules.md:152-193](), [doc/en/how_to_write_rules.md:137-173]()

## Sanitizer Definition

Sanitizers help reduce false positives by defining conditions where taint flows should be ignored. A sanitizer is triggered when an already tainted variable passes through specific methods with specific parameters:

```mermaid
flowchart LR
    subgraph "Sanitizer Structure"
        direction TB
        S["sanitizer"] --> K1["key1 (OR)"]
        S --> K2["key2 (OR)"]
        
        K1 --> M11["Method1 (AND)"]
        K1 --> M12["Method2 (AND)"]
        
        M11 --> C111["TaintCheck condition"]
        M11 --> C112["Parameter condition"]
        
        C111 --> |"must be satisfied"| C112
    end
    
    subgraph "Path Filtering Logic"
        P["Source → Sink Path"]
        S2["Sanitizer conditions"]
        F["Filtered path"]
        
        P --> |"checked against"| S2
        S2 --> |"if satisfied,\npath is removed"| F
    end
```

### Sanitizer Example

```json
"sanitizer": {
  "containsDotdot": {
    "<java.lang.String: boolean contains(java.lang.CharSequence)>": {
      "TaintCheck": [
        "@this"
      ],
      "p0": [
        "..*"
      ]
    }
  }
}
```

This sanitizer removes paths where:
1. A tainted variable is used as the `this` object of the `contains` method
2. The parameter `p0` is a string containing ".." (to check for path traversal attempts)

### Sanitizer Logic

- Top-level sanitizer keys (like "containsDotdot") have an OR relationship
- Methods within each top-level key have an AND relationship
- Conditions within each method (TaintCheck, parameter values) have an AND relationship

Sources: [doc/zh/how_to_write_rules.md:194-338](), [doc/en/how_to_write_rules.md:174-336]()

## Advanced Rule Features

AppShark provides several advanced features for fine-tuning rules:

### TaintTweak

For non-whole program analysis, `TaintTweak` customizes taint propagation for specific methods:

```json
"TaintTweak": {
  "MethodSignature": {
    "<android.content.Intent: void <init>(java.lang.String,android.net.Uri,android.content.Context,java.lang.Class)>": {}
  },
  "MethodName": {
    "putCharSequenceArrayListExtra": {}
  }
}
```

This prevents taint propagation through the specified Intent constructor and any method named `putCharSequenceArrayListExtra`.

Sources: [doc/zh/how_to_write_rules.md:450-481](), [doc/en/how_to_write_rules.md:425-451](), [src/main/kotlin/net/bytedance/security/app/RuleData.kt:50-67]()

### SDK Version Targeting

Rules can be targeted to specific SDK versions:

```json
{
  "ruleName": {
    "targetSdk": "21:28",
    "runtimeSdk": "19:25",
    ...
  }
}
```

This rule only applies to apps with a target SDK between 21 and 28, running on a device with SDK version 19 to 25.

Sources: [src/main/kotlin/net/bytedance/security/app/rules/Rules.kt:34-52](), [src/main/kotlin/net/bytedance/security/app/rules/Rules.kt:98-130]()

### PrimTypeAsTaint and PolymorphismBackTrace

These options control taint analysis behavior:

```json
{
  "ruleName": {
    "PrimTypeAsTaint": true,
    "PolymorphismBackTrace": true,
    ...
  }
}
```

- `PrimTypeAsTaint`: When true, primitive types can propagate taint (default is false)
- `PolymorphismBackTrace`: When true, consider polymorphic method calls in path finding

Sources: [doc/zh/how_to_write_rules.md:517-569]()

### Complete Rule Example

Here's a complete example of the unZipSlip rule:

```json
{
  "unZipSlip": {
    "SliceMode": true,
    "traceDepth": 8,
    "desc": {
      "name": "unZipSlip",
      "category": "FileRisk",
      "detail": "ZIP Slip is a highly critical security vulnerability...",
      "wiki": "",
      "possibility": "4",
      "model": "middle"
    },
    "source": {
      "Return": [
        "<java.util.zip.ZipEntry: java.lang.String getName()>"
      ]
    },
    "sanitizer": {
      "getCanonicalPath": {
        "<java.io.File: java.lang.String getCanonicalPath()>": {
          "TaintCheck": [
            "@this"
          ]
        }
      },
      "containsDotdot": {
        "<java.lang.String: boolean contains(java.lang.CharSequence)>": {
          "TaintCheck": [
            "@this"
          ],
          "p0": [
            "..*"
          ]
        }
      }
    },
    "sink": {
      "<java.io.FileOutputStream: * <init>(*)>": {
        "TaintCheck": [
          "p*",
          "@this"
        ]
      }
    }
  }
}
```

Sources: [doc/zh/how_to_write_rules.md:200-262](), [doc/en/how_to_write_rules.md:181-242]()

---

# Page: Analysis Modes

# Analysis Modes

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [doc/en/how_to_write_rules.md](doc/en/how_to_write_rules.md)
- [doc/zh/how_to_write_rules.md](doc/zh/how_to_write_rules.md)
- [src/main/kotlin/net/bytedance/security/app/ruleprocessor/ConstModeProcessor.kt](src/main/kotlin/net/bytedance/security/app/ruleprocessor/ConstModeProcessor.kt)
- [src/main/kotlin/net/bytedance/security/app/ruleprocessor/TaintRuleSourceSinkCollector.kt](src/main/kotlin/net/bytedance/security/app/ruleprocessor/TaintRuleSourceSinkCollector.kt)
- [src/main/kotlin/net/bytedance/security/app/ui/ConstExtractModeHtmlWriter.kt](src/main/kotlin/net/bytedance/security/app/ui/ConstExtractModeHtmlWriter.kt)

</details>



AppShark supports multiple analysis modes that determine how the static analyzer selects entry points and performs taint analysis. Each mode is optimized for specific use cases, offering different trade-offs between precision, coverage, and performance. This page explains the available analysis modes and their configuration options.

For information about configuring sources, sinks, and sanitizers within these modes, see [Source, Sink, and Sanitizer Definition](#4.2).

## Analysis Mode Overview

```mermaid
flowchart TD
    Rule("Rule Definition") --> ModeSelect{"Analysis Mode"}
    
    ModeSelect -->|"Direct Mode"| DirectMode["Explicit Entry Points"]
    ModeSelect -->|"Slice Mode"| SliceMode["Source/Sink-Based Entry"]
    ModeSelect -->|"ConstString Mode"| ConstStringMode["String Constants"]
    ModeSelect -->|"ConstNumber Mode"| ConstNumberMode["Numeric Constants"]
    ModeSelect -->|"API Mode"| APIMode["API Call Finding"]
    
    DirectMode --> Analysis["Two-Stage Pointer Analysis"]
    SliceMode --> Analysis
    ConstStringMode --> Analysis
    ConstNumberMode --> Analysis
    APIMode --> SimpleAnalysis["Simple API Matching"]
    
    Analysis --> PathFinding["Taint Path Finding"]
    SimpleAnalysis --> ReportGen["Report Generation"]
    PathFinding --> ReportGen
```

Sources: [doc/zh/how_to_write_rules.md:16-20](), [doc/en/how_to_write_rules.md:3-7]()

## Choosing the Right Analysis Mode

| Mode | Use Case | Entry Point Determination | Performance | Coverage |
|------|----------|---------------------------|-------------|----------|
| DirectMode | When entry points are known | Explicit specification | Faster | Limited to specified entries |
| SliceMode | When entry points aren't obvious | Calculated from sources/sinks | Moderate | Better than DirectMode |
| ConstStringMode | Finding uses of specific strings | Functions with target strings | Focused | Limited to string occurrences |
| ConstNumberMode | Finding uses of specific numbers | Functions with target numbers | Focused | Limited to number occurrences |
| APIMode | Simple API usage audit | N/A - scans entire app | Fast | Complete for API calls |

Sources: [doc/zh/how_to_write_rules.md:362-446](), [doc/en/how_to_write_rules.md:337-421]()

## DirectMode

DirectMode requires explicitly specifying the entry points for analysis. This mode is useful when you know exactly where the analysis should begin.

### Configuration

```json
{
  "ruleName": {
    "DirectMode": true,
    "entry": {
      "methods": [
        "<com.example.app.Class: void methodName(java.lang.String)>"
      ]
    },
    "traceDepth": 8
  }
}
```

You can also specify special entry points:

```json
{
  "entry": {
    "ExportedCompos": true
  }
}
```

With `ExportedCompos`, AppShark will use all exported Android components (Activities, Services, etc.) as entry points.

### How DirectMode Works

```mermaid
flowchart TD
    Rule["Rule Definition"] --> EntryPoints["Specified Entry Methods"]
    EntryPoints --> TraceDepth["Trace Depth Limit"]
    TraceDepth --> CallGraph["Build Call Graph"]
    CallGraph --> PointerAnalysis["Pointer Analysis"]
    PointerAnalysis --> TaintPaths["Taint Path Finding"]
```

DirectMode will analyze calls from the specified entry points up to the configured `traceDepth`. If the call chain exceeds this depth, those paths will be ignored.

Sources: [doc/zh/how_to_write_rules.md:362-383](), [doc/en/how_to_write_rules.md:339-358]()

## SliceMode

SliceMode automatically determines the analysis entry points by calculating the intersection of backward and forward slices from sources and sinks. This mode is ideal when entry points aren't obvious or when the path from known entry points to the relevant code is too long.

### Configuration

```json
{
  "ruleName": {
    "SliceMode": true,
    "traceDepth": 8,
    "source": {
      // Source definition
    },
    "sink": {
      // Sink definition
    }
  }
}
```

### How SliceMode Works

```mermaid
flowchart TD
    Rule["Rule Definition"] --> Sources["Source Definition"]
    Rule --> Sinks["Sink Definition"]
    
    Sources --> SourceType{"Source Type"}
    SourceType -->|"Method Parameter"| OverrideFinder["Find Method Overrides"]
    SourceType -->|"Other"| ForwardSlice["Forward Search"]
    
    Sinks --> BackwardSlice["Backward Search"]
    
    ForwardSlice --> TraceDepth["Limited by traceDepth"]
    BackwardSlice --> TraceDepth
    
    TraceDepth --> Intersection["Find Intersection Methods"]
    OverrideFinder --> EntryPoints["Entry Methods"]
    Intersection --> EntryPoints
    
    EntryPoints --> Analysis["Two-Stage Analysis"]
```

SliceMode has two main approaches for finding entry points:

1. **For parameter sources**: It finds overrides of the method containing the source parameter
2. **For other sources**: It starts from the source and searches forward, and from the sink backward, finding where they intersect

Sources: [doc/zh/how_to_write_rules.md:383-415](), [doc/en/how_to_write_rules.md:360-392]()

## ConstStringMode

ConstStringMode identifies and analyzes the propagation of specific constant strings in the application. The analysis entry points are the methods containing the target strings.

### Configuration

```json
{
  "ruleName": {
    "ConstStringMode": true,
    "targetStringArr": ["AES", "DES", "*ECB*"],
    "constLen": 16,
    "minLen": 8
  }
}
```

### How ConstStringMode Works

```mermaid
flowchart TD
    Rule["Rule Definition"] --> StringConfig["String Configuration"]
    StringConfig --> TargetArr["targetStringArr: Pattern Matching"]
    StringConfig --> ConstLen["constLen: Multiple of Length"]
    StringConfig --> MinLen["minLen: Minimum Length"]
    
    TargetArr --> StringFinder["Find Matching Strings"]
    ConstLen --> StringFinder
    MinLen --> StringFinder
    
    StringFinder --> Methods["Methods Containing Strings"]
    Methods --> Analysis["Analyze String Propagation"]
    Analysis --> Report["Generate Reports"]
```

ConstStringMode can filter strings based on:
- Patterns in `targetStringArr` (supports wildcards)
- Length requirements (`constLen` and `minLen`)

Unlike other modes, ConstStringMode is not constrained by `traceDepth` - the entry point is always the method containing the target string.

Sources: [doc/zh/how_to_write_rules.md:418-432](), [doc/en/how_to_write_rules.md:395-408](), [src/main/kotlin/net/bytedance/security/app/ruleprocessor/ConstModeProcessor.kt:171-213]()

## ConstNumberMode

ConstNumberMode is similar to ConstStringMode but focuses on numeric constants. It identifies and analyzes the propagation of specific numeric values.

### Configuration

```json
{
  "ruleName": {
    "ConstNumberMode": true,
    "targetNumberArr": [16]
  }
}
```

### How ConstNumberMode Works

```mermaid
flowchart TD
    Rule["Rule Definition"] --> NumberConfig["Number Configuration"]
    NumberConfig --> TargetArr["targetNumberArr: Target Numbers"]
    
    TargetArr --> NumberFinder["Find Matching Numbers"]
    
    NumberFinder --> Methods["Methods Containing Numbers"]
    Methods --> Analysis["Analyze Number Usage"]
    Analysis --> Report["Generate Reports"]
```

Like ConstStringMode, the entry points are methods containing the target numeric constants, and analysis is not constrained by `traceDepth`.

Sources: [doc/zh/how_to_write_rules.md:434-445](), [doc/en/how_to_write_rules.md:410-421](), [src/main/kotlin/net/bytedance/security/app/ruleprocessor/ConstModeProcessor.kt:216-258]()

## APIMode

APIMode is unlike the other modes as it doesn't perform data flow analysis. Instead, it simply identifies the presence of specified API calls within the application.

### Configuration

```json
{
  "ruleName": {
    "APIMode": true,
    "sink": {
      "<android.bluetooth.BluetoothAdapter: * getName(*)>": {},
      "<android.bluetooth.BluetoothDevice: * getAddress(*)>": {},
      "<android.bluetooth.BluetoothDevice: * getName(*)>": {}
    }
  }
}
```

### How APIMode Works

```mermaid
flowchart LR
    Rule["Rule Definition"] --> APISigs["API Signatures"]
    APISigs --> Scanner["App Code Scanner"]
    Scanner --> MatchFinder["Find API Matches"]
    MatchFinder --> Report["Generate Simple Report"]
```

APIMode simply scans the entire application to find occurrences of the specified API signatures and reports their locations without performing taint analysis.

Sources: [doc/zh/how_to_write_rules.md:484-511]()

## Implementation and Processing Flow

The AppShark analysis system processes rules differently based on their mode. The following diagram illustrates the internal processing flow for different analysis modes:

```mermaid
flowchart TD
    Rule["Rule JSON"] --> RuleParser["Rule Parser"]
    RuleParser --> RuleType{"Rule Type"}
    
    RuleType -->|"DirectMode"| DirectProc["DirectModeProcessor"]
    RuleType -->|"SliceMode"| SliceProc["SliceModeProcessor"]
    RuleType -->|"ConstStringMode"| ConstStrProc["ConstStringModeProcessor"]
    RuleType -->|"ConstNumberMode"| ConstNumProc["ConstNumberModeProcessor"]
    RuleType -->|"APIMode"| APIProc["APIModeProcessor"]
    
    DirectProc --> TwoStage["TwoStagePointerAnalyze"]
    SliceProc --> TwoStage
    ConstStrProc --> ConstModeProc["ConstModeProcessor.calcConstValueEntries()"]
    ConstNumProc --> ConstModeProc
    
    ConstModeProc --> TwoStage
    
    TwoStage --> PathFinder["TaintPathFinder"]
    APIProc --> SimpleReport["Simple API Match Report"]
    
    PathFinder --> Reporter["Vulnerability Reporter"]
    SimpleReport --> Reporter
```

Each mode has its own processor class that handles the specific logic for that mode. The `ConstModeProcessor` is a base class for both `ConstStringModeProcessor` and `ConstNumberModeProcessor`, implementing common functionality for constant-based analysis.

Sources: [src/main/kotlin/net/bytedance/security/app/ruleprocessor/ConstModeProcessor.kt:38-271](), [src/main/kotlin/net/bytedance/security/app/ui/ConstExtractModeHtmlWriter.kt:37-86]()

## Advanced Features

### TaintTweak

For non-whole program analysis modes (i.e., not in whole program mode), you can customize the taint propagation behavior for specific rules using `TaintTweak`:

```json
{
  "ruleName": {
    "SliceMode": true,
    "TaintTweak": {
      "MethodSignature": {
        "<android.content.Intent: void <init>(java.lang.String,android.net.Uri,android.content.Context,java.lang.Class)>": {}
      },
      "MethodName": {
        "putCharSequenceArrayListExtra": {}
      }
    }
  }
}
```

This allows blocking taint propagation through specific methods or customizing how taint is propagated for the current rule.

### PrimTypeAsTaint

By default, basic primitive types are not tracked as tainted values. Setting `PrimTypeAsTaint` to `true` allows primitive values derived from sources to be treated as tainted:

```json
{
  "ruleName": {
    "SliceMode": true,
    "PrimTypeAsTaint": true
  }
}
```

### PolymorphismBackTrace

When finding convergence points between sources and sinks in SliceMode, polymorphism is not considered by default. Setting `PolymorphismBackTrace` to `true` enables tracking through polymorphic method calls:

```json
{
  "ruleName": {
    "SliceMode": true,
    "PolymorphismBackTrace": true
  }
}
```

Sources: [doc/zh/how_to_write_rules.md:450-569](), [doc/en/how_to_write_rules.md:423-451]()

## Mode Selection Guidelines

- **Use DirectMode** when you know the entry points and want to control exactly where analysis begins
- **Use SliceMode** when entry points aren't obvious or when there's a long path from entry to relevant code
- **Use ConstStringMode/ConstNumberMode** for focused analysis on specific constants
- **Use APIMode** for quick checks on API usage without data flow analysis

Choose the mode that best balances precision, performance, and coverage for your specific security audit needs.

---

# Page: Source, Sink, and Sanitizer Definition

# Source, Sink, and Sanitizer Definition

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [doc/en/how_to_write_rules.md](doc/en/how_to_write_rules.md)
- [doc/zh/how_to_write_rules.md](doc/zh/how_to_write_rules.md)
- [src/main/kotlin/net/bytedance/security/app/MethodFinder.kt](src/main/kotlin/net/bytedance/security/app/MethodFinder.kt)
- [src/main/kotlin/net/bytedance/security/app/rules/DirectModeRule.kt](src/main/kotlin/net/bytedance/security/app/rules/DirectModeRule.kt)

</details>



## Purpose and Scope

This document explains how to define sources, sinks, and sanitizers in AppShark, the core components that determine how taint analysis identifies potential vulnerabilities in Android applications. Understanding these definitions is essential for creating effective security rules and comprehending how AppShark tracks data flow through applications.

For information about different analysis modes that use these definitions, see [Analysis Modes](#4.1). For details on configuring the AppShark engine, see [Engine Configuration](#5.2).

## Core Concepts Overview

Sources, sinks, and sanitizers form the foundation of AppShark's taint analysis system, defining where sensitive data originates, where it should not flow to, and what conditions can eliminate potential vulnerabilities.

```mermaid
flowchart TD
    subgraph "Taint Analysis Components"
        S["Sources"] --> |"Data originates from"| TP["Taint Propagation"]
        TP --> |"Data flows to"| SI["Sinks"]
        SAN["Sanitizers"] --> |"Can block"| TP
    end

    subgraph "Source Types"
        S --> SR["Return Values"]
        S --> SP["Method Parameters"]
        S --> SF["Object Fields"]
        S --> SC["Constant Strings"]
        S --> SN["New Object Instances"]
    end

    subgraph "Sink Types"
        SI --> SIT["Method this (@this)"]
        SI --> SIP["Method Parameters (p0, p1, p*)"]
        SI --> SIR["Method Return Values"]
    end

    subgraph "Sanitizer Types"
        SAN --> SANT["Top-level Rules (OR)"]
        SANT --> SANS["Secondary Rules (AND)"]
        SANS --> |"Contains"| SANC["Condition Checks"]
    end
```

Sources: [doc/zh/how_to_write_rules.md:58-149](), [doc/en/how_to_write_rules.md:44-135]()

## Source Definition

A source is the origin point of sensitive data in taint analysis. In AppShark, sources represent specific variables where potentially dangerous data enters the application flow.

### Source Types

AppShark supports five primary types of sources:

| Source Type | Description | Rule Definition | Example |
|-------------|-------------|-----------------|---------|
| Method Return | Return value from a method | `"Return": ["<signature>"]` | API call results, user inputs |
| Method Parameter | Parameters passed to a method | `"Param": {"<signature>": ["p0"]}` | Callback parameters |
| Object Field | Fields of an object | `"Field": ["<signature>"]` | System fields, configuration values |
| Constant String | String literals in code | `"ConstString": ["pattern"]` | Hardcoded credentials |
| Object Creation | Newly created objects | `"NewInstance": ["type"]` | New instances of sensitive classes |

### Source Definition Syntax

Sources are defined in JSON format within rule files. The general structure is:

```json
"source": {
  "Return": [
    "<class.name: returnType methodName(paramTypes)>"
  ],
  "Param": {
    "<class.name: returnType methodName(paramTypes)>": ["p0", "p1"]
  },
  "Field": [
    "<class.name: fieldType fieldName>"
  ],
  "ConstString": ["sensitive_string"],
  "NewInstance": ["sensitive.class.Type"]
}
```

### Source Resolution Process

When AppShark processes a rule, it converts all source definitions into concrete variables for tracking:

```mermaid
flowchart LR
    subgraph "Source Definition Processing"
        A["JSON Rule Definition"] --> B["Parse Source Patterns"]
        B --> C["Match Patterns to Code"]
        C --> D["Identify Concrete Variables"]
        D --> E["Start Taint Tracking"]
    end

    subgraph "Pattern Matching Engine"
        F["MethodFinder.checkAndParseMethodSig"] --> |"For method returns"| G["Find matching methods"]
        H["MethodFinder.checkAndParseFieldSignature"] --> |"For fields"| I["Find matching fields"]
        J["Source pattern with wildcards (*)" ] --> |"isMatched()"| K["Resolve concrete methods/fields"]
    end
```

Sources: [src/main/kotlin/net/bytedance/security/app/MethodFinder.kt:30-85](), [doc/zh/how_to_write_rules.md:68-149]()

### Examples of Source Definitions

#### Return Value Source
```json
"source": {
  "Return": [
    "<java.util.zip.ZipEntry: java.lang.String getName()>"
  ]
}
```
This defines the return value of `ZipEntry.getName()` as a source of sensitive data.

#### Method Parameter Source
```json
"source": {
  "Param": {
    "<android.webkit.WebViewClient: android.webkit.WebResourceResponse shouldInterceptRequest(android.webkit.WebView,android.webkit.WebResourceRequest)>": [
      "p1"
    ]
  }
}
```
This marks the second parameter (`WebResourceRequest`) of the `shouldInterceptRequest` method as a source.

#### Field Source
```json
"source": {
  "Field": [
    "<android.provider.CalendarContract: android.net.Uri CONTENT_URI>"
  ]
}
```
This marks the `CONTENT_URI` field of `CalendarContract` as a source.

Sources: [doc/zh/how_to_write_rules.md:90-120](), [doc/en/how_to_write_rules.md:76-106]()

## Sink Definition

Sinks are points where sensitive data should not flow to unless properly handled. They represent potential vulnerability points in the application.

### Sink Components

In AppShark, sinks are defined in terms of specific variables associated with method calls:

| Sink Component | Syntax | Description |
|----------------|--------|-------------|
| this pointer | `"@this"` | The object on which the method is called |
| Method parameters | `"p0"`, `"p1"`, etc. | Specific parameters of a method |
| All parameters | `"p*"` | All parameters of a method |
| Return value | `"return"` | The return value of a method |

### Sink Definition Syntax

Sinks are defined in rule files using the following JSON structure:

```json
"sink": {
  "<method.signature.pattern>": {
    "TaintCheck": [
      "@this", "p0", "p*"
    ],
    "LibraryOnly": true|false
  }
}
```

The `LibraryOnly` field (default: false) specifies that the sink definition only applies if the matching method is in a library specified in the engine configuration.

### Sink Resolution Process

```mermaid
flowchart TD
    A["Sink Definition in JSON"] --> B["Parse Method Signatures"]
    B --> C["Resolve Concrete Methods"]
    C --> D["Identify Target Variables"]
    D --> E["Establish Sink Points"]
    
    subgraph "Pattern Matching"
        F["MethodFinder.checkAndParseMethodSig"] --> G["Wildcard Matching"]
        G --> H["Identify All Matching Methods"]
    end
    
    subgraph "Variable Resolution"
        I["Method Signature"] --> J["Base Object (@this)"]
        I --> K["Parameters (p0, p1, p*)"]
        I --> L["Return Value"]
    end
```

Sources: [doc/zh/how_to_write_rules.md:152-192](), [doc/en/how_to_write_rules.md:138-173]()

### Example of Sink Definition

```json
"sink": {
  "<java.io.FileOutputStream: * <init>(*)>": {
    "TaintCheck": [
      "p*", "@this"
    ]
  },
  "<java.io.FileWriter: * <init>(*)>": {
    "TaintCheck": [
      "p*"
    ]
  }
}
```

This defines that:
1. All parameters and the base object of any `FileOutputStream` constructor are considered sinks
2. All parameters of any `FileWriter` constructor are considered sinks

Sources: [doc/zh/how_to_write_rules.md:163-188](), [doc/en/how_to_write_rules.md:148-168]()

## Sanitizer Definition

Sanitizers represent validation or filtering operations that can make a potentially dangerous data flow safe. They help eliminate false positives in taint analysis.

### Sanitizer Structure and Logic

Sanitizers in AppShark have a hierarchical structure with specific logic:

1. **Top-level rules** (OR relationship): If any top-level sanitizer matches, the path is considered safe
2. **Second-level rules** (AND relationship): All conditions within a second-level sanitizer must match for it to take effect
3. **Sanitizer conditions**: Checks on method calls, parameters, and taint status

```mermaid
flowchart TD
    A["Taint Path Found"] --> B["Check Sanitizers"]
    
    subgraph "Top-level Sanitizers (OR)"
        B --> C["Sanitizer 1"]
        B --> D["Sanitizer 2"]
        B --> E["Sanitizer 3"]
    end
    
    subgraph "Second-level Sanitizers (AND)"
        C --> F["Check 1.1"]
        C --> G["Check 1.2"]
    end
    
    subgraph "Sanitizer Conditions"
        F --> H["TaintCheck"]
        F --> I["Parameter Value Check"]
        F --> J["NotTaint"]
    end
    
    K["Any Top-level Sanitizer Matches?"] --> |"Yes"| L["Path Safe (Filtered)"]
    K --> |"No"| M["Path Unsafe (Reported)"]
```

Sources: [doc/zh/how_to_write_rules.md:196-337](), [doc/en/how_to_write_rules.md:176-335]()

### Sanitizer Definition Syntax

Sanitizers are defined in rule files using the following structure:

```json
"sanitizer": {
  "sanitizerName1": {
    "<method.signature>": {
      "TaintCheck": ["@this", "p0"],
      "p0": ["value_pattern"],
      "NotTaint": ["p1"]
    },
    "<another.method>": {
      "TaintCheck": ["@this"]
    }
  },
  "sanitizerName2": {
    "<method.signature>": {
      "TaintCheck": ["@this"]
    }
  }
}
```

### Sanitizer Components

| Component | Purpose | Example |
|-----------|---------|---------|
| TaintCheck | Variables that must be tainted | `"TaintCheck": ["@this"]` |
| NotTaint | Variables that must not be tainted | `"NotTaint": ["p1"]` |
| Parameter value | Expected parameter value | `"p0": ["../"]` |

### Example Sanitizer for ZIP Slip Vulnerability

```json
"sanitizer": {
  "containsDotdot": {
    "<java.lang.String: boolean contains(java.lang.CharSequence)>": {
      "TaintCheck": [
        "@this"
      ],
      "p0": [
        "..*"
      ]
    }
  },
  "getCanonicalPath": {
    "<java.io.File: java.lang.String getCanonicalPath()>": {
      "TaintCheck": [
        "@this"
      ]
    }
  }
}
```

This sanitizer definition has two top-level rules:
1. `containsDotdot`: Checks if a tainted string is being checked for `"../"` characters (directory traversal)
2. `getCanonicalPath`: Checks if `getCanonicalPath()` is called on a tainted File object

If either of these conditions is met along a taint path, the path is considered secure and filtered out of the results.

Sources: [doc/zh/how_to_write_rules.md:199-285](), [doc/en/how_to_write_rules.md:180-272]()

## Rule Integration and Example

The following shows how sources, sinks, and sanitizers come together in a complete rule for detecting ZIP Slip vulnerabilities:

```json
{
  "unZipSlip": {
    "SliceMode": true,
    "traceDepth": 8,
    "desc": {
      "name": "unZipSlip",
      "category": "FileRisk",
      "detail": "ZIP Slip vulnerability that enables path traversal attacks"
    },
    "source": {
      "Return": [
        "<java.util.zip.ZipEntry: java.lang.String getName()>"
      ]
    },
    "sink": {
      "<java.io.FileOutputStream: * <init>(*)>": {
        "TaintCheck": [
          "p*", "@this"
        ]
      }
    },
    "sanitizer": {
      "containsDotdot": {
        "<java.lang.String: boolean contains(java.lang.CharSequence)>": {
          "TaintCheck": [
            "@this"
          ],
          "p0": [
            "..*"
          ]
        }
      }
    }
  }
}
```

This rule:
1. Sets the source as return values from `ZipEntry.getName()`
2. Sets sinks as parameters and the base object of `FileOutputStream` constructors
3. Defines a sanitizer that filters out paths where the tainted string is checked for "../" sequences

Sources: [doc/zh/how_to_write_rules.md:182-262](), [doc/en/how_to_write_rules.md:181-242]()

## Taint Flow Analysis Process

The following diagram illustrates how AppShark processes sources, sinks, and sanitizers during taint analysis:

```mermaid
sequenceDiagram
    participant R as Rule JSON
    participant S as Source Resolver
    participant T as Taint Tracker
    participant K as Sink Resolver
    participant P as Path Finder
    participant F as Sanitizer Filter
    participant Rep as Report Generator

    R->>S: Define sources
    R->>K: Define sinks
    R->>F: Define sanitizers
    
    S->>T: Identify source variables
    T->>T: Track taint propagation
    K->>T: Identify sink variables
    
    T->>P: Provide taint information
    P->>P: Find paths from sources to sinks
    P->>F: Provide candidate paths
    
    F->>F: Apply sanitizer rules
    F->>Rep: Provide filtered vulnerability paths
    Rep->>Rep: Generate vulnerability reports
```

Sources: [doc/zh/how_to_write_rules.md:16-21](), [doc/en/how_to_write_rules.md:3-7]()

## Pattern Matching System

AppShark uses a sophisticated pattern matching system to resolve sources, sinks, and sanitizers from rule definitions to concrete code elements.

```mermaid
classDiagram
    class MethodFinder {
        +isMatched(pattern, target)
        +checkAndParseMethodSig(methodSig)
        +checkAndParseFieldSignature(fieldSig)
        -getClassesByName(className)
    }

    class PatternMatcher {
        +wildcardMatching(*)
        +exactMatching()
        +classHierarchyMatching()
    }
    
    class RuleResolution {
        +resolveSource()
        +resolveSink()
        +resolveSanitizer()
    }
    
    MethodFinder --> PatternMatcher: uses
    RuleResolution --> MethodFinder: uses
```

The pattern matching system supports:
- Exact matching: `<com.example.Class: void method()>`
- Wildcard matching: `<com.example.*: * method(*)>`
- Class hierarchy matching: automatically includes subclasses of specified classes

Sources: [src/main/kotlin/net/bytedance/security/app/MethodFinder.kt:38-67](), [src/main/kotlin/net/bytedance/security/app/MethodFinder.kt:68-166]()

## Best Practices

When defining sources, sinks, and sanitizers for AppShark rules:

1. **Be precise with sources:** Target specific sensitive data sources to reduce false positives
2. **Cover all relevant sinks:** Include all potential vulnerability points
3. **Define appropriate sanitizers:** Understand validation patterns in your application to eliminate false positives
4. **Use wildcard matching wisely:** Overly broad patterns can impact performance and precision
5. **Test and refine rules:** Iteratively improve rules based on analysis results

Sources: [doc/zh/how_to_write_rules.md:13-16](), [doc/en/how_to_write_rules.md:3-7]()

---

# Page: Usage and Configuration

# Usage and Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [README.md](README.md)
- [appshark-lark.png](appshark-lark.png)
- [config/config.json5](config/config.json5)
- [doc/en/overview.md](doc/en/overview.md)
- [doc/en/startup.md](doc/en/startup.md)
- [doc/zh/startup.md](doc/zh/startup.md)
- [run.sh](run.sh)
- [src/main/kotlin/net/bytedance/security/app/EngineInfo.kt](src/main/kotlin/net/bytedance/security/app/EngineInfo.kt)

</details>



This document provides a comprehensive guide on how to set up, configure, and run AppShark for detecting security vulnerabilities in Android applications. It covers the basic setup requirements, configuration options, execution steps, and analysis configuration to help you effectively use the AppShark static analysis platform.

For information about the core architecture of AppShark, see [Core Architecture](#2). For details about defining custom rules, see [Rule Definition](#4).

## Prerequisites

Before running AppShark, ensure your environment meets the following requirements:

- **Java Development Kit (JDK) 11** - AppShark is specifically tested with JDK 11 and may not work properly with other versions due to dependency compatibility issues.
- **Sufficient Memory** - Analyzing large applications requires significant memory resources, particularly for whole-program analysis.

Sources: [README.md:18-22]()

## Installation

AppShark can be built from source using Gradle or downloaded as a pre-built JAR file.

### Building from Source

```bash
# Clone the repository
git clone https://github.com/bytedance/appshark

# Navigate to the project directory
cd appshark

# Build the project
./gradlew build -x test
```

After building, the JAR file will be located at `build/libs/AppShark-0.1.2-all.jar`.

Sources: [README.md:24-33]()

## Configuration File

AppShark uses a JSON5 configuration file to specify analysis parameters. A minimal configuration file only requires the path to the APK file, but additional options can be specified for more control over the analysis process.

### Basic Configuration

Here's a minimal configuration file example:

```json
{
  "apkPath": "/path/to/your/app.apk"
}
```

### Complete Configuration Options

The following table lists all available configuration options:

| Option | Type | Description | Default |
|--------|------|-------------|---------|
| `apkPath` | String | Path to the APK file to analyze | *Required* |
| `out` | String | Directory for output results | `"out"` |
| `rules` | String | Comma-separated list of rule files to apply | All JSON files in `rulePath` |
| `rulePath` | String | Directory containing rule files | `"./config/rules"` |
| `debugRule` | String | Rule name to enable detailed logging for debugging | *None* |
| `logLevel` | Integer | Detail level for logging (0-4) | `1` |
| `javaSource` | Boolean | Include decompiled Java code in results | `false` |
| `maxPointerAnalyzeTime` | Integer | Timeout in seconds for pointer analysis from an entry point | `60` |
| `callBackTimeOut` | Integer | Timeout in seconds for callback analysis | `60` |
| `waitTimeForAndroidEnvironment` | Integer | Timeout in seconds for setting up Android environment | `60` |
| `maxPathLength` | Integer | Maximum length of vulnerability paths to report | `40` |
| `skipAnalyzeClasses` | String | Comma-separated list of classes to skip during analysis | *None* |

Sources: [README.md:42-60](), [config/config.json5:1-22]()

## Configuration Workflow

The following diagram illustrates how configuration is processed by AppShark:

```mermaid
flowchart TD
    A["config.json5"] --> B["ArgumentConfig"]
    B --> C["StaticAnalyzeMain"]
    
    C --> D["Initialize Components"]
    D --> E["Parse APK"]
    E --> F["Load Rules"]
    F --> G["Create PreAnalyzeContext"]
    
    G --> H{"Analysis Mode"}
    H -->|Whole Program| I["WholeProcessAnalyzeWrapper"]
    H -->|Slice Based| J["SliceAnalyzeWrapper"]
    
    I --> K["TwoStagePointerAnalyze"]
    J --> K
    
    K --> L["TaintPathFinder"]
    L --> M["OutputSecResults"]
    M --> N["results.json"]
    
    classDef configFile fill:#f9f9f9,stroke:#999
    class A configFile
```

Sources: [README.md:36-41]()

## Analysis Modes

AppShark supports different analysis modes to balance accuracy and performance:

### Whole Program Analysis

This mode analyzes the entire application, providing the most comprehensive results but requiring more time and resources.

### Slice-Based Analysis

This mode focuses only on the code relevant to specific sources and sinks, significantly improving performance for large applications.

### Constant String/Number Mode

This mode focuses on specific constant values that may indicate vulnerabilities.

The analysis mode is determined by the rule definition. For more information about rule types, see [Analysis Modes](#4.1).

Sources: [README.md:57-60]()

## Running AppShark

You can run AppShark by executing the JAR file with your configuration file as an argument:

```bash
java -jar AppShark-0.1.2-all.jar path/to/your/config.json5
```

For systems requiring specific Java environments, you may need to set JAVA_HOME:

```bash
export JAVA_HOME=/path/to/jdk11
export PATH=$JAVA_HOME/bin:$PATH
java -jar AppShark-0.1.2-all.jar config/config.json5
```

Sources: [README.md:36-41](), [run.sh:1-4]()

## Execution Process

The following diagram illustrates the execution flow of AppShark:

```mermaid
sequenceDiagram
    participant User
    participant AppShark
    participant APK as "APK Processor"
    participant Rules as "Rules Engine"
    participant Analyzer as "Pointer Analyzer"
    participant PathFinder as "Taint Path Finder"
    participant Results as "Results Generator"
    
    User->>AppShark: java -jar AppShark.jar config.json5
    AppShark->>APK: Parse APK
    APK->>AppShark: APK Components & Code
    AppShark->>Rules: Load Rules
    Rules->>AppShark: Taint Rules
    AppShark->>Analyzer: Initialize Analysis
    
    Analyzer->>Analyzer: Two-Stage Pointer Analysis
    Analyzer->>PathFinder: Analysis Context
    PathFinder->>PathFinder: Find Taint Paths
    PathFinder->>Results: Vulnerability Paths
    Results->>User: results.json and HTML reports
```

Sources: [README.md:66-146](), [doc/en/startup.md:1-27]()

## Performance Tuning

AppShark provides several configuration options to tune performance based on your requirements and available resources:

### Timeout Settings

- `maxPointerAnalyzeTime`: Limits the time spent on pointer analysis for an entry point.
- `callBackTimeOut`: Limits the time spent analyzing callback methods.
- `waitTimeForAndroidEnvironment`: Limits the time spent initializing the Android environment.

### Analysis Scope Limitations

- `maxPathLength`: Restricts the reported paths to a manageable length.
- `skipAnalyzeClasses`: Excludes specified classes from the analysis to reduce scope.

### Memory Usage

AppShark can be memory-intensive for large applications. You can adjust Java heap size using the `-Xmx` parameter:

```bash
java -Xmx8g -jar AppShark-0.1.2-all.jar config/config.json5
```

Sources: [README.md:57-60]()

## Configuration Component Architecture

The following diagram shows the relationship between configuration components and the analysis system:

```mermaid
classDiagram
    class ArgumentConfig {
        +String apkPath
        +String out
        +String rules
        +String rulePath
        +String debugRule
        +int logLevel
        +boolean javaSource
        +int maxPointerAnalyzeTime
        +parseConfig(String configPath)
    }
    
    class StaticAnalyzeMain {
        +main(String[] args)
        +init()
        +run()
    }
    
    class TaintConfig {
        +String[] sourceRules
        +String[] sinkRules
        +String[] sanitizerRules
    }
    
    class AnalyzeConfig {
        +WholeProcessMode
        +SliceMode
        +ConstStringMode
        +setAnalysisMode(String mode)
    }
    
    class AnalysisResult {
        +List vulnerabilities
        +generateReport()
    }
    
    ArgumentConfig --> StaticAnalyzeMain
    StaticAnalyzeMain --> TaintConfig
    StaticAnalyzeMain --> AnalyzeConfig
    StaticAnalyzeMain --> AnalysisResult
```

## Common Configuration Scenarios

### Basic Vulnerability Scanning

For a quick scan with default settings:

```json
{
  "apkPath": "/path/to/your/app.apk",
  "out": "output_folder"
}
```

### Focused Rule Analysis

To scan with specific rules only:

```json
{
  "apkPath": "/path/to/your/app.apk",
  "rules": "fileRisk.json,webviewRisk.json",
  "out": "output_folder"
}
```

### Debugging Configuration

For troubleshooting a specific rule:

```json
{
  "apkPath": "/path/to/your/app.apk",
  "debugRule": "unZipSlip",
  "logLevel": 3,
  "javaSource": true,
  "out": "debug_output"
}
```

### Large Application Analysis

For analyzing large applications with resource constraints:

```json
{
  "apkPath": "/path/to/your/app.apk",
  "maxPointerAnalyzeTime": 120,
  "maxPathLength": 30,
  "skipAnalyzeClasses": "com.google.android,androidx",
  "out": "large_app_analysis"
}
```

Sources: [config/config.json5:1-22]()

## Results Interpretation

After running AppShark, the analysis results are stored in the specified output directory. The main results file is `results.json`, which contains detailed information about detected vulnerabilities.

For more information about the results format and how to interpret findings, see [Results and Reporting](#6).

Sources: [README.md:66-146](), [doc/en/startup.md:25-27]()

## Troubleshooting

If you encounter issues with AppShark configuration or execution, see [Troubleshooting and FAQ](#8) for common problems and solutions.

Common issues include:
- JDK compatibility problems (use JDK 11 specifically)
- Memory limitations for large applications
- Timeouts during analysis
- Rule parsing errors

Sources: [README.md:18-22]()

---

# Page: Command Line Interface

# Command Line Interface

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [doc/en/overview.md](doc/en/overview.md)
- [doc/en/startup.md](doc/en/startup.md)
- [doc/zh/startup.md](doc/zh/startup.md)
- [run.sh](run.sh)
- [src/main/kotlin/net/bytedance/security/app/EngineInfo.kt](src/main/kotlin/net/bytedance/security/app/EngineInfo.kt)
- [src/main/kotlin/net/bytedance/security/app/StaticAnalyzeMain.kt](src/main/kotlin/net/bytedance/security/app/StaticAnalyzeMain.kt)

</details>



This document describes how to use AppShark's command-line interface, including syntax, required parameters, execution process, and common usage patterns. For detailed information about advanced engine configuration options, see [Engine Configuration](#5.2).

## Basic Command Syntax

AppShark is executed through a Java command that references the AppShark JAR file and a configuration file in JSON5 format:

```
java -jar AppShark-0.1.2-all.jar config/config.json5
```

If executed without arguments, AppShark will display basic usage information:

```
Usage: java -jar appshark.jar config.json5
```

Sources: [src/main/kotlin/net/bytedance/security/app/StaticAnalyzeMain.kt:82-86]()

## Command Line Execution Process

When AppShark is launched from the command line, it follows this execution sequence:

```mermaid
flowchart TD
    A["Command Line Input"] --> B{"Arguments Provided?"}
    B -->|No| C["Display Usage Instructions"]
    B -->|Yes| D["Parse Configuration File"]
    D --> E["Create ArgumentConfig Object"]
    E --> F["Merge with Default Config"]
    F --> G["Set Log Level"]
    G --> H["Initialize Analysis Engine"]
    H --> I["Parse APK"]
    I --> J["Load Rules"]
    J --> K["Create Analysis Context"]
    K --> L{"Analysis Mode"}
    L -->|"Whole Program"| M["WholeProcessMode Analysis"]
    L -->|"Slice Based"| N["SliceMode Analysis"]
    M --> O["Build Call Graph"]
    N --> O
    O --> P["Solve Analysis"]
    P --> Q["Generate Results"]
    Q --> R["Exit"]
```

Sources: [src/main/kotlin/net/bytedance/security/app/StaticAnalyzeMain.kt:82-105](), [src/main/kotlin/net/bytedance/security/app/StaticAnalyzeMain.kt:35-78]()

## Configuration File Structure

AppShark requires a JSON5 configuration file that specifies the analysis parameters. Here's the structure of a basic configuration:

```json
{
  "apkPath": "/absolute/path/to/app.apk",
  "rules": ["rule1", "rule2", "rule3"],
  "outPath": "out",
  "supportFragment": true,
  "configPath": "config",
  "logLevel": "INFO",
  "libraryPackage": ["com.library.package"]
}
```

### Key Configuration Parameters

| Parameter | Description | Required | Default |
|-----------|-------------|----------|---------|
| `apkPath` | Absolute path to the APK file to analyze | Yes | None |
| `rules` | List of rule names to apply (must exist in the rules directory) | Yes | None |
| `outPath` | Directory to store analysis results | No | `"out"` |
| `supportFragment` | Whether to support Fragment analysis | No | `true` |
| `configPath` | Path to the config directory containing rules and tools | No | `"config"` |
| `logLevel` | Logging level (DEBUG, INFO, WARN, ERROR) | No | `"INFO"` |
| `libraryPackage` | List of package names to be treated as libraries | No | `[]` |

Sources: [src/main/kotlin/net/bytedance/security/app/StaticAnalyzeMain.kt:87-92]()

## Configuration Processing

The configuration file undergoes the following processing when AppShark is launched:

```mermaid
classDiagram
    class "Command Line" {
        +config.json5 path
    }
    
    class "Configuration File" {
        +apkPath
        +rules
        +outPath
        +supportFragment
        +configPath
        +logLevel
        +libraryPackage
    }
    
    class "ArgumentConfig" {
        +apkPath: String
        +rules: List~String~
        +outPath: String
        +supportFragment: Boolean
        +configPath: String
        +logLevel: String
        +libraryPackage: List~String~
    }
    
    class "StaticAnalyzeMain" {
        +startAnalyze(ArgumentConfig)
        +main(String[])
    }
    
    "Command Line" --> "Configuration File" : reads
    "Configuration File" --> "ArgumentConfig" : parsed into
    "ArgumentConfig" --> "StaticAnalyzeMain" : used by
```

Sources: [src/main/kotlin/net/bytedance/security/app/StaticAnalyzeMain.kt:87-92]()

## Execution Steps

When you run AppShark with a configuration file, it performs the following operations:

1. **Read Configuration**: Reads and parses the JSON5 configuration file
2. **Initialize Soot**: Sets up the Soot analysis framework with the APK and platform libraries
3. **Parse APK**: Extracts code, resources, and manifest information from the APK
4. **Load Rules**: Loads the specified vulnerability detection rules
5. **Create Analysis Context**: Builds the analysis context based on rules and APK information
6. **Load Dynamic Components**: Processes dynamic receivers and fragment-related code if enabled
7. **Build Call Graph**: Constructs a call graph for analysis
8. **Perform Analysis**: Conducts the analysis based on the specified rules
9. **Generate Results**: Creates vulnerability reports in the output directory

Sources: [src/main/kotlin/net/bytedance/security/app/StaticAnalyzeMain.kt:35-78]()

## Example Usage

Basic usage example:

```bash
java -jar AppShark-0.1.2-all.jar config/config.json5
```

Example with increased Java heap size for large applications:

```bash
java -Xmx8g -jar AppShark-0.1.2-all.jar config/config.json5
```

Using a shell script to run AppShark:

```bash
#!/bin/bash
export JAVA_HOME=/path/to/java11
export PATH=/path/to/java11/bin:$PATH
java -jar build/libs/AppShark-0.1.2-all.jar config/config.json5
```

Sources: [run.sh:1-4](), [doc/en/startup.md:21-23]()

## Step-by-Step Analysis Process

The following diagram shows the detailed internal analysis process that AppShark performs during execution:

```mermaid
sequenceDiagram
    participant CLI as "Command Line"
    participant Main as "StaticAnalyzeMain"
    participant Soot as "Soot Framework"
    participant APK as "APK Parser"
    participant Rules as "Rules Engine"
    participant Context as "AnalyzeContext"
    participant Analysis as "Analysis Engine"
    participant Results as "Result Generator"
    
    CLI->>Main: Execute with config.json5
    Main->>Main: Parse Configuration
    Main->>Soot: Initialize Soot
    Main->>APK: parseApk()
    Note over APK: Extract manifest, components, decompile with jadx
    Main->>Rules: loadRules()
    Main->>Context: createContext()
    alt doWholeProcessMode == true
        Main->>Analysis: createWholeProgramAnalyze()
    end
    Main->>APK: loadDynamicRegisterReceiver()
    opt supportFragment == true
        Main->>Context: processFragmentEntries()
    end
    Main->>APK: initLifeCycle()
    Main->>Context: buildCustomClassCallGraph()
    Main->>Rules: parseRules()
    Main->>Analysis: solve()
    Analysis->>Results: Generate Results
```

Sources: [src/main/kotlin/net/bytedance/security/app/StaticAnalyzeMain.kt:35-78]()

## Output Location and Format

After analysis completes, AppShark generates the following outputs in the specified output directory:

1. `results.json`: A comprehensive list of all detected vulnerabilities
2. HTML reports: Detailed reports for each detected vulnerability with source code context

For more information about the report format and how to interpret the results, see [Vulnerability Report Format](#6.1).

Sources: [doc/en/startup.md:25-27]()

## Requirements

AppShark requires:

- Java Runtime Environment (JRE) or Java Development Kit (JDK) version 11
- Sufficient memory to analyze the target APK (for large applications, you may need to increase Java's heap size using the `-Xmx` option)

Sources: [doc/en/startup.md:5]()

## Troubleshooting Common Issues

| Issue | Possible Cause | Solution |
|-------|---------------|----------|
| Configuration file not found | Incorrect path to config file | Verify the path is correct and the file exists |
| Out of memory error | APK too large or complex for default heap size | Increase Java heap size with `-Xmx` option (e.g., `-Xmx8g`) |
| Rules not found | Incorrect rule names or missing rule files | Verify rule names and check the rules directory under configPath |
| Analysis timeout | Very large application or complex analysis | Adjust timeout settings in configuration |
| Invalid APK file | Corrupted or invalid APK | Verify the APK file is valid |

Sources: [src/main/kotlin/net/bytedance/security/app/StaticAnalyzeMain.kt:101-103]()

---

# Page: Engine Configuration

# Engine Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [config/config.json5](config/config.json5)
- [doc/zh/EngineConfig.md](doc/zh/EngineConfig.md)
- [doc/zh/argument.md](doc/zh/argument.md)
- [doc/zh/faq.md](doc/zh/faq.md)
- [doc/zh/how_to_find_compliance_problem_use_appshark.md](doc/zh/how_to_find_compliance_problem_use_appshark.md)
- [doc/zh/result.md](doc/zh/result.md)

</details>



Engine Configuration in AppShark controls how the static analysis engine performs taint analysis on Android applications. This page documents the configuration options that affect analysis behavior, performance, and results. For information about command-line interface options, see [Command Line Interface](#5.1).

## Configuration System Overview

AppShark uses two distinct configuration systems that work together:

1. **Runtime Configuration** (config.json5) - App-specific settings for each analysis run
2. **Engine Configuration** (EngineConfig.json5) - Global settings that apply to all analyses

```mermaid
flowchart TB
    subgraph "Configuration System"
        ConfigFile["config.json5"]
        EngineConfig["EngineConfig.json5"]
    end
    
    subgraph "Analysis Pipeline"
        PreProcess["Preprocessing"]
        PtrAnalysis["Pointer Analysis"]
        TaintAnalysis["Taint Analysis"]
        PathFinding["Path Finding"]
        ResultGen["Results Generation"]
        
        PreProcess --> PtrAnalysis --> TaintAnalysis --> PathFinding --> ResultGen
    end
    
    ConfigFile -->|"APK Path, Rules"| PreProcess
    ConfigFile -->|"Analysis Mode,\nThread Count"| PtrAnalysis
    ConfigFile -->|"Max Path Length"| PathFinding
    ConfigFile -->|"Output Settings"| ResultGen
    
    EngineConfig -->|"IgnoreList,\nLibrary Definitions"| PreProcess
    EngineConfig -->|"Pointer Flow Rules"| PtrAnalysis
    EngineConfig -->|"Variable Flow Rules"| TaintAnalysis
```

Sources: [doc/zh/argument.md:15-16](), [doc/zh/EngineConfig.md:13-15]()

## Runtime Configuration (config.json5)

The runtime configuration controls a specific analysis run. Here's an example configuration file:

```json
{
  "apkPath": "/path/to/app.apk",
  "rules": "unZipSlip,fileWrite",
  "out": "results",
  "javaSource": true,
  "logLevel": 1
}
```

### Required Parameters

Parameter | Description
--------- | -----------
apkPath | Absolute path to the APK file to be analyzed
rules | Comma-separated list of rule names to apply (omit to use all rules)

### Optional Parameters

Parameter | Default Value | Description
--------- | ------------- | -----------
out | "out" | Output directory for results
rulePath | "lib/rules" | Directory containing rule files
logLevel | 1 (INFO) | Log level: 0=DEBUG, 1=INFO, 2=WARN, 3=ERROR
javaSource | false | Include decompiled Java source in results
maxThread | 2 | Number of threads for parallel analysis
maxPointerAnalyzeTime | (varies) | Maximum time (seconds) for pointer analysis
wholeProcessMode | false | Perform whole-program analysis instead of sliced analysis
maxPathLength | (varies) | Maximum length of reported taint paths
supportFragment | false | Process Fragment lifecycle methods
skipAnalyzeNonRelatedMethods | false | Skip methods not related to sources/sinks
skipPointerPropagationForLibraryMethod | true | Skip pointer propagation for library methods
ruleMaxAnalyzer | 5000 | Maximum number of analyzer objects per rule
sdkPath | "tools/platforms" | Android SDK platform directory
toolsPath | "tools" | Directory containing jadx and other tools
CallBackEnhance | (varies) | Enhance callback method detection

Sources: [doc/zh/argument.md:18-136](), [config/config.json5:1-22]()

## Analysis Mode Configuration

The most important performance and precision trade-off comes from the analysis mode configuration.

```mermaid
flowchart TD
    subgraph "Analysis Mode Decision"
        Config["config.json5"]
        Config -->|"wholeProcessMode=true"| WholeProgram["Whole Program Analysis"]
        Config -->|"wholeProcessMode=false"| SliceMode["Slice-Based Analysis"]
    end
    
    subgraph "Analysis Characteristics"
        WholeProgram -->|"Pros"| WholePrecision["Higher Precision"]
        WholeProgram -->|"Cons"| WholePerformance["Lower Performance\nSingle-threaded\nHigher Memory Usage"]
        
        SliceMode -->|"Pros"| SlicePerformance["Higher Performance\nMulti-threaded\nLower Memory Usage"]
        SliceMode -->|"Cons"| SlicePrecision["May Miss Some Paths"]
    end
```

### Whole Program Mode

When `wholeProcessMode` is set to `true`, AppShark analyzes the entire application code, regardless of its relation to sources and sinks. This provides higher precision but:

- Significantly increases analysis time
- Forces single-threaded pointer analysis
- Increases memory usage
- Can lead to out-of-memory errors for large apps

Example use case: Small applications where maximum precision is required.

### Slice-Based Mode

When `wholeProcessMode` is set to `false` (default), AppShark performs sliced analysis:

- Analyzes only code that may be related to sources and sinks
- Enables multi-threaded analysis
- Reduces memory usage
- Faster analysis time

Example use case: Large applications or when analysis time is constrained.

Sources: [doc/zh/argument.md:86-106]()

## Pointer Analysis Configuration

Pointer analysis determines how objects may be referenced in the code, which is critical for taint tracking.

```mermaid
graph TD
    subgraph "Pointer Analysis Config"
        MaxTime["maxPointerAnalyzeTime"]
        ThreadCount["maxThread"]
        LibMethod["skipPointerPropagationForLibraryMethod"]
    end
    
    MaxTime -->|"Controls"| Timeout["Analysis Timeout"]
    ThreadCount -->|"Controls"| Parallelism["Parallelism Level"]
    LibMethod -->|"Controls"| LibraryHandling["Library Method Handling"]
    
    subgraph "Impact"
        Timeout -->|"Too Low"| MissedPaths["Missed Taint Paths"]
        Timeout -->|"Too High"| ResourceUsage["Excessive Resource Usage"]
        
        Parallelism -->|"Too Low"| SlowAnalysis["Slow Analysis"]
        Parallelism -->|"Too High"| MemoryPressure["Memory Pressure"]
        
        LibraryHandling -->|"true"| Performance["Better Performance"]
        LibraryHandling -->|"false"| Precision["Better Precision"]
    end
```

### Key Configuration Parameters:

- **maxPointerAnalyzeTime**: The maximum time (in seconds) to spend on pointer analysis. If analysis exceeds this time, it will be terminated, which may result in missed paths but prevents excessive resource usage.

- **maxThread**: Controls the number of parallel analysis threads. Default is 2.
  - Higher values: Faster analysis but increased memory usage
  - Lower values: Slower analysis but reduced memory usage
  - Recommended setting: Number of CPU cores

- **skipPointerPropagationForLibraryMethod**: Determines whether to use simplified models for library methods (true) or analyze their actual implementation (false).

Sources: [doc/zh/argument.md:39-41](), [doc/zh/argument.md:47-51](), [doc/zh/argument.md:132-186]()

## Deep Engine Configuration (EngineConfig.json5)

The EngineConfig.json5 file provides deeper control over the analysis engine's behavior. This configuration is more stable and applies to all analyses, unlike the runtime configuration which varies per analysis run.

> **Warning**: Do not modify EngineConfig.json5 unless you fully understand its purpose, as incorrect configuration can lead to analysis errors.

Sources: [doc/zh/EngineConfig.md:13-15]()

### IgnoreList Configuration

The IgnoreList section specifies methods that should be ignored during analysis, reducing noise and improving performance.

```json
"IgnoreList": {
  "PackageName": [
    "com.google.gson"
  ],
  "MethodName": [
    "toString"
  ],
  "MethodSignature": [
    "<java.lang.StringBuilder: java.lang.StringBuilder append(java.lang.String)>"
  ]
}
```

Three matching mechanisms are available:
- **PackageName**: Ignore all methods in the specified package
- **MethodName**: Ignore all methods with the specified name
- **MethodSignature**: Ignore specific methods by their full signature

Sources: [doc/zh/EngineConfig.md:17-22]()

### Callback Configuration

The Callback section defines automatic method invocations when instances of specific classes are created. This helps analyze anonymous inner classes and event handlers.

```json
"Callback": {
  "java.lang.Runnable": [
    "void run()"
  ]
}
```

When an instance of `java.lang.Runnable` is created, the analysis will automatically consider that its `run()` method is called, similar to inserting a `r.run()` statement after the instantiation.

Sources: [doc/zh/EngineConfig.md:23-39]()

### Library Definition

The Library section defines packages that should be treated as library code, affecting how they're analyzed:

```json
"Library": [
  "java.",
  "javax.",
  "android."
]
```

Effects of library designation:
1. Library code is excluded from call graph construction
2. Sources and sinks have different behavior when marked as `LibraryOnly`
3. Library methods use PointerFlowRule and VariableFlowRule instead of analyzing implementation

Sources: [doc/zh/EngineConfig.md:41-48]()

### Pointer Flow Rules

PointerFlowRule defines how object references flow through library methods without analyzing their implementation. This improves performance while maintaining reasonable precision.

```mermaid
flowchart LR
    subgraph "Pointer Flow Example"
        direction LR
        Map["Map m"]
        KeySet["Set s"]
        Map -->|"keySet()"| KeySet
        
        subgraph "PointerFlowRule"
            direction TB
            Rule["@this.data->ret"]
            InputS["Inputs: @this.data"]
            OutputS["Outputs: ret"]
            
            Rule --> InputS
            Rule --> OutputS
        end
    end
```

Key concepts in pointer flow rules:
- **@this**: The object instance on which the method is called
- **ret**: The return value of the method
- **p0, p1, ...**: Method parameters
- **@this.data**: A virtual field representing all fields of the this object
- **I**: Input objects in the flow relationship
- **O**: Output objects in the flow relationship

Example: For `Map.keySet()`, the rule `@this.data->ret` means the returned Set contains references to all objects in the Map's fields.

Sources: [doc/zh/EngineConfig.md:50-88]()

### Variable Flow Rules

VariableFlowRule defines how taint flows through library methods:

```json
"<java.util.Map: java.lang.Object remove(java.lang.Object)>": {
  "@this.data->ret": {
    "I": [
      "@this.data"
    ],
    "O": [
      "ret"
    ]
  }
}
```

Unlike PointerFlowRule, VariableFlowRule has default behaviors:
- InstantDefault: Default taint propagation rules
- InstantSelfDefault: Default taint propagation when caller and callee have same this reference

These rules control how taint is propagated through method calls without analyzing method implementations.

Sources: [doc/zh/EngineConfig.md:89-150]()

## Performance Tuning

### Memory Management

When analyzing large applications, AppShark may require significant memory. If you encounter out-of-memory errors, you can increase the Java heap size:

```bash
java -Xmx32g -jar AppShark.jar config.json
```

Signs that you need to increase memory:
- Java heap space errors
- Extremely slow analysis performance
- Analysis termination without results

Sources: [doc/zh/faq.md:76-77]()

### Thread Count Optimization

The `maxThread` parameter controls parallelism during analysis:

- **Default**: 2 threads
- **CPU-bound machines**: Set to number of CPU cores
- **Memory-constrained machines**: Reduce to 1 to minimize memory usage
- **Large applications**: Consider increasing if CPU utilization is low

Sources: [doc/zh/argument.md:47-51](), [doc/zh/faq.md:69-71]()

### Analysis Time Control

To prevent excessive analysis time:

1. Use `maxPointerAnalyzeTime` to limit pointer analysis duration
2. Use slice-based analysis (default) instead of whole program analysis
3. Enable `skipAnalyzeNonRelatedMethods` to focus only on relevant methods
4. Enable `skipPointerPropagationForLibraryMethod` (default) to use simplified models for library code

Sources: [doc/zh/argument.md:39-41](), [doc/zh/argument.md:86-106](), [doc/zh/argument.md:108-131](), [doc/zh/argument.md:132-186]()

## Common Configuration Challenges

### Performance Issues

Problem | Configuration Solution
------- | ----------------------
Analysis takes too long | 1. Use slice-based analysis (default)<br>2. Increase `maxThread`<br>3. Set reasonable `maxPointerAnalyzeTime`
Memory usage too high | 1. Reduce `maxThread`<br>2. Run with larger Java heap size (`-Xmx` parameter)<br>3. Avoid whole program analysis
Too many paths reported | 1. Reduce `maxPathLength`<br>2. Improve rule specificity

### Analysis Accuracy Issues

Problem | Configuration Solution
------- | ----------------------
Missing expected paths | 1. Try whole program analysis (`wholeProcessMode=true`)<br>2. Increase `maxPointerAnalyzeTime`<br>3. Set `skipPointerPropagationForLibraryMethod=false`
Too many false positives | 1. Add sanitizers to your rules<br>2. Use slice-based analysis (default)<br>3. Improve rule specificity

Sources: [doc/zh/faq.md:63-72](), [doc/zh/faq.md:76-78]()

## Configuration Examples

### High-Performance Configuration

For large applications where analysis speed is prioritized:

```json
{
  "apkPath": "/path/to/large.apk",
  "rules": "rule1,rule2",
  "maxThread": 8,
  "skipAnalyzeNonRelatedMethods": true,
  "maxPointerAnalyzeTime": 300
}
```

### High-Precision Configuration

For small applications where analysis precision is critical:

```json
{
  "apkPath": "/path/to/small.apk",
  "rules": "rule1,rule2",
  "wholeProcessMode": true,
  "skipPointerPropagationForLibraryMethod": false,
  "javaSource": true
}
```

Sources: [config/config.json5:1-22](), [doc/zh/argument.md:86-106]()

---

# Page: Results and Reporting

# Results and Reporting

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [README.md](README.md)
- [appshark-lark.png](appshark-lark.png)
- [src/main/kotlin/net/bytedance/security/app/result/OutputSecResults.kt](src/main/kotlin/net/bytedance/security/app/result/OutputSecResults.kt)
- [src/main/kotlin/net/bytedance/security/app/result/VulnerabilityItem.kt](src/main/kotlin/net/bytedance/security/app/result/VulnerabilityItem.kt)
- [src/main/kotlin/net/bytedance/security/app/result/model/result.kt](src/main/kotlin/net/bytedance/security/app/result/model/result.kt)
- [src/main/kotlin/net/bytedance/security/app/rules/IRule.kt](src/main/kotlin/net/bytedance/security/app/rules/IRule.kt)

</details>



This page documents the results generation and reporting capabilities of AppShark. It explains how vulnerability findings are processed, formatted, and presented after the static analysis is completed. For information about configuring the analysis itself, see [Usage and Configuration](#5) and [Engine Configuration](#5.2).

## Overview of the Results System

AppShark's result reporting system is responsible for collecting, processing, and formatting the detected vulnerabilities from the taint analysis process. The system outputs two main types of reports:

1. A comprehensive JSON file (`results.json`) containing all findings and app information
2. Detailed HTML reports for individual vulnerability paths

```mermaid
flowchart TD
    A["Taint Analysis Results"] --> B["OutputSecResults"]
    B --> C["Process Results"]
    C --> D["Generate results.json"]
    C --> E["Generate HTML Reports"]
    
    subgraph "Result Processing Steps"
        C --> C1["Initialize Results Structure"]
        C1 --> C2["Add Manifest Info"]
        C2 --> C3["Add Permission Info"]
        C3 --> C4["Process Vulnerabilities"]
        C4 --> C5["Remove Duplicates"]
        C5 --> C6["Group by Category"]
    end
    
    E --> F["Individual HTML Path Reports"]
    D --> G["Consolidated results.json"]
```

Sources: [src/main/kotlin/net/bytedance/security/app/result/OutputSecResults.kt:52-230]()

## Results JSON Structure

The `results.json` file is the primary output of AppShark and contains a comprehensive overview of the analysis findings. The file is organized into several main sections:

```mermaid
classDiagram
    class Results {
        +AppInfo: AppInfo
        +ManifestRisk: ManifestRisk
        +SecurityInfo: Map~String, Map~String, SecurityRiskItem~~
        +ComplianceInfo: Map~String, Map~String, SecurityRiskItem~~
        +DeepLinkInfo: Map~String, Set~String~~
        +HTTP_API: List~HttpAPI~
        +JsBridgeInfo: List~JsBridgeAPI~
        +BasicInfo: BasicInfo
        +UsePermissions: Set~String~
        +DefinePermissions: Map~String, String~
        +Profile: String
    }
    
    class AppInfo {
        +AppName: String
        +PackageName: String
        +min_sdk: Int
        +target_sdk: Int
        +versionCode: Int
        +versionName: String
        +classCount: Int
        +methodCount: Int
        +appsharkTakeTime: Long
    }
    
    class SecurityRiskItem {
        +category: String
        +detail: String
        +model: String
        +name: String
        +possibility: String
        +vulnerabilityItemMutableList: List~SecurityVulnerabilityItem~
        +wiki: String
        +deobfApk: String
        +level: String
    }
    
    class SecurityVulnerabilityItem {
        +details: Map~String, Any~
        +hash: String
        +oldHash: String
        +possibility: String
    }
    
    Results *-- AppInfo
    Results *-- ManifestRisk
    Results *-- BasicInfo
    Results o-- SecurityRiskItem
    SecurityRiskItem o-- SecurityVulnerabilityItem
```

Sources: [src/main/kotlin/net/bytedance/security/app/result/OutputSecResults.kt:35-48](), [src/main/kotlin/net/bytedance/security/app/result/model/result.kt:37-139]()

### Key Sections of the Results File

1. **AppInfo**: Contains basic information about the analyzed application, including package name, version, SDK information, and analysis statistics.

2. **SecurityInfo**: Contains security vulnerabilities grouped by category. Each category contains multiple security risk items.

3. **ComplianceInfo**: Similar to SecurityInfo but specifically for compliance-related issues.

4. **ManifestRisk**: Contains information about risky configurations in the app's manifest file, such as `debuggable`, `allowBackup`, and `usesCleartextTraffic`.

5. **DeepLinkInfo**: Information about deep links discovered in the application.

6. **HTTP_API**: List of HTTP APIs used by the application.

7. **JsBridgeInfo**: Information about JavaScript bridges in the application.

8. **BasicInfo**: Additional basic information about the app components.

9. **Permissions**: Lists of permissions used and defined by the application.

10. **Profile**: Path to the profiler results file that contains performance metrics.

Sources: [src/main/kotlin/net/bytedance/security/app/result/OutputSecResults.kt:35-48](), [src/main/kotlin/net/bytedance/security/app/result/model/result.kt:38-145]()

## Result Generation Process

The result generation process in AppShark involves several key steps to transform raw vulnerability detections into the final output formats. This process is primarily managed by the `OutputSecResults` class.

```mermaid
sequenceDiagram
    participant TaintPathFinder
    participant VulnerabilityItem
    participant OutputSecResults
    participant ResultsJSON
    participant HTMLReports
    
    TaintPathFinder->>OutputSecResults: addOneVulnerability(item)
    Note over OutputSecResults: Collects all vulnerability items during analysis
    
    OutputSecResults->>OutputSecResults: processResult()
    OutputSecResults->>OutputSecResults: init()
    OutputSecResults->>OutputSecResults: insertPerm()
    OutputSecResults->>OutputSecResults: insertMani()
    OutputSecResults->>OutputSecResults: addManifest()
    
    OutputSecResults->>VulnerabilityItem: toSecurityVulnerabilityItem()
    VulnerabilityItem->>VulnerabilityItem: calculateHash()
    VulnerabilityItem-->>OutputSecResults: SecurityVulnerabilityItem
    
    OutputSecResults->>OutputSecResults: removeDup()
    Note over OutputSecResults: Deduplicates vulnerabilities using hash
    
    OutputSecResults->>OutputSecResults: groupResult()
    Note over OutputSecResults: Groups by category and subcategory
    
    OutputSecResults->>ResultsJSON: Write results.json
    OutputSecResults->>HTMLReports: Generate HTML reports
```

Sources: [src/main/kotlin/net/bytedance/security/app/result/OutputSecResults.kt:192-215]()

### Key Steps in Result Processing

1. **Collection**: Vulnerabilities are collected during analysis using `addOneVulnerability()`
2. **Initialization**: Basic result structure and app information are set up
3. **Manifest/Permission Processing**: Adding manifest risks and permission information
4. **Deduplication**: Removing duplicate vulnerabilities using hash values
5. **Categorization**: Grouping vulnerabilities by category and subcategory
6. **Output Generation**: Writing the final results to JSON and HTML files

Sources: [src/main/kotlin/net/bytedance/security/app/result/OutputSecResults.kt:67-80](), [src/main/kotlin/net/bytedance/security/app/result/OutputSecResults.kt:144-186]()

## Vulnerability Representation

Each vulnerability detected by AppShark is represented as a `VulnerabilityItem` that is later converted to a `SecurityVulnerabilityItem` for the final report.

```mermaid
classDiagram
    class IVulnerability {
        <<interface>>
        +toDetail(): Map~String, Any~
        +target: List~String~
        +position: String
    }
    
    class VulnerabilityItem {
        -rule: IRule
        -url: String
        -data: IVulnerability
        +toSecurityVulnerabilityItem(): SecurityVulnerabilityItem
        +calculateHash(): String
    }
    
    class SecurityVulnerabilityItem {
        +details: Map~String, Any~
        +hash: String
        +oldHash: String
        +possibility: String
        +rule: IRule
    }
    
    IVulnerability <-- VulnerabilityItem
    VulnerabilityItem ..> SecurityVulnerabilityItem: creates
```

Sources: [src/main/kotlin/net/bytedance/security/app/result/VulnerabilityItem.kt:20-116]()

### Vulnerability Details

Each `SecurityVulnerabilityItem` contains the following important information:

1. **details**: A map containing:
   - **position**: The method where the vulnerability was found
   - **Source**: The source of sensitive data
   - **Sink**: Where the sensitive data reaches
   - **entryMethod**: The entry point of the analysis
   - **target**: The path from source to sink
   - **url**: Path to the HTML report

2. **hash**: A unique identifier generated from the rule name, position, and either source-sink pairs or the target path

3. **possibility**: A rating indicating the likelihood of the vulnerability being exploitable

Sources: [src/main/kotlin/net/bytedance/security/app/result/VulnerabilityItem.kt:56-72](), [src/main/kotlin/net/bytedance/security/app/result/VulnerabilityItem.kt:91-114]()

## Vulnerability Deduplication

AppShark implements a deduplication mechanism to ensure that identical vulnerabilities are not reported multiple times. This is important because different entry points in the analysis might lead to the discovery of the same vulnerability.

```mermaid
flowchart TD
    A["List of VulnerabilityItems"] --> B["Convert to SecurityVulnerabilityItems"]
    B --> C["Generate hash for each item"]
    C --> D["Create Map with hash as key"]
    D --> E["Extract unique values from Map"]
    E --> F["Deduplicated vulnerability list"]
    
    subgraph "Hash Calculation"
        G["Rule name"] --> K
        H["Position"] --> K
        I["Source & Sink or Target path"] --> K
        K["Calculate SHA-1 hash"]
    end
```

Sources: [src/main/kotlin/net/bytedance/security/app/result/OutputSecResults.kt:144-152](), [src/main/kotlin/net/bytedance/security/app/result/VulnerabilityItem.kt:91-114]()

The deduplication process works as follows:

1. Each `VulnerabilityItem` is converted to a `SecurityVulnerabilityItem`
2. A unique hash is calculated for each item based on:
   - The rule name
   - The position (method) where the vulnerability was found
   - Source and sink pairs (or the full target path if not available)
3. A HashMap is used to ensure only one vulnerability with a given hash is kept
4. The deduplicated list is returned for further processing

Sources: [src/main/kotlin/net/bytedance/security/app/result/OutputSecResults.kt:144-152](), [src/main/kotlin/net/bytedance/security/app/result/VulnerabilityItem.kt:91-114]()

## Results Categorization

After deduplication, vulnerabilities are grouped into categories and subcategories for better organization in the final report.

```mermaid
flowchart TD
    A["Deduplicated Vulnerability List"] --> B["Group by Category"]
    B --> C["Security" Branch]
    B --> D["Compliance" Branch]
    
    C --> E["Group by Subcategory"]
    D --> F["Group by Subcategory"]
    
    E --> G["SecurityInfo Map"]
    F --> H["ComplianceInfo Map"]
    
    G --> I["Results.json"]
    H --> I
```

Sources: [src/main/kotlin/net/bytedance/security/app/result/OutputSecResults.kt:157-186]()

The categorization process:

1. Determines if a vulnerability is security-related or compliance-related based on the rule
2. Groups vulnerabilities first by main category (e.g., "FileRisk", "CryptoRisk")
3. Within each category, further groups by subcategory (the rule name)
4. Creates a `SecurityRiskItem` for each subcategory that contains all related vulnerabilities

Sources: [src/main/kotlin/net/bytedance/security/app/result/OutputSecResults.kt:157-186](), [src/main/kotlin/net/bytedance/security/app/result/model/result.kt:128-139]()

## HTML Report Generation

In addition to the main results.json file, AppShark generates detailed HTML reports for each vulnerability path, providing a visual representation of how sensitive data flows from source to sink.

```mermaid
flowchart TD
    A["VulnerabilityItem"] --> B["TaintPathModeHtmlWriter"]
    A --> C["ConstExtractModeHtmlWriter"]
    
    B --> D["Generate HTML with Path Visualization"]
    C --> E["Generate HTML for Constant Extractions"]
    
    D --> F["Individual HTML Report Files"]
    E --> F
    
    G["OutputSecResults"] --> H["Include URLs in results.json"]
    F --> H
```

Sources: [src/main/kotlin/net/bytedance/security/app/result/VulnerabilityItem.kt:35-36](), [src/main/kotlin/net/bytedance/security/app/result/OutputSecResults.kt:66-72]()

Each HTML report includes:

1. **Rule Information**: Name, category, and description of the vulnerability
2. **Path Visualization**: Visual representation of the data flow from source to sink
3. **Code Context**: Relevant code snippets showing where the vulnerability occurs
4. **Entry Method**: The method where the analysis started

The URL to each HTML report is included in the details of the corresponding vulnerability in the results.json file.

Sources: [src/main/kotlin/net/bytedance/security/app/result/VulnerabilityItem.kt:35-36](), [src/main/kotlin/net/bytedance/security/app/result/VulnerabilityItem.kt:66-68]()

## Example Results JSON Structure

Below is a simplified example of the structure of a results.json file:

```json
{
  "AppInfo": {
    "AppName": "example",
    "PackageName": "net.bytedance.security.app",
    "min_sdk": 17,
    "target_sdk": 28,
    "versionCode": 1000,
    "versionName": "1.0.0",
    "classCount": 1234,
    "methodCount": 5678,
    "appsharkTakeTime": 12345
  },
  "SecurityInfo": {
    "FileRisk": {
      "unZipSlip": {
        "category": "FileRisk",
        "detail": "Description of the vulnerability",
        "model": "2",
        "name": "unZipSlip",
        "possibility": "4",
        "vulners": [
          {
            "details": {
              "position": "<com.example.app.ZipUtil: void unzip(String,String)>",
              "Sink": "<com.example.app.ZipUtil: void unzip(String,String)>->$r31",
              "entryMethod": "<com.example.app.MainActivity: void onCreate(Bundle)>",
              "Source": "<com.example.app.ZipUtil: void unzip(String,String)>->$r3",
              "url": "/path/to/html/report.html",
              "target": [
                "<com.example.app.ZipUtil: void unzip(String,String)>->$r3",
                "<com.example.app.ZipUtil: void unzip(String,String)>->$r31"
              ]
            },
            "hash": "ec57a2a3190677ffe78a0c8aaf58ba5aee4d2247",
            "possibility": "4"
          }
        ],
        "wiki": "URL to documentation",
        "deobfApk": "/path/to/deobfuscated.apk"
      }
    }
  },
  "ComplianceInfo": {
    "PrivacyCompliance": {
      "LocationLeak": {
        "category": "PrivacyCompliance",
        "vulners": [
          // Similar structure to SecurityInfo vulnerabilities
        ]
      }
    }
  },
  "ManifestRisk": {
    "debuggable": true,
    "allowBackup": true,
    "usesCleartextTraffic": true
  },
  "DeepLinkInfo": {
    // Deep link information
  },
  "HTTP_API": [
    // HTTP API information
  ],
  "UsePermissions": [
    // Used permissions
  ],
  "DefinePermissions": {
    // Defined permissions
  },
  "Profile": "/path/to/profile.json"
}
```

Sources: [README.md:66-146]()

## Conclusion

AppShark's Results and Reporting system provides comprehensive information about detected vulnerabilities in a structured JSON format, along with detailed HTML reports for individual vulnerability paths. The system handles deduplication, categorization, and proper formatting of the results to make them easy to understand and process.

The results.json file serves as the main output artifact that can be used for further analysis, integration with other security tools, or display in a user interface. The HTML reports provide detailed visual information about each detected vulnerability path, helping developers understand and fix the identified issues.

Sources: [src/main/kotlin/net/bytedance/security/app/result/OutputSecResults.kt:52-230](), [src/main/kotlin/net/bytedance/security/app/result/model/result.kt:37-223]()

---

# Page: Vulnerability Report Format

# Vulnerability Report Format

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/main/kotlin/net/bytedance/security/app/pathfinder/TaintFlowEdgeFinder.kt](src/main/kotlin/net/bytedance/security/app/pathfinder/TaintFlowEdgeFinder.kt)
- [src/main/kotlin/net/bytedance/security/app/result/OutputSecResults.kt](src/main/kotlin/net/bytedance/security/app/result/OutputSecResults.kt)
- [src/main/kotlin/net/bytedance/security/app/result/VulnerabilityItem.kt](src/main/kotlin/net/bytedance/security/app/result/VulnerabilityItem.kt)
- [src/main/kotlin/net/bytedance/security/app/result/model/result.kt](src/main/kotlin/net/bytedance/security/app/result/model/result.kt)
- [src/main/kotlin/net/bytedance/security/app/rules/IRule.kt](src/main/kotlin/net/bytedance/security/app/rules/IRule.kt)
- [src/main/kotlin/net/bytedance/security/app/ui/TaintPathModeHtmlWriter.kt](src/main/kotlin/net/bytedance/security/app/ui/TaintPathModeHtmlWriter.kt)
- [src/main/kotlin/net/bytedance/security/app/util/TaskQueue.kt](src/main/kotlin/net/bytedance/security/app/util/TaskQueue.kt)
- [src/test/kotlin/net/bytedance/security/app/util/TaskQueueTest.kt](src/test/kotlin/net/bytedance/security/app/util/TaskQueueTest.kt)

</details>



This document outlines the structure and format of vulnerability reports generated by AppShark. It explains the JSON output format, HTML reports for individual vulnerabilities, and how vulnerability data is organized and deduplicated in the final results.

For information about running the analysis engine, see [Usage and Configuration](#5).

## Overview of Report Types

AppShark generates two primary types of vulnerability reports:

1. **Consolidated JSON Report** (`results.json`) - A comprehensive report containing all discovered vulnerabilities, grouped by category, along with application metadata and analysis results.

2. **Individual HTML Reports** - Detailed reports for each specific vulnerability instance, showing data flow paths, affected code, and contextual information.

```mermaid
flowchart TD
    Analysis["Analysis Results"] --> JSONReport["Consolidated JSON Report (results.json)"]
    Analysis --> IndividualReports["Individual HTML Reports"]
    
    subgraph "JSON Report Structure"
        JSONReport --> AppInfo["AppInfo"]
        JSONReport --> ManifestRisk["ManifestRisk"]
        JSONReport --> SecurityInfo["SecurityInfo (by category)"]
        JSONReport --> ComplianceInfo["ComplianceInfo (by category)"]
        JSONReport --> OtherInfo["Other Information\n(DeepLinks, HTTP APIs, etc.)"]
        JSONReport --> Profile["Performance Profile"]
    end
    
    subgraph "HTML Report Content"
        IndividualReports --> VulInfo["Vulnerability Information"]
        IndividualReports --> DataFlow["Data Flow Path"]
        IndividualReports --> CallStack["Call Stack"]
        IndividualReports --> CodeDetail["Code Detail with Highlights"]
        IndividualReports --> SourceCode["Source Code"]
    end
```

Sources: [src/main/kotlin/net/bytedance/security/app/result/OutputSecResults.kt:17-230](), [src/main/kotlin/net/bytedance/security/app/ui/TaintPathModeHtmlWriter.kt:16-432]()

## Consolidated JSON Report Structure

The `results.json` file is the primary output of the AppShark analysis. It contains comprehensive information about the analyzed application and any identified vulnerabilities.

### Top-Level Structure

```mermaid
classDiagram
    class Results {
        +AppInfo: AppInfo
        +ManifestRisk: ManifestRisk
        +SecurityInfo: Map<String, Map<String, SecurityRiskItem>>
        +ComplianceInfo: Map<String, Map<String, SecurityRiskItem>>
        +DeepLinkInfo: Map<String, Set<String>>
        +HTTP_API: List<HttpAPI>
        +JsBridgeInfo: List<JsBridgeAPI>
        +BasicInfo: BasicInfo
        +UsePermissions: Set<String>
        +DefinePermissions: Map<String, String>
        +Profile: String
    }
```

Sources: [src/main/kotlin/net/bytedance/security/app/result/OutputSecResults.kt:35-48]()

### Vulnerability Organization

Vulnerabilities in the JSON report are organized hierarchically:

1. First by type (`SecurityInfo` or `ComplianceInfo`)
2. Then by category (e.g., "CryptoRisk", "PrivacyLeak")
3. Then by rule name (e.g., "DESEncryption", "LogcatLeak")
4. Finally, individual vulnerability instances

This structure allows for easy filtering and navigation of results.

```mermaid
flowchart TD
    Results --> SecurityInfo["SecurityInfo"]
    Results --> ComplianceInfo["ComplianceInfo"]
    
    SecurityInfo --> Category1["Category (e.g., 'CryptoRisk')"]
    SecurityInfo --> Category2["Category (e.g., 'PrivacyLeak')"]
    
    Category1 --> Rule1["Rule (e.g., 'DESEncryption')"]
    Category2 --> Rule2["Rule (e.g., 'LogcatLeak')"]
    
    Rule1 --> VulnerabilityList1["List of SecurityVulnerabilityItems"]
    Rule2 --> VulnerabilityList2["List of SecurityVulnerabilityItems"]
```

Sources: [src/main/kotlin/net/bytedance/security/app/result/OutputSecResults.kt:155-187]()

### SecurityRiskItem Structure

Each rule in a category is represented by a `SecurityRiskItem`, which contains metadata about the vulnerability type and a list of specific instances.

| Field | Type | Description |
|-------|------|-------------|
| category | String | Category of the vulnerability (e.g., "CryptoRisk") |
| detail | String | Detailed description of the vulnerability |
| model | String | Risk model classification |
| name | String | Name of the rule |
| possibility | String | Likelihood/confidence of the finding |
| vulners | List<SecurityVulnerabilityItem> | List of specific vulnerability instances |
| wiki | String | URL to wiki documentation |
| deobfApk | String | Path to deobfuscated APK if available |
| level | String | Severity level |

Sources: [src/main/kotlin/net/bytedance/security/app/result/model/result.kt:128-139]()

### SecurityVulnerabilityItem Structure

Each specific vulnerability instance is represented by a `SecurityVulnerabilityItem`:

| Field | Type | Description |
|-------|------|-------------|
| details | Map<String, Any> | Detailed information about the vulnerability instance |
| hash | String | Unique hash identifying this vulnerability |
| old_hash | String | Legacy hash for compatibility |
| possibility | String | Likelihood/confidence specific to this instance |

The `details` map contains vulnerability-specific information such as:

- `position`: Location where the vulnerability was found
- `Source`: Source of the tainted data
- `Sink`: Where the tainted data reaches
- `target`: List of taint path nodes
- `url`: Link to detailed HTML report
- `entryMethod`: Entry point method
- `throughAPI`: APIs involved in the vulnerability (optional)
- `Manifest`: Related manifest components (optional)

Sources: [src/main/kotlin/net/bytedance/security/app/result/model/result.kt:143-151](), [src/main/kotlin/net/bytedance/security/app/ui/TaintPathModeHtmlWriter.kt:394-431]()

## Vulnerability Deduplication

AppShark employs a sophisticated deduplication mechanism to ensure that identical vulnerabilities are reported only once, even if they are detected through different paths or entry points.

```mermaid
flowchart TD
    VulnerabilityList["Vulnerability List"] --> Deduplication["Deduplication Process"]
    Deduplication --> HashCalculation["Hash Calculation"]
    HashCalculation --> |"Rule + Source + Sink"| UniqueHash["Unique Hash"]
    HashCalculation --> |"Rule + Target Path"| FallbackHash["Fallback Hash"]
    UniqueHash --> HashMap["Vulnerability HashMap"]
    FallbackHash --> HashMap
    HashMap --> DedupedList["Deduplicated Vulnerability List"]
```

The hash is calculated based on:
1. Rule name
2. Position (method signature)
3. Source and sink values (if available)
4. Target path (if source/sink not available)

Sources: [src/main/kotlin/net/bytedance/security/app/result/VulnerabilityItem.kt:90-114](), [src/main/kotlin/net/bytedance/security/app/result/OutputSecResults.kt:144-152]()

## HTML Vulnerability Reports

For each unique vulnerability, AppShark generates a detailed HTML report that provides comprehensive information about the vulnerability, including data flow paths, relevant code snippets, and context.

### HTML Report Structure

1. **Vulnerability Information**: Basic metadata about the vulnerability, including rule name, category, and description.

2. **Data Flow Path**: Visualization of the complete taint flow path from source to sink.

3. **Call Stack**: List of methods involved in the vulnerability path.

4. **Code Detail**: Annotated code snippets highlighting the vulnerable path, with special marking for source and sink points.

5. **Source Code**: When available, the original Java source code related to the vulnerability.

```mermaid
flowchart TD
    VulnerabilityItem["VulnerabilityItem"] --> TaintPathModeHtmlWriter["TaintPathModeHtmlWriter"]
    
    TaintPathModeHtmlWriter --> HTML["HTML Report"]
    
    subgraph "HTML Report Generation"
        TaintPathModeHtmlWriter --> GenerateVulInfo["Generate Vulnerability Info"]
        TaintPathModeHtmlWriter --> GenerateDataFlow["Generate Data Flow"]
        TaintPathModeHtmlWriter --> GenerateCallStack["Generate Call Stack"]
        TaintPathModeHtmlWriter --> GenerateCodeDetail["Generate Code Detail"]
        TaintPathModeHtmlWriter --> GenerateSourceCode["Generate Source Code"]
    end
    
    TaintPathModeHtmlWriter --> MergeTaintPath["Merge Taint Path"]
    TaintPathModeHtmlWriter --> GetTaintEdges["Get Taint Edges"]
    TaintPathModeHtmlWriter --> SaveContent["Save Content"]
    
    SaveContent --> URL["URL to HTML Report"]
    URL --> AddToResults["Add to Results"]
```

Sources: [src/main/kotlin/net/bytedance/security/app/ui/TaintPathModeHtmlWriter.kt:89-256]()

### Code Highlight Example

The HTML report highlights relevant parts of the code, making it easy to identify:

- Source points (where sensitive data enters)
- Sink points (where data is potentially exposed)
- Intermediate steps in the data flow

For example, for a privacy leak vulnerability:

```
1:->[Source] $r2 = virtualinvoke $r1.<android.telephony.TelephonyManager: java.lang.String getDeviceId()>()
...
5:  $r5 = staticinvoke <android.util.Log: int i(java.lang.String,java.lang.String)>("TAG", $r2)
...
10:->[Sink] staticinvoke <android.util.Log: int d(java.lang.String,java.lang.String)>("debug", $r2)
```

Sources: [src/main/kotlin/net/bytedance/security/app/ui/TaintPathModeHtmlWriter.kt:124-256]()

## Report Generation Process

The report generation process involves several key steps:

```mermaid
sequenceDiagram
    participant TA as TaintAnalyzer
    participant PF as TaintPathFinder
    participant VI as VulnerabilityItem
    participant HW as TaintPathModeHtmlWriter
    participant OSR as OutputSecResults
    
    TA->>PF: Find Taint Paths
    PF->>VI: Create Vulnerability Items
    VI->>HW: Generate HTML Reports
    HW->>HW: Merge Taint Paths
    HW->>HW: Generate Code Details
    HW->>OSR: Add Vulnerability
    OSR->>OSR: Remove Duplicates
    OSR->>OSR: Group Results by Category
    OSR->>JSON: Write results.json
```

Sources: [src/main/kotlin/net/bytedance/security/app/result/OutputSecResults.kt:192-215](), [src/main/kotlin/net/bytedance/security/app/ui/TaintPathModeHtmlWriter.kt:267-319]()

## Additional Information

### Application Metadata

The JSON report includes comprehensive metadata about the analyzed application:

| Section | Description |
|---------|-------------|
| AppInfo | Package name, version, SDK info, class/method counts |
| ManifestRisk | Risks from manifest settings (e.g., debuggable, allowBackup) |
| UsePermissions | Permissions used by the application |
| DefinePermissions | Custom permissions defined by the application |
| DeepLinkInfo | Deep links defined in the application |
| HTTP_API | HTTP API endpoints used by the application |
| JsBridgeInfo | JavaScript bridge interfaces |
| BasicInfo | Component information, permissions, etc. |

Sources: [src/main/kotlin/net/bytedance/security/app/result/OutputSecResults.kt:67-106](), [src/main/kotlin/net/bytedance/security/app/result/model/result.kt:38-85]()

### Performance Profile

The JSON report includes performance metrics about the analysis process, which can be helpful for debugging or optimizing analysis:

- Total analysis time
- Memory usage
- Number of methods and classes analyzed
- Timing for various analysis phases

This data is stored in the `Profile` field of the results.

Sources: [src/main/kotlin/net/bytedance/security/app/result/OutputSecResults.kt:194](), [src/main/kotlin/net/bytedance/security/app/util/profiler.kt]()

## Example Usage

After running AppShark on an application, you can find:

1. The `results.json` file in the output directory, containing all vulnerability information
2. HTML files for individual vulnerabilities, which can be accessed via the URLs in the JSON report

These reports can be used to:
- Understand the security posture of the application
- Prioritize remediation efforts based on vulnerability categories and severities
- Investigate specific vulnerabilities using the detailed HTML reports
- Track security improvements over time by comparing results across application versions

---

# Page: Performance Monitoring

# Performance Monitoring

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [doc/zh/EngineConfig.md](doc/zh/EngineConfig.md)
- [doc/zh/argument.md](doc/zh/argument.md)
- [doc/zh/faq.md](doc/zh/faq.md)
- [doc/zh/how_to_find_compliance_problem_use_appshark.md](doc/zh/how_to_find_compliance_problem_use_appshark.md)
- [doc/zh/result.md](doc/zh/result.md)
- [src/main/kotlin/net/bytedance/security/app/Log.kt](src/main/kotlin/net/bytedance/security/app/Log.kt)
- [src/main/kotlin/net/bytedance/security/app/pathfinder/TaintPathFinder.kt](src/main/kotlin/net/bytedance/security/app/pathfinder/TaintPathFinder.kt)
- [src/main/kotlin/net/bytedance/security/app/util/Profiler.kt](src/main/kotlin/net/bytedance/security/app/util/Profiler.kt)
- [src/test/kotlin/net/bytedance/security/app/pathfinder/TaintPathFinderTest.kt](src/test/kotlin/net/bytedance/security/app/pathfinder/TaintPathFinderTest.kt)

</details>



## Purpose and Scope

This document explains the performance monitoring capabilities in AppShark, which enable users to track resource utilization, execution time, and analysis statistics during static analysis. These capabilities help users optimize their analysis configurations for large or complex applications, identify bottlenecks, and understand system behavior.

Performance monitoring in AppShark focuses on tracking metrics during the entire analysis lifecycle, from APK parsing through taint path finding and result generation. Unlike runtime profiling in Android applications, this monitoring examines the operation of the AppShark analysis engine itself.

For information about configuring analysis parameters that affect performance, see [Engine Configuration](#5.2).

## Profiler Architecture

The performance monitoring system in AppShark is built around the `Profiler` class, which tracks various metrics throughout the static analysis process. The system collects data on memory usage, execution time of different phases, and analysis statistics.

### Profiler Class Structure

```mermaid
classDiagram
    class TimeRange {
        +startTime: Long
        +takes: Long
        +start()
        +end()
    }
    
    class Profiler {
        +ApkFile: String
        +AppInfo: AppInfo
        +ProcessMethodStatistics: ProcessMethodStatistics
        +totalRange: TimeRange
        +fragments: TimeRange
        +parseApk: TimeRange
        +preProcessor: TimeRange
        +stage: String
        +maxMemoryUsage: Long
        +ptrLocalCount: Int
        +ptrStaticFieldCount: Int
        +ptrObjectFieldCount: Int
        +objectCount: Int
        +taintAnalyzerCount: Int
        +twoStagePointerAnalyzeCount: Int
        +uploadTosTakes: Long
        +init()
        +startMemoryProfile()
        +stopMemoryProfile()
        +finishAndSaveProfilerResult(stage: String): String
    }
    
    class ProcessMethodStatistics {
        +availableMethods: Int
        +availableClasses: Int
        +DirectCallGraph: Int
        +HeirCallGraph: Int
        +DirectReverseCallGraph: Int
        +HeirReverseCallGraph: Int
    }
    
    class TaintAnalyzerItem {
        +entry: String
        +rule: String
        +sourceSize: Int
        +sinkSize: Int
        +depth: Int
        +sources: List~String~
        +sinks: List~String~
    }
    
    class Vulnerability {
        +total: Int
        +categoryMap: Map~String, Int~
    }
    
    Profiler *-- TimeRange
    Profiler *-- ProcessMethodStatistics
    Profiler *-- "0..*" TaintAnalyzerItem : analyzers
    Profiler -- Vulnerability : vulnerabilitiesCount
```

Sources: [src/main/kotlin/net/bytedance/security/app/util/Profiler.kt:49-425]()

### Performance Monitoring Workflow

```mermaid
flowchart TD
    Start[Analysis Start] --> Init["profiler.init()
    Start Total Time"]
    Init --> ProfileThread["Start Memory and 
    Profiler Background Threads"]
    
    subgraph "APK Processing Phase"
        ParseApk["Parse APK"]
        ParseApk -- "Records time" --> ParseTime["parseApk TimeRange"]
        ParseApk -- "Tracks" --> MethodStats["ProcessMethodStatistics
        (availableMethods, availableClasses)"]
    end
    
    subgraph "Preprocessing Phase"
        Preprocess["Preprocessing"]
        Preprocess -- "Records time" --> PreprocessTime["preProcessor TimeRange"]
        Preprocess -- "Tracks" --> CallgraphStats["CallGraph Statistics
        (DirectCallGraph, HeirCallGraph)"]
    end
    
    subgraph "Pointer Analysis Phase"
        PointerAnalysis["Pointer Analysis per Rule"] 
        PointerAnalysis -- "Records time" --> PointerTime["pointAnalyze[ruleName] TimeRange"]
        PointerAnalysis -- "Counts" --> PointerCounts["Pointer Object Counts
        (ptrLocalCount, objectCount, etc.)"]
        PointerAnalysis -- "Tracks" --> ContextStats["AnalyzeContext Statistics"]
    end
    
    subgraph "Taint Path Finding Phase"
        TaintPath["Taint Path Finding"]
        TaintPath -- "Records time" --> TaintTime["taintPathCalc[ruleName] TimeRange"]
        TaintPath -- "Tracks" --> PathResults["Path Finding Results"]
    end
    
    ProfileThread --> MemUsage["Track Memory Usage
    (every 30 seconds)"]
    ProfileThread --> SaveIntermediate["Save Profiler Data
    (every 120 seconds)"]
    
    MemUsage -- "Updates" --> MaxMemory["maxMemoryUsage"]
    
    ParseApk --> Preprocess --> PointerAnalysis --> TaintPath --> Finish
    
    Finish["Analysis Complete"] --> StopProfile["stopMemoryProfile()"]
    StopProfile --> SaveFinal["finishAndSaveProfilerResult()"]
    SaveFinal --> ResultJSON["profiler.json"]
```

Sources: [src/main/kotlin/net/bytedance/security/app/util/Profiler.kt:132-386]()

## Profiled Metrics

The Profiler tracks a wide range of metrics that provide insights into analysis performance:

| Category | Metrics | Description |
|----------|---------|-------------|
| Time Metrics | totalRange | Total analysis time |
| | parseApk | Time spent parsing the APK |
| | preProcessor | Time spent preprocessing |
| | pointAnalyze | Time spent in pointer analysis per rule |
| | taintPathCalc | Time spent finding taint paths per rule |
| | uploadTosTakes | Time spent uploading results |
| Memory Metrics | maxMemoryUsage | Maximum heap memory usage |
| Pointer Metrics | ptrLocalCount | Count of local pointers |
| | ptrStaticFieldCount | Count of static field pointers |
| | ptrObjectFieldCount | Count of object field pointers |
| | objectCount | Count of objects |
| Call Graph Metrics | DirectCallGraph | Size of direct call graph |
| | HeirCallGraph | Size of hierarchical call graph |
| | DirectReverseCallGraph | Size of direct reverse call graph |
| | HeirReverseCallGraph | Size of hierarchical reverse call graph |
| Taint Analysis Metrics | taintAnalyzerCount | Count of taint analyzers created |
| | twoStagePointerAnalyzeCount | Count of two-stage pointer analyses |
| Vulnerability Metrics | total | Total number of vulnerabilities found |
| | categoryMap | Count of vulnerabilities by category |

Sources: [src/main/kotlin/net/bytedance/security/app/util/Profiler.kt:102-113](), [src/main/kotlin/net/bytedance/security/app/util/Profiler.kt:224-227](), [src/main/kotlin/net/bytedance/security/app/util/Profiler.kt:299-318](), [src/main/kotlin/net/bytedance/security/app/util/Profiler.kt:356-369]()

## Automatic Profiling

The profiler automatically runs during analysis without requiring explicit configuration. The system creates background threads to monitor memory usage and periodically save profiling results.

### Memory Usage Monitoring

The Profiler creates a background thread that monitors heap memory usage every 30 seconds:

```mermaid
sequenceDiagram
    participant A as "AppShark Analysis"
    participant P as "Profiler"
    participant M as "Memory Monitor Thread"
    
    A->>P: startMemoryProfile()
    activate P
    P->>M: Create and start thread
    activate M
    loop Every 30 seconds
        M->>M: Get current memory usage
        M->>P: Update maxMemoryUsage if needed
        M->>+P: Log current memory usage
        P-->>-M: 
    end
    A->>P: stopMemoryProfile()
    P->>M: Set memoryTaskQuit flag
    deactivate M
    P-->>A: 
    deactivate P
```

Sources: [src/main/kotlin/net/bytedance/security/app/util/Profiler.kt:359-376]()

### Periodic Profiler Saving

Another background thread saves profiling data every 2 minutes:

```mermaid
sequenceDiagram
    participant A as "AppShark Analysis"
    participant P as "Profiler"
    participant S as "Profiler Saver Thread"
    
    A->>P: startProfilerTask()
    activate P
    P->>S: Create and start thread
    activate S
    loop Every 120 seconds
        S->>P: finishAndSaveProfilerResult()
        P-->>S: Save URL
    end
    A->>P: stopProfilerTask()
    P->>S: Set isStopped flag
    deactivate S
    P-->>A: 
    deactivate P
```

Sources: [src/main/kotlin/net/bytedance/security/app/util/Profiler.kt:320-350]()

## Profiler Output

At the end of analysis, AppShark saves the complete profiling information to a JSON file called `profiler.json`. This file includes:

1. Basic information about the APK and AppInfo
2. Method statistics (available methods, classes, call graph sizes)
3. Timing information for each analysis phase
4. Memory usage information
5. Pointer statistics
6. Taint analyzer information
7. Vulnerability statistics

The path to this file is logged in the console and can also be found in the output directory.

Sources: [src/main/kotlin/net/bytedance/security/app/util/Profiler.kt:163-172]()

## Performance Optimization and Tuning

Based on performance monitoring results, you can adjust various configuration parameters to optimize analysis.

### Memory Optimization

If you encounter Out Of Memory (OOM) errors, increase the Java heap space:

```
java -Xmx32g -jar AppShark-0.1.2.jar config.json
```

You can also reduce the `maxThread` parameter to lower memory usage at the cost of increased analysis time.

Sources: [doc/zh/faq.md:77-78]()

### Time Optimization

If analysis is taking too long, consider adjusting these parameters:

| Parameter | Description | Optimization |
|-----------|-------------|--------------|
| maxPointerAnalyzeTime | Timeout for pointer analysis (seconds) | Increase for more thorough but slower analysis |
| maxThread | Number of parallel threads | Increase for faster analysis if CPU utilization is low |
| wholeProcessMode | Whether to analyze entire program | Set to false for faster but potentially less thorough analysis |
| skipAnalyzeNonRelatedMethods | Skip methods not related to sources/sinks | Set to true for faster analysis |
| skipPointerPropagationForLibraryMethod | Skip pointer propagation for library methods | Usually keep as true for performance |

Sources: [doc/zh/argument.md:39-41](), [doc/zh/argument.md:47-50](), [doc/zh/argument.md:86-106](), [doc/zh/argument.md:108-130](), [doc/zh/argument.md:132-185]()

### Analysis Phases Breakdown

Understanding where time is spent can help optimize configuration:

1. **App Preprocessing**: Generating Jimple IR from the APK
   - Not directly controllable via parameters
   - Can be faster with more threads

2. **Pointer Analysis**: Analyzing pointer relationships
   - Controlled by `maxPointerAnalyzeTime`
   - Affected by `skipAnalyzeNonRelatedMethods` and `skipPointerPropagationForLibraryMethod`

3. **Vulnerability Finding**: Finding paths between sources and sinks
   - Controlled by `maxPathLength`
   - Faster with more focused rules

Sources: [doc/zh/faq.md:64-71]()

## Performance Monitoring for Specific Rules

The Profiler tracks detailed information about each taint analysis rule, including:

- Source and sink counts
- Analysis depth
- Examples of sources and sinks
- Time spent on pointer analysis and path finding for each rule

This information can help identify rules that are consuming excessive resources, allowing you to refine those rules for better performance.

Sources: [src/main/kotlin/net/bytedance/security/app/util/Profiler.kt:388-421]()

## Logging Performance Information

The Profiler uses the AppShark logging system to report memory usage during analysis. The default log level is INFO (1), but you can increase verbosity by setting `logLevel` to DEBUG (0) in your configuration.

```
"logLevel": 0
```

Memory usage information is logged every 30 seconds, and profiler saves are logged every 2 minutes.

Sources: [src/main/kotlin/net/bytedance/security/app/Log.kt:40-155](), [src/main/kotlin/net/bytedance/security/app/util/Profiler.kt:370-371]()

## Concluding Notes

The Performance Monitoring system in AppShark provides comprehensive metrics that can help diagnose performance issues and optimize analysis configurations. By examining the `profiler.json` output, you can identify bottlenecks, memory pressure points, and opportunities for optimization.

For large or complex applications, it's important to balance analysis thoroughness with performance. The configuration parameters documented here give you fine-grained control over this tradeoff, allowing you to adapt AppShark to your specific needs.

---

# Page: Troubleshooting and FAQ

# Troubleshooting and FAQ

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [README.md](README.md)
- [appshark-lark.png](appshark-lark.png)
- [doc/zh/EngineConfig.md](doc/zh/EngineConfig.md)
- [doc/zh/argument.md](doc/zh/argument.md)
- [doc/zh/faq.md](doc/zh/faq.md)
- [doc/zh/how_to_find_compliance_problem_use_appshark.md](doc/zh/how_to_find_compliance_problem_use_appshark.md)
- [doc/zh/result.md](doc/zh/result.md)

</details>



This page provides solutions to common issues encountered when using AppShark, as well as answers to frequently asked questions. For information about configuration options, see [Usage and Configuration](#5) and [Engine Configuration](#5.2).

## Common Issues and Solutions

### JDK Version Compatibility

AppShark requires a specific JDK version to function properly.

**Issue**: Analysis fails to start or produces unexpected errors.  
**Solution**: Ensure you're using JDK 11 specifically. AppShark does not work with other JDK versions, including other LTS versions such as JDK 8 or JDK 16, due to dependency compatibility issues.

```bash
java -version
```

Sources: [README.md:20-22]()

### Out of Memory Errors

**Issue**: Java heap space error (`java.lang.OutOfMemoryError: Java heap space`)  
**Solution**: Increase the JVM heap size using the `-Xmx` parameter:

```bash
java -Xmx32g -jar AppShark-0.1.2-all.jar config.json5
```

For particularly large applications, you may need to allocate more memory.

Sources: [doc/zh/faq.md:76-77]()

### Performance Optimization

**Issue**: Analysis takes too long to complete  
**Solutions**:
- Increase the number of threads with the `maxThread` parameter (default is 2)
- Use `SliceMode` instead of `wholeProcessMode` for large applications
- Set appropriate timeout with `maxPointerAnalyzeTime`
- For large apps, consider enabling `skipAnalyzeNonRelatedMethods`

Sources: [doc/zh/faq.md:63-71](), [doc/zh/argument.md:47-50]()

### Analysis Terminating Prematurely

**Issue**: Analysis ends before finding all potential vulnerabilities  
**Solution**: Increase the `maxPointerAnalyzeTime` parameter to allow longer analysis time per entry point:

```json
{
  "apkPath": "/path/to/app.apk",
  "maxPointerAnalyzeTime": 600
}
```

Sources: [doc/zh/argument.md:39-41]()

## Diagnosing Common Problems

### Troubleshooting Decision Tree

```mermaid
flowchart TD
    Start["Issue with AppShark"] --> JDK["JDK Version Check"]
    JDK -->|"Not JDK 11"| FixJDK["Install JDK 11"]
    JDK -->|"JDK 11 OK"| MemoryCheck["Memory Issue?"]
    
    MemoryCheck -->|"Yes"| OOM["OOM Error?"]
    OOM -->|"Yes"| IncreaseHeap["Increase JVM Heap Size with -Xmx"]
    OOM -->|"No"| ReduceThreads["Reduce maxThread parameter"]
    
    MemoryCheck -->|"No"| PerformanceCheck["Performance Issue?"]
    PerformanceCheck -->|"Yes"| TooSlow["Analysis Too Slow?"]
    TooSlow --> AnalysisMode["Check Analysis Mode"]
    AnalysisMode -->|"wholeProcessMode=true"| ConsiderSlice["Consider using SliceMode"]
    AnalysisMode -->|"SliceMode"| IncreaseThreads["Increase maxThread parameter"]
    
    PerformanceCheck -->|"No"| ResultCheck["Result Issue?"]
    ResultCheck -->|"Yes"| ResultType["Missing or False Results?"]
    ResultType -->|"Missing (False Negative)"| CheckDepth["Increase traceDepth"]
    ResultType -->|"False Positive"| AddSanitizer["Add or Refine Sanitizer"]
    
    ResultCheck -->|"No"| ConfigCheck["Configuration Issue?"]
    ConfigCheck -->|"Yes"| CheckConfig["Review config.json5 and rules"]
    ConfigCheck -->|"No"| ContactSupport["Contact Support"]
```

Sources: [README.md:51-60](), [doc/zh/argument.md:39-50](), [doc/zh/faq.md:63-77]()

### Performance Configuration Impact

```mermaid
flowchart TD
    Performance["Performance Factors"] --> APKSize["APK Size"]
    Performance --> CodeComplexity["Code Complexity"]
    Performance --> RulesCount["Number of Rules"]
    Performance --> EntryPoints["Number of Entry Points"]
    Performance --> AnalysisMode["Analysis Mode"]
    
    Configs["Configuration Parameters"] --> MaxThread["maxThread"]
    Configs --> MaxPointerTime["maxPointerAnalyzeTime"]
    Configs --> WholeProcessMode["wholeProcessMode"]
    Configs --> SkipNonRelated["skipAnalyzeNonRelatedMethods"]
    Configs --> SkipLibrary["skipPointerPropagationForLibraryMethod"]
    
    MaxThread --> |"affects"| Parallelism["Parallelism"]
    MaxPointerTime --> |"affects"| AnalysisTime["Analysis Timeout"]
    WholeProcessMode --> |"true = whole program"| AnalysisScope["Analysis Scope"]
    SkipNonRelated --> |"true = skip"| ReducedAnalysis["Reduced Analysis"]
    SkipLibrary --> |"true = skip"| ReducedPropagation["Library Propagation"]
    
    Parallelism --> |"improves"| OverallSpeed["Overall Speed"]
    Parallelism --> |"increases"| MemoryUsage["Memory Usage"]
    AnalysisTime --> |"affects"| Thoroughness["Analysis Thoroughness"]
    AnalysisScope --> |"expands"| Thoroughness
    AnalysisScope --> |"increases"| TotalTime["Total Analysis Time"]
    ReducedAnalysis --> |"reduces"| TotalTime
    ReducedPropagation --> |"reduces"| TotalTime
```

Sources: [doc/zh/argument.md:47-50](), [doc/zh/argument.md:86-106](), [doc/zh/argument.md:108-131](), [doc/zh/argument.md:132-186]()

## Analysis Mode Selection

AppShark provides different analysis modes, each with its own trade-offs between performance and thoroughness.

### When to Use Different Analysis Modes

```mermaid
flowchart TD
    Start["Choosing Analysis Mode"] --> AppSize["App Size & Complexity"]
    AppSize -->|"Small/Medium App"| WholeProcess["wholeProcessMode=true"]
    AppSize -->|"Large Complex App"| SliceMode["SliceMode (Default)"]
    
    WholeProcess --> Pros1["Pros: More thorough analysis\nMay find more vulnerabilities"]
    WholeProcess --> Cons1["Cons: Single-threaded\nMuch slower\nHigher memory usage"]
    
    SliceMode --> Pros2["Pros: Faster analysis\nParallel processing\nLower memory usage"]
    SliceMode --> Cons2["Cons: May miss certain paths\n(see SliceMode limitations)"]
    
    SliceMode --> DepthSetting["Set appropriate traceDepth"]
    DepthSetting --> |"Higher traceDepth"| MoreThorough["More thorough but slower"]
    DepthSetting --> |"Lower traceDepth"| Faster["Faster but may miss paths"]
```

Sources: [doc/zh/argument.md:86-106](), [doc/zh/faq.md:22-43]()

### SliceMode Limitation Example

SliceMode may miss certain taint flows when objects are aliased in a context outside the analyzed method:

```java
public class SliceMode {
    public static void main(String[] args) {
      A x = new A();
      A y = x;  // x and y point to the same object
      f(x, y);
    }
    void f(A x, A y) {
        dosource(x);
        dosink(y);
    }
    void dosource(A x) {
        x.f = source();
    }
    void dosink(A y) {
        sink(y.f);
    }
}
```

In SliceMode, analysis starts at function `f()`, missing the fact that `x` and `y` point to the same object, resulting in missed detection of the taint flow from source to sink.

Sources: [doc/zh/faq.md:22-43]()

## Frequently Asked Questions

### What is the relationship between AppShark and Soot?

AppShark analyzes the Jimple IR generated by Soot. Soot serves as the foundation for AppShark, but AppShark has its own rule system, pointer analysis, and taint analysis algorithms.

Sources: [doc/zh/faq.md:16-17]()

### What is the relationship between AppShark and FlowDroid?

AppShark uses FlowDroid's modules for parsing Android manifest files, XML files, and various resource files. However, AppShark has its own independent rule system, pointer analysis, and taint analysis algorithms.

Sources: [doc/zh/faq.md:19-20]()

### Is AppShark's analysis field-sensitive?

Yes, AppShark's analysis is field-sensitive, meaning it doesn't confuse the propagation of different fields. For example:

```java
public class FieldSensitive {
    public static void main() {
        A x = new A();
        x.f1 = source();
        sink(x.f2);
    }
}
```

This will not create a path from source to sink because `x.f1` and `x.f2` are different fields.

Sources: [doc/zh/faq.md:45-57]()

### What problems can't AppShark solve?

AppShark is a static analysis engine and cannot solve problems that require running the application:
- Detecting API calls before accepting privacy policies
- Collecting runtime function call traces
- Other dynamic analysis tasks

Sources: [doc/zh/faq.md:59-61]()

### Is AppShark suitable for privacy compliance issues?

Static scanning cannot cover all privacy compliance scenarios, especially issues related to excessive, frequent, or non-consensual data collection. However, AppShark can effectively identify the existence of privacy-related data flows in applications.

Sources: [doc/zh/faq.md:73-74]()

### What should I do when a rule reports "too many rules" error?

Occasionally, poorly written rules might match too many sources and sinks. If you encounter a message like `rule xxxx has too many rules: xxxx, dropped`, you can increase the `ruleMaxAnalyzer` parameter (default is 5000).

Sources: [doc/zh/argument.md:77-80]()

### Understanding the Rules to Engine Connection

```mermaid
graph TD
    subgraph "Rule Definition"
        Rules["Rule JSON Files"]
        RuleTypes["Rule Types"]
        RuleTypes --> DirectMode["DirectMode\n(Explicit Entry)"]
        RuleTypes --> SliceMode["SliceMode\n(Source-Sink Based)"]
        RuleTypes --> ConstStringMode["ConstStringMode\n(Target String Based)"]
    end
    
    subgraph "Engine Parameters"
        Config["config.json5"]
        Config --> WholeProcess["wholeProcessMode"]
        Config --> MaxPointer["maxPointerAnalyzeTime"]
        Config --> MaxThread["maxThread"]
        Config --> SkipNonRelated["skipAnalyzeNonRelatedMethods"]
        Config --> SkipLibrary["skipPointerPropagationForLibraryMethod"]
    end
    
    subgraph "Analysis Process"
        TwoStage["TwoStagePointerAnalyze"]
        PathFinder["TaintPathFinder"]
    end
    
    Rules --> RuleInterpreter["Rule Interpreter"]
    RuleInterpreter --> TwoStage
    WholeProcess -->|"affects"| TwoStage
    MaxPointer -->|"limits"| TwoStage
    MaxThread -->|"controls parallelism"| TwoStage
    SkipNonRelated -->|"optimizes"| TwoStage
    SkipLibrary -->|"optimizes"| TwoStage
    TwoStage --> PathFinder
    PathFinder --> Results["Results"]
```

Sources: [README.md:51-60](), [doc/zh/argument.md:88-107]()

## Engine Configuration Issues

### Library Methods and Pointer Propagation

The `skipPointerPropagationForLibraryMethod` parameter (default: true) affects how library methods like `StringBuffer.append()` are analyzed:

```java
Class C {
    void f() {
        StringBuffer s1 = new StringBuffer();
        StringBuffer s2 = null;
        StringBuffer s3 = s2;
        s2 = s1.append("aa");
        String s = s3.toString();
    }
}
```

With `skipPointerPropagationForLibraryMethod=true`:
- s1 → {new StringBuffer()}
- s2 → {new StringBuffer(), null}
- s3 → {null}

With `skipPointerPropagationForLibraryMethod=false`:
- s1 → {new StringBuffer()}
- s2 → {new StringBuffer(), null}
- s3 → {new StringBuffer(), null}

The second option might be more accurate but less performant.

Sources: [doc/zh/argument.md:132-186]()

## Rule-Related Issues

### Too Many Rules Error

**Issue**: Seeing the error `rule xxxx has too many rules: xxxx, dropped`  
**Solution**: Increase the `ruleMaxAnalyzer` parameter (default is 5000) to allow more extensive rule matching.

```json
{
  "apkPath": "/path/to/app.apk",
  "ruleMaxAnalyzer": 10000
}
```

This can happen if rules are written in a way that matches too many source/sink pairs.

Sources: [doc/zh/argument.md:77-80]()

### Runtime Exceeds Expectations

AppShark's runtime consists of three main phases:
1. App preprocessing and Jimple generation
2. Pointer analysis
3. Vulnerability detection

The `maxPointerAnalyzeTime` parameter only affects the second phase. If CPU utilization is consistently low, consider increasing the `maxThread` parameter to improve overall performance.

Sources: [doc/zh/faq.md:63-71]()

### Result Interpretation

If you're experiencing unexpected results (false positives or missed vulnerabilities):

1. Check the `traceDepth` in your rule definition - higher values provide more thorough analysis
2. Review your sanitizer definitions to filter out false positives
3. Consider the limitations of your chosen analysis mode (SliceMode vs. wholeProcessMode)
4. For detailed vulnerability paths, examine the HTML reports referenced in the results.json file

Sources: [doc/zh/result.md:15-30](), [doc/zh/result.md:75-96]()