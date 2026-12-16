<!-- source: DeepWiki mcp.deepwiki.com · repo GJDuck/e9patch · page 4 E9Patch Backend · fetched 2026-11-16 -->

# E9Patch Backend

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/win64_demo.c](examples/win64_demo.c)
- [src/e9patch/e9api.cpp](src/e9patch/e9api.cpp)
- [src/e9patch/e9elf.cpp](src/e9patch/e9elf.cpp)
- [src/e9patch/e9elf.h](src/e9patch/e9elf.h)
- [src/e9patch/e9loader.h](src/e9patch/e9loader.h)
- [src/e9patch/e9loader_elf.cpp](src/e9patch/e9loader_elf.cpp)
- [src/e9patch/e9loader_pe.cpp](src/e9patch/e9loader_pe.cpp)
- [src/e9patch/e9mapping.cpp](src/e9patch/e9mapping.cpp)
- [src/e9patch/e9patch.cpp](src/e9patch/e9patch.cpp)
- [src/e9patch/e9patch.h](src/e9patch/e9patch.h)
- [src/e9patch/e9pe.cpp](src/e9patch/e9pe.cpp)
- [src/e9patch/e9tactics.cpp](src/e9patch/e9tactics.cpp)
- [src/e9patch/e9trampoline.cpp](src/e9patch/e9trampoline.cpp)

</details>



