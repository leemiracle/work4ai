<!-- source: DeepWiki mcp.deepwiki.com · repo secure-software-engineering/FlowDroid · page 4 Method Summaries · fetched 2026-11-16 -->

# Method Summaries

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [soot-infoflow-integration/test/soot/jimple/infoflow/collections/test/junit/AliasMapTests.java](soot-infoflow-integration/test/soot/jimple/infoflow/collections/test/junit/AliasMapTests.java)
- [soot-infoflow-summaries/src/soot/jimple/infoflow/methodSummary/taintWrappers/SummaryTaintWrapper.java](soot-infoflow-summaries/src/soot/jimple/infoflow/methodSummary/taintWrappers/SummaryTaintWrapper.java)
- [soot-infoflow-summaries/summariesManual/android.net.Uri$Builder.xml](soot-infoflow-summaries/summariesManual/android.net.Uri$Builder.xml)
- [soot-infoflow-summaries/summariesManual/java.util.function.UnaryOperator.xml](soot-infoflow-summaries/summariesManual/java.util.function.UnaryOperator.xml)
- [soot-infoflow-summaries/summariesManual/java.util.stream.Stream.xml](soot-infoflow-summaries/summariesManual/java.util.stream.Stream.xml)
- [soot-infoflow-summaries/test/soot/jimple/infoflow/test/methodSummary/ApiClassClient.java](soot-infoflow-summaries/test/soot/jimple/infoflow/test/methodSummary/ApiClassClient.java)
- [soot-infoflow-summaries/test/soot/jimple/infoflow/test/methodSummary/Data.java](soot-infoflow-summaries/test/soot/jimple/infoflow/test/methodSummary/Data.java)
- [soot-infoflow-summaries/test/soot/jimple/infoflow/test/methodSummary/junit/SummaryTaintWrapperTests.java](soot-infoflow-summaries/test/soot/jimple/infoflow/test/methodSummary/junit/SummaryTaintWrapperTests.java)
- [soot-infoflow/src/soot/jimple/infoflow/typing/TypeUtils.java](soot-infoflow/src/soot/jimple/infoflow/typing/TypeUtils.java)
- [soot-infoflow/test/soot/jimple/infoflow/test/ListTestCode.java](soot-infoflow/test/soot/jimple/infoflow/test/ListTestCode.java)
- [soot-infoflow/test/soot/jimple/infoflow/test/junit/ListTests.java](soot-infoflow/test/soot/jimple/infoflow/test/junit/ListTests.java)

</details>



The Method Summaries system (also known as StubDroid) enables FlowDroid to model library methods precisely without analyzing their source code. This system provides pre-computed taint flow specifications in XML format that describe how data propagates through methods. When FlowDroid encounters a call to a library method during analysis, it applies the corresponding method summary instead of analyzing the method's implementation, significantly improving analysis scalability and precision.

This page provides a high-level overview of the method summary system architecture and its key components. For details on the XML format and summary creation process, see page 4.1 (Summary Generation). For implementation details of how summaries are applied during analysis, see page 4.2 (Taint Wrapper Implementation).

## System Architecture

The method summary system consists of three main layers: storage, data structures, and application logic.

**Method Summary Component Architecture**

```mermaid
graph TB
    subgraph "Application Layer"
        STW["SummaryTaintWrapper<br/>(ITaintPropagationWrapper)"]
        FRPS["SummaryFRPSHandler<br/>(IFollowReturnsPastSeedsHandler)"]
        Resolver["SummaryResolver"]
    end

    subgraph "Data Structures"
        MSP["IMethodSummaryProvider"]
        ESP["EagerSummaryProvider"]
        CS["ClassSummaries"]
        CMS["ClassMethodSummaries"]
        MS["MethodSummaries"]
        MF["MethodFlow"]
        MC["MethodClear"]
        FS["FlowSource"]
        FSink["FlowSink"]
        GD["GapDefinition"]
    end

    subgraph "Storage"
        XMLFiles["XML Summary Files<br/>(summariesManual/*.xml)"]
        XMLParser["XMLSourceSinkParser"]
    end

    subgraph "Integration Points"
        IFM["InfoflowManager"]
        APF["AccessPathFactory"]
        ICFG["ICFG"]
    end

    STW --> MSP
    STW --> Resolver
    STW --> FRPS
    MSP --> CS
    ESP -.implements.-> MSP
    CS --> CMS
    CMS --> MS
    MS --> MF
    MS --> MC
    MF --> FS
    MF --> FSink
    MF --> GD
    
    ESP --> XMLParser
    XMLParser --> XMLFiles
    
    IFM --> STW
    STW --> APF
    STW --> ICFG
```

