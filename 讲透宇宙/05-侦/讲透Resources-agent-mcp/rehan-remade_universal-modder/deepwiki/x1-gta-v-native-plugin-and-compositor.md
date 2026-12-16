<!-- source: DeepWiki mcp.deepwiki.com · repo rehan-remade/universal-modder · extra page GTA V Native Plugin and Compositor · fetched 2026-11-16 -->

# GTA V Native Plugin and Compositor

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/minecraft-gta5-passthrough/README.md](examples/minecraft-gta5-passthrough/README.md)
- [examples/minecraft-gta5-passthrough/gta/build.bat](examples/minecraft-gta5-passthrough/gta/build.bat)
- [examples/minecraft-gta5-passthrough/gta/install.sh](examples/minecraft-gta5-passthrough/gta/install.sh)
- [examples/minecraft-gta5-passthrough/gta/tests/build_fakegta.bat](examples/minecraft-gta5-passthrough/gta/tests/build_fakegta.bat)
- [knowledge/games/gta-v/minecraft-passthrough.md](knowledge/games/gta-v/minecraft-passthrough.md)
- [knowledge/techniques/installers-load-order-and-loaded-code-checks.md](knowledge/techniques/installers-load-order-and-loaded-code-checks.md)

</details>



This section (6.3.2) covers the GTA V side of the Minecraft × GTA V Passthrough mashup mod, which implements a native C++ ScriptHookV plugin (`script.cpp`, `natives.h`), a WebSocket client layer (`ws.cpp`, `ws.h`), a frame compositor feeding Minecraft frames into GTA's rendering pipeline via ReShade (`compositor.cpp`), the `MCPassthrough.fx` shader, build scripts, and fake GTA testing harnesses.

---

## Purpose and Scope

The GTA V native plugin and compositor form the core in-game bridge that:
- Hooks into GTA V's rendering and gameplay loops using ScriptHookV via `script.cpp` and `natives.h` [examples/minecraft-gta5-passthrough/README.md:39-41]().
- Opens a WebSocket connection to the Minecraft Fabric client mod on `127.0.0.1:25599`, exchanging camera, input, and state messages (`ws.cpp` and `ws.h`) [examples/minecraft-gta5-passthrough/README.md:30-31]().
- Shares Minecraft's rendered frames via named shared memory (`Local\MCPassthroughFrame`) for compositing into GTA's frame using ReShade shaders (`compositor.cpp` and `MCPassthrough.fx`) [examples/minecraft-gta5-passthrough/README.md:32-33]().
- Provides build and installation scripts (`build.bat`, `fetch_deps.sh`, `install.sh`) for setting up dependencies and producing the ASI plugin (`MCPassthrough.asi`) [examples/minecraft-gta5-passthrough/README.md:68]().
- Includes a fake GTA test executable (`fakegta.cpp`) for offline validation [examples/minecraft-gta5-passthrough/README.md:69]().

Sources:
- `examples/minecraft-gta5-passthrough/README.md:25-73`()
- `knowledge/games/gta-v/minecraft-passthrough.md:47-54`()

---

## C++ ScriptHookV Plugin (`script.cpp`, `natives.h`)

### Overview

The `script.cpp` implementation runs every game frame inside GTA V. It uses native GTA functions wrapped in `natives.h` to:
- Gather and forward the current GTA camera transform, pose, and clipping planes to Minecraft [examples/minecraft-gta5-passthrough/README.md:39-41]().
- Forward player input (mouse buttons, wheel, number keys) to the Minecraft client via the WebSocket while suppressing conflicting GTA actions [examples/minecraft-gta5-passthrough/README.md:55]().
- Probe GTA's ground collision around the player and send it as barrier blocks so Steve collides with the world [examples/minecraft-gta5-passthrough/README.md:42-43]().
- Convert Minecraft block edits into invisible GTA collision props [examples/minecraft-gta5-passthrough/README.md:43-44]().
- Translate Minecraft projectile hits, explosions, and mob interactions into GTA explosions, bullets, and police responses [examples/minecraft-gta5-passthrough/README.md:16-19]().

