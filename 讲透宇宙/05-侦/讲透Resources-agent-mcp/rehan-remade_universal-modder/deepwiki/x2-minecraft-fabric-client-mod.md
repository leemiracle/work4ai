<!-- source: DeepWiki mcp.deepwiki.com · repo rehan-remade/universal-modder · extra page Minecraft Fabric Client Mod · fetched 2026-11-16 -->

# Minecraft Fabric Client Mod

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.agents/skills/mod-any-game/references/engines/minecraft.md](.agents/skills/mod-any-game/references/engines/minecraft.md)
- [.agents/skills/port-a-mod/SKILL.md](.agents/skills/port-a-mod/SKILL.md)
- [.agents/skills/port-a-mod/references/minecraft-1-7-10-forge-to-1-20-fabric.md](.agents/skills/port-a-mod/references/minecraft-1-7-10-forge-to-1-20-fabric.md)
- [.claude/skills/mod-any-game/references/engines/minecraft.md](.claude/skills/mod-any-game/references/engines/minecraft.md)
- [.claude/skills/port-a-mod/SKILL.md](.claude/skills/port-a-mod/SKILL.md)
- [.claude/skills/port-a-mod/references/minecraft-1-7-10-forge-to-1-20-fabric.md](.claude/skills/port-a-mod/references/minecraft-1-7-10-forge-to-1-20-fabric.md)
- [examples/minecraft-gta5-passthrough/README.md](examples/minecraft-gta5-passthrough/README.md)
- [examples/minecraft-gta5-passthrough/gta/install.sh](examples/minecraft-gta5-passthrough/gta/install.sh)
- [knowledge/games/gta-v/minecraft-passthrough.md](knowledge/games/gta-v/minecraft-passthrough.md)
- [knowledge/techniques/installers-load-order-and-loaded-code-checks.md](knowledge/techniques/installers-load-order-and-loaded-code-checks.md)
- [skills/mod-any-game/references/engines/minecraft.md](skills/mod-any-game/references/engines/minecraft.md)

</details>



This page (6.3.1) documents the Minecraft Fabric client mod used in the Minecraft × GTA V Passthrough mashup mod. It covers the core classes and functionalities implemented for the Fabric client mod within the repo: `PassthroughClient`, `HostLink`, `HostState`, `FrameExporter`, `SharedMemory`, `PlayerSync`, `ClientInput`, and the mixin suite. It also includes the Gradle build setup which supports these client mod components.

---

## Purpose and Scope

The Fabric client mod enables Minecraft to act as a rendering and interaction client that hooks into a locally running host (e.g., GTA V). The host feeds live camera and player data over a WebSocket, synchronizes player state, and shares rendered frames via shared memory. The mod manages this bidirectional communication, syncing input and player pose, exporting frames asynchronously, and hooking Minecraft rendering and gameplay behavior to blend the two game worlds. This creates a "passthrough" effect where Minecraft's visuals and player entity respond to external host inputs and camera control [knowledge/games/gta-v/minecraft-passthrough.md:22-26](), [examples/minecraft-gta5-passthrough/README.md:3-5]().

Sources:
- `knowledge/games/gta-v/minecraft-passthrough.md:22-26`
- `examples/minecraft-gta5-passthrough/README.md:3-5`

---

## Architecture Overview

### Core Components

- **PassthroughClient**: The main entry point of the client mod that initializes the system and manages the Minecraft world session, including server commands and game setup.
- **HostLink**: A local WebSocket server on `127.0.0.1:25599` that handles incoming messages from the host game, processes JSON commands, and relays certain messages to other clients.
- **HostState**: Holds the current camera and player pose data sent from the host, used for synchronizing the Minecraft viewpoint and player entity.
- **FrameExporter**: Captures Minecraft rendered frames and writes them to shared memory for the host to consume, supporting asynchronous GPU readbacks and triple buffering.
- **SharedMemory**: A low-level utility implementing Win32 named file mappings, allowing interprocess communication via a shared memory segment.
- **PlayerSync**: Adjusts the Minecraft player position, rotation, and camera mode to follow the host player and camera pose exactly.
- **ClientInput**: Applies host input commands (key presses, slot changes, HUD visibility, window size) into Minecraft on the client thread.
- **Mixin Set**: A collection of Mixin classes that hook into Minecraft internals (rendering, camera, entity skins, fog, input processing) to override default behaviors and adapt for passthrough functionality.