Sources: [soot-infoflow-summaries/src/soot/jimple/infoflow/methodSummary/taintWrappers/SummaryTaintWrapper.java:105-125](), [soot-infoflow-summaries/src/soot/jimple/infoflow/methodSummary/data/provider/EagerSummaryProvider.java:1-30]()

### Core Components

| Component | Type | Purpose |
|-----------|------|---------|
| `SummaryTaintWrapper` | Taint Wrapper | Main interface between IFDS solver and summary system; implements `IReversibleTaintWrapper` |
| `IMethodSummaryProvider` | Interface | Abstraction for loading and retrieving summaries |
| `EagerSummaryProvider` | Provider Implementation | Loads all XML summaries eagerly at initialization |
| `ClassSummaries` | Container | Aggregates summaries for multiple classes that match a method signature |
| `MethodSummaries` | Container | Contains all flows and clears for a specific method |
| `MethodFlow` | Flow Specification | Defines a single taint flow from `FlowSource` to `FlowSink` |
| `MethodClear` | Clear Specification | Defines when taints are killed |
| `GapDefinition` | Gap Specification | Models callbacks where control flows to user code |
| `SummaryResolver` | Resolution Logic | Resolves which summary applies to a call site considering inheritance |
| `SummaryFRPSHandler` | FRPS Handler | Handles "Follow Returns Past Seeds" for gap returns |

Sources: [soot-infoflow-summaries/src/soot/jimple/infoflow/methodSummary/taintWrappers/SummaryTaintWrapper.java:98-133](), [soot-infoflow-summaries/src/soot/jimple/infoflow/methodSummary/data/summary/]()

## Summary Data Model

Method summaries are represented by a hierarchical data structure that maps to XML storage format.

**MethodFlow Data Structure Hierarchy**

```mermaid
graph TD
    CS["ClassSummaries"]
    CMS1["ClassMethodSummaries<br/>(class: java.util.stream.Stream)"]
    CMS2["ClassMethodSummaries<br/>(class: java.util.ArrayList)"]
    MS1["MethodSummaries<br/>(method: map)"]
    MS2["MethodSummaries<br/>(method: findFirst)"]
    MF1["MethodFlow"]
    MF2["MethodFlow"]
    MC["MethodClear"]
    
    FS1["FlowSource<br/>(Field: innerCollection)"]
    FSink1["FlowSink<br/>(Parameter 0, Gap)"]
    FS2["FlowSource<br/>(Return from Gap)"]
    FSink2["FlowSink<br/>(Return innerCollection)"]
    
    GD["GapDefinition<br/>(signature: apply)"]
    
    CS --> CMS1
    CS --> CMS2
    CMS1 --> MS1
    CMS1 --> MS2
    MS1 --> MF1
    MS1 --> MF2
    MS2 --> MC
    
    MF1 --> FS1
    MF1 --> FSink1
    FSink1 --> GD
    
    MF2 --> FS2
    MF2 --> FSink2
    FS2 --> GD
```

Sources: [soot-infoflow-summaries/src/soot/jimple/infoflow/methodSummary/data/summary/ClassSummaries.java](), [soot-infoflow-summaries/src/soot/jimple/infoflow/methodSummary/data/summary/MethodFlow.java](), [soot-infoflow-summaries/src/soot/jimple/infoflow/methodSummary/data/summary/GapDefinition.java]()

### SourceSinkType Enumeration

Flows describe taint propagation using typed source and sink endpoints:

