<!-- source: DeepWiki mcp.deepwiki.com · repo angr/angr · extra page OS Abstraction (SimOS) and Environment Plugins · fetched 2026-11-16 -->

# OS Abstraction (SimOS) and Environment Plugins

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [angr/procedures/cgc/receive.py](angr/procedures/cgc/receive.py)
- [angr/procedures/cgc/transmit.py](angr/procedures/cgc/transmit.py)
- [angr/procedures/libc/gets.py](angr/procedures/libc/gets.py)
- [angr/procedures/linux_kernel/cwd.py](angr/procedures/linux_kernel/cwd.py)
- [angr/procedures/posix/chroot.py](angr/procedures/posix/chroot.py)
- [angr/procedures/posix/select.py](angr/procedures/posix/select.py)
- [angr/simos/cgc.py](angr/simos/cgc.py)
- [angr/simos/linux.py](angr/simos/linux.py)
- [angr/simos/simos.py](angr/simos/simos.py)
- [angr/simos/windows.py](angr/simos/windows.py)
- [angr/state_plugins/cgc.py](angr/state_plugins/cgc.py)
- [angr/state_plugins/filesystem.py](angr/state_plugins/filesystem.py)
- [angr/state_plugins/libc.py](angr/state_plugins/libc.py)
- [angr/state_plugins/log.py](angr/state_plugins/log.py)
- [angr/state_plugins/posix.py](angr/state_plugins/posix.py)
- [angr/storage/file.py](angr/storage/file.py)
- [angr/storage/memory_mixins/paged_memory/stack_allocation_mixin.py](angr/storage/memory_mixins/paged_memory/stack_allocation_mixin.py)
- [docs/advanced-topics/file_system.rst](docs/advanced-topics/file_system.rst)
- [tests/analyses/cfg/test_cfg_mips_n32.py](tests/analyses/cfg/test_cfg_mips_n32.py)
- [tests/procedures/posix/test_chroot.py](tests/procedures/posix/test_chroot.py)
- [tests/simos/test_linux.py](tests/simos/test_linux.py)
- [tests/state_plugins/test_filesystem.py](tests/state_plugins/test_filesystem.py)

</details>



This page details how angr abstracts operating system environments using `SimOS` subclasses and various state plugins. It covers the specific implementations for Linux, Windows, and CGC, as well as the `posix`, `filesystem`, and `libc` state plugins that manage environment-specific data. Additionally, it touches upon heap models used in symbolic execution.

## SimOS Subclasses

The `SimOS` class [angr/simos/simos.py:26-33]() serves as the base for OS-specific configurations within angr. It provides a common interface for setting up the project's global settings, such as `SimProcedure` hooks and handling unresolvable jump/call targets. Specific operating systems extend `SimOS` to implement their unique environment characteristics.

```mermaid
graph TD
    A[SimOS] --> B[SimUserland]
    B --> C[SimLinux]
    B --> D[SimCGC]
    A --> E[SimWindows]
    A --> F[JavaVM]
```
Sources: [angr/simos/simos.py:26-33]()

### SimLinux

`SimLinux` [angr/simos/linux.py:26-31]() provides OS-specific configuration for Unix-like operating systems. It initializes the syscall library to `L["linux"][0]` [angr/simos/linux.py:34](), sets up loader-related addresses and hooks, and configures TLS (Thread Local Storage) objects. It also handles architecture-specific syscall ABIs.

Key functionalities include:
*   **Loader Hooks**: Hooks `_dl_rtld_lock_recursive`, `_dl_rtld_unlock_recursive`, `_dl_initial_error_catch_tsd`, and `_vsyscall` [angr/simos/linux.py:59-68]().
*   **Weak Symbol Hooks**: Ensures critical functions like `__tls_get_addr` and `_dl_get_tls_static_info` are hooked with their respective `SimProcedure` implementations [angr/simos/linux.py:71-75]().
*   **TLS Setup**: Initializes TLS objects and packs specific values into thread pointers for architectures like AMD64 and X86 [angr/simos/linux.py:105-117]().
*   **Syscall ABIs**: Determines the appropriate syscall ABIs based on the project's architecture [angr/simos/linux.py:129-143]().

The `state_blank` method [angr/simos/simos.py:91-163]() in `SimOS` (and thus inherited by `SimLinux`) initializes a blank `SimState`, setting up the stack, permissions, and handling `stdin`/`stdout`/`stderr`. `SimLinux` specifically pre-grows the stack during state initialization [tests/simos/test_linux.py:31-34]().

Sources: [angr/simos/linux.py:26-31](), [angr/simos/linux.py:34](), [angr/simos/linux.py:59-68](), [angr/simos/linux.py:71-75](), [angr/simos/linux.py:105-117](), [angr/simos/linux.py:129-143](), [angr/simos/simos.py:91-163](), [tests/simos/test_linux.py:31-34]()

### SimWindows

