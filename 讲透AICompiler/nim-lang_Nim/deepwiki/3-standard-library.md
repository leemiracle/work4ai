<!-- source: DeepWiki mcp.deepwiki.com · repo nim-lang/Nim · page 3 Standard Library · fetched 2026-11-17 -->

# Standard Library

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [changelog.md](changelog.md)
- [compiler/commands.nim](compiler/commands.nim)
- [compiler/condsyms.nim](compiler/condsyms.nim)
- [compiler/extccomp.nim](compiler/extccomp.nim)
- [compiler/lexer.nim](compiler/lexer.nim)
- [compiler/main.nim](compiler/main.nim)
- [compiler/msgs.nim](compiler/msgs.nim)
- [compiler/options.nim](compiler/options.nim)
- [compiler/parser.nim](compiler/parser.nim)
- [compiler/pathutils.nim](compiler/pathutils.nim)
- [compiler/renderer.nim](compiler/renderer.nim)
- [compiler/vmhooks.nim](compiler/vmhooks.nim)
- [compiler/vmops.nim](compiler/vmops.nim)
- [doc/advopt.txt](doc/advopt.txt)
- [doc/grammar.txt](doc/grammar.txt)
- [lib/impure/rdstdin.nim](lib/impure/rdstdin.nim)
- [lib/js/jscore.nim](lib/js/jscore.nim)
- [lib/packages/docutils/dochelpers.nim](lib/packages/docutils/dochelpers.nim)
- [lib/posix/posix.nim](lib/posix/posix.nim)
- [lib/pure/asyncdispatch.nim](lib/pure/asyncdispatch.nim)
- [lib/pure/asyncfile.nim](lib/pure/asyncfile.nim)
- [lib/pure/asynchttpserver.nim](lib/pure/asynchttpserver.nim)
- [lib/pure/asyncnet.nim](lib/pure/asyncnet.nim)
- [lib/pure/base64.nim](lib/pure/base64.nim)
- [lib/pure/browsers.nim](lib/pure/browsers.nim)
- [lib/pure/dynlib.nim](lib/pure/dynlib.nim)
- [lib/pure/fenv.nim](lib/pure/fenv.nim)
- [lib/pure/hashes.nim](lib/pure/hashes.nim)
- [lib/pure/httpclient.nim](lib/pure/httpclient.nim)
- [lib/pure/httpcore.nim](lib/pure/httpcore.nim)
- [lib/pure/json.nim](lib/pure/json.nim)
- [lib/pure/math.nim](lib/pure/math.nim)
- [lib/pure/md5.nim](lib/pure/md5.nim)
- [lib/pure/nativesockets.nim](lib/pure/nativesockets.nim)
- [lib/pure/net.nim](lib/pure/net.nim)
- [lib/pure/os.nim](lib/pure/os.nim)
- [lib/pure/osproc.nim](lib/pure/osproc.nim)
- [lib/pure/parsejson.nim](lib/pure/parsejson.nim)
- [lib/pure/pathnorm.nim](lib/pure/pathnorm.nim)
- [lib/pure/random.nim](lib/pure/random.nim)
- [lib/pure/streamwrapper.nim](lib/pure/streamwrapper.nim)
- [lib/pure/terminal.nim](lib/pure/terminal.nim)
- [lib/std/appdirs.nim](lib/std/appdirs.nim)
- [lib/std/dirs.nim](lib/std/dirs.nim)
- [lib/std/files.nim](lib/std/files.nim)
- [lib/std/paths.nim](lib/std/paths.nim)
- [lib/std/private/jsutils.nim](lib/std/private/jsutils.nim)
- [lib/std/private/osseps.nim](lib/std/private/osseps.nim)
- [lib/std/symlinks.nim](lib/std/symlinks.nim)
- [lib/system.nim](lib/system.nim)
- [lib/windows/winlean.nim](lib/windows/winlean.nim)
- [lib/wrappers/openssl.nim](lib/wrappers/openssl.nim)
- [tests/async/hello.txt](tests/async/hello.txt)
- [tests/async/tasyncfile.nim](tests/async/tasyncfile.nim)
- [tests/int/tints.nim](tests/int/tints.nim)
- [tests/js/ttypedarray.nim](tests/js/ttypedarray.nim)
- [tests/lexer/tunary_minus.nim](tests/lexer/tunary_minus.nim)
- [tests/stdlib/tbase64.nim](tests/stdlib/tbase64.nim)
- [tests/stdlib/tdochelpers.nim](tests/stdlib/tdochelpers.nim)
- [tests/stdlib/tfenv.nim](tests/stdlib/tfenv.nim)
- [tests/stdlib/tfilesanddirs.nim](tests/stdlib/tfilesanddirs.nim)
- [tests/stdlib/tgetfileinfo.nim](tests/stdlib/tgetfileinfo.nim)
- [tests/stdlib/thashes.nim](tests/stdlib/thashes.nim)
- [tests/stdlib/thttpclient.nim](tests/stdlib/thttpclient.nim)
- [tests/stdlib/tjson.nim](tests/stdlib/tjson.nim)
- [tests/stdlib/tjsonmacro.nim](tests/stdlib/tjsonmacro.nim)
- [tests/stdlib/tjsonmacro_reject.nim](tests/stdlib/tjsonmacro_reject.nim)
- [tests/stdlib/tmath.nim](tests/stdlib/tmath.nim)
- [tests/stdlib/tnetconnect.nim](tests/stdlib/tnetconnect.nim)
- [tests/stdlib/tos.nim](tests/stdlib/tos.nim)
- [tests/stdlib/tosproc.nim](tests/stdlib/tosproc.nim)
- [tests/stdlib/tpaths.nim](tests/stdlib/tpaths.nim)
- [tests/stdlib/trandom.nim](tests/stdlib/trandom.nim)
- [tests/stdlib/tstrutils.nim](tests/stdlib/tstrutils.nim)
- [tests/system/tdollars.nim](tests/system/tdollars.nim)
- [tests/vm/tcastint.nim](tests/vm/tcastint.nim)

