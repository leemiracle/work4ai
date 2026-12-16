<!-- source: DeepWiki mcp.deepwiki.com · repo RIOT-OS/RIOT · page 3 Core OS Architecture · fetched 2026-11-19 -->

# Core OS Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [core/Kconfig](core/Kconfig)
- [core/cond.c](core/cond.c)
- [core/include/mbox.h](core/include/mbox.h)
- [core/include/msg.h](core/include/msg.h)
- [core/include/mutex.h](core/include/mutex.h)
- [core/include/sched.h](core/include/sched.h)
- [core/include/thread.h](core/include/thread.h)
- [core/include/thread_flags.h](core/include/thread_flags.h)
- [core/lib/include/priority_queue.h](core/lib/include/priority_queue.h)
- [core/lib/priority_queue.c](core/lib/priority_queue.c)
- [core/mbox.c](core/mbox.c)
- [core/msg.c](core/msg.c)
- [core/mutex.c](core/mutex.c)
- [core/sched.c](core/sched.c)
- [core/thread.c](core/thread.c)
- [core/thread_flags.c](core/thread_flags.c)
- [cpu/native/include/sched.h](cpu/native/include/sched.h)
- [cpu/native/include/util/valgrind.h](cpu/native/include/util/valgrind.h)
- [makefiles/arch/native.inc.mk](makefiles/arch/native.inc.mk)
- [sys/cpp11-compat/condition_variable.cpp](sys/cpp11-compat/condition_variable.cpp)
- [sys/cpp11-compat/include/riot/chrono.hpp](sys/cpp11-compat/include/riot/chrono.hpp)
- [sys/cpp11-compat/include/riot/condition_variable.hpp](sys/cpp11-compat/include/riot/condition_variable.hpp)
- [sys/cpp11-compat/include/riot/detail/thread_util.hpp](sys/cpp11-compat/include/riot/detail/thread_util.hpp)
- [sys/cpp11-compat/include/riot/mutex.hpp](sys/cpp11-compat/include/riot/mutex.hpp)
- [sys/cpp11-compat/include/riot/thread.hpp](sys/cpp11-compat/include/riot/thread.hpp)
- [sys/cpp11-compat/thread.cpp](sys/cpp11-compat/thread.cpp)
- [sys/include/schedstatistics.h](sys/include/schedstatistics.h)
- [sys/ps/ps.c](sys/ps/ps.c)
- [sys/schedstatistics/Makefile](sys/schedstatistics/Makefile)
- [sys/schedstatistics/schedstatistics.c](sys/schedstatistics/schedstatistics.c)

</details>



## Purpose and Scope

This document describes the core operating system components of RIOT, including the threading model, scheduler implementation, inter-process communication (IPC) mechanisms, and synchronization primitives. It provides an architectural overview of how threads are created and managed, how the scheduler makes scheduling decisions, and how threads communicate and synchronize.

