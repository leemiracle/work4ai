<!-- source: DeepWiki mcp.deepwiki.com · repo baldurk/renderdoc · extra page Vulkan Command Processing · fetched 2026-11-16 -->

# Vulkan Command Processing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [renderdoc/core/resource_manager.cpp](renderdoc/core/resource_manager.cpp)
- [renderdoc/core/resource_manager.h](renderdoc/core/resource_manager.h)
- [renderdoc/driver/vulkan/extension_support.md](renderdoc/driver/vulkan/extension_support.md)
- [renderdoc/driver/vulkan/vk_common.cpp](renderdoc/driver/vulkan/vk_common.cpp)
- [renderdoc/driver/vulkan/vk_common.h](renderdoc/driver/vulkan/vk_common.h)
- [renderdoc/driver/vulkan/vk_core.cpp](renderdoc/driver/vulkan/vk_core.cpp)
- [renderdoc/driver/vulkan/vk_core.h](renderdoc/driver/vulkan/vk_core.h)
- [renderdoc/driver/vulkan/vk_hookset_defs.h](renderdoc/driver/vulkan/vk_hookset_defs.h)
- [renderdoc/driver/vulkan/vk_initstate.cpp](renderdoc/driver/vulkan/vk_initstate.cpp)
- [renderdoc/driver/vulkan/vk_manager.cpp](renderdoc/driver/vulkan/vk_manager.cpp)
- [renderdoc/driver/vulkan/vk_manager.h](renderdoc/driver/vulkan/vk_manager.h)
- [renderdoc/driver/vulkan/vk_next_chains.cpp](renderdoc/driver/vulkan/vk_next_chains.cpp)
- [renderdoc/driver/vulkan/vk_resources.cpp](renderdoc/driver/vulkan/vk_resources.cpp)
- [renderdoc/driver/vulkan/vk_resources.h](renderdoc/driver/vulkan/vk_resources.h)
- [renderdoc/driver/vulkan/vk_serialise.cpp](renderdoc/driver/vulkan/vk_serialise.cpp)
- [renderdoc/driver/vulkan/vk_state.cpp](renderdoc/driver/vulkan/vk_state.cpp)
- [renderdoc/driver/vulkan/vk_state.h](renderdoc/driver/vulkan/vk_state.h)
- [renderdoc/driver/vulkan/vk_stringise.cpp](renderdoc/driver/vulkan/vk_stringise.cpp)
- [renderdoc/driver/vulkan/wrappers/vk_cmd_funcs.cpp](renderdoc/driver/vulkan/wrappers/vk_cmd_funcs.cpp)
- [renderdoc/driver/vulkan/wrappers/vk_device_funcs.cpp](renderdoc/driver/vulkan/wrappers/vk_device_funcs.cpp)
- [renderdoc/driver/vulkan/wrappers/vk_draw_funcs.cpp](renderdoc/driver/vulkan/wrappers/vk_draw_funcs.cpp)
- [renderdoc/driver/vulkan/wrappers/vk_get_funcs.cpp](renderdoc/driver/vulkan/wrappers/vk_get_funcs.cpp)
- [renderdoc/driver/vulkan/wrappers/vk_misc_funcs.cpp](renderdoc/driver/vulkan/wrappers/vk_misc_funcs.cpp)
- [renderdoc/driver/vulkan/wrappers/vk_queue_funcs.cpp](renderdoc/driver/vulkan/wrappers/vk_queue_funcs.cpp)
- [renderdoc/driver/vulkan/wrappers/vk_resource_funcs.cpp](renderdoc/driver/vulkan/wrappers/vk_resource_funcs.cpp)
- [renderdoc/driver/vulkan/wrappers/vk_sync_funcs.cpp](renderdoc/driver/vulkan/wrappers/vk_sync_funcs.cpp)

</details>



This page documents how RenderDoc processes Vulkan commands during both capture and replay. It covers the interception, serialization, and execution of command buffers, as well as RenderDoc's internal command buffer management. For details on Vulkan resource management, see page [2.1.1].

## System Overview: Vulkan Command Processing in RenderDoc

