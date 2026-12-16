<!-- source: DeepWiki mcp.deepwiki.com · repo ziglang/zig · page 4 Standard Library · fetched 2026-11-17 -->

# Standard Library

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [lib/std/Progress.zig](lib/std/Progress.zig)
- [lib/std/SemanticVersion.zig](lib/std/SemanticVersion.zig)
- [lib/std/Target.zig](lib/std/Target.zig)
- [lib/std/Target/Query.zig](lib/std/Target/Query.zig)
- [lib/std/builtin.zig](lib/std/builtin.zig)
- [lib/std/fmt.zig](lib/std/fmt.zig)
- [lib/std/fs.zig](lib/std/fs.zig)
- [lib/std/fs/test.zig](lib/std/fs/test.zig)
- [lib/std/heap.zig](lib/std/heap.zig)
- [lib/std/heap/arena_allocator.zig](lib/std/heap/arena_allocator.zig)
- [lib/std/math.zig](lib/std/math.zig)
- [lib/std/math/acos.zig](lib/std/math/acos.zig)
- [lib/std/math/acosh.zig](lib/std/math/acosh.zig)
- [lib/std/math/copysign.zig](lib/std/math/copysign.zig)
- [lib/std/math/float.zig](lib/std/math/float.zig)
- [lib/std/math/signbit.zig](lib/std/math/signbit.zig)
- [lib/std/mem.zig](lib/std/mem.zig)
- [lib/std/mem/Allocator.zig](lib/std/mem/Allocator.zig)
- [lib/std/meta.zig](lib/std/meta.zig)
- [lib/std/os.zig](lib/std/os.zig)
- [lib/std/os/linux/tls.zig](lib/std/os/linux/tls.zig)
- [lib/std/os/windows.zig](lib/std/os/windows.zig)
- [lib/std/os/windows/advapi32.zig](lib/std/os/windows/advapi32.zig)
- [lib/std/os/windows/kernel32.zig](lib/std/os/windows/kernel32.zig)
- [lib/std/os/windows/ntdll.zig](lib/std/os/windows/ntdll.zig)
- [lib/std/os/windows/ws2_32.zig](lib/std/os/windows/ws2_32.zig)
- [lib/std/process.zig](lib/std/process.zig)
- [lib/std/simd.zig](lib/std/simd.zig)
- [lib/std/start.zig](lib/std/start.zig)
- [lib/std/std.zig](lib/std/std.zig)
- [lib/std/unicode.zig](lib/std/unicode.zig)
- [lib/std/zig/LibCDirs.zig](lib/std/zig/LibCDirs.zig)
- [lib/std/zig/system.zig](lib/std/zig/system.zig)
- [lib/std/zig/system/darwin/macos.zig](lib/std/zig/system/darwin/macos.zig)
- [lib/std/zig/target.zig](lib/std/zig/target.zig)
- [src/Builtin.zig](src/Builtin.zig)
- [src/Compilation/Config.zig](src/Compilation/Config.zig)
- [src/Package/Module.zig](src/Package/Module.zig)
- [src/clang_options_data.zig](src/clang_options_data.zig)
- [src/target.zig](src/target.zig)
- [src/tracy.zig](src/tracy.zig)
- [test/behavior/generics.zig](test/behavior/generics.zig)
- [test/behavior/type.zig](test/behavior/type.zig)
- [test/behavior/type_info.zig](test/behavior/type_info.zig)
- [test/llvm_targets.zig](test/llvm_targets.zig)
- [tools/update_clang_options.zig](tools/update_clang_options.zig)

</details>



## Purpose and Scope

The Zig standard library (`lib/std/`) provides a layered architecture of portable abstractions for systems programming. It includes memory management, OS interfaces, file system operations, formatting, metaprogramming utilities, and debugging support. The library is designed with explicit control in mind: allocation is always explicit via the `Allocator` interface, OS operations expose errors as Zig error types, and abstractions can be bypassed when needed.