| SourceSinkType | Meaning | Example |
|----------------|---------|---------|
| `Parameter` | Method parameter at specific index | Parameter 0 of `List.add(E element)` |
| `Field` | Instance or static field with access path | `Stream.innerCollection` field |
| `Return` | Method return value | Return value of `List.get(int)` |
| `GapBaseObject` | Base object for gap method calls | Base object when calling lambda |
| `AnyParameter` | Any/all method parameters | Used for over-approximation |

Sources: [soot-infoflow-summaries/src/soot/jimple/infoflow/methodSummary/data/summary/SourceSinkType.java](), [soot-infoflow-summaries/summariesManual/java.util.stream.Stream.xml:347-372]()

### XML Format Example

```xml
<method id="java.util.stream.Stream map(java.util.function.Function)">
  <flows>
    <!-- Pass the Function parameter to the gap -->
    <flow isAlias="false" typeChecking="false">
      <from sourceSinkType="Parameter" ParameterIndex="0" />
      <to sourceSinkType="GapBaseObject" 
          BaseType="java.util.function.Function" gap="1" />
    </flow>
    <!-- Pass stream elements into the Function -->
    <flow isAlias="false" typeChecking="false">
      <from sourceSinkType="Field"
            AccessPath="[java.util.stream.Stream: java.lang.Object innerCollection]"
            AccessPathTypes="[java.lang.Object]" />
      <to sourceSinkType="Parameter" ParameterIndex="0" gap="1" />
    </flow>
    <!-- Propagate Function return value to output stream -->
    <flow isAlias="false" typeChecking="false">
      <from sourceSinkType="Return" gap="1" />
      <to sourceSinkType="Return"
          AccessPath="[java.util.stream.Stream: java.lang.Object innerCollection]"
          AccessPathTypes="[java.lang.Object]" />
    </flow>
  </flows>
</method>
```

This example from [soot-infoflow-summaries/summariesManual/java.util.stream.Stream.xml:347-372]() shows how the `Stream.map()` method is modeled with gaps to handle the user-provided `Function` callback.

For complete details on the XML format and how summaries are created, see page 4.1 (Summary Generation).

## Summary Application Workflow

When a tainted `Abstraction` reaches a method call, `SummaryTaintWrapper.getTaintsForMethod()` is invoked to determine how taint propagates through the call.

**Summary Application During IFDS Solving**

```mermaid
sequenceDiagram
    participant Solver as "IFDSSolver"
    participant STW as "SummaryTaintWrapper"
    participant Resolver as "SummaryResolver"
    participant Provider as "IMethodSummaryProvider"
    
    Solver->>STW: getTaintsForMethod(stmt, d1, taintedAbs)
    STW->>STW: Extract InvokeExpr from stmt
    
    STW->>Resolver: getFlowSummariesForMethod(stmt, method)
    Resolver->>Provider: Query for summaries
    Provider-->>Resolver: ClassSummaries
    Resolver-->>STW: Resolved ClassSummaries
    
    STW->>STW: createTaintFromAccessPathOnCall(ap, stmt)
    Note over STW: Convert AccessPath to Taint<br/>(Parameter/Field/Return)
    
    STW->>STW: applyFlowsIterative(flows, workList)
    Note over STW: Match taints against flows<br/>Propagate through gaps if needed
    
    STW->>STW: createAccessPathFromTaint(taint, stmt)
    Note over STW: Convert Taint back to AccessPath
    
    STW-->>Solver: Set<Abstraction> (new taints)
```

Sources: [soot-infoflow-summaries/src/soot/jimple/infoflow/methodSummary/taintWrappers/SummaryTaintWrapper.java:752-813]()

### Key Application Steps

1. **Method Identification**: Extract the `InvokeExpr` and target `SootMethod` from the statement
2. **Summary Resolution**: Use `SummaryResolver` to find applicable summaries considering class hierarchy
3. **Taint Conversion**: Convert incoming `AccessPath` to internal `Taint` representation matching summary sources
4. **Flow Application**: Iteratively apply `MethodFlow` objects, handling gaps when control enters user code
5. **Clear Handling**: Check if any `MethodClear` specifications kill the incoming taint
6. **Result Conversion**: Convert resulting `Taint` objects back to `AccessPath` and wrap in `Abstraction`

