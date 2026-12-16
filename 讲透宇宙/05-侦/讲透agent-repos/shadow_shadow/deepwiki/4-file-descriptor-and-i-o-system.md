<!-- source: DeepWiki mcp.deepwiki.com · repo shadow/shadow · page 4 File Descriptor and I/O System · fetched 2026-11-19 -->

# File Descriptor and I/O System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/main/host/descriptor/descriptor_table.rs](src/main/host/descriptor/descriptor_table.rs)
- [src/main/host/descriptor/eventfd.rs](src/main/host/descriptor/eventfd.rs)
- [src/main/host/descriptor/mod.rs](src/main/host/descriptor/mod.rs)
- [src/main/host/descriptor/pipe.rs](src/main/host/descriptor/pipe.rs)
- [src/main/host/descriptor/shared_buf.rs](src/main/host/descriptor/shared_buf.rs)
- [src/main/host/descriptor/socket/abstract_unix_ns.rs](src/main/host/descriptor/socket/abstract_unix_ns.rs)
- [src/main/host/descriptor/socket/inet/legacy_tcp.rs](src/main/host/descriptor/socket/inet/legacy_tcp.rs)
- [src/main/host/descriptor/socket/inet/mod.rs](src/main/host/descriptor/socket/inet/mod.rs)
- [src/main/host/descriptor/socket/inet/tcp.rs](src/main/host/descriptor/socket/inet/tcp.rs)
- [src/main/host/descriptor/socket/inet/udp.rs](src/main/host/descriptor/socket/inet/udp.rs)
- [src/main/host/descriptor/socket/mod.rs](src/main/host/descriptor/socket/mod.rs)
- [src/main/host/descriptor/socket/netlink.rs](src/main/host/descriptor/socket/netlink.rs)
- [src/main/host/descriptor/socket/unix.rs](src/main/host/descriptor/socket/unix.rs)
- [src/main/host/syscall/handler/eventfd.rs](src/main/host/syscall/handler/eventfd.rs)
- [src/main/host/syscall/handler/fcntl.rs](src/main/host/syscall/handler/fcntl.rs)
- [src/main/host/syscall/handler/ioctl.rs](src/main/host/syscall/handler/ioctl.rs)
- [src/main/host/syscall/handler/mod.rs](src/main/host/syscall/handler/mod.rs)
- [src/main/host/syscall/handler/random.rs](src/main/host/syscall/handler/random.rs)
- [src/main/host/syscall/handler/sched.rs](src/main/host/syscall/handler/sched.rs)
- [src/main/host/syscall/handler/socket.rs](src/main/host/syscall/handler/socket.rs)
- [src/main/host/syscall/handler/sysinfo.rs](src/main/host/syscall/handler/sysinfo.rs)
- [src/main/host/syscall/handler/time.rs](src/main/host/syscall/handler/time.rs)
- [src/main/host/syscall/handler/unistd.rs](src/main/host/syscall/handler/unistd.rs)
- [src/main/host/syscall/mod.rs](src/main/host/syscall/mod.rs)
- [src/main/host/syscall/protected.c](src/main/host/syscall/protected.c)
- [src/main/host/syscall/protected.h](src/main/host/syscall/protected.h)
- [src/main/utility/byte_queue.rs](src/main/utility/byte_queue.rs)
- [src/main/utility/syscall.rs](src/main/utility/syscall.rs)
- [src/test/dup/test_dup.rs](src/test/dup/test_dup.rs)
- [src/test/eventfd/test_eventfd.rs](src/test/eventfd/test_eventfd.rs)
- [src/test/pipe/test_pipe.rs](src/test/pipe/test_pipe.rs)

</details>



## Purpose and Scope

This document describes Shadow's file descriptor and I/O abstraction system. It covers the complete descriptor management infrastructure including `DescriptorTable` for managing file descriptor mappings, the layered file abstraction (`Descriptor`, `CompatFile`, `OpenFile`, `File`), and the various file type implementations (pipes, eventfds, sockets, timerfds, epolls). 

