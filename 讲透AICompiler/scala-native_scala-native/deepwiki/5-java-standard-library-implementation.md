<!-- source: DeepWiki mcp.deepwiki.com · repo scala-native/scala-native · page 5 Java Standard Library Implementation · fetched 2026-11-17 -->

# Java Standard Library Implementation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/changelog/0.5.x/0.5.2.md](docs/changelog/0.5.x/0.5.2.md)
- [javalib/src/main/scala/java/io/File.scala](javalib/src/main/scala/java/io/File.scala)
- [javalib/src/main/scala/java/io/FileDescriptor.scala](javalib/src/main/scala/java/io/FileDescriptor.scala)
- [javalib/src/main/scala/java/io/FileInputStream.scala](javalib/src/main/scala/java/io/FileInputStream.scala)
- [javalib/src/main/scala/java/io/FileOutputStream.scala](javalib/src/main/scala/java/io/FileOutputStream.scala)
- [javalib/src/main/scala/java/io/FileReader.scala](javalib/src/main/scala/java/io/FileReader.scala)
- [javalib/src/main/scala/java/io/RandomAccessFile.scala](javalib/src/main/scala/java/io/RandomAccessFile.scala)
- [javalib/src/main/scala/java/lang/String.scala](javalib/src/main/scala/java/lang/String.scala)
- [javalib/src/main/scala/java/lang/impl/PosixThread.scala](javalib/src/main/scala/java/lang/impl/PosixThread.scala)
- [javalib/src/main/scala/java/lang/impl/WindowsThread.scala](javalib/src/main/scala/java/lang/impl/WindowsThread.scala)
- [javalib/src/main/scala/java/lang/process/WindowsProcessFactory.scala](javalib/src/main/scala/java/lang/process/WindowsProcessFactory.scala)
- [javalib/src/main/scala/java/net/SocketImpl.scala](javalib/src/main/scala/java/net/SocketImpl.scala)
- [javalib/src/main/scala/java/net/SocketInputStream.scala](javalib/src/main/scala/java/net/SocketInputStream.scala)
- [javalib/src/main/scala/java/net/SocketOutputStream.scala](javalib/src/main/scala/java/net/SocketOutputStream.scala)
- [javalib/src/main/scala/java/net/UnixPlainDatagramSocketImpl.scala](javalib/src/main/scala/java/net/UnixPlainDatagramSocketImpl.scala)
- [javalib/src/main/scala/java/net/UnixPlainSocketImpl.scala](javalib/src/main/scala/java/net/UnixPlainSocketImpl.scala)
- [javalib/src/main/scala/java/net/WindowsPlainDatagramSocketImpl.scala](javalib/src/main/scala/java/net/WindowsPlainDatagramSocketImpl.scala)
- [javalib/src/main/scala/java/net/WindowsPlainSocketImpl.scala](javalib/src/main/scala/java/net/WindowsPlainSocketImpl.scala)
- [javalib/src/main/scala/java/nio/channels/spi/AbstractInterruptibleChannel.scala](javalib/src/main/scala/java/nio/channels/spi/AbstractInterruptibleChannel.scala)
- [javalib/src/main/scala/java/nio/file/FileTreeWalker.scala](javalib/src/main/scala/java/nio/file/FileTreeWalker.scala)
- [javalib/src/main/scala/java/nio/file/Files.scala](javalib/src/main/scala/java/nio/file/Files.scala)
- [javalib/src/main/scala/java/nio/file/PosixException.scala](javalib/src/main/scala/java/nio/file/PosixException.scala)
- [javalib/src/main/scala/java/nio/file/WindowsException.scala](javalib/src/main/scala/java/nio/file/WindowsException.scala)
- [javalib/src/main/scala/java/util/WindowsHelperMethods.scala](javalib/src/main/scala/java/util/WindowsHelperMethods.scala)
- [javalib/src/main/scala/scala/scalanative/javalib/io/AtomicObjectHandle.scala](javalib/src/main/scala/scala/scalanative/javalib/io/AtomicObjectHandle.scala)
- [javalib/src/main/scala/scala/scalanative/javalib/io/ObjectHandle.scala](javalib/src/main/scala/scala/scalanative/javalib/io/ObjectHandle.scala)
- [javalib/src/main/scala/scala/scalanative/nio/fs/FileHelpers.scala](javalib/src/main/scala/scala/scalanative/nio/fs/FileHelpers.scala)
- [javalib/src/main/scala/scala/scalanative/nio/fs/windows/WindowsDosFileAttributeView.scala](javalib/src/main/scala/scala/scalanative/nio/fs/windows/WindowsDosFileAttributeView.scala)
- [javalib/src/main/scala/scala/scalanative/nio/fs/windows/WindowsUserPrincipalLookupService.scala](javalib/src/main/scala/scala/scalanative/nio/fs/windows/WindowsUserPrincipalLookupService.scala)
- [posixlib/src/main/resources/scala-native/dirent.c](posixlib/src/main/resources/scala-native/dirent.c)
- [posixlib/src/main/resources/scala-native/poll.c](posixlib/src/main/resources/scala-native/poll.c)
- [posixlib/src/main/scala/scala/scalanative/posix/dirent.scala](posixlib/src/main/scala/scala/scalanative/posix/dirent.scala)
- [posixlib/src/main/scala/scala/scalanative/posix/poll.scala](posixlib/src/main/scala/scala/scalanative/posix/poll.scala)
- [tools/src/test/scala/scala/scalanative/linker/MinimalRequiredSymbolsTest.scala](tools/src/test/scala/scala/scalanative/linker/MinimalRequiredSymbolsTest.scala)
- [unit-tests/jvm/src/test/resources/DenylistedTests.txt](unit-tests/jvm/src/test/resources/DenylistedTests.txt)
- [unit-tests/native/src/test/scala/org/scalanative/testsuite/posixlib/sys/SocketTestHelpers.scala](unit-tests/native/src/test/scala/org/scalanative/testsuite/posixlib/sys/SocketTestHelpers.scala)
- [unit-tests/shared/src/test/require-jdk11/org/scalanative/testsuite/javalib/lang/StringTestOnJDK11.scala](unit-tests/shared/src/test/require-jdk11/org/scalanative/testsuite/javalib/lang/StringTestOnJDK11.scala)
- [unit-tests/shared/src/test/require-jdk12/org/scalanative/testsuite/javalib/lang/StringTestOnJDK12.scala](unit-tests/shared/src/test/require-jdk12/org/scalanative/testsuite/javalib/lang/StringTestOnJDK12.scala)
- [unit-tests/shared/src/test/require-jdk15/org/scalanative/testsuite/javalib/lang/StringTestOnJDK15.scala](unit-tests/shared/src/test/require-jdk15/org/scalanative/testsuite/javalib/lang/StringTestOnJDK15.scala)
- [unit-tests/shared/src/test/scala/org/scalanative/testsuite/javalib/lang/StringTest.scala](unit-tests/shared/src/test/scala/org/scalanative/testsuite/javalib/lang/StringTest.scala)
- [unit-tests/shared/src/test/scala/org/scalanative/testsuite/javalib/net/ServerSocketTest.scala](unit-tests/shared/src/test/scala/org/scalanative/testsuite/javalib/net/ServerSocketTest.scala)
- [unit-tests/shared/src/test/scala/org/scalanative/testsuite/javalib/nio/file/FilesCopyTest.scala](unit-tests/shared/src/test/scala/org/scalanative/testsuite/javalib/nio/file/FilesCopyTest.scala)
- [unit-tests/shared/src/test/scala/org/scalanative/testsuite/javalib/nio/file/FilesTest.scala](unit-tests/shared/src/test/scala/org/scalanative/testsuite/javalib/nio/file/FilesTest.scala)

