<!-- source: DeepWiki mcp.deepwiki.com · repo ziglang/zig · extra page Cross-Platform Abstractions · fetched 2026-11-17 -->

# Cross-Platform Abstractions

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [lib/std/Progress.zig](lib/std/Progress.zig)
- [lib/std/fs.zig](lib/std/fs.zig)
- [lib/std/fs/test.zig](lib/std/fs/test.zig)
- [lib/std/os.zig](lib/std/os.zig)
- [lib/std/os/windows.zig](lib/std/os/windows.zig)
- [lib/std/os/windows/advapi32.zig](lib/std/os/windows/advapi32.zig)
- [lib/std/os/windows/kernel32.zig](lib/std/os/windows/kernel32.zig)
- [lib/std/os/windows/ntdll.zig](lib/std/os/windows/ntdll.zig)
- [lib/std/os/windows/ws2_32.zig](lib/std/os/windows/ws2_32.zig)
- [lib/std/process.zig](lib/std/process.zig)
- [lib/std/unicode.zig](lib/std/unicode.zig)

</details>



This page documents how the Zig standard library provides unified interfaces across different operating systems through `std.os` and `std.posix`. These modules convert OS-specific APIs into cross-platform Zig interfaces while handling platform differences in error codes, string encodings, file descriptors, and system types.