For compiler-specific functionality including the compilation pipeline and build system, see [Compiler Pipeline](#2) and [Build System](#5). For runtime debugging features provided by the compiler, see [Debugging Support](#4.9).

## Layered Architecture

The standard library is organized into five distinct layers, each building upon the layer below it:

```mermaid
graph TB
    subgraph "Layer 5: Application-Facing"
        FMT["std.fmt<br/>String formatting"]
        DEBUG["std.debug<br/>Stack traces"]
        PROCESS["std.process<br/>Process management"]
        PROGRESS["std.Progress<br/>Terminal UI"]
    end
    
    subgraph "Layer 4: High-Level Abstractions"
        FS["std.fs<br/>Dir, File, AtomicFile"]
        HEAP["std.heap<br/>ArenaAllocator, DebugAllocator"]
        THREAD["std.Thread<br/>Mutex, RwLock"]
        UNICODE["std.unicode<br/>UTF-8, WTF-16LE"]
    end
    
    subgraph "Layer 3: Core Utilities"
        MEM["std.mem<br/>Allocator interface"]
        META["std.meta<br/>@typeInfo wrappers"]
        MATH["std.math<br/>Math functions"]
        BUILTIN["std.builtin<br/>CallingConvention, StackTrace"]
    end
    
    subgraph "Layer 2: OS Abstraction"
        OS["std.os<br/>OS dispatcher"]
        POSIX["std.posix<br/>POSIX wrappers"]
    end
    
    subgraph "Layer 1: Platform-Specific"
        LINUX["std.os.linux<br/>Syscalls"]
        WINDOWS["std.os.windows<br/>ntdll, kernel32"]
        DARWIN["std.os.darwin"]
        WASI["std.os.wasi"]
    end
    
    FMT --> MEM
    FMT --> META
    DEBUG --> FS
    PROCESS --> OS
    
    FS --> OS
    HEAP --> MEM
    HEAP --> OS
    THREAD --> OS
    UNICODE --> MEM
    
    MEM --> BUILTIN
    META --> BUILTIN
    
    OS --> POSIX
    OS --> LINUX
    OS --> WINDOWS
    OS --> DARWIN
    OS --> WASI
    
    POSIX --> LINUX
    POSIX --> DARWIN
```

**Sources:** [lib/std/os.zig:1-206](), [lib/std/mem.zig:1-100](), [lib/std/fs.zig:1-100]()

### Layer Responsibilities

| Layer | Purpose | Key Modules | Characteristics |
|-------|---------|-------------|-----------------|
| Platform-Specific | Raw system interfaces | `std.os.linux`, `std.os.windows`, `std.os.wasi` | Direct syscalls, OS-specific types |
| OS Abstraction | Unified system API | `std.os`, `std.posix` | Error conversion, path encoding handling |
| Core Utilities | Foundation types | `std.mem`, `std.meta`, `std.math` | Zero dependencies, comptime-heavy |
| High-Level Abstractions | Portable APIs | `std.fs`, `std.heap`, `std.Thread` | Cross-platform behavior |
| Application-Facing | Ready-to-use features | `std.fmt`, `std.debug`, `std.process` | Rich functionality |

**Sources:** [lib/std/std.zig:1-150](), [lib/std/os.zig:1-50]()

## Core Module Organization

### Entry Point and Public API

The standard library is accessed via `@import("std")`, which maps to `lib/std/std.zig`. This file exports all public APIs:

```mermaid
graph LR
    STD["std.zig<br/>Re-exports"]
    
    STD --> MEM["mem.zig<br/>Allocator"]
    STD --> FS["fs.zig<br/>Dir, File"]
    STD --> OS["os.zig<br/>OS wrappers"]
    STD --> FMT["fmt.zig<br/>format()"]
    STD --> HEAP["heap.zig<br/>Allocators"]
    STD --> META["meta.zig<br/>Type utilities"]
    STD --> MATH["math.zig<br/>Math functions"]
    STD --> DEBUG["debug.zig<br/>Stack traces"]
    STD --> PROCESS["process.zig<br/>Process ops"]
    STD --> BUILTIN["builtin.zig<br/>Language types"]
    STD --> THREAD["Thread.zig"]
    STD --> PROGRESS["Progress.zig"]
    STD --> TARGET["Target.zig<br/>Target info"]
    STD --> START["start.zig<br/>Program entry"]
```

**Sources:** [lib/std/std.zig:1-150]()

### Memory Management Foundation

The `std.mem.Allocator` interface is the foundation of all memory allocation in the standard library. It uses VTable-based dynamic dispatch for runtime polymorphism:

```mermaid
graph TB
    ALLOCATOR["Allocator (VTable)<br/>ptr: *anyopaque<br/>vtable: *VTable"]
    
    VTABLE["VTable<br/>alloc: fn()<br/>resize: fn()<br/>remap: fn()<br/>free: fn()"]
    
    ARENA["ArenaAllocator"]
    DEBUG_ALLOC["DebugAllocator<br/>(formerly GeneralPurposeAllocator)"]
    PAGE["PageAllocator"]
    FIXED["FixedBufferAllocator"]
    C_ALLOC["c_allocator"]
    
    ALLOCATOR --> VTABLE
    
    ARENA -.implements.-> ALLOCATOR
    DEBUG_ALLOC -.implements.-> ALLOCATOR
    PAGE -.implements.-> ALLOCATOR
    FIXED -.implements.-> ALLOCATOR
    C_ALLOC -.implements.-> ALLOCATOR
    
    ARENA_CHILD["ArenaAllocator.child_allocator"]
    DEBUG_CHILD["DebugAllocator.backing_allocator"]
    
    ARENA --> ARENA_CHILD
    DEBUG_ALLOC --> DEBUG_CHILD
    
    ARENA_CHILD -.uses.-> PAGE
    DEBUG_CHILD -.uses.-> PAGE
```

**Key Types and Functions:**

- `Allocator` struct: VTable-based interface at [lib/std/mem/Allocator.zig:1-50]()
- `alloc()`: Allocate memory for array of type `T`
- `create()`: Allocate memory for single instance of type `T`
- `resize()`: Attempt in-place resize
- `remap()`: Reallocate with potential move
- `free()`: Free previously allocated memory

**Allocator Implementations:**

| Allocator | File | Use Case | Thread-Safe |
|-----------|------|----------|-------------|
| `ArenaAllocator` | [lib/std/heap/arena_allocator.zig]() | Bulk allocation with single free | No |
| `DebugAllocator` | [lib/std/heap/debug_allocator.zig]() | Memory leak detection, safety | No (but wrappable) |
| `PageAllocator` | [lib/std/heap/PageAllocator.zig]() | Direct page-level allocation | Yes |
| `FixedBufferAllocator` | [lib/std/heap/FixedBufferAllocator.zig]() | Fixed buffer, no syscalls | No |
| `c_allocator` | [lib/std/heap.zig:57-118]() | C malloc/free bridge | Yes |

**Sources:** [lib/std/mem.zig:1-100](), [lib/std/mem/Allocator.zig:1-200](), [lib/std/heap.zig:1-100]()

### Core Utilities Module Details

The core utilities layer provides zero-dependency functionality used throughout the standard library:

```mermaid
graph TB
    subgraph "std.mem - Memory Utilities"
        ALLOCATOR_IF["Allocator<br/>VTable interface"]
        ALIGNMENT["Alignment<br/>enum(Log2Int(usize))"]
        MEM_OPS["span(), eql()<br/>copy(), set()"]
        VALIDATION["ValidationAllocator<br/>Interface checking"]
    end
    
    subgraph "std.meta - Type Introspection"
        STRINGTOENUM["stringToEnum()<br/>String to enum"]
        CHILD["Child(), Elem()<br/>Extract child types"]
        SENTINEL["sentinel()<br/>Get sentinel value"]
        TRAILERFLAGS["TrailerFlags<br/>Trailing data"]
    end
    
    subgraph "std.math - Mathematics"
        CONSTANTS["pi, e, tau<br/>Mathematical constants"]
        APPROX["approxEqAbs()<br/>approxEqRel()"]
        CASTOPS["cast(), lossyCast()<br/>Safe casting"]
        MATHFNS["min(), max()<br/>clamp(), abs()"]
    end
    
    subgraph "std.builtin - Language Types"
        STACKTRACE["StackTrace<br/>index, instruction_addresses"]
        CALLINGCONV["CallingConvention<br/>auto, c, naked, inline"]
        ATOMICORDER["AtomicOrder<br/>Memory ordering"]
        OPTMODE["OptimizeMode<br/>Debug, ReleaseFast, etc"]
    end
    
    ALLOCATOR_IF --> ALIGNMENT
    CHILD --> STRINGTOENUM
    APPROX --> CONSTANTS
```

**Sources:** [lib/std/mem.zig:1-300](), [lib/std/meta.zig:1-200](), [lib/std/math.zig:1-150](), [lib/std/builtin.zig:1-250]()

## OS Abstraction Layer

### Multi-Platform Dispatch System

The OS abstraction layer provides a unified interface that dispatches to platform-specific implementations:

```mermaid
graph TB
    USER["User Code"]
    
    OS["std.os<br/>Platform dispatcher<br/>environ, argv"]
    POSIX["std.posix<br/>POSIX wrappers<br/>Error conversion"]
    
    LINUX["std.os.linux<br/>Direct syscalls<br/>SYS enum"]
    WINDOWS["std.os.windows<br/>ntdll, kernel32<br/>NTSTATUS → Error"]
    DARWIN["std.os.darwin<br/>Mach/BSD syscalls"]
    WASI["std.os.wasi<br/>WASI host functions"]
    FREEBSD["std.os.freebsd"]
    
    USER --> OS
    OS --> POSIX
    OS --> LINUX
    OS --> WINDOWS
    OS --> DARWIN
    OS --> WASI
    
    POSIX --> LINUX
    POSIX --> DARWIN
    POSIX --> FREEBSD
    
    WINDOWS_KERNEL32["kernel32.zig<br/>High-level APIs"]
    WINDOWS_NTDLL["ntdll.zig<br/>Low-level APIs"]
    WINDOWS_WS2["ws2_32.zig<br/>Networking"]
    
    WINDOWS --> WINDOWS_NTDLL
    WINDOWS --> WINDOWS_KERNEL32
    WINDOWS --> WINDOWS_WS2
```

**Platform Selection:** At compile time, `builtin.os.tag` determines which platform-specific module is used. Functions in `std.os` typically have platform-specific implementations guarded by `switch (native_os)` blocks.

**Error Conversion:** Each platform converts OS-specific error codes to Zig error types:
- **Linux:** `errno` values → `posix.errno()` → Zig errors
- **Windows:** `NTSTATUS`, `Win32Error` → `unexpectedStatus()`, `unexpectedError()` → Zig errors
- **WASI:** `errno_t` → Zig errors

**Sources:** [lib/std/os.zig:1-206](), [lib/std/os/windows.zig:1-100](), [lib/std/os/windows/kernel32.zig:1-50](), [lib/std/os/windows/ntdll.zig:1-50]()

### Path and Encoding Handling

Different platforms use different path encodings and separators:

| Platform | Encoding | Separator | Max Path |
|----------|----------|-----------|----------|
| Windows | WTF-8 (in Zig), WTF-16LE (system) | `\` or `/` | `windows.PATH_MAX_WIDE * 3 + 1` (32767 bytes) |
| Linux/Unix | Opaque bytes | `/` | `posix.PATH_MAX` (4096) |
| WASI | Valid UTF-8 | `/` | `windows.NAME_MAX * 3` |
| macOS | Opaque bytes (usually UTF-8) | `/` | `posix.PATH_MAX` (1024) |

**Path Constants:**
- `fs.max_path_bytes`: Platform-specific maximum path length [lib/std/fs.zig:54-65]()
- `fs.max_name_bytes`: Maximum filename component length [lib/std/fs.zig:75-91]()

**Windows Path Handling:**
- Zig uses WTF-8 encoding for Windows paths internally [lib/std/os/windows.zig:4-6]()
- System calls convert to/from WTF-16LE using `unicode.wtf16LeToWtf8()` [lib/std/os.zig:100-101]()
- Functions like `OpenFile()` accept `[]const u16` (WTF-16LE) [lib/std/os/windows.zig:74-158]()

**Sources:** [lib/std/fs.zig:40-91](), [lib/std/os/windows.zig:1-100](), [lib/std/unicode.zig:1-50]()

## File System Abstraction

### Directory and File Types

The file system layer provides `Dir` and `File` as the primary abstractions:

```mermaid
graph LR
    subgraph "fs.Dir Operations"
        DIR["Dir<br/>fd: posix.fd_t"]
        DIR_OPEN["openDir()<br/>openFile()<br/>createFile()"]
        DIR_ITER["iterate()<br/>Iterator over entries"]
        DIR_META["access()<br/>stat()<br/>metadata()"]
        DIR_MODIFY["makeDir()<br/>deleteFile()<br/>deleteTree()"]
        DIR_SYMLINK["symLink()<br/>readLink()"]
    end
    
    subgraph "fs.File Operations"
        FILE["File<br/>handle: posix.fd_t"]
        FILE_RW["read(), write()<br/>readAll(), writeAll()"]
        FILE_SEEK["seekTo(), getPos()<br/>getEndPos()"]
        FILE_META["stat(), metadata()<br/>chmod(), setTimes()"]
        FILE_SYNC["sync(), syncAll()"]
        FILE_LOCK["lock(), tryLock()<br/>unlock()"]
    end
    
    subgraph "Special Files"
        ATOMIC["AtomicFile<br/>Atomic write-rename"]
        CWD["cwd()<br/>Current directory"]
    end
    
    DIR --> DIR_OPEN
    DIR --> DIR_ITER
    DIR --> DIR_META
    DIR --> DIR_MODIFY
    DIR --> DIR_SYMLINK
    
    FILE --> FILE_RW
    FILE --> FILE_SEEK
    FILE --> FILE_META
    FILE --> FILE_SYNC
    FILE --> FILE_LOCK
    
    DIR_OPEN --> FILE
```

**Key Functions:**

`Dir` operations [lib/std/fs/Dir.zig]():
- `openDir()`: Open subdirectory, returns `Dir`
- `openFile()`: Open file for reading/writing, returns `File`
- `createFile()`: Create or overwrite file, returns `File`
- `iterate()`: Return iterator over directory entries
- `deleteTree()`: Recursively delete directory
- `symLink()`: Create symbolic link

`File` operations [lib/std/fs/File.zig]():
- `read()`, `write()`: Basic I/O with byte counts
- `readAll()`, `writeAll()`: Convenience wrappers
- `reader()`, `writer()`: Return `std.io.Reader`/`Writer` wrappers
- `seekTo()`, `seekBy()`: Position manipulation
- `stat()`: Get file metadata
- `lock()`: Advisory file locking

**Atomic File Operations:**

`AtomicFile` provides atomic write operations using write-then-rename pattern [lib/std/fs/AtomicFile.zig]():
1. Write to temporary file
2. Sync to disk
3. Rename to final destination
4. Atomicity guaranteed by filesystem rename semantics

**Sources:** [lib/std/fs.zig:1-300](), [lib/std/fs/Dir.zig](), [lib/std/fs/File.zig](), [lib/std/fs/AtomicFile.zig]()

### Platform-Specific File Operations

File operations dispatch to platform-specific implementations:

```mermaid
graph TB
    FS_OP["fs.openFile(), fs.createFile()"]
    
    POSIX_PATH["POSIX path<br/>openat(), openatZ()"]
    WINDOWS_PATH["Windows path<br/>OpenFile()"]
    WASI_PATH["WASI path<br/>path_open()"]
    
    LINUX_SYSCALL["Linux<br/>openat2 or openat<br/>SYS.openat"]
    DARWIN_SYSCALL["Darwin<br/>open$NOCANCEL<br/>fcntl for O_CLOEXEC"]
    WINDOWS_NT["Windows<br/>NtCreateFile<br/>OBJECT_ATTRIBUTES"]
    WASI_FUNC["WASI<br/>fd_prestat_get<br/>path_open"]
    
    FS_OP --> POSIX_PATH
    FS_OP --> WINDOWS_PATH
    FS_OP --> WASI_PATH
    
    POSIX_PATH --> LINUX_SYSCALL
    POSIX_PATH --> DARWIN_SYSCALL
    WINDOWS_PATH --> WINDOWS_NT
    WASI_PATH --> WASI_FUNC
```

**Platform Differences:**

**Linux** [lib/std/os/linux.zig]():
- Uses `openat()` syscall with `O_CLOEXEC` flag by default
- Direct syscall via `syscall6()`
- Error codes converted from `errno` via `linux.getErrno()`

**Windows** [lib/std/os/windows.zig:74-158]():
- Uses `NtCreateFile()` from ntdll
- Paths converted to WTF-16LE
- `OBJECT_ATTRIBUTES` struct for metadata
- Error codes from `NTSTATUS` → Zig errors

**WASI** [lib/std/os/wasi.zig](), [lib/std/fs/wasi.zig]():
- Uses capability-based `fd_prestat_get()` and `path_open()`
- Preopened directories accessed via `wasiCwd()`
- Default preopen FD is 3

**macOS/Darwin** [lib/std/os/darwin.zig]():
- Uses BSD `open()` syscall
- Requires separate `fcntl()` call to set `FD_CLOEXEC`
- Special handling for `F.GETPATH` to get file paths [lib/std/os.zig:103-117]()

**Sources:** [lib/std/os.zig:59-186](), [lib/std/os/windows.zig:74-158](), [lib/std/fs/wasi.zig]()

## Formatting and Parsing

### Format String System

`std.fmt` provides compile-time format string parsing with runtime formatting:

```mermaid
graph TB
    subgraph "Compile-Time Format Parsing"
        FMT_STR["Format string<br/>comptime []const u8"]
        PLACEHOLDER["Placeholder.parse()<br/>Extracts specifiers"]
        PARSER["Parser<br/>bytes, position"]
        SPECIFIER["Specifier<br/>none, number, named"]
    end
    
    subgraph "Runtime Formatting"
        FORMAT_FN["format(writer, fmt, args)"]
        ARG_STATE["ArgState<br/>Tracks used args"]
        WRITER["Writer<br/>Output destination"]
        FORMATTER["Type-specific format()<br/>Per-type implementation"]
    end
    
    subgraph "Format Options"
        NUMBER["Number<br/>mode: decimal/hex/binary<br/>case: lower/upper"]
        OPTIONS["Options<br/>precision, width<br/>alignment, fill"]
    end
    
    FMT_STR --> PLACEHOLDER
    PLACEHOLDER --> PARSER
    PARSER --> SPECIFIER
    
    FORMAT_FN --> ARG_STATE
    FORMAT_FN --> WRITER
    FORMAT_FN --> FORMATTER
    
    NUMBER --> OPTIONS
    FORMATTER --> NUMBER
```

**Format Specifiers:**

Placeholder syntax: `{[arg]:[fill][align][width][.precision]}`

- **Position:** `{0}`, `{1}` or `{[name]}`
- **Fill character:** Any byte, default is space
- **Alignment:** `<` (left), `^` (center), `>` (right)
- **Width:** Minimum field width
- **Precision:** For floats, number of decimal places

**Type Formatters:**

Types can implement custom formatting by providing a `format()` method:
```zig
pub fn format(
    self: T,
    comptime fmt: []const u8,
    options: std.fmt.FormatOptions,
    writer: anytype,
) !void
```

**Common Format Functions:**

| Function | Purpose | Example |
|----------|---------|---------|
| `format()` | Generic formatting | `try format(writer, "{d}", .{42})` |
| `parseInt()` | Parse integer from string | `try parseInt(i32, "42", 10)` |
| `parseFloat()` | Parse float from string | `try parseFloat(f64, "3.14")` |
| `printInt()` | Format integer to buffer | `printInt(buf, 42, 10, .lower, .{})` |
| `bufPrint()` | Format to fixed buffer | `try bufPrint(buf, "{s}", .{"hello"})` |
| `allocPrint()` | Format with allocation | `try allocPrint(alloc, "{d}", .{42})` |

**Sources:** [lib/std/fmt.zig:1-300](), [lib/std/fmt.zig:77-151](), [lib/std/fmt.zig:299-460]()

## Type Introspection and Metaprogramming

### Type Utility Functions

`std.meta` provides comptime utilities for type manipulation:

```mermaid
graph TB
    subgraph "Type Queries"
        STRINGTOENUM["stringToEnum(T, str)<br/>String → enum value"]
        CHILD["Child(T)<br/>Get child type"]
        ELEM["Elem(T)<br/>Get element type"]
        SENTINEL["sentinel(T)<br/>Get sentinel value"]
        ALIGNMENT["alignment(T)<br/>Get type alignment"]
    end
    
    subgraph "Type Inspection"
        TYPEINFO["@typeInfo(T)<br/>Built-in intrinsic"]
        HASFIELD["hasField(T, name)<br/>Check field exists"]
        HASDECL["@hasDecl(T, name)<br/>Check declaration exists"]
        FIELDINFO["FieldEnum(T)<br/>Enum of field names"]
    end
    
    subgraph "Type Construction"
        TRAILERFLAGS["TrailerFlags(T)<br/>Trailing data pattern"]
        TAG["Tag(U)<br/>Extract union tag"]
        INT["Int(signedness, bits)<br/>Create integer type"]
    end
    
    STRINGTOENUM --> TYPEINFO
    CHILD --> TYPEINFO
    ELEM --> TYPEINFO
    HASFIELD --> TYPEINFO
    TAG --> TYPEINFO
```

**Key Functions:**

**Type Extraction:**
- `Child(T)`: For arrays, vectors, pointers, optionals - returns child type [lib/std/meta.zig:83-91]()
- `Elem(T)`: For memory spans (arrays, slices, vectors) - returns element type [lib/std/meta.zig:102-118]()
- `sentinel(T)`: Returns sentinel value for sentinel-terminated types [lib/std/meta.zig:134-150]()

**Type Queries:**
- `stringToEnum()`: Convert string to enum value [lib/std/meta.zig:18-44]()
- `alignment()`: Get alignment of type, handling pointers specially [lib/std/meta.zig:60-69]()
- `hasField()`: Check if struct/union has named field
- `fieldInfo()`: Get detailed field information

**TrailerFlags Pattern:**

`TrailerFlags` enables efficient structures with optional trailing data [lib/std/meta/trailer_flags.zig]():
```zig
const Info = TrailerFlags(struct {
    data: []const u8,
    extra: ?[]const u8,
});
```
This pattern is used extensively in the compiler for storing optional data inline.

**Sources:** [lib/std/meta.zig:1-300](), [lib/std/meta/trailer_flags.zig](), [lib/std/builtin.zig:1-100]()

## Target System and Configuration

### Target Resolution System

`std.Target` represents a fully-resolved compilation target:

```mermaid
graph TB
    subgraph "Target Components"
        TARGET["Target<br/>cpu: Cpu<br/>os: Os<br/>abi: Abi<br/>ofmt: ObjectFormat"]
        
        CPU["Cpu<br/>arch: Arch<br/>model: Model<br/>features: FeatureSet"]
        
        OS["Os<br/>tag: Tag<br/>version_range: VersionRange"]
        
        ABI["Abi<br/>none, gnu, musl<br/>msvc, android, etc"]
        
        OFMT["ObjectFormat<br/>elf, macho, coff<br/>wasm, spirv, etc"]
    end
    
    subgraph "Query and Resolution"
        QUERY["Target.Query<br/>May contain 'native'"]
        DETECT_CPU["detectNativeCpuAndFeatures()<br/>CPUID, /proc/cpuinfo"]
        DETECT_OS["detectNativeOs()<br/>uname, registry"]
        RESOLVE["resolveTargetQuery()<br/>std.zig.system"]
    end
    
    subgraph "Capability Queries"
        CANDYNLINK["cannotDynamicLink()?"]
        REQLIBC["osRequiresLibC()?"]
        HASLLVM["hasLlvmSupport()?"]
        BACKEND["zigBackend selection"]
    end
    
    TARGET --> CPU
    TARGET --> OS
    TARGET --> ABI
    TARGET --> OFMT
    
    QUERY --> DETECT_CPU
    QUERY --> DETECT_OS
    QUERY --> RESOLVE
    
    RESOLVE --> TARGET
    
    TARGET --> CANDYNLINK
    TARGET --> REQLIBC
    TARGET --> HASLLVM
    TARGET --> BACKEND
```

**Target Resolution Process:**

1. **Query Input** [lib/std/Target.zig:1-20]():
   - User specifies `Target.Query` with potentially `native` values
   - Example: `{ .cpu_arch = .x86_64, .os_tag = native, .abi = .gnu }`

2. **Native Detection** [lib/std/zig/system.zig]():
   - **CPU:** Use CPUID instruction on x86, `/proc/cpuinfo` on Linux
   - **OS:** Use `uname()` on POSIX, registry on Windows
   - **ABI:** Default based on OS (e.g., `.musl` on Linux)

3. **Version Range Resolution** [lib/std/Target.zig:381-657]():
   - Each OS has default min/max versions
   - Linux: kernel 5.10-6.17, glibc 2.31+ (or 2.34+ for 32-bit time support)
   - Windows: `win10` to `win11_dt` (24H2)
   - macOS: 13.0-15.6

4. **Capability Determination** [src/target.zig]():
   - `cannotDynamicLink()`: True for freestanding, SPIR-V
   - `osRequiresLibC()`: True for Darwin, FreeBSD, NetBSD
   - `hasLlvmSupport()`: Based on architecture and object format
   - `selfHostedBackendIsAsRobustAsLlvm()`: x86_64 ELF/Mach-O on non-big-endian

**Version Range Queries:**

`Os.isAtLeast()` checks OS version support [lib/std/Target.zig:690-703]():
- Returns `true` if minimum version ≥ required
- Returns `false` if maximum version < required
- Returns `null` if runtime check needed

**Sources:** [lib/std/Target.zig:1-100](), [lib/std/Target.zig:381-657](), [lib/std/zig/system.zig:1-150](), [src/target.zig:1-300]()

### Dynamic Linker and Platform Configuration

Each platform has specific dynamic linker and libc requirements:

```mermaid
graph LR
    subgraph "Linux"
        LINUX_GLIBC["glibc<br/>/lib64/ld-linux-x86-64.so.2"]
        LINUX_MUSL["musl<br/>/lib/ld-musl-x86_64.so.1"]
        LINUX_ANDROID["Android Bionic<br/>/system/bin/linker64"]
    end
    
    subgraph "Darwin"
        MACOS_DYLD["/usr/lib/dyld<br/>Built-in"]
    end
    
    subgraph "Windows"
        WINDOWS_NONE["No dynamic linker<br/>ntdll.dll loaded by kernel"]
    end
    
    subgraph "WASI"
        WASI_NONE["No dynamic linker<br/>Static linking only"]
    end
```

**Platform-Specific Behavior:**

| Platform | Dynamic Linker | libc Required | Notes |
|----------|---------------|---------------|-------|
| Linux (glibc) | `/lib64/ld-linux-x86-64.so.2` | No (but common) | Path varies by architecture |
| Linux (musl) | `/lib/ld-musl-x86_64.so.1` | No | Statically linkable |
| Linux (Android) | `/system/bin/linker64` | Yes (Bionic) | API level affects features |
| macOS/Darwin | `/usr/lib/dyld` | Yes (libSystem) | Always links libSystem |
| FreeBSD | `/libexec/ld-elf.so.1` | Yes | System libc required |
| Windows | None (kernel loads ntdll) | No | CRT links msvcrt.dll or static |
| WASI | None | Optional | No dynamic linking support |

**Dynamic Linker Selection:**

The `Target.dynamic_linker` field stores the path:
```zig
pub const DynamicLinker = union(enum) {
    none,
    ld,
    lld,
};
```

Set based on target triple and ABI [lib/std/Target.zig:10]().

**Sources:** [lib/std/Target.zig:1-50](), [src/target.zig:13-54]()

## Program Startup and Exit

### Startup Code by Platform

`std.start` provides platform-specific entry points:

```mermaid
graph TB
    subgraph "Program Entry Points"
        START["_start (POSIX)<br/>ELF, Mach-O entry"]
        WINMAIN["wWinMainCRTStartup<br/>Windows GUI entry"]
        MAIN_C["main (C ABI)<br/>When linking libc"]
        EFIMAIN["EfiMain<br/>UEFI entry"]
        WASI_START["_start (WASI)<br/>Command mode"]
        WASI_INIT["_initialize (WASI)<br/>Reactor mode"]
    end
    
    subgraph "Startup Sequence"
        TLS_INIT["TLS initialization<br/>Thread-local storage"]
        STACK_ALIGN["Stack alignment<br/>Architecture-specific"]
        CALL_MAIN["Call user main()<br/>Handle return value"]
        EXIT["posix.exit(status)<br/>Terminate"]
    end
    
    subgraph "Platform-Specific"
        LINUX_START["Linux: _start<br/>Clear %rbp, align %rsp"]
        WIN_START["Windows: wWinMainCRTStartup<br/>Parse command line"]
        UEFI_START["UEFI: EfiMain<br/>Set handle, system_table"]
        WASM_START["WASM: _start<br/>Freestanding/WASI"]
    end
    
    START --> TLS_INIT
    WINMAIN --> TLS_INIT
    MAIN_C --> CALL_MAIN
    EFIMAIN --> CALL_MAIN
    
    TLS_INIT --> STACK_ALIGN
    STACK_ALIGN --> CALL_MAIN
    CALL_MAIN --> EXIT
    
    START -.implements.-> LINUX_START
    WINMAIN -.implements.-> WIN_START
    EFIMAIN -.implements.-> UEFI_START
    START -.implements.-> WASM_START
```

**Entry Point Selection:**

Entry point is selected at comptime based on target [lib/std/start.zig:28-104]():

| Condition | Entry Point | Calling Convention |
|-----------|-------------|-------------------|
| Linking libc + `main()` exists | `main` (C ABI) | `.c` |
| Windows + no libc | `wWinMainCRTStartup` | `.c` |
| UEFI | `EfiMain` | `.c` |
| WASI command | `_start` | `.c` |
| WASI reactor | `_initialize` | `.c` |
| POSIX (default) | `_start` | `.naked` |
| Freestanding WebAssembly | `_start` | `.c` |

**Startup Code Details:**

**POSIX `_start`** [lib/std/start.zig:190-400]():
1. Clear frame pointer to stop stack unwinding
2. Set up `.cfi_undefined` directive for DWARF
3. Load GOT pointer on architectures that need it (RISC-V, CSKY)
4. Align stack to 16 bytes (x86_64) or architecture requirement
5. Call `posixCallMainAndExit` with stack pointer

**Windows `wWinMainCRTStartup`** [lib/std/start.zig:401-500]():
1. Initialize TLS if not linking libc [lib/std/os/windows/tls.zig]()
2. Parse command line with `CommandLineToArgvW()`
3. Call user `wWinMain()` or `main()`
4. Exit with return value

**UEFI `EfiMain`** [lib/std/start.zig:157-188]():
1. Store handle and system table in globals
2. Call user `main()`
3. Handle return types: `void`, `uefi.Status`, `uefi.Error!void`
4. Return status code

**WASI `_start`/`_initialize`** [lib/std/start.zig:148-155]():
- Command mode: Call `main()`, then `proc_exit()`
- Reactor mode: Call `main()`, return normally

**Sources:** [lib/std/start.zig:1-400](), [lib/std/os/windows/tls.zig]()

### Main Function Variations

The user's `main()` function can have multiple signatures:

| Signature | Valid Contexts | Return Behavior |
|-----------|---------------|-----------------|
| `fn main() void` | All | Exit with status 0 |
| `fn main() !void` | All | Exit with 0 or 1 based on error |
| `fn main() u8` | All | Exit with returned status |
| `fn main() !u8` | All | Exit with returned status or 1 |
| `fn main() noreturn` | All | Never returns |
| `fn wWinMain(...) c_int` | Windows | Windows GUI entry |
| `fn EfiMain(...) uefi.Status` | UEFI | UEFI application |

**Error Handling:**

When `main()` returns an error [lib/std/start.zig:500-600]():
1. Print error name to stderr
2. Print stack trace if available
3. Exit with status 1

**Sources:** [lib/std/start.zig:100-200](), [lib/std/start.zig:500-600]()

## Threading and Synchronization

### Thread Primitives

`std.Thread` provides cross-platform threading:

```mermaid
graph TB
    subgraph "Thread Management"
        THREAD["Thread<br/>handle: platform-specific"]
        SPAWN["spawn(config, fn, args)<br/>Create thread"]
        JOIN["join()<br/>Wait for completion"]
        DETACH["detach()<br/>Run independently"]
        GETCURRENT["getCurrent()<br/>Current thread info"]
    end
    
    subgraph "Synchronization Primitives"
        MUTEX["Mutex<br/>Exclusive lock"]
        RWLOCK["RwLock<br/>Read-write lock"]
        CONDVAR["Condition<br/>Condition variable"]
        RESETEVENT["ResetEvent<br/>Manual/auto reset"]
        SEMAPHORE["Semaphore<br/>Counting semaphore"]
    end
    
    subgraph "Atomic Operations"
        ATOMIC["Atomic(T)<br/>Atomic value wrapper"]
        ATOMICORDER["AtomicOrder<br/>Memory ordering"]
        FENCE["@fence(order)<br/>Memory fence"]
    end
    
    subgraph "Platform Implementations"
        POSIX_THREAD["POSIX: pthread_create<br/>pthread_mutex_t"]
        WINDOWS_THREAD["Windows: CreateThread<br/>SRWLOCK, CONDITION_VARIABLE"]
        FUTEX["Futex<br/>Fast userspace mutex"]
    end
    
    THREAD --> SPAWN
    THREAD --> JOIN
    THREAD --> DETACH
    
    MUTEX --> POSIX_THREAD
    MUTEX --> WINDOWS_THREAD
    RWLOCK --> WINDOWS_THREAD
    
    CONDVAR --> FUTEX
    RWLOCK --> FUTEX
```

**Thread Types and Functions:**

`Thread` struct:
- `handle`: Platform-specific thread handle (`pthread_t`, `HANDLE`, etc.)
- `spawn()`: Create new thread with configuration [std.Thread.SpawnConfig]()
- `join()`: Wait for thread completion, return its result
- `detach()`: Detach thread (runs independently)
- `setName()`: Set thread name for debugging

**Synchronization Types:**

| Type | Platform | Implementation | Use Case |
|------|----------|----------------|----------|
| `Mutex` | POSIX | `pthread_mutex_t` | Exclusive access |
| `Mutex` | Windows | `SRWLOCK` | Exclusive access |
| `RwLock` | POSIX | `pthread_rwlock_t` | Read-write access |
| `RwLock` | Windows | `SRWLOCK` | Read-write access |
| `Condition` | All | Futex-based | Event notification |
| `ResetEvent` | All | Futex-based | Manual/auto reset events |
| `Semaphore` | All | Futex-based | Counting semaphore |

**Futex Implementation:**

Zig implements its own futex-based primitives for portability across platforms [std.Thread.Futex]():
- Linux: Direct `futex()` syscall
- Windows: `WaitOnAddress()`, `WakeByAddress*()`
- Darwin: `__ulock_wait()`, `__ulock_wake()`
- FreeBSD/OpenBSD: Emulated with condition variables

**Atomic Operations:**

`std.atomic.Value(T)` wraps atomic operations:
```zig
pub fn Value(comptime T: type) type {
    return struct {
        raw: T,
        
        pub fn load(self: *const @This(), order: AtomicOrder) T;
        pub fn store(self: *@This(), value: T, order: AtomicOrder) void;
        pub fn swap(self: *@This(), value: T, order: AtomicOrder) T;
        pub fn cmpxchg(self: *@This(), expected: T, new: T, 
                       success_order: AtomicOrder, 
                       failure_order: AtomicOrder) ?T;
    };
}
```

**Sources:** [lib/std/Thread.zig](), [lib/std/Thread/Futex.zig]()

## Testing and Quality Assurance

### Testing Framework

`std.testing` provides testing utilities:

```mermaid
graph TB
    subgraph "Test Assertions"
        EXPECT["expect(condition)<br/>Basic assertion"]
        EXPECTEQUAL["expectEqual(expected, actual)<br/>Equality check"]
        EXPECTERROR["expectError(err, value)<br/>Error check"]
        EXPECTFMT["expectFmt(expected, fmt, args)<br/>Format check"]
    end
    
    subgraph "Test Allocators"
        TESTALLOC["testing.allocator<br/>DebugAllocator + leak check"]
        FAILALLOC["failing_allocator<br/>Always returns OOM"]
        CHECKALLOC["checkAllAllocationFailures()<br/>Test all failure points"]
    end
    
    subgraph "Test Execution"
        TESTDECL["test 'name' { ... }<br/>Test declaration"]
        TMPDIR["tmpDir()<br/>Temporary directory"]
        IO["testing.io<br/>Test I/O"]
    end
    
    subgraph "Test Organization"
        BEHAVIORDIR["test/behavior/*.zig<br/>Language feature tests"]
        CASESDIR["test/src/Cases.zig<br/>Compiler test framework"]
        STANDALONE["test/standalone/<br/>Standalone programs"]
    end
    
    TESTDECL --> EXPECT
    TESTDECL --> EXPECTEQUAL
    TESTDECL --> TESTALLOC
    TESTDECL --> TMPDIR
    
    TESTALLOC --> FAILALLOC
    TESTALLOC --> CHECKALLOC
```

**Test Declaration:**

Tests are declared with the `test` keyword:
```zig
test "descriptive name" {
    const result = someFunction();
    try testing.expectEqual(42, result);
}
```

**Common Testing Functions:**

| Function | Purpose | Example |
|----------|---------|---------|
| `expect(bool)` | Assert condition | `try expect(x > 0)` |
| `expectEqual(a, b)` | Assert equality | `try expectEqual(42, result)` |
| `expectError(err, value)` | Assert error | `try expectError(error.OutOfMemory, fn())` |
| `expectEqualSlices(T, a, b)` | Compare slices | `try expectEqualSlices(u8, "hello", str)` |
| `expectFmt(expected, fmt, args)` | Check formatting | `try expectFmt("42", "{d}", .{42})` |

**Test Allocator:**

`testing.allocator` is a `DebugAllocator` that:
- Detects memory leaks (fails test if memory not freed)
- Detects double frees
- Detects use-after-free (fills freed memory with 0xAA)
- Validates alignment requirements

Used in tests as:
```zig
test "with allocation" {
    var list = std.ArrayList(u8).init(testing.allocator);
    defer list.deinit(); // Must free or test fails
    
    try list.append(42);
    try testing.expectEqual(1, list.items.len);
}
```

**Temporary Directories:**

`testing.tmpDir()` creates a temporary directory for tests [lib/std/fs/test.zig:16-76]():
```zig
var tmp = testing.tmpDir(.{});
defer tmp.cleanup();

try tmp.dir.writeFile("test.txt", "content");
const file = try tmp.dir.openFile("test.txt", .{});
```

**Test Organization:**

Tests are organized by purpose:
- `lib/std/*/test.zig`: Unit tests for standard library
- `test/behavior/*.zig`: Language feature and semantic tests [test/behavior]()
- `test/src/Cases.zig`: Compiler test framework [test/src/Cases.zig]()
- `test/standalone/*.zig`: Full program tests

**Sources:** [lib/std/testing.zig](), [lib/std/fs/test.zig:1-200](), [test/behavior]()

## Process Management

### Process Operations

`std.process` provides process management utilities:

```mermaid
graph TB
    subgraph "Process Information"
        GETPID["getPid()<br/>Current process ID"]
        GETUID["getUid(), getGid()<br/>User/group ID"]
        GETENV["getenv(key)<br/>Environment variable"]
        ENVMAP["EnvMap<br/>Environment map"]
    end
    
    subgraph "Process Control"
        EXIT["exit(status)<br/>Terminate process"]
        ABORT["abort()<br/>Abnormal termination"]
        CHDIR["changeCurDir(path)<br/>Change directory"]
        GETCWD["getCwd(buffer)<br/>Get current directory"]
    end
    
    subgraph "Argument Handling"
        ARGV["std.os.argv<br/>Raw argv"]
        ARGSALLOC["argsAlloc(allocator)<br/>Allocate args"]
        ARGSWITH["argsWithAllocator(allocator)<br/>Iterator"]
    end
    
    subgraph "Child Processes"
        CHILD["Child<br/>Process handle"]
        SPAWN["spawn()<br/>Start child"]
        WAIT["wait()<br/>Wait for completion"]
        KILL["kill()<br/>Terminate child"]
    end
    
    GETENV --> ENVMAP
    ARGSALLOC --> ARGV
    ARGSWITH --> ARGV
    
    CHILD --> SPAWN
    CHILD --> WAIT
    CHILD --> KILL
```

**Process Information Functions:**

Environment variable access [lib/std/process.zig:67-150]():
```zig
pub const EnvMap = struct {
    hash_map: HashMap,
    
    pub fn init(allocator: Allocator) EnvMap;
    pub fn get(self: *const EnvMap, key: []const u8) ?[]const u8;
    pub fn put(self: *EnvMap, key: []const u8, value: []const u8) !void;
};
```

- `getenv(key)`: Get single environment variable (no allocation)
- `EnvMap.init()`: Create map from environment
- Platform-specific parsing of `environ` global

**Argument Access:**

Command-line arguments [lib/std/process.zig]():
- `std.os.argv`: Raw `[][*:0]u8` array (POSIX)
- `argsAlloc()`: Allocate owned `[]const u8` slices
- `argsWithAllocator()`: Iterator over arguments
- Windows: Parse from `GetCommandLineW()` [lib/std/process.zig]()

**Working Directory:**

- `getCwd()`: Get current working directory [lib/std/process.zig:25-27]()
  - Result encoded as WTF-8 on Windows
  - Opaque bytes on other platforms
- `getCwdAlloc()`: Allocating variant [lib/std/process.zig:35-58]()
- `changeCurDir()`: Change directory (wraps `posix.chdir()`) [lib/std/process.zig:17-18]()

**Child Process Management:**

`std.process.Child` struct for spawning processes [lib/std/process/Child.zig]():
```zig
pub const Child = struct {
    pid: if (builtin.os.tag == .windows) void else posix.pid_t,
    handle: if (builtin.os.tag == .windows) windows.HANDLE else void,
    
    pub fn init(argv: []const []const u8, allocator: Allocator) Child;
    pub fn spawn(self: *Child) !void;
    pub fn wait(self: *Child) !Term;
    pub fn kill(self: *Child) !Term;
};
```

**Sources:** [lib/std/process.zig:1-300](), [lib/std/process/Child.zig]()

---

## Summary

The Zig standard library provides a comprehensive, layered architecture for systems programming. Key design principles include:

1. **Explicit Allocation**: All memory allocation goes through the `Allocator` interface
2. **Error Handling**: OS errors are converted to Zig error types
3. **Platform Abstraction**: Unified APIs dispatch to platform-specific implementations
4. **Compile-Time Optimization**: Heavy use of comptime for zero-cost abstractions
5. **Bypass Capability**: Lower layers remain accessible when needed

The five-layer architecture ensures clear dependencies: core utilities depend only on language features, OS abstractions build on core utilities, and high-level libraries compose these abstractions into convenient APIs.

**Sources:** [lib/std/std.zig:1-150](), [lib/std/os.zig:1-50](), [lib/std/mem.zig:1-100](), [lib/std/fs.zig:1-100]()

---

