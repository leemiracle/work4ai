<!-- source: DeepWiki mcp.deepwiki.com · repo sp00nznet/xboxrecomp · page 5 Graphics: D3D8 to D3D11 Translation · fetched 2026-11-16 -->

# Graphics: D3D8 to D3D11 Translation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/technical/d3d-translation.md](docs/technical/d3d-translation.md)
- [src/d3d/README.md](src/d3d/README.md)
- [src/d3d/d3d8_device.c](src/d3d/d3d8_device.c)
- [src/d3d/d3d8_internal.h](src/d3d/d3d8_internal.h)

</details>



The `xbox_d3d8` library implements a compatibility layer that translates the Xbox's modified Direct3D 8 API into modern Direct3D 11 calls. Because the recompiled game code interacts with the GPU via COM vtable pointers, this library intercepts those calls, maintains a shadow of the Xbox GPU state, and flushes that state to D3D11 during draw calls [docs/technical/d3d-translation.md:5-16]().

## Architecture Overview

The translation layer sits between the recompiled game code and the host D3D11 runtime. It handles the mapping of Xbox-specific hardware features (like NV2A register combiners and swizzled textures) to HLSL shaders and DXGI resource formats.

### System to Code Entity Mapping

The following diagram illustrates how the D3D8 COM interfaces used by the game are mapped to internal D3D11-backed structures.

**D3D8 to D3D11 Bridge**
```mermaid
graph TD
    subgraph "Game Logic Space"
        A["IDirect3DDevice8 vtable call"]
        B["IDirect3DVertexBuffer8 pointer"]
    end

    subgraph "xbox_d3d8 Translation Layer"
        C["g_device_vtbl (IDirect3DDevice8Vtbl)"]
        D["D3D8VertexBuffer (Internal Struct)"]
        E["D3D8DeviceState (Global State)"]
    end

    subgraph "D3D11 Host Space"
        F["ID3D11DeviceContext"]
        G["ID3D11Buffer"]
    end

    A -->|"Intercepted by"| C
    B -->|"Cast to"| D
    C -->|"Updates"| E
    D -->|"Wraps"| G
    E -->|"Dispatches to"| F
```
Sources: [src/d3d/d3d8_device.c:33-68](), [src/d3d/d3d8_internal.h:56-66](), [docs/technical/d3d-translation.md:11-28]()

## COM Vtable Interception

Xbox D3D8 uses COM interfaces where game code calls methods through vtable offsets (e.g., `call [ecx + 0x40]`). The library provides a static `g_device_vtbl` containing over 100 function pointers that match the IDirect3DDevice8 layout [docs/technical/d3d-translation.md:30-69]().

| D3D8 Method | Translation Action |
| :--- | :--- |
| `SetRenderState` | Updates `g_device_state.render_states` and marks state as dirty [src/d3d/d3d8_device.c:51]() |
| `SetTexture` | Binds resource to `g_cur_textures` array [src/d3d/d3d8_device.c:80]() |
| `DrawPrimitive` | Triggers a state flush and issues `ID3D11DeviceContext::Draw` [src/d3d/README.md:54-60]() |
| `Present` | Calls `IDXGISwapChain::Present` and pumps Win32 messages [src/d3d/d3d8_device.c:89-102]() |

Sources: [src/d3d/d3d8_device.c:89-102](), [docs/technical/d3d-translation.md:56-69]()

## Resource and State Management

The library maintains a parallel state: the **D3D8 state** (what the game thinks is set) and the **D3D11 state** (the actual GPU state).

### State Lifecycle
1. **State Update**: When the game calls `SetRenderState`, the value is stored in `D3D8DeviceState` [src/d3d/d3d8_device.c:51]().
2. **Dirty Tracking**: Resources like `D3D8VertexBuffer` use a `dirty` flag set during `Unlock` [src/d3d/d3d8_internal.h:65]().
3. **Draw Call Flush**: On a draw command, `d3d8_states_apply()` converts D3D8 render states into cached D3D11 state objects (Blend, Rasterizer, DepthStencil) [src/d3d/d3d8_internal.h:150-154]().

**Draw Call Execution Flow**
```mermaid
sequenceDiagram
    participant Game as Recompiled Game
    participant D3D8 as xbox_d3d8 (d3d8_device.c)
    participant State as d3d8_states.c
    participant D3D11 as D3D11 Runtime

    Game->>D3D8: SetRenderState(D3DRS_ZENABLE, TRUE)
    D3D8->>D3D8: Update render_states[D3DRS_ZENABLE]
    Game->>D3D8: DrawPrimitive(D3DPT_TRIANGLELIST, ...)
    D3D8->>State: d3d8_states_apply()
    State->>D3D11: PSSetSamplers()
    State->>D3D11: OMSetDepthStencilState()
    D3D8->>D3D11: Draw()
```
Sources: [src/d3d/d3d8_device.c:50-68](), [src/d3d/d3d8_internal.h:145-155](), [src/d3d/README.md:41-60]()

## Sub-Subsystems

The translation process is divided into several specialized components:

*   **[D3D8 Device and Draw Pipeline](#5.1)**: Manages the `D3D8DeviceState` structure, viewport, transforms, and the lifecycle of a frame present.
*   **[Vertex Shader Translation (NV2A Microcode to HLSL)](#5.2)**: Converts NV2A microcode (v0-v15, R0-R11) into HLSL. Handles the mapping of vertex constants (c0-c191) to D3D11 constant buffers.
*   **[Register Combiners and Fixed-Function Shaders](#5.3)**: Emulates the Xbox's unique 8-stage RGB/Alpha register combiners using generated HLSL pixel shaders.
*   **[Resource Management and Texture Swizzling](#5.4)**: Wraps D3D11 buffers and textures. Implements the Morton-order (Z-order) swizzle/unswizzle logic required for Xbox texture formats.
*   **[D3D8LTCG and Push Buffer Replay](#5.5)**: Handles Link-Time Code Generation (LTCG) variants of the D3D8 library and provides a replay system for games that write directly to the GPU push buffer.

Sources: [src/d3d/d3d8_internal.h:56-155](), [src/d3d/README.md:62-185]()

---

