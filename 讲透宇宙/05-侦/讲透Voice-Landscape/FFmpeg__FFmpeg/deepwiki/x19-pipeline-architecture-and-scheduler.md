<!-- source: DeepWiki mcp.deepwiki.com · repo FFmpeg/FFmpeg · extra page Pipeline Architecture and Scheduler · fetched 2026-12-09 -->

# Pipeline Architecture and Scheduler

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [fftools/ffmpeg_sched.c](fftools/ffmpeg_sched.c)
- [fftools/ffmpeg_sched.h](fftools/ffmpeg_sched.h)
- [fftools/thread_queue.c](fftools/thread_queue.c)
- [fftools/thread_queue.h](fftools/thread_queue.h)
- [libavfilter/af_afade.c](libavfilter/af_afade.c)
- [libavfilter/af_firequalizer.c](libavfilter/af_firequalizer.c)
- [tests/fate/filter-audio.mak](tests/fate/filter-audio.mak)
- [tests/fate/hlsenc.mak](tests/fate/hlsenc.mak)
- [tests/fate/segment.mak](tests/fate/segment.mak)
- [tests/ref/fate/filter-acrossfade](tests/ref/fate/filter-acrossfade)
- [tests/ref/fate/filter-amerge-mode](tests/ref/fate/filter-amerge-mode)
- [tests/ref/fate/filter-aselect](tests/ref/fate/filter-aselect)
- [tests/ref/fate/hls-fmp4-big-init](tests/ref/fate/hls-fmp4-big-init)
- [tests/ref/fate/hls-iframes-single-fmp4](tests/ref/fate/hls-iframes-single-fmp4)
- [tests/ref/fate/hls-iframes-single-mpegts](tests/ref/fate/hls-iframes-single-mpegts)
- [tests/ref/fate/hls-sched-extaudio](tests/ref/fate/hls-sched-extaudio)

</details>



## Purpose and Scope

This document details the pipeline architecture and scheduler implementation in the `ffmpeg` command-line tool. The scheduler serves as the central controller, orchestrating parallel transcoding tasks across multiple threads, managing data flow between pipeline stages, and synchronizing component interactions.

The `ffmpeg` pipeline is a directed acyclic graph (DAG) of processing stages through which media data flows—from input demuxers to output muxers—transformed by decoders, filtergraphs, and encoders.

Sources: [fftools/ffmpeg_sched.c:1-266](), [fftools/ffmpeg_sched.h:30-90]()

---

## Overview: Pipeline Stages and Data Flow

The transcoding process consists of discrete stages, each typically executed on separate threads. Data is passed between stages using thread-safe queues, allowing for concurrent processing and efficient resource utilization.

### Pipeline Components and Data Flow

```mermaid
graph LR
    Demux["SchDemux<br/>demux_thread()"]
    Dec["SchDec<br/>decoder_thread()"]
    FG["SchFilterGraph<br/>filter_thread()"]
    Enc["SchEnc<br/>encoder_thread()"]
    Mux["SchMux<br/>muxer_thread()"]

    Demux -->|"AVPacket<br/>ThreadQueue"| Dec
    Demux -.->|"Streamcopy (AVPacket)"| Mux
    Dec -->|"AVFrame<br/>ThreadQueue"| FG
    FG -->|"AVFrame<br/>ThreadQueue"| Enc
    Enc -->|"AVPacket<br/>SyncQueue"| Mux
```

### Mapping Pipeline Stages to Code Structures and Functions

| Stage       | Scheduler Structure        | Thread Function                | Data Type          |
|-------------|---------------------------|-------------------------------|--------------------|
| Demuxer     | `SchDemux`                | `demux_thread()`              | Produces `AVPacket` |
| Decoder     | `SchDec`                  | `decoder_thread()`            | Consumes `AVPacket`, Produces `AVFrame` |
| FilterGraph | `SchFilterGraph`          | `filter_thread()`             | Consumes/Produces `AVFrame` |
| Encoder     | `SchEnc`                  | `encoder_thread()`            | Consumes `AVFrame`, Produces `AVPacket` |
| Muxer       | `SchMux`                  | `muxer_thread()`              | Consumes `AVPacket` |

Sources: [fftools/ffmpeg_sched.c:63-266](), [fftools/ffmpeg_sched.h:93-131]()

