<!-- source: DeepWiki mcp.deepwiki.com · repo HJLebbink/asm-dude · page 3 Assembly Simulator · fetched 2026-11-16 -->

# Assembly Simulator

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [VS/CSHARP/asm-sim-lib/DynamicFlow.cs](VS/CSHARP/asm-sim-lib/DynamicFlow.cs)
- [VS/CSHARP/asm-sim-lib/ExecutionTree.cs](VS/CSHARP/asm-sim-lib/ExecutionTree.cs)
- [VS/CSHARP/asm-sim-lib/GraphTools.cs](VS/CSHARP/asm-sim-lib/GraphTools.cs)
- [VS/CSHARP/asm-sim-lib/Mnemonics.cs](VS/CSHARP/asm-sim-lib/Mnemonics.cs)
- [VS/CSHARP/asm-sim-lib/Runner.cs](VS/CSHARP/asm-sim-lib/Runner.cs)
- [VS/CSHARP/asm-sim-lib/State.cs](VS/CSHARP/asm-sim-lib/State.cs)
- [VS/CSHARP/asm-sim-lib/StateUpdate.cs](VS/CSHARP/asm-sim-lib/StateUpdate.cs)
- [VS/CSHARP/asm-sim-lib/StaticFlow.cs](VS/CSHARP/asm-sim-lib/StaticFlow.cs)
- [VS/CSHARP/asm-sim-lib/Tools.cs](VS/CSHARP/asm-sim-lib/Tools.cs)
- [VS/CSHARP/asm-sim-lib/ToolsZ3.cs](VS/CSHARP/asm-sim-lib/ToolsZ3.cs)
- [VS/CSHARP/asm-sim-main/ProgramZ3.cs](VS/CSHARP/asm-sim-main/ProgramZ3.cs)

</details>



The Assembly Simulator is a sophisticated component of the AsmDude system that enables advanced analysis of assembly code through static and dynamic flow analysis combined with symbolic execution. It allows the system to reason about possible program states, detect errors, and provide intelligent code completion and tooltips.

## Overview

The Assembly Simulator uses symbolic execution techniques to analyze assembly code without actually executing it on hardware. It leverages the Z3 theorem prover to reason about possible values of registers, flags, and memory after executing assembly instructions. This capability powers many of the advanced features in AsmDude, including:

- Detecting potential errors in assembly code
- Providing semantic information for IntelliSense features
- Analyzing code paths and their conditions
- Determining possible register and flag values at any point in the code

For information about the Visual Studio extension features that use the simulator's results, see [AsmDude Visual Studio Extension](#2). For details about the core assembly parsing library, see [AsmTools Library](#4).

Sources: [VS/CSHARP/asm-sim-main/ProgramZ3.cs:33-111]()

## Architecture

The Assembly Simulator architecture consists of several interconnected components that work together to analyze assembly code:

```mermaid
flowchart TD
    subgraph "Assembly Simulator"
        STATICFLOW["StaticFlow"]
        DYNAMICFLOW["DynamicFlow"]
        STATE["State"]
        STATEUPDATE["StateUpdate"]
        RUNNER["Runner"]
        Z3["Z3 Theorem Prover"]
        
        STATICFLOW --> DYNAMICFLOW
        DYNAMICFLOW --> STATE
        STATE --> STATEUPDATE
        RUNNER --> STATEUPDATE
        STATEUPDATE --> STATE
        STATE --> Z3
        Z3 --> STATE
    end
    
    ASM["Assembly Code"] --> STATICFLOW
    DYNAMICFLOW --> RESULTS["Analysis Results"]
```

Sources: [VS/CSHARP/asm-sim-lib/StaticFlow.cs:23-33](), [VS/CSHARP/asm-sim-lib/DynamicFlow.cs:23-35](), [VS/CSHARP/asm-sim-lib/State.cs:23-34](), [VS/CSHARP/asm-sim-lib/StateUpdate.cs:23-35](), [VS/CSHARP/asm-sim-lib/Runner.cs:23-31]()

## Key Components

### StaticFlow Analysis

StaticFlow represents the static control flow graph of an assembly program. It parses assembly code and constructs a directed graph where:

- Nodes represent individual assembly instructions
- Edges represent possible control flow paths
- Tags on edges indicate whether they are regular paths or conditional branches

The StaticFlow analysis identifies key points in the code structure such as:
- Branch points (instructions with multiple outgoing paths)
- Merge points (instructions with multiple incoming paths)
- Loop structures

```mermaid
classDiagram
    class StaticFlow {
        -BidirectionalGraph~int, TaggedEdge~ graph_
        -IList~parsed_Code~ parsed_Code_A_
        -IList~parsed_Code~ parsed_Code_B_
        +boolean Update(string programStr)
        +StateConfig Create_StateConfig()
        +boolean HasLine(int lineNumber)
        +boolean Is_Branch_Point(int lineNumber)
        +boolean Is_Merge_Point(int lineNumber)
        +boolean Is_Loop_Branch_Point(int lineNumber)
    }
```

