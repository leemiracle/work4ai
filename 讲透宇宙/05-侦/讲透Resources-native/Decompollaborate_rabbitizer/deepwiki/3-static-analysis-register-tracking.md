<!-- source: DeepWiki mcp.deepwiki.com · repo Decompollaborate/rabbitizer · page 3 Static Analysis: Register Tracking · fetched 2026-11-16 -->

# Static Analysis: Register Tracking

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [include/analysis/RabbitizerLoPairingInfo.h](include/analysis/RabbitizerLoPairingInfo.h)
- [include/analysis/RabbitizerRegistersTracker.h](include/analysis/RabbitizerRegistersTracker.h)
- [include/analysis/RabbitizerTrackedRegisterState.h](include/analysis/RabbitizerTrackedRegisterState.h)
- [rabbitizer/LoPairingInfo.pyi](rabbitizer/LoPairingInfo.pyi)
- [rabbitizer/RegistersTracker.pyi](rabbitizer/RegistersTracker.pyi)
- [src/analysis/RabbitizerLoPairingInfo.c](src/analysis/RabbitizerLoPairingInfo.c)
- [src/analysis/RabbitizerRegistersTracker.c](src/analysis/RabbitizerRegistersTracker.c)
- [src/analysis/RabbitizerTrackedRegisterState.c](src/analysis/RabbitizerTrackedRegisterState.c)

</details>



The static analysis subsystem in `rabbitizer` provides a lightweight data-flow analysis framework designed to track MIPS General Purpose Registers (GPRs) across an instruction stream. This system is primarily used to resolve `%hi`/`%lo` relocation pairings, track `$gp` relative loads, and analyze jump-register (`jr`) targets for control-flow recovery.

### Analysis Architecture Overview

The analysis is centered around the `RabbitizerRegistersTracker` struct, which maintains an array of 32 `RabbitizerTrackedRegisterState` objects. As the user iterates through instructions, they feed them into the tracker to update the internal state of the virtual registers.

#### System Relationship Diagram
This diagram illustrates how the core analysis entities relate to the instruction decoding process.

**Entity Mapping: Analysis to Code Space**
```mermaid
graph TD
    subgraph "Core Analysis Entities"
        RT["RabbitizerRegistersTracker"]
        TRS["RabbitizerTrackedRegisterState"]
        LPI["RabbitizerLoPairingInfo"]
        JRD["RabbitizerJrRegData"]
    end

    subgraph "Instruction Space"
        RI["RabbitizerInstruction"]
        RD["RabbitizerInstrDescriptor"]
    end

    RI -->|"Analyzed by"| RT
    RT -->|"Contains 32x"| TRS
    RT -->|"Produces"| LPI
    RT -->|"Produces"| JRD
    RI -->|"Uses"| RD
    RD -->|"Flags (isFloat, modifiesRt)"| RT
```
**Sources:** [include/analysis/RabbitizerRegistersTracker.h:18-23](), [include/analysis/RabbitizerTrackedRegisterState.h:19-38](), [src/analysis/RabbitizerRegistersTracker.c:120-132]()

---

### RegistersTracker: Data-Flow Analysis

The `RabbitizerRegistersTracker` is the primary interface for performing data-flow analysis. It simulates the effect of instructions on the register file, specifically focusing on operations that affect address calculation and constant loading.

Key responsibilities include:
- **Register Propagation**: Tracking `move` operations between registers via `RabbitizerRegistersTracker_moveRegisters`.
- **Function Call Invalidation**: Automatically clearing caller-saved registers (clobbered registers) after a function call is detected using `RabbitizerRegistersTracker_unsetRegistersAfterFuncCall`.
- **Relocation Pairing**: Managing the state machine for `LUI` (High) and `ADDIU`/`LW`/`SW` (Low) pairings to reconstruct full 32-bit addresses.

For details, see [RegistersTracker: Data-Flow Analysis](#3.1).

**Sources:** [src/analysis/RabbitizerRegistersTracker.c:30-91](), [src/analysis/RabbitizerRegistersTracker.c:150-166](), [include/analysis/RabbitizerRegistersTracker.h:49-63]()

---

### Tracked States and Metadata

The analysis relies on granular state tracking for every register. This is not a full CPU emulator; rather, it is a specialized tracker for metadata required for disassembly and decompilation.

#### Data Structures

| Struct | Purpose |
| :--- | :--- |
| `RabbitizerTrackedRegisterState` | Stores the current "knowledge" of a register: its constant value, whether it holds a `%hi` part, if it's been dereferenced, and its origin offset. |
| `RabbitizerLoPairingInfo` | A transient struct returned when processing `%lo` instructions, containing information needed to link the instruction back to its `%hi` partner. |
| `RabbitizerJrRegData` | Contains resolved address and offset information specifically for `jr` (Jump Register) instructions. |

#### State Transition Diagram
The following diagram shows how a register's state (represented by `RabbitizerTrackedRegisterState`) evolves as instructions are processed.

**State Evolution: Natural Language to Code Entity**
```mermaid
stateDiagram-v2
    [*] --> "RabbitizerTrackedRegisterState_init"
    "RabbitizerTrackedRegisterState_init" --> Empty: "Clear State"
    
    Empty --> LuiSet: "RabbitizerRegistersTracker_processLui"
    LuiSet --> LoPaired: "RabbitizerRegistersTracker_processLo"
    
    Empty --> GpSet: "RabbitizerRegistersTracker_processGpLoad"
    
    LuiSet --> Empty: "RabbitizerRegistersTracker_overwriteRegisters"
    LoPaired --> Dereferenced: "RabbitizerTrackedRegisterState_deref"
    
    state LuiSet {
        direction LR
        "hasLuiValue = true"
    }
    state GpSet {
        direction LR
        "hasGpGot = true"
    }
    state LoPaired {
        direction LR
        "hasLoValue = true"
    }
```
For details, see [TrackedRegisterState, LoPairingInfo, and JrRegData](#3.2).

**Sources:** [src/analysis/RabbitizerTrackedRegisterState.c:11-30](), [include/analysis/RabbitizerLoPairingInfo.h:17-23](), [include/analysis/RabbitizerTrackedRegisterState.h:19-38](), [src/analysis/RabbitizerRegistersTracker.c:93-148]()

---

### Integration with Bindings

The static analysis API is fully exposed to high-level languages, allowing scripts to perform complex MIPS analysis without manual bit manipulation.

- **Python**: Accessible via `rabbitizer.RegistersTracker`. Methods return Pythonic types like `Optional[int]` or helper objects like `LoPairingInfo`.
- **C++**: Provided via the `rabbitizer::RegistersTracker` class.
- **Rust**: Provided via the `RegistersTracker` struct in the crate.

**Sources:** [rabbitizer/RegistersTracker.pyi:13-33](), [rabbitizer/LoPairingInfo.pyi:9-16]()

---