</details>



The Nim Standard Library is a comprehensive collection of modules providing essential functionality for Nim programs. It consists of the implicitly imported core system module and numerous additional modules covering file operations, networking, string manipulation, time handling, and more. This document provides an overview of the standard library's structure and functionality.

For compiler-specific information, see [Compiler](#2). For development tools, see [Development Tools](#4).

## Core System Module

The `system` module forms the foundation of Nim's standard library. It is implicitly imported by all Nim code, so explicit imports are unnecessary. Defined in `system.nim`, this module provides fundamental types, operations, memory management, and exception handling.

```mermaid
graph TD
    subgraph "system.nim Core Components"
        BasicTypes["Basic Types"] --> |"includes"| TypeClasses["int, float, string, seq, etc."]
        Operators["Operators"] --> |"includes"| OpExamples["==, +, -, *, etc."]
        Memory["Memory Management"] --> |"includes"| MemFeatures["new, alloc, dealloc, GC"]
        Exceptions["Exception Handling"] --> |"includes"| ExFeatures["try/except, raise"]
    end
```

### Basic Types and Operations

The core system module defines and implements fundamental types like `int`, `float`, `bool`, `char`, `string`, `array`, and `seq`. It provides range types like `Natural` (0 to high(int)) and `Positive` (1 to high(int)).

```nim
type
  byte* = uint8                 # Alias for uint8
  Natural* = range[0..high(int)] # Non-negative integers
  Positive* = range[1..high(int)] # Positive integers
```

Sources: [lib/system.nim:484-492]()

### Memory Management

Nim's system module includes memory management facilities like `new` for creating objects on the heap, memory allocation functions, and garbage collection controls.

```nim
proc new*[T](a: var ref T) {.magic: "New", noSideEffect.}
proc newSeq*[T](s: var seq[T], len: Natural) {.magic: "NewSeq", noSideEffect.}
```

Sources: [lib/system.nim:568-619](), [lib/system.nim:825-841]()

### Exception Handling

The system module defines the exception handling mechanism and exception hierarchy, starting with the `Exception` base class.

```nim
type
  Exception* {.compilerproc, magic: "Exception".} = object of RootObj
    parent*: ref Exception  # Parent exception (can be used as a stack)
    name*: cstring         # Exception name
    msg* {.exportc: "message".}: string # Exception message
    # ...
```

Sources: [lib/system.nim:530-547]()

## OS and File System Operations

The `os` module provides a cross-platform interface for operating system interactions, including file operations, environment variables, process execution, and path manipulation.

```mermaid
graph TD
    subgraph "OS Module Functionality"
        FileOps["File Operations"] --> |"includes"| FileFeatures["fileExists, copyFile, removeFile"]
        DirOps["Directory Operations"] --> |"includes"| DirFeatures["createDir, removeDir, walkDir"]
        PathOps["Path Manipulation"] --> |"includes"| PathFeatures["joinPath, splitPath, normalizePath"]
        ProcOps["Process Operations"] --> |"includes"| ProcFeatures["execCmd, execProcess, sleep"]
        EnvOps["Environment"] --> |"includes"| EnvFeatures["getEnv, setEnv, existsEnv"]
    end
```

### File and Directory Operations

The `os` module provides procedures for file and directory manipulation:

```nim
proc fileExists*(filename: string): bool
proc copyFile*(source, dest: string)
proc createDir*(path: string)
proc removeDir*(dir: string, checkDir = false)
```

Sources: [lib/pure/os.nim:10-46](), [lib/pure/os.nim:223-277]()

### Path Manipulation

The module includes functions for working with file paths:

```nim
proc splitPath*(path: string): tuple[head, tail: string]
proc joinPath*(head, tail: string): string
proc expandTilde*(path: string): string
```

Sources: [lib/pure/os.nim:110-138](), [lib/pure/os.nim:32-46]()

### Process Execution

The `os` module provides functions for executing external processes:

```nim
proc execCmd*(command: string): int
proc execProcess*(command: string, workingDir = "", args: openArray[string] = [],
                  env: StringTableRef = nil, options: set[ProcessOption] = {}): string
```

Sources: [lib/pure/os.nim:484-500](), [lib/pure/osproc.nim:78-118]()

## String Handling

Nim's standard library includes comprehensive string manipulation functionality through various modules, with `strutils.nim` being the primary module.

```mermaid
graph TD
    subgraph "String Manipulation Modules"
        StrUtils["strutils.nim"] --> |"provides"| StrUtilsFeatures["split, join, replace, format"]
        Unicode["unicode.nim"] --> |"provides"| UnicodeFeatures["Unicode operations"]
        ParseUtils["parseutils.nim"] --> |"provides"| ParseUtilsFeatures["parsing utilities"]
        RegEx["re.nim"] --> |"provides"| RegExFeatures["regular expressions"]
        StrFormat["strformat.nim"] --> |"provides"| StrFormatFeatures["string interpolation"]
    end
```

### Basic String Operations

The `strutils` module offers functions for common string operations:

```nim
func split*(s: string, sep: char, maxsplit: int = -1): seq[string]
func join*(a: openArray[string], sep: string = ""): string
func replace*(s, sub: string, by = ""): string
func strip*(s: string, chars: set[char] = Whitespace): string
```

Sources: [lib/pure/strutils.nim:421-506](), [lib/pure/strutils.nim:748-957]()

### Character Classification

Functions for classifying characters are provided:

```nim
func isAlphaAscii*(c: char): bool
func isDigit*(c: char): bool
func isSpaceAscii*(c: char): bool
```

Sources: [lib/pure/strutils.nim:138-174]()

### Case Conversion

The library includes functions for case conversion:

```nim
func toLowerAscii*(c: char): char
func toUpperAscii*(c: char): char
func toLowerAscii*(s: string): string
func toUpperAscii*(s: string): string
```

Sources: [lib/pure/strutils.nim:204-270]()

## Time Handling

The `times` module provides utilities for working with dates, times, and durations.

```mermaid
graph TD
    subgraph "times.nim Components"
        DateTime["DateTime"] --> |"represents"| DateTimeDesc["date and time value"]
        Time["Time"] --> |"represents"| TimeDesc["time as int64 nanoseconds"]
        Duration["Duration"] --> |"represents"| DurationDesc["time span in seconds and nanoseconds"]
        TimeInterval["TimeInterval"] --> |"represents"| TimeIntervalDesc["calendar interval (years, months, etc.)"]
        TimeOps["Time Operations"] --> |"includes"| TimeOpsDesc["now(), utc(), local(), parse(), format()"]
    end
```

### Date and Time Types

The module defines several types for representing time:

```nim
type
  Time* = distinct int64  # Nanoseconds since epoch
  DateTime* = object      # Calendar date + time representation
    # ...
  Duration* = object      # Time duration (seconds + nanoseconds)
    # ...
  TimeInterval* = object  # Calendar interval (years, months, days, etc.)
    # ...
```

Sources: [lib/pure/times.nim:206-244](), [lib/pure/times.nim:1152-1177]()

### Time Operations

Common time operations are provided:

```nim
proc now*(): DateTime  # Current local time
proc utc*(): DateTime  # Current UTC time
proc getTime*(): Time  # Current time as Time
proc parse*(format, timestr: string): DateTime  # Parse time string
proc format*(dt: DateTime, format: string): string  # Format time
```

Sources: [lib/pure/times.nim:1291-1396](), [lib/pure/times.nim:5044-5170]()

## Asynchronous Programming

Nim provides robust support for asynchronous programming through the `asyncdispatch` module and related modules.

```mermaid
graph TD
    subgraph "Async Programming Stack"
        AsyncDispatch["asyncdispatch.nim"] --> |"provides"| EventLoop["Event Loop"]
        AsyncDispatch --> |"provides"| Future["Future Type"]
        AsyncDispatch --> |"provides"| AsyncAwait["async/await mechanism"]
        AsyncNet["asyncnet.nim"] --> |"builds on"| AsyncDispatch
        AsyncNet --> |"provides"| AsyncSockets["Async Socket Operations"]
        AsyncHttpServer["asynchttpserver.nim"] --> |"builds on"| AsyncNet
        AsyncHttpServer --> |"provides"| HttpServer["HTTP Server"]
    end
```

### Future Type and Event Loop

The core of Nim's async model is the `Future` type and event loop:

```nim
type
  Future*[T] = ref object  # Represents a value that will be available in the future
  # ...

proc poll*(timeout = 500) # Poll for events with timeout in milliseconds
proc runForever*()        # Run the event loop forever
```

Sources: [lib/pure/asyncdispatch.nim:229-271]()

### async/await Mechanism

The module provides an `async` pragma and `await` operation for asynchronous programming:

```nim
proc async*(someProc: proc): Future[T]  # Mark a procedure as asynchronous
template await*(fut: Future): untyped   # Await a future's completion
```

Sources: [lib/pure/asyncdispatch.nim:10-19](), [lib/pure/asyncdispatch.nim:67-87]()

### Asynchronous IO

Asynchronous IO operations are provided:

```nim
proc connect*(socket: AsyncSocket, address: string, port: Port): Future[void]
proc send*(socket: AsyncSocket, data: string): Future[void]
proc recv*(socket: AsyncSocket, size: int): Future[string]
```

Sources: [lib/pure/asyncnet.nim:68-73](), [lib/pure/asyncnet.nim:273-321]()

## Networking

Nim's networking stack provides both synchronous and asynchronous interfaces for socket operations, HTTP clients, and HTTP servers.

```mermaid
graph TD
    subgraph "Networking Stack"
        NativeSockets["nativesockets.nim"] --> |"low-level socket API"| Net["net.nim"]
        Net --> |"synchronous sockets"| HttpClient["httpclient.nim"]
        AsyncDispatch["asyncdispatch.nim"] --> |"async foundation"| AsyncNet["asyncnet.nim"]
        AsyncNet --> |"async sockets"| AsyncHttpServer["asynchttpserver.nim"]
        AsyncNet --> |"used by"| HttpClient
    end
```

### Socket Operations

The `net` module provides synchronous socket operations:

```nim
proc newSocket*(domain = AF_INET, typ = SOCK_STREAM, protocol = IPPROTO_TCP): Socket
proc connect*(socket: Socket, address: string, port: Port)
proc send*(socket: Socket, data: string)
proc recv*(socket: Socket, size: int): string
```

Sources: [lib/pure/net.nim:157-177](), [lib/pure/net.nim:744-820]()

### HTTP Client

The `httpclient` module provides an HTTP client for making HTTP requests:

```nim
proc newHttpClient*(userAgent = defUserAgent, maxRedirects = 5,
                  sslContext = defaultSSLContext, proxy: Proxy = nil,
                  timeout = -1, headers = newHttpHeaders()): HttpClient
proc get*(client: HttpClient, url: string): Response
proc post*(client: HttpClient, url: string, body = "",
          multipart: MultipartData = nil): Response
```

Sources: [lib/pure/httpclient.nim:10-76](), [lib/pure/httpclient.nim:762-791]()

### HTTP Server

The `asynchttpserver` module provides an asynchronous HTTP server:

```nim
proc newAsyncHttpServer*(): AsyncHttpServer
proc serve*(server: AsyncHttpServer, port: Port,
           callback: proc (request: Request): Future[void],
           address = ""): Future[void]
```

Sources: [lib/pure/asynchttpserver.nim:10-32](), [lib/pure/asynchttpserver.nim:198-217]()

## Collections and Data Structures

Nim's standard library includes various collection types and data structures.

```mermaid
graph TD
    subgraph "Collections and Data Structures"
        Array["array[T]"] --> |"fixed-size"| ArrayDesc["fixed-size sequence"]
        Seq["seq[T]"] --> |"dynamic"| SeqDesc["dynamic array"]
        Table["Table[K, V]"] --> |"hash table"| TableDesc["key-value store"]
        OrderedTable["OrderedTable[K, V]"] --> |"preserves"| OrderDesc["insertion order"]
        Set["set[T]"] --> |"bit set"| SetDesc["set of elements"]
        Deque["Deque[T]"] --> |"double-ended"| DequeDesc["double-ended queue"]
    end
```

### Sequence Operations

The system module provides sequence operations:

```nim
proc newSeq*[T](len = 0.Natural): seq[T]
proc add*[T](x: var seq[T], y: T)
proc len*[T](x: seq[T]): int
proc `[]`*[T](x: seq[T], i: int): T
```

Sources: [lib/system.nim:633-651](), [lib/system.nim:900-916]()

### Tables

The `tables` module provides hash table implementations:

```nim
type
  Table*[K, V] = object  # Hash table
    # ...
  OrderedTable*[K, V] = object  # Hash table preserving insertion order
    # ...
```

## Platform-specific Libraries

Nim provides platform-specific modules for low-level access to operating system APIs.

### Windows API

The `winlean` module provides a lightweight wrapper around Windows API functions:

```nim
type
  Handle* = int
  DWORD* = int32
  WINBOOL* = int32
  # ...

proc CreateProcessW*(lpApplicationName, lpCommandLine: WideCString,
                   lpProcessAttributes, lpThreadAttributes: pointer,
                   bInheritHandles: WINBOOL, dwCreationFlags: DWORD,
                   lpEnvironment, lpCurrentDirectory: pointer,
                   lpStartupInfo: var STARTUPINFO,
                   lpProcessInformation: var PROCESS_INFORMATION): WINBOOL
```

Sources: [lib/windows/winlean.nim:21-43](), [lib/windows/winlean.nim:106-132]()

### POSIX API

The `posix` module provides access to POSIX APIs on Unix-like systems:

```nim
type
  Pid* = distinct int
  Time* = distinct int
  # ...

proc fork*(): Pid
proc waitpid*(pid: Pid, status: ptr cint, options: cint): Pid
proc kill*(pid: Pid, signal: cint): cint
```

Sources: [lib/posix/posix.nim:10-32](), [lib/posix/posix.nim:520-537]()

## SSL Support

Nim provides SSL support through the `ssl_config` and related modules. SSL support is enabled using the `-d:ssl` flag during compilation.

```nim
proc newContext*(protVersion = protSSLv23, verifyMode = CVerifyPeer,
                certFile = "", keyFile = ""): SslContext
proc wrapSocket*(ctx: SslContext, socket: Socket)
proc wrapConnectedSocket*(ctx: SslContext, socket: Socket, handshake: SslHandshakeType,
                        hostname = "")
```

Sources: [lib/pure/net.nim:117-147](), [lib/wrappers/openssl.nim:10-25]()

## Summary

Nim's standard library provides a comprehensive set of modules for various programming tasks, from low-level system operations to high-level abstractions. The library is designed to be cross-platform, with platform-specific details abstracted away where possible. The core `system` module provides fundamental types and operations, while other modules build upon this foundation to provide more specialized functionality.

The following table summarizes the key modules in the standard library:

| Module | Description |
|--------|-------------|
| system.nim | Core types, operators, memory management, exceptions |
| os.nim | File and directory operations, environment variables, process execution |
| strutils.nim | String manipulation, conversion, searching, replacement |
| times.nim | Date and time handling, formatting, parsing |
| asyncdispatch.nim | Asynchronous programming model with futures and event loop |
| net.nim | Synchronous socket operations |
| asyncnet.nim | Asynchronous socket operations |
| httpclient.nim | HTTP client for making HTTP requests |
| asynchttpserver.nim | Asynchronous HTTP server |
| winlean.nim | Windows API wrapper |
| posix.nim | POSIX API interface |

Sources: [lib/system.nim](), [lib/pure/os.nim](), [lib/pure/strutils.nim](), [lib/pure/times.nim](), [lib/pure/asyncdispatch.nim](), [lib/pure/net.nim](), [lib/pure/asyncnet.nim](), [lib/pure/httpclient.nim](), [lib/pure/asynchttpserver.nim](), [lib/windows/winlean.nim](), [lib/posix/posix.nim]()

---

