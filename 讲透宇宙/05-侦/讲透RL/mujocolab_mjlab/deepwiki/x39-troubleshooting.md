<!-- source: DeepWiki mcp.deepwiki.com · repo mujocolab/mjlab · extra page Troubleshooting · fetched 2026-12-07 -->

# Troubleshooting

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/_templates/versioning.html](docs/_templates/versioning.html)
- [docs/conf.py](docs/conf.py)
- [docs/source/_static/css/custom.css](docs/source/_static/css/custom.css)
- [docs/source/debugging/nan_guard.rst](docs/source/debugging/nan_guard.rst)
- [docs/source/faq.rst](docs/source/faq.rst)
- [src/mjlab/envs/mdp/terminations.py](src/mjlab/envs/mdp/terminations.py)
- [src/mjlab/scripts/nan_viz.py](src/mjlab/scripts/nan_viz.py)
- [src/mjlab/sim/sim.py](src/mjlab/sim/sim.py)
- [src/mjlab/utils/nan_guard.py](src/mjlab/utils/nan_guard.py)
- [tests/fixtures/tendon_finger.xml](tests/fixtures/tendon_finger.xml)
- [tests/test_builtin_sensor.py](tests/test_builtin_sensor.py)
- [tests/test_nan_guard.py](tests/test_nan_guard.py)
- [tests/test_sim.py](tests/test_sim.py)

</details>



This page documents common issues encountered when using mjlab and their solutions. It covers runtime errors, configuration problems, performance issues, and environment setup challenges.

---

## NaN and Inf Value Handling

Numerical instability is common in high-speed physics simulations. mjlab provides tools to detect, debug, and recover from these events.

### NaN Guard System

The `Simulation` class includes a `NanGuard` that monitors the physics state (qpos, qvel, qacc) and provides detailed diagnostics when numerical issues occur.

**Configuration:**
[src/mjlab/sim/sim.py:177]() configures NaN detection via `NanGuardCfg` within `SimulationCfg`. The guard is initialized in [src/mjlab/sim/sim.py:217]() and monitors physics during the `step()` call [src/mjlab/sim/sim.py:326]().

**NaN Guard Logic:**
The `NanGuard` class [src/mjlab/utils/nan_guard.py:26-32]() maintains a rolling buffer of simulation states. When `detect_nans` [src/mjlab/utils/nan_guard.py:90-114]() returns true, the buffer is dumped to disk as an `.npz` file alongside the model as an `.mjb` file [src/mjlab/utils/nan_guard.py:135-186]().

**Using the NaN Visualization Tool:**
When NaN is detected, use the `viz-nan` script to replay the states leading up to the failure:
```bash
uv run viz-nan /tmp/mjlab/nan_dumps/nan_dump_TIMESTAMP.npz
```
This launches a `NanDumpViewer` [src/mjlab/scripts/nan_viz.py:24]() which uses `ViserMujocoScene` [src/mjlab/scripts/nan_viz.py:61]() with a slider to scrub through the captured history [src/mjlab/scripts/nan_viz.py:68-75]().

### Training Stability: NaN Termination

If NaNs are infrequent but disrupt training, you can add a termination term to reset only the affected environments.

[docs/source/faq.rst:110-124]() suggests adding `nan_detection` to your `TerminationManager`:
```python
from mjlab.envs.mdp import terminations as mdp_term
from mjlab.managers.termination_manager import TerminationTermCfg

# In your ManagerBasedRlEnvCfg subclass:
terminations = {
    "nan_term": TerminationTermCfg(func=mdp_term.nan_detection),
}
```
The implementation in [src/mjlab/envs/mdp/terminations.py:47-49]() calls `NanGuard.detect_nans(env.sim.data)`.

**Sources:** [src/mjlab/sim/sim.py:177-326](), [src/mjlab/utils/nan_guard.py:26-186](), [src/mjlab/scripts/nan_viz.py:24-75](), [docs/source/faq.rst:94-154](), [src/mjlab/envs/mdp/terminations.py:47-49]()

---

## CUDA Graph and Memory Management

CUDA graphs capture GPU kernel sequences for fast replay. If simulation arrays are replaced (e.g., during randomization), graphs must be recreated.

