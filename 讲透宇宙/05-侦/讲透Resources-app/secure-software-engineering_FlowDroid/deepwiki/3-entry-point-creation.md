<!-- source: DeepWiki mcp.deepwiki.com · repo secure-software-engineering/FlowDroid · page 3 Entry Point Creation · fetched 2026-11-16 -->

# Entry Point Creation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [soot-infoflow-android/src/soot/jimple/infoflow/android/axml/AXmlElement.java](soot-infoflow-android/src/soot/jimple/infoflow/android/axml/AXmlElement.java)
- [soot-infoflow-android/src/soot/jimple/infoflow/android/axml/AXmlNode.java](soot-infoflow-android/src/soot/jimple/infoflow/android/axml/AXmlNode.java)
- [soot-infoflow-android/src/soot/jimple/infoflow/android/axml/flags/BitwiseFlagSystem.java](soot-infoflow-android/src/soot/jimple/infoflow/android/axml/flags/BitwiseFlagSystem.java)
- [soot-infoflow-android/src/soot/jimple/infoflow/android/iccta/IccInstrumentDestination.java](soot-infoflow-android/src/soot/jimple/infoflow/android/iccta/IccInstrumentDestination.java)
- [soot-infoflow-android/src/soot/jimple/infoflow/android/manifest/BaseProcessManifest.java](soot-infoflow-android/src/soot/jimple/infoflow/android/manifest/BaseProcessManifest.java)
- [soot-infoflow-android/src/soot/jimple/infoflow/android/source/parsers/xml/XMLSourceSinkParser.java](soot-infoflow-android/src/soot/jimple/infoflow/android/source/parsers/xml/XMLSourceSinkParser.java)
- [soot-infoflow-summaries/src/soot/jimple/infoflow/methodSummary/xml/AbstractXMLReader.java](soot-infoflow-summaries/src/soot/jimple/infoflow/methodSummary/xml/AbstractXMLReader.java)
- [soot-infoflow/src/soot/jimple/infoflow/aliasing/Aliasing.java](soot-infoflow/src/soot/jimple/infoflow/aliasing/Aliasing.java)
- [soot-infoflow/src/soot/jimple/infoflow/entryPointCreators/BaseEntryPointCreator.java](soot-infoflow/src/soot/jimple/infoflow/entryPointCreators/BaseEntryPointCreator.java)
- [soot-infoflow/src/soot/jimple/infoflow/entryPointCreators/DefaultEntryPointCreator.java](soot-infoflow/src/soot/jimple/infoflow/entryPointCreators/DefaultEntryPointCreator.java)
- [soot-infoflow/src/soot/jimple/infoflow/entryPointCreators/SequentialEntryPointCreator.java](soot-infoflow/src/soot/jimple/infoflow/entryPointCreators/SequentialEntryPointCreator.java)

</details>



Entry point creation is the process of generating synthetic entry points (dummy main methods) that simulate program execution for static analysis. These synthetic methods serve as starting points for FlowDroid's IFDS-based data flow analysis.

## Purpose and Scope