### GTA Native Wrappers (`natives.h`)

`natives.h` defines inline C++ wrappers over GTA V native functions invoked by hash codes, such as camera data getters, entity manipulators, HUD hiding routines (`HideHudAndRadarThisFrame`), and weapon asset request APIs.

Sources:
- `examples/minecraft-gta5-passthrough/README.md:39-55`()
- `knowledge/games/gta-v/minecraft-passthrough.md:56-94`()

---

## WebSocket Layer (`ws.cpp`, `ws.h`)

A dedicated minimal WebSocket client (`WsClient` class) manages the persistent connection with the Minecraft client running on `127.0.0.1` port 25599 [examples/minecraft-gta5-passthrough/README.md:30]().

### Main Features

- Background thread handles connection lifecycle and automatic reconnection if lost.
- Performs HTTP WebSocket handshake and framing using RFC6455.
- Provides a thread-safe message queue and `send()` interface using Windows Sockets (`winsock2`).

Sources:
- `examples/minecraft-gta5-passthrough/gta/src/ws.cpp`()
- `examples/minecraft-gta5-passthrough/gta/src/ws.h`()

---

## Compositor and Shared Memory (`compositor.cpp`, `compositor.h`)

This subsystem integrates Minecraft frames into GTA's rendering pipeline using ReShade add-ons and shared memory.

### Shared Memory Frame Interface

- Uses a named local memory mapping `Local\MCPassthroughFrame` [examples/minecraft-gta5-passthrough/README.md:32]().
- Exports world RGBA color, depth, and UI/hand overlays asynchronously from the Minecraft client.

### Compositor Implementation

- Registers as a ReShade add-on, managing GPU textures for world color, depth, and overlay layers.
- Uploads newest frame data from shared memory.
- Handles pose re-projection to align Minecraft's rendered frame with GTA's current camera orientation, hiding network latency.

Sources:
- `examples/minecraft-gta5-passthrough/gta/src/compositor.cpp`()
- `examples/minecraft-gta5-passthrough/gta/src/compositor.h`()

---

## ReShade Shader (`MCPassthrough.fx`)

The HLSL shader defines how Minecraft's rendered image layers composite onto GTA's scene [examples/minecraft-gta5-passthrough/README.md:48-52]().

### Features

- Evaluates `MCWORLD`, `MCDEPTH`, and `MCOVERLAY` textures [examples/minecraft-gta5-passthrough/README.md:30-34]().
- Compares Minecraft depth against GTA's depth buffer (reversed-Z) to ensure correct occlusion [knowledge/games/gta-v/minecraft-passthrough.md:52]().
- Applies edge softening, color grading, and relighting from blurred GTA light maps [examples/minecraft-gta5-passthrough/README.md:51-52]().

Sources:
- `examples/minecraft-gta5-passthrough/gta/shaders/MCPassthrough.fx`()
- `examples/minecraft-gta5-passthrough/README.md:48-52`()

---

## Build Scripts and Installation (`build.bat`, `fetch_deps.sh`, `install.sh`)

- **Dependency Fetching (`fetch_deps.sh`):** Downloads ScriptHookV SDK, ReShade v6.8.0 add-on headers, and common FX headers [examples/minecraft-gta5-passthrough/README.md:81-82]().
- **Building (`build.bat` / `build.sh`):** Uses MSVC x64 tools (`cl.exe`) to compile `script.cpp`, `compositor.cpp`, and `ws.cpp` into `MCPassthrough.asi` [examples/minecraft-gta5-passthrough/gta/build.bat:11-15]().
- **Installation (`install.sh`):** Copies ScriptHookV runtime files, `MCPassthrough.asi`, ReShade add-on (`ReShade64.asi`), presets, and shaders into the GTA V installation directory while configuring `args.txt` to disable BattlEye for story mode execution [examples/minecraft-gta5-passthrough/gta/install.sh:18-67]().

