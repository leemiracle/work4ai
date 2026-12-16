<!-- source: DeepWiki mcp.deepwiki.com · repo qilingframework/qiling · page 7 Advanced Features · fetched 2026-11-16 -->

# Advanced Features

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitmodules](.gitmodules)
- [qiling/extensions/coverage/formats/drcov.py](qiling/extensions/coverage/formats/drcov.py)
- [qiling/extensions/coverage/formats/history.py](qiling/extensions/coverage/formats/history.py)
- [qiling/extensions/multitask.py](qiling/extensions/multitask.py)
- [qiling/loader/dos.py](qiling/loader/dos.py)
- [qiling/os/dos/dos.py](qiling/os/dos/dos.py)
- [qiling/os/dos/interrupts/__init__.py](qiling/os/dos/interrupts/__init__.py)
- [qiling/os/dos/interrupts/int10.py](qiling/os/dos/interrupts/int10.py)
- [qiling/os/dos/interrupts/int13.py](qiling/os/dos/interrupts/int13.py)
- [qiling/os/dos/interrupts/int15.py](qiling/os/dos/interrupts/int15.py)
- [qiling/os/dos/interrupts/int16.py](qiling/os/dos/interrupts/int16.py)
- [qiling/os/dos/interrupts/int19.py](qiling/os/dos/interrupts/int19.py)
- [qiling/os/dos/interrupts/int1a.py](qiling/os/dos/interrupts/int1a.py)
- [qiling/os/dos/interrupts/int20.py](qiling/os/dos/interrupts/int20.py)
- [qiling/os/dos/interrupts/int21.py](qiling/os/dos/interrupts/int21.py)
- [qiling/os/qnx/qnx.py](qiling/os/qnx/qnx.py)
- [qiling/profiles/dos.ql](qiling/profiles/dos.ql)
- [tests/test_android.py](tests/test_android.py)
- [tests/test_elf_multithread.py](tests/test_elf_multithread.py)
- [tests/test_history.py](tests/test_history.py)
- [tests/test_macho.py](tests/test_macho.py)
- [tests/test_qnx.py](tests/test_qnx.py)

</details>



This page explores the advanced features that enhance Qiling Framework's capabilities beyond basic binary emulation. These features enable more complex analysis scenarios and provide additional functionality for specialized use cases. For basic emulation capabilities, refer to the [Core Architecture](#2) page.

## Multithreading Support

Qiling Framework provides robust multithreading support, allowing the emulation of concurrent execution in target binaries. This capability is essential for analyzing thread-based applications, networking code, and modern software that leverages parallel execution.

### Architecture Overview

```mermaid
flowchart TD
    subgraph "Multithreading Architecture"
        QilingInstance["Qiling Instance"] --> MultiTaskUnicorn
        MultiTaskUnicorn --> |"schedules"| Task1["Thread/Task 1"]
        MultiTaskUnicorn --> |"schedules"| Task2["Thread/Task 2"]
        MultiTaskUnicorn --> |"schedules"| TaskN["Thread/Task N"]
        
        Task1 --> |"executes on"| SharedEmulator["Shared Emulation Engine"]
        Task2 --> |"executes on"| SharedEmulator
        TaskN --> |"executes on"| SharedEmulator
        
        subgraph "Scheduler Components"
            MultiTaskUnicorn --> NestedCounter["NestedCounter"]
            MultiTaskUnicorn --> TaskManagement["Task Management"]
            TaskManagement --> |"creates"| UnicornTask["UnicornTask"]
            UnicornTask --> |"saves/restores"| Context["Task Context"]
        end
    end
```

Sources: [qiling/extensions/multitask.py:152-391](), [tests/test_elf_multithread.py:71-183]()

### Enabling Multithreading

To enable multithreaded emulation, simply pass the `multithread=True` parameter when creating a Qiling instance:

```python
ql = Qiling([binary_path], rootfs_path, multithread=True)
```

Multithreading is implemented in Qiling using a cooperative multitasking approach with gevent for task scheduling. This allows the framework to emulate threading behavior across various architectures.

### Implementation Details

Qiling's multithreading relies on the following key components:

- **MultiTaskUnicorn**: Extends the Unicorn emulator to support concurrent task execution
- **UnicornTask**: Represents a separate execution thread with its own context
- **Task Scheduling**: Uses gevent to manage task scheduling and context switching

When multithreading is enabled, Qiling creates separate execution contexts for each thread, handling context switching and resource sharing appropriately.

```mermaid
sequenceDiagram
    participant App as "Application Code"
    participant Qiling as "Qiling Framework"
    participant MTUC as "MultiTaskUnicorn"
    participant Tasks as "Thread Tasks"
    participant Unicorn as "Unicorn Engine"
    
    App->>Qiling: Create with multithread=True
    Qiling->>MTUC: Initialize MultiTaskUnicorn
    
    App->>Qiling: ql.run()
    
    Qiling->>MTUC: tasks_start()
    
    loop Thread Scheduling
        MTUC->>Tasks: schedule thread
        Tasks->>Unicorn: execute instructions
        
        alt Thread creates new thread
            Tasks->>MTUC: task_create()
            MTUC-->>Tasks: assign task ID
        end
        
        alt Thread blocks or yields
            Tasks->>MTUC: yield control
            MTUC->>Tasks: schedule next thread
        end
    end
    
    MTUC->>Qiling: emulation complete
    Qiling->>App: return control
```

