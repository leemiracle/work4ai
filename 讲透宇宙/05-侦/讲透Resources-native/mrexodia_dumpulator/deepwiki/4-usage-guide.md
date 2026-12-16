<!-- source: DeepWiki mcp.deepwiki.com · repo mrexodia/dumpulator · page 4 Usage Guide · fetched 2026-11-16 -->

# Usage Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/FUNDING.yml](.github/FUNDING.yml)
- [README.md](README.md)
- [tests/getting-started.py](tests/getting-started.py)
- [tests/getting-started32.py](tests/getting-started32.py)

</details>



This document provides comprehensive instructions on how to use Dumpulator for various emulation scenarios. It covers basic operations, execution control, and advanced features. For information about building Dumpulator from source, see [Building from Source](#5.1). For details on implementing custom syscalls, see [Custom Syscall Implementation](#4.3).

## Basic Usage Flow

Before diving into specific operations, it's important to understand the basic usage flow of Dumpulator.

Basic Dumpulator Workflow
```mermaid
flowchart TD
    A["Load Minidump File"] --> B["Initialize Dumpulator"]
    B --> C["Memory Operations"]
    B --> D["Call Functions"]
    B --> E["Control Execution"]
    C --> F["Read/Write Memory"]
    C --> G["Allocate Memory"]
    D --> H["Retrieve Results"]
    E --> I["Start/Stop Execution"]
    E --> J["Handle Exceptions"]
```

Sources: [README.md:18-88]()

## Loading a Dump File

The first step is to load a minidump file into Dumpulator:

```python
from dumpulator import Dumpulator

# Basic initialization
dp = Dumpulator("path/to/your.dmp")

# With tracing enabled for debugging
dp = Dumpulator("path/to/your.dmp", trace=True)

# Suppress logs (useful for scripts)
dp = Dumpulator("path/to/your.dmp", quiet=True)
```

Upon initialization, Dumpulator:
- Maps memory regions from the dump
- Sets up register state
- Initializes module information
- Prepares the emulation environment

Sources: [README.md:27-28](), [README.md:41-42](), [README.md:81-87]()

## Memory Operations

Dumpulator provides several methods for working with memory:

| Operation | Method | Description |
|-----------|--------|-------------|
| Allocation | `dp.allocate(size)` | Allocates memory of specified size and returns address |
| Reading | `dp.read(address, size)` | Reads raw bytes from memory |
|  | `dp.read_ptr(address)` | Reads pointer-sized value |
|  | `dp.read_str(address, encoding)` | Reads null-terminated string |
| Writing | `dp.write(address, data)` | Writes bytes to memory |
|  | `dp.write_ptr(address, value)` | Writes pointer-sized value |

Sources: [README.md:29](), [README.md:53-55]()

## Calling Functions

One of Dumpulator's primary features is the ability to call functions within the dump:

Function Call Mechanism
```mermaid
sequenceDiagram
    participant "User Code" as User
    participant "Dumpulator" as DP
    participant "Memory Manager" as Mem
    participant "Unicorn Engine" as UC
    
    User->>DP: "call(function_addr, args)"
    DP->>Mem: "Set up arguments"
    DP->>UC: "Start execution"
    UC->>UC: "Execute instructions"
    UC-->>DP: "Handle syscalls/exceptions"
    UC->>DP: "Complete execution"
    DP->>User: "Return result"
```

Example of calling a function:

```python
# Call a function with no arguments
result = dp.call(0x140001000)

# Call a function with arguments
result = dp.call(0x140001000, [arg1, arg2, arg3])

# Example of string decryption
temp_addr = dp.allocate(256)
dp.call(0x140001000, [temp_addr, 0x140017000])
decrypted = dp.read_str(temp_addr)
```

Sources: [README.md:24-31](), [tests/getting-started.py:3-7]()

## Working with Strings

Dumpulator supports reading different string encodings:

```python
# Read ASCII string
ascii_str = dp.read_str(address)

# Read UTF-16 string
utf16_str = dp.read_str(address, encoding='utf-16')

# Limit string length
limited_str = dp.read_str(address, max_len=100)
```

Sources: [README.md:49-55]()

## Execution Control

### Starting and Controlling Execution

You can control execution at a granular level:

```python
# Start at current instruction pointer
dp.start(dp.regs.rip)

# Start at specific address
dp.start(0x140001000)

# Execute code between addresses
dp.start(begin=start_addr, end=end_addr)
```

Example of executing just a function prolog:

```python
prolog_start = 0x00007FFFC81C06C0
prolog_end = 0x00007FFFC81C06D6 + 7  # End of SUB RSP instruction

dp.regs.rcx = 0x1337  # Set up argument
dp.start(begin=prolog_start, end=prolog_end)
print(f"rsp: {hex(dp.regs.rsp)}")  # Check stack pointer
```

Sources: [README.md:42-43](), [README.md:61-87]()

### Tracing Execution

For debugging or analysis, enable tracing:

```python
dp = Dumpulator("path/to/your.dmp", trace=True)
dp.start(dp.regs.rip)
```

This creates a trace file (`your.dmp.trace`) with detailed information about executed instructions.

Sources: [README.md:38-46]()

## Working with Structures

Dumpulator provides a clean way to work with Windows structures:

Structure Usage Flow
```mermaid
flowchart TD
    A["Define Structure Class"] --> B["Instantiate Structure"]
    B --> C["Set Field Values"]
    B --> D["Read from Memory"]
    C --> E["Get Size with Struct.sizeof()"]
    C --> F["Convert to bytes()"]
    F --> G["Write to Memory"]
```

Example of defining and using a structure:

```python
from dumpulator.native import *

# Define structure
class PROCESS_BASIC_INFORMATION(Struct):
    ExitStatus: ULONG
    PebBaseAddress: PVOID
    AffinityMask: KAFFINITY
    BasePriority: KPRIORITY
    UniqueProcessId: ULONG_PTR
    InheritedFromUniqueProcessId: ULONG_PTR

# Create and populate instance
pbi = PROCESS_BASIC_INFORMATION(dp)
pbi.ExitStatus = 259  # STILL_ACTIVE
pbi.PebBaseAddress = dp.peb
pbi.UniqueProcessId = dp.process_id

# Write to memory
addr = dp.allocate(Struct.sizeof(pbi))
dp.write(addr, bytes(pbi))

# Read from memory
pbi_from_memory = PROCESS_BASIC_INFORMATION(dp, addr)
```

Sources: [README.md:162-191]()

## Architecture Support

Dumpulator supports both x86 and x64 architectures:

| Architecture | Register Access | Calling Convention |
|--------------|----------------|------------------|
| x64 | `dp.regs.rax`, `dp.regs.rbx`, etc. | First 4 args in RCX, RDX, R8, R9 |
| x86 | `dp.regs.eax`, `dp.regs.ebx`, etc. | Arguments on stack |

Examples for different architectures:

```python
# x64 example
dp_x64 = Dumpulator("StringEncryptionFun_x64.dmp")
dp_x64.call(0x140001000, [temp_addr, 0x140017000])

# x86 example
dp_x86 = Dumpulator("StringEncryptionFun_x86.dmp")
dp_x86.call(0x401000, [temp_addr, 0x413000])
```

Sources: [tests/getting-started.py:3-7](), [tests/getting-started32.py:3-7]()

## Practical Examples

### String Decryption Example

A common use case is to decrypt strings from malware:

```python
from dumpulator import Dumpulator

dp = Dumpulator("StringEncryptionFun_x64.dmp")
temp_addr = dp.allocate(256)  # Buffer for decrypted string
dp.call(0x140001000, [temp_addr, 0x140017000])  # Call decryption function
decrypted = dp.read_str(temp_addr)
print(f"decrypted: '{decrypted}'")
```

Sources: [README.md:24-31](), [tests/getting-started.py:3-7]()

### Custom Syscall Implementation Workflow

Syscall Implementation Flow
```mermaid
flowchart TD
    A["Import Required Modules"] --> B["Define Function with @syscall Decorator"]
    B --> C["Implement Function Body"]
    C --> D["Return NTSTATUS Value"]
    
    E["Hook Existing Syscall"] --> F["Import Original from ntsyscalls"]
    F --> G["Implement Custom Logic"]
    G --> H["Call Original When Needed"]
    
    subgraph "Syscall Registration Process"
        B --> I["Function Added to Syscall Table"]
        I --> J["Hook Added to Unicorn Engine"]
        J --> K["Called During Emulation"]
    end
```

For detailed examples on implementing syscalls, see [Custom Syscall Implementation](#4.3).

Sources: [README.md:91-158]()

## Best Practices

1. **Use the `quiet` parameter** for scripts to reduce log spam
2. **Enable tracing** when debugging unexpected behaviors
3. **Allocate sufficient memory** for string operations and buffers
4. **Check return values** from syscalls to ensure proper emulation
5. **Use custom syscalls** to implement missing functionality or modify behavior

Sources: [README.md:81-87](), [README.md:38-46]()

---

