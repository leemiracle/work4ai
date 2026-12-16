<!-- source: DeepWiki mcp.deepwiki.com · repo zml/zml · page 8 zml-smi: System Management Interface · fetched 2026-11-17 -->

# zml-smi: System Management Interface

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/runs-on.yml](.github/runs-on.yml)
- [.github/workflows/ci.yaml](.github/workflows/ci.yaml)
- [bin/zml-smi/BUILD.bazel](bin/zml-smi/BUILD.bazel)
- [bin/zml-smi/info/device_info.zig](bin/zml-smi/info/device_info.zig)
- [bin/zml-smi/main.zig](bin/zml-smi/main.zig)
- [bin/zml-smi/prometheus/exposition.zig](bin/zml-smi/prometheus/exposition.zig)
- [bin/zml-smi/tui/pages/detail.zig](bin/zml-smi/tui/pages/detail.zig)
- [bin/zml-smi/tui/pages/detail/gpu_detail.zig](bin/zml-smi/tui/pages/detail/gpu_detail.zig)
- [bin/zml-smi/tui/top.zig](bin/zml-smi/tui/top.zig)
- [bin/zml-smi/tui/widgets/device_card.zig](bin/zml-smi/tui/widgets/device_card.zig)
- [bin/zml-smi/tui/widgets/process_table.zig](bin/zml-smi/tui/widgets/process_table.zig)
- [examples/benchmark/BUILD.bazel](examples/benchmark/BUILD.bazel)
- [examples/mnist/BUILD.bazel](examples/mnist/BUILD.bazel)
- [stdx/flags.zig](stdx/flags.zig)

</details>



`zml-smi` is a cross-platform system management utility designed for monitoring GPUs and hardware accelerators commonly used in machine learning workloads. It provides real-time monitoring of device utilization, memory usage, power consumption, and temperatures. The tool supports various hardware backends including NVIDIA (NVML), AMD (AMD SMI), AWS Neuron, Google TPU, and Intel (OneAPI), enabling broad coverage across platforms.

This page serves as a high-level overview of the `zml-smi` tool, describing its architecture, detection scheme, UI, and output formats. Detailed technical documentation of device backends and output layers are located in child pages:

- [Device Backends and Metrics Collection](#8.1)
- [Output Modes and TUI](#8.2)

---

## Architecture Overview

The primary architecture of `zml-smi` centers on a **Collector** component that orchestrates metrics gathering from various platform-specific backends. This consolidated state is then delivered to multiple output modules such as an interactive Terminal UI (TUI), Prometheus exporter, or data-format converters (CSV, JSON).

### Core Data Flow

- The CLI entrypoint is implemented in `main.zig`. This executable initializes the `Collector` which cycles through enabled device backends and collects device information on a configurable poll interval.
- The `Collector` holds device metrics in **DoubleBuffers** to allow atomic, lock-free reads by UI and API server components without blocking ongoing updates.
- Detected hardware backends each implement a platform-specific module responsible for metrics polling and data normalization.
- Output modules consume the collector's data snapshot for rendering or exposing metrics.

**ZML-SMI Entity Mapping**

```mermaid
graph TD
    MAIN["main.zig"]

    COLLECTOR["Collector (collector.zig)"]
    DOUBLE_BUF["DoubleBuffer (double_buffer.zig)"]

    NVML["platforms/nvml"]
    AMDSMI["platforms/amdsmi"]
    NEURON["platforms/neuron"]
    TPU["platforms/tpu"]
    ONEAPI["platforms/oneapi"]

    TUI["tui/top.zig"]
    PROM["prometheus/Server"]
    JSON["json.zig"]
    CSV["csv.zig"]

    MAIN --> COLLECTOR
    COLLECTOR --> NVML
    COLLECTOR --> AMDSMI
    COLLECTOR --> NEURON
    COLLECTOR --> TPU
    COLLECTOR --> ONEAPI

    COLLECTOR --> DOUBLE_BUF

    MAIN --> TUI
    MAIN --> PROM
    MAIN --> JSON
    MAIN --> CSV

    style MAIN stroke-width:2px
    style COLLECTOR stroke-width:2px
```

Sources: [bin/zml-smi/main.zig:12-133, 80-170](), [bin/zml-smi/info/device_info.zig:1-24]()

---

## Device Backends and Detection

`zml-smi` dynamically detects supported hardware accelerators at runtime by inspecting device interfaces and system nodes.

| Backend      | Target Enum   | Detection Mechanism                                    |
|--------------|---------------|--------------------------------------------------------|
| CUDA         | `.cuda`       | Presence of `/dev/nvidiactl` device file               |
| ROCm         | `.rocm`       | Presence of `/dev/kfd` device file                      |
| OneAPI       | `.oneapi`     | Scan DRM render nodes with Intel vendor ID `0x8086`    |
| Neuron       | `.neuron`     | Presence of `/dev/neuron0*` prefixed devices            |
| TPU          | `.tpu`        | Presence of `/dev/accel0` or `/dev/vfio/0` devices     |

The detection logic ensures that only available platforms are activated for data collection.

### Intel OneAPI Backend (Sysfs-based)

The OneAPI backend relies on Linux sysfs interfaces and DRM render nodes to discover and poll Intel GPU devices. It enumerates `/dev/dri` render nodes, filters by vendor ID, and reads power, temperature, and energy metrics via hwmon paths.

- Device scanning and vendor filtering are primarily implemented in `platforms/oneapi/monitor.zig`.
- The backend also reads sysfs files like `power1_average`, `temp1_input` for live telemetry.

### Unified DeviceInfo Structure

Metrics for all hardware types are unified into a tagged union `DeviceInfo` in `info/device_info.zig`. It encapsulates buffers for:

- GPUs (NVML, AMD SMI, OneAPI)
- Neuron accelerators
- TPU devices

Each backend stores its metrics in a `DoubleBuffer` to support lock-free, atomic reads and minimize read-write contention.

Sources:  
- [bin/zml-smi/main.zig:172-202]()  
- [bin/zml-smi/platforms/oneapi/monitor.zig:8-175]()  
- [bin/zml-smi/info/device_info.zig:4-24]()

---

## Terminal User Interface (TUI)

The TUI offers an interactive, terminal-based UI for live monitoring, built on top of the `vaxis` terminal UI framework.

### TUI Architecture Overview

- The main TUI entrypoint is in `tui/top.zig`, which initializes UI state and manages page navigation.
- Two major page components are:
  - **Overview**: Shows summary device cards and aggregated info.
  - **Detail**: Shows per-device expanded metrics, charts, and processes.
- Reusable widgets include `DeviceCard` (summary), `ProcessTable` (process info), `Chart` (Braille sparklines), and `MetricCard` (key-value panels).
- The TUI reads from the collector-maintained `SystemState`, which records historical metrics in ring buffers to render usage trends.

```mermaid
graph TD
    MODEL["Model (tui/top.zig)"]

    OVERVIEW["Overview Page (pages/overview.zig)"]
    DETAIL["Detail Page (pages/detail.zig)"]

    DEV_CARD["DeviceCard widget (widgets/device_card.zig)"]
    PROC_TABLE["ProcessTable widget (widgets/process_table.zig)"]
    CHART["Chart widget (widgets/chart.zig / metric_card.zig)"]

    SYS_STATE["SystemState (data.zig)"]
    HISTORY["History Buffers (RingBuffer)"]

    MODEL --> OVERVIEW
    MODEL --> DETAIL
    OVERVIEW --> DEV_CARD
    DETAIL --> CHART
    DETAIL --> PROC_TABLE
    OVERVIEW --> PROC_TABLE
    MODEL --> SYS_STATE
    SYS_STATE --> HISTORY
```

### Important UI Elements

- **Process Table** merges process lists from all monitored devices, enriched with host OS process data (user, CPU%, memory, command line).
- **DeviceCard** widget shows current utilization, memory usage, temperature, and power with optional Braille charts for higher resolution.
- Logos and vendor images are rendered as terminal images or Unicode art fallback.
- Navigation uses keyboard and mouse events; detail views focus on individual devices.

Sources:  
- [bin/zml-smi/tui/top.zig:40-151]()  
- [bin/zml-smi/tui/widgets/process_table.zig:16-64]()  
- [bin/zml-smi/tui/widgets/device_card.zig:11-148]()  
- [bin/zml-smi/tui/widgets/logo.zig:11-28]()  

---

## Exposition Formats and Output Modes

`zml-smi` supports multiple output modes for automation and integration purposes:

- **Prometheus Exporter**  
  Starting with `--prometheus-listen HOST:PORT`, a Prometheus endpoint serves live metrics in text format, handled by the `prometheus.Server` module. It runs concurrently alongside the collector.  
- **JSON Output**  
  Outputs a full snapshot of device and process metrics as JSON for ingestion in other tools or APIs.
- **CSV Output**  
  Provides a flat tabular view of device metrics suitable for external spreadsheet analysis.
- **Interactive TUI**  
  The default or optional `--top` argument launches the terminal UI.

These modes are invoked via command line flags and orchestrated from the main entrypoint.

Sources: [bin/zml-smi/main.zig:130-170]()

---

## Build and Packaging

`zml-smi` is packaged and built with Bazel, leveraging platform transitions and sandboxing:

- Platform-specific libraries (e.g., AMD SMI, Neuron runtime libraries) are included in a sandbox shipped alongside the binary on Linux x86_64.
- Stripped and patched runtime libraries for AWS Neuron (libnrt, libncfw) are part of this sandbox.
- Release archives are created for Linux (amd64, arm64) and macOS (arm64) platforms, with high compression using zstd.
- An OCI image is also built for container deployment, based on a minimal distroless Debian base.

```mermaid
graph TD
    bazel_build["Bazel Build (bin/zml-smi/BUILD.bazel)"]
    sandbox_libs["Sandboxed Libraries"]
    release_archives["Release Archives (.tar.zst)"]
    oci_image["OCI Image (distroless_cc_debian12)"]

    bazel_build --> sandbox_libs
    bazel_build --> release_archives
    release_archives --> oci_image
```

Sources:  
- [bin/zml-smi/BUILD.bazel:14-111,143-166,194-220]()

---

# Child Pages

For deeper technical details, visit the following:

### 8.1 Device Backends and Metrics Collection

Covers per-platform metric collectors such as NVML, AMD SMI, Neuron NRT, TPU subsystems, OneAPI, and Linux process info. Explains the device info and polling pipeline end-to-end.

### 8.2 Output Modes and TUI

Details the terminal UI architecture (vaxis pages, widgets, graphical images), CSV/JSON outputs, API server and Prometheus exposition endpoints, plus release packaging and remote install scripts.

---

This parent page provides the high-level view and foundational understanding of the `zml-smi` tool to help new developers and integrators navigate its codebase and capabilities effectively.

# Summary Table of Key Components and Code Locations

| Component                     | Description                        | Code Location                      |
|-------------------------------|----------------------------------|----------------------------------|
| Collector                     | Polls devices, manages state     | `bin/zml-smi/collector.zig`      |
| DeviceInfo & DoubleBuffer     | Metrics data structures           | `bin/zml-smi/info/device_info.zig` |
| Device Backends               | Platform-specific metric sources | `bin/zml-smi/platforms/*`         |
| CLI Entrypoint                | Main program launching collection and output | `bin/zml-smi/main.zig`          |
| Terminal UI (TUI)             | Interactive terminal dashboard   | `bin/zml-smi/tui/`                |
| Prometheus Server             | Prometheus metrics endpoint      | `bin/zml-smi/prometheus/`         |
| JSON/CSV Output              | Structured data formats           | `bin/zml-smi/json.zig`, `bin/zml-smi/csv.zig` |
| Build & Packaging             | Bazel build and release config   | `bin/zml-smi/BUILD.bazel`         |

---

Sources:  
[bin/zml-smi/main.zig:12-133, 62-170, 172-202]()  
[bin/zml-smi/info/device_info.zig:1-24]()  
[bin/zml-smi/platforms/oneapi/monitor.zig:8-175]()  
[bin/zml-smi/tui/top.zig:40-151]()  
[bin/zml-smi/tui/widgets/process_table.zig:16-64]()  
[bin/zml-smi/tui/widgets/device_card.zig:11-148]()  
[bin/zml-smi/tui/widgets/logo.zig:11-28]()  
[bin/zml-smi/BUILD.bazel:14-111,143-166,194-220]()

---