Sources: [VS/CSHARP/asm-sim-lib/StaticFlow.cs:34-116](), [VS/CSHARP/asm-sim-lib/StaticFlow.cs:277-312]()

### DynamicFlow Analysis

DynamicFlow builds upon the StaticFlow graph to perform symbolic execution of the assembly code. It tracks program state changes along different execution paths and can analyze:

- Effects of instructions on registers and flags
- Possible values at different points in the code
- Conditions under which branches are taken
- State transfer across multiple execution paths

```mermaid
classDiagram
    class DynamicFlow {
        -BidirectionalGraph~string, TaggedEdge~ graph_
        -IDictionary~int, string~ lineNumber_2_Key_
        -IDictionary~string, int~ key_2_LineNumber_
        +void Reset(StaticFlow sFlow, boolean forward)
        +State Create_State_Before(string key)
        +State Create_State_After(string key)
        +IEnumerable~State~ Create_Leafs
        +State Create_EndState
    }
```

Sources: [VS/CSHARP/asm-sim-lib/DynamicFlow.cs:34-234](), [VS/CSHARP/asm-sim-lib/DynamicFlow.cs:341-461]()

### State and StateUpdate

The State class represents the complete processor state at a given point in execution, including:

- Register values
- Flag values
- Memory contents

StateUpdate represents transitions between states that occur when instructions are executed. It captures:

- Changes to registers
- Changes to flags
- Memory modifications
- Branch conditions

```mermaid
classDiagram
    class State {
        -Tools tools_
        -Context ctx_
        -Solver Solver
        -Solver Solver_U
        -string HeadKey
        -string TailKey
        +Tools Tools
        +void Update(StateUpdate stateUpdate)
        +Tv GetTv(Flags flagName)
        +Tv[] GetTvArray(Rn regName)
        +Tv IsConsistent
    }
    
    class StateUpdate {
        -Tools tools_
        -Context ctx_
        -string nextKey_
        -string prevKey_Regular_
        -BranchInfo branchInfo_
        +void Set(Rn reg, BitVecExpr value)
        +void Set(Flags flag, BoolExpr value)
        +void Set_Mem(ArrayExpr value)
        +void Update(State state)
    }
    
    State --> StateUpdate: applies
    StateUpdate --> State: updates
```

Sources: [VS/CSHARP/asm-sim-lib/State.cs:33-108](), [VS/CSHARP/asm-sim-lib/StateUpdate.cs:35-160]()

### Symbolic Execution Engine

The symbolic execution engine is the core of the Assembly Simulator. It uses Microsoft's Z3 theorem prover to reason about the possible states of the processor after executing assembly instructions.

```mermaid
flowchart LR
    subgraph "Symbolic Execution"
        INSTRUCTION["Assembly Instruction"] --> OPCODE["OpcodeBase Class"]
        OPCODE --> EXECUTE["Execute()"]
        EXECUTE --> CONSTRAINTS["Z3 Constraints"]
        CONSTRAINTS --> SOLVER["Z3 Solver"]
        SOLVER --> RESULTS["Possible States"]
    end
```

The execution engine handles over 100 x86-64 instructions, including:
- Arithmetic operations (ADD, SUB, MUL, etc.)
- Logical operations (AND, OR, XOR, etc.)
- Control flow instructions (JMP, Jcc, LOOP, etc.)
- Data movement instructions (MOV, PUSH, POP, etc.)
- SIMD instructions (at a basic level)

Sources: [VS/CSHARP/asm-sim-lib/Runner.cs:232-528](), [VS/CSHARP/asm-sim-lib/Mnemonics.cs:38-445]()

## State Representation and Tracking

The Assembly Simulator uses a sophisticated approach to track processor state:

### State Representation

Each state is identified by a unique key and contains:

1. **Registers**: 64-bit general purpose registers (RAX, RBX, etc.) and SIMD registers
2. **Flags**: Status flags like CF, ZF, SF, etc.
3. **Memory**: Represented as an array theory in Z3
4. **State transitions**: Links to other states through state updates

Each state is tracked in three dimensions:
- Known/unknown (whether a value is known)
- Defined/undefined (whether a value is reliably defined)
- Consistent/inconsistent (whether constraints are satisfiable)

```mermaid
stateDiagram-v2
    [*] --> "Initial State"
    "Initial State" --> "State after MOV" : MOV RAX, 5
    "State after MOV" --> "State after ADD (ZF=0)" : ADD RAX, 1 (When result ≠ 0)
    "State after MOV" --> "State after ADD (ZF=1)" : ADD RAX, 1 (When result = 0)
    "State after ADD (ZF=0)" --> "State after JNZ (taken)" : JNZ label
    "State after ADD (ZF=1)" --> "State after JNZ (not taken)" : JNZ label
```

Sources: [VS/CSHARP/asm-sim-lib/State.cs:109-272](), [VS/CSHARP/asm-sim-lib/State.cs:452-527]()

