<!-- source: DeepWiki mcp.deepwiki.com · repo bitdefender/bddisasm · extra page Memory Management · fetched 2026-11-16 -->

# Memory Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [bddisasm/bdx86_formatter.c](bddisasm/bdx86_formatter.c)
- [bddisasm_test/x86/apx/apx1_64.result](bddisasm_test/x86/apx/apx1_64.result)
- [bddisasm_test/x86/apx/apx3_64.result](bddisasm_test/x86/apx/apx3_64.result)
- [bddisasm_test/x86/apx/apx3_64.test](bddisasm_test/x86/apx/apx3_64.test)
- [bdshemu/bdshemu.c](bdshemu/bdshemu.c)
- [bdshemu/bdshemu_x86.c](bdshemu/bdshemu_x86.c)
- [bdshemu/include/bdshemu_common.h](bdshemu/include/bdshemu_common.h)
- [inc/bdshemu.h](inc/bdshemu.h)
- [inc/bdx86_registers.h](inc/bdx86_registers.h)

</details>



This document covers the memory management system within the bdshemu library, which handles memory access and validation during shellcode emulation. The system manages three distinct memory regions and provides controlled access to each through a unified interface.

For information about the core emulation engine that uses this memory system, see [2.2.1](#2.2.1). For details about the broader shellcode emulation context, see [2.2](#2.2).

## Memory Architecture Overview

The bdshemu memory management system operates on three primary memory regions, each with distinct access patterns and security considerations:

```mermaid
graph TB
    subgraph "SHEMU_CONTEXT Memory Layout"
        shellcode["Shellcode Memory<br/>Base: ShellcodeBase<br/>Size: ShellcodeSize"]
        stack["Stack Memory<br/>Base: StackBase<br/>Size: StackSize"]
        external["External Memory<br/>Accessed via callbacks"]
        
        subgraph "Internal Tracking"
            icache["Instruction Cache<br/>SHEMU_ICACHE<br/>Size: 256 bytes"]
            intbuf["Internal Buffer<br/>Bitmap tracking"]
        end
    end
    
    subgraph "Access Functions"
        memload["ShemuMemLoad"]
        memstore["ShemuMemStore"]
        memfetch["ShemuMemFetch"]
    end
    
    shellcode --> memload
    stack --> memload
    external --> memload
    
    shellcode --> memstore
    stack --> memstore
    external --> memstore
    
    shellcode --> memfetch
    icache --> memfetch
```

**Memory Region Validation Functions**

```mermaid
graph LR
    gla["Linear Address<br/>(GLA)"] --> validate{"Memory Region<br/>Validation"}
    
    validate -->|"ShemuIsShellcodePtr"| shellcode_region["Shellcode Region<br/>ShellcodeBase to<br/>ShellcodeBase + ShellcodeSize"]
    validate -->|"ShemuIsStackPtr"| stack_region["Stack Region<br/>StackBase to<br/>StackBase + StackSize"]
    validate -->|"ShemuIsIcachePtr"| icache_region["Instruction Cache<br/>Icache.Address to<br/>Icache.Address + Icache.Size"]
    
    shellcode_region --> direct_access["Direct Memory Access"]
    stack_region --> direct_access
    icache_region --> cached_access["Cached Access"]
    
    validate -->|"External"| callback["AccessMemory<br/>Callback"]
```

Sources: [bdshemu/bdshemu.c:194-240](), [inc/bdshemu.h:121-244]()

## Memory Region Types

### Shellcode Memory Region

The shellcode memory contains the code being emulated and supports both direct and mapped access modes:

| Property | Description |
|----------|-------------|
| Base Address | `Context->ShellcodeBase` |
| Buffer | `Context->Shellcode` |
| Size | `Context->ShellcodeSize` |
| Access Mode | Direct copy or mapped via `AccessShellcode` callback |

**Direct vs. Mapped Access**

```mermaid
graph TD
    access_req["Memory Access Request"] --> mode_check{"SHEMU_OPT_DIRECT_MAPPED_SHELL?"}
    
    mode_check -->|"No"| direct["Direct Buffer Access<br/>Context->Shellcode"]
    mode_check -->|"Yes"| mapped["Mapped Access<br/>AccessShellcode callback"]
    
    direct --> copy_op["ShemuCopyMem<br/>Direct memory copy"]
    mapped --> callback_op["Callback with GLA<br/>and size parameters"]
    
    copy_op --> icache_check{"Self-write detection<br/>ShemuIsIcachePtr"}
    callback_op --> icache_check
    
    icache_check -->|"Modified"| flush["ShemuFlushIcache<br/>Invalidate cache"]
    icache_check -->|"Not modified"| complete["Access complete"]
    flush --> complete
```

Sources: [bdshemu/bdshemu.c:266-396](), [inc/bdshemu.h:432-441]()

### Stack Memory Region  

The stack memory provides emulated stack functionality with automatic bounds checking:

| Property | Description |
|----------|-------------|
| Base Address | `Context->StackBase` |
| Buffer | `Context->Stack` |
| Size | `Context->StackSize` |
| Special Handling | Automatic adjustment for PUSH operations |

**Stack Access Pattern**

```mermaid
graph LR
    stack_access["Stack Memory Access"] --> push_check{"PUSH Operation?<br/>Operand->Info.Memory.IsStack"}
    
    push_check -->|"Yes, Write"| adjust_addr["Adjust GLA<br/>gla -= Operand->Size"]
    push_check -->|"No"| direct_addr["Use GLA directly"]
    
    adjust_addr --> bounds_check["Stack bounds validation<br/>ShemuIsStackPtr"]
    direct_addr --> bounds_check
    
    bounds_check -->|"Valid"| stack_copy["ShemuCopyMem<br/>Stack buffer access"]
    bounds_check -->|"Invalid"| abort["SHEMU_ABORT_GLA_OUTSIDE"]
```

Sources: [bdshemu/bdshemu.c:284-287,397-400](), [bdshemu/bdshemu_x86.c:916-924]()

### External Memory Access

External memory requests are handled through callback mechanisms with configurable access limits:

**External Access Flow**

```mermaid
graph TD
    ext_req["External Memory Request"] --> threshold_check{"ExtMemAccess ><br/>MemThreshold?"}
    
    threshold_check -->|"Exceeded"| special_check["Check Special Cases<br/>TEB.Self access"]
    threshold_check -->|"Within limit"| callback_check{"AccessMemory<br/>callback available?"}
    
    special_check -->|"TEB.Self"| teb_handle["Return TibBase<br/>to register"]
    special_check -->|"Other"| abort_gla["SHEMU_ABORT_GLA_OUTSIDE"]
    
    callback_check -->|"Yes"| invoke_callback["Context->AccessMemory<br/>(Context, Gla, Size, Value, Store)"]
    callback_check -->|"No"| abort_gla
    
    invoke_callback -->|"Success"| increment["Increment ExtMemAccess<br/>Return SHEMU_SUCCESS"]
    invoke_callback -->|"Failure"| abort_gla
    
    teb_handle --> success_ret["Return SHEMU_SUCCESS"]
    increment --> success_ret
```

Sources: [bdshemu/bdshemu.c:288-345,401-429](), [inc/bdshemu.h:32-39]()

## Instruction Cache System

The instruction cache (`SHEMU_ICACHE`) optimizes instruction fetching for direct-mapped shellcode:

### Cache Structure

| Field | Type | Description |
|-------|------|-------------|
| `Icache` | `ND_UINT8[256]` | Cached instruction bytes |
| `Address` | `ND_UINT64` | First cached address |
| `Size` | `ND_UINT64` | Valid bytes in cache |

**Instruction Fetch Process**

```mermaid
graph TD
    fetch_req["ShemuMemFetch Request"] --> shellcode_check{"Address in<br/>shellcode region?"}
    
    shellcode_check -->|"No"| abort_rip["SHEMU_ABORT_RIP_OUTSIDE"]
    shellcode_check -->|"Yes"| direct_mode{"Direct mapped<br/>shellcode?"}
    
    direct_mode -->|"No"| direct_copy["Direct buffer copy<br/>from Context->Shellcode"]
    direct_mode -->|"Yes"| cache_check{"Address range<br/>in Icache?"}
    
    cache_check -->|"Yes"| cache_hit["Copy from Icache<br/>at offset"]
    cache_check -->|"No"| cache_miss["Refill cache line<br/>from AccessShellcode"]
    
    cache_miss --> fill_cache["Context->Icache.Address = Gla<br/>Context->Icache.Size = MIN(256, remaining)"]
    fill_cache --> callback_fetch["AccessShellcode callback<br/>to fill cache"]
    callback_fetch --> cache_hit
    
    direct_copy --> fetch_complete["Return SHEMU_SUCCESS"]
    cache_hit --> fetch_complete
```

**Cache Invalidation**

The instruction cache must be invalidated when shellcode is modified:

```mermaid
graph LR
    store_op["Store Operation"] --> target_check{"Store to<br/>shellcode region?"}
    target_check -->|"Yes"| overlap_check{"ShemuIsIcachePtr<br/>for store range?"}
    target_check -->|"No"| store_complete["Store complete"]
    
    overlap_check -->|"Yes"| flush_cache["ShemuFlushIcache<br/>Clear Address and Size"]
    overlap_check -->|"No"| store_complete
    
    flush_cache --> store_complete
```

Sources: [bdshemu/bdshemu.c:439-501](), [inc/bdshemu.h:85-98]()

## Memory State Tracking

The system maintains bitmaps to track memory state for security analysis:

### Bitmap Macros

| Macro | Purpose | Flags |
|-------|---------|-------|
| `SHELLBMP` | Shellcode state tracking | `SHELL_BYTE_DIRTY`, `SHELL_BYTE_FETCHED`, `SHELL_BYTE_IBYTES` |
| `STACKBMP` | Stack state tracking | `STACK_BYTE_RIP` |

**State Update Operations**

```mermaid
graph LR
    state_change["Memory State Change"] --> bitmap_type{"Shellcode or<br/>Stack memory?"}
    
    bitmap_type -->|"Shellcode"| shell_update["ShemuShellBmpStateSet<br/>ShemuShellBmpStateClear"]
    bitmap_type -->|"Stack"| stack_update["ShemuStackBmpStateSet<br/>ShemuStackBmpStateClear"]
    
    shell_update --> shell_flags["Set flags:<br/>DIRTY, FETCHED, IBYTES"]
    stack_update --> stack_flags["Set flags:<br/>RIP portions"]
    
    shell_flags --> analysis["Security analysis<br/>Self-modification detection"]
    stack_flags --> analysis
```

Sources: [bdshemu/include/bdshemu_common.h:21-69](), [bdshemu/bdshemu.c:121-190]()

## Linear Address Computation

The emulator computes effective addresses for memory operands through the `ShemuX86ComputeLinearAddress` function:

**Address Calculation Components**

```mermaid
graph TD
    operand["Memory Operand"] --> components{"Address Components"}
    
    components --> base_check{"HasBase?"}
    components --> index_check{"HasIndex?"}
    components --> disp_check{"HasDisp?"}
    components --> rip_check{"IsRipRel?"}
    components --> special_check{"Special addressing?"}
    
    base_check -->|"Yes"| base_val["Base register value"]
    index_check -->|"Yes"| index_calc["Index * Scale"]
    disp_check -->|"Yes"| disp_val["Displacement value"]
    rip_check -->|"Yes"| rip_val["Current RIP"]
    special_check -->|"Bitbase"| bitbase_calc["Bitbase adjustment"]
    special_check -->|"Stack"| stack_calc["Stack pointer adjustment"]
    
    base_val --> addr_sum["Linear Address Sum"]
    index_calc --> addr_sum
    disp_val --> addr_sum
    rip_val --> addr_sum
    bitbase_calc --> addr_sum
    stack_calc --> addr_sum
    
    addr_sum --> segment_add["Add segment base<br/>if HasSeg"]
    segment_add --> final_addr["Final Linear Address"]
```

Sources: [bdshemu/bdshemu_x86.c:860-952]()

## Memory Access Control Options

The memory system supports various control options through the `SHEMU_CONTEXT` options field:

| Option | Description | Impact |
|--------|-------------|---------|
| `SHEMU_OPT_DIRECT_MAPPED_SHELL` | Shellcode directly mapped | Uses callbacks, disables self-write tracking |
| `SHEMU_OPT_BYPASS_SELF_WRITES` | Ignore self-modifications | Prevents shellcode buffer updates |
| `SHEMU_OPT_TRACE_MEMORY` | Enable memory tracing | Calls `ShemuDisplayMemValue` for debugging |

Sources: [inc/bdshemu.h:410-451]()

---