The E9Patch Backend is the core component of the E9Patch binary rewriting system that performs the actual binary modifications. While the [E9Tool Frontend](#3) is responsible for disassembly, instruction matching, and generating patch specifications, the backend handles the low-level details of patching the binary, ensuring that the modifications are safe and correct. This page provides a comprehensive overview of the E9Patch backend's architecture, components, and functionality.

## Backend Architecture

The E9Patch backend is designed with a modular architecture that handles different aspects of the binary rewriting process. It communicates with the frontend using a JSON-RPC protocol, processes binary patching instructions, manages memory allocations for trampolines, and generates the final patched binary.

```mermaid
flowchart TD
    JSONRPC["JSON-RPC Interface"]
    Backend["E9Patch Backend"]
    JSONRPC --> Backend
    
    subgraph "Backend Components"
        BinaryHandlers["Binary Format Handlers
        (ELF/PE)"]
        TrampolineSystem["Trampoline System"]
        PatchingTactics["Patching Tactics
        (B0,B1,B2,T1,T2,T3)"]
        MemoryManager["Memory Allocation
        & Management"]
        JSONParser["JSON Parser"]
        Processor["Patch Processor"]
        Emitter["Binary Emitter"]
        Relocator["Instruction Relocator"]
    end
    
    Backend --> JSONParser
    JSONParser --> Processor
    Processor --> BinaryHandlers
    Processor --> TrampolineSystem
    Processor --> PatchingTactics
    Processor --> MemoryManager
    BinaryHandlers --> Emitter
    TrampolineSystem --> Emitter
    PatchingTactics --> Emitter
    MemoryManager --> Emitter
    
    Emitter --> OutputBinary["Patched Binary"]
    TrampolineSystem --> Relocator
    
    class Backend,BinaryHandlers,TrampolineSystem,PatchingTactics,MemoryManager,Processor emphasis
```

Sources: [src/e9patch/e9patch.cpp:713-821](). [src/e9patch/e9api.cpp:442-523](), [src/e9patch/e9tactics.cpp:1-65]()

### Backend Execution Flow

The E9Patch backend follows a specific workflow to process patching instructions and generate the modified binary:

```mermaid
sequenceDiagram
    participant Frontend as "E9Tool Frontend"
    participant API as "E9API (JSON-RPC)"
    participant Parser as "JSON Message Parser"
    participant Patching as "Patch Processing"
    participant Tactics as "Patching Tactics"
    participant Trampolines as "Trampoline System"
    participant Allocator as "Memory Allocator"
    participant Emitter as "Binary Emitter"
    
    Frontend->>API: Send binary message
    API->>Parser: Parse message
    Parser->>API: Create Binary object
    
    Frontend->>API: Send instruction messages
    API->>Parser: Parse messages
    Parser->>API: Build instruction set
    
    Frontend->>API: Send patch messages
    API->>Parser: Parse messages
    Parser->>Patching: Queue patches
    
    Frontend->>API: Send emit message
    API->>Patching: Flush patch queue
    
    loop For each patch
        Patching->>Tactics: Apply patching tactics
        Tactics->>Allocator: Allocate trampoline space
        Tactics->>Trampolines: Generate trampoline
    end
    
    Patching->>Allocator: Build mappings
    Patching->>Emitter: Create patched binary
    Emitter->>API: Return patched binary
    API->>Frontend: Send response
```

Sources: [src/e9patch/e9api.cpp:40-137](), [src/e9patch/e9api.cpp:414-527]()

## JSON-RPC API

The E9Patch backend communicates with the frontend through a JSON-RPC interface. The API supports several message types that control different aspects of the patching process.

### Message Types

| Message Type  | Purpose                                          | Key Parameters                             |
|---------------|--------------------------------------------------|-------------------------------------------|
| binary        | Initialize a new binary for patching             | filename, mode, version                    |
| instruction   | Register an instruction for potential patching   | address, offset, length                    |
| patch         | Specify a patch to apply to an instruction       | offset, trampoline                         |
| emit          | Generate the patched binary                      | filename, format                           |
| reserve       | Reserve a memory region (for loader/trampolines) | address, length, protection                |
| options       | Set patching options                             | Various option flags                       |

Sources: [src/e9patch/e9api.cpp:131-412](), [src/e9patch/e9api.cpp:413-532](), [src/e9patch/e9api.cpp:532-653]()

### Message Processing Flow

The backend processes messages in a specific order:

1. The "binary" message initializes the binary for patching
2. "instruction" messages identify instructions that might be patched
3. "patch" messages specify how to patch specific instructions
4. The "emit" message generates the final patched binary

The backend also supports batch mode, where all patches are applied at once when the "emit" message is received, rather than incrementally as each patch message arrives.

Sources: [src/e9patch/e9api.cpp:96-126](), [src/e9patch/e9patch.cpp:741-749]()

## Trampoline System

Trampolines are the core mechanism used by E9Patch to redirect execution from patched locations to inserted code. The trampoline system manages the creation, placement, and optimization of these execution redirections.

### Trampoline Structure

```mermaid
flowchart TD
    subgraph "Trampoline Structure"
        Prologue["Prologue
        (Optional relocated
        preceding instructions)"]
        
        subgraph "User Trampoline"
            UserCode["User-Provided
            Instrumentation Code"]
            Instr["Original Instruction
            (relocated)"]
        end
        
        Epilogue["Epilogue
        (Optional relocated
        subsequent instructions)"]
        
        BreakReturn["$break
        (Return to main code)"]
    end
    
    Prologue --> UserCode --> Instr --> Epilogue --> BreakReturn
    
    class Prologue,UserCode,Instr,Epilogue,BreakReturn emphasize
```

Sources: [src/e9patch/e9trampoline.cpp:35-58](), [src/e9patch/e9trampoline.cpp:73-85]()

### Trampoline Template

A trampoline is defined by a template that specifies its contents:

```c
struct Trampoline {
    int prot:31;          // Memory protections
    int preload:1;        // Pre-load trampoline?
    unsigned num_entries; // Number of entries
    Entry entries[];      // Trampoline entries
};
```

Trampoline entries can include:
- Raw bytes
- Relocated instructions
- Labels and jumps
- Special operations (e.g., the `$break` operation to return to main code)

Sources: [src/e9patch/e9patch.h:217-223](), [src/e9patch/e9trampoline.cpp:217-288]()

### Trampoline Optimizations

E9Patch implements several optimizations for trampolines:

1. **Prologue Optimization**: Allows jumping to a trampoline early by including instructions that precede the patched instruction
2. **Epilogue Optimization**: Avoids unnecessary jumps by including instructions that follow the patched instruction
3. **Jump Peephole Optimization**: Eliminates redundant jumps between trampolines

These optimizations help reduce the performance overhead of the instrumentation.

Sources: [src/e9patch/e9trampoline.cpp:290-340](), [src/e9patch/e9trampoline.cpp:214-246]()

## Memory Allocation and Management

The E9Patch backend includes a sophisticated memory allocation system that manages both virtual address space for trampolines and physical memory mappings in the patched binary.

### Virtual Address Space Allocator

The virtual address allocator is responsible for finding suitable locations for trampolines within the program's address space. It uses an interval tree data structure to efficiently track allocated and free regions.

```mermaid
classDiagram
    class Allocator {
        +Tree tree
        +iterator begin()
        +iterator end()
        +iterator find(intptr_t addr)
    }
    
    class Tree {
        +Node* root
    }
    
    class Node {
        +Alloc alloc
        +struct entry
        +uint64_t gap
        +uint64_t color
        +intptr_t lb
        +intptr_t ub
    }
    
    class Alloc {
        +intptr_t lb
        +intptr_t ub
        +const Instr* I
        +const Trampoline* T
        +unsigned entry
    }
    
    Allocator --> Tree: contains
    Tree --> Node: root references
    Node --> Node: forms tree
    Node --> Alloc: contains
```

Sources: [src/e9patch/e9patch.h:336-394](), [src/e9patch/e9alloc.cpp:37-82]()

### Memory Mapping Optimization

To minimize the size of the patched binary, E9Patch optimizes the physical memory mappings by:

1. Grouping related trampolines into contiguous memory regions
2. Optimizing the allocation of physical pages
3. Sharing pages between multiple trampolines when possible

The backend supports different granularity levels for memory optimization:
- 128-byte granularity for finer control and potentially better compression
- 4096-byte (page) granularity for simpler allocation

Sources: [src/e9patch/e9mapping.cpp:19-34](), [src/e9patch/e9api.cpp:464-484]()

## Patching Tactics

E9Patch implements various tactics for patching instructions, each with different trade-offs in terms of compatibility, size, and efficiency.

### Tactic Overview

```mermaid
flowchart TD
    I["Original Instruction"] --> TryB1["Try B1: Replace with Jump"]
    
    TryB1 -->|Success| B1["B1: Direct Jump
    to Trampoline"]
    
    TryB1 -->|Failure| TryB2["Try B2: Punned Jump"]
    TryB2 -->|Success| B2["B2: Punned Jump
    to Trampoline"]
    
    TryB2 -->|Failure| TryT1["Try T1: Prefixed Punned Jump"]
    TryT1 -->|Success| T1["T1: Add Prefix and Jump
    to Trampoline"]
    
    TryT1 -->|Failure| TryT2["Try T2: Successor Eviction"]
    TryT2 -->|Success| T2["T2: Evict Successor
    and Jump to Trampoline"]
    
    TryT2 -->|Failure| TryT3["Try T3: Neighbor Eviction"]
    TryT3 -->|Success| T3["T3: Evict Neighbor
    and Jump to Trampoline"]
    
    TryT3 -->|Failure| TryB0["Try B0: Illegal Instruction"]
    TryB0 -->|Success| B0["B0: Replace with
    Illegal Instruction"]
    
    TryB0 -->|Failure| Failed["Patching Failed"]
```

Sources: [src/e9patch/e9tactics.cpp:52-61](), [src/e9patch/e9tactics.cpp:97-111]()

### Tactic Details

| Tactic | Description | Applicability |
|--------|-------------|---------------|
| B0 | Replace instruction with illegal instruction (trap) | Last resort, requires signal handler |
| B1 | Replace instruction with direct jump to trampoline | Instructions ≥ 5 bytes |
| B2 | Punned jump (partial instruction replacement) | Instructions < 5 bytes |
| T1 | Prefixed punned jump (adds instruction prefix) | Instructions < 5 bytes |
| T2 | Evict successor instruction to make room | Instructions < 5 bytes |
| T3 | Evict neighboring instruction to make room | Instructions < 5 bytes |

Each tactic is tried in order until one succeeds or all fail. This approach allows E9Patch to handle a wide variety of instruction patterns and constraints.

Sources: [src/e9patch/e9tactics.cpp:433-567](), [src/e9patch/e9tactics.cpp:972-1006]()

## Binary Format Handlers

The E9Patch backend includes handlers for different binary formats, with specialized support for ELF (Linux) and PE (Windows) formats.

### ELF Handler

The ELF handler is responsible for:
1. Parsing ELF headers and segments
2. Reserving occupied address space
3. Modifying ELF structures to include the loader
4. Handling dynamic linking information
5. Implementing the patching process for ELF binaries

A key feature is the injection of a dynamic loader into the patched binary, which applies the patches at runtime.

Sources: [src/e9patch/e9elf.cpp:78-263](), [src/e9patch/e9elf.cpp:447-821]()

### PE Handler

The PE handler provides similar functionality for Windows PE executables and DLLs:
1. Parsing PE headers and sections
2. Managing Windows-specific memory layouts
3. Handling relocation information
4. Injecting the Windows-compatible loader
5. Supporting TLS callbacks and other Windows features

The PE handler must address Windows-specific challenges such as rebasing and dynamic memory allocation requirements.

Sources: [src/e9patch/e9pe.cpp:163-256](), [src/e9patch/e9pe.cpp:283-499]()

### Loader Implementation

Each binary format has its own loader implementation that is injected into the patched binary:

1. **ELF Loader**: A compact loader that uses mmap() to apply patches at runtime
2. **PE Loader**: Uses Windows-specific APIs (CreateFileMapping, MapViewOfFileEx) to apply patches

The loaders are responsible for:
- Loading trampoline code into memory
- Applying patches to the original code
- Handling initialization and finalization
- Supporting trap-based patching (tactic B0)

Sources: [src/e9patch/e9loader_elf.cpp:62-328](), [src/e9patch/e9loader_pe.cpp:252-346]()

## Configuration and Options

The E9Patch backend provides numerous configuration options to control the patching process:

| Option Category | Examples | Purpose |
|-----------------|----------|---------|
| Tactics | `--tactic-B0`, `--tactic-B1`, etc. | Enable/disable specific patching tactics |
| Optimization | `-Opeephole`, `-Ocall`, `-OCFR` | Control optimization behavior |
| Memory | `--mem-granularity`, `--mem-mapping-size` | Configure memory allocation |
| Loader | `--loader-base`, `--loader-phdr` | Control loader placement |
| Debug | `--trap`, `--trap-all` | Insert debugging traps |

These options can be set via command-line arguments or through the JSON-RPC API using the "options" message type.

Sources: [src/e9patch/e9patch.cpp:40-78](), [src/e9patch/e9patch.cpp:233-393](), [src/e9patch/e9patch.cpp:455-710]()

## Statistics and Debugging

The backend maintains various statistics about the patching process:

- Number of successfully patched instructions
- Number of failed patches
- Number of patches applied with each tactic
- Memory usage (virtual and physical)
- Input and output file sizes

These statistics can be used to evaluate the effectiveness of different patching strategies and to diagnose issues.

Sources: [src/e9patch/e9patch.cpp:85-99](), [src/e9patch/e9patch.cpp:757-767]()

### Debugging Facilities

The backend includes several debugging facilities:
- Debug log messages (enabled with `--debug`)
- Warning messages for potential issues
- Error reporting with detailed information
- Trap insertion for debugging with external tools like GDB
- Entry-point trapping to debug loader execution

Sources: [src/e9patch/e9patch.cpp:103-152](), [src/e9patch/e9api.cpp:383-412]()

## Summary

The E9Patch backend is a sophisticated binary rewriting system that leverages multiple patching strategies, advanced memory management, and format-specific handling to safely and efficiently modify binaries. Its modular design allows for extensibility, while its optimization techniques minimize performance overhead.

For more information about how to use E9Patch through its frontend interface, see the [E9Tool Frontend](#3) page. For details on the instrumentation capabilities, refer to the [Instrumentation](#5) page.

---

