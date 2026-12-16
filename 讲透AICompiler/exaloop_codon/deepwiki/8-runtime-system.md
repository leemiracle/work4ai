<!-- source: DeepWiki mcp.deepwiki.com · repo exaloop/codon · page 8 Runtime System · fetched 2026-11-17 -->

# Runtime System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [codon/runtime/exc.cpp](codon/runtime/exc.cpp)
- [codon/runtime/lib.cpp](codon/runtime/lib.cpp)
- [codon/runtime/lib.h](codon/runtime/lib.h)
- [stdlib/internal/dlopen.codon](stdlib/internal/dlopen.codon)
- [stdlib/internal/types/error.codon](stdlib/internal/types/error.codon)

</details>



The Runtime System provides essential services for executing compiled Codon programs, including memory management, exception handling, I/O operations, and threading primitives. The runtime is implemented as `libcodonrt.so` and is linked with all compiled Codon programs.

This page covers the core runtime library and its services. For information about the standard library that builds on top of the runtime, see [Standard Library](#9). For memory management details specific to garbage collection, see [Memory Management](#8.2). For exception handling mechanisms, see [Exception Handling](#8.3).

## Runtime Architecture

The runtime system is divided into several key functional areas:

```mermaid
graph TB
    subgraph "Runtime Library - libcodonrt.so"
        Init["seq_init()<br/>Runtime Initialization"]
        
        subgraph "Memory Management"
            GC["Boehm GC Integration<br/>GC_INIT, GC_MALLOC"]
            AllocAPI["Allocation API<br/>seq_alloc*"]
            Finalizers["seq_register_finalizer()"]
            Roots["GC Roots Management<br/>seq_gc_add_roots"]
        end
        
        subgraph "Exception System"
            ExcAlloc["seq_alloc_exc()<br/>Exception Allocation"]
            Throw["seq_throw()<br/>_Unwind_RaiseException"]
            Personality["seq_personality()<br/>C++ ABI Handler"]
            Terminate["seq_terminate()<br/>Unhandled Exceptions"]
            Backtrace["Backtrace Capture<br/>backtrace_full"]
        end
        
        subgraph "I/O & Utilities"
            Time["Time Functions<br/>seq_time*"]
            Print["seq_print*<br/>Output Capture"]
            StrConv["String Conversion<br/>seq_str_*"]
            FileIO["File Handles<br/>seq_stdin/stdout/stderr"]
        end
        
        subgraph "Threading"
            Locks["seq_lock_new/acquire/release<br/>std::timed_mutex"]
            RLocks["seq_rlock_*<br/>std::recursive_timed_mutex"]
        end
        
        subgraph "System Interface"
            PID["seq_pid()"]
            Env["seq_env()"]
            Sleep["seq_sleep()"]
            Errno["seq_check_errno()"]
        end
    end
    
    Init --> GC
    Init --> ExcAlloc
    
    AllocAPI --> GC
    ExcAlloc --> Backtrace
    Throw --> Personality
    Personality --> Terminate
    
    Print -.uses.-> FileIO
```

**Sources:** [codon/runtime/lib.h:1-135](), [codon/runtime/lib.cpp:1-385](), [codon/runtime/exc.cpp:1-657]()

## Runtime Initialization

The runtime must be initialized before any Codon code executes. This is handled by `seq_init()`:

```mermaid
flowchart LR
    Start["Program Start"] --> SeqInit["seq_init(flags)"]
    SeqInit --> GCInit["GC_INIT()<br/>Initialize Boehm GC"]
    GCInit --> GCConfig["Configure GC<br/>• Warn handler<br/>• Thread registration<br/>• OpenMP callbacks"]
    GCConfig --> ExcInit["seq_exc_init(flags)<br/>Setup exception unwinding"]
    ExcInit --> FlagsSet["Store seq_flags<br/>Global runtime flags"]
    FlagsSet --> Ready["Runtime Ready"]
```

**Sources:** [codon/runtime/lib.cpp:51-62]()

### Runtime Flags

The runtime behavior is controlled by flags passed to `seq_init()`:

| Flag | Value | Description |
|------|-------|-------------|
| `SEQ_FLAG_DEBUG` | `1 << 0` | Enables debug mode with backtrace capture |
| `SEQ_FLAG_CAPTURE_OUTPUT` | `1 << 1` | Captures stdout/stderr for JIT execution |
| `SEQ_FLAG_STANDALONE` | `1 << 2` | Indicates standalone binary (vs. library/JIT) |

**Sources:** [codon/runtime/lib.h:16-18](), [codon/runtime/lib.cpp:49-62]()

## Core Runtime Functions

### Time and System Functions

```mermaid
graph LR
    subgraph "Time Functions"
        T1["seq_time()"]
        T2["seq_time_monotonic()"]
        T3["seq_time_highres()"]
        T4["seq_localtime()"]
        T5["seq_gmtime()"]
        T6["seq_mktime()"]
        T7["seq_sleep()"]
    end
    
    subgraph "System Functions"
        S1["seq_pid()"]
        S2["seq_env()"]
        S3["seq_check_errno()"]
    end
    
    subgraph "C++ Standard Library"
        Clock["std::chrono"]
        TM["struct tm"]
        Env["environ"]
        Sleep["std::this_thread::sleep_for"]
    end
    
    T1 --> Clock
    T2 --> Clock
    T3 --> Clock
    T4 --> TM
    T5 --> TM
    T6 --> TM
    T7 --> Sleep
    S2 --> Env
```

**Sources:** [codon/runtime/lib.cpp:64-141](), [codon/runtime/lib.h:47-56]()

The time functions provide nanosecond precision timestamps:

- `seq_time()`: System clock (wall time)
- `seq_time_monotonic()`: Monotonic clock (never decreases)
- `seq_time_highres()`: High-resolution clock
- `seq_localtime()` / `seq_gmtime()`: Convert timestamps to structured time
- `seq_mktime()`: Convert structured time to timestamp

All timestamps are returned as `seq_int_t` (64-bit integer) representing nanoseconds.

**Sources:** [codon/runtime/lib.cpp:66-133]()

### String Conversion Functions

The runtime provides efficient string formatting using the `fmt` library:

| Function | Purpose | Format Support |
|----------|---------|----------------|
| `seq_str_int()` | Convert signed integer | Full `fmt` format specs |
| `seq_str_uint()` | Convert unsigned integer | Full `fmt` format specs |
| `seq_str_float()` | Convert floating point | Full `fmt` format specs with `:g` default |
| `seq_str_ptr()` | Convert pointer | Hexadecimal representation |
| `seq_str_str()` | Format string | Full `fmt` format specs |

All conversion functions return `seq_str_t` structures and accept optional format strings. Parsing uses the fast_float library for performance.

**Sources:** [codon/runtime/lib.cpp:227-293](), [codon/runtime/lib.h:79-84]()

### I/O Functions

```mermaid
graph TB
    subgraph "I/O API"
        Print["seq_print(str)"]
        PrintFull["seq_print_full(str, fo)"]
        StdIn["seq_stdin()"]
        StdOut["seq_stdout()"]
        StdErr["seq_stderr()"]
    end
    
    subgraph "Output Capture"
        Capture["std::ostringstream capture"]
        Lock["std::mutex captureLock"]
        GetCapture["getCapturedOutput()"]
    end
    
    subgraph "C FILE*"
        CStdIn["stdin"]
        CStdOut["stdout"]
        CStdErr["stderr"]
    end
    
    Print --> PrintFull
    PrintFull --> Capture
    PrintFull --> CStdOut
    PrintFull --> CStdErr
    
    StdIn --> CStdIn
    StdOut --> CStdOut
    StdErr --> CStdErr
    
    Capture --> GetCapture
```

**Sources:** [codon/runtime/lib.cpp:298-334](), [codon/runtime/lib.h:85-90]()

When `SEQ_FLAG_CAPTURE_OUTPUT` is set, `seq_print_full()` captures output to an internal string stream instead of writing to files. This is used for JIT execution where output needs to be returned to the caller.

**Sources:** [codon/runtime/lib.cpp:313-321]()

### Threading Primitives

The runtime provides thread-safe locks using C++ standard library mutexes:

```mermaid
graph LR
    subgraph "Lock API"
        LockNew["seq_lock_new()"]
        LockAcq["seq_lock_acquire(lock, block, timeout)"]
        LockRel["seq_lock_release(lock)"]
    end
    
    subgraph "RLock API"
        RLockNew["seq_rlock_new()"]
        RLockAcq["seq_rlock_acquire(lock, block, timeout)"]
        RLockRel["seq_rlock_release(lock)"]
    end
    
    subgraph "C++ Mutexes"
        TimedMutex["std::timed_mutex"]
        RecTimedMutex["std::recursive_timed_mutex"]
    end
    
    LockNew --> TimedMutex
    LockAcq --> TimedMutex
    LockRel --> TimedMutex
    
    RLockNew --> RecTimedMutex
    RLockAcq --> RecTimedMutex
    RLockRel --> RecTimedMutex
```

**Sources:** [codon/runtime/lib.cpp:339-384](), [codon/runtime/lib.h:92-97]()

Both lock types support:
- Non-blocking acquisition (`block=false`)
- Timed acquisition with timeout in seconds
- Blocking acquisition (`block=true`, `timeout<0`)

Recursive locks (`seq_rlock_*`) allow the same thread to acquire the lock multiple times.

**Sources:** [codon/runtime/lib.cpp:343-383]()

## Memory Allocation API

The runtime exposes four primary allocation functions that map to Boehm GC:

```mermaid
graph TB
    subgraph "Allocation Functions"
        A1["seq_alloc(n)<br/>Scanned, Collectable"]
        A2["seq_alloc_atomic(n)<br/>Unscanned, Collectable"]
        A3["seq_alloc_uncollectable(n)<br/>Scanned, Uncollectable"]
        A4["seq_alloc_atomic_uncollectable(n)<br/>Unscanned, Uncollectable"]
        Realloc["seq_realloc(p, newsize, oldsize)"]
        Free["seq_free(p)"]
    end
    
    subgraph "Boehm GC Functions"
        GCM["GC_MALLOC"]
        GCMA["GC_MALLOC_ATOMIC"]
        GCMU["GC_MALLOC_UNCOLLECTABLE"]
        GCMAU["GC_MALLOC_ATOMIC_UNCOLLECTABLE"]
        GCR["GC_REALLOC"]
        GCF["GC_FREE"]
    end
    
    A1 --> GCM
    A2 --> GCMA
    A3 --> GCMU
    A4 --> GCMAU
    Realloc --> GCR
    Free --> GCF
```

**Sources:** [codon/runtime/lib.cpp:146-192](), [codon/runtime/lib.h:58-64]()

### Allocation Categories

| Function | Scanned | Collectable | Use Case |
|----------|---------|-------------|----------|
| `seq_alloc` | ✓ | ✓ | Objects with pointers (default) |
| `seq_alloc_atomic` | ✗ | ✓ | Primitive data, strings |
| `seq_alloc_uncollectable` | ✓ | ✗ | Long-lived objects with pointers |
| `seq_alloc_atomic_uncollectable` | ✗ | ✗ | Long-lived primitive data |

**Scanned** means the GC will scan the allocated memory for pointers to other objects.
**Collectable** means the memory can be automatically freed by the GC.

**Sources:** [codon/runtime/lib.cpp:146-176]()

### Finalizers and GC Roots

```mermaid
graph LR
    subgraph "Finalizer Registration"
        RegFinal["seq_register_finalizer(p, f)"]
        FinalFunc["Finalizer Function<br/>void (*f)(void *obj, void *data)"]
    end
    
    subgraph "GC Roots Management"
        AddRoots["seq_gc_add_roots(start, end)"]
        RemRoots["seq_gc_remove_roots(start, end)"]
        ClearRoots["seq_gc_clear_roots()"]
        ExcludeRoots["seq_gc_exclude_static_roots(start, end)"]
    end
    
    subgraph "Boehm GC"
        GCRegFinal["GC_REGISTER_FINALIZER"]
        GCAddRoots["GC_add_roots"]
        GCRemRoots["GC_remove_roots"]
        GCClearRoots["GC_clear_roots"]
        GCExclude["GC_exclude_static_roots"]
    end
    
    RegFinal --> GCRegFinal
    AddRoots --> GCAddRoots
    RemRoots --> GCRemRoots
    ClearRoots --> GCClearRoots
    ExcludeRoots --> GCExclude
```

**Sources:** [codon/runtime/lib.cpp:194-222](), [codon/runtime/lib.h:64-69]()

Finalizers are called by the GC when an object is about to be collected, allowing cleanup of external resources. GC roots management functions allow marking memory regions that should always be considered reachable.

**Sources:** [codon/runtime/lib.cpp:194-222]()

## Exception Data Structures

The exception system uses a specific memory layout compatible with C++ exception unwinding:

```mermaid
graph TB
    subgraph "OurBaseException_t"
        ExcType["OurExceptionType_t type<br/>int type"]
        ExcObj["void *obj<br/>Seq exception instance"]
        ExcBT["Backtrace bt<br/>Frame capture"]
        ExcUnwind["_Unwind_Exception unwindException<br/>C++ unwinding data"]
    end
    
    subgraph "SeqExcHeader_t (at obj)"
        HdrType["seq_str_t type<br/>Exception typename"]
        HdrMsg["seq_str_t msg<br/>Error message"]
        HdrFunc["seq_str_t func<br/>Function name"]
        HdrFile["seq_str_t file<br/>Source file"]
        HdrLine["seq_int_t line<br/>Line number"]
        HdrCol["seq_int_t col<br/>Column number"]
        HdrPyType["void *python_type<br/>Python exception type"]
        HdrCause["void *cause<br/>Chained exception"]
    end
    
    subgraph "Backtrace"
        BTFrames["BacktraceFrame *frames<br/>Array of frames"]
        BTCount["size_t count<br/>Frame count"]
        BTFrame["BacktraceFrame<br/>• function<br/>• filename<br/>• pc<br/>• lineno"]
    end
    
    ExcObj --> HdrType
    ExcBT --> BTFrames
    BTFrames --> BTFrame
```

**Sources:** [codon/runtime/exc.cpp:136-158](), [stdlib/internal/types/error.codon:5-25]()

The `OurBaseException_t` structure contains:
- `type`: Exception type ID for matching
- `obj`: Pointer to Codon exception object (follows `SeqExcHeader_t` layout)
- `bt`: Backtrace frames (only captured if `SEQ_FLAG_DEBUG` is set)
- `unwindException`: C++ unwinding metadata with class `SEQ_EXCEPTION_CLASS` (0x6f626a0073657100)

**Sources:** [codon/runtime/exc.cpp:136-158](), [codon/runtime/lib.h:20]()

## Exception Allocation and Throwing

```mermaid
flowchart TB
    AllocExc["seq_alloc_exc(type, obj)"]
    Alloc["Allocate OurException<br/>seq_alloc(sizeof)"]
    SetFields["Set type, obj<br/>exception_class<br/>exception_cleanup"]
    CheckDebug{"SEQ_FLAG_DEBUG?"}
    InitBT["Initialize Backtrace<br/>bt.frames = nullptr<br/>bt.count = 0"]
    CheckStandalone{"SEQ_FLAG_STANDALONE?"}
    CreateState["Create backtrace_state<br/>backtrace_create_state"]
    FullBT["backtrace_full<br/>seq_backtrace_full_callback"]
    SimpleBT["backtrace_simple<br/>seq_backtrace_simple_callback"]
    Return["Return _Unwind_Exception*"]
    
    AllocExc --> Alloc
    Alloc --> SetFields
    SetFields --> CheckDebug
    CheckDebug -->|Yes| InitBT
    CheckDebug -->|No| Return
    InitBT --> CheckStandalone
    CheckStandalone -->|Yes| CreateState
    CheckStandalone -->|No| SimpleBT
    CreateState --> FullBT
    FullBT --> Return
    SimpleBT --> Return
```

**Sources:** [codon/runtime/exc.cpp:190-219]()

The `seq_alloc_exc()` function allocates and initializes an exception:
1. Allocates `OurException` structure using `seq_alloc()`
2. Sets type, object pointer, and C++ unwinding metadata
3. If debug mode is enabled, captures backtrace:
   - Standalone binaries use `backtrace_full()` with full symbol resolution
   - JIT/library mode uses `backtrace_simple()` with just program counters
4. Returns pointer to the `_Unwind_Exception` member

**Sources:** [codon/runtime/exc.cpp:190-219]()

### Exception Throwing

```mermaid
flowchart LR
    Throw["seq_throw(exc)"]
    Unwind["_Unwind_RaiseException(exc)"]
    Personality["seq_personality()"]
    Handler{"Handler<br/>Found?"}
    Install["Install Context<br/>Jump to landing pad"]
    NoHandler["No Handler"]
    Terminate["seq_terminate(exc)"]
    
    Throw --> Unwind
    Unwind --> Personality
    Personality --> Handler
    Handler -->|Yes| Install
    Handler -->|No| NoHandler
    NoHandler --> Terminate
```

**Sources:** [codon/runtime/exc.cpp:312-316]()

The `seq_throw()` function initiates exception unwinding:
1. Calls `_Unwind_RaiseException()` to start C++ unwinding
2. The unwinder calls `seq_personality()` for each stack frame
3. If a handler is found, execution resumes at the landing pad
4. If no handler is found, `seq_terminate()` is called

**Sources:** [codon/runtime/exc.cpp:312-316]()

## Personality Function and LSDA Processing

The `seq_personality()` function implements the C++ exception ABI personality function:

```mermaid
flowchart TB
    Personality["seq_personality(version, actions, class, exc, context)"]
    GetLSDA["_Unwind_GetLanguageSpecificData(context)"]
    HandleLSDA["handleLsda()"]
    GetIP["Get instruction pointer<br/>_Unwind_GetIP - 1"]
    ParseLSDA["Parse LSDA Header<br/>• lpStartEncoding<br/>• ttypeEncoding<br/>• classInfoOffset"]
    WalkCallSites["Walk call-site table"]
    CheckRange{"PC in<br/>range?"}
    CheckAction{"Action<br/>entry?"}
    MatchType["handleActionValue()<br/>Match exception type"]
    SearchPhase{"_UA_SEARCH_PHASE?"}
    ReturnHandler["Return _URC_HANDLER_FOUND"]
    InstallContext["_Unwind_SetGR<br/>_Unwind_SetIP<br/>Return _URC_INSTALL_CONTEXT"]
    Continue["Return _URC_CONTINUE_UNWIND"]
    
    Personality --> GetLSDA
    GetLSDA --> HandleLSDA
    HandleLSDA --> GetIP
    GetIP --> ParseLSDA
    ParseLSDA --> WalkCallSites
    WalkCallSites --> CheckRange
    CheckRange -->|Yes| CheckAction
    CheckRange -->|No| WalkCallSites
    CheckAction -->|Yes| MatchType
    CheckAction -->|No| SearchPhase
    MatchType --> SearchPhase
    SearchPhase -->|Yes| ReturnHandler
    SearchPhase -->|No| InstallContext
    WalkCallSites -.No more entries.-> Continue
```

**Sources:** [codon/runtime/exc.cpp:501-625]()

The personality function processes the Language Specific Data Area (LSDA) which contains:
- **Call-site table**: Maps instruction ranges to landing pads
- **Action table**: Maps landing pads to exception type filters
- **Type table**: Contains exception type information

For each call site:
1. Check if the current PC falls within the call site's range
2. If there's an action entry, match the exception type against type filters
3. In search phase, return `_URC_HANDLER_FOUND` if a matching handler exists
4. In cleanup phase, set registers and return `_URC_INSTALL_CONTEXT` to jump to landing pad

**Sources:** [codon/runtime/exc.cpp:501-625]()

## Exception Termination

When an exception is not caught, `seq_terminate()` handles cleanup and reporting:

```mermaid
flowchart TB
    Terminate["seq_terminate(exc)"]
    GetHeader["Extract SeqExcHeader_t<br/>from exception object"]
    CheckSysExit{"typename ==<br/>'SystemExit'?"}
    Exit["exit(status)"]
    BuildOutput["Build error message<br/>• Captured output<br/>• Exception type and message<br/>• Source location"]
    CheckDebug{"SEQ_FLAG_DEBUG &&<br/>SEQ_FLAG_STANDALONE?"}
    FormatBT["Format backtrace frames<br/>makeBacktraceFrameString"]
    CheckStandalone{"SEQ_FLAG_STANDALONE?"}
    WriteStderr["fwrite to stderr<br/>abort()"]
    ThrowJIT["Construct JITError<br/>Call jitErrorCallback or throw"]
    
    Terminate --> GetHeader
    GetHeader --> CheckSysExit
    CheckSysExit -->|Yes| Exit
    CheckSysExit -->|No| BuildOutput
    BuildOutput --> CheckDebug
    CheckDebug -->|Yes| FormatBT
    CheckDebug -->|No| CheckStandalone
    FormatBT --> CheckStandalone
    CheckStandalone -->|Yes| WriteStderr
    CheckStandalone -->|No| ThrowJIT
```

**Sources:** [codon/runtime/exc.cpp:238-310]()

The termination handler:
1. Checks for `SystemExit` exception and calls `exit()` with the status code
2. Builds a formatted error message including:
   - Captured output (if `SEQ_FLAG_CAPTURE_OUTPUT`)
   - Exception type and message
   - Source location (function, file, line, column)
   - Backtrace (if debug mode and standalone)
3. For standalone binaries, writes to stderr and aborts
4. For JIT/library mode, constructs a `JITError` and calls the callback or throws

**Sources:** [codon/runtime/exc.cpp:238-310]()

## Exception Type Hierarchy

The Codon standard library defines a comprehensive exception hierarchy:

```mermaid
graph TB
    BaseExc["BaseException"]
    Exc["Exception"]
    SysExit["SystemExit"]
    
    NameErr["NameError"]
    OSErr["OSError"]
    IOErr["IOError"]
    ValErr["ValueError"]
    LookupErr["LookupError"]
    CErr["CError"]
    TypeErr["TypeError"]
    ArithErr["ArithmeticError"]
    AttrErr["AttributeError"]
    RuntimeErr["RuntimeError"]
    StopIter["StopIteration"]
    AssertErr["AssertionError"]
    EOFErr["EOFError"]
    StaticErr["StaticCompileError"]
    
    IdxErr["IndexError"]
    KeyErr["KeyError"]
    
    ZeroDiv["ZeroDivisionError"]
    Overflow["OverflowError"]
    
    NotImpl["NotImplementedError"]
    
    BaseExc --> Exc
    BaseExc --> SysExit
    
    Exc --> NameErr
    Exc --> OSErr
    Exc --> IOErr
    Exc --> ValErr
    Exc --> LookupErr
    Exc --> CErr
    Exc --> TypeErr
    Exc --> ArithErr
    Exc --> AttrErr
    Exc --> RuntimeErr
    Exc --> StopIter
    Exc --> AssertErr
    Exc --> EOFErr
    Exc --> StaticErr
    
    LookupErr --> IdxErr
    LookupErr --> KeyErr
    
    ArithErr --> ZeroDiv
    ArithErr --> Overflow
    
    RuntimeErr --> NotImpl
```

**Sources:** [stdlib/internal/types/error.codon:5-179]()

All exception types follow the `SeqExcHeader_t` layout with:
- `typename`: Exception class name as string
- `message`: Error message
- `func`, `file`, `line`, `col`: Source location information
- `python_type`: C object pointer for Python interop
- `cause`: Optional chained exception

The `BaseException` class includes a `_pytype` class variable that can be set to link Codon exceptions with Python exception types for seamless FFI integration.

**Sources:** [stdlib/internal/types/error.codon:5-42]()

## Platform-Specific Exception Handling

### Apple Silicon Workaround

On Apple Silicon, the runtime includes a workaround for LLVM issue #49036:

```mermaid
flowchart LR
    Init["seq_exc_init(flags)"]
    CheckPlatform{"Apple Silicon &&<br/>!STANDALONE?"}
    GetSymbol["dlsym<br/>__unw_add_find_dynamic_unwind_sections"]
    RegCallback["Register<br/>find_dynamic_unwind_sections"]
    FakeMachHeader["Returns fake_mach_header<br/>MH_MAGIC_64, CPU_TYPE_ARM64"]
    
    Init --> CheckPlatform
    CheckPlatform -->|Yes| GetSymbol
    CheckPlatform -->|No| Done["Continue"]
    GetSymbol --> RegCallback
    RegCallback --> FakeMachHeader
```

**Sources:** [codon/runtime/exc.cpp:160-170](), [codon/runtime/exc.cpp:17-58]()

For JIT compilation on Apple Silicon (ARM64 macOS), the runtime registers a callback that provides a minimal Mach-O header to the unwinder. This ensures exception unwinding works correctly for dynamically generated code.

**Sources:** [codon/runtime/exc.cpp:17-58](), [codon/runtime/exc.cpp:160-170]()

## Runtime Configuration

The runtime can be compiled with or without standard malloc by setting the `USE_STANDARD_MALLOC` macro:

| Mode | `USE_STANDARD_MALLOC` | Behavior |
|------|----------------------|----------|
| Normal | 0 (default) | Use Boehm GC for all allocations |
| Standard | 1 | Use `malloc/realloc/free` directly |

When using standard malloc, all GC-related operations become no-ops, and finalizer registration is disabled. This mode is primarily for debugging purposes.

**Sources:** [codon/runtime/lib.cpp:37](), [codon/runtime/lib.cpp:146-198]()

## OpenMP Integration

The runtime provides GC callbacks for OpenMP threads:

```mermaid
graph LR
    KMPCSet["__kmpc_set_gc_callbacks"]
    GetStackBase["GC_get_stack_base"]
    RegThread["GC_register_my_thread"]
    AddRoots["GC_add_roots"]
    DelRoots["GC_remove_roots"]
    
    KMPCSet --> GetStackBase
    KMPCSet --> RegThread
    KMPCSet --> AddRoots
    KMPCSet --> DelRoots
```

**Sources:** [codon/runtime/lib.cpp:40-57]()

During initialization, the runtime registers GC callbacks with the OpenMP runtime (via `__kmpc_set_gc_callbacks`). This ensures that:
- New OpenMP threads register themselves with the GC
- Thread-local roots are properly tracked
- The GC can scan all thread stacks

**Sources:** [codon/runtime/lib.cpp:40-57]()

---