For implementation details of these steps, see page 4.2 (Taint Wrapper Implementation).

Sources: [soot-infoflow-summaries/src/soot/jimple/infoflow/methodSummary/taintWrappers/SummaryTaintWrapper.java:510-549](), [soot-infoflow-summaries/src/soot/jimple/infoflow/methodSummary/taintWrappers/SummaryTaintWrapper.java:604-698]()

## Type Checking and Refinement

The summary system integrates with `TypeUtils` to ensure type safety when propagating taints through summaries.

**Type Checking During Summary Application**

```mermaid
graph LR
    AP1["AccessPath<br/>(baseType: String)"]
    Taint["Taint<br/>(baseType: String)"]
    Flow["MethodFlow<br/>(Object flow)"]
    Taint2["Taint<br/>(baseType: Object)"]
    AP2["AccessPath<br/>(refined: String)"]
    
    AP1 -->|"createTaintFromAccessPath"| Taint
    Taint -->|"match flow"| Flow
    Flow -->|"propagate"| Taint2
    Taint2 -->|"createAccessPathFromTaint"| AP2
    
    TypeUtils -->|"checkCast"| Flow
    TypeUtils -->|"getMorePreciseType"| AP2
```

Sources: [soot-infoflow-summaries/src/soot/jimple/infoflow/methodSummary/taintWrappers/SummaryTaintWrapper.java:604-698]()

### TypeUtils Integration

The `TypeUtils` class ([soot-infoflow/src/soot/jimple/infoflow/typing/TypeUtils.java:36-419]()) provides several key methods used during summary application:

| Method | Purpose | Usage in Summaries |
|--------|---------|-------------------|
| `checkCast(Type dest, Type source)` | Verify if cast is valid | Check if taint type matches flow specification |
| `getMorePreciseType(Type refinement, Type declared)` | Find more precise type | Narrow type when propagating through typed flows |
| `getTypeFromString(String type)` | Parse type from string | Convert XML type specifications to Soot types |
| `canStoreType(FastHierarchy fh, Type child, Type parent)` | Check assignment compatibility | Validate flow type compatibility |
| `buildArrayOrAddDimension(Type type, Type arrayType)` | Handle array types | Propagate taints through array operations |

When summaries specify access paths with types (e.g., `AccessPathTypes="[java.lang.String]"`), these are validated against the actual tainted values using type checking. The system may refine types to be more precise based on flow context.

Sources: [soot-infoflow/src/soot/jimple/infoflow/typing/TypeUtils.java:83-118](), [soot-infoflow/src/soot/jimple/infoflow/typing/TypeUtils.java:192-244](), [soot-infoflow/src/soot/jimple/infoflow/typing/TypeUtils.java:246-314]()

## Gap Handling for Callbacks

A critical feature of the summary system is **gap handling**, which models points where library code calls into user-provided code (e.g., lambdas, callbacks).

**Gap Flow Through User Code**

```mermaid
sequenceDiagram
    participant STW as "SummaryTaintWrapper"
    participant FRPS as "SummaryFRPSHandler"
    participant Solver as "IFDSSolver"
    participant UserCode as "User Implementation"
    
    Note over STW: Applying Stream.map() summary
    STW->>STW: Match flow to gap<br/>(GapDefinition for Function.apply)
    STW->>STW: Store AccessPathPropagator<br/>in userCodeTaints map
    STW->>Solver: Propagate taint into gap<br/>(Function.apply method)
    
    Solver->>UserCode: Analyze user's lambda
    Note over UserCode: Taint flows through<br/>user code
    UserCode->>Solver: Return with taint
    
    Solver->>FRPS: handleFollowReturnsPastSeeds(d1, retStmt, d2)
    FRPS->>FRPS: Lookup stored propagators<br/>from userCodeTaints
    FRPS->>FRPS: createTaintFromAccessPathOnReturn()
    FRPS->>STW: Continue with remaining flows
    STW->>STW: Apply flows after gap<br/>(Return to Stream.innerCollection)
    STW-->>Solver: Final abstractions
```