---

## Scheduler Core Architecture

The `Scheduler` is the master object overseeing the entire transcoding pipeline. It manages each pipeline component as a task and controls inter-thread communication and synchronization.

### Scheduler Internal State and Components

```mermaid
graph TB
    subgraph "Scheduler [fftools/ffmpeg_sched.c:273-312]"
        demux["demux[]<br/>SchDemux instances"]
        dec["dec[]<br/>SchDec instances"]
        filters["filters[]<br/>SchFilterGraph instances"]
        enc["enc[]<br/>SchEnc instances"]
        mux["mux[]<br/>SchMux instances"]
        sq_enc["sq_enc[]<br/>SchSyncQueue instances"]
        
        schedule_lock["schedule_lock<br/>pthread_mutex_t"]
        mux_ready_lock["mux_ready_lock<br/>pthread_mutex_t"]
        finish_lock["finish_lock<br/>pthread_mutex_t"]
        
        state["state: SchedulerState<br/>UNINIT/STARTED/STOPPED"]
        terminate["terminate: atomic_int"]
    end
```

- The `Scheduler` tracks arrays of demuxers, decoders, filtergraphs, encoders, muxers, and synchronization queues.
- Synchronization primitives (`pthread_mutex_t` and atomics) protect shared states like scheduling locks, mux readiness, and shutdown control.
- The atomic `terminate` flag signals threads to exit cleanly.

Sources: [fftools/ffmpeg_sched.c:273-312](), [fftools/ffmpeg_sched.h:90-162]()

---

## Threading Model and Task Management

Each pipeline component corresponds to a `SchTask`—a management structure encapsulating the thread running that component.

### SchTask Structure and Lifecycle

```mermaid
graph TB
    subgraph "SchTask [fftools/ffmpeg_sched.c:63-72]"
        parent["Scheduler* parent"]
        node["SchedulerNode node"]
        func["SchThreadFunc func"]
        func_arg["void* func_arg"]
        thread["pthread_t thread"]
        running["int thread_running"]
    end

    func -.->|"executes in"| thread
    func_arg -.->|"provided to"| func
```

- `func` is a function pointer to the thread's main execution function.
- `func_arg` is opaque data passed to the thread function.
- `thread_running` indicates whether the thread is active.
- Thread handles (`pthread_t`) are stored to manage lifecycle and join.

### Task Lifecycle

1. **Task Addition**: Functions like `sch_add_demux()`, `sch_add_dec()`, etc., create pipeline tasks associated with scheduler nodes and their thread functions [fftools/ffmpeg_sched.h:153-162]().
2. **Task Linking**: `sch_connect()` establishes edges in the processing DAG connecting source and destination nodes.
3. **Cycle Detection**: Before starting, the scheduler verifies the graph is acyclic.
4. **Thread Initialization**: `sch_start()` spawns threads for all tasks, which begin executing their respective processing loops [fftools/ffmpeg_sched.c:1906-1992]().
5. **Stopping and Cleanup**: `sch_stop()` signals threads to terminate, waits for their completion, and cleans up [fftools/ffmpeg_sched.c:1994-2039]().

Sources: [fftools/ffmpeg_sched.c:63-72](), [fftools/ffmpeg_sched.c:1906-2039](), [fftools/ffmpeg_sched.h:153-162]()

---

## Inter-Thread Communication Mechanisms

Data passes between pipeline threads through thread-safe queues. Two primary queue types are used in the scheduler: `ThreadQueue` and `SyncQueue`. 

### ThreadQueue: Packet and Frame Buffering

`ThreadQueue` is a FIFO queue tailored for passing `AVPacket` or `AVFrame` pointers between threads.

```mermaid
graph LR
    subgraph "Producer Thread"
        Producer["tq_send() [fftools/thread_queue.c:149-186]"]
    end

    subgraph "ThreadQueue [fftools/thread_queue.h:24-74]"
        fifo["AVContainerFifo<br/>stores AVPacket or AVFrame"]
        lock["pthread_mutex_t lock"]
        cond_read["pthread_cond_t cond_read"]
        cond_write["pthread_cond_t cond_write[]"]
        finished["finished flags per stream"]
    end

    subgraph "Consumer Thread"
        Consumer["tq_receive() [fftools/thread_queue.c:234-244]"]
    end

    Producer -->|"pushes data"| fifo
    fifo -->|"blocks if empty"| Consumer
    Consumer -->|signals| cond_write
    Producer -->|signals| cond_read
```

