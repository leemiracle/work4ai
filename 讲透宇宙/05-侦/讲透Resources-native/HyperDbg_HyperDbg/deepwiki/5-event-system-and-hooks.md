<!-- source: DeepWiki mcp.deepwiki.com · repo HyperDbg/HyperDbg · page 5 Event System and Hooks · fetched 2026-11-16 -->

# Event System and Hooks

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [LICENSE](LICENSE)
- [README.md](README.md)
- [hyperdbg/hyperevade/code/VmxFootprints.c](hyperdbg/hyperevade/code/VmxFootprints.c)
- [hyperdbg/hyperhv/code/vmm/vmx/Hv.c](hyperdbg/hyperhv/code/vmm/vmx/Hv.c)
- [hyperdbg/hyperhv/code/vmm/vmx/IdtEmulation.c](hyperdbg/hyperhv/code/vmm/vmx/IdtEmulation.c)
- [hyperdbg/hyperhv/code/vmm/vmx/MsrHandlers.c](hyperdbg/hyperhv/code/vmm/vmx/MsrHandlers.c)
- [hyperdbg/hyperhv/code/vmm/vmx/ProtectedHv.c](hyperdbg/hyperhv/code/vmm/vmx/ProtectedHv.c)
- [hyperdbg/hyperhv/code/vmm/vmx/Vmexit.c](hyperdbg/hyperhv/code/vmm/vmx/Vmexit.c)
- [hyperdbg/hyperhv/header/globals/GlobalVariables.h](hyperdbg/hyperhv/header/globals/GlobalVariables.h)
- [hyperdbg/hyperhv/header/hooks/Hooks.h](hyperdbg/hyperhv/header/hooks/Hooks.h)
- [hyperdbg/hyperhv/header/vmm/vmx/Vmx.h](hyperdbg/hyperhv/header/vmm/vmx/Vmx.h)
- [hyperdbg/include/SDK/headers/Constants.h](hyperdbg/include/SDK/headers/Constants.h)
- [hyperdbg/include/SDK/imports/kernel/HyperDbgHyperEvade.h](hyperdbg/include/SDK/imports/kernel/HyperDbgHyperEvade.h)
- [hyperdbg/libhyperdbg/code/debugger/commands/extension-commands/hide.cpp](hyperdbg/libhyperdbg/code/debugger/commands/extension-commands/hide.cpp)

</details>



## Purpose and Scope

The Event System and Hooks form the core of HyperDbg's interception capabilities, enabling automated debugging workflows through hardware-assisted monitoring. This document covers event registration, VM-exit dispatch, hook mechanisms (EPT, syscall, MSR, exception, I/O), condition/action evaluation, and event management. For information about the scripting language used in event conditions and actions, see [Script Engine](#6). For details on symbol resolution in events, see [Symbol Management](#7). For transparency mechanisms that affect event behavior, see [Transparency and Anti-Detection](#8).

---

## Event Architecture Overview

HyperDbg's event system operates on a registration-dispatch-execute model where events are registered in user-mode, configured in VMX root-mode, and triggered by VM-exits. Each event consists of a core definition (`DEBUGGER_EVENT`), optional conditions (scripts evaluated before action), and actions (scripts executed when conditions pass).

```mermaid
graph TB
    subgraph "User-Mode Registration"
        USER_CMD["User Command<br/>!monitor, !epthook, etc."]
        CMD_PARSE["Command Parser<br/>libhyperdbg"]
        EVENT_CREATE["Event Structure<br/>DEBUGGER_EVENT"]
        SCRIPT_COMPILE["Script Compilation<br/>Conditions + Actions"]
    end
    
    subgraph "Kernel Event Setup"
        IOCTL["IOCTL Handler<br/>hyperkd.sys"]
        EVENT_STORAGE["Event Storage<br/>Instant/Regular Pools"]
        VMCALL_CONFIG["VMCALL to VMX Root<br/>Configure Hooks"]
        HW_CONFIG["Hardware Configuration<br/>EPT/MSR Bitmap/Exception Bitmap"]
    end
    
    subgraph "Runtime Execution"
        VMEXIT["VM-Exit Occurs<br/>VmxVmexitHandler"]
        DISPATCH["Event Dispatcher<br/>VmmCallbackTriggerEvents"]
        COND_EVAL["Condition Evaluation<br/>Script Engine"]
        ACTION_EXEC["Action Execution<br/>Script Engine"]
        OUTPUT["Event Output<br/>Logs/Debugger"]
    end
    
    USER_CMD --> CMD_PARSE
    CMD_PARSE --> EVENT_CREATE
    EVENT_CREATE --> SCRIPT_COMPILE
    SCRIPT_COMPILE --> IOCTL
    
    IOCTL --> EVENT_STORAGE
    EVENT_STORAGE --> VMCALL_CONFIG
    VMCALL_CONFIG --> HW_CONFIG
    
    VMEXIT --> DISPATCH
    DISPATCH --> COND_EVAL
    COND_EVAL -->|Pass| ACTION_EXEC
    COND_EVAL -->|Fail| VMEXIT
    ACTION_EXEC --> OUTPUT
```