Vulkan uses a command buffer model, where commands are recorded into `VkCommandBuffer` objects and submitted to device queues. RenderDoc intercepts these commands to enable capture and later replay with detailed debugging.

### Diagram: High-Level Command Processing Flow

```mermaid
flowchart TD
    subgraph "Application"
        AppCmd["vkCmd* (recording)"]
        AppSubmit["vkQueueSubmit"]
    end

    subgraph "RenderDoc (WrappedVulkan)"
        CmdIntercept["Intercept vkCmd*"]
        CmdSerialize["Serialize Command"]
        StateTracking["Update State Tracking"]
        InternalCmds["Internal Command Buffers"]
    end

    subgraph "Vulkan Driver"
        RealCmd["VkCommandBuffer"]
        RealQueue["VkQueue"]
        GPU["GPU Execution"]
    end

    AppCmd --> CmdIntercept
    CmdIntercept --> CmdSerialize
    CmdIntercept --> StateTracking
    CmdIntercept --> RealCmd

    AppSubmit --> CmdSerialize
    AppSubmit --> RealQueue

    InternalCmds --> RealCmd
    RealQueue --> GPU
```

**Code Entities:**

- `WrappedVulkan` (class): Main Vulkan driver interception and processing layer.
- `vkCmd*` functions: Intercepted to record commands.
- `vkQueueSubmit`: Intercepted to track submissions and resource usage.

Sources: [renderdoc/driver/vulkan/vk_core.cpp:163-232](), [renderdoc/driver/vulkan/vk_core.h:312-413]()

---

## Command Buffer Management

### Internal Command Buffer Management

RenderDoc uses its own command buffers internally for various operations such as reading back resources, performing state transitions, and drawing debug overlays. These internal command buffers are managed separately from application command buffers.

The internal command buffers and synchronization objects are tracked in the `InternalCmds` structure inside `WrappedVulkan`:

- Pools of free, pending, and submitted command buffers.
- Pools of semaphores in corresponding states.
- A command pool (`cmdpool`) from which these internal command buffers are allocated.

#### Diagram: Internal Command Buffer Management Structures

```mermaid
classDiagram
    class WrappedVulkan {
        - InternalCmds m_InternalCmds
        + VkCommandBuffer GetNextCmd()
        + void SubmitCmds()
        + void FlushQ()
        + void RemovePendingCommandBuffer(VkCommandBuffer)
        + void AddPendingCommandBuffer(VkCommandBuffer)
        + void AddFreeCommandBuffer(VkCommandBuffer)
    }

    class InternalCmds {
        + VkCommandPool cmdpool
        + rdcarray~VkCommandBuffer~ freecmds
        + rdcarray~VkCommandBuffer~ pendingcmds
        + rdcarray~VkCommandBuffer~ submittedcmds
        + rdcarray~VkSemaphore~ freesems
        + rdcarray~VkSemaphore~ pendingsems
        + rdcarray~VkSemaphore~ submittedsems
        + void Reset()
    }

    WrappedVulkan --> InternalCmds : "m_InternalCmds"
```

Sources: [renderdoc/driver/vulkan/vk_core.h:312-413](), [renderdoc/driver/vulkan/vk_core.cpp:277-383]()

### Internal Command Buffer Lifecycle

The lifecycle of internal command buffers managed by RenderDoc consists of:

1. **Allocation**: `GetNextCmd()` returns a command buffer, either grabbed from `freecmds` or newly allocated.
2. **Recording**: Commands are recorded into these buffers for internal operations.
3. **Submission**: `SubmitCmds()` submits all pending command buffers to the GPU queue.
4. **Execution**: The GPU executes the commands.
5. **Recycling**: Upon completion, command buffers and semaphores are moved back to the free pool for reuse.

#### Diagram: Internal Command Buffer Allocation Flow

