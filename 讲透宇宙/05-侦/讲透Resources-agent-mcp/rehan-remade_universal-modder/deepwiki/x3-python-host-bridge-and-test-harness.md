<!-- source: DeepWiki mcp.deepwiki.com · repo rehan-remade/universal-modder · extra page Python Host Bridge and Test Harness · fetched 2026-11-16 -->

# Python Host Bridge and Test Harness

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/minecraft-gta5-passthrough/README.md](examples/minecraft-gta5-passthrough/README.md)
- [examples/minecraft-gta5-passthrough/gta/install.sh](examples/minecraft-gta5-passthrough/gta/install.sh)
- [knowledge/games/gta-v/minecraft-passthrough.md](knowledge/games/gta-v/minecraft-passthrough.md)
- [knowledge/techniques/installers-load-order-and-loaded-code-checks.md](knowledge/techniques/installers-load-order-and-loaded-code-checks.md)

</details>



This page covers the Python-based host bridge and test harness components within the Minecraft × GTA V Passthrough example mod from the universal-modder repository (`examples/minecraft-gta5-passthrough/host/`). These components provide an orchestration layer and testing infrastructure facilitating communication between the host game (GTA V) and the Minecraft Fabric client mod through a WebSocket server. The harness scripts exercise mod commands, simulate host rendering and camera control, and verify integration correctness using synthetic and real interactions.

The key host scripts are:
- `cmd.py`: Command-line client that sends arbitrary server commands to the passthrough mod over WebSocket.
- `mcframe.py`: Handles reading and decoding frame data published by the Minecraft client into shared memory.
- `fakehost.py`: Synthetic host simulator which drives the Minecraft camera, generates a host scene, and composites frames to aid visual debugging.
- `place_test.py` and `tnt_test.py`: Integration test scripts validating scripted interactions like placing TNT blocks and triggering explosions.

Sources: `examples/minecraft-gta5-passthrough/README.md:70-70`(), `knowledge/games/gta-v/minecraft-passthrough.md:110-110`()

---

## 1. Command Client: `cmd.py`

The `cmd.py` script implements a minimal asynchronous WebSocket client to send textual commands to the passthrough mod server running locally on port `25599`.

### Core functionality

- Connects to the WebSocket server at `ws://127.0.0.1:25599`.
- Listens for an initial greeting message from the server.
- Iterates through input command-line arguments and sends each as a JSON message formatted for the mod.

### Async implementation snippet

```python
async def main(cmds):
    async with websockets.connect("ws://127.0.0.1:25599") as ws:
        await ws.recv()  # initial greeting
        for c in cmds:
            await ws.send(json.dumps({"t": "cmd", "c": c}))
        await asyncio.sleep(0.5)

asyncio.run(main(sys.argv[1:]))
```

This tool injects arbitrary server commands from the shell interactively or in test scripts.

Sources: `examples/minecraft-gta5-passthrough/host/cmd.py:1-13`()

---

## 2. Frame Handler: `mcframe.py`

The `mcframe.py` module encapsulates reading Minecraft frame data published to shared memory by the Fabric client mod. This data is crucial for real-time compositing and occlusion with the host renderer.

### Shared Memory Layout and Access

- The shared memory segment named `"Local\\MCPassthroughFrame"` is mapped using `mmap` (Windows only).
- The memory contains a header describing frame slots and metadata, followed by multiple frame slots arranged sequentially.
- Each frame slot encodes frame indices, camera parameters, and raw pixel buffers for:
  - World rendered scene in premultiplied RGBA8.
  - Depth buffer in float32.
  - Overlay render in premultiplied RGBA8.

### `Frame` Dataclass and `MCFrames` Reader

- `Frame`: Represents a decoded frame containing slot metadata, resolution (`width`, `height`), camera parameters, and numpy arrays for `world_rgba`, `world_depth`, and `overlay_rgba`. Includes computed view-space depth conversion (`world_depth_m`).
- `MCFrames`: Manages shared memory attachment, validates magic headers, and implements `latest()` with double-read validation to avoid partial frame reads.

Sources: `examples/minecraft-gta5-passthrough/host/mcframe.py:1-105`()

---

## 3. Synthetic Host Simulator: `fakehost.py`

`fakehost.py` simulates the GTA V host environment to test Minecraft passthrough frame alignment and occlusion before real host integration exists.

### Responsibilities and Implementation

