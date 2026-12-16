<!-- source: DeepWiki mcp.deepwiki.com · repo fearkov/zakuro · extra page Kernel Objects, IPC & Synchronization · fetched 2026-11-16 -->

# Kernel Objects, IPC & Synchronization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/zakuro-core/src/kernel/ipc.rs](crates/zakuro-core/src/kernel/ipc.rs)
- [crates/zakuro-core/src/kernel/mod.rs](crates/zakuro-core/src/kernel/mod.rs)
- [crates/zakuro-core/src/kernel/object.rs](crates/zakuro-core/src/kernel/object.rs)
- [crates/zakuro-core/src/kernel/svc.rs](crates/zakuro-core/src/kernel/svc.rs)
- [crates/zakuro-core/src/kernel/sync.rs](crates/zakuro-core/src/kernel/sync.rs)
- [crates/zakuro-core/src/kernel/thread.rs](crates/zakuro-core/src/kernel/thread.rs)
- [crates/zakuro-core/src/services/dsp.rs](crates/zakuro-core/src/services/dsp.rs)

</details>



This page details the implementation of the CTR HLE kernel's object management subsystem, per-process handle tables, synchronization primitives (mutexes, events, semaphores, timers, and address arbiters), and Thread Local Storage (TLS) IPC command buffers.

---

## 1. Object Store and Handle Tables

The kernel manages kernel resources via a slab-allocated store (`ObjectStore`) and maps them to guest-visible indices via `HandleTable`. 

### `ObjectId` and `KObject`
Guest code interacts with kernel entities through handles, but the kernel internally tracks them using `ObjectId` slab indices [crates/zakuro-core/src/kernel/object.rs:17-20](). The `KObject` enum encapsulates all concrete kernel resource types:

* `Thread(ThreadId)` [crates/zakuro-core/src/kernel/object.rs:23]()
* `Event(Event)` [crates/zakuro-core/src/kernel/object.rs:24]()
* `Mutex(Mutex)` [crates/zakuro-core/src/kernel/object.rs:25]()
* `Semaphore(Semaphore)` [crates/zakuro-core/src/kernel/object.rs:26]()
* `Timer(Timer)` [crates/zakuro-core/src/kernel/object.rs:27]()
* `AddressArbiter(AddressArbiter)` [crates/zakuro-core/src/kernel/object.rs:28]()
* `SharedMemory(SharedMemory)` [crates/zakuro-core/src/kernel/object.rs:29]()
* `ClientSession(ClientSession)` [crates/zakuro-core/src/kernel/object.rs:31]()
* `ClientPort(String)` [crates/zakuro-core/src/kernel/object.rs:33]()
* `Process` [crates/zakuro-core/src/kernel/object.rs:34]()
* `ResourceLimit` [crates/zakuro-core/src/kernel/object.rs:35]()

### Slab Storage & Reference Counting
`ObjectStore` maintains a vector of optional slots and a vector of free indices for reuse [crates/zakuro-core/src/kernel/object.rs:87-90](). Each allocated slot tracks an internal `refcount` used by both guest handles and kernel subsystems to manage object lifecycles safely [crates/zakuro-core/src/kernel/object.rs:80-84](). `ObjectStore::add_ref` increments the reference count [crates/zakuro-core/src/kernel/object.rs:123-127](), and `ObjectStore::release` decrements it, purging the slab entry and recycling the index when the count reaches zero [crates/zakuro-core/src/kernel/object.rs:130-139]().

### Handle Tables & Pseudo-Handles
`HandleTable` maintains a bidirectional mapping between guest-provided `Handle` (`u32`) values and internal `ObjectId` entries [crates/zakuro-core/src/kernel/object.rs:155-161](). Real handles start at `0x0001_0000` to catch uninitialized handle bugs [crates/zakuro-core/src/kernel/object.rs:167-170](). 

Special pseudo-handles are resolved directly by SVC handlers without querying the handle table:
* `CURRENT_THREAD` (`0xFFFF_8000`) [crates/zakuro-core/src/kernel/object.rs:15]()
* `CURRENT_PROCESS` (`0xFFFF_8001`) [crates/zakuro-core/src/kernel/object.rs:14]()

Sources: `crates/zakuro-core/src/kernel/object.rs:1-226`

---

## 2. Synchronization Primitives

Synchronization primitives are stored inside `KObject` variants and managed via kernel wait queues and timer subsystems.

### Mutexes
The `Mutex` struct tracks an recursive lock owner (`Option<ThreadId>`) and a `lock_count` representing how many times the owning thread has acquired the mutex [crates/zakuro-core/src/kernel/sync.rs:47-53]().

### Events & Timers
Events (`Event`) and timers (`Timer`) support three reset behaviors defined by `ResetType` [crates/zakuro-core/src/kernel/sync.rs:8-17]():
1. `OneShot`: Releases exactly one waiting thread and automatically clears its signalled state.
2. `Sticky`: Remains signalled until explicitly cleared via system calls like `svcClearEvent` [crates/zakuro-core/src/kernel/svc.rs:66]().
3. `Pulse`: Releases waiters and immediately clears when signalled.