```mermaid
flowchart TD
    "Start[GetNextCmd()]" --> "CheckFree[\"Are free command buffers available?\"]"
    "CheckFree" -->|Yes| "TakeFree[\"Take command buffer from freecmds\"]"
    "CheckFree" -->|No| "AllocateNew[\"Allocate new command buffer from cmdpool\"]"
    "TakeFree" --> "ResetCmd[\"Reset command buffer state\"]"
    "AllocateNew" --> "WrapResource[\"Wrap in ResourceManager\"]"
    "ResetCmd" --> "AddPending[\"Add to pendingcmds\"]"
    "WrapResource" --> "AddPending"
    "AddPending" --> "ReturnCmd[\"Return command buffer\"]"
```

Sources: [renderdoc/driver/vulkan/vk_core.cpp:328-371](), [renderdoc/driver/vulkan/vk_core.cpp:383-386]()

---

## Command Processing During Capture

### Command Interception and Serialization

RenderDoc intercepts all Vulkan command record functions (`vkCmdDraw`, `vkCmdDispatch`, `vkCmdPipelineBarrier`, etc.) to record them as chunks in the capture file, update internal state tracking, and forward them to the real Vulkan implementation.

Key steps per command intercepted:

- Obtain the thread-local serializer with `GetThreadSerialiser()`.
- Begin a serialization chunk for the command.
- Serialize the command parameters.
- Track referenced resources to handle resource lifetime and usage.
- Update internal Vulkan state tracking (`VulkanRenderState`).
- Forward the unwrapped call to the real Vulkan driver.

#### Diagram: Command Interception and Serialization Flow

```mermaid
sequenceDiagram
    participant App as "Application"
    participant RDoc as "RenderDoc WrappedVulkan"
    participant VK as "Vulkan API"

    App->>RDoc: vkCmd* call
    RDoc->>RDoc: GetThreadSerialiser()
    RDoc->>RDoc: Serialize command parameters
    RDoc->>RDoc: Track resource references
    RDoc->>RDoc: Update internal state tracking
    RDoc->>VK: Forward unwrapped vkCmd*
    VK-->>RDoc: Result
    RDoc-->>App: Return result
```

Sources: [renderdoc/driver/vulkan/wrappers/vk_cmd_funcs.cpp:30-105]()

### Queue Submission Interception: vkQueueSubmit

Submission of command buffers invokes `vkQueueSubmit`. RenderDoc intercepts these calls to:

- Serialize submission parameters and submit info lists.
- Process each command buffer in the submission to update frame tracking and add resource usages.
- Forward the submission call to the real Vulkan driver.

Submission processing also handles synchronization objects like semaphores and fences.

#### Diagram: vkQueueSubmit Interception and Processing

```mermaid
flowchart TD
    "Start[vkQueueSubmit]" --> "Intercept[Intercept submission]"
    "Intercept" --> "Serialize[Serialize submission info]"
    "Serialize" --> "ProcessCBs[Process command buffers in submit]"
    "ProcessCBs" --> "AddUsage[Add resource usage]"
    "AddUsage" --> "ForwardSubmit[Forward to real vkQueueSubmit]"
    "ForwardSubmit" --> "Return[Return to caller]"
```

Sources: [renderdoc/driver/vulkan/wrappers/vk_queue_funcs.cpp:170-635]()

---

## State Tracking During Command Recording

RenderDoc maintains a shadow Vulkan pipeline and command buffer state during command recording to power features like pipeline state viewing and accurate replay.

The `VulkanRenderState` inside `WrappedVulkan` is the main vessel for tracking:

- Active render pass and framebuffer.
- Bound pipelines (graphics and compute).
- Descriptor sets and push constants.
- Vertex buffers and index buffers.
- Dynamic state like viewports and scissors.

Each command buffer has associated `BakedCmdBufferInfo` data that contains a snapshot of the state at different events and tracks resource usage.

#### Diagram: State Tracking Code Entities

```mermaid
classDiagram
    class VulkanRenderState {
        + renderPass
        + framebuffer
        + pipeline
        + graphics
        + compute
        + pushConstants
        + ApplyState()
    }

    class WrappedVulkan {
        - VulkanRenderState m_RenderState
        - ResourceId m_LastCmdBufferID
        - map~ResourceId, BakedCmdBufferInfo~ m_BakedCmdBufferInfo
    }

    class BakedCmdBufferInfo {
        + VulkanRenderState state
        + rdcarray~pair~ResourceId, EventUsage~~ resourceUsage
    }

    WrappedVulkan --> VulkanRenderState : "m_RenderState"
    WrappedVulkan --> BakedCmdBufferInfo : "m_BakedCmdBufferInfo"
```

