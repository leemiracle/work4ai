<!-- source: DeepWiki mcp.deepwiki.com · repo mandiant/flare-emu · page 4 Hook System · fetched 2026-11-16 -->

# Hook System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [flare_emu.py](flare_emu.py)
- [flare_emu_hooks.py](flare_emu_hooks.py)

</details>



This document covers the API hooking system in flare-emu, which provides emulated implementations of common runtime functions during binary emulation. The hook system allows analysts to intercept and emulate API calls without requiring the actual libraries to be present in the emulation environment.

For information about the core emulation framework that the hook system integrates with, see [Core Framework](#2). For details on custom hook development patterns, see [Custom Hook Development](#4.2).

## Hook System Architecture

The hook system operates as an interception layer between the emulated binary and the underlying Unicorn Engine, providing realistic behavior for common API calls.

### Overall Hook Framework

```mermaid
graph TB
    subgraph "Emulated Binary"
        BIN[Binary Code]
        CALL[API Call Instruction]
    end
    
    subgraph "Hook Detection Layer"
        DETECT[_emulateRangeCodeHook]
        LOOKUP[getCallTargetName]
        HANDLE[_handleApiHooks]
    end
    
    subgraph "Hook Registry"
        REGISTRY[apiHooks Dictionary]
        BUILTIN[Built-in Hooks]
        CUSTOM[Custom Hooks]
    end
    
    subgraph "Hook Implementation"
        HOOKS[flare_emu_hooks.py]
        MEM[Memory Hooks]
        STR[String Hooks]
        CONV[Conversion Hooks]
        SYS[System Hooks]
    end
    
    subgraph "Emulation Control"
        UC[Unicorn Engine]
        SKIP[skipInstruction]
        REGS[Register Updates]
    end
    
    BIN --> CALL
    CALL --> DETECT
    DETECT --> LOOKUP
    LOOKUP --> HANDLE
    HANDLE --> REGISTRY
    REGISTRY --> BUILTIN
    REGISTRY --> CUSTOM
    BUILTIN --> HOOKS
    HOOKS --> MEM
    HOOKS --> STR
    HOOKS --> CONV
    HOOKS --> SYS
    MEM --> REGS
    STR --> REGS
    CONV --> REGS
    SYS --> REGS
    REGS --> SKIP
    SKIP --> UC
```

**Sources**: [flare_emu.py:1731-1751](), [flare_emu.py:1716-1727](), [flare_emu.py:1585-1590]()

### Hook Registration and Invocation Flow

```mermaid
flowchart TD
    subgraph "Initialization Phase"
        INIT[initEmuHelper]
        APIHOOKS[apiHooks = {}]
        REG_MEM[Register Memory Hooks]
        REG_STR[Register String Hooks]
        REG_CONV[Register Conversion Hooks]
        REG_SYS[Register System Hooks]
    end
    
    subgraph "Runtime Phase"
        INSTR[Instruction Hook]
        CHECK[Check if Call Instruction]
        TARGET[getCallTargetName]
        NORMALIZE[normalizeApiName]
        LOOKUP[Lookup in apiHooks]
        EXECUTE[Execute Hook Function]
        SKIP[skipInstruction]
    end
    
    subgraph "Hook Function Execution"
        VALIDATE[Validate Arguments]
        EMULATE[Emulate API Behavior]
        SET_RET[Set Return Value]
        UPDATE_MEM[Update Memory if Needed]
    end
    
    INIT --> APIHOOKS
    APIHOOKS --> REG_MEM
    REG_MEM --> REG_STR
    REG_STR --> REG_CONV
    REG_CONV --> REG_SYS
    
    INSTR --> CHECK
    CHECK -->|Yes| TARGET
    CHECK -->|No| INSTR
    TARGET --> NORMALIZE
    NORMALIZE --> LOOKUP
    LOOKUP -->|Found| EXECUTE
    LOOKUP -->|Not Found| INSTR
    EXECUTE --> VALIDATE
    VALIDATE --> EMULATE
    EMULATE --> SET_RET
    SET_RET --> UPDATE_MEM
    UPDATE_MEM --> SKIP
    SKIP --> INSTR
```

**Sources**: [flare_emu.py:1352-1454](), [flare_emu.py:1716-1727](), [flare_emu.py:1703-1713]()

## Built-in API Hook Categories

The hook system provides emulated implementations for four main categories of runtime functions:

### Memory Management Hooks

| Function Category | Hook Functions | Implementation |
|------------------|----------------|----------------|
| Heap Operations | `HeapAlloc`, `HeapReAlloc`, `HeapCreate` | `_allocMem3Hook`, `_heapReAllocHook`, `_returnHandleHook` |
| Virtual Memory | `VirtualAlloc`, `VirtualAllocEx` | `_virtualAllocHook`, `_virtualAllocExHook` |
| Local/Global Memory | `LocalAlloc`, `GlobalAlloc`, `LocalLock`, `GlobalLock` | `_allocMem2Hook`, `_returnParam1Hook` |
| Standard Library | `malloc`, `calloc`, `realloc` | `_allocMem1Hook`, `_callocHook`, `_reallocHook` |
| Memory Operations | `memcpy`, `memmove`, `memset`, `memchr` | `_memcpyHook`, `_memsetHook`, `_memchrHook` |

### String Operation Hooks

| Function Type | ANSI Functions | Wide Character Functions | Implementation Pattern |
|---------------|----------------|-------------------------|----------------------|
| Length | `strlen`, `strnlen`, `lstrlenA` | `wcslen`, `wcsnlen`, `lstrlenW` | `_strlenHook`, `_wcslenHook` |
| Comparison | `strcmp`, `strncmp`, `stricmp`, `lstrcmpA` | `wcscmp`, `wcsncmp`, `wcsicmp`, `lstrcmpW` | `_strcmpHook`, `_wcscmpHook` |
| Copy | `strcpy`, `strncpy`, `lstrcpyA` | `wcscpy`, `wcsncpy`, `lstrcpyW` | `_strcpyHook`, `_wcscpyHook` |
| Concatenation | `strcat`, `strncat`, `lstrcatA` | `wcscat`, `wcsncat`, `lstrcatW` | `_strcatHook`, `_wcscatHook` |
| Character Search | `strchr`, `strrchr` | `wcschr`, `wcsrchr` | `_strchrHook`, `_wcschrHook` |
| Case Conversion | `strlwr`, `strupr` | `wcslwr`, `wcsupr` | `_strlwrHook`, `_wcsuprHook` |

### Character Conversion Hooks

| Function | Purpose | Implementation |
|----------|---------|----------------|
| `MultiByteToWideChar` | Convert ANSI to Unicode | `_multiByteToWideCharHook` |
| `WideCharToMultiByte` | Convert Unicode to ANSI | `_wideCharToMultiByteHook` |
| `mbtowc`, `mbstowcs` | Standard library ANSI to wide | `_mbtowcHook`, `_mbstowcsHook` |
| `wctomb`, `wcstombs` | Standard library wide to ANSI | `_wctombHook`, `_wcstombsHook` |

### System Function Hooks

| Function | Purpose | Implementation |
|----------|---------|----------------|
| `GetProcessHeap` | Return process heap handle | `_returnHandleHook` |
| Built-in Math | `umodsi3` (unsigned modulo) | `_modHook` |

**Sources**: [flare_emu.py:1352-1454](), [flare_emu_hooks.py:1-729]()

## Hook Implementation Details

### Hook Function Signature

All hook functions follow a standardized signature:

```python
def hookFunction(eh, address, argv, funcName, userData):
    # eh: EmuHelper instance
    # address: address of the hooked call
    # argv: list of function arguments
    # funcName: name of the hooked function
    # userData: emulation context data
```

### Memory Management Hook Implementation

```mermaid
graph TB
    subgraph "Memory Hook Flow"
        CALL[API Call]
        ARGS[Extract Arguments]
        SIZE[Get Allocation Size]
        CHECK[Check Size Limits]
        ALLOC[allocEmuMem]
        TRACK[Update allocMap]
        RET[Set Return Register]
    end
    
    subgraph "Size Checking"
        MAXSIZE[MAX_ALLOC_SIZE]
        TRUNCATE[Truncate if Needed]
    end
    
    subgraph "Memory Tracking"
        ALLOCMAP[allocMap Dictionary]
        REGION[Memory Region Info]
    end
    
    CALL --> ARGS
    ARGS --> SIZE
    SIZE --> CHECK
    CHECK --> MAXSIZE
    MAXSIZE --> TRUNCATE
    TRUNCATE --> ALLOC
    ALLOC --> TRACK
    TRACK --> ALLOCMAP
    ALLOCMAP --> REGION
    REGION --> RET
```

**Sources**: [flare_emu_hooks.py:10-83](), [flare_emu.py:1662-1667]()

### String Operation Hook Implementation

String hooks validate pointer arguments, read string data from emulated memory, perform the operation, and update memory/registers appropriately:

```mermaid
graph TB
    subgraph "String Hook Pattern"
        CALL[String API Call]
        VALIDATE[isValidEmuPtr Check]
        READ[getEmuString/getEmuWideString]
        OPERATE[Perform String Operation]
        WRITE[writeEmuMem if Needed]
        RESULT[Set Return Value]
    end
    
    subgraph "Memory Validation"
        PTR[Pointer Arguments]
        REGION[getEmuMemRegion]
        ALLOC[Auto-allocate if Needed]
    end
    
    subgraph "String Types"
        ANSI[ANSI Strings]
        WIDE[Wide Character Strings]
        ENCODING[latin1 / utf-16le]
    end
    
    CALL --> VALIDATE
    VALIDATE --> PTR
    PTR --> REGION
    REGION --> ALLOC
    ALLOC --> READ
    READ --> ANSI
    READ --> WIDE
    ANSI --> ENCODING
    WIDE --> ENCODING
    ENCODING --> OPERATE
    OPERATE --> WRITE
    WRITE --> RESULT
```

**Sources**: [flare_emu_hooks.py:102-726](), [flare_emu.py:901-931]()

## Hook Registration and Management

### Built-in Hook Registration

Hooks are registered during `EmuHelper` initialization in the `initEmuHelper` method:

```python
# Memory allocation hooks
self.apiHooks["HeapAlloc"] = flare_emu_hooks._allocMem3Hook
self.apiHooks["malloc"] = flare_emu_hooks._allocMem1Hook

# String operation hooks  
self.apiHooks["strlen"] = flare_emu_hooks._strlenHook
self.apiHooks["strcpy"] = flare_emu_hooks._strcpyHook
```

### API Name Normalization

The `normalizeApiName` function handles common API name variations:

| Transformation | Purpose | Example |
|----------------|---------|---------|
| Remove `j_` prefix | Jump table functions | `j_malloc` → `malloc` |
| Remove `_l` suffix | Locale variants | `strlen_l` → `strlen` |
| Remove leading underscores | Compiler prefixes | `_malloc` → `malloc` |

### Custom Hook Integration

Custom hooks can be added using the `addApiHook` method, which supports:
- String references to existing hooks
- Function objects for new implementations
- Runtime hook registration during emulation

**Sources**: [flare_emu.py:1465-1482](), [flare_emu.py:1703-1713]()

## Integration with Emulation Framework

### Hook Invocation Process

The hook system integrates with the main emulation loop through instruction hooks:

1. **Instruction Detection**: `_emulateRangeCodeHook` examines each instruction
2. **Call Recognition**: Identifies call instructions to hookable functions  
3. **Name Resolution**: `getCallTargetName` extracts the target function name
4. **Hook Lookup**: Searches `apiHooks` dictionary for matching implementation
5. **Execution**: Calls hook function with extracted arguments
6. **Control Transfer**: `skipInstruction` advances past the hooked call

### Argument Extraction

The `getArgv` method extracts function arguments based on calling conventions:

| Architecture | Calling Convention | Argument Sources |
|--------------|-------------------|------------------|
| x86-64 Windows | Microsoft x64 | RCX, RDX, R8, R9, stack |
| x86-64 Unix | System V AMD64 | RDI, RSI, RDX, RCX, R8, R9, stack |
| x86-32 | cdecl | Stack-based |
| ARM/ARM64 | AAPCS | R0-R3/X0-X7, stack |

### Error Handling

Hook functions implement defensive programming practices:
- Pointer validation using `isValidEmuPtr`
- Memory region checking with `getEmuMemRegion`
- Size limiting through `_checkMemSize`
- Automatic memory allocation for invalid destinations
- Graceful failure with appropriate return values

**Sources**: [flare_emu.py:1594-1660](), [flare_emu.py:1535-1574](), [flare_emu.py:1662-1667]()

---

