<!-- source: DeepWiki mcp.deepwiki.com · repo bytedance/appshark · page 7 Performance Monitoring · fetched 2026-11-16 -->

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