**Event Lifecycle Diagram**: This diagram shows the complete flow from user command to event execution, including registration, kernel setup, and runtime dispatch.

Sources: [hyperdbg/hyperhv/code/vmm/vmx/Vmexit.c:22-380](), [hyperdbg/include/SDK/headers/Constants.h:222-276]()

---

## VM-Exit Dispatch and Event Triggering

All VM-exits are handled by `VmxVmexitHandler` which decodes the exit reason and dispatches to specialized handlers. The dispatch mechanism is central to event triggering.

```mermaid
graph TB
    VMEXIT_ENTRY["AsmVmexitHandler<br/>Assembly Entry Point"]
    VMEXIT_HANDLER["VmxVmexitHandler<br/>C Handler Entry"]
    EXIT_REASON["Read EXIT_REASON<br/>VMCS Field"]
    
    subgraph "Exit Reason Dispatch"
        EPT_VIOL["EPT_VIOLATION<br/>DispatchEventEptViolation"]
        EXCEPTION["EXCEPTION_OR_NMI<br/>DispatchEventException"]
        CPUID["EXECUTE_CPUID<br/>DispatchEventCpuid"]
        SYSCALL["Execute RDMSR/WRMSR<br/>DispatchEventRdmsr/Wrmsr"]
        IO["IO_INSTRUCTION<br/>DispatchEventIO"]
        DR["MOV_DR<br/>DispatchEventMov2DebugRegs"]
        CR["MOV_CR<br/>DispatchEventMovToFromCR"]
        RDPMC["EXECUTE_RDPMC<br/>DispatchEventRdpmc"]
        TSC["EXECUTE_RDTSC<br/>DispatchEventTsc"]
        VMCALL["EXECUTE_VMCALL<br/>DispatchEventVmcall"]
        XSETBV["EXECUTE_XSETBV<br/>DispatchEventXsetbv"]
        EXT_INT["EXTERNAL_INTERRUPT<br/>DispatchEventExternalInterrupts"]
        MTF["MONITOR_TRAP_FLAG<br/>MtfHandleVmexit"]
    end
    
    EVENT_TRIGGER["VmmCallbackTriggerEvents<br/>Core Event Dispatcher"]
    
    VMEXIT_ENTRY --> VMEXIT_HANDLER
    VMEXIT_HANDLER --> EXIT_REASON
    
    EXIT_REASON --> EPT_VIOL
    EXIT_REASON --> EXCEPTION
    EXIT_REASON --> CPUID
    EXIT_REASON --> SYSCALL
    EXIT_REASON --> IO
    EXIT_REASON --> DR
    EXIT_REASON --> CR
    EXIT_REASON --> RDPMC
    EXIT_REASON --> TSC
    EXIT_REASON --> VMCALL
    EXIT_REASON --> XSETBV
    EXIT_REASON --> EXT_INT
    EXIT_REASON --> MTF
    
    EPT_VIOL --> EVENT_TRIGGER
    EXCEPTION --> EVENT_TRIGGER
    CPUID --> EVENT_TRIGGER
    SYSCALL --> EVENT_TRIGGER
    IO --> EVENT_TRIGGER
    DR --> EVENT_TRIGGER
    CR --> EVENT_TRIGGER
    RDPMC --> EVENT_TRIGGER
    TSC --> EVENT_TRIGGER
    VMCALL --> EVENT_TRIGGER
    XSETBV --> EVENT_TRIGGER
    EXT_INT --> EVENT_TRIGGER
```

**VM-Exit Dispatch Flow**: Shows how VM-exits are routed from hardware to specific event handlers through the central dispatch mechanism.