For detailed information about specific file types:
- Socket implementations and network I/O: see [Socket and Descriptor Management](#4.1)
- Packet processing and TCP: see [Network Packet Processing](#4.2)
- Epoll event monitoring: see [Epoll Event Monitoring](#4.3)

For syscall interception and handling: see [System Call Interception](#3)

## Architecture Overview

Shadow implements a POSIX-compatible file descriptor system with multiple abstraction layers. Each layer serves a distinct purpose:

1. **DescriptorTable**: Maps integer file descriptors to `Descriptor` objects
2. **Descriptor**: Represents a file descriptor with flags (e.g., `FD_CLOEXEC`)
3. **CompatFile**: Compatibility layer supporting both Rust and legacy C implementations
4. **OpenFile**: POSIX file description (analogous to Linux `struct file`) with reference counting
5. **File**: Polymorphic enum wrapping specific file type implementations

This design separates concerns: descriptor numbering and flags are managed independently from file state and operations, while reference counting ensures proper cleanup when file descriptors are closed or duplicated.

**Sources:** [src/main/host/descriptor/mod.rs:1-685]()

## Descriptor Hierarchy

```mermaid
graph TB
    Thread["Thread"]
    DT["DescriptorTable<br/>BTreeMap&lt;DescriptorHandle, Descriptor&gt;"]
    DH["DescriptorHandle<br/>u32 wrapper"]
    Desc["Descriptor<br/>+ flags: DescriptorFlags"]
    CF["CompatFile enum"]
    OF["OpenFile<br/>Arc&lt;OpenFileInner&gt;"]
    LFC["LegacyFileCounter<br/>Arc&lt;CountedLegacyFileRef&gt;"]
    File["File enum"]
    
    Thread -->|"descriptor_table_borrow()"| DT
    DT -->|"get(fd)"| Desc
    DT -->|"key type"| DH
    Desc -->|"file: CompatFile"| CF
    CF -->|"New variant"| OF
    CF -->|"Legacy variant"| LFC
    OF -->|"inner_file()"| File
    
    File -->|"variants"| Pipe["Pipe"]
    File -->|"variants"| EventFd["EventFd"]
    File -->|"variants"| Socket["Socket"]
    File -->|"variants"| TimerFd["TimerFd"]
    File -->|"variants"| Epoll["Epoll"]
```

**Descriptor Management Flow**

The descriptor hierarchy enables Shadow to maintain both new Rust-based file implementations and legacy C implementations. When a syscall handler needs to access a file, it:

1. Borrows the thread's `DescriptorTable`
2. Looks up the `Descriptor` by file descriptor number
3. Extracts the `CompatFile` to determine if it's Rust or legacy C
4. For Rust files, accesses the inner `File` through `OpenFile`
5. Performs operations on the specific file type

**Sources:** [src/main/host/descriptor/mod.rs:161-685](), [src/main/host/descriptor/descriptor_table.rs:1-266]()

## DescriptorTable

The `DescriptorTable` manages the mapping from integer file descriptor numbers to `Descriptor` objects. It implements efficient allocation and reuse of file descriptor numbers.

### Key Components

| Field | Type | Purpose |
|-------|------|---------|
| `descriptors` | `BTreeMap<DescriptorHandle, Descriptor>` | Active file descriptors |
| `available_indices` | `BTreeSet<u32>` | Released descriptors available for reuse |
| `next_index` | `u32` | Next candidate descriptor number |

### Descriptor Allocation

```mermaid
graph LR
    Register["register_descriptor(desc)"]
    CheckAvail{"available_indices<br/>not empty?"}
    ReuseIdx["Reuse lowest<br/>available index"]
    FindNext["Search from<br/>next_index"]
    CheckMax{"index > FD_MAX?"}
    Insert["Insert into<br/>descriptors map"]
    Error["Return ENFILE"]
    
    Register --> CheckAvail
    CheckAvail -->|"Yes"| ReuseIdx
    CheckAvail -->|"No"| FindNext
    ReuseIdx --> Insert
    FindNext --> CheckMax
    CheckMax -->|"No"| Insert
    CheckMax -->|"Yes"| Error
```

The allocation strategy prioritizes reusing low-numbered file descriptors (as required by POSIX), while efficiently handling sparse descriptor spaces created by operations like `dup2()`.

**File Descriptor Limits**

Shadow enforces `FD_MAX = i32::MAX` as the maximum file descriptor number, since POSIX requires file descriptors to fit in `libc::c_int`.

**Sources:** [src/main/host/descriptor/descriptor_table.rs:13-266]()

### Core Operations

**Registration**

```rust
// Register descriptor at lowest available index
pub fn register_descriptor(&mut self, descriptor: Descriptor) 
    -> Result<DescriptorHandle, Errno>

// Register at specific index (used by dup2)
pub fn register_descriptor_with_fd(&mut self, descriptor: Descriptor, 
    fd: DescriptorHandle) -> Option<Descriptor>
```

When registering at a specific index with `register_descriptor_with_fd()`, if a descriptor already exists at that index, it is returned so the caller can close it.

**Deregistration**

```rust
pub fn deregister_descriptor(&mut self, fd: DescriptorHandle) 
    -> Option<Descriptor>
```

Deregistering removes the descriptor from the table and adds the index to `available_indices` for future reuse.

**Sources:** [src/main/host/descriptor/descriptor_table.rs:102-170]()

## Descriptor

A `Descriptor` represents a single file descriptor entry, combining a reference to a file with descriptor-specific flags.

### Structure

```rust
pub struct Descriptor {
    file: CompatFile,           // The file this descriptor points to
    flags: DescriptorFlags,     // Descriptor flags (e.g., FD_CLOEXEC)
    _counter: ObjectCounter,
}
```

### Descriptor Flags

Descriptor flags are per-file-descriptor properties (not shared across duplicated descriptors):

| Flag | Description |
|------|-------------|
| `FD_CLOEXEC` | Close-on-exec: close this descriptor on `execve()` |

Unlike file status flags (stored in `FileStatus`), descriptor flags are specific to each descriptor. When a descriptor is duplicated with `dup()` or `dup2()`, the new descriptor has its own independent flags.

**Sources:** [src/main/host/descriptor/mod.rs:473-577]()

### Duplication

```rust
pub fn dup(&self, flags: DescriptorFlags) -> Self
```

Duplication creates a new `Descriptor` pointing to the same `CompatFile` (and thus the same underlying `OpenFile` or `LegacyFileCounter`). The caller must explicitly specify flags for the new descriptor, as they are not copied by default.

**Sources:** [src/main/host/descriptor/mod.rs:525-531]()

## CompatFile: Rust and Legacy C Integration

`CompatFile` is an enumeration that enables Shadow to maintain both new Rust-based file implementations and legacy C implementations during the migration from C to Rust.

```rust
pub enum CompatFile {
    New(OpenFile),              // Rust implementation
    Legacy(LegacyFileCounter),  // C implementation wrapper
}
```

### Legacy C Integration

```mermaid
graph TB
    CF["CompatFile::Legacy"]
    LFC["LegacyFileCounter<br/>open_count: Arc&lt;()&gt;"]
    CLFR["CountedLegacyFileRef<br/>HostTreePointer&lt;c::LegacyFile&gt;"]
    CLF["c::LegacyFile*<br/>C legacy file"]
    
    CF --> LFC
    LFC -->|"file: Option&lt;T&gt;"| CLFR
    CLFR -->|"unsafe ptr()"| CLF
    
    LFC -.->|"Arc strong_count == 1"| Close["Call legacyfile_close()"]
    
    style Close fill:#f9f9f9
```

**Reference Counting for Legacy Files**

`LegacyFileCounter` implements reference counting for C files to match `OpenFile` semantics:

- Each `Descriptor` with a `LegacyFileCounter` holds a counted reference
- When the last `LegacyFileCounter` is dropped, it calls `c::legacyfile_close()`
- This ensures C files are properly closed when all descriptors are removed

**Sources:** [src/main/host/descriptor/mod.rs:614-684]()

### Creating Descriptors from Legacy Files

```rust
// Create from generic legacy file
pub unsafe fn from_legacy_file(legacy_file: *mut c::LegacyFile, 
    descriptor_flags: OFlag) -> Descriptor

// Create from legacy TCP socket
pub unsafe fn descriptor_fromLegacyTcp(legacy_tcp: *mut c::TCP, 
    descriptor_flags: libc::c_int) -> *mut Descriptor
```

These functions take ownership of the legacy file reference without incrementing the reference count, but will decrement it when the descriptor is dropped.

**Sources:** [src/main/host/descriptor/mod.rs:556-731]()

## OpenFile: POSIX File Description

`OpenFile` represents a POSIX file description, analogous to Linux's `struct file`. Multiple file descriptors can point to the same `OpenFile` (e.g., after `dup()` or `fork()`).

### Structure and Lifecycle

```rust
pub struct OpenFile {
    inner: Arc<OpenFileInner>,
    _counter: ObjectCounter,
}

struct OpenFileInner {
    file: Option<File>,
    _counter: ObjectCounter,
}
```

**Reference Counting Semantics**

- Each `OpenFile` is wrapped in an `Arc`, allowing multiple `Descriptor` objects to share the same file description
- When the last `OpenFile` is dropped, the inner `File` is closed
- The `has_open_file` flag on `File` prevents creating multiple `OpenFile` instances for the same `File`

**Sources:** [src/main/host/descriptor/mod.rs:389-471]()

### File Closing

```rust
pub fn close(self, cb_queue: &mut CallbackQueue) 
    -> Option<Result<(), SyscallError>>
```

The `close()` method consumes the `OpenFile`. If this is the last reference (determined by `Arc::into_inner()`), it closes the underlying `File` and returns the result. Otherwise, it returns `None`.

This ensures that file cleanup only occurs when all file descriptors referencing the file have been closed.

**Sources:** [src/main/host/descriptor/mod.rs:432-438]()

## File Enum: Polymorphic File Type Wrapper

The `File` enum provides a polymorphic interface to different file type implementations. Each variant wraps a reference-counted file object.

```rust
pub enum File {
    Pipe(Arc<AtomicRefCell<pipe::Pipe>>),
    EventFd(Arc<AtomicRefCell<eventfd::EventFd>>),
    Socket(Socket),
    TimerFd(Arc<AtomicRefCell<timerfd::TimerFd>>),
    Epoll(Arc<AtomicRefCell<epoll::Epoll>>),
}
```

### Borrowing and Type Dispatch

```mermaid
graph TB
    File["File enum"]
    FR["FileRef enum"]
    FRM["FileRefMut enum"]
    
    File -->|"borrow()"| FR
    File -->|"borrow_mut()"| FRM
    
    FR -.->|"state()<br/>mode()<br/>status()<br/>stat()"| Methods1["Common methods"]
    FRM -.->|"readv()<br/>writev()<br/>close()<br/>ioctl()"| Methods2["Mutable operations"]
    
    FRM -->|"Pipe variant"| PipeOps["Pipe::readv()<br/>Pipe::writev()"]
    FRM -->|"Socket variant"| SocketOps["Socket::recvmsg()<br/>Socket::sendmsg()"]
    FRM -->|"EventFd variant"| EventOps["EventFd::read()<br/>EventFd::write()"]
```

**Atomic Reference Cells**

All file types use `Arc<AtomicRefCell<T>>` for interior mutability with runtime borrow checking. This allows:
- Safe borrowing across async boundaries
- Dynamic borrow checking (panics on conflicting borrows)
- Shared ownership across multiple subsystems

**Sources:** [src/main/host/descriptor/mod.rs:161-245]()

### Common File Operations

All file types implement a common interface through the `FileRef` and `FileRefMut` types:

| Operation | Description |
|-----------|-------------|
| `state()` | Returns `FileState` flags (READABLE, WRITABLE, CLOSED) |
| `mode()` | Returns `FileMode` flags (READ, WRITE) |
| `status()` | Returns `FileStatus` flags (NONBLOCK, APPEND) |
| `readv()` | Read into I/O vectors |
| `writev()` | Write from I/O vectors |
| `close()` | Close the file |
| `ioctl()` | Device-specific operations |
| `add_listener()` | Register state change listener |

**Sources:** [src/main/host/descriptor/mod.rs:266-341]()

## File State and Status Flags

Shadow maintains three types of flags for files:

### FileStatus

```rust
bitflags! {
    pub struct FileStatus: i32 {
        const NONBLOCK = O_NONBLOCK.bits();
        const APPEND = O_APPEND.bits();
        const ASYNC = O_ASYNC.bits();
        const DIRECT = O_DIRECT.bits();
        const NOATIME = O_NOATIME.bits();
    }
}
```

File status flags control file behavior and can be modified with `fcntl()` using `F_SETFL`. These flags are stored in the `File` and shared across all file descriptors pointing to the same file description.

**Sources:** [src/main/host/descriptor/mod.rs:30-58]()

### FileMode

```rust
bitflags! {
    pub struct FileMode: u32 {
        const READ = 0b00000001;
        const WRITE = 0b00000010;
    }
}
```

File mode flags indicate whether a file is open for reading and/or writing. These are set when the file is opened and cannot be changed later.

**Sources:** [src/main/host/descriptor/mod.rs:60-109]()

### FileState

```rust
bitflags! {
    pub struct FileState: u16 {
        const ACTIVE = 1 << 0;
        const READABLE = 1 << 1;      // Can read (data available)
        const WRITABLE = 1 << 2;      // Can write (buffer space available)
        const CLOSED = 1 << 3;
        const FUTEX_WAKEUP = 1 << 4;
        const CHILD_EVENT = 1 << 5;
        const SOCKET_ALLOWING_CONNECT = 1 << 6;
        const RDHUP = 1 << 7;         // Read hang-up (peer closed write)
    }
}
```

File state flags represent the current state of a file and are used for event notification (e.g., epoll). These flags change dynamically as data becomes available or buffers fill.

**Relationship to Epoll Events**

`FileState` flags are designed to match epoll event semantics:
- `READABLE` corresponds to `EPOLLIN`
- `WRITABLE` corresponds to `EPOLLOUT`
- `RDHUP` corresponds to `EPOLLRDHUP`

When these flags change, listeners (including epoll instances) are notified.

**Sources:** [src/main/host/descriptor/mod.rs:111-149]()

## Pipe Implementation

Pipes provide unidirectional byte stream communication between processes or threads. Shadow implements pipes as a shared buffer with reader and writer endpoints.

### Pipe Structure

```rust
pub struct Pipe {
    buffer: Option<Arc<AtomicRefCell<SharedBuf>>>,
    event_source: StateEventSource,
    state: FileState,
    mode: FileMode,                  // READ or WRITE
    status: FileStatus,
    write_mode: WriteMode,           // Stream or Packet (O_DIRECT)
    buffer_event_handle: Option<BufferHandle>,
    reader_handle: Option<ReaderHandle>,
    writer_handle: Option<WriterHandle>,
    has_open_file: bool,
}
```

### Pipe Creation and Connection

```mermaid
graph LR
    Create["pipe() syscall"]
    NewPipes["Create two Pipe objects"]
    SharedBuf["Create SharedBuf"]
    Connect["Connect both pipes<br/>to shared buffer"]
    Register["Register in<br/>DescriptorTable"]
    
    Create --> NewPipes
    NewPipes --> SharedBuf
    SharedBuf --> Connect
    Connect --> Register
    
    Connect -.->|"READ mode"| ReaderEnd["Reader endpoint<br/>+ reader_handle<br/>+ buffer listener"]
    Connect -.->|"WRITE mode"| WriterEnd["Writer endpoint<br/>+ writer_handle<br/>+ buffer listener"]
```

**Shared Buffer Connection**

Pipes use `SharedBuf` for data storage (see [Shared Buffer System](#shared-buffer) below). The read and write ends of a pipe are separate `Pipe` objects that share the same `SharedBuf` instance:

- Reader pipe: Has `mode = FileMode::READ` and a `ReaderHandle`
- Writer pipe: Has `mode = FileMode::WRITE` and a `WriterHandle`

**Sources:** [src/main/host/descriptor/pipe.rs:1-357]()

### Read and Write Operations

**Reading**

```rust
pub fn readv(&mut self, iovs: &[IoVec], offset: Option<libc::off_t>, 
    flags: libc::c_int, mem: &mut MemoryManager, 
    cb_queue: &mut CallbackQueue) -> Result<libc::ssize_t, SyscallError>
```

Reading from a pipe:
1. Validates the pipe is open for reading (`mode.contains(FileMode::READ)`)
2. Creates an `IoVecWriter` to write data into plugin memory
3. Calls `SharedBuf::read()` to transfer bytes
4. Returns `EWOULDBLOCK` if no data available and writers exist

**Writing**

```rust
pub fn writev(&mut self, iovs: &[IoVec], offset: Option<libc::off_t>, 
    flags: libc::c_int, mem: &mut MemoryManager, 
    cb_queue: &mut CallbackQueue) -> Result<libc::ssize_t, SyscallError>
```

Writing to a pipe:
1. Validates the pipe is open for writing (`mode.contains(FileMode::WRITE)`)
2. Returns `EPIPE` if no readers exist
3. Handles stream vs. packet mode (controlled by `O_DIRECT` flag)
4. Uses `SharedBuf::write_stream()` or `write_packet()`

**Sources:** [src/main/host/descriptor/pipe.rs:124-232]()

### Stream vs. Packet Mode

Pipes support two write modes:

| Mode | Behavior | Atomicity |
|------|----------|-----------|
| Stream | Default mode, merges consecutive writes | Not atomic |
| Packet | Enabled with `O_DIRECT`, maintains write boundaries | Atomic up to `PIPE_BUF` bytes |

The mode can change dynamically based on the `O_DIRECT` status flag.

**Sources:** [src/main/host/descriptor/pipe.rs:190-231]()

## EventFd Implementation

EventFds provide a file descriptor-based event notification mechanism. They maintain a 64-bit counter that can be incremented (written) and read.

### EventFd Structure

```rust
pub struct EventFd {
    counter: u64,
    is_semaphore: bool,  // EFD_SEMAPHORE: read decrements by 1 instead of resetting
    status: FileStatus,
    state: FileState,
    event_source: StateEventSource,
    has_open_file: bool,
}
```

### EventFd Operations

**Writing (Incrementing Counter)**

```rust
impl Write for EventFd {
    fn write(&mut self, buf: &[u8]) -> std::io::Result<usize> {
        // Read 8-byte value from buffer
        // Add to counter (fail if would overflow)
        // Update state to READABLE if counter > 0
    }
}
```

**Reading (Consuming Counter)**

```rust
impl Read for EventFd {
    fn read(&mut self, buf: &mut [u8]) -> std::io::Result<usize> {
        if is_semaphore {
            // Decrement counter by 1, return 1
        } else {
            // Reset counter to 0, return previous value
        }
        // Update state to WRITABLE
    }
}
```

**Blocking Behavior**

- Write blocks if counter would overflow (≥ `u64::MAX - 1`)
- Read blocks if counter is 0
- `EFD_NONBLOCK` flag controls blocking vs. returning `EAGAIN`

**Sources:** [src/main/host/descriptor/eventfd.rs:1-277]()

## Socket Overview

Sockets are complex file types that support network communication. The socket system is organized hierarchically:

```rust
pub enum Socket {
    Unix(Arc<AtomicRefCell<UnixSocket>>),
    Inet(InetSocket),
    Netlink(Arc<AtomicRefCell<NetlinkSocket>>),
}

pub enum InetSocket {
    LegacyTcp(Arc<AtomicRefCell<LegacyTcpSocket>>),
    Tcp(Arc<AtomicRefCell<TcpSocket>>),
    Udp(Arc<AtomicRefCell<UdpSocket>>),
}
```

Sockets implement additional operations beyond standard file operations:

- `bind()`: Bind to an address
- `listen()`: Start listening for connections (connection-oriented sockets)
- `connect()`: Connect to a peer
- `accept()`: Accept incoming connections
- `sendmsg()` / `recvmsg()`: Send/receive messages with ancillary data
- `getsockname()` / `getpeername()`: Query addresses

For detailed socket implementation information, see [Socket and Descriptor Management](#4.1).

**Sources:** [src/main/host/descriptor/socket/mod.rs:1-397](), [src/main/host/descriptor/socket/inet/mod.rs:1-485]()

## Shared Buffer System

`SharedBuf` is a specialized buffer used by pipes and Unix sockets to enable efficient data sharing between endpoints.

### SharedBuf Architecture

```mermaid
graph TB
    SB["SharedBuf"]
    BQ["ByteQueue<br/>LinkedList of chunks"]
    Readers["num_readers: u16<br/>reader handles"]
    Writers["num_writers: u16<br/>writer handles"]
    Events["StateEventSource<br/>notify on changes"]
    
    SB --> BQ
    SB --> Readers
    SB --> Writers
    SB --> Events
    
    BQ -->|"Stream data"| StreamChunk["Stream chunks<br/>can be merged"]
    BQ -->|"Packet data"| PacketChunk["Packet chunks<br/>preserve boundaries"]
```

### Buffer State Tracking

`SharedBuf` tracks reader and writer counts to implement proper blocking and signaling semantics:

```rust
pub struct SharedBuf {
    queue: ByteQueue,
    max_len: usize,
    state: BufferState,
    num_readers: u16,
    num_writers: u16,
    event_source: EventSource<(BufferState, BufferState, BufferSignals)>,
}
```

**Reader/Writer Lifecycle**

```rust
// Register a reader (increments num_readers)
pub fn add_reader(&mut self, cb_queue: &mut CallbackQueue) -> ReaderHandle

// Register a writer (increments num_writers)
pub fn add_writer(&mut self, cb_queue: &mut CallbackQueue) -> WriterHandle

// Remove a reader (decrements num_readers, may signal EOF)
pub fn remove_reader(&mut self, handle: ReaderHandle, 
    cb_queue: &mut CallbackQueue)

// Remove a writer (decrements num_writers, may signal EOF)
pub fn remove_writer(&mut self, handle: WriterHandle, 
    cb_queue: &mut CallbackQueue)
```

When the last writer is removed, the buffer signals that no more data will be written, allowing blocked readers to return 0 (EOF). Similarly, when the last reader is removed, writers may receive `EPIPE`.

**Sources:** [src/main/host/descriptor/shared_buf.rs:1-412]()

### ByteQueue: Zero-Copy Buffer

`SharedBuf` uses `ByteQueue` for underlying storage, which provides zero-copy semantics using the `bytes` crate:

```rust
pub struct ByteQueue {
    bytes: LinkedList<ByteChunk>,
    unused_buffer: Option<BytesMut>,
    length: usize,
    default_chunk_capacity: usize,
}
```

**Stream vs. Packet Storage**

- **Stream chunks**: Consecutive stream writes may be merged into a single chunk for efficiency
- **Packet chunks**: Each packet is stored in its own chunk to preserve message boundaries

This enables efficient data transfer between pipes/sockets without copying bytes:
1. Writer creates a `Bytes` object with data
2. `ByteQueue` stores the `Bytes` object directly
3. Reader extracts the `Bytes` object and reads from it
4. The underlying memory is reference-counted and shared

**Sources:** [src/main/utility/byte_queue.rs:1-489]()

## Integration with Syscall Handlers

Syscall handlers interact with the file descriptor system through a well-defined flow.

### Descriptor Lookup Pattern

```mermaid
graph TB
    Syscall["read() / write() syscall"]
    CheckBlocked{"Previously<br/>blocked?"}
    GetActive["Get active_file from<br/>syscall_condition"]
    GetTable["descriptor_table_borrow()"]
    Lookup["get_descriptor(fd)"]
    CheckCompat{"CompatFile<br/>variant?"}
    UseLegacy["Call legacy C handler"]
    GetInner["file.inner_file()"]
    Dispatch["Dispatch to<br/>file type method"]
    
    Syscall --> CheckBlocked
    CheckBlocked -->|"Yes"| GetActive
    CheckBlocked -->|"No"| GetTable
    GetTable --> Lookup
    Lookup --> CheckCompat
    CheckCompat -->|"Legacy"| UseLegacy
    CheckCompat -->|"New"| GetInner
    GetInner --> Dispatch
    GetActive --> GetInner
```

**Blocked Syscall Handling**

When a syscall blocks (e.g., reading from an empty pipe), the handler:
1. Returns `SyscallError::Blocked` with a `SyscallCondition`
2. Stores the `OpenFile` in the condition via `set_active_file()`
3. On syscall restart, retrieves the file from the condition instead of re-looking it up

This ensures the file remains accessible even if the descriptor is closed while blocked.

**Sources:** [src/main/host/syscall/handler/unistd.rs:188-285]()

### Read Syscall Implementation

```rust
pub fn read(ctx: &mut SyscallContext, fd: std::ffi::c_int, 
    buf_ptr: ForeignPtr<u8>, buf_size: usize) 
    -> Result<isize, SyscallError>
```

The `read()` syscall handler demonstrates the complete flow:

1. **Retrieve file**: Check if previously blocked, otherwise look up in descriptor table
2. **Handle legacy**: If `CompatFile::Legacy`, delegate to C handler
3. **Create I/O vector**: Wrap buffer pointer and size in `IoVec`
4. **Dispatch**: Call `File::readv()` which dispatches to the specific file type
5. **Handle blocking**: If operation blocks, store file in syscall condition
6. **Return result**: Return number of bytes read or error

**Sources:** [src/main/host/syscall/handler/unistd.rs:181-231]()

### Write Syscall Implementation

```rust
pub fn write(ctx: &mut SyscallContext, fd: std::ffi::c_int, 
    buf_ptr: ForeignPtr<u8>, buf_size: usize) 
    -> Result<isize, SyscallError>
```

The `write()` syscall follows a similar pattern to `read()`:

1. Retrieve file (from condition if blocked, otherwise from descriptor table)
2. Check for legacy file and delegate if needed
3. Create I/O vector for the write buffer
4. Call `File::writev()` to perform the write
5. Handle blocking and store file in condition if blocked
6. Return bytes written or error

**Sources:** [src/main/host/syscall/handler/unistd.rs:302-367]()

### Socket Syscall Example

```rust
pub fn sendto(ctx: &mut SyscallContext, fd: std::ffi::c_int, 
    buf_ptr: ForeignPtr<u8>, buf_len: libc::size_t, 
    flags: std::ffi::c_int, addr_ptr: ForeignPtr<u8>, 
    addr_len: libc::socklen_t) -> Result<libc::ssize_t, SyscallError>
```

Socket syscalls follow a similar pattern but include additional logic:

1. Retrieve file (checking for blocked state)
2. Verify file is a socket (`File::Socket`)
3. Parse socket address from plugin memory
4. Create `SendmsgArgs` structure with buffer, address, and flags
5. Call `Socket::sendmsg()` which dispatches to protocol implementation
6. Store file in condition if blocked
7. Return bytes sent or error

**Sources:** [src/main/host/syscall/handler/socket.rs:193-263]()

## File Descriptor Operations

### Creation Operations

| Syscall | Handler | Creates |
|---------|---------|---------|
| `open()` / `openat()` | `handler/file.rs` | File-backed file |
| `pipe()` / `pipe2()` | `handler/unistd.rs` | Pair of pipes |
| `socket()` | `handler/socket.rs` | Socket |
| `socketpair()` | `handler/socket.rs` | Pair of connected sockets |
| `eventfd()` / `eventfd2()` | `handler/eventfd.rs` | Event file descriptor |
| `timerfd_create()` | `handler/timerfd.rs` | Timer file descriptor |
| `epoll_create()` / `epoll_create1()` | `handler/epoll.rs` | Epoll instance |

Each creation syscall:
1. Creates the appropriate `File` variant
2. Wraps it in `OpenFile` for reference counting
3. Wraps that in `CompatFile::New`
4. Wraps that in `Descriptor` with appropriate flags
5. Registers in the `DescriptorTable`

**Sources:** [src/main/host/syscall/handler/mod.rs:368-511]()

### Duplication Operations

```rust
// Duplicate at lowest available fd
pub fn dup(ctx: &mut SyscallContext, fd: std::ffi::c_int) 
    -> Result<DescriptorHandle, SyscallError>

// Duplicate to specific fd
pub fn dup2(ctx: &mut SyscallContext, old_fd: std::ffi::c_int, 
    new_fd: std::ffi::c_int) 
    -> Result<DescriptorHandle, SyscallError>

// Duplicate to specific fd with flags
pub fn dup3(ctx: &mut SyscallContext, old_fd: std::ffi::c_int, 
    new_fd: std::ffi::c_int, flags: std::ffi::c_int) 
    -> Result<DescriptorHandle, SyscallError>
```

All duplication operations:
1. Look up the source descriptor
2. Call `Descriptor::dup()` to create a new descriptor (sharing the same `CompatFile`)
3. Register the new descriptor in the table
4. For `dup2()`/`dup3()`, close any existing descriptor at the target fd

**Sources:** [src/main/host/syscall/handler/unistd.rs:57-179]()

### Close Operation

```rust
pub fn close(ctx: &mut SyscallContext, fd: std::ffi::c_int) 
    -> Result<(), SyscallError>
```

Closing a file descriptor:
1. Deregisters the descriptor from the table (always succeeds)
2. Calls `Descriptor::close()` which calls `CompatFile::close()`
3. For `New` files, calls `OpenFile::close()`, which only closes the `File` if this was the last reference
4. Returns any errors from closing (per POSIX, errors occur after fd is released)

**Sources:** [src/main/host/syscall/handler/unistd.rs:31-55]()

## Event Notification System

Files maintain state and notify listeners when state changes occur. This is the foundation for epoll and similar I/O multiplexing mechanisms.

### StateEventSource

Each file type includes a `StateEventSource` for managing listeners:

```rust
pub struct StateEventSource {
    listeners: EventSource<(FileState, FileState, FileSignals)>,
}
```

Listeners are notified with three parameters:
1. **Old state**: Previous `FileState` flags
2. **New state**: Current `FileState` flags  
3. **Signals**: Additional signals like `READ_BUFFER_GREW`

### Adding Listeners

```rust
pub fn add_listener(
    &mut self,
    monitoring_state: FileState,
    monitoring_signals: FileSignals,
    filter: StateListenerFilter,
    notify_fn: impl Fn(FileState, FileState, FileSignals, &mut CallbackQueue) 
        + Send + Sync + 'static,
) -> StateListenHandle
```

Listeners can specify:
- **monitoring_state**: Which `FileState` flags to watch
- **monitoring_signals**: Which `FileSignals` to watch
- **filter**: Conditions for notification (e.g., edge-triggered vs. level-triggered)

### State Updates

When a file's state changes (e.g., data becomes available in a pipe), it calls:

```rust
fn update_state(
    &mut self,
    mask: FileState,
    new_state: FileState,
    signals: FileSignals,
    cb_queue: &mut CallbackQueue,
)
```

This method:
1. Updates the file's state flags
2. Invokes all registered listeners with the old state, new state, and signals
3. Listeners can then take action (e.g., marking an epoll event as ready)

**Sources:** [src/main/host/descriptor/listener.rs]()

## Summary

Shadow's file descriptor system implements a layered architecture that:

1. **Manages descriptor allocation** through `DescriptorTable` with efficient fd number reuse
2. **Separates concerns** across layers: descriptor flags → file description → file implementation
3. **Supports hybrid Rust/C** implementations via `CompatFile` during migration
4. **Provides reference counting** through `OpenFile` to manage shared file descriptions
5. **Implements polymorphic dispatch** via the `File` enum to different file types
6. **Enables event notification** through `StateEventSource` for I/O multiplexing
7. **Integrates with syscalls** through well-defined lookup and dispatch patterns

This design enables Shadow to emulate POSIX file descriptor semantics while maintaining clean separation between descriptor management, file state, and type-specific implementations.

**Sources:** [src/main/host/descriptor/mod.rs:1-850](), [src/main/host/descriptor/descriptor_table.rs:1-266](), [src/main/host/syscall/handler/mod.rs:1-950]()

---

