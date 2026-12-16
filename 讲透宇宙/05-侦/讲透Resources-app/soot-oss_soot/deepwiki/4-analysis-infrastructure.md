<!-- source: DeepWiki mcp.deepwiki.com · repo soot-oss/soot · page 4 Analysis Infrastructure · fetched 2026-11-16 -->

# Analysis Frameworks

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/main/java/soot/DecimalConstant.java](src/main/java/soot/DecimalConstant.java)
- [src/main/java/soot/FastHierarchy.java](src/main/java/soot/FastHierarchy.java)
- [src/main/java/soot/MethodToContexts.java](src/main/java/soot/MethodToContexts.java)
- [src/main/java/soot/SootMethodInterface.java](src/main/java/soot/SootMethodInterface.java)
- [src/main/java/soot/SootMethodRef.java](src/main/java/soot/SootMethodRef.java)
- [src/main/java/soot/SootMethodRefImpl.java](src/main/java/soot/SootMethodRefImpl.java)
- [src/main/java/soot/dexpler/tags/DexplerTag.java](src/main/java/soot/dexpler/tags/DexplerTag.java)
- [src/main/java/soot/dotnet/members/ByReferenceWrapperGenerator.java](src/main/java/soot/dotnet/members/ByReferenceWrapperGenerator.java)
- [src/main/java/soot/jimple/spark/builder/ContextInsensitiveBuilder.java](src/main/java/soot/jimple/spark/builder/ContextInsensitiveBuilder.java)
- [src/main/java/soot/jimple/spark/builder/MethodNodeFactory.java](src/main/java/soot/jimple/spark/builder/MethodNodeFactory.java)
- [src/main/java/soot/jimple/spark/geom/geomPA/GeomPointsTo.java](src/main/java/soot/jimple/spark/geom/geomPA/GeomPointsTo.java)
- [src/main/java/soot/jimple/spark/internal/TypeManager.java](src/main/java/soot/jimple/spark/internal/TypeManager.java)
- [src/main/java/soot/jimple/spark/ondemand/DemandCSPointsTo.java](src/main/java/soot/jimple/spark/ondemand/DemandCSPointsTo.java)
- [src/main/java/soot/jimple/spark/ondemand/pautil/AllocationSiteHandler.java](src/main/java/soot/jimple/spark/ondemand/pautil/AllocationSiteHandler.java)
- [src/main/java/soot/jimple/spark/ondemand/pautil/SootUtil.java](src/main/java/soot/jimple/spark/ondemand/pautil/SootUtil.java)
- [src/main/java/soot/jimple/spark/pag/PAG.java](src/main/java/soot/jimple/spark/pag/PAG.java)
- [src/main/java/soot/jimple/spark/sets/HybridPointsToSet.java](src/main/java/soot/jimple/spark/sets/HybridPointsToSet.java)
- [src/main/java/soot/jimple/spark/sets/P2SetFactory.java](src/main/java/soot/jimple/spark/sets/P2SetFactory.java)
- [src/main/java/soot/jimple/spark/solver/OnFlyCallGraph.java](src/main/java/soot/jimple/spark/solver/OnFlyCallGraph.java)
- [src/main/java/soot/jimple/spark/solver/PropAlias.java](src/main/java/soot/jimple/spark/solver/PropAlias.java)
- [src/main/java/soot/jimple/spark/solver/PropCycle.java](src/main/java/soot/jimple/spark/solver/PropCycle.java)
- [src/main/java/soot/jimple/spark/solver/PropIter.java](src/main/java/soot/jimple/spark/solver/PropIter.java)
- [src/main/java/soot/jimple/spark/solver/PropMerge.java](src/main/java/soot/jimple/spark/solver/PropMerge.java)
- [src/main/java/soot/jimple/spark/solver/PropWorklist.java](src/main/java/soot/jimple/spark/solver/PropWorklist.java)
- [src/main/java/soot/jimple/toolkits/callgraph/CHATransformer.java](src/main/java/soot/jimple/toolkits/callgraph/CHATransformer.java)
- [src/main/java/soot/jimple/toolkits/callgraph/CallGraph.java](src/main/java/soot/jimple/toolkits/callgraph/CallGraph.java)
- [src/main/java/soot/jimple/toolkits/callgraph/CallGraphBuilder.java](src/main/java/soot/jimple/toolkits/callgraph/CallGraphBuilder.java)
- [src/main/java/soot/jimple/toolkits/callgraph/ClinitElimTransformer.java](src/main/java/soot/jimple/toolkits/callgraph/ClinitElimTransformer.java)
- [src/main/java/soot/jimple/toolkits/callgraph/ContextInsensitiveContextManager.java](src/main/java/soot/jimple/toolkits/callgraph/ContextInsensitiveContextManager.java)
- [src/main/java/soot/jimple/toolkits/callgraph/ContextSensitiveCallGraph.java](src/main/java/soot/jimple/toolkits/callgraph/ContextSensitiveCallGraph.java)
- [src/main/java/soot/jimple/toolkits/callgraph/ContextSensitiveEdge.java](src/main/java/soot/jimple/toolkits/callgraph/ContextSensitiveEdge.java)
- [src/main/java/soot/jimple/toolkits/callgraph/Edge.java](src/main/java/soot/jimple/toolkits/callgraph/Edge.java)
- [src/main/java/soot/jimple/toolkits/callgraph/Filter.java](src/main/java/soot/jimple/toolkits/callgraph/Filter.java)
- [src/main/java/soot/jimple/toolkits/callgraph/OnFlyCallGraphBuilder.java](src/main/java/soot/jimple/toolkits/callgraph/OnFlyCallGraphBuilder.java)
- [src/main/java/soot/jimple/toolkits/callgraph/ReachableMethods.java](src/main/java/soot/jimple/toolkits/callgraph/ReachableMethods.java)
- [src/main/java/soot/jimple/toolkits/callgraph/SlowCallGraph.java](src/main/java/soot/jimple/toolkits/callgraph/SlowCallGraph.java)
- [src/main/java/soot/jimple/toolkits/callgraph/VirtualCalls.java](src/main/java/soot/jimple/toolkits/callgraph/VirtualCalls.java)
- [src/main/java/soot/jimple/toolkits/callgraph/VirtualEdgesSummaries.java](src/main/java/soot/jimple/toolkits/callgraph/VirtualEdgesSummaries.java)
- [src/main/java/soot/tagkit/DecimalConstantValueTag.java](src/main/java/soot/tagkit/DecimalConstantValueTag.java)
- [src/main/java/soot/tagkit/ExpectedTypeTag.java](src/main/java/soot/tagkit/ExpectedTypeTag.java)
- [src/main/java/soot/util/queue/ChunkedQueue.java](src/main/java/soot/util/queue/ChunkedQueue.java)
- [src/main/java/soot/util/queue/QueueReader.java](src/main/java/soot/util/queue/QueueReader.java)
- [src/main/resources/virtualedges.xml](src/main/resources/virtualedges.xml)
- [src/systemTest/java/soot/jimple/toolkit/callgraph/AndroidCallGraphVirtualEdgesTest.java](src/systemTest/java/soot/jimple/toolkit/callgraph/AndroidCallGraphVirtualEdgesTest.java)
- [src/systemTest/targets/android/os/AsyncTask.java](src/systemTest/targets/android/os/AsyncTask.java)
- [src/systemTest/targets/soot/jimple/toolkit/callgraph/AsyncTaskTestMainSample.java](src/systemTest/targets/soot/jimple/toolkit/callgraph/AsyncTaskTestMainSample.java)
- [src/test/java/soot/util/queue/ChunkedQueueTest.java](src/test/java/soot/util/queue/ChunkedQueueTest.java)