Sources: [renderdoc/driver/vulkan/vk_state.h:34-512](), [renderdoc/driver/vulkan/vk_core.h:312-413]()

---

## Command Serialization Details

During capture, all commands are serialized into chunks in a thread-local buffer which are then added to the command buffer's record. This format enables deterministic frame capture and later replay.

Key points in serialization:

- Use `WriteSerialiser &ser = GetThreadSerialiser();` to get serializer.
- Mark chunk timing with macros around serialization calls for debugging.
- Serialize parameters and resource references.
- Add chunk to the parent command buffer's `VkResourceRecord`.

#### Diagram: Command Serialization Flow

```mermaid
flowchart TD
    "Start[Serialise_vkCmd*]" --> "GetSer[Get thread serializer]"
    "GetSer" --> "BeginChunk[Begin serialization chunk]"
    "BeginChunk" --> "SerializeParams[Serialize command parameters]"
    "SerializeParams" --> "TrackRefs[Track resource references]"
    "TrackRefs" --> "AddChunk[Add chunk to resource record]"
    "AddChunk" --> "Return[Return]"
```

Sources: [renderdoc/driver/vulkan/vk_core.h:903-930](), [renderdoc/driver/vulkan/vk_serialise.cpp:24-232]()

---

## Command Buffer Recording and Execution Flow

RenderDoc's overall processing pipeline for Vulkan command buffers spans both capture and replay phases.

#### Diagram: End-to-End Command Buffer Processing Flow

```mermaid
sequenceDiagram
    participant App as "Application"
    participant RDocRec as "RenderDoc Recording Layer"
    participant CapFile as "Capture File"
    participant RDocRep as "RenderDoc Replay Layer"
    participant VKAPI as "Vulkan API"

    Note over App,RDocRec: Capture Phase
    App->>RDocRec: vkBeginCommandBuffer
    RDocRec->>RDocRec: Track command buffer
    RDocRec->>VKAPI: vkBeginCommandBuffer

    loop Command Recording
        App->>RDocRec: vkCmd*
        RDocRec->>CapFile: Serialize command
        RDocRec->>RDocRec: Update state
        RDocRec->>VKAPI: vkCmd*
    end

    App->>RDocRec: vkEndCommandBuffer
    RDocRec->>RDocRec: Finalize tracking
    RDocRec->>VKAPI: vkEndCommandBuffer

    App->>RDocRec: vkQueueSubmit
    RDocRec->>CapFile: Serialize submission
    RDocRec->>VKAPI: vkQueueSubmit

    Note over RDocRep,VKAPI: Replay Phase
    RDocRep->>CapFile: Read commands
    RDocRep->>RDocRep: Create command buffers

    loop Command Replay
        RDocRep->>VKAPI: Replay commands
    end

    RDocRep->>VKAPI: Submit command buffers
```

Sources: [renderdoc/driver/vulkan/wrappers/vk_cmd_funcs.cpp:30-105](), [renderdoc/driver/vulkan/wrappers/vk_queue_funcs.cpp:170-635]()

---

## Internal Command Buffer Usage

RenderDoc's internal command buffers are used for:

| Purpose                | Description                              | Key Functions                             |
|------------------------|------------------------------------------|------------------------------------------|
| Initial state capture   | Capturing initial contents of resources | `GetInitStateCmd()`, `CloseInitStateCmd()` |
| Resource readbacks      | Copying resources for readback           | `GetNextCmd()`, `SubmitCmds()`          |
| State transitions      | Image/buffer transitions management       | `InlineSetupImageBarriers()`, `InlineCleanupImageBarriers()` |
| Debug overlay rendering| Drawing UI/debug info overlays             | Various debug rendering functions       |

Sources: [renderdoc/driver/vulkan/vk_core.cpp:277-383](), [renderdoc/driver/vulkan/vk_core.cpp:277-326]()