Sources: [soot-infoflow-summaries/src/soot/jimple/infoflow/methodSummary/taintWrappers/SummaryTaintWrapper.java:133-361]()

### AccessPathPropagator Tracking

The `AccessPathPropagator` class tracks taint state as it flows through gaps:

```mermaid
graph TD
    APP1["AccessPathPropagator<br/>(taint: stream.innerCollection)<br/>(gap: null)<br/>(parent: null)"]
    APP2["AccessPathPropagator<br/>(taint: param0)<br/>(gap: Function.apply)<br/>(parent: APP1)"]
    APP3["AccessPathPropagator<br/>(taint: returnValue)<br/>(gap: Function.apply)<br/>(parent: APP1)"]
    APP4["AccessPathPropagator<br/>(taint: result.innerCollection)<br/>(gap: null)<br/>(parent: null)"]
    
    APP1 -->|"Enter gap"| APP2
    APP2 -->|"User code returns"| APP3
    APP3 -->|"Exit gap"| APP4
```

When entering a gap, the system:
1. Creates an `AccessPathPropagator` with gap information and links to parent propagator
2. Stores it in `userCodeTaints` multimap keyed by `(d1, gapMethod)`
3. Propagates taint into the user code method

When returning from a gap, `SummaryFRPSHandler`:
1. Looks up stored propagators for the current method
2. Converts return value to taint representation
3. Continues flow application using the parent propagator's context

Sources: [soot-infoflow-summaries/src/soot/jimple/infoflow/methodSummary/taintWrappers/SummaryTaintWrapper.java:121-122](), [soot-infoflow-summaries/src/soot/jimple/infoflow/methodSummary/taintWrappers/SummaryTaintWrapper.java:230-292]()

### Gap Flow Examples

Common gap patterns in summaries:

| Library Method | Gap | Flow Pattern |
|----------------|-----|--------------|
| `Stream.map(Function)` | `Function.apply(T)` | Stream element → Function param → Function return → Result stream |
| `Stream.filter(Predicate)` | `Predicate.test(T)` | Stream element → Predicate param; Stream → Result stream |
| `List.forEach(Consumer)` | `Consumer.accept(T)` | List element → Consumer param |
| `Stream.collect(Supplier, BiConsumer, BiConsumer)` | Multiple gaps | Complex multi-gap flow with accumulator |

Sources: [soot-infoflow-summaries/summariesManual/java.util.stream.Stream.xml:119-145](), [soot-infoflow-summaries/summariesManual/java.util.stream.Stream.xml:250-287](), [soot-infoflow-summaries/summariesManual/java.util.stream.Stream.xml:347-372]()

For detailed FRPS handling implementation, see page 4.2 (Taint Wrapper Implementation).

## Summary Resolution

`SummaryResolver` determines which summary to apply at a call site, considering the class hierarchy and method overriding.

**Summary Resolution Algorithm**

```mermaid
graph TD
    Start["Call site with<br/>method signature"]
    
    Provider["IMethodSummaryProvider.getMethodFlows()"]
    Start --> Provider
    
    ExactClass["Check declaring class<br/>exact match"]
    Provider --> ExactClass
    
    Super["Check superclasses<br/>(FastHierarchy)"]
    ExactClass -->|"No match"| Super
    
    Interface["Check implemented<br/>interfaces"]
    Super -->|"No match"| Interface
    
    Covariant["Check covariant return/<br/>contravariant params"]
    Interface --> Covariant
    
    Return["Return ClassSummaries<br/>with applicable flows"]
    ExactClass -->|"Match"| Return
    Super -->|"Match"| Return
    Interface -->|"Match"| Return
    Covariant -->|"Match"| Return
    
    None["Return null<br/>(no summary)"]
    Covariant -->|"No match"| None
```

Sources: [soot-infoflow-summaries/src/soot/jimple/infoflow/methodSummary/taintWrappers/resolvers/SummaryResolver.java]()

### Resolution Steps

