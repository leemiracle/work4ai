<!-- source: DeepWiki mcp.deepwiki.com · repo qilingframework/qiling · page 8 Practical Usage · fetched 2026-11-16 -->

# Practical Usage

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitmodules](.gitmodules)
- [docs/DLLX8664.txt](docs/DLLX8664.txt)
- [examples/hello_x8664_windows_customapi.py](examples/hello_x8664_windows_customapi.py)
- [examples/hello_x86_linux_fake_urandom.py](examples/hello_x86_linux_fake_urandom.py)
- [examples/sality.py](examples/sality.py)
- [examples/simple_efi_x8664.py](examples/simple_efi_x8664.py)
- [examples/src/linux/Makefile](examples/src/linux/Makefile)
- [examples/src/linux/fetch_urandom.c](examples/src/linux/fetch_urandom.c)
- [examples/src/linux/sleep_hello.c](examples/src/linux/sleep_hello.c)
- [qiling/os/qnx/qnx.py](qiling/os/qnx/qnx.py)
- [tests/test_android.py](tests/test_android.py)
- [tests/test_elf.py](tests/test_elf.py)
- [tests/test_elf_multithread.py](tests/test_elf_multithread.py)
- [tests/test_macho.py](tests/test_macho.py)
- [tests/test_pe.bat](tests/test_pe.bat)
- [tests/test_pe.py](tests/test_pe.py)
- [tests/test_pe_sys.py](tests/test_pe_sys.py)
- [tests/test_qnx.py](tests/test_qnx.py)
- [tests/test_uefi.py](tests/test_uefi.py)
- [tests/test_windows_debugger.py](tests/test_windows_debugger.py)

</details>



This page provides concrete examples and instructions for using the Qiling Framework in real-world scenarios. It covers the essential operations you'll need to emulate binaries across different platforms, hook functions, manipulate memory, and analyze program behavior.

## Basic Emulation

At its core, using Qiling involves loading a binary, configuring the emulation environment, and running the emulation.

### Loading and Running Binaries

The most basic way to use Qiling is to create an instance with a binary path and a rootfs directory, then run it:

```python
from qiling import Qiling
from qiling.const import QL_VERBOSE

# Create a Qiling instance
ql = Qiling(["path/to/binary"], "path/to/rootfs", verbose=QL_VERBOSE.DEBUG)

# Run the emulation
ql.run()
```

This pattern appears throughout the test files:

Sources: [tests/test_elf.py:28-33](), [tests/test_pe.py:71-73]()

### Configuring Emulation Environment

You can customize the emulation environment with various parameters:

```python
# Set environment variables
env = {
    "ANDROID_DATA": "/data",
    "ANDROID_ROOT": "/system"
}

# Use a configuration profile
profile = {'OS64': {'mmap_address': 0x68000000}}

# Enable multithread support for multithreaded applications
ql = Qiling(
    ["path/to/binary"], 
    "path/to/rootfs", 
    env=env,
    profile=profile,
    verbose=QL_VERBOSE.DEBUG,
    multithread=True
)
```

Sources: [tests/test_android.py:56-61](), [tests/test_elf_multithread.py:80-81]()

### Controlling Execution Flow

You can control where emulation starts and stops:

```python
# Run from specific start to end addresses
ql.run(begin=0x4053B2, end=0x4055FA)

# Use the stop parameter to determine when emulation should stop
ql = Qiling(["path/to/binary"], "path/to/rootfs", stop=QL_STOP.STACK_POINTER)

# Hook an address to stop emulation at a specific point
def stop_execution(ql):
    ql.emu_stop()

ql.hook_address(stop_execution, 0x40EFFB)
```

Sources: [tests/test_elf.py:59](), [tests/test_pe.py:287-288](), [examples/sality.py:177-178]()

## Emulation Workflow

The typical emulation workflow in Qiling follows these steps:

```mermaid
flowchart TD
    A["Initialize Qiling\nInstance"] --> B["Configure\nEmulation Settings"]
    B --> C["Set Up Hooks"]
    C --> D["Run Emulation"]
    D --> E["Analyze Results"]
    
    subgraph "Configuration Options"
        B1["Rootfs Path"] --> B
        B2["Environment Variables"] --> B
        B3["Verbosity Level"] --> B
        B4["Multithread Support"] --> B
    end
    
    subgraph "Hook Types"
        C1["System Call Hooks"] --> C
        C2["API Function Hooks"] --> C
        C3["Memory Access Hooks"] --> C
        C4["Address Hooks"] --> C
    end
    
    subgraph "Execution Control"
        D1["Full Execution"] --> D
        D2["Start/End Addresses"] --> D
        D3["Stop Conditions"] --> D
    end
    
    subgraph "Analysis"
        E1["Memory Inspection"] --> E
        E2["Register State"] --> E
        E3["Execution Trace"] --> E
    end
```

Sources: [tests/test_elf.py](), [tests/test_pe.py](), [examples/sality.py]()

## Hooking and Instrumentation

Hooking is one of Qiling's most powerful features, allowing you to intercept and modify the execution at various points.

### Hooking System Calls

