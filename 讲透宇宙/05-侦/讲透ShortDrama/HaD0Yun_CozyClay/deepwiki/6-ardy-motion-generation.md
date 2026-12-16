<!-- source: DeepWiki mcp.deepwiki.com · repo HaD0Yun/CozyClay · page 6 ARDY Motion Generation · fetched 2026-11-12 -->

# ARDY Motion Generation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- src/ardy/client.js
- src/ardy/waypoints.js
- src/poses.js
- test/ardy/verify-browser-motion.mjs
- test/ardy/verify-sequence-bridge.mjs
- tools/ardy/BRIDGE.md
- tools/ardy/bridge.mjs
- tools/ardy/run-on-box.sh
- tools/ardy/run-sequence-on-box.sh

</details>



ARDY Motion Generation is the subsystem responsible for producing high-fidelity character animations from natural language prompts, 2D root waypoints, and sparse pose constraints. The pipeline bridges the CozyClay React SPA with a heavy-duty Python-based motion generation backend (based on the ARDY architecture).

The system supports three primary generation modes:
1.  **Free Generation**: Producing motion from a text prompt alone.
2.  **Constrained Generation**: Pinning specific full-body poses at specific frames or guiding the character along a 2D ground path (waypoints).
3.  **Sequence Generation**: Chaining multiple prompts autoregressively to create long-form continuous motion [tools/ardy/bridge.mjs:140-152]().

### System Architecture Overview

The architecture consists of a browser-side client, a Node.js "bridge" sidecar, and a Python execution layer. This separation allows the frontend to remain a static SPA while delegating heavy GPU/CPU workloads to a local or remote worker.

```mermaid
graph TD
    subgraph "Browser (Natural Language & UI Space)"
        UI["Timeline / Pose Studio"]
        Client["src/ardy/client.js"]
    end

    subgraph "Node.js (Code Entity / Orchestration Space)"
        Bridge["tools/ardy/bridge.mjs"]
        Runner["tools/ardy/runners/index.mjs"]
        Proc["tools/ardy/runners/proc.mjs"]
    end

    subgraph "Python / Remote (Motion Engine Space)"
        Worker["cclay_worker.py"]
        GenScript["cclay_constrained_generate.py"]
        SeqScript["cclay_sequence_generate.py"]
        Llama["Llama 3 Text Encoder"]
    end

    UI -- "Prompt / Waypoints" --> Client
    Client -- "HTTP POST /ardy/generate" --> Bridge
    Bridge -- "spawn()" --> Runner
    Runner -- "SSH / Local Process" --> Worker
    Worker -- "Tensor Rollout" --> SeqScript
    SeqScript -- ".npz Motion" --> Bridge
    Bridge -- "Streaming NDJSON" --> Client
```
**Sources:** [tools/ardy/BRIDGE.md:3-13](), [tools/ardy/bridge.mjs:74-78](), [src/ardy/client.js:85-91]()

---

## Subsystems

### 6.1 ARDY Bridge and HTTP API
The `bridge.mjs` sidecar is a dependency-free Node.js process that acts as a proxy between the browser and the motion generation scripts. It handles security (allowlisting motion IDs), process supervision (killing orphaned SSH sessions), and backend selection. It supports a **Local Mode** (running via a persistent `cclay_worker.py`) and a **Remote Mode** (running via SSH on a GPU-enabled box).

For details, see [ARDY Bridge and HTTP API](#6.1).

**Sources:** [tools/ardy/BRIDGE.md:1-13](), [tools/ardy/bridge.mjs:18-34]()

### 6.2 Waypoints and Root Path Guidance
The `waypoints.js` module handles the transformation of 2D user-authored paths into ARDY-compatible constraints. It uses a **C1 Cubic Hermite Spline** to densify sparse waypoints, ensuring that the character's gait remains natural while adhering to the authored path. It also enforces physical limits such as `WAYPOINT_SPEED_MAX_MPS` to prevent "ice-skating" artifacts.

For details, see [Waypoints and Root Path Guidance](#6.2).

**Sources:** [src/ardy/waypoints.js:42-106](), [tools/ardy/bridge.mjs:60-67]()

### 6.3 Python Generation Scripts
The core motion generation logic resides in specialized Python scripts. These scripts interface with the ARDY model weights and the Llama 3 text encoder. 
*   `cclay_constrained_generate.py`: Handles single-block pose and path constraints.
*   `cclay_sequence_generate.py`: Manages multi-prompt autoregressive rollouts, maintaining continuity between segments.
*   `cclay_motion_edit.py`: Allows for "surgical" edits to existing motions using sparse IK constraints.

For details, see [Python Generation Scripts](#6.3).

**Sources:** [test/ardy/verify-sequence-bridge.mjs:54-83](), [test/ardy/verify-sequence-bridge.mjs:111-121](), [tools/ardy/BRIDGE.md:81-86]()

---

## Data Flow: Pose to Motion

The following diagram illustrates how a user's intent (Natural Language + Poses) is transformed into the final `.npz` motion format used for playback.

```mermaid
sequenceDiagram
    participant UI as React UI
    participant WP as waypoints.js
    participant BR as bridge.mjs
    participant PY as cclay_sequence_generate.py
    participant NPZ as npz.mjs

    UI->>WP: densifyArdyWaypoints(sparseKeys)
    WP-->>UI: Dense Position/Heading Pins
    UI->>BR: POST /ardy/generate (JSON)
    BR->>NPZ: motionArraysToNpzMembers()
    BR->>PY: --root-2d pins --segment prompts
    PY->>PY: Root2DConstraintSet + Text Encoding
    PY-->>BR: out.npz
    BR-->>UI: Stream "done" event with run-id
```
**Sources:** [src/ardy/waypoints.js:108-118](), [tools/ardy/bridge.mjs:138-152](), [test/ardy/verify-sequence-bridge.mjs:79-83]()

### Key Constraints and Limits
The system enforces strict boundaries to ensure the motion model remains within its trained distribution:

| Constraint | Value | Description |
| :--- | :--- | :--- |
| `WAYPOINTS_MAX` | 32 | Maximum sparse authored root keys [tools/ardy/bridge.mjs:63](). |
| `WAYPOINT_CLIP_MAX_S` | 10s | Maximum duration for a single constrained segment [tools/ardy/bridge.mjs:64](). |
| `FPS` | 20 | The ARDY Core model's native sampling rate [tools/ardy/bridge.mjs:60](). |
| `ROOT_2D_RANGE_M` | 20m | The spatial boundary for root movement [tools/ardy/bridge.mjs:61](). |

**Sources:** [tools/ardy/bridge.mjs:60-67]()

---