1. **Direct Match**: Check if the method's declaring class has a summary
2. **Superclass Lookup**: Walk up the class hierarchy using `FastHierarchy.getSuperclassesOf()`
3. **Interface Lookup**: Check all implemented interfaces using `FastHierarchy.getAllImplementedInterfaces()`
4. **Covariance Check**: Use `TypeUtils.isOverriden()` to check if method overrides a summarized method with type variance

The resolver returns a `ClassSummaries` object that may contain summaries from multiple classes (e.g., an interface and implementation), allowing the `SummaryTaintWrapper` to apply all relevant flows.

### Example Resolution

For a call to `ArrayList.add(E)`:
1. Check for summary on `java.util.ArrayList` → Not found
2. Check superclass `java.util.AbstractList` → Not found
3. Check interface `java.util.List` → Found! Summary defines flow from parameter to field
4. Return `ClassSummaries` containing the `List.add` summary

Sources: [soot-infoflow-summaries/src/soot/jimple/infoflow/methodSummary/taintWrappers/SummaryTaintWrapper.java:415-418](), [soot-infoflow/src/soot/jimple/infoflow/typing/TypeUtils.java:378-403]()

## Common Flow Patterns

The summary system handles diverse taint propagation patterns through library methods.

### Flow Pattern Catalog

| Pattern | XML Structure | Example Method | Test Case |
|---------|--------------|----------------|-----------|
| **Parameter to Return** | `Parameter[i]` → `Return` | `ApiClass.standardFlow(Object)` | [ApiClassClient.java:36-41]() |
| **Parameter to Field** | `Parameter[i]` → `Field[...]` | `List.add(E)` | [ApiClassClient.java:43-49]() |
| **Field to Field** | `Field[a.b]` → `Field[a.c]` | `ApiClass.swap()` | [ApiClassClient.java:85-92]() |
| **Field to Return** | `Field[...]` → `Return` | `List.get(int)` | [ListTestCode.java:70-80]() |
| **Parameter to Parameter** | `Parameter[i]` → `Parameter[j]` | `ApiClass.paraToparaFlow2()` | [ApiClassClient.java:126-134]() |
| **Gap Flow** | `Parameter` → `GapBaseObject` → `Return[gap]` → `Return` | `Stream.map(Function)` | [ApiClassClient.java:385-390]() |
| **Multi-Gap Flow** | Multiple gaps with accumulator | `Stream.collect(Supplier, BiConsumer, BiConsumer)` | [ApiClassClient.java:392-400]() |
| **Clear Flow** | `<clears>` with `preventPropagation` | `Collection.clear()` | [ApiClassClient.java:287-292]() |

Sources: [soot-infoflow-summaries/test/soot/jimple/infoflow/test/methodSummary/ApiClassClient.java:36-613](), [soot-infoflow-summaries/test/soot/jimple/infoflow/test/methodSummary/junit/SummaryTaintWrapperTests.java:28-358]()

### Complex Example: Stream Processing Pipeline

The Java Stream API demonstrates the full power of gap-based summaries:

```mermaid
graph LR
    Source["List.add(secret)"]
    Stream["list.stream()"]
    Map["map(s -> transform)"]
    Filter["filter(s -> check)"]
    Collect["collect(Collectors.toSet())"]
    Sink["sink(result)"]
    
    Source --> Stream
    Stream --> Map
    Map --> Filter
    Filter --> Collect
    Collect --> Sink
    
    MapGap["Gap: Function.apply"]
    FilterGap["Gap: Predicate.test"]
    
    Map -.-> MapGap
    Filter -.-> FilterGap
```

Test case from [ApiClassClient.java:424-432]():
```java
public void streamFilterTest() {
    String tainted = stringSource();
    List<String> list = new ArrayList<>();
    list.add(tainted);
    list.add(" ");
    list.add("World");
    Set<String> strings = list.stream()
        .filter(s -> s.startsWith("x"))
        .collect(Collectors.toSet());
    sink(strings.toString());
}
```

