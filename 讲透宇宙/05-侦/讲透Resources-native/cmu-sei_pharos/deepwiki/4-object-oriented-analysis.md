<!-- source: DeepWiki mcp.deepwiki.com · repo cmu-sei/pharos · page 4 Object-Oriented Analysis · fetched 2026-11-16 -->

# Object-Oriented Analysis

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [libpharos/bua.hpp](libpharos/bua.hpp)
- [libpharos/memory.cpp](libpharos/memory.cpp)
- [libpharos/ooanalyzer.cpp](libpharos/ooanalyzer.cpp)
- [libpharos/oosolver.cpp](libpharos/oosolver.cpp)
- [libpharos/usage.cpp](libpharos/usage.cpp)
- [libpharos/vcall.cpp](libpharos/vcall.cpp)
- [share/prolog/oorules/facts.pl](share/prolog/oorules/facts.pl)
- [tools/ooanalyzer/ooanalyzer.cpp](tools/ooanalyzer/ooanalyzer.cpp)

</details>



## Purpose and Scope

The Object-Oriented Analysis system in Pharos is responsible for recovering object-oriented programming constructs from compiled binaries. It analyzes executables to identify C++ classes, methods, inheritance relationships, and virtual function tables without source code access. This component powers several Pharos capabilities, most notably the OOAnalyzer tool which produces detailed class hierarchies that can be visualized in disassemblers like IDA Pro and Ghidra.