</details>



This page provides an overview of Soot's analysis frameworks that enable various program analyses built on top of Soot's core systems. While Soot's intermediate representations provide a foundation for code manipulation and analysis, the analysis frameworks provide specialized capabilities for understanding program behavior, call relationships, and data flow.

For information about Soot's intermediate representations, see [Intermediate Representations](#1.2).
For the pack manager and transformation framework that execute analyses, see [Pack Manager and Transformation Framework](#3.2).

## Analysis Framework Architecture

Soot provides several key analysis frameworks that work together to enable sophisticated program analysis:

```mermaid
flowchart TB
    subgraph "Analysis Frameworks"
        classHierarchy["Class Hierarchy Analysis"]
        callgraph["Call Graph Analysis"]
        pointsToAnalysis["Points-to Analysis"]
        
        classHierarchy --> callgraph
        pointsToAnalysis --> callgraph
        classHierarchy --> pointsToAnalysis
    end
    
    subgraph "Core Data Structures"
        scene["Scene"]
        jimple["Jimple IR"]
    end
    
    scene --> classHierarchy
    jimple --> pointsToAnalysis
    
    subgraph "Client Analyses"
        exceptionAnalysis["Exception Analysis"]
        dataflowAnalysis["Dataflow Analysis"]
        securityAnalysis["Security Analysis"]
    end
    
    callgraph --> exceptionAnalysis
    callgraph --> dataflowAnalysis
    callgraph --> securityAnalysis
    pointsToAnalysis --> dataflowAnalysis
```

Sources: [src/main/java/soot/FastHierarchy.java](), [src/main/java/soot/jimple/toolkits/callgraph/OnFlyCallGraphBuilder.java](). [src/main/java/soot/jimple/spark/pag/PAG.java]()

## Class Hierarchy Analysis

The class hierarchy analysis provides information about inheritance relationships between classes and interfaces. This is fundamental to many other analyses, including call graph construction and virtual method resolution.

### FastHierarchy

The `FastHierarchy` class is the primary implementation that maintains information about class-subclass and interface-implementation relationships. It builds an efficient representation of the inheritance hierarchy and provides methods to query relationships between types.

Key capabilities include:
- Determining if one type is a subtype of another
- Resolving method dispatch (virtual, interface, special)
- Identifying all implementers of an interface
- Handling array type relationships

```mermaid
classDiagram
    class FastHierarchy {
        -Map classToSubclasses
        -Map interfaceToSubinterfaces
        -Map interfaceToImplementers
        -Map classToInterval
        +boolean isSubclass(SootClass child, SootClass parent)
        +Set~SootClass~ getAllImplementersOfInterface(SootClass parent)
        +boolean canStoreType(Type child, Type parent)
        +SootMethod resolveMethod(SootClass baseType, SootMethodRef m, boolean allowAbstract)
    }
    
    class Scene {
        +FastHierarchy getFastHierarchy()
    }
    
    Scene --> FastHierarchy : provides
```

Sources: [src/main/java/soot/FastHierarchy.java:57-955]()

### Type Relationships

The `FastHierarchy` class implements an interval-based approach to efficiently check subtype relationships for classes. Each class is assigned an interval (lower and upper bounds) in a way that enables constant-time subtype checking. For interfaces, a different approach is used since Java supports multiple interface inheritance.

Key methods for checking type relationships:
- `isSubclass(SootClass child, SootClass parent)`: Checks class/subclass relationships
- `canStoreType(Type child, Type parent)`: More general method that handles all type relationships
- `getAllSubinterfaces(SootClass parent)`: Gets all subinterfaces of an interface
- `getAllImplementersOfInterface(SootClass parent)`: Gets all classes implementing an interface

Sources: [src/main/java/soot/FastHierarchy.java:112-133](), [src/main/java/soot/FastHierarchy.java:215-430]()

## Call Graph Analysis

Call graph analysis constructs a representation of all possible calling relationships between methods in a program. This is essential for inter-procedural analyses.

### Call Graph Construction

Soot builds call graphs primarily through the `OnFlyCallGraphBuilder` class, which constructs call graphs "on the fly" by working together with points-to analysis. This approach leads to more precise call graphs than purely signature-based approaches.

Key call graph types that can be constructed:
- Class Hierarchy Analysis (CHA) based graphs
- Rapid Type Analysis (RTA) based graphs
- Points-to analysis based graphs (most precise)

```mermaid
classDiagram
    class CallGraph {
        +Edge findEdge(MethodOrMethodContext src, Unit srcUnit, SootMethod tgt)
        +Iterator~Edge~ edgesOutOf(MethodOrMethodContext m)
        +Iterator~Edge~ edgesInto(SootMethod m)
    }
    
    class OnFlyCallGraphBuilder {
        -CallGraph cicg
        -ReachableMethods rm
        -VirtualEdgesSummaries virtualEdgeSummaries
        +void processReachables()
        +void addBaseType(Local base, Type ty)
        +void addType(Local receiver, Type type)
    }
    
    class Edge {
        -Kind kind
        -SootMethod tgt
        -MethodOrMethodContext src
        -Unit srcUnit
    }
    
    OnFlyCallGraphBuilder --> CallGraph : builds
    CallGraph --> Edge : contains
```

Sources: [src/main/java/soot/jimple/toolkits/callgraph/OnFlyCallGraphBuilder.java:123-295]()

### Virtual Method Resolution

Virtual method resolution is a critical part of call graph construction, determining which method implementations might be invoked at virtual call sites.

The resolution process involves:
1. Determining the possible runtime types of the receiver object
2. Finding the appropriate method implementation for each possible type
3. Creating edges to these target methods in the call graph

Soot implements this through:
- `VirtualCalls` class for resolving virtual, interface, and special invokes
- `FastHierarchy` methods for method resolution
- Specializations for Java-specific features like reflection

Source: [src/main/java/soot/jimple/toolkits/callgraph/VirtualCalls.java:58-176](), [src/main/java/soot/FastHierarchy.java:650-710]()

### Virtual Edge Summaries

The `VirtualEdgesSummaries` class models library callbacks and other implicit edges in the call graph. This is particularly important for frameworks like Java's Thread API, ExecutorService, and Android components.

```mermaid
classDiagram
    class VirtualEdgesSummaries {
        -Map instanceinvokeEdges
        -Map staticinvokeEdges
        +void loadSummaries(InputStream in)
        +VirtualEdge getVirtualEdgesMatchingSubSig(MethodSubSignature subsig)
    }
    
    class VirtualEdge {
        -Kind edgeType
        -VirtualEdgeSource source
        -Set~VirtualEdgeTarget~ targets
    }
    
    class VirtualEdgeSource {
    }
    
    class InstanceinvokeSource {
        -MethodSubSignature subSignature
        -RefType declaringType
    }
    
    class StaticinvokeSource {
        -String signature
    }
    
    VirtualEdgeSource <|-- InstanceinvokeSource
    VirtualEdgeSource <|-- StaticinvokeSource
    VirtualEdgesSummaries --> VirtualEdge : contains
    VirtualEdge --> VirtualEdgeSource : has
```

The XML-based virtual edge definitions in `virtualedges.xml` specify various implicit callback relationships, such as:
- Thread.start() → Thread.run()
- Executor.execute(Runnable) → Runnable.run()
- Android handlers and callbacks

Sources: [src/main/java/soot/jimple/toolkits/callgraph/VirtualEdgesSummaries.java:75-155](), [src/main/resources/virtualedges.xml:1-40]()

## Points-to Analysis

Points-to analysis determines what heap objects each variable might point to during execution. Soot provides several implementations with different precision and performance tradeoffs.

### Points-to Analysis Graph (PAG)

The Points-to Analysis Graph (PAG) models the relationships between variables and heap allocations. It represents different types of statements that affect points-to relationships:

- Allocation (new) statements
- Assignment statements
- Field load/store statements
- Method calls and returns

```mermaid
classDiagram
    class PAG {
        -P2SetFactory setFactory
        -TypeManager typeManager
        -Map simple
        -Map alloc
        -Map load
        -Map store
        +PointsToSet reachingObjects(Local l)
        +PointsToSet reachingObjects(PointsToSet s, SootField f)
    }
    
    class Node {
        +PointsToSetInternal getP2Set()
        +Node getReplacement()
    }
    
    class VarNode {
        -Local local
    }
    
    class AllocNode {
        -Object newExpr
    }
    
    class FieldRefNode {
        -VarNode base
        -SparkField field
    }
    
    Node <|-- VarNode
    Node <|-- AllocNode
    Node <|-- FieldRefNode
    PAG --> Node : contains
```

Sources: [src/main/java/soot/jimple/spark/pag/PAG.java:110-203]()

### Points-to Set Representations

Soot provides several implementations of points-to sets with different performance characteristics:

| Implementation | Description | Best for |
|----------------|-------------|----------|
| `HashPointsToSet` | Uses a hash set to store points-to facts | Small to medium sets |
| `BitPointsToSet` | Uses bit vectors to represent points-to facts | Large sets with dense numbering |
| `HybridPointsToSet` | Switches between array and bit vector representations | General use |
| `DoublePointsToSet` | Uses two different set implementations | Specialized algorithms |

Soot's configurable approach allows choosing the most efficient representation for a particular analysis.

Sources: [src/main/java/soot/jimple/spark/pag/PAG.java:132-202](), [src/main/java/soot/jimple/spark/sets/HybridPointsToSet.java:38-58]()

### On-the-fly Call Graph and Points-to Analysis

Soot's `OnFlyCallGraphBuilder` integrates call graph construction with points-to analysis, improving precision by resolving virtual calls based on the current state of the points-to analysis.

The process works as follows:
1. Start with entry points and initial reachable methods
2. Analyze each method to find new call edges
3. Update points-to sets based on assignments and allocations
4. Discover new call targets based on updated points-to information
5. Iterate until fixpoint

This approach provides much more precise call graphs than class hierarchy analysis alone.

Sources: [src/main/java/soot/jimple/toolkits/callgraph/OnFlyCallGraphBuilder.java:275-297](), [src/main/java/soot/jimple/toolkits/callgraph/OnFlyCallGraphBuilder.java:581-605]()

## Exception Analysis

Exception analysis in Soot determines the possible exceptions that can be thrown at each program point and how they propagate through the program. This is essential for building accurate exceptional control flow.

### Exception Hierarchy

The exception analysis relies on the class hierarchy to determine exception relationships. Soot's `FastHierarchy` provides methods for checking subtype relationships between exception types.

Key methods include:
- `isSubclass(SootClass child, SootClass parent)`: Used to check if one exception is a subtype of another
- `canStoreType(Type child, Type parent)`: Used for more general type compatibility checks

Sources: [src/main/java/soot/FastHierarchy.java:215-247]()

### Exception Analysis Clients

Several analyses in Soot use exception information:
- Constructing accurate control flow graphs with exceptional edges
- Determining unreachable code due to guaranteed exceptions
- Optimizing try-catch blocks by removing unreachable handlers
- Inter-procedural analyses that account for exceptional control flow

## Analysis Integration

Soot's analysis frameworks are designed to work together and can be used by client analyses to answer various questions about program behavior.

```mermaid
graph TB
    subgraph "Foundational Analyses"
        classHierarchy["Class Hierarchy Analysis\n(FastHierarchy)"]
        pointsTo["Points-to Analysis\n(PAG)"]
        callGraph["Call Graph Analysis\n(OnFlyCallGraphBuilder)"]
    end
    
    subgraph "Clients"
        dataflow["Dataflow Analysis"]
        security["Security Analysis"]
        optimization["Optimization"]
        verification["Verification"]
    end
    
    classHierarchy --> pointsTo
    classHierarchy --> callGraph
    pointsTo --> callGraph
    
    callGraph --> dataflow
    callGraph --> security
    callGraph --> optimization
    callGraph --> verification
    
    pointsTo --> dataflow
    pointsTo --> security
    pointsTo --> optimization
    pointsTo --> verification
    
    classHierarchy --> verification
```

Sources: [src/main/java/soot/jimple/toolkits/callgraph/OnFlyCallGraphBuilder.java:219-243](), [src/main/java/soot/jimple/spark/pag/PAG.java:207-237](), [src/main/java/soot/FastHierarchy.java:57-82]()

## Example: Analysis Query APIs

Soot provides APIs to query the results of various analyses:

```java
// Class hierarchy queries
FastHierarchy hierarchy = Scene.v().getOrMakeFastHierarchy();
boolean isSubclass = hierarchy.canStoreType(childType, parentType);

// Call graph queries
CallGraph callGraph = Scene.v().getCallGraph();
Iterator<Edge> outEdges = callGraph.edgesOutOf(method);

// Points-to queries
PointsToAnalysis pta = Scene.v().getPointsToAnalysis();
PointsToSet pts = pta.reachingObjects(local);
```

This unified API design allows client analyses to easily leverage the results of Soot's core analysis frameworks.

Sources: [src/main/java/soot/jimple/spark/pag/PAG.java:206-253](), [src/main/java/soot/FastHierarchy.java:280-388]()

---