`SimWindows` [angr/simos/windows.py:40-45]() provides the environment for the Windows Win32 subsystem. It loads Win32 API definitions and sets up specific Windows-related symbols and hooks.

Key functionalities include:
*   **Win32 API Definitions**: Loads `win32api_definitions` [angr/simos/windows.py:48]().
*   **Exception Handling**: Hooks `KiUserExceptionDispatcher` from `ntdll.dll` [angr/simos/windows.py:69-72]().
*   **Symbol Hooks**: Hooks `GetProcAddress`, `LoadLibraryA`, and `LoadLibraryExW` [angr/simos/windows.py:65-67]().
*   **Security Cookie**: Handles Visual Studio security cookies for stack protection [angr/simos/windows.py:28-28]().
*   **Command Line Arguments**: Processes command-line arguments and environment variables, storing them in the state's memory [angr/simos/windows.py:117-168]().

Sources: [angr/simos/windows.py:40-45](), [angr/simos/windows.py:48](), [angr/simos/windows.py:69-72](), [angr/simos/windows.py:65-67](), [angr/simos/windows.py:28-28](), [angr/simos/windows.py:117-168]()

### SimCGC

`SimCGC` [angr/simos/cgc.py:17-23]() configures the environment for the CGC (Cyber Grand Challenge) DECREE platform. It sets up the CGC-specific syscall library and manages the flag page.

Key functionalities include:
*   **Syscall Library**: Uses `L["cgcabi"][0]` as its syscall library [angr/simos/cgc.py:23]().
*   **Stack Allocation**: Pre-allocates stack pages as specified by the CGC ABI [angr/simos/cgc.py:32-42]().
*   **Flag Page**: Maps and initializes the flag page, which can contain concrete or symbolic bytes [angr/simos/cgc.py:44-66]().
*   **CGC Plugin**: Initializes the `SimStateCGC` plugin to track CGC-specific state [angr/simos/cgc.py:48-49]().
*   **Concrete Execution Addresses**: Sets addresses for concrete `transmit`, `receive`, and `random` syscalls for Unicorn engine integration [angr/simos/cgc.py:68-70]().

Sources: [angr/simos/cgc.py:17-23](), [angr/simos/cgc.py:23](), [angr/simos/cgc.py:32-42](), [angr/simos/cgc.py:44-66](), [angr/simos/cgc.py:48-49](), [angr/simos/cgc.py:68-70]()

## State Plugins

`SimState` uses a plugin architecture to manage various aspects of the execution environment. These plugins are attached to a `SimState` instance and provide specialized functionalities.

```mermaid
graph TD
    A[SimState] --> B[SimStatePlugin]
    B --> C[SimSystemPosix]
    B --> D[SimFilesystem]
    B --> E[SimStateLibc]
    B --> F[SimStateCGC]
```
Sources: [angr/state_plugins/plugin.py](), [angr/state_plugins/posix.py:71-75](), [angr/state_plugins/filesystem.py:38-41](), [angr/state_plugins/libc.py:8-11](), [angr/state_plugins/cgc.py:10-13]()

### Posix Plugin (`SimSystemPosix`)

The `SimSystemPosix` plugin [angr/state_plugins/posix.py:71-75]() manages data storage and interaction for POSIX-compliant environments. It handles file descriptors, command-line arguments, environment variables, and process-related information.

Key attributes and functionalities:
*   **File Descriptors (`fd`)**: Stores a mapping of file descriptor numbers to `SimFileDescriptor` objects [angr/state_plugins/posix.py:186]().
*   **Standard Streams**: Manages `stdin`, `stdout`, and `stderr` as `SimPacketsStream` objects [angr/state_plugins/posix.py:166-170]().
*   **Arguments and Environment**: Stores `argc`, `argv`, `environ`, and `auxv` [angr/state_plugins/posix.py:146-149]().
*   **Process Information**: Tracks `pid`, `ppid`, `uid`, and `gid` [angr/state_plugins/posix.py:153-156]().
*   **Break (`brk`)**: Manages the program break for heap allocation [angr/state_plugins/posix.py:151]().
*   **Filesystem Mounts**: Integrates with `SimFilesystem` and can mount special filesystems like `PosixDevFS` (for `/dev`) [angr/state_plugins/posix.py:157](), and `PosixProcFS` (for `/proc`) [angr/state_plugins/posix.py:158]().

Sources: [angr/state_plugins/posix.py:71-75](), [angr/state_plugins/posix.py:186](), [angr/state_plugins/posix.py:166-170](), [angr/state_plugins/posix.py:146-149](), [angr/state_plugins/posix.py:153-156](), [angr/state_plugins/posix.py:151](), [angr/state_plugins/posix.py:157](), [angr/state_plugins/posix.py:158]()

### Filesystem Plugin (`SimFilesystem`)

The `SimFilesystem` plugin [angr/state_plugins/filesystem.py:38-41]() provides an emulated filesystem for the symbolic execution state. It manages files, directories, and mount points.