You can intercept system calls to monitor or modify their behavior:

```python
def my_write(ql, fd, buf, count):
    # Custom implementation for the write syscall
    if fd == 1:  # stdout
        data = ql.mem.read(buf, count)
        print(f"STDOUT: {data}")
    return count  # Return value for the syscall

# Hook the 'write' syscall
ql.os.set_syscall("write", my_write)
```

You can also specify when the hook should be triggered:

```python
# Hook before the syscall executes
ql.os.set_syscall("write", on_write_enter, QL_INTERCEPT.ENTER)

# Hook after the syscall executes
ql.os.set_syscall("write", on_write_exit, QL_INTERCEPT.EXIT)
```

Sources: [tests/test_elf.py:145-147](), [tests/test_elf_multithread.py:74-75]()

### Hooking API Functions

Similarly, you can hook API functions in user-mode libraries:

```python
from qiling.os.windows.fncc import *

@winsdkapi(cc=CDECL, params={
    "str": STRING
})
def my_puts(ql, address, params):
    print(f"Puts: {params['str']}")
    return len(params["str"])  # Return value for the function

# Hook the 'puts' function
ql.os.set_api("puts", my_puts)
```

Sources: [examples/hello_x8664_windows_customapi.py:14-22](), [tests/test_pe.py:377-387]()

### Hooking Specific Addresses

You can hook specific memory addresses to execute custom code when they're reached:

```python
def hook_address_callback(ql):
    print(f"Reached address: 0x{ql.arch.regs.arch_pc:x}")
    # Optional: stop emulation
    ql.emu_stop()

# Hook a specific address
ql.hook_address(hook_address_callback, 0x4053B2)
```

Sources: [tests/test_elf.py:49-50](), [examples/sality.py:176-178]()

### Hook Types and Interception Points

Qiling supports different types of hooks and interception points:

```mermaid
flowchart TD
    A["Binary Execution"] --> B["Hook Points"]
    
    B --> C1["System Call Hook"]
    B --> C2["API Function Hook"]
    B --> C3["Memory Access Hook"]
    B --> C4["Address Hook"]
    
    C1 --> D1["ENTER\n(Before execution)"]
    C1 --> D2["CALL\n(Replace function)"]
    C1 --> D3["EXIT\n(After execution)"]
    
    C2 --> D1
    C2 --> D2
    C2 --> D3
    
    D1 --> E["Continue\nExecution"]
    D2 --> E
    D3 --> E
```

Sources: [tests/test_elf.py:145-147](), [examples/hello_x8664_windows_customapi.py:42-44]()

## Memory Operations

### Reading and Writing Memory

You can read from and write to the emulated memory:

```python
# Read memory
data = ql.mem.read(0x1000, 100)  # Read 100 bytes at address 0x1000

# Write memory
ql.mem.write(0x2000, b'\xff\xfe\xfd\xfc')  # Write bytes at address 0x2000
```

Sources: [tests/test_elf.py:152-155]()

### Mapping Memory

Create new memory regions:

```python
# Map memory: address, size, [info]
ql.mem.map(0x1000, 0x1000)
```

Sources: [tests/test_elf.py:151]()

### Searching Memory

Search for patterns in memory:

```python
# Search for byte pattern
addresses = ql.mem.search(b"\x4f\x53\x06\x0d")

# Search with regular expressions
import re
addresses = ql.mem.search(re.compile(b"\x09\x53(\x0f|\x1a|\x04)[^\x0d]"))
```

Sources: [tests/test_elf.py:159-759]()

## Binary Patching

You can patch the binary during emulation:

```python
# Patch a specific address with new code
ql.patch(0x0000000000000575, b'qiling\x00', target='libpatch_test.so')
```

This is useful for bypassing checks or modifying behavior without changing the original binary.

Sources: [tests/test_elf.py:31]()

## File System Operations

### Custom File Handlers

Create custom file handlers to control file operations:

```python
class Fake_urandom(QlFsMappedObject):
    def read(self, size):
        return b"\x01" * size  # Return fixed data for /dev/urandom
    
    def fstat(self):
        return -1
    
    def close(self):
        return 0

# Map a virtual file to a custom handler
ql.add_fs_mapper("/dev/urandom", Fake_urandom())
```

Sources: [examples/hello_x86_linux_fake_urandom.py:12-22](), [tests/test_elf.py:446-455]()

### Mapping Virtual to Real Files

Map a virtual file path to a file on the host system:

```python
# Use the host system's /dev/urandom
ql.add_fs_mapper("/dev/urandom", "/dev/urandom")
```

Sources: [tests/test_elf.py:626]()

## State Management

### Saving and Restoring State

Save the emulation state at a specific point and restore it later:

```python
# Save state
ql.save(reg=True, cpu_context=True, snapshot="snapshot.bin")

# Restore state
ql.restore(snapshot="snapshot.bin")
```

Sources: [tests/test_elf.py:84-96]()

## Advanced Features

### Multithread Support

Enable multithread support for applications that use threading:

```python
ql = Qiling(["path/to/binary"], "path/to/rootfs", multithread=True)
```

Sources: [tests/test_elf_multithread.py:80-81]()

