<!-- source: DeepWiki mcp.deepwiki.com · repo ziglang/zig · extra page File System Operations · fetched 2026-11-17 -->

# File System Operations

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



This document covers the file system APIs provided by the Zig standard library, including file and directory manipulation, path handling, symbolic links, and metadata operations. The file system layer provides cross-platform abstractions over OS-specific syscalls while preserving platform-specific functionality when needed.

For low-level OS abstractions, see [Cross-Platform Abstractions](#4.5.1). For platform-specific implementation details, see [Platform-Specific Implementations](#4.5.2).

## Overview and Architecture

The file system module (`std.fs`) provides cross-platform abstractions for file and directory operations. It consists of several layers that progressively abstract OS-specific details:

```mermaid
graph TB
    subgraph "Public API Layer"
        StdFS["std.fs functions<br/>cwd(), openDirAbsolute(), makeDirAbsolute()"]
        FSDir["std.fs.Dir<br/>fd: posix.fd_t or HANDLE"]
        FSFile["std.fs.File<br/>handle: posix.fd_t or HANDLE"]
        FSPath["std.fs.path<br/>join(), dirname(), basename()"]
        AtomicFile["std.fs.AtomicFile<br/>Atomic file replacement"]
    end
    
    subgraph "POSIX Abstraction Layer"
        Posix["std.posix<br/>open(), read(), write(), mkdir(), etc."]
        PosixTypes["posix.fd_t, posix.mode_t"]
    end
    
    subgraph "OS-Specific Wrappers"
        OSWrappers["std.os functions<br/>getFdPath(), fstat_wasi()"]
    end
    
    subgraph "Platform Syscalls"
        Windows["std.os.windows<br/>OpenFile(), ReadFile(), WriteFile()"]
        WindowsNT["windows.ntdll<br/>NtCreateFile(), NtQueryDirectoryFile()"]
        LinuxSyscalls["std.os.linux<br/>openat(), getdents64()"]
        WASISyscalls["std.os.wasi<br/>fd_open(), fd_read()"]
    end
    
    StdFS --> FSDir
    StdFS --> FSFile
    FSDir --> Posix
    FSFile --> Posix
    FSPath --> Posix
    AtomicFile --> FSDir
    AtomicFile --> FSFile
    
    Posix --> OSWrappers
    OSWrappers --> Windows
    OSWrappers --> LinuxSyscalls
    OSWrappers --> WASISyscalls
    Windows --> WindowsNT
```

**Key Types**:
- `std.fs.Dir` - Directory handle wrapper with `fd` field [lib/std/fs.zig:19]()
- `std.fs.File` - File handle wrapper with `handle` field [lib/std/fs.zig:20]()
- `std.fs.AtomicFile` - Atomic file replacement utility [lib/std/fs.zig:18]()
- `std.fs.path` - Path manipulation utilities [lib/std/fs.zig:21]()

**Handle Types**:
- Windows: `HANDLE` (pointer-sized opaque handle) [lib/std/os/windows.zig:31]()
- POSIX: `fd_t` (integer file descriptor)

Sources: [lib/std/fs.zig:1-28](), [lib/std/os.zig:1-26](), [lib/std/os/windows.zig:1-33]()

## Path Encoding and Limits

Different platforms use different encodings for file system paths:

| Platform | Encoding | Max Path Bytes | Max Name Bytes |
|----------|----------|----------------|----------------|
| Windows | WTF-8 | `PATH_MAX_WIDE * 3 + 1` | `NAME_MAX * 3` |
| WASI | UTF-8 | Implementation-dependent | Implementation-dependent |
| Linux/BSD/macOS | Opaque bytes | `PATH_MAX` | `NAME_MAX` |

**Key Constants**:
- `fs.max_path_bytes` - Maximum path length the OS will accept [lib/std/fs.zig:54-65]()
- `fs.max_name_bytes` - Maximum file name component length [lib/std/fs.zig:75-91]()

### WTF-8 Encoding on Windows

Windows uses WTF-16LE internally, but Zig exposes UTF-8/WTF-8 APIs to applications. The standard library handles conversion automatically:

```mermaid
graph LR
    App["Application<br/>(UTF-8/WTF-8 strings)"]
    Conv["unicode.wtf8ToWtf16Le"]
    WinAPI["Windows API<br/>(WTF-16LE)"]
    
    App -->|"File paths"| Conv
    Conv -->|"Converted"| WinAPI
    WinAPI -->|"Results"| Conv
    Conv -->|"Converted back"| App
```

Sources: [lib/std/fs.zig:49-65](), [lib/std/os/windows.zig:1-6](), [lib/std/unicode.zig:1-12]()

## Directory Operations

### Creating Directories

```mermaid
graph TB
    subgraph "Directory Creation APIs"
        MakeDir["Dir.makeDir(sub_path, options)"]
        MakeDirAbs["fs.makeDirAbsolute(absolute_path)"]
        MakePath["Dir.makePath(sub_path)"]
        MakeOpenPath["Dir.makeOpenPath(sub_path, options)"]
    end
    
    subgraph "Implementation"
        Posix_mkdir["posix.mkdirat()"]
        Windows_CreateDir["windows.CreateDirectoryW()"]
    end
    
    MakeDir --> Posix_mkdir
    MakeDirAbs --> Posix_mkdir
    MakePath --> Posix_mkdir
    MakeOpenPath --> Posix_mkdir
    
    Posix_mkdir --> Windows_CreateDir
```

**Key Functions**:
- `makeDirAbsolute(absolute_path)` - Create single directory with absolute path [lib/std/fs.zig:126-129]()
- `Dir.makeDir(sub_path, options)` - Create directory relative to Dir handle [lib/std/fs/Dir.zig:26]()
- `Dir.makePath(sub_path)` - Create directory and all parent directories [lib/std/fs/Dir.zig]()
- `Dir.makeOpenPath(sub_path, options)` - Create and open directory in one operation

**Default Mode**: `0o755` on POSIX systems [lib/std/fs/Dir.zig:26]()

Sources: [lib/std/fs.zig:126-129](), [lib/std/fs/Dir.zig:1-27](), [lib/std/posix.zig:1-60]()

### Opening Directories

```mermaid
graph TB
    subgraph "Directory Access Functions"
        CWD["fs.cwd()<br/>Returns Dir handle"]
        OpenDirAbs["fs.openDirAbsolute(path, flags)"]
        DirOpenDir["Dir.openDir(sub_path, flags)"]
    end
    
    subgraph "Platform Handles for cwd()"
        WindowsHandle["Windows:<br/>peb().ProcessParameters<br/>.CurrentDirectory.Handle"]
        WASIHandle["WASI:<br/>std.options.wasiCwd()<br/>default: fd 3"]
        PosixHandle["POSIX:<br/>posix.AT.FDCWD<br/>constant: -100"]
    end
    
    CWD -->|"builtin.os.tag == .windows"| WindowsHandle
    CWD -->|"builtin.os.tag == .wasi"| WASIHandle
    CWD -->|"else"| PosixHandle
    
    subgraph "Open Implementation"
        OpenAt["posix.openat(dirfd, path, flags, mode)"]
        NtCreate["windows.ntdll.NtCreateFile()<br/>with FILE_DIRECTORY_FILE flag"]
    end
    
    DirOpenDir --> OpenAt
    OpenDirAbs --> OpenAt
    OpenAt -->|"Windows"| NtCreate
```

**Directory Handle Functions**:
- `fs.cwd()` - Get current working directory handle [lib/std/fs.zig:184-192]()
  - Windows: `windows.peb().ProcessParameters.CurrentDirectory.Handle` [lib/std/fs.zig:186]()
  - WASI: `std.options.wasiCwd()` (default: `fs.defaultWasiCwd()` returns fd 3) [lib/std/fs.zig:188, 194-197]()
  - POSIX: `posix.AT.FDCWD` special constant (-100) [lib/std/fs.zig:190]()

- `fs.openDirAbsolute(absolute_path, flags)` - Open directory by absolute path [lib/std/fs.zig:207-210]()
- `Dir.openDir(sub_path, flags)` - Open subdirectory relative to Dir handle

**Dir.OpenOptions Fields**:
- `access_sub_paths: bool` - Whether to allow accessing subdirectories
- `no_follow: bool` - Don't follow symlinks when opening
- `iterate: bool` - Allow directory iteration (required for `Dir.iterate()`)

Sources: [lib/std/fs.zig:184-216](), [lib/std/os.zig:1-26]()

### Directory Iteration

```mermaid
graph TB
    subgraph "Iterator API"
        DirIterate["dir.iterate()<br/>Returns Dir.Iterator"]
        IteratorNext["iterator.next()<br/>Returns ?Entry or error"]
        IteratorReset["iterator.reset()<br/>Restart iteration"]
    end
    
    subgraph "Entry Structure"
        EntryName["Entry.name: []const u8"]
        EntryKind["Entry.kind: Kind enum"]
    end
    
    subgraph "Platform Implementations"
        Darwin["macOS/iOS:<br/>posix.system.getdirentries()"]
        BSD["BSD:<br/>posix.system.__getdents()"]
        Linux["Linux:<br/>posix.system.getdents64()"]
        Windows["Windows:<br/>ntdll.NtQueryDirectoryFile()<br/>FILE_DIRECTORY_INFORMATION"]
    end
    
    DirIterate --> IteratorNext
    IteratorNext --> EntryName
    IteratorNext --> EntryKind
    
    IteratorNext -->|"isDarwin()"| Darwin
    IteratorNext -->|"isBSD()"| BSD
    IteratorNext -->|".linux"| Linux
    IteratorNext -->|".windows"| Windows
```

**Entry.Kind Values**:
- `block_device`, `character_device`, `directory`, `named_pipe`
- `sym_link`, `file`, `unix_domain_socket`
- `whiteout` (BSD-specific), `unknown`

**Iterator Behavior**:
- Automatically filters out `.` and `..` entries
- Entry names reuse buffer memory - must copy if storing across iterations
- Platform-specific buffer sizes:
  - Darwin/BSD: 1024 bytes
  - Linux: 8192 bytes
  - Windows: Reuses name buffer between entries
- Call `reset()` to restart iteration from beginning

Sources: [lib/std/fs/Dir.zig](), [lib/std/fs/test.zig:477-609]()

### Deleting Directories

```mermaid
graph LR
    DeleteDir["Dir.deleteDir(sub_path)"]
    DeleteDirAbs["fs.deleteDirAbsolute(dir_path)"]
    DeleteTree["Dir.deleteTree(sub_path)"]
    DeleteTreeAbs["fs.deleteTreeAbsolute(absolute_path)"]
    
    DeleteDir -->|"Empty dir only"| RMDIR["posix.rmdir()"]
    DeleteDirAbs -->|"Empty dir only"| RMDIR
    DeleteTree -->|"Recursive"| Recursive["Recursive deletion"]
    DeleteTreeAbs -->|"Recursive"| Recursive
```

**Key Distinctions**:
- `deleteDir` - Only deletes empty directories [lib/std/fs.zig:145-148]()
- `deleteTree` - Recursively deletes directory contents [lib/std/fs.zig:277-289]()

Sources: [lib/std/fs.zig:145-289](), [lib/std/fs/Dir.zig]()

## File Operations

### Opening and Creating Files

```mermaid
graph TB
    subgraph "File Open APIs"
        OpenFile["Dir.openFile(sub_path, flags)"]
        CreateFile["Dir.createFile(sub_path, flags)"]
        OpenFileAbs["fs.openFileAbsolute(absolute_path, flags)"]
        CreateFileAbs["fs.createFileAbsolute(absolute_path, flags)"]
    end
    
    subgraph "OpenFlags"
        Mode["mode: .read_only/.write_only/.read_write"]
        Lock["lock: .none/.shared/.exclusive"]
        LockNonblock["lock_nonblocking: bool"]
        AllowCtty["allow_ctty: bool"]
    end
    
    subgraph "CreateFlags"
        Read["read: bool"]
        Truncate["truncate: bool"]
        Exclusive["exclusive: bool"]
        CreateLock["lock: .none/.shared/.exclusive"]
        CreateMode["mode: Mode (POSIX permissions)"]
    end
    
    OpenFile -.uses.-> Mode
    OpenFile -.uses.-> Lock
    CreateFile -.uses.-> Read
    CreateFile -.uses.-> Truncate
    CreateFile -.uses.-> Exclusive
    
    OpenFile --> PlatformOpen["Platform-specific open"]
    CreateFile --> PlatformOpen
```

**File Handle** (`File` struct):
- `handle: Handle` - OS-specific file descriptor or handle [lib/std/fs/File.zig:19-21]()
  - POSIX: `fd_t` (integer file descriptor)
  - Windows: `HANDLE` (pointer-sized handle)

**Locking Behavior**:
- Atomic on: Darwin, DragonFlyBSD, FreeBSD, Haiku, NetBSD, OpenBSD
- Non-atomic (separate syscall) on: Linux, Windows
- Advisory locks (not enforced by OS except specific Linux configurations)

Sources: [lib/std/fs.zig:226-255](), [lib/std/fs/File.zig:37-92](), [lib/std/Io/File.zig:1-26]()

### Reading and Writing

```mermaid
graph TB
    subgraph "File I/O Methods"
        File_read["File.read(buffer)<br/>Returns bytes read"]
        File_write["File.write(bytes)<br/>Returns bytes written"]
        File_pread["File.pread(buffer, offset)<br/>Positional read"]
        File_pwrite["File.pwrite(bytes, offset)<br/>Positional write"]
        File_readAll["File.readAll(buffer)<br/>Read until EOF or full"]
        File_writeAll["File.writeAll(bytes)<br/>Write all or error"]
    end
    
    subgraph "POSIX Layer"
        posix_read["posix.read(fd, buffer)"]
        posix_write["posix.write(fd, bytes)"]
        posix_pread["posix.pread(fd, buffer, offset)"]
        posix_pwrite["posix.pwrite(fd, bytes, offset)"]
    end
    
    subgraph "Windows Implementation"
        windows_ReadFile["windows.ReadFile()<br/>overlapped for pread"]
        windows_WriteFile["windows.WriteFile()<br/>overlapped for pwrite"]
    end
    
    File_read --> posix_read
    File_write --> posix_write
    File_pread --> posix_pread
    File_pwrite --> posix_pwrite
    
    posix_read -->|"Windows"| windows_ReadFile
    posix_write -->|"Windows"| windows_WriteFile
    posix_pread -->|"Windows"| windows_ReadFile
    posix_pwrite -->|"Windows"| windows_WriteFile
```

**I/O Operation Types**:
- **Streaming I/O**: `read()`, `write()` - Uses and updates file position
- **Positional I/O**: `pread()`, `pwrite()` - Reads/writes at specific offset without changing position
- **Complete I/O**: `readAll()`, `writeAll()` - Loops until operation completes or errors

**Key Characteristics**:
- `File.read(buffer)` and `File.write(bytes)` may perform partial operations
  - Return actual number of bytes transferred
  - May return 0 for EOF on read
- `File.pread()` and `File.pwrite()` provide atomic positional I/O
  - Thread-safe: don't modify file position
  - Windows: Uses OVERLAPPED structure with offset [lib/std/os/windows.zig:606-619]()
- Windows: Handles buffer size limits (max `DWORD`) by chunking [lib/std/os/windows.zig:603, 674]()
- All methods may return partial results except `readAll()` and `writeAll()`

Sources: [lib/std/os/windows.zig:601-692]()

### File Seeking

```mermaid
graph LR
    SeekTo["File.seekTo(pos)"]
    SeekBy["File.seekBy(offset)"]
    GetPos["File.getPos()"]
    GetEndPos["File.getEndPos()"]
    
    subgraph "Seek Modes"
        SET["SEEK.SET - From beginning"]
        CUR["SEEK.CUR - From current"]
        END["SEEK.END - From end"]
    end
    
    SeekTo -->|"Uses"| SET
    SeekBy -->|"Uses"| CUR
    GetEndPos -->|"Uses"| END
    
    SeekTo --> Lseek["posix.lseek()"]
    SeekBy --> Lseek
    GetPos --> Lseek
    GetEndPos --> Lseek
```

Sources: [lib/std/posix.zig](), [lib/std/os/windows/kernel32.zig:118-124]()

### Closing Files

```mermaid
graph LR
    Close["File.close()"]
    Sync["File.sync()"]
    
    Close -->|"POSIX"| PosixClose["posix.close()"]
    Close -->|"Windows"| WinClose["windows.CloseHandle()"]
    
    Sync -->|"Flush to disk"| Fsync["posix.fsync()"]
```

**Important**: `close()` does not ensure data has been written to disk. Use `sync()` before `close()` if durability is required [lib/std/fs/File.zig:108-125]().

Sources: [lib/std/fs/File.zig:108-125]()

## Symbolic Links

### Creating Symbolic Links

```mermaid
graph TB
    subgraph "Symlink Creation APIs"
        DirSymLink["Dir.symLink(target, link_path, flags)"]
        SymLinkAbs["fs.symLinkAbsolute(target_path, sym_link_path, flags)"]
    end
    
    subgraph "Windows Implementation"
        WinCreateSym["windows.CreateSymbolicLink()"]
        WinOpenFile["OpenFile() with FILE_CREATE"]
        WinSetReparse["DeviceIoControl(FSCTL_SET_REPARSE_POINT)"]
        
        WinCreateSym --> WinOpenFile
        WinOpenFile --> WinSetReparse
    end
    
    subgraph "POSIX Implementation"
        PosixSymlink["posix.symlink()"]
    end
    
    DirSymLink -->|"Windows"| WinCreateSym
    DirSymLink -->|"POSIX"| PosixSymlink
    SymLinkAbs -->|"Windows"| WinCreateSym
    SymLinkAbs -->|"POSIX"| PosixSymlink
```

**Windows-Specific Behavior**:
- Requires `SeCreateSymbolicLinkPrivilege` or Developer Mode on Windows 10+
- Fails with `AccessDenied` if privilege missing
- Target paths prefixed with `\\?\` (NT namespace) when needed
- Reparse point data stored in `SYMLINK_DATA` structure

**SymLinkFlags**:
- `is_directory: bool` - Whether target is a directory (required on Windows)

Sources: [lib/std/fs.zig:308-335](), [lib/std/os/windows.zig:796-884](), [lib/std/posix.zig]()

### Reading Symbolic Links

```mermaid
graph TB
    ReadLink["Dir.readLink(sym_link_path, buffer)"]
    ReadLinkAbs["fs.readLinkAbsolute(pathname, buffer)"]
    
    ReadLink --> PosixReadlink["posix.readlink()"]
    ReadLinkAbs --> PosixReadlink
    
    subgraph "Windows Implementation"
        OpenReparse["NtCreateFile(FILE_OPEN_REPARSE_POINT)"]
        GetReparse["DeviceIoControl(FSCTL_GET_REPARSE_POINT)"]
        ParseReparse["Parse REPARSE_DATA_BUFFER"]
        
        OpenReparse --> GetReparse
        GetReparse --> ParseReparse
    end
    
    PosixReadlink -->|"Windows"| OpenReparse
    
    subgraph "POSIX Implementation"
        PosixReadlinkZ["posix.readlinkZ()"]
    end
    
    PosixReadlink -->|"POSIX"| PosixReadlinkZ
```

**Key Behaviors**:
- Returns target path as stored in symlink (may be relative or absolute)
- Windows: Converts WTF-16LE to WTF-8
- Does not follow symlink chains (returns immediate target only)
- Buffer must be large enough (`fs.max_path_bytes` recommended)

Sources: [lib/std/fs.zig:295-298](), [lib/std/os/windows.zig:895-1059](), [lib/std/posix.zig]()

## File Metadata and Permissions

### Stat Operations

```mermaid
graph TB
    subgraph "Stat APIs"
        FileStat["File.stat()<br/>Returns File.Stat"]
        DirStat["Dir.stat()<br/>Returns File.Stat"]
        DirStatFile["Dir.statFile(sub_path)<br/>Returns File.Stat"]
    end
    
    subgraph "File.Stat Fields"
        Inode["inode: ino_t"]
        Size["size: u64"]
        Mode["mode: Mode"]
        Kind["kind: Kind"]
        Atime["atime: i128 (ns)"]
        Mtime["mtime: i128 (ns)"]
        Ctime["ctime: i128 (ns)"]
    end
    
    subgraph "Implementation"
        PosixFstat["posix.fstat(fd)"]
        PosixFstatat["posix.fstatat(dirfd, path, flags)"]
        WinQueryInfo["Windows: NtQueryInformationFile()<br/>FILE_STANDARD_INFORMATION"]
    end
    
    FileStat --> PosixFstat
    DirStat --> PosixFstat
    DirStatFile --> PosixFstatat
    
    PosixFstat -->|"Windows"| WinQueryInfo
    PosixFstatat -->|"Windows"| WinQueryInfo
    
    PosixFstat --> Inode
    PosixFstat --> Size
    PosixFstat --> Mode
    PosixFstat --> Kind
    PosixFstat --> Atime
    PosixFstat --> Mtime
    PosixFstat --> Ctime
```

**File.Stat Structure Fields**:
- `inode: ino_t` - Filesystem inode number (POSIX) or file index (Windows)
- `size: u64` - File size in bytes
- `mode: Mode` - Permission bits (POSIX only, 0 on Windows)
- `kind: Kind` - File type enum (`.file`, `.directory`, `.sym_link`, etc.)
- `atime: i128` - Last access time in nanoseconds since Unix epoch
- `mtime: i128` - Last modification time in nanoseconds
- `ctime: i128` - Last status change (POSIX) or creation time (Windows) in nanoseconds

**File.Kind Values**:
- `block_device`, `character_device`, `directory`, `named_pipe`
- `sym_link`, `file`, `unix_domain_socket`, `whiteout`, `event_port`, `door`
- `unknown`

Sources: [lib/std/os.zig:194-205]()

### Permission Changes

```mermaid
graph TB
    subgraph "Chmod Operations"
        Fchmod["posix.fchmod(fd, mode)"]
        Fchmodat["posix.fchmodat(dirfd, path, mode, flags)"]
    end
    
    subgraph "Implementation Paths"
        Fchmodat1["fchmodat1 - Direct syscall"]
        Fchmodat2["fchmodat2 - Linux 6.6+ syscall"]
        ProcfsFallback["Procfs fallback for old kernels"]
    end
    
    Fchmodat -->|"Flags = 0"| Fchmodat1
    Fchmodat -->|"Linux with flags"| Fchmodat2
    Fchmodat2 -->|"ENOSYS"| ProcfsFallback
    
    subgraph "Procfs Fallback Steps"
        OpenPath["openat(O_PATH | O_NOFOLLOW)"]
        StatFd["fstatat(fd, AT_EMPTY_PATH)"]
        CheckSymlink["Check if symlink"]
        ProcfsPath["/proc/self/fd/{fd}"]
        ChmodProcfs["chmod(procfs_path, mode)"]
        
        OpenPath --> StatFd
        StatFd --> CheckSymlink
        CheckSymlink -->|"Not symlink"| ProcfsPath
        ProcfsPath --> ChmodProcfs
    end
```

**Important Notes**:
- `AT.SYMLINK_NOFOLLOW` with symlinks returns `OperationNotSupported` (undefined behavior)
- Linux kernel 6.6+ has native `fchmodat2` syscall
- Older kernels use procfs workaround: open with `O_PATH`, verify not symlink, chmod via `/proc/self/fd/{fd}`
- Windows does not support Unix-style permissions

Sources: [lib/std/posix.zig:323-524]()

### Ownership Changes

```mermaid
graph LR
    Fchown["posix.fchown(fd, owner, group)"]
    
    Fchown -->|"owner = null"| KeepOwner["Keep current owner"]
    Fchown -->|"group = null"| KeepGroup["Keep current group"]
    
    Fchown --> SysFchown["system.fchown()"]
```

**Behavior**:
- Pass `null` for `owner` or `group` to leave unchanged
- Requires appropriate privileges (typically root)
- Not supported on Windows or WASI

Sources: [lib/std/posix.zig:541-568]()

## Reader and Writer Abstractions

File handles can be converted to generic reader/writer interfaces:

```mermaid
graph TB
    subgraph "File Handle"
        FileHandle["File struct<br/>handle: fd_t or HANDLE"]
    end
    
    subgraph "Reader Interface"
        FileReader["file.reader()<br/>Returns Reader"]
        ReaderRead["Reader.read(buffer)<br/>Returns bytes read"]
    end
    
    subgraph "Writer Interface"
        FileWriter["file.writer()<br/>Returns Writer"]
        WriterWrite["Writer.write(bytes)<br/>Returns bytes written"]
        WriterWriteAll["Writer.writeAll(bytes)<br/>Write all or error"]
    end
    
    FileHandle --> FileReader
    FileHandle --> FileWriter
    
    FileReader --> ReaderRead
    FileWriter --> WriterWrite
    FileWriter --> WriterWriteAll
```

**Reader and Writer Types**:
- `File.Reader` - Generic reader interface wrapping File
  - Implements `readFn(context, buffer)` using `File.read()`
  - Compatible with all `std.io.Reader` operations
  
- `File.Writer` - Generic writer interface wrapping File
  - Implements `writeFn(context, bytes)` using `File.write()`
  - Compatible with all `std.io.Writer` operations

**Usage Pattern**:
```zig
const file = try dir.createFile("output.txt", .{});
defer file.close();

const writer = file.writer();
try writer.writeAll("Hello, World!\n");
try writer.print("Value: {}\n", .{42});
```

Sources: [lib/std/fs.zig:20]()

## Special Operations

### Getting File Descriptor Path

```mermaid
graph TB
    subgraph "Public API"
        GetFdPath["os.getFdPath(fd, out_buffer)<br/>Returns path slice"]
        IsSupported["os.isGetFdPathSupportedOnTarget(os)<br/>Check availability"]
    end
    
    subgraph "Platform Implementations"
        Windows["Windows:<br/>GetFinalPathNameByHandle()<br/>→ WTF-16LE to WTF-8"]
        Darwin["macOS/iOS:<br/>posix.fcntl(fd, F.GETPATH)"]
        Linux["Linux/Serenity:<br/>posix.readlinkZ(/proc/self/fd/N)"]
        FreeBSD["FreeBSD:<br/>posix.fcntl(fd, F.KINFO)<br/>→ extract kinfo_file.path"]
        Illumos["Illumos:<br/>posix.readlinkZ(/proc/self/path/N)"]
        DragonFly["DragonFly:<br/>posix.fcntl(fd, F.GETPATH)<br/>requires 6.0+"]
        NetBSD["NetBSD:<br/>posix.fcntl(fd, F.GETPATH)<br/>requires 10.0+"]
    end
    
    GetFdPath -->|"builtin.os.tag"| Windows
    GetFdPath --> Darwin
    GetFdPath --> Linux
    GetFdPath --> FreeBSD
    GetFdPath --> Illumos
    GetFdPath --> DragonFly
    GetFdPath --> NetBSD
```

**Platform Support**:
| Platform | Method | Line Reference |
|----------|--------|----------------|
| Windows | `GetFinalPathNameByHandle()` → WTF-16LE to WTF-8 | [lib/std/os.zig:96-102]() |
| macOS/iOS | `fcntl(fd, F.GETPATH, buffer)` | [lib/std/os.zig:103-118]() |
| Linux/Serenity | `readlinkZ("/proc/self/fd/{fd}", buffer)` | [lib/std/os.zig:119-133]() |
| FreeBSD | `fcntl(fd, F.KINFO, &kinfo_file)` → extract path | [lib/std/os.zig:145-158]() |
| Illumos | `readlinkZ("/proc/self/path/{fd}", buffer)` | [lib/std/os.zig:134-144]() |
| DragonFly | `fcntl(fd, F.GETPATH, buffer)` (v6.0+) | [lib/std/os.zig:159-169]() |
| NetBSD | `fcntl(fd, F.GETPATH, buffer)` (v10.0+) | [lib/std/os.zig:170-183]() |

**Support Check**: Use `os.isGetFdPathSupportedOnTarget(os)` to check if supported on target [lib/std/os.zig:59-79]()

**Use Case**: Debugging only. Calling this function is usually a bug [lib/std/os.zig:90]().

Sources: [lib/std/os.zig:59-186]()

### Executable Path

```mermaid
graph TB
    subgraph "Public APIs"
        SelfExePath["fs.selfExePath(out_buffer)<br/>Returns path slice"]
        SelfExePathAlloc["fs.selfExePathAlloc(allocator)<br/>Allocates path"]
        SelfExeDirPath["fs.selfExeDirPath(out_buffer)<br/>Returns directory"]
        OpenSelfExe["fs.openSelfExe(flags)<br/>Opens executable file"]
    end
    
    subgraph "Platform Implementations"
        Darwin["Darwin:<br/>_NSGetExecutablePath()<br/>→ posix.realpathZ()"]
        Linux["Linux/Serenity:<br/>posix.readlinkZ(/proc/self/exe)"]
        Illumos["Illumos:<br/>posix.readlinkZ(/proc/self/path/a.out)"]
        FreeBSD_Sysctl["FreeBSD/DragonFly:<br/>posix.sysctl(KERN.PROC.PATHNAME)"]
        NetBSD_Sysctl["NetBSD:<br/>posix.sysctl(KERN.PROC_ARGS.PATHNAME)"]
        Windows["Windows:<br/>peb().ProcessParameters.ImagePathName<br/>→ cwd().realpathW2()"]
        OpenBSD["OpenBSD/Haiku:<br/>argv[0] + PATH search + realpath"]
    end
    
    SelfExePath --> Darwin
    SelfExePath --> Linux
    SelfExePath --> Illumos
    SelfExePath --> FreeBSD_Sysctl
    SelfExePath --> NetBSD_Sysctl
    SelfExePath --> Windows
    SelfExePath --> OpenBSD
```

**Platform Methods**:
| Platform | Implementation | Line Reference |
|----------|----------------|----------------|
| macOS/iOS | `_NSGetExecutablePath()` → `realpathZ()` | [lib/std/fs.zig:423-440]() |
| Linux/Serenity | `readlinkZ("/proc/self/exe", buffer)` | [lib/std/fs.zig:442-446]() |
| Illumos | `readlinkZ("/proc/self/path/a.out", buffer)` | [lib/std/fs.zig:447-451]() |
| FreeBSD/DragonFly | `sysctl(KERN.PROC.PATHNAME, -1)` | [lib/std/fs.zig:452-458]() |
| NetBSD | `sysctl(KERN.PROC_ARGS, -1, KERN.PROC_PATHNAME)` | [lib/std/fs.zig:459-465]() |
| Windows | `PEB.ImagePathName` → `realpathW2()` | [lib/std/fs.zig:509-526]() |
| OpenBSD/Haiku | Parse `argv[0]` + search PATH + `realpathZ()` | [lib/std/fs.zig:466-508]() |

**Special Behaviors**:
- Darwin: `_NSGetExecutablePath()` returns "a path" not "real path", so must call `realpath()` [lib/std/fs.zig:424-425]()
- Linux: If executable deleted, path shows like `/a/b/c/exe (deleted)` [lib/std/fs.zig:419-421]()
- Windows: ImagePathName may be symlink, requires `realpathW2()` for resolution [lib/std/fs.zig:514-516]()
- OpenBSD/Haiku: No direct method - searches PATH if `argv[0]` not absolute [lib/std/fs.zig:466-508]()

Sources: [lib/std/fs.zig:410-529, 531-554]()

### Realpath Resolution

```mermaid
graph TB
    subgraph "Public APIs"
        Realpath["fs.realpath(pathname, buffer)<br/>Returns absolute path"]
        RealpathZ["fs.realpathZ(pathname_z, buffer)<br/>Null-terminated input"]
        RealpathW["fs.realpathW(pathname_w, buffer)<br/>Windows WTF-16LE input"]
        RealpathAlloc["fs.realpathAlloc(allocator, pathname)<br/>Allocates result"]
    end
    
    subgraph "Underlying Implementation"
        PosixRealpath["posix.realpath(pathname, buffer)"]
        PosixRealpathZ["posix.realpathZ(pathname_z, buffer)"]
    end
    
    subgraph "Resolution Steps"
        ResolveSymlinks["Resolve all symlinks in path"]
        Canonicalize["Eliminate . and .. components"]
        MakeAbsolute["Convert to absolute path"]
        VerifyExists["Verify all components exist"]
    end
    
    Realpath --> PosixRealpath
    RealpathZ --> PosixRealpathZ
    RealpathW --> PosixRealpathZ
    
    PosixRealpathZ --> ResolveSymlinks
    ResolveSymlinks --> Canonicalize
    Canonicalize --> MakeAbsolute
    MakeAbsolute --> VerifyExists
```

**Characteristics**:
- Resolves all symbolic links in the path [lib/std/fs.zig:32]()
- Eliminates `.` and `..` path components [lib/std/fs.zig:32]()
- Returns absolute, canonical path [lib/std/fs.zig:32]()
- Fails with error if any path component doesn't exist [lib/std/fs.zig:32]()
- Windows: Handles WTF-16LE to WTF-8 conversion [lib/std/fs.zig:34]()

**Available Functions**:
- `fs.realpath(pathname, buffer)` - Slice input [lib/std/fs.zig:32]()
- `fs.realpathZ(pathname_z, buffer)` - Null-terminated input [lib/std/fs.zig:33]()
- `fs.realpathW(pathname_w, buffer)` - Windows WTF-16LE input [lib/std/fs.zig:34]()
- `fs.realpathAlloc(allocator, pathname)` - Allocates result [lib/std/fs.zig:560-569]()

Sources: [lib/std/fs.zig:32-36, 560-569]()

## Atomic File Operations

The `AtomicFile` utility provides atomic file replacement using a temporary file + rename pattern:

```mermaid
graph TB
    subgraph "AtomicFile Lifecycle"
        Init["AtomicFile.init(dest_path, mode, dir, basename)"]
        TempCreate["Creates temp file<br/>(basename.tmp.random)"]
        WriteOps["Write to atomic_file.file<br/>(File handle)"]
        Finish["atomic_file.finish()<br/>Atomic rename"]
        Deinit["atomic_file.deinit()<br/>Cleanup temp on error"]
    end
    
    subgraph "Atomic Rename"
        TempPath["temp file path"]
        DestPath["destination path"]
        PosixRename["posix.renameat(dir, temp, dir, dest)"]
    end
    
    subgraph "Cleanup"
        DeleteTemp["Delete temporary file<br/>if not finished"]
        CloseFile["Close file handle"]
    end
    
    Init --> TempCreate
    TempCreate --> WriteOps
    WriteOps --> Finish
    WriteOps -.error.-> Deinit
    
    Finish --> TempPath
    TempPath --> PosixRename
    DestPath --> PosixRename
    
    Deinit --> DeleteTemp
    Deinit --> CloseFile
```

**AtomicFile Structure**:
- `file: File` - Temporary file handle for writing
- `tmp_path_buf: [TMP_PATH_LEN:0]u8` - Temporary filename buffer
- `dest_path: []const u8` - Final destination path
- `file_open: bool` - Whether temp file is still open
- `file_exists: bool` - Whether temp file exists on disk
- `finished: bool` - Whether `finish()` was called

**Usage Pattern**:
```zig
var atomic_file = try AtomicFile.init("output.txt", .{}, dir, "output.txt");
defer atomic_file.deinit(); // Cleanup on error

try atomic_file.file.writeAll("data");
try atomic_file.finish(); // Atomic rename
```

**Guarantees**:
- Atomic replacement: destination either fully updated or unchanged
- No partial writes visible to readers during update
- Temporary file cleaned up on error via `deinit()`
- Uses `renameat()` for atomic rename operation

Sources: [lib/std/fs.zig:18]()

## Path Utilities

### Path Manipulation

```mermaid
graph LR
    subgraph "Path Operations"
        IsAbsolute["path.isAbsolute(path)"]
        Basename["path.basename(path)"]
        Dirname["path.dirname(path)"]
        Join["path.join(allocator, paths)"]
        Relative["path.relative(allocator, from, to)"]
    end
    
    subgraph "Path Separators"
        Sep["path.sep - Platform separator"]
        IsSep["path.isSep(c) - Check if separator"]
    end
    
    subgraph "Platform-Specific"
        WindowsPath["Windows: / and \ both valid"]
        PosixPath["POSIX: / only"]
    end
    
    IsAbsolute -.uses.-> Sep
    Join -.uses.-> Sep
    IsSep --> WindowsPath
    IsSep --> PosixPath
```

**Key Functions** [lib/std/fs.zig:21]():
- `isAbsolute(path)` - Check if path is absolute
- `basename(path)` - Get last component of path
- `dirname(path)` - Get directory portion of path
- `join(allocator, paths)` - Join path components
- `relative(allocator, from, to)` - Compute relative path

Sources: [lib/std/fs.zig:21](), [lib/std/fs/path.zig]()

### Base64 File Names

```mermaid
graph LR
    Base64Encoder["fs.base64_encoder"]
    Base64Decoder["fs.base64_decoder"]
    
    Base64Encoder -->|"Alphabet"| Alphabet["ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789-_"]
    Base64Decoder -->|"Alphabet"| Alphabet
```

**Purpose**: Encode arbitrary binary data as filesystem-safe names using `-_` instead of `+/` [lib/std/fs.zig:93-99]().

Sources: [lib/std/fs.zig:93-99]()

## Error Handling

File system operations return detailed error sets. Key error types:

**Common Errors** (from `File.OpenError` [lib/std/os/windows.zig:35-49]()):
| Error | Description |
|-------|-------------|
| `FileNotFound` | File or directory not found |
| `IsDir` | Attempted to open directory as file |
| `NotDir` | Path component is not a directory |
| `AccessDenied` | Insufficient permissions |
| `PathAlreadyExists` | File exists when exclusive creation requested |
| `NameTooLong` | Path exceeds `max_path_bytes` |
| `BadPathName` | Invalid path syntax |
| `NoDevice` | Device not available (e.g., unmounted drive) |

**Resource Errors**:
| Error | Description |
|-------|-------------|
| `SystemResources` | Kernel out of memory |
| `ProcessFdQuotaExceeded` | Process file descriptor limit reached |
| `SystemFdQuotaExceeded` | System file descriptor limit reached |
| `NoSpaceLeft` | Disk full |

**I/O Errors** (from `ReadFileError`, `WriteFileError` [lib/std/os/windows.zig:585-651]()):
| Error | Description |
|-------|-------------|
| `InputOutput` | I/O error occurred |
| `BrokenPipe` | Write to closed pipe/socket |
| `ConnectionResetByPeer` | Network connection reset |
| `LockViolation` | File region locked by another process |
| `Canceled` | Operation cancelled |

**Windows-Specific Errors** [lib/std/os/windows.zig:46-48]():
| Error | Description |
|-------|-------------|
| `NetworkNotFound` | `\\server` or `\\server\share` not found |
| `AntivirusInterference` | Antivirus software blocked operation |
| `UnrecognizedVolume` | Volume has no recognized filesystem |
| `PipeBusy` | Named pipe busy |

**Platform Support Errors**:
| Error | Description |
|-------|-------------|
| `NotSupported` | Operation not supported on this OS |
| `OperationNotSupported` | Operation not available on this filesystem |

Sources: [lib/std/os/windows.zig:35-49, 585-651](), [lib/std/fs.zig:355-394]()

## Testing Patterns

The test suite validates file system operations across multiple path types:

```mermaid
graph TB
    TestFunc["Test Function"]
    
    subgraph "Path Type Matrix"
        Relative["Relative paths"]
        Absolute["Absolute paths (getFdPath)"]
        UNC["UNC paths (Windows)"]
        ForwardSlash["Forward slash separator"]
        Backslash["Backslash separator (Windows)"]
    end
    
    TestFunc --> Relative
    TestFunc --> Absolute
    TestFunc --> UNC
    TestFunc --> ForwardSlash
    TestFunc --> Backslash
    
    subgraph "Test Context"
        TmpDir["Temporary directory"]
        PathTransform["Path transformation function"]
        Arena["Arena allocator for paths"]
    end
    
    Relative --> PathTransform
    Absolute --> PathTransform
    UNC --> PathTransform
```

**TestContext** provides:
- `transformPath(relative_path)` - Convert to test path type
- `tmp.dir` - Temporary directory handle
- `arena.allocator()` - Path string allocations
- Platform-aware path separator handling

Sources: [lib/std/fs/test.zig:19-160]()

---