### Garbage Collection and Capture
During CUDA graph capture, mjlab temporarily disables the Python garbage collector [src/mjlab/sim/sim.py:38-51](). This prevents the destruction of stale Warp Graph objects during `wp.ScopedCapture`, which could otherwise record destructors into the new graph and cause corruption [src/mjlab/sim/sim.py:41-43]().

### Graph Invalidation Workflow

```mermaid
graph TB
    subgraph "SimulationSetup"
        A["Simulation.create_graph()"]
        B["CapturedPointersToWpData"]
    end
    
    subgraph "DomainRandomization"
        C["randomize_field()"]
        D["Simulation.expand_model_fields()"]
        E["NewGpuArraysAllocated"]
        F["OldPointersInGraphInvalidated"]
    end
    
    subgraph "Recovery"
        G["Simulation.create_graph()CalledAgain"]
    end
    
    A --> B
    B --> C
    C --> D
    D --> E
    E --> F
    F --> G
```

**Implementation Details:**
[src/mjlab/sim/sim.py:230-244]() handles graph recreation when model fields are expanded. The system detects if the CUDA driver supports conditional execution (requires 12.4+) [src/mjlab/sim/sim.py:34]().

**Sources:** [src/mjlab/sim/sim.py:34-244]()

---

## Contact Sensor Issues

### Missing Collisions with Decimation
When `decimation > 1`, physics substeps occur between policy steps. A brief contact might start and end within these substeps, making it invisible to the policy at the next observation step [docs/source/faq.rst:173-179]().

**Solution:**
Set `history_length` on the `ContactSensorCfg` to match your `decimation` [docs/source/faq.rst:182-194](). This stores the state of the last $N$ substeps.

```python
ContactSensorCfg(
    name="collision",
    history_length=4, # if decimation=4
    fields=("found", "force"),
)
```
In your reward function, inspect the history: `sensor.data.force_history` [docs/source/faq.rst:197]().

**Sources:** [docs/source/faq.rst:173-200]()

---

## Platform and Dependency Issues

### Platform Support
*   **Linux (Primary):** Full GPU acceleration via MuJoCo Warp and CUDA [docs/source/faq.rst:22]().
*   **macOS:** Supported but limited to **CPU-only** execution. Training is not recommended [docs/source/faq.rst:16-19]().
*   **Windows/WSL:** Preliminary support; workflows may be less stable [docs/source/faq.rst:27-31]().

### CPU-Only Execution on GPU Machines
Passing `device="cpu"` does not prevent Warp from initializing a CUDA context on all visible devices [docs/source/faq.rst:48-52](). To keep the process entirely off the GPU, use:
```bash
CUDA_VISIBLE_DEVICES="" uv run train.py ...
```

**Sources:** [docs/source/faq.rst:10-65]()

---

## Performance Optimization

### Simulation Speed
mjlab performance is generally on par with or faster than Isaac Lab [docs/source/faq.rst:72-73]().

**Optimization Checklist:**
1.  **Use Multi-GPU:** Run training with `torchrunx` and `--gpu-ids all` [docs/source/faq.rst:84-88]().
2.  **Solver Choice:** Newton solver is the default; however, for complex contact, `cg` or `pgs` can be configured via `MujocoCfg` [src/mjlab/sim/sim.py:111]().
3.  **CUDA 12.4+:** Required for conditional execution support in CUDA graphs [src/mjlab/sim/sim.py:34]().

### Code Entity Association

```mermaid
graph LR
    subgraph "SystemPerformance"
        A["mjlab.sim.Simulation"] -- "Capture" --> B["CudaGraph"]
        C["mjlab.sim.SimulationCfg"] -- "Configure" --> A
        D["mjlab.sim.MujocoCfg"] -- "Timestep/Integrator" --> C
    end

    subgraph "CLITools"
        E["uvRunTrain"]
        F["uvRunPlay"]
        G["uvRunExportScene"]
    end

    subgraph "Debugging"
        H["mjlab.utils.nan_guard.NanGuard"]
        I["mjlab.scripts.nan_viz.NanDumpViewer"]
    end

    E -.-> A
    G -.-> A
    A --- H
    H -.-> I
```

**Sources:** [docs/source/faq.rst:72-88](), [src/mjlab/sim/sim.py:111-217](), [src/mjlab/utils/nan_guard.py:26](), [src/mjlab/scripts/nan_viz.py:24]()

---

