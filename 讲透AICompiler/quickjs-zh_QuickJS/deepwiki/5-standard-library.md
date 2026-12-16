<!-- source: DeepWiki mcp.deepwiki.com · repo quickjs-zh/QuickJS · page 5 Standard Library · fetched 2026-11-17 -->

# Standard Library

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [bench.md](bench.md)
- [doc/quickjs.html](doc/quickjs.html)
- [doc/quickjs.pdf](doc/quickjs.pdf)
- [readme.txt](readme.txt)

</details>



The Standard Library in QuickJS provides essential functionality beyond the core ECMAScript language features. It consists of global objects and a set of modules that enable file I/O, process management, system interaction, and utility functions. This document covers the structure and components of the standard library and how they integrate with the rest of QuickJS.

For information about the mathematical extensions like BigInt and BigFloat, see [Mathematical Extensions](#6). For details about the core runtime features like JSRuntime and JSContext, see [Core Architecture](#2).

## Overview of the Standard Library

The QuickJS Standard Library consists of several key components that work together to provide essential functionality:

```mermaid
graph TD
    StdLib["Standard Library"] --> Global["Global Objects"]
    StdLib --> StdModule["std Module"]
    StdLib --> OSModule["os Module"] 
    StdLib --> WorkerAPI["Worker API"]
    
    Global --> ScriptArgs["scriptArgs"]
    Global --> Print["print()"]
    Global --> Console["console.log()"]
    
    StdModule --> FileOps["File Operations"]
    StdModule --> StringOps["String Functions"]
    StdModule --> EnvVars["Environment Variables"]
    StdModule --> Eval["Script Evaluation"]
    StdModule --> Error["Error Handling"]
    
    OSModule --> ProcessOps["Process Functions"]
    OSModule --> SysFileOps["Low-level File I/O"]
    OSModule --> SignalHandling["Signal Handling"]
    OSModule --> TimerFunctions["Timers"]
    OSModule --> Workers["Worker Threads"]
```

Sources: [README.md:310-312](), [README.md:329-333]()

## Integration with QuickJS Architecture

The Standard Library is integrated into the QuickJS runtime and interacts with other components of the engine:

```mermaid
flowchart TD
    QuickJS["QuickJS Runtime"] --> CoreEngine["Core Engine"]
    QuickJS --> ModuleSystem["Module System"]
    QuickJS --> StdLib["Standard Library"]
    
    CoreEngine --> JSContext["JSContext"]
    CoreEngine --> JSValue["JSValue System"]
    CoreEngine --> GC["Garbage Collection"]
    
    ModuleSystem --> ModuleLoader["Module Loader"]
    ModuleLoader --> ESModules["ES Modules"]
    ModuleLoader --> NativeModules["Native Modules"]
    
    StdLib --> GlobalObjects["Global Objects"]
    StdLib --> StdModule["std Module"]
    StdLib --> OSModule["os Module"]
    
    GlobalObjects --- JSContext
    StdModule --- NativeModules
    OSModule --- NativeModules
```

Sources: [README.md:312-313](), [README.md:634-635]()

## Global Objects

QuickJS provides several global objects and functions that are available in any JavaScript context without requiring imports:

| Global Object/Function | Description |
|------------------------|-------------|
| `scriptArgs` | Array of command-line arguments. The first element is the script name. |
| `print(...args)` | Prints arguments separated by spaces followed by a newline. |
| `console.log(...args)` | Same as `print()`. |

Sources: [README.md:314-326]()

## std Module

The `std` module provides wrappers for C library functions from `stdlib.h` and `stdio.h`, along with additional utilities for file operations, string manipulation, and process control.

### Module Exports

| Function/Property | Description |
|-------------------|-------------|
| `exit(n)` | Exit the process with code `n`. |
| `evalScript(str)` | Evaluate `str` as a script (global eval). |
| `loadScript(filename)` | Load and evaluate file as a script (global eval). |
| `Error(errno)` | Error constructor with `errno` and `message` properties. |
| `strerror(errno)` | Return a string describing the error. |
| `open(filename, flags)` | Open a file (wrapper for libc's `fopen()`). Throws `std.Error` on I/O errors. |
| `tmpfile()` | Open a temporary file. Throws `std.Error` on I/O errors. |
| `puts(str)` | Equivalent to `std.out.puts(str)`. |
| `printf(fmt, ...args)` | Equivalent to `std.out.printf(fmt, ...args)`. |
| `sprintf(fmt, ...args)` | Equivalent to libc's `sprintf()`. |
| `in`, `out`, `err` | Wrappers for libc's `stdin`, `stdout`, `stderr`. |
| `SEEK_SET`, `SEEK_CUR`, `SEEK_END` | Constants for `seek()`. |
| `global` | Reference to the global object. |
| `gc()` | Manually call the cycle removal algorithm. |
| `getenv(name)` | Get environment variable value or `undefined` if not defined. |

### Error Constants

The `std.Error` constructor includes constants for common error codes:

| Constant | Description |
|----------|-------------|
| `EINVAL` | Invalid argument |
| `EIO` | I/O error |
| `EACCES` | Permission denied |
| `EEXIST` | File exists |
| `ENOSPC` | No space left on device |
| `ENOSYS` | Function not implemented |
| `EBUSY` | Device or resource busy |
| `ENOENT` | No such file or directory |
| `EPERM` | Operation not permitted |
| `EPIPE` | Broken pipe |

### FILE Prototype

The FILE objects returned by `std.open()` and similar functions provide the following methods:

| Method | Description |
|--------|-------------|
| `close()` | Close the file. |
| `puts(str)` | Output string using UTF-8 encoding. |
| `printf(fmt, ...args)` | Formatted printf with the same format as libc printf. |
| `flush()` | Flush buffered file. |
| `seek(offset, whence)` | Seek to a specific file position. |
| `tell()` | Return current file position. |
| `eof()` | Return true if end of file. |
| `fileno()` | Return associated OS handle. |
| `read(buffer, position, length)` | Read bytes from file into ArrayBuffer. |
| `write(buffer, position, length)` | Write bytes from ArrayBuffer to file. |
| `getline()` | Return next line from file, assumed to be UTF-8 encoded. |
| `getByte()` | Return next byte from file. |
| `putByte(c)` | Write one byte to file. |

Sources: [README.md:328-378]()

## os Module

The `os` module provides low-level OS-specific functionality including file access, signals, timers, and asynchronous I/O. OS functions typically return 0 if OK, or a specific OS error code.

### Module Exports

| Function/Property | Description |
|-------------------|-------------|
| `open(filename, flags, mode = 0o666)` | Open a file. Return a handle or <0 if error. |
| `close(fd)` | Close file handle `fd`. |
| `seek(fd, offset, whence)` | Seek in file. Use `std.SEEK_*` for `whence`. |
| `read(fd, buffer, offset, length)` | Read from file handle into ArrayBuffer. |
| `write(fd, buffer, offset, length)` | Write from ArrayBuffer to file handle. |
| `isatty(fd)` | Return `true` if `fd` is a TTY (terminal) handle. |
| `ttyGetWinSize(fd)` | Return TTY size `[width, height]` or `null` if not available. |
| `ttySetRaw(fd)` | Set TTY in raw mode. |
| `remove(filename)` | Remove a file. Return 0 if OK, <0 if error. |
| `rename(oldname, newname)` | Rename a file. Return 0 if OK, <0 if error. |
| `setReadHandler(fd, func)` | Add a read handler for file handle. |
| `setWriteHandler(fd, func)` | Add a write handler for file handle. |
| `signal(signal, func)` | Call `func` when signal `signal` occurs. |
| `setTimeout(func, delay)` | Call function after `delay` milliseconds. |
| `clearTimer(handle)` | Cancel timer. |
| `platform` | Return string representing the platform: `"linux"`, `"darwin"`, `"win32"` or `"js"`. |

### File Open Flags

| Flag | Description |
|------|-------------|
| `O_RDONLY` | Open for reading only |
| `O_WRONLY` | Open for writing only |
| `O_RDWR` | Open for reading and writing |
| `O_APPEND` | Append on each write |
| `O_CREAT` | Create file if it does not exist |
| `O_EXCL` | Error if O_CREAT and the file exists |
| `O_TRUNC` | Truncate file to zero length |
| `O_TEXT` | Open in text mode (Windows specific) |

### Signal Constants

| Constant | Description |
|----------|-------------|
| `SIGINT` | Interrupt signal (Ctrl+C) |
| `SIGABRT` | Abort signal |
| `SIGFPE` | Floating-point exception |
| `SIGILL` | Illegal instruction |
| `SIGSEGV` | Segmentation fault |
| `SIGTERM` | Termination signal |

Sources: [README.md:380-484](), [README.md:575-584]()

## Worker API

The Worker API allows for multi-threaded JavaScript execution, similar to Web Workers in browsers. Workers run in separate threads and communicate through message passing.

```mermaid
sequenceDiagram
    participant MainThread as "Main Thread"
    participant Worker as "Worker Thread"
    
    MainThread->>Worker: new os.Worker(module_filename)
    MainThread->>Worker: worker.postMessage(data)
    Worker->>Worker: self.onmessage(event)
    Worker->>MainThread: self.postMessage(result)
    MainThread->>MainThread: worker.onmessage(event)
```

### Worker Usage

Workers are part of the `os` module and can be created with `new os.Worker(module_filename)`. The API provides:

| Method/Event | Description |
|--------------|-------------|
| `worker.postMessage(obj)` | Send a message to the worker. |
| `worker.onmessage` | Handler called when a message is received from the worker. |
| `worker.onerror` | Handler called when an error occurs in the worker. |

Inside a worker, `self` refers to the worker global object which includes:

| Property/Method | Description |
|-----------------|-------------|
| `self.postMessage(obj)` | Send a message to the parent. |
| `self.onmessage` | Handler called when a message is received from the parent. |

Sources: [README.md:484-590]()

## Using the Standard Library

The Standard Library can be used in different ways depending on the context:

### In the Command Line Interpreter

When using the `qjs` command-line interpreter, the standard library is automatically included. Global objects are directly available, and modules can be imported using:

```javascript
import * as std from 'std';
import * as os from 'os';
```

### In Compiled Applications

When compiling JavaScript applications with `qjsc`, you can use the `--std` option to make the standard library available without explicit imports. Otherwise, you must import modules explicitly.

### Implementation Details

The Standard Library is implemented in native C code, providing efficient access to system resources while maintaining a JavaScript-friendly API. The implementation is contained in several C files in the QuickJS source:

- `quickjs-libc.c`: Implements the `std` and `os` modules
- `quickjs.c`: Integrates the standard library with the core engine

Sources: [README.md:252-265](), [README.md:634-636]()

---

