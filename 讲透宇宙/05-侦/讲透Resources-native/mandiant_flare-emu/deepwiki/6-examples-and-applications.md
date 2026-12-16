<!-- source: DeepWiki mcp.deepwiki.com · repo mandiant/flare-emu · page 6 Examples and Applications · fetched 2026-11-16 -->

# Examples and Applications

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [rename_dynamic_imports.py](rename_dynamic_imports.py)

</details>



This document provides practical examples and real-world applications of flare-emu, demonstrating common usage patterns and implementation strategies across different reverse engineering scenarios. The examples showcase how to leverage flare-emu's APIs for automated analysis tasks, with working code patterns that can be adapted for various malware analysis workflows.

For detailed implementation of a specific dynamic import analysis script, see [Dynamic Import Renaming](#6.1).

## Application Categories

flare-emu supports several major categories of automated analysis applications:

| Category | Primary APIs | Common Use Cases |
|----------|-------------|------------------|
| String Decryption | `iterate`, `emulateRange` | Bulk decryption of encrypted strings |
| Dynamic Analysis | `emulateFrom`, `iterateAllPaths` | Code coverage and path exploration |
| API Resolution | `emulateRange` with hooks | Dynamic import resolution and naming |
| Shellcode Analysis | `emulateBytes` | Standalone code emulation |
| Code Discovery | `emulateFrom` with `strict=False` | Anti-disassembly bypass |

Sources: [README.md:31-62](), [README.md:131-171]()

## String Decryption Analysis Pattern

The most common application pattern involves automated string decryption across multiple call sites. This pattern demonstrates the core `iterate` and `emulateRange` API usage.

### Analysis Flow Diagram

```mermaid
flowchart TD
    START["Analysis Start"] --> IDENTIFY["Identify decryptString function"]
    IDENTIFY --> SETUP["Create EmuHelper instance"]
    SETUP --> ITERATE["eh.iterate(target, callback)"]
    
    ITERATE --> CALLBACK["iterateCallback execution"]
    CALLBACK --> DECRYPT["decrypt() function call"]
    DECRYPT --> EMULATE["myEH.emulateRange()"]
    EMULATE --> EXTRACT["myEH.getEmuString()"]
    EXTRACT --> COMMENT["eh.analysisHelper.setComment()"]
    
    COMMENT --> NEXT{"More xrefs?"}
    NEXT -->|Yes| CALLBACK
    NEXT -->|No| END["Analysis Complete"]
    
    subgraph "Function Prototypes"
        PROTO1["iterateCallback(eh, address, argv, userData)"]
        PROTO2["decrypt(argv) -> string"]
    end
```

### Implementation Structure

The string decryption pattern follows a consistent structure across analysis frameworks:

```mermaid
graph TB
    subgraph "Main Analysis Loop"
        EH1["eh = flare_emu.EmuHelper()"]
        ITER["eh.iterate(target_addr, iterateCallback)"]
    end
    
    subgraph "Callback Processing"
        CB["iterateCallback(eh, address, argv, userData)"]
        DEC["decrypt(argv)"]
        CMT["eh.analysisHelper.setComment()"]
    end
    
    subgraph "Emulation Execution"
        EH2["myEH = flare_emu.EmuHelper()"]
        EMU["myEH.emulateRange(addr, registers={})"]
        STR["myEH.getEmuString(ptr)"]
    end
    
    EH1 --> ITER
    ITER --> CB
    CB --> DEC
    DEC --> EH2
    EH2 --> EMU
    EMU --> STR
    STR --> CMT
    CMT --> CB
```

Sources: [README.md:37-61](), [README.md:77-103](), [README.md:108-127]()

## Cross-Framework Implementation Patterns

flare-emu provides consistent APIs across IDA Pro, Radare2, and Rizin, with framework-specific initialization patterns:

### Framework Initialization Patterns

| Framework | Initialization Pattern | Key Differences |
|-----------|----------------------|-----------------|
| IDA Pro | `flare_emu.EmuHelper()` | Direct instantiation, uses active IDB |
| Radare2 | `flare_emu.EmuHelper(samplePath=sys.argv[1])` | Requires sample path, uses r2pipe |
| Rizin | `flare_emu.EmuHelper(samplePath=sys.argv[1], isRizin=True)` | Requires sample path and rizin flag |

### Argument Passing Conventions

```mermaid
graph LR
    subgraph "x86_64 Architecture"
        REG["registers={'arg1': val1, 'arg2': val2}"]
    end
    
    subgraph "x86 Architecture"
        STACK["stack=[0, val1, val2, val3]"]
        NOTE["First element is return address"]
    end
    
    subgraph "emulateRange API"
        API["emulateRange(addr, registers=REG)"]
        API2["emulateRange(addr, stack=STACK)"]
    end
    
    REG --> API
    STACK --> API2
```

Sources: [README.md:61](), [README.md:77-89](), [README.md:112-127]()

## Advanced Hook Integration Patterns

Complex analysis scenarios require sophisticated hook implementations for tracking state and intercepting function calls.

### Hook Architecture

```mermaid
graph TB
    subgraph "Hook Types"
        IH["instructionHook(uc, address, size, userData)"]
        CH["callHook(address, argv, funcName, userData)"]
        MH["memAccessHook(uc, accessType, addr, size, value, userData)"]
    end
    
    subgraph "State Management"
        UD["userData dictionary"]
        EH["userData['EmuHelper']"]
        STATE["userData['custom_state']"]
    end
    
    subgraph "Emulation Control"
        SKIP["eh.skipInstruction(userData)"]
        STOP["eh.stopEmulation(userData)"]
        PC["eh.changeProgramCounter(userData, newAddr)"]
    end
    
    IH --> UD
    CH --> UD
    MH --> UD
    
    UD --> EH
    UD --> STATE
    
    IH --> SKIP
    CH --> STOP
    IH --> PC
```

### Dynamic Import Analysis Hook Pattern

The `rename_dynamic_imports.py` script demonstrates advanced hook usage for tracking `GetProcAddress` calls and naming global variables:

```mermaid
sequenceDiagram
    participant E as "Emulation Engine"
    participant CH as "callHook"
    participant IH as "instructionHook" 
    participant UD as "userData"
    participant IDA as "IDA Pro APIs"
    
    E->>CH: GetProcAddress call detected
    CH->>E: Extract import name from argv[1]
    CH->>UD: Store import name in userData["imp"]
    CH->>E: Set return value to 1
    
    E->>IH: Process subsequent mov instruction
    IH->>E: Check if mov targets dword_ variable
    IH->>UD: Retrieve stored import name
    IH->>IDA: Rename variable using makeName()
    IH->>UD: Clear userData["imp"]
```

Sources: [rename_dynamic_imports.py:36-64]()

## Common API Usage Patterns

### Range-Based Emulation Pattern

```mermaid
graph TD
    subgraph "emulateRange Pattern"
        START["Function entry point"]
        SETUP["Configure registers/stack"]
        EMULATE["Execute function"]
        EXTRACT["Extract results"]
    end
    
    subgraph "Configuration Options"
        REGS["registers={'arg1': value}"]
        STACK["stack=[ret_addr, arg1, arg2]"]
        HOOKS["instructionHook, callHook"]
        OPTS["skipCalls=True, hookApis=True"]
    end
    
    START --> SETUP
    SETUP --> EMULATE
    EMULATE --> EXTRACT
    
    REGS --> SETUP
    STACK --> SETUP
    HOOKS --> EMULATE
    OPTS --> EMULATE
```

### Iterative Analysis Pattern

```mermaid
graph TD
    subgraph "iterate/iterateAllPaths Pattern"
        TARGET["Target function/address"]
        XREFS["Collect cross-references"]
        EMULATE["Emulate to each target"]
        CALLBACK["Execute targetCallback"]
    end
    
    subgraph "Callback Processing"
        ARGS["Extract function arguments"]
        PROCESS["Process/analyze arguments"]
        RESULT["Store/comment results"]
    end
    
    TARGET --> XREFS
    XREFS --> EMULATE
    EMULATE --> CALLBACK
    CALLBACK --> ARGS
    ARGS --> PROCESS
    PROCESS --> RESULT
```

Sources: [README.md:131-170](), [README.md:37-61]()

## Memory and Data Extraction Utilities

flare-emu provides comprehensive utilities for extracting data from emulated memory:

| Utility Function | Purpose | Return Type |
|------------------|---------|-------------|
| `getEmuString(address)` | Extract null-terminated string | string |
| `getEmuWideString(address)` | Extract wide character string | string |
| `getEmuBytes(address, length)` | Extract raw bytes | bytes |
| `getEmuPtr(address)` | Extract pointer value | integer |
| `writeEmuPtr(address, value)` | Write pointer value | None |
| `allocEmuMem(size, addr=None)` | Allocate emulation memory | address |

### Memory Management Pattern

```mermaid
graph LR
    subgraph "Memory Operations"
        ALLOC["allocEmuMem(size)"]
        WRITE["writeEmuPtr(addr, value)"]
        READ["getEmuString(addr)"]
        CHECK["isValidEmuPtr(addr)"]
    end
    
    subgraph "Data Extraction"
        STR["String data"]
        WIDE["Wide string data"]
        RAW["Raw bytes"]
        PTR["Pointer values"]
    end
    
    ALLOC --> WRITE
    WRITE --> READ
    READ --> STR
    READ --> WIDE
    READ --> RAW
    READ --> PTR
    CHECK --> READ
```

Sources: [README.md:173-208]()

---