Sources: [qiling/extensions/multitask.py:20-120](), [qiling/extensions/multitask.py:283-303]()

### Architecture Support

Multithreading is supported across all major architectures in Qiling:

| Architecture | Supported | Tested |
|--------------|-----------|--------|
| x86          | ✓         | ✓      |
| x86-64       | ✓         | ✓      |
| ARM          | ✓         | ✓      |
| ARM64        | ✓         | ✓      |
| MIPS32 (BE)  | ✓         | ✓      |
| MIPS32 (LE)  | ✓         | ✓      |
| ARM BE       | ✓         | Limited|

Sources: [tests/test_elf_multithread.py:71-203]()

### Network and Thread Interaction

Multithreading is particularly useful for emulating network services that require concurrent connections. Qiling supports TCP, UDP, and HTTP server emulation with multithreading:

```python
# Example of running a multithreaded HTTP server emulation
def picohttpd():
    ql = Qiling(['/path/to/httpd', 'port'], '/rootfs', multithread=True)
    ql.run()

picohttpd_thread = threading.Thread(target=picohttpd, daemon=True)
picohttpd_thread.start()
```

Sources: [tests/test_elf_multithread.py:546-637]()

## Code Coverage and Analysis

Qiling provides extensible code coverage tracking capabilities to help analysts understand execution paths and assist with vulnerability research.

### Coverage Architecture

```mermaid
flowchart TD
    subgraph "Coverage Collection Architecture"
        QilingInstance["Qiling Instance"] --> CoverageExtensions["Coverage Extensions"]
        
        CoverageExtensions --> HistoryCoverage["History Coverage"]
        CoverageExtensions --> DrCoverage["DynamoRIO Coverage (drcov)"]
        
        HistoryCoverage --> |"hook_block/hook_code"| BlockExecutionHook["Block/Instruction Hook"]
        DrCoverage --> |"hook_block"| BlockExecutionHook
        
        BlockExecutionHook --> CaptureBlockExecution["Capture Execution"]
        
        CaptureBlockExecution --> FilterAndAnalyze["Filter and Analyze"]
        FilterAndAnalyze --> |"get_ins_only_lib()"| LibrarySpecificCoverage["Library-Specific Coverage"]
        FilterAndAnalyze --> |"get_ins_exclude_lib()"| ExcludeLibraryCoverage["Application-Only Coverage"]
        
        LibrarySpecificCoverage --> Visualization["Coverage Visualization"]
        ExcludeLibraryCoverage --> Visualization
    end
```

Sources: [qiling/extensions/coverage/formats/history.py:13-168](), [qiling/extensions/coverage/formats/drcov.py:21-64]()

### Using History-Based Coverage

The History extension provides a way to track executed instructions or basic blocks during emulation:

```python
from qiling.extensions.coverage.formats.history import History

ql = Qiling(['/path/to/binary'], '/rootfs')
history = History(ql)

# Configure to track basic blocks or instructions
history.track_block_coverage()  # For basic blocks
# OR
history.track_instruction_coverage()  # For individual instructions

ql.run()

# Filter coverage to specific libraries
libc_instructions = history.get_ins_only_lib(".*libc.so.*")
app_instructions = history.get_ins_exclude_lib(".*libc.so.*")
```

The History class provides several useful methods for analyzing coverage:

| Method | Description |
|--------|-------------|
| `track_block_coverage()` | Track basic blocks execution |
| `track_instruction_coverage()` | Track individual instruction execution |
| `get_ins_only_lib(libs)` | Get instructions executed in specific libraries |
| `get_ins_exclude_lib(libs)` | Get instructions excluding specific libraries |
| `get_mem_map_from_addr(ins)` | Get memory map containing a specific instruction |
| `clear_history()` | Clear current execution history |

Sources: [qiling/extensions/coverage/formats/history.py:21-168](), [tests/test_history.py:10-127]()

### DynamoRIO Coverage Format

Qiling also supports the DynamoRIO coverage format (drcov), which is compatible with popular coverage visualization tools like Lighthouse:

```python
from qiling.extensions.coverage.formats.drcov import QlDrCoverage

ql = Qiling(['/path/to/binary'], '/rootfs')
coverage = QlDrCoverage(ql)
coverage.activate()

ql.run()

# Save coverage to a file in drcov format
coverage.dump_coverage('coverage.drcov')
coverage.deactivate()
```

The drcov format records:
- Module information (base addresses, paths)
- Basic block execution data (module ID, start address, size)

Sources: [qiling/extensions/coverage/formats/drcov.py:13-64]()

