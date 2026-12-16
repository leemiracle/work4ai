<!-- source: DeepWiki mcp.deepwiki.com · repo Niko1221/Strata · page 3 Terminal CLI and Control Plane · fetched 2026-11-19 -->

# Terminal CLI and Control Plane

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [strata_cli/cli.py](strata_cli/cli.py)
- [strata_cli/launch/access.py](strata_cli/launch/access.py)
- [strata_cli/launch/app.py](strata_cli/launch/app.py)
- [strata_cli/launch/cmd.py](strata_cli/launch/cmd.py)
- [strata_cli/launch/params.py](strata_cli/launch/params.py)
- [strata_control/doctor.py](strata_control/doctor.py)
- [strata_control/dsv41_flags.py](strata_control/dsv41_flags.py)
- [strata_control/dsv41_parallel.py](strata_control/dsv41_parallel.py)
- [strata_control/gpu_fit.py](strata_control/gpu_fit.py)
- [strata_control/gpu_roles.py](strata_control/gpu_roles.py)
- [strata_control/tuning.py](strata_control/tuning.py)
- [tests/terminal/test_backend_choice.py](tests/terminal/test_backend_choice.py)
- [tests/terminal/test_issues_022.py](tests/terminal/test_issues_022.py)
- [tests/terminal/test_launch_dsv41_parallel.py](tests/terminal/test_launch_dsv41_parallel.py)
- [tests/terminal/test_packaged_setup_028.py](tests/terminal/test_packaged_setup_028.py)
- [tests/terminal/test_strix_q4_note.py](tests/terminal/test_strix_q4_note.py)

</details>



The terminal interface and control plane comprise two primary packages: `strata_cli/`, which implements the `strata` command-line interface [strata_cli/cli.py:40-111](), interactive Textual TUI workflows [strata_cli/launch/app.py:1-35](), and real-time monitoring views; and `strata_control/`, which provides underlying execution management, hardware discovery, drafting capability detection, auto-tuning routines, and update verification. Together, they bridge user intent from command-line flags or guided screens into background service orchestration, process supervision, and safe model execution.

