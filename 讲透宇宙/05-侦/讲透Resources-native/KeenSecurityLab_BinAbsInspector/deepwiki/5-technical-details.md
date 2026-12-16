<!-- source: DeepWiki mcp.deepwiki.com · repo KeenSecurityLab/BinAbsInspector · page 5 Technical Details · fetched 2026-11-16 -->

# Technical Details

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/main/java/com/bai/env/Context.java](src/main/java/com/bai/env/Context.java)
- [src/main/java/com/bai/solver/PcodeVisitor.java](src/main/java/com/bai/solver/PcodeVisitor.java)
- [src/main/java/com/bai/util/Architecture.java](src/main/java/com/bai/util/Architecture.java)
- [src/main/java/com/bai/util/Config.java](src/main/java/com/bai/util/Config.java)

</details>



This page provides an in-depth technical explanation of the internal workings of BinAbsInspector. It covers the core components that power the static analysis engine, focusing on the abstract interpretation framework, memory model, and how program states are represented and manipulated. For information about the overall architecture, see [Architecture](#2), and for vulnerability checkers see [Vulnerability Checkers](#2.3).

## Abstract Interpretation Framework

BinAbsInspector employs abstract interpretation to analyze binaries without executing them. This approach allows for sound analysis of program behavior by executing operations on abstract values representing sets of potential concrete values.

### Abstract Domain

The abstract domain in BinAbsInspector is primarily represented by the `KSet` class, which models abstract values in the analysis.

```mermaid
classDiagram
    class KSet {
        -Set~AbsVal~ set
        -int bits
        -Set~Object~ taints
        +insert(AbsVal) KSet
        +join(KSet) KSet
        +isTop() boolean
        +isBottom() boolean
        +isNormal() boolean
        +getBits() int
        +getTaints() Set
    }
    
    class AbsVal {
        -Region region
        -long value
        -BigInteger bigValue
        +getRegion() Region
        +getValue() long
        +isBigVal() boolean
        +toBigInteger() BigInteger
    }
    
    class TaintMap {
        -Map~Long, Set~ taintMap
        +getTaints(ALoc, Context, Function) long
        +addTaint(ALoc, Object) void
        +isTainted(KSet) boolean
    }
    
    KSet --> AbsVal : contains
    KSet --> TaintMap : uses for taint tracking
```

The abstract domain has several important elements:

- **KSet**: Represents a set of abstract values with a specific bit-width. It can be in one of three states:
  - Top (⊤): Represents any possible value (imprecise)
  - Bottom (⊥): Represents no values (unreachable code)
  - Normal: A finite set of specific abstract values

- **AbsVal**: Models a single abstract value, consisting of:
  - A memory region (e.g., stack, heap, global)
  - An offset within that region
  - Support for both 64-bit values and arbitrary-precision values

- **TaintMap**: Tracks the propagation of tainted inputs through the program

Sources: [src/main/java/com/bai/env/KSet.java](), [src/main/java/com/bai/env/AbsVal.java](), [src/main/java/com/bai/env/TaintMap.java]()

### Abstract Environment

The abstract environment (`AbsEnv`) maps abstract memory locations to their corresponding abstract values.

```mermaid
classDiagram
    class AbsEnv {
        -Map~ALoc, KSet~ envMap
        +get(ALoc) KSet
        +set(ALoc, KSet, boolean) void
        +join(AbsEnv) AbsEnv
        +getEnvMap() Map
    }
    
    class ALoc {
        -Region region
        -long begin
        -int len
        +getRegion() Region
        +getBegin() long
        +getLen() int
        +isReg() boolean
        +isSP() boolean
        +isPC() boolean
    }
    
    AbsEnv --> ALoc : maps to KSet
    ALoc --> KSet : represents value at
```

Key components:

- **AbsEnv**: Maps abstract memory locations to abstract values (KSets)
- **ALoc**: Represents an abstract memory location, defined by:
  - A memory region
  - A starting offset
  - A length in bytes

These components work together to model the state of memory and registers at each program point. The abstract environment uses weak updates (joining values) when a memory location might refer to multiple concrete locations, and strong updates when precise.

Sources: [src/main/java/com/bai/env/AbsEnv.java](), [src/main/java/com/bai/env/ALoc.java]()

### Context Management

BinAbsInspector uses a context-sensitive approach to interprocedural analysis through the `Context` class, which maintains program state during analysis.

```mermaid
classDiagram
    class Context {
        -Function function
        -long[] callstring
        -Map~Address, AbsEnv~ inValues
        -Map~Address, AbsEnv~ outValues
        -JImmutableTreeMap~ALoc, KSet~ exitValue
        -Worklist worklist
        +getValueBefore(Address) AbsEnv
        +getValueAfter(Address) AbsEnv
        +setValueBefore(Address, AbsEnv) void
        +setValueAfter(Address, AbsEnv) void
        +insertToWorklist(Address) void
        +loop() void
        +initContext(AbsEnv, boolean) boolean
    }
    
    class Worklist {
        -LinkedList~Address~ list
        +push(Address) void
        +pop() Address
        +isEmpty() boolean
    }
    
    class ContextTransitionTable {
        -Map transitions
        +add(Address, Context) void
        +get(Address, long[]) Set
    }
    
    Context --> Worklist : uses
    Context --> AbsEnv : maps addresses to
    Context o--> ContextTransitionTable : records transitions
```

The context system provides:

- **Context-sensitivity**: Using a k-callstring approach to distinguish different calling contexts
- **State tracking**: Mapping program addresses to abstract environments before and after execution
- **Worklist algorithm**: For efficient fixpoint computation of the analysis
- **Function returns**: Tracking and mapping return states back to call sites

The `Context.mainLoop()` method drives the interprocedural analysis, processing each context and switching between contexts as functions are called and return. This allows for precise analysis across function boundaries.

Sources: [src/main/java/com/bai/env/Context.java:33-490]()

## PcodeVisitor System

The `PcodeVisitor` is the heart of BinAbsInspector's analysis engine, traversing and interpreting the Ghidra P-code operations.

### P-code Processing Workflow

```mermaid
flowchart TD
    A["PcodeVisitor.visit(Address)"] --> B["Get instruction at address"]
    B --> C["Process each P-code operation"]
    C --> D{"Determine P-code type"}
    
    D -->|"CALL"| E["Process function call"]
    D -->|"LOAD"| F["Process memory load"]
    D -->|"STORE"| G["Process memory store"]
    D -->|"CBRANCH"| H["Process conditional branch"]
    D -->|"Other operations"| I["Process arithmetic/logical ops"]
    
    E --> J["Update abstract environment"]
    F --> J
    G --> J
    H --> J
    I --> J
    
    H --> K["Process path constraints"]
    
    J --> L["Process next instruction"]
```

The PcodeVisitor processes each P-code operation in an instruction and updates the abstract environment accordingly. It has specialized handlers for different types of operations, such as:

- Memory operations (`LOAD`, `STORE`)
- Function calls (`CALL`, `CALLIND`)
- Control flow operations (`BRANCH`, `CBRANCH`)
- Arithmetic and logical operations (`INT_ADD`, `INT_EQUAL`, etc.)

Sources: [src/main/java/com/bai/solver/PcodeVisitor.java:44-1153]()

### Path Exploration and Constraint Solving

For conditional branches, BinAbsInspector can use the Z3 constraint solver to determine feasible paths.

```mermaid
flowchart TD
    A["Encounter CBRANCH"] --> B["Extract condition"]
    B --> C{"Can determine\npath feasibility?"}
    
    C -->|"Yes"| D["Follow known path"]
    C -->|"No"| E["Use Z3 solver if enabled"]
    
    E --> F["Create constraint system"]
    F --> G["Solve constraints"]
    G --> H{"Solution found?"}
    
    H -->|"Yes"| I["Filter abstract values\nbased on constraints"]
    H -->|"No/Timeout"| J["Follow both paths"]
    
    I --> K["Process next address"]
    D --> K
    J --> K
```

The constraint solving process:

1. When encountering a conditional branch, attempts to determine path feasibility
2. If the condition is unknown, uses Z3 constraint solver (if enabled)
3. Creates a system of constraints from the basic block leading to the branch
4. Filters the abstract values based on the constraints for each path
5. Enables more precise analysis by avoiding infeasible paths

This approach improves precision when analyzing loops and complex control flow structures.

Sources: [src/main/java/com/bai/solver/PcodeVisitor.java:160-247]()

### Memory Model and Access Handling

BinAbsInspector models memory through different region types, each representing a different segment of program memory.

```mermaid
classDiagram
    class Region {
        <<interface>>
        +isGlobal() boolean
        +isLocal() boolean
        +isHeap() boolean
        +isReg() boolean
        +isUnique() boolean
    }
    
    class Global {
        +getInstance() Global
        +isGlobal() boolean
    }
    
    class Local {
        -Function function
        -long size
        +getLocal(Function) Local
        +isLocal() boolean
        +getFunction() Function
        +getSize() long
    }
    
    class Heap {
        -long base
        -long size
        -long allocSite
        +isHeap() boolean
        +getSize() long
        +getAllocSite() long
    }
    
    class Reg {
        +getInstance() Reg
        +isReg() boolean
    }
    
    Region <|-- Global
    Region <|-- Local
    Region <|-- Heap
    Region <|-- Reg
```

Key memory regions:

- **Global**: Represents the global memory space
- **Local**: Models function-specific stack frames
- **Heap**: Represents dynamically allocated memory regions
- **Reg**: Models CPU registers

Memory access operations (`LOAD` and `STORE`) are carefully handled to:

1. Check for potential memory corruption issues
2. Handle pointer arithmetic
3. Propagate taint information
4. Update the abstract environment

Sources: [src/main/java/com/bai/env/region/](), [src/main/java/com/bai/solver/PcodeVisitor.java:474-595]()

## Configuration and Architecture Support

### Configuration Parameters

BinAbsInspector has numerous configurable parameters that affect the analysis precision and performance.

```mermaid
classDiagram
    class Config {
        -int z3TimeOut
        -boolean isDebug
        -boolean isOutputJson
        -int K
        -int callStringK
        -List~String~ checkers
        -String entryAddress
        -int timeout
        -boolean isEnableZ3
        -String externalMapPath
        -boolean preserveCalleeSavedReg
        +getZ3TimeOut() int
        +getK() int
        +getCallStringK() int
        +isEnableZ3() boolean
        +getTimeout() int
        +getCheckers() List
    }
    
    class HeadlessParser {
        <<static>>
        +parseConfig(String) Config
    }
    
    HeadlessParser --> Config : creates
```

Key configuration parameters:

| Parameter | Description | Default |
|-----------|-------------|---------|
| `z3TimeOut` | Timeout for Z3 constraint solver in milliseconds | 1000 |
| `K` | Size limit for abstract value sets | 50 |
| `callStringK` | Maximum length of call strings for context-sensitivity | 3 |
| `isEnableZ3` | Whether to use Z3 constraint solver | true |
| `timeout` | Overall analysis timeout in seconds | -1 (no timeout) |
| `preserveCalleeSavedReg` | Whether to preserve callee-saved registers in function calls | false |

These parameters allow tuning the analysis for different precision and performance requirements.

Sources: [src/main/java/com/bai/util/Config.java:15-391]()

### Architecture Support

BinAbsInspector supports multiple architectures through the `Architecture` class, which handles architecture-specific details.

```mermaid
classDiagram
    class Architecture {
        -String processor
        -boolean isLittleEndian
        -int wordBits
        -int defaultPointerSize
        -int pcIndex
        -int[] flagIndexes
        -int spIndex
        +isX86() boolean
        +isArm32() boolean
        +isAArch64() boolean
        +getDefaultPointerSize() int
        +getPcIndex() int
        +getSpIndex() int
        +getPcKSet(Address) KSet
        +isCalleeSavedRegister(ALoc) boolean
    }
    
    Architecture --> KSet : creates for PC
```

Supported architectures:

- **x86** (32-bit and 64-bit)
- **ARM** (32-bit)
- **AArch64** (64-bit)

Architecture-specific handling includes:

- Register conventions (calling conventions)
- Stack pointer and program counter operations
- Endianness considerations
- Callee-saved registers for function calls

The `Architecture` class provides methods for determining architecture properties and performing architecture-specific operations, such as creating appropriate program counter values or identifying callee-saved registers.

Sources: [src/main/java/com/bai/util/Architecture.java:14-253]()

## Abstract Execution Engine

The abstract execution engine is the core that drives the analysis. It processes instructions by interpreting their P-code operations and updating the abstract state accordingly.

```mermaid
sequenceDiagram
    participant Context
    participant PcodeVisitor
    participant AbsEnv
    participant ConSolver as "ConstraintSolver"
    participant FuncModel as "FunctionModelManager"
    
    Context->>PcodeVisitor: loop()
    loop While worklist not empty
        Context->>PcodeVisitor: visit(address)
        PcodeVisitor->>PcodeVisitor: Process each P-code
        
        alt LOAD operation
            PcodeVisitor->>AbsEnv: get(source ALoc)
            PcodeVisitor->>AbsEnv: set(destination ALoc, KSet)
        else STORE operation
            PcodeVisitor->>AbsEnv: get(source ALoc)
            PcodeVisitor->>AbsEnv: set(destination ALoc, KSet)
        else CALL operation
            PcodeVisitor->>FuncModel: getExternalFunction(name)
            alt External function
                FuncModel-->>PcodeVisitor: Return function model
                PcodeVisitor->>FuncModel: invoke()
            else Internal function
                PcodeVisitor->>Context: getContext(callSite, function)
                PcodeVisitor->>Context: initContext(environment)
                PcodeVisitor->>Context: pushActive(newContext)
            end
        else CBRANCH operation
            PcodeVisitor->>ConSolver: processConstraints(address, env)
            ConSolver-->>PcodeVisitor: Return constrained environments
            PcodeVisitor->>Context: Update worklist with next addresses
        end
        
        PcodeVisitor-->>Context: Return control or switch context
    end
```

The key components of the execution engine work together:

1. **Context** manages the analysis worklist and current state
2. **PcodeVisitor** processes P-code operations
3. **AbsEnv** stores and updates the abstract state
4. **FunctionModelManager** provides models for external functions
5. **ConstraintSolver** handles path constraints for branches

The analysis continues until the worklist is empty or a timeout is reached. Context switching occurs when:
- A function call is encountered
- A function returns
- The current context's worklist is exhausted

Sources: [src/main/java/com/bai/solver/PcodeVisitor.java:44-1153](), [src/main/java/com/bai/env/Context.java:300-490]()

## Memory Safety Checking

The abstract execution engine incorporates memory safety checking directly into the P-code processing. This allows detection of potential vulnerabilities during analysis.

```mermaid
flowchart TD
    A["Memory operation (LOAD/STORE)"] --> B["Extract pointer KSet"]
    B --> C{"Is pointer KSet TOP?"}
    
    C -->|"Yes"| D["Skip checks (imprecise)"]
    C -->|"No"| E["Check for NULL pointers"]
    
    E --> F["Check for Use-After-Free"]
    F --> G["Check for Out-of-Bounds"]
    
    G --> H{"Is pointer from heap?"}
    H -->|"Yes"| I["Check heap bounds"]
    
    G --> J{"Is pointer from stack?"}
    J -->|"Yes"| K["Check stack frame bounds"]
    
    I --> L["Adjust pointer if needed"]
    K --> L
    
    L --> M["Perform memory operation"]
    D --> M
```

Memory safety checks are integrated into memory operations:

- **NULL pointer dereference** (CWE-476): Checks if pointer could be NULL
- **Use-after-free** (CWE-416): Checks if accessed heap regions have been freed
- **Out-of-bounds read** (CWE-125): Checks if memory read exceeds allocated bounds
- **Out-of-bounds write** (CWE-787): Checks if memory write exceeds allocated bounds

These checks are performed in `visit_LOAD` and `visit_STORE` methods, ensuring that potential vulnerabilities are detected during the analysis phase.

Sources: [src/main/java/com/bai/solver/PcodeVisitor.java:510-594]()

---