## Additional Operating System Support

Qiling extends its emulation capabilities to several specialized operating systems beyond mainstream ones.

### DOS Emulation

Qiling provides comprehensive DOS emulation with support for DOS interrupts, memory models, and filesystem operations.

```mermaid
flowchart TD
    subgraph "DOS Emulation Architecture"
        DOSQl["QlOsDos Class"] --> InterruptHandler["Interrupt Handler"]
        DOSQl --> MemoryModel["DOS Memory Model"]
        DOSQl --> DiskEmulation["Disk Emulation"]
        
        InterruptHandler --> INT10["INT 10h (Video)"]
        InterruptHandler --> INT13["INT 13h (Disk)"]
        InterruptHandler --> INT15["INT 15h (System)"]
        InterruptHandler --> INT16["INT 16h (Keyboard)"]
        InterruptHandler --> INT1A["INT 1Ah (Timer)"]
        InterruptHandler --> INT21["INT 21h (DOS Functions)"]
        
        DiskEmulation --> DiskMapping["Disk Mapping"]
        DiskEmulation --> SectorAccess["Sector Access"]
        
        MemoryModel --> SegmentRegisters["Segment:Offset Addressing"]
    end
```

Sources: [qiling/os/dos/dos.py:33-122](), [qiling/os/dos/interrupts/__init__.py:19-35]()

DOS emulation allows running legacy 16-bit DOS applications with support for:

- Video output (INT 10h)
- Keyboard input (INT 16h)
- Disk operations (INT 13h)
- File operations (INT 21h)
- Timer and date services (INT 1Ah)
- Memory and system services (INT 15h)

Example usage:

```python
ql = Qiling(['path/to/dos_program.DOS_COM'], '/rootfs')
ql.run()
```

Supported DOS file formats:
- `.DOS_COM` - Plain DOS COM files
- `.DOS_EXE` - DOS executables with headers
- `.DOS_MBR` - Master Boot Records

Sources: [qiling/loader/dos.py:36-119](), [qiling/profiles/dos.ql:1-13]()

### QNX Support

Qiling provides emulation support for QNX, a real-time operating system:

```python
ql = Qiling(['path/to/qnx_binary'], '/rootfs')
ql.run()
```

QNX support includes:
- QNX-specific syscall handling
- Thread local storage
- Connection management for QNX message passing
- CPU page and system page emulation

Sources: [qiling/os/qnx/qnx.py:23-141](), [tests/test_qnx.py:17-77]()

### Android Emulation

Qiling supports Android application and library emulation with features specific to the Android environment:

```python
env = {
    'ANDROID_DATA': '/data',
    'ANDROID_ROOT': '/system'
}

ql = Qiling(['path/to/android_binary'], '/rootfs', env=env, multithread=True)
ql.run()
```

Android support includes:
- Proper environment variable setup
- Fake `/proc/self/maps` implementation
- JNI (Java Native Interface) support
- Android-specific memory management customizations

Sources: [tests/test_android.py:47-80]()

## Cross-Platform Emulation

One of Qiling's most powerful advanced features is cross-platform emulation, allowing binaries to be run on non-native platforms.

```mermaid
flowchart TD
    subgraph "Cross-Platform Emulation"
        Binary["Target Binary"] --> QilingFramework["Qiling Framework"]
        QilingFramework --> Translators["Architecture Translators"]
        QilingFramework --> OSEmulation["OS API Emulation"]
        
        Translators --> X86["x86/x64 Emulation"]
        Translators --> ARM["ARM/ARM64 Emulation"]
        Translators --> MIPS["MIPS Emulation"]
        Translators --> Others["Other Architectures"]
        
        OSEmulation --> WindowsEmulation["Windows Emulation"]
        OSEmulation --> LinuxEmulation["Linux Emulation"]
        OSEmulation --> MacOSEmulation["macOS Emulation"]
        OSEmulation --> SpecializedOS["Specialized OS (DOS, QNX, etc.)"]
        
        X86 --> |"Can run on"| AnyPlatform["Any Host Platform"]
        ARM --> |"Can run on"| AnyPlatform
        MIPS --> |"Can run on"| AnyPlatform
        Others --> |"Can run on"| AnyPlatform
    end
```

Qiling enables many powerful cross-platform scenarios:
- Emulating Windows PE executables on Linux
- Running ARM64 binaries on x86 hosts
- Executing macOS binaries on non-Apple hardware
- Running Android binaries without an Android device

Sources: [tests/test_macho.py:20-32]()

## Summary

Qiling Framework's advanced features extend its capabilities beyond basic emulation, enabling sophisticated analysis of complex software. Through multithreading support, code coverage analysis, and specialized OS emulation, Qiling provides a comprehensive toolkit for security researchers, reverse engineers, and software analysts.

These features make Qiling particularly valuable for:
- Analyzing multi-threaded network applications
- Performing fuzzing with coverage guidance
- Working with legacy or specialized operating systems
- Emulating software across different hardware and OS boundaries

---