Sources:
- `examples/minecraft-gta5-passthrough/README.md:62-63`

---

## Data Flow Summary

1. **Host → Minecraft**: The host connects via WebSocket (`HostLink`), sending JSON messages containing player poses (`"cam"`), world barrier blocks (`"ground"`), commands, and input events.
2. **Minecraft Process**:
   - `HostState` updates with new camera/player pose data.
   - `PlayerSync` moves the Minecraft player entity to match the host's pose.
   - `ClientInput` applies key presses and input from the host to Minecraft controls.
   - The mixins hook into rendering to intercept and split frame drawing into world and overlay layers.
   - `FrameExporter` asynchronously captures those frames into GPU buffers, then writes them into shared memory.
3. **Minecraft → Host**: Minecraft sends movement and action events back to the host via `HostLink` broadcasting.
4. **Host** consumes the shared memory frames representing Minecraft's rendered view for compositing with its own view.

Sources:
- `examples/minecraft-gta5-passthrough/README.md:39-54`

---

## Detailed Component Descriptions

### 1. PassthroughClient

- Implements `ClientModInitializer` from Fabric API.
- Launches the `HostLink` WebSocket server on mod initialization.
- Registers client tick events and server player join / tick events.
- When a player joins, prepares the player for passthrough interaction (creative mode, flying, no chest armor).
- Issues server commands to configure a special passthrough world named `"passthrough"`:
  - Disables time, weather, mob spawning, command logging, etc.
  - Provides specific hotbar items resembling host weapons/items.
- Automatically creates or opens the passthrough world on title screen load.
- Configures Minecraft client options for optimum passthrough behavior (disable pause on focus loss, no clouds, no view bobbing, limited FPS at 120, no vignette, disables tutorial steps).

**Key Methods**:
- `onInitializeClient()`: Setup entry point; launches HostLink and registers necessary events.
- `tick(Minecraft)`: Called every client tick to respawn players immediately on void death, configure options, and open the passthrough world.
- `openWorld(Minecraft)`: Creates or opens the passthrough world using a flat void dimension.

Sources:
- `examples/minecraft-gta5-passthrough/mc/src/client/java/dev/rehan/passthrough/client/PassthroughClient.java:36-153`

---

### 2. HostLink

- Extends `WebSocketServer` (java-websocket library) listening on IPv4 loopback, port default 25599 configurable by `"passthrough.port"`.
- Handles incoming WebSocket connections from the host process (GTA V native plugin).
- Parses JSON messages and dispatches by type (`"t"`).
- Supported messages include:
  - `"cam"`: camera pose updates → updates `HostState`
  - `"ground"`: ground barrier columns → forwards to `WorldBridge`
  - `"clear"`: clears placed barriers → `WorldBridge`
  - `"cmd"`: execute server command → `WorldBridge`
  - `"key"`, `"slot"`, `"scroll"`, `"hud"`, `"view"`: forwarded to `ClientInput`
  - `"gta"`, `"gtastate"`, `"director"`: relayed to all other connected clients for multiplayer syncing.
- Sends back a hello message on initial connection including shared memory name and Minecraft process ID.

**Key Methods**:
- `launch()`: Starts the TCP WebSocket server.
- `onMessage(WebSocket, String)`: Entry for all incoming host messages, dispatches accordingly.
- `relay(WebSocket, String)`: Relay messages from one client to all others (e.g. director commands).

Sources:
- `examples/minecraft-gta5-passthrough/mc/src/client/java/dev/rehan/passthrough/client/HostLink.java:32-139`

---

### 3. HostState

- Maintains a volatile singleton `Pose` record representing the latest host camera/player pose data.
- Receives updates from `"cam"` messages, converting JSON arrays to strongly typed fields.
- Tracks:
  - Host frame number, camera position (x,y,z), yaw/pitch/roll rotations.
  - Vertical FOV, player first-person state, player feet (px,py,pz), player body yaw.
  - Flags for driving mode, aiming weapon (`gun`).
  - The time the pose was received (nanotime) for timeout handling.
