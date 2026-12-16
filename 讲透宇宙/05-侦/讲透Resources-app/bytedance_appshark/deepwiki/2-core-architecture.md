<!-- source: DeepWiki mcp.deepwiki.com · repo bytedance/appshark · page 2 Core Architecture · fetched 2026-11-16 -->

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