The main dispatch switch statement is in [hyperdbg/hyperhv/code/vmm/vmx/Vmexit.c:82-342](). Each case calls a specialized `DispatchEvent*` function which then calls `VmmCallbackTriggerEvents` to evaluate registered events.

Sources: [hyperdbg/hyperhv/code/vmm/vmx/Vmexit.c:14-380]()

---

## Hook Types and Implementation

HyperDbg implements multiple hook types, each using different hardware mechanisms:

### EPT-Based Hooks

EPT hooks leverage Extended Page Tables to create transparent breakpoints and memory monitors without modifying guest code.

| Hook Type | Command | Mechanism | Use Case |
|-----------|---------|-----------|----------|
| Classic Hidden Breakpoint | `!epthook` | Execute-only EPT page + 0xCC in shadow page | Function hooking without code modification |
| Inline Hidden Detour | `!epthook2` | Execute-only EPT page + trampoline | Inline hooking with detours-style trampolines |
| Memory Monitor | `!monitor` | Read/Write/Execute EPT violations | Monitor memory access patterns |
| Transparent Breakpoint | `bp` | EPT + hiding 0xCC from reads | Standard breakpoints hidden from anti-debug |

```mermaid
graph TB
    subgraph "EPT Hook Structures"
        EPT_STATE["g_EptState<br/>Global EPT State"]
        HOOK_LIST["HookedPagesList<br/>LIST_ENTRY"]
        HOOK_DETAIL["EPT_HOOKED_PAGE_DETAIL<br/>Per-Page Hook Info"]
        HOOK_CONTEXT["EPT_HOOKS_CONTEXT<br/>Hook Type/Tag/Callbacks"]
    end
    
    subgraph "Hook Registration"
        EPTHOOK_CMD["!epthook Address"]
        EPTHOOK2_CMD["!epthook2 Address"]
        MONITOR_CMD["!monitor Address"]
        BP_CMD["bp Address"]
        
        REG_FLOW["EptHook/EptHookInlineHook<br/>EptHookMonitorHook"]
        VMCALL["VMCALL to VMX Root"]
        PERFORM_HOOK["EptHookPerformPageHook<br/>EptHookPerformPageHookMonitorAndInlineHook"]
    end
    
    subgraph "Runtime Handling"
        EPT_VIOLATION["EPT Violation VM-Exit"]
        EPT_HANDLER["EptHandleEptViolation"]
        HOOK_HANDLER["EptHookHandleHookedPage"]
        EXEC_CHECK["Check Execute Access"]
        RW_CHECK["Check Read/Write Access"]
        SWAP_PAGE["Swap EPT Entry<br/>Execute ↔ Read/Write"]
    end
    
    EPTHOOK_CMD --> REG_FLOW
    EPTHOOK2_CMD --> REG_FLOW
    MONITOR_CMD --> REG_FLOW
    BP_CMD --> REG_FLOW
    
    REG_FLOW --> VMCALL
    VMCALL --> PERFORM_HOOK
    PERFORM_HOOK --> HOOK_DETAIL
    HOOK_DETAIL --> HOOK_LIST
    HOOK_LIST --> EPT_STATE
    
    EPT_VIOLATION --> EPT_HANDLER
    EPT_HANDLER --> HOOK_HANDLER
    HOOK_HANDLER --> EXEC_CHECK
    HOOK_HANDLER --> RW_CHECK
    EXEC_CHECK --> SWAP_PAGE
    RW_CHECK --> SWAP_PAGE
```

**EPT Hook Architecture**: Illustrates the structures, registration flow, and runtime handling for EPT-based hooks.

The EPT hook list is managed in [hyperdbg/hyperhv/code/vmm/ept/EptHook.c](). Each hooked page maintains an `EPT_HOOKED_PAGE_DETAIL` structure containing the original entry, fake entry, and list of contexts for different hook types on the same page.

Hidden detours use a separate list `g_EptHook2sDetourListHead` ([hyperdbg/hyperhv/header/globals/GlobalVariables.h:56]()) to track trampoline details in `HIDDEN_HOOKS_DETOUR_DETAILS` structures.

Sources: [hyperdbg/hyperhv/header/hooks/Hooks.h:1-411](), [hyperdbg/include/SDK/headers/Constants.h:256-260]()

### System Event Hooks