</details>



This page describes how Scala Native implements Java's standard library, allowing Java code to run natively. The implementation includes core classes like String, primitive wrappers like Integer and Double, mathematical operations, I/O facilities, networking components and much more. This documentation focuses on the structure, patterns, and techniques used in the implementation.

For information about runtime features like garbage collection, exception handling, and threading, see [Runtime System](#4).

## Overview

The `javalib` module provides Scala Native implementations of `java.*` APIs, enabling Java code to run natively. These implementations are written in Scala and use Scala Native's interop layer to call native OS functions while maintaining Java semantics.

**javalib Architecture Overview**

```mermaid
flowchart TD
    JavaCode["Java/Scala Application Code"]
    
    subgraph javalib["javalib Module"]
        String["java.lang._String"]
        Integer["java.lang.Integer"]
        Math["java.lang.Math"]
        File["java.io.File"]
        FileDescriptor["java.io.FileDescriptor"]
        Files["java.nio.file.Files"]
        Socket["java.net.Socket"]
        ProcessBuilder["java.lang.ProcessBuilder"]
    end
    
    subgraph Platform["Platform Abstraction"]
        LinktimeInfo["scala.scalanative.meta.LinktimeInfo"]
        FileHelpers["scala.scalanative.nio.fs.FileHelpers"]
        ObjectHandle["scala.scalanative.javalib.io.ObjectHandle"]
    end
    
    subgraph Native["Native Bindings"]
        posixlib["posixlib\n(unistd, fcntl, dirent)"]
        windowslib["windowslib\n(Win32 APIs)"]
        libc["libc\n(stdio, string)"]
    end
    
    JavaCode --> String
    JavaCode --> File
    JavaCode --> Socket
    JavaCode --> ProcessBuilder
    
    String --> libc
    File --> LinktimeInfo
    FileDescriptor --> ObjectHandle
    Files --> FileHelpers
    Socket --> LinktimeInfo
    
    LinktimeInfo -->|isWindows check| windowslib
    LinktimeInfo -->|Unix path| posixlib
    FileHelpers --> posixlib
    FileHelpers --> windowslib
    ObjectHandle -->|Unifies fd/Handle| Native
```

Sources: [javalib/src/main/scala/java/lang/String.scala:1-50](), [javalib/src/main/scala/java/io/FileDescriptor.scala:1-119](), [javalib/src/main/scala/scala/scalanative/javalib/io/ObjectHandle.scala:1-80](), [javalib/src/main/scala/scala/scalanative/nio/fs/FileHelpers.scala:1-60]()

## Core Classes Implementation

Core Java classes are implemented as Scala classes that mirror the structure and behavior of their Java counterparts.

### String Implementation

The Java `String` class is implemented in Scala Native as `_String`. It uses an internal character array with offset and count fields, similar to earlier Java implementations.

```mermaid
classDiagram
    class "_String" {
        -value: Array[Char]
        -offset: int
        -count: int
        -cachedHashCode: int
        +charAt(int): char
        +compareTo(String): int
        +concat(String): String
        +equals(Object): boolean
        +hashCode(): int
        +length(): int
        +substring(int, int): String
        +toLowerCase(): String
        +toUpperCase(): String
    }
    
    class "CharSequence" {
        +charAt(int): char
        +length(): int
        +subSequence(int, int): CharSequence
        +toString(): String
    }
    
    class "Serializable" {
    }
    
    class "Comparable" {
        +compareTo(T): int
    }
    
    "CharSequence" <|-- "_String"
    "Serializable" <|-- "_String"
    "Comparable" <|-- "_String"
```

The String implementation includes:
- Various constructors for different string sources
- Unicode-aware case conversion with locale support
- Optimized hash code calculation with caching
- Special handling for string interning
- Modern string operations like `repeat()` and `formatted()`

Sources: [javalib/src/main/scala/java/lang/String.scala:22-1113]()

### Character Implementation

The `Character` class provides Unicode character handling including categorization, case conversion, and Unicode code point operations.

```mermaid
classDiagram
    class "Character" {
        -_value: char
        +charValue(): char
        +equals(Object): boolean
        +compareTo(Character): int
        +toString(): String
        +hashCode(): int
    }
    
    class "Comparable" {
        +compareTo(T): int
    }
    
    class "Serializable" {
    }
    
    "Comparable" <|-- "Character"
    "Serializable" <|-- "Character"
```

Key features of the Character implementation:
- Unicode character categorization (whitespace, letter, digit, etc.)
- Case conversion functions
- Support for UTF-16 surrogate pairs
- Code point operations (charCount, codePointAt, etc.)
- Character property tables for efficient lookups

Sources: [javalib/src/main/scala/java/lang/Character.scala:7-1118]()

## Primitive Wrapper Classes

Scala Native implements Java's primitive wrapper classes to enable object-oriented use of primitive types.

```mermaid
classDiagram
    class "Number" {
        +byteValue(): byte
        +shortValue(): short
        +intValue(): int
        +longValue(): long
        +floatValue(): float
        +doubleValue(): double
    }
    
    class "Comparable" {
        +compareTo(T): int
    }
    
    class "Integer" {
        -_value: int
        +TYPE: Class
        +MIN_VALUE: int
        +MAX_VALUE: int
        +parseInt(String): int
        +toString(int): String
        +valueOf(int): Integer
        +hashCode(): int
    }
    
    class "Long" {
        -_value: long
        +TYPE: Class
        +MIN_VALUE: long
        +MAX_VALUE: long
        +parseLong(String): long
        +toString(long): String
        +valueOf(long): Long
    }
    
    class "Double" {
        -_value: double
        +TYPE: Class
        +MIN_VALUE: double
        +MAX_VALUE: double
        +parseDouble(String): double
        +toString(double): String
        +valueOf(double): Double
        +isNaN(): boolean
        +isInfinite(): boolean
    }
    
    class "Float" {
        -_value: float
        +TYPE: Class
        +MIN_VALUE: float
        +MAX_VALUE: float
        +parseFloat(String): float
        +toString(float): String
        +valueOf(float): Float
        +isNaN(): boolean
        +isInfinite(): boolean
    }
    
    "Number" <|-- "Integer"
    "Number" <|-- "Long"
    "Number" <|-- "Float"
    "Number" <|-- "Double"
    
    "Comparable" <|-- "Integer"
    "Comparable" <|-- "Long"
    "Comparable" <|-- "Float"
    "Comparable" <|-- "Double"
```

Common implementation patterns across numeric wrapper classes:
- Internal `_value` field storing the primitive value
- Implementation of methods for parsing strings to primitives
- Formatting primitives as strings
- Value caching for commonly used values (e.g., small integers)
- Bitwise operations for integral types

Sources: [javalib/src/main/scala/java/lang/Integer.scala:7-609](), [javalib/src/main/scala/java/lang/Long.scala:7-620](), [javalib/src/main/scala/java/lang/Float.scala:11-410](), [javalib/src/main/scala/java/lang/Double.scala:12-440](), [javalib/src/main/scala/java/lang/Byte.scala:7-280](), [javalib/src/main/scala/java/lang/Short.scala:7-290]()

## Math Implementation

Java's `Math` class is implemented using a combination of LLVM intrinsics for performance and C library functions for complex operations.

```mermaid
flowchart TD
    subgraph "java.lang.Math"
        Basic["Basic Operations\n(abs, min, max)"]
        Trig["Trigonometric\n(sin, cos, tan)"]
        Exp["Exponential/Logarithmic\n(exp, log, pow)"]
        Round["Rounding\n(floor, ceil, round)"]
        Adv["Advanced\n(hypot, ulp, nextAfter)"]
    end
    
    Basic --> Intrinsics["LLVM Intrinsics"]
    Trig --> Intrinsics
    Exp --> Intrinsics
    Round --> Intrinsics
    
    Trig --> CLib["C Math Library\n(scalanative.libc.math)"]
    Exp --> CLib
    Adv --> CLib
    
    subgraph "Common LLVM Intrinsics"
        Sin["llvm.sin.f64"]
        Cos["llvm.cos.f64"]
        Sqrt["llvm.sqrt.f64"]
        Abs["llvm.fabs.f64"]
        Ceil["llvm.ceil.f64"]
        Floor["llvm.floor.f64"]
    end
```

Key aspects of the Math implementation:
- Direct use of LLVM intrinsics for operations like `sin`, `cos`, `sqrt`, and `abs`
- Use of C math library functions for operations not covered by LLVM intrinsics
- Method inlining with `@alwaysinline` annotation for better performance
- Special case handling for edge cases like NaN, infinity, and signed zero
- Exact arithmetic operations that throw on overflow (e.g., `addExact`, `multiplyExact`)

Sources: [javalib/src/main/scala/java/lang/Math.scala:11-516]()

## I/O and File Descriptors

The I/O system in Scala Native uses a unified abstraction for file descriptors across platforms while delegating to platform-specific APIs.

### FileDescriptor and ObjectHandle

`FileDescriptor` is the central abstraction for file handles. On Unix it wraps an `int` file descriptor, on Windows it wraps a `Handle`. The `ObjectHandle` class unifies these platform-specific types.

**FileDescriptor Architecture**

```mermaid
classDiagram
    class FileDescriptor {
        -fileHandle: AtomicObjectHandle
        -readOnly: Boolean
        +fd: Int
        +handle: Handle
        +valid(): Boolean
        +sync(): Unit
        +close(): Unit
    }
    
    class AtomicObjectHandle {
        -value: AtomicRef[ObjectHandle]
        +get(): ObjectHandle
        +close(): Unit
    }
    
    class ObjectHandle {
        -value: CVoidPtr|Int
        +asInt: Int
        +asHandle: Handle
        +valid(): Boolean
    }
    
    FileDescriptor --> AtomicObjectHandle
    AtomicObjectHandle --> ObjectHandle
    
    note for ObjectHandle "Unix: stores int fd\nWindows: stores Handle"
```

Standard streams are initialized at program start:
- `FileDescriptor.in`: stdin (Unix fd=0, Windows `GetStdHandle(STD_INPUT_HANDLE)`)
- `FileDescriptor.out`: stdout (Unix fd=1, Windows `GetStdHandle(STD_OUTPUT_HANDLE)`)
- `FileDescriptor.err`: stderr (Unix fd=2, Windows `GetStdHandle(STD_ERROR_HANDLE)`)

Sources: [javalib/src/main/scala/java/io/FileDescriptor.scala:18-119](), [javalib/src/main/scala/scala/scalanative/javalib/io/ObjectHandle.scala:1-80]()

### FileInputStream and FileOutputStream

`FileInputStream` and `FileOutputStream` provide byte-level I/O. Both use a `FileChannelImpl` internally for the actual I/O operations.

**FileInputStream/FileOutputStream Implementation**

```mermaid
flowchart TD
    FileInputStream["java.io.FileInputStream"] --> FileChannelImpl
    FileOutputStream["java.io.FileOutputStream"] --> FileChannelImpl
    RandomAccessFile["java.io.RandomAccessFile"] --> FileChannelImpl
    
    FileChannelImpl["java.nio.channels.FileChannelImpl"]
    
    FileChannelImpl -->|Unix| unistd_read["unistd.read()"]
    FileChannelImpl -->|Unix| unistd_write["unistd.write()"]
    FileChannelImpl -->|Windows| ReadFile["ReadFile()"]
    FileChannelImpl -->|Windows| WriteFile["WriteFile()"]
    
    unistd_read --> fd["File Descriptor fd"]
    unistd_write --> fd
    ReadFile --> handle["File Handle"]
    WriteFile --> handle
```

Key implementation details:
- `FileInputStream` opens files read-only using `fcntl.open(O_RDONLY)` on Unix or `CreateFileW(FILE_GENERIC_READ)` on Windows
- `FileOutputStream` opens files for writing using `O_CREAT | O_WRONLY` flags or `CREATE_ALWAYS` disposition
- `RandomAccessFile` supports both reading and writing using `O_RDWR` or `FILE_GENERIC_READ | FILE_GENERIC_WRITE`
- All three use `FileChannelImpl` which handles platform-specific read/write operations

Sources: [javalib/src/main/scala/java/io/FileInputStream.scala:1-76](), [javalib/src/main/scala/java/io/FileOutputStream.scala:1-88](), [javalib/src/main/scala/java/io/RandomAccessFile.scala:1-304](), [javalib/src/main/scala/java/io/FileDescriptor.scala:89-118]()

### File Class

The `java.io.File` class provides high-level file system operations with platform-specific implementations.

**File Operations by Platform**

| Operation | Unix Implementation | Windows Implementation |
|-----------|---------------------|------------------------|
| `exists()` | `unistd.access(F_OK)` | `GetFileAttributesW()` |
| `canRead()` | `unistd.access(R_OK)` | `checkWindowsAccess(FILE_GENERIC_READ)` |
| `canWrite()` | `unistd.access(W_OK)` | `checkWindowsAccess(FILE_GENERIC_WRITE)` |
| `delete()` | `stdio.remove()` or `unistd.unlink()` | `DeleteFileW()` or `RemoveDirectoryW()` |
| `mkdir()` | `stat.mkdir()` | `CreateDirectoryW()` |
| `length()` | `stat.stat().st_size` | `GetFileSizeEx()` |
| `lastModified()` | `stat.stat().st_mtime` | `GetFileTime()` |

Sources: [javalib/src/main/scala/java/io/File.scala:44-700]()

## File System Operations

The `java.nio.file.Files` class provides advanced file system operations with platform-specific optimizations.

### File Creation and Deletion

File operations use platform-specific APIs but provide uniform Java semantics.

**Files.copy() Implementation Flow**

```mermaid
flowchart TD
    copy["Files.copy(source, target, options)"]
    
    copy --> checkExists["Check target exists"]
    checkExists -->|exists & !REPLACE_EXISTING| throw1["throw FileAlreadyExistsException"]
    checkExists -->|!exists or REPLACE_EXISTING| readAttrs["readAttributes(source)"]
    
    readAttrs --> isSymLink{"isSymbolicLink() &&\nNOFOLLOW_LINKS?"}
    isSymLink -->|yes| copySymLink["createSymbolicLink(target, readSymbolicLink(source))"]
    isSymLink -->|no| isDir{"isDirectory()?"}
    
    isDir -->|yes| createDir["createDirectory(target)"]
    isDir -->|no| copyFile["Copy file content"]
    
    copyFile -->|Unix| unixCopyFile["unixCopyFile():\nfcntl.open() with O_CREAT\nunistd.read/write loop"]
    copyFile -->|Windows| winCopyFile["newInputStream/newOutputStream"]
    
    unixCopyFile --> setCopyAttrs["Set COPY_ATTRIBUTES?"]
    winCopyFile --> setCopyAttrs
    setCopyAttrs -->|yes| setPerms["setPosixFilePermissions() or\nsetDosFileAttributes()"]
```

The Unix-specific `unixCopyFile()` method handles an important corner case: copying to files without write permission when `REPLACE_EXISTING` is set. It uses `fcntl.open()` with `O_TRUNC` or `unistd.unlink()` followed by recreation.

Sources: [javalib/src/main/scala/java/nio/file/Files.scala:97-404]()

### Directory Operations

Directory listing and traversal use platform-specific directory APIs.

**Directory Listing Implementation**

```mermaid
flowchart TD
    list["Files.list(path)"]
    
    list -->|Unix| opendir["posixlist()\ndirent.opendir()"]
    list -->|Windows| findFirst["windowslist()\nFindFirstFileW()"]
    
    opendir --> readdir["Loop: dirent.readdir()"]
    findFirst --> findNext["Loop: FindNextFileW()"]
    
    readdir --> filter1["Filter out '.' and '..'"]
    findNext --> filter2["Filter out '.' and '..'"]
    
    filter1 --> stream1["Return Stream[Path]"]
    filter2 --> stream2["Return Stream[Path]"]
```

Key implementation aspects:
- Uses `posix.dirent.opendir()` and `readdir()` on Unix systems
- Uses `FindFirstFileW()` and `FindNextFileW()` on Windows
- Returns a lazy `Stream[Path]` that reads entries on demand
- Filters out "." and ".." entries automatically
- The `FileTreeWalker` class provides recursive directory traversal with depth limits

Sources: [javalib/src/main/scala/java/nio/file/Files.scala:774-875](), [javalib/src/main/scala/scala/scalanative/nio/fs/FileHelpers.scala:56-130](), [javalib/src/main/scala/java/nio/file/FileTreeWalker.scala:1-300]()

### Symbolic Links

Symbolic links are handled differently across platforms and require special care.

**Symbolic Link Operations**

| Method | Unix Implementation | Windows Implementation |
|--------|---------------------|------------------------|
| `createSymbolicLink()` | `unistd.symlink()` | `CreateSymbolicLinkW()` with flags |
| `readSymbolicLink()` | `unistd.readlink()` | `CreateFileW() + GetFinalPathNameByHandleW()` |
| `isSymbolicLink()` | `stat.lstat()` + `S_ISLNK` | `GetFileAttributesW()` + `FILE_ATTRIBUTE_REPARSE_POINT` |

Windows requires admin privileges or Developer Mode to create symbolic links. The implementation attempts unprivileged creation using `SYMBOLIC_LINK_FLAG_ALLOW_UNPRIVILEGED_CREATE` flag.

Sources: [javalib/src/main/scala/java/nio/file/Files.scala:484-535]()

### Temporary Files and Directories

Temporary file creation uses platform-specific approaches to ensure unique names.

- Unix: Uses `stdlib.mkdtemp()` for directories with a template ending in "XXXXXX"
- Windows: Uses a loop with `createNewFile()` checking, generating random names
- Both implementations respect the `java.io.tmpdir` system property

Sources: [javalib/src/main/scala/java/nio/file/Files.scala:570-617](), [javalib/src/main/scala/scala/scalanative/nio/fs/FileHelpers.scala:171-287]()

## Networking

Socket implementations in Scala Native delegate to platform-specific APIs while maintaining Java's networking abstractions.

### Socket Implementation Hierarchy

```mermaid
classDiagram
    class SocketImpl {
        #fd: FileDescriptor
        #port: Int
        #address: InetAddress
        +create(streaming: Boolean)
        +connect(host: String, port: Int)
        +bind(host: InetAddress, port: Int)
        +listen(backlog: Int)
        +accept(s: SocketImpl)
    }
    
    class AbstractPlainSocketImpl {
        #timeout: Int
        #trafficClass: Int
        #tryPollOnConnect(timeout: Int)
        #tryPollOnAccept()
        #setSocketFdBlocking(fd, blocking)
    }
    
    class UnixPlainSocketImpl {
        +create(streaming: Boolean)
        #tryPollOnConnect(timeout: Int)
        #tryPollOnAccept()
        #setSocketFdBlocking(fd, blocking)
    }
    
    class WindowsPlainSocketImpl {
        +create(streaming: Boolean)
        #tryPollOnConnect(timeout: Int)
        #tryPollOnAccept()
        #setSocketFdBlocking(fd, blocking)
    }
    
    SocketImpl <|-- AbstractPlainSocketImpl
    AbstractPlainSocketImpl <|-- UnixPlainSocketImpl
    AbstractPlainSocketImpl <|-- WindowsPlainSocketImpl
```

Sources: [javalib/src/main/scala/java/net/SocketImpl.scala:1-80](), [javalib/src/main/scala/java/net/UnixPlainSocketImpl.scala:16-167](), [javalib/src/main/scala/java/net/WindowsPlainSocketImpl.scala:12-134]()

### Platform-Specific Socket Operations

**Unix Socket Implementation**

On Unix, `UnixPlainSocketImpl` uses POSIX socket APIs:
- `socket.socket(AF_INET, SOCK_STREAM)` creates TCP sockets
- `fcntl.fcntl(fd, F_SETFL, O_NONBLOCK)` sets non-blocking mode for timeouts
- `poll.poll()` with `POLLIN | POLLOUT` events waits for connection completion
- `socket.accept()` accepts incoming connections

**Windows Socket Implementation**

On Windows, `WindowsPlainSocketImpl` uses Winsock2 APIs:
- `WSASocketW()` creates sockets with `WSA_FLAG_OVERLAPPED`
- `ioctlSocket(FIONBIO)` sets non-blocking mode
- `WSAPoll()` provides similar functionality to POSIX `poll()`
- `accept()` works similarly but with Windows handles

**Socket Timeout Handling**

Both implementations use polling for socket timeouts:

```mermaid
sequenceDiagram
    participant App as Application
    participant Socket as Socket
    participant Impl as PlainSocketImpl
    participant Poll as poll/WSAPoll
    participant OS as Operating System
    
    App->>Socket: connect(address, timeout)
    Socket->>Impl: setSocketFdBlocking(false)
    Socket->>Impl: connect(address)
    Impl->>OS: connect() [non-blocking]
    OS-->>Impl: EINPROGRESS/WSAEWOULDBLOCK
    Impl->>Poll: poll(fd, POLLIN|POLLOUT, timeout)
    Poll-->>Impl: events ready or timeout
    Impl->>Socket: connection result
    Socket->>App: return
```

Sources: [javalib/src/main/scala/java/net/UnixPlainSocketImpl.scala:38-86](), [javalib/src/main/scala/java/net/WindowsPlainSocketImpl.scala:33-78]()

### Datagram Sockets

Datagram socket implementations follow a similar pattern:
- `UnixPlainDatagramSocketImpl` uses `socket.socket(AF_INET, SOCK_DGRAM)` and POSIX APIs
- `WindowsPlainDatagramSocketImpl` uses `WSASocketW()` with `SOCK_DGRAM`
- Both use polling for timeout-based operations like `receive()`

Sources: [javalib/src/main/scala/java/net/UnixPlainDatagramSocketImpl.scala:1-150](), [javalib/src/main/scala/java/net/WindowsPlainDatagramSocketImpl.scala:1-104]()

## Process Management

The `ProcessBuilder` API allows spawning and controlling child processes with I/O redirection.

### Process Creation

Process creation differs significantly between Unix and Windows:

**Process Creation Flow**

```mermaid
flowchart TD
    pb["ProcessBuilder.start()"]
    
    pb -->|Unix| UnixFactory["UnixProcessFactory.apply()"]
    pb -->|Windows| WinFactory["WindowsProcessFactory.apply()"]
    
    UnixFactory --> createPipes1["Create pipes for stdin/stdout/stderr"]
    WinFactory --> createPipes2["Create pipes or use redirects"]
    
    createPipes1 --> fork["Fork strategy:\nposix_spawn() preferred\nfork() + execve() fallback"]
    createPipes2 --> createProcess["CreateProcessW()"]
    
    fork --> childProcess1["Child process running"]
    createProcess --> childProcess2["Child process running"]
    
    childProcess1 --> UnixProcess["UnixProcess"]
    childProcess2 --> WindowsProcess["WindowsProcess"]
```

Sources: [javalib/src/main/scala/java/lang/ProcessBuilder.scala:1-300]()

### Unix Process Implementation

On Unix systems, `posix_spawn()` is preferred over `fork()` for efficiency:

**Unix Process Spawning**

```mermaid
flowchart TD
    spawn["UnixProcessFactory"]
    
    spawn --> setupPipes["Setup pipes:\npipe() for stdin/stdout/stderr"]
    setupPipes --> checkSpawn{"posix_spawn\navailable?"}
    
    checkSpawn -->|yes| useSpawn["posix_spawn()"]
    checkSpawn -->|no| useFork["fork() + execve()"]
    
    useSpawn --> fileActions["posix_spawn_file_actions:\ndup2() to redirect I/O"]
    fileActions --> spawnCall["posix_spawn(path, argv, envp)"]
    
    useFork --> forkCall["fork()"]
    forkCall --> inChild["Child process:\ndup2() to redirect I/O\nexecve(path, argv, envp)"]
    
    spawnCall --> parentWait["Parent: waitpid(pid, WNOHANG)"]
    inChild --> parentWait
    
    parentWait --> result["Return Process object"]
```

Key aspects of Unix process implementation:
- `posix_spawn()` is more efficient than `fork()` as it avoids copying the parent's memory
- File descriptors are duplicated using `dup2()` to redirect stdin/stdout/stderr
- Environment variables are passed as a null-terminated array
- `waitpid()` with `WNOHANG` allows non-blocking process status checks

Sources: [javalib/src/main/scala/java/lang/process/UnixProcessFactory.scala:1-400]()

### Windows Process Implementation

Windows uses `CreateProcessW()` to spawn processes:

**Windows Process Creation**

The implementation uses:
- `CreateProcessW()` with `STARTF_USESTDHANDLES` to redirect I/O
- Pipe handles are created with `CreatePipe()` and marked inheritable
- The child process receives handles through `STARTUPINFOW.stdInput/Output/Error`
- `WaitForSingleObject()` allows waiting for process completion

**Process Handle Management**

```mermaid
flowchart TD
    create["CreateProcessW()"]
    
    create --> handles["Process handles created:\n- hProcess (process object)\n- hThread (main thread)"]
    handles --> closeThread["CloseHandle(hThread)\n(not needed)"]
    closeThread --> returnProc["Return WindowsProcess\nwith hProcess"]
    
    returnProc --> wait["Process.waitFor()"]
    wait --> waitSingle["WaitForSingleObject(hProcess)"]
    waitSingle --> getExit["GetExitCodeProcess(hProcess)"]
    getExit --> cleanup["CloseHandle(hProcess)"]
```

Sources: [javalib/src/main/scala/java/lang/process/WindowsProcessFactory.scala:27-150]()

### I/O Redirection

Both platforms support three types of I/O redirection:
1. **PIPE**: Create a pipe for communication with the parent process
2. **INHERIT**: Use the parent's file descriptor/handle
3. **Redirect to file**: Open a file for reading/writing

The `ProcessBuilder.Redirect` class defines these options, and platform-specific factories translate them to native APIs.

Sources: [javalib/src/main/scala/java/lang/ProcessBuilder.scala:200-350](), [javalib/src/main/scala/java/lang/process/WindowsProcessFactory.scala:34-60]()

## Implementation Techniques

Several common techniques are used throughout the Java standard library implementation:

### Platform Detection

Code uses compile-time platform detection to select the appropriate implementation:

```scala
import scala.scalanative.meta.LinktimeInfo.isWindows

if (isWindows) {
  // Windows-specific implementation
} else {
  // POSIX implementation
}
```

### Native Interop

Native functions are called using Scala Native's interop layer:

```scala
import scala.scalanative.unsafe._
import scala.scalanative.posix.unistd

Zone.acquire { implicit z =>
  unistd.access(toCString(path), unistd.F_OK) == 0
}
```

### LLVM Intrinsics

Performance-critical operations use LLVM intrinsics:

```scala
import scalanative.runtime.LLVMIntrinsics

@alwaysinline def sin(a: scala.Double): scala.Double =
  LLVMIntrinsics.`llvm.sin.f64`(a)
```

### Memory Management

Scala Native uses Zone-based memory management for safe interop with native code:

```scala
Zone.acquire { implicit z =>
  val buffer = stackalloc[Byte](size)
  // Use buffer safely within this zone
}
```

Sources: [nativelib/src/main/scala/scala/scalanative/runtime/Intrinsics.scala:7-125](), [scalalib/overrides-3/scala/runtime/LazyVals.scala.patch:1-30]()

## Limitations and Differences from JVM

The Java standard library implementation in Scala Native has some differences from the JVM version:

1. **Completeness**: Not all Java standard library classes are implemented
2. **Platform specificity**: Some APIs may have slightly different behavior on different platforms
3. **Performance characteristics**: Different performance trade-offs compared to the JVM
4. **String interning**: String interning is simplified compared to the JVM implementation
5. **Native resource management**: More explicit resource management in some cases

## Testing

The javalib implementation is extensively tested to ensure compatibility with Java semantics across platforms.

### Test Organization

```mermaid
flowchart TD
    TestSuite["javalib Test Suite"]
    
    TestSuite --> UnitTests["unit-tests/shared/\nPlatform-independent tests"]
    TestSuite --> NativeTests["unit-tests/native/\nPlatform-specific tests"]
    TestSuite --> JVMTests["unit-tests/jvm/\nJVM comparison tests"]
    
    UnitTests --> StringTest["StringTest.scala\nString operations"]
    UnitTests --> FilesTest["FilesTest.scala\nFile operations"]
    UnitTests --> SocketTest["ServerSocketTest.scala\nNetworking"]
    
    NativeTests --> PosixTest["posixlib tests\nDirect POSIX API tests"]
    
    JVMTests --> DenyList["DenylistedTests.txt\nKnown differences"]
```

### Test Coverage Areas

The test suite includes:

| Component | Test Files | Key Test Areas |
|-----------|-----------|----------------|
| **String** | `StringTest.scala`, `StringTestOnJDK11.scala`, `StringTestOnJDK15.scala` | Encoding, case conversion, substring operations, Unicode handling |
| **Files** | `FilesTest.scala`, `FilesCopyTest.scala` | File creation, copying, permissions, symbolic links, platform differences |
| **Networking** | `ServerSocketTest.scala`, `SocketTestHelpers.scala` | Socket operations, timeouts, platform-specific socket APIs |
| **Process** | Process tests in `javalib` | Process spawning, I/O redirection, exit codes |

### Platform Testing Strategy

The test suite runs across multiple platforms in CI:
- **Linux**: Tests POSIX API paths and Unix-specific features
- **macOS**: Tests both POSIX and macOS-specific quirks
- **Windows**: Tests Windows API paths and Windows-specific behavior

Tests use `Platform.isWindows` and similar flags to conditionally test platform-specific behavior or skip unsupported features.

### JVM Compatibility Testing

`unit-tests/jvm/` contains tests that run on both JVM and Scala Native. The `DenylistedTests.txt` file lists tests that have known differences between JVM and Scala Native behavior.

Common differences include:
- String encoding edge cases
- File system operation timing and ordering
- Platform-specific features unavailable on some systems
- Numeric precision in certain operations

Sources: [unit-tests/shared/src/test/scala/org/scalanative/testsuite/javalib/lang/StringTest.scala:1-100](), [unit-tests/shared/src/test/scala/org/scalanative/testsuite/javalib/nio/file/FilesTest.scala:1-200](), [unit-tests/shared/src/test/scala/org/scalanative/testsuite/javalib/nio/file/FilesCopyTest.scala:1-100](), [unit-tests/native/src/test/scala/org/scalanative/testsuite/posixlib/sys/SocketTestHelpers.scala:1-100](), [unit-tests/jvm/src/test/resources/DenylistedTests.txt:1-30]()

## Conclusion

The Java standard library implementation in Scala Native enables Java code to run on native platforms while maintaining Java semantics. It uses a combination of Scala implementation, native system calls, and LLVM intrinsics to provide good performance while ensuring compatibility with Java code.

---

