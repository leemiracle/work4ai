<!-- source: DeepWiki mcp.deepwiki.com · repo qilingframework/qiling · page 5 OS Emulation · fetched 2026-11-16 -->

# OS Emulation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [qiling/loader/elf.py](qiling/loader/elf.py)
- [qiling/loader/loader.py](qiling/loader/loader.py)
- [qiling/loader/macho.py](qiling/loader/macho.py)
- [qiling/loader/pe.py](qiling/loader/pe.py)
- [qiling/os/freebsd/freebsd.py](qiling/os/freebsd/freebsd.py)
- [qiling/os/linux/linux.py](qiling/os/linux/linux.py)
- [qiling/os/macos/macos.py](qiling/os/macos/macos.py)
- [qiling/os/macos/syscall.py](qiling/os/macos/syscall.py)
- [qiling/os/os.py](qiling/os/os.py)
- [qiling/os/posix/posix.py](qiling/os/posix/posix.py)
- [qiling/os/utils.py](qiling/os/utils.py)
- [qiling/os/windows/const.py](qiling/os/windows/const.py)
- [qiling/os/windows/dlls/advapi32.py](qiling/os/windows/dlls/advapi32.py)
- [qiling/os/windows/dlls/kernel32/fileapi.py](qiling/os/windows/dlls/kernel32/fileapi.py)
- [qiling/os/windows/dlls/kernel32/libloaderapi.py](qiling/os/windows/dlls/kernel32/libloaderapi.py)
- [qiling/os/windows/dlls/kernel32/memoryapi.py](qiling/os/windows/dlls/kernel32/memoryapi.py)
- [qiling/os/windows/dlls/kernel32/processenv.py](qiling/os/windows/dlls/kernel32/processenv.py)
- [qiling/os/windows/dlls/kernel32/sysinfoapi.py](qiling/os/windows/dlls/kernel32/sysinfoapi.py)
- [qiling/os/windows/dlls/kernel32/tlhelp32.py](qiling/os/windows/dlls/kernel32/tlhelp32.py)
- [qiling/os/windows/dlls/kernel32/winbase.py](qiling/os/windows/dlls/kernel32/winbase.py)
- [qiling/os/windows/dlls/kernel32/winnls.py](qiling/os/windows/dlls/kernel32/winnls.py)
- [qiling/os/windows/dlls/kernel32/winnt.py](qiling/os/windows/dlls/kernel32/winnt.py)
- [qiling/os/windows/dlls/msvcrt.py](qiling/os/windows/dlls/msvcrt.py)
- [qiling/os/windows/dlls/ntdll.py](qiling/os/windows/dlls/ntdll.py)
- [qiling/os/windows/dlls/ntoskrnl.py](qiling/os/windows/dlls/ntoskrnl.py)
- [qiling/os/windows/dlls/shell32.py](qiling/os/windows/dlls/shell32.py)
- [qiling/os/windows/dlls/user32.py](qiling/os/windows/dlls/user32.py)
- [qiling/os/windows/dlls/wsock32.py](qiling/os/windows/dlls/wsock32.py)
- [qiling/os/windows/fncc.py](qiling/os/windows/fncc.py)
- [qiling/os/windows/registry.py](qiling/os/windows/registry.py)
- [qiling/os/windows/structs.py](qiling/os/windows/structs.py)
- [qiling/os/windows/utils.py](qiling/os/windows/utils.py)
- [qiling/os/windows/windows.py](qiling/os/windows/windows.py)

</details>



OS Emulation is a core component of the Qiling Framework that provides a virtual operating system environment for emulated binaries. It handles system calls, file operations, API emulation, and other operating system services that allow binaries to execute as if they were running on their native operating system. This page explains how OS emulation is implemented across different supported operating systems within the Qiling Framework.

