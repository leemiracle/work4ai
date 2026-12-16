<!-- source: DeepWiki mcp.deepwiki.com · repo bytedance/appshark · page 3 Taint Analysis System · fetched 2026-11-16 -->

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