This page explains the overall architecture and concept of entry point creation in FlowDroid. For implementation details of the base classes used for general Java programs, see [Base Entry Point Creator](#3.1). For Android-specific entry point generation that models component lifecycles, see [Android Component Lifecycles](#3.2).

Entry point creation is critical because:
- Android applications lack traditional `main()` methods
- The Android framework controls component lifecycle and method invocation order
- Static analysis requires explicit entry points to begin propagating taints
- Multiple entry points may need to be analyzed with arbitrary or specific orderings

## Architecture Overview

The entry point creation system is built on an abstract base class with concrete implementations for different use cases:

```mermaid
graph TB
    IEntryPointCreator["IEntryPointCreator<br/>(interface)"]
    BaseEntryPointCreator["BaseEntryPointCreator<br/>(abstract)<br/>Core functionality"]
    
    DefaultEntryPointCreator["DefaultEntryPointCreator<br/>Arbitrary invocation order"]
    SequentialEntryPointCreator["SequentialEntryPointCreator<br/>Sequential invocation"]
    AndroidEntryPointCreator["AndroidEntryPointCreator<br/>Android component lifecycles"]
    
    ActivityCreator["ActivityEntryPointCreator"]
    ServiceCreator["ServiceEntryPointCreator"]
    BroadcastCreator["BroadcastReceiverEntryPointCreator"]
    ContentProviderCreator["ContentProviderEntryPointCreator"]
    
    IEntryPointCreator --> BaseEntryPointCreator
    BaseEntryPointCreator --> DefaultEntryPointCreator
    BaseEntryPointCreator --> SequentialEntryPointCreator
    BaseEntryPointCreator --> AndroidEntryPointCreator
    
    AndroidEntryPointCreator -.uses.-> ActivityCreator
    AndroidEntryPointCreator -.uses.-> ServiceCreator
    AndroidEntryPointCreator -.uses.-> BroadcastCreator
    AndroidEntryPointCreator -.uses.-> ContentProviderCreator
    
    style BaseEntryPointCreator fill:#f9f9f9,stroke:#333,stroke-width:2px
    style AndroidEntryPointCreator fill:#f9f9f9,stroke:#333,stroke-width:2px
```

**Sources:** [soot-infoflow/src/soot/jimple/infoflow/entryPointCreators/BaseEntryPointCreator.java:1-984](), [soot-infoflow/src/soot/jimple/infoflow/entryPointCreators/DefaultEntryPointCreator.java:1-139](), [soot-infoflow/src/soot/jimple/infoflow/entryPointCreators/SequentialEntryPointCreator.java:1-91]()

## Core Components

### BaseEntryPointCreator

The `BaseEntryPointCreator` abstract class provides the foundation for all entry point creators:

| Component | Responsibility | Key Methods |
|-----------|---------------|-------------|
| `createDummyMain()` | Public API to generate entry point | Entry point for creation process |
| `createDummyMainInternal()` | Abstract method for subclass implementation | Must be overridden by implementors |
| `generateClassConstructor()` | Creates instances of classes | Handles constructor selection and invocation |
| `buildMethodCall()` | Generates method invocation statements | Creates Jimple invoke statements |
| `getValueForType()` | Generates parameter values | Creates appropriate values for method parameters |

**Sources:** [soot-infoflow/src/soot/jimple/infoflow/entryPointCreators/BaseEntryPointCreator.java:68-984]()

### Entry Point Creation Process

```mermaid
flowchart TD
    Start["createDummyMain()"]
    LoadClasses["Load substitute classes<br/>if enabled"]
    CreateClass["getOrCreateDummyMainClass()<br/>Create or reuse class"]
    CreateMethod["createEmptyMainMethod()<br/>Generate method signature"]
    SetupBody["Setup method body<br/>LocalGenerator, opaque predicates"]
    Internal["createDummyMainInternal()<br/>(abstract - subclass implements)"]
    AddTag["Add SimulatedCodeElementTag"]
    Return["Return SootMethod"]
    
    Start --> LoadClasses
    LoadClasses --> CreateClass
    CreateClass --> CreateMethod
    CreateMethod --> SetupBody
    SetupBody --> Internal
    Internal --> AddTag
    AddTag --> Return
    
    style Internal fill:#f9f9f9,stroke:#333,stroke-width:2px
```

**Sources:** [soot-infoflow/src/soot/jimple/infoflow/entryPointCreators/BaseEntryPointCreator.java:142-166]()

The process involves several stages:

1. **Class Creation** ([BaseEntryPointCreator.java:182-208]()): 
   - Creates a dummy class named `dummyMainClass` (configurable)
   - Uses `SimulatedCodeElementTag` to mark synthetic code
   - Reuses existing dummy classes when possible to avoid name collisions

2. **Method Initialization** ([BaseEntryPointCreator.java:213-256]()):
   - Creates a static method with signature `void dummyMainMethod(String[])`
   - Generates a fresh method name if overwriting is disabled
   - Sets up the method body with appropriate locals

3. **Constructor Generation** ([BaseEntryPointCreator.java:513-707]()):
   - Identifies suitable constructors (prefers public, fewer parameters)
   - Recursively generates parameter values
   - Handles inner classes, abstract classes, and interfaces
   - Detects and prevents constructor loops

4. **Method Invocation** ([BaseEntryPointCreator.java:297-380]()):
   - Generates appropriate invoke expressions (static, virtual, interface, special)
   - Creates parameter values based on type
   - Generates return value locals when needed

**Sources:** [soot-infoflow/src/soot/jimple/infoflow/entryPointCreators/BaseEntryPointCreator.java:142-380]()

## Parameter Value Generation

Entry point creators must generate appropriate values for method parameters. The system uses a sophisticated approach:

```mermaid
graph TD
    GetValue["getValueForType(Type, constructionStack, parentClasses)"]
    CheckSimple{"Simple type?<br/>(primitive, String)"}
    SimpleValue["Return default constant<br/>0, false, empty string"]
    CheckRefType{"RefType?"}
    CheckParent{"Compatible<br/>parent exists?"}
    ReuseParent["Reuse existing local"]
    CheckSystem{"System class?<br/>(ignoreSystemClassParams)"}
    ReturnNull1["Return NullConstant"]
    GenerateConstructor["generateClassConstructor()<br/>Create new instance"]
    CheckArray{"ArrayType?"}
    BuildArray["buildArrayOfType()<br/>Create single-element array"]
    ReturnNull2["Return NullConstant"]
    
    GetValue --> CheckSimple
    CheckSimple -->|Yes| SimpleValue
    CheckSimple -->|No| CheckRefType
    CheckRefType -->|Yes| CheckParent
    CheckParent -->|Yes| ReuseParent
    CheckParent -->|No| CheckSystem
    CheckSystem -->|Yes| ReturnNull1
    CheckSystem -->|No| GenerateConstructor
    CheckRefType -->|No| CheckArray
    CheckArray -->|Yes| BuildArray
    CheckArray -->|No| ReturnNull2
    
    style GetValue fill:#f9f9f9,stroke:#333,stroke-width:2px
```

**Sources:** [soot-infoflow/src/soot/jimple/infoflow/entryPointCreators/BaseEntryPointCreator.java:397-472]()

### Constructor Loop Prevention

A critical feature is the detection of constructor loops where `Class A` requires `Class B` for its constructor, and `Class B` requires `Class A`:

```mermaid
flowchart TD
    Start["generateClassConstructor(SootClass, constructionStack)"]
    CheckFailed{"In failedClasses?"}
    ReturnNull1["Return null"]
    CheckExisting{"Local exists<br/>in cache?"}
    ReuseLocal["Return existing local"]
    CheckLoop{"Class in<br/>constructionStack?"}
    WarnLoop["Log warning<br/>if enabled"]
    CreateNull["Create null local"]
    AddToStack["Add to constructionStack"]
    FindConstructor["Find best constructor"]
    GenParams["Generate parameter values<br/>(recursive with newStack)"]
    CreateInstance["Create NewExpr<br/>Invoke constructor"]
    
    Start --> CheckFailed
    CheckFailed -->|Yes| ReturnNull1
    CheckFailed -->|No| CheckExisting
    CheckExisting -->|Yes| ReuseLocal
    CheckExisting -->|No| CheckLoop
    CheckLoop -->|Yes| WarnLoop
    WarnLoop --> CreateNull
    CheckLoop -->|No| AddToStack
    AddToStack --> FindConstructor
    FindConstructor --> GenParams
    GenParams --> CreateInstance
    
    style CheckLoop fill:#f9f9f9,stroke:#333,stroke-width:2px
```

**Sources:** [soot-infoflow/src/soot/jimple/infoflow/entryPointCreators/BaseEntryPointCreator.java:577-707]()

The `constructionStack` parameter tracks classes currently being constructed. When a class is encountered that's already in the stack, the method returns a null constant to break the loop.

## Entry Point Types

FlowDroid provides three main entry point creator implementations:

### DefaultEntryPointCreator

Simulates **arbitrary invocation order** using opaque predicates and loops:

```mermaid
graph LR
    Start["NopStmt (start)"]
    Cond1["if intCounter == 0"]
    Method1["Invoke method1()"]
    Cond2["if intCounter == 1"]
    Method2["Invoke method2()"]
    Cond3["if intCounter == 2"]
    Method3["Invoke method3()"]
    End["NopStmt (end)"]
    Loop["goto start"]
    
    Start --> Cond1
    Cond1 -->|true| Method1
    Cond1 -->|false| Cond2
    Method1 --> Cond2
    Cond2 -->|true| Method2
    Cond2 -->|false| Cond3
    Method2 --> Cond3
    Cond3 -->|true| Method3
    Method3 --> End
    Cond3 -->|false| End
    End --> Loop
    Loop --> Start
```

This simulates all possible orderings by making the analysis assume any method could execute at any time.

**Sources:** [soot-infoflow/src/soot/jimple/infoflow/entryPointCreators/DefaultEntryPointCreator.java:67-121]()

### SequentialEntryPointCreator

Generates a **simple sequential list** of method invocations without branching:

```
constructor1()
method1()
method2()
constructor2()
method3()
return
```

Each method is invoked exactly once in order.

**Sources:** [soot-infoflow/src/soot/jimple/infoflow/entryPointCreators/SequentialEntryPointCreator.java:45-78]()

### AndroidEntryPointCreator

Models **Android component lifecycles** with callbacks and framework methods. See [Android Component Lifecycles](#3.2) for details.

## Configuration Options

`BaseEntryPointCreator` provides numerous configuration options:

| Option | Method | Default | Purpose |
|--------|--------|---------|---------|
| Substitute call params | `setSubstituteCallParams(boolean)` | `false` | Allow instantiation of abstract classes/interfaces |
| Substitute classes | `setSubstituteClasses(List<String>)` | `null` | Classes to use for substitution |
| Allow self references | `setAllowSelfReferences(boolean)` | `false` | Allow `A.foo()` to receive `A` as parameter |
| Shallow mode | `setShallowMode(boolean)` | `false` | Use default values instead of creating nested objects |
| Ignore system class params | `setIgnoreSystemClassParams(boolean)` | `true` | Pass `null` for system class parameters |
| Allow non-public constructors | `setAllowNonPublicConstructors(boolean)` | `true` | Use private/protected constructors |
| Overwrite dummy main | `setOverwriteDummyMainMethod(boolean)` | `false` | Replace existing dummy main vs. create new |
| Warn on constructor loop | `setWarnOnConstructorLoop(boolean)` | `false` | Log warnings for constructor loops |

**Sources:** [soot-infoflow/src/soot/jimple/infoflow/entryPointCreators/BaseEntryPointCreator.java:80-951]()

## Generated Code Structure

The generated dummy main method has the following structure:

```mermaid
flowchart TD
    MethodStart["Method: void dummyMainMethod(String[])"]
    ThisLocal["Local: String[] parameter"]
    IntCounter["Local: int intCounter = 0"]
    Constructors["Generate class constructors<br/>Store in locals"]
    MethodCalls["Generate method invocations<br/>With opaque predicates if needed"]
    Cleanup["Null out temporary locals"]
    Return["return"]
    
    MethodStart --> ThisLocal
    ThisLocal --> IntCounter
    IntCounter --> Constructors
    Constructors --> MethodCalls
    MethodCalls --> Cleanup
    Cleanup --> Return
    
    style MethodStart fill:#f9f9f9,stroke:#333,stroke-width:2px
```

**Sources:** [soot-infoflow/src/soot/jimple/infoflow/entryPointCreators/BaseEntryPointCreator.java:213-256]()

All generated code elements are marked with `SimulatedCodeElementTag` ([BaseEntryPointCreator.java:164]()) to distinguish them from application code during analysis.

## Integration with Analysis Pipeline

Entry point creators integrate into the analysis pipeline at the preprocessing stage:

```mermaid
sequenceDiagram
    participant Setup as SetupApplication
    participant CallbackAnalyzer
    participant EntryPointCreator
    participant Soot as Soot Scene
    participant Infoflow
    
    Setup->>CallbackAnalyzer: Discover callbacks
    CallbackAnalyzer-->>Setup: Component callbacks
    Setup->>EntryPointCreator: createDummyMain()
    EntryPointCreator->>Soot: Create dummyMainClass
    EntryPointCreator->>Soot: Add dummyMainMethod
    EntryPointCreator-->>Setup: Return SootMethod
    Setup->>Infoflow: Set entry points
    Infoflow->>Soot: Construct ICFG from entry points
```

**Sources:** [soot-infoflow/src/soot/jimple/infoflow/entryPointCreators/BaseEntryPointCreator.java:142-166]()

The generated entry point method becomes the starting point for:
1. Call graph construction
2. ICFG (Interprocedural Control Flow Graph) generation  
3. Taint seed initialization
4. IFDS solver execution

## Failed Classes and Methods

During entry point creation, some classes or methods may fail to instantiate or invoke. The system tracks these:

| Tracking Set | Purpose | Access Method |
|--------------|---------|---------------|
| `failedClasses` | Classes that couldn't be instantiated | `getFailedClasses()` |
| `failedMethods` | Methods that couldn't be invoked | `getFailedMethods()` |

Common failure reasons:
- No suitable constructor available
- Constructor loop detected
- Phantom classes without body information
- Abstract classes without substitution enabled
- System classes excluded by configuration

**Sources:** [soot-infoflow/src/soot/jimple/infoflow/entryPointCreators/BaseEntryPointCreator.java:78-130]()

## Summary

Entry point creation is a foundational component of FlowDroid's analysis infrastructure. It bridges the gap between the lack of traditional entry points (especially in Android) and the requirements of static taint analysis. The system provides:

- **Flexibility**: Multiple implementations for different use cases
- **Robustness**: Constructor loop detection, failure tracking
- **Configurability**: Extensive options for controlling generation behavior
- **Integration**: Seamless connection with the IFDS solver and call graph construction

For concrete implementations and additional details, refer to:
- [Base Entry Point Creator](#3.1) - Java program entry point generation
- [Android Component Lifecycles](#3.2) - Android-specific lifecycle modeling

---