Key attributes and functionalities:
*   **Path Management**: Handles path normalization (`_normalize_path` [angr/state_plugins/filesystem.py:149-174]()) and resolution (`_resolve_path` [angr/state_plugins/filesystem.py:176-180]()).
*   **Current Working Directory (`cwd`)**: Tracks the current working directory [angr/state_plugins/filesystem.py:62]().
*   **Files and Mountpoints**: Stores a mapping of file paths to `SimFile` objects (`_files`) and mount points to `SimMount` objects (`_mountpoints`) [angr/state_plugins/filesystem.py:70-71]().
*   **`SimFile`**: Represents a file in the filesystem. `SimFile` [angr/storage/file.py:164-167]() subclasses `SimFileBase` [angr/storage/file.py:51-75]() and `DefaultMemory`, allowing it to store content and handle read/write operations.
    *   `SimFileBase` defines common file attributes like `name`, `ident`, `writable`, `seekable`, and `concrete` [angr/storage/file.py:81-86]().
    *   `SimFile` can be initialized with `content` and `size`, and its behavior can be influenced by `has_end` and `seekable` flags [angr/storage/file.py:169-175]().
*   **`SimHostFilesystem`**: A specialized `SimFilesystem` that mirrors the host's filesystem, allowing symbolic execution to interact with real files.

Sources: [angr/state_plugins/filesystem.py:38-41](), [angr/state_plugins/filesystem.py:149-174](), [angr/state_plugins/filesystem.py:176-180](), [angr/state_plugins/filesystem.py:62](), [angr/state_plugins/filesystem.py:70-71](), [angr/storage/file.py:164-167](), [angr/storage/file.py:51-75](), [angr/storage/file.py:81-86](), [angr/storage/file.py:169-175]()

### Libc Plugin (`SimStateLibc`)

The `SimStateLibc` plugin [angr/state_plugins/libc.py:8-11]() tracks various libc-related state, such as heap allocation and string manipulation limits.

Key attributes:
*   **Heap Location**: `heap_location` (though commented out in the provided snippet, it's a common concept for heap management).
*   **String Limits**: `max_str_len`, `max_strtol_len`, `max_memcpy_size`, `max_buffer_size` [angr/simos/cgc.py:72-75]() (example from `SimCGC` setting these values).

Sources: [angr/state_plugins/libc.py:8-11](), [angr/simos/cgc.py:72-75]()

### CGC Plugin (`SimStateCGC`)

The `SimStateCGC` plugin [angr/state_plugins/cgc.py:10-13]() is specific to the CGC environment and manages its unique state.

Key attributes and functionalities:
*   **Allocation Base**: `allocation_base` tracks the base address for memory allocations [angr/state_plugins/cgc.py:32]().
*   **Time**: `time` for tracking execution time [angr/state_plugins/cgc.py:33]().
*   **Input/Output Strings**: `input_strings` and `output_strings` for managing program I/O [angr/state_plugins/cgc.py:37-38]().
*   **Flag Bytes**: `flag_bytes` stores the content of the CGC flag page [angr/state_plugins/cgc.py:43]().
*   **Sinkholes**: Manages "sinkholes" which are regions of memory that can be reused for allocations, implementing a first-fit strategy in `get_max_sinkhole` [angr/state_plugins/cgc.py:110-139]().

Sources: [angr/state_plugins/cgc.py:10-13](), [angr/state_plugins/cgc.py:32](), [angr/state_plugins/cgc.py:33](), [angr/state_plugins/cgc.py:37-38](), [angr/state_plugins/cgc.py:43](), [angr/state_plugins/cgc.py:110-139]()

## Heap Models

Heap models are crucial for accurately simulating memory allocation and deallocation. While not explicitly a single plugin, heap management is often integrated into OS-specific `SimOS` subclasses or dedicated state plugins.

*   **`SimSystemPosix`**: Manages the program break (`brk`) [angr/state_plugins/posix.py:151]() for simple heap allocation.
*   **`SimStateCGC`**: Implements a "sinkhole" mechanism for heap management, allowing reuse of freed memory regions [angr/state_plugins/cgc.py:110-152](). This is a custom heap model specific to the CGC platform.
*   **Stack Allocation Mixin**: The `StackAllocationMixin` [angr/storage/memory_mixins/paged_memory/stack_allocation_mixin.py:13-15]() is a memory mixin that handles automatic allocation for a stack region based on `stack_end` and `stack_size` parameters. It pre-allocates stack pages and checks for stack collisions or exhaustion [angr/storage/memory_mixins/paged_memory/stack_allocation_mixin.py:33-72]().

Sources: [angr/state_plugins/posix.py:151](), [angr/state_plugins/cgc.py:110-152](), [angr/storage/memory_mixins/paged_memory/stack_allocation_mixin.py:13-15](), [angr/storage/memory_mixins/paged_memory/stack_allocation_mixin.py:33-72]()

---