System event hooks intercept specific instructions or system behaviors:

| Hook Type | Command | VM-Exit Reason | Global Flag |
|-----------|---------|----------------|-------------|
| SYSCALL | `!syscall` | `UNDEFINED_OPCODE` (EFER disabled) | `g_SystemCallHookAddress` |
| SYSRET | `!sysret` | `UNDEFINED_OPCODE` (EFER disabled) | `g_SystemCallHookAddress` |
| CPUID | `!cpuid` | `EXECUTE_CPUID` | `g_TriggerEventForCpuids` |
| RDMSR | `!msrread` | `EXECUTE_RDMSR` | MSR bitmap |
| WRMSR | `!msrwrite` | `EXECUTE_WRMSR` | MSR bitmap |
| VMCALL | `!vmcall` | `EXECUTE_VMCALL` | `g_TriggerEventForVmcalls` |
| RDPMC | `!pmc` | `EXECUTE_RDPMC` | CPU-based controls |
| RDTSC/RDTSCP | `!tsc` | `EXECUTE_RDTSC/RDTSCP` | CPU-based controls |
| Debug Registers | `!dr` | `MOV_DR` | CPU-based controls |
| I/O Port IN | `!ioin` | `IO_INSTRUCTION` | I/O bitmap |
| I/O Port OUT | `!ioout` | `IO_INSTRUCTION` | I/O bitmap |
| Exception | `!exception` | `EXCEPTION_OR_NMI` | Exception bitmap |
| External Interrupt | `!interrupt` | `EXTERNAL_INTERRUPT` | Pin-based controls |
| Mode Change | `!mode` | EPT + MBEC | `g_ModeBasedExecutionControlState` |
| XSETBV | `!xsetbv` | `EXECUTE_XSETBV` | `g_TriggerEventForXsetbvs` |

The SYSCALL/SYSRET hooks work by disabling the SYSCALL enable bit in `IA32_EFER`, causing `SYSCALL`/`SYSRET` instructions to trigger `#UD` exceptions. The handler then emulates the instruction:

```mermaid
graph LR
    SYSCALL_EXEC["Guest Executes<br/>SYSCALL/SYSRET"]
    UD_EXIT["#UD VM-Exit<br/>EXCEPTION_OR_NMI"]
    UD_HANDLER["IdtEmulationHandleExceptionAndNmi"]
    SYSCALL_CHECK["SyscallHookHandleUD<br/>Check if SYSCALL/SYSRET"]
    EMULATE["SyscallHookEmulateSYSCALL<br/>SyscallHookEmulateSYSRET"]
    TRIGGER["Trigger !syscall/!sysret Events"]
    
    SYSCALL_EXEC --> UD_EXIT
    UD_EXIT --> UD_HANDLER
    UD_HANDLER --> SYSCALL_CHECK
    SYSCALL_CHECK -->|Is SYSCALL/SYSRET| EMULATE
    SYSCALL_CHECK -->|Not SYSCALL/SYSRET| UD_HANDLER
    EMULATE --> TRIGGER
```

**SYSCALL/SYSRET Hook Mechanism**: Shows how EFER manipulation and #UD handling implement system call interception.

Sources: [hyperdbg/hyperhv/code/vmm/vmx/Vmexit.c:133-159](), [hyperdbg/hyperhv/code/vmm/vmx/MsrHandlers.c:21-294](), [hyperdbg/hyperhv/code/vmm/vmx/IdtEmulation.c:336-461]()

### MSR Bitmap Management

MSR hooks are controlled through the MSR bitmap, a 4KB structure in VMCS that determines which MSRs cause VM-exits on read/write:

- **Offset 0x000-0x3FF (bits 0-1023)**: Read bitmap for MSRs `0x00000000-0x00001FFF`
- **Offset 0x400-0x7FF (bits 1024-2047)**: Read bitmap for MSRs `0xC0000000-0xC0001FFF`
- **Offset 0x800-0xBFF (bits 2048-3071)**: Write bitmap for MSRs `0x00000000-0x00001FFF`
- **Offset 0xC00-0xFFF (bits 3072-4095)**: Write bitmap for MSRs `0xC0000000-0xC0001FFF`

The functions `MsrHandleSetMsrBitmap` and `MsrHandleUnSetMsrBitmap` ([hyperdbg/hyperhv/code/vmm/vmx/MsrHandlers.c:305-383]()) manage these bitmaps per-core.

