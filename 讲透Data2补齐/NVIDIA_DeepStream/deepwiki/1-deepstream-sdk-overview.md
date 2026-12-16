<!-- source: DeepWiki mcp.deepwiki.com · repo NVIDIA/DeepStream · page 1 DeepStream SDK Overview · fetched 2026-11-22 -->

# DeepStream SDK Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/ISSUE_TEMPLATE/bug_report.md](.github/ISSUE_TEMPLATE/bug_report.md)
- [.github/ISSUE_TEMPLATE/config.yml](.github/ISSUE_TEMPLATE/config.yml)
- [.github/ISSUE_TEMPLATE/feature_request.md](.github/ISSUE_TEMPLATE/feature_request.md)
- [.github/PULL_REQUEST_TEMPLATE.md](.github/PULL_REQUEST_TEMPLATE.md)
- [AGENTS.md](AGENTS.md)
- [CHANGELOG.md](CHANGELOG.md)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [PULL_REQUEST_GUIDELINES.md](PULL_REQUEST_GUIDELINES.md)
- [README.md](README.md)
- [build/BUILD.md](build/BUILD.md)
- [build/build.sh](build/build.sh)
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



The [NVIDIA DeepStream SDK](https://developer.nvidia.com/deepstream-sdk) is a streaming analytics toolkit for AI-based video and image understanding [README.md:3-3](). It provides a GStreamer-based framework to build multi-stream, multi-model inference pipelines on NVIDIA GPUs, supporting discrete GPUs (dGPU), Jetson, IGX Thor, and SBSA/DGX Spark platforms [README.md:3-5](), [README.md:76-84]().

DeepStream 9.2 combines hardware-accelerated decoding/encoding, TensorRT-based inference, multi-object tracking, and message-broker connectivity into a unified architecture for real-time video analytics [README.md:5-5](), [README.md:11-11]().

## System Architecture

DeepStream applications are built on top of the GStreamer multimedia framework. The repository provides a collection of specialized plugins and utility libraries that interface with NVIDIA's compute stack (CUDA, TensorRT, and Video Codec SDK).

### Component Stack
The SDK is organized into several functional layers:

*   **GStreamer Plugins**: Core building blocks for inference (`nvinfer`), muxing (`nvstreammux`), visualization (`nvdsosd`), and new 9.2 additions like `nvdsvisionencoder` and `nvdstextembedder` [src/README.md:64-68](), [CHANGELOG.md:10-13]().
*   **Utility Libraries**: Low-level libraries for metadata management, messaging protocols, and 3D sensor fusion [src/README.md:83-88]().
*   **Service Maker SDK**: A declarative C++/Python SDK that simplifies pipeline construction using `libnvds_service_maker.so`, `ds-launch`, and `pyservicemaker` [src/README.md:48-62]().
*   **Reference Applications**: End-to-end examples for complex use cases like 3D tracking, LiDAR fusion, and vLLM integration [README.md:17-20](), [CHANGELOG.md:76-78]().

### Code-to-System Mapping
The following diagram illustrates how repository entities map to the runtime system architecture.

**System Entity to Code Path Mapping**
```mermaid
graph TD
    subgraph "GStreamer Space"
        GstPlugin[""gst-plugins" src/gst-plugins/"]
        GstUtils[""gst-utils" src/gst-utils/"]
    end

    subgraph "NVIDIA Compute Space"
        TRT[""TensorRT Inference" nvinfer/nvinferserver"]
        CUDA[""CUDA Processing" nvcudaimage"]
    end

    subgraph "Application Space"
        AppBin[""Reference & Sample Apps" src/apps/"]
        SM[""Service Maker SDK" src/service-maker/"]
    end

    %% Mapping relationships
    GstPlugin -->|"src/gst-plugins/"| [src/README.md:66-68]()
    GstUtils -->|"src/gst-utils/"| [src/README.md:70-82]()
    AppBin -->|"src/apps/"| [src/README.md:28-47]()
    SM -->|"src/service-maker/"| [src/README.md:48-63]()
    
    %% Functional links
    GstPlugin --> TRT
    AppBin --> GstPlugin
    SM --> GstPlugin
```
Sources: [README.md:13-22](), [src/README.md:26-88]()

## Key Capabilities

*   **Inference Integration**: Supports TensorRT via `nvinfer` and Triton Inference Server via `nvinferserver` [src/README.md:107-107]().
*   **3D Sensing & Fusion**: Advanced support for LiDAR, multi-camera 3D tracking (MV3DT), and sensor fusion pipelines (`deepstream-3d-lidar-sensor-fusion`) [docs/text/DS_3D_MultiModal_Lidar_Sensor_Fusion.mdx:5-13]().
*   **Cloud Connectivity**: Protocol adaptors for Kafka, MQTT, AMQP, and Redis [AGENTS.md:33-36]().
*   **Observability & Telemetry**: Integrated OpenTelemetry (OTLP HTTP/gRPC) and Prometheus metrics for pipeline monitoring [README.md:29-29](), [docs/text/DS_Installation.mdx:134-138]().
*   **Vision-Language Models**: Native VLM support (e.g., Cosmos Reason 2) via the `vLLM` plugin and reference applications [CHANGELOG.md:76-78]().

Sources: [src/README.md:96-110](), [CHANGELOG.md:76-78]()

## Supported Platforms

DeepStream 9.2 supports four primary architectural targets:

| Platform | Architecture | OS / Requirements |
| :--- | :--- | :--- |
| **x86 dGPU** | `x86_64` | Ubuntu 24.04, CUDA 13.2, TensorRT 10.16.x, driver 595+ [README.md:78-80]() |
| **Jetson** | `aarch64` | JetPack 7.2.1, CUDA 13.2, TensorRT 10.16.x [README.md:81-81]() |
| **IGX Thor** | `aarch64` | IGX-SW 2.0 GA, CUDA 13.0, TensorRT 10.13.x, GPU driver 580.00 [README.md:82-82](), [CHANGELOG.md:47-51]() |
| **SBSA / DGX Spark** | `aarch64` | Bare-metal not supported; run via SBSA Docker container [README.md:83-83]() |

Sources: [README.md:76-84](), [CHANGELOG.md:47-51]()

## Repository Organization

The repository is structured to separate core logic, application templates, and developer tooling.

**Repository Structure Overview**
```mermaid
graph TD
    Root[""/""]
    Root --> BuildDir[""build/""]
    Root --> SrcDir[""src/""]
    Root --> ToolsDir[""tools/""]
    Root --> SkillsDir[""skills/""]

    SrcDir --> Apps[""apps/""]
    SrcDir --> Plugins[""gst-plugins/""]
    SrcDir --> Utils[""utils/""]
    SrcDir --> SM[""service-maker/""]

    BuildDir --> BuildSH[""build.sh""]
    
    %% Precise Code Entities
    BuildSH -->|"Orchestrates"| [build/build.sh:1-87]()
    Apps -->|"Contains"| [src/README.md:28-47]()
    SkillsDir -->|"Contains"| [README.md:31-48]()
```
Sources: [README.md:13-48](), [src/README.md:26-88]()

## Child Sections & Navigation

This parent page is complemented by the following detailed child sections:

*   **1.1 Getting Started & Build System**: Building DeepStream from source with `build/build.sh`: platform detection, artifact retrieval, stage-state tracking, packaging, and install/uninstall lifecycle. For details, see [Getting Started & Build System](#1.1).
*   **1.2 Docker Containers & Host Provisioning**: Building and using DeepStream Docker images for x86, Jetson, and SBSA, cross-compilation setup, and Ansible host provisioning. For details, see [Docker Containers & Host Provisioning](#1.2).
*   **1.3 Open-Source Dependencies**: Libraries compiled and installed by `install_opensource_deps.sh`, including OpenTelemetry, Civetweb, Prometheus, Azure IoT SDK, Triton Client SDK, Protobuf, pybind11, and dlpack. For details, see [Open-Source Dependencies](#1.3).
*   **1.4 Documentation Site & Cloud Launchables**: How the Fern-based documentation site in `docs/` is structured and versioned, plus the `deploy/brev` cloud launchable notebook for running DeepStream on hosted GPUs. For details, see [Documentation Site & Cloud Launchables](#1.4).

Sources: [README.md:52-75](), [AGENTS.md:28-41]()

---

