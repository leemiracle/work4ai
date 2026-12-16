<!-- source: DeepWiki mcp.deepwiki.com · repo GJDuck/e9patch · page 2 System Architecture · fetched 2026-11-16 -->

# System Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [doc/e9patch-programming-guide.md](doc/e9patch-programming-guide.md)
- [src/e9patch/e9api.cpp](src/e9patch/e9api.cpp)
- [src/e9patch/e9mapping.cpp](src/e9patch/e9mapping.cpp)
- [src/e9patch/e9patch.cpp](src/e9patch/e9patch.cpp)
- [src/e9patch/e9patch.h](src/e9patch/e9patch.h)
- [src/e9patch/e9tactics.cpp](src/e9patch/e9tactics.cpp)
- [src/e9patch/e9trampoline.cpp](src/e9patch/e9trampoline.cpp)
- [src/e9tool/e9frontend.cpp](src/e9tool/e9frontend.cpp)
- [src/e9tool/e9metadata.cpp](src/e9tool/e9metadata.cpp)
- [src/e9tool/e9tool.cpp](src/e9tool/e9tool.cpp)

</details>



This page provides a high-level overview of E9Patch's system architecture, describing the core components, their interactions, and the data flow during binary rewriting. E9Patch follows a frontend-backend architecture where analysis and transformation are separated, communicating via JSON-RPC.