### Z3 Integration

The Assembly Simulator uses the Z3 theorem prover to reason about possible values and conditions:

| Feature | Implementation |
|---------|---------------|
| Constants | Direct Z3 BitVec constants |
| Variables | Symbolic BitVec variables |
| Flags | Boolean variables in Z3 |
| Memory | Z3 Array theory (address → byte) |
| Conditions | Boolean formulas in Z3 |
| State checking | Z3 solver queries |

Sources: [VS/CSHARP/asm-sim-lib/ToolsZ3.cs:33-158](), [VS/CSHARP/asm-sim-lib/Tools.cs:221-264]()

## Execution Process

Here's how the Assembly Simulator processes assembly code:

```mermaid
sequenceDiagram
    participant ASM as "Assembly Code"
    participant SF as "StaticFlow"
    participant DF as "DynamicFlow"
    participant RUN as "Runner"
    participant OP as "OpcodeBase"
    participant ST as "State"
    participant Z3 as "Z3 Solver"
    
    ASM->>SF: Parse assembly code
    SF->>SF: Construct control flow graph
    SF->>DF: Initialize with control flow
    DF->>RUN: Request execution of instruction
    RUN->>OP: Instantiate opcode for instruction
    OP->>OP: Execute()
    OP->>ST: Generate state update
    ST->>Z3: Create constraints
    Z3->>ST: Solve constraints
    ST->>DF: Update state tracking
    DF->>DF: Record execution path
```

The execution process involves:

1. **Parsing**: Assembly code is parsed into a sequence of instructions
2. **Static Analysis**: A control flow graph is constructed
3. **Dynamic Analysis**: Instructions are executed symbolically
4. **State Tracking**: Possible processor states are tracked
5. **Constraint Solving**: Z3 solves constraints to determine possible values

Sources: [VS/CSHARP/asm-sim-lib/Runner.cs:57-108](), [VS/CSHARP/asm-sim-lib/Runner.cs:156-198]()

## Instruction Processing

Assembly instructions are processed through a hierarchy of classes derived from `OpcodeBase`. Each instruction type has a corresponding implementation that defines its semantics:

```mermaid
classDiagram
    OpcodeBase <|-- Opcode0Base
    OpcodeBase <|-- Opcode1Base
    OpcodeBase <|-- Opcode2Base
    OpcodeBase <|-- Opcode3Base
    OpcodeBase <|-- OpcodeNBase
    
    Opcode2Base <|-- Opcode2Type1
    
    Opcode2Base <|-- Mov
    Opcode2Base <|-- Add
    Opcode1Base <|-- Inc
    Opcode0Base <|-- Nop
    
    class OpcodeBase {
        +Mnemonic mnemonic_
        +Tools tools_
        +Context ctx_
        +BitVecExpr Get(Rn regName)
        +BoolExpr Get(Flags flagName)
        +BitVecExpr GetMem(...)
        +virtual void Execute()
    }
```

For each instruction:
1. An appropriate opcode class is instantiated
2. The `Execute()` method is called
3. The method updates register, flag, and memory state
4. For branching instructions, both paths are tracked
5. State updates are generated and applied

Sources: [VS/CSHARP/asm-sim-lib/Mnemonics.cs:38-447](), [VS/CSHARP/asm-sim-lib/Runner.cs:232-409]()

## Integration with AsmDude

The Assembly Simulator integrates with other components of AsmDude to provide enhanced functionality in the Visual Studio extension:

```mermaid
flowchart TD
    subgraph "AsmDude System"
        ASM_TOOLS["Assembly Tools Library"]
        ASM_SIM["Assembly Simulator"]
        VS_EXT["VS Extension"]
        
        ASM_TOOLS --> ASM_SIM
        ASM_SIM --> VS_EXT
    end
    
    VS_EXT --> CODE_COMPLETION["Code Completion"]
    VS_EXT --> QUICK_INFO["Quick Info Tooltips"]
    VS_EXT --> ERROR_DETECTION["Error Detection"]
    
    ASM_SIM --> STATIC["Static Analysis"]
    ASM_SIM --> DYNAMIC["Dynamic Analysis"]
    ASM_SIM --> SYMBOLIC["Symbolic Execution"]
```

The simulator provides:
- Register and flag value predictions for tooltips
- Error detection for problematic code patterns
- Enhanced code completion with context-aware suggestions
- Jump target information for navigation features

Sources: [VS/CSHARP/asm-sim-lib/Runner.cs:31-56](), [VS/CSHARP/asm-sim-main/ProgramZ3.cs:33-47]()

## Conclusion

The Assembly Simulator is a powerful component of the AsmDude system that provides deep analysis of assembly code through static and dynamic flow analysis combined with symbolic execution. It enables advanced features like error detection, code completion, and enhanced tooltips by reasoning about the possible states of the processor after executing assembly instructions.

The simulator demonstrates how formal methods and symbolic execution can be applied to practical development tools to enhance the developer experience when working with low-level assembly code.

---