- Provides:
  - A `live()` method returning latest pose if updated recently (within 2s).
  - A `frame()` method returning the pose snapshot for current render frame.
  - `beginFrame()` called once per render frame to cache pose to `frame`.

The `Pose` record allows rendering and synchronization subsystems to use consistent pose data per render tick.

Sources:
- `examples/minecraft-gta5-passthrough/mc/src/client/java/dev/rehan/passthrough/client/HostState.java:1-73`

---

### 4. FrameExporter

- Manages capturing Minecraft's rendered frames into shared memory for host consumption.
- Uses a triple-buffer ring (`RING=3`) of `Capture` objects to asynchronously copy frame color, depth, and overlay buffers from GPU to mapped buffers.
- Implements a strict shared memory layout defined in the header:
  - Magic ID `"MCPT"`
  - Version, header length, slot counts
  - Dimensions max width and height
  - Per-slot metadata includes frame sequence numbers, dimensions, near/far planes, camera pose, timestamps.
- Frame layers stored in shared memory include:
  - World color (RGBA8 premultiplied alpha)
  - World depth (float32)
  - Overlay (HUD + hand, RGBA8 premultiplied alpha)
- Uses Java Foreign Linker API to access native shared memory (via `SharedMemory`).
- Offers `captureWorld(RenderTarget)` called by a Mixin before HUD 3D rendering to copy the world color+depth targets to GPU buffers and clear the color for overlay layering.
- Publishes the frame ring buffer slots in sequence with fencing and timing to avoid synchronization stalls.
- Handles GPU buffer allocation and automatic resizing per captured frame dimensions.
- Configurable near/far clipping planes for depth buffer.

This allows the host process to read the latest 3D rendered view plus depth of Minecraft in realtime, used for compositing with its own native view.

Sources:
- `examples/minecraft-gta5-passthrough/mc/src/client/java/dev/rehan/passthrough/client/FrameExporter.java:1-269`

---

### 5. SharedMemory

- A minimal wrapper for creating and mapping named memory-mapped files on Windows via native Win32 APIs (`CreateFileMappingW`, `MapViewOfFile`).
- Uses Java Foreign Memory and Linker API to invoke native system calls.
- Allocates a shared memory segment identified by a string name (e.g. `"Local\\MCPassthroughFrame"`).
- The shared memory is backed by the system page file, so it is anonymous and interprocess accessible.
- If creation or mapping fails, throws exceptions.
- Used by FrameExporter for mapping the frame buffer area.

Sources:
- `examples/minecraft-gta5-passthrough/mc/src/client/java/dev/rehan/passthrough/client/SharedMemory.java:1-52`

---

### 6. PlayerSync

- Synchronizes the Minecraft player entity's position and orientation to the host player's pose every frame and tick.
- Reads current pose from `HostState.frame()` or `HostState.live()`.
- Supports two modes:
  - "Drive" mode: Minecraft player flies controlled by Minecraft, host follows pose; player rotation set to host's lookYaw/lookPitch.
  - Normal mode: Minecraft player teleported to host player feet position or camera position, rotation set to host yaw/pitch, including body yaw in third-person.
- Switches Minecraft camera type between first-person or third-person-back based on host firstPerson flag.
- Reports player movement delta distance for driving walk animation.
- Regularly teleports player if too far away to avoid position desync.
- Sets flying ability on the player to allow free movement.

Sources:
- `examples/minecraft-gta5-passthrough/mc/src/client/java/dev/rehan/passthrough/client/PlayerSync.java:1-109`

---

### 7. ClientInput

- Receives input events originated from the host client and applies them within Minecraft on the client thread.
- Supports JSON message types:
  - `"key"`: maps common controls like `use`, `attack`, `inventory`, `pick`, `drop`, `swap` → key press/release in Minecraft.
  - `"slot"`: changes selected hotbar slot.
  - `"scroll"`: scroll mouse wheel changes slot selection.
  - `"hud"`: toggle HUD visibility.
  - `"view"`: resizes Minecraft game window to match host.
- Special case: intercepts `"escape"` key to close GUI screen if open.
- Sends melee interaction event back via event logger when player attacks with a sword.
- Uses a Mixin interface `KeyMappingAccessor` to manipulate key click count for synthetic input.

Sources:
- `examples/minecraft-gta5-passthrough/mc/src/client/java/dev/rehan/passthrough/client/ClientInput.java:1-87`

