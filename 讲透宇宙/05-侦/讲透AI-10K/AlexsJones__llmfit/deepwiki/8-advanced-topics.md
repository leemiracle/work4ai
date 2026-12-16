<!-- source: DeepWiki mcp.deepwiki.com · repo AlexsJones/llmfit · page 8 Advanced Topics · fetched 2026-11-19 -->

# Advanced Topics

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.release-please-manifest.json](.release-please-manifest.json)
- [CHANGELOG.md](CHANGELOG.md)
- [README.md](README.md)
- [version.txt](version.txt)

</details>



This page covers advanced features and integrations in `llmfit` that go beyond basic hardware detection and model recommendation. Topics include Mixture-of-Experts (MoE) architecture support with expert offloading, multi-GPU detection and VRAM aggregation, hardware simulation, the Python distribution package, and live benchmarking via the community leaderboard.

For detailed coverage of specific sub-topics, see the following child pages:
- [Multi-GPU & MoE Support](#8.1) — Detail support for multi-GPU setups (tensor parallelism, aggregated VRAM) and MoE model architectures.
- [Hardware Simulation & Planning](#8.2) — Document the hardware simulation mode and the Plan mode for hardware procurement decisions.
- [Python Package (llmfit-python)](#8.3) — Document the PyPI package, build hooks, and binary distribution.
- [OpenClaw Integration](#8.4) — Document the `llmfit-advisor` skill and JSON-based recommendation engine.
- [Live Benchmarking & Community Leaderboard](#8.5) — Document the `llmfit bench` command and localmaxxing.com integration.

---

## Mixture-of-Experts (MoE) Support

`llmfit` provides specialized handling for Mixture-of-Experts architectures, which contain multiple "expert" sub-networks but only activate a subset per token. This reduces active memory requirements compared to treating the model as a dense network.

MoE models are identified by the `is_moe` flag on the `LlmModel` struct [llmfit-core/src/models.rs:16-50](). When a GPU has insufficient VRAM for the full model but sufficient VRAM for active experts, `llmfit` selects `RunMode::MoeOffload` [llmfit-core/src/fit.rs:16-25]().

**MoE Memory Logic:**
- `moe_active_vram_gb()`: Calculates VRAM for active experts only [llmfit-core/src/models.rs:164-177]().
- `moe_offloaded_ram_gb()`: Calculates RAM for inactive experts [llmfit-core/src/models.rs:179-192]().

For details, see [Multi-GPU & MoE Support](#8.1).

**Sources:** [llmfit-core/src/models.rs:16-192](), [llmfit-core/src/fit.rs:16-25]()

---

## Multi-GPU Support

`llmfit` aggregates VRAM across all detected GPUs when multiple cards are present. This enables recommendations for models that exceed single-GPU capacity but fit when distributed via tensor parallelism.

```mermaid
graph LR
    subgraph "hardware.rs: detect_all_gpus"
        A["NVIDIA Backend"] --> B["nvidia-smi --query-gpu"]
        D["ROCm Backend"] --> E["rocm-smi --showmeminfo"]
        B --> C["Sum VRAM"]
        E --> C
        C --> F["SystemSpecs.gpu_vram_gb"]
    end
```
**Diagram: Multi-GPU VRAM Aggregation**

The implementation in `hardware.rs` parses multi-GPU tabular data and sums reported values across all detected units [CHANGELOG.md:36-37](). For details, see [Multi-GPU & MoE Support](#8.1).

**Sources:** [CHANGELOG.md:36-37](), [llmfit-core/src/hardware.rs:114-135]()

---

## Hardware Simulation & Planning

`llmfit` allows users to explore hypothetical hardware configurations or plan upgrades for specific target models.

### Simulation Mode
Users can override detected RAM, VRAM, and CPU cores via the TUI popup (triggered by `S`) or CLI flags like `--memory` [README.md:141-141](). This triggers a re-calculation of all model fits using the `SystemSpecs` override values [llmfit-core/src/fit.rs:54-70]().

### Plan Mode
The `llmfit plan` command and TUI Plan mode (`p`) provide an "inverse fit" analysis. Instead of asking what runs on your hardware, it estimates what hardware is required for a specific model at a target quantization and speed using the `PlanEstimate` and `UpgradeDelta` structures [llmfit-core/src/plan.rs:24-45]().

For details, see [Hardware Simulation & Planning](#8.2).

**Sources:** [README.md:141-141](), [llmfit-core/src/fit.rs:54-70](), [llmfit-core/src/plan.rs:24-45]()

---

## Python Package (llmfit-python)

The `llmfit-python` package on PyPI provides a thin wrapper that bundles the compiled Rust binary. It uses a custom `hatch_build.py` hook to inject platform tags and ensure the correct binary is installed for the user's environment [CHANGELOG.md:27-28]().

**Key Components:**
- `find_llmfit_bin()`: Locates the bundled binary within the site-packages directory.
- `LLMFIT_PYTHON_PLATFORM_TAG`: Environment variable to force specific platform builds during installation.

For details, see [Python Package (llmfit-python)](#8.3).

**Sources:** [CHANGELOG.md:27-28](), [README.md:81-92]()

---

## Live Benchmarking & Community Leaderboard

`llmfit` bridges the gap between theoretical estimates and real-world performance through local benchmarking and a community leaderboard powered by [localmaxxing.com](https://localmaxxing.com).

```mermaid
graph TD
    subgraph "llmfit-core: benchmarking.rs"
        A["llmfit bench"] --> B["BenchRun"]
        B --> C["Inference Loop"]
        C --> D["BenchResult (TPS/TTFT/VRAM)"]
    end
    D --> E["localmaxxing.com API"]
    E --> F["Community Leaderboard (b)"]
    F --> G["TUI: benchmark_cache.json"]
```
**Diagram: Benchmarking and Leaderboard Integration**

Users can run `llmfit bench` to measure actual performance on their specific hardware [README.md:144-144](). The results populate a local cache and can be compared against 27+ hardware presets to inform purchasing decisions [README.md:20-20]().

For details, see [Live Benchmarking & Community Leaderboard](#8.5).

**Sources:** [README.md:20-28](), [README.md:144-144](), [CHANGELOG.md:38-40]()

---