For platform-specific implementation details, see [Platform-Specific Implementations](#4.5.2). For higher-level file system operations, see [File System Operations](#4.5.3). For networking and I/O abstractions, see [I/O and Networking](#4.5.4).

## Architecture Overview

The cross-platform abstraction system is organized in layers, with higher layers providing more portability at the cost of some platform-specific features:

```mermaid
graph TB
    subgraph "Application Layer"
        App["Application Code"]
    end
    
    subgraph "High-Level Abstractions"
        FS["std.fs<br/>File System"]
        Process["std.process<br/>Process Management"]
        IO["std.Io<br/>Unified I/O"]
    end
    
    subgraph "Cross-Platform Layer"
        Posix["std.posix<br/>POSIX-like API<br/>Errno → Zig Errors"]
        OS["std.os<br/>OS Wrappers<br/>Platform Detection"]
    end
    
    subgraph "Platform Layer"
        Linux["std.os.linux<br/>Linux Syscalls"]
        Windows["std.os.windows<br/>NT/Win32 APIs"]
        Darwin["std.c.darwin<br/>Darwin APIs"]
        WASI["std.os.wasi<br/>WASI APIs"]
    end
    
    subgraph "System Layer"
        LibC["libc<br/>(when linked)"]
        DirectSyscalls["Direct Syscalls<br/>(Linux, WASI)"]
        NTAPIs["NT/Win32 APIs<br/>(Windows)"]
    end
    
    App --> FS
    App --> Process
    App --> IO
    
    FS --> Posix
    Process --> Posix
    IO --> Posix
    
    FS --> OS
    Process --> OS
    
    Posix --> OS
    
    OS --> Linux
    OS --> Windows
    OS --> Darwin
    OS --> WASI
    
    Linux --> LibC
    Linux --> DirectSyscalls
    Windows --> NTAPIs
    Darwin --> LibC
    WASI --> DirectSyscalls
```

Sources: [lib/std/os.zig:1-43](), [lib/std/posix.zig:1-60]()

## Core Abstraction Mechanisms

### Error Handling

All platform-specific error codes are converted to Zig error types. The `errno` function translates system error values into error sets:

```mermaid
graph LR
    subgraph "Platform Error Codes"
        PosixErrno["POSIX errno<br/>(EACCES, ENOENT, etc.)"]
        WindowsError["Win32 GetLastError<br/>(ERROR_ACCESS_DENIED, etc.)"]
        WASIError["WASI errno"]
    end
    
    subgraph "Abstraction"
        ErrnoFn["posix.errno(rc)"]
        UnexpectedErrno["unexpectedErrno(err)"]
    end
    
    subgraph "Zig Error Set"
        TypedErrors["error.AccessDenied<br/>error.FileNotFound<br/>error.SystemResources<br/>etc."]
        UnexpectedError["error.Unexpected"]
    end
    
    PosixErrno --> ErrnoFn
    WindowsError --> ErrnoFn
    WASIError --> ErrnoFn
    
    ErrnoFn --> TypedErrors
    ErrnoFn --> UnexpectedErrno
    UnexpectedErrno --> UnexpectedError
```

The `errno` function is defined per-platform in the `system` namespace:

| Platform | Implementation | Location |
|----------|---------------|----------|
| Linux (no libc) | `linux.errno(rc)` | [lib/std/posix.zig:44-60]() |
| POSIX + libc | `std.c.errno(rc)` | [lib/std/posix.zig:44-60]() |
| Windows | `windows.GetLastError()` | [lib/std/os/windows.zig:178-180]() |

Sources: [lib/std/posix.zig:269-276](), [lib/std/posix.zig:44-60]()

### String Encoding and Path Handling

Different platforms require different string encodings, particularly for file paths:

```mermaid
graph TB
    subgraph "Platform Encodings"
        WindowsWTF16["Windows<br/>WTF-16LE<br/>(UNICODE_STRING)"]
        WindowsWTF8["Windows Paths<br/>WTF-8<br/>(in Zig code)"]
        PosixOpaque["POSIX<br/>Opaque Bytes<br/>(no encoding guarantee)"]
        WASIUtf8["WASI<br/>Valid UTF-8"]
    end
    
    subgraph "Conversion Functions"
        SliceToW["windows.sliceToPrefixedFileW"]
        WToPrefix["windows.wToPrefixedFileW"]
        WTF8ToWTF16["unicode.wtf8ToWtf16LeAlloc"]
        WTF16ToWTF8["unicode.wtf16LeToWtf8"]
    end
    
    subgraph "Path Constants"
        MaxPathBytes["fs.max_path_bytes<br/>Windows: PATH_MAX_WIDE * 3 + 1<br/>POSIX: PATH_MAX"]
        MaxNameBytes["fs.max_name_bytes<br/>Platform-specific limits"]
    end
    
    WindowsWTF8 --> SliceToW
    SliceToW --> WindowsWTF16
    
    WindowsWTF8 --> WTF8ToWTF16
    WTF8ToWTF16 --> WindowsWTF16
    
    WindowsWTF16 --> WTF16ToWTF8
    WTF16ToWTF8 --> WindowsWTF8
    
    WindowsWTF16 --> WToPrefix
    WToPrefix --> WindowsWTF16
    
    MaxPathBytes -.defines.-> WindowsWTF8
    MaxPathBytes -.defines.-> PosixOpaque
    MaxNameBytes -.defines.-> WindowsWTF8
    MaxNameBytes -.defines.-> PosixOpaque
```

**Key Encoding Rules:**

| Platform | Path Encoding | Documentation |
|----------|---------------|---------------|
| Windows | WTF-8 in Zig, WTF-16LE for system calls | [lib/std/fs.zig:48-65]() |
| WASI | Valid UTF-8 | [lib/std/fs.zig:48-65]() |
| Other POSIX | Opaque byte sequences | [lib/std/fs.zig:48-65]() |

**Path Length Limits:**

```zig
// Windows: Account for 3-byte WTF-8 expansion per WTF-16 code unit
fs.max_path_bytes = windows.PATH_MAX_WIDE * 3 + 1  // 32767 * 3 + 1

// POSIX: Use system-defined limit
fs.max_path_bytes = posix.PATH_MAX  // Typically 4096
```

Sources: [lib/std/fs.zig:40-91](), [lib/std/unicode.zig:1-100](), [lib/std/os/windows.zig:1-6]()

### File Descriptors and Handles

The abstraction unifies file descriptors (POSIX) and handles (Windows) under a common type:

```mermaid
graph TB
    subgraph "Zig Unified Types"
        FdT["posix.fd_t"]
        FileHandle["File.Handle = posix.fd_t"]
        DirHandle["Dir.Handle = posix.fd_t"]
    end
    
    subgraph "Platform-Specific Types"
        PosixFd["POSIX<br/>int (fd)"]
        WindowsHandle["Windows<br/>HANDLE (pointer-sized)"]
        WASIFd["WASI<br/>wasi.fd_t (u32)"]
    end
    
    subgraph "Special Values"
        ATFDCWD["posix.AT.FDCWD<br/>Sentinel for CWD"]
        InvalidHandle["windows.INVALID_HANDLE_VALUE"]
        Stdin["STDIN_FILENO / hStdInput"]
        Stdout["STDOUT_FILENO / hStdOutput"]
        Stderr["STDERR_FILENO / hStdError"]
    end
    
    FdT --> PosixFd
    FdT --> WindowsHandle
    FdT --> WASIFd
    
    FileHandle --> FdT
    DirHandle --> FdT
    
    ATFDCWD -.special.-> FdT
    InvalidHandle -.special.-> WindowsHandle
    Stdin -.special.-> FdT
    Stdout -.special.-> FdT
    Stderr -.special.-> FdT
```

**Platform-Specific Definitions:**

| Platform | `fd_t` Definition | Special Values |
|----------|------------------|----------------|
| Windows | `HANDLE` (opaque pointer) | `AT.FDCWD = peb().ProcessParameters.CurrentDirectory.Handle` |
| WASI | `wasi.fd_t` (u32) | `AT.FDCWD = std.options.wasiCwd()` |
| Other POSIX | `c_int` | `AT.FDCWD = -100` (or platform-specific) |

Sources: [lib/std/posix.zig:62-174](), [lib/std/Io/File.zig:13-23](), [lib/std/fs/Dir.zig:22-26]()

## API Layers

### std.os - OS-Specific Wrappers

The `std.os` module provides thin wrappers around OS-specific APIs with these responsibilities:

```mermaid
graph LR
    subgraph "std.os Responsibilities"
        ErrConvert["Convert errno to<br/>Zig errors"]
        NullTerm["Handle null-terminated<br/>and slice APIs"]
        EncConvert["Handle encoding<br/>conversions (WTF-8/16)"]
        LibcCheck["Use libc when linked,<br/>direct syscalls otherwise"]
    end
    
    subgraph "Exported Modules"
        Linux["std.os.linux"]
        Windows["std.os.windows"]
        Plan9["std.os.plan9"]
        UEFI["std.os.uefi"]
        Wasi["std.os.wasi"]
    end
    
    subgraph "Key Functions"
        AccessW["accessW(path: [*:0]u16)"]
        GetFdPath["getFdPath(fd, buffer)"]
        FstatWasi["fstat_wasi(fd)"]
    end
    
    ErrConvert --> AccessW
    NullTerm --> AccessW
    EncConvert --> AccessW
    
    LibcCheck --> Linux
    LibcCheck --> Windows
    
    GetFdPath --> Linux
    GetFdPath --> Windows
    
    FstatWasi --> Wasi
```

**Platform Module Exports:**

```zig
// From lib/std/os.zig:28-43
pub const linux = @import("os/linux.zig");
pub const plan9 = @import("os/plan9.zig");
pub const uefi = @import("os/uefi.zig");
pub const wasi = @import("os/wasi.zig");
pub const emscripten = @import("os/emscripten.zig");
pub const windows = @import("os/windows.zig");
pub const freebsd = @import("os/freebsd.zig");
```

**Example: getFdPath Platform Dispatch**

The `getFdPath` function demonstrates how `std.os` provides cross-platform APIs:

| Platform | Implementation |
|----------|----------------|
| Windows | `GetFinalPathNameByHandle` → WTF-8 conversion |
| macOS/Darwin | `fcntl(fd, F.GETPATH, buffer)` |
| Linux | `/proc/self/fd/{fd}` symlink |
| FreeBSD | `fcntl(fd, F.KINFO)` |

Sources: [lib/std/os.zig:1-220](), [lib/std/os.zig:96-201]()

### std.posix - POSIX Compatibility Layer

The `std.posix` module provides a POSIX-like API that works across platforms, including non-POSIX systems:

```mermaid
graph TB
    subgraph "std.posix Functions"
        Close["close(fd)"]
        Open["open(path, flags, mode)"]
        Read["read(fd, buffer)"]
        Write["write(fd, bytes)"]
        Stat["stat(path)"]
        Fstat["fstat(fd)"]
    end
    
    subgraph "System Namespace"
        SystemDef["posix.system<br/>= std.c (if libc)<br/>= linux (Linux no-libc)<br/>= plan9 (Plan 9)<br/>= stub (others)"]
    end
    
    subgraph "Type Exports"
        FdType["fd_t = system.fd_t"]
        ModeType["mode_t = system.mode_t"]
        PidType["pid_t = system.pid_t"]
        StatType["Stat = system.Stat"]
    end
    
    subgraph "Platform Implementation"
        LibC["system = std.c<br/>(most platforms)"]
        LinuxDirect["system = linux<br/>(Linux no-libc)"]
        Plan9Direct["system = plan9<br/>(Plan 9)"]
    end
    
    Close --> SystemDef
    Open --> SystemDef
    Read --> SystemDef
    Write --> SystemDef
    
    SystemDef --> FdType
    SystemDef --> ModeType
    SystemDef --> PidType
    SystemDef --> StatType
    
    SystemDef --> LibC
    SystemDef --> LinuxDirect
    SystemDef --> Plan9Direct
```

**System Namespace Selection:**

```zig
// From lib/std/posix.zig:33-60
const use_libc = builtin.link_libc or switch (native_os) {
    .windows, .wasi => true,
    else => false,
};

pub const system = if (use_libc)
    std.c
else switch (native_os) {
    .linux => linux,
    .plan9 => std.os.plan9,
    else => struct {
        pub const pid_t = void;
        pub const fd_t = void;
        // ... stub types
    },
};
```

**Type Re-exports:**

| Type | Source | Purpose |
|------|--------|---------|
| `fd_t` | `system.fd_t` | File descriptor/handle |
| `mode_t` | `system.mode_t` | File permissions |
| `pid_t` | `system.pid_t` | Process ID |
| `socklen_t` | `system.socklen_t` | Socket address length |
| `Stat` | `system.Stat` | File metadata |

Sources: [lib/std/posix.zig:1-276](), [lib/std/posix.zig:33-60]()

## Libc Integration Strategy

The standard library uses libc when linked but can bypass it on supported platforms:

```mermaid
graph TB
    subgraph "Link-Time Decision"
        CheckLibC["builtin.link_libc?"]
    end
    
    subgraph "With libc"
        LibCFuncs["Use std.c functions:<br/>open, close, read,<br/>write, stat, etc."]
        LibCTypes["Use std.c types:<br/>fd_t, mode_t, etc."]
    end
    
    subgraph "Without libc (Linux)"
        DirectSyscalls["Direct syscalls:<br/>linux.open, linux.close,<br/>linux.read, linux.write"]
        LinuxTypes["Linux-specific types"]
    end
    
    subgraph "Without libc (WASI)"
        WASISyscalls["WASI syscalls:<br/>wasi.fd_close,<br/>wasi.fd_read, etc."]
        WASITypes["WASI types"]
    end
    
    subgraph "Always libc"
        WindowsAPI["Windows: Always uses<br/>NT/Win32 APIs"]
        OtherOS["Darwin, *BSD, etc:<br/>Must use libc for<br/>stable syscall ABI"]
    end
    
    CheckLibC -->|Yes| LibCFuncs
    CheckLibC -->|Yes| LibCTypes
    
    CheckLibC -->|No + Linux| DirectSyscalls
    CheckLibC -->|No + Linux| LinuxTypes
    
    CheckLibC -->|No + WASI| WASISyscalls
    CheckLibC -->|No + WASI| WASITypes
    
    WindowsAPI -.Windows always.-> WindowsAPI
    OtherOS -.Other POSIX.-> LibCFuncs
```

**Libc Bypass Conditions:**

```zig
// From lib/std/posix.zig:33-37
const use_libc = builtin.link_libc or switch (native_os) {
    .windows, .wasi => true,  // Always "use libc" interface
    else => false,            // Can bypass on Linux with direct syscalls
};
```

**Platform-Specific Examples:**

| Platform | Strategy | Rationale |
|----------|----------|-----------|
| Linux | Direct syscalls when no libc | Stable syscall interface, no libc needed |
| WASI | Direct WASI calls | WASI provides stable interface |
| Windows | Always NT/Win32 APIs | No traditional libc on Windows |
| Darwin/BSD | Always libc | Syscalls not stable, libc required |

Sources: [lib/std/posix.zig:33-60](), [lib/std/os.zig:1-13]()

## Platform-Specific Differences

### File Operations

Different platforms handle file operations with varying capabilities:

```mermaid
graph TB
    subgraph "Common Operations"
        OpenFile["open(path, flags, mode)"]
        CloseFile["close(fd)"]
        ReadFile["read(fd, buffer)"]
        WriteFile["write(fd, bytes)"]
    end
    
    subgraph "Platform Variations"
        WindowsOpen["Windows:<br/>CreateFileW → NT prefix<br/>WTF-16LE conversion<br/>Handle semantics"]
        
        PosixOpen["POSIX:<br/>openat syscall/libc<br/>Byte paths<br/>fd semantics"]
        
        WASIOpen["WASI:<br/>fd_open with rights<br/>UTF-8 required<br/>Capability-based"]
    end
    
    subgraph "Path Handling"
        WindowsPaths["Windows:<br/>✓ Max 32767 chars<br/>✓ NT prefix (\\??\\)<br/>✓ UNC paths<br/>✓ WTF-8 → WTF-16LE"]
        
        PosixPaths["POSIX:<br/>✓ Max 4096 bytes<br/>✓ Absolute/relative<br/>✓ Opaque encoding<br/>✗ No NT prefix"]
        
        WASIPaths["WASI:<br/>✓ UTF-8 validated<br/>✓ Capability-based<br/>✗ No absolute paths<br/>✗ Limited operations"]
    end
    
    OpenFile --> WindowsOpen
    OpenFile --> PosixOpen
    OpenFile --> WASIOpen
    
    WindowsOpen --> WindowsPaths
    PosixOpen --> PosixPaths
    WASIOpen --> WASIPaths
```

**File Path Conversion Example (Windows):**

```zig
// From lib/std/os/windows.zig:74-158
pub fn OpenFile(sub_path_w: []const u16, options: OpenFileOptions) OpenError!HANDLE {
    // 1. Convert to NT path format
    var nt_name = UNICODE_STRING{
        .Length = path_len_bytes,
        .MaximumLength = path_len_bytes,
        .Buffer = @constCast(sub_path_w.ptr),
    };
    
    // 2. Set up object attributes
    var attr = OBJECT_ATTRIBUTES{
        .ObjectName = &nt_name,
        .RootDirectory = options.dir,
        // ...
    };
    
    // 3. Call NT API
    const rc = ntdll.NtCreateFile(
        &result,
        options.access_mask,
        &attr,
        // ...
    );
    
    // 4. Convert NTSTATUS to Zig error
    switch (rc) {
        .SUCCESS => return result,
        .OBJECT_NAME_NOT_FOUND => return error.FileNotFound,
        .ACCESS_DENIED => return error.AccessDenied,
        // ...
    }
}
```

Sources: [lib/std/os/windows.zig:74-158](), [lib/std/posix.zig:286-299]()

### Environment Variables

Environment variable handling differs significantly between Windows and POSIX:

| Aspect | Windows | POSIX |
|--------|---------|-------|
| Storage | `peb().ProcessParameters.Environment` (WTF-16LE) | `environ` global (byte strings) |
| Name Comparison | Case-insensitive (Unicode uppercasing) | Case-sensitive (byte comparison) |
| Encoding | WTF-8 in Zig, WTF-16LE internally | Opaque bytes |
| Access Function | `process.getenvW()` → conversion | `posix.getenvZ()` direct |

**EnvMap Hash Context (Platform-Aware):**

```zig
// From lib/std/process.zig:78-118
pub const EnvNameHashContext = struct {
    pub fn hash(self: @This(), s: []const u8) u64 {
        if (native_os == .windows) {
            // Unicode case-insensitive hashing
            var h = std.hash.Wyhash.init(0);
            var it = unicode.Wtf8View.initUnchecked(s).iterator();
            while (it.nextCodepoint()) |cp| {
                const cp_upper = upcase(cp);  // RtlUpcaseUnicodeChar
                h.update(&[_]u8{
                    @as(u8, @intCast((cp_upper >> 16) & 0xff)),
                    @as(u8, @intCast((cp_upper >> 8) & 0xff)),
                    @as(u8, @intCast((cp_upper >> 0) & 0xff)),
                });
            }
            return h.final();
        }
        return std.hash_map.hashString(s);  // Byte-wise for POSIX
    }
};
```

Sources: [lib/std/process.zig:66-232](), [lib/std/process.zig:78-118]()

### System Information

```mermaid
graph LR
    subgraph "Query Function"
        GetCwd["getCwd(buffer)"]
        SelfExePath["selfExePath(buffer)"]
    end
    
    subgraph "Platform Implementation"
        WindowsImpl["Windows:<br/>GetCurrentDirectoryW<br/>WTF-16LE → WTF-8<br/>peb().ProcessParameters"]
        
        LinuxImpl["Linux:<br/>getcwd() or<br/>/proc/self/cwd<br/>/proc/self/exe"]
        
        DarwinImpl["Darwin:<br/>_NSGetExecutablePath<br/>realpath resolution"]
        
        BSDImpl["BSD:<br/>sysctl KERN.PROC<br/>various paths"]
    end
    
    GetCwd --> WindowsImpl
    GetCwd --> LinuxImpl
    
    SelfExePath --> WindowsImpl
    SelfExePath --> LinuxImpl
    SelfExePath --> DarwinImpl
    SelfExePath --> BSDImpl
```

Sources: [lib/std/fs.zig:422-529](), [lib/std/process.zig:20-57]()

## Common Patterns

### Error Handling Pattern

```zig
// Pattern used throughout posix module
while (true) {
    const rc = system.some_syscall(args);
    switch (errno(rc)) {
        .SUCCESS => return result,
        .INTR => continue,          // Retry on interrupt
        .BADF => unreachable,       // Programming error
        .INVAL => unreachable,      // Programming error
        .ACCES => return error.AccessDenied,
        .NOENT => return error.FileNotFound,
        else => |err| return unexpectedErrno(err),
    }
}
```

Sources: [lib/std/posix.zig:316-338]()

### Path Conversion Pattern

```zig
// Convert to null-terminated platform path
const path_c = switch (native_os) {
    .windows => blk: {
        const path_w = try windows.sliceToPrefixedFileW(dir, path);
        break :blk path_w.span();
    },
    else => try posix.toPosixPath(path),
};
```

Sources: [lib/std/os/windows.zig:74-158]()

### Platform Detection Pattern

```zig
// Compile-time platform selection
const function_impl = switch (native_os) {
    .windows => functionWindows,
    .linux => functionLinux,
    .macos, .ios, .tvos, .watchos => functionDarwin,
    .wasi => functionWasi,
    else => functionPosix,
};
```

Sources: [lib/std/os.zig:74-94](), [lib/std/Io/Threaded.zig:258-301]()

### Type Aliasing Pattern

```zig
// Export platform-appropriate types
pub const fd_t = system.fd_t;
pub const mode_t = system.mode_t;
pub const pid_t = system.pid_t;
pub const Stat = system.Stat;
```

Sources: [lib/std/posix.zig:62-174]()

---

The cross-platform abstraction layer enables Zig code to work across diverse operating systems while maintaining access to platform-specific features when needed. The layered approach allows applications to choose the appropriate level of abstraction: `std.fs` and `std.process` for maximum portability, `std.posix` for POSIX-like operations, or `std.os.platform` for platform-specific functionality.

---

