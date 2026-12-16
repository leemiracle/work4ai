<!-- source: DeepWiki mcp.deepwiki.com · repo mandiant/flare-emu · page 3 Analysis Framework Integration · fetched 2026-11-16 -->

# Analysis Framework Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [flare_emu_ida.py](flare_emu_ida.py)
- [flare_emu_radare.py](flare_emu_radare.py)
- [flare_emu_rizin.py](flare_emu_rizin.py)

</details>



## Purpose and Scope

The Analysis Framework Integration system provides a unified interface for flare-emu to work with different reverse engineering frameworks. This abstraction layer allows the same emulation code to operate across IDA Pro, Radare2, and Rizin without requiring framework-specific modifications.

For information about the core emulation APIs that use these framework integrations, see [Emulation APIs](#2.3). For details about individual framework implementations, see [IDA Pro Integration](#3.1), [Radare2 Integration](#3.2), and [Rizin Integration](#3.3).

## Architecture Overview

The integration system uses the adapter pattern through the `AnalysisHelper` abstract base class, with concrete implementations for each supported framework.

**Framework Integration Architecture**
```mermaid
graph TB
    subgraph "Core Framework"
        EH["EmuHelper"]
        AH["AnalysisHelper<br/>(Abstract Base)"]
    end
    
    subgraph "Framework Adapters"
        IDA["IdaProAnalysisHelper"]
        R2["Radare2AnalysisHelper"]
        RZ["RizinAnalysisHelper"]
    end
    
    subgraph "External Frameworks"
        IDAPRO["IDA Pro APIs<br/>(idaapi, idc, idautils)"]
        RADARE["Radare2<br/>(r2pipe)"]
        RIZIN["Rizin<br/>(rzpipe)"]
    end
    
    subgraph "Helper Classes"
        R2BB["BasicBlock<br/>(Radare2)"]
        RZBB["BasicBlock<br/>(Rizin)"]
    end
    
    EH --> AH
    AH <|-- IDA
    AH <|-- R2
    AH <|-- RZ
    
    IDA --> IDAPRO
    R2 --> RADARE
    RZ --> RIZIN
    
    R2 --> R2BB
    RZ --> RZBB
```

Sources: [flare_emu_ida.py:10-33](), [flare_emu_radare.py:30-41](), [flare_emu_rizin.py:39-51]()

## Common Interface Methods

All framework adapters implement a standardized set of methods that provide essential reverse engineering functionality:

| Method Category | Key Methods | Purpose |
|-----------------|-------------|---------|
| Function Analysis | `getFuncStart`, `getFuncEnd`, `getFuncName` | Function boundary and naming |
| Instruction Analysis | `getMnem`, `getOperand`, `getOpndType`, `getOpndValue` | Instruction parsing |
| Memory Layout | `getBytes`, `getSegmentName`, `getSectionName` | Memory structure access |
| Control Flow | `getFlowChart`, `getXrefsTo` | Program flow analysis |
| Metadata | `setName`, `setComment`, `normalizeFuncName` | Analysis annotation |

**Method Interface Mapping**
```mermaid
flowchart LR
    subgraph "Common Interface"
        FUNC["Function Methods<br/>getFuncStart()<br/>getFuncEnd()<br/>getFuncName()"]
        INSN["Instruction Methods<br/>getMnem()<br/>getOperand()<br/>getOpndType()"]
        MEM["Memory Methods<br/>getBytes()<br/>getSegmentName()<br/>getSectionName()"]
        FLOW["Control Flow<br/>getFlowChart()<br/>getXrefsTo()"]
    end
    
    subgraph "IDA Implementation"
        IDA_FUNC["idc.get_func_attr()<br/>idc.get_func_name()"]
        IDA_INSN["idc.print_insn_mnem()<br/>idc.print_operand()"]
        IDA_MEM["idc.get_bytes()<br/>idc.get_segm_name()"]
        IDA_FLOW["idaapi.FlowChart()<br/>idautils.XrefsTo()"]
    end
    
    subgraph "R2/Rizin Implementation"
        R2_FUNC["r.cmdj('afij')<br/>cached function info"]
        R2_INSN["cached opcodes<br/>instruction parsing"]
        R2_MEM["r.cmd('p8')<br/>segment cache"]
        R2_FLOW["r.cmdj('afbj')<br/>r.cmdj('axtj')"]
    end
    
    FUNC --> IDA_FUNC
    FUNC --> R2_FUNC
    INSN --> IDA_INSN
    INSN --> R2_INSN
    MEM --> IDA_MEM
    MEM --> R2_MEM
    FLOW --> IDA_FLOW
    FLOW --> R2_FLOW
```

Sources: [flare_emu_ida.py:34-215](), [flare_emu_radare.py:204-555](), [flare_emu_rizin.py:197-599]()

## Framework Initialization

Each framework adapter follows a specific initialization pattern that sets up the connection and performs initial analysis:

**Initialization Flow**
```mermaid
sequenceDiagram
    participant User
    participant EmuHelper
    participant AnalysisHelper
    participant Framework
    
    User->>EmuHelper: Create with framework choice
    EmuHelper->>AnalysisHelper: Instantiate specific helper
    AnalysisHelper->>Framework: Connect via API/pipe
    Framework->>AnalysisHelper: Return binary info
    AnalysisHelper->>AnalysisHelper: Set arch, bitness, filetype
    AnalysisHelper->>Framework: Run initial analysis
    AnalysisHelper->>AnalysisHelper: Initialize cache structures
    AnalysisHelper->>EmuHelper: Ready for emulation
```

| Framework | Connection Method | Initial Analysis | Caching Strategy |
|-----------|------------------|------------------|------------------|
| IDA Pro | Direct API calls | Uses existing analysis | Minimal caching |
| Radare2 | `r2pipe.open()` | `r.cmd("aaa")` | Extensive function/instruction cache |
| Rizin | `rzpipe.open()` | `r.cmd("aaa")` | Similar to Radare2 with updated commands |

Sources: [flare_emu_ida.py:11-33](), [flare_emu_radare.py:31-79](), [flare_emu_rizin.py:41-69]()

## Caching Architecture

Radare2 and Rizin implementations use sophisticated caching systems to minimize pipe overhead, while IDA Pro relies on direct API access:

**Radare2/Rizin Cache Structure**
```mermaid
graph TB
    subgraph "Cache Categories"
        SYM["Symbol Cache<br/>cache['fn']['symbols']<br/>cache['fn']['imports']<br/>cache['fn']['all']"]
        SEG["Segment Cache<br/>cache['segments']<br/>cache['sections']"]
        FUNC["Function Cache<br/>cache['afi'] - function info<br/>cache['afb'] - basic blocks<br/>cache['funcs'] - tracked functions"]
        INSN["Instruction Cache<br/>cache['pd'] - instructions<br/>cache['ao'] - opcodes"]
    end
    
    subgraph "Cache Operations"
        CLEAR["clearCache()<br/>Initialize/reset cache"]
        DEMAND["On-demand Caching<br/>_cacheFunc()<br/>_getFuncInfo()"]
        FILTER["Cache Filtering<br/>Symbol lookup<br/>Address resolution"]
    end
    
    SYM --> FILTER
    SEG --> FILTER
    FUNC --> DEMAND
    INSN --> DEMAND
    CLEAR --> SYM
    CLEAR --> SEG
    CLEAR --> FUNC
    CLEAR --> INSN
```

Sources: [flare_emu_radare.py:173-202](), [flare_emu_radare.py:128-137](), [flare_emu_rizin.py:168-195]()

## Framework-Specific Features

### Name Normalization

Each framework handles function and symbol names differently, requiring normalization:

| Framework | Prefixes Removed | Pattern |
|-----------|------------------|---------|
| IDA Pro | `_[\d]+$` suffix | Simple regex-based |
| Radare2 | `sym.`, `imp.`, `func.`, `fcn.`, `sub.` | Multiple prefix types |
| Rizin | `sym.`, `imp.`, `func.`, `fcn.`, `sub.` | Same as Radare2 |

### Basic Block Representation

Radare2 and Rizin provide custom `BasicBlock` classes to standardize control flow analysis:

```python
# Common BasicBlock interface
class BasicBlock:
    def __init__(self, flowchart, id, addr, size, jump, fail):
        self.start_ea = addr
        self.size = size
        self.end_ea = addr + size
        self.successors = [fail, jump]
```

Sources: [flare_emu_ida.py:211-214](), [flare_emu_radare.py:534-555](), [flare_emu_rizin.py:578-598](), [flare_emu_radare.py:10-28](), [flare_emu_rizin.py:12-36]()

## Integration Patterns

The framework integration enables consistent emulation across different analysis environments through standardized interfaces that abstract framework-specific implementation details while providing optimized access patterns for each platform.

Sources: [flare_emu_ida.py:1-215](), [flare_emu_radare.py:1-555](), [flare_emu_rizin.py:1-599]()

---

