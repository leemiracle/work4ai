<!-- source: DeepWiki mcp.deepwiki.com · repo Anuken/Mindustry · page 7 Logic and Automation · fetched 2026-11-12 -->

# Logic and Automation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- core/src/mindustry/ai/types/LogicAI.java
- core/src/mindustry/editor/MapProcessorsDialog.java
- core/src/mindustry/game/Saves.java
- core/src/mindustry/graphics/MenuRenderer.java
- core/src/mindustry/logic/GlobalVars.java
- core/src/mindustry/logic/LAssembler.java
- core/src/mindustry/logic/LCanvas.java
- core/src/mindustry/logic/LExecutor.java
- core/src/mindustry/logic/LStatement.java
- core/src/mindustry/logic/LStatements.java
- core/src/mindustry/logic/LUnitControl.java
- core/src/mindustry/logic/LogicDialog.java
- core/src/mindustry/logic/LogicOp.java
- core/src/mindustry/ui/dialogs/IconSelectDialog.java
- core/src/mindustry/ui/dialogs/LoadDialog.java
- core/src/mindustry/ui/dialogs/SchematicsDialog.java
- core/src/mindustry/world/blocks/logic/LogicBlock.java

</details>



The Logic and Automation system provides in-game visual programming capabilities through Logic Processors. This system allows players to create automated behaviors by assembling visual statement blocks that compile into executable instructions, enabling control of units, reading/writing data to memory blocks, drawing to displays, and interacting with linked buildings.