Sources: [hyperdbg/hyperhv/code/vmm/vmx/MsrHandlers.c:1-295]()

---

## Event Storage and Management

Events are stored in pre-allocated pools for performance. Two pool types exist: **instant events** (applied immediately without locking all cores) and **regular events** (require core synchronization).

```mermaid
graph TB
    subgraph "Instant Event Pools"
        REGULAR_POOL["Regular Instant Events<br/>MAXIMUM_REGULAR_INSTANT_EVENTS<br/>20 events"]
        BIG_POOL["Big Instant Events<br/>MAXIMUM_BIG_INSTANT_EVENTS<br/>0 events (disabled)"]
        
        REGULAR_SIZE["Size per Event:<br/>sizeof(DEBUGGER_EVENT) + 100 bytes"]
        BIG_SIZE["Size per Event:<br/>sizeof(DEBUGGER_EVENT) + PAGE_SIZE"]
    end
    
    subgraph "Event Actions Pool"
        REGULAR_ACTION["Regular Action Buffer<br/>sizeof(DEBUGGER_EVENT_ACTION)<br/>+ PAGE_SIZE * 2"]
        BIG_ACTION["Big Action Buffer<br/>sizeof(DEBUGGER_EVENT_ACTION)<br/>+ MaxSerialPacketSize"]
    end
    
    subgraph "Safe Buffer Pool"
        REGULAR_SAFE["Regular Safe Buffer<br/>PAGE_SIZE"]
        BIG_SAFE["Big Safe Buffer<br/>MaxSerialPacketSize"]
    end
    
    subgraph "EPT Hook Pool"
        EPT_POOL["Pre-allocated EPT Hooks<br/>MAXIMUM_NUMBER_OF_INITIAL_PREALLOCATED_EPT_HOOKS<br/>5 hooks"]
    end
    
    REGULAR_POOL --> REGULAR_SIZE
    BIG_POOL --> BIG_SIZE
    
    REGULAR_POOL --> REGULAR_ACTION
    BIG_POOL --> BIG_ACTION
    
    REGULAR_ACTION --> REGULAR_SAFE
    BIG_ACTION --> BIG_SAFE
```

**Event Pool Architecture**: Shows the pre-allocated memory pools for different event sizes and types.

Pool configuration constants are defined in [hyperdbg/include/SDK/headers/Constants.h:266-312](). The `prealloc` command ([hyperdbg/libhyperdbg/code/debugger/commands/debugging-commands/prealloc.cpp]()) allows users to reserve additional pools.

### Event Structure Hierarchy

```mermaid
graph TB
    DEBUGGER_EVENT["DEBUGGER_EVENT<br/>Core event definition"]
    EVENT_OPTIONS["Options:<br/>- Core/Process/Thread targeting<br/>- Enable/Disable state<br/>- Event type (EPT, SYSCALL, etc.)"]
    EVENT_TAG["EventTag:<br/>Unique identifier"]
    CONDITION_BUFFER["ConditionsBufferSize:<br/>Script buffer for conditions"]
    
    DEBUGGER_EVENT_ACTION["DEBUGGER_EVENT_ACTION<br/>Action definition"]
    ACTION_TYPE["ActionType:<br/>- Break to debugger<br/>- Run script<br/>- Run custom code"]
    ACTION_BUFFER["ScriptBuffer:<br/>Compiled script IR"]
    
    EVENT_CONTEXT["Event Context:<br/>- Current RIP<br/>- Registers<br/>- Process/Thread ID"]
    
    DEBUGGER_EVENT --> EVENT_OPTIONS
    DEBUGGER_EVENT --> EVENT_TAG
    DEBUGGER_EVENT --> CONDITION_BUFFER
    
    DEBUGGER_EVENT --> DEBUGGER_EVENT_ACTION
    DEBUGGER_EVENT_ACTION --> ACTION_TYPE
    DEBUGGER_EVENT_ACTION --> ACTION_BUFFER
    
    DEBUGGER_EVENT_ACTION --> EVENT_CONTEXT
```

**Event Structure Hierarchy**: Shows the relationships between event structures and their components.

Sources: [hyperdbg/include/SDK/headers/Constants.h:266-312]()

---

## Protected Resources and Integrity Checks