- The `ThreadQueue` buffers data per stream with per-stream EOF state.
- The sending thread (`tq_send()`) blocks if the queue is full (`queue_size` limit).
- The receiving thread (`tq_receive()`) blocks if the queue is empty or choked.
- Multiple streams' data are multiplexed internally.
- The queue supports choking and finishing operations, allowing synchronization and pipeline back-pressure management.

Sources: [fftools/thread_queue.h:24-74](), [fftools/thread_queue.c:149-186](), [fftools/thread_queue.c:234-244]()

---

### SyncQueue: Interleaving and Synchronization for Muxing

`SchSyncQueue` wraps a `SyncQueue` to coordinate multiple encoders sending packets to a muxer, ensuring correct interleaved output order.

```mermaid
graph TB
    subgraph "Encoders (Multiple Streams)"
        Enc0["Encoder 0 (video)"]
        Enc1["Encoder 1 (audio)"]
        Enc2["Encoder 2 (subtitle)"]
    end
    
    subgraph "SchSyncQueue [fftools/ffmpeg_sched.c:100-107]"
        sq["SyncQueue instance"]
        frame["Buffered AVFrame"]
        lock["pthread_mutex_t lock"]
        enc_idx["unsigned enc_idx[] mapping"]
    end
    
    subgraph "Muxer"
        Mux["Muxer thread"]
    end

    Enc0 --> sq
    Enc1 --> sq
    Enc2 --> sq
    sq --> Mux
```

- Encoders queue packets into `SchSyncQueue`.
- The muxer thread reads packets from `SchSyncQueue` in timestamp order, enforcing output synchronization.
- `pthread_mutex_t` protects internal state from concurrent access.

Sources: [fftools/ffmpeg_sched.c:100-107]()

---

## Task-Specific Implementations and Data Flow

### Demuxer Task (`SchDemux`)

The demuxer reads encoded packets from input sources and distributes them to decoders or muxers.

- Managed by the `SchDemux` structure carrying source streams and task thread handle [fftools/ffmpeg_sched.c:156-170]().
- Receives packets from the low-level demuxer (`av_read_frame()`) within `demux_thread()`.
- Uses a `ThreadQueue` to send packets downstream.

### Decoder Task (`SchDec`)

The decoder consumes encoded packets and produces decoded frames.

- `SchDec` handles input packet queues (`ThreadQueue`) and outputs decoded frames to one or more destinations [fftools/ffmpeg_sched.c:80-98]().
- Uses the modern send/receive API inside `decoder_thread()`.
- Temporarily caches a sent frame (`send_frame`) for internal processing.

### FilterGraph Task (`SchFilterGraph`)

- Wraps libavfilter filter graphs.
- Receives decoded frames, processes filter chains, outputs filtered frames.
- Execution managed via `filter_thread()`.

### Encoder Task (`SchEnc`)

The encoder accepts raw frames and outputs encoded packets.

- `SchEnc` manages input `ThreadQueue` for frames and outputs to `SchSyncQueue` [fftools/ffmpeg_sched.c:109-148]().
- Opening the encoder is delayed until the first frame is received, resolved by a user-provided `open_cb` that returns the expected frame size, addressing sync queue constraints.

### Muxer Task (`SchMux`)

Muxer collects packets, interleaves them, and writes output files.

- `SchMux` maintains streams and a `PreMuxQueue` buffer for packets before the muxer thread starts [fftools/ffmpeg_sched.c:172-233]().
- Tracks last DTS values and finished flags per stream to enforce output timing and stream finalization.

Sources: [fftools/ffmpeg_sched.c:80-233]()

---

## Synchronization and Scheduling Details

### SchWaiter: Thread Choking and Waiting

The `SchWaiter` structure allows threads to block and unblock coordinated by the scheduler based on pipeline state.

```mermaid
graph LR
    subgraph "SchWaiter [fftools/ffmpeg_sched.c:52-61]"
        Mutex["pthread_mutex_t lock"]
        CondVar["pthread_cond_t cond"]
        Choked["atomic_int choked"]
    end

    Thread["Task Thread"] -->|"waits if choked"| Mutex
    Scheduler["Scheduler"] -->|"signals cond to unblock"| CondVar
```

