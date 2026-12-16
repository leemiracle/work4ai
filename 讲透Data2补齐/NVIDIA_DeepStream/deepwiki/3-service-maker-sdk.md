<!-- source: DeepWiki mcp.deepwiki.com · repo NVIDIA/DeepStream · page 3 Service Maker SDK · fetched 2026-11-22 -->

# Service Maker SDK

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/ISSUE_TEMPLATE/bug_report.md](.github/ISSUE_TEMPLATE/bug_report.md)
- [docs/text/DS_3D_MultiModal_Lidar_Camera_BEVFusion.mdx](docs/text/DS_3D_MultiModal_Lidar_Camera_BEVFusion.mdx)
- [docs/text/DS_3D_MultiModal_Lidar_Sensor_Fusion.mdx](docs/text/DS_3D_MultiModal_Lidar_Sensor_Fusion.mdx)
- [docs/text/DS_Accuracy.mdx](docs/text/DS_Accuracy.mdx)
- [docs/text/DS_FAQ.mdx](docs/text/DS_FAQ.mdx)
- [docs/text/DS_Installation.mdx](docs/text/DS_Installation.mdx)
- [docs/text/DS_MV3DT.mdx](docs/text/DS_MV3DT.mdx)
- [docs/text/DS_Monorepo_FAQ.mdx](docs/text/DS_Monorepo_FAQ.mdx)
- [docs/text/DS_Overview.mdx](docs/text/DS_Overview.mdx)
- [docs/text/DS_docker_containers.mdx](docs/text/DS_docker_containers.mdx)
- [docs/text/DS_service_maker_cpp.mdx](docs/text/DS_service_maker_cpp.mdx)
- [scripts/print_env.sh](scripts/print_env.sh)
- [src/README.md](src/README.md)
- [src/apps/sample_apps/README.md](src/apps/sample_apps/README.md)
- [src/apps/sample_apps/deepstream-infer-tensor-meta-test/README](src/apps/sample_apps/deepstream-infer-tensor-meta-test/README)
- [src/gst-plugins/README.md](src/gst-plugins/README.md)
- [src/service-maker/README.md](src/service-maker/README.md)
- [src/utils/README.md](src/utils/README.md)
- [src/utils/ds3d/README.md](src/utils/ds3d/README.md)

</details>



The Service Maker SDK provides a high-level C++ and Python framework designed to simplify the construction of DeepStream pipelines [src/service-maker/README.md:18-21](). It offers a declarative abstraction over complex GStreamer and GLib APIs, allowing developers to build pipelines programmatically or via YAML configurations [src/service-maker/README.md:18-21](). This page provides a high-level overview of the architecture and core components. For detailed API usage and sample applications, see the child pages:
- C++ Pipeline API: [C++ Pipeline API](#3.1)
- Python Flow & Pipeline APIs: [Python Flow & Pipeline APIs](#3.2)
- DeepStream Libraries (Python): [DeepStream Libraries (Python)](#3.3)

Sources: [src/service-maker/README.md:18-21]()

### SDK Architecture and Layout

The SDK source tree under `service-maker/` is organized into runtime libraries, engine launchers, Python bindings, sample applications, and modular extensions [src/service-maker/README.md:24-40]().

| Component | Path | Description |
|---|---|---|
| **Core Runtime** | `service-maker/sources/core/` | Implements `libnvds_service_maker.so` and `libnvds_service_maker_utils.a` [src/service-maker/README.md:54-55]() |
| **Engine Launcher** | `service-maker/sources/engine/` | Implements `ds-launch` for executing YAML-described pipeline graphs [src/service-maker/README.md:56-57]() |
| **Python Bindings** | `service-maker/sources/python/` | Pybind11 extension and pure-Python package (`pyservicemaker`) [src/service-maker/README.md:58-59]() |
| **Modules** | `service-maker/sources/modules/` | Reusable signal handlers, probes, video sinks, and sources [src/service-maker/README.md:62]() |
| **Applications** | `service-maker/sources/apps/` | C++ and Python sample applications [src/service-maker/README.md:60-61]() |

#### Service Maker Entity Mapping
The following diagram bridges natural language concepts to concrete code entities within the Service Maker SDK layout.

```mermaid
graph TD
    A["PipelineClass"] -->|uses| B["libnvds_service_maker.so"]
    C["YamlGraphConfig"] -->|executedBy| D["ds-launch"]
    E["PythonFlowAPI"] -->|bindsVia| F["pyservicemaker"]
    B --> G["src/service-maker/sources/core/"]
    D --> H["src/service-maker/sources/engine/"]
    F --> I["src/service-maker/sources/python/"]
```
Sources: [src/service-maker/README.md:54-59]()

### Declarative Pipeline Construction & YAML Graphs

Service Maker eliminates GStreamer boilerplate by introducing the `Pipeline` class [src/service-maker/README.md:18-21](). Pipelines can be defined programmatically or loaded directly from YAML graph configurations using the `ds-launch` utility or the C++ / Python constructors [src/service-maker/README.md:56-57]().

#### Programming Model & Execution Flow
```mermaid
graph LR
    subgraph "CodeSpace"
        CPP["Pipeline"] -->|calls| ADD["add"]
        ADD --> LNK["link"]
        LNK --> START["start"]
        START --> WAIT["wait"]
    end

    subgraph "ExecutionSpace"
        YAML["YamlGraphFile"] -->|parsedBy| DSL["ds-launch"]
        DSL --> GST["GStreamerPipeline"]
    end

    START --> GST
    WAIT --> GST
```
Sources: [src/service-maker/README.md:56-57](), [src/service-maker/README.md:143-178]()

### Reusable Modules

The SDK features a library of pre-built modules located in `sources/modules/` that provide common functionalities such as FPS measurement, latency tracking, custom tensor parsing, and sensor ingestion [src/service-maker/README.md:62](). These modules are compiled as shared libraries and dynamically loaded into pipelines.

For details on module integration, see [C++ Pipeline API](#3.1) and [Python Flow & Pipeline APIs](#3.2).

Sources: [src/service-maker/README.md:62]()

### API Overview

Service Maker supports multiple developer interfaces:

*   **C++ Pipeline API**: A fluent C++ interface providing `add()`, `link()`, `start()`, and `wait()` methods, alongside YAML graph loading [src/service-maker/README.md:143-178](). For details, see [C++ Pipeline API](#3.1).
*   **Python Flow & Pipeline APIs**: High-level pythonic bindings via `pyservicemaker` for rapid prototyping and declarative configuration [src/service-maker/README.md:196-218](). For details, see [Python Flow & Pipeline APIs](#3.2).
*   **DeepStream Python Libraries**: Bundled packages for CV-CUDA, nvImageCodec, and PyNvVideoCodec [src/README.md:108-109](). For details, see [DeepStream Libraries (Python)](#3.3).

Sources: [src/service-maker/README.md:143-218](), [src/README.md:108-109]()

---