For information about specific architectures, see [Supported Architectures](#3).

## OS Emulation Architecture

The OS emulation system is built around a hierarchy of classes that provide specialized support for different operating systems while sharing common functionality through inheritance.

```mermaid
classDiagram
    class "QlOs" {
        +run()
        +stop()
        +call()
        +set_api()
        +resolve_fcall_params()
        +utils: QlOsUtils
        +path: QlOsPath
        +fs_mapper: QlFsMapper
    }
    
    class "QlOsPosix" {
        +type = QL_OS.POSIX
        +syscall_abi: QlSyscallABI
        +set_syscall()
        +load_syscall()
        +fd: QlFileDes
    }
    
    class "QlOsLinux" {
        +type = QL_OS.LINUX
        +setup_procfs()
        +futexm: QlLinuxFutexManagement
    }
    
    class "QlOsMacos" {
        +type = QL_OS.MACOS
        +ev_manager: QlMacOSEvManager
        +policy_manager: QlMacOSPolicy
    }
    
    class "QlOsFreebsd" {
        +type = QL_OS.FREEBSD
    }
    
    class "QlOsWindows" {
        +type = QL_OS.WINDOWS
        +handle_manager: HandleManager
        +registry_manager: RegistryManager
        +hook_winapi()
    }
    
    QlOs <|-- QlOsPosix
    QlOsPosix <|-- QlOsLinux
    QlOsPosix <|-- QlOsMacos
    QlOsPosix <|-- QlOsFreebsd
    QlOs <|-- QlOsWindows
```

Sources:
- [qiling/os/os.py:24-280]()
- [qiling/os/posix/posix.py:48-266]()
- [qiling/os/linux/linux.py:26-193]()
- [qiling/os/windows/windows.py:33-222]()
- [qiling/os/macos/macos.py:24-193]()
- [qiling/os/freebsd/freebsd.py:16-42]()

## Base OS Implementation

The `QlOs` class provides foundational OS functionality that is common across all supported operating systems:

```mermaid
graph TD
    subgraph "QlOs Core Components"
        A["QlOs"] --> B["stdin/stdout/stderr\nstream management"]
        A --> C["Function call resolution"]
        A --> D["OS API hooking"]
        A --> E["Virtual filesystem mapping"]
        A --> F["Parameter resolving"]
        A --> G["Function call handling"]
    end
```

The base OS class initializes essential components:

- Standard I/O streams
- Function call mechanism
- File system mapping
- Parameter resolvers for API calls
- Utilities for OS operations

Sources:
- [qiling/os/os.py:24-146]()
- [qiling/os/os.py:160-222]()

## OS-Specific Implementations

### POSIX-Based Operating Systems

POSIX-based operating systems (Linux, macOS, FreeBSD) share common syscall handling mechanisms through the `QlOsPosix` class:

```mermaid
classDiagram
    class "QlOsPosix" {
        +syscall_abi: QlSyscallABI
        +load_syscall()
        +set_syscall()
        +fd: QlFileDes
        +pid: int
        +uid/gid/euid/egid: int
    }
    
    class "QlFileDes" {
        +__getitem__(idx)
        +__setitem__(idx, val)
        +save()/restore()
    }
    
    class "Syscall Handling" {
        +syscall_mapper
        +posix_syscall_hooks
    }
    
    QlOsPosix --> QlFileDes : uses
    QlOsPosix --> "Syscall Handling" : implements
```

Key features of POSIX emulation:

- File descriptor management
- Syscall dispatch table
- User/group ID emulation
- Process environment variables
- POSIX error handling

Sources:
- [qiling/os/posix/posix.py:48-266]()
- [qiling/os/posix/posix.py:166-254]()

#### Linux Specifics

Linux OS emulation builds on the POSIX base with Linux-specific features:

- Architecture-specific syscall handling
- Thread management
- Procfs virtual filesystem implementation
- Advanced Linux-specific APIs

Sources:
- [qiling/os/linux/linux.py:26-193]()

#### macOS Specifics

macOS OS emulation extends the POSIX base with:

- Mach-O binary support
- Event management system
- Policy management
- Kernel extension (kext) support

Sources:
- [qiling/os/macos/macos.py:24-193]()
- [qiling/loader/macho.py:17-35]()

### Windows OS Emulation

Windows OS emulation is significantly different from POSIX systems:

```mermaid
graph TD
    subgraph "QlOsWindows Components"
        A["QlOsWindows"] --> B["Handle Manager"]
        A --> C["Registry Manager"]
        A --> D["Thread Manager"]
        A --> E["Windows API Hooking"]
        A --> F["DLL Loading"]
        A --> G["PE Binary Support"]
        A --> H["Clipboard"]
    end
```

Key features of Windows emulation:

- Windows API hooking
- DLL loading and function resolution
- Registry emulation
- Handle management
- Thread and process management
- Structured exception handling

Sources:
- [qiling/os/windows/windows.py:33-222]()
- [qiling/os/windows/structs.py:16-545]()
- [qiling/loader/pe.py:68-393]()

## Syscall Handling

A core function of OS emulation is syscall handling, which translates system calls from the emulated binary to the host system or emulates them directly.

### POSIX Syscall Handling

POSIX syscalls are handled through a mapping mechanism:

```mermaid
sequenceDiagram
    participant Binary as "Emulated Binary"
    participant Arch as "Architecture Layer"
    participant Syscall as "Syscall ABI"
    participant Handler as "Syscall Handler"
    participant OS as "OS Implementation"
    
    Binary->>Arch: Execute syscall instruction
    Arch->>Syscall: Trigger syscall hook
    Syscall->>Syscall: Extract syscall ID
    Syscall->>Handler: Map ID to handler function
    Handler->>OS: Execute syscall implementation
    OS->>Handler: Return result
    Handler->>Syscall: Set return value
    Syscall->>Binary: Continue execution
```

Key components:

1. **Syscall ABI**: Extracts syscall number and parameters
2. **Syscall Mapper**: Maps syscall numbers to handler functions
3. **Syscall Hooks**: Allow intercepting syscalls before/after execution
4. **Handler Functions**: Implement the actual syscall functionality

Sources:
- [qiling/os/posix/posix.py:166-254]()
- [qiling/os/linux/linux.py:137-193]()

### Windows API Handling

Windows API calls are handled through a different mechanism:

```mermaid
sequenceDiagram
    participant Binary as "Emulated Binary"
    participant Loader as "PE Loader"
    participant Hook as "API Hook"
    participant DLL as "DLL Implementation"
    participant OS as "QlOsWindows"
    
    Binary->>Loader: Call imported API
    Loader->>Hook: Trigger API hook
    Hook->>DLL: Find API implementation
    DLL->>OS: Execute API function
    OS->>DLL: Return result
    DLL->>Hook: Set return value
    Hook->>Binary: Continue execution
```

Key components:

1. **Import Tables**: Track imported functions
2. **API Hooks**: Intercept API calls
3. **DLL Implementations**: Provide API functionality
4. **Function Call Convention**: Handle parameter passing

Sources:
- [qiling/os/windows/windows.py:172-197]()
- [qiling/os/windows/dlls/kernel32/fileapi.py:214-326]()
- [qiling/os/windows/fncc.py:17-30]()

## File System Emulation

The file system emulation component provides a virtual filesystem that maps between the host system and the emulated environment.

```mermaid
classDiagram
    class "QlOs" {
        +path: QlOsPath
        +fs_mapper: QlFsMapper
    }
    
    class "QlOsPath" {
        +virtual_to_host_path()
        +host_to_virtual_path()
        +transform_to_real_path()
        +is_safe_host_path()
    }
    
    class "QlFsMapper" {
        +open()
        +create_empty_file()
        +file_exists()
        +has_mapping()
        +add_mapping()
    }
    
    QlOs --> QlOsPath : uses
    QlOs --> QlFsMapper : uses
```

Files can be:
- Real files on the host system
- Virtual files only existing in the emulated environment
- Hybrid files with custom handlers

Sources:
- [qiling/os/os.py:45-52]()
- [qiling/os/windows/dlls/kernel32/fileapi.py:214-326]()

## API Hooking and Emulation

One of the most important aspects of OS emulation is API hooking, which allows the framework to intercept and handle API calls.

### Windows API Emulation

Windows API functions are implemented across various DLL modules:

- **kernel32.dll**: Core Windows functionality
- **advapi32.dll**: Advanced API functions
- **user32.dll**: User interface functions
- **ntdll.dll**: Native API functions
- **shell32.dll**: Shell functions

Each DLL module implements a set of API functions that can be called by the emulated binary.

Sources:
- [qiling/os/windows/dlls/kernel32/fileapi.py:214-326]()
- [qiling/os/windows/dlls/kernel32/winbase.py:17-108]()
- [qiling/os/windows/dlls/kernel32/libloaderapi.py:15-51]()
- [qiling/os/windows/dlls/ntdll.py:21-164]()
- [qiling/os/windows/dlls/user32.py:13-80]()

### POSIX API Emulation

POSIX systems implement syscalls directly instead of using API hooking:

```mermaid
flowchart TD
    A["Syscall Instruction"] --> B["Syscall Handler"]
    B --> C{"Syscall Type"}
    C -->|File Operation| D["File Handlers"]
    C -->|Process Control| E["Process Handlers"]
    C -->|Memory Management| F["Memory Handlers"]
    C -->|Network| G["Network Handlers"]
```

Sources:
- [qiling/os/posix/posix.py:166-254]()
- [qiling/os/linux/linux.py:137-193]()

## OS-Specific Features

Each OS implementation provides unique features specific to that operating system.

### Windows Features

- **Registry Emulation**: Emulates the Windows registry
- **Handle Management**: Manages Windows handles for resources
- **DLL Loading**: Loads and manages DLLs
- **Windows Structures**: Implements Windows-specific data structures

Sources:
- [qiling/os/windows/registry.py:27-265]()
- [qiling/os/windows/structs.py:16-545]()
- [qiling/os/windows/dlls/kernel32/libloaderapi.py:15-51]()

### Linux Features

- **Procfs Emulation**: Emulates the /proc filesystem
- **Linux Syscalls**: Implements Linux-specific syscalls
- **Thread Management**: Handles Linux threading

Sources:
- [qiling/os/linux/linux.py:123-135]()
- [qiling/loader/elf.py:68-209]()

### macOS Features

- **Mach Ports**: Implements Mach port mechanism
- **Kernel Extensions**: Supports loading kernel extensions
- **macOS Event Management**: Handles macOS-specific events

Sources:
- [qiling/os/macos/macos.py:24-193]()
- [qiling/loader/macho.py:17-35]()

## Integration with Loaders

OS emulation works closely with binary loaders to create a complete execution environment.

```mermaid
flowchart TD
    A["Binary File"] --> B["Loader"]
    B --> C["Parse Binary Format"]
    C --> D["Allocate Memory"]
    D --> E["Load Segments/Sections"]
    E --> F["Resolve Imports"]
    F --> G["Prepare OS Environment"]
    G --> H["Begin Execution"]
    
    subgraph "OS Emulation"
        G
        H
        I["Handle Syscalls"]
        J["Provide OS Services"]
    end
    
    H --> I
    I --> J
    J --> H
```

Each OS works with specific loader types:

- **Windows**: PE loader
- **Linux**: ELF loader
- **macOS**: Mach-O loader

Sources:
- [qiling/loader/elf.py:68-209]()
- [qiling/loader/pe.py:68-393]()
- [qiling/loader/macho.py:17-35]()
- [qiling/loader/loader.py:21-41]()

## System Call Tables

Different operating systems use different system call tables:

| OS Type | Syscall Implementation | Base File |
|---------|------------------------|-----------|
| Linux   | Linux syscall table    | qiling/os/linux/linux.py |
| Windows | Windows API table      | qiling/os/windows/windows.py |
| macOS   | macOS syscall table    | qiling/os/macos/macos.py |
| FreeBSD | FreeBSD syscall table  | qiling/os/freebsd/freebsd.py |

Each operating system maps syscall numbers to implementation functions that provide the actual functionality.

Sources:
- [qiling/os/posix/posix.py:166-254]()
- [qiling/os/windows/windows.py:172-197]()

## Cross-OS Compatibility

Qiling's OS emulation layer is designed to provide cross-platform compatibility:

```mermaid
graph TD
    subgraph "Cross-OS Compatibility"
        A["Binary for OS A"] --> B["Qiling Framework"]
        C["Binary for OS B"] --> B
        D["Binary for OS C"] --> B
        B --> E["OS A Emulation"]
        B --> F["OS B Emulation"]
        B --> G["OS C Emulation"]
        E --> H["Host System"]
        F --> H
        G --> H
    end
```

This allows binaries from different operating systems to be executed on a single host system, enabling cross-platform analysis and testing.

Sources:
- [qiling/os/os.py:24-280]()
- [qiling/os/posix/posix.py:48-266]()
- [qiling/os/windows/windows.py:33-222]()

## Conclusion

The OS Emulation system in Qiling Framework provides a flexible and powerful mechanism for emulating different operating systems. By implementing syscalls, API functions, and OS-specific features, it creates a complete virtual environment for executing binary files across different architectures and platforms.

Sources:
- [qiling/os/os.py:24-280]()
- [qiling/os/posix/posix.py:48-266]()
- [qiling/os/linux/linux.py:26-193]()
- [qiling/os/windows/windows.py:33-222]()
- [qiling/os/macos/macos.py:24-193]()
- [qiling/os/freebsd/freebsd.py:16-42]()

---