Certain VMCS fields (exception bitmap, external interrupt exiting, MSR bitmap, etc.) are "protected resources" because multiple subsystems need them. Modifying these requires integrity checks to ensure debugger functionality isn't broken.

```mermaid
graph TB
    subgraph "Resource Modification Request"
        CALLER["Subsystem Request<br/>(Event, Hook, Debugger)"]
        RESOURCE_TYPE["Resource Type:<br/>- Exception Bitmap<br/>- External Interrupt Exiting<br/>- Mov2CR Exiting"]
        PASSOVER["PassOver Flags:<br/>Skip certain checks"]
    end
    
    subgraph "Protection Layer"
        PROTECTED_FUNC["ProtectedHv* Functions<br/>ProtectedHvSetExceptionBitmap<br/>ProtectedHvApplySetExternalInterruptExiting"]
        INTEGRITY_CHECK["Integrity Check:<br/>VmmCallbackQueryTerminateProtectedResource"]
        
        CHECK_SYSCALL["Check g_SyscallCallbackStatus<br/>Requires #DB and #BP"]
        CHECK_EPTHOOK["Check EptHookGetCountOfEpthooks<br/>Requires #BP for !epthook"]
        CHECK_EVENTS["Check Active Events<br/>Requires specific exceptions"]
    end
    
    subgraph "Final Action"
        WRITE_VMCS["Write to VMCS:<br/>HvWriteExceptionBitmap<br/>VmxVmwrite64"]
    end
    
    CALLER --> RESOURCE_TYPE
    RESOURCE_TYPE --> PROTECTED_FUNC
    PROTECTED_FUNC --> INTEGRITY_CHECK
    
    INTEGRITY_CHECK --> CHECK_SYSCALL
    INTEGRITY_CHECK --> CHECK_EPTHOOK
    INTEGRITY_CHECK --> CHECK_EVENTS
    
    CHECK_SYSCALL --> WRITE_VMCS
    CHECK_EPTHOOK --> WRITE_VMCS
    CHECK_EVENTS --> WRITE_VMCS
```

**Protected Resource Management**: Illustrates the integrity check flow when modifying protected VMCS fields.

The `PROTECTED_HV_RESOURCES_PASSING_OVERS` enum defines bypass flags for specific scenarios:
- `PASSING_OVER_NONE`: No bypass, full checks
- `PASSING_OVER_EXCEPTION_EVENTS`: Skip exception event checks (when clearing events)
- `PASSING_OVER_UD_EXCEPTIONS_FOR_SYSCALL_SYSRET_HOOK`: Skip #UD checks (when disabling SYSCALL/SYSRET hooks)
- `PASSING_OVER_INTERRUPT_EVENTS`: Skip interrupt event checks

For example, when clearing all events via `event c`, `ProtectedHvResetExceptionBitmapToClearEvents` ([hyperdbg/hyperhv/code/vmm/vmx/ProtectedHv.c:142-150]()) passes `PASSING_OVER_EXCEPTION_EVENTS` to avoid checking for active exception events that are being cleared.

The syscall callback status requires both `#DB` and `#BP` exceptions to be enabled ([hyperdbg/hyperhv/code/vmm/vmx/ProtectedHv.c:47-51]()) because trap flags are used to intercept syscall returns.

Sources: [hyperdbg/hyperhv/code/vmm/vmx/ProtectedHv.c:1-483]()

---

## Event Calling Stages

Events can be executed at different stages during VM-exit handling, allowing fine-grained control over when event actions run:

| Stage | When Executed | Use Case |
|-------|---------------|----------|
| **Pre-Event** | Before hardware changes | Inspect state before modification |
| **Post-Event** | After hardware changes | Inspect state after modification |
| **All-Stages** | Both pre and post | Monitor complete state transition |

The `$event_stage` pseudo-register indicates the current stage when the script executes. This is particularly useful for events like `!monitor` where you want to see both the old and new values during a memory write.

Sources: CHANGELOG.md mentions event calling stages in version 0.5.0.0 ([CHANGELOG.md:425-427]())

---

## Event Short-Circuiting

Event short-circuiting allows scripts to terminate event processing early, preventing other events with the same triggering condition from executing. This is useful for performance optimization and conditional event activation.

The `event_sc(DisableOrEnable)` function in scripts controls short-circuiting:
- `event_sc(1)`: Enable short-circuiting (terminate event chain)
- `event_sc(0)`: Disable short-circuiting (continue to next event)