For information about the Block System architecture, see [Block System](#3.2). For Unit AI systems outside of logic control, see [Unit AI and Control Systems](#3.3.2).

## System Architecture

The logic system consists of three primary layers: a visual editor for constructing programs, a compilation pipeline that transforms statements into instructions, and a runtime executor that processes those instructions.

```mermaid
graph TB
    subgraph "Visual Editor Layer"
        LogicDialog["LogicDialog"]
        LCanvas["LCanvas<br/>(DragLayout)"]
        LStatements["LStatement<br/>Subclasses"]
        StatementElem["StatementElem<br/>(UI Elements)"]
    end
    
    subgraph "Compilation Layer"
        LAssembler["LAssembler"]
        LParser["LParser"]
        VarResolution["Variable Resolution"]
        GlobalVars["GlobalVars"]
    end
    
    subgraph "Execution Layer"
        LExecutor["LExecutor"]
        LInstruction["LInstruction<br/>Implementations"]
        LVar["LVar[]<br/>(Variable Pool)"]
        InstructionPointer["@counter"]
    end
    
    subgraph "Block System"
        LogicBlock["LogicBlock"]
        LogicBuild["LogicBuild"]
        MemoryBlock["MemoryBlock"]
        MessageBlock["MessageBlock"]
        CanvasBlock["CanvasBlock"]
        DisplayBlock["LogicDisplay"]
    end
    
    subgraph "Unit Control"
        LogicAI["LogicAI"]
        UnitControlI["UnitControlI"]
        UnitBindI["UnitBindI"]
        UnitLocateI["UnitLocateI"]
    end
    
    LogicDialog --> LCanvas
    LCanvas --> LStatements
    LStatements --> StatementElem
    
    LCanvas -->|"save()"| LAssembler
    LAssembler --> LParser
    LParser --> VarResolution
    VarResolution --> GlobalVars
    
    LAssembler -->|"produces"| LInstruction
    LAssembler -->|"creates"| LVar
    
    LogicBuild -->|"contains"| LExecutor
    LExecutor -->|"executes"| LInstruction
    LExecutor -->|"manages"| LVar
    LExecutor -->|"increments"| InstructionPointer
    
    LInstruction -->|"UnitControlI"| UnitControlI
    LInstruction -->|"UnitBindI"| UnitBindI
    UnitControlI --> LogicAI
    UnitBindI --> LogicAI
    
    LInstruction -->|"ReadI/WriteI"| MemoryBlock
    LInstruction -->|"PrintFlushI"| MessageBlock
    LInstruction -->|"DrawI/DrawFlushI"| CanvasBlock
    LInstruction -->|"DrawFlushI"| DisplayBlock
```

**Sources:** [core/src/mindustry/logic/LExecutor.java:40-65](), [core/src/mindustry/logic/LAssembler.java:11-40](), [core/src/mindustry/logic/LCanvas.java:22-60](), [core/src/mindustry/logic/LogicDialog.java:28-73]()

## Compilation Pipeline

The compilation pipeline transforms human-readable logic code into executable instructions through parsing, variable resolution, and instruction generation.

### LAssembler and Code Transformation

The `LAssembler` class orchestrates compilation by parsing statement strings into `LStatement` objects, resolving variables, and building `LInstruction` arrays.

```mermaid
graph LR
    TextCode["Text Code<br/>(Statements)"]
    LParser["LParser"]
    LStatementSeq["Seq&lt;LStatement&gt;"]
    LAssembler["LAssembler"]
    VarMap["OrderedMap&lt;String, LVar&gt;"]
    InstructionArray["LInstruction[]"]
    
    TextCode -->|"read()"| LParser
    LParser --> LStatementSeq
    LStatementSeq -->|"assemble()"| LAssembler
    LAssembler -->|"builds"| VarMap
    LAssembler -->|"produces"| InstructionArray
    
    GlobalVars["GlobalVars<br/>(@counter, @unit, @this)"]
    
    GlobalVars -->|"constant vars"| VarMap
```

The `LAssembler.assemble()` method [core/src/mindustry/logic/LAssembler.java:32-40]() performs the full compilation:

1. Parses text into `LStatement` objects using `LParser` via `read()` [core/src/mindustry/logic/LAssembler.java:53-57]()
2. Builds each statement into an `LInstruction` via `l.build(asm)` [core/src/mindustry/logic/LAssembler.java:38-38]()
3. Resolves variables through `var()` method [core/src/mindustry/logic/LAssembler.java:61-85]()
4. Returns instruction array for execution [core/src/mindustry/logic/LAssembler.java:38-39]()

### Variable Resolution

Variables are resolved with the following priority [core/src/mindustry/logic/LAssembler.java:61-85]():

| Priority | Type | Example | Resolution |
|----------|------|---------|------------|
| 1 | Global Constants | `@counter`, `@unit`, `@copper` | `Vars.logicVars.get()` |
| 2 | String Literals | `"hello"` | `putConst()` with string value |
| 3 | Numeric Literals | `42`, `0xFF`, `%FF00FF` | `putConst()` with numeric value |
| 4 | Variable Names | `myVar`, `result` | `putVar()` creates if needed |

Numeric parsing supports multiple formats [core/src/mindustry/logic/LAssembler.java:87-121]():
- Decimal: `123`, `-45.67`
- Hexadecimal: `0x`, `+0x`, `-0x`
- Binary: `0b`, `+0b`, `-0b`
- Colors: `%` (hex), `%[]` (named) [core/src/mindustry/logic/LAssembler.java:95-96]()

**Sources:** [core/src/mindustry/logic/LAssembler.java:11-156](), [core/src/mindustry/logic/GlobalVars.java:41-184]()

## Execution System

The `LExecutor` class provides a virtual machine that executes logic instructions with configurable instructions-per-tick rates and maintains runtime state including variables and unit bindings.

### Execution Model

```mermaid
graph TB
    subgraph "LExecutor State"
        Instructions["LInstruction[]<br/>instructions"]
        Variables["LVar[]<br/>vars"]
        Counter["LVar @counter<br/>(instruction pointer)"]
        Unit["LVar @unit<br/>(bound unit)"]
        This["LVar @this<br/>(processor building)"]
        Links["Building[]<br/>links"]
    end
    
    subgraph "Execution Loop"
        UpdateTile["LogicBuild.updateTile()"]
        CheckEnabled["enabled && initialized()"]
        RunOnce["executor.runOnce()"]
        IncrCounter["counter.numval++"]
        ExecuteInstruction["instructions[counter].run(exec)"]
    end
    
    UpdateTile --> CheckEnabled
    CheckEnabled -->|"true"| RunOnce
    RunOnce --> ExecuteInstruction
    ExecuteInstruction --> IncrCounter
```

### Key Execution Concepts

**Instructions Per Tick (IPT):** Controls execution speed. Standard processors define `instructionsPerTick` [core/src/mindustry/world/blocks/logic/LogicBlock.java:46](), while privileged world processors can scale up to `maxInstructionsPerTick` [core/src/mindustry/world/blocks/logic/LogicBlock.java:48]().

**Accumulator System:** Processors execute instructions until they yield or reach their tick limit. `runOnce()` handles the logic of incrementing the `@counter` and executing the instruction at the current index [core/src/mindustry/logic/LExecutor.java:111-121]().

**Counter Management:** [core/src/mindustry/logic/LExecutor.java:113-120]()
- Automatically resets to 0 if `@counter` is out of bounds (negative or exceeding instruction length).
- Incremented by 1 after each standard instruction execution.
- Can be manually manipulated by jump instructions to create loops and branches.

**Sources:** [core/src/mindustry/logic/LExecutor.java:40-164](), [core/src/mindustry/world/blocks/logic/LogicBlock.java:35-107]()

## Statement Types and Categories

The logic system provides multiple statement types organized into functional categories. Each `LStatement` subclass defines its UI representation and compiles into corresponding `LInstruction` implementations.

### Statement Categories

Logic statements are categorized via `LCategory` [core/src/mindustry/logic/LStatement.java:51-53](). Common categories include:
- **I/O**: `read`, `write`, `draw`, `print` [core/src/mindustry/logic/LStatements.java:88-121]()
- **Operations**: `set`, `op`, `lookup`
- **Control**: `jump`, `wait`, `end`
- **Units**: `ubind`, `ucontrol`, `ulocate`

### Key Statement Implementations

| Statement | Instruction | Purpose | Source |
|-----------|-------------|---------|--------|
| `ReadStatement` | `ReadI` | Read value from a linked building | [core/src/mindustry/logic/LStatements.java:62-91]() |
| `WriteStatement` | `WriteI` | Write value to a linked building | [core/src/mindustry/logic/LStatements.java:93-123]() |
| `DrawStatement` | `DrawI` | Buffer graphics commands | [core/src/mindustry/logic/LStatements.java:125-236]() |
| `UnitBindI` | `UnitBindI` | Bind a unit of a specific type | [core/src/mindustry/logic/LExecutor.java:167-207]() |

**Sources:** [core/src/mindustry/logic/LStatements.java:30-236](), [core/src/mindustry/logic/LExecutor.java:162-207]()

## Unit Control System

Logic processors can take control of units through `UnitBindI` and command them via `UnitControlI` instructions. This replaces the unit's AI with `LogicAI` until control expires.

### Unit Control Commands

The `LogicAI` class [core/src/mindustry/ai/types/LogicAI.java:14-42]() manages logic-controlled units:

**Timeout Mechanism:**
- `logicControlTimeout` = 10 seconds (600 ticks) [core/src/mindustry/ai/types/LogicAI.java:18]().
- `controlTimer` is decremented by `Time.delta` each update [core/src/mindustry/ai/types/LogicAI.java:59-60]().
- If the timer hits zero or the controller becomes invalid, the unit resets its controller [core/src/mindustry/ai/types/LogicAI.java:61-64]().

**Movement Logic:** [core/src/mindustry/ai/types/LogicAI.java:66-110]()
- Supports `move`, `approach`, `pathfind`, and `autoPathfind` commands.
- Handles unit boosting for ground units with boost capabilities [core/src/mindustry/ai/types/LogicAI.java:112-115]().

**Sources:** [core/src/mindustry/ai/types/LogicAI.java:14-159](), [core/src/mindustry/logic/LExecutor.java:167-207]()

## Building I/O Operations

Logic processors interact with buildings through read/write operations and link management.

### Link System

Buildings are linked to processors and identified by a name and index.
- **Link Range**: Standard processors have a limited `range` [core/src/mindustry/world/blocks/logic/LogicBlock.java:49]().
- **Link Limit**: Processors support a high number of links, up to `maxLinks` (6000) [core/src/mindustry/world/blocks/logic/LogicBlock.java:38]().
- **Name Generation**: Link names are derived from the block name [core/src/mindustry/world/blocks/logic/LogicBlock.java:123-135]().

**Sources:** [core/src/mindustry/world/blocks/logic/LogicBlock.java:35-135](), [core/src/mindustry/logic/LExecutor.java:59-61]()

## Visual Editor

The `LCanvas` class provides a drag-and-drop interface for constructing logic programs using `StatementElem` UI components.

### Editor Architecture

- **Canvas**: The `LCanvas` manages the `DragLayout` and `ScrollPane` for the logic UI [core/src/mindustry/logic/LCanvas.java:32-34]().
- **Statements**: `LAssembler` provides `read()` and `write()` methods to serialize the UI state into logic code strings [core/src/mindustry/logic/LAssembler.java:42-57]().
- **Variable View**: `LogicDialog` provides a variable viewer to inspect `LVar` states during execution [core/src/mindustry/logic/LogicDialog.java:162-200]().

**Sources:** [core/src/mindustry/logic/LCanvas.java:22-159](), [core/src/mindustry/logic/LogicDialog.java:28-158](), [core/src/mindustry/logic/LAssembler.java:42-57]()

---