Sources:
- `examples/minecraft-gta5-passthrough/gta/build.bat:1-15`()
- `examples/minecraft-gta5-passthrough/gta/install.sh:1-67`()
- `examples/minecraft-gta5-passthrough/gta/fetch_deps.sh`()

---

## Testing with Fake GTA Executable (`fakegta.cpp`, `ws_test.cpp`, `build_fakegta.bat`)

`gta/tests/fakegta.cpp` provides a standalone D3D11 application compiling in the compositor and WebSocket client to simulate GTA's rendering environment without running the full game [knowledge/games/gta-v/minecraft-passthrough.md:109-110](). `build_fakegta.bat` builds `fakegta.exe` and `ws_test.exe` using MSVC [examples/minecraft-gta5-passthrough/gta/tests/build_fakegta.bat:2-10]().

Sources:
- `examples/minecraft-gta5-passthrough/gta/tests/build_fakegta.bat:1-10`()
- `knowledge/games/gta-v/minecraft-passthrough.md:109-110`()

---

## Data Flow and Component Interaction

```mermaid
flowchart TD
  subgraph GTAVPlugin ["GTA V Plugin (script.cpp)"]
    SHV[ScriptHookV Script]
    Natives[natives.h Wrappers]
    WSClient[WsClient ws.cpp]
    Compositor[compositor.cpp]
  end

  subgraph MinecraftClient ["Minecraft Client"]
    MCFabric[Fabric Mod HostLink]
  end

  subgraph ReShadePipeline ["ReShade Pipeline"]
    MCPShader[MCPassthrough.fx]
  end

  SHV -->|"Calls"| Natives
  SHV -->|"Exchanges JSON"| WSClient
  SHV -->|"Reads Local\\MCPassthroughFrame"| Compositor
  Compositor -->|"Uploads Textures MCWORLD, MCDEPTH, MCOVERLAY"| MCPShader
  MCPShader -->|"Depth Test & Composite"| ReShadePipeline
  WSClient -->|"WebSocket 127.0.0.1:25599"| MCFabric
```
**Figure 1:** Data flow bridging ScriptHookV plugin logic, WebSocket communication, shared memory compositor, and ReShade shader.

Sources:
- `examples/minecraft-gta5-passthrough/README.md:27-34`()
- `knowledge/games/gta-v/minecraft-passthrough.md:47-54`()

```mermaid
classDiagram
    class WsClient {
        +bool start(string host, int port)
        +void stop()
        +bool send(string text)
        +bool poll(string& message)
    }
    class ScriptHookPlugin {
        -WsClient g_ws
        -bool g_enabled
        +void OnMain()
    }
    class CompositorNamespace {
        +bool try_register(void* module)
        +void set_active(bool active)
        +void set_host_planes(float near, float far)
        +void set_host_pose(float yaw, float pitch, float roll, float fov, float x, float y, float z)
        +void upload(void* runtime)
    }
    class MCPassthroughShader {
        <<shader>>
        +texture MCWorldTex
        +texture MCDepthTex
        +texture MCOverlayTex
        +float3 McPlanes
        +bool McActive
    }
    
    ScriptHookPlugin --> WsClient : "controls"
    ScriptHookPlugin --> CompositorNamespace : "updates per frame"
    CompositorNamespace --> MCPassthroughShader : "binds textures"
```
**Figure 2:** Core C++ and shader entities in the GTA V passthrough plugin subsystem.

Sources:
- `examples/minecraft-gta5-passthrough/gta/src/ws.h`()
- `examples/minecraft-gta5-passthrough/gta/src/compositor.h`()
- `examples/minecraft-gta5-passthrough/gta/shaders/MCPassthrough.fx`()

---