When short-circuiting is active, the event dispatcher stops processing after the current event's action completes, even if other events are registered for the same trigger.

Sources: CHANGELOG.md mentions event short-circuiting in version 0.3.0.0 ([CHANGELOG.md:458-465]())

---

## Instant Events Mechanism

Instant events are a performance optimization introduced in version 0.7.0.0 that allows events to be applied immediately in VMX root-mode without broadcasting to all cores. Traditional events require:
1. Pausing all cores
2. Waiting for all cores to reach VMX root-mode
3. Applying the event configuration
4. Resuming all cores

Instant events bypass this by pre-allocating event structures and modifying VMCS fields directly in the handling core's VM-exit handler.

```mermaid
graph LR
    subgraph "Traditional Event"
        TRAD_USER["User Command"]
        TRAD_LOCK["Lock All Cores"]
        TRAD_WAIT["Wait for VMX Root"]
        TRAD_CONFIG["Configure Event"]
        TRAD_UNLOCK["Unlock Cores"]
    end
    
    subgraph "Instant Event"
        INST_USER["User Command"]
        INST_VMCALL["VMCALL with Event Data"]
        INST_CONFIG["Configure in VM-Exit Handler<br/>No core locking"]
    end
    
    TRAD_USER --> TRAD_LOCK
    TRAD_LOCK --> TRAD_WAIT
    TRAD_WAIT --> TRAD_CONFIG
    TRAD_CONFIG --> TRAD_UNLOCK
    
    INST_USER --> INST_VMCALL
    INST_VMCALL --> INST_CONFIG
```

**Instant Events vs Traditional Events**: Comparison showing the performance benefit of instant events.

Instant events are used in Debugger Mode for commands like `!epthook`, `!monitor`, and breakpoints to avoid the overhead of core synchronization during interactive debugging.

Sources: CHANGELOG.md mentions instant events in version 0.7.0.0 ([CHANGELOG.md:377-387]())

---

## Transparency and Anti-Detection

The transparent mode (`!hide` command) modifies event behavior to resist anti-debugging and anti-hypervisor detection. When `g_CheckForFootprints` is TRUE ([hyperdbg/hyperhv/header/globals/GlobalVariables.h:131]()), several event handlers are modified:

### CPUID Transparency
`TransparentCheckAndModifyCpuid` ([hyperdbg/hyperevade/code/VmxFootprints.c:23-40]()) clears the hypervisor present bit in CPUID leaf 1 and returns empty data for hypervisor identification leaves (0x40000000+).

### MSR Transparency
`TransparentCheckAndModifyMsrRead` and `TransparentCheckAndModifyMsrWrite` handle access to the hypervisor MSR range (0x40000000-0x400000F0).

### Trap Flag Mitigation
`TransparentCheckAndTrapFlagAfterVmexit` ([hyperdbg/hyperevade/code/VmxFootprints.c:130-138]()) handles anti-hypervisor techniques that set trap flags immediately after instructions known to cause VM-exits, measuring timing differences.

### Syscall Footprint Handling
`TransparentHandleSystemCallHook` modifies system call behavior to hide debugger artifacts like driver objects and process/thread flags. The system call numbers are dynamically resolved per Windows version using `PeGetSyscallNumber` to handle OS-specific differences.

```mermaid
graph TB
    HIDE_CMD["!hide Command"]
    SYSCALL_NUMS["Get Syscall Numbers:<br/>NtQuerySystemInformation<br/>NtQueryInformationProcess<br/>NtOpenDirectoryObject<br/>etc."]
    FILL_STRUCT["Fill SYSTEM_CALL_NUMBERS_INFORMATION"]
    IOCTL["IOCTL_HIDE_AND_TRANSPARENT_DEBUGGER_MODE"]
    SET_FLAG["Set g_CheckForFootprints = TRUE"]
    
    CPUID_INTERCEPT["CPUID VM-Exit"]
    MSR_INTERCEPT["MSR Read/Write VM-Exit"]
    SYSCALL_INTERCEPT["System Call Hook"]
    
    CPUID_MOD["TransparentCheckAndModifyCpuid<br/>Clear hypervisor bit"]
    MSR_MOD["TransparentCheckAndModifyMsr*<br/>Emulate reserved range"]
    SYSCALL_MOD["TransparentHandleSystemCallHook<br/>Hide debugger artifacts"]
    
    HIDE_CMD --> SYSCALL_NUMS
    SYSCALL_NUMS --> FILL_STRUCT
    FILL_STRUCT --> IOCTL
    IOCTL --> SET_FLAG
    
    SET_FLAG --> CPUID_INTERCEPT
    SET_FLAG --> MSR_INTERCEPT
    SET_FLAG --> SYSCALL_INTERCEPT
    
    CPUID_INTERCEPT --> CPUID_MOD
    MSR_INTERCEPT --> MSR_MOD
    SYSCALL_INTERCEPT --> SYSCALL_MOD
```

