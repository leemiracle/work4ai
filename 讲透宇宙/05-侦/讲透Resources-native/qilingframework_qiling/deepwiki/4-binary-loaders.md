<!-- source: DeepWiki mcp.deepwiki.com · repo qilingframework/qiling · page 4 Binary Loaders · fetched 2026-11-16 -->

# Binary Loaders

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/DLLX8664.txt](docs/DLLX8664.txt)
- [examples/hello_x8664_windows_customapi.py](examples/hello_x8664_windows_customapi.py)
- [examples/sality.py](examples/sality.py)
- [examples/simple_efi_x8664.py](examples/simple_efi_x8664.py)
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
- [qiling/os/windows/dlls/kernel32/libloaderapi.py](qiling/os/windows/dlls/kernel32/libloaderapi.py)
- [qiling/os/windows/dlls/kernel32/processenv.py](qiling/os/windows/dlls/kernel32/processenv.py)
- [qiling/os/windows/dlls/kernel32/winnt.py](qiling/os/windows/dlls/kernel32/winnt.py)
- [qiling/os/windows/windows.py](qiling/os/windows/windows.py)
- [tests/test_elf.py](tests/test_elf.py)
- [tests/test_pe.bat](tests/test_pe.bat)
- [tests/test_pe.py](tests/test_pe.py)
- [tests/test_pe_sys.py](tests/test_pe_sys.py)
- [tests/test_uefi.py](tests/test_uefi.py)
- [tests/test_windows_debugger.py](tests/test_windows_debugger.py)

</details>



The Binary Loaders module in the Qiling Framework is responsible for parsing and loading different executable formats into emulated memory, preparing them for execution. This component bridges the gap between static binary files on disk and their runtime representation in memory, handling tasks like parsing file formats, memory mapping, relocation, import resolution, and environment setup.