---

### 8. Mixin Set

This mod contains several mixins that hook into Minecraft rendering and gameplay systems to adapt for passthrough behavior. Important mixins include:

- **AbstractClientPlayerMixin**: Forces Minecraft to use the classic Steve skin to avoid customized player skins when passthrough is active, giving a consistent visual appearance.
- **GameRendererMixin**: Hooks rendering to capture world layers for frame export at correct time points (before HUD 3D, after hand).
- **CameraMixin**: Overrides camera angle calculations to apply the host pose orientation.
- **FogRendererMixin**: Adjusts fog parameters to match the host camera's near/far planes.
- **EntityPickMixin**: Overrides entity picking logic for targeting from the host perspective.
- **LocalPlayerMixin**, **LivingEntityMixin**, **AvatarRendererMixin**: Hooks for player entity behavior and rendering adjustments.
- **GlCommandEncoderMixin**: Intercepts command encoders for GPU buffer operations needed for frame readbacks.
- **KeyMappingAccessor**: Provides additional field accessors to Minecraft key mappings to synthesize input events.

All mixins collaborate to synchronize camera, rendering, entity state, and input events for a seamless passthrough experience.

Sources:
- `examples/minecraft-gta5-passthrough/mc/src/client/java/dev/rehan/passthrough/client/mixin/AbstractClientPlayerMixin.java:1-26`

---

## Gradle Build Setup

The build system uses Fabric Loom to build the Fabric client mod.

- Plugins:
  - `id 'net.fabricmc.fabric-loom'` applied at version from `loom_version`.
- Repositories:
  - Maven Central and Fabric Maven repository.
- Loom extension:
  - Configured to split client and main source sets
  - Defines a mod named `"passthrough"` including `main` and `client` source sets
  - Defines a run named `"client"` with fixed window size arguments `--width 1920 --height 1080`
  - JVM argument for native access enabled.
- Dependencies:
  - Minecraft version `26.3`
  - Fabric loader `0.19.5`
  - Fabric API `0.161.0+26.3`
  - Java-WebSocket `1.6.0` included for WebSocket server
- Java compatibility set to Java 25 (Minecraft 26.3)

The `gradle.properties` file sets versions and JVM parameters, including parallel compilation and heap size.

This setup provides an environment that compiles, runs, and debugs the Fabric client mod in a predictable fixed resolution window facilitating matching camera math.

Sources:
- `examples/minecraft-gta5-passthrough/mc/build.gradle:1-47`
- `examples/minecraft-gta5-passthrough/mc/gradle.properties:1-13`

---

## Diagrams

### System Overview: Minecraft Fabric Client Mod Components and Host Interaction

```mermaid
graph TB
  subgraph Minecraft Fabric Client Mod
    PT["PassthroughClient"]
    HL["HostLink (WebSocketServer)"]
    HS["HostState"]
    FE["FrameExporter"]
    SM["SharedMemory"]
    PS["PlayerSync"]
    CI["ClientInput"]
    Mx["Mixin Set"]    
  end

  subgraph HostProcess ["Host/Game Process (e.g. GTA V)"]
    HostApp["Host App"]
  end

  HostApp -- WebSocket JSON --> HL
  HL -- "Update pose data" --> HS
  HL -- "Input JSON" --> CI
  HL -- "Relay commands" --> HL

  HS -- "Pose data" --> PS
  HS -- "Pose data" --> Mx

  PS -- "Sync player position" --> MinecraftPlayerEntity["Minecraft Player Entity"]
  CI -- "Apply input" --> MinecraftControls["Minecraft Controls"]

  Mx -- "Hooks rendering, camera, fog" --> MinecraftRenderingPipeline["Minecraft Rendering Pipeline"]
  Mx -- "Invoke FE.captureWorld" --> FE

  FE -- "Write frames" --> SM
  HostApp -- "Read frames" <-- SM
```

