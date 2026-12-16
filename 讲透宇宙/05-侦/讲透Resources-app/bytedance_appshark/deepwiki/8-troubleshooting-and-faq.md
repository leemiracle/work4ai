<!-- source: DeepWiki mcp.deepwiki.com · repo bytedance/appshark · page 8 Troubleshooting and FAQ · fetched 2026-11-16 -->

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