For detailed breakdowns of specific subsystems, refer to the child pages:
- [strata launch: Runner, TUI and Presets](#3.1)
- [Runtime, Discovery and Monitoring Commands](#3.2)
- [Auto-Tuning and Calibration](#3.3)
- [Updates, Feeds and Release Packaging](#3.4)
- [Drafting Selection and Fetch](#3.5)

---

## Launch Pipeline, Interactive TUI, and Configuration State

The `strata launch` command orchestrates model deployment through a six-stage execution pipeline managed by `Runner` (`strata_cli/launch/runner.py`), handling engine acquisition, model path resolution, run-configuration generation, auto-tuning application, background process startup, and client access exposure [strata_cli/launch/runner.py:1-12]. When executed without arguments, it instantiates a Textual-based asynchronous TUI application (`strata_cli/launch/app.py`) that steps users through model variants, memory constraints, context sizes, and access policies.

The catalog subsystem (`strata_cli/launch/catalog.py`) evaluates local hardware capabilities against model profiles to output fit verdicts (`fits`, `spills`, or `tight`), while the settings framework (`strata_cli/launch/settings.py`) validates user choices and persists them into shared preset stores (`strata_cli/launch/store.py`).

Diagram: Launch Pipeline Architecture
```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Interactive Guided Setup"] --> B["Select Quant Tier & Context"]
        B --> C["Fit Verdict Evaluation"]
        C --> D["Start Background Server"]
    end

    subgraph "Code Entity Space"
        E["strata_cli/launch/app.py:App"] --> F["strata_cli/launch/screens.py:Base"]
        F --> G["strata_cli/launch/catalog.py:Catalog"]
        G --> H["strata_cli/launch/runner.py:Runner"]
        H --> I["strata_control/runtime.py"]
    end

    A -.-> E
    B -.-> F
    C -.-> G
    D -.-> H
```
Sources: `strata_cli/launch/runner.py:1-12`, `strata_cli/launch/app.py:1-30`, `strata_cli/launch/screens.py:1-35`

For details, see [strata launch: Runner, TUI and Presets](#3.1).

---

## Runtime Management, Hardware Discovery, and Monitoring

The control plane backend handles the runtime lifecycle through `strata_control/runtime.py` and `strata_control/procs.py`, managing background serving instances, loopback validation checks, and secure process termination. Discovery utilities (`strata_control/discovery.py`) inspect the host environment for installed models, sidecar binaries, and tokenizers, while `strata_control/doctor.py` and `strata_control/gguf_preflight.py` perform deep validation of run configurations and component inventories [strata_control/doctor.py:1-40].

Complementing the background runtime, `strata_cli/monitor_commands.py` and associated render widgets provide real-time telemetry dashboards within the terminal, tracking GPU memory pressure, decoding token speeds, queue depths, and slot allocation.

Diagram: Runtime and Monitoring Flow
```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Check System Health"] --> B["Inspect Installed Engine Components"]
        B --> C["Monitor Live Token Speed & VRAM"]
    end

    subgraph "Code Entity Space"
        D["strata_control/doctor.py:inspect"] --> E["strata_control/components.py"]
        E --> F["strata_control/runtime.py"]
        F --> G["strata_cli/monitor_commands.py"]
        G --> H["strata_cli/launch/widgets.py"]
    end

    A -.-> D
    B -.-> E
    C -.-> G
```
Sources: `strata_control/doctor.py:1-40`, `strata_control/runtime.py:1-50`, `strata_cli/cli.py:105-115`

For details, see [Runtime, Discovery and Monitoring Commands](#3.2).

---

## Auto-Tuning and Calibration

To maximize inference throughput across heterogeneous GPU, CPU, and unified memory configurations, `strata_control/` includes automated calibration modules. Driven by scripts such as `tools/calibrate.py`, the engine evaluates batch sizes, memory thresholds, and layer splitting parameters through empirical benchmarks.

The tuning framework coordinates through components like `strata_control/autotune.py`, `tune_session.py`, and `tune_knobs.py`, generating optimized run configurations and applying preset performance switches (such as speed presets for DeepSeek models) without manual user intervention.

Sources: `strata_control/gpu_fit.py:1-40`, `strata_control/doctor.py:1-20`

For details, see [Auto-Tuning and Calibration](#3.3).

---

## Updates, Feeds, and Release Packaging

Distribution and maintenance of the Strata command-line tools and engine binaries are governed by `strata_control/updater.py`, `feed.py`, and `engine_component.py`, working alongside the CLI entrypoint `strata_cli/update_cmd.py`. These modules parse cryptographically signed remote release feeds, manage local component caches, and execute safe rolling upgrades.

Packaging scripts located in `packaging/` (including `package_terminal`, `package_engine`, and installer scripts `install.sh`/`install.ps1`) construct verifiable artifact bundles, enforce file permission locks, and execute release matrix validation tests.

Sources: `strata_control/doctor.py:1-40`, `strata_cli/cli.py:100-110`

For details, see [Updates, Feeds and Release Packaging](#3.4).

---

## Drafting Selection and Fetch

The control plane maintains hardware capability detection and policy resolution for speculative decoding through `strata_control/drafting.py`. Serving as the single source of truth for drafter choice (`auto`, `dflash2`, `mtp`, or `off`), it inspects hardware accelerators across CUDA, HIP, Metal, and SYCL backends.

When required, `drafting_fetch` handles downloading, verification, and packing of auxiliary drafters, integrating with launch screens and model states, while maintaining synchronization with the host-side `drafting.ts` mirror.

Sources: `strata_control/doctor.py:45-55`, `strata_cli/launch/app.py:114-125`

For details, see [Drafting Selection and Fetch](#3.5).

---

