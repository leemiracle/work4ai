<!-- source: DeepWiki mcp.deepwiki.com · repo libsdl-org/SDL · page 8 Event System · fetched 2026-11-12 -->

# Event System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- include/SDL3/SDL_events.h
- include/SDL3/SDL_test_common.h
- src/SDL.c
- src/events/SDL_events.c
- src/test/SDL_test_common.c

</details>



The Event System is SDL's central mechanism for gathering and dispatching input, window, and system events to applications. It provides a thread-safe event queue, filtering capabilities, and integration with all SDL subsystems that generate events (video, audio, input devices, etc.). This page covers the queue architecture, event processing lifecycle, filtering, and memory management.

For information about specific event sources, see [Input Systems](#5), [Video Subsystem](#2), and [Audio Subsystem](#4).

## Event Queue Architecture

SDL maintains a single global event queue (`SDL_EventQ`) that all subsystems write to and applications read from. The queue is implemented as a doubly-linked list with mutex protection for thread-safe operation.

For details, see [Event Queue Architecture](#8.1).

### Core Data Structures

The event queue uses three primary structures:

**SDL_EventQ** - Global queue state containing:
- `lock`: Mutex protecting queue access.
- `active`: Boolean indicating if event system is running.
- `count`: Atomic counter of events in queue.
- `head`/`tail`: Pointers to first and last event entries.
- `free`: Free list of reusable entries to reduce allocations.

**SDL_EventEntry** - Individual queue node containing:
- `event`: The `SDL_Event` data.
- `memory`: Linked list of temporary memory associated with this event.
- `prev`/`next`: Doubly-linked list pointers.

**SDL_Event** - Union of all event types, allowing storage of any event structure while maintaining a common header with type and timestamp fields.

Sources: [src/events/SDL_events.c:152-161](), [src/events/SDL_events.c:144-150](), [include/SDL3/SDL_events.h:1016-1072]()

### Code Entity Space: Queue Structure
```mermaid
graph TB
    subgraph "Global Event Queue State [src/events/SDL_events.c]"
        EventQ["SDL_EventQ<br/>(Static Global)"]
        Lock["SDL_Mutex* lock"]
        Active["bool active"]
        Count["SDL_AtomicInt count"]
    end
    
    subgraph "Event Entry List [src/events/SDL_events.c]"
        Head["SDL_EventEntry* head"]
        Entry1["SDL_EventEntry"]
        Entry2["SDL_EventEntry"]
        Tail["SDL_EventEntry* tail"]
    end
    
    subgraph "Free Entry List [src/events/SDL_events.c]"
        Free["SDL_EventEntry* free"]
        FreeEntry1["SDL_EventEntry<br/>(reusable)"]
    end
    
    subgraph "Event Entry Contents [src/events/SDL_events.c]"
        Event["SDL_Event event"]
        Memory["SDL_TemporaryMemory* memory"]
        Prev["SDL_EventEntry* prev"]
        Next["SDL_EventEntry* next"]
    end
    
    EventQ --> Lock
    EventQ --> Active
    EventQ --> Count
    EventQ --> Head
    EventQ --> Tail
    EventQ --> Free
    
    Head --> Entry1
    Entry1 --> Entry2
    Entry2 --> Tail
    
    Free --> FreeEntry1
    
    Entry1 -.contains.-> Event
    Entry1 -.contains.-> Memory
    Entry1 -.contains.-> Prev
    Entry1 -.contains.-> Next
```
Sources: [src/events/SDL_events.c:144-161]()

### Queue Operations

Events are added and removed from the queue using these internal functions:

| Function | Location | Purpose |
|----------|----------|---------|
| `SDL_AddEvent` | [src/events/SDL_events.c:1043-1096]() | Adds event to tail of queue, allocates or reuses entry |
| `SDL_CutEvent` | [src/events/SDL_events.c:1099-1127]() | Removes event from queue, returns entry to free list |
| `SDL_PeepEventsInternal` | [src/events/SDL_events.c:1148-1217]() | Low-level queue access for add/peek/get operations |

The queue enforces a maximum of `SDL_MAX_QUEUED_EVENTS` (65,535) events to prevent unbounded growth [src/events/SDL_events.c:54](). When the limit is reached, `SDL_AddEvent` returns an error [src/events/SDL_events.c:1062-1065]().

Sources: [src/events/SDL_events.c:1043-1127](), [src/events/SDL_events.c:54]()

## Event Types and Structures

SDL defines over 70 event types organized into logical categories. All events share a common header structure but contain type-specific data in the remaining fields.

### Event Type Categories

The `SDL_EventType` enum groups events into these ranges:

| Range | Category | Examples |
|-------|----------|----------|
| 0x100-0x11F | Application | `SDL_EVENT_QUIT`, `SDL_EVENT_TERMINATING`, `SDL_EVENT_LOW_MEMORY` |
| 0x150-0x158 | Display | `SDL_EVENT_DISPLAY_ADDED`, `SDL_EVENT_DISPLAY_REMOVED` |
| 0x202-0x218 | Window | `SDL_EVENT_WINDOW_SHOWN`, `SDL_EVENT_WINDOW_RESIZED` |
| 0x300-0x309 | Keyboard | `SDL_EVENT_KEY_DOWN`, `SDL_EVENT_TEXT_INPUT` |
| 0x400-0x408 | Mouse | `SDL_EVENT_MOUSE_MOTION`, `SDL_EVENT_MOUSE_BUTTON_DOWN` |
| 0x600-0x608 | Joystick | `SDL_EVENT_JOYSTICK_AXIS_MOTION`, `SDL_EVENT_JOYSTICK_ADDED` |
| 0x650-0x65D | Gamepad | `SDL_EVENT_GAMEPAD_BUTTON_DOWN`, `SDL_EVENT_GAMEPAD_ADDED` |
| 0x700-0x703 | Touch | `SDL_EVENT_FINGER_DOWN`, `SDL_EVENT_FINGER_MOTION` |
| 0x1100-0x1102 | Audio Device | `SDL_EVENT_AUDIO_DEVICE_ADDED`, `SDL_EVENT_AUDIO_DEVICE_REMOVED` |
| 0x8000-0xFFFF | User Events | Application-defined events via `SDL_RegisterEvents` |

Sources: [include/SDL3/SDL_events.h:84-289]()

### SDL_Event Union Structure

The `SDL_Event` union allows any event type to be stored in a fixed-size structure (128 bytes).

```mermaid
graph LR
    subgraph "SDL_Event Union [include/SDL3/SDL_events.h]"
        Type["Uint32 type"]
        Common["SDL_CommonEvent common"]
        Window["SDL_WindowEvent window"]
        Key["SDL_KeyboardEvent key"]
        Motion["SDL_MouseMotionEvent motion"]
        Button["SDL_MouseButtonEvent button"]
        JAxis["SDL_JoyAxisEvent jaxis"]
        GButton["SDL_GamepadButtonEvent gbutton"]
        Touch["SDL_TouchFingerEvent tfinger"]
        User["SDL_UserEvent user"]
        Padding["Uint8 padding[128]"]
    end
    
    Type -.shares memory.-> Common
    Common -.shares memory.-> Window
    Window -.shares memory.-> Key
    Key -.shares memory.-> Motion
    Motion -.shares memory.-> Button
    Button -.shares memory.-> JAxis
    JAxis -.shares memory.-> GButton
    GButton -.shares memory.-> Touch
    Touch -.shares memory.-> User
    User -.shares memory.-> Padding
```
Sources: [include/SDL3/SDL_events.h:1016-1072]()

## Event Processing Lifecycle

The event processing cycle involves gathering events from platform sources, filtering them, adding them to the queue, and retrieving them for application processing.

For details, see [Event Processing Lifecycle](#8.3).

### Event Flow Pipeline
```mermaid
graph TB
    subgraph "Event Sources [src/events/SDL_events.c]"
        Platform["Platform Events<br/>(Video Driver)"]
        Joystick["SDL_UpdateJoysticks()"]
        Audio["SDL_UpdateAudio()"]
    end
    
    subgraph "Event Pumping [src/events/SDL_events.c]"
        PumpEvents["SDL_PumpEvents()"]
        TempMemory["SDL_FreeTemporaryMemory()"]
    end
    
    subgraph "Filtering [src/events/SDL_events.c]"
        EventFilter["SDL_EventFilter Callback"]
        DisabledCheck["SDL_disabled_events Check"]
    end
    
    subgraph "Queue Retrieval [src/events/SDL_events.c]"
        PollEvent["SDL_PollEvent()"]
        WaitEvent["SDL_WaitEvent()"]
    end
    
    Platform --> PumpEvents
    Joystick --> PumpEvents
    Audio --> PumpEvents
    
    TempMemory --> PumpEvents
    PumpEvents --> EventFilter
    
    EventFilter -->|"accept"| DisabledCheck
    DisabledCheck -->|"enabled"| AddEvent["SDL_AddEvent()"]
    
    AddEvent --> PollEvent
    AddEvent --> WaitEvent
```
Sources: [src/events/SDL_events.c:1497-1541](), [src/events/SDL_events.c:1043-1096]()

### Key Functions
- **SDL_PumpEvents**: Gathers new events from all subsystems. Must be called on the main thread [src/events/SDL_events.c:1497-1541]().
- **SDL_PollEvent**: Retrieves the next event from the queue without blocking. Implicitly calls `SDL_PumpEvents` [src/events/SDL_events.c:1550-1553]().
- **SDL_WaitEvent**: Blocks indefinitely until an event arrives [src/events/SDL_events.c:1663-1678]().

## Event Filtering and Watching

SDL provides mechanisms for intercepting events before they reach the application queue.

For details, see [Event Filtering and Watching](#8.2).

### Event Filter
A single global event filter can be set with `SDL_SetEventFilter()`. If the filter returns `false`, the event is discarded and never reaches the queue [src/events/SDL_events.c:1820-1843]().

### Event Watchers
Multiple event watchers can be registered with `SDL_AddEventWatch()`. Watchers are called for every event but cannot prevent the event from being queued [src/events/SDL_events.c:1864-1872]().

### Event Enable/Disable
Individual event types can be disabled with `SDL_SetEventEnabled()`. Disabled events are tracked in a bitmask array `SDL_disabled_events[256]` [src/events/SDL_events.c:1889-1947]().

## Temporary Memory Management

Many events (like text input or file drops) contain pointers to dynamically allocated data. SDL tracks this "temporary memory" and automatically frees it when events are processed or discarded.

- **SDL_TemporaryMemoryState**: Maintained in thread-local storage (`SDL_temporary_memory`) [src/events/SDL_events.c:136-142]().
- **Lifecycle**: Memory is allocated via `SDL_AllocateTemporaryMemory()`, linked to an event entry, and eventually freed during the next `SDL_PumpEvents()` cycle [src/events/SDL_events.c:279-309](), [src/events/SDL_events.c:181-187]().

Sources: [src/events/SDL_events.c:129-142](), [src/events/SDL_events.c:249-277]()

## Main Thread Integration

SDL provides mechanisms to execute operations on the main thread, which is required for many platform-specific video operations.

- **SDL_MainThreadCallbackEntry**: Represents a queued callback with optional semaphore for waiting [src/events/SDL_events.c:1294-1301]().
- **Execution**: Callbacks are executed during `SDL_PumpEvents()` via `SDL_RunMainThreadCallbacks()` [src/events/SDL_events.c:1405-1457]().

Sources: [src/events/SDL_events.c:1303-1310](), [src/events/SDL_events.c:1405-1457]()

---