**Transparency Mode Flow**: Shows how `!hide` command enables anti-detection mechanisms across multiple event types.

The transparency implementation is in the separate `hyperevade` module ([hyperdbg/hyperevade/code/VmxFootprints.c](), [hyperdbg/hyperevade/code/SyscallFootprints.c]()) and is linked into `hyperhv.dll` with callbacks defined in `HYPEREVADE_CALLBACKS`.

Sources: [hyperdbg/libhyperdbg/code/debugger/commands/extension-commands/hide.cpp:28-386](), [hyperdbg/hyperevade/code/VmxFootprints.c:1-139](), [hyperdbg/include/SDK/imports/kernel/HyperDbgHyperEvade.h:1-60]()

---

## Summary Table: Event Types and Implementation

| Event Command | Hardware Mechanism | VM-Exit Reason | Key Implementation File | Pool Type |
|---------------|-------------------|----------------|------------------------|-----------|
| `!epthook` | EPT Execute-only | `EPT_VIOLATION` | [EptHook.c]() | EPT Hook Pool |
| `!epthook2` | EPT Execute-only + Trampoline | `EPT_VIOLATION` | [EptHook.c]() | EPT Hook Pool |
| `!monitor` | EPT Read/Write/Execute permissions | `EPT_VIOLATION` | [EptHook.c]() | EPT Hook Pool |
| `bp` | EPT Execute-only + 0xCC hiding | `EPT_VIOLATION` + `EXCEPTION` | [EptHook.c](), [Breakpoint.c]() | Instant Event Pool |
| `!syscall` | EFER.SCE disabled → #UD | `EXCEPTION_OR_NMI` | [SyscallHook.c]() | Instant Event Pool |
| `!sysret` | EFER.SCE disabled → #UD | `EXCEPTION_OR_NMI` | [SyscallHook.c]() | Instant Event Pool |
| `!msrread` | MSR bitmap | `EXECUTE_RDMSR` | [MsrHandlers.c]() | Instant Event Pool |
| `!msrwrite` | MSR bitmap | `EXECUTE_WRMSR` | [MsrHandlers.c]() | Instant Event Pool |
| `!cpuid` | Unconditional VM-exit | `EXECUTE_CPUID` | [Hv.c:67-131]() | Instant Event Pool |
| `!vmcall` | Unconditional VM-exit | `EXECUTE_VMCALL` | [VmxBroadcast.c]() | Instant Event Pool |
| `!exception` | Exception bitmap | `EXCEPTION_OR_NMI` | [IdtEmulation.c:336-461]() | Instant Event Pool |
| `!interrupt` | Pin-based controls | `EXTERNAL_INTERRUPT` | [IdtEmulation.c:510-595]() | Instant Event Pool |
| `!dr` | CPU-based controls | `MOV_DR` | [Debugger.c]() | Instant Event Pool |
| `!ioin` / `!ioout` | I/O bitmap | `IO_INSTRUCTION` | [IoHandler.c]() | Instant Event Pool |
| `!tsc` | CPU-based controls | `EXECUTE_RDTSC/RDTSCP` | [Counters.c]() | Instant Event Pool |
| `!pmc` | CPU-based controls | `EXECUTE_RDPMC` | [Counters.c]() | Instant Event Pool |
| `!mode` | MBEC + EPT | `EPT_VIOLATION` | [ExecTrap.c]() | Instant Event Pool |
| `!xsetbv` | Unconditional VM-exit | `EXECUTE_XSETBV` | [Vmx.c:285-295]() | Instant Event Pool |

Sources: [hyperdbg/hyperhv/code/vmm/vmx/Vmexit.c:82-342](), [hyperdbg/include/SDK/headers/Constants.h:266-312]()

---