### Init State Command Management

Initial state commands are batched to reduce overhead. A batch size limit triggers closing of the current command buffer and allocation of a new one.

#### Diagram: Init State Command Buffer Flow

```mermaid
flowchart TD
    "Start[GetInitStateCmd()]" --> "AtBatchLimit[Is current batch at limit?]"
    "AtBatchLimit" -->|Yes| "CloseCurrent[Close current command buffer]"
    "CloseCurrent" --> "AllocateNew[Allocate new command buffer]"
    "AtBatchLimit" -->|No| "ExistsCheck[Has command buffer been created?]"
    "ExistsCheck" -->|No| "AllocateNew"
    "AllocateNew" --> "BeginCmd[Begin command buffer recording]"
    "BeginCmd" --> "AddMarker[Add debug marker]"
    "ExistsCheck" -->|Yes| "IncBatchCount[Increase batch counter]"
    "AddMarker" --> "IncBatchCount"
    "IncBatchCount" --> "ReturnCmd[Return command buffer]"
```

Sources: [renderdoc/driver/vulkan/vk_core.cpp:277-326]()

---

## Command Buffer Processing Callbacks

During replay, RenderDoc allows hooking into command processing with callbacks:

- `PreDraw`, `PostDraw`, `PostRedraw` for draw calls.
- `PreDispatch`, `PostDispatch`, `PostRedispatch` for dispatch calls.
- `PreMisc`, `PostMisc`, `PostRemisc` for miscellaneous commands.

This callback system enables modifying, filtering, or augmenting command execution during replay (e.g., shader debugging, event highlighting).

#### Diagram: Callback Processing Flow

```mermaid
flowchart TD
    "Start[On PreCallback]" --> "LookupEventID[Look up event ID]"
    "LookupEventID" --> "IsMultiAction?{Is multi-action event?}"
    "IsMultiAction?" -->|No| "ProcessAliases[Process event aliases]"
    "IsMultiAction?" -->|Yes| "SkipAliases[Skip alias processing]"
    "ProcessAliases" --> "AdjustEventID[Adjust event ID for multi-draw]"
    "SkipAliases" --> "AdjustEventID"
    "AdjustEventID" --> "CmdTypeCheck{Command type?}"
    "CmdTypeCheck" -->|Draw| "InvokePreDraw"
    "CmdTypeCheck" -->|Dispatch| "InvokePreDispatch"
    "CmdTypeCheck" -->|Other| "InvokePreMisc"
    "InvokePreDraw" --> "ReturnEventID"
    "InvokePreDispatch" --> "ReturnEventID"
    "InvokePreMisc" --> "ReturnEventID"
```

Sources: [renderdoc/driver/vulkan/vk_core.cpp:684-727](), [renderdoc/driver/vulkan/vk_core.h:221-280]()

---

## Command Buffer Batching and Submission

RenderDoc batches internal command buffer submissions to reduce overhead. On `SubmitCmds()`:

- If no pending commands, function returns early.
- Submissions are prepared with synchronization.
- Submitted command buffers and semaphores are tracked in `submittedcmds` and `submittedsems`.
- Optionally flushes the queue if `Vulkan_Debug_SingleSubmitFlushing` debug config is enabled.

#### Diagram: Internal Command Submission and Batching

```mermaid
flowchart TD
    "Start[SubmitCmds]" --> "PendingEmpty?[No pending commands?]"
    "PendingEmpty?" -->|Yes| "ReturnEarly"
    "PendingEmpty?" -->|No| "PrepareSubmit[Prepare VkSubmitInfo]"
    "PrepareSubmit" --> "IsQueueValid?[Is queue valid?]"
    "IsQueueValid?" -->|No| "ReturnEarly"
    "IsQueueValid?" -->|Yes| "QueueSubmit[VkQueueSubmit]"
    "QueueSubmit" --> "MoveToSubmitted[Move pending to submitted]"
    "MoveToSubmitted" --> "ClearPending[Clear pending lists]"
    "ClearPending" --> "FlushCheck[Debug single submit flushing enabled?]"
    "FlushCheck" -->|Yes| "FlushQueue[Flush queue]"
    "FlushCheck" -->|No| "Return"
    "FlushQueue" --> "Return"
```