For details about specific subsystems:
- Frontend analysis and matching: see [E9Tool Frontend](#3)
- Backend transformation mechanics: see [E9Patch Backend](#4)
- Instrumentation code development: see [Instrumentation](#5)

---

## Component Architecture

E9Patch consists of three primary architectural components that operate in sequence:

### E9Tool Frontend

The frontend component (`e9tool`) performs binary analysis and instruction matching. It is responsible for:
- Disassembling the target binary using the Zydis library
- Identifying instructions that match user-specified patterns
- Generating trampoline metadata for matched instructions
- Communicating patch specifications to the backend via JSON-RPC

The frontend is implemented primarily in [src/e9tool/e9tool.cpp]() and [src/e9tool/e9frontend.cpp]().

### E9Patch Backend

The backend component (`e9patch`) applies patches to the binary using sophisticated tactics. It handles:
- Receiving JSON-RPC messages specifying what to patch and how
- Allocating virtual address space for trampolines
- Applying patching tactics (B0, B1, B2, T0, T1, T2, T3)
- Emitting the rewritten binary with embedded loader

The backend is implemented in [src/e9patch/e9patch.cpp]() and [src/e9patch/e9api.cpp]().

### Runtime Loader

The loader is embedded into the patched binary and executes during program initialization. It:
- Maps trampoline code into memory
- Sets up trap handlers (for B0 tactic)
- Initializes instrumentation code
- Transfers control to the original program entry point

The loader source is in `src/e9patch/e9loader.cpp`, which is compiled and embedded as byte arrays into E9Patch.

**Component Diagram with Key Classes**

```mermaid
graph TB
    subgraph "E9Tool Frontend Process"
        E9ToolMain["e9tool main()<br/>(e9tool.cpp:694)"]
        BinaryParse["parseBinary()<br/>(e9frontend.cpp:885)"]
        DisasmEngine["Zydis Disassembler<br/>(ZydisDecoder)"]
        MatchEngine["Match Evaluation<br/>matchEval()"]
        MetaGen["Metadata Generation<br/>(e9metadata.cpp)"]
        MsgSend["JSON-RPC Sender<br/>sendMessageHeader()"]
        
        E9ToolMain --> BinaryParse
        BinaryParse --> DisasmEngine
        E9ToolMain --> MatchEngine
        E9ToolMain --> MetaGen
        MetaGen --> MsgSend
    end
    
    subgraph "E9Patch Backend Process"
        E9PatchMain["e9patch main()<br/>(e9patch.cpp)"]
        JSONParser["parseMessage()<br/>(e9json.cpp)"]
        PatchQueue["PatchQueue<br/>(e9patch.h:524)"]
        TacticsEngine["patch()<br/>(e9tactics.cpp)"]
        Allocator["Allocator<br/>(e9alloc.cpp)"]
        Emitter["emitBinary()<br/>(e9emit.cpp)"]
        
        E9PatchMain --> JSONParser
        JSONParser --> PatchQueue
        PatchQueue --> TacticsEngine
        TacticsEngine --> Allocator
        E9PatchMain --> Emitter
    end
    
    subgraph "Embedded Components"
        LoaderELF["e9loader_elf<br/>(e9loader.cpp)"]
        LoaderPE["e9loader_pe<br/>(e9loader.cpp)"]
        CustomStdlib["stdlib.c<br/>(examples/stdlib.c)"]
    end
    
    MsgSend -->|"JSON-RPC<br/>via pipe"| JSONParser
    Emitter -->|embeds| LoaderELF
    Emitter -->|embeds| LoaderPE
    
    style E9ToolMain fill:#f9f9f9
    style E9PatchMain fill:#f9f9f9
    style LoaderELF fill:#f9f9f9
```

**Sources:** [src/e9tool/e9tool.cpp:694-1600](), [src/e9tool/e9frontend.cpp:885-1600](), [src/e9patch/e9patch.cpp](), [src/e9patch/e9api.cpp](), [src/e9patch/e9patch.h:524]()

---

## JSON-RPC Communication Protocol

E9Tool and E9Patch communicate via JSON-RPC 2.0 messages over a pipe. The protocol defines a strict message ordering that enables the backend to reconstruct the binary's structure without performing its own analysis.

### Message Types and Flow

```mermaid
sequenceDiagram
    participant E9Tool
    participant Pipe
    participant E9Patch
    
    Note over E9Tool,E9Patch: Phase 1: Initialization
    E9Tool->>Pipe: binary message<br/>{filename, mode}
    Pipe->>E9Patch: parseBinary()
    E9Patch-->>Pipe: ACK
    
    E9Tool->>Pipe: options message<br/>{argv[]}
    Pipe->>E9Patch: parseOptions()
    
    E9Tool->>Pipe: reserve messages<br/>{address, length, ...}
    Pipe->>E9Patch: allocate reserved space
    
    Note over E9Tool,E9Patch: Phase 2: Template Definition
    E9Tool->>Pipe: trampoline messages<br/>{name, template[]}
    Pipe->>E9Patch: parseTrampoline()
    Note right of E9Patch: Store in Binary.Ts<br/>TrampolineSet
    
    Note over E9Tool,E9Patch: Phase 3: Instruction Registration
    loop For nearby instructions
        E9Tool->>Pipe: instruction message<br/>{address, length, offset}
        Pipe->>E9Patch: parseInstruction()
        Note right of E9Patch: Create Instr objects<br/>Store in Binary.Is
    end
    
    Note over E9Tool,E9Patch: Phase 4: Patching (REVERSE ORDER)
    loop From highest to lowest address
        E9Tool->>Pipe: patch message<br/>{offset, trampoline, metadata}
        Pipe->>E9Patch: parsePatch()
        Note right of E9Patch: Apply tactics:<br/>T0→B1→B2→T1→T2→T3→B0
    end
    
    Note over E9Tool,E9Patch: Phase 5: Emission
    E9Tool->>Pipe: emit message<br/>{filename, format}
    Pipe->>E9Patch: emitBinary()
    E9Patch-->>E9Tool: Exit with status
```

**Sources:** [src/e9tool/e9frontend.cpp:133-357](), [src/e9patch/e9api.cpp:129-815](), [doc/e9patch-programming-guide.md:129-397]()

### Key Protocol Characteristics

| Aspect | Description |
|--------|-------------|
| **Ordering** | Messages must be sent in reverse address order for patches |
| **Format** | JSON-RPC 2.0 with hexadecimal string extension |
| **Transport** | Unix pipe (stdin of E9Patch process) |
| **Synchronization** | Backend processes messages incrementally |
| **ID Assignment** | Sequential message IDs starting from 0 |

The reverse ordering requirement [src/e9patch/e9api.cpp:59-61]() is critical: patches at higher addresses are applied first, allowing the backend to accurately calculate relative offsets for patches at lower addresses.

**Sources:** [src/e9tool/e9frontend.cpp:133-180](), [src/e9patch/e9api.cpp:56-126]()

---

## Core Data Structures

### Binary Representation

The `Binary` struct [src/e9patch/e9patch.h:524-572]() is the central data structure representing the binary being rewritten:

```mermaid
classDiagram
    class Binary {
        +const char* filename
        +size_t size
        +Mode mode
        +bool pic
        +InstrSet Is
        +TrampolineSet Ts
        +EntrySet Es
        +Allocator allocator
        +PatchQueue Q
        +original.bytes
        +patched.bytes
        +patched.state
    }
    
    class InstrSet {
        +Instr* lb
        +Instr* ub
        +find(offset)
        +lower_bound(offset)
    }
    
    class Instr {
        +offset: size_t
        +addr: intptr_t
        +size: size_t
        +pcrel32_idx: size_t
        +is_patched: bool
        +metadata: Metadata*
        +T: Trampoline*
        +getOrig()
        +getPatch()
        +getState()
    }
    
    class Trampoline {
        +prot: int
        +num_entries: unsigned
        +entries: Entry[]
    }
    
    class Entry {
        +kind: EntryKind
        +length: unsigned
        +bytes: uint8_t*
        +macro: char*
        +label: char*
    }
    
    class Allocator {
        +tree: Tree
        +begin()
        +find(addr)
    }
    
    class Alloc {
        +lb: intptr_t
        +ub: intptr_t
        +I: Instr*
        +T: Trampoline*
        +entry: unsigned
    }
    
    Binary --> InstrSet
    Binary --> Allocator
    InstrSet --> Instr
    Instr --> Trampoline
    Instr --> Metadata
    Trampoline --> Entry
    Allocator --> Alloc
    Alloc --> Instr
    Alloc --> Trampoline
```

**Key Data Structure Relationships:**

- `Binary.Is` (InstrSet): Ordered collection of all instructions [src/e9patch/e9patch.h:559]()
- `Binary.Ts` (TrampolineSet): Map of trampoline names to templates [src/e9patch/e9patch.h:560]()
- `Binary.allocator` (Allocator): Manages virtual address space via interval tree [src/e9patch/e9patch.h:564]()
- `Binary.Q` (PatchQueue): Instructions queued for patching [src/e9patch/e9patch.h:557]()

**Sources:** [src/e9patch/e9patch.h:259-315](), [src/e9patch/e9patch.h:320-331](), [src/e9patch/e9patch.h:217-223](), [src/e9patch/e9patch.h:524-572]()

### Instruction State Machine

Each instruction byte has an associated state [src/e9patch/e9patch.h:47-53]():

```
STATE_UNKNOWN (0x0)
    ↓
STATE_INSTRUCTION (0x1) ← Initial state after disassembly
    ↓
STATE_QUEUED (0x5) ← Queued for patching
    ↓
STATE_PATCHED (0x2) ← Successfully patched
    ↓
STATE_FREE (0x3) ← Made available for reuse
```

The state array `Binary.patched.state` [src/e9patch/e9patch.h:552]() tracks the state of every byte in the binary, enabling the tactics engine to determine what memory is safe to use.

**Sources:** [src/e9patch/e9patch.h:45-53](), [src/e9patch/e9patch.h:550-554]()

---

## Binary Rewriting Workflow

The complete workflow from input binary to patched output follows these phases:

```mermaid
flowchart TD
    Input["Input Binary<br/>(ELF/PE)"]
    
    subgraph "E9Tool: Analysis Phase"
        Parse["parseBinary()<br/>Load & Parse"]
        Disasm["Disassemble<br/>(Zydis)"]
        CFR["Control Flow Recovery<br/>(Optional)"]
        Match["Match Evaluation<br/>matchEval()"]
    end
    
    subgraph "E9Tool: Code Generation"
        GenMeta["Generate Metadata<br/>sendMetadata()"]
        GenTramp["Build Trampolines<br/>sendTrampoline()"]
        SendPatch["Send Patches<br/>sendPatchMessage()"]
    end
    
    subgraph "E9Patch: Transformation"
        RecvMsg["Receive Messages<br/>parseMessage()"]
        QueuePatch["Queue Patches<br/>PatchQueue"]
        ApplyTactic["Apply Tactics<br/>patch()"]
        Allocate["Allocate Memory<br/>allocate()"]
    end
    
    subgraph "E9Patch: Emission"
        BuildMapping["Build Mappings<br/>buildMappings()"]
        OptimizeMapping["Optimize<br/>optimizeMappings()"]
        EmbedLoader["Embed Loader<br/>emitLoader()"]
        EmitBinary["Write Output<br/>emitBinary()"]
    end
    
    Output["Patched Binary"]
    
    Input --> Parse
    Parse --> Disasm
    Disasm --> CFR
    CFR --> Match
    Match --> GenMeta
    GenMeta --> GenTramp
    GenTramp --> SendPatch
    
    SendPatch -->|"JSON-RPC"| RecvMsg
    RecvMsg --> QueuePatch
    QueuePatch --> ApplyTactic
    ApplyTactic --> Allocate
    
    Allocate --> BuildMapping
    BuildMapping --> OptimizeMapping
    OptimizeMapping --> EmbedLoader
    EmbedLoader --> EmitBinary
    
    EmitBinary --> Output
    
    style Input fill:#f9f9f9
    style Output fill:#f9f9f9
```

**Sources:** [src/e9tool/e9tool.cpp:694-1600](), [src/e9patch/e9api.cpp:56-815](), [src/e9patch/e9tactics.cpp:652-900]()

### Patching Tactics Fallback Chain

E9Patch employs a sophisticated fallback mechanism where tactics are tried in order from most efficient to least efficient:

| Tactic | Description | Precondition | Location |
|--------|-------------|--------------|----------|
| **T0** | Batch multiple instructions | Instructions form contiguous group | [e9tactics.cpp:619-651]() |
| **B1** | Direct jump (size ≥ 5 bytes) | `instr.size >= 5` | [e9tactics.cpp:452-464]() |
| **B2** | Punned jump (size < 5 bytes) | `instr.size < 5`, free bytes available | [e9tactics.cpp:469-480]() |
| **T1** | Prefixed punned jump | Can add prefixes | [e9tactics.cpp:497-518]() |
| **T2** | Evict successor instruction | Successor can be evicted | [e9tactics.cpp:523-557]() |
| **T3** | Evict neighbor instruction | Neighbor can be evicted | [e9tactics.cpp:562-613]() |
| **B0** | Trap instruction (SIGILL) | Last resort, requires handler | [e9tactics.cpp:436-447]() |

The tactics engine [src/e9patch/e9tactics.cpp:652-900]() tries each tactic in sequence until one succeeds or all fail.

**Sources:** [src/e9patch/e9tactics.cpp:52-61](), [src/e9patch/e9tactics.cpp:652-900]()

---

## Memory Allocation Architecture

E9Patch uses an interval tree-based allocator [src/e9patch/e9alloc.cpp]() to manage virtual address space for trampolines:

```mermaid
graph TB
    subgraph "Virtual Address Space"
        VA1["Region 1<br/>Trampoline A"]
        VA2["Region 2<br/>Trampoline B"]
        VA3["Region 3<br/>Reserved"]
    end
    
    subgraph "Allocator (e9alloc.cpp)"
        Tree["Interval Tree<br/>Tree.root"]
        Node1["Node<br/>{lb, ub, Alloc*}"]
        Node2["Node<br/>{lb, ub, Alloc*}"]
        Node3["Node<br/>{lb, ub, Alloc*}"]
        
        Tree --> Node1
        Tree --> Node2
        Tree --> Node3
    end
    
    subgraph "Allocation Constraints"
        Bounds["Bounds<br/>{lb, ub}"]
        JumpRange["32-bit Jump Range<br/>±2GB"]
        PICConstraint["PIC Constraints<br/>PC-relative addressing"]
        UserBounds["User Bounds<br/>--mem-lb, --mem-ub"]
        
        Bounds --> JumpRange
        Bounds --> PICConstraint
        Bounds --> UserBounds
    end
    
    subgraph "Physical Layout (e9mapping.cpp)"
        Mapping1["Mapping<br/>{base, size, offset}"]
        Mapping2["Mapping<br/>{base, size, offset}"]
        PhysPage["Physical Pages<br/>in Output File"]
        
        Mapping1 --> PhysPage
        Mapping2 --> PhysPage
    end
    
    VA1 -.maps to.-> Node1
    VA2 -.maps to.-> Node2
    VA3 -.maps to.-> Node3
    
    Node1 --> Bounds
    
    Node1 -.physical.-> Mapping1
    Node2 -.physical.-> Mapping2
```

**Allocation Process:**

1. **Calculate Bounds** [src/e9patch/e9tactics.cpp:182-269](): Determine valid address range based on:
   - Jump instruction offset constraints (32-bit relative)
   - Position-independent code (PIC) requirements
   - User-specified bounds (`option_mem_lb`, `option_mem_ub`)

2. **Search Interval Tree** [src/e9patch/e9alloc.cpp](): Find free address space within bounds

3. **Allocate & Insert** [src/e9patch/e9alloc.cpp:allocate()](): Create `Alloc` object and insert into tree

4. **Build Physical Mappings** [src/e9patch/e9mapping.cpp:292-318](): Group virtual allocations into physical pages

5. **Optimize Mappings** [src/e9patch/e9mapping.cpp:600-800](): Merge compatible mappings to reduce file size

**Sources:** [src/e9patch/e9alloc.cpp](), [src/e9patch/e9tactics.cpp:182-269](), [src/e9patch/e9mapping.cpp:292-318]()

---

## Integration Methods

E9Patch provides three primary integration methods, each with different trade-offs:

### 1. Call Trampolines (High-Level)

Users write instrumentation in C/C++, compile with `e9compile.sh`, and specify via command line:

```bash
./e9tool -M 'asm=/j.*/' -P 'entry()@counter' xterm
```

Implementation: [src/e9tool/e9tool.cpp:824-850](), [examples/]()

### 2. JSON-RPC Interface (Low-Level)

Direct JSON-RPC communication with E9Patch backend for maximum control:

- **Message Construction**: [src/e9tool/e9frontend.cpp:133-357]()
- **Message Parsing**: [src/e9patch/e9json.cpp]()
- **Protocol Spec**: [doc/e9patch-programming-guide.md:129-397]()

### 3. Plugin API (Extension)

Implement custom matching/code generation logic as shared libraries:

- **Plugin Loading**: [src/e9tool/e9tool.cpp:166-222]()
- **Plugin Context**: [src/e9tool/e9plugin.h]()
- **Lifecycle Hooks**: `e9_plugin_init()`, `e9_plugin_match()`, `e9_plugin_code()`, etc.

For detailed information on each method, see [Integration Methods](#2.3).

**Sources:** [src/e9tool/e9tool.cpp:166-222](), [doc/e9patch-programming-guide.md:12-127]()

---

## Process Lifecycle

The complete E9Patch process lifecycle:

```mermaid
stateDiagram-v2
    [*] --> E9ToolStart: User invokes e9tool
    
    E9ToolStart --> ParseArgs: Parse command line
    ParseArgs --> LoadPlugins: Load plugins
    LoadPlugins --> SpawnBackend: Fork e9patch
    
    SpawnBackend --> SendBinary: Send binary message
    SendBinary --> SendOptions: Send options
    SendOptions --> SendReserve: Send reserves
    SendReserve --> SendTrampoline: Send trampolines
    
    SendTrampoline --> DisassembleLoop: Disassemble binary
    DisassembleLoop --> MatchLoop: Match instructions
    MatchLoop --> SendInstr: Send instruction msgs
    SendInstr --> SendPatch: Send patch msgs
    
    state SendPatch {
        [*] --> HighestAddr
        HighestAddr --> NextAddr: Descending order
        NextAddr --> LowestAddr
        LowestAddr --> [*]
    }
    
    SendPatch --> SendEmit: Send emit message
    SendEmit --> WaitBackend: Wait for backend
    
    state "E9Patch Backend" as Backend {
        [*] --> ParseMsg: Parse message
        ParseMsg --> QueueOrApply: Queue or apply?
        QueueOrApply --> ApplyTactics: Apply
        ApplyTactics --> BuildLoader: Build loader
        BuildLoader --> EmitFile: Emit binary
        EmitFile --> [*]
    }
    
    WaitBackend --> Backend
    Backend --> [*]
```

**Sources:** [src/e9tool/e9tool.cpp:694-1600](), [src/e9patch/e9patch.cpp]()

---