This flow is handled by summaries:
1. `List.add()` flows parameter to `innerCollection` field
2. `List.stream()` flows `innerCollection` to returned `Stream.innerCollection`
3. `Stream.filter()` creates gap for `Predicate.test()`, propagates element to gap parameter
4. User lambda analyzes: `s.startsWith("x")` doesn't leak taint
5. `Stream.filter()` propagates `innerCollection` to result (no filter on taint in this implementation)
6. `Stream.collect()` flows `innerCollection` to result collection
7. Taint reaches sink through `toString()`

Sources: [soot-infoflow-summaries/summariesManual/java.util.stream.Stream.xml:119-145](), [soot-infoflow-summaries/test/soot/jimple/infoflow/test/methodSummary/junit/SummaryTaintWrapperTests.java:253-256]()

### Android API Example: URI Builder

The `Uri.Builder` class demonstrates field-to-field and field-to-return flows:

```xml
<method id="android.net.Uri$Builder appendQueryParameter(java.lang.String,java.lang.String)">
  <flows>
    <!-- Parameter 0 -> queryKeys field -->
    <flow isAlias="false">
      <from sourceSinkType="Parameter" ParameterIndex="0" />
      <to sourceSinkType="Field" 
           AccessPath="[android.net.Uri$Builder: java.lang.String[] queryKeys]" />
    </flow>
    <!-- Parameter 1 -> queryValues field -->
    <flow isAlias="false">
      <from sourceSinkType="Parameter" ParameterIndex="1" />
      <to sourceSinkType="Field"
           AccessPath="[android.net.Uri$Builder: java.lang.String[] queryValues]" />
    </flow>
    <!-- Return this for chaining -->
    <flow isAlias="true">
      <from sourceSinkType="Field" />
      <to sourceSinkType="Return" />
    </flow>
  </flows>
</method>
```

This allows FlowDroid to track taint through builder chains:
```java
Uri uri = new Uri.Builder()
    .authority(taintedString)      // Taint -> authority field
    .appendPath(segment)            // Propagate to path field
    .build();                       // All fields -> returned Uri
```

Sources: [soot-infoflow-summaries/summariesManual/android.net.Uri$Builder.xml:32-51](), [soot-infoflow-summaries/summariesManual/android.net.Uri$Builder.xml:66-133]()

## Integration with FlowDroid

The method summary system integrates with the core FlowDroid framework:

```mermaid
graph TD
    InfoflowManager -- "initializes" --> STW["SummaryTaintWrapper"]
    STW -- "registers" --> FRPSH["SummaryFRPSHandler"]
    STW -- "implements" --> ITW["ITaintPropagationWrapper"]
    
    subgraph "FlowDroid Core"
        InfoflowManager
        AP["AccessPathFactory"]
        ICFG["ICFG"]
        Solver["IFDSSolver"]
    end
    
    STW -- "uses" --> AP
    STW -- "queries" --> ICFG
    FRPSH -- "interacts with" --> Solver
```

Sources: [soot-infoflow-summaries/src/soot/jimple/infoflow/methodSummary/taintWrappers/SummaryTaintWrapper.java:374-404]()

Key integration points:

1. `SummaryTaintWrapper` implements `IReversibleTaintWrapper` to be used in analysis
2. The wrapper is initialized with the `InfoflowManager` when analysis starts
3. It registers a `SummaryFRPSHandler` to handle returns from gaps
4. The wrapper interacts with the call graph, type hierarchy, and points-to analysis

## Performance Benefits

Method summaries provide significant performance improvements for taint analysis:

1. **Reduced Analysis Scope**: No need to analyze library implementations
2. **Reuse of Results**: Pre-computed summaries can be reused across analyses
3. **Selective Precision**: Summaries can be more or less precise as needed
4. **Parallelizability**: Summary application can be parallelized

These benefits are especially important for analyzing large applications with extensive library usage, such as Android apps.

Sources: [soot-infoflow-summaries/src/soot/jimple/infoflow/methodSummary/taintWrappers/SummaryTaintWrapper.java:101-105](), [soot-infoflow-summaries/test/soot/jimple/infoflow/test/methodSummary/junit/SummaryTaintWrapperTests.java:1-361]()

---

