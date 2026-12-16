<!-- source: DeepWiki mcp.deepwiki.com · repo mrexodia/dumpulator · page 3 Data Structures · fetched 2026-11-16 -->

# Data Structures

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/dumpulator/native.py](src/dumpulator/native.py)
- [src/dumpulator/ntenums.py](src/dumpulator/ntenums.py)
- [src/dumpulator/ntprimitives.py](src/dumpulator/ntprimitives.py)
- [src/dumpulator/ntstructs.py](src/dumpulator/ntstructs.py)
- [src/minidump/common_structs.py](src/minidump/common_structs.py)

</details>



This page documents the core data structures used in Dumpulator to represent Windows NT concepts during the emulation of minidump files. These structures provide the foundation for memory management, processor state representation, exception handling, and other Windows system components needed for accurate emulation.

For information about how these data structures are used in the memory management system, see [Memory Management](#2.1). For details on module loading, see [Module System](#2.2).

## Core Primitive Types

Dumpulator implements a set of primitive types that mimic Windows NT data types, facilitating accurate representation of system structures during emulation.

```mermaid
classDiagram
    class "Int" {
        +__new__(cls, value)
        +__str__()
    }
    
    class "UCHAR" {
        +__new__(cls, value)
    }
    
    class "CHAR" {
        +__new__(cls, value)
    }
    
    class "USHORT" {
        +__new__(cls, value)
    }
    
    class "SHORT" {
        +__new__(cls, value)
    }
    
    class "ULONG" {
        +__new__(cls, value)
    }
    
    class "LONG" {
        +__new__(cls, value)
    }
    
    class "ULONG_PTR" {
        +__new__(cls, value)
    }
    
    class "HANDLE" {
    }
    
    class "SIZE_T" {
    }
    
    Int <|-- UCHAR
    Int <|-- CHAR
    Int <|-- USHORT
    Int <|-- SHORT
    Int <|-- ULONG
    Int <|-- LONG
    Int <|-- ULONG_PTR
    ULONG_PTR <|-- HANDLE
    ULONG_PTR <|-- SIZE_T
```

Diagram: Primitive Type Inheritance Hierarchy

Sources: [src/dumpulator/ntprimitives.py:320-422]()

The base `Int` class extends Python's built-in `int` type, providing hex string representation by default. All Windows NT numeric types inherit from this class, implementing proper bounds and signedness:

| Type | Size (bits) | Signed | Description |
|------|-------------|--------|-------------|
| UCHAR | 8 | No | Unsigned character |
| CHAR | 8 | Yes | Signed character |
| USHORT | 16 | No | Unsigned short |
| SHORT | 16 | Yes | Signed short |
| ULONG | 32 | No | Unsigned long |
| LONG | 32 | Yes | Signed long |
| ULONG_PTR | 64/32 | No | Architecture-dependent pointer-sized value |

Several additional alias types are defined to match Windows NT type naming conventions:

| Alias Type | Base Type | Usage |
|------------|-----------|-------|
| HANDLE | ULONG_PTR | Object handle reference |
| SIZE_T | ULONG_PTR | Size type |
| NTSTATUS | ULONG | Status code |
| BOOLEAN | BYTE | Boolean value |
| ACCESS_MASK | ULONG | Permission mask |

Sources: [src/dumpulator/ntprimitives.py:368-443]()

## Architecture and Memory Access

The `Architecture` class provides architecture-specific operations and memory access methods, acting as an abstraction layer between emulated code and the underlying memory access system.

```mermaid
classDiagram
    class "Architecture" {
        -_x64: bool
        +x64: property
        +ptr_size()
        +ptr_type()
        +alignment()
        +read(addr, size)
        +write(addr, data)
        +read_char/short/long/byte/ushort/ulong/ptr()
        +write_char/short/long/byte/ushort/ulong/ptr()
        +read_str(addr, encoding)
    }
```

Diagram: Architecture Class Structure

Sources: [src/dumpulator/ntprimitives.py:8-88]()

Key responsibilities of the `Architecture` class:

1. Determining architecture-specific properties (pointer size, alignment)
2. Providing methods for reading and writing primitives (bytes, shorts, longs, pointers)
3. Supporting both 32-bit (x86) and 64-bit (x64) architectures
4. Abstract memory access from the underlying emulation engine

## Pointer System

The `P` generic class implements a strongly-typed pointer abstraction, allowing for safe and convenient access to emulated memory.

```mermaid
classDiagram
    class "P~T~" {
        +arch: Architecture
        +ptr: int
        +type: Type[T]
        +read(size)
        +write(data)
        +__getitem__(index)
        +__setitem__(index, value)
        +deref()
        +read_ptr()
        +write_ptr(value)
        +read_str(size, encoding)
        +read_unicode_str()
    }
    
    class "PVOID" {
    }
    
    P <|-- PVOID
```

Diagram: Pointer Class Structure

Sources: [src/dumpulator/ntprimitives.py:89-201]()

The `P` class is a generic wrapper around a memory address with the following key features:

1. Type-aware memory access through Python's generics system
2. Array-like indexing with `[]` operator for pointer arithmetic
3. Automatic dereferencing with type conversion
4. Helper methods for common operations like string reading
5. Support for typed pointers similar to C/C++'s template system

Example usage:
- `P[ULONG]` - Pointer to an unsigned 32-bit integer
- `P[UNICODE_STRING]` - Pointer to a UNICODE_STRING structure

## Structured Types

The `Struct` class provides a foundation for defining structured types that map to Windows NT structures in memory.

```mermaid
classDiagram
    class "Struct" {
        -_hints: Dict[str, Type]
        -_ptr: int
        -_arch: Architecture
        -_ctype: ctypes.Structure
        -_cself: ctypes.Structure
        +__getattribute__(name)
        +__setattr__(name, value)
        +sizeof(value, arch)
        +bytes(value)
    }
    
    class "IO_STATUS_BLOCK" {
        +Pointer: PVOID
        +Information: ULONG_PTR
        +write(ptr, Status, Information)
    }
    
    class "UNICODE_STRING" {
        +Length: USHORT
        +MaximumLength: USHORT
        +Buffer: P[USHORT]
        +read_str()
        +create_buffer(s, ptr)
    }
    
    class "OBJECT_ATTRIBUTES" {
        +Length: ULONG
        +RootDirectory: HANDLE
        +ObjectName: P[UNICODE_STRING]
        +Attributes: ULONG
        +SecurityDescriptor: P[SECURITY_DESCRIPTOR]
        +SecurityQualityOfService: P[SECURITY_QUALITY_OF_SERVICE]
    }
    
    Struct <|-- IO_STATUS_BLOCK
    Struct <|-- UNICODE_STRING
    Struct <|-- OBJECT_ATTRIBUTES
```

Diagram: Struct Classes Hierarchy

Sources: [src/dumpulator/ntprimitives.py:203-318](), [src/dumpulator/ntstructs.py:3-236]()

The `Struct` class provides:

1. Type-aware field access with proper conversions
2. Automatic mapping between Python types and in-memory representation
3. Serialization to/from bytes
4. Integration with the pointer system

Dumpulator implements many Windows NT structures using this system, including:

| Structure | Description | Fields |
|-----------|-------------|--------|
| IO_STATUS_BLOCK | I/O operation status information | Pointer, Information |
| UNICODE_STRING | Windows Unicode string representation | Length, MaximumLength, Buffer |
| OBJECT_ATTRIBUTES | NT object attributes structure | Length, RootDirectory, ObjectName, Attributes, SecurityDescriptor, SecurityQualityOfService |

Sources: [src/dumpulator/ntstructs.py:3-46]()

## Context and Exception Structures

Dumpulator implements critical structures for representing processor state and exception information.

```mermaid
classDiagram
    class "CONTEXT" {
        +ContextFlags: ULONG
        +Rax,Rcx,Rdx,Rbx,Rsp,Rbp,Rsi,Rdi: ULONG64
        +R8-R15: ULONG64
        +Rip: ULONG64
        +SegCs,SegDs,SegEs,SegFs,SegGs,SegSs: USHORT
        +EFlags: ULONG
        +Dr0-Dr7: ULONG64
        +FltSave: _CONTEXT_FLTSAVE_UNION
        +from_regs(regs)
        +to_regs(regs)
    }
    
    class "EXCEPTION_RECORD64" {
        +ExceptionCode: INT32
        +ExceptionFlags: UINT32
        +ExceptionRecord: UINT64
        +ExceptionAddress: UINT64
        +NumberParameters: UINT32
        +ExceptionInformation[15]: UINT64
    }
    
    class "EXCEPTION_RECORD32" {
        +ExceptionCode: INT32
        +ExceptionFlags: UINT32
        +ExceptionRecord: UINT32
        +ExceptionAddress: UINT32
        +NumberParameters: UINT32
        +ExceptionInformation[15]: UINT32
    }
    
    class "WOW64_CONTEXT" {
        +ContextFlags: UINT32
        +Dr0-Dr7: UINT32
        +Eax,Ecx,Edx,Ebx,Esp,Ebp,Esi,Edi: UINT32
        +SegCs,SegDs,SegEs,SegFs,SegGs,SegSs: UINT32
        +EFlags: UINT32
        +from_regs(regs)
        +to_regs(regs)
    }
```

Diagram: Context and Exception Structures

Sources: [src/dumpulator/native.py:132-475]()

### CONTEXT Structure

The `CONTEXT` structure represents the processor state for x64 architecture, including:
- General purpose registers (RAX, RBX, etc.)
- Special purpose registers (RIP, RSP)
- Segment registers (CS, DS, etc.)
- Debug registers (DR0-DR7)
- Floating point state

It provides methods to convert between Unicorn Engine's register format and Windows NT's CONTEXT format:
- `from_regs()`: Populates CONTEXT from Unicorn registers
- `to_regs()`: Updates Unicorn registers from CONTEXT

### Exception Records

Exception structures store information about exceptions that occur during emulation:

| Structure | Architecture | Description |
|-----------|--------------|-------------|
| EXCEPTION_RECORD64 | 64-bit | Exception information for x64 processes |
| EXCEPTION_RECORD32 | 32-bit | Exception information for x86 processes |

Key fields include:
- `ExceptionCode`: The exception type (e.g., STATUS_ACCESS_VIOLATION)
- `ExceptionAddress`: The address where the exception occurred
- `ExceptionInformation`: Additional context-specific information

Sources: [src/dumpulator/native.py:351-475]()

## Memory Information Structures

Dumpulator implements several structures for memory management and queries.

```mermaid
classDiagram
    class "MEMORY_BASIC_INFORMATION32" {
        +BaseAddress: UINT32
        +AllocationBase: UINT32
        +AllocationProtect: UINT32
        +RegionSize: UINT32
        +State: UINT32
        +Protect: UINT32
        +Type: UINT32
    }
    
    class "MEMORY_BASIC_INFORMATION64" {
        +BaseAddress: UINT64
        +AllocationBase: UINT64
        +AllocationProtect: UINT32
        +PartitionId: UINT16
        +RegionSize: UINT64
        +State: UINT32
        +Protect: UINT32
        +Type: UINT32
    }
    
    class "MEMORY_REGION_INFORMATION" {
        +AllocationBase: PVOID
        +AllocationProtect: UINT32
        +Flags: UINT32
        +RegionSize: PVOID
        +CommitSize: PVOID
    }
    
    class "MinidumpMemorySegment" {
        +start_virtual_address: int
        +size: int
        +end_virtual_address: int
        +start_file_address: int
        +inrange(virt_addr)
        +read(virtual_address, size, file_handler)
        +search(pattern, file_handler, find_first, chunksize)
    }
```

Diagram: Memory Structures

Sources: [src/dumpulator/native.py:520-562](), [src/minidump/common_structs.py:96-262]()

### Memory Region Information

The memory information structures represent memory regions with their properties:

1. `MEMORY_BASIC_INFORMATION32/64`: Result of memory queries (NtQueryVirtualMemory)
   - Contains base address, size, protection, and allocation information
   - Architecture-specific versions for x86 and x64

2. `MEMORY_REGION_INFORMATION`: Extended memory region information

### Minidump Memory Segment

The `MinidumpMemorySegment` class represents a memory region from a minidump file:
- Maps between virtual addresses and file offsets
- Provides methods to read from and search within the memory segment
- Supports both synchronous and asynchronous operations

Sources: [src/minidump/common_structs.py:96-262]()

## Minidump Specific Structures

Structures specific to parsing and handling minidump files.

```mermaid
classDiagram
    class "MINIDUMP_LOCATION_DESCRIPTOR" {
        +DataSize: int
        +Rva: int
        +get_size()
        +to_bytes()
        +parse(buff)
    }
    
    class "MINIDUMP_LOCATION_DESCRIPTOR64" {
        +DataSize: int
        +Rva: int
        +get_size()
        +to_bytes()
        +parse(buff)
    }
    
    class "MINIDUMP_STRING" {
        +Length: int
        +Buffer: bytes
        +parse(buff)
        +get_from_rva(rva, buff)
    }
```

Diagram: Minidump Structures

Sources: [src/minidump/common_structs.py:3-94]()

These structures support parsing minidump files:

1. `MINIDUMP_LOCATION_DESCRIPTOR`: Maps between file offset (RVA) and size
2. `MINIDUMP_LOCATION_DESCRIPTOR64`: 64-bit version of location descriptor
3. `MINIDUMP_STRING`: Unicode string representation in minidump files

Each structure provides methods for parsing from binary data and serialization to binary format, supporting both synchronous and asynchronous operations.

## System Constants and Enumerations

Dumpulator defines numerous constants and enumerations that reflect Windows NT values.

### Status Codes and Flags

```mermaid
classDiagram
    class "STATUS_CODES" {
        STATUS_SUCCESS: 0
        STATUS_NOT_IMPLEMENTED: 0xC0000002
        STATUS_ACCESS_VIOLATION: 0xC0000005
        STATUS_INVALID_HANDLE: 0xC0000008
        STATUS_NO_SUCH_FILE: 0xC000000F
        STATUS_ACCESS_DENIED: 0xC0000022
        ...
    }
    
    class "MEMORY_CONSTANTS" {
        MEM_COMMIT: 0x1000
        MEM_FREE: 0x10000
        MEM_RESERVE: 0x2000
        MEM_DECOMMIT: 0x4000
        MEM_RELEASE: 0x8000
        ...
    }
    
    class "PROTECTION_CONSTANTS" {
        PAGE_EXECUTE: 0x10
        PAGE_EXECUTE_READ: 0x20
        PAGE_EXECUTE_READWRITE: 0x40
        PAGE_EXECUTE_WRITECOPY: 0x80
        PAGE_NOACCESS: 0x1
        PAGE_READONLY: 0x2
        ...
    }
```

Diagram: System Constants Groups

Sources: [src/dumpulator/native.py:8-100]()

Key constant groups include:

1. NTSTATUS codes: Result values from system calls (e.g., STATUS_SUCCESS, STATUS_ACCESS_VIOLATION)
2. Memory states: Memory allocation states (e.g., MEM_COMMIT, MEM_RESERVE)
3. Memory protection: Page protection flags (e.g., PAGE_READONLY, PAGE_EXECUTE_READ)
4. File operations: File operation status and flags (e.g., FILE_CREATED, FILE_OPENED)

### Enumerations

Dumpulator defines hundreds of Windows NT enumerations through the `Enum` class:

| Enumeration | Description | Example Values |
|-------------|-------------|---------------|
| EVENT_TYPE | Event object types | NotificationEvent, SynchronizationEvent |
| PROCESSINFOCLASS | Process information classes | ProcessBasicInformation, ProcessQuotaLimits |
| SYSTEM_INFORMATION_CLASS | System information query types | SystemBasicInformation, SystemProcessorInformation |
| MEMORY_INFORMATION_CLASS | Memory information types | MemoryBasicInformation, MemoryWorkingSetInformation |

Sources: [src/dumpulator/ntenums.py:1-1488]()

These enumerations are used throughout the codebase to represent standardized values in a type-safe manner, ensuring correct parameter values for system calls and consistent behavior with real Windows systems.

---