- Atomic `choked` flag set to 1 pauses the thread.
- Scheduler updates `choked` status inside `schedule_update_locked()` and signals waiting threads.
- Ensures smooth flow control and deadlock avoidance.

Sources: [fftools/ffmpeg_sched.c:52-61]()

---

### Scheduling Tolerance and Timing

- The scheduler uses a timing tolerance of 100 milliseconds (`SCHEDULE_TOLERANCE`) to decide when a thread should run relative to the pipeline clock to maintain synchronization and minimize latency [fftools/ffmpeg_sched.c:43-46]().

Sources: [fftools/ffmpeg_sched.c:43-46]()

---

## Scheduler Lifecycle

### Initialization

- Callers allocate the scheduler with `sch_alloc()`.
- Add pipeline components with `sch_add_*()` (demux, dec, enc, mux).
- Connect components with `sch_connect()` to build the DAG.
- Validate acyclicity.
- Configure synchronization queues.
  
### Execution

- Start processing via `sch_start()`.
- Threads begin processing concurrently.
- `sch_wait()` allows external waiting for completion or timeout.

### Termination and Cleanup

- Scheduler signals termination via atomic flag.
- `sch_stop()` stops all threads and releases resources.
- Complete cleanup with `sch_free()`.

Sources: [fftools/ffmpeg_sched.c:133-162](), [fftools/ffmpeg_sched.c:1906-2039]()

---

## Summary Diagrams

### Pipeline Concepts to Code Entities

```mermaid
graph TD
    subgraph "ffmpeg Pipeline Concept"
        Demuxer["Demuxer"]
        Decoder["Decoder"]
        Filtergraph["Filtergraph"]
        Encoder["Encoder"]
        Muxer["Muxer"]
    end

    subgraph "Scheduler Structures [ffmpeg_sched.c]"
        SchDemux["SchDemux"]
        SchDec["SchDec"]
        SchFilterGraph["SchFilterGraph"]
        SchEnc["SchEnc"]
        SchMux["SchMux"]
    end

    Demuxer --> SchDemux
    Decoder --> SchDec
    Filtergraph --> SchFilterGraph
    Encoder --> SchEnc
    Muxer --> SchMux
```

Sources: [fftools/ffmpeg_sched.c:80-266]()

### Scheduler Tasks, Threads, and Synchronization

```mermaid
graph TB
    subgraph "Scheduler Coordinator [ffmpeg_sched.c:273-312]"
        Scheduler["Scheduler"]
        ScheduleLock["pthread_mutex_t schedule_lock"]
        TerminateFlag["terminate - atomic_int"]
    end

    subgraph "Pipeline Tasks"
        DemuxTask["SchTask (Demux)"]
        DecTask["SchTask (Decoder)"]
        FGTask["SchTask (Filtergraph)"]
        EncTask["SchTask (Encoder)"]
        MuxTask["SchTask (Muxer)"]
    end

    Scheduler --> ScheduleLock
    Scheduler --> TerminateFlag
    Scheduler --> DemuxTask
    Scheduler --> DecTask
    Scheduler --> FGTask
    Scheduler --> EncTask
    Scheduler --> MuxTask

    DemuxTask -->|"pthread_create → demux_thread()"| DemuxThread
    DecTask  -->|"pthread_create → decoder_thread()"| DecThread
    FGTask   -->|"pthread_create → filter_thread()"| FGThread
    EncTask  -->|"pthread_create → encoder_thread()"| EncThread
    MuxTask  -->|"pthread_create → muxer_thread()"| MuxThread
```

Sources: [fftools/ffmpeg_sched.c:63-72](), [fftools/ffmpeg_sched.c:273-312]()

---

This page provides an in-depth technical overview of FFmpeg's transcoding pipeline architecture, focusing on the core `Scheduler`, its threading model, inter-thread communication via `ThreadQueue` and `SyncQueue`, and the implementation details of pipeline stages. All cited code snippets and structures come from `fftools/ffmpeg_sched.c`, `fftools/thread_queue.c`, and related headers in the `fftools` directory.

---