This document focuses specifically on the internal architecture and workflow of the Object-Oriented Analysis system. For information about using the OOAnalyzer tool, see [OOAnalyzer Tool](#4.1). For information about the Prolog rules engine that supports OO Analysis, see [Prolog Rules Engine](#4.2).

## System Architecture 

The Object-Oriented Analysis system works through a phased approach that combines static program analysis with logic-based inference to reconstruct C++ class information from binaries. 

```mermaid
graph TD
    Binary["Binary Executable"] --> OOA["OOAnalyzer"]
    
    subgraph "Static Analysis Phase"
        OOA --> Methods["Method Analysis"]
        OOA --> VFTables["VFTable Analysis"]
        OOA --> ObjectUses["Object Usage Analysis"]
        OOA --> VirtualCalls["Virtual Call Analysis"]
    end
    
    Methods & VFTables & ObjectUses & VirtualCalls --> Facts["Generated Prolog Facts"]
    
    subgraph "Inference Phase"
        Facts --> OOS["OOSolver"]
        OOS --> PrologRules["Prolog Rules Engine"]
        PrologRules --> ClassReconstruction["Class Hierarchy Reconstruction"]
    end
    
    ClassReconstruction --> JSON["JSON Output"]
    JSON --> IDA["IDA Pro Plugin"]
    JSON --> Ghidra["Ghidra/Kaiju Plugin"]
```

Sources: [libpharos/ooanalyzer.cpp](), [libpharos/oosolver.cpp](), [tools/ooanalyzer/ooanalyzer.cpp]()

## Key Components

### OOAnalyzer

The `OOAnalyzer` class is the primary engine of the static analysis phase. It inherits from `BottomUpAnalyzer` which provides the infrastructure for analyzing functions in bottom-up order (from callees to callers). During analysis, `OOAnalyzer` processes each function to identify:

1. Methods following object-oriented calling conventions
2. Virtual function tables and their installations
3. Object usages within functions
4. Virtual function calls

```mermaid
classDiagram
    class BottomUpAnalyzer {
        +DescriptorSet ds
        +analyze()
        #visit()
        #start()
        #finish()
    }
    
    class OOAnalyzer {
        +methods: Map~address, ThisCallMethod~
        +vcalls: Map~address, VFCallInfo~
        +object_uses: Map~address, ObjectUse~
        +vftables: Map~address, VFTable~
        +vbtables: Map~address, VBTable~
        +identify_method()
        +find_vtable_installations()
        +analyze_possible_vtable()
        +find_heap_allocs()
    }
    
    BottomUpAnalyzer <|-- OOAnalyzer
```

Sources: [libpharos/ooanalyzer.cpp:19-29](), [libpharos/ooanalyzer.cpp:211-306](), [libpharos/bua.hpp:14-58]()

### OOSolver

The `OOSolver` class bridges the static analysis results from `OOAnalyzer` with the Prolog inference engine. It:

1. Takes the analysis artifacts from `OOAnalyzer`
2. Converts them to Prolog facts
3. Invokes the Prolog rules engine to perform inference
4. Imports the resulting class information back into C++ objects
5. Generates the final JSON output

```mermaid
classDiagram
    class OOSolver {
        -session: Session
        -facts_filename: string
        -results_filename: string
        -json_path: string
        +analyze(OOAnalyzer&)
        +add_facts(OOAnalyzer&)
        +import_results()
        +dump_facts()
        +dump_results()
    }
    
    class Session {
        +add_fact()
        +query()
        +command()
        +consult()
    }
    
    OOSolver --> Session
```

Sources: [libpharos/oosolver.cpp:62-175](), [libpharos/oosolver.cpp:194-248]()

### Method and Object Detection

A central challenge in OO Analysis is identifying object-oriented methods within the binary. The system uses several heuristics:

1. **Calling Convention Detection**: Methods using the "thiscall" convention where `this` is passed in ECX (on x86)
2. **Constructor/Destructor Identification**: Based on method ordering and memory access patterns
3. **New/Delete Method Recognition**: Using known signatures and patterns
4. **Virtual Function Detection**: By analyzing call patterns through vtables

```mermaid
graph TD
    Function["Function Descriptor"] --> CC["Calling Convention Analysis"]
    CC --> ThisCall{"Is ThisCall?"}
    ThisCall -->|Yes| MethodCreation["Create ThisCallMethod"]
    
    MethodCreation --> CtorCheck["Check Constructor Properties"]
    MethodCreation --> DtorCheck["Check Destructor Properties"] 
    MethodCreation --> MemberAccess["Analyze Member Access"]
    MethodCreation --> VTableWrites["Find VTable Installations"]
    
    ThisCall -->|No| RegularFunc["Regular Function"]
```

Sources: [libpharos/ooanalyzer.cpp:33-201](), [libpharos/usage.cpp:276-714]()

### Virtual Table Analysis

Virtual table detection and analysis is critical for recovering class inheritance hierarchies. The system:

1. Identifies potential virtual tables in memory
2. Analyzes instructions that install virtual table pointers into objects
3. Differentiates between virtual function tables (VFTables) and virtual base tables (VBTables)
4. Maps the relationship between objects, vtables, and virtual functions

```mermaid
graph TD
    Memory["Memory Image"] --> TableCandidates["Find Table Candidates"]
    TableCandidates --> VFT["VFTable Analysis"]
    TableCandidates --> VBT["VBTable Analysis"]
    
    Function["Function Analysis"] --> VTI["VTable Installation Instructions"]
    VTI --> ObjPtr["Object Pointer"]
    VTI --> Offset["Installation Offset"]
    VTI --> TableAddr["Table Address"]
    
    ObjPtr & Offset & TableAddr --> ClassStructure["Class Structure Evidence"]
```

Sources: [libpharos/ooanalyzer.cpp:490-660]()

## Analysis Workflow

The Object-Oriented Analysis process follows these major stages:

### 1. Function-Level Analysis

During this phase, `OOAnalyzer` processes each function to:

1. Identify methods that follow object-oriented calling conventions
2. Find memory accesses that represent object member access
3. Detect virtual table installations
4. Identify virtual function calls

This analysis is performed in the `visit()` method of `OOAnalyzer` which is called for each function in bottom-up order.

Sources: [libpharos/ooanalyzer.cpp:211-306]()

### 2. Object Usage Analysis

After function-level analysis, the system correlates object usages across the program to:

1. Identify object allocation sites (stack, heap, global)
2. Determine object lifetimes
3. Identify constructors and destructors based on method call patterns

This analysis helps establish the relationship between different methods operating on the same object.

Sources: [libpharos/ooanalyzer.cpp:376-487](), [libpharos/usage.cpp:276-714]()

### 3. Fact Generation

The `OOSolver` converts all the analysis results into Prolog facts, including:

1. Method information (this-call methods, constructor/destructor candidates)
2. Virtual table data (tables, entries, installation sites)
3. Object usage patterns
4. Virtual call information
5. RTTI data (if present and not ignored)

These facts serve as the input to the Prolog inference engine.

```mermaid
graph LR
    subgraph "C++ Fact Extraction"
        Methods["Method Facts"]
        VTables["VTable Facts"]
        Objects["Object Usage Facts"]
        Calls["Call Facts"]
        RTTI["RTTI Facts"]
    end
    
    subgraph "Prolog Knowledge Base"
        Methods --> PrologFacts["Prolog Facts Database"]
        VTables --> PrologFacts
        Objects --> PrologFacts
        Calls --> PrologFacts
        RTTI --> PrologFacts
    end
```

Sources: [libpharos/oosolver.cpp:252-811](), [share/prolog/oorules/facts.pl:14-254]()

### 4. Prolog Reasoning

The Prolog rules engine uses the facts to:

1. Determine class boundaries
2. Establish inheritance relationships
3. Assign methods to classes
4. Resolve virtual function calls
5. Identify class members and their offsets

The rules use a combination of forward reasoning with backtracking when necessary (for "guessing" when information is incomplete).

Sources: [libpharos/oosolver.cpp:220-248]()

### 5. Result Import and Output

Finally, the results from Prolog are imported back into C++ objects representing:

1. Class definitions with inheritance relationships
2. Class methods with proper assignments
3. Class member variables with types and offsets
4. Virtual function tables with correct method mappings

These results can be output as JSON for visualization in IDA Pro or Ghidra.

Sources: [libpharos/oosolver.cpp:220-248](), [tools/ooanalyzer/ooanalyzer.cpp:82-127]()

## Virtual Function Call Detection

One of the most complex aspects of OO Analysis is identifying virtual function calls. The system uses a sophisticated pattern-matching approach:

```mermaid
graph TD
    Call["Call Instruction"] -->|"Step 1"| FindVFuncAA["Find VFunc Abstract Access"]
    FindVFuncAA -->|"Step 2"| FindVTableInsn["Find VTable Instructions"]
    FindVTableInsn -->|"Step 3"| FindVTableAccess["Find VTable Memory Access"]
    FindVTableAccess -->|"Step 4"| ExtractVTableOffset["Extract VTable Offset"]
    ExtractVTableOffset -->|"Step 5"| FindObjAccess["Find Object Abstract Access"]
    FindObjAccess -->|"Step 6"| FindObjInsn["Find Object Instruction"]
    FindObjInsn -->|"Step 7"| FindObjMemAccess["Find Object Memory Access"]
    FindObjMemAccess -->|"Step 8"| ExtractObjInfo["Extract Object Pointer & Offset"]
    
    ExtractObjInfo --> VCallInfo["Virtual Call Information"]
```

This process follows the chain of dependencies in the program dependence graph (PDG) to identify the pattern of a virtual function call, which typically involves:

1. Loading a vtable pointer from an object
2. Loading a function pointer from the vtable
3. Calling the function pointer

Sources: [libpharos/vcall.cpp:10-337]()

## Prolog Facts and Inference

The OO Analysis system uses Prolog for advanced reasoning about class relationships. The main categories of facts include:

| Fact Type | Description | Example Usage |
|-----------|-------------|---------------|
| Method Facts | Information about methods, their properties, and calling conventions | Identifying constructors and destructors |
| VTable Facts | Virtual tables, their entries, and installation points | Establishing class inheritance |
| Object Usage | How objects are allocated and used | Determining object lifetime |
| Member Access | Object member accesses in methods | Identifying class members |
| Virtual Calls | Calls through virtual function tables | Resolving polymorphic behavior |

These facts enable the Prolog engine to perform reasoning such as:

1. If method M writes vtable V at offset 0 and has no calls before it, M is likely a constructor for the class with vtable V
2. If methods M1 and M2 operate on the same object but at different offsets, they likely belong to different classes in an inheritance relationship

Sources: [share/prolog/oorules/facts.pl:14-254](), [libpharos/oosolver.cpp:252-811]()

## RTTI Analysis

When Run-Time Type Information (RTTI) is present in the binary, the system can extract detailed class information including:

1. Complete class names
2. Inheritance relationships
3. Member offset information

RTTI provides highly reliable class information but is only present if the binary was compiled with RTTI support enabled.

```mermaid
graph TD
    VFTable["VFTable"] -->|Points to| RTTI["RTTI CompleteObjectLocator"]
    RTTI -->|Contains| TypeDesc["Type Descriptor"]
    RTTI -->|Contains| CHD["Class Hierarchy Descriptor"]
    
    TypeDesc -->|Provides| ClassName["Class Name"]
    CHD -->|Contains list of| BaseClasses["Base Class Descriptors"]
    BaseClasses -->|Contain| BaseOffset["Base Class Offset"]
    BaseClasses -->|Contain| BaseTypeDesc["Base Type Descriptor"]
```

Sources: [libpharos/oosolver.cpp:383-483]()

## Limitations and Edge Cases

The Object-Oriented Analysis system has some known limitations:

1. **Multiple Inheritance Complexity**: Complex multiple inheritance with virtual bases can be challenging to reconstruct fully
2. **Optimized Code**: Highly optimized code may eliminate or inline important class operations
3. **Template Instantiations**: Multiple instantiations of templates can be difficult to differentiate
4. **Custom Memory Management**: Non-standard allocation patterns may not be detected correctly

When the system encounters ambiguous or incomplete information, it can use "guessing" mode to make informed hypotheses about class structure, which can be disabled when higher precision is required.

Sources: [libpharos/oosolver.cpp:132-135](), [tools/ooanalyzer/ooanalyzer.cpp:36-37]()

## Integration with Pharos

The OO Analysis system integrates with the broader Pharos framework by:

1. Using the Program Descriptor System for function and call information
2. Leveraging Symbolic Execution for tracking object pointers
3. Utilizing the PDG for determining data dependencies
4. Providing results that can be visualized through plugins

```mermaid
graph TD
    DS["DescriptorSet"] -->|Provides| Functions["Function Descriptors"]
    DS -->|Provides| Calls["Call Descriptors"]
    DS -->|Provides| Memory["Memory Map"]
    
    Functions & Calls & Memory --> OOA["OOAnalyzer"]
    OOA --> OOS["OOSolver"]
    OOS -->|JSON| Visualization["Visualization Plugins"]
```

Sources: [tools/ooanalyzer/ooanalyzer.cpp:98-110](), [libpharos/ooanalyzer.cpp:25-32]()

## Performance Considerations

OO Analysis can be computationally intensive, especially for large binaries. The system employs several strategies to improve performance:

1. The analysis is performed in a bottom-up fashion to minimize redundant analysis
2. Memory usage is controlled by freeing Program Dependence Graphs (PDGs) after analysis
3. Multi-threading options allow parallel processing of functions
4. The Prolog reasoning can be configured with different memory limits for large analyses

These optimizations allow the system to handle real-world binaries with thousands of functions efficiently.

Sources: [libpharos/ooanalyzer.cpp:302-303](), [libpharos/oosolver.cpp:152-159]()

---