### Network Emulation

Qiling can emulate network operations, allowing for analysis of binaries that use networking features:

```python
# Example of TCP/UDP server binary emulation
ql = Qiling(["path/to/tcp_server", "20000"], "path/to/rootfs", multithread=True)
```

Sources: [tests/test_elf_multithread.py:214-218]()

### Debugging Integration

Integrate with debuggers for interactive analysis:

```python
# Enable GDB server
ql = Qiling(["path/to/binary"], "path/to/rootfs")
ql.debugger = "gdb:127.0.0.1:9996"
ql.run()
```

Sources: [tests/test_windows_debugger.py:43-45]()

## Practical Use Cases

Qiling is versatile and can be applied to numerous security research and reverse engineering tasks:

```mermaid
flowchart TD
    A["Qiling Framework"] --> B["Malware Analysis"]
    A --> C["Vulnerability Research"]
    A --> D["Cross-Platform Testing"]
    A --> E["Reverse Engineering"]
    A --> F["IoT/Embedded Analysis"]
    
    subgraph "Malware Analysis"
        B --> B1["API/Syscall Monitoring"]
        B --> B2["Environment Simulation"]
        B --> B3["Anti-Evasion Techniques"]
    end
    
    subgraph "Vulnerability Research"
        C --> C1["Memory Access Monitoring"]
        C --> C2["Input Fuzzing"]
        C --> C3["Memory Sanitization"]
    end
    
    subgraph "Cross-Platform Testing"
        D --> D1["Multiple Architecture Support"]
        D --> D2["Multiple OS Support"]
    end
    
    subgraph "Reverse Engineering"
        E --> E1["Code Flow Analysis"]
        E --> E2["Function Identification"]
    end
    
    subgraph "IoT/Embedded Analysis"
        F --> F1["Firmware Emulation"]
        F --> F2["Hardware Simulation"]
    end
```

Sources: [examples/sality.py](), [tests/test_elf.py](), [tests/test_pe.py]()

### Malware Analysis

Analyze malware behavior in a controlled environment:

```python
# Hook API functions commonly used by malware
def monitor_api(ql, address, params):
    print(f"Suspicious API call: {params}")
    return address, params

ql.os.set_api("CreateFile", monitor_api, QL_INTERCEPT.ENTER)
ql.os.set_api("WriteFile", monitor_api, QL_INTERCEPT.ENTER)
ql.os.set_api("RegOpenKey", monitor_api, QL_INTERCEPT.ENTER)

# Use different profiles to test behavior in different environments
ql = Qiling(["malware.bin"], "rootfs/windows", profile="profiles/windows_admin.ql")
```

Sources: [tests/test_pe.py:179-181]()

### Vulnerability Research

Instrument binaries to detect vulnerabilities:

```python
# Enable memory sanitization for vulnerability detection
from qiling.extensions.sanitizers.heap import QlSanitizedMemoryHeap

def enable_sanitized_heap(ql):
    heap = QlSanitizedMemoryHeap(ql, ql.os.heap, fault_rate=0)
    
    # Set handlers for different memory issues
    heap.oob_handler = lambda *args: print("Out-of-bounds read detected")
    heap.bo_handler = lambda *args: print("Buffer overflow/underflow detected")
    heap.bad_free_handler = lambda *args: print("Double free or bad free detected")
    heap.uaf_handler = lambda *args: print("Use-after-free detected")
    
    ql.os.heap = heap
```

Sources: [tests/test_uefi.py:28-40]()

## Emulation Architecture Summary

The following diagram illustrates how different components interact during binary emulation with Qiling:

```mermaid
flowchart TD
    A["Binary & Rootfs"] --> B["Qiling Instance"]
    
    B --> C["Loader"]
    C --> C1["Load Binary"]
    C --> C2["Map Memory"]
    C --> C3["Resolve Imports"]
    
    B --> D["Operating System Layer"]
    D --> D1["Syscall Handlers"]
    D --> D2["API Emulation"]
    D --> D3["File System"]
    D --> D4["Memory Management"]
    
    B --> E["Architecture Layer"]
    E --> E1["Register Access"]
    E --> E2["Instruction Emulation"]
    
    B --> F["Hooking System"]
    F --> F1["Syscall Hooks"]
    F --> F2["API Hooks"]
    F --> F3["Memory Hooks"]
    F --> F4["Code Hooks"]
    
    B --> G["Execution Engine"]
    G --> G1["Run"]
    G --> G2["Step"]
    G --> G3["Continue"]
    
    G --> H["Analysis Results"]
```

Sources: [tests/test_elf.py](), [tests/test_pe.py](), [examples/sality.py]()

## Conclusion

This page has demonstrated the core practical uses of Qiling Framework, from basic binary emulation to advanced hooking, memory manipulation, and analysis techniques. For specific use cases, refer to the subsections [Emulating Binaries](#8.1) and [Hooking and Instrumentation](#8.2), which provide more detailed examples.

Qiling's versatility makes it an invaluable tool for security researchers, reverse engineers, and malware analysts who need to understand binary behavior across different platforms and architectures without the constraints of native execution.

---