Sources:
- `examples/minecraft-gta5-passthrough/mc/src/client/java/dev/rehan/passthrough/client/PassthroughClient.java:36-153`
- `examples/minecraft-gta5-passthrough/mc/src/client/java/dev/rehan/passthrough/client/HostLink.java:32-139`
- `examples/minecraft-gta5-passthrough/mc/src/client/java/dev/rehan/passthrough/client/HostState.java:1-73`
- `examples/minecraft-gta5-passthrough/mc/src/client/java/dev/rehan/passthrough/client/FrameExporter.java:1-269`
- `examples/minecraft-gta5-passthrough/mc/src/client/java/dev/rehan/passthrough/client/SharedMemory.java:1-52`
- `examples/minecraft-gta5-passthrough/mc/src/client/java/dev/rehan/passthrough/client/PlayerSync.java:1-109`
- `examples/minecraft-gta5-passthrough/mc/src/client/java/dev/rehan/passthrough/client/ClientInput.java:1-87`

### Code Entity Mapping for External System Terms to Java Classes

```mermaid
classDiagram
  class PassthroughClient {
    <<ClientModInitializer>>
    -SETUP : List~String~
    +onInitializeClient()
    +tick(Minecraft)
    +openWorld(Minecraft)
  }
  
  class HostLink {
    <<WebSocketServer>>
    -port : int
    +launch()
    +onMessage(WebSocket, String)
  }
  
  class HostState {
    +static record Pose(...)
    +update(JsonObject)
    +live() Pose
    +frame() Pose
    +beginFrame()
  }
  
  class FrameExporter {
    -ring : Capture[]
    -captureWorld(RenderTarget)
    +setFar(float)
    +exporting() : boolean
  }
  
  class SharedMemory {
    +create(String, long) : SharedMemory
    -segment : MemorySegment
  }
  
  class PlayerSync {
    +frame(float)
    +tick(LocalPlayer)
  }
  
  class ClientInput {
    +handle(Minecraft, JsonObject)
  }
  
  class MixinSet {
    <<AbstractClientPlayerMixin,CameraMixin,GameRendererMixin,FogRendererMixin,etc>>
  }
  
  PassthroughClient --> HostLink : starts
  HostLink --> HostState : updates
  HostLink --> ClientInput : forwards input
  HostState --> PlayerSync : provides pose
  HostState --> MixinSet : provides pose
  PlayerSync --> MinecraftPlayer
  ClientInput --> MinecraftControls
  MixinSet --> FrameExporter : triggers capture
  FrameExporter --> SharedMemory : writes frame data
```

Sources:
- `examples/minecraft-gta5-passthrough/mc/src/client/java/dev/rehan/passthrough/client/PassthroughClient.java:36-153`
- `examples/minecraft-gta5-passthrough/mc/src/client/java/dev/rehan/passthrough/client/HostLink.java:32-139`
- `examples/minecraft-gta5-passthrough/mc/src/client/java/dev/rehan/passthrough/client/HostState.java:1-73`
- `examples/minecraft-gta5-passthrough/mc/src/client/java/dev/rehan/passthrough/client/FrameExporter.java:1-269`
- `examples/minecraft-gta5-passthrough/mc/src/client/java/dev/rehan/passthrough/client/SharedMemory.java:1-52`
- `examples/minecraft-gta5-passthrough/mc/src/client/java/dev/rehan/passthrough/client/PlayerSync.java:1-109`
- `examples/minecraft-gta5-passthrough/mc/src/client/java/dev/rehan/passthrough/client/ClientInput.java:1-87`

---

## Summary

The Minecraft Fabric Client Mod implements a rich, integrated system to enable seamless passthrough of a host game's rendering and player inputs into Minecraft, using:

- A WebSocket server for host communication (`HostLink`).
- A shared memory interface for asynchronous frame export (`FrameExporter`, `SharedMemory`).
- Pose and player synchronization (`HostState`, `PlayerSync`).
- Input injection from host commands (`ClientInput`).
- Mixin-driven hooks into Minecraft internals to override rendering, camera, skins, fog and entity behavior.
- A dedicated Fabric build configured via Gradle for Java 25 with Fabric Loom and WebSocket dependencies.

Together, these components form a robust bridge for real-time interoperability between Minecraft and an external game host (like GTA V), enabling composite visual experiences and multiplayer-like synchronization.

Sources:
- `knowledge/games/gta-v/minecraft-passthrough.md:22-26`
- `examples/minecraft-gta5-passthrough/README.md:25-57`
- `examples/minecraft-gta5-passthrough/mc/build.gradle:1-47`

---