- **Camera & Basis**: `basis(yaw, pitch)` and `look_at(eye, target)` compute unit vectors and orientation angles for the synthetic camera.
- **Host Scene Rendering**: `host_render()` performs CPU raymarching for a checkerboard flat ground plane and obstacles.
- **Compositing**: `composite()` merges Minecraft world and overlay buffers over synthetic host pixels using depth-testing and premultiplied alpha.
- **Loop**: Connects via WebSocket, transmits camera transforms at 30-60 Hz, consumes shared memory via `MCFrames`, and saves debug outputs.

### Diagram: Fakehost Architecture

```mermaid
flowchartிறேன்
  title "Fakehost Simulation Flow"
  subgraph Code_Entities ["Python Host Scripts"]
    A["fakehost.py"] -->|Connects via WebSocket| B["ws://127.0.0.1:25599"]
    A -->|Reads shared memory| C["mcframe.py::MCFrames"]
    C -->|Maps "Local\\MCPassthroughFrame"| D["Shared Memory Segment"]
    A -->|Raymarches host scene| E["host_render()"]
    A -->|Blends buffers| F["composite()"]
  end
```

Sources: `examples/minecraft-gta5-passthrough/host/fakehost.py:1-152`(), `examples/minecraft-gta5-passthrough/host/mcframe.py:1-105`()

---

## 4. Integration Test Harnesses: `place_test.py` and `tnt_test.py`

These scripts are automated asynchronous WebSocket clients testing scripted gameplay interactions by simulating user inputs and asserting responses from the passthrough mod.

### `place_test.py` and `tnt_test.py` Workflow

- Connect to `ws://127.0.0.1:25599` and handle server greetings.
- Continuously stream camera updates and ground boundary regions.
- Simulate item usage (such as placing or igniting TNT) and listen for broadcasted explosion and world events.

### Diagram: Test Harness Interaction Loop

```mermaid
flowchart TD
  title "Test Harness Event Loop"
  subgraph Test_Scripts ["Test Code Entities"]
    P["place_test.py / tnt_test.py"] -->|WebSocket Protocol| S["Passthrough Mod Server"]
    S -->|Triggers Gameplay Actions| MC["Minecraft Client Mod"]
    S -->|Broadcasts Events| P
    P -->|Streams Camera Updates| S
  end
```

Sources: `examples/minecraft-gta5-passthrough/host/place_test.py:1-51`(), `examples/minecraft-gta5-passthrough/host/tnt_test.py:1-25`()

---

## 5. Overall Data Flow and Integration

This section bridges the high-level host bridge components to their corresponding code entities across the Python harness framework.

### Diagram: System-to-Code Entity Mapping

```mermaid
flowchart TB
  title "Natural Language to Code Entity Mapping"
  subgraph Natural_Language_Space ["System Components"]
    NL1["Command Control Client"]
    NL2["Live Frame Reader"]
    NL3["Synthetic Host Simulator"]
    NL4["Integration Test Suites"]
  end

  subgraph Code_Entity_Space ["Code Implementation"]
    CE1["cmd.py::main()"]
    CE2["mcframe.py::MCFrames & Frame"]
    CE3["fakehost.py::host_render() & composite()"]
    CE4["place_test.py & tnt_test.py"]
  end

  NL1 ==> CE1
  NL2 ==> CE2
  NL3 ==> CE3
  NL4 ==> CE4

  CE1 -.->|WebSocket| WS["Passthrough Mod Server"]
  CE2 -.->|mmap| SM["Local\\MCPassthroughFrame"]
  CE3 -.->|WebSocket & mmap| WS
  CE4 -.->|WebSocket| WS
```

Sources: `examples/minecraft-gta5-passthrough/host/cmd.py:1-13`(), `examples/minecraft-gta5-passthrough/host/mcframe.py:1-105`(), `examples/minecraft-gta5-passthrough/host/fakehost.py:1-152`(), `examples/minecraft-gta5-passthrough/host/place_test.py:1-51`(), `examples/minecraft-gta5-passthrough/host/tnt_test.py:1-25`()

---

## Summary

The Python host bridge and test harness provide a robust development toolchain:
- `cmd.py`: WebSocket command injection.
- `mcframe.py`: Frame decoding from shared memory (`Local\\MCPassthroughFrame`).
- `fakehost.py`: Synthetic host environment simulation.
- `place_test.py` and `tnt_test.py`: Automated gameplay verification scripts.

Sources: `examples/minecraft-gta5-passthrough/README.md:70-70`(), `knowledge/games/gta-v/minecraft-passthrough.md:110-112`()

---