For information about actual OS emulation after loading, see [OS Emulation](#5).

## Overview of Binary Loaders

Qiling supports multiple binary formats across different architectures and operating systems. Each loader is specialized for a specific binary format but shares common functionality through the base `QlLoader` class.

```mermaid
classDiagram
    class QlLoader {
        +ql: Qiling
        +env: dict
        +argv: list
        +images: list
        +skip_exit_check: bool
        +run()
        +get_image_by_name()
        +find_containing_image()
        +save()
        +restore()
    }
    
    class Image {
        +base: int
        +end: int
        +path: str
    }
    
    QlLoader --> Image: "manages"
    
    QlLoader <|-- QlLoaderELF
    QlLoader <|-- QlLoaderPE
    QlLoader <|-- QlLoaderMACHO
    QlLoader <|-- QlLoaderUEFI
    
    class QlLoaderELF {
        +load_with_ld()
        +load_driver()
        +seg_perm_to_uc_prot()
        +lkm_get_init()
        +lkm_dynlinker()
    }
    
    class QlLoaderPE {
        +libcache: QlPeCache
        +load_dll()
        +init_teb()
        +init_peb()
        +init_ldr_data()
        +init_imports()
        +init_exports()
    }
    
    class QlLoaderMACHO {
        +dyld_path
        +kext_name
        +loadMacho()
        +loadDriver()
    }
    
    class QlLoaderUEFI {
        +load_driver()
        +load_image()
        +install_configuration_table()
    }
```

Sources: [qiling/loader/loader.py:13-64](), [qiling/loader/elf.py](), [qiling/loader/pe.py](), [qiling/loader/macho.py]()

## Common Loader Components

All Qiling loaders derive from the `QlLoader` base class, which provides:

1. **Image Management**: Tracking of loaded binaries in memory
2. **Lookup Functions**: Methods to find loaded modules by address or name
3. **State Management**: Save and restore capability for the loader state
4. **Base Functionality**: Common operations needed by all loader types

Each binary is represented as an `Image` that contains:
- Base address in memory
- End address in memory
- Original file path on host system

```mermaid
sequenceDiagram
    participant User as "User Code"
    participant Qiling as "Qiling Core"
    participant Loader as "Binary Loader"
    participant OS as "OS Layer"
    participant Mem as "Memory Manager"
    
    User->>Qiling: Initialize(path, rootfs)
    Qiling->>Loader: Determine loader type
    Loader->>Loader: Parse binary format
    Loader->>Mem: Map memory regions
    Loader->>Loader: Process relocations
    Loader->>Loader: Resolve imports
    Loader->>Qiling: Return entry point
    
    User->>Qiling: run()
    Qiling->>OS: Initialize OS components
    Qiling->>Qiling: Start emulation at entry point
```

Sources: [qiling/loader/loader.py:22-64]()

## The Loading Process

The loading process varies depending on the specific binary format, but generally follows these steps:

1. **Binary Parsing**: The binary file is parsed to extract segments, sections, and metadata
2. **Memory Mapping**: Memory regions are allocated and mapped according to the binary format
3. **Segment Loading**: Binary contents are copied into memory
4. **Relocation**: Addresses are adjusted if the binary is loaded at a base address different from its preferred one
5. **Import Resolution**: External references are resolved to their actual addresses
6. **Entry Point Determination**: The execution entry point is identified
7. **Environment Setup**: Stack, heap, and other execution environment components are initialized

## Supported Binary Formats

### ELF (Executable and Linkable Format)

The ELF loader handles binaries for Linux, FreeBSD, and other UNIX-like systems.

#### Key Features

- Supports executables, shared objects, and drivers
- Handles ELF relocations
- Sets up auxiliary vectors for program execution
- Supports interpreter loading (dynamic linker)
- Maps program segments with appropriate permissions

#### Loading Process

```mermaid
flowchart TD
    A["Parse ELF Header"] --> B["Determine ELF Type"]
    B --> C1["Executable (ET_EXEC)"]
    B --> C2["Shared Object (ET_DYN)"]
    B --> C3["Relocatable (ET_REL)"]
    
    C1 --> D["Map LOAD Segments"]
    C2 --> D
    C3 --> E["Load Driver"]
    
    D --> F["Load Interpreter\n(if present)"]
    F --> G["Setup Stack\nand Environment"]
    E --> G
    
    G --> H["Setup System Calls"]
    H --> I["Determine\nEntry Point"]
```

Sources: [qiling/loader/elf.py:68-149](), [qiling/loader/elf.py:149-285](), [qiling/loader/elf.py:423-593]()

### PE (Portable Executable)

The PE loader handles Windows executables and DLLs.

#### Key Features

- Loads Windows executables and libraries
- Resolves imports between modules
- Initializes Windows-specific structures (TEB, PEB, LDR data)
- Supports DLL loading and linking
- Handles command line and environment variables

#### Loading Process

```mermaid
flowchart TD
    A["Parse PE Header"] --> B["Determine Base Address"]
    B --> C["Map PE Sections"]
    C --> D["Initialize Windows Structures"]
    
    D --> D1["Init TEB"]
    D --> D2["Init PEB"]
    D --> D3["Init LDR Data"]
    
    D1 --> E["Load Required DLLs"]
    D2 --> E
    D3 --> E
    
    E --> F["Process Imports"]
    F --> G["Process Exports"]
    G --> H["Call DllMain\n(for DLLs)"]
```

Sources: [qiling/loader/pe.py:666-714](), [qiling/loader/pe.py:69-266](), [qiling/loader/pe.py:342-398]()

### Mach-O (Mach Object)

The Mach-O loader handles macOS and iOS binaries.

#### Key Features

- Supports macOS applications
- Handles kernel extensions (kexts)
- Sets up macOS-specific memory regions like commpage
- Supports both regular applications and drivers

#### Loading Process

```mermaid
flowchart TD
    A["Parse Mach-O Header"] --> B["Determine Binary Type"]
    B --> C1["Application"]
    B --> C2["Kernel Extension"]
    
    C1 --> D1["Load Mach-O Segments"]
    C2 --> D2["Load Driver"]
    
    D1 --> E1["Setup Dyld\n(Dynamic Linker)"]
    D2 --> E2["Setup Kernel\nEnvironment"]
    
    E1 --> F["Setup Stack\nand Environment"]
    E2 --> F
    F --> G["Determine\nEntry Point"]
```

Sources: [qiling/loader/macho.py:70-153]()

## Integration with Qiling Framework

The binary loaders are integrated with the Qiling Framework in several key ways:

1. **Memory Management**: Loaders use the memory manager to map binary sections
2. **OS Emulation**: Loaders prepare the execution environment for the OS layer
3. **Architecture Support**: Loaders handle architecture-specific requirements
4. **Function Hooking**: Loaders add hooks for API emulation and system calls

```mermaid
flowchart LR
    subgraph "Qiling Framework"
        A["User Code"] --> B["Qiling Core"]
        B --> C["Binary Loader"]
        C --> D["Memory Manager"]
        C --> E["OS Layer"]
        C --> F["Architecture Layer"]
        
        C --> C1["ELF Loader"]
        C --> C2["PE Loader"]
        C --> C3["Mach-O Loader"]
        C --> C4["UEFI Loader"]
        
        E --> E1["Linux"]
        E --> E2["Windows"]
        E --> E3["macOS"]
        E --> E4["FreeBSD"]
        
        F --> F1["x86/x64"]
        F --> F2["ARM/ARM64"]
        F --> F3["MIPS"]
        F --> F4["Others"]
    end
```

Sources: [qiling/loader/loader.py](), [qiling/os/linux/linux.py](), [qiling/os/windows/windows.py](), [qiling/os/macos/macos.py](), [qiling/os/freebsd/freebsd.py]()

## Special Features

### Dynamic Loading

All loaders support loading additional modules during execution:

- **Windows**: Uses `LoadLibrary` API to load DLLs on demand
- **Linux/UNIX**: Uses dynamic linker (`dlopen`) to load shared objects
- **macOS**: Supports framework and dylib loading

### Caching

PE loader includes a caching mechanism (`QlPeCache`) to improve performance for frequently loaded DLLs:

```python
# PE Loader caching mechanism
class QlPeCacheEntry(NamedTuple):
    ba: int                   # Base address
    data: bytearray           # Memory data
    cmdlines: Sequence        # Command line entries
    import_symbols: MutableMapping[int, dict]  # Import symbols
    import_table: MutableMapping[Union[str, int], int]  # Import table
```

Sources: [qiling/loader/pe.py:33-66](), [qiling/os/windows/dlls/kernel32/libloaderapi.py:175-191]()

### Symbol Resolution

Loaders handle symbol resolution differently:

- **ELF**: Uses ELF sections and symbol tables
- **PE**: Uses Import Address Table (IAT) and Export Table
- **Mach-O**: Uses symbol tables and binding information

Here's an example of how the PE loader resolves imported functions:

```mermaid
sequenceDiagram
    participant App as "Application"
    participant PE as "PE Loader"
    participant IAT as "Import Address Table"
    participant DLL as "Loaded DLL"
    participant ET as "Export Table"
    
    App->>PE: Call GetProcAddress("function")
    PE->>IAT: Look up in import table
    IAT->>DLL: Find DLL that exports function
    DLL->>ET: Look up in export table
    ET->>PE: Return function address
    PE->>App: Return address to application
```

Sources: [qiling/os/windows/dlls/kernel32/libloaderapi.py:125-175](), [qiling/loader/pe.py:242-265](), [qiling/loader/elf.py:423-593]()

## Conclusion

The Binary Loaders module is a critical component of the Qiling Framework that enables the loading and preparation of different binary formats for emulation. It provides the necessary bridge between static files and their runtime representation, handling complex tasks like memory mapping, relocations, and symbol resolution.

By supporting multiple binary formats across different architectures and operating systems, the loaders provide the foundation for Qiling's versatile emulation capabilities.

---