For detailed information about specific subsystems, see:
- Thread lifecycle and management details: [Thread Management](#3.1)
- Message passing and IPC mechanisms: [Messaging and IPC](#3.2)
- Mutex, condition variable, and semaphore implementation: [Synchronization Primitives](#3.3)

## Overview

RIOT's core OS implements a **tickless, preemptive, priority-based scheduler** with support for multi-threading. The design emphasizes minimal overhead and real-time responsiveness for resource-constrained embedded systems. Key characteristics include:

- **Fixed priority scheduling**: Lower numeric priority values indicate higher priority (0 is highest)
- **Preemptive multitasking**: Higher-priority threads preempt lower-priority threads
- **Tickless operation**: No periodic timer interrupts for context switching
- **O(1) scheduling**: Constant-time scheduler decisions using a bitcache
- **Multiple IPC mechanisms**: Messages, mailboxes, and thread flags for inter-thread communication
- **Priority inheritance**: Mutex implementation supports priority inheritance to prevent priority inversion

The core OS is implemented primarily in [core/]() directory, with key components in [core/sched.c](), [core/thread.c](), [core/msg.c](), [core/mutex.c](), and related files.

## Thread Control Block Architecture

### Thread Structure

The `thread_t` structure (defined in [core/include/thread.h:167-208]()) serves as the Thread Control Block (TCB) for each thread in the system. It contains all state necessary to manage a thread's lifecycle and execution context.

**Diagram: Thread Control Block Structure**

```mermaid
graph TB
    subgraph thread_t["thread_t (Thread Control Block)"]
        sp["sp: char*<br/>Stack Pointer"]
        status["status: thread_status_t<br/>Thread State"]
        priority["priority: uint8_t<br/>Scheduling Priority"]
        pid["pid: kernel_pid_t<br/>Process ID"]
        flags["flags: thread_flags_t<br/>Thread Flags (optional)"]
        rq_entry["rq_entry: clist_node_t<br/>Runqueue Entry"]
        wait_data["wait_data: void*<br/>Wait Condition Data"]
        msg_waiters["msg_waiters: list_node_t<br/>Message Send Waiters"]
        msg_queue["msg_queue: cib_t<br/>Message Queue Index"]
        msg_array["msg_array: msg_t*<br/>Message Queue Buffer"]
        stack_start["stack_start: char*<br/>Stack Base Address"]
        name["name: const char*<br/>Thread Name (optional)"]
        stack_size["stack_size: int<br/>Stack Size (optional)"]
    end
    
    sp --> |"points to"| StackMemory["Thread Stack Memory"]
    msg_array --> |"points to"| MsgBuffer["msg_t array[N]"]
    rq_entry --> |"linked in"| RunQueue["sched_runqueues[priority]"]
    msg_waiters --> |"list of"| WaitingThreads["Blocked Sender Threads"]
```

Sources: [core/include/thread.h:167-208](), [core/thread.c:236-378]()

### Thread States

Threads transition through a well-defined state machine during their lifecycle. The `thread_status_t` enumeration (defined in [core/include/sched.h:158-174]()) defines all possible thread states:

| State | Value | Description |
|-------|-------|-------------|
| `STATUS_STOPPED` | 0 | Thread has terminated |
| `STATUS_ZOMBIE` | 1 | Thread terminated but TCB kept |
| `STATUS_SLEEPING` | 2 | Thread sleeping until woken |
| `STATUS_MUTEX_BLOCKED` | 3 | Waiting for mutex lock |
| `STATUS_RECEIVE_BLOCKED` | 4 | Waiting for message |
| `STATUS_SEND_BLOCKED` | 5 | Waiting for message delivery |
| `STATUS_REPLY_BLOCKED` | 6 | Waiting for message reply |
| `STATUS_FLAG_BLOCKED_ANY` | 7 | Waiting for any flag in mask |
| `STATUS_FLAG_BLOCKED_ALL` | 8 | Waiting for all flags in mask |
| `STATUS_MBOX_BLOCKED` | 9 | Waiting for mailbox operation |
| `STATUS_COND_BLOCKED` | 10 | Waiting for condition variable |
| `STATUS_RUNNING` | 11 | Currently executing |
| `STATUS_PENDING` | 12 | Ready to run, waiting to be scheduled |

The constant `STATUS_ON_RUNQUEUE` is defined as `STATUS_RUNNING` [core/include/sched.h:180-181](), meaning threads with status ≥ `STATUS_RUNNING` are on the runqueue.

**Diagram: Thread State Transitions**

```mermaid
stateDiagram-v2
    [*] --> STATUS_STOPPED: thread_create()
    STATUS_STOPPED --> STATUS_PENDING: sched_set_status(PENDING)
    STATUS_STOPPED --> STATUS_SLEEPING: THREAD_CREATE_SLEEPING flag
    
    STATUS_PENDING --> STATUS_RUNNING: sched_run() selects thread
    STATUS_RUNNING --> STATUS_PENDING: Preempted by higher priority
    STATUS_RUNNING --> STATUS_SLEEPING: thread_sleep()
    STATUS_RUNNING --> STATUS_MUTEX_BLOCKED: mutex_lock() blocks
    STATUS_RUNNING --> STATUS_RECEIVE_BLOCKED: msg_receive() blocks
    STATUS_RUNNING --> STATUS_SEND_BLOCKED: msg_send() blocks
    STATUS_RUNNING --> STATUS_REPLY_BLOCKED: msg_send_receive()
    STATUS_RUNNING --> STATUS_FLAG_BLOCKED_ANY: thread_flags_wait_any()
    STATUS_RUNNING --> STATUS_FLAG_BLOCKED_ALL: thread_flags_wait_all()
    STATUS_RUNNING --> STATUS_MBOX_BLOCKED: mbox_get() blocks
    STATUS_RUNNING --> STATUS_COND_BLOCKED: cond_wait()
    STATUS_RUNNING --> STATUS_ZOMBIE: thread_zombify()
    STATUS_RUNNING --> STATUS_STOPPED: sched_task_exit()
    
    STATUS_SLEEPING --> STATUS_PENDING: thread_wakeup()
    STATUS_MUTEX_BLOCKED --> STATUS_PENDING: mutex_unlock() from owner
    STATUS_RECEIVE_BLOCKED --> STATUS_PENDING: msg_send() delivers
    STATUS_SEND_BLOCKED --> STATUS_PENDING: msg_receive() accepts
    STATUS_REPLY_BLOCKED --> STATUS_PENDING: msg_reply() responds
    STATUS_FLAG_BLOCKED_ANY --> STATUS_PENDING: thread_flags_set()
    STATUS_FLAG_BLOCKED_ALL --> STATUS_PENDING: All flags set
    STATUS_MBOX_BLOCKED --> STATUS_PENDING: mbox operation completes
    STATUS_COND_BLOCKED --> STATUS_PENDING: cond_signal()/broadcast()
    
    STATUS_ZOMBIE --> STATUS_STOPPED: thread_kill_zombie()
    STATUS_STOPPED --> [*]
```

Sources: [core/include/sched.h:158-174](), [core/sched.c:262-276](), [core/thread.c:380-410]()

## Scheduler Architecture

### Runqueue Design

The scheduler maintains one runqueue per priority level using a circular linked list (`clist_node_t`) structure. The global `sched_runqueues` array [core/include/sched.h:248]() provides O(1) access to each priority's runqueue:

```c
clist_node_t sched_runqueues[SCHED_PRIO_LEVELS];
```

To enable O(1) determination of the highest-priority non-empty runqueue, a `runqueue_bitcache` variable [core/sched.c:77]() maintains a bitmask where each bit represents whether the corresponding priority level has runnable threads.

**Diagram: Scheduler Data Structures**

```mermaid
graph TB
    subgraph "Global Scheduler State"
        sched_active_thread["sched_active_thread<br/>volatile thread_t*<br/>(currently running thread)"]
        sched_active_pid["sched_active_pid<br/>volatile kernel_pid_t<br/>(currently running PID)"]
        sched_threads["sched_threads[KERNEL_PID_LAST+1]<br/>volatile thread_t*<br/>(PID to TCB mapping)"]
        sched_context_switch_request["sched_context_switch_request<br/>volatile unsigned int<br/>(context switch flag)"]
        sched_num_threads["sched_num_threads<br/>volatile int<br/>(active thread count)"]
    end
    
    subgraph "Runqueue Management"
        runqueue_bitcache["runqueue_bitcache<br/>uint32_t<br/>(bit N = runqueue[N] not empty)"]
        sched_runqueues["sched_runqueues[SCHED_PRIO_LEVELS]<br/>clist_node_t array<br/>(one circular list per priority)"]
    end
    
    subgraph "Priority Level 0 (Highest)"
        rq0["sched_runqueues[0]<br/>clist_node_t"]
        rq0 --> t0_1["thread_t->rq_entry"]
        t0_1 --> t0_2["thread_t->rq_entry"]
        t0_2 --> rq0
    end
    
    subgraph "Priority Level N"
        rqN["sched_runqueues[N]<br/>clist_node_t"]
        rqN --> tN_1["thread_t->rq_entry"]
        tN_1 --> rqN
    end
    
    runqueue_bitcache -.-> |"bit 0 set"| rq0
    runqueue_bitcache -.-> |"bit N set"| rqN
    sched_runqueues --> rq0
    sched_runqueues --> rqN
    sched_active_thread --> |"points to"| CurrentThread["Currently Executing thread_t"]
    sched_threads --> |"PID index"| AllThreads["All thread_t pointers"]
```

Sources: [core/sched.c:56-77](), [core/include/sched.h:233-248]()

### Scheduling Algorithm

The `sched_run()` function [core/sched.c:144-222]() implements the core scheduling algorithm:

1. **Find highest-priority runnable thread**: Use `_get_prio_queue_from_runqueue()` [core/sched.c:109-116]() to identify the highest-priority non-empty runqueue in O(1) time by finding the MSB (most significant bit) or LSB (least significant bit) of `runqueue_bitcache`, depending on CPU architecture
2. **Select next thread**: Retrieve the first thread from that runqueue's circular list
3. **Update thread state**: Set selected thread to `STATUS_RUNNING`
4. **Context switch if needed**: If the selected thread differs from the previously active thread, update `sched_active_thread` and `sched_active_pid`

**Diagram: Scheduler Operation Flow**

```mermaid
flowchart TD
    Start["sched_run() called"] --> DisableIRQ["Disable interrupts"]
    DisableIRQ --> ClearFlag["sched_context_switch_request = 0"]
    ClearFlag --> GetPrio["nextrq = _get_prio_queue_from_runqueue()<br/>(examine runqueue_bitcache)"]
    
    GetPrio --> |"CLZ available"| MSB["bitarithm_msb(runqueue_bitcache)<br/>Priority = 31 - MSB"]
    GetPrio --> |"CLZ not available"| LSB["bitarithm_lsb(runqueue_bitcache)<br/>Priority = LSB"]
    
    MSB --> GetThread["next_thread = container_of(<br/>sched_runqueues[nextrq].next->next,<br/>thread_t, rq_entry)"]
    LSB --> GetThread
    
    GetThread --> SetRunning["next_thread->status = STATUS_RUNNING"]
    SetRunning --> CompareThread{"previous_thread<br/>== next_thread?"}
    
    CompareThread --> |"Yes (same thread)"| NoSwitch["Return next_thread<br/>(no context switch needed)"]
    CompareThread --> |"No (different thread)"| UpdateActive["sched_active_pid = next_thread->pid<br/>sched_active_thread = next_thread"]
    
    UpdateActive --> UnschedPrev["If previous_thread:<br/>_unschedule(previous_thread)"]
    UnschedPrev --> MPU{"MODULE_MPU_STACK_GUARD<br/>enabled?"}
    MPU --> |"Yes"| ConfigMPU["mpu_configure() for<br/>next_thread stack guard"]
    MPU --> |"No"| RestoreIRQ["Restore interrupts"]
    ConfigMPU --> RestoreIRQ
    RestoreIRQ --> Return["Return next_thread"]
    NoSwitch --> Return
    Return --> End["Context switch to next_thread"]
```

Sources: [core/sched.c:144-222](), [core/sched.c:91-116]()

### Runqueue Operations

The scheduler provides inline functions to manipulate runqueues:

- **`_runqueue_push(thread, priority)`** [core/sched.c:227-243](): Adds a thread to the tail of a runqueue and sets the corresponding bit in `runqueue_bitcache`
- **`_runqueue_pop(thread)`** [core/sched.c:248-260](): Removes a thread from its runqueue and clears the bit if the runqueue becomes empty
- **`sched_set_status(process, status)`** [core/sched.c:262-276](): Changes thread status and manages runqueue membership accordingly

When a thread becomes runnable (`status >= STATUS_ON_RUNQUEUE`), it is added to the appropriate runqueue. When it blocks or stops, it is removed.

Sources: [core/sched.c:227-276]()

## IPC Mechanisms

RIOT provides three primary IPC mechanisms for inter-thread communication: messages, mailboxes, and thread flags. Each serves different use cases with varying tradeoffs between simplicity, flexibility, and resource usage.

### Message Passing

The messaging system allows threads to exchange `msg_t` structures [core/include/msg.h:192-200]() containing a sender PID, a type field, and a content union (pointer or 32-bit value).

**Diagram: Message Structure and Paths**

```mermaid
graph TB
    subgraph "msg_t Structure"
        sender_pid["sender_pid: kernel_pid_t<br/>(sending thread's PID)"]
        type["type: uint16_t<br/>(message type)"]
        content_union["content: union<br/>├─ ptr: void*<br/>└─ value: uint32_t"]
    end
    
    subgraph "Sending Paths"
        msg_send["msg_send(msg_t *m, kernel_pid_t target)"]
        msg_try_send["msg_try_send(msg_t *m, kernel_pid_t target)"]
        msg_send_int["msg_send_int(msg_t *m, kernel_pid_t target)"]
        msg_send_receive["msg_send_receive(msg_t *m, msg_t *reply, kernel_pid_t target)"]
        msg_send_to_self["msg_send_to_self(msg_t *m)"]
    end
    
    subgraph "Receiving Paths"
        msg_receive["msg_receive(msg_t *m)<br/>(blocking)"]
        msg_try_receive["msg_try_receive(msg_t *m)<br/>(non-blocking)"]
        msg_reply["msg_reply(msg_t *m, msg_t *reply)"]
    end
    
    subgraph "Message Queue (Optional)"
        msg_init_queue["msg_init_queue(msg_t *array, int num)"]
        thread_msg_array["thread_t->msg_array<br/>(msg_t buffer)"]
        thread_msg_queue["thread_t->msg_queue<br/>(cib_t index)"]
    end
    
    msg_send --> _msg_send["_msg_send(msg_t *m, kernel_pid_t target,<br/>bool block, unsigned state)"]
    msg_try_send --> _msg_send
    msg_send_receive --> _msg_send
    msg_send_to_self --> queue_msg["queue_msg(thread_t *target, msg_t *m)"]
    
    _msg_send --> DirectCopy{"Target in<br/>STATUS_RECEIVE_BLOCKED?"}
    DirectCopy --> |"Yes"| DirectDeliver["Copy msg_t to target->wait_data<br/>sched_set_status(target, STATUS_PENDING)"]
    DirectCopy --> |"No"| TryQueue{"Target has<br/>msg_queue?"}
    TryQueue --> |"Yes"| queue_msg
    TryQueue --> |"No, blocking=true"| BlockSender["sched_set_status(me, STATUS_SEND_BLOCKED)<br/>thread_add_to_list(&target->msg_waiters, me)"]
    TryQueue --> |"No, blocking=false"| ReturnFail["Return 0 (message dropped)"]
    
    queue_msg --> AddToQueue["msg_array[cib_put(&msg_queue)] = *m"]
    AddToQueue --> SetFlag["thread_flags_set_internal(target,<br/>THREAD_FLAG_MSG_WAITING)"]
    
    msg_receive --> _msg_receive["_msg_receive(msg_t *m, int block)"]
    msg_try_receive --> _msg_receive
    
    _msg_receive --> CheckQueue{"msg_queue has<br/>messages?"}
    CheckQueue --> |"Yes"| DequeueMsg["*m = msg_array[cib_get(&msg_queue)]<br/>Wake blocked sender from msg_waiters"]
    CheckQueue --> |"No"| CheckWaiters{"msg_waiters has<br/>blocked senders?"}
    CheckWaiters --> |"Yes"| CopySender["Copy msg from sender->wait_data<br/>sched_set_status(sender, STATUS_PENDING)"]
    CheckWaiters --> |"No, block=1"| BlockReceiver["me->wait_data = m<br/>sched_set_status(me, STATUS_RECEIVE_BLOCKED)<br/>thread_yield_higher()"]
    CheckWaiters --> |"No, block=0"| ReturnNoMsg["Return -1 (no message)"]
```

Sources: [core/msg.c:63-438](), [core/include/msg.h:192-429]()

### Message Queue Mechanism

Threads can optionally initialize a message queue by calling `msg_init_queue()` [core/msg.c:495-501](), which allocates an array of `msg_t` structures and initializes a circular buffer index (`cib_t`) in the thread's TCB [core/include/thread.h:189-193](). This enables:

- **Asynchronous message delivery**: Senders don't block if the receiver isn't waiting
- **Buffering**: Multiple messages can be queued for later retrieval
- **Non-blocking sends**: `msg_try_send()` succeeds if there's queue space

The `cib_t` structure provides O(1) enqueue/dequeue operations using a circular index with power-of-two size requirement.

Sources: [core/msg.c:495-501](), [core/include/msg.h:402-414]()

### Thread Flags

Thread flags [core/include/thread_flags.h:1-208]() provide a lightweight notification mechanism where each thread has a 16-bit bitmask (`thread_t->flags`). Flags can be set from any context (including ISRs) without allocation or blocking, making them ideal for simple signaling.

**Key operations:**
- `thread_flags_set(thread_t *thread, thread_flags_t mask)` [core/thread_flags.c:143-157](): Set flags and wake thread if waiting
- `thread_flags_wait_any(thread_flags_t mask)` [core/thread_flags.c:100-106](): Block until any flag in mask is set
- `thread_flags_wait_all(thread_flags_t mask)` [core/thread_flags.c:119-135](): Block until all flags in mask are set
- `thread_flags_clear(thread_flags_t mask)` [core/thread_flags.c:77-85](): Clear specified flags

The messaging system automatically sets `THREAD_FLAG_MSG_WAITING` [core/include/thread_flags.h:93]() when a message becomes available, allowing threads to wait on both flags and messages simultaneously.

Sources: [core/thread_flags.c:1-158](), [core/include/thread_flags.h:1-208](), [core/msg.c:57-59]()

### Mailboxes

Mailboxes (`mbox_t`) [core/include/mbox.h:37-42]() combine message passing with blocking synchronization. Unlike the per-thread message queue, a mailbox is a standalone object that can be shared among multiple threads.

**Diagram: Mailbox Structure and Operation**

```mermaid
graph TB
    subgraph "mbox_t Structure"
        readers["readers: list_node_t<br/>(threads blocked in mbox_get)"]
        writers["writers: list_node_t<br/>(threads blocked in mbox_put)"]
        cib["cib: cib_t<br/>(circular buffer index)"]
        msg_array["msg_array: msg_t*<br/>(message buffer)"]
    end
    
    subgraph "mbox_put Operations"
        mbox_put["mbox_put(mbox_t *mbox, msg_t *msg)<br/>(blocking)"]
        mbox_try_put["mbox_try_put(mbox_t *mbox, msg_t *msg)<br/>(non-blocking)"]
    end
    
    subgraph "mbox_get Operations"
        mbox_get["mbox_get(mbox_t *mbox, msg_t *msg)<br/>(blocking)"]
        mbox_try_get["mbox_try_get(mbox_t *mbox, msg_t *msg)<br/>(non-blocking)"]
    end
    
    mbox_put --> _mbox_put["_mbox_put(mbox_t *mbox, msg_t *msg, int blocking)"]
    mbox_try_put --> _mbox_put
    
    _mbox_put --> CheckReaders{"readers list<br/>has waiters?"}
    CheckReaders --> |"Yes"| WakeReader["Remove head from readers<br/>Copy msg to thread->wait_data<br/>sched_set_status(thread, STATUS_PENDING)"]
    CheckReaders --> |"No"| CheckFull{"cib_full(&mbox->cib)?"}
    CheckFull --> |"No"| EnqueueMsg["msg_array[cib_put_unsafe(&cib)] = *msg"]
    CheckFull --> |"Yes, blocking=1"| BlockWriter["sched_set_status(me, STATUS_MBOX_BLOCKED)<br/>thread_add_to_list(&writers, me)"]
    CheckFull --> |"Yes, blocking=0"| PutFail["Return 0"]
    
    mbox_get --> _mbox_get["_mbox_get(mbox_t *mbox, msg_t *msg, int blocking)"]
    mbox_try_get --> _mbox_get
    
    _mbox_get --> CheckAvail{"cib_avail(&mbox->cib)<br/>> 0?"}
    CheckAvail --> |"Yes"| DequeueMbox["*msg = msg_array[cib_get_unsafe(&cib)]<br/>Wake blocked writer from writers list"]
    CheckAvail --> |"No, blocking=1"| BlockReader["me->wait_data = msg<br/>sched_set_status(me, STATUS_MBOX_BLOCKED)<br/>thread_add_to_list(&readers, me)"]
    CheckAvail --> |"No, blocking=0"| GetFail["Return 0"]
```

Sources: [core/mbox.c:1-125](), [core/include/mbox.h:1-200]()

## Synchronization Primitives

### Mutex Implementation

The `mutex_t` structure [core/include/mutex.h:36-74]() provides mutual exclusion with optional priority inheritance. The basic structure consists of:

- `queue`: A `list_node_t` that serves dual purpose:
  - `NULL` = unlocked
  - `MUTEX_LOCKED` (-1) = locked with no waiters
  - Otherwise = head of priority-ordered waiter list
- `owner`: PID of owning thread (if priority inheritance enabled)
- `owner_original_priority`: Original priority of owner (if priority inheritance enabled)

**Diagram: Mutex Lock Flow with Priority Inheritance**

```mermaid
flowchart TD
    Start["mutex_lock(mutex_t *mutex)"] --> CallInternal["mutex_lock_internal(mutex, true)"]
    CallInternal --> DisableIRQ["irq_disable()"]
    DisableIRQ --> CheckUnlocked{"mutex->queue.next<br/>== NULL?"}
    
    CheckUnlocked --> |"Yes (unlocked)"| AcquireLock["mutex->queue.next = MUTEX_LOCKED<br/>mutex->owner = thread_getpid()<br/>mutex->owner_original_priority = me->priority"]
    AcquireLock --> RestoreIRQ1["irq_restore()"]
    RestoreIRQ1 --> ReturnSuccess["Return (mutex acquired)"]
    
    CheckUnlocked --> |"No (locked)"| BlockCall["_block(mutex, irq_state, pc)"]
    BlockCall --> SetBlocked["sched_set_status(me, STATUS_MUTEX_BLOCKED)"]
    SetBlocked --> AddToQueue["thread_add_to_list(&mutex->queue, me)<br/>(priority-ordered insertion)"]
    
    AddToQueue --> CheckPI{"MODULE_CORE_MUTEX_<br/>PRIORITY_INHERITANCE?"}
    CheckPI --> |"Yes"| GetOwner["owner = thread_get(mutex->owner)"]
    GetOwner --> ComparePI{"owner->priority<br/>> me->priority?"}
    ComparePI --> |"Yes (owner lower prio)"| BoostPrio["sched_change_priority(owner, me->priority)<br/>(priority inheritance)"]
    ComparePI --> |"No"| RestoreIRQ2["irq_restore()"]
    CheckPI --> |"No"| RestoreIRQ2
    BoostPrio --> RestoreIRQ2
    
    RestoreIRQ2 --> YieldHigher["thread_yield_higher()"]
    YieldHigher --> WokenUp["(Woken by mutex_unlock)"]
    WokenUp --> AcquiredAfterWait["mutex->owner = me->pid<br/>mutex->owner_calling_pc = pc"]
    AcquiredAfterWait --> Return2["Return (mutex acquired)"]
```

Sources: [core/mutex.c:48-133](), [core/include/mutex.h:36-74]()

### Mutex Unlock and Priority Restoration

When a mutex is unlocked via `mutex_unlock()` [core/mutex.c:184-231](), the implementation:

1. Checks if the mutex has waiting threads in `mutex->queue`
2. If waiters exist, removes the highest-priority waiter (head of the priority-ordered list)
3. Sets the waiter to `STATUS_PENDING` (runnable)
4. If priority inheritance is enabled, restores the owner's original priority
5. Calls `sched_switch()` to potentially schedule the newly-runnable thread

```c
// Key logic from core/mutex.c:204-230
list_node_t *next = list_remove_head(&mutex->queue);
thread_t *process = container_of((clist_node_t *)next, thread_t, rq_entry);
sched_set_status(process, STATUS_PENDING);

#if IS_USED(MODULE_CORE_MUTEX_PRIORITY_INHERITANCE)
    thread_t *owner = thread_get(mutex->owner);
    if ((owner) && (owner->priority != mutex->owner_original_priority)) {
        sched_change_priority(owner, mutex->owner_original_priority);
    }
#endif
```

Sources: [core/mutex.c:184-231]()

### Condition Variables

Condition variables (`cond_t`) [core/include/cond.h]() enable threads to wait for complex predicates. The implementation in [core/cond.c:27-86]() maintains a priority-ordered queue of waiting threads.

**Key operations:**
- `cond_wait(cond_t *cond, mutex_t *mutex)` [core/cond.c:32-48](): Atomically unlocks mutex, blocks on condition, and re-locks mutex when signaled
- `cond_signal(cond_t *cond)` [core/cond.c:77-80](): Wakes one waiting thread
- `cond_broadcast(cond_t *cond)` [core/cond.c:82-85](): Wakes all waiting threads

The critical atomicity is achieved in `cond_wait()` by:
1. Adding the thread to the condition's wait queue with interrupts disabled
2. Calling `mutex_unlock_and_sleep()` [core/include/mutex.h:273-279](), which unlocks the mutex and blocks the thread atomically
3. Re-locking the mutex after being woken

Sources: [core/cond.c:27-86]()

### Cancelable Mutex Locks

RIOT provides `mutex_lock_cancelable()` [core/mutex.c:135-182]() for scenarios requiring timeout or external cancellation of lock attempts. This uses a `mutex_cancel_t` structure [core/include/mutex.h:103-107]() containing:

- `mutex`: The mutex being locked
- `thread`: The thread attempting the lock
- `cancelled`: Cancellation flag

The `mutex_cancel()` function [core/mutex.c:263-293]() can be called from any context (including ISRs) to cancel a pending lock attempt. If the thread is blocked waiting for the mutex, it is removed from the wait queue and woken with error code `-ECANCELED`.

This enables building higher-level primitives like timed mutex locks:

```c
// Example pattern from core/include/mutex.h:309-326
mutex_cancel_t mc = mutex_cancel_init(mutex);
ztimer_t t = { .callback = timeout_cb, .arg = &mc };
ztimer_set(clock, &t, timeout);
if (mutex_lock_cancelable(&mc)) {
    return -ECANCELED; // Timeout occurred
}
ztimer_remove(clock, &t);
return 0; // Mutex acquired
```

Sources: [core/mutex.c:135-182](), [core/mutex.c:263-293](), [core/include/mutex.h:98-342]()

## Thread Creation and Lifecycle

### Thread Creation Process

Thread creation via `thread_create()` [core/thread.c:236-378]() involves several steps:

1. **Stack alignment**: Align the provided stack buffer to word boundaries [core/thread.c:252-257]()
2. **TCB allocation**: Reserve space for `thread_t` at the top of the stack [core/thread.c:260-272]()
3. **Stack initialization**: Fill stack with canary values for stack overflow detection (if `DEVELHELP` enabled) [core/thread.c:291-309]()
4. **PID allocation**: Find an available PID from the `sched_threads` array [core/thread.c:313-320]()
5. **TCB initialization**: Initialize all `thread_t` fields [core/thread.c:328-355]()
6. **Stack pointer setup**: Call platform-specific `thread_stack_init()` to prepare CPU context [core/thread.c:331]()
7. **Message queue initialization**: Clear message-related fields [core/thread.c:350-355]()
8. **Scheduling**: Add thread to scheduler with initial state (`STATUS_SLEEPING` or `STATUS_PENDING`) [core/thread.c:362-373]()

**Diagram: Thread Creation Memory Layout**

```mermaid
graph TB
    subgraph "Memory Layout After thread_create()"
        StackBase["Stack Base<br/>(stack parameter)<br/>─────────────"]
        CanaryArea["Canary Values<br/>(if DEVELHELP)<br/>─────────────"]
        UsableStack["Usable Stack Space<br/>(grows downward)<br/>─────────────"]
        Reserved["Reserved for<br/>thread_t TCB<br/>─────────────"]
        StackTop["Stack Top<br/>(stack + stacksize)"]
    end
    
    StackBase --> |"Aligned to word boundary"| AlignedBase["Aligned Base"]
    Reserved --> |"Contains"| TCB["thread_t structure<br/>All thread metadata"]
    TCB --> |"thread->sp"| InitialSP["Initial Stack Pointer<br/>(from thread_stack_init)"]
    TCB --> |"thread->stack_start"| StackBase
    InitialSP --> |"Points into"| UsableStack
    
    sched_threads_array["sched_threads[pid]"] --> |"Points to"| TCB
    sched_runqueues_entry["sched_runqueues[priority]"] --> |"Contains"| TCB
```

Sources: [core/thread.c:236-378]()

### Thread Termination

Threads can terminate in two ways:

1. **Normal exit**: Thread function returns, leading to `sched_task_exit()` [core/sched.c:304-323]()
   - Clears thread from `sched_threads[pid]`
   - Decrements `sched_num_threads`
   - Sets status to `STATUS_STOPPED`
   - Calls `cpu_switch_context_exit()` (never returns)

2. **Zombie state**: `thread_zombify()` [core/thread.c:66-79]() sets `STATUS_ZOMBIE`
   - Thread TCB remains in `sched_threads[]`
   - Must be cleaned up later via `thread_kill_zombie()` [core/thread.c:81-107]()

Sources: [core/sched.c:304-323](), [core/thread.c:66-107]()

## Context Switching

### Context Switch Triggers

Context switches occur in three scenarios:

1. **Preemption from ISR**: When `sched_context_switch_request` is set during interrupt handling [core/include/sched.h:230-233]()
2. **Voluntary yield**: Thread calls `thread_yield()` or `thread_yield_higher()` [core/include/thread.h:327-358]()
3. **Implicit blocking**: Thread blocks on IPC primitive (message, mutex, condition variable, etc.)

The actual context switch is performed by platform-specific code after `sched_run()` determines the next thread to execute.

### Stack Overflow Detection

When compiled with `DEVELHELP` or `SCHED_TEST_STACK`, RIOT fills thread stacks with canary values where each word equals its own address [core/thread.c:299-307]():

```c
uintptr_t *stackp = (uintptr_t *)(uintptr_t)stack;
while (stackp < stackmax) {
    *stackp = (uintptr_t)stackp;  // Canary pattern
    stackp++;
}
```

The scheduler checks the stack guard on every context switch [core/sched.c:124-136]():

```c
if (*((uintptr_t *)(uintptr_t)active_thread->stack_start) !=
    (uintptr_t)active_thread->stack_start) {
    core_panic(PANIC_STACK_OVERFLOW, "STACK OVERFLOW");
}
```

Stack usage can be measured at any time via `thread_measure_stack_free()` [core/include/thread.h:657-663](), which counts consecutive canary values from the stack base.

Sources: [core/thread.c:299-307](), [core/sched.c:124-136](), [core/thread.c:207-234]()

## Integration with Higher-Level Systems

The core OS provides the foundation for RIOT's higher-level subsystems:

- **Network stack (GNRC)**: Uses messages and mailboxes for packet processing and protocol demultiplexing. See [GNRC Architecture](#4.1) for details.
- **Timer subsystems**: `ztimer` uses thread flags to wake threads on timer expiration via `THREAD_FLAG_TIMEOUT` [core/include/thread_flags.h:93-112]()
- **Shell and CLI**: Runs in its own thread, uses messages for command processing
- **Device drivers**: Communicate with application threads via messages or thread flags for event notification

The modular design allows applications to select only needed IPC mechanisms. For example, an application not using messages can exclude `MODULE_CORE_MSG`, reducing code size.

Sources: [core/include/thread_flags.h:93-112]()

---

**Summary**: RIOT's core OS architecture provides a lightweight, priority-based threading system with O(1) scheduling, multiple IPC mechanisms (messages, mailboxes, thread flags), and synchronization primitives (mutexes with priority inheritance, condition variables). The design emphasizes deterministic behavior, minimal overhead, and portability across diverse embedded platforms while maintaining POSIX-like semantics where practical.

---