Sources: [renderdoc/driver/vulkan/vk_core.cpp:388-432](), [renderdoc/driver/vulkan/vk_core.cpp:471-513]()

---

## Queue Submission Flow: Application vs. Internal Commands

RenderDoc handles both application-submitted command buffers and its own internal commands in the queue submission process:

```mermaid
flowchart TD
    subgraph "Application Path"
        AppRecord["App: Record Commands"]
        AppSubmit["App: vkQueueSubmit"]
        SerializeSubmit["RenderDoc: Serialize Submission"]
        ForwardSubmit["RenderDoc: Forward to Real vkQueue"]
        GPUExec1["GPU: Command Execution"]
    end

    subgraph "Internal Path"
        InternalCmds["RenderDoc: Internal Commands"]
        GetNextCmd["GetNextCmd()"]
        PendingAdd["Add to pendingcmds"]
        SubmitCmds["SubmitCmds()"]
        MoveSubmitted["Move to submittedcmds"]
        GPUExec2["GPU: Command Execution"]
        FlushQ["FlushQ()"]
        Recycle["Recycle to freecmds"]
    end

    AppRecord --> AppSubmit
    AppSubmit --> SerializeSubmit
    SerializeSubmit --> ForwardSubmit
    ForwardSubmit --> GPUExec1

    InternalCmds --> GetNextCmd
    GetNextCmd --> PendingAdd
    PendingAdd --> SubmitCmds
    SubmitCmds --> MoveSubmitted
    MoveSubmitted --> GPUExec2
    GPUExec2 --> FlushQ
    FlushQ --> Recycle
```

Sources: [renderdoc/driver/vulkan/vk_core.cpp:388-513](), [renderdoc/driver/vulkan/wrappers/vk_queue_funcs.cpp:170-635]()

---

## Managing Command Buffer State During Replay

During replay, RenderDoc recreates and records command buffers from serialized capture data, optionally invoking callbacks for each command:

- Reads submission info from capture.
- Creates command buffers and begins recording.
- Processes serialized commands, injecting calls to callbacks if enabled.
- Ends command buffer recording.
- Submits command buffers to the queue.

#### Diagram: Command Buffer Replay Flow

```mermaid
flowchart TD
    "Start[Replay Phase]" --> "ReadSubmit[Read submission from capture]"
    "ReadSubmit" --> "CreateCBs[Recreate command buffers]"
    "CreateCBs" --> "BeginCB[Begin command buffers]"
    "BeginCB" --> "ProcessCmds[Process commands in order]"
    "ProcessCmds" --> "CheckCB[Is callback set?]"
    "CheckCB" -->|Yes| "CallCB[Invoke pre-command callback]"
    "CheckCB" -->|No| "SkipCB[Skip callback]"
    "CallCB" --> "ExecuteCmd[Execute command]"
    "SkipCB" --> "ExecuteCmd"
    "ExecuteCmd" --> "MoreCmds[More commands?]"
    "MoreCmds" -->|Yes| "ProcessCmds"
    "MoreCmds" -->|No| "EndCB[End command buffers]"
    "EndCB" --> "QueueSubmit[Submit to queue]"
```

Sources: [renderdoc/driver/vulkan/wrappers/vk_cmd_funcs.cpp:30-105](), [renderdoc/driver/vulkan/vk_core.cpp:684-727]()

---

## Conclusion

RenderDoc's Vulkan command processing is a multi-layered system involving:

- Interception and serialization of command buffer recording calls.
- Shadow state tracking for accurate replay and debugging.
- Management of internal command buffers for various internal operations.
- Serialization and processing of `vkQueueSubmit`.
- Callback and replay logic to modify or inspect commands during replay.

This architecture enables RenderDoc to provide detailed frame captures with full reproducibility and rich debugging features while maintaining performant capture and replay.

Sources: [renderdoc/driver/vulkan/vk_core.h:285-326](), [renderdoc/driver/vulkan/vk_core.cpp:106-177]()

---