Timers track expiration ticks (`fire_at`) and periodic reload intervals (`interval`) [crates/zakuro-core/src/kernel/sync.rs:73-80]().

### Address Arbiters (Futexes)
`AddressArbiter` acts as the 3DS kernel equivalent of a futex, allowing threads to park on arbitrary virtual memory addresses [crates/zakuro-core/src/kernel/sync.rs:83-90](). Threads queue into `waiters: Vec<(ThreadId, VAddr)>` [crates/zakuro-core/src/kernel/sync.rs:89]() and are unblocked by `svcArbitrateAddress` based on `ArbitrationType` operations (e.g., `Signal`, `WaitIfLessThan`, `DecrementAndWaitIfLessThan`) [crates/zakuro-core/src/kernel/sync.rs:93-112]().

Sources: `crates/zakuro-core/src/kernel/sync.rs:1-134`

---

## 3. IPC Command Buffers and Descriptors

IPC communication relies on command buffers structured within Thread Local Storage (TLS).

### Command Buffer Layout
`CommandBuffer` reads and writes parameters directly to the thread's TLS IPC buffer area (`TLS_IPC_COMMAND_BUFFER`) [crates/zakuro-core/src/kernel/ipc.rs:87-110]().

The leading header word (`Header`) packs three fields [crates/zakuro-core/src/kernel/ipc.rs:8-30]():
* **Command ID** (bits 16–31): Service request identifier [crates/zakuro-core/src/kernel/ipc.rs:19-21]().
* **Normal Parameters** (bits 6–13): Count of inline 32-bit parameters [crates/zakuro-core/src/kernel/ipc.rs:23-25]().
* **Translate Parameters** (bits 0–5): Count of descriptor words following the normal parameters [crates/zakuro-core/src/kernel/ipc.rs:27-29]().

### Descriptors
`Descriptor` parses translation headers that dictate how handles, static buffers, and mapped memory regions are transferred between client and service processes [crates/zakuro-core/src/kernel/ipc.rs:32-69]():
* `Descriptor::Handles`: Transfers or copies object handles [crates/zakuro-core/src/kernel/ipc.rs:36]().
* `Descriptor::CurrentProcessId`: Substitutes the sender's process ID [crates/zakuro-core/src/kernel/ipc.rs:38]().
* `Descriptor::StaticBuffer`: Points to pre-allocated static receiver buffers [crates/zakuro-core/src/kernel/ipc.rs:40]().
* `Descriptor::MappedBuffer`: Creates temporary read/write windows into the sender's address space [crates/zakuro-core/src/kernel/ipc.rs:42]().

Sources: `crates/zakuro-core/src/kernel/ipc.rs:1-193`

---

## 4. Architecture & Data Flow Diagrams

### Diagram 1: Object Resolution and Handle Mapping
The following diagram illustrates how guest code presents a `Handle` to an SVC, which `HandleTable` resolves to an `ObjectId`, allowing `ObjectStore` to access the concrete `KObject`.

```mermaid
graph TD
    A["GuestCode"] -->|"svcFunction(handle)"| B["svc::dispatch"]
    B -->|"HandleTable::resolve(handle)"| C["HandleTable"]
    C -->|"ObjectId"| D["ObjectStore"]
    D -->|"ObjectStore::get(ObjectId)"| E["KObject"]
    
    sub:KObject["KObject Types"]
    E -->|Mutex| F["Mutex"]
    E -->|Event| G["Event"]
    E -->|Timer| H["Timer"]
    E -->|AddressArbiter| I["AddressArbiter"]
    E -->|ClientSession| J["ClientSession"]
```
Sources: `crates/zakuro-core/src/kernel/svc.rs:33-109`, `crates/zakuro-core/src/kernel/object.rs:21-36`, `crates/zakuro-core/src/kernel/object.rs:155-187`

### Diagram 2: IPC Command Buffer & TLS Data Flow
This diagram shows how IPC command structures flow between guest thread TLS memory, `CommandBuffer` helpers, and service dispatch handlers.

```mermaid
graph TD
    A["GuestThreadTLS"] -->|"TLS_IPC_COMMAND_BUFFER"| B["CommandBuffer::new"]
    B -->|"CommandBuffer::header"| C["Header"]
    C -->|"command_id()"| D["ServiceDispatcher"]
    B -->|"CommandBuffer::get"| E["NormalParameters"]
    B -->|"Descriptor::parse"| F["TranslateDescriptors"]
    D -->|"CommandBuffer::reply"| A
```
Sources: `crates/zakuro-core/src/kernel/ipc.rs:8-69`, `crates/zakuro-core/src/kernel/ipc.rs:87-128`, `crates/zakuro-core/src/services/dsp.rs:144-182`

---

